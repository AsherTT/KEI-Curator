"""持久订阅、上游检查及固定发现记录；不下载、加工或发布。"""

import builtins
import hashlib
import json
import re
from collections.abc import Callable, Iterator
from contextlib import contextmanager
from typing import Any, Literal, cast
from uuid import UUID

from pydantic import TypeAdapter, ValidationError
from sqlalchemy import Connection, Engine, create_engine, select, text
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import NullPool

from kei.adapters.database import (
    AcquisitionTask,
    Asset,
    Source,
    Subscription,
    SubscriptionCheck,
    SubscriptionCheckAttempt,
    UpstreamObservation,
    utc_now,
)
from kei.contracts.subscriptions import (
    AcquisitionTaskRead,
    CheckAttemptRead,
    CheckResult,
    CheckStatus,
    ObservationRead,
    SubscriptionCheckRead,
    SubscriptionCreate,
    SubscriptionRead,
    SubscriptionTarget,
    SubscriptionUpdate,
)
from kei.modules.catalog import Catalog

TARGET: TypeAdapter[SubscriptionTarget] = TypeAdapter(cast(Any, SubscriptionTarget))
Checker = Callable[[SubscriptionTarget, str | None], CheckResult]
FailureCode = Literal[
    "connector_unavailable", "upstream_unavailable", "rate_limited", "invalid_result"
]
MESSAGES = {
    "connector_unavailable": "来源连接器尚未接入，本次未完成外部检查。",
    "upstream_unavailable": "上游暂不可用，检查点未推进，可请求重试。",
    "rate_limited": "上游限制请求，本步不自动调度重试，检查点保持不变。",
    "invalid_result": "连接器结果未通过固定版本与检查点校验。",
    "checker_failed": "来源检查失败，未保存部分结果，检查点保持不变。",
    "source_not_allowed": "来源许可或资产归属不允许本次检查。",
    "checkpoint_changed": "订阅检查点已推进，不能提交旧检查的结果。",
}


class SubscriptionError(Exception):
    def __init__(self, status: int, detail: str) -> None:
        super().__init__(detail)
        self.status, self.detail = status, detail


class CheckFailure(Exception):
    def __init__(self, code: FailureCode) -> None:
        super().__init__(code)
        self.code = code


def _digest(value: dict[str, Any]) -> str:
    return hashlib.sha256(
        json.dumps(value, ensure_ascii=False, sort_keys=True).encode("utf-8")
    ).hexdigest()


def _key(value: str) -> None:
    if not re.fullmatch(r"[A-Za-z0-9._:-]{1,128}", value):
        raise SubscriptionError(422, "幂等键格式无效。")


def _page(limit: int, offset: int) -> None:
    if not 1 <= limit <= 100 or offset < 0:
        raise SubscriptionError(422, "分页范围无效。")


class Subscriptions:
    def __init__(self, engine: Engine) -> None:
        self.engine = engine
        self.sessions = sessionmaker(engine, expire_on_commit=False)

    @staticmethod
    def _sub(session: Session, identity: UUID, lock: bool = False) -> Subscription:
        query = select(Subscription).where(Subscription.id == identity)
        if lock:
            query = query.with_for_update()
        item = session.scalar(query)
        if item is None:
            raise SubscriptionError(404, "订阅不存在。")
        return item

    @staticmethod
    def _check(session: Session, identity: UUID) -> SubscriptionCheck:
        item = session.get(SubscriptionCheck, identity)
        if item is None:
            raise SubscriptionError(404, "检查任务不存在。")
        return item

    @staticmethod
    def _latest(session: Session, identity: UUID) -> SubscriptionCheckAttempt:
        attempt = session.scalar(
            select(SubscriptionCheckAttempt)
            .where(SubscriptionCheckAttempt.check_id == identity)
            .order_by(SubscriptionCheckAttempt.number.desc())
            .limit(1)
        )
        if attempt is None:
            raise SubscriptionError(409, "检查任务缺少尝试记录。")
        return attempt

    @staticmethod
    def _allowed(session: Session, sub: Subscription, lock: bool = False) -> bool:
        query = select(Source).where(Source.id == sub.source_id)
        if lock:
            query = query.with_for_update()
        source = session.scalar(query)
        asset = session.get(Asset, sub.asset_id)
        return bool(
            source is not None
            and asset is not None
            and asset.source_id == sub.source_id
            and Catalog._source_allowed(source)
        )

    @classmethod
    def _require_allowed(cls, session: Session, sub: Subscription) -> None:
        if not cls._allowed(session, sub, lock=True):
            raise SubscriptionError(403, MESSAGES["source_not_allowed"])

    def _subscription_view(
        self, session: Session, sub: Subscription
    ) -> SubscriptionRead:
        return SubscriptionRead(
            id=sub.id,
            source_id=sub.source_id,
            asset_id=sub.asset_id,
            name=sub.name,
            target=TARGET.validate_python(sub.target),
            schedule=cast(Literal["manual", "daily"], sub.schedule),
            timezone=cast(Literal["Asia/Shanghai"], sub.timezone),
            enabled=sub.enabled,
            checkpoint_revision=sub.checkpoint_revision,
            last_checked_at=sub.last_checked_at,
            created_at=sub.created_at,
            source_allowed=self._allowed(session, sub),
            connector_status="not_connected",
        )

    @staticmethod
    def _task_view(task: AcquisitionTask) -> AcquisitionTaskRead:
        return AcquisitionTaskRead(
            id=task.id,
            subscription_id=task.subscription_id,
            target=TARGET.validate_python(task.target),
            revision=task.revision,
            representation=task.representation,
            upstream_updated_at=task.upstream_updated_at,
            status=cast(Literal["discovered"], task.status),
            created_at=task.created_at,
        )

    def _check_view(
        self, session: Session, check: SubscriptionCheck
    ) -> SubscriptionCheckRead:
        attempts = list(
            session.scalars(
                select(SubscriptionCheckAttempt)
                .where(SubscriptionCheckAttempt.check_id == check.id)
                .order_by(SubscriptionCheckAttempt.number)
            )
        )
        if not attempts:
            raise SubscriptionError(409, "检查任务缺少尝试记录。")
        observations = session.scalars(
            select(UpstreamObservation)
            .where(UpstreamObservation.check_id == check.id)
            .order_by(UpstreamObservation.observed_at, UpstreamObservation.id)
        )
        return SubscriptionCheckRead(
            id=check.id,
            subscription_id=check.subscription_id,
            checkpoint_revision=check.checkpoint_revision,
            created_at=check.created_at,
            status=cast(CheckStatus, attempts[-1].status),
            outcome=cast(Literal["changed", "unchanged"] | None, check.outcome),
            attempts=[
                CheckAttemptRead(
                    id=a.id,
                    number=a.number,
                    status=cast(CheckStatus, a.status),
                    created_at=a.created_at,
                    started_at=a.started_at,
                    finished_at=a.finished_at,
                    error_code=a.error_code,
                    error_message=a.error_message,
                )
                for a in attempts
            ],
            observations=[
                ObservationRead(
                    id=o.id,
                    check_id=o.check_id,
                    acquisition_task_id=o.acquisition_task_id,
                    revision=o.revision,
                    representation=o.representation,
                    upstream_updated_at=o.upstream_updated_at,
                    observed_at=o.observed_at,
                )
                for o in observations
            ],
        )

    def create(self, data: SubscriptionCreate, key: str) -> SubscriptionRead:
        _key(key)
        fingerprint = _digest(data.model_dump(mode="json"))
        target = data.target.model_dump(mode="json")
        target_sha = _digest(target)
        with self.sessions.begin() as session:
            source = session.scalar(
                select(Source).where(Source.id == data.source_id).with_for_update()
            )
            if source is None:
                raise SubscriptionError(404, "来源不存在。")
            asset = session.get(Asset, data.asset_id)
            if asset is None:
                raise SubscriptionError(404, "目标资产不存在。")
            if asset.source_id != source.id:
                raise SubscriptionError(409, "订阅和目标资产必须属于同一来源。")
            if not Catalog._source_allowed(source):
                raise SubscriptionError(403, MESSAGES["source_not_allowed"])
            existing = session.scalar(
                select(Subscription).where(
                    Subscription.source_id == source.id,
                    Subscription.idempotency_key == key,
                )
            )
            if existing is not None:
                if existing.request_digest != fingerprint:
                    raise SubscriptionError(409, "幂等键已用于不同的订阅请求。")
                return self._subscription_view(session, existing)
            if (
                session.scalar(
                    select(Subscription.id).where(
                        Subscription.asset_id == asset.id,
                        Subscription.target_sha256 == target_sha,
                    )
                )
                is not None
            ):
                raise SubscriptionError(409, "目标资产已订阅同一来源资源。")
            sub = Subscription(
                source_id=source.id,
                asset_id=asset.id,
                name=data.name,
                idempotency_key=key,
                request_digest=fingerprint,
                target=target,
                target_sha256=target_sha,
                schedule=data.schedule,
                timezone=data.timezone,
                enabled=True,
                checkpoint_revision=0,
            )
            session.add(sub)
            session.flush()
            return self._subscription_view(session, sub)

    def list(self, limit: int = 50, offset: int = 0) -> builtins.list[SubscriptionRead]:
        _page(limit, offset)
        with self.sessions() as session:
            rows = session.scalars(
                select(Subscription)
                .order_by(
                    Subscription.created_at.desc(),
                    Subscription.id.desc(),
                )
                .limit(limit)
                .offset(offset)
            )
            return [self._subscription_view(session, sub) for sub in rows]

    def get(self, subscription_id: UUID) -> SubscriptionRead:
        with self.sessions() as session:
            return self._subscription_view(session, self._sub(session, subscription_id))

    def update(
        self, subscription_id: UUID, data: SubscriptionUpdate
    ) -> SubscriptionRead:
        with self.sessions.begin() as session:
            sub = self._sub(session, subscription_id, lock=True)
            sub.enabled = data.enabled
            return self._subscription_view(session, sub)

    def create_check(self, subscription_id: UUID, key: str) -> SubscriptionCheckRead:
        _key(key)
        with self.sessions.begin() as session:
            sub = self._sub(session, subscription_id, lock=True)
            self._require_allowed(session, sub)
            existing = session.scalar(
                select(SubscriptionCheck).where(
                    SubscriptionCheck.subscription_id == sub.id,
                    SubscriptionCheck.idempotency_key == key,
                )
            )
            if existing is not None:
                return self._check_view(session, existing)
            active = session.scalar(
                select(SubscriptionCheck.id)
                .join(
                    SubscriptionCheckAttempt,
                    SubscriptionCheckAttempt.check_id == SubscriptionCheck.id,
                )
                .where(
                    SubscriptionCheck.subscription_id == sub.id,
                    SubscriptionCheckAttempt.status.in_(("queued", "running")),
                )
                .limit(1)
            )
            if active is not None:
                raise SubscriptionError(409, "订阅已有待执行或执行中的检查。")
            check = SubscriptionCheck(
                subscription_id=sub.id,
                idempotency_key=key,
                checkpoint_revision=sub.checkpoint_revision,
                checkpoint_before=sub.checkpoint,
            )
            session.add(check)
            session.flush()
            session.add(
                SubscriptionCheckAttempt(check_id=check.id, number=1, status="queued")
            )
            session.flush()
            return self._check_view(session, check)

    def list_checks(
        self, subscription_id: UUID, limit: int = 50, offset: int = 0
    ) -> builtins.list[SubscriptionCheckRead]:
        _page(limit, offset)
        with self.sessions() as session:
            self._sub(session, subscription_id)
            rows = session.scalars(
                select(SubscriptionCheck)
                .where(
                    SubscriptionCheck.subscription_id == subscription_id,
                )
                .order_by(
                    SubscriptionCheck.created_at.desc(), SubscriptionCheck.id.desc()
                )
                .limit(limit)
                .offset(offset)
            )
            return [self._check_view(session, check) for check in rows]

    def get_check(self, check_id: UUID) -> SubscriptionCheckRead:
        with self.sessions() as session:
            return self._check_view(session, self._check(session, check_id))

    def list_tasks(
        self, subscription_id: UUID, limit: int = 50, offset: int = 0
    ) -> builtins.list[AcquisitionTaskRead]:
        _page(limit, offset)
        with self.sessions() as session:
            self._sub(session, subscription_id)
            rows = session.scalars(
                select(AcquisitionTask)
                .where(
                    AcquisitionTask.subscription_id == subscription_id,
                )
                .order_by(AcquisitionTask.created_at.desc(), AcquisitionTask.id.desc())
                .limit(limit)
                .offset(offset)
            )
            return [self._task_view(task) for task in rows]

    def retry(self, check_id: UUID) -> SubscriptionCheckRead:
        with self.sessions.begin() as session:
            check = self._check(session, check_id)
            sub = self._sub(session, check.subscription_id, lock=True)
            self._require_allowed(session, sub)
            latest = self._latest(session, check.id)
            if check.checkpoint_revision != sub.checkpoint_revision:
                raise SubscriptionError(409, MESSAGES["checkpoint_changed"])
            if latest.status == "queued":
                return self._check_view(session, check)
            if latest.status not in ("failed", "interrupted"):
                raise SubscriptionError(409, "仅失败或已中断的检查可以重试。")
            other = session.scalar(
                select(SubscriptionCheck.id)
                .join(
                    SubscriptionCheckAttempt,
                    SubscriptionCheckAttempt.check_id == SubscriptionCheck.id,
                )
                .where(
                    SubscriptionCheck.subscription_id == sub.id,
                    SubscriptionCheck.id != check.id,
                    SubscriptionCheckAttempt.status.in_(("queued", "running")),
                )
                .limit(1)
            )
            if other is not None:
                raise SubscriptionError(409, "订阅已有另一项活动检查。")
            session.add(
                SubscriptionCheckAttempt(
                    check_id=check.id, number=latest.number + 1, status="queued"
                )
            )
            session.flush()
            return self._check_view(session, check)

    @contextmanager
    def _execution_lock(self, subscription_id: UUID) -> Iterator[Connection]:
        key = int.from_bytes(
            hashlib.blake2b(
                b"subscription-check:" + subscription_id.bytes, digest_size=8
            ).digest(),
            signed=True,
        )
        engine = create_engine(
            self.engine.url,
            poolclass=NullPool,
            hide_parameters=True,
            connect_args={"connect_timeout": 3},
        )
        try:
            with engine.connect() as connection:
                acquired = connection.scalar(
                    text("SELECT pg_try_advisory_lock(:key)"), {"key": key}
                )
                connection.commit()
                if not acquired:
                    raise SubscriptionError(409, "已有执行者持有该订阅检查。")
                try:
                    yield connection
                finally:
                    if not connection.invalidated:
                        connection.rollback()
                        connection.execute(
                            text("SELECT pg_advisory_unlock(:key)"), {"key": key}
                        )
                        connection.commit()
        finally:
            engine.dispose()

    def _subscription_id(self, check_id: UUID) -> UUID:
        with self.sessions() as session:
            return self._check(session, check_id).subscription_id

    def recover(self, check_id: UUID) -> SubscriptionCheckRead:
        with self._execution_lock(self._subscription_id(check_id)) as connection:
            with (
                Session(connection, expire_on_commit=False) as session,
                session.begin(),
            ):
                check = self._check(session, check_id)
                self._sub(session, check.subscription_id, lock=True)
                attempt = self._latest(session, check.id)
                if attempt.status != "running":
                    raise SubscriptionError(409, "没有需要恢复的执行中尝试。")
                attempt.status, attempt.finished_at = "interrupted", utc_now()
                attempt.error_code = "worker_interrupted"
                attempt.error_message = "原执行者已退出，检查点未推进；可请求重试。"
                session.flush()
                return self._check_view(session, check)

    def execute(
        self, check_id: UUID, checker: Checker | None = None
    ) -> SubscriptionCheckRead:
        with self._execution_lock(self._subscription_id(check_id)) as connection:
            with Session(connection, expire_on_commit=False) as session:
                with session.begin():
                    check = self._check(session, check_id)
                    sub = self._sub(session, check.subscription_id, lock=True)
                    attempt = self._latest(session, check.id)
                    if attempt.status == "succeeded":
                        return self._check_view(session, check)
                    if attempt.status != "queued":
                        raise SubscriptionError(409, "检查未排队，请先恢复或请求重试。")
                    attempt.status, attempt.started_at = "running", utc_now()
                    permitted = self._allowed(session, sub, lock=True)
                    current = sub.checkpoint_revision == check.checkpoint_revision
                    target = TARGET.validate_python(sub.target)
                    frozen_target = target.model_dump(mode="json")
                    checkpoint = check.checkpoint_before
                failure: str | None = None
                result: CheckResult | None = None
                if not permitted:
                    failure = "source_not_allowed"
                elif not current:
                    failure = "checkpoint_changed"
                else:
                    try:
                        if checker is None:
                            raise CheckFailure("connector_unavailable")
                        result = CheckResult.model_validate(checker(target, checkpoint))
                    except CheckFailure as error:
                        failure = (
                            error.code if error.code in MESSAGES else "checker_failed"
                        )
                    except (ValidationError, ValueError, TypeError):
                        failure = "invalid_result"
                    except Exception:
                        failure = "checker_failed"
                session.expire_all()
                with session.begin():
                    sub = self._sub(session, check.subscription_id, lock=True)
                    if not self._allowed(session, sub, lock=True):
                        failure = "source_not_allowed"
                    elif sub.checkpoint_revision != check.checkpoint_revision:
                        failure = "checkpoint_changed"
                    finished = utc_now()
                    if failure is not None:
                        attempt.status, attempt.error_code = "failed", failure
                        attempt.error_message = MESSAGES[failure]
                    else:
                        assert result is not None
                        added = 0
                        for version in result.versions:
                            task = session.scalar(
                                select(AcquisitionTask).where(
                                    AcquisitionTask.subscription_id == sub.id,
                                    AcquisitionTask.revision == version.revision,
                                    AcquisitionTask.representation
                                    == version.representation,
                                )
                            )
                            if task is None:
                                task = AcquisitionTask(
                                    subscription_id=sub.id,
                                    target=frozen_target,
                                    revision=version.revision,
                                    representation=version.representation,
                                    upstream_updated_at=version.upstream_updated_at,
                                    status="discovered",
                                )
                                session.add(task)
                                session.flush()
                                added += 1
                            session.add(
                                UpstreamObservation(
                                    check_id=check.id,
                                    acquisition_task_id=task.id,
                                    revision=version.revision,
                                    representation=version.representation,
                                    upstream_updated_at=version.upstream_updated_at,
                                    observed_at=finished,
                                )
                            )
                        sub.checkpoint, sub.checkpoint_revision = (
                            result.checkpoint,
                            sub.checkpoint_revision + 1,
                        )
                        sub.last_checked_at = finished
                        check.outcome = "changed" if added else "unchanged"
                        attempt.status = "succeeded"
                    attempt.finished_at = finished
                    session.flush()
                    return self._check_view(session, check)
