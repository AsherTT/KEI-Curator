"""官方响应固定后再获取；所有获取尝试复用同一不可变快照。"""

import hashlib
import json
import re
import shutil
from collections.abc import Iterator
from contextlib import contextmanager, nullcontext, suppress
from datetime import timedelta
from pathlib import Path
from time import monotonic
from typing import cast
from urllib.parse import urlsplit
from uuid import UUID

from sqlalchemy import Connection, Engine, select
from sqlalchemy.exc import DBAPIError
from sqlalchemy.orm import Session, sessionmaker

from kei.acquisition import huggingface, official, roboflow
from kei.acquisition.backoff import cooling_down, defer_source
from kei.adapters.blobs import BlobIntegrityError
from kei.adapters.database import (
    AcquisitionAttempt,
    AcquisitionTask,
    Asset,
    Source,
    Subscription,
    SubscriptionCheck,
    utc_now,
)
from kei.adapters.leases import LeaseLost, advisory_lease, lease_key, require_lease
from kei.contracts.catalog import ImportMetadata
from kei.contracts.subscriptions import (
    AcquisitionAttemptRead,
    AcquisitionRead,
    AcquisitionStatus,
    AcquisitionSummary,
    CheckResult,
    CheckStatus,
    DiscoveredVersion,
    HttpSnapshot,
    HuggingFaceTarget,
    RoboflowExportState,
    RoboflowPackage,
    RoboflowSnapshot,
    RoboflowTarget,
    Snapshot,
    SubscriptionCheckRead,
    SubscriptionTarget,
)
from kei.modules.catalog import Catalog, CatalogError
from kei.modules.subscriptions import (
    MESSAGES,
    CheckFailure,
    SubscriptionError,
    Subscriptions,
)
from kei.processing.annotations import AnnotationProcessor
from kei.processing.documents import DocumentError

ERRORS = {
    **MESSAGES,
    "source_not_allowed": "来源许可、资源或资产绑定不允许本次获取。",
    "snapshot_unavailable": "固定响应快照缺失或校验失败，未导入原件。",
    "import_failed": "固定快照导入失败，可在核对原因后重试。",
    "worker_interrupted": "原获取执行者已退出，可沿用固定快照重试。",
}


class SnapshotUnavailable(SubscriptionError):
    def __init__(self) -> None:
        super().__init__(409, ERRORS["snapshot_unavailable"])


class OfficialAcquisitions:
    def __init__(
        self,
        engine: Engine,
        catalog: Catalog,
        *,
        hf_proxy: str | None = None,
        roboflow_key: str | None = None,
    ) -> None:
        self.engine, self.catalog = engine, catalog
        self.sessions = sessionmaker(engine, expire_on_commit=False)
        self.subscriptions = Subscriptions(
            engine, roboflow_configured=bool(roboflow_key)
        )
        # 显式回环代理，供本机不可直连 HF 的场景；默认 None 表示直连。
        self.hf_proxy = hf_proxy
        self.roboflow_key = roboflow_key

    @staticmethod
    def _resource(
        session: Session, sub: Subscription
    ) -> official.OfficialResource | None:
        resource = official.RESOURCES.get(str(sub.target.get("resource", "")))
        source = session.get(Source, sub.source_id)
        asset = session.get(Asset, sub.asset_id)
        if (
            sub.target.get("kind") != "official_http"
            or resource is None
            or source is None
            or source.origin_url != resource.origin_url
            or asset is None
            or asset.source_id != source.id
            or asset.kind != resource.asset_kind
        ):
            return None
        return resource

    @staticmethod
    def _hf_target(session: Session, sub: Subscription) -> huggingface.HFTarget | None:
        """HF 订阅：来源必须绑定 huggingface.co，资产种类与文件类型相容。"""
        if sub.target.get("kind") != "huggingface":
            return None
        source = session.get(Source, sub.source_id)
        asset = session.get(Asset, sub.asset_id)
        if source is None or asset is None or asset.source_id != source.id:
            return None
        if not huggingface.origin_matches(source.origin_url):
            return None
        try:
            target = HuggingFaceTarget.model_validate(sub.target)
        except ValueError:
            return None
        if asset.kind != huggingface.asset_kind_for(target.path):
            return None
        return huggingface.HFTarget(target.repo_id, target.path, target.revision)

    def _hf_check(self, target: huggingface.HFTarget) -> CheckResult:
        """解析可变分支为固定 SHA，按该 SHA 取单文件并写 CAS。

        排队后的目标已固定：恢复时不再重新解析 main。
        """
        proxy = self.hf_proxy
        deadline = monotonic() + huggingface.TOTAL_TIMEOUT
        try:
            repo = huggingface.resolve_commit(
                target.repo_id, target.revision, proxy=proxy, deadline=deadline
            )
            # 预算与存在性在下载前判定，超限直接拒绝。
            huggingface.check_file(
                repo.repo_id,
                target.path,
                repo.commit_sha,
                proxy=proxy,
                deadline=deadline,
            )
            result = huggingface.fetch_file(
                repo.repo_id,
                target.path,
                repo.commit_sha,
                proxy=proxy,
                deadline=deadline,
            )
        except huggingface.HuggingFaceError as error:
            raise CheckFailure(error.code, error.retry_not_before) from None
        if monotonic() >= deadline:
            raise CheckFailure("request_timeout")
        snapshot = result.snapshot
        if (
            hashlib.sha256(result.content).hexdigest() != snapshot.content_sha256
            or len(result.content) != snapshot.byte_size
        ):
            raise CheckFailure("invalid_response")
        self.catalog.blobs.write(result.content)
        return CheckResult(
            versions=[
                DiscoveredVersion(
                    revision="sha256-" + snapshot.content_sha256,
                    upstream_updated_at=repo.last_modified,
                    snapshot=snapshot,
                )
            ],
            checkpoint=repo.commit_sha + ":" + snapshot.content_sha256,
        )

    def check(
        self, check_id: UUID, *, scheduler_run_id: UUID | None = None
    ) -> SubscriptionCheckRead:
        with self.sessions() as session:
            check = session.get(SubscriptionCheck, check_id)
            if check is None:
                raise SubscriptionError(404, "检查任务不存在。")
            sub = session.get(Subscription, check.subscription_id)
            assert sub is not None
            resource = self._resource(session, sub)
            hf_target = self._hf_target(session, sub)

        def checker(target: SubscriptionTarget, checkpoint: str | None) -> CheckResult:
            if isinstance(target, RoboflowTarget):
                if self.roboflow_key is None:
                    raise CheckFailure("credential_unavailable")
                try:
                    return roboflow.discover(target, self.roboflow_key)
                except roboflow.RoboflowError as error:
                    raise CheckFailure(error.code, error.retry_not_before) from None
            if hf_target is not None:
                return self._hf_check(hf_target)
            if resource is None:
                raise CheckFailure("connector_unavailable")
            try:
                result = official.fetch(resource)
            except official.OfficialHTTPError as error:
                raise CheckFailure(error.code, error.retry_not_before) from None
            snapshot = result.snapshot
            if (
                hashlib.sha256(result.content).hexdigest() != snapshot.content_sha256
                or len(result.content) != snapshot.byte_size
            ):
                raise CheckFailure("invalid_response")
            self.catalog.blobs.write(result.content)
            return CheckResult(
                versions=[
                    DiscoveredVersion(
                        revision="sha256-" + snapshot.content_sha256,
                        upstream_updated_at=result.upstream_updated_at,
                        snapshot=snapshot,
                    )
                ],
                checkpoint=snapshot.content_sha256,
            )

        return self.subscriptions.execute(
            check_id, checker, scheduler_run_id=scheduler_run_id
        )

    @staticmethod
    def _task(
        session: Session, task_id: UUID, *, lock: bool = False
    ) -> AcquisitionTask:
        query = select(AcquisitionTask).where(AcquisitionTask.id == task_id)
        if lock:
            query = query.with_for_update()
        task = session.scalar(query)
        if task is None:
            raise SubscriptionError(404, "待获取任务不存在。")
        return task

    @staticmethod
    def _latest(session: Session, task_id: UUID) -> AcquisitionAttempt | None:
        return session.scalar(
            select(AcquisitionAttempt)
            .where(AcquisitionAttempt.task_id == task_id)
            .order_by(AcquisitionAttempt.number.desc())
            .limit(1)
        )

    def _view(self, session: Session, task: AcquisitionTask) -> AcquisitionRead:
        attempts = list(
            session.scalars(
                select(AcquisitionAttempt)
                .where(AcquisitionAttempt.task_id == task.id)
                .order_by(AcquisitionAttempt.number)
            )
        )
        return AcquisitionRead(
            task=Subscriptions._task_view(task),
            status=cast(
                AcquisitionStatus, attempts[-1].status if attempts else "not_requested"
            ),
            attempts=[
                AcquisitionAttemptRead(
                    id=a.id,
                    task_id=a.task_id,
                    number=a.number,
                    status=cast(CheckStatus, a.status),
                    created_at=a.created_at,
                    started_at=a.started_at,
                    finished_at=a.finished_at,
                    error_code=a.error_code,
                    error_message=a.error_message,
                    asset_version_id=a.asset_version_id,
                    roboflow_export_state=self._export_view(a),
                    scheduler_run_id=a.scheduler_run_id,
                )
                for a in attempts
            ],
        )

    @staticmethod
    def _export_view(attempt: AcquisitionAttempt) -> RoboflowExportState | None:
        if attempt.roboflow_export_state is None:
            return None
        try:
            return RoboflowExportState.model_validate(attempt.roboflow_export_state)
        except ValueError:
            return None

    def get(self, task_id: UUID) -> AcquisitionRead:
        with self.sessions() as session:
            return self._view(session, self._task(session, task_id))

    def list_recent(
        self,
        limit: int,
        offset: int,
        subscription_id: UUID | None = None,
        *,
        needs_recovery: bool = False,
    ) -> list[AcquisitionSummary]:
        latest = (
            select(AcquisitionAttempt.id)
            .where(AcquisitionAttempt.task_id == AcquisitionTask.id)
            .order_by(AcquisitionAttempt.number.desc())
            .limit(1)
            .correlate(AcquisitionTask)
            .scalar_subquery()
        )
        query = (
            select(
                AcquisitionTask,
                Subscription.name,
                AcquisitionAttempt.status,
                AcquisitionAttempt.number,
            )
            .join(Subscription, AcquisitionTask.subscription_id == Subscription.id)
            .outerjoin(AcquisitionAttempt, AcquisitionAttempt.id == latest)
        )
        if subscription_id is not None:
            query = query.where(AcquisitionTask.subscription_id == subscription_id)
        if needs_recovery:
            query = query.where(
                AcquisitionAttempt.status.in_(("failed", "interrupted"))
            )
        with self.sessions() as session:
            rows = session.execute(
                query.order_by(AcquisitionTask.created_at.desc(), AcquisitionTask.id)
                .limit(limit)
                .offset(offset)
            )
            return [
                AcquisitionSummary(
                    id=task.id,
                    subscription_id=task.subscription_id,
                    subscription_name=name,
                    target_kind=task.target["kind"],
                    revision=task.revision,
                    representation=task.representation,
                    created_at=task.created_at,
                    status=cast(AcquisitionStatus, status or "not_requested"),
                    attempt_number=number or 0,
                )
                for task, name, status, number in rows
            ]

    def _validate(
        self, session: Session, task: AcquisitionTask
    ) -> tuple[Subscription, Snapshot]:
        sub = session.get(Subscription, task.subscription_id)
        if sub is None:
            raise SubscriptionError(409, ERRORS["source_not_allowed"])
        Subscriptions._require_allowed(session, sub)
        if sub.target.get("kind") == "roboflow":
            rf_target = Subscriptions._roboflow_target(session, sub)
            if rf_target is None:
                raise SubscriptionError(409, ERRORS["source_not_allowed"])
            if task.target != sub.target or task.snapshot is None:
                raise SnapshotUnavailable()
            try:
                rf_snapshot = RoboflowSnapshot.model_validate(task.snapshot)
            except ValueError:
                raise SnapshotUnavailable() from None
            if not rf_snapshot.matches(rf_target, task.revision, task.representation):
                raise SnapshotUnavailable()
            return sub, rf_snapshot
        resource = self._resource(session, sub)
        hf_target = self._hf_target(session, sub)
        if resource is None and hf_target is None:
            raise SubscriptionError(409, ERRORS["source_not_allowed"])
        if task.target != sub.target or task.snapshot is None:
            raise SnapshotUnavailable()
        try:
            snapshot = HttpSnapshot.model_validate(task.snapshot)
        except ValueError:
            raise SnapshotUnavailable() from None
        final = urlsplit(snapshot.final_url)
        common_ok = (
            task.revision == "sha256-" + snapshot.content_sha256
            and task.representation == "original"
            and final.scheme == "https"
            and final.port in (None, 443)
            and not final.fragment
            and final.username is None
            and final.password is None
        )
        if not common_ok:
            raise SnapshotUnavailable()
        if hf_target is not None:
            # requested_url 已持久化检查时解析的提交；获取不能再解析可变分支。
            prefix = f"{huggingface.ORIGIN}/datasets/{hf_target.repo_id}/resolve/"
            commit_sha = snapshot.requested_url.removeprefix(prefix).partition("/")[0]
            explicitly_pinned = re.fullmatch(r"[0-9a-f]{40}", hf_target.revision)
            if (
                explicitly_pinned is not None and commit_sha != hf_target.revision
            ) or not huggingface.snapshot_matches(
                snapshot,
                repo_id=hf_target.repo_id,
                path=hf_target.path,
                commit_sha=commit_sha,
            ):
                raise SnapshotUnavailable()
            return sub, snapshot
        assert resource is not None
        if (
            snapshot.requested_url != resource.url
            or snapshot.filename != resource.filename
            or final.hostname not in resource.allowed_hosts
            or final.query
        ):
            raise SnapshotUnavailable()
        return sub, snapshot

    def request(
        self,
        task_id: UUID,
        *,
        session: Session | None = None,
        retry_failed: bool = True,
    ) -> AcquisitionRead:
        with (
            self.sessions.begin()
            if session is None
            else nullcontext(session) as session
        ):
            task = self._task(session, task_id, lock=True)
            _, snapshot = self._validate(session, task)
            previous = self._latest(session, task.id)
            if previous is not None and (
                not retry_failed
                or previous.status in ("queued", "running", "succeeded")
            ):
                return self._view(session, task)
            if previous is not None and isinstance(snapshot, RoboflowSnapshot):
                state = self._export_view(previous)
                if state is None and previous.roboflow_export_state is not None:
                    raise SnapshotUnavailable()
                if (
                    state
                    and state.retry_not_before
                    and utc_now() < state.retry_not_before
                ):
                    raise SubscriptionError(429, ERRORS["rate_limited"])
            session.add(
                AcquisitionAttempt(
                    task_id=task.id,
                    number=previous.number + 1 if previous else 1,
                    status="queued",
                )
            )
            session.flush()
            return self._view(session, task)

    def _roboflow_stage(self, task_id: UUID) -> Path:
        folder = self.catalog.blobs.root / "roboflow-staging" / str(task_id)
        if folder.resolve() != folder:
            raise roboflow.RoboflowError("invalid_package")
        return folder

    def _clear_roboflow_stage(self, task_id: UUID) -> None:
        folder = self._roboflow_stage(task_id)
        try:
            shutil.rmtree(folder)
        except FileNotFoundError:
            pass

    def _fetch_roboflow(
        self,
        connection: Connection,
        source_id: UUID,
        task_id: UUID,
        attempt_id: UUID,
        snapshot: RoboflowSnapshot,
        state: RoboflowExportState,
    ) -> RoboflowSnapshot:
        key = self.roboflow_key
        if key is None:
            raise roboflow.RoboflowError("credential_unavailable")

        def record(value: RoboflowExportState) -> None:
            require_lease(connection)
            with Session(connection) as session, session.begin():
                attempt = session.get(AcquisitionAttempt, attempt_id)
                assert attempt is not None and attempt.status == "running"
                attempt.roboflow_export_state = value.model_dump(mode="json")
                if value.retry_not_before is not None:
                    defer_source(session, source_id, value.retry_not_before)

        root = self._roboflow_stage(task_id)
        folder = root / str(attempt_id)
        if folder.resolve() != folder:
            raise roboflow.RoboflowError("invalid_package")
        folder.mkdir(parents=True, exist_ok=False)
        try:
            limit = min(self.catalog.max_upload_bytes, roboflow.MAX_EXPORT)
            output = roboflow.fetch_export(snapshot, key, folder, limit, state, record)
            fetched_at = utc_now()
            inspection_budget = min(
                60, int((state.deadline - fetched_at).total_seconds())
            )
            if inspection_budget <= 0:
                raise roboflow.RoboflowError("request_timeout")
            with output.open("rb") as stream:
                data = stream.read(limit + 1)
            if not 0 < len(data) <= limit:
                raise roboflow.RoboflowError("file_too_large")
            sha = hashlib.sha256(data).hexdigest()
            manifest, images = AnnotationProcessor().inspect_roboflow(
                output, snapshot.format, inspection_budget
            )
            if key.encode() in manifest or key.encode() in data:
                raise roboflow.RoboflowError("invalid_package")
            if json.loads(manifest)["source"] != {"sha256": sha, "bytes": len(data)}:
                raise roboflow.RoboflowError("invalid_package")
            if utc_now() >= state.deadline:
                raise roboflow.RoboflowError("request_timeout")
            manifest_sha = hashlib.sha256(manifest).hexdigest()
            package = RoboflowPackage.model_validate(
                {
                    "filename": snapshot.filename,
                    "content_sha256": sha,
                    "byte_size": len(data),
                    "fetched_at": fetched_at,
                    "manifest_sha256": manifest_sha,
                    "manifest_byte_size": len(manifest),
                    "images_by_split": images,
                }
            )
            self.catalog.blobs.write(data)
            self.catalog.blobs.write(manifest)
        except DocumentError as error:
            if error.code == "document_timeout":
                code = "request_timeout"
            elif error.code in (
                "annotation_invalid",
                "annotation_limit_exceeded",
                "annotation_unsupported",
            ):
                code = "invalid_package"
            else:
                code = "package_inspector_unavailable"
            raise roboflow.RoboflowError(code) from None
        except (ValueError, KeyError, TypeError, OSError, BlobIntegrityError):
            raise roboflow.RoboflowError("invalid_package") from None
        finally:
            # A recovered attempt may already have created its own directory.
            with suppress(FileNotFoundError):
                shutil.rmtree(folder)
            with suppress(OSError):
                root.rmdir()
        require_lease(connection)
        with Session(connection) as session, session.begin():
            task = self._task(session, task_id, lock=True)
            _, current = self._validate(session, task)
            if current != snapshot:
                raise SnapshotUnavailable()
            pinned = snapshot.model_copy(update={"package": package})
            task.snapshot = pinned.model_dump(mode="json")
        return pinned

    @contextmanager
    def _lock(self, task_id: UUID) -> Iterator[Connection]:
        with advisory_lease(
            self.engine, lease_key(b"acquisition-fetch:", task_id)
        ) as connection:
            if connection is None:
                raise SubscriptionError(409, "已有执行者持有该固定获取任务。")
            yield connection

    def execute(
        self, task_id: UUID, *, scheduler_run_id: UUID | None = None
    ) -> AcquisitionRead:
        with self._lock(task_id) as connection:
            failure: str | None = None
            snapshot: Snapshot | None = None
            state: RoboflowExportState | None = None
            with Session(connection) as session, session.begin():
                task = self._task(session, task_id, lock=True)
                attempt = self._latest(session, task_id)
                if attempt is None:
                    raise SubscriptionError(409, "请先申请获取固定任务。")
                if attempt.status == "succeeded":
                    return self._view(session, task)
                if attempt.status != "queued":
                    raise SubscriptionError(409, "获取未排队，请先恢复或重新申请。")
                attempt.status, attempt.started_at = "running", utc_now()
                attempt.scheduler_run_id = scheduler_run_id
                attempt_id = attempt.id
                try:
                    sub, snapshot = self._validate(session, task)
                    asset_id = sub.asset_id
                    source_id = sub.source_id
                except SnapshotUnavailable:
                    failure = "snapshot_unavailable"
                except SubscriptionError:
                    failure = "source_not_allowed"
                else:
                    if (
                        isinstance(snapshot, RoboflowSnapshot)
                        and snapshot.package is None
                    ):
                        if cooling_down(session, source_id):
                            raise SubscriptionError(429, ERRORS["rate_limited"])
                        state = RoboflowExportState(
                            phase="waiting",
                            deadline=attempt.started_at
                            + timedelta(seconds=roboflow.EXPORT_SECONDS),
                        )
                        attempt.roboflow_export_state = state.model_dump(mode="json")
            version_id: UUID | None = None
            if failure is None:
                assert snapshot is not None
                try:
                    stored: HttpSnapshot | RoboflowPackage
                    if isinstance(snapshot, RoboflowSnapshot):
                        if snapshot.package is None:
                            assert state is not None
                            snapshot = self._fetch_roboflow(
                                connection,
                                source_id,
                                task_id,
                                attempt_id,
                                snapshot,
                                state,
                            )
                        assert snapshot.package is not None
                        stored = snapshot.package
                        self.catalog.blobs.verify(
                            stored.manifest_sha256, stored.manifest_byte_size
                        )
                        upstream = f"{snapshot.revision}:{snapshot.format}"
                    else:
                        stored = snapshot
                        upstream = "sha256-" + snapshot.content_sha256
                    path = self.catalog.blobs.verify(
                        stored.content_sha256, stored.byte_size
                    )
                    with path.open("rb") as stream:
                        content = stream.read(stored.byte_size + 1)
                    if (
                        len(content) != stored.byte_size
                        or hashlib.sha256(content).hexdigest() != stored.content_sha256
                    ):
                        raise BlobIntegrityError()
                    version = self.catalog.import_version(
                        asset_id,
                        content,
                        "acquire:" + str(task_id),
                        ImportMetadata(
                            filename=stored.filename,
                            upstream_version=upstream,
                        ),
                        require_source_allowed=True,
                        connection=connection,
                    )
                    version_id = version.id
                except (SnapshotUnavailable, BlobIntegrityError, OSError):
                    failure = "snapshot_unavailable"
                except roboflow.RoboflowError as error:
                    failure = error.code if error.code in ERRORS else "import_failed"
                except SubscriptionError:
                    failure = "source_not_allowed"
                except CatalogError as error:
                    failure = (
                        "source_not_allowed" if error.status == 403 else "import_failed"
                    )
                except (DBAPIError, LeaseLost):
                    raise
                except Exception:
                    failure = "import_failed"
            require_lease(connection)
            with Session(connection) as session, session.begin():
                task = self._task(session, task_id, lock=True)
                attempt = session.get(AcquisitionAttempt, attempt_id)
                assert attempt is not None and attempt.status == "running"
                attempt.finished_at = utc_now()
                if failure:
                    attempt.status, attempt.error_code = "failed", failure
                    attempt.error_message = ERRORS[failure]
                else:
                    attempt.status, attempt.asset_version_id = "succeeded", version_id
                session.flush()
                return self._view(session, task)

    def recover(self, task_id: UUID) -> AcquisitionRead:
        with (
            self._lock(task_id) as connection,
            Session(connection) as session,
            session.begin(),
        ):
            task = self._task(session, task_id, lock=True)
            attempt = self._latest(session, task_id)
            if attempt is None or attempt.status != "running":
                raise SubscriptionError(409, "没有需要恢复的执行中获取。")
            if task.target.get("kind") == "roboflow":
                try:
                    self._clear_roboflow_stage(task_id)
                except (OSError, roboflow.RoboflowError):
                    raise SubscriptionError(409, "该任务暂存目录暂不可清理。") from None
            attempt.status, attempt.finished_at = "interrupted", utc_now()
            attempt.error_code = "worker_interrupted"
            attempt.error_message = ERRORS["worker_interrupted"]
            session.flush()
            return self._view(session, task)
