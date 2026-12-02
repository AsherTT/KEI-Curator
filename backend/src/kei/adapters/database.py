from datetime import UTC, datetime
from typing import Any
from uuid import UUID, uuid4

from sqlalchemy import (
    BigInteger,
    Boolean,
    CheckConstraint,
    DateTime,
    ForeignKey,
    Index,
    Integer,
    String,
    Text,
    UniqueConstraint,
    text,
)
from sqlalchemy.dialects.postgresql import ARRAY, JSONB
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


def utc_now() -> datetime:
    return datetime.now(UTC)


class Base(DeclarativeBase):
    pass


class CuratorTaskRecord(Base):
    __tablename__ = "curator_tasks"
    __table_args__ = (
        UniqueConstraint("project", "caller", "first_step", name="uq_curator_start"),
    )

    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    project: Mapped[str] = mapped_column(String(80))
    caller: Mapped[str] = mapped_column(String(96))
    first_step: Mapped[UUID]
    step_id: Mapped[UUID]
    submissions: Mapped[dict[str, str]] = mapped_column(JSONB)
    model_calls: Mapped[int] = mapped_column(Integer)
    deadline: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    state: Mapped[str] = mapped_column(String(16))
    need: Mapped[dict[str, Any]] = mapped_column(JSONB)
    result: Mapped[dict[str, Any] | None] = mapped_column(JSONB)
    reason: Mapped[str | None] = mapped_column(Text)
    usage: Mapped[dict[str, Any] | None] = mapped_column(JSONB)
    turns: Mapped[list[dict[str, Any]]] = mapped_column(
        JSONB, server_default=text("'[]'::jsonb")
    )
    investigation: Mapped[dict[str, Any] | None] = mapped_column(
        JSONB(none_as_null=True)
    )
    acquisition: Mapped[dict[str, Any] | None] = mapped_column(JSONB(none_as_null=True))


class Source(Base):
    __tablename__ = "sources"
    __table_args__ = (
        CheckConstraint(
            "NOT approved_for_use OR license_name IS NOT NULL",
            name="source_approval_requires_license",
        ),
    )
    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    name: Mapped[str] = mapped_column(String(200))
    origin_url: Mapped[str | None] = mapped_column(Text)
    license_name: Mapped[str | None] = mapped_column(String(200))
    usage_notes: Mapped[str | None] = mapped_column(Text)
    approved_for_use: Mapped[bool] = mapped_column(Boolean, default=False)
    acquisition_retry_not_before: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True)
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utc_now
    )


class Asset(Base):
    __tablename__ = "assets"
    __table_args__ = (
        CheckConstraint("kind IN ('text','table','image')", name="asset_kind"),
    )
    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    source_id: Mapped[UUID] = mapped_column(ForeignKey("sources.id"), index=True)
    name: Mapped[str] = mapped_column(String(200))
    kind: Mapped[str] = mapped_column(String(20))
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utc_now
    )


class AssetVersion(Base):
    __tablename__ = "asset_versions"
    __table_args__ = (
        UniqueConstraint("asset_id", "number", name="uq_version_number"),
        UniqueConstraint("asset_id", "idempotency_key", name="uq_version_idempotency"),
        CheckConstraint("number > 0 AND byte_size >= 0", name="version_size_number"),
        CheckConstraint("quality_status IN ('passed','failed')", name="quality_status"),
    )
    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    asset_id: Mapped[UUID] = mapped_column(ForeignKey("assets.id"))
    number: Mapped[int] = mapped_column(Integer)
    idempotency_key: Mapped[str] = mapped_column(String(128))
    request_digest: Mapped[str] = mapped_column(String(64))
    content_sha256: Mapped[str] = mapped_column(String(64))
    byte_size: Mapped[int] = mapped_column(BigInteger)
    original_filename: Mapped[str] = mapped_column(String(255))
    media_type: Mapped[str] = mapped_column(String(100))
    upstream_version: Mapped[str | None] = mapped_column(String(200))
    source_published_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True)
    )
    acquired_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utc_now
    )
    quality_status: Mapped[str] = mapped_column(String(20))
    quality_report: Mapped[dict[str, Any]] = mapped_column(JSONB)


class PublicationEvent(Base):
    __tablename__ = "publication_events"
    __table_args__ = (
        CheckConstraint(
            "action IN ('published','withdrawn')", name="publication_action"
        ),
    )
    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    version_id: Mapped[UUID] = mapped_column(
        ForeignKey("asset_versions.id"), index=True
    )
    action: Mapped[str] = mapped_column(String(20))
    license_name: Mapped[str | None] = mapped_column(String(200))
    reason: Mapped[str | None] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utc_now
    )


class ProcessingRun(Base):
    __tablename__ = "processing_runs"
    __table_args__ = (
        UniqueConstraint(
            "version_id", "idempotency_key", name="uq_processing_run_idempotency"
        ),
        CheckConstraint("input_byte_size >= 0", name="processing_run_input_size"),
    )
    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    version_id: Mapped[UUID] = mapped_column(
        ForeignKey("asset_versions.id"), index=True
    )
    idempotency_key: Mapped[str] = mapped_column(String(128))
    request_digest: Mapped[str] = mapped_column(String(64))
    input_sha256: Mapped[str] = mapped_column(String(64))
    input_byte_size: Mapped[int] = mapped_column(BigInteger)
    processor_name: Mapped[str] = mapped_column(String(80))
    processor_version: Mapped[str] = mapped_column(String(40))
    rule_version: Mapped[str] = mapped_column(String(40))
    model_name: Mapped[str | None] = mapped_column(String(200))
    model_revision: Mapped[str | None] = mapped_column(String(200))
    config: Mapped[dict[str, Any]] = mapped_column(JSONB)
    config_sha256: Mapped[str] = mapped_column(String(64))
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utc_now
    )


class ProcessingAttempt(Base):
    __tablename__ = "processing_attempts"
    __table_args__ = (
        UniqueConstraint("run_id", "number", name="uq_processing_attempt_number"),
        CheckConstraint("number > 0", name="processing_attempt_number"),
        CheckConstraint(
            "status IN ('queued','running','succeeded','failed','interrupted')",
            name="processing_attempt_status",
        ),
    )
    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    run_id: Mapped[UUID] = mapped_column(ForeignKey("processing_runs.id"), index=True)
    number: Mapped[int] = mapped_column(Integer)
    status: Mapped[str] = mapped_column(String(20))
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utc_now
    )
    started_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    finished_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    error_code: Mapped[str | None] = mapped_column(String(80))
    error_message: Mapped[str | None] = mapped_column(Text)
    quality_report: Mapped[dict[str, Any]] = mapped_column(JSONB, default=dict)
    resources: Mapped[dict[str, Any]] = mapped_column(JSONB, default=dict)


class ProcessingArtifact(Base):
    __tablename__ = "processing_artifacts"
    __table_args__ = (
        UniqueConstraint("attempt_id", "name", name="uq_processing_artifact_name"),
        CheckConstraint("byte_size >= 0", name="processing_artifact_size"),
    )
    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    attempt_id: Mapped[UUID] = mapped_column(
        ForeignKey("processing_attempts.id"), index=True
    )
    name: Mapped[str] = mapped_column(String(100))
    kind: Mapped[str] = mapped_column(String(50))
    content_sha256: Mapped[str] = mapped_column(String(64))
    byte_size: Mapped[int] = mapped_column(BigInteger)
    media_type: Mapped[str] = mapped_column(String(100))
    source_locator: Mapped[dict[str, Any]] = mapped_column(JSONB)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utc_now
    )


class ProcessingReview(Base):
    __tablename__ = "processing_reviews"
    __table_args__ = (
        UniqueConstraint("attempt_id", "revision", name="uq_review_revision"),
        UniqueConstraint("attempt_id", "idempotency_key", name="uq_review_key"),
        CheckConstraint("revision > 0", name="review_revision"),
        CheckConstraint("decision IN ('approved','rejected')", name="review_decision"),
    )
    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    attempt_id: Mapped[UUID] = mapped_column(
        ForeignKey("processing_attempts.id"), index=True
    )
    revision: Mapped[int] = mapped_column(Integer)
    idempotency_key: Mapped[str] = mapped_column(String(128))
    request_digest: Mapped[str] = mapped_column(String(64))
    decision: Mapped[str] = mapped_column(String(20))
    reviewer: Mapped[str] = mapped_column(String(200))
    note: Mapped[str] = mapped_column(Text)
    scope: Mapped[list[dict[str, Any]]] = mapped_column(JSONB)
    confirmed_items: Mapped[list[str]] = mapped_column(JSONB)
    policy_version: Mapped[str] = mapped_column(String(40))
    evidence_sha256: Mapped[str] = mapped_column(String(64))
    evidence: Mapped[dict[str, Any]] = mapped_column(JSONB)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utc_now
    )


class DerivedRelease(Base):
    __tablename__ = "derived_releases"
    __table_args__ = (
        UniqueConstraint("attempt_id", name="uq_release_attempt"),
        UniqueConstraint("review_id", name="uq_release_review"),
        CheckConstraint("zip_byte_size >= 0", name="release_zip_size"),
        CheckConstraint(
            "(withdrawn_at IS NULL AND withdrawal_reason IS NULL) OR "
            "(withdrawn_at IS NOT NULL AND withdrawal_reason IS NOT NULL "
            "AND length(trim(withdrawal_reason)) > 0)",
            name="release_withdrawal",
        ),
    )
    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    attempt_id: Mapped[UUID] = mapped_column(
        ForeignKey("processing_attempts.id"), index=True
    )
    review_id: Mapped[UUID] = mapped_column(ForeignKey("processing_reviews.id"))
    idempotency_key: Mapped[str] = mapped_column(String(128))
    request_digest: Mapped[str] = mapped_column(String(64))
    manifest: Mapped[dict[str, Any]] = mapped_column(JSONB)
    manifest_sha256: Mapped[str] = mapped_column(String(64))
    zip_sha256: Mapped[str] = mapped_column(String(64))
    zip_byte_size: Mapped[int] = mapped_column(BigInteger)
    published_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utc_now
    )
    withdrawn_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    withdrawal_reason: Mapped[str | None] = mapped_column(Text)


class DocumentIndex(Base):
    __tablename__ = "document_index"
    __table_args__ = (CheckConstraint("slot = 1", name="document_index_singleton"),)

    slot: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=False)
    generation: Mapped[UUID] = mapped_column()
    indexer_version: Mapped[str] = mapped_column(String(40))
    built_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))


class DocumentCitation(Base):
    __tablename__ = "document_citations"
    __table_args__ = (
        Index("ix_document_citations_grams", "grams", postgresql_using="gin"),
        Index("ix_document_citations_target", "version_id", "release_id"),
    )

    id: Mapped[UUID] = mapped_column(primary_key=True)
    version_id: Mapped[UUID] = mapped_column(ForeignKey("asset_versions.id"))
    release_id: Mapped[UUID | None] = mapped_column(ForeignKey("derived_releases.id"))
    input_sha256: Mapped[str] = mapped_column(String(64))
    position: Mapped[int] = mapped_column(Integer)
    locator: Mapped[dict[str, Any]] = mapped_column(JSONB)
    excerpt: Mapped[str] = mapped_column(Text)
    searchable: Mapped[str] = mapped_column(Text)
    grams: Mapped[list[str]] = mapped_column(ARRAY(Text))


class Subscription(Base):
    __tablename__ = "subscriptions"
    __table_args__ = (
        UniqueConstraint(
            "source_id", "idempotency_key", name="uq_subscription_idempotency"
        ),
        UniqueConstraint("asset_id", "target_sha256", name="uq_subscription_target"),
        CheckConstraint("schedule IN ('manual','daily')", name="subscription_schedule"),
        CheckConstraint("timezone = 'Asia/Shanghai'", name="subscription_timezone"),
        CheckConstraint("checkpoint_revision >= 0", name="subscription_checkpoint"),
    )
    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    source_id: Mapped[UUID] = mapped_column(ForeignKey("sources.id"), index=True)
    asset_id: Mapped[UUID] = mapped_column(ForeignKey("assets.id"), index=True)
    name: Mapped[str] = mapped_column(String(200))
    idempotency_key: Mapped[str] = mapped_column(String(128))
    request_digest: Mapped[str] = mapped_column(String(64))
    target: Mapped[dict[str, Any]] = mapped_column(JSONB)
    target_sha256: Mapped[str] = mapped_column(String(64))
    schedule: Mapped[str] = mapped_column(String(20))
    timezone: Mapped[str] = mapped_column(String(40))
    enabled: Mapped[bool] = mapped_column(Boolean, default=True)
    checkpoint: Mapped[str | None] = mapped_column(Text)
    checkpoint_revision: Mapped[int] = mapped_column(Integer, default=0)
    last_checked_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utc_now
    )


class SubscriptionCheck(Base):
    __tablename__ = "subscription_checks"
    __table_args__ = (
        UniqueConstraint(
            "subscription_id",
            "idempotency_key",
            name="uq_subscription_check_idempotency",
        ),
        CheckConstraint(
            "checkpoint_revision >= 0", name="subscription_check_checkpoint"
        ),
        CheckConstraint(
            "outcome IS NULL OR outcome IN ('changed','unchanged')",
            name="subscription_check_outcome",
        ),
    )
    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    subscription_id: Mapped[UUID] = mapped_column(
        ForeignKey("subscriptions.id"), index=True
    )
    idempotency_key: Mapped[str] = mapped_column(String(128))
    checkpoint_revision: Mapped[int] = mapped_column(Integer)
    checkpoint_before: Mapped[str | None] = mapped_column(Text)
    outcome: Mapped[str | None] = mapped_column(String(20))
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utc_now
    )


class SubscriptionCheckAttempt(Base):
    __tablename__ = "subscription_check_attempts"
    __table_args__ = (
        UniqueConstraint(
            "check_id", "number", name="uq_subscription_check_attempt_number"
        ),
        CheckConstraint("number > 0", name="subscription_check_attempt_number"),
        CheckConstraint(
            "status IN ('queued','running','succeeded','failed','interrupted')",
            name="subscription_check_attempt_status",
        ),
    )
    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    check_id: Mapped[UUID] = mapped_column(
        ForeignKey("subscription_checks.id"), index=True
    )
    number: Mapped[int] = mapped_column(Integer)
    status: Mapped[str] = mapped_column(String(20))
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utc_now
    )
    started_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    finished_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    error_code: Mapped[str | None] = mapped_column(String(80))
    error_message: Mapped[str | None] = mapped_column(Text)
    retry_not_before: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    scheduler_run_id: Mapped[UUID | None] = mapped_column()


class AcquisitionTask(Base):
    __tablename__ = "acquisition_tasks"
    __table_args__ = (
        UniqueConstraint(
            "subscription_id",
            "revision",
            "representation",
            name="uq_acquisition_target",
        ),
        CheckConstraint("status = 'discovered'", name="acquisition_task_status"),
    )
    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    subscription_id: Mapped[UUID] = mapped_column(
        ForeignKey("subscriptions.id"), index=True
    )
    target: Mapped[dict[str, Any]] = mapped_column(JSONB)
    snapshot: Mapped[dict[str, Any] | None] = mapped_column(JSONB)
    revision: Mapped[str] = mapped_column(String(200))
    representation: Mapped[str] = mapped_column(String(80))
    upstream_updated_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True)
    )
    status: Mapped[str] = mapped_column(String(20), default="discovered")
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utc_now
    )


class UpstreamObservation(Base):
    __tablename__ = "upstream_observations"
    __table_args__ = (
        UniqueConstraint(
            "check_id",
            "revision",
            "representation",
            name="uq_upstream_observation_target",
        ),
    )
    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    check_id: Mapped[UUID] = mapped_column(
        ForeignKey("subscription_checks.id"), index=True
    )
    acquisition_task_id: Mapped[UUID] = mapped_column(
        ForeignKey("acquisition_tasks.id"), index=True
    )
    revision: Mapped[str] = mapped_column(String(200))
    representation: Mapped[str] = mapped_column(String(80))
    snapshot: Mapped[dict[str, Any] | None] = mapped_column(JSONB)
    upstream_updated_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True)
    )
    observed_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utc_now
    )


class AcquisitionAttempt(Base):
    __tablename__ = "acquisition_attempts"
    __table_args__ = (
        UniqueConstraint("task_id", "number", name="uq_acquisition_attempt_number"),
        CheckConstraint("number > 0", name="acquisition_attempt_number"),
        CheckConstraint(
            "status IN ('queued','running','succeeded','failed','interrupted')",
            name="acquisition_attempt_status",
        ),
    )
    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    task_id: Mapped[UUID] = mapped_column(
        ForeignKey("acquisition_tasks.id"), index=True
    )
    number: Mapped[int] = mapped_column(Integer)
    status: Mapped[str] = mapped_column(String(20))
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utc_now
    )
    started_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    finished_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    error_code: Mapped[str | None] = mapped_column(String(80))
    error_message: Mapped[str | None] = mapped_column(Text)
    asset_version_id: Mapped[UUID | None] = mapped_column(
        ForeignKey("asset_versions.id")
    )
    roboflow_export_state: Mapped[dict[str, Any] | None] = mapped_column(JSONB)
    scheduler_run_id: Mapped[UUID | None] = mapped_column()
