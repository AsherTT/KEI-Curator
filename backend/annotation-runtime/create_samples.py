"""确定性的原创矩形真值包及显式派生的 DocLayNet 小样本；不调用加工器。"""

import copy
import hashlib
import io
import json
import struct
import warnings
import zipfile
from pathlib import Path

from PIL import Image

ROOT = Path("E:/Codex存储/KEICurator-data/samples/m3-4")
COCO_CONFIG = {
    "format": "coco",
    "coco_splits": {
        "train": {"annotations": "annotations/train.json", "images": "images/train"},
        "valid": {"annotations": "annotations/valid.json", "images": "images/valid"},
    },
}
YOLO_CONFIG = {"format": "yolo", "yolo_yaml": "dataset.yaml"}
CATEGORIES = [{"id": 7, "name": "rectangle"}, {"id": 42, "name": "mark"}]
BOXES = [[8, 8, 40, 32], [48, 16, 80, 48]]
YAML = (
    "train: images/train\nval: images/valid\nnames: [rectangle, mark]\n"
    "nc: 2\ncustom_note: 原始声明保留\n"
)


def digest(content):
    return hashlib.sha256(content).hexdigest()


def encoded(image, fmt="PNG", **options):
    stream = io.BytesIO()
    image.save(stream, format=fmt, **options)
    return stream.getvalue()


def json_bytes(value):
    return (
        json.dumps(value, ensure_ascii=False, separators=(",", ":")) + "\n"
    ).encode()


def package(filename, members):
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", UserWarning)
        with zipfile.ZipFile(ROOT / filename, "w", zipfile.ZIP_DEFLATED) as archive:
            for name, content in members:
                info = zipfile.ZipInfo(name, (2020, 1, 1, 0, 0, 0))
                info.compress_type = zipfile.ZIP_DEFLATED
                info.external_attr = 0o100644 << 16
                archive.writestr(info, content)


def image_truth(name, rgba):
    return {"path": name, "width": 96, "height": 64, "rgba_sha256": digest(rgba)}


def original_members():
    # 真值来自直接构造的 RGBA 字节，不从解码或加工结果反推。
    pixels = bytes(
        channel
        for y in range(64)
        for x in range(96)
        for channel in (x * 2, y * 3, (x * 5 + y * 7) % 256, 255)
    )
    negative = bytes((19, 91, 137, 255)) * (96 * 64)
    valid = bytes(
        channel
        for y in range(64)
        for x in range(96)
        for channel in ((255 if (x // 8 + y // 8) % 2 else 0), 10, 40, 255)
    )
    image = Image.frombytes("RGBA", (96, 64), pixels)
    image_data = encoded(image)
    files = {
        "images/train/scene.png": image_data,
        "images/train/negative.png": encoded(
            Image.frombytes("RGBA", (96, 64), negative)
        ),
        "images/valid/other.png": encoded(Image.frombytes("RGBA", (96, 64), valid)),
    }
    train = {
        "info": {"description": "KEI原创真值，类别ID保真"},
        "images": [
            {"id": 101, "file_name": "scene.png", "width": 96, "height": 64},
            {"id": 202, "file_name": "negative.png", "width": 96, "height": 64},
        ],
        "categories": CATEGORIES,
        "annotations": [
            {
                "id": 901,
                "image_id": 101,
                "category_id": 7,
                "bbox": [8, 8, 32, 24],
                "area": 768,
            },
            {
                "id": 902,
                "image_id": 101,
                "category_id": 42,
                "bbox": [48, 16, 32, 32],
                "area": 1024,
            },
        ],
    }
    valid_doc = {
        "images": [{"id": 303, "file_name": "other.png", "width": 96, "height": 64}],
        "categories": CATEGORIES,
        "annotations": [
            {"id": 903, "image_id": 303, "category_id": 42, "bbox": [24, 16, 24, 16]}
        ],
    }
    truth = [
        image_truth("images/train/scene.png", pixels),
        image_truth("images/train/negative.png", negative),
        image_truth("images/valid/other.png", valid),
    ]
    return files, train, valid_doc, truth, image


def external_cases(cases):
    folder = ROOT / "external"
    manifest_path = folder / "source-manifest.json"
    if not manifest_path.exists():
        return None
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    for record in manifest["files"]:
        content = (folder / record["path"]).read_bytes()
        assert len(content) == record["bytes"] and digest(content) == record["sha256"]
    # 固定README的Bounding boxes classes明确1..11；HF字段是List[int64]。
    labels = [
        "Caption",
        "Footnote",
        "Formula",
        "List-item",
        "Page-footer",
        "Page-header",
        "Picture",
        "Section-header",
        "Table",
        "Text",
        "Title",
    ]
    derived = []
    for row_index in (1, 0):
        source = folder / f"doclaynet-test-row-{row_index}.response.json"
        row = json.loads(source.read_text(encoding="utf-8"))["rows"][0]["row"]
        image = (folder / f"doclaynet-test-row-{row_index}.preview.jpg").read_bytes()
        image_id = row["metadata"]["image_id"]
        annotations = [
            {
                "id": i + 1,
                "image_id": image_id,
                "category_id": cls,
                "bbox": bbox,
                "area": row["area"][i],
            }
            for i, (bbox, cls) in enumerate(
                zip(row["bboxes"], row["category_id"], strict=True)
            )
        ]
        provenance = {
            "source_manifest_sha256": digest(manifest_path.read_bytes()),
            "source_response_sha256": digest(source.read_bytes()),
            "row_index": row_index,
            "upstream_split": "test",
            "metadata": row["metadata"],
            "original_segmentation": row["segmentation"],
            "derivation": (
                "本地仅派生bbox检测输入；不是上游COCO/YOLO双导出；"
                "原row和segmentation另存保留。"
            ),
            "license": manifest["license"],
            "image_semantics": manifest["image_semantics"],
            "category_semantics": (
                "COCO保留README已声明的1..11原category_id/名称；"
                "YOLO本地派生明确采用original_category_id-1，原row不改写。"
            ),
            "yolo_category_mapping": [
                {"original_category_id": index + 1, "yolo_class": index, "name": name}
                for index, name in enumerate(labels)
            ],
        }
        document = {
            "images": [
                {"id": image_id, "file_name": "page.jpg", "width": 1025, "height": 1025}
            ],
            "categories": [{"id": i, "name": name} for i, name in enumerate(labels, 1)],
            "annotations": annotations,
            "provenance": provenance,
        }
        config = {
            "format": "coco",
            "coco_splits": {
                "test": {"annotations": "annotations.json", "images": "images/test"}
            },
        }
        filename = f"doclaynet-row-{row_index}-bbox-coco.zip"
        package(
            filename,
            [
                ("images/test/page.jpg", image),
                ("annotations.json", json_bytes(document)),
                ("provenance.json", json_bytes(provenance)),
            ],
        )
        expected = "passed" if row_index == 1 else "failed"
        cases.append(
            {
                "name": f"external_row{row_index}_coco",
                "path": filename,
                "config": config,
                "validation": expected,
                "external_row": row_index,
            }
        )
        lines = []
        for bbox, cls in zip(row["bboxes"], row["category_id"], strict=True):
            x, y, width, height = bbox
            lines.append(
                f"{cls - 1} {(x + width / 2) / 1025:.17g} "
                f"{(y + height / 2) / 1025:.17g} "
                f"{width / 1025:.17g} {height / 1025:.17g}"
            )
        filename = f"doclaynet-row-{row_index}-bbox-yolo.zip"
        yml = "test: images/test\nnames: " + json.dumps(labels) + "\nnc: 11\n"
        package(
            filename,
            [
                ("images/test/page.jpg", image),
                ("labels/test/page.txt", ("\n".join(lines) + "\n").encode()),
                ("dataset.yaml", yml.encode()),
                ("provenance.json", json_bytes(provenance)),
            ],
        )
        cases.append(
            {
                "name": f"external_row{row_index}_yolo",
                "path": filename,
                "config": YOLO_CONFIG,
                "validation": expected,
                "external_row": row_index,
            }
        )
        if row_index == 1:
            unsupported = copy.deepcopy(document)
            for index, annotation in enumerate(unsupported["annotations"]):
                annotation["segmentation"] = row["segmentation"][index]
            filename = "doclaynet-row-1-original-segmentation-coco.zip"
            package(
                filename,
                [
                    ("images/test/page.jpg", image),
                    ("annotations.json", json_bytes(unsupported)),
                    ("provenance.json", json_bytes(provenance)),
                ],
            )
            cases.append(
                {
                    "name": "external_original_segmentation",
                    "path": filename,
                    "config": config,
                    "validation": "failed",
                    "external_row": 1,
                    "unsupported": True,
                }
            )
        derived.append(
            {
                "row_index": row_index,
                "bboxes": row["bboxes"],
                "category_id": row["category_id"],
                "segmentation": row["segmentation"],
                "image_sha256": digest(image),
            }
        )
    return {
        "source_manifest_sha256": digest(manifest_path.read_bytes()),
        "rows": derived,
        "truth_scope": (
            "逐框数值、类别、输入/原文保留和已知越界核对；不证明页面标注语义全部正确。"
        ),
    }


def main():
    ROOT.mkdir(parents=True, exist_ok=True)
    files, train, valid_doc, images, image = original_members()
    cases = []

    def coco(name, mutate=None, changed_files=None, validation="passed", error=None):
        doc = copy.deepcopy(train)
        if mutate:
            mutate(doc)
        members = {
            **files,
            "annotations/train.json": json_bytes(doc),
            "annotations/valid.json": json_bytes(valid_doc),
        }
        if changed_files:
            for path, content in changed_files.items():
                if content is None:
                    members.pop(path, None)
                else:
                    members[path] = content
        package(f"{name}.zip", list(members.items()))
        cases.append(
            {
                "name": name,
                "path": f"{name}.zip",
                "config": COCO_CONFIG,
                "validation": validation,
                "error": error,
            }
        )

    def yolo(name, label=None, extra=None, yaml=YAML, validation="passed", error=None):
        members = {
            **files,
            "dataset.yaml": yaml.encode(),
            "labels/train/scene.txt": (
                b"0 0.25 0.3125 0.33333333333333333333 0.375\n"
                b"1 0.66666666666666666667 0.5 0.33333333333333333333 0.5\n"
            ),
            "labels/train/negative.txt": b"",
            "labels/valid/other.txt": b"1 0.375 0.375 0.25 0.25\n",
        }
        if label is not None:
            members["labels/train/scene.txt"] = label
        if extra:
            for path, content in extra.items():
                if content is None:
                    members.pop(path, None)
                else:
                    members[path] = content
        package(f"{name}.zip", list(members.items()))
        cases.append(
            {
                "name": name,
                "path": f"{name}.zip",
                "config": YOLO_CONFIG,
                "validation": validation,
                "error": error,
            }
        )

    coco("coco-truth")
    yolo("yolo-truth")
    coco(
        "coco-bad-reference",
        lambda d: d["annotations"][0].update(image_id=999),
        validation="failed",
    )
    coco(
        "coco-unknown-category",
        lambda d: d["annotations"][0].update(category_id=999),
        validation="failed",
    )
    coco(
        "coco-missing-image",
        changed_files={"images/train/scene.png": None},
        validation="failed",
    )
    coco(
        "coco-wrong-dimensions",
        lambda d: d["images"][0].update(width=95),
        validation="failed",
    )
    coco(
        "coco-out-of-bounds",
        lambda d: d["annotations"][0].update(bbox=[-1, 0, 32, 24]),
        validation="failed",
    )
    coco(
        "coco-negative-area",
        lambda d: d["annotations"][0].update(area=-1),
        validation="failed",
    )
    coco(
        "coco-bbox-type",
        lambda d: d["annotations"][0].update(bbox=[True, 0, 32, 24]),
        validation="failed",
    )
    for key in ("images", "categories", "annotations"):
        coco(
            f"coco-duplicate-{key}-id",
            lambda d, k=key: d[k].append(copy.deepcopy(d[k][0])),
            validation="failed",
        )
    coco(
        "coco-unsupported",
        lambda d: d["annotations"][0].update(
            segmentation=[[8, 8, 40, 8, 40, 32]],
            iscrowd=1,
            keypoints=[8, 8, 2],
            num_keypoints=1,
        ),
        validation="failed",
    )
    coco(
        "coco-bad-image",
        changed_files={"images/train/scene.png": b"\x89PNG\r\n\x1a\ninvalid"},
        validation="failed",
    )
    coco(
        "coco-large-image",
        lambda d: d["images"][0].update(width=5000, height=4001),
        {"images/train/scene.png": encoded(Image.new("RGB", (5000, 4001), "white"))},
        error="annotation_limit_exceeded",
    )
    for name, text in (
        (
            "duplicate-json-key",
            b'{"images":[],"images":[],"categories":[],"annotations":[]}',
        ),
        (
            "nonfinite-json",
            b'{"images":[],"categories":[],"annotations":[{"bbox":[NaN,0,1,1]}]}',
        ),
        ("deep-json", ("[" * 101 + "0" + "]" * 101).encode()),
    ):
        coco(
            name,
            changed_files={"annotations/train.json": text},
            error="annotation_limit_exceeded"
            if name == "deep-json"
            else "annotation_invalid",
        )
    yolo(
        "yolo-missing-label",
        extra={"labels/train/negative.txt": None},
        validation="failed",
    )
    yolo("yolo-unknown-category", b"9 0.5 0.5 0.25 0.25\n", validation="failed")
    yolo("yolo-nan", b"0 NaN 0.5 0.25 0.25\n", validation="failed")
    yolo("yolo-out-of-bounds", b"0 0.1 0.1 0.5 0.5\n", validation="failed")
    yolo("yolo-segmentation", b"0 0.1 0.1 0.5 0.5 0.8 0.8\n", validation="failed")
    yolo(
        "yolo-orphan-label",
        extra={"labels/train/orphan.txt": b"0 0.5 0.5 0.25 0.25\n"},
        validation="failed",
    )
    yolo(
        "yolo-unreferenced-image",
        extra={"extras/unused.png": files["images/train/scene.png"]},
        validation="failed",
    )
    yolo(
        "yolo-name-map",
        yaml=YAML.replace("names: [rectangle, mark]", "names: {0: rectangle, 1: mark}"),
    )
    for name, yaml in (
        ("yaml-anchor", YAML + "alias: &danger [1, 2]\nother: *danger\n"),
        ("yaml-merge", YAML + "unsafe: {<<: {a: 1}}\n"),
        ("yaml-python-tag", "!!python/object/apply:os.system ['invalid']\n"),
        ("yaml-duplicate-key", YAML + "nc: 2\n"),
        ("yaml-path-escape", "path: ../outside\n" + YAML),
        ("yaml-remote", YAML.replace("images/train", "https://example.invalid/images")),
        ("yaml-list-file", YAML.replace("images/train", "train.txt")),
        (
            "yaml-node-budget",
            YAML + "extra: [" + ",".join("1" for _ in range(10001)) + "]\n",
        ),
        ("yaml-size-budget", YAML + "padding: '" + "x" * (1024 * 1024) + "'\n"),
    ):
        yolo(
            name,
            yaml=yaml,
            extra={"train.txt": b"images/train/scene.png\n"}
            if name == "yaml-list-file"
            else None,
            error=(
                "annotation_limit_exceeded"
                if name in {"yaml-node-budget", "yaml-size-budget"}
                else "annotation_unsupported"
                if name
                in {"yaml-anchor", "yaml-merge", "yaml-python-tag", "yaml-list-file"}
                else "annotation_invalid"
            ),
        )
    # 两split各一图，用于区分字节重复、解码像素重复、相似候选与alpha差异。
    for name, right in (
        ("duplicate-bytes", files["images/train/scene.png"]),
        ("duplicate-pixels", encoded(image, compress_level=0)),
        ("different-alpha", b""),
    ):
        if name == "different-alpha":
            alpha_image = image.copy()
            alpha_image.putalpha(64)
            right = encoded(alpha_image)
        one = {
            "images": [{"id": 1, "file_name": "a.png", "width": 96, "height": 64}],
            "categories": CATEGORIES,
            "annotations": [],
        }
        two = copy.deepcopy(one)
        package(
            f"{name}.zip",
            [
                ("a/a.png", files["images/train/scene.png"]),
                ("b/a.png", right),
                ("a.json", json_bytes(one)),
                ("b.json", json_bytes(two)),
            ],
        )
        config = {
            "format": "coco",
            "coco_splits": {
                "train": {"annotations": "a.json", "images": "a"},
                "valid": {"annotations": "b.json", "images": "b"},
            },
        }
        cases.append(
            {
                "name": name,
                "path": f"{name}.zip",
                "config": config,
                "validation": "failed" if name != "different-alpha" else "passed",
            }
        )
    jpeg_a = encoded(image.convert("RGB"), "JPEG", quality=92)
    jpeg_b = encoded(image.convert("RGB"), "JPEG", quality=85)
    jpeg_doc = {
        "images": [{"id": 1, "file_name": "a.jpg", "width": 96, "height": 64}],
        "categories": CATEGORIES,
        "annotations": [],
    }
    package(
        "lossy-similar.zip",
        [
            ("a/a.jpg", jpeg_a),
            ("b/a.jpg", jpeg_b),
            ("a.json", json_bytes(jpeg_doc)),
            ("b.json", json_bytes(jpeg_doc)),
        ],
    )
    cases.append(
        {
            "name": "lossy-similar",
            "path": "lossy-similar.zip",
            "config": cases[-1]["config"],
            "validation": "passed",
        }
    )
    single_config = {
        "format": "coco",
        "coco_splits": {
            "train": {"annotations": "annotations.json", "images": "images"}
        },
    }
    cumulative = {
        "images": [
            {"id": i, "file_name": f"{i}.png", "width": 4500, "height": 4000}
            for i in range(6)
        ],
        "categories": CATEGORIES,
        "annotations": [],
    }
    large_png = encoded(Image.new("RGB", (4500, 4000), "white"))
    package(
        "cumulative-pixel-budget.zip",
        [(f"images/{i}.png", large_png) for i in range(6)]
        + [("annotations.json", json_bytes(cumulative))],
    )
    cases.append(
        {
            "name": "cumulative-pixel-budget",
            "path": "cumulative-pixel-budget.zip",
            "config": single_config,
            "error": "annotation_limit_exceeded",
        }
    )
    output_doc = {
        "images": [{"id": 101, "file_name": "scene.png", "width": 96, "height": 64}],
        "categories": CATEGORIES,
        "annotations": [
            {
                "id": i,
                "image_id": 101,
                "category_id": 7,
                "bbox": [8, 8, 32, 24],
                "payload": "x" * 520,
            }
            for i in range(50000)
        ],
    }
    output_bytes = json_bytes(output_doc)
    assert len(output_bytes) < 32 * 1024 * 1024
    package(
        "output-budget.zip",
        [
            ("images/scene.png", files["images/train/scene.png"]),
            ("annotations.json", output_bytes),
        ],
    )
    cases.append(
        {
            "name": "output-budget",
            "path": "output-budget.zip",
            "config": single_config,
            "error": "annotation_limit_exceeded",
        }
    )
    issue_doc = copy.deepcopy(train)
    issue_doc["annotations"] = [
        {"id": i, "image_id": 101, "category_id": 7, "bbox": [-1, 0, 32, 24]}
        for i in range(6000)
    ]
    package(
        "issue-truncation.zip",
        [(path, content) for path, content in files.items()]
        + [
            ("annotations/train.json", json_bytes(issue_doc)),
            ("annotations/valid.json", json_bytes(valid_doc)),
        ],
    )
    cases.append(
        {
            "name": "issue-truncation",
            "path": "issue-truncation.zip",
            "config": COCO_CONFIG,
            "validation": "failed",
        }
    )
    candidate_members = []
    for split_index, split_name in enumerate(("train", "valid")):
        document = {"images": [], "categories": CATEGORIES, "annotations": []}
        for i in range(50):
            image_copy = image.copy()
            image_copy.putalpha(split_index * 50 + i)
            candidate_members.append((f"{split_name}/{i}.png", encoded(image_copy)))
            document["images"].append(
                {"id": i, "file_name": f"{i}.png", "width": 96, "height": 64}
            )
        candidate_members.append((f"{split_name}.json", json_bytes(document)))
    candidate_config = {
        "format": "coco",
        "coco_splits": {
            name: {"annotations": f"{name}.json", "images": name}
            for name in ("train", "valid")
        },
    }
    package("candidate-truncation.zip", candidate_members)
    cases.append(
        {
            "name": "candidate-truncation",
            "path": "candidate-truncation.zip",
            "config": candidate_config,
            "validation": "failed",
        }
    )
    exif = Image.Exif()
    exif[274] = 6
    coco(
        "coco-exif-orientation",
        changed_files={
            "images/train/scene.png": None,
            "images/train/scene.jpg": encoded(image.convert("RGB"), "JPEG", exif=exif),
        },
        mutate=lambda d: d["images"][0].update(file_name="scene.jpg"),
    )
    coco(
        "coco-jpeg-junk",
        changed_files={
            "images/train/scene.png": None,
            "images/train/scene.jpg": jpeg_a[:2] + b"junk" + jpeg_a[2:],
        },
        mutate=lambda d: d["images"][0].update(file_name="scene.jpg"),
        validation="failed",
    )
    package("parent-path.zip", [("../outside.txt", b"never")])
    package("absolute-path.zip", [("E:/outside.txt", b"never")])
    package("duplicate-member.zip", [("a", b"1"), ("a", b"2")])
    package("case-collision.zip", [("A", b"1"), ("a", b"2")])
    package("zip-member-budget.zip", [(f"members/{i}", b"") for i in range(1001)])
    package(
        "zip-item-size-budget.zip", [("oversize.bin", b"x" * (32 * 1024 * 1024 + 1))]
    )
    package(
        "zip-total-size-budget.zip",
        [(f"{i}.bin", b"x" * (23 * 1024 * 1024)) for i in range(3)],
    )
    with zipfile.ZipFile(ROOT / "symlink.zip", "w") as archive:
        info = zipfile.ZipInfo("link")
        info.create_system = 3
        info.external_attr = 0o120777 << 16
        archive.writestr(info, b"E:/outside.txt")
    package("encrypted-member.zip", [("a", b"test")])
    content = bytearray((ROOT / "encrypted-member.zip").read_bytes())
    for signature, offset in ((b"PK\x03\x04", 6), (b"PK\x01\x02", 8)):
        pos = content.index(signature) + offset
        struct.pack_into(
            "<H", content, pos, struct.unpack_from("<H", content, pos)[0] | 1
        )
    (ROOT / "encrypted-member.zip").write_bytes(content)
    (ROOT / "damaged.zip").write_bytes(b"PK\x03\x04not-a-zip")
    for name in (
        "parent-path",
        "absolute-path",
        "duplicate-member",
        "case-collision",
        "symlink",
        "encrypted-member",
        "damaged",
        "zip-member-budget",
        "zip-item-size-budget",
        "zip-total-size-budget",
    ):
        cases.append(
            {
                "name": name,
                "path": f"{name}.zip",
                "config": COCO_CONFIG,
                "error": "annotation_limit_exceeded"
                if "budget" in name
                else "annotation_invalid",
            }
        )
    # 96.8MP<100MP总预算，500图<=上限，真实子进程1秒监督超时探针。
    # 渐进JPEG多扫描实际解码比纯色PNG更慢，避免把机器速度误当成监督缺陷。
    bulk_pixels = bytes(
        channel
        for y in range(440)
        for x in range(440)
        for channel in ((x * 3) % 256, (y * 5) % 256, (x + y) % 256)
    )
    bulk_image = encoded(
        Image.frombytes("RGB", (440, 440), bulk_pixels),
        "JPEG",
        quality=80,
        progressive=True,
    )
    bulk_doc = {
        "images": [
            {"id": i, "file_name": f"{i}.jpg", "width": 440, "height": 440}
            for i in range(500)
        ],
        "categories": CATEGORIES,
        "annotations": [],
    }
    package(
        "timeout-workload.zip",
        [(f"images/{i}.jpg", bulk_image) for i in range(500)]
        + [("annotations.json", json_bytes(bulk_doc))],
    )
    bulk_config = {
        "format": "coco",
        "coco_splits": {
            "train": {"annotations": "annotations.json", "images": "images"}
        },
        "timeout_seconds": 1,
    }
    cases.append(
        {
            "name": "actual-timeout",
            "path": "timeout-workload.zip",
            "config": bulk_config,
            "error": "document_timeout",
        }
    )
    cases.append(
        {
            "name": "timeout-workload-completes",
            "path": "timeout-workload.zip",
            "config": {**bulk_config, "timeout_seconds": 60},
            "validation": "passed",
        }
    )
    cases.append(
        {
            "name": "configured-image-budget",
            "path": "coco-truth.zip",
            "config": {**COCO_CONFIG, "max_images": 1},
            "error": "annotation_limit_exceeded",
        }
    )
    cases.append(
        {
            "name": "configured-annotation-budget",
            "path": "coco-truth.zip",
            "config": {**COCO_CONFIG, "max_annotations": 1},
            "error": "annotation_limit_exceeded",
        }
    )
    external = external_cases(cases)
    records = [
        {"path": p.name, "sha256": digest(p.read_bytes()), "bytes": p.stat().st_size}
        for p in sorted(ROOT.glob("*.zip"))
    ]
    truth = {
        "schema_version": "m3-detection-truth-1",
        "author": "GPT Codex developer fixtures",
        "license": "CC0-1.0 (original fixtures only)",
        "files": records,
        "cases": cases,
        "original": {
            "images": images,
            "categories": CATEGORIES,
            "scene_xyxy": BOXES,
            "other_xyxy": [24, 16, 48, 32],
            "negative_path": "images/train/negative.png",
            "coco_ids": [901, 902, 903],
            "yolo_scene_lines": [
                "0 0.25 0.3125 0.33333333333333333333 0.375",
                "1 0.66666666666666666667 0.5 0.33333333333333333333 0.5",
            ],
        },
        "external": external,
        "truth_method": (
            "原始RGBA生成字节、独立矩形常量、原始官方row；不调用加工器生成真值。"
        ),
        "limitation": (
            "原创与2条官方row仅证明本范围保真和门禁；不代表训练质量或全数据准确率。"
        ),
    }
    (ROOT / "truth.json").write_text(
        json.dumps(truth, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(
        json.dumps(
            {"root": str(ROOT), "files": len(records), "cases": len(cases)},
            ensure_ascii=False,
        )
    )


if __name__ == "__main__":
    main()
