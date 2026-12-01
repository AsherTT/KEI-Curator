"""Structured requirements and evidence shared by the two Curator clients."""

from datetime import date
from typing import Annotated, Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, StringConstraints, model_validator

from kei.contracts.dataset_query import DatasetResult
from kei.contracts.knowledge import CitationRead
from kei.contracts.table_query import TableFilter, TableResult

DataKind = Literal["document", "table", "dataset"]
Purpose = Literal["internal", "external"]
SearchTerm = Annotated[str, StringConstraints(strip_whitespace=True, max_length=160)]
ColumnName = Annotated[
    str, StringConstraints(strip_whitespace=True, min_length=1, max_length=100)
]


class DataNeed(BaseModel):
    model_config = ConfigDict(extra="forbid")

    kind: DataKind | None = None
    query: SearchTerm = ""
    purpose: Purpose | None = None
    month: str | None = Field(default=None, pattern=r"^\d{4}-(0[1-9]|1[0-2])$")
    month_required: bool = False
    published_since: date | None = None
    columns: list[ColumnName] = Field(default_factory=list, max_length=8)
    filters: list[TableFilter] = Field(default_factory=list, max_length=7)
    category: ColumnName | None = None
    split: ColumnName | None = None
    target: UUID | None = None
    quality_requirements: list[ColumnName] = Field(default_factory=list, max_length=6)


class DocumentEvidence(BaseModel):
    kind: Literal["document"] = "document"
    citation: CitationRead


class TableEvidence(BaseModel):
    kind: Literal["table"] = "table"
    result: TableResult
    missing_rows: list[int] = Field(default_factory=list)


class DatasetEvidence(BaseModel):
    kind: Literal["dataset"] = "dataset"
    result: DatasetResult


Evidence = Annotated[
    DocumentEvidence | TableEvidence | DatasetEvidence, Field(discriminator="kind")
]


ResultStatus = Literal[
    "satisfied", "partial", "needs_clarification", "needs_authorization", "no_results"
]


class CuratorResult(BaseModel):
    status: ResultStatus
    evidence: list[Evidence] = Field(default_factory=list)
    missing: list[str] = Field(default_factory=list)
    gaps: list[str] = Field(default_factory=list)
    question: str | None = None


class CuratorRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    step_id: UUID
    task_id: UUID | None = None
    message: (
        Annotated[
            str, StringConstraints(strip_whitespace=True, min_length=1, max_length=2000)
        ]
        | None
    ) = None
    requirements: DataNeed | None = None

    @model_validator(mode="after")
    def check_request(self) -> "CuratorRequest":
        if (self.message is None) == (self.requirements is None):
            raise ValueError("请提交一条消息或一组明确约束。")
        return self


class ModelUsage(BaseModel):
    model: str
    elapsed_ms: int = Field(ge=0)
    prompt_tokens: int | None = Field(default=None, ge=0)
    completion_tokens: int | None = Field(default=None, ge=0)


class CuratorTask(BaseModel):
    id: UUID
    step_id: UUID
    status: ResultStatus | Literal["processing", "failed", "cancelled"]
    remaining_turns: int
    remaining_model_calls: int
    result: CuratorResult | None = None
    reason: str | None = None
    usage: ModelUsage | None = None
    evidence_url: str | None = None
