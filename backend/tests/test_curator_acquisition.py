"""Exercise Curator through its HTTP and Agent entry points and the M4 ledger."""

import asyncio
import hashlib
import json
from concurrent.futures import ThreadPoolExecutor
from threading import Event
from uuid import UUID, uuid4

import httpx
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import text
from test_catalog import prepare
from test_curator_tasks import (
    AUTH,
    BROWSER,
    OTHER,
    OTHER_TOKEN,
    TOKEN,
    URL,
    settled,
    submit,
)
from test_huggingface_acquisition import FILE, OLD_CONTENT, REPO, SHA_ONE, SHA_TWO
from test_huggingface_acquisition import hf_origin as hf_origin
from test_official_acquisition import origin as origin
from test_table_query import _csv

from kei.acquisition import huggingface, roboflow
from kei.acquisition.scheduler import AcquisitionDispatcher
from kei.adapters.database import CuratorTaskRecord, Source
from kei.agents import curator_tools
from kei.bootstrap import create_app
from kei.contracts.curator import DataNeed, ModelUsage
from kei.modules.curator_access import CuratorAccess
from kei.modules.curator_acquisition import bridge_ready, enqueue_discovered
from kei.modules.curator_investigation import license_status
from kei.modules.curator_model import NeedPlan
from kei.modules.subscriptions import SubscriptionError
from kei.processing.documents import DocumentError
from kei.settings import Settings

_OFFICIAL = {
    "kind": "table",
    "query": "business population estimates",
    "purpose": "internal",
}
_HF = {
    "kind": "table",
    "purpose": "internal",
    "query": f"https://huggingface.co/datasets/{REPO}/blob/main/{FILE}",
}
_LEDGER = (
    "sources",
    "assets",
    "subscriptions",
    "subscription_checks",
    "subscription_check_attempts",
    "acquisition_tasks",
    "acquisition_attempts",
    "asset_versions",
    "publication_events",
)


@pytest.mark.parametrize(
    "name",
    [
        "Open Government Licence v3.0",
        "OGL v3.0",
        "CC0-1.0",
        "CC0",
        "CC BY 4.0",
        "CC-BY-SA-4.0",
        "MIT",
        "Apache-2.0",
        "BSD-2-Clause",
        "BSD-3-Clause",
        "ISC",
        "Unlicense",
        "Public Domain",
        "内部授权 - 仅限内部分析",
    ],
)
def test_supported_internal_license_names(name):
    assert license_status(name) == "verified"


@pytest.fixture
def rights(client, tmp_path):
    path = tmp_path / "m6-2-access.json"

    def configure(*, admit=True, acquire=True, explicit=True, project="m6-2"):
        data = {
            "project": project,
            "portal_key": "f" * 64,
            "agents": {
                "parent": hashlib.sha256(TOKEN.encode()).hexdigest(),
                "other": hashlib.sha256(OTHER_TOKEN.encode()).hexdigest(),
            },
        }
        if explicit:
            data["agent_permissions"] = {
                "parent": {"allow_admit": admit, "allow_acquire": acquire},
                "other": {"allow_admit": True, "allow_acquire": True},
            }
        path.write_text(json.dumps(data), encoding="utf-8")

    configure()
    client.app.state.curator_access = CuratorAccess(path)
    return configure, path


def _ledger(database, *, curator=False):
    tables = (*_LEDGER, "curator_tasks") if curator else _LEDGER
    with database.connect() as connection:
        return tuple(
            tuple(
                connection.execute(
                    text(f"SELECT to_jsonb(item)::text FROM {table} item ORDER BY 1")
                ).scalars()
            )
            for table in tables
        )


def _begin(client, need=_OFFICIAL, *, headers=AUTH, task=None):
    response = submit(client, headers=headers, task=task, requirements=need)
    assert response.status_code == 200, response.text
    return settled(client, response.json(), headers=headers)


def _load(client, task, headers=AUTH):
    result = client.get(f"{URL}/{task['id']}", headers=headers)
    assert result.status_code == 200, result.text
    return result.json()


def _action(task, index=0):
    proposal = task["investigation"]
    return {
        "step_id": str(uuid4()),
        "candidate_id": proposal["candidates"][index]["candidate_id"],
        "proposal_sha256": proposal["proposal_sha256"],
    }


def _admission(task, index=0):
    return _action(task, index) | {
        "license_name": task["investigation"]["candidates"][index]["license_name"],
        "usage_notes": "仅供内部核对，按原许可署名。",
    }


def _post(client, task, action, *, data=None, headers=AUTH, status=200):
    response = client.post(f"{URL}/{task['id']}/{action}", json=data, headers=headers)
    assert response.status_code == status, response.text
    return response.json()


def _acquire(client, task, *, headers=AUTH):
    admitted = _post(client, task, "admit", data=_admission(task), headers=headers)
    return _post(client, admitted, "acquire", data=_action(task), headers=headers)


def _dispatcher(client):
    return AcquisitionDispatcher(client.app.state.acquisitions)


@pytest.mark.parametrize(
    ("upstream", "recorded", "status"),
    [
        (None, None, "unverified"),
        (None, "MIT", "unverified"),
        ("TBD", None, "unverified"),
        ("custom", "custom", "unverified"),
        ("All rights reserved", None, "blocked"),
        ("custom", "MIT", "blocked"),
        ("cc0-1.0", "custom", "blocked"),
        ("CC0", "MIT", "blocked"),
        ("内部授权 - 仅限内部分析", None, "unverified"),
    ],
)
def test_unverified_or_conflicting_candidate_cannot_be_renamed(
    client, database, rights, hf_origin, upstream, recorded, status
):
    hf_origin.license = upstream
    if recorded:
        response = client.post(
            "/api/v1/sources",
            json={
                "name": f"Hugging Face · {REPO}",
                "origin_url": "https://huggingface.co/",
                "approved_for_use": True,
                "license_name": recorded,
            },
        )
        assert response.status_code == 201
    task = _begin(client, _HF)
    candidate = task["investigation"]["candidates"][0]
    assert candidate["target"] and candidate["license_status"] == status
    assert candidate["blocking_reasons"] and not candidate["recommended"]
    assert task["status"] == "no_results"
    before = _ledger(database, curator=True)
    for name in ("MIT", upstream or "custom"):
        _post(
            client,
            task,
            "admit",
            data=_action(task) | {"license_name": name},
            status=409,
        )
    assert _ledger(database, curator=True) == before


def test_concurrent_directory_change_and_equivalent_aliases(
    client, database, rights, hf_origin
):
    task = _begin(client, _HF)
    source = client.post(
        "/api/v1/sources",
        json={
            "name": f"Hugging Face · {REPO}",
            "origin_url": "https://huggingface.co/",
            "approved_for_use": False,
            "license_name": "custom",
        },
    ).json()
    before = _ledger(database, curator=True)
    _post(client, task, "admit", data=_admission(task), status=409)
    assert _ledger(database, curator=True) == before
    assert (
        client.patch(
            f"/api/v1/sources/{source['id']}/approval",
            json={"approved_for_use": True, "license_name": "CC0"},
        ).status_code
        == 200
    )
    updated = _begin(client, _HF)
    assert updated["investigation"]["candidates"][0]["license_status"] == "verified"
    _post(
        client, updated, "admit", data=_admission(updated) | {"license_name": "CC0-1.0"}
    )
    assert _post(client, updated, "acquire", data=_action(updated))["acquisition"][
        "check_id"
    ]


def _legacy_license(client, task, name, stored_status, approved_name):
    with client.app.state.curator_tasks.sessions.begin() as session:
        row = session.get(CuratorTaskRecord, UUID(task["id"]))
        candidate, *rest = row.investigation["candidates"]
        row.investigation = row.investigation | {
            "candidates": [
                candidate | {"license_name": name, "license_status": stored_status},
                *rest,
            ]
        }
        if row.acquisition:
            source = session.get(Source, UUID(row.acquisition["admitted_source_id"]))
            source.license_name = approved_name
            row.acquisition = row.acquisition | {"license_name": approved_name}


def test_registered_internal_license_requires_current_directory_approval(
    client, database, rights, hf_origin
):
    hf_origin.license = "内部授权 - 仅限内部分析"
    source = client.post(
        "/api/v1/sources",
        json={
            "name": f"Hugging Face · {REPO}",
            "origin_url": "https://huggingface.co/",
            "approved_for_use": True,
            "license_name": hf_origin.license,
        },
    ).json()
    task = _begin(client, _HF)
    candidate = task["investigation"]["candidates"][0]
    assert (
        candidate["license_status"] == "verified"
        and candidate["registered_source_id"] == source["id"]
    )
    endpoint = f"/api/v1/sources/{source['id']}/approval"
    assert client.patch(endpoint, json={"approved_for_use": False}).status_code == 200
    before = _ledger(database, curator=True)
    _post(client, task, "admit", data=_admission(task), status=409)
    assert _ledger(database, curator=True) == before
    assert (
        client.patch(
            endpoint, json={"approved_for_use": True, "license_name": hf_origin.license}
        ).status_code
        == 200
    )
    assert _acquire(client, task)["acquisition"]["check_id"]


def test_hub_approval_cannot_bypass_dataset_url_license(
    client, database, rights, hf_origin
):
    initial = _begin(client, _HF)
    candidate = initial["investigation"]["candidates"][0]
    source = client.post(
        "/api/v1/sources",
        json={
            "name": "Previously registered listing",
            "origin_url": candidate["origin_url"] + "/",
            "approved_for_use": False,
            "license_name": "custom",
        },
    )
    assert source.status_code == 201
    before = _ledger(database, curator=True)
    _post(client, initial, "admit", data=_admission(initial), status=409)
    assert _ledger(database, curator=True) == before
    updated = _begin(client, _HF)
    blocked = updated["investigation"]["candidates"][0]
    assert blocked["license_status"] == "blocked" and blocked["blocking_reasons"]
    assert not blocked["recommended"]


@pytest.mark.parametrize(
    ("name", "status", "approved_name"),
    [
        ("foo", "verified", "foo"),
        (None, "unverified", "MIT"),
    ],
)
def test_legacy_license_cannot_authorize_bridge_or_deliver(
    client, database, rights, hf_origin, name, status, approved_name
):
    task = _begin(client, _HF)
    admit, acquire = _admission(task), _action(task)
    _legacy_license(client, task, name, status, approved_name)
    assert _load(client, task)["investigation"]["candidates"][0]["blocking_reasons"]
    before = _ledger(database, curator=True)
    _post(
        client, task, "admit", data=admit | {"license_name": approved_name}, status=409
    )
    assert _ledger(database, curator=True) == before
    _legacy_license(client, task, "CC0", "verified", "CC0")
    _post(client, task, "admit", data=admit)
    _legacy_license(client, task, name, status, approved_name)
    before = _ledger(database, curator=True)
    _post(client, task, "acquire", data=acquire, status=409)
    assert _load(client, task)["acquisition"]["blocked_reason"]
    assert _ledger(database, curator=True) == before
    _legacy_license(client, task, "CC0", "verified", "CC0")
    _post(client, task, "acquire", data=acquire)
    dispatcher = _dispatcher(client)
    assert dispatcher.run(uuid4())[0].status == "succeeded"
    _legacy_license(client, task, name, status, approved_name)
    before = _ledger(database, curator=True)
    with client.app.state.curator_tasks.sessions() as session:
        assert bridge_ready(session, 1) == []
    with pytest.raises(SubscriptionError) as denied:
        enqueue_discovered(client.app.state.acquisitions, UUID(task["id"]))
    assert denied.value.status == 409
    assert dispatcher.run(uuid4()) == []
    assert _ledger(database, curator=True) == before
    _legacy_license(client, task, "CC0", "verified", "CC0")
    assert dispatcher.run(uuid4())[0].status == "queued"
    assert dispatcher.run(uuid4())[0].status == "succeeded"
    version = _load(client, task)["acquisition"]["asset_version_id"]
    assert client.post(f"/api/v1/versions/{version}/publish").status_code == 200
    link = _load(client, task)["evidence_url"]
    assert client.get(link, headers=AUTH).status_code == 200
    _legacy_license(client, task, name, status, approved_name)
    denied_task = _load(client, task)
    assert denied_task["acquisition"]["phase"] == "quality_blocked"
    assert denied_task["result"] is denied_task["evidence_url"] is None
    assert client.get(link, headers=AUTH).status_code == 409


def test_investigation_compares_without_business_writes_and_expires(
    client, database, rights
):
    registered = client.post(
        "/api/v1/sources",
        json={
            "name": "Unverified business population estimates",
            "origin_url": "https://example.org/annual-survey",
            "approved_for_use": False,
        },
    )
    assert registered.status_code == 201, registered.text
    ledger = _ledger(database)
    task = _begin(client)
    alternatives = task["investigation"]["candidates"]
    assert task["status"] == "needs_authorization"
    assert task["acquisition"]["phase"] == "awaiting_admission"
    assert task["evidence_url"] is None and task["result"]["evidence"] == []
    assert len(alternatives) == 3
    assert (
        alternatives[0]["recommended"]
        and alternatives[0]["candidate_id"] == "bpe-2025-table"
    )
    assert alternatives[0]["license_name"] == "Open Government Licence v3.0"
    assert (
        alternatives[0]["coverage"]
        and alternatives[0]["freshness"]
        and alternatives[0]["cost"]
    )
    assert any(
        c["registered_source_id"] == registered.json()["id"]
        and c["license_status"] == "unverified"
        for c in alternatives
    )
    repeated = submit(client, requirements=_OFFICIAL, key=UUID(task["step_id"]))
    assert repeated.status_code == 200
    assert repeated.json()["investigation"] == task["investigation"]
    old = _admission(task)
    revised = _begin(client, {"month": "2026-08"}, task=task)
    assert revised["need"]["month"] == "2026-08"
    assert revised["investigation"]["proposal_sha256"] != old["proposal_sha256"]
    assert len(revised["turns"]) == 2
    _post(client, revised, "admit", data=old, status=409)
    external = _begin(client, {"purpose": "external"}, task=revised)
    assert external["status"] == "needs_authorization"
    assert external["investigation"] is external["acquisition"] is None
    _post(client, external, "admit", data=_admission(revised), status=409)
    reverted = _begin(client, {"month": None, "purpose": "internal"}, task=external)
    assert reverted["need"] == task["need"]
    _post(client, reverted, "admit", data=old, status=409)
    assert _ledger(database) == ledger


def test_partial_evidence_survives_investigation_until_acquire(
    client, database, rights
):
    _, asset = prepare(client, kind="table")
    version = _csv(client, asset, "existing", "name,value\nNorth,1\n")
    ledger = _ledger(database)
    task = _begin(client, _OFFICIAL | {"target": version["id"], "columns": ["missing"]})
    assert task["status"] == "partial" and task["evidence_url"]
    assert task["result"]["evidence"] and task["investigation"]
    assert _ledger(database) == ledger
    queued = _acquire(client, task)
    assert (
        queued["status"] == "processing"
        and queued["result"] is queued["evidence_url"] is None
    )


def test_permission_checks_and_portal_default(client, database, rights):
    configure, _ = rights
    task = _begin(client)
    acquire, admit = _action(task), _admission(task)
    unchanged = _ledger(database, curator=True)
    configure(explicit=False)
    _post(client, task, "admit", data=admit, status=403)
    _post(client, task, "acquire", data=acquire, status=403)
    assert _ledger(database, curator=True) == unchanged
    configure(acquire=False)
    _post(client, task, "admit", data=admit, headers=OTHER, status=404)
    configure(project="other-project")
    _post(client, task, "admit", data=admit, status=404)
    assert _ledger(database, curator=True) == unchanged
    configure(acquire=False)
    _post(client, task, "admit", data=admit)
    unchanged = _ledger(database, curator=True)
    _post(client, task, "acquire", data=acquire, status=403)
    assert _ledger(database, curator=True) == unchanged
    assert client.post("/api/v1/curator/session", headers=BROWSER).status_code == 204
    portal = _begin(client, headers=BROWSER)
    assert (
        _acquire(client, portal, headers=BROWSER)["acquisition"]["phase"]
        == "queued_check"
    )


def test_revoke_roll_back_replay_and_restart(client, database, rights):
    _, path = rights
    task = _begin(client)
    admit, acquire = _admission(task), _action(task)
    _post(client, task, "acquire", data=acquire, status=409)
    with ThreadPoolExecutor(max_workers=4) as pool:
        admissions = list(
            pool.map(lambda _: _post(client, task, "admit", data=admit), range(4))
        )
    source_id = admissions[0]["acquisition"]["admitted_source_id"]
    assert all(t["acquisition"]["admitted_source_id"] == source_id for t in admissions)
    assert admissions[0]["acquisition"]["phase"] == "source_admitted"
    assert [len(part) for part in _ledger(database)] == [1, 0, 0, 0, 0, 0, 0, 0, 0]
    _post(client, task, "admit", data=admit | {"license_name": "MIT"}, status=409)
    endpoint = f"/api/v1/sources/{source_id}/approval"
    assert client.patch(endpoint, json={"approved_for_use": False}).status_code == 200
    unchanged = _ledger(database, curator=True)
    _post(client, task, "acquire", data=acquire, status=409)
    assert _ledger(database, curator=True) == unchanged
    assert (
        client.patch(
            endpoint,
            json={
                "approved_for_use": True,
                "license_name": admit["license_name"],
            },
        ).status_code
        == 200
    )
    with ThreadPoolExecutor(max_workers=4) as pool:
        queued = list(
            pool.map(lambda _: _post(client, task, "acquire", data=acquire), range(4))
        )
    ids = {t["acquisition"]["check_id"] for t in queued}
    assert len(ids) == 1 and queued[0]["status"] == "processing"
    assert [len(part) for part in _ledger(database)] == [1, 1, 1, 1, 1, 0, 0, 0, 0]
    unchanged = _ledger(database, curator=True)
    with TestClient(
        create_app(
            Settings(
                database_url=database.url.render_as_string(hide_password=False),
                storage_root=client.app.state.catalog.blobs.root,
                curator_access_file=path,
            )
        ),
        base_url="http://127.0.0.1",
        client=("127.0.0.1", 50000),
    ) as restarted:
        latest = _load(restarted, task)
        assert latest["acquisition"]["check_id"] in ids
        assert latest["turns"] == queued[0]["turns"]
        assert [turn["action"] for turn in latest["turns"]] == [
            "message",
            "admit",
            "acquire",
        ]
        assert latest["remaining_turns"] == 11
        retried = _post(
            restarted, task, "acquire", data=acquire | {"step_id": str(uuid4())}
        )
        assert retried["acquisition"] == latest["acquisition"]
    assert _ledger(database, curator=True) == unchanged
    other_task = _begin(client)
    other_queue = _acquire(client, other_task)
    assert other_queue["acquisition"]["check_id"] in ids
    assert [len(part) for part in _ledger(database)] == [1, 1, 1, 1, 1, 0, 0, 0, 0]


def test_acquire_is_atomic_if_check_enqueue_fails(
    client, database, rights, monkeypatch
):
    task = _begin(client)
    _post(client, task, "admit", data=_admission(task))
    unchanged = _ledger(database, curator=True)
    subscriptions = client.app.state.subscriptions
    enqueue = subscriptions.create_check

    def fail(*args, **kwargs):
        enqueue(*args, **kwargs)
        raise SubscriptionError(409, "test transaction interrupted before commit")

    with monkeypatch.context() as patch:
        patch.setattr(subscriptions, "create_check", fail)
        _post(client, task, "acquire", data=_action(task), status=409)
    assert _ledger(database, curator=True) == unchanged
    assert _post(client, task, "acquire", data=_action(task))["acquisition"]["check_id"]


def test_explicit_hf_file_reuses_existing_source_and_pinned_subscription(
    client, database, rights, hf_origin
):
    source = client.post(
        "/api/v1/sources",
        json={
            "name": "Previously reviewed table",
            "origin_url": "https://huggingface.co/",
            "license_name": "cc0-1.0",
            "approved_for_use": True,
        },
    )
    assert source.status_code == 201, source.text
    source_id = source.json()["id"]
    subscription = client.post(
        "/api/v1/subscriptions",
        headers={"Idempotency-Key": "prior-hf"},
        json={
            "name": "Pinned existing table",
            "source_id": source_id,
            "new_asset_name": "Existing target",
            "target": {
                "kind": "huggingface",
                "repo_id": REPO,
                "path": FILE,
                "revision": SHA_ONE,
            },
        },
    )
    assert subscription.status_code == 201, subscription.text
    task = _begin(client, _HF)
    candidate = task["investigation"]["candidates"][0]
    assert candidate["registered_source_id"] == source_id
    assert (
        len(task["investigation"]["candidates"]) == 1 and len(hf_origin.requests) == 2
    )
    queued = _acquire(client, task)
    assert queued["acquisition"]["subscription_id"] == subscription.json()["id"]
    assert [len(part) for part in _ledger(database)][:4] == [1, 1, 1, 1]


def test_local_http_hf_full_lifecycle_and_fixed_delivery(
    client, database, rights, hf_origin
):
    ledger = _ledger(database)
    task = _begin(client, _HF)
    candidate = task["investigation"]["candidates"][0]
    assert candidate["target"]["revision"] == SHA_ONE
    assert candidate["license_name"] == "cc0-1.0"
    assert len(hf_origin.requests) == 2 and all(
        "/api/datasets/" in p for p in hf_origin.requests
    )
    assert _ledger(database) == ledger
    hf_origin.branch = SHA_TWO
    queued = _acquire(client, task)
    assert queued["acquisition"]["phase"] == "queued_check"
    dispatcher = _dispatcher(client)
    assert [(d.kind, d.status) for d in dispatcher.run(uuid4())] == [
        ("check", "succeeded")
    ]
    before_get = _ledger(database, curator=True)
    discovered = _load(client, task)
    assert discovered["acquisition"]["phase"] == "discovered"
    assert discovered["evidence_url"] is discovered["result"] is None
    assert _ledger(database, curator=True) == before_get
    assert [(d.kind, d.status) for d in dispatcher.run(uuid4())] == [
        ("curator", "queued")
    ]
    assert _load(client, task)["acquisition"]["phase"] == "acquiring"
    assert [(d.kind, d.status) for d in dispatcher.run(uuid4())] == [
        ("fetch", "succeeded")
    ]
    assert dispatcher.run(uuid4()) == []
    pending = _load(client, task)
    assert pending["acquisition"]["phase"] == "pending_quality_review"
    assert pending["result"] is pending["evidence_url"] is None
    version = pending["acquisition"]["asset_version_id"]
    released = client.post(f"/api/v1/versions/{version}/publish")
    assert released.status_code == 200, released.text
    completed = _load(client, task)
    assert (
        completed["status"] == "satisfied"
        and completed["acquisition"]["phase"] == "published_deliverable"
    )
    evidence = completed["result"]["evidence"][0]["result"]
    assert evidence["table"]["version_id"] == version
    assert evidence["table"]["input_sha256"] == hashlib.sha256(OLD_CONTENT).hexdigest()
    direct = client.post(
        f"/api/v1/knowledge/tables/{version}/query", json=evidence["scope"]
    )
    assert direct.json() == evidence
    link = completed["evidence_url"]
    download = client.get(link, headers=AUTH)
    assert download.json() == completed["result"]
    assert (
        download.headers["x-content-sha256"]
        == hashlib.sha256(download.content).hexdigest()
    )
    assert link.endswith(download.headers["x-content-sha256"])
    assert client.get(link.partition("?")[0], headers=AUTH).status_code == 409
    approval = f"/api/v1/sources/{queued['acquisition']['admitted_source_id']}/approval"
    assert client.patch(approval, json={"approved_for_use": False}).status_code == 200
    assert _load(client, task)["evidence_url"] is None
    assert client.get(link, headers=AUTH).status_code == 409
    assert (
        client.patch(
            approval, json={"approved_for_use": True, "license_name": "cc0-1.0"}
        ).status_code
        == 200
    )
    assert _load(client, task)["evidence_url"] == link
    blobs = client.app.state.catalog.blobs
    disk = blobs.verify(evidence["table"]["input_sha256"], len(OLD_CONTENT))
    disk.write_bytes(b"?" * len(OLD_CONTENT))
    assert _load(client, task)["acquisition"]["phase"] == "quality_blocked"
    assert client.get(link, headers=AUTH).status_code == 409
    disk.write_bytes(OLD_CONTENT)
    assert (
        client.post(
            f"/api/v1/versions/{version}/withdraw", json={"reason": "test withdrawal"}
        ).status_code
        == 200
    )
    assert _load(client, task)["acquisition"]["phase"] == "quality_blocked"
    assert client.get(link, headers=AUTH).status_code == 409


def test_cancel_stops_bridge_after_discovery_and_is_auditable(
    client, database, rights, hf_origin
):
    task = _acquire(client, _begin(client, _HF))
    dispatcher = _dispatcher(client)
    assert dispatcher.run(uuid4())[0].status == "succeeded"
    assert _load(client, task)["acquisition"]["phase"] == "discovered"
    cancelled = _post(client, task, f"cancel/{task['step_id']}")
    assert (
        cancelled["status"] == "cancelled" and cancelled["acquisition"]["cancelled_at"]
    )
    assert cancelled["turns"][-1]["action"] == "cancel" and cancelled["reason"]
    assert _post(client, task, f"cancel/{task['step_id']}") == cancelled
    unchanged = _ledger(database, curator=True)
    assert dispatcher.run(uuid4()) == []
    assert _load(client, task) == cancelled
    assert _ledger(database, curator=True) == unchanged
    assert len(unchanged[_LEDGER.index("acquisition_attempts")]) == 0


def test_check_failure_has_no_delivery(client, rights, hf_origin):
    task = _acquire(client, _begin(client, _HF))
    hf_origin.declared_size = huggingface.MAX_FILE_BYTES + 1
    dispatcher = _dispatcher(client)
    assert dispatcher.run(uuid4())[0].status == "failed"
    latest = _load(client, task)
    assert latest["acquisition"]["phase"] == "check_failed"
    assert latest["acquisition"]["blocked_reason"]
    assert latest["result"] is latest["evidence_url"] is None


def test_acquisition_failure_has_no_delivery(client, rights, hf_origin):
    task = _acquire(client, _begin(client, _HF))
    dispatcher = _dispatcher(client)
    assert dispatcher.run(uuid4())[0].status == "succeeded"
    assert dispatcher.run(uuid4())[0].status == "queued"
    sha256 = hashlib.sha256(OLD_CONTENT).hexdigest()
    client.app.state.catalog.blobs.verify(sha256, len(OLD_CONTENT)).unlink()
    assert dispatcher.run(uuid4())[0].status == "failed"
    latest = _load(client, task)
    assert latest["acquisition"]["phase"] == "acquisition_failed"
    assert latest["acquisition"]["acquisition_attempt_id"]
    assert latest["acquisition"]["blocked_reason"]
    assert latest["result"] is latest["evidence_url"] is None


def test_quarantined_official_snapshot_waits_for_derived_quality(
    client, rights, origin, monkeypatch
):
    origin.content = b"PK\x03\x04invalid and incomplete XLSX archive"
    origin.headers["Content-Type"] = (
        "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )
    task = _acquire(client, _begin(client))
    dispatcher = _dispatcher(client)
    for state in ("succeeded", "queued", "succeeded"):
        assert dispatcher.run(uuid4())[0].status == state
    pending = _load(client, task)
    assert pending["acquisition"]["phase"] == "pending_quality_review"
    assert "隔离" in pending["acquisition"]["status_detail"]
    assert pending["result"] is pending["evidence_url"] is None
    version = pending["acquisition"]["asset_version_id"]
    assert client.post(f"/api/v1/versions/{version}/publish").status_code == 409
    processing = client.app.state.processing
    monkeypatch.setattr(processing.tables, "identity", lambda: "a" * 64)

    def cannot_parse(*args):
        raise DocumentError("table_invalid", "XLSX 结构无法解析。")

    monkeypatch.setattr(processing.tables, "convert", cannot_parse)
    created = client.post(
        f"/api/v1/versions/{version}/processing-runs",
        headers={"Idempotency-Key": "invalid-workbook"},
        json={"processor_name": "xlsx-semantic", "config": {}},
    )
    assert created.status_code == 201, created.text
    run_id = created.json()["id"]
    assert processing.execute(UUID(run_id)).attempts[-1].status == "failed"
    latest = _load(client, task)
    assert latest["acquisition"]["phase"] == "quality_blocked"
    assert latest["acquisition"]["processing_run_id"] == run_id
    assert "无法解析" in latest["acquisition"]["blocked_reason"]
    assert latest["result"] is latest["evidence_url"] is None


def test_roboflow_metadata_candidate_pins_version_and_blocks_restricted_license(
    client,
    database,
    rights,
    monkeypatch,
):
    investigate = client.app.state.curator_tasks.investigation
    investigate.roboflow_key = "fixture-secret-key"
    license_name = "All rights reserved"
    calls = []

    def project(path, key, deadline):
        calls.append(path)
        assert key == "fixture-secret-key"
        return (
            200,
            {
                "project": {
                    "id": "workspace/boxes",
                    "type": "object-detection",
                    "license": license_name,
                },
                "versions": [
                    {"id": "workspace/boxes/1", "images": 5},
                    {"id": "workspace/boxes/2", "images": 8},
                ],
            },
            None,
        )

    monkeypatch.setattr(roboflow, "_api", project)
    before = _ledger(database)
    need = {
        "kind": "dataset",
        "purpose": "internal",
        "query": "annotated boxes https://universe.roboflow.com/workspace/boxes/dataset/1",
    }
    task = _begin(client, need)
    assert calls == ["/workspace/boxes"]
    candidate = task["investigation"]["candidates"][0]
    assert candidate["upstream_revision"] == "rf-version-1"
    assert candidate["license_status"] == "blocked" and candidate["blocking_reasons"]
    assert "上游加工快照" in candidate["quality_risks"][0]
    _post(
        client,
        task,
        "admit",
        data=_admission(task) | {"license_name": "MIT"},
        status=409,
    )
    assert _ledger(database) == before
    license_name = "cc0-1.0"
    acquisitions = client.app.state.acquisitions
    acquisitions.roboflow_key = "fixture-secret-key"
    acquisitions.subscriptions.roboflow_configured = True
    permitted = _acquire(client, _begin(client, need))
    dispatcher = _dispatcher(client)
    assert dispatcher.run(uuid4())[0].status == "succeeded"
    discovered = _load(client, permitted)["acquisition"]
    assert discovered["phase"] == "discovered"
    assert (
        acquisitions.get(UUID(discovered["acquisition_task_id"])).task.revision
        == "rf-version-1"
    )
    assert dispatcher.run(uuid4())[0].status == "queued"
    with database.connect() as connection:
        pinned = (
            connection.execute(
                text(
                    "SELECT a.revision FROM acquisition_tasks a "
                    "JOIN acquisition_attempts b ON b.task_id = a.id"
                )
            )
            .scalars()
            .all()
        )
    assert pinned == ["rf-version-1"]


def test_parent_agent_tool_call_chain(client, rights):
    async def plan(message, need):
        return NeedPlan(updates=DataNeed.model_validate(_OFFICIAL)), ModelUsage(
            model="fixture", elapsed_ms=1
        )

    client.app.state.curator_tasks.plan = plan

    async def run():
        transport = httpx.ASGITransport(app=client.app, client=("127.0.0.1", 50001))
        async with httpx.AsyncClient(
            transport=transport, base_url="http://127.0.0.1", headers=AUTH
        ) as api:
            task = await curator_tools.request_data(
                api, "business population estimates 内部使用", step_id=uuid4()
            )
            assert task.investigation and task.status == "needs_authorization"
            candidate = task.investigation.candidates[0]
            args = (
                api,
                task.id,
                candidate.candidate_id,
                task.investigation.proposal_sha256,
            )
            admitted = await curator_tools.admit_data_source(
                *args, candidate.license_name, step_id=uuid4()
            )
            assert (
                admitted.acquisition and admitted.acquisition.phase == "source_admitted"
            )
            queued = await curator_tools.submit_data_acquisition(*args, step_id=uuid4())
            assert queued.acquisition and queued.acquisition.phase == "queued_check"
            live = await curator_tools.get_data_task(api, task.id)
            assert live == queued
            stop = await curator_tools.cancel_data_task(api, task.id, queued.step_id)
            assert stop.status == "cancelled"

    asyncio.run(run())
    names = {tool["function"]["name"] for tool in curator_tools.FUNCTION_TOOLS}
    assert names == {
        "request_data",
        "get_data_task",
        "admit_data_source",
        "submit_data_acquisition",
        "cancel_data_task",
    }


@pytest.mark.parametrize("portal", [True, False], ids=["portal", "parent-request-data"])
def test_progress_followups_keep_authorized_work_and_fixed_download(
    client, database, rights, hf_origin, portal
):
    headers = BROWSER if portal else AUTH
    if portal:
        assert (
            client.post("/api/v1/curator/session", headers=headers).status_code == 204
        )
    task = _begin(client, _HF, headers=headers)
    text = "任务进度怎么样"

    def ask(client, key, message=text):
        if portal:
            response = submit(
                client, headers=headers, task=task, key=key, message=message
            )
            assert response.status_code == 200, response.text
            return response.json()

        async def run():
            transport = httpx.ASGITransport(app=client.app, client=("127.0.0.1", 50001))
            async with httpx.AsyncClient(
                transport=transport, base_url="http://127.0.0.1", headers=AUTH
            ) as api:
                response = await curator_tools.request_data(
                    api, message, step_id=key, task_id=UUID(task["id"])
                )
                return response.model_dump(mode="json")

        return asyncio.run(run())

    def progress(current, phase, message=text):
        key = uuid4()
        latest = ask(client, key, message)
        assert latest["step_id"] == current["step_id"]
        assert (
            latest["need"] == task["need"] and latest["acquisition"]["phase"] == phase
        )
        for field in ("admitted_source_id", "subscription_id", "check_id"):
            assert latest["acquisition"][field] == current["acquisition"][field]
        assert latest["remaining_turns"] == current["remaining_turns"] - 1
        assert latest["remaining_model_calls"] == current["remaining_model_calls"]
        turn = latest["turns"][-1]
        assert turn["text"] == message and turn["step_id"] == str(key)
        assert (
            turn["summary"] == latest["acquisition"]["status_detail"]
            and turn["status"] == phase
        )
        assert ask(client, key, message) == latest
        if phase != "published_deliverable":
            assert latest["evidence_url"] is None
        return latest

    progress(task, "awaiting_admission", "现在到哪一步了")
    admitted = _post(client, task, "admit", data=_admission(task), headers=headers)
    progress(admitted, "source_admitted", "状态怎么样")
    queued = _post(client, task, "acquire", data=_action(task), headers=headers)
    latest = progress(queued, "queued_check")
    dispatcher = _dispatcher(client)
    assert dispatcher.run(uuid4())[0].status == "succeeded"
    latest = progress(latest, "discovered")
    assert dispatcher.run(uuid4())[0].status == "queued"
    latest = progress(latest, "acquiring", "获取好了吗")
    assert dispatcher.run(uuid4())[0].status == "succeeded"
    pending = progress(latest, "pending_quality_review")
    assert pending["result"] is None
    version = pending["acquisition"]["asset_version_id"]
    assert client.post(f"/api/v1/versions/{version}/publish").status_code == 200
    published = _load(client, task, headers)
    url = published["evidence_url"]
    original = client.get(url, headers=headers)
    assert original.status_code == 200
    latest = progress(published, "published_deliverable")
    assert (
        latest["evidence_url"] == url
        and client.get(url, headers=headers).content == original.content
    )
    key = uuid4()
    with ThreadPoolExecutor(max_workers=3) as pool:
        replies = list(pool.map(lambda _: ask(client, key, "进度如何"), range(3)))
    assert {reply["step_id"] for reply in replies} == {queued["step_id"]}
    assert len(_ledger(database)[_LEDGER.index("acquisition_attempts")]) == 1
    _, access_path = rights
    with TestClient(
        create_app(
            Settings(
                database_url=database.url.render_as_string(hide_password=False),
                storage_root=client.app.state.catalog.blobs.root,
                curator_access_file=access_path,
            )
        ),
        base_url="http://127.0.0.1",
        client=("127.0.0.1", 50000),
    ) as restarted:
        restarted.cookies.update(client.cookies)
        resumed = ask(restarted, key, "进度如何")
        assert resumed["acquisition"] == latest["acquisition"]
        assert resumed["remaining_turns"] == latest["remaining_turns"] - 1
        assert resumed["remaining_model_calls"] == latest["remaining_model_calls"]
        assert sum(t["step_id"] == str(key) for t in resumed["turns"]) == 1
        assert (
            resumed["evidence_url"] == url
            and restarted.get(url, headers=headers).content == original.content
        )
    if portal:
        changed = submit(
            client, task=task, headers=headers, message="进度如何？改为 external 用途"
        ).json()
        changed = settled(client, changed, headers=headers)
        assert (
            changed["need"]["purpose"] == "external" and changed["acquisition"] is None
        )
    else:
        cancelled = _post(client, task, f"cancel/{latest['step_id']}", headers=headers)
        assert cancelled["status"] == "cancelled"
        stopped = ask(client, uuid4())
        assert (
            stopped["step_id"] == latest["step_id"] and stopped["status"] == "cancelled"
        )
        assert stopped["acquisition"]["check_id"] == queued["acquisition"]["check_id"]
    assert client.get(url, headers=headers).status_code == 409


def test_failed_or_unmodified_plan_preserves_acquisition_and_new_source_invalidates(
    client, rights, hf_origin
):
    service = client.app.state.curator_tasks
    task = _acquire(client, _begin(client, _HF))
    calls = []

    async def plan(message, previous):
        calls.append(message)
        if len(calls) == 1:
            raise ValueError("fixture parser failure")
        return NeedPlan(), ModelUsage(model="fixture", elapsed_ms=1)

    service.plan = plan
    for message, status in (
        ("帮忙看看这次处理的情况", "failed"),
        ("还有消息吗", "queued_check"),
    ):
        key = uuid4()
        latest = submit(client, task=task, key=key, message=message).json()
        assert (
            latest["acquisition"] == task["acquisition"]
            and latest["step_id"] == task["step_id"]
        )
        assert (
            latest["need"] == task["need"] and latest["turns"][-1]["status"] == status
        )
        assert latest["remaining_model_calls"] == task["remaining_model_calls"] - len(
            calls
        )
        assert submit(client, task=task, key=key, message=message).json() == latest
        assert (
            submit(client, task=task, key=key, message="状态怎么样").status_code == 409
        )
    source = "https://example.org/another-dataset"
    changed = settled(
        client, submit(client, task=task, message=f"改用新来源 {source}").json()
    )
    assert changed["step_id"] != task["step_id"] and changed["acquisition"] is None
    assert changed["need"]["query"] == source
    previous_turn = next(t for t in changed["turns"] if t["action"] == "acquire")
    assert task["acquisition"]["check_id"] in previous_turn["summary"]
    _post(client, changed, "acquire", data=_action(task), status=409)


def test_status_message_at_model_limit_charges_one_message(client, database, rights):
    task = _begin(client)
    service = client.app.state.curator_tasks
    service.max_model_calls, service.max_turns = 0, 2
    key = uuid4()
    response = submit(client, task=task, key=key, message="状态怎么样")
    assert response.status_code == 200
    latest = response.json()
    assert latest["remaining_turns"] == latest["remaining_model_calls"] == 0
    assert (
        latest["step_id"] == task["step_id"]
        and latest["acquisition"] == task["acquisition"]
    )
    before = _ledger(database, curator=True)
    assert submit(client, task=task, key=key, message="状态怎么样").json() == latest
    assert submit(client, task=task, message="现在到哪一步了").status_code == 429
    assert _ledger(database, curator=True) == before


def test_legacy_link_without_license_is_blocked_in_progress_and_scheduler(
    client, rights, hf_origin
):
    task = _acquire(client, _begin(client, _HF))
    assert _dispatcher(client).run(uuid4())[0].status == "succeeded"
    sessions = client.app.state.curator_tasks.sessions
    with sessions.begin() as session:
        row = session.get(CuratorTaskRecord, UUID(task["id"]))
        row.acquisition = {
            k: v for k, v in row.acquisition.items() if k != "license_name"
        }
    latest = _load(client, task)
    assert latest["acquisition"]["blocked_reason"] and latest["evidence_url"] is None
    with sessions() as session:
        assert bridge_ready(session, 1) == []
    _post(client, task, "acquire", data=_action(task), status=409)


def test_bridge_can_finish_while_month_change_is_being_parsed(
    client, rights, hf_origin
):
    task = _acquire(client, _begin(client, _HF))
    dispatcher = _dispatcher(client)
    assert dispatcher.run(uuid4())[0].status == "succeeded"
    entered, release = Event(), Event()
    calls = []

    async def plan(message, previous):
        calls.append(message)
        entered.set()
        assert await asyncio.to_thread(release.wait, 10)
        return NeedPlan(updates=DataNeed(month="2026-09")), ModelUsage(
            model="fixture", elapsed_ms=1
        )

    client.app.state.curator_tasks.plan = plan
    key, message = uuid4(), "改成九月的数据"
    with ThreadPoolExecutor(max_workers=1) as pool:
        running = pool.submit(submit, client, task=task, key=key, message=message)
        try:
            assert entered.wait(5)
            replay = submit(client, task=task, key=key, message=message).json()
            assert (
                replay["step_id"] == task["step_id"] and replay["need"] == task["need"]
            )
            assert replay["acquisition"]["check_id"] == task["acquisition"]["check_id"]
            assert (
                replay["acquisition"]["phase"] == "discovered"
                and replay["evidence_url"] is None
            )
            assert dispatcher.run(uuid4())[0].status == "queued"
        finally:
            release.set()
        response = running.result(timeout=10)
    assert calls == [message] and response.status_code == 200
    revised = settled(client, response.json())
    assert revised["step_id"] == str(key) and revised["need"]["month"] == "2026-09"
    assert revised["acquisition"]["phase"] == "awaiting_admission"
    assert (
        revised["investigation"]["proposal_sha256"]
        != task["investigation"]["proposal_sha256"]
    )
    assert revised["remaining_model_calls"] == task["remaining_model_calls"] - 1
    _post(client, revised, "admit", data=_admission(task), status=409)
    _post(client, revised, "acquire", data=_action(task), status=409)
