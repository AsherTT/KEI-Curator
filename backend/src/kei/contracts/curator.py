"""Structured requirements and evidence shared by the two Curator clients."""

from datetime import date, datetime
from typing import Annotated, Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, StringConstraints, model_validator

from kei.contracts.catalog import InputModel
from kei.contracts.dataset_query import DatasetResult
from kei.contracts.knowledge import CitationRead
from kei.contracts.subscriptions import SubscriptionTarget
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
TaskStatus = ResultStatus | Literal["processing", "failed", "cancelled"]
AcquisitionSchedule = Literal["manual", "daily"]
ProposalDigest = Annotated[str, Field(pattern=r"^[a-f0-9]{64}$")]
CandidateID = Annotated[str, Field(min_length=1, max_length=100)]
AcquisitionPhase = Literal[
    "awaiting_admission",
    "source_admitted",
    "queued_check",
    "checking",
    "check_failed",
    "discovered",
    "acquiring",
    "acquisition_failed",
    "pending_quality_review",
    "quality_blocked",
    "published_deliverable",
    "cancelled",
]
TurnAction = Literal["message", "admit", "acquire", "cancel"]
TurnStatus = TaskStatus | AcquisitionPhase


class CuratorTurn(BaseModel):
    step_id: UUID
    action: TurnAction
    text: str
    status: TurnStatus
    summary: str | None = None
    created_at: datetime


class InvestigationCandidate(BaseModel):
    candidate_id: CandidateID
    title: str
    publisher: str
    connector_kind: Literal["official_http", "huggingface", "roboflow", "registered"]
    origin_url: str | None = None
    target: SubscriptionTarget | None = None
    registered_source_id: UUID | None = None
    coverage: str
    license_name: str | None = None
    license_status: Literal["verified", "unverified", "blocked"]
    freshness: str
    quality_risks: list[str] = Field(default_factory=list)
    cost: str
    recommended: bool = False
    gaps: list[str] = Field(default_factory=list)
    blocking_reasons: list[str] = Field(default_factory=list)
    upstream_revision: str | None = None


class InvestigationResult(BaseModel):
    proposal_sha256: ProposalDigest
    candidates: list[InvestigationCandidate]
    summary: str


class CuratorCandidateAction(InputModel):
    step_id: UUID
    candidate_id: CandidateID
    proposal_sha256: ProposalDigest


class CuratorAdmitRequest(CuratorCandidateAction):
    license_name: str = Field(min_length=1, max_length=200)
    usage_notes: str | None = Field(default=None, max_length=2000)


class CuratorAcquireRequest(CuratorCandidateAction):
    schedule: AcquisitionSchedule = "manual"


class AcquisitionProgress(BaseModel):
    phase: AcquisitionPhase
    status_detail: str
    blocked_reason: str | None = None
    candidate_id: CandidateID | None = None
    proposal_sha256: ProposalDigest | None = None
    admitted_source_id: UUID | None = None
    asset_id: UUID | None = None
    subscription_id: UUID | None = None
    check_id: UUID | None = None
    check_attempt_id: UUID | None = None
    acquisition_task_id: UUID | None = None
    acquisition_attempt_id: UUID | None = None
    asset_version_id: UUID | None = None
    processing_run_id: UUID | None = None
    processing_attempt_id: UUID | None = None
    review_id: UUID | None = None
    derived_release_id: UUID | None = None
    publication_event_id: int | None = None
    schedule: AcquisitionSchedule | None = None
    cancelled_at: datetime | None = None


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
    status: TaskStatus
    remaining_turns: int
    remaining_model_calls: int
    result: CuratorResult | None = None
    reason: str | None = None
    usage: ModelUsage | None = None
    evidence_url: str | None = None
    need: DataNeed = Field(default_factory=DataNeed)
    turns: list[CuratorTurn] = Field(default_factory=list)
    investigation: InvestigationResult | None = None
    acquisition: AcquisitionProgress | None = None
