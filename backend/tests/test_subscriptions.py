"""订阅检查的真实 PostgreSQL 持久化、原子提交和进程恢复测试。"""

import json
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, datetime
from pathlib import Path
from threading import Event
from uuid import UUID, uuid4

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import Engine, func, select
from sqlalchemy.orm import Session
from test_catalog import prepare, upload
from test_processing import worker_environment

from kei.adapters.database import AssetVersion, PublicationEvent
from kei.contracts.subscriptions import (
    CheckResult,
    DiscoveredVersion,
    SubscriptionCreate,
)
from kei.modules.subscriptions import CheckFailure, SubscriptionError, Subscriptions

OFFICIAL_TARGET = {"kind": "official_http", "resource": "reports/latest.txt"}
UPSTREAM_TIME = datetime(2024, 1, 2, 3, 4, tzinfo=UTC)


def subscription_body(source_id: str, asset_id: str, **changes: object) -> dict:
    return {
        "name": "每日资料",
        "source_id": source_id,
        "asset_id": asset_id,
        "target": OFFICIAL_TARGET.copy(),
        **changes,
    }


def create_subscription(
    client: TestClient,
    source_id: str,
    asset_id: str,
    key: str = "subscription-first",
    **changes: object,
) -> dict:
    response = client.post(
        "/api/v1/subscriptions",
        headers={"Idempotency-Key": key},
        json=subscription_body(source_id, asset_id, **changes),
    )
    assert response.status_code == 201, response.text
    return response.json()


def create_check(
    client: TestClient, subscription_id: str, key: str = "check-first"
) -> dict:
    response = client.post(
        f"/api/v1/subscriptions/{subscription_id}/checks",
        headers={"Idempotency-Key": key},
    )
    assert response.status_code == 201, response.text
    return response.json()


def test_first_subscription_creates_one_asset_under_concurrent_retry(
    client: TestClient, database: Engine, monkeypatch: pytest.MonkeyPatch
) -> None:
    source = client.post(
        "/api/v1/sources",
        json={
            "name": "首次订阅",
            "origin_url": "https://huggingface.co",
            "license_name": "样例许可",
            "approved_for_use": True,
        },
    ).json()
    body = {
        "source_id": source["id"],
        "new_asset_name": "月报",
        "name": "检查月报",
        "target": {"kind": "huggingface", "repo_id": "sample/monthly", "path": "a.csv"},
    }

    def save(payload: dict):
        return client.post(
            "/api/v1/subscriptions",
            json=payload,
            headers={"Idempotency-Key": "same-plan"},
        )

    def assets():
        return client.get(
            "/api/v1/catalog/assets", params={"source_id": source["id"]}
        ).json()

    wrong = {**body, "target": {"kind": "official_http", "resource": "bpe-2025-table"}}
    assert save(wrong).status_code == 422
    assert assets()["total"] == 0

    def fail_after_insert(session, subscription):
        assert subscription.id is not None and subscription.asset_id is not None
        raise SubscriptionError(503, "模拟写入后失败")

    with monkeypatch.context() as patch:
        patch.setattr(
            client.app.state.subscriptions, "_subscription_view", fail_after_insert
        )
        assert save(body).status_code == 503
    assert assets()["total"] == 0
    with ThreadPoolExecutor(max_workers=2) as pool:
        responses = list(pool.map(save, [body, body]))
    assert [r.status_code for r in responses] == [201, 201]
    assert responses[0].json() == responses[1].json()
    assert save({**body, "new_asset_name": "另一份"}).status_code == 409
    page = assets()
    assert page["total"] == 1
    assert page["items"][0]["asset"]["kind"] == "table"
    assert page["items"][0]["latest_version"] is None
    assert page["items"][0]["asset"]["id"] == responses[0].json()["asset_id"]
    assert (
        save({**body, "asset_id": responses[0].json()["asset_id"]}).status_code == 422
    )
    client.patch(
        f"/api/v1/sources/{source['id']}/approval", json={"approved_for_use": False}
    )
    assert save(body).status_code == 403
    assert_no_originals(database)


def read_check(client: TestClient, check_id: str) -> dict:
    response = client.get(f"/api/v1/subscription-checks/{check_id}")
    assert response.status_code == 200, response.text
    return response.json()


def read_subscription(client: TestClient, subscription_id: str) -> dict:
    response = client.get(f"/api/v1/subscriptions/{subscription_id}")
    assert response.status_code == 200, response.text
    return response.json()


def read_tasks(client: TestClient, subscription_id: str) -> list[dict]:
    response = client.get(f"/api/v1/subscriptions/{subscription_id}/acquisition-tasks")
    assert response.status_code == 200, response.text
    return response.json()


def discovered(
    revision: str = "r1", representation: str = "original"
) -> DiscoveredVersion:
    return DiscoveredVersion(
        revision=revision,
        representation=representation,
        upstream_updated_at=UPSTREAM_TIME,
    )


def revoke(client: TestClient, source_id: str) -> None:
    response = client.patch(
        f"/api/v1/sources/{source_id}/approval",
        json={"approved_for_use": False},
    )
    assert response.status_code == 200, response.text


def assert_no_originals(database: Engine) -> None:
    with Session(database) as session:
        for model in (AssetVersion, PublicationEvent):
            assert session.scalar(select(func.count()).select_from(model)) == 0


@pytest.mark.parametrize(
    "target",
    [
        OFFICIAL_TARGET,
        {
            "kind": "huggingface",
            "repo_id": "owner/dataset",
            "path": "data/train.parquet",
            "revision": "refs/heads/main",
        },
        {"kind": "roboflow", "workspace": "demo", "project": "roads"},
    ],
)
def test_subscription_is_persisted_with_explicit_connector_boundary(
    client: TestClient, database: Engine, target: dict
) -> None:
    source_id, asset_id = prepare(client)
    created = create_subscription(client, source_id, asset_id, target=target)
    restored = Subscriptions(database).get(UUID(created["id"])).model_dump(mode="json")
    assert restored == created
    assert created["source_id"] == source_id
    assert created["asset_id"] == asset_id
    assert created["enabled"] is True
    assert created["source_allowed"] is True
    assert created["connector_status"] == "not_connected"
    assert created["schedule"] == "manual"
    assert created["timezone"] == "Asia/Shanghai"
    assert created["checkpoint_revision"] == 0
    assert created["last_checked_at"] is None
    assert "checkpoint" not in created
    assert read_tasks(client, created["id"]) == []
    assert_no_originals(database)


def test_creation_idempotency_conflict_and_subscription_pagination(
    client: TestClient, database: Engine
) -> None:
    source_id, asset_id = prepare(client)
    first = create_subscription(client, source_id, asset_id)
    assert create_subscription(client, source_id, asset_id) == first
    for key, changes in (
        ("subscription-first", {"name": "different"}),
        ("different-key", {}),
    ):
        response = client.post(
            "/api/v1/subscriptions",
            headers={"Idempotency-Key": key},
            json=subscription_body(source_id, asset_id, **changes),
        )
        assert response.status_code == 409, response.text
    second = create_subscription(
        client,
        source_id,
        asset_id,
        key="second-target",
        target={"kind": "official_http", "resource": "reports/archive.txt"},
        schedule="daily",
    )
    assert second["schedule"] == "daily"
    pages = [
        client.get("/api/v1/subscriptions", params={"limit": 1, "offset": offset})
        for offset in (0, 1, 2)
    ]
    assert all(page.status_code == 200 for page in pages)
    assert [len(page.json()) for page in pages] == [1, 1, 0]
    assert {pages[0].json()[0]["id"], pages[1].json()[0]["id"]} == {
        first["id"],
        second["id"],
    }
    assert_no_originals(database)


@pytest.mark.parametrize("approved", [False, True])
def test_creation_rejects_unapproved_source_and_asset_from_another_source(
    client: TestClient, approved: bool
) -> None:
    source_id, asset_id = prepare(client, approved=approved)
    if approved:
        _, asset_id = prepare(client)
    response = client.post(
        "/api/v1/subscriptions",
        headers={"Idempotency-Key": "not-permitted"},
        json=subscription_body(source_id, asset_id),
    )
    assert response.status_code == (409 if approved else 403), response.text
    assert client.get("/api/v1/subscriptions").json() == []


@pytest.mark.parametrize(
    "changes",
    [
        {"name": "  "},
        {"name": "x" * 201},
        {"schedule": "hourly"},
        {"timezone": "UTC"},
        {"checkpoint": "client-cursor"},
        {"enabled": False},
        {"target": {"kind": "unknown", "resource": "data.txt"}},
        {"target": {**OFFICIAL_TARGET, "download_url": "https://evil.test"}},
        {"target": {"kind": "official_http", "resource": "https://evil.test/a"}},
        {"target": {"kind": "official_http", "resource": "../secret"}},
        {"target": {"kind": "official_http", "resource": "a//b"}},
        {"target": {"kind": "official_http", "resource": "a/./b"}},
        {"target": {"kind": "official_http", "resource": "a\\b"}},
        {"target": {"kind": "official_http", "resource": "a?token=secret"}},
        {"target": {"kind": "official_http", "resource": "a#fragment"}},
        {"target": {"kind": "official_http", "resource": "a\nb"}},
        {
            "target": {
                "kind": "huggingface",
                "repo_id": "https://huggingface.co/owner/data",
                "path": "file.txt",
            }
        },
        {
            "target": {
                "kind": "huggingface",
                "repo_id": "owner/data/extra",
                "path": "file.txt",
            }
        },
        {
            "target": {
                "kind": "huggingface",
                "repo_id": "owner/data",
                "path": "file.txt",
                "revision": "../main",
            }
        },
        {
            "target": {
                "kind": "roboflow",
                "workspace": "../owner",
                "project": "roads",
            }
        },
        {
            "target": {
                "kind": "roboflow",
                "workspace": "owner",
                "project": "roads",
                "format": "unapproved-format",
            }
        },
    ],
)
def test_http_rejects_unapproved_target_and_write_fields(
    client: TestClient, changes: dict
) -> None:
    source_id, asset_id = prepare(client)
    response = client.post(
        "/api/v1/subscriptions",
        headers={"Idempotency-Key": "invalid-request"},
        json=subscription_body(source_id, asset_id, **changes),
    )
    assert response.status_code == 422, response.text
    assert client.get("/api/v1/subscriptions").json() == []


def test_pause_does_not_block_manual_check_or_allow_target_rebinding(
    client: TestClient, database: Engine
) -> None:
    source_id, asset_id = prepare(client)
    created = create_subscription(client, source_id, asset_id, schedule="daily")
    endpoint = f"/api/v1/subscriptions/{created['id']}"
    paused = client.patch(endpoint, json={"enabled": False})
    assert paused.status_code == 200, paused.text
    assert paused.json()["enabled"] is False
    for body in ({"target": OFFICIAL_TARGET}, {"source_id": source_id}, {}):
        assert client.patch(endpoint, json=body).status_code == 422
    queued = create_check(client, created["id"])
    assert queued["status"] == "queued"
    assert Subscriptions(database).get_check(UUID(queued["id"])).status == "queued"
    revoke(client, source_id)
    assert client.patch(endpoint, json={"enabled": False}).status_code == 200
    assert read_subscription(client, created["id"])["source_allowed"] is False


def test_queue_is_idempotent_and_allows_only_one_active_check(
    client: TestClient, database: Engine
) -> None:
    source_id, asset_id = prepare(client)
    subscription = create_subscription(client, source_id, asset_id)
    first = create_check(client, subscription["id"])
    assert create_check(client, subscription["id"]) == first
    response = client.post(
        f"/api/v1/subscriptions/{subscription['id']}/checks",
        headers={"Idempotency-Key": "different-active-check"},
    )
    assert response.status_code == 409, response.text
    assert first["checkpoint_revision"] == 0
    assert first["outcome"] is None
    assert first["observations"] == []
    assert len(first["attempts"]) == 1
    assert first["attempts"][0]["number"] == 1
    assert first["attempts"][0]["started_at"] is None
    assert first["attempts"][0]["finished_at"] is None
    endpoint = f"/api/v1/subscription-checks/{first['id']}/retry"
    assert client.post(endpoint).json() == first
    Subscriptions(database).execute(UUID(first["id"]))
    second = create_check(client, subscription["id"], key="second")
    endpoint = f"/api/v1/subscriptions/{subscription['id']}/checks"
    pages = [
        client.get(endpoint, params={"limit": 1, "offset": offset}).json()
        for offset in (0, 1, 2)
    ]
    assert [len(page) for page in pages] == [1, 1, 0]
    assert {pages[0][0]["id"], pages[1][0]["id"]} == {first["id"], second["id"]}


def test_success_atomically_persists_fixed_tasks_observations_and_checkpoint(
    client: TestClient, database: Engine
) -> None:
    assert database.dialect.name == "postgresql"
    source_id, asset_id = prepare(client)
    subscription = create_subscription(client, source_id, asset_id)
    first = create_check(client, subscription["id"])
    calls = []
    started = datetime.now(UTC)

    def first_checker(target, checkpoint):
        calls.append((target.model_dump(), checkpoint))
        # queued -> running 必须在调用外部边界之前独立持久化。
        assert read_check(client, first["id"])["status"] == "running"
        assert read_subscription(client, subscription["id"])["checkpoint_revision"] == 0
        assert read_tasks(client, subscription["id"]) == []
        return CheckResult(versions=[discovered()], checkpoint="opaque-private-1")

    service = Subscriptions(database)
    completed = service.execute(UUID(first["id"]), first_checker)
    assert completed.status == "succeeded"
    first_completed = read_check(client, first["id"])
    assert first_completed["outcome"] == "changed"
    assert calls == [(OFFICIAL_TARGET, None)]
    attempt = first_completed["attempts"][0]
    assert attempt["started_at"] and attempt["finished_at"]
    assert attempt["error_code"] is None
    assert attempt["error_message"] is None
    observed = first_completed["observations"]
    assert len(observed) == 1
    tasks = read_tasks(client, subscription["id"])
    assert len(tasks) == 1
    task = tasks[0]
    assert observed[0]["acquisition_task_id"] == task["id"]
    assert observed[0]["check_id"] == first["id"]
    assert task["target"] == OFFICIAL_TARGET
    assert task["status"] == "discovered"
    assert task["revision"] == "r1"
    assert task["representation"] == "original"
    assert datetime.fromisoformat(task["upstream_updated_at"]) == UPSTREAM_TIME
    current = read_subscription(client, subscription["id"])
    assert current["checkpoint_revision"] == 1
    assert datetime.fromisoformat(current["last_checked_at"]) >= started
    assert "opaque-private-1" not in json.dumps(current)
    assert "opaque-private-1" not in json.dumps(first_completed)

    def forbidden_repeat(target, checkpoint):
        pytest.fail("已成功检查不得再次调用 checker。")

    service.execute(UUID(first["id"]), forbidden_repeat)
    assert read_check(client, first["id"]) == first_completed
    assert create_check(client, subscription["id"]) == first_completed
    assert read_tasks(client, subscription["id"]) == tasks
    assert (
        client.post(f"/api/v1/subscription-checks/{first['id']}/retry").status_code
        == 409
    )

    second = create_check(client, subscription["id"], key="same-upstream")

    def unchanged_checker(target, checkpoint):
        assert checkpoint == "opaque-private-1"
        return CheckResult(
            versions=[
                DiscoveredVersion(
                    revision="r1",
                    upstream_updated_at=datetime(2025, 2, 3, tzinfo=UTC),
                )
            ],
            checkpoint="opaque-private-2",
        )

    Subscriptions(database).execute(UUID(second["id"]), unchanged_checker)
    unchanged = read_check(client, second["id"])
    assert unchanged["outcome"] == "unchanged"
    assert unchanged["observations"][0]["acquisition_task_id"] == task["id"]
    assert unchanged["observations"][0]["id"] != observed[0]["id"]
    assert read_tasks(client, subscription["id"]) == tasks
    assert read_subscription(client, subscription["id"])["checkpoint_revision"] == 2
    assert_no_originals(database)


def test_distinct_revisions_and_representations_create_distinct_fixed_tasks(
    client: TestClient, database: Engine
) -> None:
    source_id, asset_id = prepare(client)
    subscription = create_subscription(client, source_id, asset_id)
    check = create_check(client, subscription["id"])
    Subscriptions(database).execute(
        UUID(check["id"]),
        lambda target, checkpoint: CheckResult(
            versions=[discovered(), discovered("r2"), discovered("r2", "coco")],
            checkpoint="three-fixed-targets",
        ),
    )
    tasks = read_tasks(client, subscription["id"])
    assert {(task["revision"], task["representation"]) for task in tasks} == {
        ("r1", "original"),
        ("r2", "original"),
        ("r2", "coco"),
    }
    endpoint = f"/api/v1/subscriptions/{subscription['id']}/acquisition-tasks"
    pages = [
        client.get(endpoint, params={"limit": 1, "offset": offset}).json()
        for offset in range(4)
    ]
    assert [len(page) for page in pages] == [1, 1, 1, 0]
    assert {page[0]["id"] for page in pages[:3]} == {task["id"] for task in tasks}
    assert_no_originals(database)


@pytest.mark.parametrize(
    "checkpoint_value", ["previous-checkpoint", " previous-checkpoint "]
)
def test_failed_later_check_preserves_previous_checkpoint_tasks_and_checked_time(
    client: TestClient, database: Engine, checkpoint_value: str
) -> None:
    source_id, asset_id = prepare(client)
    subscription = create_subscription(client, source_id, asset_id)
    first = create_check(client, subscription["id"])
    Subscriptions(database).execute(
        UUID(first["id"]),
        lambda target, checkpoint: CheckResult(
            versions=[discovered()], checkpoint=checkpoint_value
        ),
    )
    previous_subscription = read_subscription(client, subscription["id"])
    previous_tasks = read_tasks(client, subscription["id"])
    previous_check = read_check(client, first["id"])
    second = create_check(client, subscription["id"], key="next-check")
    assert second["checkpoint_revision"] == 1

    def invalid_checker(target, checkpoint):
        assert checkpoint == checkpoint_value
        return CheckResult.model_construct(
            versions=[discovered("r2"), discovered("r2")],
            checkpoint="uncommitted-checkpoint",
        )

    Subscriptions(database).execute(UUID(second["id"]), invalid_checker)
    failed = read_check(client, second["id"])
    assert failed["status"] == "failed"
    assert failed["observations"] == []
    assert read_subscription(client, subscription["id"]) == previous_subscription
    assert read_tasks(client, subscription["id"]) == previous_tasks
    assert read_check(client, first["id"]) == previous_check
    response = client.post(f"/api/v1/subscription-checks/{second['id']}/retry")
    assert response.status_code == 200, response.text

    def retry_checker(target, checkpoint):
        assert checkpoint == checkpoint_value
        return CheckResult(versions=[discovered("r2")], checkpoint="new-checkpoint")

    Subscriptions(database).execute(UUID(second["id"]), retry_checker)
    succeeded = read_check(client, second["id"])
    assert succeeded["status"] == "succeeded"
    assert succeeded["attempts"][0] == failed["attempts"][0]
    assert len(succeeded["observations"]) == 1
    assert read_subscription(client, subscription["id"])["checkpoint_revision"] == 2
    tasks = read_tasks(client, subscription["id"])
    assert len(tasks) == 2
    assert next(task for task in tasks if task["revision"] == "r1") == previous_tasks[0]
    assert_no_originals(database)


@pytest.mark.parametrize(
    "failure,expected_code",
    [
        ("upstream_unavailable", "upstream_unavailable"),
        ("rate_limited", "rate_limited"),
        ("unknown", "checker_failed"),
    ],
)
def test_failed_checker_retains_attempt_without_cursor_or_error_secret(
    client: TestClient, database: Engine, failure: str, expected_code: str
) -> None:
    source_id, asset_id = prepare(client)
    subscription = create_subscription(client, source_id, asset_id)
    check = create_check(client, subscription["id"])

    def failing_checker(target, checkpoint):
        if failure == "unknown":
            raise RuntimeError("token=DO-NOT-EXPOSE https://secret.test/private")
        raise CheckFailure(failure)

    Subscriptions(database).execute(UUID(check["id"]), failing_checker)
    failed = read_check(client, check["id"])
    assert failed["status"] == "failed"
    assert failed["outcome"] is None
    assert failed["observations"] == []
    attempt = failed["attempts"][0]
    assert attempt["error_code"] == expected_code
    assert attempt["error_message"]
    assert attempt["started_at"] and attempt["finished_at"]
    assert "DO-NOT-EXPOSE" not in json.dumps(failed)
    assert "secret.test" not in json.dumps(failed)
    assert read_tasks(client, subscription["id"]) == []
    assert read_subscription(client, subscription["id"])["checkpoint_revision"] == 0
    assert read_subscription(client, subscription["id"])["last_checked_at"] is None
    retry = client.post(f"/api/v1/subscription-checks/{check['id']}/retry")
    assert retry.status_code == 200, retry.text
    assert retry.json()["attempts"][0] == attempt
    assert [item["number"] for item in retry.json()["attempts"]] == [1, 2]
    assert (
        client.post(f"/api/v1/subscription-checks/{check['id']}/retry").json()
        == retry.json()
    )
    Subscriptions(database).execute(
        UUID(check["id"]),
        lambda target, checkpoint: CheckResult(
            versions=[discovered()], checkpoint="ok"
        ),
    )
    succeeded = read_check(client, check["id"])
    assert succeeded["status"] == "succeeded"
    assert succeeded["attempts"][0] == attempt
    assert succeeded["attempts"][1]["status"] == "succeeded"
    assert_no_originals(database)


@pytest.mark.parametrize("invalid", ["over-limit", "duplicate", "naive-time", "url"])
def test_invalid_internal_results_cannot_partially_persist(
    client: TestClient, database: Engine, invalid: str
) -> None:
    source_id, asset_id = prepare(client)
    subscription = create_subscription(client, source_id, asset_id)
    check = create_check(client, subscription["id"])
    versions = [discovered()]
    if invalid == "over-limit":
        versions = [discovered(f"r{number}") for number in range(101)]
    elif invalid == "duplicate":
        versions.append(discovered())
    elif invalid == "naive-time":
        versions.append(
            DiscoveredVersion.model_construct(
                revision="r2", upstream_updated_at=datetime(2024, 1, 1)
            )
        )
    else:
        versions.append(
            DiscoveredVersion.model_construct(revision="https://unapproved.test/a")
        )
    # 受信 adapter 也可能误构造对象；持久化边界必须重新验证整个结果。
    result = CheckResult.model_construct(versions=versions, checkpoint="do-not-advance")
    Subscriptions(database).execute(
        UUID(check["id"]), lambda target, checkpoint: result
    )
    failed = read_check(client, check["id"])
    assert failed["status"] == "failed"
    assert failed["attempts"][0]["error_code"] == "invalid_result"
    assert failed["observations"] == []
    assert failed["outcome"] is None
    assert read_tasks(client, subscription["id"]) == []
    assert read_subscription(client, subscription["id"])["checkpoint_revision"] == 0
    assert read_subscription(client, subscription["id"])["last_checked_at"] is None
    assert_no_originals(database)


@pytest.mark.parametrize("when", ["before-queue", "before-execute", "during-checker"])
def test_license_is_rechecked_at_queue_execution_and_result_commit(
    client: TestClient, database: Engine, when: str
) -> None:
    source_id, asset_id = prepare(client)
    subscription = create_subscription(client, source_id, asset_id)
    if when == "before-queue":
        revoke(client, source_id)
        response = client.post(
            f"/api/v1/subscriptions/{subscription['id']}/checks",
            headers={"Idempotency-Key": "revoked-source"},
        )
        assert response.status_code == 403, response.text
        assert (
            client.get(f"/api/v1/subscriptions/{subscription['id']}/checks").json()
            == []
        )
        return
    check = create_check(client, subscription["id"])
    if when == "before-execute":
        revoke(client, source_id)

    def checker(target, checkpoint):
        assert when == "during-checker", "撤销许可后不得调用外部 checker。"
        revoke(client, source_id)
        return CheckResult(versions=[discovered()], checkpoint="revoked-cursor")

    Subscriptions(database).execute(UUID(check["id"]), checker)
    failed = read_check(client, check["id"])
    assert failed["status"] == "failed"
    assert failed["attempts"][0]["error_code"]
    assert failed["observations"] == []
    assert read_tasks(client, subscription["id"]) == []
    current = read_subscription(client, subscription["id"])
    assert current["checkpoint_revision"] == 0
    assert current["last_checked_at"] is None
    assert current["source_allowed"] is False
    assert (
        client.post(f"/api/v1/subscription-checks/{check['id']}/retry").status_code
        == 403
    )
    assert_no_originals(database)


def test_old_failed_check_cannot_rewind_checkpoint_after_later_success(
    client: TestClient, database: Engine
) -> None:
    source_id, asset_id = prepare(client)
    subscription = create_subscription(client, source_id, asset_id)
    old = create_check(client, subscription["id"])
    service = Subscriptions(database)
    service.execute(UUID(old["id"]))
    old_failed = read_check(client, old["id"])
    assert old_failed["attempts"][0]["error_code"] == "connector_unavailable"
    newer = create_check(client, subscription["id"], key="later-success")
    service.execute(
        UUID(newer["id"]),
        lambda target, checkpoint: CheckResult(
            versions=[], checkpoint="current-cursor"
        ),
    )
    assert read_check(client, newer["id"])["outcome"] == "unchanged"
    current = read_subscription(client, subscription["id"])
    assert current["checkpoint_revision"] == 1
    assert (
        client.post(f"/api/v1/subscription-checks/{old['id']}/retry").status_code == 409
    )
    assert read_check(client, old["id"]) == old_failed
    assert read_subscription(client, subscription["id"]) == current
    assert_no_originals(database)


def test_concurrent_creation_and_queue_requests_share_one_persisted_record(
    client: TestClient, database: Engine
) -> None:
    source_id, asset_id = prepare(client)
    data = SubscriptionCreate.model_validate(subscription_body(source_id, asset_id))

    def create(_):
        return Subscriptions(database).create(data, "same-key").id

    with ThreadPoolExecutor(max_workers=4) as pool:
        subscription_ids = list(pool.map(create, range(8)))
    assert len(set(subscription_ids)) == 1
    subscription_id = subscription_ids[0]

    def queue(_):
        return Subscriptions(database).create_check(subscription_id, "same-check").id

    with ThreadPoolExecutor(max_workers=4) as pool:
        check_ids = list(pool.map(queue, range(8)))
    assert len(set(check_ids)) == 1
    checks = Subscriptions(database).list_checks(subscription_id)
    assert len(checks) == 1
    assert len(checks[0].attempts) == 1
    assert checks[0].status == "queued"


def test_active_checker_cannot_be_stolen_or_recovered_and_other_subscription_runs(
    client: TestClient, database: Engine
) -> None:
    source_id, asset_id = prepare(client)
    subscription = create_subscription(client, source_id, asset_id)
    check = create_check(client, subscription["id"])
    another = create_subscription(
        client,
        source_id,
        asset_id,
        key="independent-subscription",
        target={"kind": "official_http", "resource": "another.txt"},
    )
    another_check = create_check(client, another["id"])
    entered = Event()
    release = Event()

    def blocking_checker(target, checkpoint):
        entered.set()
        assert release.wait(15), "父测试未释放 checker。"
        return CheckResult(versions=[discovered()], checkpoint="after-release")

    with ThreadPoolExecutor(max_workers=1) as pool:
        future = pool.submit(
            Subscriptions(database).execute, UUID(check["id"]), blocking_checker
        )
        try:
            assert entered.wait(10), "checker未进入运行态。"
            active = read_check(client, check["id"])
            assert active["status"] == "running"
            for operation in ("execute", "recover", "retry"):
                with pytest.raises(SubscriptionError) as error:
                    getattr(Subscriptions(database), operation)(UUID(check["id"]))
                assert error.value.status == 409
            assert read_check(client, check["id"]) == active
            independent = Subscriptions(database).execute(
                UUID(another_check["id"]),
                lambda target, checkpoint: CheckResult(),
            )
            assert independent.status == "succeeded"
            assert (
                read_subscription(client, subscription["id"])["checkpoint_revision"]
                == 0
            )
        finally:
            release.set()
        assert future.result(timeout=10).status == "succeeded"
    assert len(read_tasks(client, subscription["id"])) == 1
    assert_no_originals(database)


def test_actual_worker_process_failure_and_interruption_recover_persisted_state(
    client: TestClient, database: Engine, tmp_path: Path
) -> None:
    source_id, asset_id = prepare(client)
    subscription = create_subscription(client, source_id, asset_id)
    check = create_check(client, subscription["id"])
    environment = worker_environment(database, client.app.state.catalog.blobs, tmp_path)
    backend_root = Path(__file__).resolve().parents[1]
    command = [sys.executable, "-m", "kei.acquisition.worker"]
    result = subprocess.run(
        [*command, "run", check["id"]],
        cwd=backend_root,
        env=environment,
        capture_output=True,
        text=True,
        encoding="utf-8",
        timeout=30,
        check=False,
    )
    assert result.returncode == 1
    failed = read_check(client, check["id"])
    assert failed["status"] == "failed"
    assert failed["attempts"][0]["error_code"] == "connector_unavailable"
    response = client.post(f"/api/v1/subscription-checks/{check['id']}/retry")
    assert response.status_code == 200, response.text

    marker = tmp_path / "checker-running"
    wrapper = """
import os
import sys
import time
from pathlib import Path
from uuid import UUID
from sqlalchemy import create_engine
from kei.modules.subscriptions import Subscriptions

def checker(target, checkpoint):
    Path(sys.argv[2]).touch()
    while True:
        time.sleep(0.02)

Subscriptions(create_engine(os.environ['KEI_DATABASE_URL'])).execute(
    UUID(sys.argv[1]), checker
)
"""
    process = subprocess.Popen(
        [sys.executable, "-c", wrapper, check["id"], str(marker)],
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
                pytest.fail("实际子进程在进入checker之前退出。")
            if time.monotonic() > deadline:
                pytest.fail("实际子进程未在15秒内进入checker。")
            time.sleep(0.02)
        active = read_check(client, check["id"])
        assert active["status"] == "running"
        assert active["attempts"][0] == failed["attempts"][0]
        assert active["attempts"][1]["status"] == "running"
        assert read_tasks(client, subscription["id"]) == []
        assert read_subscription(client, subscription["id"])["checkpoint_revision"] == 0
        with pytest.raises(SubscriptionError) as error:
            Subscriptions(database).recover(UUID(check["id"]))
        assert error.value.status == 409
    finally:
        if process.poll() is None:
            process.terminate()
        process.communicate(timeout=10)

    assert read_check(client, check["id"])["status"] == "running"
    result = subprocess.run(
        [*command, "recover", check["id"]],
        cwd=backend_root,
        env=environment,
        capture_output=True,
        text=True,
        encoding="utf-8",
        timeout=30,
        check=False,
    )
    assert result.returncode == 0
    interrupted = read_check(client, check["id"])
    assert interrupted["status"] == "interrupted"
    history = interrupted["attempts"]
    assert len(history) == 2
    assert history[0] == failed["attempts"][0]
    assert history[1]["id"] == active["attempts"][1]["id"]
    assert history[1]["status"] == "interrupted"
    assert history[1]["error_code"] and history[1]["error_message"]
    assert history[1]["finished_at"]
    assert interrupted["observations"] == []
    response = client.post(f"/api/v1/subscription-checks/{check['id']}/retry")
    assert response.status_code == 200, response.text

    def resumed_checker(target, checkpoint):
        assert checkpoint is None
        return CheckResult(versions=[discovered()], checkpoint="recovered-checkpoint")

    Subscriptions(database).execute(UUID(check["id"]), resumed_checker)
    completed = read_check(client, check["id"])
    assert completed["status"] == "succeeded"
    assert completed["attempts"][:2] == history
    assert [attempt["number"] for attempt in completed["attempts"]] == [1, 2, 3]
    assert len(completed["observations"]) == 1
    assert len(read_tasks(client, subscription["id"])) == 1
    assert read_subscription(client, subscription["id"])["checkpoint_revision"] == 1
    assert_no_originals(database)


def test_subscription_checks_do_not_modify_existing_original_or_publication(
    client: TestClient, database: Engine
) -> None:
    source_id, asset_id = prepare(client)
    content = b"existing published original"
    version = upload(client, asset_id, content).json()
    assert client.post(f"/api/v1/versions/{version['id']}/publish").status_code == 200
    before = client.get(f"/api/v1/assets/{asset_id}/published").json()
    subscription = create_subscription(client, source_id, asset_id)
    check = create_check(client, subscription["id"])
    Subscriptions(database).execute(
        UUID(check["id"]),
        lambda target, checkpoint: CheckResult(
            versions=[discovered()], checkpoint="ok"
        ),
    )
    assert client.get(f"/api/v1/assets/{asset_id}/published").json() == before
    downloaded = client.get(f"/api/v1/versions/{version['id']}/download")
    assert downloaded.status_code == 200
    assert downloaded.content == content
    with Session(database) as session:
        assert session.scalar(select(func.count()).select_from(AssetVersion)) == 1
        assert session.scalar(select(func.count()).select_from(PublicationEvent)) == 1


def test_http_rejects_forged_checker_results_missing_objects_and_invalid_pagination(
    client: TestClient,
) -> None:
    source_id, asset_id = prepare(client)
    subscription = create_subscription(client, source_id, asset_id)
    checks_endpoint = f"/api/v1/subscriptions/{subscription['id']}/checks"
    forged = client.post(
        checks_endpoint,
        headers={"Idempotency-Key": "forged-result"},
        json={"versions": [{"revision": "r1"}], "checkpoint": "client-cursor"},
    )
    assert forged.status_code == 422, forged.text
    assert client.get(checks_endpoint).json() == []
    assert client.post(checks_endpoint).status_code == 422
    for key in ("has space", "has/slash", "x" * 129):
        assert (
            client.post(checks_endpoint, headers={"Idempotency-Key": key}).status_code
            == 422
        )
    for endpoint in (
        "/api/v1/subscriptions",
        checks_endpoint,
        f"/api/v1/subscriptions/{subscription['id']}/acquisition-tasks",
    ):
        for query in ({"limit": 0}, {"limit": 101}, {"offset": -1}):
            assert client.get(endpoint, params=query).status_code == 422
    missing = str(uuid4())
    for endpoint in (
        f"/api/v1/subscriptions/{missing}",
        f"/api/v1/subscriptions/{missing}/checks",
        f"/api/v1/subscriptions/{missing}/acquisition-tasks",
        f"/api/v1/subscription-checks/{missing}",
    ):
        assert client.get(endpoint).status_code == 404
    assert (
        client.post(f"/api/v1/subscription-checks/{missing}/retry").status_code == 404
    )
    for action in ("execute", "recover"):
        assert (
            client.post(f"/api/v1/subscription-checks/{missing}/{action}").status_code
            == 404
        )
    assert (
        client.patch(
            f"/api/v1/subscriptions/{missing}", json={"enabled": False}
        ).status_code
        == 404
    )
    for field in ("source_id", "asset_id"):
        response = client.post(
            "/api/v1/subscriptions",
            headers={"Idempotency-Key": f"missing-{field}"},
            json={**subscription_body(source_id, asset_id), field: missing},
        )
        assert response.status_code == 404, response.text
