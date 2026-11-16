"""M3-Q1继续保守隔离容错JPEG，仅把容器与实际解码错误区分。"""

import io
from uuid import UUID

import pytest
from PIL import Image
from sqlalchemy.orm import Session
from test_catalog import prepare, upload

from kei.adapters.database import AssetVersion
from kei.processing.quality import inspect_content


def jpeg() -> bytes:
    stream = io.BytesIO()
    Image.new("RGB", (8, 8), "green").save(stream, "JPEG")
    return stream.getvalue()


@pytest.mark.parametrize("junk", [b"\x00", b"\xff\x00"])
def test_tolerant_decoder_does_not_override_jpeg_container_gate(junk):
    original = jpeg()
    # 放在APP0段之后，保留Pillow最初识别JPEG需要的文件前缀。
    boundary = 4 + int.from_bytes(original[4:6], "big")
    content = original[:boundary] + junk + original[boundary:]
    with Image.open(io.BytesIO(content)) as image:
        image.load()
        assert image.size == (8, 8)
    _, report = inspect_content(content, "image")
    assert not report.passed
    assert report.rule_version == "m3-image-1"
    assert [c.code for c in report.checks if not c.passed] == ["image.jpeg_structure"]
    assert content == original[:boundary] + junk + original[boundary:]


def test_missing_jpeg_end_is_structure_failure_and_no_truncation():
    content = jpeg()[:-2]
    _, report = inspect_content(content, "image")
    assert not report.passed
    assert [c.code for c in report.checks if not c.passed] == ["image.jpeg_structure"]


def test_valid_container_with_undecodable_image_has_decode_diagnostic():
    _, report = inspect_content(b"\xff\xd8\xff\xd9", "image")
    assert not report.passed
    assert [c.code for c in report.checks if not c.passed] == ["image.decode"]


def test_standard_jpeg_and_marker_fill_still_decode_with_new_image_rule():
    content = jpeg()
    # T.81允许标记前FF填充，区别于扫描外的FF00和任意junk。
    for body in (content, content[:2] + b"\xff" + content[2:]):
        media, report = inspect_content(body, "image")
        assert media == "image/jpeg" and report.passed
        assert report.rule_version == "m3-image-1"
    _, text = inspect_content(b"example", "text")
    _, table = inspect_content(b"a\n1\n", "table")
    assert text.rule_version == table.rule_version == "m1-basic-4"


def test_new_image_rule_does_not_rewrite_stored_reports_or_same_key_retry(
    client, database
):
    _, asset = prepare(client, "image")
    content = jpeg()
    first = upload(
        client, asset, content, key="historical-image", filename="sample.jpg"
    )
    assert first.status_code == 201
    version = first.json()
    assert version["quality"]["rule_version"] == "m3-image-1"
    # 模拟旧版本已保存的报告，不重算历史原件。
    with Session(database) as session, session.begin():
        stored = session.get(AssetVersion, UUID(version["id"]))
        stored.quality_report = {**stored.quality_report, "rule_version": "m1-basic-4"}
    same = upload(client, asset, content, key="historical-image", filename="sample.jpg")
    assert same.status_code == 201 and same.json()["id"] == version["id"]
    assert same.json()["quality"]["rule_version"] == "m1-basic-4"
    fresh = upload(client, asset, content, key="new-image", filename="sample.jpg")
    assert fresh.status_code == 201 and fresh.json()["id"] != version["id"]
    assert fresh.json()["quality"]["rule_version"] == "m3-image-1"
    assert (
        client.get(f"/api/v1/versions/{version['id']}").json()["quality"][
            "rule_version"
        ]
        == "m1-basic-4"
    )
