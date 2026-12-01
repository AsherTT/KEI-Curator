"""Roboflow API/worker snapshots, PostgreSQL, CAS and failure recovery."""

import hashlib
import io
import json
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, datetime, timedelta
from threading import Event
from uuid import UUID
from zipfile import ZipFile

import pytest
from sqlalchemy import func, select
from sqlalchemy.orm import Session
from test_catalog import image_bytes
from test_processing import worker_environment
from test_roboflow_http import IDENTITY, KEY, project
from test_subscriptions import (
    create_check,
    create_subscription,
    read_check,
    read_subscription,
    read_tasks,
    revoke,
)

from kei.acquisition import roboflow as rf
from kei.adapters.database import AcquisitionAttempt, AcquisitionTask, AssetVersion
from kei.modules.subscriptions import SubscriptionError
from kei.processing.annotations import AnnotationProcessor

FORMAT = {"kind": "roboflow", "workspace": "owner", "project": "boxes"}
ROOT = "/api/v1"


def sample_zip():
    archive = io.BytesIO()
    with ZipFile(archive, "w") as output:
        output.writestr("train/image.png", image_bytes())
        output.writestr(
            "train/_annotations.coco.json",
            json.dumps(
                {
                    "images": [
                        {"id": 1, "file_name": "image.png", "width": 3, "height": 2}
                    ],
                    "annotations": [],
                    "categories": [{"id": 1, "name": "parcel"}],
                }
            ),
        )
    return archive.getvalue()


@pytest.fixture
def staged(client, monkeypatch):
    service = client.app.state.acquisitions
    service.roboflow_key = KEY
    service.subscriptions.roboflow_configured = True
    content = sample_zip()
    calls = []
    observed = project(6, 4)

    def api(path, key, deadline, *, export=False):
        assert key == KEY
        calls.append((path, export))
        if not export:
            return 200, observed, None
        assert path.startswith(f"/{IDENTITY}/")
        identity, _, fmt = path[1:].rpartition("/")
        return (
            200,
            {"version": {"id": identity}, "export": {"format": fmt, "link": "ticket"}},
            None,
        )

    def download(link, key, output, deadline, limit):
        output.write_bytes(content)

    def inspect(self, path, format_, timeout_seconds):
        sha = hashlib.sha256(path.read_bytes()).hexdigest()
        manifest = json.dumps(
            {"source": {"sha256": sha, "bytes": len(path.read_bytes())}}
        ).encode()
        return manifest, {"train": 1}

    monkeypatch.setattr(rf, "_api", api)
    monkeypatch.setattr(rf, "_download", download)
    monkeypatch.setattr(AnnotationProcessor, "inspect_roboflow", inspect)
    return service, content, calls, observed


def bind(client, *, origin=f"https://universe.roboflow.com/{IDENTITY}", approved=True):
    source = client.post(
        ROOT + "/sources",
        json={
            "name": "Roboflow packages",
            "origin_url": origin,
            "license_name": "CC0-1.0",
            "approved_for_use": approved,
        },
    )
    assert source.status_code == 201, source.text
    source_id = source.json()["id"]
    asset = client.post(
        ROOT + "/assets",
        json={
            "name": "Packages",
            "kind": "image",
            "source_id": source_id,
        },
    )
    assert asset.status_code == 201, asset.text
    return source_id, asset.json()["id"]


def discover(client, service, **changes):
    source, asset = bind(client, **changes)
    subscription = create_subscription(client, source, asset, target=FORMAT)
    check = create_check(client, subscription["id"])
    result = service.check(UUID(check["id"]))
    task = result.observations[-1].acquisition_task_id if result.observations else None
    return source, asset, subscription, result, task


def request(client, task):
    return client.post(f"{ROOT}/acquisition-tasks/{task}/acquire")


def originals(database):
    with Session(database) as session:
        return session.scalar(select(func.count()).select_from(AssetVersion))


def test_discovery_tasks_and_acquisition_preserve_fixed_identity(
    client, database, staged
):
    service, source_bytes, calls, observed = staged
    source, asset, sub, first, task = discover(client, service)
    assert sub["connector_status"] == "ready"
    assert first.status == "succeeded"
    assert {o.revision for o in first.observations} == {"rf-version-4", "rf-version-6"}
    assert all(o.snapshot_status == "pending" for o in first.observations)
    assert calls == [(f"/{IDENTITY}", False)]
    assert originals(database) == 0

    # v2 appears after v4 and v6 have been seen. The maximum version does not move.
    observed["versions"] = project(2, 6, 4)["versions"]
    later = create_check(client, sub["id"], "check-later")
    next_check = service.check(UUID(later["id"]))
    assert next_check.outcome == "changed"
    assert len(next_check.observations) == 3
    existing = {item["revision"]: item for item in read_tasks(client, sub["id"])}
    assert {str(o.acquisition_task_id) for o in first.observations} <= {
        item["id"] for item in existing.values()
    }
    repeated = create_check(client, sub["id"], "check-repeat")
    assert service.check(UUID(repeated["id"])).outcome == "unchanged"
    assert len(read_tasks(client, sub["id"])) == 3

    yolo = create_subscription(
        client, source, asset, key="yolo", target={**FORMAT, "format": "yolov5"}
    )
    yolo_check = create_check(client, yolo["id"])
    result = service.check(UUID(yolo_check["id"]))
    assert {o.representation for o in result.observations} == {"yolov5pytorch"}
    assert {str(o.acquisition_task_id) for o in result.observations}.isdisjoint(
        {item["id"] for item in existing.values()}
    )

    first_request = request(client, task)
    assert first_request.status_code < 300
    queued = request(client, task).json()
    assert queued == first_request.json()
    assert not any(export for _, export in calls)
    done = service.execute(task)
    assert done.status == "succeeded"
    assert service.execute(task) == done
    assert request(client, task).json()["status"] == "succeeded"
    assert originals(database) == 1
    stored = done.task.snapshot.package
    assert done.task.snapshot_status == "available"
    assert stored.content_sha256 == hashlib.sha256(source_bytes).hexdigest()
    assert (
        service.catalog.blobs.verify(
            stored.content_sha256, stored.byte_size
        ).read_bytes()
        == source_bytes
    )
    assert service.catalog.blobs.verify(
        stored.manifest_sha256, stored.manifest_byte_size
    ).is_file()
    v = client.get(f"{ROOT}/versions/{done.attempts[-1].asset_version_id}").json()
    assert v["status"] == "quarantined"
    assert v["upstream_version"] == f"{done.task.revision}:coco"
    assert read_check(client, str(first.id)) == first.model_dump(mode="json")
    assert not service._roboflow_stage(task).exists()
    assert KEY not in done.model_dump_json()
    assert KEY not in first.model_dump_json()


@pytest.mark.parametrize("bad", ["too_many", "bad_identity", "duplicate"])
def test_check_failure_is_atomic(client, database, staged, bad):
    service, _, _, observed = staged
    _, _, sub, first, _ = discover(client, service)
    old_tasks = read_tasks(client, sub["id"])
    new = create_check(client, sub["id"], "new")
    observed["versions"] = {
        "too_many": project(*range(1, 102))["versions"],
        "bad_identity": [{"id": "another/project/6", "images": 8}],
        "duplicate": project(4, 4)["versions"],
    }[bad]
    result = service.check(UUID(new["id"]))
    assert result.status == "failed" and not result.observations
    assert read_subscription(client, sub["id"])["checkpoint_revision"] == 1
    assert read_tasks(client, sub["id"]) == old_tasks
    assert read_check(client, str(first.id)) == first.model_dump(mode="json")


def test_secret_and_crossover_snapshot_shapes_are_rejected(client, database, staged):
    service, _, _, _ = staged
    source, asset, sub, first, task_id = discover(client, service)
    invalid = client.post(
        ROOT + "/subscriptions",
        headers={"Idempotency-Key": "secret"},
        json={
            "name": "Invalid",
            "source_id": source,
            "asset_id": asset,
            "target": {**FORMAT, "api_key": KEY, KEY: "unknown-field"},
        },
    )
    assert invalid.status_code == 422 and KEY not in invalid.text
    with Session(database) as session, session.begin():
        task = session.get(AcquisitionTask, task_id)
        task.snapshot = {**task.snapshot, "download_url": KEY}
    response = client.get(f"{ROOT}/acquisition-tasks/{task_id}")
    assert response.status_code == 200 and KEY not in response.text
    assert response.json()["task"]["snapshot_status"] == "invalid"
    assert request(client, task_id).status_code == 409
    assert all(
        o["snapshot_status"] == "pending"
        for o in read_check(client, str(first.id))["observations"]
    )


def test_revoked_or_wrong_source_is_never_queried(client, staged):
    service, _, calls, _ = staged
    _, _, sub, result, task = discover(
        client, service, origin="https://universe.roboflow.com/other/boxes"
    )
    assert sub["connector_status"] == "not_connected"
    assert result.attempts[-1].error_code == "source_not_allowed" and task is None
    source, asset = bind(client, approved=False)
    denied = client.post(
        ROOT + "/subscriptions",
        headers={"Idempotency-Key": "not-allowed"},
        json={
            "name": "Denied",
            "source_id": source,
            "asset_id": asset,
            "target": FORMAT,
        },
    )
    assert denied.status_code == 403
    assert not calls


def test_only_one_worker_and_request_reuses_running_attempt(
    client, database, staged, monkeypatch
):
    service, _, calls, _ = staged
    _, _, _, _, task = discover(client, service)
    assert request(client, task).status_code < 300
    capture = Event()
    resume = Event()
    fake = rf._download

    def pause(*args):
        capture.set()
        assert resume.wait(5)
        fake(*args)

    monkeypatch.setattr(rf, "_download", pause)
    with ThreadPoolExecutor(max_workers=1) as workers:
        done = workers.submit(service.execute, task)
        try:
            assert capture.wait(5)
            with pytest.raises(SubscriptionError) as busy:
                service.execute(task)
            assert busy.value.status == 409
            with pytest.raises(SubscriptionError):
                service.recover(task)
            running = request(client, task).json()
            assert running["status"] == "running" and len(running["attempts"]) == 1
        finally:
            resume.set()
        assert done.result(timeout=5).status == "succeeded"
    assert originals(database) == 1
    assert sum(export for _, export in calls) == 1


def test_rate_limit_survives_recover_and_manual_request(
    client, database, staged, monkeypatch
):
    service, _, _, _ = staged
    _, _, _, _, task = discover(client, service)
    assert request(client, task).status_code < 300
    resume_at = datetime.now(UTC) + timedelta(minutes=3)

    def limited(*args, **kwargs):
        raise rf.RoboflowError("rate_limited", resume_at)

    monkeypatch.setattr(rf, "_api", limited)
    failed = service.execute(task)
    assert failed.attempts[-1].roboflow_export_state.retry_not_before == resume_at
    assert failed.attempts[-1].error_code == "rate_limited"
    assert request(client, task).status_code == 429
    with Session(database) as session, session.begin():
        attempt = session.get(AcquisitionAttempt, failed.attempts[-1].id)
        attempt.status = "running"
    assert service.recover(task).status == "interrupted"
    assert request(client, task).status_code == 429
    with Session(database) as session, session.begin():
        attempt = session.get(AcquisitionAttempt, failed.attempts[-1].id)
        attempt.roboflow_export_state = {
            **attempt.roboflow_export_state,
            "retry_not_before": (datetime.now(UTC) - timedelta(seconds=1)).isoformat(),
        }
    assert request(client, task).json()["attempts"][-1]["number"] == 2


def test_actual_worker_exit_leaves_only_recoverable_staging(
    client, database, staged, tmp_path
):
    service, _, _, _ = staged
    _, _, _, _, task = discover(client, service)
    assert request(client, task).status_code < 300
    code = """
import os
from kei.acquisition import roboflow
from kei.acquisition.worker import main
def interrupted(snapshot, key, folder, limit, state, record):
    (folder / "demonstration-partial.zip").write_bytes(b"partial")
    os._exit(73)
roboflow.fetch_export = interrupted
main()
"""
    env = worker_environment(database, service.catalog.blobs, tmp_path)
    env["KEI_ROBOFLOW_API_KEY"] = KEY
    process = subprocess.run(
        [sys.executable, "-B", "-c", code, "fetch", str(task)],
        env=env,
        capture_output=True,
        timeout=20,
        check=False,
    )
    assert process.returncode == 73, process.stderr.decode(errors="replace")
    assert service.get(task).task.snapshot_status == "pending"
    assert service.get(task).status == "running"
    assert service._roboflow_stage(task).is_dir()
    assert service.recover(task).status == "interrupted"
    assert not service._roboflow_stage(task).exists() and originals(database) == 0
    assert request(client, task).json()["attempts"][-1]["number"] == 2
    assert service.execute(task).status == "succeeded"


@pytest.mark.parametrize("after_commit", [False, True])
def test_interruption_near_import_reuses_only_the_registered_cas(
    client, database, staged, monkeypatch, after_commit
):
    service, _, calls, _ = staged
    _, _, _, _, task = discover(client, service)
    assert request(client, task).status_code < 300
    previous = service.catalog.import_version

    def stop(*args, **kwargs):
        if after_commit:
            previous(*args, **kwargs)
        raise SystemExit(73)

    monkeypatch.setattr(service.catalog, "import_version", stop)
    with pytest.raises(SystemExit):
        service.execute(task)
    pinned = service.get(task).task.snapshot
    assert pinned.package is not None
    assert originals(database) == int(after_commit)
    service.recover(task)
    monkeypatch.setattr(service.catalog, "import_version", previous)
    assert request(client, task).status_code < 300
    assert service.execute(task).task.snapshot == pinned
    assert sum(export for _, export in calls) == 1
    assert originals(database) == 1


def test_exit_after_cas_before_database_does_not_guess_the_snapshot(
    client, database, staged, monkeypatch
):
    service, _, calls, _ = staged
    _, _, _, _, task = discover(client, service)
    assert request(client, task).status_code < 300
    write = service.catalog.blobs.write
    count = 0

    def stop(data):
        nonlocal count
        sha = write(data)
        count += 1
        if count == 2:
            raise SystemExit(73)
        return sha

    monkeypatch.setattr(service.catalog.blobs, "write", stop)
    with pytest.raises(SystemExit):
        service.execute(task)
    assert service.get(task).task.snapshot_status == "pending"
    assert originals(database) == 0
    service.recover(task)
    monkeypatch.setattr(service.catalog.blobs, "write", write)
    assert request(client, task).status_code < 300
    assert service.execute(task).status == "succeeded"
    assert sum(export for _, export in calls) == 2 and originals(database) == 1


@pytest.mark.parametrize("corrupt", ["package_missing", "manifest_damaged"])
def test_missing_or_corrupt_pinned_content_does_not_reexport(
    client, database, staged, monkeypatch, corrupt
):
    service, _, calls, _ = staged
    _, _, _, _, task = discover(client, service)
    assert request(client, task).status_code < 300
    previous = service.catalog.import_version

    def stop(*args, **kwargs):
        raise SystemExit(73)

    monkeypatch.setattr(service.catalog, "import_version", stop)
    with pytest.raises(SystemExit):
        service.execute(task)
    snap = service.get(task).task.snapshot
    if corrupt == "package_missing":
        service.catalog.blobs.path_for(snap.package.content_sha256).unlink()
    else:
        service.catalog.blobs.path_for(snap.package.manifest_sha256).write_bytes(
            b"damaged"
        )
    service.recover(task)
    monkeypatch.setattr(service.catalog, "import_version", previous)
    assert request(client, task).status_code < 300
    failed = service.execute(task)
    assert failed.task.snapshot == snap
    assert failed.attempts[-1].error_code == "snapshot_unavailable"
    assert sum(export for _, export in calls) == 1
    assert originals(database) == 0


@pytest.mark.parametrize(
    "revocation", ["before_claim", "during_download", "before_import"]
)
def test_license_is_rechecked_before_registering_and_importing(
    client, database, staged, monkeypatch, revocation
):
    service, _, calls, _ = staged
    source, _, _, _, task = discover(client, service)
    assert request(client, task).status_code < 300
    if revocation == "before_claim":
        revoke(client, source)
    elif revocation == "during_download":
        download = rf._download

        def deny(*args):
            download(*args)
            revoke(client, source)

        monkeypatch.setattr(rf, "_download", deny)
    else:
        import_version = service.catalog.import_version

        def deny(*args, **kwargs):
            revoke(client, source)
            return import_version(*args, **kwargs)

        monkeypatch.setattr(service.catalog, "import_version", deny)
    failed = service.execute(task)
    assert failed.attempts[-1].error_code == "source_not_allowed"
    assert failed.task.snapshot_status == (
        "available" if revocation == "before_import" else "pending"
    )
    assert originals(database) == 0 and not service._roboflow_stage(task).exists()
    assert request(client, task).status_code == 403
    assert sum(export for _, export in calls) == int(revocation != "before_claim")
