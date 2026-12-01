"""损坏快照的真实 PostgreSQL / HTTP / CLI 回归；不自动修复证据。"""

import json
import subprocess
import sys
from pathlib import Path
from uuid import UUID

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import Engine, select
from sqlalchemy.orm import Session
from test_official_acquisition import (
    Origin,
    counts,
    discover,
    prepare_official,
    read_acquisition,
    request_acquisition,
    service,
)
from test_official_acquisition import (
    origin as official_origin,
)
from test_processing import worker_environment
from test_subscriptions import read_tasks

from kei.adapters.database import AcquisitionAttempt, AcquisitionTask, utc_now
from kei.contracts.subscriptions import AcquisitionTaskRead

origin = official_origin

SENTINEL = "private-snapshot-value-do-not-expose"
SNAPSHOT_ERROR = "固定响应快照缺失或校验失败，未导入原件。"
DAMAGES = [
    pytest.param("missing", "not_saved", id="missing"),
    pytest.param("empty", "invalid", id="empty-object"),
    pytest.param("sha", "invalid", id="invalid-sha"),
    pytest.param("path", "invalid", id="path-filename"),
    pytest.param("revision", "invalid", id="valid-sha-revision-mismatch"),
    pytest.param("final_url", "available", id="uncontrolled-final-host"),
    pytest.param("requested_url", "available", id="wrong-requested-url"),
    pytest.param("filename", "available", id="wrong-fixed-filename"),
]


def damage_snapshot(database: Engine, task_id: str, damage: str) -> dict | None:
    """只模拟已落库证据损坏，不经过会预先校验输入的正常检查路径。"""
    with Session(database) as session, session.begin():
        task = session.get(AcquisitionTask, UUID(task_id))
        assert task is not None and task.snapshot is not None
        snapshot = dict(task.snapshot)
        if damage == "missing":
            snapshot = None
        elif damage == "empty":
            snapshot = {}
        elif damage == "sha":
            snapshot["content_sha256"] = SENTINEL
        elif damage == "path":
            snapshot["filename"] = f"../{SENTINEL}.json"
        elif damage == "revision":
            snapshot["content_sha256"] = "0" * 64
        elif damage == "final_url":
            snapshot["final_url"] = "https://uncontrolled.example/frozen.json"
        elif damage == "requested_url":
            snapshot["requested_url"] += "-another-resource"
        elif damage == "filename":
            snapshot["filename"] = "another-resource.json"
        else:
            raise AssertionError(f"未声明的损坏场景：{damage}")
        task.snapshot = snapshot
    return snapshot


def assert_readable(
    client: TestClient, task: dict, snapshot_status: str, status: str
) -> dict:
    detail = read_acquisition(client, task["id"])
    listed = next(
        item
        for item in read_tasks(client, task["subscription_id"])
        if item["id"] == task["id"]
    )
    assert detail["task"] == listed
    assert detail["status"] == status
    # 同时经过实际响应及契约校验；available 仅表示形状/固定 revision 可读。
    parsed = AcquisitionTaskRead.model_validate(listed)
    assert parsed.snapshot_status == snapshot_status
    if snapshot_status in ("invalid", "not_saved"):
        assert parsed.snapshot is None
    return detail


def assert_request_rejected(client: TestClient, task_id: str) -> None:
    response = client.post(f"/api/v1/acquisition-tasks/{task_id}/acquire")
    assert response.status_code == 409, response.text
    assert response.json() == {"detail": SNAPSHOT_ERROR}
    assert SENTINEL not in response.text


def assert_evidence_unchanged(
    database: Engine, task: dict, damaged: dict | None
) -> None:
    with Session(database) as session:
        persisted = session.get(AcquisitionTask, UUID(task["id"]))
        assert persisted is not None
        assert persisted.snapshot == damaged
        assert persisted.revision == task["revision"]
        assert persisted.representation == task["representation"]


def run_cli(
    client: TestClient,
    database: Engine,
    tmp_path: Path,
    action: str,
    task_id: str,
    exit_code: int,
) -> dict:
    completed = subprocess.run(
        [sys.executable, "-m", "kei.acquisition.worker", action, task_id],
        cwd=Path(__file__).resolve().parents[1],
        env=worker_environment(database, client.app.state.catalog.blobs, tmp_path),
        capture_output=True,
        text=True,
        encoding="utf-8",
        timeout=30,
        check=False,
    )
    assert completed.returncode == exit_code, completed.stdout + completed.stderr
    assert completed.stderr == ""
    assert SENTINEL not in completed.stdout
    assert "Traceback" not in completed.stdout
    return json.loads(completed.stdout)


@pytest.mark.parametrize(("damage", "snapshot_status"), DAMAGES)
def test_damage_before_request_is_readable_but_cannot_queue(
    client: TestClient,
    database: Engine,
    origin: Origin,
    damage: str,
    snapshot_status: str,
) -> None:
    _, _, subscription = prepare_official(client)
    task = discover(client, database, subscription)
    assert task["snapshot_status"] == "available"
    damaged = damage_snapshot(database, task["id"], damage)
    before = assert_readable(client, task, snapshot_status, "not_requested")
    assert before["attempts"] == []
    assert_request_rejected(client, task["id"])
    assert assert_readable(client, task, snapshot_status, "not_requested") == before
    assert_evidence_unchanged(database, task, damaged)
    assert counts(database) == (0, 0)
    assert len(origin.requests) == 1


@pytest.mark.parametrize(("damage", "snapshot_status"), DAMAGES)
def test_damage_after_queue_cli_fetch_persists_safe_failure(
    client: TestClient,
    database: Engine,
    origin: Origin,
    tmp_path: Path,
    damage: str,
    snapshot_status: str,
) -> None:
    _, _, subscription = prepare_official(client)
    task = discover(client, database, subscription)
    queued = request_acquisition(client, task["id"])
    damaged = damage_snapshot(database, task["id"], damage)
    assert_readable(client, task, snapshot_status, "queued")
    assert run_cli(client, database, tmp_path, "fetch", task["id"], 1) == {
        "task_id": task["id"],
        "status": "failed",
        "error_code": "snapshot_unavailable",
        "asset_version_id": None,
    }
    failed = assert_readable(client, task, snapshot_status, "failed")
    assert len(failed["attempts"]) == 1
    attempt = failed["attempts"][0]
    assert attempt["id"] == queued["attempts"][0]["id"]
    assert attempt["status"] == "failed"
    assert attempt["started_at"] is not None and attempt["finished_at"] is not None
    assert attempt["error_code"] == "snapshot_unavailable"
    assert attempt["error_message"] == SNAPSHOT_ERROR
    assert attempt["asset_version_id"] is None
    assert_request_rejected(client, task["id"])
    assert assert_readable(client, task, snapshot_status, "failed") == failed
    assert_evidence_unchanged(database, task, damaged)
    assert counts(database) == (0, 0)
    assert len(origin.requests) == 1


@pytest.mark.parametrize(("damage", "snapshot_status"), DAMAGES)
def test_cli_recover_closes_legacy_running_with_invalid_snapshot(
    client: TestClient,
    database: Engine,
    origin: Origin,
    tmp_path: Path,
    damage: str,
    snapshot_status: str,
) -> None:
    _, _, subscription = prepare_official(client)
    task = discover(client, database, subscription)
    queued = request_acquisition(client, task["id"])
    damaged = damage_snapshot(database, task["id"], damage)
    # 模拟旧版本遗留的 running 行；这不是杀进程试验。真实进程中断另有既有用例。
    with Session(database) as session, session.begin():
        attempt = session.scalar(
            select(AcquisitionAttempt).where(
                AcquisitionAttempt.id == UUID(queued["attempts"][0]["id"])
            )
        )
        assert attempt is not None
        attempt.status, attempt.started_at = "running", utc_now()
    assert_readable(client, task, snapshot_status, "running")
    assert run_cli(client, database, tmp_path, "recover-fetch", task["id"], 0) == {
        "task_id": task["id"],
        "status": "interrupted",
        "error_code": "worker_interrupted",
        "asset_version_id": None,
    }
    interrupted = assert_readable(client, task, snapshot_status, "interrupted")
    assert len(interrupted["attempts"]) == 1
    attempt = interrupted["attempts"][0]
    assert attempt["id"] == queued["attempts"][0]["id"]
    assert attempt["status"] == "interrupted"
    assert attempt["error_code"] == "worker_interrupted"
    assert attempt["finished_at"] is not None
    assert attempt["asset_version_id"] is None
    assert_request_rejected(client, task["id"])
    assert run_cli(client, database, tmp_path, "recover-fetch", task["id"], 1) == {
        "status": 409,
        "detail": "没有需要恢复的执行中获取。",
    }
    assert assert_readable(client, task, snapshot_status, "interrupted") == interrupted
    assert_evidence_unchanged(database, task, damaged)
    assert counts(database) == (0, 0)
    assert len(origin.requests) == 1


def test_success_history_remains_readable_after_snapshot_damage(
    client: TestClient, database: Engine, origin: Origin
) -> None:
    _, _, subscription = prepare_official(client)
    task = discover(client, database, subscription)
    request_acquisition(client, task["id"])
    completed = service(client, database).execute(UUID(task["id"]))
    assert completed.status == "succeeded"
    damaged = damage_snapshot(database, task["id"], "sha")
    history = assert_readable(client, task, "invalid", "succeeded")
    assert history["attempts"] == completed.model_dump(mode="json")["attempts"]
    version_id = history["attempts"][0]["asset_version_id"]
    version = client.get(f"/api/v1/versions/{version_id}")
    assert version.status_code == 200, version.text
    assert version.json()["content_sha256"] == task["snapshot"]["content_sha256"]
    assert_request_rejected(client, task["id"])
    assert_evidence_unchanged(database, task, damaged)
    assert counts(database) == (1, 0)
    assert len(origin.requests) == 1
