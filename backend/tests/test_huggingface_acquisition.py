"""合成 HF 上游下的真实 HTTP、PostgreSQL 与 CLI 固定快照回归；不访问 HF 网络。"""

import hashlib
import json
import subprocess
import sys
import time
from collections.abc import Iterator
from dataclasses import dataclass, field
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread
from urllib.parse import parse_qs, unquote, urlsplit
from urllib.request import ProxyHandler, Request, build_opener
from uuid import UUID

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import Engine
from sqlalchemy.orm import Session
from test_hf_connector_status import _hf_source_asset
from test_official_acquisition import (
    counts,
    read_acquisition,
    request_acquisition,
    service,
)
from test_processing import worker_environment
from test_subscriptions import (
    create_check,
    create_subscription,
    read_check,
    read_subscription,
    read_tasks,
)

from kei.acquisition import huggingface as hf
from kei.adapters.database import AcquisitionTask
from kei.modules.catalog import CatalogError

REPO = "fixture/dataset"
FILE = "data/train.csv"
SHA_ONE = "a" * 40
SHA_TWO = "b" * 40
OLD_CONTENT = b"name,value\noriginal,1\n"
NEW_CONTENT = b"name,value\nchanged,2\n"
BACKEND_ROOT = Path(__file__).resolve().parents[1]


@dataclass
class HFOrigin:
    branch: str = SHA_ONE
    license: str | None = "cc0-1.0"
    contents: dict[str, bytes] = field(
        default_factory=lambda: {SHA_ONE: OLD_CONTENT, SHA_TWO: NEW_CONTENT}
    )
    declared_size: int | None = None
    response_delay: float = 0
    requests: list[str] = field(default_factory=list)
    proxy_url: str = ""


@pytest.fixture
def hf_origin(monkeypatch: pytest.MonkeyPatch) -> Iterator[HFOrigin]:
    """仅替换网络连接边界；真实 HF 解析、预算、快照校验和 CAS 写入照常执行。"""
    state = HFOrigin()

    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            state.requests.append(self.path)
            time.sleep(state.response_delay)
            headers = {"Content-Type": "application/json"}
            if self.path.startswith(f"/api/datasets/{REPO}/revision/"):
                revision = unquote(self.path.rsplit("/", 1)[-1])
                sha = state.branch if revision in ("main", "feature/data") else revision
                body = json.dumps(
                    {
                        "id": REPO,
                        "sha": sha,
                        "private": False,
                        "gated": False,
                        "tags": [f"license:{state.license}"] if state.license else [],
                        "lastModified": "2024-01-02T03:04:00Z",
                    }
                ).encode()
            elif self.path.startswith(f"/api/datasets/{REPO}/tree/"):
                # 真实tree根目录只列folder，不能伪造成递归文件清单。
                body = json.dumps([{"type": "directory", "path": "data"}]).encode()
            elif self.path.startswith(f"/datasets/{REPO}/resolve/"):
                sha = self.path.split("/resolve/", 1)[1].split("/", 1)[0]
                body = state.contents[sha]
                headers.update({"Content-Type": "text/csv", "X-Repo-Commit": sha})
            else:
                self.send_error(404)
                return
            self.send_response(200)
            for name, value in headers.items():
                self.send_header(name, value)
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Connection", "close")
            self.end_headers()
            try:
                self.wfile.write(body)
            except OSError:
                pass  # 截止中断了本机合成响应。

        def do_POST(self):
            state.requests.append("POST " + self.path)
            time.sleep(state.response_delay)
            form = parse_qs(
                self.rfile.read(int(self.headers["Content-Length"])).decode()
            )
            if not self.path.startswith(f"/api/datasets/{REPO}/paths-info/"):
                self.send_error(404)
                return
            assert form["paths"] == [FILE]
            sha = self.path.rsplit("/", 1)[-1]
            size = state.declared_size
            body = json.dumps(
                [
                    {
                        "type": "file",
                        "path": FILE,
                        "size": len(state.contents[sha]) if size is None else size,
                    }
                ]
            ).encode()
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Connection", "close")
            self.end_headers()
            try:
                self.wfile.write(body)
            except OSError:
                pass

        def do_CONNECT(self):
            # CLI 获取若尝试重新解析或下载，将在此失败且留下可断言的请求。
            state.requests.append("CONNECT " + self.path)
            self.send_error(502, "Frozen acquisition must not use the network")

        def log_message(self, format, *args):
            pass

    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    state.proxy_url = f"http://127.0.0.1:{server.server_port}"
    thread = Thread(target=server.serve_forever, daemon=True)
    thread.start()
    opener = build_opener(ProxyHandler({}))

    def open_local(request: Request, *, timeout: float, **kwargs):
        local = Request(
            state.proxy_url + urlsplit(request.full_url).path,
            data=request.data,
            headers=dict(request.header_items()),
            method=request.get_method(),
        )
        return opener.open(local, timeout=timeout)

    monkeypatch.setattr(hf, "_open", open_local)
    try:
        yield state
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=5)


def prepare_hf(client: TestClient, revision: str | None = None) -> dict:
    source_id, asset_id = _hf_source_asset(client)
    target = {"kind": "huggingface", "repo_id": REPO, "path": FILE}
    if revision is not None:
        target["revision"] = revision
    return create_subscription(client, source_id, asset_id, target=target)


def discover_hf(
    client: TestClient, database: Engine, subscription: dict, key: str = "first"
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


def cli_environment(client, database, tmp_path, hf_origin) -> dict:
    environment = worker_environment(database, client.app.state.catalog.blobs, tmp_path)
    environment["KEI_HF_PROXY"] = hf_origin.proxy_url
    return environment


def run_cli(client, database, tmp_path, hf_origin, action: str, task_id: str) -> dict:
    completed = subprocess.run(
        [sys.executable, "-m", "kei.acquisition.worker", action, task_id],
        cwd=BACKEND_ROOT,
        env=cli_environment(client, database, tmp_path, hf_origin),
        capture_output=True,
        text=True,
        encoding="utf-8",
        timeout=30,
        check=False,
    )
    assert completed.returncode == 0, completed.stdout + completed.stderr
    return json.loads(completed.stdout)


def assert_original(client: TestClient, task_id: str, content: bytes) -> None:
    acquired = read_acquisition(client, task_id)
    assert acquired["status"] == "succeeded"
    version_id = acquired["attempts"][-1]["asset_version_id"]
    version = client.get(f"/api/v1/versions/{version_id}").json()
    assert version["content_sha256"] == hashlib.sha256(content).hexdigest()
    assert version["byte_size"] == len(content)
    assert version["download_allowed"] is False
    assert client.get(f"/api/v1/versions/{version_id}/download").status_code == 409
    stored = client.app.state.catalog.blobs.verify(
        version["content_sha256"], version["byte_size"]
    )
    assert stored.read_bytes() == content


def test_default_main_keeps_subscription_identity_and_cli_imports_frozen_bytes(
    client: TestClient, database: Engine, hf_origin: HFOrigin, tmp_path: Path
) -> None:
    subscription = prepare_hf(client)
    assert subscription["target"]["revision"] == "main"
    old = discover_hf(client, database, subscription)
    assert old["target"] == subscription["target"]
    assert old["snapshot_status"] == "available"
    assert old["snapshot"]["requested_url"] == (
        f"https://huggingface.co/datasets/{REPO}/resolve/{SHA_ONE}/{FILE}"
    )
    hf_origin.branch = SHA_TWO
    newer = discover_hf(client, database, subscription, "branch-moved")
    assert newer["id"] != old["id"]
    assert (
        newer["snapshot"]["content_sha256"] == hashlib.sha256(NEW_CONTENT).hexdigest()
    )
    assert (
        next(t for t in read_tasks(client, subscription["id"]) if t["id"] == old["id"])
        == old
    )
    assert (
        read_subscription(client, subscription["id"])["target"]
        == subscription["target"]
    )
    requests = list(hf_origin.requests)
    for task, content in ((old, OLD_CONTENT), (newer, NEW_CONTENT)):
        assert request_acquisition(client, task["id"])["status"] == "queued"
        assert (
            run_cli(client, database, tmp_path, hf_origin, "fetch", task["id"])[
                "status"
            ]
            == "succeeded"
        )
        assert_original(client, task["id"], content)
    assert hf_origin.requests == requests
    assert counts(database) == (2, 0)


def test_nested_file_uses_targeted_metadata_without_listing_root(
    client: TestClient, database: Engine, hf_origin: HFOrigin
) -> None:
    subscription = prepare_hf(client)
    task = discover_hf(client, database, subscription)
    assert task["snapshot"]["filename"] == "train.csv"
    assert any("/paths-info/" in request for request in hf_origin.requests)
    assert not any("/tree/" in request for request in hf_origin.requests)


def test_branch_name_with_slash_is_encoded_as_one_revision(
    client: TestClient, database: Engine, hf_origin: HFOrigin
) -> None:
    subscription = prepare_hf(client, "feature/data")
    task = discover_hf(client, database, subscription)
    assert task["target"]["revision"] == "feature/data"
    assert any("/revision/feature%2Fdata" in request for request in hf_origin.requests)


def test_one_budget_covers_all_hf_check_requests(
    client: TestClient,
    database: Engine,
    hf_origin: HFOrigin,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    subscription = prepare_hf(client)
    hf_origin.response_delay = 0.14
    monkeypatch.setattr(hf, "TOTAL_TIMEOUT", 0.35)
    check = create_check(client, subscription["id"])
    result = service(client, database).check(UUID(check["id"]))
    assert result.status == "failed"
    assert result.attempts[-1].error_code == "request_timeout"
    assert read_tasks(client, subscription["id"]) == []
    assert read_subscription(client, subscription["id"])["checkpoint_revision"] == 0
    assert counts(database) == (0, 0)


def test_failed_main_task_retries_old_bytes_after_branch_moves(
    client: TestClient,
    database: Engine,
    hf_origin: HFOrigin,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    subscription = prepare_hf(client)
    old = discover_hf(client, database, subscription)
    request_acquisition(client, old["id"])

    def fail_import(*args, **kwargs):
        raise CatalogError(503, "受控瞬时失败")

    monkeypatch.setattr(client.app.state.catalog, "import_version", fail_import)
    failed = service(client, database).execute(UUID(old["id"]))
    assert failed.status == "failed"
    assert failed.attempts[0].error_code == "import_failed"
    hf_origin.branch = SHA_TWO
    discover_hf(client, database, subscription, "new-after-failure")
    requests = list(hf_origin.requests)
    request_acquisition(client, old["id"])
    run_cli(client, database, tmp_path, hf_origin, "fetch", old["id"])
    assert_original(client, old["id"], OLD_CONTENT)
    final = read_acquisition(client, old["id"])
    assert final["attempts"][0] == failed.model_dump(mode="json")["attempts"][0]
    assert [attempt["number"] for attempt in final["attempts"]] == [1, 2]
    assert hf_origin.requests == requests
    assert counts(database) == (1, 0)


def test_real_interrupted_main_worker_recovers_old_snapshot_after_branch_moves(
    client: TestClient, database: Engine, hf_origin: HFOrigin, tmp_path: Path
) -> None:
    subscription = prepare_hf(client)
    old = discover_hf(client, database, subscription)
    request_acquisition(client, old["id"])
    marker = tmp_path / "hf-worker-entered"
    wrapper = """
import sys
import time
from pathlib import Path
from uuid import UUID
from kei.bootstrap import create_app
from kei.settings import Settings
app = create_app(Settings.from_env())
def interrupted_import(*args, **kwargs):
    Path(sys.argv[2]).touch()
    while True:
        time.sleep(0.02)
app.state.acquisitions.catalog.import_version = interrupted_import
app.state.acquisitions.execute(UUID(sys.argv[1]))
"""
    process = subprocess.Popen(
        [sys.executable, "-c", wrapper, old["id"], str(marker)],
        cwd=BACKEND_ROOT,
        env=cli_environment(client, database, tmp_path, hf_origin),
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        encoding="utf-8",
    )
    try:
        deadline = time.monotonic() + 15
        while not marker.exists():
            if process.poll() is not None:
                stdout, stderr = process.communicate(timeout=5)
                pytest.fail("获取子进程未进入导入中断点：" + stdout + stderr)
            assert time.monotonic() < deadline, "获取子进程未进入导入中断点。"
            time.sleep(0.02)
        assert read_acquisition(client, old["id"])["status"] == "running"
    finally:
        if process.poll() is None:
            process.terminate()
        process.communicate(timeout=10)
    hf_origin.branch = SHA_TWO
    discover_hf(client, database, subscription, "new-after-interruption")
    requests = list(hf_origin.requests)
    recovered = run_cli(
        client, database, tmp_path, hf_origin, "recover-fetch", old["id"]
    )
    assert recovered["status"] == "interrupted"
    interrupted = read_acquisition(client, old["id"])
    assert interrupted["attempts"][0]["error_code"] == "worker_interrupted"
    request_acquisition(client, old["id"])
    run_cli(client, database, tmp_path, hf_origin, "fetch", old["id"])
    assert_original(client, old["id"], OLD_CONTENT)
    assert (
        read_acquisition(client, old["id"])["attempts"][:1] == interrupted["attempts"]
    )
    assert hf_origin.requests == requests
    assert counts(database) == (1, 0)


def test_explicit_sha_and_existing_snapshot_schema_still_work_with_cli(
    client: TestClient, database: Engine, hf_origin: HFOrigin, tmp_path: Path
) -> None:
    subscription = prepare_hf(client, SHA_ONE)
    task = discover_hf(client, database, subscription)
    # 现有 JSONB 快照只含原 HttpSnapshot 字段；不依赖新字段或数据回填。
    assert set(task["snapshot"]) == {
        "requested_url",
        "final_url",
        "filename",
        "content_sha256",
        "byte_size",
        "media_type",
        "etag",
        "last_modified",
        "fetched_at",
        "status",
    }
    hf_origin.branch = SHA_TWO
    requests = list(hf_origin.requests)
    request_acquisition(client, task["id"])
    run_cli(client, database, tmp_path, hf_origin, "fetch", task["id"])
    assert_original(client, task["id"], OLD_CONTENT)
    assert hf_origin.requests == requests
    assert counts(database) == (1, 0)


@pytest.mark.parametrize(
    "damage",
    [
        "task-repo",
        "task-path",
        "requested-repo",
        "requested-path",
        "mutable-revision",
        "requested-query",
        "foreign-host",
        "final-sha",
        "explicit-sha-mismatch",
        "missing-snapshot",
        "invalid-digest",
    ],
)
def test_invalid_target_or_snapshot_is_rejected_without_network_or_import(
    client: TestClient, database: Engine, hf_origin: HFOrigin, damage: str
) -> None:
    subscription = prepare_hf(
        client, SHA_ONE if damage == "explicit-sha-mismatch" else None
    )
    task = discover_hf(client, database, subscription)
    with Session(database) as session, session.begin():
        row = session.get(AcquisitionTask, UUID(task["id"]))
        assert row is not None
        snapshot = dict(row.snapshot)
        if damage.startswith("task-"):
            row.target = {
                **row.target,
                ("repo_id" if damage == "task-repo" else "path"): "other/dataset.csv",
            }
        elif damage == "missing-snapshot":
            row.snapshot = None
        else:
            if damage == "requested-repo":
                snapshot["requested_url"] = snapshot["requested_url"].replace(
                    REPO, "other/dataset"
                )
            elif damage == "requested-path":
                snapshot["requested_url"] = snapshot["requested_url"].replace(
                    FILE, "other.csv"
                )
            elif damage == "mutable-revision":
                snapshot["requested_url"] = snapshot["requested_url"].replace(
                    SHA_ONE, "main"
                )
            elif damage == "requested-query":
                snapshot["requested_url"] += "?latest=true"
            elif damage == "foreign-host":
                snapshot["final_url"] = snapshot["final_url"].replace(
                    "huggingface.co", "outside.example"
                )
            elif damage == "final-sha":
                snapshot["final_url"] = snapshot["final_url"].replace(SHA_ONE, SHA_TWO)
            elif damage == "explicit-sha-mismatch":
                snapshot = {
                    **snapshot,
                    "requested_url": snapshot["requested_url"].replace(
                        SHA_ONE, SHA_TWO
                    ),
                    "final_url": snapshot["final_url"].replace(SHA_ONE, SHA_TWO),
                }
            else:
                snapshot["content_sha256"] = "invalid"
            row.snapshot = snapshot
    requests = list(hf_origin.requests)
    response = client.post(f"/api/v1/acquisition-tasks/{task['id']}/acquire")
    assert response.status_code == 409, response.text
    assert read_acquisition(client, task["id"])["attempts"] == []
    assert hf_origin.requests == requests
    assert counts(database) == (0, 0)


@pytest.mark.parametrize("damage", ["missing", "changed"])
def test_main_task_never_refetches_missing_or_corrupt_cas(
    client: TestClient, database: Engine, hf_origin: HFOrigin, damage: str
) -> None:
    subscription = prepare_hf(client)
    task = discover_hf(client, database, subscription)
    request_acquisition(client, task["id"])
    path = client.app.state.catalog.blobs.path_for(task["snapshot"]["content_sha256"])
    if damage == "missing":
        path.unlink()
    else:
        path.write_bytes(b"X" * len(OLD_CONTENT))
    hf_origin.branch = SHA_TWO
    requests = list(hf_origin.requests)
    result = service(client, database).execute(UUID(task["id"]))
    assert result.status == "failed"
    assert result.attempts[0].error_code == "snapshot_unavailable"
    assert hf_origin.requests == requests
    assert counts(database) == (0, 0)


def test_oversized_tree_entry_persists_file_too_large_and_preserves_checkpoint(
    client: TestClient, database: Engine, hf_origin: HFOrigin
) -> None:
    subscription = prepare_hf(client)
    old = discover_hf(client, database, subscription)
    before = read_subscription(client, subscription["id"])
    hf_origin.branch = SHA_TWO
    hf_origin.declared_size = hf.MAX_FILE_BYTES + 1
    requests = len(hf_origin.requests)
    check = create_check(client, subscription["id"], "oversized-file")
    result = service(client, database).check(UUID(check["id"]))
    persisted = read_check(client, check["id"])
    assert result.status == persisted["status"] == "failed"
    assert persisted["attempts"][-1]["error_code"] == "file_too_large"
    assert persisted["attempts"][-1]["error_message"]
    assert persisted["observations"] == []
    assert read_tasks(client, subscription["id"]) == [old]
    after = read_subscription(client, subscription["id"])
    assert after["checkpoint_revision"] == before["checkpoint_revision"]
    assert after["last_checked_at"] == before["last_checked_at"]
    assert hf_origin.requests[requests:] == [
        f"/api/datasets/{REPO}/revision/main",
        f"POST /api/datasets/{REPO}/paths-info/{SHA_TWO}",
    ]
    assert counts(database) == (0, 0)
