"""Select and execute bounded acquisition work using the KEI business ledger."""

from dataclasses import dataclass
from datetime import date, datetime, timedelta, timezone
from typing import Literal
from uuid import UUID

from sqlalchemy import and_, func, or_, select, text
from sqlalchemy.orm import aliased
from sqlalchemy.sql.elements import ColumnElement

from kei.adapters.database import (
    AcquisitionAttempt,
    AcquisitionTask,
    Source,
    Subscription,
    SubscriptionCheck,
    SubscriptionCheckAttempt,
    utc_now,
)
from kei.adapters.leases import advisory_lease, lease_key, require_lease
from kei.modules.acquisition import OfficialAcquisitions
from kei.modules.curator_acquisition import bridge_ready, enqueue_discovered
from kei.modules.subscriptions import SubscriptionError, daily_check_key

_DISPATCH_KEY = lease_key(b"acquisition-dispatch:", UUID(int=0))
_SHANGHAI = timezone(timedelta(hours=8))
_BATCH = 4
_LOOKAHEAD = 16
_RETRYABLE = {
    "rate_limited",
    "request_timeout",
    "upstream_unavailable",
    "worker_interrupted",
}


@dataclass(frozen=True)
class Work:
    kind: Literal["check", "fetch", "daily", "curator"]
    identity: UUID
    status: str
    created_at: datetime
    day: date | None = None


@dataclass(frozen=True)
class DispatchResult:
    kind: str
    identity: UUID
    status: str


def _retryable(
    attempt: type[SubscriptionCheckAttempt] | type[AcquisitionAttempt], now: datetime
) -> ColumnElement[bool]:
    return and_(
        attempt.scheduler_run_id.is_not(None),
        attempt.status.in_(("failed", "interrupted")),
        attempt.error_code.in_(_RETRYABLE),
        attempt.number < 3,
        attempt.finished_at <= now - timedelta(minutes=1),
    )


class AcquisitionDispatcher:
    def __init__(self, acquisitions: OfficialAcquisitions) -> None:
        self.acquisitions = acquisitions
        self.subscriptions = acquisitions.subscriptions

    def has_work(self) -> bool:
        with advisory_lease(self.acquisitions.engine, _DISPATCH_KEY) as connection:
            return connection is not None and bool(self._plan(utc_now()))

    def _plan(self, now: datetime) -> list[Work]:
        source_ready = or_(
            Source.acquisition_retry_not_before.is_(None),
            Source.acquisition_retry_not_before <= now,
        )
        can_finish = or_(source_ready, Source.approved_for_use.is_(False))

        check = SubscriptionCheckAttempt
        previous_check = aliased(check)
        checks = (
            select(SubscriptionCheck.id, check.status, check.created_at)
            .join(check, check.check_id == SubscriptionCheck.id)
            .join(Subscription, Subscription.id == SubscriptionCheck.subscription_id)
            .join(Source, Source.id == Subscription.source_id)
            .where(
                ~select(previous_check.id)
                .where(
                    previous_check.check_id == check.check_id,
                    previous_check.number > check.number,
                )
                .exists(),
                or_(
                    and_(
                        check.status == "running", check.scheduler_run_id.is_not(None)
                    ),
                    and_(
                        can_finish,
                        or_(
                            check.status == "queued",
                            and_(
                                _retryable(check, now),
                                SubscriptionCheck.checkpoint_revision
                                == Subscription.checkpoint_revision,
                                or_(
                                    check.retry_not_before.is_(None),
                                    check.retry_not_before <= now,
                                ),
                            ),
                        ),
                    ),
                ),
            )
            .order_by(check.created_at, check.id)
            .limit(_LOOKAHEAD)
        )

        attempt = AcquisitionAttempt
        previous_fetch = aliased(attempt)
        fetches = (
            select(AcquisitionTask.id, attempt.status, attempt.created_at)
            .join(attempt, attempt.task_id == AcquisitionTask.id)
            .join(Subscription, Subscription.id == AcquisitionTask.subscription_id)
            .join(Source, Source.id == Subscription.source_id)
            .where(
                ~select(previous_fetch.id)
                .where(
                    previous_fetch.task_id == attempt.task_id,
                    previous_fetch.number > attempt.number,
                )
                .exists(),
                or_(
                    and_(
                        attempt.status == "running",
                        attempt.scheduler_run_id.is_not(None),
                    ),
                    and_(
                        or_(
                            can_finish,
                            AcquisitionTask.target["kind"].astext.is_distinct_from(
                                "roboflow"
                            ),
                            AcquisitionTask.snapshot["package"].astext.is_not(None),
                        ),
                        or_(attempt.status == "queued", _retryable(attempt, now)),
                    ),
                ),
            )
            .order_by(attempt.created_at, attempt.id)
            .limit(_LOOKAHEAD)
        )
        with self.acquisitions.sessions() as session:
            result = [
                Work("check", row[0], row[1], row[2]) for row in session.execute(checks)
            ]
            result.extend(
                Work("fetch", row[0], row[1], row[2])
                for row in session.execute(fetches)
            )
            result.extend(
                Work("curator", identity, "discovered", created_at)
                for identity, created_at in bridge_ready(session, _LOOKAHEAD)
            )
            result.sort(key=lambda work: (work.created_at, work.identity))
            local = now.astimezone(_SHANGHAI)
            if local.hour < 9:
                return result
            day = local.date()
            daily = (
                select(Subscription.id, Subscription.created_at)
                .join(Source, Source.id == Subscription.source_id)
                .where(
                    Subscription.enabled.is_(True),
                    Subscription.schedule == "daily",
                    Source.approved_for_use.is_(True),
                    func.length(func.btrim(Source.license_name)) > 0,
                    source_ready,
                    ~select(SubscriptionCheck.id)
                    .where(
                        SubscriptionCheck.subscription_id == Subscription.id,
                        SubscriptionCheck.idempotency_key == daily_check_key(day),
                    )
                    .exists(),
                    ~select(SubscriptionCheck.id)
                    .join(check, check.check_id == SubscriptionCheck.id)
                    .where(
                        SubscriptionCheck.subscription_id == Subscription.id,
                        check.status.in_(("queued", "running")),
                    )
                    .exists(),
                )
                .order_by(Subscription.created_at, Subscription.id)
                .limit(_LOOKAHEAD)
            )
            result.extend(
                Work("daily", row[0], "scheduled", row[1], day)
                for row in session.execute(daily)
            )
        return result

    def run(
        self, scheduler_run_id: UUID, *, now: datetime | None = None
    ) -> list[DispatchResult]:
        with advisory_lease(self.acquisitions.engine, _DISPATCH_KEY) as connection:
            if connection is None:
                return []
            completed: list[DispatchResult] = []
            for item in self._plan(now or utc_now()):
                require_lease(connection)
                connection.execute(text("SELECT 1"))
                connection.commit()
                try:
                    completed.append(self._dispatch(item, scheduler_run_id))
                except SubscriptionError as error:
                    # Plans can become stale when a manual worker or source update wins.
                    if error.status not in (403, 404, 409, 429):
                        raise
                if len(completed) == _BATCH:
                    break
            return completed

    def _dispatch(self, item: Work, run_id: UUID) -> DispatchResult:
        identity, kind = item.identity, item.kind
        status: str
        if kind == "daily":
            assert item.day is not None
            identity = self.subscriptions.create_daily_check(identity, item.day).id
            status = self.acquisitions.check(identity, scheduler_run_id=run_id).status
        elif kind == "check":
            if item.status == "running":
                status = self.subscriptions.recover(identity).status
            else:
                if item.status != "queued":
                    self.subscriptions.retry(identity)
                status = self.acquisitions.check(
                    identity, scheduler_run_id=run_id
                ).status
        elif kind == "curator":
            status = enqueue_discovered(self.acquisitions, identity)
        elif item.status == "running":
            status = self.acquisitions.recover(identity).status
        else:
            if item.status != "queued":
                self.acquisitions.request(identity)
            status = self.acquisitions.execute(identity, scheduler_run_id=run_id).status
        return DispatchResult(kind, identity, status)
