"""离线校验 Roboflow 原包，并为手动 M3 运行准备显式的包内 YOLO 路径。"""

import hashlib
import io
import json
import socket
import sys
from pathlib import Path, PurePosixPath
from zipfile import ZIP_DEFLATED, ZipFile

import convert as m3

SPLITS = {"train": "train", "val": "valid", "test": "test"}
COCO_JSON = "_annotations.coco.json"
YOLO_YAML = "data.yaml"


def input_package(request):
    source = m3.local_path(request["input"]).resolve()
    if not source.is_relative_to(Path("E:/Codex存储").resolve()):
        m3.fail("annotation_invalid", "原包必须位于 E 盘存储。")
    if source.stat().st_size > m3.MAX_INPUT:
        m3.fail("annotation_limit_exceeded", "原包超过 10 MiB。")
    original = source.read_bytes()
    if len(original) > m3.MAX_INPUT:
        m3.fail("annotation_limit_exceeded", "原包超过 10 MiB。")
    files, members, _ = m3.read_package(io.BytesIO(original))
    path_cases = {}
    file_paths = {path.casefold() for path in files}
    for member in members:
        parts = member["path"].rstrip("/").split("/")
        for end in range(1, len(parts) + 1):
            part = parts[end - 1]
            path = "/".join(parts[:end])
            if (
                part.endswith((" ", "."))
                or any(ord(c) < 32 or c == "\x7f" for c in part)
                or path_cases.setdefault(path.casefold(), path) != path
                or (end < len(parts) and path.casefold() in file_paths)
            ):
                m3.fail("annotation_invalid", "ZIP含异常路径或目录冲突。")
    return original, files, members


def yolo_layout(files):
    raw = files.get(YOLO_YAML)
    if raw is None or len(raw) > 1024**2:
        m3.fail("annotation_invalid", "YOLO包缺少有界根目录data.yaml。")
    original = m3.yaml_document(raw.decode("utf-8-sig"))
    if (
        not isinstance(original, dict)
        or not all(isinstance(k, str) for k in original)
        or original.get("path") not in (None, ".")
        or original.get("download")
    ):
        m3.fail("annotation_invalid", "YOLO布局与受支持的Roboflow包不符。")
    document = dict(original)
    document.pop("path", None)
    mapping = {}
    for key, split in SPLITS.items():
        directory = f"{split}/images"
        declared = original.get(key)
        present = any(
            name.startswith(directory + "/")
            and PurePosixPath(name).suffix.lower() in m3.IMAGE_SUFFIXES
            for name in files
        )
        if declared is None:
            if not present:
                continue
            if key != "test" or not any(
                name.startswith("test/labels/") for name in files
            ):
                m3.fail("annotation_invalid", "图片目录缺少对应的YOLO声明。")
        elif declared not in (directory, f"./{directory}", f"../{directory}"):
            m3.fail("annotation_invalid", "YOLO声明不是已验证的根目录split写法。")
        if not present:
            # 部分版本仍声明空的 valid/test，真实目录和图片无需补造。
            document.pop(key, None)
            continue
        mapping[key] = {
            "declared": declared,
            "directory": directory,
            "basis": "yaml" if declared is not None else "member_inventory",
        }
        document[key] = directory
    if not mapping:
        m3.fail("annotation_invalid", "YOLO包没有可验证的图片目录。")
    return (
        original,
        json.dumps(document, ensure_ascii=False, allow_nan=False).encode(),
        mapping,
    )


def inspect(folder, request):
    original, files, members = input_package(request)
    format_ = request["format"]
    options = {"max_images": 500, "max_annotations": 50_000}
    parsed_files = files
    if format_ == "coco":
        layouts = {
            split: {"annotations": f"{split}/{COCO_JSON}", "images": split}
            for split in SPLITS.values()
            if f"{split}/{COCO_JSON}" in files
        }
        if not layouts:
            m3.fail("annotation_invalid", "COCO包缺少原split标注。")
        options["coco_splits"] = layouts
    elif format_ == "yolov5pytorch":
        _, normalized, layouts = yolo_layout(files)
        parsed_files = {**files, YOLO_YAML: normalized}
        options["yolo_yaml"] = YOLO_YAML
        if (
            sum(
                sum(bool(line.strip()) for line in io.BytesIO(data))
                for name, data in files.items()
                if "/labels/" in name and name.endswith(".txt")
            )
            > options["max_annotations"]
        ):
            m3.fail("annotation_limit_exceeded", "标签行数超限。")
    else:
        m3.fail("annotation_invalid", "未知导出格式。")

    inspector = m3.Inspector(parsed_files, options)
    image_counts = {}
    for member in members:
        path = member["path"]
        split = path.split("/", 1)[0]
        member["split"] = split if split in SPLITS.values() else None
        member["role"] = "directory" if member["directory"] else "other"
        if member["directory"]:
            continue
        if PurePosixPath(path).suffix.lower() in m3.IMAGE_SUFFIXES:
            known = (
                split in layouts
                if format_ == "coco"
                else any(
                    path.startswith(row["directory"] + "/") for row in layouts.values()
                )
            )
            if not known:
                m3.fail("annotation_invalid", "图像未归属受支持的原 split。")
            member["role"] = "image"
            image_counts[split] = image_counts.get(split, 0) + 1
            if sum(image_counts.values()) > options["max_images"]:
                m3.fail("annotation_limit_exceeded", "图片数量超限。")
            inspector.image(path, {"path": path})
        elif path == YOLO_YAML or path.endswith("/" + COCO_JSON):
            member["role"] = "annotation_index"
        elif "/labels/" in path and path.endswith(".txt"):
            member["role"] = "label"
    if not image_counts:
        m3.fail("annotation_invalid", "包内没有图片。")
    if format_ == "coco":
        inspector.coco()
    else:
        inspector.yolo()
    m3.save(
        folder,
        "export-inventory.json",
        {
            "schema_version": 1,
            "format": format_,
            "source": {"sha256": m3.digest(original), "bytes": len(original)},
            "images_by_split": image_counts,
            "layout": layouts,
            "members": members,
        },
        limit=8 * 1024**2,
    )
    return {"images_by_split": image_counts}


def convert_yolo(folder, request):
    original, files, members = input_package(request)
    raw, normalized, mapping = yolo_layout(files)
    adapted = folder / "layout-input.zip"
    with ZipFile(adapted, "x", compression=ZIP_DEFLATED) as archive:
        for member in members:
            path = member["path"]
            archive.writestr(
                path, normalized if path == YOLO_YAML else files.get(path, b"")
            )
    if adapted.stat().st_size > m3.MAX_INPUT:
        m3.fail("annotation_limit_exceeded", "临时路径适配副本超过10MiB。")
    options = dict(request["config"])
    options.pop("roboflow_yolo_layout")
    m3.save(
        folder,
        "request.json",
        {
            "input": str(adapted),
            "runtime_manifest": request["runtime_manifest"],
            "runtime_sha256": request["runtime_sha256"],
            "config": options,
        },
    )
    result = m3.convert(folder)
    dataset = json.loads((folder / m3.OUTPUTS[0]).read_bytes())
    dataset["roboflow_yolo_layout"] = {
        "mapping": mapping,
        "adapted_input": dataset["source"],
        "adapted_yaml_sha256": m3.digest(normalized),
    }
    dataset["source"] = {"sha256": m3.digest(original), "bytes": len(original)}
    dataset["package_inventory"] = members
    for item in dataset["raw_sources"]:
        if item["path"] == YOLO_YAML:
            item.update(
                sha256=m3.digest(files[YOLO_YAML]),
                text=files[YOLO_YAML].decode("utf-8"),
            )
    for split in dataset["splits"]:
        split["declaration"]["raw"] = raw
    identity = request["roboflow_runtime_sha256"]
    dataset["runtime_sha256"] = identity
    result["quality_report"]["runtime_sha256"] = identity
    m3.save(folder, m3.OUTPUTS[0], dataset)
    m3.save(
        folder,
        m3.OUTPUTS[1],
        result["quality_report"],
        m3.MAX_EXPANDED - (folder / m3.OUTPUTS[0]).stat().st_size,
    )
    return result


def main():
    folder = m3.local_path(sys.argv[1]).resolve()
    if not folder.is_relative_to(Path("E:/Codex存储").resolve()):
        return 1
    socket.socket = m3.no_network
    socket.create_connection = m3.no_network
    socket.getaddrinfo = m3.no_network
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
    try:
        request = json.loads((folder / "request.json").read_bytes())
        m3.validate_runtime(request)
        identity = hashlib.sha256(
            request["runtime_sha256"].encode("ascii") + Path(__file__).read_bytes()
        ).hexdigest()
        if request["roboflow_runtime_sha256"] != identity:
            m3.fail("processor_unavailable", "Roboflow包校验运行身份不一致。")
        result = (
            convert_yolo(folder, request)
            if request["mode"] == "yolo"
            else inspect(folder, request)
        )
        m3.save(folder, "result.json", result)
        return 0
    except m3.ConversionFailure as error:
        code = error.code
    except (OSError, ValueError, TypeError, KeyError, OverflowError):
        code = "annotation_invalid"
    m3.save(
        folder,
        "result.json",
        {"error": {"code": code, "detail": "Roboflow包未通过离线检查。"}},
    )
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
