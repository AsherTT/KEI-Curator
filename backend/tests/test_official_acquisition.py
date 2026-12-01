"""官方固定快照的真实 HTTP、PostgreSQL、获取事务和进程恢复集成测试。"""

import hashlib
import subprocess
import sys
import time
from collections.abc import Callable, Iterator
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, field
from datetime import UTC, datetime, timedelta
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Event, Thread
from urllib.error import HTTPError
from urllib.parse import urlsplit
from urllib.request import HTTPRedirectHandler, ProxyHandler, Request, build_opener
from uuid import UUID, uuid4

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import Engine, func, select
from sqlalchemy.orm import Session
from test_catalog import upload
from test_processing import worker_environment
from test_subscriptions import (
    create_check,
    create_subscription,
    read_check,
    read_subscription,
    read_tasks,
    revoke,
)

from kei.acquisition import official
from kei.adapters.database import Asset, AssetVersion, PublicationEvent, Source
from kei.modules.acquisition import OfficialAcquisitions
from kei.modules.catalog import CatalogError
from kei.modules.subscriptions import SubscriptionError

CONTENT = (
    b'{"document_type":"html_publication",'
    b'"details":{"body":"<p>Original official fixture</p>"}}'
)
XLSX_MIME = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"


@dataclass
class Origin:
    content: bytes = CONTENT
    status: int = 200
    headers: dict[str, str] = field(
        default_factory=lambda: {
            "Content-Type": "application/json; charset=utf-8",
            "ETag": '"same"',
        }
    )
    declared_length: int | None = None
    requests: list[dict[str, str]] = field(default_factory=list)
    on_request: Callable[[], None] | None = None


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, request, fp, code, msg, headers, newurl):
        return None


@pytest.fixture
def origin(monkeypatch: pytest.MonkeyPatch) -> Iterator[Origin]:
    """只替换底层连接目的地；生产 URL 校验、fetch 和快照契约均实际运行。"""
    state = Origin()

    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            state.requests.append({"path": self.path, **dict(self.headers.items())})
            if state.on_request is not None:
                state.on_request()
            self.send_response(state.status)
            for name, value in state.headers.items():
                self.send_header(name, value)
            self.send_header(
                "Content-Length",
                str(
                    len(state.content)
                    if state.declared_length is None
                    else state.declared_length
                ),
            )
            self.send_header("Connection", "close")
            self.end_headers()
            try:
                self.wfile.write(state.content)
            except (BrokenPipeError, ConnectionResetError, ConnectionAbortedError):
                pass

        def log_message(self, format, *args):
            pass

    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    thread = Thread(target=server.serve_forever, daemon=True)
    thread.start()
    opener = build_opener(ProxyHandler({}), NoRedirect())

    def open_local(request: Request, *, timeout: float, deadline: float):
        assert deadline > time.monotonic()
        parsed = urlsplit(request.full_url)
        local = Request(
            f"http://127.0.0.1:{server.server_port}{parsed.path}",
            headers=dict(request.header_items()),
            method=request.get_method(),
        )
        try:
            return opener.open(local, timeout=timeout)
        except HTTPError as error:
            return error

    monkeypatch.setattr(official, "_open", open_local)
    try:
        yield state
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=5)


def prepare_official(
    client: TestClient, key: str = "bpe-2025-summary"
) -> tuple[str, str, dict]:
    resource = official.RESOURCES[key]
    source = client.post(
        "/api/v1/sources",
        json={
            "name": "受控官方 HTTP fixture",
            "origin_url": resource.origin_url,
            "license_name": "Open Government Licence v3.0",
            "approved_for_use": True,
        },
    )
    assert source.status_code == 201, source.text
    source_id = source.json()["id"]
    asset = client.post(
        "/api/v1/assets",
        json={"name": "官方原件", "source_id": source_id, "kind": resource.asset_kind},
    )
    assert asset.status_code == 201, asset.text
    asset_id = asset.json()["id"]
    subscription = create_subscription(
        client, source_id, asset_id, target={"kind": "official_http", "resource": key}
    )
    return source_id, asset_id, subscription


def service(client: TestClient, database: Engine) -> OfficialAcquisitions:
    return OfficialAcquisitions(database, client.app.state.catalog)


def discover(
    client: TestClient, database: Engine, subscription: dict, key: str = "check"
) -> dict:
    check = create_check(client, subscription["id"], key=key)
    result = service(client, database).check(UUID(check["id"]))
    assert result.status == "succeeded", result.model_dump(mode="json")
    assert len(result.observations) == 1
    return next(
        task
        for task in read_tasks(client, subscription["id"])
        if task["id"] == str(result.observations[0].acquisition_task_id)
    )


def read_acquisition(client: TestClient, task_id: str) -> dict:
    response = client.get(f"/api/v1/acquisition-tasks/{task_id}")
    assert response.status_code == 200, response.text
    return response.json()


def request_acquisition(client: TestClient, task_id: str) -> dict:
    response = client.post(f"/api/v1/acquisition-tasks/{task_id}/acquire")
    assert response.status_code == 200, response.text
    return response.json()


def counts(database: Engine) -> tuple[int, int]:
    with Session(database) as session:
        return tuple(
            session.scalar(select(func.count()).select_from(model)) or 0
            for model in (AssetVersion, PublicationEvent)
        )


def test_real_http_snapshot_is_complete_and_http_acquire_only_queues(
    client: TestClient, database: Engine, origin: Origin
) -> None:
    _, asset_id, subscription = prepare_official(client)
    origin.headers["Last-Modified"] = "Tue, 02 Jan 2024 03:04:00 GMT"
    before = datetime.now(UTC)
    task = discover(client, database, subscription)
    after = datetime.now(UTC)
    snapshot = task["snapshot"]
    resource = official.RESOURCES["bpe-2025-summary"]
    digest = hashlib.sha256(CONTENT).hexdigest()
    assert task["revision"] == "sha256-" + digest
    assert task["status"] == "discovered"
    assert snapshot["requested_url"] == snapshot["final_url"] == resource.url
    assert snapshot["filename"] == resource.filename
    assert snapshot["content_sha256"] == digest
    assert snapshot["byte_size"] == len(CONTENT)
    assert snapshot["media_type"] == origin.headers["Content-Type"]
    assert snapshot["etag"] == '"same"'
    assert snapshot["last_modified"] == origin.headers["Last-Modified"]
    assert snapshot["status"] == 200
    assert before <= datetime.fromisoformat(snapshot["fetched_at"]) <= after
    assert datetime.fromisoformat(task["upstream_updated_at"]) == datetime(
        2024, 1, 2, 3, 4, tzinfo=UTC
    )
    blobs = client.app.state.catalog.blobs
    assert blobs.verify(digest, len(CONTENT)).read_bytes() == CONTENT
    assert len(origin.requests) == 1
    assert origin.requests[0]["Accept-Encoding"] == "identity"
    assert not any(name.lower().startswith("if-") for name in origin.requests[0])
    assert read_acquisition(client, task["id"])["status"] == "not_requested"
    queued = request_acquisition(client, task["id"])
    assert queued["status"] == "queued"
    assert queued["attempts"][0]["asset_version_id"] is None
    assert counts(database) == (0, 0)
    assert len(origin.requests) == 1
    completed = service(client, database).execute(UUID(task["id"]))
    assert completed.status == "succeeded"
    version_id = completed.attempts[0].asset_version_id
    version = client.get(f"/api/v1/versions/{version_id}").json()
    assert version["asset_id"] == asset_id
    assert version["content_sha256"] == digest
    assert version["byte_size"] == len(CONTENT)
    assert version["original_filename"] == resource.filename
    assert version["upstream_version"] == task["revision"]
    # HTTP Last-Modified/API updated_at是修改时间，不能补造成原件发布日期。
    assert version["source_published_at"] is None
    assert task["upstream_updated_at"] == "2024-01-02T03:04:00Z"
    assert version["status"] == "ready"
    assert counts(database) == (1, 0)
    assert client.get(f"/api/v1/assets/{asset_id}/published").status_code == 404
    assert len(origin.requests) == 1
    assert (
        request_acquisition(client, task["id"])["attempts"]
        == completed.model_dump(mode="json")["attempts"]
    )


def test_same_url_and_etag_use_content_revision_and_preserve_first_snapshot(
    client: TestClient, database: Engine, origin: Origin
) -> None:
    _, _, subscription = prepare_official(client)
    first = discover(client, database, subscription, "first")
    repeated_check = create_check(client, subscription["id"], key="unchanged")
    repeated = service(client, database).check(UUID(repeated_check["id"]))
    assert repeated.status == "succeeded"
    assert repeated.outcome == "unchanged"
    assert str(repeated.observations[0].acquisition_task_id) == first["id"]
    assert (
        repeated.observations[0].snapshot.content_sha256
        == first["snapshot"]["content_sha256"]
    )
    assert repeated.observations[0].snapshot.fetched_at != datetime.fromisoformat(
        first["snapshot"]["fetched_at"]
    )
    assert read_tasks(client, subscription["id"]) == [first]
    assert first["upstream_updated_at"] is None
    unchanged = client.get(f"/api/v1/subscriptions/{subscription['id']}/checks").json()[
        0
    ]
    assert unchanged["status"] == "succeeded"
    origin.content = CONTENT.replace(b"Original", b"Revised")
    second = discover(client, database, subscription, "changed")
    assert second["id"] != first["id"]
    assert second["revision"] != first["revision"]
    assert second["snapshot"]["requested_url"] == first["snapshot"]["requested_url"]
    assert second["snapshot"]["etag"] == first["snapshot"]["etag"]
    assert len(read_tasks(client, subscription["id"])) == 2
    assert read_acquisition(client, first["id"])["task"] == first
    for task in (first, second):
        request_acquisition(client, task["id"])
        assert service(client, database).execute(UUID(task["id"])).status == "succeeded"
    assert len(origin.requests) == 3
    assert counts(database) == (2, 0)
    assert discover(client, database, subscription, "second-unchanged") == second
    assert counts(database) == (2, 0)


def test_failed_old_snapshot_retry_imports_old_bytes_without_another_request(
    client: TestClient,
    database: Engine,
    origin: Origin,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    _, _, subscription = prepare_official(client)
    task = discover(client, database, subscription)
    request_acquisition(client, task["id"])
    catalog = client.app.state.catalog
    original_import = catalog.import_version

    def fail_import(*args, **kwargs):
        raise CatalogError(503, "受控瞬时失败")

    monkeypatch.setattr(catalog, "import_version", fail_import)
    first = service(client, database).execute(UUID(task["id"]))
    assert first.status == "failed"
    assert first.attempts[0].error_code == "import_failed"
    recovery = "/api/v1/acquisition-tasks?needs_recovery=true&limit=1"
    assert [row["id"] for row in client.get(recovery).json()] == [task["id"]]
    origin.content = b"changed upstream must not be used"
    monkeypatch.setattr(catalog, "import_version", original_import)
    request_acquisition(client, task["id"])
    completed = service(client, database).execute(UUID(task["id"]))
    assert completed.status == "succeeded"
    assert client.get(recovery).json() == []
    assert completed.attempts[0] == first.attempts[0]
    assert [attempt.number for attempt in completed.attempts] == [1, 2]
    version = catalog.get_version(completed.attempts[-1].asset_version_id)
    assert version.content_sha256 == hashlib.sha256(CONTENT).hexdigest()
    assert (
        catalog.blobs.verify(version.content_sha256, version.byte_size).read_bytes()
        == CONTENT
    )
    assert len(origin.requests) == 1
    assert counts(database) == (1, 0)


def test_bad_xlsx_is_quarantined_and_previous_published_version_is_preserved(
    client: TestClient, database: Engine, origin: Origin
) -> None:
    _, asset_id, subscription = prepare_official(client, "bpe-2025-table")
    published = upload(client, asset_id, b"name,value\nold,1\n").json()
    response = client.post(f"/api/v1/versions/{published['id']}/publish")
    assert response.status_code == 200, response.text
    before = client.get(f"/api/v1/assets/{asset_id}/published").json()
    origin.content = b"PK\x03\x04invalid and incomplete XLSX archive"
    origin.headers["Content-Type"] = XLSX_MIME
    task = discover(client, database, subscription)
    request_acquisition(client, task["id"])
    result = service(client, database).execute(UUID(task["id"]))
    assert result.status == "succeeded"
    version = client.get(
        f"/api/v1/versions/{result.attempts[-1].asset_version_id}"
    ).json()
    assert version["status"] == "quarantined"
    assert version["content_sha256"] == hashlib.sha256(origin.content).hexdigest()
    assert client.get(f"/api/v1/assets/{asset_id}/published").json() == before
    assert (
        client.get(f"/api/v1/versions/{published['id']}/download").content
        == b"name,value\nold,1\n"
    )
    assert counts(database) == (2, 1)


@pytest.mark.parametrize(
    "status,headers,length,body",
    [
        (200, {}, 100, b"short"),
        (200, {}, 10 * 1024 * 1024 + 1, b"oversized declaration"),
        (200, {"Content-Encoding": "gzip"}, None, b"compressed is forbidden"),
        (206, {}, None, b"partial content"),
        (
            302,
            {"Location": "https://outside.example/credential-secret"},
            None,
            b"redirect",
        ),
        (403, {}, None, b"private body must not leak"),
        (500, {}, None, b"private body must not leak"),
        (200, {}, None, b"<!doctype html><html>unexpected HTML</html>"),
        (200, {}, None, b'{"document_type":"html_publication","details":{}}'),
        (200, {}, None, b'{"document_type":"html_publication","details":{"body":""}}'),
        (
            200,
            {},
            None,
            b'{"document_type":"html_publication","details":{"body":"x"},"updated_at":"2024-01-02T03:04:00"}',
        ),
    ],
    ids=[
        "truncated",
        "oversized",
        "compressed",
        "partial",
        "cross-host",
        "denied",
        "server-error",
        "invalid-json",
        "missing-body",
        "empty-body",
        "naive-updated-at",
    ],
)
def test_real_http_failures_never_create_tasks_or_advance_checkpoint(
    client: TestClient,
    database: Engine,
    origin: Origin,
    status: int,
    headers: dict,
    length: int | None,
    body: bytes,
) -> None:
    _, _, subscription = prepare_official(client)
    origin.status, origin.content, origin.declared_length = status, body, length
    origin.headers.update(headers)
    check = create_check(client, subscription["id"])
    result = service(client, database).check(UUID(check["id"]))
    assert result.status == "failed"
    assert result.attempts[0].error_code
    assert result.attempts[0].error_message
    assert result.observations == []
    assert read_tasks(client, subscription["id"]) == []
    current = read_subscription(client, subscription["id"])
    assert current["checkpoint_revision"] == 0
    assert current["last_checked_at"] is None
    serialized = str(read_check(client, check["id"]))
    assert "credential-secret" not in serialized
    assert "private body" not in serialized
    assert len(origin.requests) == 1
    assert counts(database) == (0, 0)


@pytest.mark.parametrize("retry_after", ["3600", "invalid", None])
def test_429_records_cooldown_and_prevents_early_retry(
    client: TestClient, database: Engine, origin: Origin, retry_after: str | None
) -> None:
    _, _, subscription = prepare_official(client)
    origin.status = 429
    if retry_after is not None:
        origin.headers["Retry-After"] = retry_after
    check = create_check(client, subscription["id"])
    before = datetime.now(UTC)
    result = service(client, database).check(UUID(check["id"]))
    after = datetime.now(UTC)
    assert result.status == "failed"
    attempt = result.attempts[0]
    assert attempt.error_code == "rate_limited"
    seconds = 3600 if retry_after == "3600" else 60
    assert (
        before + timedelta(seconds=seconds)
        <= attempt.retry_not_before
        <= after + timedelta(seconds=seconds)
    )
    failed = read_check(client, check["id"])
    response = client.post(f"/api/v1/subscription-checks/{check['id']}/retry")
    assert response.status_code == 409, response.text
    assert read_check(client, check["id"]) == failed
    assert read_subscription(client, subscription["id"])["checkpoint_revision"] == 0
    assert len(origin.requests) == 1


def test_license_revoked_during_real_http_callback_does_not_commit_snapshot_facts(
    client: TestClient, database: Engine, origin: Origin
) -> None:
    source_id, _, subscription = prepare_official(client)
    origin.on_request = lambda: revoke(client, source_id)
    check = create_check(client, subscription["id"])
    result = service(client, database).check(UUID(check["id"]))
    assert result.status == "failed"
    assert result.observations == []
    assert read_tasks(client, subscription["id"]) == []
    assert read_subscription(client, subscription["id"])["checkpoint_revision"] == 0
    assert counts(database) == (0, 0)


@pytest.mark.parametrize("mismatch", ["origin", "asset-kind", "unknown-resource"])
def test_uncontrolled_or_mismatched_profiles_never_make_network_requests(
    client: TestClient, database: Engine, origin: Origin, mismatch: str
) -> None:
    source_id, asset_id, subscription = prepare_official(client)
    with Session(database) as session, session.begin():
        if mismatch == "origin":
            session.get(
                Source, UUID(source_id)
            ).origin_url = "https://other.example/dataset"
        elif mismatch == "asset-kind":
            session.get(Asset, UUID(asset_id)).kind = "table"
    if mismatch == "unknown-resource":
        subscription = create_subscription(
            client,
            source_id,
            asset_id,
            key="unknown-profile",
            target={"kind": "official_http", "resource": "uncontrolled-profile"},
        )
    check = create_check(client, subscription["id"])
    result = service(client, database).check(UUID(check["id"]))
    assert result.status == "failed"
    assert result.attempts[0].error_code == "connector_unavailable"
    assert result.observations == []
    assert read_tasks(client, subscription["id"]) == []
    assert read_subscription(client, subscription["id"])["checkpoint_revision"] == 0
    assert origin.requests == []
    assert counts(database) == (0, 0)


@pytest.mark.parametrize("when", ["before-request", "before-execute"])
def test_acquisition_rechecks_revoked_license_at_request_and_execution(
    client: TestClient, database: Engine, origin: Origin, when: str
) -> None:
    source_id, _, subscription = prepare_official(client)
    task = discover(client, database, subscription)
    if when == "before-execute":
        request_acquisition(client, task["id"])
    revoke(client, source_id)
    if when == "before-request":
        response = client.post(f"/api/v1/acquisition-tasks/{task['id']}/acquire")
        assert response.status_code == 403, response.text
        assert read_acquisition(client, task["id"])["attempts"] == []
    else:
        result = service(client, database).execute(UUID(task["id"]))
        assert result.status == "failed"
        assert result.attempts[0].error_code == "source_not_allowed"
        assert result.attempts[0].asset_version_id is None
    assert counts(database) == (0, 0)
    assert len(origin.requests) == 1


def test_catalog_transaction_rechecks_license_after_acquisition_prevalidation(
    client: TestClient,
    database: Engine,
    origin: Origin,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    source_id, _, subscription = prepare_official(client)
    task = discover(client, database, subscription)
    request_acquisition(client, task["id"])
    catalog = client.app.state.catalog
    original_import = catalog.import_version

    def revoke_before_import(*args, **kwargs):
        assert kwargs.get("require_source_allowed") is True
        revoke(client, source_id)
        return original_import(*args, **kwargs)

    monkeypatch.setattr(catalog, "import_version", revoke_before_import)
    result = service(client, database).execute(UUID(task["id"]))
    assert result.status == "failed"
    assert result.attempts[0].error_code == "source_not_allowed"
    assert result.attempts[0].asset_version_id is None
    assert counts(database) == (0, 0)
    assert len(origin.requests) == 1


@pytest.mark.parametrize("damage", ["missing", "changed"])
def test_missing_or_corrupt_cas_snapshot_is_never_imported(
    client: TestClient, database: Engine, origin: Origin, damage: str
) -> None:
    _, _, subscription = prepare_official(client)
    task = discover(client, database, subscription)
    path = client.app.state.catalog.blobs.path_for(task["snapshot"]["content_sha256"])
    if damage == "missing":
        path.unlink()
    else:
        path.write_bytes(b"X" * task["snapshot"]["byte_size"])
    request_acquisition(client, task["id"])
    result = service(client, database).execute(UUID(task["id"]))
    assert result.status == "failed"
    assert result.attempts[0].error_code == "snapshot_unavailable"
    assert counts(database) == (0, 0)
    assert len(origin.requests) == 1


def test_concurrent_requests_share_attempt_and_live_worker_cannot_be_recovered(
    client: TestClient,
    database: Engine,
    origin: Origin,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    _, _, subscription = prepare_official(client)
    task = discover(client, database, subscription)
    task_id = UUID(task["id"])
    acquisitions = service(client, database)
    with ThreadPoolExecutor(max_workers=4) as pool:
        attempts = list(
            pool.map(lambda _: acquisitions.request(task_id).attempts[-1].id, range(8))
        )
    assert len(set(attempts)) == 1
    entered, release = Event(), Event()
    original_import = client.app.state.catalog.import_version

    def blocked_import(*args, **kwargs):
        entered.set()
        assert release.wait(15), "测试未释放实际获取执行者。"
        return original_import(*args, **kwargs)

    monkeypatch.setattr(client.app.state.catalog, "import_version", blocked_import)
    with ThreadPoolExecutor(max_workers=1) as pool:
        future = pool.submit(acquisitions.execute, task_id)
        try:
            assert entered.wait(10)
            running = read_acquisition(client, task["id"])
            assert running["status"] == "running"
            assert request_acquisition(client, task["id"]) == running
            for action in ("execute", "recover"):
                with pytest.raises(SubscriptionError) as error:
                    getattr(acquisitions, action)(task_id)
                assert error.value.status == 409
            assert read_acquisition(client, task["id"]) == running
            assert counts(database) == (0, 0)
        finally:
            release.set()
        assert future.result(timeout=10).status == "succeeded"
    assert counts(database) == (1, 0)
    assert len(origin.requests) == 1


@pytest.mark.parametrize(
    "crash_after_commit", [False, True], ids=["during-import", "after-catalog-commit"]
)
def test_real_process_interruption_recovers_and_committed_import_is_idempotent(
    client: TestClient,
    database: Engine,
    origin: Origin,
    tmp_path: Path,
    crash_after_commit: bool,
) -> None:
    _, _, subscription = prepare_official(client)
    task = discover(client, database, subscription)
    request_acquisition(client, task["id"])
    environment = worker_environment(database, client.app.state.catalog.blobs, tmp_path)
    marker = tmp_path / "acquisition-worker-entered"
    wrapper = """
import os
import sys
import time
from pathlib import Path
from uuid import UUID
from kei.bootstrap import create_app
from kei.settings import Settings

app = create_app(Settings.from_env())
service = app.state.acquisitions
original_import = service.catalog.import_version

def interrupted_import(*args, **kwargs):
    if sys.argv[3] == 'after-commit':
        version = original_import(*args, **kwargs)
        Path(sys.argv[2]).write_text(str(version.id), encoding='utf-8')
        os._exit(23)
    Path(sys.argv[2]).touch()
    while True:
        time.sleep(0.02)

service.catalog.import_version = interrupted_import
service.execute(UUID(sys.argv[1]))
"""
    backend_root = Path(__file__).resolve().parents[1]
    process = subprocess.Popen(
        [
            sys.executable,
            "-c",
            wrapper,
            task["id"],
            str(marker),
            "after-commit" if crash_after_commit else "during-import",
        ],
        cwd=backend_root,
        env=environment,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        encoding="utf-8",
    )
    try:
        deadline = time.monotonic() + 15
        while not marker.exists():
            if process.poll() is not None:
                pytest.fail("实际获取子进程在到达预定中断点之前退出。")
            assert time.monotonic() < deadline, "实际子进程未进入预定中断点。"
            time.sleep(0.02)
        if crash_after_commit:
            process.communicate(timeout=10)
            assert process.returncode == 23
            assert counts(database) == (1, 0)
        else:
            with pytest.raises(SubscriptionError) as error:
                service(client, database).recover(UUID(task["id"]))
            assert error.value.status == 409
            assert counts(database) == (0, 0)
    finally:
        if process.poll() is None:
            process.terminate()
        process.communicate(timeout=10)
    running = read_acquisition(client, task["id"])
    assert running["status"] == "running"
    assert running["attempts"][0]["asset_version_id"] is None
    command = [sys.executable, "-m", "kei.acquisition.worker"]
    recovered = subprocess.run(
        [*command, "recover-fetch", task["id"]],
        cwd=backend_root,
        env=environment,
        capture_output=True,
        text=True,
        encoding="utf-8",
        timeout=30,
        check=False,
    )
    assert recovered.returncode == 0, recovered.stdout + recovered.stderr
    interrupted = read_acquisition(client, task["id"])
    assert interrupted["status"] == "interrupted"
    assert interrupted["attempts"][0]["id"] == running["attempts"][0]["id"]
    assert interrupted["attempts"][0]["error_code"] == "worker_interrupted"
    request_acquisition(client, task["id"])
    completed = subprocess.run(
        [*command, "fetch", task["id"]],
        cwd=backend_root,
        env=environment,
        capture_output=True,
        text=True,
        encoding="utf-8",
        timeout=30,
        check=False,
    )
    assert completed.returncode == 0, completed.stdout + completed.stderr
    final = read_acquisition(client, task["id"])
    assert final["status"] == "succeeded"
    assert final["attempts"][:1] == interrupted["attempts"]
    assert [attempt["number"] for attempt in final["attempts"]] == [1, 2]
    if crash_after_commit:
        assert final["attempts"][-1]["asset_version_id"] == marker.read_text(
            encoding="utf-8"
        )
    assert counts(database) == (1, 0)
    assert len(origin.requests) == 1


def test_http_cannot_inject_snapshots_or_run_workers(
    client: TestClient, database: Engine, origin: Origin
) -> None:
    _, _, subscription = prepare_official(client)
    task = discover(client, database, subscription)
    response = client.post(
        f"/api/v1/acquisition-tasks/{task['id']}/acquire",
        json={"snapshot": task["snapshot"]},
    )
    assert response.status_code == 422, response.text
    assert read_acquisition(client, task["id"])["status"] == "not_requested"
    for action in ("execute", "recover", "fetch"):
        assert (
            client.post(f"/api/v1/acquisition-tasks/{task['id']}/{action}").status_code
            == 404
        )
    missing = uuid4()
    assert client.get(f"/api/v1/acquisition-tasks/{missing}").status_code == 404
    assert (
        client.post(f"/api/v1/acquisition-tasks/{missing}/acquire").status_code == 404
    )
    assert counts(database) == (0, 0)
    assert len(origin.requests) == 1
