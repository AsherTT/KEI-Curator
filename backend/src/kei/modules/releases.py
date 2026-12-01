"""把人工核对、固定派生交付和获取门禁集中在同一业务入口。"""

from __future__ import annotations

import hashlib
import json
import re
import tempfile
import zipfile
from dataclasses import dataclass
from datetime import UTC
from pathlib import Path
from typing import Any, Literal, cast
from uuid import UUID, uuid4

from sqlalchemy import Select, func, select
from sqlalchemy.orm import Session, aliased, sessionmaker

from kei.adapters.blobs import BlobIntegrityError, BlobStore
from kei.adapters.database import (
    Asset,
    AssetVersion,
    DerivedRelease,
    ProcessingArtifact,
    ProcessingAttempt,
    ProcessingReview,
    ProcessingRun,
    PublicationEvent,
    Source,
    utc_now,
)
from kei.contracts.releases import (
    AttemptReleaseState,
    PublishRequest,
    ReleaseRead,
    ReviewRead,
    ReviewRequest,
    ReviewRequirement,
    ReviewScope,
    ReviewTodo,
    RunReleaseState,
)
from kei.modules.catalog import Catalog

POLICY = "m3-delivery-1"
MAX_ARTIFACTS = 64 * 1024**2
MAX_MANIFEST = 1024**2
MAX_ZIP = 66 * 1024**2
SHA256 = re.compile(r"[0-9a-f]{64}\Z")
PROFILES = {
    ("docling-pdf", "2.150.0", "m3-pdf-1"): {
        "files": {
            "docling-document.json": "docling_document",
            "document.md": "document_text",
            "source-map.json": "source_map",
            "document-quality.json": "document_quality",
        },
        "checks": {"complete_parse", "nonempty_text", "source_locations"},
        "manual": ["关键数字与单位", "阅读顺序", "表格行列及跨页关联", "OCR错漏字"],
        "issues": {"orientation_review"},
        "report": "document-quality.json",
    },
    ("xlsx-semantic", "3.1.5", "m3-xlsx-1"): {
        "files": {
            "workbook.json": "workbook_cells",
            "table-quality.json": "table_quality",
        },
        "checks": {
            "package_integrity",
            "xml_safety",
            "storage_locations",
            "formula_cache_preserved",
            "bounded_parse",
        },
        "manual": [
            "公式及已有缓存的新鲜性",
            "单位和期间声明",
            "重复字段和合并范围",
            "外部关系与未解析对象",
            "原始数字、日期与库解释",
        ],
        "issues": {
            "unit_missing",
            "period_missing",
            "unit_conflict",
            "period_conflict",
            "unit_label_empty",
            "period_label_empty",
            "missing_formula_cache",
            "empty_formula_cache",
            "special_formula",
            "excel_1900_leap_day",
            "nonfinite_number",
            "duplicate_field",
            "parser_warning",
            "external_relationship",
            "unparsed_parts",
        },
        "report": "table-quality.json",
    },
    ("detection-package", "1", "m3-detection-1"): {
        "files": {
            "detection-dataset.json": "detection_dataset",
            "annotation-quality.json": "annotation_quality",
        },
        "manual": [
            "原标签、类别及split未变",
            "矩形与实际图片位置",
            "明确负样本及引用完整性",
            "跨split重复与相似候选",
        ],
        "report": "annotation-quality.json",
    },
}
ANNOTATION_WARNINGS = {"image.exif_orientation", "duplicate.similar"}
REPORT_FIELDS = {
    "docling-pdf": {
        "rule_version",
        "integrity_status",
        "semantic_status",
        "scope",
        "checks",
        "ocr_mode",
        "ocr_cells_by_page",
        "ocr_observed",
        "ocr_inference_calls",
        "ocr_orientation_degrees",
        "issues",
        "ocr_language_profile",
        "page_count",
        "table_count",
        "manual_checks",
        "model_revision",
    },
    "xlsx-semantic": {
        "rule_version",
        "integrity_status",
        "semantic_status",
        "scope",
        "checks",
        "sheet_count",
        "cell_count",
        "issues",
        "manual_checks",
        "runtime_sha256",
    },
    "detection-package": {
        "rule_version",
        "validation_status",
        "semantic_status",
        "release_eligible",
        "issues",
        "issue_count",
        "error_count",
        "warning_count",
        "issues_truncated",
        "duplicate_candidates",
        "candidates_truncated",
        "counts",
        "runtime_sha256",
        "scope",
        "negative_policy",
    },
}


class ReleaseError(Exception):
    def __init__(self, status: int, detail: str) -> None:
        super().__init__(detail)
        self.status, self.detail = status, detail


def encoded(value: Any) -> bytes:
    return json.dumps(
        value,
        ensure_ascii=False,
        sort_keys=True,
        separators=(",", ":"),
        allow_nan=False,
    ).encode("utf-8")


def digest(value: Any) -> str:
    return hashlib.sha256(encoded(value)).hexdigest()


@dataclass
class Context:
    source: Source
    version: AssetVersion
    run: ProcessingRun
    attempt: ProcessingAttempt
    artifacts: list[ProcessingArtifact]


class Releases:
    def __init__(self, sessions: sessionmaker[Session], blobs: BlobStore) -> None:
        self.sessions, self.blobs = sessions, blobs

    @staticmethod
    def _key(key: str) -> None:
        if not re.fullmatch(r"[A-Za-z0-9._:-]{1,128}", key):
            raise ReleaseError(422, "幂等键格式无效。")

    @staticmethod
    def _context(session: Session, attempt_id: UUID, lock: bool = False) -> Context:
        attempt = session.get(ProcessingAttempt, attempt_id)
        run = session.get(ProcessingRun, attempt.run_id) if attempt else None
        version = session.get(AssetVersion, run.version_id) if run else None
        asset = session.get(Asset, version.asset_id) if version else None
        if attempt is None or run is None or version is None or asset is None:
            raise ReleaseError(404, "加工尝试或输入版本不存在。")
        source_query = select(Source).where(Source.id == asset.source_id)
        source = session.scalar(
            source_query.with_for_update() if lock else source_query
        )
        if source is None:
            raise ReleaseError(409, "来源记录缺失。")
        if lock:
            for model, identity in (
                (AssetVersion, version.id),
                (ProcessingRun, run.id),
                (ProcessingAttempt, attempt.id),
            ):
                session.scalar(
                    select(model)
                    .where(model.id == identity)
                    .with_for_update()
                    .execution_options(populate_existing=True)
                )
            session.refresh(source)
        artifacts = list(
            session.scalars(
                select(ProcessingArtifact)
                .where(ProcessingArtifact.attempt_id == attempt_id)
                .order_by(ProcessingArtifact.name, ProcessingArtifact.id)
            )
        )
        return Context(source, version, run, attempt, artifacts)

    @staticmethod
    def _profile(context: Context) -> dict[str, Any] | None:
        run = context.run
        return cast(
            dict[str, Any] | None,
            PROFILES.get((run.processor_name, run.processor_version, run.rule_version)),
        )

    @staticmethod
    def _reviews(session: Session, attempt_id: UUID) -> list[ProcessingReview]:
        return list(
            session.scalars(
                select(ProcessingReview)
                .where(ProcessingReview.attempt_id == attempt_id)
                .order_by(ProcessingReview.revision)
            )
        )

    @staticmethod
    def _release(session: Session, attempt_id: UUID) -> DerivedRelease | None:
        return session.scalar(
            select(DerivedRelease).where(DerivedRelease.attempt_id == attempt_id)
        )

    def _access_blockers(self, session: Session, context: Context) -> list[str]:
        problems = []
        if not Catalog._source_allowed(context.source):
            problems.append("来源未批准使用或许可不明确。")
        event = session.scalar(
            select(PublicationEvent)
            .where(PublicationEvent.version_id == context.version.id)
            .order_by(PublicationEvent.id.desc())
            .limit(1)
        )
        if event is not None and event.action == "withdrawn":
            problems.append("输入原件版本已撤回。")
        run, version = context.run, context.version
        if (run.input_sha256, run.input_byte_size) != (
            version.content_sha256,
            version.byte_size,
        ):
            problems.append("加工输入与原件版本摘要或大小不一致。")
        if sum(artifact.byte_size for artifact in context.artifacts) > MAX_ARTIFACTS:
            problems.append("派生产物合计超过64MiB。")
        for sha, size, label in [
            (run.input_sha256, run.input_byte_size, "输入"),
            *(
                (item.content_sha256, item.byte_size, item.name)
                for item in context.artifacts
            ),
        ]:
            try:
                if size < 0:
                    raise BlobIntegrityError("大小无效。")
                self.blobs.verify(sha, size)
            except BlobIntegrityError:
                problems.append(f"{label}字节缺失或完整性校验失败。")
        return problems

    def _assessment(
        self, context: Context
    ) -> tuple[list[str], list[ReviewRequirement]]:
        run, report = context.run, context.attempt.quality_report
        problems, required = [], []
        profile = self._profile(context)
        if context.attempt.status != "succeeded":
            problems.append("只有已完成的成功尝试可以发布。")
        if profile is None:
            return [
                *problems,
                "处理器/规则未纳入已评估交付策略；完整性清单不证明解析质量。",
            ], []
        if not isinstance(report, dict) or not isinstance(run.config, dict):
            return [*problems, "质量报告或配置结构无效。"], []
        if (
            report.get("rule_version") != run.rule_version
            or report.get("integrity_status") != "passed"
            or report.get("semantic_status") != "needs_review"
        ):
            problems.append("规则、完整性或语义评估状态缺失/未知。")
        expected_config = hashlib.sha256(
            json.dumps(run.config, ensure_ascii=False, sort_keys=True).encode("utf-8")
        ).hexdigest()
        if expected_config != run.config_sha256:
            problems.append("固定配置摘要不一致。")
        if run.processor_name == "docling-pdf":
            if (
                run.model_name != "docling-cpu-bundle"
                or not isinstance(run.model_revision, str)
                or not SHA256.fullmatch(run.model_revision)
                or report.get("model_revision") != run.model_revision
            ):
                problems.append("固定PDF模型身份不一致。")
        elif (
            run.model_name is not None
            or run.model_revision is not None
            or not isinstance(run.config.get("runtime_sha256"), str)
            or not SHA256.fullmatch(run.config["runtime_sha256"])
            or report.get("runtime_sha256") != run.config["runtime_sha256"]
        ):
            problems.append("固定解析环境身份不一致。")
        names = {item.name: item.kind for item in context.artifacts}
        if names != profile["files"] or len(names) != len(context.artifacts):
            problems.append("登记产物与固定处理器清单不一致。")
        for artifact in context.artifacts:
            expected_media = (
                "text/markdown; charset=utf-8"
                if artifact.name == "document.md"
                else "application/json"
            )
            if (
                artifact.media_type != expected_media
                or artifact.content_sha256 == run.input_sha256
            ):
                problems.append("产物类型无效或原件被登记为派生内容。")
        issues = report.get("issues")
        if (
            not isinstance(issues, list)
            or len(issues) > 5000
            or any(not isinstance(item, dict) for item in issues)
        ):
            problems.append("问题列表缺失、无效或超过预算。")
            issues = []
        if run.processor_name == "detection-package":
            if report.get("checks") != [
                {
                    "code": "input_integrity",
                    "passed": True,
                    "detail": "输入大小与SHA-256一致。",
                }
            ]:
                problems.append("标注输入完整性检查依据缺失或不同。")
            elif report["checks"][0].get("passed") is not True:
                problems.append("标注输入完整性检查必须明确通过。")
            if (
                report.get("validation_status") != "passed"
                or type(report.get("error_count")) is not int
                or report["error_count"] != 0
                or report.get("release_eligible") is not False
                or report.get("issues_truncated") is not False
                or report.get("candidates_truncated") is not False
            ):
                problems.append("标注硬质量失败、评估缺失或检查记录截断。")
            if any(
                item.get("severity") != "warning"
                or not isinstance(item.get("code"), str)
                or item.get("code") not in ANNOTATION_WARNINGS
                for item in issues
            ):
                problems.append("标注含硬错误或未知问题，不能人工覆盖。")
            if (
                type(report.get("issue_count")) is not int
                or report["issue_count"] != len(issues)
                or type(report.get("warning_count")) is not int
                or report["warning_count"] != len(issues)
            ):
                problems.append("标注问题计数与记录不一致。")
            candidates = report.get("duplicate_candidates")
            if (
                not isinstance(candidates, list)
                or len(candidates) > 1000
                or any(
                    not isinstance(item, dict)
                    or item.get("status") != "needs_review"
                    or type(item.get("dhash_distance")) is not int
                    or not 0 <= item["dhash_distance"] <= 4
                    for item in candidates
                )
            ):
                problems.append("相似候选记录缺失或无效。")
                candidates = []
            for index, item in enumerate(candidates):
                required.append(
                    ReviewRequirement(
                        id=f"candidate/{index}",
                        detail="相似候选仅供人工核对，不证明同图或泄漏。",
                        location=item,
                    )
                )
        else:
            checks = report.get("checks")
            if (
                not isinstance(checks, list)
                or any(not isinstance(item, dict) for item in checks)
                or any(not isinstance(item.get("code"), str) for item in checks)
                or {item.get("code") for item in checks} != profile["checks"]
                or len(checks) != len(profile["checks"])
                or any(item.get("passed") is not True for item in checks)
            ):
                problems.append("必需自动检查缺失、未知或未通过。")
            if report.get("manual_checks") != profile["manual"]:
                problems.append("人工检查范围缺失或未知。")
            if any(
                item.get("status") != "needs_review"
                or not isinstance(item.get("code"), str)
                or item.get("code") not in profile["issues"]
                for item in issues
            ):
                problems.append("存在未知问题或未知问题状态。")
            if any(item.get("code") == "nonfinite_number" for item in issues):
                problems.append("XLSX存在非有限数值，交付硬门禁不能人工覆盖。")
        for index, item in enumerate(issues):
            required.append(
                ReviewRequirement(
                    id=f"issue/{index}",
                    detail=str(item.get("detail", "核对该定位问题。")),
                    location={
                        key: value
                        for key, value in item.items()
                        if key not in ("detail", "status", "severity")
                    },
                )
            )
        for index, text in enumerate(profile["manual"]):
            required.append(
                ReviewRequirement(
                    id=f"manual/{index}",
                    detail=text,
                    location={"scope": run.processor_name},
                )
            )
        # 质量CAS产物和数据库报告都绑定，拒绝相互矛盾的解析器字段。
        quality = next(
            (item for item in context.artifacts if item.name == profile["report"]), None
        )
        if quality is not None:
            try:
                content = json.loads(
                    self.blobs.verify(
                        quality.content_sha256, quality.byte_size
                    ).read_bytes()
                )
                expected = dict(report)
                if run.processor_name == "detection-package":
                    expected.pop("integrity_status", None)
                    expected.pop("checks", None)
                if (
                    not isinstance(content, dict)
                    or set(content) != REPORT_FIELDS[run.processor_name]
                    or content != expected
                ):
                    problems.append("质量报告产物与登记报告不一致。")
            except (BlobIntegrityError, OSError, ValueError, RecursionError):
                problems.append("质量报告产物无法完整读取。")
        return problems, required

    @staticmethod
    def _snapshot(
        context: Context, requirements: list[ReviewRequirement]
    ) -> dict[str, Any]:
        run = context.run
        return {
            "schema_version": "m3-review-evidence-1",
            "policy_version": POLICY,
            "version_id": str(context.version.id),
            "asset_id": str(context.version.asset_id),
            "input_sha256": run.input_sha256,
            "input_byte_size": run.input_byte_size,
            "run_id": str(run.id),
            "attempt_id": str(context.attempt.id),
            "processor_name": run.processor_name,
            "processor_version": run.processor_version,
            "rule_version": run.rule_version,
            "model_name": run.model_name,
            "model_revision": run.model_revision,
            "config": run.config,
            "config_sha256": run.config_sha256,
            "quality_report_sha256": digest(context.attempt.quality_report),
            "artifacts": [
                {
                    "id": str(item.id),
                    "name": item.name,
                    "kind": item.kind,
                    "media_type": item.media_type,
                    "content_sha256": item.content_sha256,
                    "byte_size": item.byte_size,
                    "source_locator": item.source_locator,
                }
                for item in context.artifacts
            ],
            "requirements": [item.model_dump(mode="json") for item in requirements],
        }

    @staticmethod
    def _review_read(review: ProcessingReview) -> ReviewRead:
        return ReviewRead(
            id=review.id,
            attempt_id=review.attempt_id,
            revision=review.revision,
            decision=cast(Any, review.decision),
            reviewer=review.reviewer,
            scope=[ReviewScope.model_validate(item) for item in review.scope],
            confirmed_items=review.confirmed_items,
            note=review.note,
            policy_version=review.policy_version,
            evidence_sha256=review.evidence_sha256,
            created_at=review.created_at.astimezone(UTC),
        )

    def _release_read(
        self, session: Session, release: DerivedRelease, context: Context
    ) -> ReleaseRead:
        blockers = self._delivery_blockers(session, release, context)
        return ReleaseRead(
            id=release.id,
            attempt_id=release.attempt_id,
            run_id=context.run.id,
            version_id=context.version.id,
            review_id=release.review_id,
            manifest_sha256=release.manifest_sha256,
            zip_sha256=release.zip_sha256,
            zip_byte_size=release.zip_byte_size,
            published_at=release.published_at.astimezone(UTC),
            withdrawn_at=(
                release.withdrawn_at.astimezone(UTC)
                if release.withdrawn_at is not None
                else None
            ),
            withdrawal_reason=release.withdrawal_reason,
            download_allowed=not blockers,
            blocked_reasons=blockers,
        )

    def pending(self, limit: int) -> list[ReviewTodo]:
        current = aliased(ProcessingAttempt)
        last_attempt = (
            select(ProcessingAttempt.id)
            .where(ProcessingAttempt.run_id == ProcessingRun.id)
            .order_by(ProcessingAttempt.number.desc())
            .limit(1)
            .correlate(ProcessingRun)
            .scalar_subquery()
        )
        ranked = (
            select(
                current.id.label("attempt_id"),
                Asset.name.label("asset_name"),
                current.finished_at,
                func.row_number()
                .over(
                    partition_by=AssetVersion.id,
                    order_by=(current.finished_at.desc().nulls_last(), current.id),
                )
                .label("rank"),
            )
            .join(ProcessingRun, ProcessingRun.id == current.run_id)
            .join(AssetVersion, AssetVersion.id == ProcessingRun.version_id)
            .join(Asset, Asset.id == AssetVersion.asset_id)
            .join(Source, Source.id == Asset.source_id)
            .where(
                current.id == last_attempt,
                current.status == "succeeded",
                Source.approved_for_use.is_(True),
                func.length(func.btrim(Source.license_name)) > 0,
            )
            .subquery()
        )
        has_release = (
            select(DerivedRelease.id)
            .where(DerivedRelease.attempt_id == ranked.c.attempt_id)
            .exists()
        )
        candidates = cast(
            Select[UUID, str],
            select(ranked.c.attempt_id, ranked.c.asset_name)
            .where(ranked.c.rank == 1, ~has_release)
            .order_by(ranked.c.finished_at.desc().nulls_last(), ranked.c.attempt_id),
        )
        todos: list[ReviewTodo] = []
        with self.sessions() as session:
            for attempt_id, asset_name in session.execute(
                candidates.execution_options(yield_per=32)
            ):
                context = self._context(session, attempt_id)
                if self._release(session, attempt_id):
                    continue
                problems, requirements = self._assessment(context)
                if problems or self._access_blockers(session, context):
                    continue
                latest = self._reviews(session, attempt_id)
                decision = latest[-1] if latest else None
                action: Literal["review", "publish"] = "review"
                if decision and decision.evidence_sha256 == digest(
                    self._snapshot(context, requirements)
                ):
                    if decision.decision == "rejected":
                        continue
                    action = "publish"
                todos.append(
                    ReviewTodo(
                        asset_id=context.version.asset_id,
                        asset_name=asset_name,
                        version_id=context.version.id,
                        run_id=context.run.id,
                        attempt_id=attempt_id,
                        action=action,
                    )
                )
                if len(todos) == limit:
                    break
        return todos

    def state(self, run_id: UUID) -> RunReleaseState:
        with self.sessions() as session:
            if session.get(ProcessingRun, run_id) is None:
                raise ReleaseError(404, "加工运行不存在。")
            attempts = session.scalars(
                select(ProcessingAttempt)
                .where(ProcessingAttempt.run_id == run_id)
                .order_by(ProcessingAttempt.number)
            )
            states = []
            for attempt in attempts:
                context = self._context(session, attempt.id)
                problems, requirements = self._assessment(context)
                problems.extend(self._access_blockers(session, context))
                evidence = self._snapshot(context, requirements)
                reviews = self._reviews(session, attempt.id)
                release = self._release(session, attempt.id)
                states.append(
                    AttemptReleaseState(
                        attempt_id=attempt.id,
                        evidence_sha256=digest(evidence),
                        evidence=evidence,
                        automatic_status="blocked" if problems else "passed",
                        blockers=problems,
                        requirements=requirements,
                        reviews=[self._review_read(item) for item in reviews],
                        release=self._release_read(session, release, context)
                        if release
                        else None,
                    )
                )
            return RunReleaseState(run_id=run_id, attempts=states)

    def review(self, attempt_id: UUID, data: ReviewRequest, key: str) -> ReviewRead:
        self._key(key)
        fingerprint = digest(data.model_dump(mode="json"))
        if len(encoded(data.model_dump(mode="json"))) > MAX_MANIFEST:
            raise ReleaseError(413, "核对记录超过1MiB。")
        with self.sessions.begin() as session:
            context = self._context(session, attempt_id, lock=True)
            history = self._reviews(session, attempt_id)
            existing = next(
                (item for item in history if item.idempotency_key == key), None
            )
            if existing:
                if existing.request_digest != fingerprint:
                    raise ReleaseError(409, "幂等键已用于不同的人工核对。")
                return self._review_read(existing)
            if self._release(session, attempt_id) is not None:
                raise ReleaseError(409, "该尝试已经发布；变更须先撤回并建立新运行。")
            problems, requirements = self._assessment(context)
            access = self._access_blockers(session, context)
            if access:
                raise ReleaseError(409, access[0])
            evidence = self._snapshot(context, requirements)
            if digest(evidence) != data.expected_evidence_sha256:
                raise ReleaseError(409, "核对证据已变化，请重新打开精确尝试。")
            identifiers = {item.id for item in requirements}
            confirmed = set(data.confirmed_items)
            if len(confirmed) != len(data.confirmed_items) or confirmed - identifiers:
                raise ReleaseError(422, "人工确认项重复或不属于当前证据。")
            artifact_ids = {item.id for item in context.artifacts}
            if any(
                item.artifact_id is not None and item.artifact_id not in artifact_ids
                for item in data.scope
            ):
                raise ReleaseError(422, "核对范围引用了其他尝试的产物。")
            if data.decision == "approved" and (problems or confirmed != identifiers):
                raise ReleaseError(
                    409, problems[0] if problems else "未确认全部对应人工项。"
                )
            review = ProcessingReview(
                attempt_id=attempt_id,
                revision=(history[-1].revision + 1 if history else 1),
                idempotency_key=key,
                request_digest=fingerprint,
                decision=data.decision,
                reviewer=data.reviewer,
                note=data.note,
                scope=[item.model_dump(mode="json") for item in data.scope],
                confirmed_items=sorted(confirmed),
                policy_version=POLICY,
                evidence_sha256=digest(evidence),
                evidence=evidence,
            )
            session.add(review)
            session.flush()
            return self._review_read(review)

    def _zip(self, context: Context, manifest: dict[str, Any]) -> tuple[str, int]:
        content = encoded(manifest) + b"\n"
        if len(content) > MAX_MANIFEST:
            raise ReleaseError(413, "发布清单超过1MiB。")
        root = self.blobs.root / "release-work"
        root.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(dir=root, prefix="release-") as work:
            path = Path(work) / "delivery.zip"
            with zipfile.ZipFile(path, "w", compression=zipfile.ZIP_STORED) as archive:
                archive.writestr(
                    zipfile.ZipInfo("manifest.json", (1980, 1, 1, 0, 0, 0)), content
                )
                for item in context.artifacts:
                    info = zipfile.ZipInfo(
                        f"artifacts/{item.name}", (1980, 1, 1, 0, 0, 0)
                    )
                    source = self.blobs.verify(item.content_sha256, item.byte_size)
                    sha, size = hashlib.sha256(), 0
                    with source.open("rb") as stream, archive.open(info, "w") as target:
                        while chunk := stream.read(1024**2):
                            size += len(chunk)
                            if size > item.byte_size:
                                raise BlobIntegrityError("打包期间产物大小变化。")
                            sha.update(chunk)
                            target.write(chunk)
                    if size != item.byte_size or sha.hexdigest() != item.content_sha256:
                        raise BlobIntegrityError("打包期间产物摘要变化。")
            size = path.stat().st_size
            if size > MAX_ZIP:
                raise ReleaseError(413, "固定交付ZIP超过66MiB。")
            # 现有CAS写入口接收bytes；只读取一份有界ZIP，不累积各份产物副本。
            return self.blobs.write(path.read_bytes()), size

    def publish(self, attempt_id: UUID, data: PublishRequest, key: str) -> ReleaseRead:
        self._key(key)
        fingerprint = digest(data.model_dump(mode="json"))
        with self.sessions.begin() as session:
            context = self._context(session, attempt_id, lock=True)
            existing = self._release(session, attempt_id)
            if existing:
                if (
                    existing.idempotency_key != key
                    or existing.request_digest != fingerprint
                ):
                    raise ReleaseError(
                        409, "该尝试已有固定发布记录，不能重复或替换发布。"
                    )
                return self._release_read(session, existing, context)
            problems, requirements = self._assessment(context)
            problems.extend(self._access_blockers(session, context))
            if problems:
                raise ReleaseError(409, problems[0])
            evidence = self._snapshot(context, requirements)
            evidence_sha = digest(evidence)
            reviews = self._reviews(session, attempt_id)
            if (
                not reviews
                or reviews[-1].id != data.review_id
                or reviews[-1].decision != "approved"
            ):
                raise ReleaseError(409, "只能发布同一尝试的最新批准核对。")
            review = reviews[-1]
            if (
                review.policy_version != POLICY
                or review.evidence_sha256 != evidence_sha
                or digest(review.evidence) != evidence_sha
                or data.expected_evidence_sha256 != evidence_sha
            ):
                raise ReleaseError(409, "核对与当前固定输入、配置或产物证据不同。")
            identity, created = uuid4(), utc_now()
            manifest = {
                "schema_version": "m3-derived-release-1",
                "release_id": str(identity),
                "published_at": created.isoformat(),
                "evidence": evidence,
                "evidence_sha256": evidence_sha,
                "review": self._review_read(review).model_dump(mode="json"),
                "source": {
                    "id": str(context.source.id),
                    "license_name": context.source.license_name,
                    "usage_notes": context.source.usage_notes,
                },
                "scope": (
                    "固定派生读取证据；保留已知限制，不含原件，不证明所有业务事实正确。"
                ),
            }
            sha, size = self._zip(context, manifest)
            release = DerivedRelease(
                id=identity,
                attempt_id=attempt_id,
                review_id=review.id,
                idempotency_key=key,
                request_digest=fingerprint,
                manifest=manifest,
                manifest_sha256=hashlib.sha256(encoded(manifest) + b"\n").hexdigest(),
                zip_sha256=sha,
                zip_byte_size=size,
                published_at=created,
            )
            session.add(release)
            session.flush()
            return self._release_read(session, release, context)

    def _delivery_blockers(
        self, session: Session, release: DerivedRelease, context: Context
    ) -> list[str]:
        problems, requirements = self._assessment(context)
        problems.extend(self._access_blockers(session, context))
        if release.withdrawn_at is not None:
            problems.append("派生发布已永久撤回。")
        evidence = self._snapshot(context, requirements)
        review = session.get(ProcessingReview, release.review_id)
        if (
            review is None
            or review.attempt_id != context.attempt.id
            or review.decision != "approved"
            or review.policy_version != POLICY
            or review.evidence_sha256 != digest(evidence)
            or digest(review.evidence) != digest(evidence)
            or release.manifest.get("review")
            != self._review_read(review).model_dump(mode="json")
        ):
            problems.append("固定人工核对依据与当前证据不一致。")
        manifest_bytes = encoded(release.manifest) + b"\n"
        if (
            hashlib.sha256(manifest_bytes).hexdigest() != release.manifest_sha256
            or release.manifest.get("evidence") != evidence
            or release.manifest.get("release_id") != str(release.id)
        ):
            problems.append("发布清单与固定证据不一致。")
        try:
            if not 0 < release.zip_byte_size <= MAX_ZIP:
                raise BlobIntegrityError("交付ZIP大小无效。")
            path = self.blobs.verify(release.zip_sha256, release.zip_byte_size)
            with zipfile.ZipFile(path) as archive:
                members = archive.infolist()
                expected = {
                    "manifest.json": (
                        len(manifest_bytes),
                        hashlib.sha256(manifest_bytes).hexdigest(),
                    ),
                    **{
                        f"artifacts/{item.name}": (item.byte_size, item.content_sha256)
                        for item in context.artifacts
                    },
                }
                if len(members) != len(expected) or {
                    item.filename for item in members
                } != set(expected):
                    raise BlobIntegrityError("交付ZIP成员与固定清单不一致。")
                for item in members:
                    size, sha = expected[item.filename]
                    if (
                        item.file_size != size
                        or item.compress_type != zipfile.ZIP_STORED
                    ):
                        raise BlobIntegrityError("交付ZIP成员大小或压缩方式无效。")
                    actual = hashlib.sha256()
                    with archive.open(item) as stream:
                        while chunk := stream.read(1024**2):
                            actual.update(chunk)
                    if actual.hexdigest() != sha:
                        raise BlobIntegrityError("交付ZIP成员摘要不一致。")
        except (
            BlobIntegrityError,
            OSError,
            ValueError,
            zipfile.BadZipFile,
            RuntimeError,
        ):
            problems.append("固定交付ZIP缺失、损坏或与清单不一致。")
        return problems

    def withdraw(self, release_id: UUID, reason: str) -> ReleaseRead:
        if not isinstance(reason, str) or not 1 <= len(reason.strip()) <= 2000:
            raise ReleaseError(422, "撤回原因必须为1至2000个非空白字符。")
        with self.sessions.begin() as session:
            release = session.get(DerivedRelease, release_id)
            if release is None:
                raise ReleaseError(404, "派生发布不存在。")
            context = self._context(session, release.attempt_id, lock=True)
            session.refresh(release)
            if release.withdrawn_at is None:
                release.withdrawn_at, release.withdrawal_reason = (
                    utc_now(),
                    reason.strip(),
                )
                session.flush()
            return self._release_read(session, release, context)

    def list(
        self, asset_id: UUID, limit: int = 50, offset: int = 0
    ) -> list[ReleaseRead]:
        with self.sessions() as session:
            if session.get(Asset, asset_id) is None:
                raise ReleaseError(404, "资产不存在。")
            releases = session.scalars(
                select(DerivedRelease)
                .join(
                    ProcessingAttempt, DerivedRelease.attempt_id == ProcessingAttempt.id
                )
                .join(ProcessingRun, ProcessingAttempt.run_id == ProcessingRun.id)
                .join(AssetVersion, ProcessingRun.version_id == AssetVersion.id)
                .where(AssetVersion.asset_id == asset_id)
                .order_by(DerivedRelease.published_at.desc(), DerivedRelease.id.desc())
                .limit(limit)
                .offset(offset)
            )
            return [
                self._release_read(
                    session, release, self._context(session, release.attempt_id)
                )
                for release in releases
            ]

    def download(self, release_id: UUID) -> tuple[Path, ReleaseRead]:
        with self.sessions.begin() as session:
            release = session.get(DerivedRelease, release_id)
            if release is None:
                raise ReleaseError(404, "派生发布不存在。")
            context = self._context(session, release.attempt_id, lock=True)
            session.refresh(release)
            result = self._release_read(session, release, context)
            if not result.download_allowed:
                raise ReleaseError(409, result.blocked_reasons[0])
            return self.blobs.verify(release.zip_sha256, release.zip_byte_size), result

    def review_content(self, artifact_id: UUID) -> tuple[Path, ProcessingArtifact]:
        with self.sessions.begin() as session:
            artifact = session.get(ProcessingArtifact, artifact_id)
            if artifact is None:
                raise ReleaseError(404, "派生产物不存在。")
            context = self._context(session, artifact.attempt_id, lock=True)
            profile = self._profile(context)
            if (
                profile is None
                or profile["files"].get(artifact.name) != artifact.kind
                or artifact.content_sha256 == context.run.input_sha256
            ):
                raise ReleaseError(
                    409, "只允许审查已登记的支持解析器产物，不能获取原件。"
                )
            problems = self._access_blockers(session, context)
            release = self._release(session, artifact.attempt_id)
            if release and release.withdrawn_at is not None:
                problems.append("对应派生发布已撤回。")
            if problems:
                raise ReleaseError(409, problems[0])
            return self.blobs.verify(
                artifact.content_sha256, artifact.byte_size
            ), artifact
