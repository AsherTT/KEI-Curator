import io
import struct

import pytest
from conftest import animated_png_bytes, mpo_bytes, png_chunk_bytes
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
    assert report.rule_version == "m1-basic-4"


def test_other_image_formats_are_not_silently_accepted() -> None:
    output = io.BytesIO()
    Image.new("RGB", (2, 2)).save(output, format="GIF")
    _, report = inspect_content(output.getvalue(), "image")
    assert not report.passed
    assert any(c.code == "image.format" and not c.passed for c in report.checks)


@pytest.mark.parametrize(
    "damage", ["missing_end", "missing_crc", "bad_crc", "bad_iend_crc"]
)
def test_damaged_png_is_rejected(damage: str) -> None:
    output = io.BytesIO()
    Image.new("RGB", (3, 2), "red").save(output, format="PNG")
    content = output.getvalue()
    if damage == "missing_end":
        content = content[:-12]
    elif damage == "missing_crc":
        content = content[:-4]
    elif damage == "bad_iend_crc":
        content = content[:-1] + bytes([content[-1] ^ 1])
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
    # 超过旧解析器默认的 131072 字符上限，中文同样按字符而非字节计数。
    content = ("value\n" + character * 131_073 + "\n").encode("utf-8")
    _, report = inspect_content(content, "table")
    assert report.passed


@pytest.mark.parametrize("damaged", [False, True])
def test_apng_with_misdeclared_frame_count_is_not_accepted(damaged: bool) -> None:
    content = animated_png_bytes(damaged=damaged, misdeclared=True)
    with Image.open(io.BytesIO(content)) as image:
        assert image.n_frames == 1
        assert image.get_format_mimetype() == "image/apng"
    _, report = inspect_content(content, "image")
    assert not report.passed
    assert any(c.code == "image.frames" and not c.passed for c in report.checks)


@pytest.mark.parametrize("count", [0, 0x80000001])
def test_invalid_animation_count_cannot_fall_back_to_static_png(count: int) -> None:
    _, report = inspect_content(animated_png_bytes(declared_frames=count), "image")
    assert not report.passed
    assert any(c.code == "image.frames" and not c.passed for c in report.checks)


@pytest.mark.parametrize(
    "kind,data", [(b"acTL", bytes(8)), (b"fcTL", bytes(26)), (b"fdAT", bytes(4))]
)
def test_animation_chunks_are_rejected_without_trusting_pillow_metadata(
    kind: bytes, data: bytes
) -> None:
    stream = io.BytesIO()
    Image.new("RGB", (3, 2), "red").save(stream, format="PNG")
    content = stream.getvalue()
    content = content[:-12] + png_chunk_bytes(kind, data) + content[-12:]
    _, report = inspect_content(content, "image")
    assert not report.passed
    assert any(c.code == "image.frames" and not c.passed for c in report.checks)


def test_animation_chunk_names_inside_text_are_not_animation() -> None:
    stream = io.BytesIO()
    Image.new("RGB", (3, 2), "red").save(stream, format="PNG")
    content = stream.getvalue()
    metadata = png_chunk_bytes(b"tEXt", b"note\x00acTL fcTL fdAT")
    _, report = inspect_content(content[:-12] + metadata + content[-12:], "image")
    assert report.passed


def test_extra_chunks_after_iend_cannot_hide_behind_another_iend() -> None:
    stream = io.BytesIO()
    Image.new("RGB", (3, 2), "red").save(stream, format="PNG")
    content = stream.getvalue()
    _, report = inspect_content(content + content[-12:], "image")
    assert not report.passed


@pytest.mark.parametrize("chunk", [b"\x00\x00\x00", b"\xff\xff\xff\xfftEXt" + bytes(4)])
def test_truncated_or_out_of_bounds_png_chunk_is_rejected(chunk: bytes) -> None:
    stream = io.BytesIO()
    Image.new("RGB", (3, 2), "red").save(stream, format="PNG")
    content = stream.getvalue()
    _, report = inspect_content(content[:-12] + chunk, "image")
    assert not report.passed
    assert any(c.code == "image.decode" and not c.passed for c in report.checks)


@pytest.mark.parametrize("damaged", [False, True])
def test_mpo_cannot_be_accepted_by_damaging_its_metadata(damaged: bool) -> None:
    _, report = inspect_content(mpo_bytes(damaged), "image")
    assert not report.passed
    assert any(c.code == "image.frames" and not c.passed for c in report.checks)


@pytest.mark.parametrize("suffix", [b"\x00", b"padding", b"\xff\xd9", mpo_bytes(True)])
def test_jpeg_trailing_data_is_not_silently_ignored(suffix: bytes) -> None:
    stream = io.BytesIO()
    Image.new("RGB", (3, 2), "red").save(stream, format="JPEG")
    _, report = inspect_content(stream.getvalue() + suffix, "image")
    assert not report.passed
    assert any(c.code == "image.frames" and not c.passed for c in report.checks)


@pytest.mark.parametrize("progressive", [False, True])
@pytest.mark.parametrize("restart", [0, 1])
def test_static_jpeg_scans_and_stuffed_bytes_remain_supported(
    progressive: bool, restart: int
) -> None:
    stream = io.BytesIO()
    pixels = bytes((index * 73 + 19) % 256 for index in range(32 * 32 * 3))
    Image.frombytes("RGB", (32, 32), pixels).save(
        stream, format="JPEG", progressive=progressive, restart_marker_blocks=restart
    )
    _, report = inspect_content(stream.getvalue(), "image")
    assert report.passed


def test_jpeg_exif_thumbnail_and_comment_markers_are_not_extra_images() -> None:
    stream = io.BytesIO()
    Image.new("RGB", (3, 2), "red").save(stream, format="JPEG")
    thumbnail = stream.getvalue()
    # TIFF 的 IFD1 指向段内 JPEG 缩略图，不能按 SOI/EOI 子串误判为第二主图。
    tiff = struct.pack("<2sHI", b"II", 42, 8) + struct.pack("<HI", 0, 14)
    tiff += struct.pack("<H", 2)
    tiff += struct.pack("<HHII", 0x0201, 4, 1, 44)
    tiff += struct.pack("<HHII", 0x0202, 4, 1, len(thumbnail))
    tiff += bytes(4) + thumbnail
    exif = b"Exif\x00\x00" + tiff
    comment = b"MPF\x00 \xff\xd8 \xff\xd9"
    metadata = b"\xff\xe1" + (len(exif) + 2).to_bytes(2, "big") + exif
    metadata += b"\xff\xfe" + (len(comment) + 2).to_bytes(2, "big") + comment
    _, report = inspect_content(thumbnail[:2] + metadata + thumbnail[2:], "image")
    assert report.passed


@pytest.mark.parametrize("length", [b"\x00\x01", b"\xff\xff"])
def test_jpeg_invalid_segment_bounds_are_rejected(length: bytes) -> None:
    stream = io.BytesIO()
    Image.new("RGB", (3, 2), "red").save(stream, format="JPEG")
    content = stream.getvalue()
    _, report = inspect_content(
        content[:2] + b"\xff\xe1" + length + content[2:], "image"
    )
    assert not report.passed
