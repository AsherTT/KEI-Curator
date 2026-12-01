"""Run both authenticated Curator entry paths against the real task and M5 stores."""

import asyncio
import hashlib
import json
import time
from concurrent.futures import ThreadPoolExecutor
from threading import Event
from uuid import uuid4

import pytest
from test_catalog import prepare
from test_table_query import _csv

from kei.contracts.curator import DataNeed, ModelUsage
from kei.modules.curator_access import CuratorAccess
from kei.modules.curator_model import NeedPlan

URL = "/api/v1/curator/tasks"
TOKEN = "a" * 43
OTHER_TOKEN = "b" * 43
AUTH = {"Authorization": f"Bearer {TOKEN}"}
OTHER = {"Authorization": f"Bearer {OTHER_TOKEN}"}
BROWSER = {"Origin": "http://127.0.0.1", "Sec-Fetch-Site": "same-origin"}


@pytest.fixture
def allow(client, tmp_path):
    path = tmp_path / "curator-access.json"

    def configure(project="development", *, agent=True):
        agents = {"other": hashlib.sha256(OTHER_TOKEN.encode()).hexdigest()}
        if agent:
            agents["parent"] = hashlib.sha256(TOKEN.encode()).hexdigest()
        path.write_text(
            json.dumps({"project": project, "portal_key": "f" * 64, "agents": agents})
        )

    configure()
    client.app.state.curator_access = CuratorAccess(path)
    return configure


def submit(client, *, headers=AUTH, task=None, key=None, **body):
    payload = {"step_id": str(key or uuid4()), **body}
    if task:
        payload["task_id"] = task["id"]
    return client.post(URL, headers=headers, json=payload)


def settled(client, task, headers=AUTH):
    response = None
    for _ in range(300):
        response = client.get(f"{URL}/{task['id']}", headers=headers)
        assert response.status_code == 200, response.text
        latest = response.json()
        if latest["status"] != "processing":
            return latest
        time.sleep(0.01)
    pytest.fail(f"Task did not finish: {response}")


def test_concurrent_idempotency_live_caller_project_and_portal_isolation(client, allow):
    assert client.post("/api/v1/curator/session").status_code == 403
    assert submit(client, headers={}, requirements={}).status_code == 401
    first_key = uuid4()
    with ThreadPoolExecutor(max_workers=4) as pool:
        responses = list(
            pool.map(lambda _: submit(client, key=first_key, requirements={}), range(4))
        )
    assert {r.status_code for r in responses} == {200}
    assert len({r.json()["id"] for r in responses}) == 1
    task = settled(client, responses[0].json())
    assert task["status"] == "needs_clarification" and task["remaining_turns"] == 11
    assert (
        submit(client, key=first_key, requirements={"kind": "table"}).status_code == 409
    )
    assert client.get(f"{URL}/{task['id']}", headers=OTHER).status_code == 404
    assert submit(client, headers=OTHER, task=task, requirements={}).status_code == 404
    assert (
        client.post(
            f"{URL}/{task['id']}/cancel/{task['step_id']}", headers=OTHER
        ).status_code
        == 404
    )
    assert (
        submit(
            client, requirements={}, caller="parent", project="development"
        ).status_code
        == 422
    )
    portal = client.post("/api/v1/curator/session", headers=BROWSER)
    assert portal.status_code == 204 and "HttpOnly" in portal.headers["set-cookie"]
    assert client.get(f"{URL}/{task['id']}").status_code == 404
    own = submit(client, headers={}, requirements={}).json()
    assert client.get(f"{URL}/{own['id']}", headers=AUTH).status_code == 404
    assert client.get(f"{URL}/{own['id']}").status_code == 200
    allow(project="another")
    assert client.get(f"{URL}/{task['id']}", headers=AUTH).status_code == 404
    assert client.get(f"{URL}/{own['id']}").status_code == 401
    allow(agent=False)
    assert client.get(f"{URL}/{task['id']}", headers=AUTH).status_code == 401


def test_fixed_delivery_rechecks_revocation_withdrawal_corruption_and_scope(
    client, allow
):
    source_id, table = prepare(client, kind="table")
    version = _csv(client, table, "m6-proof", "月份,用电量\n2026-08,25\n2026-09,30\n")
    requirements = {
        "kind": "table",
        "target": version["id"],
        "month": "2026-08",
        "purpose": "internal",
    }
    first = uuid4()
    task = settled(client, submit(client, key=first, requirements=requirements).json())
    assert task["status"] == "satisfied"
    evidence = task["result"]["evidence"][0]["result"]
    direct = client.post(
        f"/api/v1/knowledge/tables/{version['id']}/query", json=evidence["scope"]
    )
    assert direct.json() == evidence and evidence["rows"][0]["source_row"] == 2
    url = task["evidence_url"]
    download = client.get(url, headers=AUTH)
    assert download.json() == task["result"]
    assert (
        download.headers["X-Content-SHA256"]
        == hashlib.sha256(download.content).hexdigest()
    )
    assert client.get(url, headers=OTHER).status_code == 404
    allow(agent=False)
    assert client.get(url, headers=AUTH).status_code == 401
    allow()

    approval = f"/api/v1/sources/{source_id}/approval"
    assert client.patch(approval, json={"approved_for_use": False}).status_code == 200
    assert settled(client, task)["status"] == "no_results"
    assert client.get(url, headers=AUTH).status_code == 409
    assert (
        client.patch(
            approval, json={"approved_for_use": True, "license_name": "CC0-1.0"}
        ).status_code
        == 200
    )
    assert client.get(url, headers=AUTH).content == download.content

    path = client.app.state.catalog.blobs.path_for(version["content_sha256"])
    original = path.read_bytes()
    path.write_bytes(b"altered")
    assert client.get(url, headers=AUTH).status_code == 409
    path.write_bytes(original)
    assert client.get(url, headers=AUTH).content == download.content

    turned = settled(
        client, submit(client, task=task, requirements={"purpose": "external"}).json()
    )
    assert turned["id"] == task["id"] and turned["status"] == "needs_authorization"
    assert (
        turned["result"]["evidence"] == []
        and client.get(url, headers=AUTH).status_code == 409
    )
    assert submit(client, key=first, requirements=requirements).status_code == 409
    restored = settled(
        client, submit(client, task=turned, requirements={"purpose": "internal"}).json()
    )
    assert restored["result"] == task["result"]
    assert (
        client.post(
            f"/api/v1/versions/{version['id']}/withdraw", json={"reason": "复验撤回"}
        ).status_code
        == 200
    )
    assert client.get(restored["evidence_url"], headers=AUTH).status_code == 409


def test_timeout_cancel_and_model_budget_across_continuations(client, allow):
    service = client.app.state.curator_tasks
    started = Event()
    stopped = Event()

    async def slow_model(message, previous):
        started.set()
        try:
            await asyncio.sleep(3600)
        finally:
            stopped.set()

    service.plan = slow_model
    service.max_model_calls = 2
    task = submit(client, message="第一个耗时请求").json()
    assert started.wait(2)
    assert submit(client, task=task, message="并发新一轮").status_code == 409
    url = f"{URL}/{task['id']}/cancel/{task['step_id']}"
    cancelled = client.post(url, headers=AUTH).json()
    assert cancelled["status"] == "cancelled" and stopped.wait(2)
    assert settled(client, cancelled)["remaining_model_calls"] == 1
    service.timeout = 0.3
    started.clear()
    stopped.clear()
    running = submit(client, task=task, message="第二个耗时请求").json()
    assert started.wait(2)
    assert client.post(url, headers=AUTH).status_code == 409
    timed_out = settled(client, running)
    assert timed_out["status"] == "failed" and "超过时间" in timed_out["reason"]
    assert stopped.wait(2) and timed_out["remaining_model_calls"] == 0
    assert submit(client, task=timed_out, message="预算已用尽").status_code == 429
    service.timeout = 2
    structured = settled(client, submit(client, task=timed_out, requirements={}).json())
    assert structured["status"] == "needs_clarification"
    assert (
        structured["remaining_turns"] == 9 and structured["remaining_model_calls"] == 0
    )


def test_model_cannot_set_host_identity_or_silently_restore_internal_purpose(
    client, allow
):
    service = client.app.state.curator_tasks

    async def model(message, previous):
        return NeedPlan(
            updates=DataNeed(kind="table", purpose="internal", query="用电量")
        ), ModelUsage(model="fixture", elapsed_ms=1)

    service.plan = model
    task = settled(client, submit(client, message="用户没有提供使用目的").json())
    assert task["status"] == "needs_clarification" and task["result"]["missing"] == [
        "purpose"
    ]
    denied = settled(client, submit(client, task=task, message="对外公开使用").json())
    assert denied["status"] == "needs_authorization"
    continued = settled(client, submit(client, task=denied, message="继续").json())
    assert continued["status"] == "needs_authorization"


def test_monthly_request_requires_period_when_model_omits_question(client, allow):
    service = client.app.state.curator_tasks

    async def model(message, previous):
        return (
            NeedPlan(updates=DataNeed(kind="table", query="用电量")),
            ModelUsage(model="fixture", elapsed_ms=1),
        )

    service.plan = model
    task = settled(client, submit(client, message="查月度用电量表，内部使用").json())
    assert task["status"] == "needs_clarification"
    assert task["result"]["missing"] == ["month"] and task["result"]["evidence"] == []
    later = settled(client, submit(client, task=task, message="继续").json())
    assert later["result"]["missing"] == ["month"]
