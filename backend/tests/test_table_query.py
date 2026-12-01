"""Table API coverage using PostgreSQL, published objects and fixed scope."""

import csv
import hashlib
import io

from fastapi.testclient import TestClient
from sqlalchemy import Engine
from test_catalog import prepare
from test_releases import publish, registered_attempt

URL = "/api/v1/knowledge/tables"


def _csv(client: TestClient, asset: str, key: str, text: str, publishable=True) -> dict:
    version = client.post(
        f"/api/v1/assets/{asset}/versions?filename={key}.csv",
        headers={"Idempotency-Key": key, "Content-Type": "application/octet-stream"},
        content=text.encode(),
    )
    assert version.status_code == 201, version.text
    result = version.json()
    if publishable:
        published = client.post(f"/api/v1/versions/{result['id']}/publish")
        assert published.status_code == 200, published.text
    return result


def _query(client: TestClient, target: str, scope: dict) -> dict:
    response = client.post(f"{URL}/{target}/query", json=scope)
    assert response.status_code == 200, response.text
    assert response.headers["cache-control"] == "no-store"
    return response.json()


def test_csv_queries_preserve_multiline_coordinates_duplicates_and_delivery(client):
    _, asset = prepare(client, kind="table")
    version = _csv(
        client,
        asset,
        "monthly",
        '园区,期间,用量(kWh),备注\n北岸,2026-08,001,"多行\n备注"\n松湾,2026-08,,甲\n松湾,2026-08,,甲\n',
    )
    scope = {
        "filters": [
            {"column": "A", "operator": "equals", "value": "松湾"},
            {"column": "B", "operator": "equals", "value": "2026-08"},
            {"column": "C", "operator": "missing"},
        ],
        "limit": 1,
    }
    first = _query(client, version["id"], scope)
    assert first["total"] == 2 and first["rows"][0]["source_row"] == 4
    second = _query(client, version["id"], {**scope, "offset": 1})
    assert second["rows"][0]["source_row"] == 5
    assert first["rows"][0]["cells"] == second["rows"][0]["cells"]
    assert "C" not in first["rows"][0]["cells"]
    north = _query(client, version["id"], {"limit": 1})["rows"][0]
    assert north["source_row"] == 2 and north["cells"]["C"]["value"] == "001"
    assert north["cells"]["D"]["value"] == "多行\n备注"
    fixed = {**first["scope"], "expected_sha256": first["result_sha256"]}
    assert _query(client, version["id"], fixed) == first
    csv_response = client.post(f"{URL}/{version['id']}/download?format=csv", json=fixed)
    assert (
        csv_response.status_code == 200
        and csv_response.headers["cache-control"] == "no-store"
    )
    assert (
        csv_response.headers["x-content-sha256"]
        == hashlib.sha256(csv_response.content).hexdigest()
    )
    parsed = list(csv.reader(io.StringIO(csv_response.content.decode("utf-8-sig"))))
    assert parsed == [
        ["工作表", "源行", "园区", "期间", "用量(kWh)", "备注"],
        ["", "4", "松湾", "2026-08", "", "甲"],
    ]
    manifest = client.post(f"{URL}/{version['id']}/download?format=json", json=fixed)
    assert manifest.status_code == 200 and manifest.json() == first
    assert (
        client.post(
            f"{URL}/{version['id']}/query", json={**fixed, "offset": 1}
        ).status_code
        == 409
    )
    assert (
        client.post(
            f"{URL}/{version['id']}/query",
            json={"filters": [{"column": "Z", "operator": "missing"}]},
        ).status_code
        == 422
    )


def test_pinned_csv_stays_on_old_version_until_access_is_revoked(client):
    source, asset = prepare(client, kind="table")
    first = _csv(client, asset, "first", "园区,读数\n北岸,001\n")
    original = _query(client, first["id"], {})
    fixed = {**original["scope"], "expected_sha256": original["result_sha256"]}
    second = _csv(client, asset, "second", "园区,读数\n北岸,002\n")
    unpublished = _csv(client, asset, "pending", "园区,读数\n北岸,003\n", False)
    assert [row["id"] for row in client.get(URL).json()] == [second["id"]]
    assert _query(client, first["id"], fixed)["rows"] == original["rows"]
    path = client.app.state.catalog.blobs.verify(
        second["content_sha256"], second["byte_size"]
    )
    backup = path.read_bytes()
    try:
        path.write_bytes(b"?" * len(backup))
        assert [row["id"] for row in client.get(URL).json()] == [first["id"]]
        assert client.post(f"{URL}/{second['id']}/query", json={}).status_code == 409
        path.unlink()
        assert client.post(f"{URL}/{second['id']}/download", json={}).status_code == 409
    finally:
        path.write_bytes(backup)
    assert client.post(f"{URL}/{unpublished['id']}/query", json={}).status_code == 409
    assert (
        client.post(
            f"/api/v1/versions/{second['id']}/withdraw", json={"reason": "新版误发"}
        ).status_code
        == 200
    )
    assert [row["id"] for row in client.get(URL).json()] == [first["id"]]
    revoked = client.patch(
        f"/api/v1/sources/{source}/approval", json={"approved_for_use": False}
    )
    assert revoked.status_code == 200, revoked.text
    assert client.get(URL).json() == []
    for action in ("query", "download"):
        denied = client.post(f"{URL}/{first['id']}/{action}", json=fixed)
        assert denied.status_code == 409 and "北岸" not in denied.text


def _cell(address, value, kind="string", cache="not_formula", raw=None):
    decoded = {"kind": kind, "value": value}
    return {
        "address": address,
        "raw": {"value": raw},
        "decoded": decoded,
        "cached": {"status": cache, "decoded": decoded if cache == "present" else None},
    }


def test_xlsx_reads_published_workbook_cells_and_checks_withdrawal(
    client, database: Engine
):
    workbook = {
        "schema_version": "m3-xlsx-workbook-1",
        "sheets": [
            {
                "name": "月度汇总",
                "state": "visible",
                "cells": [
                    _cell("A1", "月报"),
                    _cell("A3", "园区"),
                    _cell("B3", "读数"),
                    _cell("C3", "读数"),
                    _cell("A6", "松湾"),
                    _cell("B6", "9007199254740993", "integer", raw="9007199254740993"),
                    _cell("C6", None, "null", "missing"),
                    _cell("A9", "北岸"),
                    _cell("C9", "4.5", "number", "present", "4.500"),
                ],
                "context": {
                    "declared": {"unit": "kWh", "period": "2026-08"},
                    "candidates": {},
                },
            },
            {"name": "隐藏表", "state": "hidden", "cells": [], "context": {}},
        ],
    }
    release = publish(
        client,
        registered_attempt(
            client,
            database,
            parser="xlsx-semantic",
            raw_kind="table",
            workbook=workbook,
        ),
    )
    result = _query(client, release["id"], {"sheet": "月度汇总", "header_row": 3})
    assert result["table"]["derived_release_id"] == release["id"] and result[
        "sheets"
    ] == ["月度汇总"]
    assert result["columns"] == [
        {"key": "A", "label": "园区"},
        {"key": "B", "label": "读数"},
        {"key": "C", "label": "读数"},
    ]
    assert result["context"]["declared"] == {"unit": "kWh", "period": "2026-08"}
    first, second = result["rows"]
    assert (
        first["source_row"] == 6 and first["cells"]["B"]["value"] == "9007199254740993"
    )
    assert (
        first["cells"]["C"]["kind"] == "missing_cache"
        and first["cells"]["C"]["value"] is None
    )
    assert (
        second["cells"]["C"]["address"] == "C9"
        and second["cells"]["C"]["value"] == "4.500"
    )
    assert second["cells"]["C"]["from_cache"] is True
    equal = _query(
        client,
        release["id"],
        {
            **result["scope"],
            "filters": [{"column": "C", "operator": "equals", "value": "4.5"}],
        },
    )
    assert [row["source_row"] for row in equal["rows"]] == [9]
    assert (
        client.post(
            f"{URL}/{release['id']}/query", json={"sheet": "隐藏表"}
        ).status_code
        == 422
    )
    withdrawn = client.post(
        f"/api/v1/derived-releases/{release['id']}/withdraw",
        json={"reason": "本轮检查"},
    )
    assert withdrawn.status_code == 200, withdrawn.text
    assert (
        client.post(f"{URL}/{release['id']}/download", json=result["scope"]).status_code
        == 409
    )
