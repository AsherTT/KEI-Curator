"""持久订阅、上游检查及固定发现记录；不下载、加工或发布。"""

import builtins
import hashlib
import json
import re
from collections.abc import Callable, Iterator
from contextlib import contextmanager, nullcontext
from datetime import date, datetime
from typing import Any, Literal, cast
from uuid import UUID

from pydantic import TypeAdapter, ValidationError
from sqlalchemy import Connection, Engine, select
from sqlalchemy.orm import Session, sessionmaker

from kei.acquisition.backoff import cooling_down, defer_source
from kei.acquisition.official import RESOURCES
from kei.acquisition.roboflow import ERRORS as ROBOFLOW_ERRORS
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
from kei.adapters.leases import advisory_lease, lease_key, require_lease
from kei.contracts.subscriptions import (
    AcquisitionTaskRead,
    CheckAttemptRead,
    CheckResult,
    CheckStatus,
    HttpSnapshot,
    ObservationRead,
    RoboflowSnapshot,
    RoboflowTarget,
    Snapshot,
    SnapshotStatus,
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
    **ROBOFLOW_ERRORS,
    "connector_unavailable": "来源连接器尚未接入，本次未完成外部检查。",
    "upstream_unavailable": "上游暂不可用，检查点未推进，可请求重试。",
    "rate_limited": "上游限制请求，本步不自动调度重试，检查点保持不变。",
    "invalid_result": "连接器结果未通过固定版本与检查点校验。",
    "checker_failed": "来源检查失败，未保存部分结果，检查点保持不变。",
    "source_not_allowed": "来源许可或资产归属不允许本次检查。",
    "checkpoint_changed": "订阅检查点已推进，不能提交旧检查的结果。",
    "access_denied": "官方来源拒绝访问，本步不会自动重试。",
    "upstream_not_found": "受控官方资源暂不存在。",
    "invalid_response": "官方响应未通过完整性、表示或大小检查。",
    "unsafe_redirect": "重定向超出受控官方来源范围。",
    "request_timeout": "官方请求超时，检查点未推进。",
    "file_too_large": "上游目标文件超过本连接器大小限制，未获取原件，检查点保持不变。",
}


class SubscriptionError(Exception):
    def __init__(self, status: int, detail: str) -> None:
        super().__init__(detail)
        self.status, self.detail = status, detail


class CheckFailure(Exception):
    def __init__(self, code: str, retry_not_before: datetime | None = None) -> None:
        super().__init__(code)
        self.code = code
        self.retry_not_before = retry_not_before


def _digest(value: dict[str, Any]) -> str:
    return hashlib.sha256(
        json.dumps(value, ensure_ascii=False, sort_keys=True).encode("utf-8")
    ).hexdigest()


def _key(value: str) -> None:
    if not re.fullmatch(r"[A-Za-z0-9._:-]{1,128}", value):
        raise SubscriptionError(422, "幂等键格式无效。")


def daily_check_key(day: date) -> str:
    return f"daily/{day.isoformat()}"


def _page(limit: int, offset: int) -> None:
    if not 1 <= limit <= 100 or offset < 0:
        raise SubscriptionError(422, "分页范围无效。")


def _snapshot_view(
    raw: dict[str, Any] | None,
    target: SubscriptionTarget,
    revision: str,
    representation: str,
    *,
    observation: bool = False,
) -> tuple[Snapshot | None, SnapshotStatus]:
    if raw is None:
        return None, "invalid" if isinstance(target, RoboflowTarget) else "not_saved"
    try:
        if isinstance(target, RoboflowTarget):
            rf = RoboflowSnapshot.model_validate(raw)
            if not rf.matches(target, revision, representation) or (
                observation and rf.package is not None
            ):
                return None, "invalid"
            return rf, "pending" if rf.package is None else "available"
        snapshot = HttpSnapshot.model_validate(raw)
        if not observation and (
            revision != "sha256-" + snapshot.content_sha256
            or representation != "original"
        ):
            return None, "invalid"
        return snapshot, "available"
    except ValueError:
        return None, "invalid"


def _observation_view(
    observation: UpstreamObservation, target: dict[str, Any]
) -> ObservationRead:
    snapshot, status = _snapshot_view(
        observation.snapshot,
        TARGET.validate_python(target),
        observation.revision,
        observation.representation,
        observation=True,
    )
    return ObservationRead(
        id=observation.id,
        check_id=observation.check_id,
        acquisition_task_id=observation.acquisition_task_id,
        revision=observation.revision,
        representation=observation.representation,
        snapshot=snapshot,
        snapshot_status=status,
        upstream_updated_at=observation.upstream_updated_at,
        observed_at=observation.observed_at,
    )


class Subscriptions:
    def __init__(self, engine: Engine, *, roboflow_configured: bool = False) -> None:
        self.engine = engine
        self.sessions = sessionmaker(engine, expire_on_commit=False)
        self.roboflow_configured = roboflow_configured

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

    @staticmethod
    def _hf_target_configured(session: Session, sub: Subscription) -> bool:
        """HF 目标是否已可执行：来源绑定 HF、契约合法、资产种类相容。

        与 OfficialAcquisitions._hf_target 使用同一组判据；此处不查网络，
        只表示配置自洽，不代表上游健康。
        """
        from kei.acquisition import huggingface
        from kei.contracts.subscriptions import HuggingFaceTarget

        source = session.get(Source, sub.source_id)
        asset = session.get(Asset, sub.asset_id)
        if source is None or asset is None or asset.source_id != source.id:
            return False
        if not huggingface.origin_matches(source.origin_url):
            return False
        try:
            target = HuggingFaceTarget.model_validate(sub.target)
        except ValueError:
            return False
        return asset.kind == huggingface.asset_kind_for(target.path)

    @staticmethod
    def _roboflow_target(session: Session, sub: Subscription) -> RoboflowTarget | None:
        try:
            target = RoboflowTarget.model_validate(sub.target)
        except ValueError:
            return None
        source = session.get(Source, sub.source_id)
        asset = session.get(Asset, sub.asset_id)
        origin = f"https://universe.roboflow.com/{target.workspace}/{target.project}"
        if (
            source is None
            or source.origin_url not in (origin, origin + "/")
            or asset is None
            or asset.source_id != source.id
            or asset.kind != "image"
        ):
            return None
        return target

    def _subscription_view(
        self, session: Session, sub: Subscription
    ) -> SubscriptionRead:
        source = session.get(Source, sub.source_id)
        asset = session.get(Asset, sub.asset_id)
        resource = RESOURCES.get(str(sub.target.get("resource", "")))
        configured = bool(
            sub.target.get("kind") == "official_http"
            and resource is not None
            and source is not None
            and source.origin_url == resource.origin_url
            and asset is not None
            and asset.kind == resource.asset_kind
        )
        if not configured and sub.target.get("kind") == "huggingface":
            # HF 是否就绪跟随与获取侧同一判定，避免读模型与实际能力不一致。
            configured = self._hf_target_configured(session, sub)
        if not configured and sub.target.get("kind") == "roboflow":
            configured = (
                self.roboflow_configured
                and self._roboflow_target(session, sub) is not None
            )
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
            connector_status="ready" if configured else "not_connected",
            source_name=source.name if source is not None else None,
            asset_name=asset.name if asset is not None else None,
            source_retry_not_before=(
                source.acquisition_retry_not_before if source is not None else None
            ),
        )

    @staticmethod
    def _task_view(task: AcquisitionTask) -> AcquisitionTaskRead:
        target = TARGET.validate_python(task.target)
        snapshot, snapshot_status = _snapshot_view(
            task.snapshot, target, task.revision, task.representation
        )
        return AcquisitionTaskRead(
            id=task.id,
            subscription_id=task.subscription_id,
            target=target,
            revision=task.revision,
            representation=task.representation,
            upstream_updated_at=task.upstream_updated_at,
            status=cast(Literal["discovered"], task.status),
            created_at=task.created_at,
            snapshot=snapshot,
            snapshot_status=snapshot_status,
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
        observations = session.execute(
            select(UpstreamObservation, AcquisitionTask.target)
            .join(
                AcquisitionTask,
                AcquisitionTask.id == UpstreamObservation.acquisition_task_id,
            )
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
                    retry_not_before=a.retry_not_before,
                    scheduler_run_id=a.scheduler_run_id,
                )
                for a in attempts
            ],
            observations=[_observation_view(row[0], row[1]) for row in observations],
        )

    def create(
        self,
        data: SubscriptionCreate,
        key: str,
        *,
        session: Session | None = None,
        reuse_target: bool = False,
    ) -> SubscriptionRead:
        _key(key)
        # Keep legacy fingerprints for requests binding an existing asset.
        fingerprint = _digest(data.model_dump(mode="json", exclude_none=True))
        target = data.target.model_dump(mode="json")
        target_sha = _digest(target)
        with (
            self.sessions.begin()
            if session is None
            else nullcontext(session) as session
        ):
            same_target = None
            if reuse_target:
                # Existing check workers lock the subscription before its source.
                same_target = session.scalar(
                    select(Subscription)
                    .where(
                        Subscription.source_id == data.source_id,
                        Subscription.target_sha256 == target_sha,
                    )
                    .order_by(Subscription.created_at, Subscription.id)
                    .limit(1)
                    .with_for_update()
                )
            source = session.scalar(
                select(Source).where(Source.id == data.source_id).with_for_update()
            )
            if source is None:
                raise SubscriptionError(404, "来源不存在。")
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
            if same_target is not None:
                if same_target.schedule != data.schedule:
                    raise SubscriptionError(409, "已有同源同目标订阅的检查计划不同。")
                return self._subscription_view(session, same_target)
            if data.asset_id is None:
                asset = Asset(
                    source_id=source.id,
                    name=data.new_asset_name,
                    kind=self._new_asset_kind(source, data.target),
                )
                session.add(asset)
                session.flush()
            else:
                existing_asset = session.get(Asset, data.asset_id)
                if existing_asset is None:
                    raise SubscriptionError(404, "目标资产不存在。")
                if existing_asset.source_id != source.id:
                    raise SubscriptionError(409, "订阅和目标资产必须属于同一来源。")
                asset = existing_asset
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

    @staticmethod
    def _new_asset_kind(source: Source, target: SubscriptionTarget) -> str:
        if target.kind == "official_http":
            resource = RESOURCES.get(target.resource)
            if resource and resource.origin_url == source.origin_url:
                return resource.asset_kind
        elif target.kind == "huggingface":
            from kei.acquisition import huggingface

            if huggingface.origin_matches(source.origin_url):
                return huggingface.asset_kind_for(target.path)
        else:
            origin = (
                f"https://universe.roboflow.com/{target.workspace}/{target.project}"
            )
            if source.origin_url in (origin, origin + "/"):
                return "image"
        raise SubscriptionError(422, "来源与目标资源不相容，请重新选择。")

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

    def create_check(
        self,
        subscription_id: UUID,
        key: str,
        *,
        session: Session | None = None,
        reuse_active: bool = False,
    ) -> SubscriptionCheckRead:
        _key(key)
        return self._create_check(
            subscription_id,
            key,
            daily=False,
            session=session,
            reuse_active=reuse_active,
        )

    def create_daily_check(
        self, subscription_id: UUID, day: date
    ) -> SubscriptionCheckRead:
        return self._create_check(subscription_id, daily_check_key(day), daily=True)

    def _create_check(
        self,
        subscription_id: UUID,
        key: str,
        *,
        daily: bool,
        session: Session | None = None,
        reuse_active: bool = False,
    ) -> SubscriptionCheckRead:
        with (
            self.sessions.begin()
            if session is None
            else nullcontext(session) as session
        ):
            sub = self._sub(session, subscription_id, lock=True)
            self._require_allowed(session, sub)
            if daily and (sub.schedule != "daily" or not sub.enabled):
                raise SubscriptionError(409, "订阅当前没有启用每日检查。")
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
                if reuse_active:
                    return self._check_view(session, self._check(session, active))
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
            if latest.retry_not_before and utc_now() < latest.retry_not_before:
                raise SubscriptionError(409, "尚未到上游允许的重试时间。")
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
        with advisory_lease(
            self.engine, lease_key(b"subscription-check:", subscription_id)
        ) as connection:
            if connection is None:
                raise SubscriptionError(409, "已有执行者持有该订阅检查。")
            yield connection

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
        self,
        check_id: UUID,
        checker: Checker | None = None,
        *,
        scheduler_run_id: UUID | None = None,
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
                    permitted = self._allowed(session, sub, lock=True)
                    current = sub.checkpoint_revision == check.checkpoint_revision
                    if permitted and current and cooling_down(session, sub.source_id):
                        raise SubscriptionError(429, MESSAGES["rate_limited"])
                    attempt.status, attempt.started_at = "running", utc_now()
                    attempt.scheduler_run_id = scheduler_run_id
                    target = TARGET.validate_python(sub.target)
                    if isinstance(target, RoboflowTarget):
                        permitted = (
                            permitted and self._roboflow_target(session, sub) == target
                        )
                    frozen_target = target.model_dump(mode="json")
                    checkpoint = check.checkpoint_before
                failure: str | None = None
                retry_not_before: datetime | None = None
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
                        for version in result.versions:
                            snapshot = version.snapshot
                            if isinstance(target, RoboflowTarget):
                                if not isinstance(
                                    snapshot, RoboflowSnapshot
                                ) or not snapshot.matches(
                                    target, version.revision, version.representation
                                ):
                                    raise CheckFailure("invalid_result")
                            elif isinstance(snapshot, RoboflowSnapshot):
                                raise CheckFailure("invalid_result")
                    except CheckFailure as error:
                        failure = (
                            error.code if error.code in MESSAGES else "checker_failed"
                        )
                        retry_not_before = error.retry_not_before
                    except (ValidationError, ValueError, TypeError):
                        failure = "invalid_result"
                    except Exception:
                        failure = "checker_failed"
                require_lease(connection)
                session.expire_all()
                with session.begin():
                    sub = self._sub(session, check.subscription_id, lock=True)
                    if not self._allowed(session, sub, lock=True) or (
                        isinstance(target, RoboflowTarget)
                        and self._roboflow_target(session, sub) != target
                    ):
                        failure = "source_not_allowed"
                    elif sub.checkpoint_revision != check.checkpoint_revision:
                        failure = "checkpoint_changed"
                    finished = utc_now()
                    if failure is not None:
                        attempt.status, attempt.error_code = "failed", failure
                        attempt.error_message = MESSAGES[failure]
                        attempt.retry_not_before = retry_not_before
                        if retry_not_before is not None:
                            defer_source(session, sub.source_id, retry_not_before)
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
                                    snapshot=(
                                        version.snapshot.model_dump(mode="json")
                                        if version.snapshot
                                        else None
                                    ),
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
                                    snapshot=(
                                        version.snapshot.model_dump(mode="json")
                                        if version.snapshot
                                        else None
                                    ),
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
