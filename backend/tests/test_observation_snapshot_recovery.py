"""观测快照损坏时读取与恢复不得抛出异常；原损坏行保留。"""

import json
import subprocess
import sys
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import Engine, select
from sqlalchemy.orm import Session
from test_official_acquisition import Origin, discover, prepare_official
from test_official_acquisition import origin as official_origin
from test_processing import worker_environment

from kei.adapters.database import SubscriptionCheckAttempt, UpstreamObservation, utc_now
from kei.contracts.subscriptions import SubscriptionCheckRead

origin = official_origin

SENTINEL = "private-observation-value-do-not-expose"

DAMAGES = [
    pytest.param("missing", "not_saved", id="missing"),
    pytest.param("empty", "invalid", id="empty-object"),
    pytest.param("sha", "invalid", id="invalid-sha"),
    pytest.param("path", "invalid", id="path-filename"),
]


def damage_observation(database: Engine, damage: str) -> object:
    """只模拟已落库证据损坏，不经过会预先校验输入的正常路径。"""
    with Session(database) as session, session.begin():
        rows = list(session.scalars(select(UpstreamObservation)))
        assert len(rows) == 1
        target = rows[0]
        snapshot = dict(target.snapshot)
        if damage == "missing":
            snapshot = None
        elif damage == "empty":
            snapshot = {}
        elif damage == "sha":
            snapshot["content_sha256"] = SENTINEL
        elif damage == "path":
            snapshot["filename"] = f"../{SENTINEL}.json"
        else:
            raise AssertionError(f"未声明的损坏场景：{damage}")
        target.snapshot = snapshot
    return snapshot


def run_cli(
    client: TestClient, database: Engine, objdir: Path, action: str, identity: str
) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, "-m", "kei.acquisition.worker", action, identity],
        cwd=Path(__file__).resolve().parents[1],
        env=worker_environment(database, client.app.state.catalog.blobs, objdir),
        capture_output=True,
        text=True,
        encoding="utf-8",
        timeout=60,
        check=False,
    )


@pytest.mark.parametrize(("damage", "snapshot_status"), DAMAGES)
def test_damaged_observation_stays_readable_and_redacted(
    client: TestClient,
    database: Engine,
    origin: Origin,
    tmp_path: Path,
    damage: str,
    snapshot_status: str,
) -> None:
    _, _, subscription = prepare_official(client)
    discover(client, database, subscription)
    with Session(database) as session:
        check_id = str(list(session.scalars(select(UpstreamObservation)))[0].check_id)

    damaged = damage_observation(database, damage)

    detail = client.get(f"/api/v1/subscription-checks/{check_id}")
    assert detail.status_code == 200, detail.text
    assert SENTINEL not in detail.text
    assert "Traceback" not in detail.text
    assert "pydantic" not in detail.text.lower()

    listed = client.get(f"/api/v1/subscriptions/{subscription['id']}/checks")
    assert listed.status_code == 200, listed.text
    assert SENTINEL not in listed.text

    body = detail.json()
    observation = body["observations"][0]
    assert observation["snapshot_status"] == snapshot_status
    if snapshot_status in ("invalid", "not_saved"):
        assert observation["snapshot"] is None
    # 契约本身也要能接受该响应。
    parsed = SubscriptionCheckRead.model_validate(body)
    assert parsed.status == "succeeded"

    # 原损坏行原样保留，不被静默修复或改写。
    with Session(database) as session:
        persisted = list(session.scalars(select(UpstreamObservation)))[0]
        assert persisted.snapshot == damaged


@pytest.mark.parametrize(("damage", "snapshot_status"), DAMAGES)
def test_recover_closes_legacy_running_with_damaged_observation(
    client: TestClient,
    database: Engine,
    origin: Origin,
    tmp_path: Path,
    damage: str,
    snapshot_status: str,
) -> None:
    _, _, subscription = prepare_official(client)
    discover(client, database, subscription)
    with Session(database) as session:
        check_id = str(list(session.scalars(select(UpstreamObservation)))[0].check_id)

    damaged = damage_observation(database, damage)

    # 模拟旧版本遗留的 running 行；真实进程中断另有既有用例。
    with Session(database) as session, session.begin():
        attempt = list(session.scalars(select(SubscriptionCheckAttempt)))[-1]
        attempt.status, attempt.started_at = "running", utc_now()

    completed = run_cli(client, database, tmp_path / "objects", "recover", check_id)
    assert completed.returncode == 0, completed.stdout + completed.stderr
    assert completed.stderr == ""
    payload = json.loads(completed.stdout)
    assert payload["status"] == "interrupted"
    assert payload["error_code"] == "worker_interrupted"
    assert SENTINEL not in completed.stdout

    # 恢复状态确实提交，且读路径仍可用。
    detail = client.get(f"/api/v1/subscription-checks/{check_id}")
    assert detail.status_code == 200, detail.text
    body = detail.json()
    assert body["status"] == "interrupted"
    assert body["attempts"][-1]["error_code"] == "worker_interrupted"
    assert body["observations"][0]["snapshot_status"] == snapshot_status

    # 不需要先修坏行即可收口；再次恢复应明确拒绝。
    again = run_cli(client, database, tmp_path / "objects", "recover", check_id)
    assert again.returncode == 1
    assert json.loads(again.stdout)["status"] == 409

    with Session(database) as session:
        persisted = list(session.scalars(select(UpstreamObservation)))[0]
        assert persisted.snapshot == damaged
