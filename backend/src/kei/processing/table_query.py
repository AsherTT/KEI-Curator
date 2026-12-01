"""Read versioned CSV bytes and M3's reviewed XLSX workbook evidence."""

import csv
import io
import json
import re
import zipfile
from collections.abc import Iterable, Iterator
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation
from pathlib import Path
from typing import Any

from kei.contracts.table_query import (
    TableCell,
    TableColumn,
    TableContext,
    TableFilter,
    TableQuery,
    TableRow,
)
from kei.processing.tables import TABLE_OUTPUT_LIMIT


class TableQueryInput(ValueError):
    """The selected worksheet, header or filter is invalid for this table."""


@dataclass(frozen=True)
class TableData:
    columns: list[TableColumn]
    rows: Iterable[TableRow]
    header_row: int
    sheet: str | None
    sheets: list[str]
    context: TableContext


def _column_key(number: int) -> str:
    key = ""
    while number:
        number, suffix = divmod(number - 1, 26)
        key = chr(ord("A") + suffix) + key
    return key


def read_csv(path: Path, query: TableQuery) -> TableData:
    if query.sheet is not None or query.header_row not in (None, 1):
        raise TableQueryInput("CSV 使用第 1 行作为表头，没有工作表选项。")
    records = csv.reader(
        io.StringIO(path.read_bytes().decode("utf-8-sig"), newline=""), strict=True
    )
    header = next(records, [])
    if not header:
        raise ValueError("CSV header is missing")
    columns = [
        TableColumn(key=_column_key(number), label=value)
        for number, value in enumerate(header, 1)
    ]

    def rows() -> Iterator[TableRow]:
        previous_line = records.line_num
        for values in records:
            row = previous_line + 1
            previous_line = records.line_num
            if not values:
                continue
            if len(values) != len(columns):
                raise ValueError("CSV columns differ from the published header")
            yield TableRow(
                source_row=row,
                cells={
                    column.key: TableCell(kind="string", value=value)
                    for column, value in zip(columns, values, strict=True)
                    if value != ""
                },
            )

    return TableData(columns, rows(), 1, None, [], TableContext())


def _xlsx_cell(cell: dict[str, Any]) -> TableCell:
    cached = cell["cached"]
    if cached["status"] == "missing":
        return TableCell(kind="missing_cache", value=None, address=cell["address"])
    from_cache = cached["status"] == "present"
    decoded = cached["decoded"] if from_cache else cell["decoded"]
    kind = decoded["kind"]
    raw_value = cell["raw"]["value"]
    value = decoded["value"]
    if kind == "boolean":
        if not isinstance(value, bool):
            raise ValueError("Invalid workbook boolean")
        value = "true" if value else "false"
    elif kind in ("integer", "number") and isinstance(raw_value, str):
        value = raw_value
    return TableCell(
        kind=kind,
        value=value,
        address=cell["address"],
        raw_value=raw_value,
        from_cache=from_cache,
    )


def read_workbook(path: Path, query: TableQuery, source_sha256: str) -> TableData:
    with zipfile.ZipFile(path) as package:
        evidence = package.getinfo("artifacts/workbook.json")
        if evidence.file_size > TABLE_OUTPUT_LIMIT:
            raise ValueError("Workbook evidence exceeds the processing budget")
        workbook = json.loads(package.read(evidence))
    if (
        workbook["schema_version"] != "m3-xlsx-workbook-1"
        or workbook["source"]["sha256"] != source_sha256
    ):
        raise ValueError("Workbook evidence does not match its source version")
    sheets = {
        sheet["name"]: sheet
        for sheet in workbook["sheets"]
        if sheet["state"] == "visible"
    }
    if not sheets:
        raise TableQueryInput("该发布没有可查询的可见工作表。")
    name = query.sheet or next(iter(sheets))
    if name not in sheets:
        raise TableQueryInput("该固定发布没有这个可见工作表。")
    sheet = sheets[name]
    rows: dict[int, dict[str, TableCell]] = {}
    for cell in sheet["cells"]:
        location = re.fullmatch(r"([A-Z]{1,3})([1-9]\d*)", cell["address"])
        if location is None:
            raise ValueError("Invalid workbook cell address")
        column, line = location.groups()
        rows.setdefault(int(line), {})[column] = _xlsx_cell(cell)
    header_row = query.header_row or min(
        (
            line
            for line, cells in rows.items()
            if any(cell.value is not None for cell in cells.values())
        ),
        default=1,
    )
    if query.header_row is not None and rows and header_row not in rows:
        raise TableQueryInput("所选表头行没有保存的单元格。")
    header = rows.get(header_row, {})
    keys = sorted(
        {key for line, cells in rows.items() if line >= header_row for key in cells},
        key=lambda key: (len(key), key),
    )
    columns = [
        TableColumn(
            key=key, label=(header[key].value if key in header else None) or f"{key} 列"
        )
        for key in keys
    ]
    return TableData(
        columns,
        (
            TableRow(source_row=line, cells=rows[line])
            for line in sorted(rows)
            if line > header_row
        ),
        header_row,
        name,
        list(sheets),
        TableContext.model_validate(sheet["context"]),
    )


def _matches(cell: TableCell | None, predicate: TableFilter) -> bool:
    if predicate.operator == "missing":
        return cell is None or cell.value is None
    if cell is None or cell.value is None or predicate.value is None:
        return False
    if cell.kind in ("integer", "number"):
        try:
            return Decimal(cell.value) == Decimal(predicate.value)
        except InvalidOperation:
            return False
    return cell.value == predicate.value


def select_rows(data: TableData, query: TableQuery) -> tuple[list[TableRow], int]:
    keys = {column.key for column in data.columns}
    if any(item.column not in keys for item in query.filters):
        raise TableQueryInput("筛选列不属于当前表头。")
    rows: list[TableRow] = []
    total = 0
    for row in data.rows:
        if all(_matches(row.cells.get(item.column), item) for item in query.filters):
            if query.offset <= total < query.offset + query.limit:
                rows.append(row)
            total += 1
    return rows, total
