"""标注适配器替身的集成契约测试，不代替真实 Pillow/JSON/YAML 样本执行。"""

import hashlib
import json
from dataclasses import dataclass
from pathlib import Path
from uuid import UUID

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import Engine
from test_catalog import prepare, upload
from test_processing import create_run as base_create_run
from test_processing import publication_count, read_run

from kei.adapters.blobs import BlobIntegrityError, BlobStore
from kei.contracts.processing import AnnotationConfig
from kei.modules.processing import Processing
from kei.processing.documents import DocumentError, DocumentResult

FIRST_RUNTIME = "1" * 64
SECOND_RUNTIME = "2" * 64
DEFAULT_CONFIG = {
    "format": "coco",
    "max_images": 500,
    "max_annotations": 50000,
    "timeout_seconds": 60,
    "coco_splits": {"train": {"annotations": "annotations.json", "images": "images"}},
    "yolo_yaml": None,
}


def create_run(client, version_id, **kwargs):
    kwargs.setdefault("processor_name", "detection-package")
    kwargs.setdefault("config", DEFAULT_CONFIG)
    return base_create_run(client, version_id, **kwargs)


SOURCE = b"contract seam: actual ZIP parsing is verified in annotation-runtime"


@dataclass(frozen=True)
class AnnotationCall:
    path: Path
    content: bytes
    config: dict
    runtime_revision: str


class RecordingAnnotations:
    """只替换标注转换边界，记录与对象存储仍使用真实实现。"""

    def __init__(self) -> None:
        self.runtime_hash = FIRST_RUNTIME
        self.identity_error: DocumentError | None = None
        self.conversion_error: DocumentError | None = None
        self.calls: list[AnnotationCall] = []
        quality = {
            "rule_version": "m3-detection-1",
            "validation_status": "passed",
            "release_eligible": False,
            "semantic_status": "needs_review",
            "issues": [],
            "scope": "仅核对适配器返回值保存，不证明 标注包 内容正确。",
        }
        workbook = {
            "schema_version": "m3-detection-dataset-1",
            "splits": [{"name": "train", "images": [{"path": "images/a.png"}]}],
        }
        self.result = DocumentResult(
            artifacts=[
                (
                    "detection-dataset.json",
                    "detection_dataset",
                    "application/json",
                    json.dumps(workbook).encode(),
                    {"scope": "dataset"},
                ),
                (
                    "annotation-quality.json",
                    "annotation_quality",
                    "application/json",
                    json.dumps(quality, ensure_ascii=False).encode(),
                    {"scope": "file"},
                ),
            ],
            quality_report=quality,
            resources={"image_count": 1, "annotation_count": 1},
        )

    def identity(self) -> str:
        if self.identity_error is not None:
            raise self.identity_error
        return self.runtime_hash

    def convert(
        self, input_path: Path, config: AnnotationConfig, revision: str
    ) -> DocumentResult:
        self.calls.append(
            AnnotationCall(
                input_path,
                input_path.read_bytes(),
                config.model_dump(mode="json"),
                revision,
            )
        )
        if self.conversion_error is not None:
            raise self.conversion_error
        if revision != self.runtime_hash:
            raise DocumentError("processor_unavailable", "冻结的依赖当前不可用。")
        return self.result


@pytest.fixture
def annotations(client: TestClient, database: Engine) -> RecordingAnnotations:
    adapter = RecordingAnnotations()
    client.app.state.processing = Processing(
        database, client.app.state.catalog.blobs, annotations=adapter
    )
    return adapter


def import_annotations(client: TestClient) -> dict:
    _, asset = prepare(client)
    response = upload(client, asset, SOURCE, filename="labels.zip")
    assert response.status_code == 201, response.text
    return response.json()


def test_annotations_only_enqueues_and_freezes_runtime_and_default_configuration(
    client: TestClient, annotations: RecordingAnnotations
) -> None:
    version = import_annotations(client)
    run = create_run(client, version["id"], processor_name="detection-package")
    assert run["processor_version"] == "1"
    assert run["rule_version"] == "m3-detection-1"
    assert run["model_name"] is run["model_revision"] is None
    assert run["config"] == {**DEFAULT_CONFIG, "runtime_sha256": FIRST_RUNTIME}
    assert run["input_sha256"] == hashlib.sha256(SOURCE).hexdigest()
    assert run["input_byte_size"] == len(SOURCE)
    assert run["status"] == "queued"
    assert len(run["attempts"]) == 1
    assert run["attempts"][0]["artifacts"] == []
    assert read_run(client, run["id"]) == run
    repeated = create_run(
        client,
        version["id"],
        processor_name="detection-package",
        processor_version="1",
        config=DEFAULT_CONFIG,
    )
    assert repeated == run
    assert annotations.calls == []


def test_annotations_outputs_preserve_adapter_bytes_lineage_and_original_quarantine(
    client: TestClient, database: Engine, annotations: RecordingAnnotations
) -> None:
    version = import_annotations(client)
    run = create_run(client, version["id"], processor_name="detection-package")
    publications_before = publication_count(database)
    service: Processing = client.app.state.processing
    service.execute(UUID(run["id"]))
    completed = read_run(client, run["id"])
    assert completed["status"] == "succeeded"
    assert completed["config"] == run["config"]
    assert completed["config_sha256"] == run["config_sha256"]
    assert len(annotations.calls) == 1
    blobs: BlobStore = client.app.state.catalog.blobs
    call = annotations.calls[0]
    assert call.path == blobs.path_for(version["content_sha256"])
    assert call.content == SOURCE
    assert call.config == DEFAULT_CONFIG
    assert call.runtime_revision == FIRST_RUNTIME
    attempt = completed["attempts"][0]
    assert attempt["status"] == "succeeded"
    assert attempt["error_code"] is attempt["error_message"] is None
    for key, value in annotations.result.quality_report.items():
        assert attempt["quality_report"][key] == value
    assert attempt["quality_report"]["semantic_status"] == "needs_review"
    assert attempt["quality_report"]["release_eligible"] is False
    for key, value in annotations.result.resources.items():
        assert attempt["resources"][key] == value
    artifacts = {a["name"]: a for a in attempt["artifacts"]}
    assert set(artifacts) == {"detection-dataset.json", "annotation-quality.json"}
    for name, kind, media, content, locator in annotations.result.artifacts:
        artifact = artifacts[name]
        assert artifact["kind"] == kind
        assert artifact["media_type"] == media
        assert artifact["source_locator"] == {**locator, "version_id": version["id"]}
        assert artifact["content_sha256"] == hashlib.sha256(content).hexdigest()
        assert artifact["byte_size"] == len(content)
        assert artifact["available"] and artifact["availability_error"] is None
        assert (
            blobs.verify(artifact["content_sha256"], len(content)).read_bytes()
            == content
        )
    assert blobs.verify(version["content_sha256"], len(SOURCE)).read_bytes() == SOURCE
    assert publication_count(database) == publications_before
    assert client.get(f"/api/v1/versions/{version['id']}/download").status_code == 409
    service.execute(UUID(run["id"]))
    assert client.post(f"/api/v1/processing-runs/{run['id']}/retry").json() == completed
    assert len(annotations.calls) == 1


def test_annotations_runtime_and_configuration_changes_keep_old_completed_runs(
    client: TestClient, database: Engine, annotations: RecordingAnnotations
) -> None:
    version = import_annotations(client)
    first = create_run(client, version["id"], processor_name="detection-package")
    service: Processing = client.app.state.processing
    service.execute(UUID(first["id"]))
    old = read_run(client, first["id"])
    options = {
        **DEFAULT_CONFIG,
        "max_images": 2,
        "max_annotations": 500,
        "timeout_seconds": 120,
        "coco_splits": {
            "valid": {"annotations": "valid.json", "images": "images/valid"}
        },
    }
    second = create_run(
        client,
        version["id"],
        key="changed-options",
        processor_name="detection-package",
        config=options,
    )
    service.execute(UUID(second["id"]))
    assert annotations.calls[-1].config == options
    assert second["config_sha256"] != first["config_sha256"]
    annotations.runtime_hash = SECOND_RUNTIME
    response = client.post(
        f"/api/v1/versions/{version['id']}/processing-runs",
        headers={"Idempotency-Key": "processing-first"},
        json={"processor_name": "detection-package", "config": DEFAULT_CONFIG},
    )
    assert response.status_code == 409, response.text
    third = create_run(
        client, version["id"], key="changed-runtime", processor_name="detection-package"
    )
    assert third["config"]["runtime_sha256"] == SECOND_RUNTIME
    assert third["config_sha256"] != first["config_sha256"]
    assert third["id"] not in {first["id"], second["id"]}
    service.execute(UUID(third["id"]))
    assert annotations.calls[-1].runtime_revision == SECOND_RUNTIME
    assert read_run(client, first["id"]) == old
    assert publication_count(database) == 0


@pytest.mark.parametrize("extension", ["txt", "xls", "xlsb", "xlsm", "pdf"])
def test_annotations_rejects_unsupported_extensions_without_enqueuing(
    client: TestClient, annotations: RecordingAnnotations, extension: str
) -> None:
    _, asset = prepare(client)
    version = upload(client, asset, SOURCE, filename=f"labels.{extension}").json()
    endpoint = f"/api/v1/versions/{version['id']}/processing-runs"
    response = client.post(
        endpoint,
        headers={"Idempotency-Key": "unsupported"},
        json={"processor_name": "detection-package", "config": DEFAULT_CONFIG},
    )
    assert response.status_code == 415, response.text
    assert client.get(endpoint).json() == []
    assert annotations.calls == []


def test_annotations_missing_runtime_and_invalid_options_do_not_enqueue(
    client: TestClient, annotations: RecordingAnnotations
) -> None:
    version = import_annotations(client)
    endpoint = f"/api/v1/versions/{version['id']}/processing-runs"
    invalid = [
        {},
        {"format": "coco"},
        {"format": "yolo"},
        {
            "format": "coco",
            "coco_splits": DEFAULT_CONFIG["coco_splits"],
            "yolo_yaml": "data.yaml",
        },
        {
            "format": "yolo",
            "yolo_yaml": "data.yaml",
            "coco_splits": DEFAULT_CONFIG["coco_splits"],
        },
        *[{**DEFAULT_CONFIG, "max_images": value} for value in (0, 501, True, "100")],
        *[
            {**DEFAULT_CONFIG, "max_annotations": value}
            for value in (0, 50001, False, "100")
        ],
        *[{**DEFAULT_CONFIG, "timeout_seconds": value} for value in (0, 121, True)],
        {**DEFAULT_CONFIG, "runtime_sha256": FIRST_RUNTIME},
        {**DEFAULT_CONFIG, "allow_network": True},
        {
            **DEFAULT_CONFIG,
            "coco_splits": {"train": {"annotations": 1, "images": "images"}},
        },
        {
            **DEFAULT_CONFIG,
            "coco_splits": {
                "train": {"annotations": "a.json", "images": "images", "extra": True}
            },
        },
        {"format": "yolo", "yolo_yaml": 1},
    ]
    for options in invalid:
        response = client.post(
            endpoint,
            headers={"Idempotency-Key": "invalid"},
            json={"processor_name": "detection-package", "config": options},
        )
        assert response.status_code == 422, (options, response.text)
    for extra in (
        {"processor_version": "unsupported"},
        {"model_name": "model"},
        {"model_revision": SECOND_RUNTIME},
        {"unexpected_field": True},
    ):
        response = client.post(
            endpoint,
            headers={"Idempotency-Key": "invalid-request"},
            json={
                "processor_name": "detection-package",
                "config": DEFAULT_CONFIG,
                **extra,
            },
        )
        assert response.status_code == 422, response.text
    annotations.identity_error = DocumentError(
        "annotation_runtime_missing", "固定依赖缺失。"
    )
    response = client.post(
        endpoint,
        headers={"Idempotency-Key": "missing-runtime"},
        json={"processor_name": "detection-package", "config": DEFAULT_CONFIG},
    )
    assert response.status_code == 503, response.text
    assert client.get(endpoint).json() == []
    assert annotations.calls == []


@pytest.mark.parametrize(
    "code",
    [
        "annotation_invalid",
        "annotation_limit_exceeded",
        "annotation_unsupported",
        "document_timeout",
        "annotation_runtime_missing",
        "processor_unavailable",
    ],
)
def test_annotations_failure_and_retry_preserve_attempt_and_frozen_runtime(
    client: TestClient, database: Engine, annotations: RecordingAnnotations, code: str
) -> None:
    version = import_annotations(client)
    run = create_run(client, version["id"], processor_name="detection-package")
    annotations.conversion_error = DocumentError(code, f"标注边界测试故障：{code}。")
    service: Processing = client.app.state.processing
    service.execute(UUID(run["id"]))
    failed = read_run(client, run["id"])
    assert failed["status"] == "failed"
    failure = failed["attempts"][0]
    assert failure["error_code"] == code
    assert failure["artifacts"] == []
    assert failure["started_at"] and failure["finished_at"]
    response = client.post(f"/api/v1/processing-runs/{run['id']}/retry")
    assert response.status_code == 200, response.text
    assert response.json()["attempts"][0] == failure
    annotations.conversion_error = None
    service.execute(UUID(run["id"]))
    completed = read_run(client, run["id"])
    assert completed["status"] == "succeeded"
    assert completed["attempts"][0] == failure
    assert len(completed["attempts"][1]["artifacts"]) == 2
    assert completed["config"]["runtime_sha256"] == FIRST_RUNTIME
    assert [call.runtime_revision for call in annotations.calls] == [FIRST_RUNTIME] * 2
    assert publication_count(database) == 0


def test_queued_annotations_cannot_substitute_runtime(
    client: TestClient, annotations: RecordingAnnotations
) -> None:
    version = import_annotations(client)
    run = create_run(client, version["id"], processor_name="detection-package")
    annotations.runtime_hash = SECOND_RUNTIME
    service: Processing = client.app.state.processing
    service.execute(UUID(run["id"]))
    failed = read_run(client, run["id"])
    assert failed["status"] == "failed"
    assert failed["config"] == run["config"]
    assert failed["attempts"][0]["artifacts"] == []
    assert all(call.runtime_revision == FIRST_RUNTIME for call in annotations.calls)


def test_annotations_artifact_storage_failure_has_no_partial_registration(
    client: TestClient,
    database: Engine,
    annotations: RecordingAnnotations,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    version = import_annotations(client)
    run = create_run(client, version["id"], processor_name="detection-package")
    blobs: BlobStore = client.app.state.catalog.blobs
    write = blobs.write
    second_content = annotations.result.artifacts[1][3]

    def fail_second(content: bytes) -> str:
        if content == second_content:
            raise BlobIntegrityError("测试第二份标注产物存储失败。")
        return write(content)

    with monkeypatch.context() as patch:
        patch.setattr(blobs, "write", fail_second)
        service: Processing = client.app.state.processing
        service.execute(UUID(run["id"]))
    failed = read_run(client, run["id"])
    assert failed["status"] == "failed"
    assert failed["attempts"][0]["error_code"] == "artifact_write_failed"
    assert failed["attempts"][0]["artifacts"] == []
    assert blobs.verify(version["content_sha256"], len(SOURCE)).read_bytes() == SOURCE
    assert publication_count(database) == 0


def test_quality_failure_is_successful_inspection_with_two_quarantined_artifacts(
    client: TestClient, database: Engine, annotations: RecordingAnnotations
) -> None:
    quality = {
        **annotations.result.quality_report,
        "validation_status": "failed",
        "issues": [
            {
                "code": "annotation.bbox",
                "severity": "error",
                "detail": "原始框越界，未裁剪。",
                "location": {"path": "annotations.json", "pointer": "/annotations/0"},
            }
        ],
    }
    dataset_part = annotations.result.artifacts[0]
    annotations.result = DocumentResult(
        artifacts=[
            dataset_part,
            (
                "annotation-quality.json",
                "annotation_quality",
                "application/json",
                json.dumps(quality, ensure_ascii=False).encode(),
                {"scope": "package"},
            ),
        ],
        quality_report=quality,
        resources={"images": 1, "annotations": 1},
    )
    version = import_annotations(client)
    run = create_run(client, version["id"])
    client.app.state.processing.execute(UUID(run["id"]))
    completed = read_run(client, run["id"])
    assert completed["status"] == "succeeded"
    (attempt,) = completed["attempts"]
    assert attempt["error_code"] is None
    assert attempt["quality_report"]["validation_status"] == "failed"
    assert attempt["quality_report"]["semantic_status"] == "needs_review"
    assert attempt["quality_report"]["release_eligible"] is False
    assert len(attempt["artifacts"]) == 2
    assert publication_count(database) == 0
    assert client.get(f"/api/v1/versions/{version['id']}/download").status_code == 409


def test_yolo_configuration_preserves_original_path_and_does_not_default_to_coco(
    client: TestClient, annotations: RecordingAnnotations
) -> None:
    version = import_annotations(client)
    run = create_run(
        client, version["id"], config={"format": "yolo", "yolo_yaml": "raw/data.yaml"}
    )
    assert run["config"] == {
        "format": "yolo",
        "max_images": 500,
        "max_annotations": 50000,
        "timeout_seconds": 60,
        "coco_splits": {},
        "yolo_yaml": "raw/data.yaml",
        "runtime_sha256": FIRST_RUNTIME,
    }
    client.app.state.processing.execute(UUID(run["id"]))
    assert annotations.calls[0].config == {
        key: value for key, value in run["config"].items() if key != "runtime_sha256"
    }


def test_missing_annotation_artifact_marks_availability_without_rewriting_success(
    client: TestClient, database: Engine, annotations: RecordingAnnotations
) -> None:
    version = import_annotations(client)
    run = create_run(client, version["id"])
    client.app.state.processing.execute(UUID(run["id"]))
    completed = read_run(client, run["id"])
    artifact = completed["attempts"][0]["artifacts"][0]
    blobs: BlobStore = client.app.state.catalog.blobs
    blobs.path_for(artifact["content_sha256"]).unlink()
    after = read_run(client, run["id"])
    assert after["status"] == "succeeded"
    assert after["config"] == completed["config"]
    missing = next(
        item
        for item in after["attempts"][0]["artifacts"]
        if item["id"] == artifact["id"]
    )
    assert missing["available"] is False
    assert missing["availability_error"]
    assert publication_count(database) == 0
