"""集中管理固定输入、运行尝试和派生血缘；不决定发布或下载许可。"""

import hashlib
import json
import re
import time
from collections.abc import Iterator
from contextlib import contextmanager
from datetime import UTC
from typing import Any, cast
from uuid import UUID

from sqlalchemy import Connection, Engine, create_engine, select, text
from sqlalchemy.exc import OperationalError
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import NullPool

from kei.adapters.blobs import BlobIntegrityError, BlobStore
from kei.adapters.database import (
    AssetVersion,
    ProcessingArtifact,
    ProcessingAttempt,
    ProcessingRun,
    utc_now,
)
from kei.contracts.processing import (
    AnnotationConfig,
    AttemptStatus,
    ManifestConfig,
    PdfConfig,
    ProcessingArtifactRead,
    ProcessingAttemptRead,
    ProcessingRequest,
    ProcessingRunRead,
    XlsxConfig,
)
from kei.processing.annotations import AnnotationProcessor
from kei.processing.documents import DocumentError, DocumentProcessor
from kei.processing.manifest import manifest_outputs
from kei.processing.tables import TableProcessor

RULE_VERSION = "m3-integrity-1"
PDF_RULE_VERSION = "m3-pdf-1"
PDF_PROCESSOR_VERSION = "2.150.0"
PDF_MODEL_NAME = "docling-cpu-bundle"
XLSX_RULE_VERSION = "m3-xlsx-1"
XLSX_PROCESSOR_VERSION = "3.1.5"
ANNOTATION_RULE_VERSION = "m3-detection-1"


class ProcessingError(Exception):
    def __init__(self, status: int, detail: str) -> None:
        super().__init__(detail)
        self.status = status
        self.detail = detail


def _digest(value: dict[str, Any]) -> str:
    return hashlib.sha256(
        json.dumps(value, ensure_ascii=False, sort_keys=True).encode("utf-8")
    ).hexdigest()


class Processing:
    def __init__(
        self,
        engine: Engine,
        blobs: BlobStore,
        max_input_bytes: int = 10 * 1024 * 1024,
        documents: DocumentProcessor | None = None,
        tables: TableProcessor | None = None,
        annotations: AnnotationProcessor | None = None,
    ) -> None:
        self.engine = engine
        self.sessions = sessionmaker(engine, expire_on_commit=False)
        self.blobs = blobs
        self.max_input_bytes = max_input_bytes
        self.documents = documents if documents is not None else DocumentProcessor()
        self.tables = tables if tables is not None else TableProcessor()
        self.annotations = (
            annotations if annotations is not None else AnnotationProcessor()
        )

    def create(
        self, version_id: UUID, data: ProcessingRequest, key: str
    ) -> ProcessingRunRead:
        if not re.fullmatch(r"[A-Za-z0-9._:-]{1,128}", key):
            raise ProcessingError(422, "幂等键格式无效。")
        config = data.config.model_dump(mode="json")
        with self.sessions.begin() as session:
            version = session.scalar(
                select(AssetVersion)
                .where(AssetVersion.id == version_id)
                .with_for_update()
            )
            if version is None:
                raise ProcessingError(404, "输入版本不存在。")
            if version.byte_size > self.max_input_bytes:
                raise ProcessingError(413, "输入超过本阶段加工大小限制。")
            rule_version = RULE_VERSION
            model_name = None
            model_revision = None
            fingerprint_data = {**data.model_dump(mode="json"), "rule": rule_version}
            if data.processor_name == "docling-pdf":
                if not version.original_filename.lower().endswith(".pdf"):
                    raise ProcessingError(415, "PDF加工需要文件名以.pdf结尾的原件。")
                try:
                    model_revision = self.documents.identity()
                except DocumentError as exc:
                    raise ProcessingError(503, exc.detail) from exc
                rule_version = PDF_RULE_VERSION
                model_name = PDF_MODEL_NAME
                fingerprint_data.update(
                    rule=rule_version,
                    model_name=model_name,
                    model_revision=model_revision,
                )
            elif data.processor_name == "xlsx-semantic":
                if not version.original_filename.lower().endswith(".xlsx"):
                    raise ProcessingError(415, "表格加工需要文件名以.xlsx结尾的原件。")
                try:
                    runtime_revision = self.tables.identity()
                except DocumentError as exc:
                    raise ProcessingError(503, exc.detail) from exc
                rule_version = XLSX_RULE_VERSION
                config["runtime_sha256"] = runtime_revision
                fingerprint_data.update(
                    rule=rule_version, runtime_sha256=runtime_revision
                )
            elif data.processor_name == "detection-package":
                if not version.original_filename.lower().endswith(".zip"):
                    raise ProcessingError(415, "标注加工需要文件名以.zip结尾的原件。")
                try:
                    runtime_revision = (
                        self.annotations.roboflow_identity()
                        if isinstance(data.config, AnnotationConfig)
                        and data.config.roboflow_yolo_layout
                        else self.annotations.identity()
                    )
                except DocumentError as exc:
                    raise ProcessingError(503, exc.detail) from exc
                rule_version = ANNOTATION_RULE_VERSION
                config["runtime_sha256"] = runtime_revision
                fingerprint_data.update(
                    rule=rule_version, runtime_sha256=runtime_revision
                )
            fingerprint = _digest(fingerprint_data)
            existing = session.scalar(
                select(ProcessingRun).where(
                    ProcessingRun.version_id == version_id,
                    ProcessingRun.idempotency_key == key,
                )
            )
            if existing is not None:
                if existing.request_digest != fingerprint:
                    raise ProcessingError(409, "幂等键已用于不同的加工请求。")
                return self._view(session, existing)
            run = ProcessingRun(
                version_id=version_id,
                idempotency_key=key,
                request_digest=fingerprint,
                input_sha256=version.content_sha256,
                input_byte_size=version.byte_size,
                processor_name=data.processor_name,
                processor_version=data.processor_version,
                rule_version=rule_version,
                model_name=model_name,
                model_revision=model_revision,
                config=config,
                config_sha256=_digest(config),
            )
            session.add(run)
            session.flush()
            session.add(ProcessingAttempt(run_id=run.id, number=1, status="queued"))
            session.flush()
            return self._view(session, run)

    def get(self, run_id: UUID) -> ProcessingRunRead:
        with self.sessions() as session:
            return self._view(session, self._run(session, run_id))

    def list(
        self, version_id: UUID, limit: int = 50, offset: int = 0
    ) -> list[ProcessingRunRead]:
        with self.sessions() as session:
            if session.get(AssetVersion, version_id) is None:
                raise ProcessingError(404, "输入版本不存在。")
            runs = session.scalars(
                select(ProcessingRun)
                .where(ProcessingRun.version_id == version_id)
                .order_by(ProcessingRun.created_at, ProcessingRun.id)
                .limit(limit)
                .offset(offset)
            )
            return [self._view(session, run) for run in runs]

    @staticmethod
    def _run(session: Session, run_id: UUID, lock: bool = False) -> ProcessingRun:
        query = select(ProcessingRun).where(ProcessingRun.id == run_id)
        if lock:
            query = query.with_for_update()
        run = session.scalar(query)
        if run is None:
            raise ProcessingError(404, "加工运行不存在。")
        return run

    @staticmethod
    def _latest(session: Session, run_id: UUID) -> ProcessingAttempt:
        attempt = session.scalar(
            select(ProcessingAttempt)
            .where(ProcessingAttempt.run_id == run_id)
            .order_by(ProcessingAttempt.number.desc())
            .limit(1)
        )
        if attempt is None:
            raise ProcessingError(409, "加工尝试记录缺失。")
        return attempt

    def _view(self, session: Session, run: ProcessingRun) -> ProcessingRunRead:
        history = []
        attempts = session.scalars(
            select(ProcessingAttempt)
            .where(ProcessingAttempt.run_id == run.id)
            .order_by(ProcessingAttempt.number)
        )
        for attempt in attempts:
            artifacts = []
            for artifact in session.scalars(
                select(ProcessingArtifact)
                .where(ProcessingArtifact.attempt_id == attempt.id)
                .order_by(ProcessingArtifact.name)
            ):
                error = None
                try:
                    self.blobs.verify(artifact.content_sha256, artifact.byte_size)
                except BlobIntegrityError:
                    error = "派生产物缺失或校验失败。"
                artifacts.append(
                    ProcessingArtifactRead(
                        id=artifact.id,
                        name=artifact.name,
                        kind=artifact.kind,
                        media_type=artifact.media_type,
                        content_sha256=artifact.content_sha256,
                        byte_size=artifact.byte_size,
                        source_locator=artifact.source_locator,
                        available=error is None,
                        availability_error=error,
                    )
                )
            history.append(
                ProcessingAttemptRead(
                    id=attempt.id,
                    number=attempt.number,
                    status=cast(AttemptStatus, attempt.status),
                    created_at=attempt.created_at.astimezone(UTC),
                    started_at=(
                        attempt.started_at.astimezone(UTC)
                        if attempt.started_at is not None
                        else None
                    ),
                    finished_at=(
                        attempt.finished_at.astimezone(UTC)
                        if attempt.finished_at is not None
                        else None
                    ),
                    error_code=attempt.error_code,
                    error_message=attempt.error_message,
                    quality_report=attempt.quality_report,
                    resources=attempt.resources,
                    artifacts=artifacts,
                )
            )
        if not history:
            raise ProcessingError(409, "加工尝试记录缺失。")
        return ProcessingRunRead(
            id=run.id,
            version_id=run.version_id,
            input_sha256=run.input_sha256,
            input_byte_size=run.input_byte_size,
            processor_name=run.processor_name,
            processor_version=run.processor_version,
            rule_version=run.rule_version,
            model_name=run.model_name,
            model_revision=run.model_revision,
            config=run.config,
            config_sha256=run.config_sha256,
            created_at=run.created_at.astimezone(UTC),
            status=history[-1].status,
            attempts=history,
        )

    def retry(self, run_id: UUID) -> ProcessingRunRead:
        with self.sessions.begin() as session:
            run = self._run(session, run_id, lock=True)
            latest = self._latest(session, run_id)
            if latest.status == "running":
                raise ProcessingError(409, "运行正在执行；中断后须先确认并恢复。")
            if latest.status in ("failed", "interrupted"):
                session.add(
                    ProcessingAttempt(
                        run_id=run_id, number=latest.number + 1, status="queued"
                    )
                )
                session.flush()
            return self._view(session, run)

    @contextmanager
    def _execution_lock(self, run_id: UUID) -> Iterator[Connection]:
        # Session locks must disappear on real connection close, not pool return.
        engine = create_engine(
            self.engine.url,
            poolclass=NullPool,
            hide_parameters=True,
            connect_args={"connect_timeout": 3},
        )
        key = int.from_bytes(hashlib.sha256(run_id.bytes).digest()[:8], signed=True)
        try:
            with engine.connect() as connection:
                acquired = connection.scalar(
                    text("SELECT pg_try_advisory_lock(:key)"), {"key": key}
                )
                connection.commit()
                if not acquired:
                    raise ProcessingError(409, "已有执行者持有该加工运行。")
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

    def recover(self, run_id: UUID) -> ProcessingRunRead:
        with self._execution_lock(run_id) as connection:
            with Session(connection, expire_on_commit=False) as session:
                with session.begin():
                    self._run(session, run_id, lock=True)
                    attempt = self._latest(session, run_id)
                    if attempt.status != "running":
                        raise ProcessingError(409, "没有需要恢复的执行中尝试。")
                    attempt.status = "interrupted"
                    attempt.finished_at = utc_now()
                    attempt.error_code = "worker_interrupted"
                    attempt.error_message = "执行者已退出；保留中断记录，可请求重试。"
        return self.get(run_id)

    def execute(self, run_id: UUID) -> ProcessingRunRead:
        with self._execution_lock(run_id) as connection:
            with Session(connection, expire_on_commit=False) as session:
                with session.begin():
                    run = self._run(session, run_id, lock=True)
                    attempt = self._latest(session, run_id)
                    if attempt.status == "succeeded":
                        return self._view(session, run)
                    if attempt.status != "queued":
                        raise ProcessingError(409, "任务未排队，请先恢复或请求重试。")
                    attempt.status = "running"
                    attempt.started_at = utc_now()
                    version = session.get(AssetVersion, run.version_id)
                    if version is None:
                        raise ProcessingError(409, "输入版本记录缺失。")
                start = time.perf_counter()
                stage = "input_integrity_error"
                report: dict[str, Any] = {
                    "rule_version": run.rule_version,
                    "integrity_status": "failed",
                    "semantic_status": "not_evaluated",
                    "checks": [],
                    "scope": "仅验证输入字节和追溯关系，不评估内容语义或发布资格。",
                }
                resources: dict[str, Any] = {}
                try:
                    if run.input_byte_size > self.max_input_bytes:
                        raise ProcessingError(413, "输入超过本阶段加工大小限制。")
                    if run.processor_name == "input-manifest":
                        if (
                            run.processor_version != "1"
                            or run.rule_version != RULE_VERSION
                            or run.model_name is not None
                            or run.model_revision is not None
                        ):
                            raise ProcessingError(409, "处理器或规则版本当前不可用。")
                        config: (
                            ManifestConfig | PdfConfig | XlsxConfig | AnnotationConfig
                        ) = ManifestConfig.model_validate(run.config)
                    elif run.processor_name == "docling-pdf":
                        if (
                            run.processor_version != PDF_PROCESSOR_VERSION
                            or run.rule_version != PDF_RULE_VERSION
                            or run.model_name != PDF_MODEL_NAME
                            or run.model_revision is None
                        ):
                            raise ProcessingError(409, "处理器或规则版本当前不可用。")
                        config = PdfConfig.model_validate(run.config)
                    elif run.processor_name == "xlsx-semantic":
                        if (
                            run.processor_version != XLSX_PROCESSOR_VERSION
                            or run.rule_version != XLSX_RULE_VERSION
                            or run.model_name is not None
                            or run.model_revision is not None
                        ):
                            raise ProcessingError(409, "处理器或规则版本当前不可用。")
                        user_config = {
                            key: value
                            for key, value in run.config.items()
                            if key != "runtime_sha256"
                        }
                        config = XlsxConfig.model_validate(user_config)
                    elif run.processor_name == "detection-package":
                        if (
                            run.processor_version != "1"
                            or run.rule_version != ANNOTATION_RULE_VERSION
                            or run.model_name is not None
                            or run.model_revision is not None
                        ):
                            raise ProcessingError(409, "处理器或规则版本当前不可用。")
                        user_config = {
                            key: value
                            for key, value in run.config.items()
                            if key != "runtime_sha256"
                        }
                        config = AnnotationConfig.model_validate(user_config)
                    else:
                        raise ProcessingError(409, "处理器或规则版本当前不可用。")
                    verified_config = config.model_dump(mode="json")
                    if run.processor_name in ("xlsx-semantic", "detection-package"):
                        runtime_revision = run.config.get("runtime_sha256")
                        if not isinstance(runtime_revision, str) or not re.fullmatch(
                            r"[0-9a-f]{64}", runtime_revision
                        ):
                            raise ProcessingError(409, "加工运行环境身份缺失。")
                        verified_config["runtime_sha256"] = runtime_revision
                    if _digest(verified_config) != run.config_sha256:
                        raise ProcessingError(409, "加工配置摘要不一致。")
                    input_path = self.blobs.verify(
                        run.input_sha256, run.input_byte_size
                    )
                    report["integrity_status"] = "passed"
                    report["checks"] = [
                        {
                            "code": "input_integrity",
                            "passed": True,
                            "detail": "输入大小与SHA-256一致。",
                        }
                    ]
                    if run.processor_name == "docling-pdf":
                        result = self.documents.convert(
                            input_path,
                            PdfConfig.model_validate(run.config),
                            cast(str, run.model_revision),
                        )
                        outputs = result.artifacts
                        report.update(result.quality_report)
                        report["rule_version"] = run.rule_version
                        resources.update(result.resources)
                    elif run.processor_name == "xlsx-semantic":
                        result = self.tables.convert(
                            input_path,
                            XlsxConfig.model_validate(user_config),
                            cast(str, run.config["runtime_sha256"]),
                        )
                        outputs = result.artifacts
                        report.update(result.quality_report)
                        report["rule_version"] = run.rule_version
                        resources.update(result.resources)
                    elif run.processor_name == "detection-package":
                        result = self.annotations.convert(
                            input_path,
                            AnnotationConfig.model_validate(user_config),
                            cast(str, run.config["runtime_sha256"]),
                        )
                        outputs = result.artifacts
                        report.update(result.quality_report)
                        report["rule_version"] = run.rule_version
                        resources.update(result.resources)
                    else:
                        outputs = [
                            (
                                name,
                                "input_manifest"
                                if name == "input-manifest.json"
                                else "integrity_report",
                                "application/json",
                                content,
                                {"version_id": str(run.version_id), "scope": "file"},
                            )
                            for name, content in manifest_outputs(
                                run, version, attempt, report
                            ).items()
                        ]
                    stage = "artifact_write_failed"
                    stored = [
                        (
                            name,
                            kind,
                            media_type,
                            content,
                            locator,
                            self.blobs.write(content),
                        )
                        for name, kind, media_type, content, locator in outputs
                    ]
                    with session.begin():
                        self._run(session, run_id, lock=True)
                        current = self._latest(session, run_id)
                        if current.id != attempt.id or current.status != "running":
                            raise ProcessingError(
                                409, "执行状态已变化，拒绝旧尝试写入。"
                            )
                        for name, kind, media_type, content, locator, digest in stored:
                            session.add(
                                ProcessingArtifact(
                                    attempt_id=attempt.id,
                                    name=name,
                                    kind=kind,
                                    content_sha256=digest,
                                    byte_size=len(content),
                                    media_type=media_type,
                                    source_locator={
                                        "scope": "document",
                                        **locator,
                                        "version_id": str(run.version_id),
                                    },
                                )
                            )
                        attempt.status = "succeeded"
                        attempt.finished_at = utc_now()
                        attempt.quality_report = report
                        attempt.resources = {
                            **resources,
                            "elapsed_ms": round((time.perf_counter() - start) * 1000),
                            "input_bytes": run.input_byte_size,
                            "output_bytes": sum(
                                len(content) for _, _, _, content, _, _ in stored
                            ),
                        }
                except OperationalError:
                    raise
                except Exception as exc:
                    session.rollback()
                    with session.begin():
                        self._run(session, run_id, lock=True)
                        current = self._latest(session, run_id)
                        if current.id != attempt.id or current.status != "running":
                            raise ProcessingError(
                                409, "执行状态已变化，拒绝旧尝试写入。"
                            ) from exc
                        if isinstance(exc, DocumentError):
                            code, message = exc.code, exc.detail
                        elif isinstance(exc, ProcessingError):
                            code = (
                                "input_limit_exceeded"
                                if exc.status == 413
                                else "processor_unavailable"
                            )
                            message = exc.detail
                        elif isinstance(exc, BlobIntegrityError):
                            code, message = stage, str(exc)
                        else:
                            code, message = (
                                "processing_failed",
                                "加工执行失败，输入及历史尝试已保留。",
                            )
                        attempt.status = "failed"
                        attempt.finished_at = utc_now()
                        attempt.error_code, attempt.error_message = code, message
                        attempt.quality_report = report
                        attempt.resources = {
                            **resources,
                            "elapsed_ms": round((time.perf_counter() - start) * 1000),
                        }
        return self.get(run_id)
