import io
import os
import zlib
from collections.abc import Iterator
from pathlib import Path

import pytest
from alembic import command
from alembic.config import Config
from fastapi.testclient import TestClient
from PIL import Image
from pydantic import SecretStr
from sqlalchemy import Engine, create_engine, text
from sqlalchemy.engine import make_url

from kei.bootstrap import create_app
from kei.settings import Settings


def animated_png_bytes(
    damaged: bool = False,
    misdeclared: bool = False,
    declared_frames: int | None = None,
) -> bytes:
    stream = io.BytesIO()
    Image.new("RGB", (3, 2), "red").save(
        stream,
        format="PNG",
        save_all=True,
        append_images=[Image.new("RGB", (3, 2), "blue")],
        duration=100,
        loop=0,
    )
    content = bytearray(stream.getvalue())
    if damaged:
        position = 8
        while position < len(content):
            size = int.from_bytes(content[position : position + 4], "big")
            if content[position + 4 : position + 8] == b"fdAT":
                content[position + 12] ^= 0xFF
                checksum = zlib.crc32(content[position + 4 : position + 8 + size])
                content[position + 8 + size : position + 12 + size] = checksum.to_bytes(
                    4, "big"
                )
                break
            position += size + 12
        else:
            raise AssertionError("样本未生成第二帧。")
    if misdeclared or declared_frames is not None:
        chunk_type = content.index(b"acTL")
        size = int.from_bytes(content[chunk_type - 4 : chunk_type], "big")
        count = 1 if declared_frames is None else declared_frames
        content[chunk_type + 4 : chunk_type + 8] = count.to_bytes(4, "big")
        checksum = zlib.crc32(content[chunk_type : chunk_type + 4 + size])
        content[chunk_type + 4 + size : chunk_type + 8 + size] = checksum.to_bytes(
            4, "big"
        )
    return bytes(content)


def png_chunk_bytes(kind: bytes, data: bytes) -> bytes:
    checksum = zlib.crc32(kind + data)
    return len(data).to_bytes(4, "big") + kind + data + checksum.to_bytes(4, "big")


def mpo_bytes(damaged: bool = False) -> bytes:
    stream = io.BytesIO()
    Image.new("RGB", (32, 32), (0, 100, 150)).save(
        stream,
        format="MPO",
        save_all=True,
        append_images=[Image.new("RGB", (32, 32), (80, 100, 150))],
    )
    content = stream.getvalue()
    assert b"MPF\x00" in content
    return content.replace(b"MPF\x00", b"XXXX", 1) if damaged else content


def migration_config(url: SecretStr) -> Config:
    config = Config(str(Path(__file__).parents[1] / "alembic.ini"))
    config.attributes["database_url"] = url.get_secret_value()
    return config


@pytest.fixture(scope="session")
def database_url() -> SecretStr:
    value = os.environ.get("KEI_TEST_DATABASE_URL")
    if not value:
        pytest.fail(
            "缺少独立 PostgreSQL 测试库；请初始化数据库并从 backend.ps1 check 运行。"
        )
    parsed = make_url(value)
    if parsed.database != "kei_curator_test":
        pytest.fail("为避免清理业务数据，集成测试只允许 kei_curator_test 数据库。")
    secret = SecretStr(value)
    command.upgrade(migration_config(secret), "head")
    return secret


@pytest.fixture
def database(database_url: SecretStr) -> Iterator[Engine]:
    engine = create_engine(database_url.get_secret_value(), pool_pre_ping=True)
    with engine.begin() as connection:
        connection.execute(
            text(
                "TRUNCATE curator_tasks, document_citations, document_index, "
                "acquisition_attempts, upstream_observations, "
                "acquisition_tasks, "
                "subscription_check_attempts, subscription_checks, subscriptions, "
                "derived_releases, processing_reviews, "
                "processing_artifacts, processing_attempts, processing_runs, "
                "publication_events, asset_versions, assets, sources "
                "RESTART IDENTITY"
            )
        )
    try:
        yield engine
    finally:
        engine.dispose()


@pytest.fixture
def client(database: Engine, tmp_path: Path) -> Iterator[TestClient]:
    settings = Settings(
        database_url=database.url.render_as_string(hide_password=False),
        storage_root=tmp_path / "objects",
    )
    with TestClient(
        create_app(settings), base_url="http://127.0.0.1", client=("127.0.0.1", 50000)
    ) as connection:
        yield connection
