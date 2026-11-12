import hashlib
import io
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from uuid import UUID

import pytest
from alembic import command
from conftest import animated_png_bytes, migration_config, mpo_bytes
from fastapi.testclient import TestClient
from PIL import Image
from pydantic import SecretStr
from sqlalchemy import Engine, event, func, inspect, select
from sqlalchemy.orm import Session

from kei.adapters.database import PublicationEvent
from kei.bootstrap import create_app
from kei.contracts.catalog import ImportMetadata
from kei.modules.catalog import Catalog
from kei.settings import Settings


def prepare(
    client: TestClient, kind: str = "text", approved: bool = True
) -> tuple[str, str]:
    source = client.post(
        "/api/v1/sources",
        json={
            "name": "测试来源",
            "origin_url": "https://example.test/dataset",
            "license_name": "CC0-1.0" if approved else None,
            "approved_for_use": approved,
        },
    )
    assert source.status_code == 201, source.text
    source_id = source.json()["id"]
    asset = client.post(
        "/api/v1/assets",
        json={
            "source_id": source_id,
            "name": "测试资产",
            "kind": kind,
        },
    )
    assert asset.status_code == 201, asset.text
    return source_id, asset.json()["id"]


def upload(
    client: TestClient,
    asset_id: str,
    content: bytes,
    key: str = "first",
    **metadata: str,
):
    return client.post(
        f"/api/v1/assets/{asset_id}/versions",
        params={"filename": "sample.txt", **metadata},
        headers={"Content-Type": "application/octet-stream", "Idempotency-Key": key},
        content=content,
    )


def image_bytes(format: str = "PNG") -> bytes:
    stream = io.BytesIO()
    Image.new("RGB", (3, 2), "red").save(stream, format=format)
    return stream.getvalue()


@pytest.mark.parametrize(
    "kind,content",
    [
        ("text", "来源资料\n第二行".encode()),
        ("table", b"identifier,value\n001,010\n"),
        ("table", b"value\n" + b"x" * 131_073 + b"\n"),
        ("image", image_bytes()),
        ("image", image_bytes("JPEG")),
    ],
)
def test_import_publish_and_fixed_download(
    client: TestClient, kind: str, content: bytes
) -> None:
    _, asset = prepare(client, kind)
    response = upload(client, asset, content)
    assert response.status_code == 201, response.text
    version = response.json()
    assert version["status"] == "ready"
    assert version["source_published_at"] is None
    assert version["upstream_version"] is None
    assert not version["download_allowed"]
    version_id = version["id"]
    assert client.get(f"/api/v1/versions/{version_id}/download").status_code == 409
    assert (
        client.post(f"/api/v1/versions/{version_id}/publish").json()["status"]
        == "published"
    )
    download = client.get(f"/api/v1/versions/{version_id}/download")
    assert download.status_code == 200
    assert download.content == content
    assert download.headers["X-Content-SHA256"] == hashlib.sha256(content).hexdigest()
    assert download.headers["X-Content-Type-Options"] == "nosniff"
    assert client.get(f"/api/v1/assets/{asset}/published").json()["id"] == version_id


def test_license_unknown_and_source_revocation(client: TestClient) -> None:
    rejected = client.post(
        "/api/v1/sources", json={"name": "未知", "approved_for_use": True}
    )
    assert rejected.status_code == 422
    source_id, asset = prepare(client, approved=False)
    version = upload(client, asset, b"content").json()["id"]
    assert client.post(f"/api/v1/versions/{version}/publish").status_code == 409
    approved = client.patch(
        f"/api/v1/sources/{source_id}/approval",
        json={
            "approved_for_use": True,
            "license_name": "CC0-1.0",
        },
    )
    assert approved.status_code == 200
    assert client.post(f"/api/v1/versions/{version}/publish").status_code == 200
    revoked = client.patch(
        f"/api/v1/sources/{source_id}/approval", json={"approved_for_use": False}
    )
    assert revoked.json()["license_name"] == "CC0-1.0"
    assert client.get(f"/api/v1/versions/{version}/download").status_code == 409
    assert not client.get(f"/api/v1/versions/{version}").json()["download_allowed"]
    assert client.get(f"/api/v1/assets/{asset}/published").status_code == 404


def test_idempotency_and_metadata_conflict(client: TestClient) -> None:
    _, asset = prepare(client)
    first = upload(client, asset, b"data", upstream_version="v1").json()
    same = upload(client, asset, b"data", upstream_version="v1").json()
    assert same["id"] == first["id"]
    assert upload(client, asset, b"other", upstream_version="v1").status_code == 409
    assert upload(client, asset, b"data", upstream_version="v2").status_code == 409
    newer = upload(
        client, asset, b"data", key="new-request", upstream_version="v2"
    ).json()
    assert newer["id"] != first["id"]
    assert newer["content_sha256"] == first["content_sha256"]
    assert newer["number"] == 2


@pytest.mark.parametrize(
    "kind,bad",
    [
        ("text", b"\xff"),
        ("text", b" \n"),
        ("table", b"a,b\n1\n"),
        ("image", b"not an image"),
        ("image", image_bytes()[:40]),
        ("image", image_bytes()[:-12]),
        ("image", image_bytes("JPEG")[:-2]),
        ("image", animated_png_bytes()),
        ("image", animated_png_bytes(damaged=True)),
        ("image", animated_png_bytes(damaged=True, misdeclared=True)),
        ("image", animated_png_bytes(declared_frames=0)),
        ("image", animated_png_bytes(declared_frames=0x80000001)),
        ("image", animated_png_bytes(misdeclared=True)),
        ("image", mpo_bytes()),
        ("image", mpo_bytes(damaged=True)),
        ("image", image_bytes("JPEG") + image_bytes("JPEG")),
    ],
)
def test_bad_version_does_not_replace_published(
    client: TestClient, kind: str, bad: bytes
) -> None:
    _, asset = prepare(client, kind)
    valid = {"text": b"text", "table": b"a,b\n1,2\n", "image": image_bytes()}[kind]
    good = upload(client, asset, valid).json()["id"]
    assert client.post(f"/api/v1/versions/{good}/publish").status_code == 200
    rejected = upload(client, asset, bad, key="second").json()
    assert rejected["status"] == "quarantined"
    assert not rejected["quality"]["passed"]
    assert client.post(f"/api/v1/versions/{rejected['id']}/publish").status_code == 409
    assert client.get(f"/api/v1/versions/{rejected['id']}/download").status_code == 409
    assert client.get(f"/api/v1/assets/{asset}/published").json()["id"] == good


def test_withdrawal_and_publication_events(
    client: TestClient, database: Engine
) -> None:
    _, asset = prepare(client)
    old = upload(client, asset, b"old").json()["id"]
    new = upload(client, asset, b"new", key="second").json()["id"]
    for version in (old, new):
        for _ in range(2):
            assert client.post(f"/api/v1/versions/{version}/publish").status_code == 200
    for _ in range(2):
        result = client.post(
            f"/api/v1/versions/{new}/withdraw", json={"reason": "来源修订"}
        )
        assert result.json()["status"] == "withdrawn"
    assert client.post(f"/api/v1/versions/{new}/publish").status_code == 409
    assert client.get(f"/api/v1/versions/{new}/download").status_code == 409
    assert client.get(f"/api/v1/assets/{asset}/published").json()["id"] == old
    with Session(database) as session:
        assert session.scalar(select(func.count()).select_from(PublicationEvent)) == 3


def test_corruption_blocks_publish_and_download(client: TestClient) -> None:
    _, asset = prepare(client)
    version = upload(client, asset, b"original").json()
    catalog: Catalog = client.app.state.catalog
    path = catalog.blobs.path_for(version["content_sha256"])
    path.write_bytes(b"tampered")
    assert client.post(f"/api/v1/versions/{version['id']}/publish").status_code == 503
    assert client.get(f"/api/v1/versions/{version['id']}").json()["status"] == "ready"
    path.write_bytes(b"original")
    assert client.post(f"/api/v1/versions/{version['id']}/publish").status_code == 200
    path.unlink()
    assert client.get(f"/api/v1/versions/{version['id']}/download").status_code == 503
    assert upload(client, asset, b"changed", key="new").status_code == 201


@pytest.mark.parametrize(
    "filename", ["../secret", "C:\\secret", "dir/file", ".", "a\nb"]
)
def test_filename_cannot_be_a_path(client: TestClient, filename: str) -> None:
    _, asset = prepare(client)
    assert upload(client, asset, b"content", filename=filename).status_code == 422
    assert client.get(f"/api/v1/assets/{asset}/versions").json() == []


def test_stream_limit_rejects_before_storage(
    client: TestClient, database_url: SecretStr, tmp_path: Path
) -> None:
    _, asset = prepare(client)
    settings = Settings(
        database_url=database_url.get_secret_value(),
        storage_root=tmp_path / "limited",
        max_upload_bytes=64,
    )
    with TestClient(
        create_app(settings), base_url="http://127.0.0.1", client=("127.0.0.1", 50000)
    ) as limited:
        response = limited.post(
            f"/api/v1/assets/{asset}/versions",
            params={"filename": "big.txt"},
            headers={
                "Content-Type": "application/octet-stream",
                "Idempotency-Key": "large",
            },
            content=iter([b"a" * 32, b"b" * 32, b"c"]),
        )
    assert response.status_code == 413
    assert not settings.storage_root.exists()
    assert client.get(f"/api/v1/assets/{asset}/versions").json() == []


@pytest.mark.parametrize("same_key", [True, False])
def test_concurrent_imports_have_stable_ids_and_numbers(
    client: TestClient, same_key: bool
) -> None:
    _, asset = prepare(client)
    catalog: Catalog = client.app.state.catalog

    def run(index: int):
        return catalog.import_version(
            UUID(asset),
            b"same bytes",
            "same" if same_key else f"key-{index}",
            ImportMetadata(filename="data.txt"),
        )

    with ThreadPoolExecutor(max_workers=4) as workers:
        versions = list(workers.map(run, range(6)))
    if same_key:
        assert len({version.id for version in versions}) == 1
        assert {version.number for version in versions} == {1}
    else:
        assert len({version.id for version in versions}) == 6
        assert {version.number for version in versions} == set(range(1, 7))


def test_timestamp_requires_timezone_and_preserves_source_time(
    client: TestClient,
) -> None:
    _, asset = prepare(client)
    assert (
        upload(
            client, asset, b"a", source_published_at="2025-01-01T00:00:00"
        ).status_code
        == 422
    )
    response = upload(
        client, asset, b"a", source_published_at="2025-01-01T08:00:00+08:00"
    )
    assert response.status_code == 201
    assert response.json()["source_published_at"] == "2025-01-01T00:00:00Z"


def test_database_unavailable_is_not_healthy_data_service(tmp_path: Path) -> None:
    settings = Settings(
        database_url="postgresql+psycopg://unavailable@127.0.0.1:1/missing",
        storage_root=tmp_path / "none",
    )
    with TestClient(
        create_app(settings), base_url="http://127.0.0.1", client=("127.0.0.1", 50000)
    ) as client:
        assert client.get("/api/v1/health").status_code == 200
        response = client.get("/api/v1/sources")
    assert response.status_code == 503
    assert response.json() == {"detail": "数据库暂不可用。"}


def test_storage_failure_does_not_register_a_version(
    client: TestClient, database_url: SecretStr, tmp_path: Path
) -> None:
    _, asset = prepare(client)
    blocked = tmp_path / "not-a-directory"
    blocked.write_text("不可作为存储目录", encoding="utf-8")
    settings = Settings(
        database_url=database_url.get_secret_value(), storage_root=blocked
    )
    with TestClient(
        create_app(settings), base_url="http://127.0.0.1", client=("127.0.0.1", 50000)
    ) as broken:
        assert upload(broken, asset, b"content").status_code == 503
    assert client.get(f"/api/v1/assets/{asset}/versions").json() == []
    assert client.get(f"/api/v1/assets/{asset}/published").status_code == 404


def test_migration_roundtrip_matches_models(
    database: Engine, database_url: SecretStr
) -> None:
    config = migration_config(database_url)
    command.downgrade(config, "base")
    assert "asset_versions" not in inspect(database).get_table_names()
    command.upgrade(config, "head")
    assert "asset_versions" in inspect(database).get_table_names()
    command.check(config)


def test_asset_catalog_search_and_pagination(client: TestClient) -> None:
    source, _ = prepare(client)
    names = [
        ("ALPHA 100%_", "text"),
        ("alpha 第二项", "table"),
        ("其他图片", "image"),
        ("literal underscore_", "text"),
    ]
    ids = []
    for name, kind in names:
        created = client.post(
            "/api/v1/assets",
            json={"source_id": source, "name": name, "kind": kind},
        )
        assert created.status_code == 201, created.text
        ids.append(created.json()["id"])
    result = client.get("/api/v1/catalog/assets", params={"q": "AlPhA"})
    assert result.status_code == 200, result.text
    assert result.json()["total"] == 2
    assert {row["asset"]["id"] for row in result.json()["items"]} == set(ids[:2])
    for query, expected in [("%", ids[:1]), ("_", [ids[0], ids[3]])]:
        page = client.get("/api/v1/catalog/assets", params={"q": query}).json()
        assert page["total"] == len(expected)
        assert {row["asset"]["id"] for row in page["items"]} == set(expected)
    page = client.get(
        "/api/v1/catalog/assets", params={"q": "alpha", "kind": "table"}
    ).json()
    assert page["total"] == 1
    assert page["items"][0]["asset"]["id"] == ids[1]
    assert (
        client.get("/api/v1/catalog/assets", params={"q": "测试来源"}).json()["total"]
        == 0
    )
    first = client.get(
        "/api/v1/catalog/assets", params={"q": "alpha", "limit": 1}
    ).json()
    second = client.get(
        "/api/v1/catalog/assets", params={"q": "alpha", "limit": 1, "offset": 1}
    ).json()
    assert first["total"] == second["total"] == 2
    assert first["limit"] == second["limit"] == 1
    assert first["offset"] == 0
    assert second["offset"] == 1
    assert first["items"][0]["asset"]["id"] != second["items"][0]["asset"]["id"]
    beyond = client.get(
        "/api/v1/catalog/assets", params={"q": "alpha", "offset": 2}
    ).json()
    assert beyond["items"] == []
    assert beyond["total"] == 2


@pytest.mark.parametrize("latest_state", ["quarantined", "withdrawn"])
def test_asset_catalog_retains_older_deliverable_version(
    client: TestClient, latest_state: str
) -> None:
    source, asset = prepare(client)
    old = upload(client, asset, b"old").json()
    assert client.post(f"/api/v1/versions/{old['id']}/publish").status_code == 200
    newest = upload(
        client,
        asset,
        b"\xff" if latest_state == "quarantined" else b"new",
        key="new",
    ).json()
    if latest_state == "withdrawn":
        assert (
            client.post(f"/api/v1/versions/{newest['id']}/publish").status_code == 200
        )
        assert (
            client.post(
                f"/api/v1/versions/{newest['id']}/withdraw", json={"reason": "来源修订"}
            ).status_code
            == 200
        )
    response = client.get("/api/v1/catalog/assets", params={"status": latest_state})
    assert response.status_code == 200, response.text
    page = response.json()
    assert page["total"] == 1
    item = page["items"][0]
    assert item["source"]["id"] == source
    assert item["latest_version"]["id"] == newest["id"]
    assert item["latest_version"]["status"] == latest_state
    assert not item["latest_version"]["download_allowed"]
    assert item["deliverable_version"]["id"] == old["id"]
    assert item["deliverable_version"]["download_allowed"]
    assert (
        client.get("/api/v1/catalog/assets", params={"status": "published"}).json()[
            "total"
        ]
        == 0
    )
    assert (
        client.post(
            f"/api/v1/versions/{old['id']}/withdraw", json={"reason": "全部撤回"}
        ).status_code
        == 200
    )
    assert (
        client.get("/api/v1/catalog/assets").json()["items"][0]["deliverable_version"]
        is None
    )


def test_asset_catalog_filters_latest_state_and_live_source_gate(
    client: TestClient,
) -> None:
    expected: dict[str, set[str]] = {}
    revoked_version = None
    for state in ["empty", "ready", "quarantined", "published", "withdrawn", "revoked"]:
        source, asset = prepare(client)
        status = "published" if state == "revoked" else state
        expected.setdefault(status, set()).add(asset)
        if state == "empty":
            continue
        version = upload(
            client, asset, b"\xff" if state == "quarantined" else b"data"
        ).json()
        if state in ("published", "withdrawn", "revoked"):
            assert (
                client.post(f"/api/v1/versions/{version['id']}/publish").status_code
                == 200
            )
        if state == "withdrawn":
            assert (
                client.post(
                    f"/api/v1/versions/{version['id']}/withdraw",
                    json={"reason": "来源修订"},
                ).status_code
                == 200
            )
        if state == "revoked":
            assert (
                client.patch(
                    f"/api/v1/sources/{source}/approval",
                    json={"approved_for_use": False},
                ).status_code
                == 200
            )
            revoked_version = version["id"]
    page = client.get("/api/v1/catalog/assets").json()
    assert page["total"] == 6
    assert len(page["items"]) == 6
    for status, ids in expected.items():
        filtered = client.get(
            "/api/v1/catalog/assets", params={"status": status}
        ).json()
        assert filtered["total"] == len(ids)
        assert {row["asset"]["id"] for row in filtered["items"]} == ids
        for row in filtered["items"]:
            if status == "empty":
                assert row["latest_version"] is None
            else:
                assert row["latest_version"]["status"] == status
            if not row["source"]["approved_for_use"]:
                assert row["latest_version"]["id"] == revoked_version
                assert not row["latest_version"]["download_allowed"]
                assert row["deliverable_version"] is None


def test_asset_catalog_does_not_query_each_asset_separately(
    client: TestClient,
) -> None:
    for index in range(5):
        _, asset = prepare(client)
        for number in range(3):
            version = upload(client, asset, b"data", key=f"{index}-{number}").json()
            assert (
                client.post(f"/api/v1/versions/{version['id']}/publish").status_code
                == 200
            )
    catalog: Catalog = client.app.state.catalog
    engine = catalog.sessions.kw["bind"]
    selects: list[str] = []

    def record_query(connection, cursor, statement, parameters, context, executemany):
        if statement.lstrip().upper().startswith("SELECT"):
            selects.append(statement)

    event.listen(engine, "before_cursor_execute", record_query)
    try:
        response = client.get("/api/v1/catalog/assets")
    finally:
        event.remove(engine, "before_cursor_execute", record_query)
    assert response.status_code == 200, response.text
    assert response.json()["total"] == 5
    assert len(selects) <= 3


@pytest.mark.parametrize(
    "params",
    [
        {"q": "x" * 201},
        {"kind": "video"},
        {"status": "missing"},
        {"limit": 0},
        {"limit": 101},
        {"offset": -1},
    ],
)
def test_asset_catalog_validates_filters(client: TestClient, params: dict) -> None:
    assert client.get("/api/v1/catalog/assets", params=params).status_code == 422
