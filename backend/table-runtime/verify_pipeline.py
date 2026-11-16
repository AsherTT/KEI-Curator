"""真实HTTP应用→测试PostgreSQL→新CLI→openpyxl/XML→CAS；仅用可丢弃测试库。"""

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

EVIDENCE = Path("E:/Codex存储/KEICurator-audits/M3.3/evidence/pipeline")
SAMPLES = Path("E:/Codex存储/KEICurator-data/samples/m3-3")
BACKEND = Path(__file__).resolve().parents[1]


def execute(run_id: str, url: str, storage: Path, label: str):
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
    return result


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
                "name": "M3.3原创样本-" + uuid4().hex,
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
                "name": "M3.3真实XLSX链路",
                "kind": "table",
            },
        )
        assert response.status_code == 201, response.text
        asset = response.json()
        content = (SAMPLES / "semantic-1900.xlsx").read_bytes()
        response = client.post(
            f"/api/v1/assets/{asset['id']}/versions?filename=semantic.xlsx",
            headers={
                "Idempotency-Key": uuid4().hex,
                "Content-Type": "application/octet-stream",
            },
            content=content,
        )
        assert response.status_code == 201, response.text
        version = response.json()
        assert version["status"] == "quarantined" and not version["download_allowed"]
        for label, config in [("success", {}), ("cell-limit", {"max_cells": 1})]:
            response = client.post(
                f"/api/v1/versions/{version['id']}/processing-runs",
                headers={"Idempotency-Key": uuid4().hex},
                json={"processor_name": "xlsx-semantic", "config": config},
            )
            assert response.status_code == 201, response.text
            queued = response.json()
            assert (
                queued["status"] == "queued" and not queued["attempts"][0]["artifacts"]
            )
            assert queued["model_name"] is None and queued["model_revision"] is None
            assert len(queued["config"]["runtime_sha256"]) == 64
            cli = execute(queued["id"], url, storage, label)
            response = client.get(f"/api/v1/processing-runs/{queued['id']}")
            assert response.status_code == 200
            observed = response.json()
            attempt = observed["attempts"][0]
            if label == "success":
                assert cli.returncode == 0 and observed["status"] == "succeeded", (
                    observed
                )
                assert len(attempt["artifacts"]) == 2
                for artifact in attempt["artifacts"]:
                    data = app.state.catalog.blobs.verify(
                        artifact["content_sha256"], artifact["byte_size"]
                    ).read_bytes()
                    assert (
                        hashlib.sha256(data).hexdigest() == artifact["content_sha256"]
                    )
                    assert artifact["source_locator"] == {
                        "scope": "workbook",
                        "version_id": version["id"],
                    }
                    (EVIDENCE / artifact["name"]).write_bytes(data)
                assert attempt["quality_report"]["semantic_status"] == "needs_review"
                success = observed
            else:
                assert cli.returncode == 1 and observed["status"] == "failed", observed
                assert attempt["error_code"] == "table_limit_exceeded"
                assert not attempt["artifacts"]
                response = client.post(f"/api/v1/processing-runs/{queued['id']}/retry")
                assert response.status_code == 200, response.text
                retried = response.json()
                assert len(retried["attempts"]) == 2
                assert retried["attempts"][0] == attempt
                cli = execute(queued["id"], url, storage, "cell-limit-retry")
                observed = client.get(f"/api/v1/processing-runs/{queued['id']}").json()
                assert cli.returncode == 1 and observed["status"] == "failed"
                assert len(observed["attempts"]) == 2
                assert all(not item["artifacts"] for item in observed["attempts"])
                assert (
                    client.get(f"/api/v1/processing-runs/{success['id']}").json()
                    == success
                )
            results.append({"case": label, "result": "pass", "run": observed})
        assert (
            client.get(f"/api/v1/versions/{version['id']}/download").status_code == 409
        )
        assert (
            app.state.catalog.blobs.verify(
                version["content_sha256"], len(content)
            ).read_bytes()
            == content
        )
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
            },
            ensure_ascii=False,
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )
    print(json.dumps({"cases": 2, "retry": 1, "result": "pass"}, ensure_ascii=False))


if __name__ == "__main__":
    main()
