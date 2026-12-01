"""RF reuses the M3 ZIP gates and records its narrow YOLO path mapping."""

import hashlib
import importlib
import io
import json
import os
import stat
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

import pytest
from PIL import Image
from test_roboflow_acquisition import sample_zip


@pytest.fixture
def inspector(monkeypatch):
    runtime = Path(__file__).parents[1] / "annotation-runtime"
    monkeypatch.syspath_prepend(str(runtime))
    return importlib.import_module("roboflow_export")


def archive(rows, compression=ZIP_DEFLATED):
    result = io.BytesIO()
    with ZipFile(result, "w", compression=compression) as output:
        for path, data in rows:
            output.writestr(path, data)
    return result.getvalue()


def inspect(module, tmp_path, content, fmt="coco"):
    source = tmp_path / "original.zip"
    source.write_bytes(content)
    value = module.inspect(tmp_path, {"input": str(source), "format": fmt})
    assert source.read_bytes() == content
    inventory = json.loads((tmp_path / "export-inventory.json").read_bytes())
    return value, inventory


def test_inventory_preserves_raw_bytes_and_original_split(inspector, tmp_path):
    content = sample_zip()
    value, ledger = inspect(inspector, tmp_path, content)
    assert value["images_by_split"] == {"train": 1}
    assert ledger["source"] == {
        "sha256": hashlib.sha256(content).hexdigest(),
        "bytes": len(content),
    }
    assert ledger["layout"]["train"] == {
        "annotations": "train/_annotations.coco.json",
        "images": "train",
    }
    assert {(row["path"], row["split"], row["role"]) for row in ledger["members"]} == {
        ("train/image.png", "train", "image"),
        ("train/_annotations.coco.json", "train", "annotation_index"),
    }


@pytest.mark.skipif(os.name != "nt", reason="Windows path policy")
@pytest.mark.parametrize(
    "source",
    ["C:/outside/original.zip", "E:/通用Agent工作区/runtime/outside/original.zip"],
)
def test_roboflow_rejects_input_outside_controlled_storage(inspector, source):
    with pytest.raises(inspector.m3.ConversionFailure, match="原包必须位于"):
        inspector.input_package({"input": source})


@pytest.mark.parametrize(
    "paths",
    [
        ["../file"],
        ["/absolute"],
        ["C:/outside"],
        ["a\\b"],
        ["a/./b"],
        ["name", "Name"],
        ["a/path", "A/other"],
        ["a", "a/dir/"],
    ],
)
def test_archive_rejects_escape_and_conflicting_paths(inspector, tmp_path, paths):
    content = archive(
        [(path, b"x" if not path.endswith("/") else b"") for path in paths]
    )
    with pytest.raises(inspector.m3.ConversionFailure) as caught:
        inspect(inspector, tmp_path, content)
    assert caught.value.code == "annotation_invalid"


def test_archive_rejects_duplicate_members(inspector, tmp_path):
    with pytest.warns(UserWarning, match="Duplicate"):
        content = archive([("file", b"a"), ("file", b"b")])
    with pytest.raises(inspector.m3.ConversionFailure, match="重复"):
        inspect(inspector, tmp_path, content)


@pytest.mark.parametrize("kind", [stat.S_IFLNK, stat.S_IFIFO])
def test_archive_rejects_nonregular_members(inspector, tmp_path, kind):
    item = ZipInfo("link")
    item.create_system = 3
    item.external_attr = kind << 16
    with pytest.raises(inspector.m3.ConversionFailure) as caught:
        inspect(inspector, tmp_path, archive([(item, b"target")]))
    assert caught.value.code == "annotation_invalid"


@pytest.mark.parametrize("mutation", ["truncated", "bad_crc", "encrypted"])
def test_archive_rejects_truncation_corrupt_crc_and_encryption(
    inspector, tmp_path, mutation
):
    original = archive([("leaf", b"known")], compression=0)
    if mutation == "truncated":
        broken = original[:-9]
    elif mutation == "bad_crc":
        broken = original.replace(b"known", b"broke")
    else:
        broken = bytearray(original)
        broken[broken.index(b"PK\x03\x04") + 6] |= 1
        broken[broken.index(b"PK\x01\x02") + 8] |= 1
    with pytest.raises(inspector.m3.ConversionFailure) as caught:
        inspect(inspector, tmp_path, broken)
    assert caught.value.code == "annotation_invalid"


@pytest.mark.parametrize("sizes", [[33], [32, 32, 1]])
def test_archive_rejects_expansion_over_existing_budgets(inspector, tmp_path, sizes):
    content = archive(
        [(f"{i}.bin", bytes(mib * 1024**2)) for i, mib in enumerate(sizes)]
    )
    with pytest.raises(inspector.m3.ConversionFailure) as caught:
        inspect(inspector, tmp_path, content)
    assert caught.value.code == "annotation_limit_exceeded"


def test_archive_has_one_thousand_member_cap(inspector, tmp_path):
    content = archive([(f"leaf{i}", b"") for i in range(1001)])
    with pytest.raises(inspector.m3.ConversionFailure) as caught:
        inspect(inspector, tmp_path, content)
    assert caught.value.code == "annotation_limit_exceeded"


@pytest.mark.parametrize(
    "dims,expected",
    [
        ((5000, 4200), "单图"),
        ((10001, 1000), "累计"),
    ],
)
def test_pixel_limit_applies_to_original_images(inspector, tmp_path, dims, expected):
    encoded = io.BytesIO()
    Image.new("RGB", dims).save(encoded, "PNG")
    rows = [("train/_annotations.coco.json", b"{}")]
    count = 1 if expected == "单图" else 10
    rows.extend((f"train/{i}.png", encoded.getvalue()) for i in range(count))
    with pytest.raises(inspector.m3.ConversionFailure, match=expected):
        inspect(inspector, tmp_path, archive(rows))


@pytest.mark.parametrize("field,size", [("images", 501), ("annotations", 50_001)])
def test_coco_applies_m3_annotation_and_image_budgets(inspector, tmp_path, field, size):
    annotated = {"images": [], "categories": [], "annotations": []}
    annotated[field] = [{}] * size
    rows = [("train/_annotations.coco.json", json.dumps(annotated).encode())]
    with ZipFile(io.BytesIO(sample_zip())) as sample:
        rows.append(("train/image.png", sample.read("train/image.png")))
    with pytest.raises(inspector.m3.ConversionFailure) as caught:
        inspect(inspector, tmp_path, archive(rows))
    assert caught.value.code == "annotation_limit_exceeded"


def test_yolo_mapping_keeps_starting_declarations_and_records_inventory_basis(
    inspector, monkeypatch
):
    monkeypatch.setattr(inspector.m3, "yaml_document", json.loads)
    raw = {"train": "../train/images", "val": "../valid/images", "names": ["parcel"]}
    files = {
        "data.yaml": json.dumps(raw).encode(),
        "train/images/one.png": b"",
        "valid/images/two.png": b"",
        "test/images/three.png": b"",
        "test/labels/three.txt": b"",
    }
    original, normalized, layout = inspector.yolo_layout(files)
    assert original == raw and json.loads(files["data.yaml"]) == raw
    assert json.loads(normalized)["train"] == "train/images"
    assert layout["test"] == {
        "declared": None,
        "directory": "test/images",
        "basis": "member_inventory",
    }


@pytest.mark.parametrize(
    "override",
    [
        {"train": "../../train/images"},
        {"train": "../test/images"},
        {"train": "https://example.test/train/images"},
        {"path": ".."},
        {"download": "echo bad"},
    ],
)
def test_yolo_mapping_does_not_enable_arbitrary_paths(inspector, monkeypatch, override):
    monkeypatch.setattr(inspector.m3, "yaml_document", json.loads)
    files = {
        "data.yaml": json.dumps({"train": "../train/images", **override}).encode(),
        "train/images/one.png": b"",
    }
    with pytest.raises(inspector.m3.ConversionFailure):
        inspector.yolo_layout(files)
