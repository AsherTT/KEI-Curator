"""真实HTTP应用→测试PostgreSQL→新CLI→标注检查→CAS；区分质量与执行失败。"""

import hashlib
import json
import os
import subprocess
import sys
from pathlib import Path
from uuid import uuid4

from fastapi.testclient import TestClient
from sqlalchemy import create_engine, text
from sqlalchemy.engine import make_url

from kei.bootstrap import create_app
from kei.settings import Settings

EVIDENCE = Path("E:/Codex存储/KEICurator-audits/M3.4/evidence/pipeline")
SAMPLES = Path("E:/Codex存储/KEICurator-data/samples/m3-4")
BACKEND = Path(__file__).resolve().parents[1]
CONFIG = {
    "format": "coco",
    "coco_splits": {
        "train": {"annotations": "annotations/train.json", "images": "images/train"},
        "valid": {"annotations": "annotations/valid.json", "images": "images/valid"},
    },
}


def execute(run_id, url, storage, label):
    env = os.environ.copy()
    env.update(
        KEI_DATABASE_URL=url,
        KEI_STORAGE_ROOT=str(storage),
        PYTHONPATH=str(BACKEND / "src"),
        PYTHONDONTWRITEBYTECODE="1",
        PYTHONUTF8="1",
        TEMP="E:/Codex存储/工具缓存/KEICurator/tmp",
        TMP="E:/Codex存储/工具缓存/KEICurator/tmp",
    )
    result = subprocess.run(
        [sys.executable, "-m", "kei.processing.worker", "run", run_id],
        cwd=BACKEND,
        env=env,
        capture_output=True,
        text=True,
        encoding="utf-8",
        timeout=140,
        check=False,
    )
    (EVIDENCE / f"{label}-cli.log").write_text(
        result.stdout + result.stderr, encoding="utf-8"
    )
    return result.returncode


def main():
    url = os.environ["KEI_TEST_DATABASE_URL"]
    assert make_url(url).database == "kei_curator_test"
    assert Path(os.environ["TEMP"]).resolve().is_relative_to(Path("E:/Codex存储"))
    EVIDENCE.mkdir(parents=True, exist_ok=True)
    storage = EVIDENCE / "objects"
    engine = create_engine(url, hide_parameters=True)
    with engine.connect() as connection:
        before = connection.scalar(text("SELECT count(*) FROM publication_events"))
    app = create_app(Settings(database_url=url, storage_root=storage))
    results = []
    with TestClient(
        app, base_url="http://127.0.0.1", client=("127.0.0.1", 51000)
    ) as client:
        response = client.post(
            "/api/v1/sources",
            json={
                "name": "M3.4原创-" + uuid4().hex,
                "license_name": "CC0-1.0",
                "approved_for_use": True,
            },
        )
        assert response.status_code == 201, response.text
        source = response.json()
        response = client.post(
            "/api/v1/assets",
            json={
                "source_id": source["id"],
                "name": "M3.4标注加工链路",
                "kind": "image",
            },
        )
        assert response.status_code == 201, response.text
        asset = response.json()
        for label, filename, status, validation in [
            ("valid", "coco-truth.zip", "succeeded", "passed"),
            ("quality-failed", "coco-bad-reference.zip", "succeeded", "failed"),
            ("execution-failed", "damaged.zip", "failed", None),
        ]:
            content = (SAMPLES / filename).read_bytes()
            response = client.post(
                f"/api/v1/assets/{asset['id']}/versions?filename={filename}",
                headers={
                    "Idempotency-Key": uuid4().hex,
                    "Content-Type": "application/octet-stream",
                },
                content=content,
            )
            assert response.status_code == 201, response.text
            version = response.json()
            assert (
                version["status"] == "quarantined" and not version["download_allowed"]
            )
            key = uuid4().hex
            path = f"/api/v1/versions/{version['id']}/processing-runs"
            request = {"processor_name": "detection-package", "config": CONFIG}
            response = client.post(path, headers={"Idempotency-Key": key}, json=request)
            assert response.status_code == 201, response.text
            queued = response.json()
            assert (
                queued["status"] == "queued" and not queued["attempts"][0]["artifacts"]
            )
            assert queued["model_name"] is None and queued["model_revision"] is None
            assert len(queued["config"]["runtime_sha256"]) == 64
            same = client.post(path, headers={"Idempotency-Key": key}, json=request)
            assert same.status_code == 201 and same.json()["id"] == queued["id"]
            rc = execute(queued["id"], url, storage, label)
            observed = client.get(f"/api/v1/processing-runs/{queued['id']}").json()
            assert observed["status"] == status, observed
            attempt = observed["attempts"][0]
            if validation is not None:
                assert rc == 0 and len(attempt["artifacts"]) == 2
                assert attempt["quality_report"]["validation_status"] == validation
                assert attempt["quality_report"]["semantic_status"] == "needs_review"
                assert attempt["quality_report"]["release_eligible"] is False
                folder = EVIDENCE / label
                folder.mkdir(exist_ok=True)
                for artifact in attempt["artifacts"]:
                    data = app.state.catalog.blobs.verify(
                        artifact["content_sha256"], artifact["byte_size"]
                    ).read_bytes()
                    assert (
                        hashlib.sha256(data).hexdigest() == artifact["content_sha256"]
                    )
                    assert artifact["source_locator"] == {
                        "scope": "package",
                        "version_id": version["id"],
                    }
                    (folder / artifact["name"]).write_bytes(data)
                if validation == "passed":
                    success = observed
                else:
                    assert attempt["quality_report"]["error_count"] > 0
            else:
                assert rc == 1 and not attempt["artifacts"]
                assert attempt["error_code"] == "annotation_invalid"
                response = client.post(f"/api/v1/processing-runs/{queued['id']}/retry")
                assert response.status_code == 200, response.text
                assert len(response.json()["attempts"]) == 2
                assert response.json()["attempts"][0] == attempt
                assert execute(queued["id"], url, storage, "damaged-retry") == 1
                observed = client.get(f"/api/v1/processing-runs/{queued['id']}").json()
                assert observed["status"] == "failed" and len(observed["attempts"]) == 2
                assert all(not item["artifacts"] for item in observed["attempts"])
            assert (
                client.get(f"/api/v1/processing-runs/{success['id']}").json() == success
            )
            assert (
                app.state.catalog.blobs.verify(
                    version["content_sha256"], len(content)
                ).read_bytes()
                == content
            )
            assert (
                client.get(f"/api/v1/versions/{version['id']}/download").status_code
                == 409
            )
            results.append({"case": label, "result": "pass", "run": observed})
    with engine.connect() as connection:
        after = connection.scalar(text("SELECT count(*) FROM publication_events"))
    assert before == after
    engine.dispose()
    (EVIDENCE / "results.json").write_text(
        json.dumps(
            {
                "cases": results,
                "publication_count_before": before,
                "publication_count_after": after,
                "raw_unchanged": True,
                "raw_download_blocked": True,
                "retry_executions": 1,
            },
            ensure_ascii=False,
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )
    print(json.dumps({"cases": 3, "retry": 1, "result": "pass"}))


if __name__ == "__main__":
    main()
