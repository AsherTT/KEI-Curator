"""Resolve bounded requirements against the existing M5 delivery services."""

import re
from collections.abc import Callable, Sequence
from datetime import date, datetime
from uuid import UUID

from kei.contracts.curator import (
    CuratorResult,
    DataNeed,
    DatasetEvidence,
    DocumentEvidence,
    Evidence,
    TableEvidence,
)
from kei.contracts.dataset_query import DatasetQuery, PublishedDataset
from kei.contracts.table_query import (
    PublishedTable,
    TableFilter,
    TableQuery,
    TableResult,
)
from kei.modules.dataset_query import DatasetQueries
from kei.modules.knowledge import Knowledge, KnowledgeError
from kei.modules.table_query import TableQueries

_PAGE = 12
_MONTH_COLUMNS = frozenset(("month", "period", "月份", "年月", "期间", "统计月份"))


def _matches(query: str, *labels: str) -> bool:
    haystack = " ".join(labels).casefold()
    terms = re.split(r"[\s,，、；;]+", query.casefold())
    return all(term in haystack for term in terms)


def _published_since(value: datetime, cutoff: date | None) -> bool:
    return cutoff is None or value.date() >= cutoff


def _missing_evidence(*gaps: str) -> CuratorResult:
    return CuratorResult(status="no_results", gaps=list(gaps))


def _resolved(evidence: list[Evidence], gaps: list[str]) -> CuratorResult:
    return CuratorResult(
        status="partial" if gaps else "satisfied", evidence=evidence, gaps=gaps
    )


def _target[T: (PublishedTable, PublishedDataset)](
    records: Sequence[T],
) -> T | CuratorResult:
    if not records:
        return _missing_evidence("当前发布中没有与本次范围匹配的版本。")
    if len(records) > 1:
        names = "、".join(row.title for row in records[:5])
        return CuratorResult(
            status="needs_clarification",
            missing=["target"],
            question=f"找到多个发布对象：{names}。请指定资产或固定版本。",
        )
    return records[0]


def _month_table(
    result: TableResult, month: str, tables: TableQueries
) -> TableResult | None:
    choices = [
        col.key
        for col in result.columns
        if col.label.strip().casefold() in _MONTH_COLUMNS
    ]
    if not choices and result.context.declared.get("period", "").strip() == month:
        return result
    if len(choices) != 1:
        return None
    return tables.query(
        result.table.id,
        result.scope.model_copy(
            update={
                "filters": [
                    *result.scope.filters,
                    TableFilter(column=choices[0], operator="equals", value=month),
                ],
            }
        ),
    )


class CuratorEvidence:
    def __init__(
        self, knowledge: Knowledge, tables: TableQueries, datasets: DatasetQueries
    ) -> None:
        self.knowledge = knowledge
        self.tables = tables
        self.datasets = datasets

    def resolve(
        self,
        need: DataNeed,
        checkpoint: Callable[[], None] | None = None,
        *,
        publication: UUID | None = None,
    ) -> CuratorResult:
        # It takes explicit, separately enforced permission to release data externally.
        if need.purpose == "external":
            return CuratorResult(
                status="needs_authorization",
                gaps=["对外交付需要先核对用途授权。"],
            )
        missing = [
            key
            for key, value in (
                ("kind", need.kind),
                ("query", need.query or need.target),
                ("purpose", need.purpose),
                (
                    "month",
                    need.kind != "table" or not need.month_required or need.month,
                ),
            )
            if not value
        ]
        if missing:
            labels = {
                "kind": "数据类型",
                "query": "主题或固定版本",
                "purpose": "用途",
                "month": "要查询的月份（例如 2026-08）",
            }
            return CuratorResult(
                status="needs_clarification",
                missing=missing,
                question="请补充" + "、".join(labels[key] for key in missing) + "。",
            )
        try:
            if need.kind == "document":
                result = self._documents(need, checkpoint, publication)
            elif need.kind == "table":
                result = self._table(need, checkpoint, publication)
            else:
                result = self._dataset(need, checkpoint, publication)
        except KnowledgeError as exc:
            if exc.status not in (404, 409):
                raise
            return _missing_evidence("该固定发布、来源许可或内容完整性当前不可用。")
        if result.evidence and need.quality_requirements:
            return _resolved(
                result.evidence,
                [
                    *result.gaps,
                    "质量证据尚未核实：" + "、".join(need.quality_requirements) + "。",
                ],
            )
        return result

    def revalidate(self, result: CuratorResult) -> CuratorResult:
        available = []
        for item in result.evidence:
            try:
                if self._reopen(item) == item:
                    available.append(item)
            except KnowledgeError as exc:
                if exc.status not in (404, 409):
                    raise
        if len(available) == len(result.evidence):
            return result
        gaps = [*result.gaps, "部分或全部固定证据已失去访问条件。"]
        return _resolved(available, gaps) if available else _missing_evidence(*gaps)

    def _reopen(self, item: Evidence) -> Evidence:
        if isinstance(item, DocumentEvidence):
            citation = self.knowledge.citation(item.citation.id)
            if (
                citation.version_id != item.citation.version_id
                or citation.input_sha256 != item.citation.input_sha256
            ):
                raise KnowledgeError(409, "固定引用的版本或摘要已变化。")
            return DocumentEvidence(citation=citation)
        if isinstance(item, TableEvidence):
            result = self.tables.query(
                item.result.table.id,
                item.result.scope.model_copy(
                    update={
                        "expected_sha256": item.result.result_sha256,
                    }
                ),
            )
            return TableEvidence(result=result, missing_rows=item.missing_rows)
        scope = DatasetQuery(
            category=item.result.scope.category,
            split=item.result.scope.split,
            offset=item.result.offset,
            limit=item.result.limit,
            expected_sha256=item.result.result_sha256,
        )
        return DatasetEvidence(
            result=self.datasets.query(item.result.dataset.id, scope)
        )

    def _documents(
        self,
        need: DataNeed,
        checkpoint: Callable[[], None] | None,
        publication: UUID | None,
    ) -> CuratorResult:
        if need.target and publication is None:
            records = [self.knowledge.citation(need.target)]
        else:
            records = self.knowledge.search(
                need.query, limit=8, checkpoint=checkpoint, target=publication
            ).results
        matches = [
            record
            for record in records
            if _published_since(record.published_at, need.published_since)
            and (not need.month or need.month in record.excerpt)
        ]
        if not matches:
            return _missing_evidence("当前发布的文档引用中没有可核对的匹配位置。")
        gaps = ["引用提及该月份，完整时期覆盖需要另行核对。"] if need.month else []
        if need.columns or need.filters or need.category or need.split:
            gaps.append("文档引用不能证明所需的结构字段或标注范围。")
        return _resolved([DocumentEvidence(citation=item) for item in matches], gaps)

    def _table(
        self,
        need: DataNeed,
        checkpoint: Callable[[], None] | None,
        publication: UUID | None,
    ) -> CuratorResult:
        scope = TableQuery(filters=need.filters, limit=_PAGE)
        if target := publication or need.target:
            result = self.tables.query(target, scope)
            if not _published_since(result.table.published_at, need.published_since):
                return _missing_evidence("该固定表格未达到要求的发布时间。")
        else:
            match = _target(
                [
                    row
                    for row in self.tables.list(checkpoint=checkpoint)
                    if _matches(need.query, row.title, row.filename, row.format)
                    and _published_since(row.published_at, need.published_since)
                ]
            )
            if isinstance(match, CuratorResult):
                return match
            if checkpoint:
                checkpoint()
            result = self.tables.query(match.id, scope)
        if need.month:
            if checkpoint:
                checkpoint()
            selected = _month_table(result, need.month, self.tables)
            if selected is None:
                return _missing_evidence("当前表格的可复核证据无法确认所需月份。")
            result = selected
        if not result.rows:
            return _missing_evidence("该固定表格在所需范围内没有源行。")
        columns: dict[str, list[str]] = {}
        for col in result.columns:
            columns.setdefault(col.label.casefold(), []).append(col.key)
        absent = [label for label in need.columns if label.casefold() not in columns]
        ambiguous = [
            label
            for label in need.columns
            if len(columns.get(label.casefold(), [])) > 1
        ]
        required = [
            columns[label.casefold()][0]
            for label in need.columns
            if label not in absent and label not in ambiguous
        ]
        missing_rows = [
            row.source_row
            for row in result.rows
            if any(
                key not in row.cells or not (row.cells[key].value or "").strip()
                for key in required
            )
        ]
        gaps = []
        if absent:
            gaps.append("缺少字段：" + "、".join(absent) + "。")
        if ambiguous:
            gaps.append("字段名称重复，需要明确源列：" + "、".join(ambiguous) + "。")
        if missing_rows:
            gaps.append("所返页的必需字段存在空值，缺失源行已列明。")
        if result.total > len(result.rows):
            gaps.append("当前固定查询页只覆盖部分匹配源行。")
        if need.category or need.split:
            gaps.append("表格查询无法确认标注类别或划分。")
        return _resolved(
            [TableEvidence(result=result, missing_rows=missing_rows)], gaps
        )

    def _dataset(
        self,
        need: DataNeed,
        checkpoint: Callable[[], None] | None,
        publication: UUID | None,
    ) -> CuratorResult:
        if need.month:
            return _missing_evidence("已发布标注的固定范围缺少可验证的采集月份。")
        scope = DatasetQuery(category=need.category, split=need.split, limit=_PAGE)
        if target := publication or need.target:
            result = self.datasets.query(target, scope)
            if not _published_since(result.dataset.published_at, need.published_since):
                return _missing_evidence("该固定标注发布未达到要求的发布时间。")
        else:
            match = _target(
                [
                    row
                    for row in self.datasets.list(checkpoint=checkpoint)
                    if _matches(need.query, row.title, row.format, *row.categories)
                    and _published_since(row.published_at, need.published_since)
                ]
            )
            if isinstance(match, CuratorResult):
                return match
            if checkpoint:
                checkpoint()
            result = self.datasets.query(match.id, scope)
        if not result.members:
            return _missing_evidence("该固定标注发布在所需类别与划分下没有成员。")
        gaps = (
            ["标注筛选无法确认要求的表格字段。"] if need.columns or need.filters else []
        )
        return _resolved([DatasetEvidence(result=result)], gaps)
