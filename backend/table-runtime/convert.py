"""独立、离线的 XLSX 证据提取；父进程负责时限、内存及产物登记。"""

from __future__ import annotations

import hashlib
import io
import json
import math
import posixpath
import re
import socket
import sys
import warnings
import zipfile
from collections import defaultdict
from datetime import date, datetime, time, timedelta
from importlib.metadata import PackageNotFoundError, version
from pathlib import Path
from xml.etree.ElementTree import ParseError, tostring

PACKAGES = {"openpyxl": "3.1.5", "defusedxml": "0.7.1", "et-xmlfile": "2.0.0"}
NS = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
REL_NS = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}"
MAX_INPUT = 10 * 1024**2
MAX_MEMBER = 32 * 1024**2
MAX_EXPANDED = 64 * 1024**2
MAX_XML_NODES = 1_000_000
ADDRESS = re.compile(r"([A-Z]{1,3})([1-9][0-9]{0,6})\Z")
LABEL = re.compile(
    r"^\s*(单位|Unit|期间|Period)\s*(?:[：:]\s*(.*))?\s*$", re.IGNORECASE
)


class ConversionFailure(Exception):
    def __init__(self, code, detail):
        self.code, self.detail = code, detail


def fail(code, detail):
    raise ConversionFailure(code, detail)


def save(folder, name, value):
    with (folder / name).open("w", encoding="utf-8", newline="\n") as stream:
        json.dump(
            value, stream, ensure_ascii=False, separators=(",", ":"), allow_nan=False
        )
        stream.write("\n")


def no_network(*args, **kwargs):
    raise OSError("XLSX 解析不允许网络访问。")


def local_path(value):
    if not isinstance(value, str):
        fail("table_invalid", "XLSX 输入路径无效。")
    path = Path(value)
    if not path.is_absolute() or value.startswith(("\\\\", "//")):
        fail("table_invalid", "XLSX 仅接受绝对本地文件路径。")
    return path


def validate_runtime(request):
    try:
        manifest_path = local_path(request["runtime_manifest"])
        manifest_bytes = manifest_path.read_bytes()
        manifest = json.loads(manifest_bytes)
        installed = {name: version(name) for name in PACKAGES}
    except (OSError, ValueError, KeyError, PackageNotFoundError) as exc:
        raise ConversionFailure(
            "processor_unavailable", "固定 XLSX 环境缺失或清单无法读取。"
        ) from exc
    if hashlib.sha256(manifest_bytes).hexdigest() != request["runtime_sha256"]:
        fail("processor_unavailable", "固定 XLSX 运行清单摘要不一致。")
    expected = {
        "schema_version": 1,
        "processor_version": "3.1.5",
        "runtime_lock_sha256": hashlib.sha256(
            Path(__file__).with_name("uv.lock").read_bytes()
        ).hexdigest(),
        "packages": PACKAGES,
    }
    if manifest != expected:
        fail("processor_unavailable", "XLSX 运行清单与固定依赖不一致。")
    for name, expected_version in PACKAGES.items():
        if installed[name] != expected_version:
            fail("processor_unavailable", "XLSX 实际依赖版本不匹配。")


def options_from(request):
    options = request.get("config")
    if not isinstance(options, dict) or options.keys() - {
        "max_sheets",
        "max_cells",
        "timeout_seconds",
        "sheet_context",
    }:
        fail("table_invalid", "XLSX 配置含未知字段或类型无效。")
    result = dict(options)
    for name, default, maximum in (
        ("max_sheets", 50, 50),
        ("max_cells", 100_000, 100_000),
        ("timeout_seconds", 60, 120),
    ):
        value = result.setdefault(name, default)
        if type(value) is not int or not 1 <= value <= maximum:
            fail("table_invalid", "XLSX 配置超出允许范围。")
    contexts = result.setdefault("sheet_context", {})
    if not isinstance(contexts, dict) or len(contexts) > 50:
        fail("table_context_invalid", "工作表上下文必须按表名声明且不超过 50 项。")
    for sheet, context in contexts.items():
        if (
            not isinstance(sheet, str)
            or not isinstance(context, dict)
            or context.keys() - {"unit", "period"}
        ):
            fail("table_context_invalid", "单位/期间声明无效或含未知字段。")
        context = {key: value for key, value in context.items() if value is not None}
        for key, value in context.items():
            if (
                not isinstance(value, str)
                or not value.strip()
                or len(value) > (100 if key == "unit" else 200)
            ):
                fail("table_context_invalid", "单位/期间声明无效或超长。")
        contexts[sheet] = context
    return result


def coordinate(address):
    match = ADDRESS.fullmatch(address or "")
    if not match:
        fail("table_invalid", "工作表单元格地址无效。")
    column = 0
    for character in match[1]:
        column = column * 26 + ord(character) - ord("A") + 1
    row = int(match[2])
    if column > 16_384 or row > 1_048_576:
        fail("table_invalid", "单元格地址超出 XLSX 范围。")
    return row, column


def range_bounds(reference):
    parts = reference.split(":")
    if len(parts) not in (1, 2):
        fail("table_invalid", "工作表范围无效。")
    row1, column1 = coordinate(parts[0])
    row2, column2 = coordinate(parts[-1])
    if row2 < row1 or column2 < column1:
        fail("table_invalid", "工作表范围顺序无效。")
    return row1, column1, row2, column2


def safe_member_name(name):
    plain = name.removesuffix("/")
    if (
        not plain
        or "\\" in name
        or ":" in name
        or "\x00" in name
        or name.startswith("/")
        or any(part in ("", ".", "..") for part in plain.split("/"))
    ):
        fail("table_invalid", "XLSX 包内路径无效。")


def read_package(source):
    from defusedxml.common import DefusedXmlException
    from defusedxml.ElementTree import iterparse

    inventory, roots = [], {}
    expanded, nodes = 0, 0
    try:
        with zipfile.ZipFile(source) as archive:
            members = archive.infolist()
            if len(members) > 1000:
                fail("table_limit_exceeded", "XLSX ZIP 项数超过预算。")
            seen = set()
            for member in members:
                safe_member_name(member.filename)
                canonical = member.filename.casefold()
                if canonical in seen:
                    fail("table_invalid", "XLSX 包含重复 ZIP 成员。")
                seen.add(canonical)
                if member.flag_bits & 1:
                    fail("table_invalid", "不支持加密 XLSX 成员。")
                if member.file_size > MAX_MEMBER:
                    fail("table_limit_exceeded", "XLSX 单个展开成员超过预算。")
                expanded += member.file_size
                if expanded > MAX_EXPANDED:
                    fail("table_limit_exceeded", "XLSX 展开总大小超过预算。")
                lower = member.filename.lower()
                if (
                    "vbaproject" in lower
                    or "/activex/" in lower
                    or "/macrosheets/" in lower
                    or "/dialogsheets/" in lower
                ):
                    fail("table_unsupported", "不支持含宏或 ActiveX 的工作簿。")
                with archive.open(member) as stream:
                    content = stream.read(MAX_MEMBER + 1)
                if len(content) != member.file_size or len(content) > MAX_MEMBER:
                    fail("table_limit_exceeded", "XLSX 成员实际展开大小无效。")
                inventory.append(
                    {
                        "path": member.filename,
                        "bytes": len(content),
                        "compressed_bytes": member.compress_size,
                        "sha256": hashlib.sha256(content).hexdigest(),
                    }
                )
                if lower.endswith((".xml", ".rels", ".vml", ".svg")):
                    parser = iterparse(
                        io.BytesIO(content),
                        events=("start", "end"),
                        forbid_dtd=True,
                        forbid_entities=True,
                        forbid_external=True,
                    )
                    for event, _ in parser:
                        if event == "start":
                            nodes += 1
                            if nodes > MAX_XML_NODES:
                                fail(
                                    "table_limit_exceeded",
                                    "XLSX XML 节点总量超过预算。",
                                )
                    roots[member.filename] = parser.root
    except (
        zipfile.BadZipFile,
        RuntimeError,
        OSError,
        ParseError,
        DefusedXmlException,
    ) as exc:
        raise ConversionFailure(
            "table_invalid", "XLSX ZIP/XML 损坏、加密或包含禁止的实体。"
        ) from exc
    return inventory, roots, expanded, nodes


def package_target(part, target):
    if not target or "\\" in target or ":" in target or "\x00" in target:
        fail("table_invalid", "XLSX 内部关系目标无效。")
    resolved = posixpath.normpath(
        target.lstrip("/")
        if target.startswith("/")
        else posixpath.join(posixpath.dirname(part), target)
    )
    safe_member_name(resolved)
    return resolved


def issue(code, detail, **location):
    return {"code": code, "status": "needs_review", "detail": detail, **location}


def workbook_parts(roots, options):
    types = roots.get("[Content_Types].xml")
    workbook = roots.get("xl/workbook.xml")
    relationships = roots.get("xl/_rels/workbook.xml.rels")
    if types is None or workbook is None or relationships is None:
        fail("table_unsupported", "输入不是受支持的 XLSX 工作簿。")
    workbook_type = None
    for entry in types:
        content_type = entry.get("ContentType", "")
        if "macroenabled" in content_type.lower() or "activex" in content_type.lower():
            fail("table_unsupported", "不支持含宏或 ActiveX 的工作簿。")
        if entry.get("PartName") == "/xl/workbook.xml":
            workbook_type = content_type
    if workbook_type != (
        "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"
    ):
        fail("table_unsupported", "输入不是标准 XLSX 工作簿。")
    rels = {}
    for relationship in relationships:
        identifier = relationship.get("Id")
        if not identifier or identifier in rels:
            fail("table_invalid", "工作簿关系标识缺失或重复。")
        rels[identifier] = relationship
    sheets = []
    seen_names, seen_parts = set(), set()
    for sheet in workbook.findall(f"{NS}sheets/{NS}sheet"):
        name = sheet.get("name")
        relation = rels.get(sheet.get(f"{REL_NS}id"))
        if not name or name in seen_names or relation is None:
            fail("table_invalid", "工作表名称或内部关系无效。")
        if relation.get("TargetMode") == "External":
            fail("table_invalid", "工作表不能是外部关系。")
        if not relation.get("Type", "").endswith("/worksheet"):
            fail("table_unsupported", "本阶段仅支持单元格工作表。")
        path = package_target("xl/workbook.xml", relation.get("Target"))
        if (
            path not in roots
            or roots[path].tag != f"{NS}worksheet"
            or path in seen_parts
        ):
            fail("table_invalid", "工作表包内容缺失或重复引用。")
        seen_names.add(name)
        seen_parts.add(path)
        sheets.append(
            {"name": name, "state": sheet.get("state", "visible"), "path": path}
        )
    if not sheets or len(sheets) > options["max_sheets"]:
        fail("table_limit_exceeded", "XLSX 工作表数量超出预算。")
    if options["sheet_context"].keys() - seen_names:
        fail("table_context_invalid", "上下文声明包含不存在的工作表。")
    return sheets


def preflight_sheets(sheets, roots, options):
    count, merge_area, hyperlink_area = 0, 0, 0
    for sheet in sheets:
        root = roots[sheet["path"]]
        cells, seen = [], set()
        for cell in root.findall(f"{NS}sheetData/{NS}row/{NS}c"):
            address = cell.get("r")
            coordinate(address)
            if address in seen:
                fail("table_invalid", "工作表包含重复单元格地址。")
            seen.add(address)
            cells.append(cell)
            count += 1
            if count > options["max_cells"]:
                fail("table_limit_exceeded", "XLSX 显式单元格数量超出预算。")
        merged, merge_index = [], {}
        for merge in root.findall(f"{NS}mergeCells/{NS}mergeCell"):
            reference = merge.get("ref", "")
            row1, col1, row2, col2 = range_bounds(reference)
            merge_area += (row2 - row1 + 1) * (col2 - col1 + 1)
            if merge_area > options["max_cells"]:
                fail("table_limit_exceeded", "XLSX 合并范围展开面积超出预算。")
            anchor = reference.split(":")[0]
            for row in range(row1, row2 + 1):
                for column in range(col1, col2 + 1):
                    if (row, column) in merge_index:
                        fail("table_invalid", "XLSX 合并范围相互重叠。")
                    merge_index[row, column] = anchor
            merged.append({"range": reference, "anchor": anchor})
        for hyperlink in root.findall(f"{NS}hyperlinks/{NS}hyperlink"):
            row1, col1, row2, col2 = range_bounds(hyperlink.get("ref", ""))
            hyperlink_area += (row2 - row1 + 1) * (col2 - col1 + 1)
            if hyperlink_area > options["max_cells"]:
                fail("table_limit_exceeded", "XLSX 超链接范围展开面积超出预算。")
        sheet["raw_cells"] = cells
        sheet["merged_ranges"] = merged
        sheet["merge_index"] = merge_index
    if count == 0:
        fail("table_empty", "XLSX 没有显式存储单元格。")
    return count, merge_area


def decoded(cell):
    from openpyxl.worksheet.formula import ArrayFormula, DataTableFormula

    value = cell.value
    if isinstance(value, (ArrayFormula, DataTableFormula)):
        details = {"type": value.t, "attributes": dict(value)}
        if isinstance(value, ArrayFormula):
            details["text"] = value.text
        return {"kind": "formula", "value": details}
    if cell.data_type == "f":
        return {"kind": "formula", "value": value}
    if cell.data_type == "e":
        return {"kind": "error", "value": value}
    if value is None:
        return {"kind": "null", "value": None}
    if isinstance(value, bool):
        return {"kind": "boolean", "value": value}
    if isinstance(value, int):
        return {"kind": "integer", "value": str(value)}
    if isinstance(value, float):
        return {"kind": "number", "value": repr(value)}
    if isinstance(value, datetime):
        return {"kind": "datetime", "value": value.isoformat()}
    if isinstance(value, date):
        return {"kind": "date", "value": value.isoformat()}
    if isinstance(value, time):
        return {"kind": "time", "value": value.isoformat()}
    if isinstance(value, timedelta):
        return {"kind": "duration", "value": str(value)}
    if isinstance(value, str):
        return {"kind": "string", "value": value}
    fail("table_invalid", "XLSX 出现无法保全的解码值类型。")


def shared_strings(roots):
    result = []
    root = roots.get("xl/sharedStrings.xml")
    if root is not None:
        for element in root.findall(f"{NS}si"):
            result.append(
                {
                    "text": "".join(node.text or "" for node in element.iter(f"{NS}t")),
                    "xml": tostring(element, encoding="unicode"),
                }
            )
    return result


def raw_cell(element, shared):
    value = element.find(f"{NS}v")
    formula = element.find(f"{NS}f")
    inline = element.find(f"{NS}is")
    string = None
    if element.get("t") == "s":
        try:
            index = int(value.text)
            if index < 0:
                raise ValueError
            string = {"index": index, **shared[index]}
        except (AttributeError, TypeError, ValueError, IndexError) as exc:
            raise ConversionFailure("table_invalid", "共享字符串索引无效。") from exc
    return {
        "type": element.get("t"),
        "style": element.get("s"),
        "value_present": value is not None,
        "value": value.text if value is not None else None,
        "formula_present": formula is not None,
        "formula": formula.text if formula is not None else None,
        "formula_attributes": dict(formula.attrib) if formula is not None else {},
        "inline_xml": tostring(inline, encoding="unicode")
        if inline is not None
        else None,
        "shared_string": string,
    }


def context_for(sheet, options, issues):
    declared = options["sheet_context"].get(sheet["name"], {})
    candidates = {"unit": [], "period": []}
    by_position = {coordinate(cell["address"]): cell for cell in sheet["cells"]}
    for cell in sheet["cells"]:
        value = cell["decoded"]["value"]
        if cell["decoded"]["kind"] != "string":
            continue
        match = LABEL.fullmatch(value)
        if match is None:
            continue
        field = "unit" if match[1].lower() in ("单位", "unit") else "period"
        candidate = match[2].strip() if match[2] else None
        value_cell = cell["address"]
        if not candidate:
            row, column = coordinate(cell["address"])
            neighbor = by_position.get((row, column + 1))
            if neighbor is not None and neighbor["decoded"]["kind"] in (
                "string",
                "integer",
                "number",
            ):
                candidate = str(neighbor["decoded"]["value"]).strip() or None
                value_cell = neighbor["address"]
        candidates[field].append(
            {
                "cell": cell["address"],
                "value_cell": value_cell,
                "label": match[1],
                "value": candidate,
            }
        )
    for field in ("unit", "period"):
        refs = [item["cell"] for item in candidates[field]]
        values = {
            item["value"] for item in candidates[field] if item["value"] is not None
        }
        if field not in declared:
            issues.append(
                issue(
                    f"{field}_missing",
                    "缺少请求声明，标签候选仍须核对。",
                    sheet=sheet["name"],
                    cells=refs,
                )
            )
        if len(candidates[field]) > 1 or (
            field in declared and values and values != {declared[field]}
        ):
            issues.append(
                issue(
                    f"{field}_conflict",
                    "存在多个标签线索或声明与线索不同，未自动确定口径。",
                    sheet=sheet["name"],
                    cells=refs,
                )
            )
        if candidates[field] and any(
            item["value"] is None for item in candidates[field]
        ):
            issues.append(
                issue(
                    f"{field}_label_empty",
                    "存在没有可读值的明确标签。",
                    sheet=sheet["name"],
                    cells=refs,
                )
            )
    return {"declared": declared, "candidates": candidates, "status": "needs_review"}


def extract_sheets(sheets, roots, source, options, issues):
    import openpyxl

    shared = shared_strings(roots)
    # Pass a file object: immutable CAS originals deliberately have no .xlsx suffix.
    with source.open("rb") as formula_stream, source.open("rb") as cache_stream:
        try:
            with warnings.catch_warnings(record=True) as observed:
                warnings.simplefilter("always")
                formulas = openpyxl.load_workbook(
                    formula_stream, data_only=False, keep_links=True
                )
                try:
                    cached = openpyxl.load_workbook(
                        cache_stream, data_only=True, keep_links=True
                    )
                except Exception:
                    formulas.close()
                    raise
        except (
            zipfile.BadZipFile,
            ParseError,
            KeyError,
            IndexError,
            TypeError,
            ValueError,
        ) as exc:
            raise ConversionFailure(
                "table_invalid", "固定解析库无法读取 XLSX 包结构或单元格内容。"
            ) from exc
        try:
            epoch = "1904" if formulas.epoch.year == 1904 else "1900"
            for sheet in sheets:
                name = sheet["name"]
                formula_sheet, cached_sheet = formulas[name], cached[name]
                sheet["cells"] = []
                duplicate_text = defaultdict(list)
                merge_index = sheet.pop("merge_index")
                for element in sheet.pop("raw_cells"):
                    address = element.get("r")
                    row, column = coordinate(address)
                    formula_cell, cached_cell = (
                        formula_sheet.cell(row, column),
                        cached_sheet.cell(row, column),
                    )
                    raw = raw_cell(element, shared)
                    interpreted = decoded(formula_cell)
                    merge_anchor = merge_index.get((row, column))
                    cache_status = "not_formula"
                    if raw["formula_present"]:
                        cache_status = (
                            "present"
                            if raw["value_present"] and raw["value"] is not None
                            else "missing"
                        )
                        if not raw["value_present"] or raw["value"] is None:
                            code = (
                                "empty_formula_cache"
                                if raw["value_present"]
                                else "missing_formula_cache"
                            )
                            issues.append(
                                issue(
                                    code,
                                    "公式没有可用的已有缓存，未执行或重算。",
                                    sheet=name,
                                    cells=[address],
                                )
                            )
                        if raw["formula_attributes"].get("t", "normal") != "normal":
                            issues.append(
                                issue(
                                    "special_formula",
                                    "特殊公式保留原节点与库解释，仍须核对范围和缓存。",
                                    sheet=name,
                                    cells=[address],
                                )
                            )
                    cell = {
                        "address": address,
                        "raw": raw,
                        "decoded": interpreted,
                        "cached": {
                            "status": cache_status,
                            "decoded": decoded(cached_cell)
                            if cache_status == "present"
                            else None,
                        },
                        "number_format": formula_cell.number_format,
                        "is_date": bool(getattr(formula_cell, "is_date", False)),
                        "style_id": formula_cell.style_id,
                        "merge_anchor": merge_anchor,
                    }
                    sheet["cells"].append(cell)
                    if (
                        interpreted["kind"] == "string"
                        and 1 < len(interpreted["value"].strip()) <= 200
                    ):
                        duplicate_text[(row, interpreted["value"].strip())].append(
                            address
                        )
                    if (
                        getattr(formula_cell, "is_date", False)
                        and epoch == "1900"
                        and raw["type"] in (None, "n")
                        and raw["value"] is not None
                    ):
                        try:
                            serial = float(raw["value"])
                        except ValueError:
                            serial = math.nan
                        if 60 <= serial < 61:
                            issues.append(
                                issue(
                                    "excel_1900_leap_day",
                                    "原序列值涉及 Excel 1900 闰日兼容规则，"
                                    "库日期解释不能代替原值。",
                                    sheet=name,
                                    cells=[address],
                                )
                            )
                    if interpreted["kind"] == "number" and not math.isfinite(
                        float(interpreted["value"])
                    ):
                        issues.append(
                            issue(
                                "nonfinite_number",
                                "非有限数值已按类型字符串保留。",
                                sheet=name,
                                cells=[address],
                            )
                        )
                for addresses in duplicate_text.values():
                    if len(addresses) > 1:
                        issues.append(
                            issue(
                                "duplicate_field",
                                "同一存储行存在重复短文本，仅作字段核对线索。",
                                sheet=name,
                                cells=addresses,
                            )
                        )
                sheet["context"] = context_for(sheet, options, issues)
            if observed:
                issues.append(
                    issue(
                        "parser_warning",
                        "固定解析库报告兼容性提示，须结合原件核对未解析内容。",
                        parts=sorted({sheet["path"] for sheet in sheets}),
                    )
                )
            return epoch
        finally:
            formulas.close()
            cached.close()


def convert(folder):
    request = json.loads((folder / "request.json").read_text(encoding="utf-8"))
    validate_runtime(request)
    options = options_from(request)
    source = local_path(request["input"])
    if not source.is_file() or not 0 < source.stat().st_size <= MAX_INPUT:
        fail("table_limit_exceeded", "XLSX 输入为空、缺失或超过 10 MiB 预算。")
    socket.socket.connect = no_network
    socket.socket.connect_ex = no_network
    socket.socket.sendto = no_network
    socket.create_connection = no_network
    socket.getaddrinfo = no_network
    socket.gethostbyname = no_network
    socket.gethostbyname_ex = no_network
    inventory, roots, expanded, nodes = read_package(source)
    sheets = workbook_parts(roots, options)
    cell_count, merge_area = preflight_sheets(sheets, roots, options)
    issues, external = [], []
    for part, root in roots.items():
        if not part.lower().endswith(".rels"):
            continue
        for relationship in root:
            if relationship.get("TargetMode") == "External":
                external.append(
                    {
                        "part": part,
                        "id": relationship.get("Id"),
                        "type": relationship.get("Type"),
                        "target": relationship.get("Target"),
                        "target_mode": "External",
                    }
                )
                issues.append(
                    issue(
                        "external_relationship",
                        "存在外部关系，未访问或刷新目标。",
                        parts=[part],
                        relationship_id=relationship.get("Id"),
                    )
                )
    unparsed = [
        item["path"]
        for item in inventory
        if any(
            marker in item["path"].lower()
            for marker in (
                "/charts/",
                "/pivottables/",
                "/pivotcache/",
                "/drawings/",
                "/embeddings/",
                "/tables/",
                "/externallinks/",
            )
        )
    ]
    if unparsed:
        issues.append(
            issue(
                "unparsed_parts",
                "图表、透视、对象或关系缓存等部件未解释其业务语义；已保留原件和包内清单。",
                parts=unparsed,
            )
        )
    epoch = extract_sheets(sheets, roots, source, options, issues)
    report = {
        "rule_version": "m3-xlsx-1",
        "integrity_status": "passed",
        "semantic_status": "needs_review",
        "scope": (
            "原始存储与库解释已分开保留；公式缓存仅为已有缓存，"
            "单位/期间、事实及表格口径仍须人工核对。"
        ),
        "checks": [
            {"code": name, "passed": True}
            for name in (
                "package_integrity",
                "xml_safety",
                "storage_locations",
                "formula_cache_preserved",
                "bounded_parse",
            )
        ],
        "sheet_count": len(sheets),
        "cell_count": cell_count,
        "issues": issues,
        "manual_checks": [
            "公式及已有缓存的新鲜性",
            "单位和期间声明",
            "重复字段和合并范围",
            "外部关系与未解析对象",
            "原始数字、日期与库解释",
        ],
        "runtime_sha256": request["runtime_sha256"],
    }
    workbook = {
        "schema_version": "m3-xlsx-workbook-1",
        "processor": "xlsx-semantic@3.1.5",
        "runtime_sha256": request["runtime_sha256"],
        "source": {
            "sha256": hashlib.sha256(source.read_bytes()).hexdigest(),
            "bytes": source.stat().st_size,
        },
        "epoch": epoch,
        "package_inventory": inventory,
        "external_relationships": external,
        "sheets": sheets,
    }
    save(folder, "workbook.json", workbook)
    save(folder, "table-quality.json", report)
    if (
        sum(
            (folder / name).stat().st_size
            for name in ("workbook.json", "table-quality.json")
        )
        > MAX_EXPANDED
    ):
        fail("table_limit_exceeded", "XLSX 产物合计超过 64 MiB 预算。")
    return {
        "quality_report": report,
        "resources": {
            "sheet_count": len(sheets),
            "cell_count": cell_count,
            "zip_entries": len(inventory),
            "expanded_bytes": expanded,
            "xml_nodes": nodes,
            "merged_area": merge_area,
        },
    }


def main():
    folder = Path(sys.argv[1])
    try:
        result = convert(folder)
        save(folder, "result.json", result)
        return 0
    except ConversionFailure as exc:
        error = {"code": exc.code, "detail": exc.detail}
    except MemoryError:
        error = {"code": "table_memory_limit", "detail": "XLSX 解析超过内存预算。"}
    except Exception:
        import traceback

        traceback.print_exc()
        error = {
            "code": "table_worker_failed",
            "detail": "XLSX 解析失败，输入与历史已保留。",
        }
    # Failed attempts never leave files eligible for successful artifact registration.
    for name in ("workbook.json", "table-quality.json"):
        (folder / name).unlink(missing_ok=True)
    save(folder, "result.json", {"error": error})
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
