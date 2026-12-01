"""Dispatch uses the existing protected check, fixed acquisition and recovery APIs."""

from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, datetime, timedelta
from email.utils import format_datetime
from threading import Event
from uuid import UUID, uuid4

import pytest
from sqlalchemy import select, text
from sqlalchemy.exc import DBAPIError
from sqlalchemy.orm import Session
from test_official_acquisition import counts, origin, request_acquisition
from test_roboflow_acquisition import FORMAT, bind, staged
from test_subscriptions import (
    create_check,
    create_subscription,
    read_check,
    read_tasks,
    revoke,
)

from kei.acquisition import backoff, official
from kei.acquisition.scheduler import AcquisitionDispatcher
from kei.adapters.database import Source, SubscriptionCheckAttempt
from kei.modules import acquisition, subscriptions
from kei.modules.subscriptions import SubscriptionError

__all__ = ["origin", "staged"]
MORNING = datetime(2026, 11, 22, 1, 0, tzinfo=UTC)
RESOURCE = "bpe-2025-summary"


@pytest.fixture
def clock(monkeypatch):
    moment = [MORNING]

    def now():
        return moment[0]

    for module in (backoff, acquisition, subscriptions):
        monkeypatch.setattr(module, "utc_now", now)
    return moment


def jobs(client, *, schedule="manual", source=None):
    if source is None:
        source_reply = client.post(
            "/api/v1/sources",
            json={
                "name": "Schedule fixture",
                "origin_url": official.RESOURCES[RESOURCE].origin_url,
                "license_name": "Open Government Licence v3.0",
                "approved_for_use": True,
            },
        )
        assert source_reply.status_code == 201, source_reply.text
        source = source_reply.json()["id"]
    asset = client.post(
        "/api/v1/assets",
        json={
            "name": "Scheduled original",
            "source_id": source,
            "kind": "text",
        },
    )
    assert asset.status_code == 201, asset.text
    subscription = create_subscription(
        client,
        source,
        asset.json()["id"],
        key=str(uuid4()),
        schedule=schedule,
        target={"kind": "official_http", "resource": RESOURCE},
    )
    return source, subscription["id"]


def dispatcher(client):
    return AcquisitionDispatcher(client.app.state.acquisitions)


def checks(client, subscription_id):
    response = client.get(f"/api/v1/subscriptions/{subscription_id}/checks")
    assert response.status_code == 200, response.text
    return response.json()


def test_workbench_reads_latest_attempts_and_filters_actual_catalog(
    client, origin, clock
):
    source, subscription = jobs(client)
    _, other = jobs(client)
    resource_options = client.get("/api/v1/subscriptions/options")
    assert resource_options.status_code == 200
    assert resource_options.json() == {
        "official_resources": [
            {
                "key": resource.key,
                "origin_url": resource.origin_url,
                "filename": resource.filename,
                "asset_kind": resource.asset_kind,
            }
            for resource in official.RESOURCES.values()
        ],
        "roboflow_configured": False,
    }
    sub = client.get(f"/api/v1/subscriptions/{subscription}").json()
    assert sub["source_name"] == "Schedule fixture"
    assert sub["asset_name"] == "Scheduled original"
    catalog = client.get(
        "/api/v1/catalog/assets",
        params={"asset_id": sub["asset_id"], "source_id": source},
    ).json()
    assert (
        catalog["total"] == 1 and catalog["items"][0]["asset"]["id"] == sub["asset_id"]
    )
    assert (
        client.get("/api/v1/catalog/assets", params={"asset_id": str(uuid4())}).json()[
            "total"
        ]
        == 0
    )

    create_check(client, subscription)
    create_check(client, other)
    assert len(dispatcher(client).run(uuid4(), now=clock[0])) == 2
    task = read_tasks(client, subscription)[0]
    first = client.get("/api/v1/acquisition-tasks", params={"limit": 1}).json()
    second = client.get(
        "/api/v1/acquisition-tasks", params={"limit": 1, "offset": 1}
    ).json()
    assert len(first) == len(second) == 1 and first[0]["id"] != second[0]["id"]
    params = {"subscription_id": subscription}
    (row,) = client.get("/api/v1/acquisition-tasks", params=params).json()
    assert (row["id"], row["revision"], row["status"], row["attempt_number"]) == (
        task["id"],
        task["revision"],
        "not_requested",
        0,
    )
    assert counts(client.app.state.acquisitions.engine) == (0, 0)
    request_acquisition(client, task["id"])
    (row,) = client.get("/api/v1/acquisition-tasks", params=params).json()
    assert (row["id"], row["status"], row["attempt_number"]) == (
        task["id"],
        "queued",
        1,
    )
    assert (
        len(client.get(f"/api/v1/acquisition-tasks/{task['id']}").json()["attempts"])
        == 1
    )


def test_daily_shanghai_window_idempotency_and_manual_work_while_paused(
    client, origin, clock
):
    _, daily = jobs(client, schedule="daily")
    _, paused = jobs(client, schedule="daily")
    _, manual = jobs(client)
    assert (
        client.patch(
            f"/api/v1/subscriptions/{paused}", json={"enabled": False}
        ).status_code
        == 200
    )
    manual_check = create_check(client, paused)
    work = dispatcher(client)
    clock[0] = MORNING - timedelta(minutes=1)
    assert work.run(uuid4(), now=clock[0])[0].identity == UUID(manual_check["id"])
    assert len(origin.requests) == 1
    assert not work.run(uuid4(), now=clock[0])

    clock[0] = MORNING
    run = uuid4()
    assert len(work.run(run, now=clock[0])) == 1
    saved = checks(client, daily)[0]
    assert saved["status"] == "succeeded"
    assert saved["attempts"][0]["scheduler_run_id"] == str(run)
    assert (
        client.get(f"/api/v1/subscriptions/{daily}").json()["checkpoint_revision"] == 1
    )
    assert not work.run(uuid4(), now=clock[0])
    assert len(checks(client, paused)) == 1 and not checks(client, manual)
    rejected = client.post(
        f"/api/v1/subscriptions/{daily}/checks",
        headers={"Idempotency-Key": "daily/2026-11-22"},
    )
    assert rejected.status_code == 422

    clock[0] += timedelta(days=3, hours=1)
    assert len(work.run(uuid4(), now=clock[0])) == 1
    assert len(checks(client, daily)) == 2 and len(origin.requests) == 3
    assert len(read_tasks(client, daily)) == 1


def test_dispatch_bound_and_pausing_rechecks_before_enqueue(client, origin, clock):
    subscriptions_ = [jobs(client, schedule="daily")[1] for _ in range(6)]
    work = dispatcher(client)
    assert len(work.run(uuid4(), now=clock[0])) == 4
    assert len(origin.requests) == 4
    assert len(work.run(uuid4(), now=clock[0])) == 2
    assert all(len(checks(client, sub)) == 1 for sub in subscriptions_)
    _, paused = jobs(client, schedule="daily")
    client.patch(f"/api/v1/subscriptions/{paused}", json={"enabled": False})
    with pytest.raises(SubscriptionError) as rejected:
        work.subscriptions.create_daily_check(UUID(paused), clock[0].date())
    assert rejected.value.status == 409


def test_retry_after_defers_other_checks_of_the_same_source(
    client, database, origin, clock
):
    source, first = jobs(client)
    _, second = jobs(client, source=source)
    first_check, second_check = (
        create_check(client, sub)["id"] for sub in (first, second)
    )
    clock[0] = datetime.now(UTC).replace(microsecond=0)
    deadline = clock[0] + timedelta(minutes=3)
    # The network parser preserves the future timestamp from a real loopback response.
    origin.status = 429
    origin.headers["Retry-After"] = format_datetime(deadline, usegmt=True)
    work = dispatcher(client)
    work.run(uuid4(), now=clock[0])
    with Session(database) as session:
        assert (
            session.get(Source, UUID(source)).acquisition_retry_not_before == deadline
        )
    assert len(origin.requests) == 1
    assert (
        read_check(client, first_check)["attempts"][0]["error_code"] == "rate_limited"
    )
    assert read_check(client, second_check)["status"] == "queued"
    clock[0] = deadline - timedelta(seconds=1)
    assert not work.run(uuid4(), now=clock[0])
    assert len(origin.requests) == 1
    clock[0] = deadline
    origin.status = 200
    assert len(work.run(uuid4(), now=clock[0])) == 2
    assert len(origin.requests) == 3
    assert len(read_check(client, first_check)["attempts"]) == 2
    assert read_check(client, second_check)["status"] == "succeeded"


def test_transient_retries_are_bounded_and_revoke_stops_new_network_calls(
    client, origin, clock
):
    source, sub = jobs(client)
    action = create_check(client, sub)["id"]
    origin.status = 503
    work = dispatcher(client)
    for n in range(4):
        clock[0] = MORNING + timedelta(minutes=n)
        work.run(uuid4(), now=clock[0])
    record = read_check(client, action)
    assert len(origin.requests) == 3 and len(record["attempts"]) == 3
    assert record["checkpoint_revision"] == 0

    renewed = create_check(client, sub, key="after-retries")["id"]
    revoke(client, source)
    work.run(uuid4(), now=clock[0])
    assert len(origin.requests) == 3
    assert (
        read_check(client, renewed)["attempts"][0]["error_code"] == "source_not_allowed"
    )


def test_running_dispatch_excludes_a_second_scheduler(client, origin, clock):
    _, sub = jobs(client)
    action = create_check(client, sub)["id"]
    active, release = Event(), Event()

    def received():
        active.set()
        assert release.wait(5)

    origin.on_request = received
    work = dispatcher(client)
    with ThreadPoolExecutor(max_workers=1) as executor:
        run = executor.submit(work.run, uuid4(), now=clock[0])
        try:
            assert active.wait(5)
            assert not work.run(uuid4(), now=clock[0])
        finally:
            release.set()
        assert run.result(timeout=8)[0].status == "succeeded"
    assert len(read_check(client, action)["attempts"]) == len(origin.requests) == 1


def test_check_interrupt_keeps_checkpoint_and_recovers_with_distinct_run_ids(
    client, database, monkeypatch, origin, clock
):
    _, sub = jobs(client)
    action = create_check(client, sub)["id"]
    work = dispatcher(client)
    original = official.fetch

    def interrupt(*args):
        raise KeyboardInterrupt

    first = uuid4()
    with monkeypatch.context() as patch:
        patch.setattr(official, "fetch", interrupt)
        with pytest.raises(KeyboardInterrupt):
            work.run(first, now=clock[0])
    with Session(database) as session:
        record = session.scalar(
            select(SubscriptionCheckAttempt).where(
                SubscriptionCheckAttempt.check_id == UUID(action)
            )
        )
        assert record.status == "running" and record.scheduler_run_id == first
    assert official.fetch is original
    assert work.run(uuid4(), now=clock[0])[0].status == "interrupted"
    clock[0] += timedelta(minutes=1)
    resumed = uuid4()
    assert work.run(resumed, now=clock[0])[0].status == "succeeded"
    record = read_check(client, action)
    assert [row["scheduler_run_id"] for row in record["attempts"]] == [
        str(first),
        str(resumed),
    ]
    assert record["checkpoint_revision"] == 0 and len(origin.requests) == 1


def test_fetch_cannot_commit_after_its_postgresql_lease_connection_is_terminated(
    client, database, monkeypatch, origin, clock
):
    _, sub = jobs(client)
    create_check(client, sub)
    work = dispatcher(client)
    work.run(uuid4(), now=clock[0])
    task = read_tasks(client, sub)[0]
    request_acquisition(client, task["id"])
    catalog = work.acquisitions.catalog
    original = catalog.import_version

    def lose_connection(*args, **kwargs):
        connection = kwargs["connection"]
        pid = connection.scalar(text("SELECT pg_backend_pid()"))
        connection.commit()
        with database.begin() as other:
            assert other.scalar(text("SELECT pg_terminate_backend(:pid)"), {"pid": pid})
        return original(*args, **kwargs)

    with monkeypatch.context() as patch:
        patch.setattr(catalog, "import_version", lose_connection)
        with pytest.raises(DBAPIError):
            work.run(uuid4(), now=clock[0])
    assert counts(database) == (0, 0)
    assert work.run(uuid4(), now=clock[0])[0].status == "interrupted"
    clock[0] += timedelta(minutes=1)
    assert work.run(uuid4(), now=clock[0])[0].status == "succeeded"
    assert counts(database) == (1, 0)
    assert not work.run(uuid4(), now=clock[0]) and len(origin.requests) == 1


def test_roboflow_discovery_only_and_executing_explicit_export(
    client, database, staged
):
    acquisitions, _, calls, _ = staged
    source, asset = bind(client)
    subs = create_subscription(client, source, asset, target=FORMAT, schedule="daily")
    work = AcquisitionDispatcher(acquisitions)
    assert work.run(uuid4(), now=MORNING)[0].status == "succeeded"
    tasks = read_tasks(client, subs["id"])
    assert len(tasks) == 2 and counts(database) == (0, 0)
    assert not work.run(uuid4(), now=MORNING)
    assert all(not export for _, export in calls)
    request_acquisition(client, tasks[0]["id"])
    run = uuid4()
    assert work.run(run, now=MORNING)[0].status == "succeeded"
    latest = acquisitions.get(UUID(tasks[0]["id"])).attempts[-1]
    assert latest.scheduler_run_id == run and counts(database) == (1, 0)
    assert sum(export for _, export in calls) == 1
