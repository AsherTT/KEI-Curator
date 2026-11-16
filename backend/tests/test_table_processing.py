"""表格适配器替身的集成契约测试，不代替真实 XLSX 样本执行。"""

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
from kei.contracts.processing import XlsxConfig
from kei.modules.processing import Processing
from kei.processing.documents import DocumentError, DocumentResult

FIRST_RUNTIME = "1" * 64
SECOND_RUNTIME = "2" * 64
DEFAULT_CONFIG = {
    "max_sheets": 50,
    "max_cells": 100000,
    "timeout_seconds": 60,
    "sheet_context": {},
}
SOURCE = b"contract seam: actual XLSX parsing is verified in table-runtime"


@dataclass(frozen=True)
class TableCall:
    path: Path
    content: bytes
    config: dict
    runtime_revision: str


class RecordingTables:
    """只替换表格转换边界，记录与对象存储仍使用真实实现。"""

    def __init__(self) -> None:
        self.runtime_hash = FIRST_RUNTIME
        self.identity_error: DocumentError | None = None
        self.conversion_error: DocumentError | None = None
        self.calls: list[TableCall] = []
        quality = {
            "rule_version": "m3-xlsx-1",
            "integrity_status": "passed",
            "semantic_status": "needs_review",
            "issues": [{"code": "missing_context", "sheet": "Sheet1"}],
            "scope": "仅核对适配器返回值保存，不证明 XLSX 内容正确。",
        }
        workbook = {
            "schema_version": "m3-xlsx-workbook-1",
            "epoch": "1900",
            "sheets": [{"name": "Sheet1", "cells": [{"address": "A1"}]}],
        }
        self.result = DocumentResult(
            artifacts=[
                (
                    "workbook.json",
                    "workbook_structure",
                    "application/json",
                    json.dumps(workbook).encode(),
                    {"scope": "workbook"},
                ),
                (
                    "table-quality.json",
                    "table_quality",
                    "application/json",
                    json.dumps(quality, ensure_ascii=False).encode(),
                    {"scope": "file"},
                ),
            ],
            quality_report=quality,
            resources={"sheet_count": 1, "cell_count": 1},
        )

    def identity(self) -> str:
        if self.identity_error is not None:
            raise self.identity_error
        return self.runtime_hash

    def convert(
        self, input_path: Path, config: XlsxConfig, revision: str
    ) -> DocumentResult:
        self.calls.append(
            TableCall(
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
def tables(client: TestClient, database: Engine) -> RecordingTables:
    adapter = RecordingTables()
    client.app.state.processing = Processing(
        database, client.app.state.catalog.blobs, tables=adapter
    )
    return adapter


def import_xlsx(client: TestClient) -> dict:
    _, asset = prepare(client)
    response = upload(client, asset, SOURCE, filename="quarter.xlsx")
    assert response.status_code == 201, response.text
    return response.json()


def test_xlsx_only_enqueues_and_freezes_runtime_and_default_configuration(
    client: TestClient, tables: RecordingTables
) -> None:
    version = import_xlsx(client)
    run = create_run(client, version["id"], processor_name="xlsx-semantic")
    assert run["processor_version"] == "3.1.5"
    assert run["rule_version"] == "m3-xlsx-1"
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
        processor_name="xlsx-semantic",
        processor_version="3.1.5",
        config=DEFAULT_CONFIG,
    )
    assert repeated == run
    assert tables.calls == []


def test_xlsx_outputs_preserve_adapter_bytes_lineage_and_original_quarantine(
    client: TestClient, database: Engine, tables: RecordingTables
) -> None:
    version = import_xlsx(client)
    run = create_run(client, version["id"], processor_name="xlsx-semantic")
    publications_before = publication_count(database)
    service: Processing = client.app.state.processing
    service.execute(UUID(run["id"]))
    completed = read_run(client, run["id"])
    assert completed["status"] == "succeeded"
    assert completed["config"] == run["config"]
    assert completed["config_sha256"] == run["config_sha256"]
    assert len(tables.calls) == 1
    blobs: BlobStore = client.app.state.catalog.blobs
    call = tables.calls[0]
    assert call.path == blobs.path_for(version["content_sha256"])
    assert call.content == SOURCE
    assert call.config == DEFAULT_CONFIG
    assert call.runtime_revision == FIRST_RUNTIME
    attempt = completed["attempts"][0]
    assert attempt["status"] == "succeeded"
    assert attempt["error_code"] is attempt["error_message"] is None
    for key, value in tables.result.quality_report.items():
        assert attempt["quality_report"][key] == value
    assert attempt["quality_report"]["semantic_status"] == "needs_review"
    for key, value in tables.result.resources.items():
        assert attempt["resources"][key] == value
    artifacts = {a["name"]: a for a in attempt["artifacts"]}
    assert set(artifacts) == {"workbook.json", "table-quality.json"}
    for name, kind, media, content, locator in tables.result.artifacts:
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
    assert len(tables.calls) == 1


def test_xlsx_runtime_and_configuration_changes_keep_old_completed_runs(
    client: TestClient, database: Engine, tables: RecordingTables
) -> None:
    version = import_xlsx(client)
    first = create_run(client, version["id"], processor_name="xlsx-semantic")
    service: Processing = client.app.state.processing
    service.execute(UUID(first["id"]))
    old = read_run(client, first["id"])
    options = {
        "max_sheets": 2,
        "max_cells": 500,
        "timeout_seconds": 120,
        "sheet_context": {"Sheet1": {"unit": "万元", "period": "2026Q3"}},
    }
    second = create_run(
        client,
        version["id"],
        key="changed-options",
        processor_name="xlsx-semantic",
        config=options,
    )
    service.execute(UUID(second["id"]))
    assert tables.calls[-1].config == options
    assert second["config_sha256"] != first["config_sha256"]
    tables.runtime_hash = SECOND_RUNTIME
    response = client.post(
        f"/api/v1/versions/{version['id']}/processing-runs",
        headers={"Idempotency-Key": "processing-first"},
        json={"processor_name": "xlsx-semantic"},
    )
    assert response.status_code == 409, response.text
    third = create_run(
        client, version["id"], key="changed-runtime", processor_name="xlsx-semantic"
    )
    assert third["config"]["runtime_sha256"] == SECOND_RUNTIME
    assert third["config_sha256"] != first["config_sha256"]
    assert third["id"] not in {first["id"], second["id"]}
    service.execute(UUID(third["id"]))
    assert tables.calls[-1].runtime_revision == SECOND_RUNTIME
    assert read_run(client, first["id"]) == old
    assert publication_count(database) == 0


@pytest.mark.parametrize("extension", ["txt", "xls", "xlsb", "xlsm", "pdf"])
def test_xlsx_rejects_unsupported_extensions_without_enqueuing(
    client: TestClient, tables: RecordingTables, extension: str
) -> None:
    _, asset = prepare(client)
    version = upload(client, asset, SOURCE, filename=f"quarter.{extension}").json()
    endpoint = f"/api/v1/versions/{version['id']}/processing-runs"
    response = client.post(
        endpoint,
        headers={"Idempotency-Key": "unsupported"},
        json={"processor_name": "xlsx-semantic"},
    )
    assert response.status_code == 415, response.text
    assert client.get(endpoint).json() == []
    assert tables.calls == []


def test_xlsx_missing_runtime_and_invalid_options_do_not_enqueue(
    client: TestClient, tables: RecordingTables
) -> None:
    version = import_xlsx(client)
    endpoint = f"/api/v1/versions/{version['id']}/processing-runs"
    invalid = [
        {"max_sheets": 0},
        {"max_sheets": 51},
        {"max_sheets": True},
        {"max_cells": 0},
        {"max_cells": 100001},
        {"max_cells": False},
        {"timeout_seconds": 0},
        {"timeout_seconds": 121},
        {"timeout_seconds": True},
        {"max_cells": "100"},
        {"runtime_sha256": FIRST_RUNTIME},
        {"allow_network": True},
        {"sheet_context": {"Sheet1": {"unit": 100}}},
        {"sheet_context": {"Sheet1": {"period": True}}},
        {"sheet_context": {"Sheet1": {"unknown": "value"}}},
    ]
    for options in invalid:
        response = client.post(
            endpoint,
            headers={"Idempotency-Key": "invalid"},
            json={"processor_name": "xlsx-semantic", "config": options},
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
            json={"processor_name": "xlsx-semantic", **extra},
        )
        assert response.status_code == 422, response.text
    tables.identity_error = DocumentError("table_runtime_missing", "固定依赖缺失。")
    response = client.post(
        endpoint,
        headers={"Idempotency-Key": "missing-runtime"},
        json={"processor_name": "xlsx-semantic"},
    )
    assert response.status_code == 503, response.text
    assert client.get(endpoint).json() == []
    assert tables.calls == []


@pytest.mark.parametrize(
    "code",
    [
        "table_invalid",
        "table_limit_exceeded",
        "table_unsupported",
        "table_context_invalid",
        "table_empty",
        "document_timeout",
        "table_runtime_missing",
        "processor_unavailable",
    ],
)
def test_xlsx_failure_and_retry_preserve_attempt_and_frozen_runtime(
    client: TestClient, database: Engine, tables: RecordingTables, code: str
) -> None:
    version = import_xlsx(client)
    run = create_run(client, version["id"], processor_name="xlsx-semantic")
    tables.conversion_error = DocumentError(code, f"表格边界测试故障：{code}。")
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
    tables.conversion_error = None
    service.execute(UUID(run["id"]))
    completed = read_run(client, run["id"])
    assert completed["status"] == "succeeded"
    assert completed["attempts"][0] == failure
    assert len(completed["attempts"][1]["artifacts"]) == 2
    assert completed["config"]["runtime_sha256"] == FIRST_RUNTIME
    assert [call.runtime_revision for call in tables.calls] == [FIRST_RUNTIME] * 2
    assert publication_count(database) == 0


def test_queued_xlsx_cannot_substitute_runtime(
    client: TestClient, tables: RecordingTables
) -> None:
    version = import_xlsx(client)
    run = create_run(client, version["id"], processor_name="xlsx-semantic")
    tables.runtime_hash = SECOND_RUNTIME
    service: Processing = client.app.state.processing
    service.execute(UUID(run["id"]))
    failed = read_run(client, run["id"])
    assert failed["status"] == "failed"
    assert failed["config"] == run["config"]
    assert failed["attempts"][0]["artifacts"] == []
    assert all(call.runtime_revision == FIRST_RUNTIME for call in tables.calls)


def test_xlsx_artifact_storage_failure_has_no_partial_registration(
    client: TestClient,
    database: Engine,
    tables: RecordingTables,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    version = import_xlsx(client)
    run = create_run(client, version["id"], processor_name="xlsx-semantic")
    blobs: BlobStore = client.app.state.catalog.blobs
    write = blobs.write
    second_content = tables.result.artifacts[1][3]

    def fail_second(content: bytes) -> str:
        if content == second_content:
            raise BlobIntegrityError("测试第二份表格产物存储失败。")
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
