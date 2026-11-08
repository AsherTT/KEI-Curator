import io

import pytest
from conftest import animated_png_bytes
from PIL import Image

from kei.processing.quality import inspect_content


@pytest.mark.parametrize(
    "content,passed",
    [
        (b"a,b\n1,2\n", True),
        (b"a,a\n1,2\n", False),
        (b",b\n1,2\n", False),
        (b"a,b\n", False),
        (b'a,b\n"unfinished,2\n', False),
        (b"a,b\n1,2,3\n", False),
        (b"a,b\n,\n", False),
        (b"", False),
    ],
)
def test_csv_contract(content: bytes, passed: bool) -> None:
    _, report = inspect_content(content, "table")
    assert report.passed is passed
    assert report.rule_version == "m1-basic-2"


def test_other_image_formats_are_not_silently_accepted() -> None:
    output = io.BytesIO()
    Image.new("RGB", (2, 2)).save(output, format="GIF")
    _, report = inspect_content(output.getvalue(), "image")
    assert not report.passed
    assert any(c.code == "image.format" and not c.passed for c in report.checks)


@pytest.mark.parametrize("damage", ["missing_end", "missing_crc", "bad_crc"])
def test_damaged_png_is_rejected(damage: str) -> None:
    output = io.BytesIO()
    Image.new("RGB", (3, 2), "red").save(output, format="PNG")
    content = output.getvalue()
    if damage == "missing_end":
        content = content[:-12]
    elif damage == "missing_crc":
        content = content[:-4]
    else:
        damaged = bytearray(content)
        chunk_type = content.index(b"IDAT")
        chunk_size = int.from_bytes(content[chunk_type - 4 : chunk_type], "big")
        damaged[chunk_type + 4 + chunk_size] ^= 1
        content = bytes(damaged)
    _, report = inspect_content(content, "image")
    assert not report.passed
    assert any(c.code == "image.decode" and not c.passed for c in report.checks)


@pytest.mark.parametrize("damaged", [False, True])
def test_multiframe_png_is_not_accepted_as_a_static_image(damaged: bool) -> None:
    content = animated_png_bytes(damaged)
    with Image.open(io.BytesIO(content)) as image:
        assert image.format == "PNG"
        assert image.n_frames == 2
        if damaged:
            with pytest.raises(OSError):
                image.seek(1)
                image.load()
    _, report = inspect_content(content, "image")
    assert not report.passed
    assert any(c.code == "image.frames" and not c.passed for c in report.checks)


@pytest.mark.parametrize("character", ["x", "文"])
def test_valid_long_csv_field_is_not_rejected_by_parser_default(character: str) -> None:
    content = ("value\n" + character * 131_073 + "\n").encode("utf-8")
    _, report = inspect_content(content, "table")
    assert report.passed


def test_apng_with_misdeclared_frame_count_is_not_accepted() -> None:
    content = animated_png_bytes(damaged=True, misdeclared=True)
    with Image.open(io.BytesIO(content)) as image:
        assert image.n_frames == 1
        assert image.get_format_mimetype() == "image/apng"
    _, report = inspect_content(content, "image")
    assert not report.passed
    assert any(c.code == "image.frames" and not c.passed for c in report.checks)
