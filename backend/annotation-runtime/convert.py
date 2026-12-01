"""离线读取有界COCO/YOLO矩形证据；父进程监督超时、内存与产物登记。"""

from __future__ import annotations

import hashlib
import io
import json
import math
import posixpath
import re
import socket
import stat
import sys
import warnings
import zipfile
from collections import Counter
from importlib.metadata import PackageNotFoundError, version
from pathlib import Path

PACKAGES = {"pillow": "13.0.0", "pyyaml": "6.0.3"}
MAX_INPUT = 10 * 1024**2
MAX_MEMBER = 32 * 1024**2
MAX_EXPANDED = 64 * 1024**2
MAX_PIXELS = 20_000_000
MAX_TOTAL_PIXELS = 100_000_000
MAX_ISSUES = 5000
MAX_CANDIDATES = 1000
MAX_JSON_NODES = 1_000_000
MAX_DEPTH = 64
IMAGE_SUFFIXES = {".png", ".jpg", ".jpeg", ".gif", ".webp", ".bmp", ".tif", ".tiff"}
OUTPUTS = ("detection-dataset.json", "annotation-quality.json")


class ConversionFailure(Exception):
    def __init__(self, code, detail):
        super().__init__(detail)
        self.code, self.detail = code, detail


def fail(code, detail):
    raise ConversionFailure(code, detail)


def digest(value):
    return hashlib.sha256(value).hexdigest()


def save(folder, name, value, limit=MAX_EXPANDED):
    encoder = json.JSONEncoder(
        ensure_ascii=False, separators=(",", ":"), allow_nan=False
    )
    size = 0
    with (folder / name).open("wb") as stream:
        for chunk in encoder.iterencode(value):
            content = chunk.encode("utf-8")
            size += len(content)
            if size + 1 > limit:
                fail("annotation_limit_exceeded", "标注派生产物合计超过64MiB。")
            stream.write(content)
        stream.write(b"\n")


def no_network(*args, **kwargs):
    raise OSError("标注解析不允许网络访问。")


def local_path(value):
    if not isinstance(value, str):
        fail("annotation_invalid", "标注输入路径无效。")
    path = Path(value)
    if not path.is_absolute() or value.startswith(("\\\\", "//")):
        fail("annotation_invalid", "仅接受绝对本地文件路径。")
    return path


def is_storage_path(path):
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
    from kei.settings import is_controlled_storage_path

    return is_controlled_storage_path(path)


def validate_runtime(request):
    try:
        content = local_path(request["runtime_manifest"]).read_bytes()
        manifest = json.loads(content)
        installed = {name: version(name) for name in PACKAGES}
        lock = Path(__file__).with_name("uv.lock").read_bytes()
        implementation = {
            "annotation-runtime/convert.py": digest(Path(__file__).read_bytes()),
            "src/kei/processing/image_structure.py": digest(
                (
                    Path(__file__).resolve().parents[1]
                    / "src/kei/processing/image_structure.py"
                ).read_bytes()
            ),
        }
    except (OSError, ValueError, KeyError, PackageNotFoundError) as exc:
        raise ConversionFailure(
            "processor_unavailable", "固定标注环境缺失或清单无法读取。"
        ) from exc
    expected = {
        "schema_version": 2,
        "processor_version": "1",
        "runtime_lock_sha256": digest(lock),
        "packages": PACKAGES,
        "implementation_files_sha256": implementation,
    }
    if (
        digest(content) != request.get("runtime_sha256")
        or manifest != expected
        or installed != PACKAGES
    ):
        fail("processor_unavailable", "标注运行清单、锁或实际依赖与固定身份不一致。")


def options_from(request):
    options = request.get("config")
    allowed = {
        "format",
        "max_images",
        "max_annotations",
        "timeout_seconds",
        "coco_splits",
        "yolo_yaml",
    }
    if not isinstance(options, dict) or options.keys() - allowed:
        fail("annotation_invalid", "标注配置含未知字段或类型无效。")
    options = dict(options)
    for name, default, maximum in (
        ("max_images", 500, 500),
        ("max_annotations", 50_000, 50_000),
        ("timeout_seconds", 60, 120),
    ):
        value = options.setdefault(name, default)
        if type(value) is not int or not 1 <= value <= maximum:
            fail("annotation_invalid", "标注配置超出允许范围。")
    splits = options.setdefault("coco_splits", {})
    yaml_path = options.setdefault("yolo_yaml", None)
    if options.get("format") == "coco":
        if (
            not isinstance(splits, dict)
            or not 1 <= len(splits) <= 10
            or yaml_path is not None
        ):
            fail("annotation_invalid", "COCO须声明1至10个原split，不能混用YOLO声明。")
        for name, item in splits.items():
            if (
                not isinstance(name, str)
                or not name.strip()
                or len(name) > 100
                or not isinstance(item, dict)
                or set(item) != {"annotations", "images"}
                or not all(isinstance(value, str) for value in item.values())
            ):
                fail("annotation_invalid", "COCO split声明无效。")
    elif options.get("format") == "yolo":
        if splits != {} or not isinstance(yaml_path, str) or not yaml_path.strip():
            fail("annotation_invalid", "YOLO须声明包内YAML，不能混用COCO声明。")
    else:
        fail("annotation_invalid", "标注格式须为coco或yolo。")
    return options


def internal_path(value, base="", allow_root=False):
    if (
        not isinstance(value, str)
        or not value
        or len(value) > 2048
        or value.startswith("/")
        or "\\" in value
        or ":" in value
        or any(ord(character) < 32 for character in value)
    ):
        fail("annotation_invalid", "包内引用含绝对路径、URL或异常路径。")
    result = posixpath.normpath(posixpath.join(base, value))
    if result == ".." or result.startswith("../"):
        fail("annotation_invalid", "包内引用逃出ZIP根目录。")
    if result == "." and not allow_root:
        fail("annotation_invalid", "文件引用不能指向包根。")
    return "" if result == "." else result


def member_path(value):
    plain = value.removesuffix("/")
    if not plain or any(part in ("", ".", "..") for part in plain.split("/")):
        fail("annotation_invalid", "ZIP成员路径异常。")
    internal_path(plain)
    return plain


def read_package(source):
    files, inventory, seen = {}, [], set()
    expanded = 0
    try:
        with zipfile.ZipFile(source) as archive:
            members = archive.infolist()
            if len(members) > 1000:
                fail("annotation_limit_exceeded", "ZIP成员超过1000项。")
            for member in members:
                if member.orig_filename != member.filename:
                    fail("annotation_invalid", "ZIP成员名称含截断字符。")
                name = member_path(member.filename)
                canonical = name.casefold()
                if canonical in seen:
                    fail("annotation_invalid", "ZIP含重复或大小写冲突成员。")
                seen.add(canonical)
                mode = member.external_attr >> 16
                kind = stat.S_IFMT(mode)
                if member.flag_bits & 1 or kind not in (0, stat.S_IFREG, stat.S_IFDIR):
                    fail("annotation_invalid", "ZIP含加密、符号链接或特殊成员。")
                if member.file_size > MAX_MEMBER:
                    fail("annotation_limit_exceeded", "ZIP单成员展开超过32MiB。")
                expanded += member.file_size
                if expanded > MAX_EXPANDED:
                    fail("annotation_limit_exceeded", "ZIP总展开超过64MiB。")
                with archive.open(member) as stream:
                    content = stream.read(MAX_MEMBER + 1)
                if len(content) != member.file_size or len(content) > MAX_MEMBER:
                    fail("annotation_invalid", "ZIP成员实际大小与目录不符。")
                if member.is_dir() and content:
                    fail("annotation_invalid", "ZIP目录成员含数据。")
                inventory.append(
                    {
                        "path": member.filename,
                        "bytes": len(content),
                        "sha256": digest(content),
                        "directory": member.is_dir(),
                    }
                )
                if not member.is_dir():
                    files[name] = content
    except (
        zipfile.BadZipFile,
        OSError,
        RuntimeError,
        NotImplementedError,
        EOFError,
        UnicodeError,
    ) as exc:
        raise ConversionFailure(
            "annotation_invalid", "ZIP损坏或无法安全读取。"
        ) from exc
    # 文件和目录前缀相撞也不能作为一棵可靠的包内目录树。
    file_names = {item.casefold() for item in files}
    for name in files:
        parts = name.split("/")
        if any(
            "/".join(parts[:index]).casefold() in file_names
            for index in range(1, len(parts))
        ):
            fail("annotation_invalid", "ZIP文件与目录前缀冲突。")
    return files, inventory, expanded


def json_document(text):
    # 在json构造前限制嵌套，字符串内的括号不参与计数。
    depth, quoted, escaped = 0, False, False
    for character in text:
        if quoted:
            if escaped:
                escaped = False
            elif character == "\\":
                escaped = True
            elif character == '"':
                quoted = False
        elif character == '"':
            quoted = True
        elif character in "[{":
            depth += 1
            if depth > MAX_DEPTH:
                fail("annotation_limit_exceeded", "JSON嵌套超过64层。")
        elif character in "]}":
            depth -= 1

    def pairs(values):
        result = {}
        for key, value in values:
            if key in result:
                fail("annotation_invalid", "JSON含重复key。")
            result[key] = value
        return result

    def constant(value):
        fail("annotation_invalid", f"JSON含非标准数值{value}。")

    try:
        result = json.loads(text, object_pairs_hook=pairs, parse_constant=constant)
    except (ValueError, RecursionError) as exc:
        raise ConversionFailure("annotation_invalid", "COCO JSON无法解析。") from exc
    stack, count = [result], 0
    while stack:
        value = stack.pop()
        count += 1
        if count > MAX_JSON_NODES:
            fail("annotation_limit_exceeded", "JSON节点超过预算。")
        if isinstance(value, dict):
            stack.extend(value.values())
        elif isinstance(value, list):
            stack.extend(value)
        elif isinstance(value, float) and not math.isfinite(value):
            fail("annotation_invalid", "JSON数值超出有限表示范围。")
    return result


def yaml_document(text):
    import yaml

    try:
        count = 0
        for token in yaml.scan(text, Loader=yaml.SafeLoader):
            count += 1
            if count > 10_000:
                fail("annotation_limit_exceeded", "YAML token超过10000项。")
            if isinstance(token, (yaml.tokens.AnchorToken, yaml.tokens.AliasToken)):
                fail("annotation_unsupported", "YAML anchor/alias不受支持。")
        depth, nodes = 0, 0
        for event in yaml.parse(text, Loader=yaml.SafeLoader):
            if isinstance(
                event, (yaml.events.MappingStartEvent, yaml.events.SequenceStartEvent)
            ):
                depth += 1
                nodes += 1
            elif isinstance(
                event, (yaml.events.MappingEndEvent, yaml.events.SequenceEndEvent)
            ):
                depth -= 1
            elif isinstance(event, yaml.events.ScalarEvent):
                nodes += 1
            if depth > MAX_DEPTH or nodes > 10_000:
                fail("annotation_limit_exceeded", "YAML节点或嵌套超过预算。")
        root = yaml.compose(text, Loader=yaml.SafeLoader)
        scalar_tags = {
            f"tag:yaml.org,2002:{tag}"
            for tag in ("null", "bool", "int", "float", "str")
        }

        def build(node):
            if node.tag == "tag:yaml.org,2002:merge":
                fail("annotation_unsupported", "YAML merge不受支持。")
            if isinstance(node, yaml.nodes.MappingNode):
                if node.tag != "tag:yaml.org,2002:map":
                    fail("annotation_unsupported", "YAML自定义类型不受支持。")
                result = {}
                for key_node, value_node in node.value:
                    key = build(key_node)
                    if not isinstance(key, (str, int, float, bool, type(None))):
                        fail("annotation_invalid", "YAML映射key必须为标量。")
                    if key in result:
                        fail("annotation_invalid", "YAML含重复key。")
                    result[key] = build(value_node)
                return result
            if isinstance(node, yaml.nodes.SequenceNode):
                if node.tag != "tag:yaml.org,2002:seq":
                    fail("annotation_unsupported", "YAML自定义类型不受支持。")
                return [build(item) for item in node.value]
            if node.tag not in scalar_tags:
                fail("annotation_unsupported", "YAML非JSON标量类型不受支持。")
            loader = yaml.SafeLoader("")
            try:
                result = loader.construct_object(node)
            finally:
                loader.dispose()
            if isinstance(result, float) and not math.isfinite(result):
                fail("annotation_invalid", "YAML含非有限数值。")
            return result

        return build(root) if root is not None else None
    except (yaml.YAMLError, ValueError, TypeError, RecursionError) as exc:
        raise ConversionFailure(
            "annotation_invalid", "YOLO YAML无法安全解析。"
        ) from exc


def numeric(value):
    return type(value) is int or type(value) is float and math.isfinite(value)


class Inspector:
    def __init__(self, files, options, directories=()):
        self.files, self.options = files, options
        self.directories = set(directories)
        self.raw_sources, self.raw_seen = [], set()
        self.issues, self.issue_counts = [], Counter()
        self.images, self.annotations = 0, 0
        self.pixels = 0
        self.decoded, self.image_errors = {}, {}
        self.referenced, self.label_references = set(), set()
        self.splits = []

    def issue(self, code, detail, location, severity="error"):
        self.issue_counts[severity] += 1
        if len(self.issues) < MAX_ISSUES:
            self.issues.append(
                {
                    "code": code,
                    "severity": severity,
                    "detail": detail,
                    "location": location,
                }
            )

    def source(self, path, kind):
        if path not in self.files:
            fail("annotation_invalid", f"声明文件不存在：{path}")
        content = self.files[path]
        if kind == "yaml" and len(content) > 1024**2:
            fail("annotation_limit_exceeded", "YAML超过1MiB。")
        try:
            text = content.decode("utf-8-sig")
            original = content.decode("utf-8")
        except UnicodeDecodeError as exc:
            raise ConversionFailure(
                "annotation_invalid", "标注文件不是UTF8文本。"
            ) from exc
        if path not in self.raw_seen:
            self.raw_seen.add(path)
            self.raw_sources.append(
                {
                    "path": path,
                    "kind": kind,
                    "sha256": digest(content),
                    "text": original,
                }
            )
        return text

    def count(self, images=0, annotations=0):
        self.images += images
        self.annotations += annotations
        if (
            self.images > self.options["max_images"]
            or self.annotations > self.options["max_annotations"]
        ):
            fail(
                "annotation_limit_exceeded", "图片或标注计数超过配置预算（含无效项）。"
            )

    def image(self, path, location):
        from PIL import Image, UnidentifiedImageError

        from kei.processing.image_structure import (
            ImageContainerError,
            inspect_container,
        )

        self.referenced.add(path)
        if path not in self.files:
            self.issue("image.missing", "引用图片不存在。", location)
            return None
        if path not in self.decoded and path not in self.image_errors:
            content = self.files[path]
            try:
                inspect_container(content)
                with warnings.catch_warnings():
                    warnings.simplefilter("error", Image.DecompressionBombWarning)
                    with Image.open(io.BytesIO(content)) as image:
                        if image.format not in ("PNG", "JPEG"):
                            self.image_errors[path] = (
                                "image.format",
                                "仅支持PNG/JPEG图片。",
                            )
                        elif getattr(image, "n_frames", 1) != 1:
                            self.image_errors[path] = (
                                "image.frames",
                                "仅支持单帧图片。",
                            )
                        else:
                            width, height = image.size
                            if width * height > MAX_PIXELS:
                                fail(
                                    "annotation_limit_exceeded",
                                    "单图超过20MP像素预算。",
                                )
                            self.pixels += width * height
                            if self.pixels > MAX_TOTAL_PIXELS:
                                fail(
                                    "annotation_limit_exceeded",
                                    "累计解码超过100MP像素预算。",
                                )
                            image.verify()
                    if path not in self.image_errors:
                        with Image.open(io.BytesIO(content)) as image:
                            image.load()
                            orientation = image.getexif().get(274, 1)
                            rgba = image.convert("RGBA")
                            thumbnail = rgba.convert("L").resize(
                                (9, 8), Image.Resampling.LANCZOS
                            )
                            pixels = list(thumbnail.get_flattened_data())
                            dhash = 0
                            for row in range(8):
                                for column in range(8):
                                    dhash = (dhash << 1) | (
                                        pixels[row * 9 + column]
                                        > pixels[row * 9 + column + 1]
                                    )
                            self.decoded[path] = {
                                "width": width,
                                "height": height,
                                "byte_sha256": digest(content),
                                "rgba_sha256": digest(rgba.tobytes()),
                                "pixel_mode": "RGBA",
                                "exif_orientation": orientation,
                                "dhash": f"{dhash:016x}",
                            }
            except ImageContainerError as exc:
                self.image_errors[path] = (exc.code, exc.detail)
            except (ValueError, OSError, SyntaxError, UnidentifiedImageError) as exc:
                self.image_errors[path] = (
                    "image.decode",
                    f"图片无法完整解码：{type(exc).__name__}。",
                )
            except (
                Image.DecompressionBombError,
                Image.DecompressionBombWarning,
            ) as exc:
                raise ConversionFailure(
                    "annotation_limit_exceeded", "图片解码像素超过预算。"
                ) from exc
        if path in self.image_errors:
            code, detail = self.image_errors[path]
            self.issue(code, detail, location)
            return None
        result = self.decoded[path]
        if result["exif_orientation"] != 1:
            self.issue(
                "image.exif_orientation",
                "EXIF方向不是默认值，未旋转图片或框，须人工核对。",
                location,
                "warning",
            )
        return result

    def rows(self, document, field, location):
        result = document.get(field)
        if not isinstance(result, list):
            self.issue(
                "coco.structure",
                f"{field}必须为数组。",
                {**location, "pointer": f"/{field}"},
            )
            return []
        return result

    def coco(self):
        for name, declaration in self.options["coco_splits"].items():
            source_path = internal_path(declaration["annotations"])
            directory = internal_path(declaration["images"], allow_root=True)
            document = json_document(self.source(source_path, "json"))
            if not isinstance(document, dict):
                fail("annotation_invalid", "COCO声明根节点须为对象。")
            location = {"split": name, "path": source_path}
            images = self.rows(document, "images", location)
            categories = self.rows(document, "categories", location)
            annotations = self.rows(document, "annotations", location)
            self.count(len(images), len(annotations))
            split = {
                "name": name,
                "declaration": declaration,
                "categories": [],
                "images": [],
                "annotations": [],
            }
            ids = {
                key: Counter(
                    item["id"]
                    for item in rows
                    if isinstance(item, dict) and type(item.get("id")) is int
                )
                for key, rows in (
                    ("images", images),
                    ("categories", categories),
                    ("annotations", annotations),
                )
            }
            for index, raw in enumerate(categories):
                source = {"path": source_path, "pointer": f"/categories/{index}"}
                split["categories"].append({"raw": raw, "source": source})
                self.coco_id(raw, ids["categories"], {**location, **source}, "category")
                if (
                    not isinstance(raw, dict)
                    or not isinstance(raw.get("name"), str)
                    or not raw["name"].strip()
                ):
                    self.issue(
                        "category.name",
                        "类别name须为非空字符串。",
                        {**location, **source},
                    )
                if isinstance(raw, dict) and (
                    raw.get("keypoints") or raw.get("skeleton")
                ):
                    self.issue(
                        "annotation.unsupported",
                        "类别包含关键点语义，未降级为矩形。",
                        {**location, **source},
                    )
            image_by_id = {}
            for index, raw in enumerate(images):
                source = {"path": source_path, "pointer": f"/images/{index}"}
                item_location = {**location, **source}
                before = self.issue_counts["error"]
                valid_id = self.coco_id(raw, ids["images"], item_location, "image")
                entry = {
                    "raw": raw,
                    "source": source,
                    "path": None,
                    "decoded": None,
                    "negative_status": "unknown",
                }
                split["images"].append(entry)
                if isinstance(raw, dict):
                    if (
                        not isinstance(raw.get("file_name"), str)
                        or not raw["file_name"]
                    ):
                        self.issue(
                            "image.file_name",
                            "图片file_name须为非空字符串。",
                            item_location,
                        )
                    else:
                        entry["path"] = internal_path(raw["file_name"], directory)
                        entry["decoded"] = self.image(
                            entry["path"],
                            {**item_location, "image_path": entry["path"]},
                        )
                    for dimension in ("width", "height"):
                        if type(raw.get(dimension)) is not int or raw[dimension] <= 0:
                            self.issue(
                                "image.dimensions",
                                "COCO图片宽高须为正整数。",
                                item_location,
                            )
                        elif (
                            entry["decoded"]
                            and raw[dimension] != entry["decoded"][dimension]
                        ):
                            self.issue(
                                "image.dimensions",
                                "声明宽高与实际解码不一致。",
                                item_location,
                            )
                    entry["validation_status"] = (
                        "passed" if self.issue_counts["error"] == before else "failed"
                    )
                    if valid_id:
                        image_by_id[raw["id"]] = entry
            referenced_ids = set()
            for index, raw in enumerate(annotations):
                source = {"path": source_path, "pointer": f"/annotations/{index}"}
                item_location = {**location, **source}
                before = self.issue_counts["error"]
                self.coco_id(raw, ids["annotations"], item_location, "annotation")
                entry = {
                    "raw": raw,
                    "source": source,
                    "image_path": None,
                    "normalized": None,
                }
                split["annotations"].append(entry)
                if not isinstance(raw, dict):
                    continue
                image_id, category_id = raw.get("image_id"), raw.get("category_id")
                image = image_by_id.get(image_id) if type(image_id) is int else None
                if image is None:
                    self.issue(
                        "annotation.image_reference",
                        "image_id不存在、重复或类型无效。",
                        item_location,
                    )
                else:
                    referenced_ids.add(image_id)
                    entry["image_path"] = image["path"]
                if (
                    type(category_id) is not int
                    or ids["categories"].get(category_id) != 1
                ):
                    self.issue(
                        "annotation.category_reference",
                        "category_id不存在、重复或类型无效。",
                        item_location,
                    )
                if (
                    ("segmentation" in raw and raw["segmentation"] != [])
                    or ("keypoints" in raw and raw["keypoints"] != [])
                    or type(raw.get("num_keypoints", 0)) is not int
                    or raw.get("num_keypoints", 0) != 0
                    or type(raw.get("iscrowd", 0)) is not int
                    or raw.get("iscrowd", 0) != 0
                ):
                    self.issue(
                        "annotation.unsupported",
                        "分割、关键点或crowd语义不受支持，原始记录已保留。",
                        item_location,
                    )
                if "area" in raw and (not numeric(raw["area"]) or raw["area"] < 0):
                    self.issue(
                        "annotation.area",
                        "area须为有限非负数，不强称等于矩形面积。",
                        item_location,
                    )
                bbox = raw.get("bbox")
                xyxy = None
                if (
                    not isinstance(bbox, list)
                    or len(bbox) != 4
                    or not all(numeric(value) for value in bbox)
                ):
                    self.issue(
                        "annotation.bbox",
                        "bbox须为四个有限数值[x,y,w,h]。",
                        item_location,
                    )
                else:
                    x, y, width, height = bbox
                    try:
                        xyxy = [x, y, x + width, y + height]
                    except OverflowError:
                        xyxy = [x, y, float("inf"), float("inf")]
                    if (
                        width <= 0
                        or height <= 0
                        or x < 0
                        or y < 0
                        or not all(numeric(value) for value in xyxy)
                    ):
                        self.issue(
                            "annotation.bbox",
                            "矩形宽高须为正且起点非负。",
                            item_location,
                        )
                    elif (
                        image
                        and image["decoded"]
                        and (
                            xyxy[2] > image["decoded"]["width"]
                            or xyxy[3] > image["decoded"]["height"]
                        )
                    ):
                        self.issue(
                            "annotation.bbox", "矩形超出实际图片边界。", item_location
                        )
                if (
                    self.issue_counts["error"] == before
                    and image
                    and image["decoded"]
                    and image.get("validation_status") == "passed"
                ):
                    entry["normalized"] = {"xyxy": xyxy}
            for image in split["images"]:
                raw = image["raw"]
                if isinstance(raw, dict) and type(raw.get("id")) is int:
                    if ids["images"][raw["id"]] == 1:
                        image["negative_status"] = (
                            "annotated"
                            if raw["id"] in referenced_ids
                            else "explicit_negative"
                        )
            self.splits.append(split)

    def coco_id(self, raw, counts, location, kind):
        if not isinstance(raw, dict) or type(raw.get("id")) is not int:
            self.issue(f"{kind}.id", "记录须为对象，id须为严格整数。", location)
            return False
        if counts[raw["id"]] != 1:
            self.issue(f"{kind}.id", "同split内id重复。", location)
            return False
        return True

    def yolo(self):
        source_path = internal_path(self.options["yolo_yaml"])
        document = yaml_document(self.source(source_path, "yaml"))
        if not isinstance(document, dict) or not all(
            isinstance(key, str) for key in document
        ):
            fail("annotation_invalid", "YOLO YAML根节点须为字符串key的映射。")
        if document.get("download"):
            fail("annotation_unsupported", "YOLO下载指令不受支持。")
        names = document.get("names")
        if isinstance(names, list):
            class_names = names
        elif (
            isinstance(names, dict)
            and all(type(key) is int for key in names)
            and set(names) == set(range(len(names)))
        ):
            class_names = [names[key] for key in range(len(names))]
        else:
            fail("annotation_invalid", "YOLO names须为列表或连续0起整数映射。")
        if not class_names or not all(
            isinstance(name, str) and name.strip() for name in class_names
        ):
            fail("annotation_invalid", "YOLO类别名须为非空字符串。")
        if "nc" in document and (
            type(document["nc"]) is not int or document["nc"] != len(class_names)
        ):
            fail("annotation_invalid", "YOLO nc与names不一致。")
        base = posixpath.dirname(source_path)
        if "path" in document:
            base = internal_path(document["path"], base, allow_root=True)
        declarations = {
            key: document[key]
            for key in ("train", "val", "test")
            if document.get(key) is not None
        }
        if not declarations:
            fail("annotation_invalid", "YOLO须声明train/val/test中的至少一个目录。")
        for name, value in declarations.items():
            if not isinstance(value, str):
                fail(
                    "annotation_unsupported",
                    "YOLO仅支持目录声明，不支持列表或其它类型。",
                )
            directory = internal_path(value, base, allow_root=True)
            if directory in self.files:
                fail("annotation_unsupported", "YOLO列表文件不受支持。")
            if directory not in self.directories and not any(
                path.startswith(directory + "/") if directory else True
                for path in self.files
            ):
                fail("annotation_invalid", "YOLO声明目录不存在。")
            parts = directory.split("/") if directory else []
            if "images" not in parts:
                fail(
                    "annotation_unsupported",
                    "YOLO图片目录须含images路径段以确定labels对应目录。",
                )
            image_segment = len(parts) - 1 - parts[::-1].index("images")
            label_parts = list(parts)
            label_parts[image_segment] = "labels"
            labels_directory = "/".join(label_parts)
            split = {
                "name": name,
                "declaration": {
                    "yaml": source_path,
                    "directory": directory,
                    "raw": document,
                },
                "categories": [
                    {
                        "raw": {"id": index, "name": label},
                        "source": {"path": source_path, "pointer": f"/names/{index}"},
                    }
                    for index, label in enumerate(class_names)
                ],
                "images": [],
                "annotations": [],
            }
            paths = sorted(
                path
                for path in self.files
                if path.startswith(directory + "/")
                and Path(path).suffix.lower() in IMAGE_SUFFIXES
            )
            for path in paths:
                self.count(images=1)
                relative = path[len(directory) + 1 :]
                label_path = posixpath.join(
                    labels_directory,
                    str(Path(relative).with_suffix(".txt")).replace("\\", "/"),
                )
                location = {"split": name, "path": label_path, "image_path": path}
                decoded = self.image(path, location)
                image = {
                    "raw": {"file_name": relative},
                    "source": {"path": source_path, "pointer": f"/{name}"},
                    "path": path,
                    "decoded": decoded,
                    "negative_status": "negative_unconfirmed",
                }
                split["images"].append(image)
                self.label_references.add(label_path)
                if label_path not in self.files:
                    self.issue(
                        "negative_unconfirmed",
                        "缺少同名txt；KEI不将资料缺失认定为已知负样本。",
                        location,
                    )
                    continue
                text = self.source(label_path, "txt")
                lines = [
                    (index, line)
                    for index, line in enumerate(text.splitlines(), 1)
                    if line.strip()
                ]
                image["negative_status"] = "annotated" if lines else "explicit_negative"
                self.count(annotations=len(lines))
                for index, line in lines:
                    item_location = {**location, "line": index}
                    entry = {
                        "raw": line,
                        "source": {"path": label_path, "line": index},
                        "image_path": path,
                        "normalized": None,
                    }
                    split["annotations"].append(entry)
                    values = line.split()
                    if len(values) != 5:
                        self.issue(
                            "annotation.unsupported",
                            "YOLO每行须严格5项；未忽略额外的分割/姿态字段。",
                            item_location,
                        )
                        continue
                    if (
                        len(values[0]) > 10
                        or not re.fullmatch(r"[0-9]+", values[0])
                        or int(values[0]) >= len(class_names)
                    ):
                        self.issue(
                            "annotation.category_reference",
                            "YOLO class须为names范围内的0起整数。",
                            item_location,
                        )
                        continue
                    try:
                        coordinates = [float(value) for value in values[1:]]
                    except ValueError:
                        self.issue(
                            "annotation.bbox", "YOLO坐标须为有限数值。", item_location
                        )
                        continue
                    if not all(
                        math.isfinite(value) and 0 <= value <= 1
                        for value in coordinates
                    ):
                        self.issue(
                            "annotation.bbox",
                            "YOLO坐标须有限且位于[0,1]。",
                            item_location,
                        )
                        continue
                    cx, cy, width, height = coordinates
                    left, top, right, bottom = (
                        cx - width / 2,
                        cy - height / 2,
                        cx + width / 2,
                        cy + height / 2,
                    )
                    if (
                        width <= 0
                        or height <= 0
                        or left < 0
                        or top < 0
                        or right > 1
                        or bottom > 1
                    ):
                        self.issue(
                            "annotation.bbox",
                            "YOLO宽高须为正，框边界须完整位于图内。",
                            item_location,
                        )
                        continue
                    if decoded:
                        entry["normalized"] = {
                            "xyxy": [
                                left * decoded["width"],
                                top * decoded["height"],
                                right * decoded["width"],
                                bottom * decoded["height"],
                            ]
                        }
            self.splits.append(split)

    def unreferenced(self):
        image_paths = {
            path for path in self.files if Path(path).suffix.lower() in IMAGE_SUFFIXES
        }
        if max(self.images, len(image_paths)) > self.options["max_images"]:
            fail("annotation_limit_exceeded", "包内图片计数超过预算（含未引用项）。")
        for path in sorted(image_paths - self.referenced):
            self.issue("image.unreferenced", "包内图片未被声明引用。", {"path": path})
        for path in sorted(self.files):
            if path.lower().endswith(".txt") and path not in self.label_references:
                # COCO附带文本并非标签；YOLO仅把labels目录内txt认定为孤立标签。
                if self.options["format"] == "yolo" and "labels" in path.split("/"):
                    text = self.source(path, "txt")
                    self.count(
                        annotations=sum(
                            bool(line.strip()) for line in text.splitlines()
                        )
                    )
                    self.issue(
                        "annotation.orphan",
                        "标签没有对应的已声明图片。",
                        {"path": path},
                    )

    def duplicates(self):
        candidates, truncated = [], False
        entries = [
            (split["name"], image)
            for split in self.splits
            for image in split["images"]
            if image["decoded"]
        ]
        for index, (left_split, left) in enumerate(entries):
            for right_split, right in entries[index + 1 :]:
                if left_split == right_split:
                    continue
                a, b = left["decoded"], right["decoded"]
                location = {
                    "split": left_split,
                    "image_path": left["path"],
                    "other_split": right_split,
                    "other_image_path": right["path"],
                }
                if a["byte_sha256"] == b["byte_sha256"]:
                    self.issue(
                        "duplicate.bytes", "不同split图片字节摘要相同。", location
                    )
                elif (a["width"], a["height"], a["rgba_sha256"]) == (
                    b["width"],
                    b["height"],
                    b["rgba_sha256"],
                ):
                    self.issue(
                        "duplicate.pixels",
                        "不同split图片尺寸及RGBA像素摘要相同。",
                        location,
                    )
                else:
                    distance = (int(a["dhash"], 16) ^ int(b["dhash"], 16)).bit_count()
                    if distance <= 4:
                        if len(candidates) < MAX_CANDIDATES:
                            candidates.append(
                                {
                                    **location,
                                    "dhash_distance": distance,
                                    "status": "needs_review",
                                }
                            )
                            self.issue(
                                "duplicate.similar",
                                "dHash相似候选须人工核对，尚未证明同图或泄漏。",
                                location,
                                "warning",
                            )
                        else:
                            truncated = True
        if truncated:
            self.issue(
                "duplicate.candidates_truncated",
                "相似候选超过1000对，后续候选未记录，须人工核对。",
                {},
                "error",
            )
        return candidates, truncated


def convert(folder):
    socket.socket = no_network
    socket.create_connection = no_network
    socket.getaddrinfo = no_network
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
    try:
        request = json.loads((folder / "request.json").read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        raise ConversionFailure("annotation_invalid", "解析请求无法读取。") from exc
    if not isinstance(request, dict):
        fail("annotation_invalid", "解析请求须为对象。")
    validate_runtime(request)
    options = options_from(request)
    source = local_path(request.get("input"))
    try:
        if source.stat().st_size > MAX_INPUT:
            fail("annotation_limit_exceeded", "输入超过10MiB。")
        content = source.read_bytes()
    except OSError as exc:
        raise ConversionFailure("annotation_invalid", "输入ZIP无法读取。") from exc
    files, inventory, expanded = read_package(io.BytesIO(content))
    inspector = Inspector(
        files,
        options,
        [item["path"].rstrip("/") for item in inventory if item["directory"]],
    )
    if options["format"] == "coco":
        inspector.coco()
    else:
        inspector.yolo()
    inspector.unreferenced()
    if not inspector.images:
        inspector.issue(
            "empty_dataset", "没有已声明图片；空数据集不等于有图片的明确负样本。", {}
        )
    candidates, candidates_truncated = inspector.duplicates()
    issue_count = sum(inspector.issue_counts.values())
    issues_truncated = issue_count > len(inspector.issues)
    if issues_truncated:
        inspector.issue(
            "inspection.issues_truncated",
            "问题记录超过5000条，部分位置未记录；不能视为质量通过。",
            {},
        )
        # 保留明确截断说明，即使问题列表已满。
        inspector.issues[-1] = {
            "code": "inspection.issues_truncated",
            "severity": "error",
            "detail": "问题记录超过5000条，部分位置未记录；不能视为质量通过。",
            "location": {},
        }
    counts = {
        "images": inspector.images,
        "annotations": inspector.annotations,
        "decoded_images": len(inspector.decoded),
        "decoded_pixels": inspector.pixels,
        "splits": len(inspector.splits),
    }
    report = {
        "rule_version": "m3-detection-1",
        "validation_status": "failed" if inspector.issue_counts["error"] else "passed",
        "semantic_status": "needs_review",
        "release_eligible": False,
        "issues": inspector.issues,
        "issue_count": sum(inspector.issue_counts.values()),
        "error_count": inspector.issue_counts["error"],
        "warning_count": inspector.issue_counts["warning"],
        "issues_truncated": issues_truncated,
        "duplicate_candidates": candidates,
        "candidates_truncated": candidates_truncated,
        "counts": counts,
        "runtime_sha256": request["runtime_sha256"],
        "scope": "检查保留原标签、类别及split；未修框、重编号、改变方向、训练或发布。",
        "negative_policy": (
            "COCO无annotations及YOLO空txt为明确负样本；"
            "YOLO缺txt为negative_unconfirmed，按KEI更严格的证据策略阻断质量。"
        ),
    }
    dataset = {
        "schema_version": "m3-detection-dataset-1",
        "processor": "detection-package@1",
        "runtime_sha256": request["runtime_sha256"],
        "source": {"sha256": digest(content), "bytes": len(content)},
        "format": options["format"],
        "package_inventory": inventory,
        "raw_sources": inspector.raw_sources,
        "splits": inspector.splits,
    }
    save(folder, OUTPUTS[0], dataset)
    save(
        folder, OUTPUTS[1], report, MAX_EXPANDED - (folder / OUTPUTS[0]).stat().st_size
    )
    if sum((folder / name).stat().st_size for name in OUTPUTS) > MAX_EXPANDED:
        fail("annotation_limit_exceeded", "标注派生产物合计超过64MiB。")
    return {
        "quality_report": report,
        "resources": {
            **counts,
            "zip_entries": len(inventory),
            "expanded_bytes": expanded,
        },
    }


def main():
    folder = local_path(sys.argv[1])
    if not is_storage_path(folder):
        fail("annotation_invalid", "工作目录必须在E盘约定目录内。")
    try:
        result = convert(folder)
        save(folder, "result.json", result)
        return 0
    except ConversionFailure as exc:
        error = {"code": exc.code, "detail": exc.detail}
    except MemoryError:
        error = {
            "code": "annotation_limit_exceeded",
            "detail": "标注解析超过内存预算。",
        }
    except Exception:
        import traceback

        traceback.print_exc()
        error = {
            "code": "annotation_worker_failed",
            "detail": "标注解析失败，输入与历史已保留。",
        }
    for name in OUTPUTS:
        (folder / name).unlink(missing_ok=True)
    save(folder, "result.json", {"error": error})
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
