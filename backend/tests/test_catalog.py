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
from sqlalchemy import Engine, func, inspect, select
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
    with TestClient(create_app(settings)) as limited:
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
    with TestClient(create_app(settings)) as client:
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
    with TestClient(create_app(settings)) as broken:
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
