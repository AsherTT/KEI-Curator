"""文档适配器替身的集成契约测试，不代表真实 Docling 解析通过。"""

import hashlib
import json
from dataclasses import dataclass
from pathlib import Path
from uuid import UUID

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import Engine
from test_catalog import prepare, upload
from test_processing import create_run, publication_count, read_run

from kei.adapters.blobs import BlobIntegrityError, BlobStore
from kei.contracts.processing import PdfConfig
from kei.modules.processing import Processing
from kei.processing.documents import DocumentError, DocumentResult

FIRST_BUNDLE = "1" * 64
SECOND_BUNDLE = "2" * 64
DEFAULT_PDF_CONFIG = {
    "ocr_mode": "auto",
    "max_pages": 10,
    "timeout_seconds": 180,
}


def contract_pdf() -> bytes:
    """自行生成一页原件，替身仅读取字节，不对解析能力作结论。"""
    text = b"BT /F1 12 Tf 72 720 Td (Quarter amount 1250) Tj ET\n"
    objects = [
        b"<< /Type /Catalog /Pages 2 0 R >>",
        b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
        b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] "
        b"/Resources << /Font << /F1 5 0 R >> >> /Contents 4 0 R >>",
        b"<< /Length "
        + str(len(text)).encode()
        + b" >>\nstream\n"
        + text
        + b"endstream",
        b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>",
    ]
    content = bytearray(b"%PDF-1.4\n")
    offsets = []
    for number, body in enumerate(objects, start=1):
        offsets.append(len(content))
        content.extend(f"{number} 0 obj\n".encode() + body + b"\nendobj\n")
    xref = len(content)
    content.extend(f"xref\n0 {len(objects) + 1}\n0000000000 65535 f \n".encode())
    for offset in offsets:
        content.extend(f"{offset:010} 00000 n \n".encode())
    content.extend(
        f"trailer\n<< /Size {len(objects) + 1} /Root 1 0 R >>\n"
        f"startxref\n{xref}\n%%EOF\n".encode()
    )
    return bytes(content)


@dataclass(frozen=True)
class DocumentCall:
    path: Path
    content: bytes
    config: dict
    model_revision: str


class RecordingDocuments:
    """只替换外部文档转换边界，任务、数据库和对象存储均使用真实实现。"""

    def __init__(self) -> None:
        self.bundle_hash = FIRST_BUNDLE
        self.identity_error: DocumentError | None = None
        self.conversion_error: DocumentError | None = None
        self.calls: list[DocumentCall] = []
        report = {
            "rule_version": "m3-pdf-1",
            "integrity_status": "passed",
            "parse_status": "passed",
            "semantic_status": "not_evaluated",
            "ocr_mode": "auto",
            "ocr_used": True,
            "scope": "仅验证适配器返回值的保存，不证明真实文档解析或内容正确。",
        }
        structure = {
            "pages": [{"page_no": 1, "width": 612, "height": 792}],
            "texts": [
                {
                    "text": "Quarter amount 1250",
                    "prov": [{"page_no": 1, "bbox": [72, 60, 210, 80]}],
                }
            ],
            "tables": [{"data": [["季度", "金额"], ["Q1", "1250"]]}],
        }
        self.result = DocumentResult(
            artifacts=[
                (
                    "document.json",
                    "document_structure",
                    "application/json",
                    json.dumps(structure, ensure_ascii=False).encode(),
                    {"scope": "document", "page_numbers": [1]},
                ),
                (
                    "document.md",
                    "markdown",
                    "text/markdown; charset=utf-8",
                    "Quarter amount 1250\n\n|季度|金额|\n|Q1|1250|\n".encode(),
                    {"scope": "document", "page_numbers": [1]},
                ),
                (
                    "document-quality.json",
                    "quality_report",
                    "application/json",
                    json.dumps(report, ensure_ascii=False).encode(),
                    {"scope": "file"},
                ),
            ],
            quality_report=report,
            resources={"page_count": 1, "table_count": 1, "ocr_used": True},
        )

    def identity(self) -> str:
        if self.identity_error is not None:
            raise self.identity_error
        return self.bundle_hash

    def convert(
        self, input_path: Path, config: PdfConfig, model_revision: str
    ) -> DocumentResult:
        self.calls.append(
            DocumentCall(
                input_path,
                input_path.read_bytes(),
                config.model_dump(mode="json"),
                model_revision,
            )
        )
        if self.conversion_error is not None:
            raise self.conversion_error
        if model_revision != self.bundle_hash:
            raise DocumentError("model_missing", "冻结的模型包当前不可用。")
        return self.result


@pytest.fixture
def documents(client: TestClient, database: Engine) -> RecordingDocuments:
    adapter = RecordingDocuments()
    client.app.state.processing = Processing(
        database, client.app.state.catalog.blobs, documents=adapter
    )
    return adapter


def import_pdf(client: TestClient) -> dict:
    _, asset = prepare(client)
    response = upload(client, asset, contract_pdf(), filename="quarter.pdf")
    assert response.status_code == 201, response.text
    return response.json()


def test_pdf_api_only_enqueues_and_freezes_models_and_default_configuration(
    client: TestClient, documents: RecordingDocuments
) -> None:
    version = import_pdf(client)
    run = create_run(client, version["id"], processor_name="docling-pdf")
    assert run["processor_name"] == "docling-pdf"
    assert run["processor_version"] == "2.150.0"
    assert run["rule_version"] == "m3-pdf-1"
    assert run["model_name"] == "docling-cpu-bundle"
    assert run["model_revision"] == FIRST_BUNDLE
    assert run["input_sha256"] == hashlib.sha256(contract_pdf()).hexdigest()
    assert run["input_byte_size"] == len(contract_pdf())
    assert run["config"] == DEFAULT_PDF_CONFIG
    assert run["status"] == "queued"
    assert len(run["attempts"]) == 1
    assert run["attempts"][0]["status"] == "queued"
    assert run["attempts"][0]["artifacts"] == []
    assert run["attempts"][0]["started_at"] is None
    assert run["attempts"][0]["finished_at"] is None
    assert read_run(client, run["id"]) == run
    assert documents.calls == []

    repeated = create_run(
        client,
        version["id"],
        processor_name="docling-pdf",
        processor_version="2.150.0",
        config=DEFAULT_PDF_CONFIG,
    )
    assert repeated == run
    assert documents.calls == []


def test_document_outputs_keep_adapter_bytes_locations_and_source_version(
    client: TestClient, database: Engine, documents: RecordingDocuments
) -> None:
    version = import_pdf(client)
    run = create_run(client, version["id"], processor_name="docling-pdf")
    publications_before = publication_count(database)
    service: Processing = client.app.state.processing
    service.execute(UUID(run["id"]))
    completed = read_run(client, run["id"])
    assert completed["status"] == "succeeded"
    assert completed["model_revision"] == FIRST_BUNDLE
    assert completed["config_sha256"] == run["config_sha256"]
    assert len(documents.calls) == 1
    call = documents.calls[0]
    blobs: BlobStore = client.app.state.catalog.blobs
    assert call.path == blobs.path_for(version["content_sha256"])
    assert call.content == contract_pdf()
    assert call.config == DEFAULT_PDF_CONFIG
    assert call.model_revision == FIRST_BUNDLE
    assert len(completed["attempts"]) == 1
    attempt = completed["attempts"][0]
    assert attempt["status"] == "succeeded"
    assert attempt["error_code"] is attempt["error_message"] is None
    for field, value in documents.result.quality_report.items():
        assert attempt["quality_report"][field] == value
    assert attempt["quality_report"]["semantic_status"] == "not_evaluated"
    for field, value in documents.result.resources.items():
        assert attempt["resources"][field] == value
    artifacts = {item["name"]: item for item in attempt["artifacts"]}
    assert set(artifacts) == {
        "document.json",
        "document.md",
        "document-quality.json",
    }
    for name, kind, media_type, content, locator in documents.result.artifacts:
        artifact = artifacts[name]
        assert artifact["kind"] == kind
        assert artifact["media_type"] == media_type
        assert artifact["source_locator"] == {**locator, "version_id": version["id"]}
        assert artifact["content_sha256"] == hashlib.sha256(content).hexdigest()
        assert artifact["byte_size"] == len(content)
        assert artifact["available"]
        assert artifact["availability_error"] is None
        assert (
            blobs.verify(artifact["content_sha256"], len(content)).read_bytes()
            == content
        )
    assert blobs.verify(
        version["content_sha256"], version["byte_size"]
    ).read_bytes() == (contract_pdf())
    assert publication_count(database) == publications_before
    assert client.get(f"/api/v1/versions/{version['id']}/download").status_code == 409

    # 成功后的重复执行和重试不重新进入外部转换器。
    service.execute(UUID(run["id"]))
    assert client.post(f"/api/v1/processing-runs/{run['id']}/retry").json() == completed
    assert read_run(client, run["id"]) == completed
    assert len(documents.calls) == 1


def test_pdf_configuration_and_model_changes_preserve_old_completed_runs(
    client: TestClient, database: Engine, documents: RecordingDocuments
) -> None:
    version = import_pdf(client)
    first = create_run(client, version["id"], processor_name="docling-pdf")
    service: Processing = client.app.state.processing
    service.execute(UUID(first["id"]))
    original_completed = read_run(client, first["id"])

    changed_config = {"ocr_mode": "force", "max_pages": 2, "timeout_seconds": 60}
    config_run = create_run(
        client,
        version["id"],
        key="changed-ocr-config",
        processor_name="docling-pdf",
        config=changed_config,
    )
    assert config_run["id"] != first["id"]
    assert config_run["config_sha256"] != first["config_sha256"]
    assert config_run["input_sha256"] == first["input_sha256"]
    assert config_run["model_revision"] == FIRST_BUNDLE
    service.execute(UUID(config_run["id"]))
    assert documents.calls[-1].config == changed_config
    config_completed = read_run(client, config_run["id"])

    documents.bundle_hash = SECOND_BUNDLE
    response = client.post(
        f"/api/v1/versions/{version['id']}/processing-runs",
        headers={"Idempotency-Key": "processing-first"},
        json={"processor_name": "docling-pdf"},
    )
    assert response.status_code == 409, response.text
    model_run = create_run(
        client, version["id"], key="changed-model-bundle", processor_name="docling-pdf"
    )
    assert model_run["id"] not in {first["id"], config_run["id"]}
    assert model_run["model_revision"] == SECOND_BUNDLE
    assert model_run["config_sha256"] == first["config_sha256"]
    assert model_run["input_sha256"] == first["input_sha256"]
    service.execute(UUID(model_run["id"]))
    assert documents.calls[-1].model_revision == SECOND_BUNDLE
    assert read_run(client, first["id"]) == original_completed
    assert read_run(client, config_run["id"]) == config_completed
    assert publication_count(database) == 0


def test_pdf_request_rejects_non_pdf_and_unavailable_bundle_without_enqueuing(
    client: TestClient, documents: RecordingDocuments
) -> None:
    _, asset = prepare(client)
    text_version = upload(client, asset, b"plain text", filename="quarter.txt").json()
    response = client.post(
        f"/api/v1/versions/{text_version['id']}/processing-runs",
        headers={"Idempotency-Key": "unsupported-text"},
        json={"processor_name": "docling-pdf"},
    )
    assert response.status_code == 415, response.text
    assert (
        client.get(f"/api/v1/versions/{text_version['id']}/processing-runs").json()
        == []
    )
    assert documents.calls == []

    version = import_pdf(client)
    documents.identity_error = DocumentError("model_missing", "离线模型包缺失。")
    response = client.post(
        f"/api/v1/versions/{version['id']}/processing-runs",
        headers={"Idempotency-Key": "missing-model-bundle"},
        json={"processor_name": "docling-pdf"},
    )
    assert response.status_code == 503, response.text
    assert response.json()["detail"]
    assert client.get(f"/api/v1/versions/{version['id']}/processing-runs").json() == []
    assert documents.calls == []


def test_invalid_pdf_options_do_not_create_processing_records(
    client: TestClient, documents: RecordingDocuments
) -> None:
    version = import_pdf(client)
    endpoint = f"/api/v1/versions/{version['id']}/processing-runs"
    invalid_options = [
        {"ocr_mode": "unsupported"},
        {"ocr_mode": True},
        {"max_pages": 0},
        {"max_pages": 21},
        {"max_pages": True},
        {"max_pages": False},
        {"timeout_seconds": 0},
        {"timeout_seconds": 301},
        {"timeout_seconds": True},
        {"timeout_seconds": False},
        {"allow_network": True},
        {"include_filename": True},
    ]
    for config in invalid_options:
        response = client.post(
            endpoint,
            headers={"Idempotency-Key": "invalid-options"},
            json={"processor_name": "docling-pdf", "config": config},
        )
        assert response.status_code == 422, response.text
    for additional in (
        {"processor_version": "unsupported"},
        {"model_revision": SECOND_BUNDLE},
        {"unexpected_field": True},
    ):
        response = client.post(
            endpoint,
            headers={"Idempotency-Key": "invalid-request"},
            json={"processor_name": "docling-pdf", **additional},
        )
        assert response.status_code == 422, response.text
    assert client.get(endpoint).json() == []
    assert documents.calls == []


@pytest.mark.parametrize("ocr_mode", ["off", "auto", "force"])
def test_pdf_options_reach_converter_without_changing_recorded_configuration(
    client: TestClient, documents: RecordingDocuments, ocr_mode: str
) -> None:
    version = import_pdf(client)
    config = {"ocr_mode": ocr_mode, "max_pages": 1, "timeout_seconds": 300}
    run = create_run(client, version["id"], processor_name="docling-pdf", config=config)
    assert run["config"] == config
    service: Processing = client.app.state.processing
    service.execute(UUID(run["id"]))
    completed = read_run(client, run["id"])
    assert completed["status"] == "succeeded"
    assert completed["config"] == config
    assert completed["config_sha256"] == run["config_sha256"]
    assert documents.calls[0].config == config
    assert documents.calls[0].model_revision == FIRST_BUNDLE


@pytest.mark.parametrize(
    "code", ["document_timeout", "model_missing", "document_partial_failed"]
)
def test_document_conversion_failure_survives_retry_without_partial_artifacts(
    client: TestClient,
    database: Engine,
    documents: RecordingDocuments,
    code: str,
) -> None:
    version = import_pdf(client)
    run = create_run(client, version["id"], processor_name="docling-pdf")
    detail = f"文档适配器测试故障：{code}。"
    documents.conversion_error = DocumentError(code, detail)
    service: Processing = client.app.state.processing
    service.execute(UUID(run["id"]))
    failed = read_run(client, run["id"])
    assert failed["status"] == "failed"
    assert failed["model_revision"] == FIRST_BUNDLE
    failure = failed["attempts"][0]
    assert failure["status"] == "failed"
    assert failure["error_code"] == code
    assert failure["error_message"] == detail
    assert failure["started_at"]
    assert failure["finished_at"]
    assert failure["artifacts"] == []
    assert publication_count(database) == 0

    response = client.post(f"/api/v1/processing-runs/{run['id']}/retry")
    assert response.status_code == 200, response.text
    retried = response.json()
    assert retried["status"] == "queued"
    assert retried["attempts"][0] == failure
    assert [attempt["number"] for attempt in retried["attempts"]] == [1, 2]
    documents.conversion_error = None
    service.execute(UUID(run["id"]))
    completed = read_run(client, run["id"])
    assert completed["status"] == "succeeded"
    assert completed["attempts"][0] == failure
    assert completed["attempts"][1]["status"] == "succeeded"
    assert len(completed["attempts"][1]["artifacts"]) == 3
    assert [call.model_revision for call in documents.calls] == [FIRST_BUNDLE] * 2
    assert publication_count(database) == 0


def test_queued_document_run_cannot_substitute_a_different_model_bundle(
    client: TestClient, documents: RecordingDocuments
) -> None:
    version = import_pdf(client)
    run = create_run(client, version["id"], processor_name="docling-pdf")
    documents.bundle_hash = SECOND_BUNDLE
    service: Processing = client.app.state.processing
    service.execute(UUID(run["id"]))
    observed = read_run(client, run["id"])
    assert observed["status"] == "failed"
    assert observed["model_revision"] == FIRST_BUNDLE
    assert observed["config_sha256"] == run["config_sha256"]
    assert observed["attempts"][0]["artifacts"] == []
    assert observed["attempts"][0]["error_code"]
    assert all(call.model_revision == FIRST_BUNDLE for call in documents.calls)


def test_document_artifact_storage_failure_exposes_no_partial_result(
    client: TestClient,
    database: Engine,
    documents: RecordingDocuments,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    version = import_pdf(client)
    run = create_run(client, version["id"], processor_name="docling-pdf")
    blobs: BlobStore = client.app.state.catalog.blobs
    write = blobs.write
    markdown = next(
        content
        for name, _, _, content, _ in documents.result.artifacts
        if name == "document.md"
    )

    def fail_at_markdown(content: bytes) -> str:
        if content == markdown:
            raise BlobIntegrityError("测试第二份派生产物存储失败。")
        return write(content)

    with monkeypatch.context() as patch:
        patch.setattr(blobs, "write", fail_at_markdown)
        service: Processing = client.app.state.processing
        service.execute(UUID(run["id"]))
    failed = read_run(client, run["id"])
    assert failed["status"] == "failed"
    assert failed["attempts"][0]["error_code"] == "artifact_write_failed"
    assert failed["attempts"][0]["artifacts"] == []
    assert blobs.verify(
        version["content_sha256"], version["byte_size"]
    ).read_bytes() == (contract_pdf())
    assert publication_count(database) == 0
