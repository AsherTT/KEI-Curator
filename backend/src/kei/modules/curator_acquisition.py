"""Bind authorized Curator proposals to M4 and read back their publication state."""

from datetime import datetime
from uuid import UUID

from sqlalchemy import String, cast, func, or_, select
from sqlalchemy.orm import Session

from kei.acquisition import huggingface, official
from kei.adapters.database import (
    AcquisitionAttempt,
    AcquisitionTask,
    Asset,
    AssetVersion,
    CuratorTaskRecord,
    DerivedRelease,
    ProcessingAttempt,
    ProcessingReview,
    ProcessingRun,
    Source,
    Subscription,
    SubscriptionCheck,
    SubscriptionCheckAttempt,
    UpstreamObservation,
)
from kei.contracts.catalog import SourceApproval, SourceInput
from kei.contracts.curator import (
    AcquisitionPhase,
    AcquisitionProgress,
    CuratorAcquireRequest,
    CuratorAdmitRequest,
    DataNeed,
    InvestigationCandidate,
    InvestigationResult,
)
from kei.contracts.subscriptions import HuggingFaceTarget, SubscriptionCreate
from kei.modules.acquisition import OfficialAcquisitions
from kei.modules.catalog import Catalog
from kei.modules.curator_access import CuratorError
from kei.modules.curator_investigation import (
    actionable,
    digest,
    directory_conflict,
    license_fields,
    license_key,
    read_investigation,
)
from kei.modules.releases import Releases
from kei.modules.subscriptions import SubscriptionError

_SOURCE_BLOCKED = "来源许可已撤销或与准入确认不一致。"
_NO_OBSERVATION = "检查未返回唯一且符合本提案的固定快照。"
_DERIVED_FORMATS = {
    "document": (".pdf", "docling-pdf"),
    "table": (".xlsx", "xlsx-semantic"),
    "dataset": (".zip", "detection-package"),
}


class AcquisitionLink(AcquisitionProgress):
    license_name: str | None = None
    usage_notes: str | None = None
    upstream_revision: str | None = None


def _serialize_lock(session: Session, *identity: str) -> None:
    # Two Curator tasks may select the same source or subscription concurrently.
    lock = int.from_bytes(bytes.fromhex(digest(identity)[:16]), "big", signed=True)
    session.execute(select(func.pg_advisory_xact_lock(lock)))


def _source(session: Session, link: AcquisitionLink) -> Source | None:
    if link.admitted_source_id is None:
        return None
    return session.get(Source, link.admitted_source_id, populate_existing=True)


def bound_candidate(
    investigation: InvestigationResult | None, link: AcquisitionLink
) -> InvestigationCandidate | None:
    if investigation and investigation.proposal_sha256 == link.proposal_sha256:
        return next(
            (
                c
                for c in investigation.candidates
                if c.candidate_id == link.candidate_id
            ),
            None,
        )
    return None


def _allowed(
    session: Session,
    source: Source | None,
    link: AcquisitionLink,
    candidate: InvestigationCandidate | None,
) -> bool:
    return bool(
        candidate
        and actionable(candidate)
        and source
        and source.id == link.admitted_source_id
        and candidate.registered_source_id in (None, source.id)
        and Catalog._source_allowed(source)
        and license_key(source.license_name)
        == license_key(link.license_name)
        == license_key(candidate.license_name)
        and not directory_conflict(session, candidate)
    )


def require_source(
    session: Session, link: AcquisitionLink, candidate: InvestigationCandidate
) -> None:
    if not _allowed(session, _source(session, link), link, candidate):
        raise CuratorError(409, _SOURCE_BLOCKED)


def _observation(session: Session, link: AcquisitionLink) -> AcquisitionTask | None:
    stmt = (
        select(AcquisitionTask)
        .join(
            UpstreamObservation,
            UpstreamObservation.acquisition_task_id == AcquisitionTask.id,
        )
        .where(
            UpstreamObservation.check_id == link.check_id,
            AcquisitionTask.subscription_id == link.subscription_id,
        )
    )
    if link.upstream_revision:
        stmt = stmt.where(AcquisitionTask.revision == link.upstream_revision)
    rows = list(session.scalars(stmt.limit(2)))
    return rows[0] if len(rows) == 1 else None


def _progress(
    link: AcquisitionLink,
    phase: AcquisitionPhase,
    detail: str,
    *,
    blocked: bool = False,
) -> AcquisitionProgress:
    return AcquisitionProgress.model_validate(
        link.model_dump()
        | {
            "phase": phase,
            "status_detail": detail,
            "blocked_reason": detail if blocked else None,
        }
    )


class CuratorAcquisition:
    def __init__(self, acquisitions: OfficialAcquisitions) -> None:
        self.catalog = acquisitions.catalog
        self.subscriptions = acquisitions.subscriptions

    def admit(
        self,
        session: Session,
        candidate: InvestigationCandidate,
        data: CuratorAdmitRequest,
    ) -> AcquisitionLink:
        target = candidate.target
        origin = candidate.origin_url
        assert target is not None and origin is not None
        license_name = data.license_name
        if not actionable(candidate) or license_key(
            candidate.license_name
        ) != license_key(license_name):
            raise CuratorError(409, "确认的许可必须有效并与已核实的上游许可一致。")
        if isinstance(target, HuggingFaceTarget):
            # M4 binds the Hub root. Keep different repositories' approvals separate.
            origin = huggingface.ORIGIN + "/"
            source_name = f"Hugging Face · {target.repo_id}"
        else:
            source_name = candidate.title
        _serialize_lock(
            session,
            "curator-source",
            origin,
            target.repo_id if isinstance(target, HuggingFaceTarget) else "",
        )
        query = select(Source).where(
            Source.origin_url.in_((origin, origin.rstrip("/"), origin + "/"))
        )
        if candidate.registered_source_id is not None:
            query = query.where(Source.id == candidate.registered_source_id)
        elif isinstance(target, HuggingFaceTarget):
            query = query.where(Source.name == source_name)
        if target.kind == "official_http":
            resource = official.RESOURCES.get(target.resource)
            if resource is None or resource.origin_url != origin:
                raise CuratorError(409, "所选官方目标已失效，请重新调查。")
            query = query.where(Source.origin_url == origin)
        source = session.scalar(
            query.order_by(Source.created_at, Source.id).limit(1).with_for_update()
        )
        if source is None and candidate.registered_source_id is not None:
            raise CuratorError(409, "登记来源已变化，请重新调查。")
        if conflict := directory_conflict(session, candidate):
            raise CuratorError(409, conflict)
        blockers: list[str] = []
        _, status = license_fields(license_name, source, blockers)
        if status != "verified":
            raise CuratorError(409, blockers[0])
        if source is None:
            source_id = self.catalog.create_source(
                SourceInput.model_validate(
                    {
                        "name": source_name[:200],
                        "origin_url": origin,
                        "license_name": license_name,
                        "usage_notes": data.usage_notes,
                        "approved_for_use": True,
                    }
                ),
                session=session,
            ).id
        else:
            source_id = source.id
            if not Catalog._source_allowed(source):
                approval = {"approved_for_use": True, "license_name": license_name}
                if data.usage_notes is not None:
                    approval["usage_notes"] = data.usage_notes
                self.catalog.approve_source(
                    source.id, SourceApproval.model_validate(approval), session=session
                )
        return AcquisitionLink(
            phase="source_admitted",
            status_detail="来源准入已确认，等待提交受控获取。",
            candidate_id=data.candidate_id,
            proposal_sha256=data.proposal_sha256,
            admitted_source_id=source_id,
            license_name=license_name,
            usage_notes=data.usage_notes,
            upstream_revision=candidate.upstream_revision,
        )

    def acquire(
        self,
        session: Session,
        task_id: UUID,
        link: AcquisitionLink,
        candidate: InvestigationCandidate,
        data: CuratorAcquireRequest,
    ) -> AcquisitionLink:
        target = candidate.target
        source_id = link.admitted_source_id
        assert target is not None and source_id is not None
        require_source(session, link, candidate)
        _serialize_lock(session, "curator-subscription", str(source_id))
        key = "curator-" + digest(
            [str(task_id), data.candidate_id, data.proposal_sha256]
        )
        try:
            subscription = self.subscriptions.create(
                SubscriptionCreate(
                    source_id=source_id,
                    name=candidate.title[:200],
                    new_asset_name=candidate.title[:200],
                    target=target,
                    schedule=data.schedule,
                ),
                key,
                session=session,
                reuse_target=True,
            )
            if subscription.connector_status != "ready":
                raise CuratorError(409, "来源连接器当前不可用，请重新调查。")
            require_source(session, link, candidate)
            check = self.subscriptions.create_check(
                subscription.id, key, session=session, reuse_active=True
            )
        except SubscriptionError as exc:
            if exc.status == 403:
                raise CuratorError(409, _SOURCE_BLOCKED) from exc
            raise
        link.subscription_id, link.asset_id, link.check_id = (
            subscription.id,
            subscription.asset_id,
            check.id,
        )
        link.schedule = data.schedule
        link.check_attempt_id = check.attempts[-1].id
        link.phase, link.status_detail = "queued_check", "受控检查已排队。"
        return link


def acquisition_progress(
    session: Session,
    link: AcquisitionLink,
    need: DataNeed,
    releases: Releases,
    candidate: InvestigationCandidate | None,
) -> tuple[AcquisitionProgress, UUID | None]:
    source_allowed = need.purpose == "internal" and _allowed(
        session, _source(session, link), link, candidate
    )
    progress, target = _ledger_progress(
        session,
        link,
        need,
        releases if source_allowed and not link.cancelled_at else None,
    )
    if link.cancelled_at:
        return _progress(link, "cancelled", link.status_detail), None
    if not source_allowed:
        detail = (
            "对外用途需要单独授权。" if need.purpose == "external" else _SOURCE_BLOCKED
        )
        phase: AcquisitionPhase = (
            "quality_blocked" if link.check_id else "source_admitted"
        )
        return _progress(link, phase, detail, blocked=True), None
    return progress, target


def _ledger_progress(
    session: Session, link: AcquisitionLink, need: DataNeed, releases: Releases | None
) -> tuple[AcquisitionProgress, UUID | None]:
    if link.check_id is None:
        return _progress(link, "source_admitted", link.status_detail), None
    sub = (
        session.get(Subscription, link.subscription_id)
        if link.subscription_id
        else None
    )
    check = session.get(SubscriptionCheck, link.check_id)
    asset = session.get(Asset, link.asset_id) if link.asset_id else None
    if (
        sub is None
        or check is None
        or asset is None
        or check.subscription_id != sub.id
        or sub.asset_id != asset.id
        or sub.source_id != link.admitted_source_id
        or asset.source_id != sub.source_id
    ):
        return _progress(
            link, "check_failed", "受控订阅关联不可用。", blocked=True
        ), None
    check_attempt = session.scalar(
        select(SubscriptionCheckAttempt)
        .where(SubscriptionCheckAttempt.check_id == check.id)
        .order_by(SubscriptionCheckAttempt.number.desc())
        .limit(1)
    )
    if check_attempt is None:
        return _progress(link, "check_failed", "检查缺少尝试记录。", blocked=True), None
    link.check_attempt_id = check_attempt.id
    if check_attempt.status == "queued":
        return _progress(link, "queued_check", "受控检查已排队。"), None
    if check_attempt.status == "running":
        return _progress(link, "checking", "正在核对上游固定快照。"), None
    if check_attempt.status != "succeeded":
        return _progress(
            link,
            "check_failed",
            check_attempt.error_message or "来源检查未完成。",
            blocked=True,
        ), None
    discovered = _observation(session, link)
    if discovered is None or (
        link.acquisition_task_id and link.acquisition_task_id != discovered.id
    ):
        return _progress(link, "check_failed", _NO_OBSERVATION, blocked=True), None
    link.acquisition_task_id = discovered.id
    attempt = session.scalar(
        select(AcquisitionAttempt)
        .where(AcquisitionAttempt.task_id == discovered.id)
        .order_by(AcquisitionAttempt.number.desc())
        .limit(1)
    )
    if attempt is None:
        if link.phase == "acquisition_failed" and link.blocked_reason:
            return _progress(
                link, "acquisition_failed", link.blocked_reason, blocked=True
            ), None
        return _progress(link, "discovered", "已发现固定快照，等待获取调度。"), None
    link.acquisition_attempt_id = attempt.id
    if attempt.status in ("queued", "running"):
        detail = (
            "固定快照获取已排队。"
            if attempt.status == "queued"
            else "正在获取固定快照。"
        )
        return _progress(link, "acquiring", detail), None
    if attempt.status != "succeeded" or not attempt.asset_version_id:
        return _progress(
            link,
            "acquisition_failed",
            attempt.error_message or "固定快照获取未完成。",
            blocked=True,
        ), None
    version = session.get(AssetVersion, attempt.asset_version_id)
    if version is None or version.asset_id != asset.id:
        return _progress(
            link, "acquisition_failed", "获取结果无法关联到目标资产版本。", blocked=True
        ), None
    return _publication_progress(session, link, need, version, releases)


def _publication_progress(
    session: Session,
    link: AcquisitionLink,
    need: DataNeed,
    version: AssetVersion,
    releases: Releases | None,
) -> tuple[AcquisitionProgress, UUID | None]:
    link.asset_version_id = version.id
    event = Catalog._last_event(session, version.id)
    link.publication_event_id = event.id if event else None
    if event and event.action == "withdrawn":
        return _progress(
            link, "quality_blocked", "资产版本已撤回发布。", blocked=True
        ), None
    derived_format = _DERIVED_FORMATS.get(need.kind or "")
    if derived_format and version.original_filename.casefold().endswith(
        derived_format[0]
    ):
        return _derived_progress(session, link, version, derived_format[1], releases)
    if version.quality_status != "passed":
        return _progress(
            link, "quality_blocked", "原件未通过基础质检，已隔离。", blocked=True
        ), None
    raw_queryable = (
        need.kind == "table"
        and version.media_type.startswith("text/csv")
        or need.kind == "document"
        and version.media_type.startswith("text/plain")
    )
    if raw_queryable and event and event.action == "published":
        return _progress(
            link, "pending_quality_review", "原件已发布，等待固定证据核验。"
        ), version.id
    return _progress(
        link, "pending_quality_review", "已导入固定原件，等待质量核对与正式发布。"
    ), None


def _derived_progress(
    session: Session,
    link: AcquisitionLink,
    version: AssetVersion,
    processor: str,
    releases: Releases | None,
) -> tuple[AcquisitionProgress, UUID | None]:
    release = session.execute(
        select(DerivedRelease, ProcessingRun.id)
        .join(ProcessingAttempt, ProcessingAttempt.id == DerivedRelease.attempt_id)
        .join(ProcessingRun, ProcessingRun.id == ProcessingAttempt.run_id)
        .where(
            ProcessingRun.version_id == version.id,
            ProcessingRun.processor_name == processor,
        )
        .order_by(DerivedRelease.published_at.desc(), DerivedRelease.id.desc())
        .limit(1)
    ).first()
    if release:
        derived, link.processing_run_id = release
        link.processing_attempt_id = derived.attempt_id
        link.review_id = derived.review_id
        link.derived_release_id = derived.id
        if derived.withdrawn_at:
            return _progress(
                link, "quality_blocked", "派生发布已撤回。", blocked=True
            ), None
        return _progress(
            link, "pending_quality_review", "派生发布已登记，等待固定证据核验。"
        ), derived.id
    run = session.scalar(
        select(ProcessingRun)
        .where(
            ProcessingRun.version_id == version.id,
            ProcessingRun.processor_name == processor,
        )
        .order_by(ProcessingRun.created_at.desc(), ProcessingRun.id.desc())
        .limit(1)
    )
    if run:
        link.processing_run_id = run.id
        latest = session.scalar(
            select(ProcessingAttempt)
            .where(ProcessingAttempt.run_id == run.id)
            .order_by(ProcessingAttempt.number.desc())
            .limit(1)
        )
        if latest:
            link.processing_attempt_id = latest.id
            review = session.scalar(
                select(ProcessingReview)
                .where(ProcessingReview.attempt_id == latest.id)
                .order_by(
                    ProcessingReview.created_at.desc(), ProcessingReview.id.desc()
                )
                .limit(1)
            )
            link.review_id = review.id if review else None
            if latest.status in ("failed", "interrupted"):
                return _progress(
                    link,
                    "quality_blocked",
                    latest.error_message or "原件加工未完成。",
                    blocked=True,
                ), None
            if review and review.decision == "rejected":
                return _progress(
                    link, "quality_blocked", "人工质量核对已驳回。", blocked=True
                ), None
            if releases and latest.status == "succeeded":
                state = next(
                    (
                        item
                        for item in releases.state(run.id).attempts
                        if item.attempt_id == latest.id
                    ),
                    None,
                )
                if state and state.automatic_status == "blocked":
                    return _progress(
                        link, "quality_blocked", state.blockers[0], blocked=True
                    ), None
    detail = "已取回原件，须经加工质检与人工核对后发布派生版本。"
    if version.quality_status != "passed":
        detail = "原件已取回并隔离，须经加工质检与人工核对后发布派生版本。"
    return _progress(link, "pending_quality_review", detail), None


def bridge_ready(session: Session, limit: int) -> list[tuple[UUID, datetime]]:
    """Find authorized checks whose fixed snapshot is ready to queue."""
    record = CuratorTaskRecord
    link = record.acquisition
    expected = link["upstream_revision"].astext
    matching_observations = (
        select(func.count(UpstreamObservation.id))
        .where(
            UpstreamObservation.check_id == SubscriptionCheck.id,
            or_(expected.is_(None), UpstreamObservation.revision == expected),
        )
        .correlate(SubscriptionCheck, record)
        .scalar_subquery()
    )
    stmt = (
        select(
            record.id,
            record.acquisition,
            record.investigation,
            Source,
            SubscriptionCheck.created_at,
        )
        .select_from(record)
        .join(
            SubscriptionCheck,
            cast(SubscriptionCheck.id, String) == link["check_id"].astext,
        )
        .join(Subscription, Subscription.id == SubscriptionCheck.subscription_id)
        .join(Source, Source.id == Subscription.source_id)
        .where(
            record.state == "complete",
            record.need["purpose"].astext == "internal",
            Source.approved_for_use.is_(True),
            link["cancelled_at"].astext.is_(None),
            link["acquisition_task_id"].astext.is_(None),
            SubscriptionCheck.outcome.is_not(None),
            matching_observations == 1,
        )
        .order_by(SubscriptionCheck.created_at, record.id)
        .execution_options(yield_per=limit)
    )
    ready = []
    for row in session.execute(stmt):
        authorization = AcquisitionLink.model_validate(row.acquisition)
        candidate = bound_candidate(
            read_investigation(row.investigation), authorization
        )
        if _allowed(session, row.Source, authorization, candidate):
            ready.append((row.id, row.created_at))
            if len(ready) == limit:
                break
    return ready


def enqueue_discovered(acquisitions: OfficialAcquisitions, task_id: UUID) -> str:
    with acquisitions.sessions.begin() as session:
        row = session.scalar(
            select(CuratorTaskRecord)
            .where(CuratorTaskRecord.id == task_id)
            .with_for_update()
        )
        if (
            row is None
            or row.state != "complete"
            or not row.acquisition
            or row.need.get("purpose") != "internal"
        ):
            raise SubscriptionError(409, "Curator 授权已失效。")
        link = AcquisitionLink.model_validate(row.acquisition)
        candidate = bound_candidate(read_investigation(row.investigation), link)
        if (
            link.cancelled_at
            or link.acquisition_task_id
            or not _allowed(session, _source(session, link), link, candidate)
        ):
            raise SubscriptionError(409, "Curator 授权已失效。")
        discovered = _observation(session, link)
        if discovered is None:
            raise SubscriptionError(409, _NO_OBSERVATION)
        link.acquisition_task_id = discovered.id
        try:
            with session.begin_nested():
                attempt = acquisitions.request(
                    discovered.id, session=session, retry_failed=False
                )
                # request holds the M4 source lock while we compare its license.
                if not _allowed(session, _source(session, link), link, candidate):
                    raise SubscriptionError(409, _SOURCE_BLOCKED)
            status = attempt.status
            link.phase, link.status_detail = "acquiring", "固定快照已交由 M4 获取。"
        except SubscriptionError as exc:
            link.phase, link.blocked_reason = "acquisition_failed", exc.detail
            status = "failed"
        row.acquisition = link.model_dump(mode="json", exclude_none=True)
    return status
