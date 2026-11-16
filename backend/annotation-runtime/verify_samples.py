"""真实Pillow/JSON/YAML子进程核对；开发者自检，不替代GLM独立验收。"""

import hashlib
import json
import math
import os
import subprocess
import time
import zipfile
from pathlib import Path
from unittest.mock import patch

from kei.contracts.processing import AnnotationConfig
from kei.processing.annotations import AnnotationProcessor
from kei.processing.documents import DocumentError

SAMPLES = Path("E:/Codex存储/KEICurator-data/samples/m3-4")
EVIDENCE = Path("E:/Codex存储/KEICurator-audits/M3.4/evidence/real-samples")


def digest(content):
    return hashlib.sha256(content).hexdigest()


def close_box(actual, expected, location):
    assert len(actual) == len(expected) == 4, location
    assert all(
        math.isclose(a, b, rel_tol=1e-12, abs_tol=1e-8)
        for a, b in zip(actual, expected, strict=True)
    ), (location, actual, expected)


def preserved(dataset, path, content):
    """逐项检查全部输入清单、原UTF8文本与COCO对象；不借输出重建真值。"""
    assert dataset["source"] == {"sha256": digest(content), "bytes": len(content)}
    assert dataset["schema_version"] == "m3-detection-dataset-1"
    with zipfile.ZipFile(path) as archive:
        expected_inventory = {
            item.filename: {
                "bytes": item.file_size,
                "sha256": digest(archive.read(item)),
                "directory": item.is_dir(),
            }
            for item in archive.infolist()
        }
        actual_inventory = {
            item["path"]: {key: item[key] for key in ("bytes", "sha256", "directory")}
            for item in dataset["package_inventory"]
        }
        assert actual_inventory == expected_inventory
        for source in dataset["raw_sources"]:
            raw = archive.read(source["path"])
            assert source["text"] == raw.decode("utf-8")
            assert source["sha256"] == digest(raw)
        if dataset["format"] == "coco":
            for split in dataset["splits"]:
                source_path = split["declaration"]["annotations"]
                document = json.loads(archive.read(source_path))
                for field in ("categories", "images", "annotations"):
                    assert [entry["raw"] for entry in split[field]] == document[field]
                    for index, entry in enumerate(split[field]):
                        assert entry["source"] == {
                            "path": source_path,
                            "pointer": f"/{field}/{index}",
                        }
        else:
            for split in dataset["splits"]:
                for annotation in split["annotations"]:
                    locator = annotation["source"]
                    original = archive.read(locator["path"]).decode("utf-8")
                    assert (
                        annotation["raw"] == original.splitlines()[locator["line"] - 1]
                    )


def original_truth(dataset, truth):
    original = truth["original"]
    images = {
        image["path"]: image for split in dataset["splits"] for image in split["images"]
    }
    assert set(images) == {entry["path"] for entry in original["images"]}
    for expected in original["images"]:
        decoded = images[expected["path"]]["decoded"]
        assert decoded["width"] == expected["width"] == 96
        assert decoded["height"] == expected["height"] == 64
        assert decoded["pixel_mode"] == "RGBA"
        assert decoded["rgba_sha256"] == expected["rgba_sha256"]
        assert decoded["exif_orientation"] == 1
    assert images[original["negative_path"]]["negative_status"] == "explicit_negative"
    splits = dataset["splits"]
    assert [split["name"] for split in splits] == (
        ["train", "valid"] if dataset["format"] == "coco" else ["train", "val"]
    )
    for split in splits:
        raw_categories = [entry["raw"] for entry in split["categories"]]
        if dataset["format"] == "coco":
            assert raw_categories == original["categories"]
        else:
            assert raw_categories == [
                {"id": 0, "name": "rectangle"},
                {"id": 1, "name": "mark"},
            ]
            assert split["declaration"]["raw"]["custom_note"] == "原始声明保留"
    annotations = [entry for split in splits for entry in split["annotations"]]
    assert len(annotations) == 3
    expected_boxes = [*original["scene_xyxy"], original["other_xyxy"]]
    for index, (entry, expected) in enumerate(
        zip(annotations, expected_boxes, strict=True)
    ):
        close_box(entry["normalized"]["xyxy"], expected, f"original.box{index}")
    if dataset["format"] == "coco":
        assert [entry["raw"]["id"] for entry in annotations] == original["coco_ids"]
        assert [entry["raw"]["category_id"] for entry in annotations] == [7, 42, 42]
    else:
        assert [entry["raw"] for entry in annotations[:2]] == original[
            "yolo_scene_lines"
        ]
        assert [entry["source"]["line"] for entry in annotations[:2]] == [1, 2]


def external_truth(case, dataset, truth):
    row = next(
        entry
        for entry in truth["external"]["rows"]
        if entry["row_index"] == case["external_row"]
    )
    (split,) = dataset["splits"]
    assert split["name"] == "test"
    (image,) = split["images"]
    assert image["decoded"]["width"] == image["decoded"]["height"] == 1025
    assert image["decoded"]["byte_sha256"] == row["image_sha256"]
    assert len(split["annotations"]) == len(row["bboxes"])
    for index, (entry, bbox, category_id) in enumerate(
        zip(split["annotations"], row["bboxes"], row["category_id"], strict=True)
    ):
        if dataset["format"] == "coco":
            assert entry["raw"]["bbox"] == bbox
            assert entry["raw"]["category_id"] == category_id
            if case.get("unsupported"):
                assert entry["raw"]["segmentation"] == row["segmentation"][index]
        else:
            assert int(entry["raw"].split()[0]) == category_id - 1
        if case.get("unsupported") or (case["external_row"] == 0 and index == 1):
            assert entry["normalized"] is None
        else:
            x, y, width, height = bbox
            close_box(
                entry["normalized"]["xyxy"],
                [x, y, x + width, y + height],
                f"external{index}",
            )


def case_assertions(case, dataset, quality, truth):
    name = case["name"]
    codes = {issue["code"] for issue in quality["issues"]}
    expected_codes = {
        "coco-bad-reference": "annotation.image_reference",
        "coco-unknown-category": "annotation.category_reference",
        "coco-missing-image": "image.missing",
        "coco-out-of-bounds": "annotation.bbox",
        "coco-negative-area": "annotation.area",
        "coco-bbox-type": "annotation.bbox",
        "coco-unsupported": "annotation.unsupported",
        "yolo-missing-label": "negative_unconfirmed",
        "yolo-unknown-category": "annotation.category_reference",
        "yolo-nan": "annotation.bbox",
        "yolo-out-of-bounds": "annotation.bbox",
        "yolo-segmentation": "annotation.unsupported",
        "duplicate-bytes": "duplicate.bytes",
        "duplicate-pixels": "duplicate.pixels",
        "lossy-similar": "duplicate.similar",
        "coco-exif-orientation": "image.exif_orientation",
        "coco-jpeg-junk": "image.jpeg_structure",
        "issue-truncation": "inspection.issues_truncated",
        "candidate-truncation": "duplicate.candidates_truncated",
    }
    if name in expected_codes:
        assert expected_codes[name] in codes, (name, codes)
    if name in {"coco-truth", "yolo-truth"}:
        original_truth(dataset, truth)
    if "external_row" in case:
        external_truth(case, dataset, truth)
        if case.get("unsupported"):
            assert "annotation.unsupported" in codes
        elif case["external_row"] == 0:
            assert "annotation.bbox" in codes
    if name in {"different-alpha", "lossy-similar"}:
        assert not ({"duplicate.bytes", "duplicate.pixels"} & codes)
        first, second = [split["images"][0]["decoded"] for split in dataset["splits"]]
        assert first["byte_sha256"] != second["byte_sha256"]
        assert first["rgba_sha256"] != second["rgba_sha256"]
        assert quality["duplicate_candidates"]
        assert all(
            candidate["status"] == "needs_review"
            for candidate in quality["duplicate_candidates"]
        )
    if name == "yolo-missing-label":
        negative = next(
            image
            for split in dataset["splits"]
            for image in split["images"]
            if image["path"] == truth["original"]["negative_path"]
        )
        assert negative["negative_status"] == "negative_unconfirmed"
    if name == "issue-truncation":
        assert quality["issues_truncated"] is True
        assert len(quality["issues"]) == 5000
        assert quality["issue_count"] > 5000
    if name == "candidate-truncation":
        assert quality["candidates_truncated"] is True
        assert len(quality["duplicate_candidates"]) == 1000
        assert not ({"duplicate.bytes", "duplicate.pixels"} & codes)
    if name in {
        "coco-bad-reference",
        "coco-unknown-category",
        "coco-out-of-bounds",
        "coco-negative-area",
        "coco-bbox-type",
        "coco-unsupported",
    }:
        assert dataset["splits"][0]["annotations"][0]["normalized"] is None


def main():
    EVIDENCE.mkdir(parents=True, exist_ok=True)
    # 每轮单独目录，首轮失败和产物不会被修复复测覆盖。
    number = 1
    while (EVIDENCE / f"run-{number:03d}").exists():
        number += 1
    evidence = EVIDENCE / f"run-{number:03d}"
    evidence.mkdir()
    truth_content = (SAMPLES / "truth.json").read_bytes()
    truth = json.loads(truth_content)
    for record in truth["files"]:
        content = (SAMPLES / record["path"]).read_bytes()
        assert digest(content) == record["sha256"] and len(content) == record["bytes"]
    processor = AnnotationProcessor()
    revision = processor.identity()
    cases = truth["cases"]
    selected = os.environ.get("KEI_ANNOTATION_CASES")
    if selected:
        names = set(selected.split(","))
        cases = [case for case in cases if case["name"] in names]
        assert names == {case["name"] for case in cases}, names
    results = []
    for case in cases:
        path = SAMPLES / case["path"]
        original = path.read_bytes()
        start = time.perf_counter()
        config = AnnotationConfig.model_validate(case["config"])
        record = {
            "sample": case["name"],
            "path": str(path),
            "input_sha256": digest(original),
            "truth_sha256": digest(truth_content),
            "runtime_sha256": revision,
            "config": config.model_dump(mode="json"),
        }
        processes = []
        popen = subprocess.Popen

        def traced_popen(*args, _popen=popen, _processes=processes, **kwargs):
            process = _popen(*args, **kwargs)
            _processes.append(process)
            return process

        before = (
            set(processor.work_root.iterdir())
            if processor.work_root.exists()
            else set()
        )
        try:
            with patch(
                "kei.processing.documents.subprocess.Popen", side_effect=traced_popen
            ):
                result = processor.convert(path, config, revision)
            artifacts = {artifact[0]: artifact[3] for artifact in result.artifacts}
            folder = evidence / case["name"]
            folder.mkdir()
            for name, content in artifacts.items():
                (folder / name).write_bytes(content)
            assert not case.get("error"), (
                "expected execution failure",
                case.get("error"),
            )
            assert set(artifacts) == {
                "detection-dataset.json",
                "annotation-quality.json",
            }
            assert [process.returncode for process in processes] == [0]
            dataset = json.loads(artifacts["detection-dataset.json"])
            quality = json.loads(artifacts["annotation-quality.json"])
            assert dataset["runtime_sha256"] == quality["runtime_sha256"] == revision
            assert quality["validation_status"] == case["validation"]
            assert quality["rule_version"] == "m3-detection-1"
            assert quality["semantic_status"] == "needs_review"
            assert quality["release_eligible"] is False
            assert quality == result.quality_report
            assert (quality["error_count"] > 0) == (case["validation"] == "failed")
            assert all(
                isinstance(issue["location"], dict) for issue in quality["issues"]
            )
            preserved(dataset, path, original)
            case_assertions(case, dataset, quality, truth)
            record.update(
                result="pass",
                validation_status=quality["validation_status"],
                issue_codes=sorted({issue["code"] for issue in quality["issues"]}),
                resources=result.resources,
                artifacts=[
                    {"name": name, "sha256": digest(content), "bytes": len(content)}
                    for name, content in artifacts.items()
                ],
            )
        except DocumentError as exc:
            record.update(
                result="pass" if exc.code == case.get("error") else "fail",
                actual_error=exc.code,
                expected_error=case.get("error"),
                detail=exc.detail,
                artifacts=[],
            )
        except Exception as exc:
            record.update(result="fail", error=repr(exc))
        after = (
            set(processor.work_root.iterdir())
            if processor.work_root.exists()
            else set()
        )
        record["work_directory_cleaned"] = after == before
        if after != before:
            record.update(
                result="fail", cleanup_difference=[str(path) for path in after ^ before]
            )
        record["runtime_exit_codes"] = [process.returncode for process in processes]
        record["source_unchanged"] = path.read_bytes() == original
        if not record["source_unchanged"]:
            record["result"] = "fail"
        record["elapsed_seconds"] = round(time.perf_counter() - start, 3)
        results.append(record)
        print(json.dumps(record, ensure_ascii=False), flush=True)
        (evidence / "results.json").write_text(
            json.dumps(results, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )
    for name, target, fixed, code in (
        (
            "missing-runtime",
            AnnotationProcessor(runtime_root=SAMPLES / "missing-runtime"),
            revision,
            "annotation_runtime_missing",
        ),
        ("revision-mismatch", processor, "0" * 64, "processor_unavailable"),
    ):
        record = {"sample": name}
        try:
            target.convert(
                SAMPLES / "coco-truth.zip",
                AnnotationConfig.model_validate(truth["cases"][0]["config"]),
                fixed,
            )
            record.update(result="fail", error="expected adapter failure")
        except DocumentError as exc:
            record.update(
                result="pass" if exc.code == code else "fail", actual_error=exc.code
            )
        results.append(record)
    (evidence / "results.json").write_text(
        json.dumps(results, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    summary = {
        "role": "GPT Codex开发者真实运行自检",
        "evidence": str(evidence),
        "passed": sum(record["result"] == "pass" for record in results),
        "failed": sum(record["result"] == "fail" for record in results),
        "truth_sha256": digest(truth_content),
        "runtime_sha256": revision,
    }
    (evidence / "summary.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(json.dumps(summary, ensure_ascii=False), flush=True)
    assert not summary["failed"], "真实样本核对存在失败，见本轮results.json。"


if __name__ == "__main__":
    main()
