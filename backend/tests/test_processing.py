"""加工运行的持久化、恢复和原件隔离集成测试。"""

import hashlib
import json
import os
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from uuid import UUID, uuid4

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import Engine, func, select
from sqlalchemy.orm import Session
from test_catalog import prepare, upload

from kei.adapters.blobs import BlobIntegrityError, BlobStore
from kei.adapters.database import PublicationEvent
from kei.contracts.processing import ProcessingRequest
from kei.modules.processing import Processing, ProcessingError


def create_run(
    client: TestClient,
    version_id: str,
    key: str = "processing-first",
    **body: object,
) -> dict:
    response = client.post(
        f"/api/v1/versions/{version_id}/processing-runs",
        headers={"Idempotency-Key": key},
        json=body,
    )
    assert response.status_code == 201, response.text
    return response.json()


def read_run(client: TestClient, run_id: str) -> dict:
    response = client.get(f"/api/v1/processing-runs/{run_id}")
    assert response.status_code == 200, response.text
    return response.json()


def processing_service(client: TestClient, database: Engine) -> Processing:
    return Processing(database, client.app.state.catalog.blobs)


def publication_count(database: Engine) -> int:
    with Session(database) as session:
        return session.scalar(select(func.count()).select_from(PublicationEvent)) or 0


def artifact_contents(client: TestClient, attempt: dict) -> dict[str, dict]:
    blobs: BlobStore = client.app.state.catalog.blobs
    documents = {}
    for artifact in attempt["artifacts"]:
        content = blobs.verify(
            artifact["content_sha256"], artifact["byte_size"]
        ).read_bytes()
        assert hashlib.sha256(content).hexdigest() == artifact["content_sha256"]
        assert len(content) == artifact["byte_size"]
        assert artifact["media_type"] == "application/json"
        assert artifact["available"]
        assert artifact["availability_error"] is None
        documents[artifact["name"]] = json.loads(content)
    return documents


def worker_environment(database: Engine, blobs: BlobStore, temporary: Path) -> dict:
    environment = os.environ.copy()
    backend_root = Path(__file__).resolve().parents[1]
    environment.update(
        KEI_DATABASE_URL=database.url.render_as_string(hide_password=False),
        KEI_STORAGE_ROOT=str(blobs.root),
        PYTHONPATH=os.pathsep.join(
            [str(backend_root / "src"), environment.get("PYTHONPATH", "")]
        ),
        PYTHONDONTWRITEBYTECODE="1",
        PYTHONUTF8="1",
        TEMP=str(temporary),
        TMP=str(temporary),
    )
    return environment


def run_worker(
    database: Engine,
    blobs: BlobStore,
    temporary: Path,
    run_id: str,
    action: str = "run",
) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, "-m", "kei.processing.worker", action, run_id],
        cwd=Path(__file__).resolve().parents[1],
        env=worker_environment(database, blobs, temporary),
        capture_output=True,
        text=True,
        encoding="utf-8",
        timeout=30,
        check=False,
    )


def test_processing_preserves_input_and_records_artifact_lineage(
    client: TestClient, database: Engine
) -> None:
    _, asset = prepare(client)
    original = "固定原件\n不是语义质量结论。".encode()
    version = upload(client, asset, original).json()
    version_id = version["id"]
    service = processing_service(client, database)
    publications_before = publication_count(database)

    queued = create_run(client, version_id)
    assert queued["status"] == "queued"
    assert queued["input_sha256"] == hashlib.sha256(original).hexdigest()
    assert queued["input_byte_size"] == len(original)
    assert queued["version_id"] == version_id
    assert queued["processor_name"] == "input-manifest"
    assert queued["processor_version"] == "1"
    assert queued["rule_version"] == "m3-integrity-1"
    assert queued["model_name"] is queued["model_revision"] is None
    assert queued["config"] == {"include_filename": True}
    assert queued["created_at"]
    assert len(queued["config_sha256"]) == 64
    assert len(queued["attempts"]) == 1
    assert queued["attempts"][0]["number"] == 1
    assert queued["attempts"][0]["status"] == "queued"
    assert queued["attempts"][0]["artifacts"] == []
    assert queued["attempts"][0]["started_at"] is None
    assert queued["attempts"][0]["finished_at"] is None

    service.execute(UUID(queued["id"]))
    completed = read_run(client, queued["id"])
    assert completed["status"] == "succeeded"
    assert len(completed["attempts"]) == 1
    attempt = completed["attempts"][0]
    assert attempt["id"] == queued["attempts"][0]["id"]
    assert attempt["status"] == "succeeded"
    assert attempt["created_at"]
    assert attempt["started_at"]
    assert attempt["finished_at"]
    assert attempt["error_code"] is attempt["error_message"] is None
    assert isinstance(attempt["resources"], dict)
    assert len(attempt["artifacts"]) == 2
    for artifact in attempt["artifacts"]:
        assert artifact["id"]
        assert artifact["kind"]
        assert artifact["source_locator"] == {
            "version_id": version_id,
            "scope": "file",
        }
    documents = artifact_contents(client, attempt)
    assert set(documents) == {"input-manifest.json", "integrity-report.json"}
    manifest = documents["input-manifest.json"]
    assert manifest["schema_version"] == "m3-input-manifest-1"
    assert manifest["input"] == {
        "version_id": version_id,
        "asset_id": asset,
        "content_sha256": version["content_sha256"],
        "byte_size": len(original),
        "media_type": version["media_type"],
        "original_filename": "sample.txt",
    }
    assert manifest["processing"] == {
        "run_id": completed["id"],
        "attempt_id": attempt["id"],
        "attempt_number": 1,
        "processor_name": "input-manifest",
        "processor_version": "1",
        "rule_version": "m3-integrity-1",
        "model_name": None,
        "model_revision": None,
        "config": {"include_filename": True},
        "config_sha256": completed["config_sha256"],
    }
    assert manifest["quality_report_filename"] == "integrity-report.json"
    quality = documents["integrity-report.json"]
    assert quality == attempt["quality_report"]
    assert quality["rule_version"] == "m3-integrity-1"
    assert quality["integrity_status"] == "passed"
    assert quality["semantic_status"] == "not_evaluated"
    assert quality["checks"][0]["code"] == "input_integrity"
    assert quality["checks"][0]["passed"]
    assert quality["scope"]

    # 内部完整性加工不解除原件发布门禁。
    assert client.get(f"/api/v1/versions/{version_id}/download").status_code == 409
    assert publication_count(database) == publications_before
    assert client.post(f"/api/v1/versions/{version_id}/publish").status_code == 200
    download = client.get(f"/api/v1/versions/{version_id}/download")
    assert download.status_code == 200
    assert download.content == original
    assert download.headers["X-Content-SHA256"] == version["content_sha256"]


def test_processing_idempotency_conflict_and_changed_configuration(
    client: TestClient, database: Engine
) -> None:
    _, asset = prepare(client)
    version = upload(client, asset, b"same source").json()
    first = create_run(client, version["id"])
    repeated = create_run(
        client,
        version["id"],
        processor_name="input-manifest",
        processor_version="1",
        config={"include_filename": True},
    )
    assert repeated == first
    conflict = client.post(
        f"/api/v1/versions/{version['id']}/processing-runs",
        headers={"Idempotency-Key": "processing-first"},
        json={"config": {"include_filename": False}},
    )
    assert conflict.status_code == 409, conflict.text
    changed = create_run(
        client,
        version["id"],
        key="different-configuration",
        config={"include_filename": False},
    )
    assert changed["id"] != first["id"]
    assert changed["input_sha256"] == first["input_sha256"]
    assert changed["config_sha256"] != first["config_sha256"]
    service = processing_service(client, database)
    service.execute(UUID(changed["id"]))
    changed = read_run(client, changed["id"])
    manifest = artifact_contents(client, changed["attempts"][0])["input-manifest.json"]
    assert "original_filename" not in manifest["input"]
    assert read_run(client, first["id"]) == first

    first_page = client.get(
        f"/api/v1/versions/{version['id']}/processing-runs", params={"limit": 1}
    )
    second_page = client.get(
        f"/api/v1/versions/{version['id']}/processing-runs",
        params={"limit": 1, "offset": 1},
    )
    assert first_page.status_code == second_page.status_code == 200
    assert len(first_page.json()) == len(second_page.json()) == 1
    assert {first_page.json()[0]["id"], second_page.json()[0]["id"]} == {
        first["id"],
        changed["id"],
    }
    assert (
        client.get(
            f"/api/v1/versions/{version['id']}/processing-runs", params={"offset": 2}
        ).json()
        == []
    )


@pytest.mark.parametrize("damage", ["missing", "corrupt"])
def test_input_failure_is_retained_when_retry_succeeds(
    client: TestClient, database: Engine, damage: str
) -> None:
    _, asset = prepare(client)
    content = b"recoverable input"
    version = upload(client, asset, content).json()
    run = create_run(client, version["id"])
    blobs: BlobStore = client.app.state.catalog.blobs
    original_path = blobs.path_for(version["content_sha256"])
    if damage == "missing":
        original_path.unlink()
    else:
        original_path.write_bytes(b"corrupted input")
    service = processing_service(client, database)
    service.execute(UUID(run["id"]))
    failed = read_run(client, run["id"])
    assert failed["status"] == "failed"
    failure = failed["attempts"][0]
    assert failure["status"] == "failed"
    assert failure["error_code"] == "input_integrity_error"
    assert failure["error_message"]
    assert failure["started_at"]
    assert failure["finished_at"]
    assert failure["quality_report"]["integrity_status"] == "failed"
    assert failure["quality_report"]["semantic_status"] == "not_evaluated"
    assert failure["artifacts"] == []
    assert publication_count(database) == 0

    original_path.unlink(missing_ok=True)
    assert blobs.write(content) == version["content_sha256"]
    response = client.post(f"/api/v1/processing-runs/{run['id']}/retry")
    assert response.status_code == 200, response.text
    retry = response.json()
    assert retry["status"] == "queued"
    assert retry["attempts"][0] == failure
    assert [item["number"] for item in retry["attempts"]] == [1, 2]
    assert retry["attempts"][1]["status"] == "queued"
    assert retry["attempts"][1]["id"] != failure["id"]
    # 重复请求入队不制造多个待执行尝试。
    assert client.post(f"/api/v1/processing-runs/{run['id']}/retry").json() == retry
    service.execute(UUID(run["id"]))
    completed = read_run(client, run["id"])
    assert completed["status"] == "succeeded"
    assert completed["attempts"][0] == failure
    assert completed["attempts"][1]["status"] == "succeeded"
    assert len(completed["attempts"][1]["artifacts"]) == 2
    assert blobs.verify(version["content_sha256"], len(content)).read_bytes() == content
    assert publication_count(database) == 0


def test_successful_run_is_not_executed_or_retried_twice(
    client: TestClient, database: Engine
) -> None:
    _, asset = prepare(client)
    version = upload(client, asset, b"execute only once").json()
    run = create_run(client, version["id"])
    service = processing_service(client, database)
    service.execute(UUID(run["id"]))
    first = read_run(client, run["id"])
    service.execute(UUID(run["id"]))
    response = client.post(f"/api/v1/processing-runs/{run['id']}/retry")
    assert response.status_code == 200, response.text
    assert response.json() == first
    assert read_run(client, run["id"]) == first
    assert publication_count(database) == 0


@pytest.mark.parametrize("damage", ["missing", "corrupt"])
def test_unavailable_artifact_does_not_rewrite_success_history(
    client: TestClient, database: Engine, damage: str
) -> None:
    _, asset = prepare(client)
    version = upload(client, asset, b"original still exists").json()
    run = create_run(client, version["id"])
    service = processing_service(client, database)
    service.execute(UUID(run["id"]))
    completed = read_run(client, run["id"])
    artifacts = completed["attempts"][0]["artifacts"]
    damaged = next(item for item in artifacts if item["name"] == "input-manifest.json")
    blobs: BlobStore = client.app.state.catalog.blobs
    path = blobs.path_for(damaged["content_sha256"])
    if damage == "missing":
        path.unlink()
    else:
        path.write_bytes(b"damaged derivative")

    observed = read_run(client, run["id"])
    assert observed["status"] == "succeeded"
    assert len(observed["attempts"]) == 1
    attempt = observed["attempts"][0]
    assert attempt["status"] == "succeeded"
    assert attempt["quality_report"] == completed["attempts"][0]["quality_report"]
    assert attempt["finished_at"] == completed["attempts"][0]["finished_at"]
    for artifact in attempt["artifacts"]:
        previous = next(item for item in artifacts if item["id"] == artifact["id"])
        assert artifact["content_sha256"] == previous["content_sha256"]
        assert artifact["byte_size"] == previous["byte_size"]
        assert artifact["source_locator"] == previous["source_locator"]
        if artifact["id"] == damaged["id"]:
            assert not artifact["available"]
            assert artifact["availability_error"]
        else:
            assert artifact["available"]
    assert client.post(f"/api/v1/processing-runs/{run['id']}/retry").json() == observed
    assert publication_count(database) == 0


def test_bad_new_run_keeps_old_published_original_and_successful_run(
    client: TestClient, database: Engine
) -> None:
    _, asset = prepare(client)
    original = b"old published original"
    old_version = upload(client, asset, original).json()
    old_run = create_run(client, old_version["id"])
    service = processing_service(client, database)
    service.execute(UUID(old_run["id"]))
    old_completed = read_run(client, old_run["id"])
    assert (
        client.post(f"/api/v1/versions/{old_version['id']}/publish").status_code == 200
    )
    publications_before = publication_count(database)

    new_version = upload(client, asset, b"new input", key="new-input").json()
    new_run = create_run(client, new_version["id"])
    blobs: BlobStore = client.app.state.catalog.blobs
    blobs.path_for(new_version["content_sha256"]).unlink()
    service.execute(UUID(new_run["id"]))
    assert read_run(client, new_run["id"])["status"] == "failed"
    assert read_run(client, old_run["id"]) == old_completed
    published = client.get(f"/api/v1/assets/{asset}/published")
    assert published.status_code == 200, published.text
    assert published.json()["id"] == old_version["id"]
    download = client.get(f"/api/v1/versions/{old_version['id']}/download")
    assert download.status_code == 200
    assert download.content == original
    assert publication_count(database) == publications_before


def test_quarantined_unlicensed_input_can_be_checked_without_becoming_deliverable(
    client: TestClient, database: Engine
) -> None:
    _, asset = prepare(client, approved=False)
    version = upload(client, asset, b"\xff invalid utf-8").json()
    assert version["status"] == "quarantined"
    run = create_run(client, version["id"])
    processing_service(client, database).execute(UUID(run["id"]))
    observed = read_run(client, run["id"])
    assert observed["status"] == "succeeded"
    assert (
        observed["attempts"][0]["quality_report"]["semantic_status"] == "not_evaluated"
    )
    assert client.get(f"/api/v1/versions/{version['id']}/download").status_code == 409
    assert client.post(f"/api/v1/versions/{version['id']}/publish").status_code == 409
    assert publication_count(database) == 0


def test_concurrent_requests_create_one_run_for_one_idempotency_key(
    client: TestClient, database: Engine
) -> None:
    _, asset = prepare(client)
    version = upload(client, asset, b"concurrent create").json()
    service = processing_service(client, database)

    def create() -> UUID:
        return service.create(UUID(version["id"]), ProcessingRequest(), "same-key").id

    with ThreadPoolExecutor(max_workers=4) as executor:
        ids = list(executor.map(lambda _: create(), range(8)))
    assert len(set(ids)) == 1
    runs = client.get(f"/api/v1/versions/{version['id']}/processing-runs").json()
    assert len(runs) == 1
    assert len(runs[0]["attempts"]) == 1
    assert runs[0]["status"] == "queued"


def test_creation_and_execution_enforce_input_budget(
    client: TestClient, database: Engine
) -> None:
    _, asset = prepare(client)
    version = upload(client, asset, b"larger than worker budget").json()
    blobs: BlobStore = client.app.state.catalog.blobs
    small_worker = Processing(database, blobs, max_input_bytes=4)
    with pytest.raises(ProcessingError) as error:
        small_worker.create(UUID(version["id"]), ProcessingRequest(), "too-large")
    assert error.value.status == 413
    assert client.get(f"/api/v1/versions/{version['id']}/processing-runs").json() == []

    run = create_run(client, version["id"])
    small_worker.execute(UUID(run["id"]))
    observed = read_run(client, run["id"])
    assert observed["status"] == "failed"
    assert observed["attempts"][0]["error_code"] == "input_limit_exceeded"
    assert observed["attempts"][0]["artifacts"] == []
    assert blobs.verify(version["content_sha256"], version["byte_size"])


def test_artifact_storage_failure_records_failure_without_publishing(
    client: TestClient, database: Engine, monkeypatch: pytest.MonkeyPatch
) -> None:
    _, asset = prepare(client)
    version = upload(client, asset, b"write failure input").json()
    run = create_run(client, version["id"])
    blobs: BlobStore = client.app.state.catalog.blobs

    def unavailable_storage(content: bytes) -> str:
        raise BlobIntegrityError("测试存储不可写。")

    with monkeypatch.context() as patch:
        patch.setattr(blobs, "write", unavailable_storage)
        processing_service(client, database).execute(UUID(run["id"]))
    observed = read_run(client, run["id"])
    assert observed["status"] == "failed"
    assert observed["attempts"][0]["error_code"] == "artifact_write_failed"
    assert observed["attempts"][0]["error_message"]
    assert observed["attempts"][0]["artifacts"] == []
    assert blobs.verify(version["content_sha256"], version["byte_size"])
    assert publication_count(database) == 0


def test_real_worker_process_reads_and_updates_persisted_run(
    client: TestClient, database: Engine, tmp_path: Path
) -> None:
    _, asset = prepare(client)
    version = upload(client, asset, b"independent worker input").json()
    run = create_run(client, version["id"])
    blobs: BlobStore = client.app.state.catalog.blobs
    result = run_worker(database, blobs, tmp_path, run["id"])
    assert result.returncode == 0, result.stderr
    completed = read_run(client, run["id"])
    assert completed["status"] == "succeeded"
    assert len(completed["attempts"]) == 1
    assert set(artifact_contents(client, completed["attempts"][0])) == {
        "input-manifest.json",
        "integrity-report.json",
    }
    # 同一个CLI再次运行读取已有成功记录，不再生成尝试或结果。
    assert run_worker(database, blobs, tmp_path, run["id"]).returncode == 0
    assert read_run(client, run["id"]) == completed

    failed = create_run(client, version["id"], key="missing-input")
    blobs.path_for(version["content_sha256"]).unlink()
    result = run_worker(database, blobs, tmp_path, failed["id"])
    assert result.returncode == 1, result.stderr
    observed = read_run(client, failed["id"])
    assert observed["status"] == "failed"
    assert observed["attempts"][0]["error_code"] == "input_integrity_error"


def test_active_worker_cannot_be_stolen_and_terminated_worker_can_be_recovered(
    client: TestClient, database: Engine, tmp_path: Path
) -> None:
    _, asset = prepare(client)
    version = upload(client, asset, b"interrupt this actual worker").json()
    run = create_run(client, version["id"])
    service = processing_service(client, database)
    blobs: BlobStore = client.app.state.catalog.blobs
    marker = tmp_path / "worker-is-reading-input"
    # 仅在测试子进程的文件系统边界等待，CLI、数据库和执行锁仍为真实实现。
    wrapper = """
import runpy
import sys
import time
from pathlib import Path
from kei.adapters.blobs import BlobStore

original_verify = BlobStore.verify
digest, marker, run_id = sys.argv[1:]
def wait_at_input(self, requested_digest, size):
    if requested_digest == digest:
        Path(marker).touch()
        while True:
            time.sleep(0.02)
    return original_verify(self, requested_digest, size)
BlobStore.verify = wait_at_input
sys.argv = ['kei.processing.worker', 'run', run_id]
runpy.run_module('kei.processing.worker', run_name='__main__')
"""
    process = subprocess.Popen(
        [
            sys.executable,
            "-c",
            wrapper,
            version["content_sha256"],
            str(marker),
            run["id"],
        ],
        cwd=Path(__file__).resolve().parents[1],
        env=worker_environment(database, blobs, tmp_path),
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        encoding="utf-8",
    )
    try:
        deadline = time.monotonic() + 15
        while not marker.exists():
            if process.poll() is not None:
                _, stderr = process.communicate(timeout=5)
                pytest.fail(f"worker未进入输入读取阶段：{stderr}")
            if time.monotonic() > deadline:
                pytest.fail("worker未在15秒内进入输入读取阶段。")
            time.sleep(0.02)
        active = read_run(client, run["id"])
        assert active["status"] == "running"
        assert active["attempts"][0]["status"] == "running"
        for operation in (service.execute, service.recover, service.retry):
            with pytest.raises(ProcessingError) as error:
                operation(UUID(run["id"]))
            assert error.value.status == 409
        assert read_run(client, run["id"]) == active
    finally:
        if process.poll() is None:
            process.terminate()
        process.communicate(timeout=10)

    result = run_worker(database, blobs, tmp_path, run["id"], action="recover")
    assert result.returncode == 0, result.stderr
    recovered = read_run(client, run["id"])
    assert recovered["status"] == "interrupted"
    assert len(recovered["attempts"]) == 1
    interrupted = recovered["attempts"][0]
    assert interrupted["id"] == active["attempts"][0]["id"]
    assert interrupted["status"] == "interrupted"
    assert interrupted["error_code"]
    assert interrupted["error_message"]
    assert interrupted["finished_at"]
    assert interrupted["artifacts"] == []
    response = client.post(f"/api/v1/processing-runs/{run['id']}/retry")
    assert response.status_code == 200, response.text
    assert [item["number"] for item in response.json()["attempts"]] == [1, 2]
    result = run_worker(database, blobs, tmp_path, run["id"])
    assert result.returncode == 0, result.stderr
    completed = read_run(client, run["id"])
    assert completed["status"] == "succeeded"
    assert completed["attempts"][0] == interrupted
    assert completed["attempts"][1]["status"] == "succeeded"
    assert len(completed["attempts"][1]["artifacts"]) == 2
    assert publication_count(database) == 0


def test_processing_rejects_missing_objects_and_invalid_requests(
    client: TestClient,
) -> None:
    missing = str(uuid4())
    assert client.get(f"/api/v1/processing-runs/{missing}").status_code == 404
    assert client.post(f"/api/v1/processing-runs/{missing}/retry").status_code == 404
    assert client.get(f"/api/v1/versions/{missing}/processing-runs").status_code == 404
    assert (
        client.post(
            f"/api/v1/versions/{missing}/processing-runs",
            headers={"Idempotency-Key": "unknown-version"},
            json={},
        ).status_code
        == 404
    )
    _, asset = prepare(client)
    version = upload(client, asset, b"request validation").json()
    endpoint = f"/api/v1/versions/{version['id']}/processing-runs"
    assert client.post(endpoint, json={}).status_code == 422
    for body in (
        {"processor_name": "not-installed"},
        {"processor_version": "not-installed"},
        {"config": {"unsupported_option": True}},
        {"config": {"include_filename": "false"}},
        {"model_name": "unavailable-model"},
    ):
        response = client.post(
            endpoint, headers={"Idempotency-Key": "invalid-request"}, json=body
        )
        assert response.status_code == 422, response.text
    for query in ({"limit": 0}, {"limit": 101}, {"offset": -1}):
        assert client.get(endpoint, params=query).status_code == 422
    assert client.get(endpoint).json() == []
