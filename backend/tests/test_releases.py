"""派生交付领域门禁的真实PostgreSQL/CAS集成；不冒称运行了解析器。"""

import hashlib
import io
import json
import tempfile
import zipfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from uuid import UUID

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import Engine, func, select
from sqlalchemy.orm import Session
from test_catalog import prepare, upload

from kei.adapters.database import (
    DerivedRelease,
    ProcessingArtifact,
    ProcessingAttempt,
    ProcessingReview,
    ProcessingRun,
    utc_now,
)
from kei.contracts.releases import PublishRequest, ReviewRequest
from kei.modules.releases import ReleaseError, encoded

RUNTIME = "a" * 64


def registered_attempt(
    client: TestClient,
    database: Engine,
    parser: str = "detection-package",
    asset: str | None = None,
    key: str = "first",
    raw_kind: str = "image",
    workbook: dict | None = None,
    annotation_package: bytes | None = None,
    annotation_dataset: dict | None = None,
) -> dict:
    """独立构造当前真实报告schema；这些是领域测试数据，不是parser实测结果。"""
    if asset is None:
        source, asset = prepare(client, kind=raw_kind)
    else:
        source = client.get(f"/api/v1/assets/{asset}").json()["source_id"]
    original = (
        annotation_package
        if annotation_package is not None
        else f"固定输入-{key}".encode()
    )
    metadata = {"filename": "sample.zip"} if annotation_package is not None else {}
    version = upload(client, asset, original, key=key, **metadata).json()
    if parser == "detection-package":
        version_name, rule = "1", "m3-detection-1"
        config = {
            "format": "coco",
            "max_images": 500,
            "max_annotations": 50000,
            "timeout_seconds": 60,
            "coco_splits": {"train": {"annotations": "coco.json", "images": "images"}},
            "yolo_yaml": None,
            "runtime_sha256": RUNTIME,
        }
        report = {
            "rule_version": rule,
            "validation_status": "passed",
            "semantic_status": "needs_review",
            "release_eligible": False,
            "issues": [],
            "issue_count": 0,
            "error_count": 0,
            "warning_count": 0,
            "issues_truncated": False,
            "duplicate_candidates": [],
            "candidates_truncated": False,
            "counts": {
                "images": 1,
                "annotations": 1,
                "decoded_images": 1,
                "decoded_pixels": 100,
                "splits": 1,
            },
            "runtime_sha256": RUNTIME,
            "scope": "保留原类别/标签/split",
            "negative_policy": "缺txt不能认定明确负样本",
        }
        files = {
            "detection-dataset.json": (
                "detection_dataset",
                {
                    "splits": [
                        {
                            "name": "train",
                            "annotations": [
                                {
                                    "raw": {"category_id": 7, "bbox": [1, 2, 3, 4]},
                                    "normalized": {"xyxy": [1, 2, 4, 6]},
                                }
                            ],
                        }
                    ]
                },
            ),
            "annotation-quality.json": ("annotation_quality", report),
        }
        if annotation_dataset is not None:
            files["detection-dataset.json"] = ("detection_dataset", annotation_dataset)
    elif parser == "xlsx-semantic":
        version_name, rule = "3.1.5", "m3-xlsx-1"
        config = {
            "max_sheets": 50,
            "max_cells": 100000,
            "timeout_seconds": 60,
            "sheet_context": {},
            "runtime_sha256": RUNTIME,
        }
        report = {
            "rule_version": rule,
            "integrity_status": "passed",
            "semantic_status": "needs_review",
            "scope": "保真存储读取证据",
            "checks": [
                {"code": name, "passed": True}
                for name in (
                    "package_integrity",
                    "xml_safety",
                    "storage_locations",
                    "formula_cache_preserved",
                    "bounded_parse",
                )
            ],
            "sheet_count": 1,
            "cell_count": 1,
            "issues": [
                {
                    "code": "missing_formula_cache",
                    "status": "needs_review",
                    "detail": "缓存确实缺失，不制造值。",
                    "sheet": "表一",
                    "cells": ["A1"],
                }
            ],
            "manual_checks": [
                "公式及已有缓存的新鲜性",
                "单位和期间声明",
                "重复字段和合并范围",
                "外部关系与未解析对象",
                "原始数字、日期与库解释",
            ],
            "runtime_sha256": RUNTIME,
        }
        files = {
            "workbook.json": (
                "workbook_cells",
                {
                    "sheets": [
                        {
                            "name": "表一",
                            "cells": [
                                {"address": "A1", "formula": "1+1", "cached": None}
                            ],
                        }
                    ]
                },
            ),
            "table-quality.json": ("table_quality", report),
        }
        if workbook is not None:
            files["workbook.json"] = (
                "workbook_cells",
                {**workbook, "source": {"sha256": version["content_sha256"]}},
            )
    else:
        version_name, rule = "2.150.0", "m3-pdf-1"
        config = {"ocr_mode": "off", "max_pages": 10, "timeout_seconds": 180}
        report = {
            "rule_version": rule,
            "integrity_status": "passed",
            "semantic_status": "needs_review",
            "scope": "PDF核对范围",
            "checks": [
                {"code": name, "passed": True}
                for name in ("complete_parse", "nonempty_text", "source_locations")
            ],
            "ocr_mode": "off",
            "ocr_cells_by_page": {"1": 0},
            "ocr_observed": False,
            "ocr_inference_calls": 0,
            "ocr_orientation_degrees": [],
            "issues": [],
            "ocr_language_profile": "PP-OCRv6 multilingual (ch)",
            "page_count": 1,
            "table_count": 0,
            "manual_checks": [
                "关键数字与单位",
                "阅读顺序",
                "表格行列及跨页关联",
                "OCR错漏字",
            ],
            "model_revision": RUNTIME,
        }
        files = {
            "docling-document.json": (
                "docling_document",
                {"texts": [{"text": "原文数字42"}]},
            ),
            "document.md": ("document_text", "原文数字42"),
            "source-map.json": (
                "source_map",
                {"items": [{"ref": "#/texts/0", "locations": [{"page_no": 1}]}]},
            ),
            "document-quality.json": ("document_quality", report),
        }
    config_sha = hashlib.sha256(
        json.dumps(config, ensure_ascii=False, sort_keys=True).encode()
    ).hexdigest()
    with Session(database) as session, session.begin():
        run = ProcessingRun(
            version_id=UUID(version["id"]),
            idempotency_key=key,
            request_digest="b" * 64,
            input_sha256=version["content_sha256"],
            input_byte_size=len(original),
            processor_name=parser,
            processor_version=version_name,
            rule_version=rule,
            model_name="docling-cpu-bundle" if parser == "docling-pdf" else None,
            model_revision=RUNTIME if parser == "docling-pdf" else None,
            config=config,
            config_sha256=config_sha,
        )
        session.add(run)
        session.flush()
        combined = dict(report)
        if parser == "detection-package":
            combined.update(
                integrity_status="passed",
                checks=[
                    {
                        "code": "input_integrity",
                        "passed": True,
                        "detail": "输入大小与SHA-256一致。",
                    }
                ],
            )
        attempt = ProcessingAttempt(
            run_id=run.id,
            number=1,
            status="succeeded",
            quality_report=combined,
            resources={},
            finished_at=utc_now(),
        )
        session.add(attempt)
        session.flush()
        for name, (kind, value) in files.items():
            content = (
                value.encode("utf-8") if isinstance(value, str) else encoded(value)
            )
            session.add(
                ProcessingArtifact(
                    attempt_id=attempt.id,
                    name=name,
                    kind=kind,
                    content_sha256=client.app.state.catalog.blobs.write(content),
                    byte_size=len(content),
                    media_type="text/markdown; charset=utf-8"
                    if name == "document.md"
                    else "application/json",
                    source_locator={"version_id": version["id"], "scope": "document"},
                )
            )
        return {
            "run_id": str(run.id),
            "attempt_id": str(attempt.id),
            "asset_id": asset,
            "source_id": source,
            "version": version,
            "parser": parser,
        }


def state(client: TestClient, item: dict) -> dict:
    response = client.get(f"/api/v1/processing-runs/{item['run_id']}/release-state")
    assert response.status_code == 200, response.text
    return response.json()["attempts"][0]


def review_body(current: dict, decision: str = "approved") -> dict:
    return {
        "expected_evidence_sha256": current["evidence_sha256"],
        "decision": decision,
        "reviewer": "本机用户填写姓名，非身份认证",
        "scope": [
            {
                "artifact_id": current["evidence"]["artifacts"][0]["id"],
                "locator": {"range": "逐项对照已知样本"},
                "note": "核对原值与定位，保留缺失缓存等限制。",
            }
        ],
        "confirmed_items": [item["id"] for item in current["requirements"]],
        "note": "检查提取证据；不声称公式已重算或所有事实正确。",
    }


def approve(client: TestClient, item: dict, key: str = "review-first") -> dict:
    response = client.post(
        f"/api/v1/processing-attempts/{item['attempt_id']}/reviews",
        json=review_body(state(client, item)),
        headers={"Idempotency-Key": key},
    )
    assert response.status_code == 201, response.text
    return response.json()


def publish(client: TestClient, item: dict, review: dict | None = None) -> dict:
    review = review or approve(client, item)
    response = client.post(
        f"/api/v1/processing-attempts/{item['attempt_id']}/publish",
        json={
            "review_id": review["id"],
            "expected_evidence_sha256": review["evidence_sha256"],
        },
        headers={"Idempotency-Key": "publish-first"},
    )
    assert response.status_code == 201, response.text
    return response.json()


def test_pending_reviews_track_decision_publish_and_source_permission(
    client: TestClient, database: Engine
) -> None:
    item = registered_attempt(client, database, "xlsx-semantic")

    def todos() -> list:
        response = client.get("/api/v1/processing-reviews/pending", params={"limit": 1})
        assert response.status_code == 200, response.text
        return response.json()

    (row,) = todos()
    assert row["run_id"] == item["run_id"]
    assert row["version_id"] == item["version"]["id"]
    assert row["attempt_id"] == item["attempt_id"]
    assert row["action"] == "review"
    review = approve(client, item)
    assert todos()[0]["action"] == "publish"
    publish(client, item, review)
    assert todos() == []

    later = registered_attempt(client, database, "xlsx-semantic", key="later")
    assert todos()[0]["attempt_id"] == later["attempt_id"]
    response = client.patch(
        f"/api/v1/sources/{later['source_id']}/approval",
        json={"approved_for_use": False},
    )
    assert response.status_code == 200
    assert todos() == []


def alter_report(client: TestClient, database: Engine, item: dict, change) -> None:
    with Session(database) as session, session.begin():
        attempt = session.get(ProcessingAttempt, UUID(item["attempt_id"]))
        report = json.loads(json.dumps(attempt.quality_report))
        change(report)
        attempt.quality_report = report
        artifact = session.scalar(
            select(ProcessingArtifact).where(
                ProcessingArtifact.attempt_id == attempt.id,
                ProcessingArtifact.kind.in_(
                    ["annotation_quality", "table_quality", "document_quality"]
                ),
            )
        )
        content = dict(report)
        if item["parser"] == "detection-package":
            content.pop("checks", None)
            content.pop("integrity_status", None)
        data = encoded(content)
        artifact.content_sha256 = client.app.state.catalog.blobs.write(data)
        artifact.byte_size = len(data)


@pytest.mark.parametrize(
    "parser", ["docling-pdf", "xlsx-semantic", "detection-package"]
)
def test_fixed_release_bundle_keeps_raw_quarantined_and_preserves_reports(
    client: TestClient, database: Engine, parser: str
) -> None:
    item = registered_attempt(client, database, parser)
    assert item["version"]["status"] == "quarantined"
    current = state(client, item)
    assert current["automatic_status"] == "passed", current
    released = publish(client, item)
    assert released["download_allowed"]
    (summary,) = client.get(
        "/api/v1/catalog/assets", params={"asset_id": item["asset_id"]}
    ).json()["items"]
    assert summary["deliverable_version"] is None
    assert summary["derived_delivery"]["release_id"] == released["id"]
    assert summary["derived_delivery"]["version_id"] == item["version"]["id"]
    response = client.get(f"/api/v1/derived-releases/{released['id']}/download")
    assert response.status_code == 200
    assert hashlib.sha256(response.content).hexdigest() == released["zip_sha256"]
    with zipfile.ZipFile(io.BytesIO(response.content)) as archive:
        manifest_bytes = archive.read("manifest.json")
        assert hashlib.sha256(manifest_bytes).hexdigest() == released["manifest_sha256"]
        manifest = json.loads(manifest_bytes)
        assert manifest["evidence"] == current["evidence"]
        assert manifest["source"]["license_name"] == "CC0-1.0"
        expected = {"manifest.json"}
        for artifact in current["evidence"]["artifacts"]:
            name = f"artifacts/{artifact['name']}"
            expected.add(name)
            assert (
                hashlib.sha256(archive.read(name)).hexdigest()
                == artifact["content_sha256"]
            )
            assert artifact["content_sha256"] != item["version"]["content_sha256"]
        assert set(archive.namelist()) == expected
    assert (
        client.get(f"/api/v1/versions/{item['version']['id']}/download").status_code
        == 409
    )
    assert (
        client.get(f"/api/v1/versions/{item['version']['id']}").json()["status"]
        == "quarantined"
    )


def test_release_work_stays_in_configured_storage(
    client: TestClient, database: Engine, monkeypatch
) -> None:
    item = registered_attempt(client, database)
    storage = client.app.state.catalog.blobs.root
    temporary_directory = tempfile.TemporaryDirectory
    used = []

    def isolated_work(*args, **kwargs):
        directory = Path(kwargs["dir"]).resolve()
        if not directory.is_relative_to(storage):
            raise PermissionError("打包不能写入配置存储之外的共享目录。")
        used.append(directory)
        return temporary_directory(*args, **kwargs)

    monkeypatch.setattr(tempfile, "TemporaryDirectory", isolated_work)
    released = publish(client, item)
    assert released["download_allowed"]
    response = client.get(f"/api/v1/derived-releases/{released['id']}/download")
    assert response.status_code == 200
    assert hashlib.sha256(response.content).hexdigest() == released["zip_sha256"]
    assert used and all(not any(directory.iterdir()) for directory in used)


@pytest.mark.parametrize(
    "change",
    [
        lambda r: r.update(validation_status="failed", error_count=1),
        lambda r: r.pop("error_count"),
        lambda r: r.update(semantic_status="not_evaluated"),
        lambda r: r.update(issues_truncated=True),
        lambda r: r.update(candidates_truncated=True),
        lambda r: r.update(rule_version="unknown"),
        lambda r: r.update(
            issues=[{"code": "unknown", "severity": "warning"}],
            issue_count=1,
            warning_count=1,
        ),
    ],
)
def test_annotation_hard_or_unknown_quality_cannot_be_overridden(
    client: TestClient, database: Engine, change
) -> None:
    item = registered_attempt(client, database)
    alter_report(client, database, item, change)
    current = state(client, item)
    assert current["automatic_status"] == "blocked"
    response = client.post(
        f"/api/v1/processing-attempts/{item['attempt_id']}/reviews",
        json=review_body(current),
        headers={"Idempotency-Key": "reject-hard"},
    )
    assert response.status_code == 409
    response = client.post(
        f"/api/v1/processing-attempts/{item['attempt_id']}/reviews",
        json=review_body(current, "rejected"),
        headers={"Idempotency-Key": "record-reject"},
    )
    assert response.status_code == 201


@pytest.mark.parametrize(
    "parser,field",
    [
        ("docling-pdf", "checks"),
        ("docling-pdf", "model_revision"),
        ("xlsx-semantic", "runtime_sha256"),
        ("detection-package", "validation_status"),
    ],
)
def test_quality_cas_missing_field_is_not_a_permissive_subset(
    client: TestClient, database: Engine, parser: str, field: str
) -> None:
    item = registered_attempt(client, database, parser)
    with Session(database) as session, session.begin():
        artifact = session.scalar(
            select(ProcessingArtifact).where(
                ProcessingArtifact.attempt_id == UUID(item["attempt_id"]),
                ProcessingArtifact.kind.in_(
                    ["annotation_quality", "document_quality", "table_quality"]
                ),
            )
        )
        report = json.loads(
            client.app.state.catalog.blobs.verify(
                artifact.content_sha256, artifact.byte_size
            ).read_bytes()
        )
        report.pop(field)
        content = encoded(report)
        artifact.content_sha256 = client.app.state.catalog.blobs.write(content)
        artifact.byte_size = len(content)
    assert state(client, item)["automatic_status"] == "blocked"


def test_review_append_correction_idempotency_and_latest_decision(
    client: TestClient, database: Engine
) -> None:
    item = registered_attempt(client, database)
    body = review_body(state(client, item), "rejected")
    url = f"/api/v1/processing-attempts/{item['attempt_id']}/reviews"
    first = client.post(url, json=body, headers={"Idempotency-Key": "review-reject"})
    assert first.status_code == 201
    assert (
        client.post(url, json=body, headers={"Idempotency-Key": "review-reject"}).json()
        == first.json()
    )
    changed = {**body, "note": "不同决定"}
    assert (
        client.post(
            url, json=changed, headers={"Idempotency-Key": "review-reject"}
        ).status_code
        == 409
    )
    accepted = approve(client, item)
    assert accepted["revision"] == 2
    again = client.post(
        url, json=body, headers={"Idempotency-Key": "review-reject-again"}
    )
    assert again.status_code == 201
    data = {
        "review_id": accepted["id"],
        "expected_evidence_sha256": accepted["evidence_sha256"],
    }
    assert (
        client.post(
            f"/api/v1/processing-attempts/{item['attempt_id']}/publish",
            json=data,
            headers={"Idempotency-Key": "publish-old-approval"},
        ).status_code
        == 409
    )
    accepted = approve(client, item, "review-final")
    released = publish(client, item, accepted)
    assert released["download_allowed"]
    assert (
        client.post(
            url,
            json=review_body(state(client, item)),
            headers={"Idempotency-Key": "after-publication"},
        ).status_code
        == 409
    )


def test_scope_required_items_and_stale_evidence_are_enforced(
    client: TestClient, database: Engine
) -> None:
    item = registered_attempt(client, database)
    current = state(client, item)
    url = f"/api/v1/processing-attempts/{item['attempt_id']}/reviews"
    body = review_body(current)
    body["confirmed_items"] = []
    assert (
        client.post(
            url, json=body, headers={"Idempotency-Key": "missing-items"}
        ).status_code
        == 409
    )
    body = review_body(current)
    body["expected_evidence_sha256"] = "0" * 64
    assert (
        client.post(
            url, json=body, headers={"Idempotency-Key": "stale-view"}
        ).status_code
        == 409
    )
    body = review_body(current)
    body["confirmed_items"].append("unknown-item")
    assert (
        client.post(
            url, json=body, headers={"Idempotency-Key": "unknown-item"}
        ).status_code
        == 422
    )


def test_revoke_source_blocks_both_review_content_and_published_zip_but_history_reads(
    client: TestClient, database: Engine
) -> None:
    item = registered_attempt(client, database)
    current = state(client, item)
    released = publish(client, item)
    artifact = current["evidence"]["artifacts"][0]
    review_url = f"/api/v1/processing-artifacts/{artifact['id']}/review-content"
    response = client.get(review_url)
    assert response.status_code == 200
    assert response.headers["x-kei-content-purpose"] == "internal-review"
    assert response.headers["x-content-type-options"] == "nosniff"
    assert "attachment" in response.headers["content-disposition"]
    client.patch(
        f"/api/v1/sources/{item['source_id']}/approval",
        json={"approved_for_use": False},
    )
    assert client.get(review_url).status_code == 409
    assert (
        client.get(f"/api/v1/derived-releases/{released['id']}/download").status_code
        == 409
    )
    history = client.get(f"/api/v1/assets/{item['asset_id']}/derived-releases").json()
    assert history[0]["id"] == released["id"] and not history[0]["download_allowed"]
    (summary,) = client.get(
        "/api/v1/catalog/assets", params={"asset_id": item["asset_id"]}
    ).json()["items"]
    assert summary["derived_delivery"] is None


@pytest.mark.parametrize("damage", ["input", "artifact", "zip", "review"])
def test_every_download_rechecks_integrity_and_review_snapshot(
    client: TestClient, database: Engine, damage: str
) -> None:
    item = registered_attempt(client, database)
    released = publish(client, item)
    with Session(database) as session, session.begin():
        release = session.get(DerivedRelease, UUID(released["id"]))
        if damage == "review":
            review = session.get(ProcessingReview, release.review_id)
            review.note = "意外改写人工范围依据"
        else:
            sha = (
                item["version"]["content_sha256"]
                if damage == "input"
                else release.zip_sha256
                if damage == "zip"
                else session.scalar(
                    select(ProcessingArtifact.content_sha256).where(
                        ProcessingArtifact.attempt_id == UUID(item["attempt_id"]),
                        ProcessingArtifact.kind == "detection_dataset",
                    )
                )
            )
            client.app.state.catalog.blobs.path_for(sha).write_bytes(b"changed")
    assert (
        client.get(f"/api/v1/derived-releases/{released['id']}/download").status_code
        == 409
    )
    with Session(database) as session:
        assert (
            session.get(ProcessingAttempt, UUID(item["attempt_id"])).status
            == "succeeded"
        )


def test_withdrawal_keeps_first_reason_and_bad_new_run_does_not_hide_old(
    client: TestClient, database: Engine
) -> None:
    first = registered_attempt(client, database)
    old = publish(client, first)
    second = registered_attempt(
        client, database, asset=first["asset_id"], key="new-bad"
    )
    alter_report(
        client,
        database,
        second,
        lambda report: report.update(validation_status="failed", error_count=1),
    )
    rows = client.get(f"/api/v1/assets/{first['asset_id']}/derived-releases").json()
    assert len(rows) == 1 and rows[0]["id"] == old["id"] and rows[0]["download_allowed"]
    url = f"/api/v1/derived-releases/{old['id']}/withdraw"
    response = client.post(url, json={"reason": "原始核对发现数字错误"})
    assert response.status_code == 200
    assert (
        response.json()["withdrawal_reason"] == "原始核对发现数字错误"
        and response.json()["withdrawn_at"]
    )
    assert (
        client.post(url, json={"reason": "重试不覆盖"}).json()["withdrawal_reason"]
        == "原始核对发现数字错误"
    )
    assert (
        client.get(f"/api/v1/derived-releases/{old['id']}/download").status_code == 409
    )
    (summary,) = client.get(
        "/api/v1/catalog/assets", params={"asset_id": first["asset_id"]}
    ).json()["items"]
    assert summary["derived_delivery"] is None


def test_concurrent_publish_same_key_keeps_one_fixed_release(
    client: TestClient, database: Engine
) -> None:
    item = registered_attempt(client, database)
    review = approve(client, item)
    body = PublishRequest(
        review_id=UUID(review["id"]), expected_evidence_sha256=review["evidence_sha256"]
    )
    service = client.app.state.releases
    with ThreadPoolExecutor(max_workers=2) as executor:
        results = list(
            executor.map(
                lambda _: service.publish(
                    UUID(item["attempt_id"]), body, "same-publish"
                ),
                range(2),
            )
        )
    assert results[0].id == results[1].id
    with Session(database) as session:
        assert session.scalar(select(func.count()).select_from(DerivedRelease)) == 1


def test_concurrent_review_revision_is_append_only(
    client: TestClient, database: Engine
) -> None:
    item = registered_attempt(client, database)
    body = ReviewRequest.model_validate(review_body(state(client, item)))
    with ThreadPoolExecutor(max_workers=2) as executor:
        reviews = list(
            executor.map(
                lambda key: client.app.state.releases.review(
                    UUID(item["attempt_id"]), body, key
                ),
                ["first-review", "second-review"],
            )
        )
    assert {item.revision for item in reviews} == {1, 2}


def test_input_withdrawal_blocks_derived_without_rewriting_release_history(
    client: TestClient, database: Engine
) -> None:
    item = registered_attempt(client, database, raw_kind="text")
    released = publish(client, item)
    assert (
        client.post(f"/api/v1/versions/{item['version']['id']}/publish").status_code
        == 200
    )
    assert (
        client.post(
            f"/api/v1/versions/{item['version']['id']}/withdraw",
            json={"reason": "输入来源内容问题"},
        ).status_code
        == 200
    )
    assert (
        client.get(f"/api/v1/derived-releases/{released['id']}/download").status_code
        == 409
    )
    row = client.get(f"/api/v1/assets/{item['asset_id']}/derived-releases").json()[0]
    assert (
        row["withdrawn_at"] is None and "输入原件版本已撤回。" in row["blocked_reasons"]
    )


def test_raw_blob_cannot_be_smuggled_through_registered_artifact(
    client: TestClient, database: Engine
) -> None:
    item = registered_attempt(client, database)
    with Session(database) as session, session.begin():
        artifact = session.scalar(
            select(ProcessingArtifact).where(
                ProcessingArtifact.attempt_id == UUID(item["attempt_id"]),
                ProcessingArtifact.kind == "detection_dataset",
            )
        )
        identity = artifact.id
        artifact.content_sha256 = item["version"]["content_sha256"]
        artifact.byte_size = item["version"]["byte_size"]
    assert (
        client.get(
            f"/api/v1/processing-artifacts/{identity}/review-content"
        ).status_code
        == 409
    )
    assert state(client, item)["automatic_status"] == "blocked"


def test_internal_review_can_read_hard_failure_evidence_but_not_publish(
    client: TestClient, database: Engine
) -> None:
    item = registered_attempt(client, database)
    alter_report(
        client,
        database,
        item,
        lambda report: report.update(validation_status="failed", error_count=1),
    )
    current = state(client, item)
    artifact = current["evidence"]["artifacts"][0]
    assert (
        client.get(
            f"/api/v1/processing-artifacts/{artifact['id']}/review-content"
        ).status_code
        == 200
    )
    with pytest.raises(ReleaseError):
        client.app.state.releases.review(
            UUID(item["attempt_id"]),
            ReviewRequest.model_validate(review_body(current)),
            "cannot-override",
        )


@pytest.mark.parametrize(
    "parser,change",
    [
        ("docling-pdf", lambda report: report["checks"][0].update(passed=False)),
        (
            "xlsx-semantic",
            lambda report: report["checks"].append({"code": "unknown", "passed": True}),
        ),
        (
            "xlsx-semantic",
            lambda report: report["issues"].append(
                {
                    "code": "nonfinite_number",
                    "status": "needs_review",
                    "detail": "原值非有限，保留但不可人工放行。",
                }
            ),
        ),
        (
            "docling-pdf",
            lambda report: report.update(
                issues=[{"code": ["malformed"], "status": "needs_review"}]
            ),
        ),
    ],
)
def test_known_parser_checks_and_issue_types_fail_closed(
    client: TestClient, database: Engine, parser: str, change
) -> None:
    item = registered_attempt(client, database, parser)
    alter_report(client, database, item, change)
    assert state(client, item)["automatic_status"] == "blocked"


def test_integrity_only_processor_cannot_be_published_by_manual_confirmation(
    client: TestClient, database: Engine
) -> None:
    item = registered_attempt(client, database)
    with Session(database) as session, session.begin():
        run = session.get(ProcessingRun, UUID(item["run_id"]))
        run.processor_name = "input-manifest"
        run.processor_version = "1"
        run.rule_version = "m3-integrity-1"
    current = state(client, item)
    assert current["automatic_status"] == "blocked"
    with pytest.raises(ReleaseError):
        client.app.state.releases.review(
            UUID(item["attempt_id"]),
            ReviewRequest.model_validate(review_body(current)),
            "cannot-approve-not-evaluated",
        )
