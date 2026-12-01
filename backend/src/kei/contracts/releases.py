"""人工核对、派生交付和撤回的显式本地契约。"""

from datetime import datetime
from typing import Any, Literal
from uuid import UUID

from pydantic import BaseModel, Field

from kei.contracts.catalog import InputModel


class ReviewScope(InputModel):
    artifact_id: UUID | None = None
    locator: dict[str, Any] = Field(min_length=1, max_length=20)
    note: str = Field(min_length=1, max_length=2000)


class ReviewRequest(InputModel):
    expected_evidence_sha256: str = Field(pattern=r"^[0-9a-f]{64}$")
    decision: Literal["approved", "rejected"]
    reviewer: str = Field(min_length=1, max_length=200)
    scope: list[ReviewScope] = Field(min_length=1, max_length=100)
    confirmed_items: list[str] = Field(default_factory=list, max_length=5000)
    note: str = Field(min_length=1, max_length=2000)


class PublishRequest(InputModel):
    review_id: UUID
    expected_evidence_sha256: str = Field(pattern=r"^[0-9a-f]{64}$")


class ReviewRead(BaseModel):
    id: UUID
    attempt_id: UUID
    revision: int
    decision: Literal["approved", "rejected"]
    reviewer: str
    scope: list[ReviewScope]
    confirmed_items: list[str]
    note: str
    policy_version: str
    evidence_sha256: str
    created_at: datetime


class ReleaseRead(BaseModel):
    id: UUID
    attempt_id: UUID
    run_id: UUID
    version_id: UUID
    review_id: UUID
    manifest_sha256: str
    zip_sha256: str
    zip_byte_size: int
    published_at: datetime
    withdrawn_at: datetime | None
    withdrawal_reason: str | None
    download_allowed: bool
    blocked_reasons: list[str]


class ReviewRequirement(BaseModel):
    id: str
    detail: str
    location: dict[str, Any]


class AttemptReleaseState(BaseModel):
    attempt_id: UUID
    evidence_sha256: str
    evidence: dict[str, Any]
    automatic_status: Literal["passed", "blocked"]
    blockers: list[str]
    requirements: list[ReviewRequirement]
    reviews: list[ReviewRead]
    release: ReleaseRead | None


class ReviewTodo(BaseModel):
    asset_id: UUID
    asset_name: str
    version_id: UUID
    run_id: UUID
    attempt_id: UUID
    action: Literal["review", "publish"]


class RunReleaseState(BaseModel):
    run_id: UUID
    attempts: list[AttemptReleaseState]
