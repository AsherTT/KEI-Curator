"""Authorized, fixed-version table queries and delivery."""

import csv
import hashlib
import io
import json
import zipfile
from collections.abc import Callable
from uuid import UUID

from sqlalchemy.orm import Session

from kei.contracts.catalog import QualityReport
from kei.contracts.table_query import PublishedTable, TableQuery, TableResult, TableRow
from kei.modules.knowledge import (
    DeliveryFailure,
    Knowledge,
    KnowledgeError,
    PublishedData,
    published_data,
)
from kei.processing.table_query import (
    TableQueryInput,
    read_csv,
    read_workbook,
    select_rows,
)

UNAVAILABLE = "此表格的版本、许可或内容当前不可用。"


def _tables(session: Session, target: UUID | None = None) -> list[PublishedData]:
    return published_data(
        session,
        target=target,
        kind="table",
        media_types=("text/csv", "text/csv; charset=utf-8"),
        processor="xlsx-semantic",
    )


def _table(record: PublishedData) -> PublishedTable:
    release = record.release
    license_name = record.source.license_name
    if not license_name or not license_name.strip():
        raise KnowledgeError(409, UNAVAILABLE)
    return PublishedTable(
        id=record.target,
        asset_id=record.asset.id,
        title=record.asset.name,
        filename=record.version.original_filename,
        format="xlsx" if release else "csv",
        version_id=record.version.id,
        version_number=record.version.number,
        derived_release_id=release.id if release else None,
        derived_review_id=release.review_id if release else None,
        input_sha256=record.input_sha256,
        published_at=record.published_at,
        source_id=record.source.id,
        source_name=record.source.name,
        license_name=license_name,
        usage_notes=record.source.usage_notes,
        original_quality=QualityReport.model_validate(record.version.quality_report),
    )


class TableQueries:
    def __init__(self, knowledge: Knowledge) -> None:
        self.knowledge = knowledge
        self.sessions = knowledge.sessions

    def _current(self, target: UUID, input_sha256: str | None = None) -> PublishedData:
        with self.sessions() as session:
            candidates = _tables(session, target)
        if not candidates or (
            input_sha256 is not None and candidates[0].input_sha256 != input_sha256
        ):
            raise KnowledgeError(409, UNAVAILABLE)
        return candidates[0]

    def list(
        self, *, checkpoint: Callable[[], None] | None = None
    ) -> list[PublishedTable]:
        with self.sessions() as session:
            candidates = _tables(session)
        latest: dict[UUID, PublishedTable] = {}
        for item in sorted(
            candidates,
            key=lambda row: (row.version.number, row.published_at, row.target),
            reverse=True,
        ):
            if checkpoint:
                checkpoint()
            if item.asset.id in latest:
                continue
            try:
                self.knowledge.verify_delivery(item, UNAVAILABLE)
                current = self._current(item.target, item.input_sha256)
            except (*DeliveryFailure, KnowledgeError):
                continue
            latest[item.asset.id] = _table(current)
        return sorted(latest.values(), key=lambda row: (row.title.casefold(), row.id))

    def query(self, target: UUID, query: TableQuery) -> TableResult:
        record = self._current(target)
        try:
            path = self.knowledge.verify_delivery(record, UNAVAILABLE)
            data = (
                read_workbook(path, query, record.version.content_sha256)
                if record.release
                else read_csv(path, query)
            )
            rows, total = select_rows(data, query)
        except TableQueryInput as exc:
            raise KnowledgeError(422, str(exc)) from exc
        except (
            *DeliveryFailure,
            OSError,
            ValueError,
            KeyError,
            TypeError,
            AttributeError,
            csv.Error,
            zipfile.BadZipFile,
            RuntimeError,
        ) as exc:
            raise KnowledgeError(409, UNAVAILABLE) from exc

        # Check current access again after reading and filtering immutable content.
        table = _table(self._current(target, record.input_sha256))
        scope = query.model_copy(
            update={
                "sheet": data.sheet,
                "header_row": data.header_row,
                "expected_sha256": None,
            }
        )
        result = TableResult(
            table=table,
            sheets=data.sheets,
            context=data.context,
            scope=scope,
            columns=data.columns,
            rows=rows,
            total=total,
            result_sha256="",
        )
        fixed = result.model_dump(mode="json", exclude={"table", "result_sha256"})
        fixed.update(target=str(target), input_sha256=table.input_sha256)
        result.result_sha256 = hashlib.sha256(
            json.dumps(
                fixed, ensure_ascii=False, sort_keys=True, separators=(",", ":")
            ).encode()
        ).hexdigest()
        if query.expected_sha256 and query.expected_sha256 != result.result_sha256:
            raise KnowledgeError(409, "固定查询摘要不匹配，请重新核对版本和查询条件。")
        return result


def _row_values(row: TableRow, columns: list[str]) -> list[str | None]:
    return [row.cells[key].value if key in row.cells else None for key in columns]


def csv_bytes(result: TableResult) -> bytes:
    buffer = io.StringIO(newline="")
    writer = csv.writer(buffer)
    writer.writerow(["工作表", "源行", *(column.label for column in result.columns)])
    columns = [column.key for column in result.columns]
    for row in result.rows:
        writer.writerow(
            [result.scope.sheet, row.source_row, *_row_values(row, columns)]
        )
    return buffer.getvalue().encode("utf-8-sig")
