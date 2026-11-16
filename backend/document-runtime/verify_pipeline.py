"""真实HTTP应用→测试PostgreSQL→CLI→Docling→CAS纵向核对，不重置业务库。"""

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

EVIDENCE = Path("E:/Codex存储/KEICurator-audits/M3.2/evidence/pipeline")
BACKEND = Path(__file__).resolve().parents[1]


def main():
    url = os.environ["KEI_TEST_DATABASE_URL"]
    assert make_url(url).database == "kei_curator_test"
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
                "name": "M3.2原创样本-" + uuid4().hex,
                "license_name": "CC0-1.0",
                "approved_for_use": True,
            },
        )
        assert response.status_code == 201
        source = response.json()
        response = client.post(
            "/api/v1/assets",
            json={"source_id": source["id"], "name": "M3.2真实PDF链路", "kind": "text"},
        )
        assert response.status_code == 201
        asset = response.json()
        content = Path(
            "E:/Codex存储/KEICurator-data/samples/m3-2/digital.pdf"
        ).read_bytes()
        response = client.post(
            f"/api/v1/assets/{asset['id']}/versions?filename=sample.pdf",
            headers={
                "Idempotency-Key": uuid4().hex,
                "Content-Type": "application/octet-stream",
            },
            content=content,
        )
        assert response.status_code == 201
        version = response.json()
        assert version["status"] == "quarantined" and not version["download_allowed"]
        for label, timeout in [("success", 180), ("timeout", 1)]:
            response = client.post(
                f"/api/v1/versions/{version['id']}/processing-runs",
                headers={"Idempotency-Key": uuid4().hex},
                json={
                    "processor_name": "docling-pdf",
                    "config": {"ocr_mode": "off", "timeout_seconds": timeout},
                },
            )
            assert response.status_code == 201, response.text
            queued = response.json()
            assert (
                queued["status"] == "queued" and not queued["attempts"][0]["artifacts"]
            )
            env = os.environ.copy()
            env.update(
                KEI_DATABASE_URL=url,
                KEI_STORAGE_ROOT=str(storage),
                PYTHONPATH=str(BACKEND / "src"),
                PYTHONDONTWRITEBYTECODE="1",
                PYTHONUTF8="1",
            )
            result = subprocess.run(
                [sys.executable, "-m", "kei.processing.worker", "run", queued["id"]],
                cwd=BACKEND,
                env=env,
                capture_output=True,
                text=True,
                encoding="utf-8",
                timeout=200,
                check=False,
            )
            (EVIDENCE / f"{label}-cli.log").write_text(
                result.stdout + result.stderr, encoding="utf-8"
            )
            response = client.get(f"/api/v1/processing-runs/{queued['id']}")
            assert response.status_code == 200
            observed = response.json()
            attempt = observed["attempts"][0]
            if label == "success":
                assert result.returncode == 0 and observed["status"] == "succeeded"
                assert len(attempt["artifacts"]) == 4
                for artifact in attempt["artifacts"]:
                    data = app.state.catalog.blobs.verify(
                        artifact["content_sha256"], artifact["byte_size"]
                    ).read_bytes()
                    assert (
                        hashlib.sha256(data).hexdigest() == artifact["content_sha256"]
                    )
                    assert artifact["source_locator"]["version_id"] == version["id"]
                    (EVIDENCE / artifact["name"]).write_bytes(data)
                assert attempt["quality_report"]["semantic_status"] == "needs_review"
                success = observed
            else:
                assert result.returncode == 1 and observed["status"] == "failed"
                assert (
                    attempt["error_code"] == "document_timeout"
                    and not attempt["artifacts"]
                )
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
    print(
        json.dumps(
            {"cases": 2, "result": "pass", "publication_unchanged": True},
            ensure_ascii=False,
        )
    )


if __name__ == "__main__":
    main()
