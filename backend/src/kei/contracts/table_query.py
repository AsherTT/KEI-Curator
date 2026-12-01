"""Contracts for querying a fixed, published table."""

from datetime import datetime
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, model_validator

from kei.contracts.catalog import QualityReport

TableFormat = Literal["csv", "xlsx"]
CellKind = Literal[
    "string",
    "integer",
    "number",
    "boolean",
    "datetime",
    "date",
    "time",
    "duration",
    "error",
    "null",
    "missing_cache",
]
ContextField = Literal["unit", "period"]


class PublishedTable(BaseModel):
    id: UUID
    asset_id: UUID
    title: str
    filename: str
    format: TableFormat
    version_id: UUID
    version_number: int
    derived_release_id: UUID | None
    derived_review_id: UUID | None
    input_sha256: str
    published_at: datetime
    source_id: UUID
    source_name: str
    license_name: str
    usage_notes: str | None
    original_quality: QualityReport


class TableFilter(BaseModel):
    model_config = ConfigDict(extra="forbid")

    column: str = Field(pattern=r"^[A-Z]{1,8}$")
    operator: Literal["equals", "missing"]
    value: str | None = Field(default=None, max_length=1000)

    @model_validator(mode="after")
    def check_value(self) -> "TableFilter":
        if (self.operator == "equals") != (self.value is not None):
            raise ValueError("等值筛选须提供值，缺失筛选只需指定列。")
        return self


class TableQuery(BaseModel):
    model_config = ConfigDict(extra="forbid")

    sheet: str | None = Field(default=None, min_length=1, max_length=31)
    header_row: int | None = Field(default=None, strict=True, ge=1, le=1_048_576)
    filters: list[TableFilter] = Field(default_factory=list, max_length=8)
    offset: int = Field(default=0, strict=True, ge=0)
    limit: int = Field(default=25, strict=True, ge=1, le=100)
    expected_sha256: str | None = Field(default=None, pattern=r"^[a-f0-9]{64}$")


class TableColumn(BaseModel):
    key: str
    label: str


class TableCell(BaseModel):
    kind: CellKind
    value: str | None
    address: str | None = None
    raw_value: str | None = None
    from_cache: bool = False


class TableRow(BaseModel):
    source_row: int
    cells: dict[str, TableCell]


class TableContextHint(BaseModel):
    cell: str
    value_cell: str
    label: str
    value: str | None


class TableContext(BaseModel):
    declared: dict[ContextField, str] = Field(default_factory=dict)
    candidates: dict[ContextField, list[TableContextHint]] = Field(default_factory=dict)


class TableResult(BaseModel):
    table: PublishedTable
    sheets: list[str]
    context: TableContext
    scope: TableQuery
    columns: list[TableColumn]
    rows: list[TableRow]
    total: int
    result_sha256: str
