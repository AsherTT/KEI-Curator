import hashlib
import json
import zipfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from threading import Event

from fastapi.testclient import TestClient

import kei.modules.knowledge as service
from kei.processing.knowledge import pdf_fragments

PREFIX = "/api/v1/knowledge"


def source(client: TestClient, name: str = "样例文档来源") -> str:
    response = client.post(
        "/api/v1/sources",
        json={"name": name, "license_name": "测试使用许可", "approved_for_use": True},
    )
    assert response.status_code == 201, response.text
    return response.json()["id"]


def asset(client: TestClient, source_id: str, name: str) -> str:
    response = client.post(
        "/api/v1/assets", json={"source_id": source_id, "name": name, "kind": "text"}
    )
    assert response.status_code == 201, response.text
    return response.json()["id"]


def version(client: TestClient, asset_id: str, content: str, key: str) -> dict:
    response = client.post(
        f"/api/v1/assets/{asset_id}/versions?filename={key}.txt",
        headers={"Idempotency-Key": key, "Content-Type": "application/octet-stream"},
        content=content.encode(),
    )
    assert response.status_code == 201, response.text
    return response.json()


def publish(client: TestClient, version_id: str) -> None:
    response = client.post(f"/api/v1/versions/{version_id}/publish")
    assert response.status_code == 200, response.text


def search(client: TestClient, q: str, limit: int = 5) -> dict:
    response = client.get(f"{PREFIX}/documents", params={"q": q, "limit": limit})
    assert response.status_code == 200, response.text
    assert response.headers["cache-control"] == "no-store"
    return response.json()


def rebuild(client: TestClient) -> dict:
    response = client.post(f"{PREFIX}/index/rebuild")
    assert response.status_code == 200, response.text
    return response.json()


def test_chinese_keywords_and_exact_fixed_download(client: TestClient) -> None:
    original = (
        "巡检手册总则。\n\n热成像检查逆变器 INV-204，异常编号ＡＺ９。\n第二行保留原样。"
    )
    doc = version(
        client, asset(client, source(client), "设备巡检"), original, "guidance"
    )
    publish(client, doc["id"])
    assert search(client, "热成像") == {"index": None, "results": []}
    built = rebuild(client)
    assert built["indexed_documents"] == 1
    expected = original.split("\n\n")[1]
    cases = [
        "热成像",
        "逆变器 inv-204",
        "INV-204",
        "az9",
        "逆",
    ]
    for query in cases:
        (hit,) = search(client, query)["results"]
        assert hit["excerpt"] == expected
        location = hit["location"]
        assert (
            location["paragraph"],
            location["char_start"],
            location["char_end"],
        ) == (2, 0, len(expected))
    assert search(client, "无对应设备")["results"] == []
    assert search(client, "%_")["results"] == []
    assert client.get(f"{PREFIX}/documents", params={"q": "　 "}).status_code == 422
    assert (
        client.get(
            f"{PREFIX}/documents",
            params={"q": "巡检"},
            headers={"Sec-Fetch-Site": "cross-site"},
        ).status_code
        == 403
    )

    citation_id = search(client, "INV-204")["results"][0]["id"]
    response = client.get(f"{PREFIX}/citations/{citation_id}/download")
    assert response.status_code == 200
    assert response.headers["cache-control"] == "no-store"
    assert (
        response.headers["x-content-sha256"]
        == hashlib.sha256(response.content).hexdigest()
    )
    assert response.json()["version_id"] == doc["id"]
    assert response.json()["excerpt"] == expected
    assert client.get(f"{PREFIX}/citations/{citation_id}").json() == response.json()
    assert rebuild(client)["generation"] != built["generation"]
    assert search(client, "INV-204")["results"][0]["id"] == citation_id


def test_newest_discovery_and_live_withdrawal_and_source_access(
    client: TestClient,
) -> None:
    source_id = source(client)
    manual = asset(client, source_id, "巡检规程")
    old = version(client, manual, "巡检规程，旧版内容。", "one")
    current = version(client, manual, "巡检规程，新版内容。", "two")
    bad = version(client, manual, "", "broken")
    publish(client, old["id"])
    assert bad["status"] == "quarantined"
    rebuild(client)
    (prior_hit,) = search(client, "巡检")["results"]
    assert prior_hit["version_id"] == old["id"]
    assert search(client, "新版内容")["results"] == []
    publish(client, current["id"])
    rebuild(client)
    assert search(client, "旧版内容")["results"] == []
    (hit,) = search(client, "巡检")["results"]
    assert hit["version_id"] == current["id"]
    fixed = f"{PREFIX}/citations/{hit['id']}"
    assert client.get(f"{PREFIX}/citations/{prior_hit['id']}").status_code == 200
    response = client.post(
        f"/api/v1/versions/{current['id']}/withdraw", json={"reason": "版本更新"}
    )
    assert response.status_code == 200, response.text
    assert search(client, "巡检")["results"] == [prior_hit]
    for path in (fixed, f"{fixed}/download"):
        response = client.get(path)
        assert response.status_code == 409 and "新版内容" not in response.text

    response = client.patch(
        f"/api/v1/sources/{source_id}/approval",
        json={"approved_for_use": False, "license_name": "测试使用许可"},
    )
    assert response.status_code == 200
    assert search(client, "巡检")["results"] == []
    assert (
        client.get(f"{PREFIX}/citations/{prior_hit['id']}/download").status_code == 409
    )
    assert client.get(f"/api/v1/versions/{old['id']}/download").status_code == 409
    assert rebuild(client)["indexed_documents"] == 0
    assert client.get(f"{PREFIX}/citations/{prior_hit['id']}").status_code == 404


def test_failed_rebuild_keeps_previous_generation_and_rejects_missing_content(
    client: TestClient,
) -> None:
    origin = source(client)
    good = version(
        client, asset(client, origin, "可用资料"), "许可仍有效的资料", "good"
    )
    publish(client, good["id"])
    built = rebuild(client)
    prior = search(client, "仍有效")
    damaged = version(
        client, asset(client, origin, "完整性测试"), "摘要校验文本", "damaged"
    )
    publish(client, damaged["id"])
    rebuild(client)
    before = search(client, "仍有效")
    (match,) = search(client, "摘要校验")["results"]
    blobs = client.app.state.catalog.blobs
    path = blobs.path_for(damaged["content_sha256"])
    original = path.read_bytes()
    path.unlink()
    assert client.get(f"{PREFIX}/citations/{match['id']}/download").status_code == 409
    assert search(client, "摘要校验")["results"] == []
    path.write_bytes(b"corrupted")
    assert client.get(f"{PREFIX}/citations/{match['id']}").status_code == 409
    assert search(client, "摘要校验")["results"] == []
    assert client.post(f"{PREFIX}/index/rebuild").status_code == 409
    assert search(client, "仍有效") == before
    assert before["index"]["generation"] != built["generation"]
    path.write_bytes(original)
    rebuild(client)
    assert search(client, "仍有效")["results"] == prior["results"]
    assert search(client, "摘要校验")["results"] == [match]


def test_search_fills_limit_after_an_unavailable_batch(client: TestClient) -> None:
    owner = source(client)
    lost = version(
        client,
        asset(client, owner, "将缺失的记录"),
        "\n\n".join(f"巡检锚点 记录 {i}" for i in range(32)),
        "lost",
    )
    available = version(
        client,
        asset(client, owner, "仍可用的记录"),
        "\n\n".join([f"占位段 {i}" for i in range(32)] + ["巡检锚点 可用"]),
        "available",
    )
    publish(client, lost["id"])
    publish(client, available["id"])
    rebuild(client)
    assert search(client, "巡检锚点", limit=1)["results"][0]["version_id"] == lost["id"]
    client.app.state.catalog.blobs.path_for(lost["content_sha256"]).unlink()
    (hit,) = search(client, "巡检锚点", limit=1)["results"]
    assert hit["version_id"] == available["id"]
    assert hit["location"]["paragraph"] == 33


def test_search_falls_back_to_an_intact_indexed_version(client: TestClient) -> None:
    manual = asset(client, source(client), "同一资料")
    old = version(client, manual, "版本定位 旧版专用词", "old")
    new = version(client, manual, "版本定位 新版专用词", "new")
    publish(client, old["id"])
    publish(client, new["id"])
    rebuild(client)
    (fixed_new,) = search(client, "版本定位")["results"]
    assert fixed_new["version_id"] == new["id"]
    assert search(client, "旧版专用词")["results"] == []
    path = client.app.state.catalog.blobs.path_for(new["content_sha256"])
    original = path.read_bytes()
    path.unlink()
    assert client.get(f"/api/v1/versions/{old['id']}/download").status_code == 200
    assert client.get(f"{PREFIX}/citations/{fixed_new['id']}").status_code == 409
    for query in ("版本定位", "旧版专用词"):
        (hit,) = search(client, query, limit=1)["results"]
        assert hit["version_id"] == old["id"]
    path.write_bytes(original)
    assert search(client, "版本定位")["results"] == [fixed_new]
    assert search(client, "旧版专用词")["results"] == []


def test_rebuild_serializes_and_readers_keep_previous_snapshot(
    client: TestClient, monkeypatch
) -> None:
    origin = source(client)
    before_doc = version(client, asset(client, origin, "快照"), "旧构建 世代", "first")
    publish(client, before_doc["id"])
    rebuild(client)
    previous = search(client, "世代")
    new_doc = version(client, asset(client, origin, "增量"), "新构建 世代", "second")
    publish(client, new_doc["id"])
    entered, release = Event(), Event()
    extract = service.text_fragments

    def paused(path: Path):
        entered.set()
        assert release.wait(12)
        yield from extract(path)

    monkeypatch.setattr(service, "text_fragments", paused)
    with ThreadPoolExecutor(max_workers=1) as pool:
        pending = pool.submit(rebuild, client)
        try:
            assert entered.wait(10)
            response = client.post(f"{PREFIX}/index/rebuild")
            assert response.status_code == 409
            assert search(client, "世代") == previous
        finally:
            release.set()
        newer = pending.result(timeout=12)
    current = search(client, "世代")
    assert current["index"]["generation"] == newer["generation"]
    assert {hit["version_id"] for hit in current["results"]} == {
        before_doc["id"],
        new_doc["id"],
    }


def test_revocation_applies_during_and_after_an_inflight_rebuild(
    client: TestClient, monkeypatch
) -> None:
    origin = source(client)
    doc = version(client, asset(client, origin, "当前许可"), "试验权限改变", "original")
    publish(client, doc["id"])
    rebuild(client)
    (hit,) = search(client, "权限改变")["results"]
    path = f"{PREFIX}/citations/{hit['id']}"
    verified, resume = Event(), Event()
    extract = service.text_fragments

    def paused(path: Path):
        verified.set()
        assert resume.wait(12)
        yield from extract(path)

    monkeypatch.setattr(service, "text_fragments", paused)
    with ThreadPoolExecutor(max_workers=1) as pool:
        pending = pool.submit(rebuild, client)
        try:
            assert verified.wait(10)
            response = client.patch(
                f"/api/v1/sources/{origin}/approval",
                json={"approved_for_use": False},
            )
            assert response.status_code == 200
            assert search(client, "权限改变")["results"] == []
            assert client.get(path + "/download").status_code == 409
        finally:
            resume.set()
        finished = pending.result(timeout=12)
    after = search(client, "权限改变")
    assert after["index"]["generation"] == finished["generation"]
    assert not after["results"]
    assert client.get(path).status_code == 409


def test_pdf_cross_page_slices_preserve_each_known_page_and_skip_unlocated(
    tmp_path: Path,
) -> None:
    path = tmp_path / "pdf-release.zip"
    text = "跨页甲段跨页乙段"
    mapping = {
        "schema_version": "m3-pdf-source-map-1",
        "items": [
            {
                "ref": "#/texts/0",
                "locations": [
                    {"page": 2, "bbox": [10, 12, 22, 24], "charspan": [0, 4]},
                    {"page": 3, "bbox": [12, 12, 24, 24], "charspan": [4, 8]},
                    {"page": 3, "bbox": [0, 0, 1, 1], "charspan": [8, 99]},
                ],
            },
            {"ref": "#/pictures/0", "locations": []},
        ],
    }
    with zipfile.ZipFile(path, "w") as archive:
        archive.writestr(
            "artifacts/docling-document.json",
            json.dumps({"texts": [{"self_ref": "#/texts/0", "text": text}]}),
        )
        archive.writestr("artifacts/source-map.json", json.dumps(mapping))
    hits = list(pdf_fragments(path))
    assert [(hit.location.page, hit.excerpt) for hit in hits] == [
        (2, "跨页甲段"),
        (3, "跨页乙段"),
    ]
    for hit in hits:
        locator = hit.location
        assert locator.text_ref == "#/texts/0"
        assert hit.excerpt == text[locator.char_start : locator.char_end]
