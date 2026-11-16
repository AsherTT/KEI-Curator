"""生成原创固定真值 XLSX；真值为人工给定常量，不从解析器输出反推。"""

import hashlib
import io
import json
import shutil
import struct
import warnings
import zipfile
from datetime import datetime
from pathlib import Path
from xml.etree import ElementTree as ET

from openpyxl import Workbook
from openpyxl.utils.datetime import CALENDAR_MAC_1904

ROOT = Path("E:/Codex存储/KEICurator-data/samples/m3-3")
PROJECT = Path(__file__).resolve().parents[2]
MAIN = "http://schemas.openxmlformats.org/spreadsheetml/2006/main"
REL = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
PACKAGE_REL = "http://schemas.openxmlformats.org/package/2006/relationships"
EXTERNAL_HASH = "223790dfd61d41d5866b747f2ea24535cef0db754ee261ae9a2d88bba9f478d7"


def digest(content):
    return hashlib.sha256(content).hexdigest()


def base(epoch1904=False, sheets=2):
    book = Workbook()
    book.active.title = "Semantics"
    book.properties.created = book.properties.modified = datetime(2026, 11, 13)
    if epoch1904:
        book.epoch = CALENDAR_MAC_1904
    book.active["A3"].number_format = "00000"
    book.active["A4"].number_format = "yyyy-mm-dd"
    for index in range(1, sheets):
        book.create_sheet("Hidden" if index == 1 else f"Sheet{index + 1}")
    if sheets > 1:
        book["Hidden"].sheet_state = "hidden"
        book["Hidden"]["A1"] = "original hidden evidence"
    output = io.BytesIO()
    book.save(output)
    with zipfile.ZipFile(output) as archive:
        parts = {name: archive.read(name) for name in archive.namelist()}
    core = ET.fromstring(parts["docProps/core.xml"])
    core.find("{http://purl.org/dc/terms/}modified").text = "2026-11-13T00:00:00Z"
    parts["docProps/core.xml"] = ET.tostring(core)
    return parts


def pack(path, parts, duplicate=False):
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
        for name, content in sorted(parts.items()):
            info = zipfile.ZipInfo(name, date_time=(2026, 11, 13, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            archive.writestr(info, content)
        if duplicate:
            with warnings.catch_warnings():
                warnings.simplefilter("ignore", UserWarning)
                info = zipfile.ZipInfo("xl/workbook.xml", (2026, 11, 13, 0, 0, 0))
                info.compress_type = zipfile.ZIP_DEFLATED
                archive.writestr(info, parts["xl/workbook.xml"])


def worksheet(rows, merge="", dimension="A1:F22", extra=""):
    return (
        f'<worksheet xmlns="{MAIN}" xmlns:r="{REL}">'
        f'<dimension ref="{dimension}"/><sheetData>{rows}</sheetData>'
        f"{merge}{extra}</worksheet>"
    ).encode()


def cell(address, body="", kind=None, style=None):
    attrs = f'r="{address}"'
    if kind is not None:
        attrs += f' t="{kind}"'
    if style is not None:
        attrs += f' s="{style}"'
    return f"<c {attrs}>{body}</c>"


def text(address, value):
    return cell(address, f"<is><t>{value}</t></is>", kind="inlineStr")


def semantic_parts():
    parts = base()
    # Styles are authored above; these IDs are read only to reuse their storage index.
    generated = ET.fromstring(parts["xl/worksheets/sheet1.xml"])
    styles = {item.get("r"): item.get("s") for item in generated.iter(f"{{{MAIN}}}c")}
    cells = {
        1: cell("A1", "<v>123</v>")
        + text("B1", "单位：万元")
        + text("C1", "金额")
        + text("D1", "金额")
        + text("E1", "合并标题"),
        2: text("A2", "00123") + text("B2", "期间：2026Q3") + text("F2", ""),
        3: cell("A3", "<v>123</v>", style=styles["A3"]) + text("B3", "Unit: USD"),
        4: cell("A4", "<v>45292</v>", style=styles["A4"]),
        5: cell("A5", "<v>123456789012345678901234567890</v>"),
        6: cell("A6", "<v>1</v>", kind="b"),
        7: cell("A7", "<v>#DIV/0!</v>", kind="e"),
        8: cell("A8", kind="n"),
        9: text("A9", ""),
        10: cell("A10", "<v>0</v>", kind="s"),
        11: cell("A11", "<f>SUM(1,2)</f><v>3</v>"),
        12: cell("A12", '<f>CONCAT("a","b")</f><v>ab</v>', kind="str"),
        13: cell("A13", "<f>1+1</f><v/>"),
        14: cell("A14", "<f>2+2</f>"),
        15: cell("A15", '<f t="shared" ref="A15:A16" si="0">B15+1</f><v>5</v>'),
        16: cell("A16", '<f t="shared" si="0"/><v>6</v>'),
        17: cell("A17", '<f t="array" ref="A17:A18">ROW(A17:A18)</f><v>17</v>'),
        18: cell("A18", "<v>18</v>"),
        19: cell("A19", "<v>1.2300E+03</v>"),
        20: cell("A20", "<v>60</v>", style=styles["A4"]),
        22: cell("A22", "<v>0</v>", kind="b"),
    }
    rows = "".join(f'<row r="{number}">{body}</row>' for number, body in cells.items())
    parts["xl/worksheets/sheet1.xml"] = worksheet(
        rows, '<mergeCells count="1"><mergeCell ref="E1:F2"/></mergeCells>'
    )
    parts["xl/sharedStrings.xml"] = (
        f'<sst xmlns="{MAIN}" count="1" uniqueCount="1">'
        "<si><t>shared 00123</t></si></sst>"
    ).encode()
    parts["[Content_Types].xml"] = parts["[Content_Types].xml"].replace(
        b"</Types>",
        b'<Override PartName="/xl/sharedStrings.xml" '
        b'ContentType="application/vnd.openxmlformats-officedocument.'
        b'spreadsheetml.sharedStrings+xml"/></Types>',
    )
    parts["xl/_rels/workbook.xml.rels"] = parts["xl/_rels/workbook.xml.rels"].replace(
        b"</Relationships>",
        f'<Relationship Type="{REL}/sharedStrings" Target="sharedStrings.xml" '
        'Id="rIdStrings"/></Relationships>'.encode(),
    )
    return parts


def add_external(parts):
    parts = dict(parts)
    parts["xl/workbook.xml"] = parts["xl/workbook.xml"].replace(
        b"</workbook>",
        f'<externalReferences xmlns:r="{REL}"><externalReference '
        'r:id="rIdExternal"/></externalReferences></workbook>'.encode(),
    )
    parts["xl/_rels/workbook.xml.rels"] = parts["xl/_rels/workbook.xml.rels"].replace(
        b"</Relationships>",
        f'<Relationship Type="{REL}/externalLink" '
        'Target="externalLinks/externalLink1.xml" '
        'Id="rIdExternal"/></Relationships>'.encode(),
    )
    parts["xl/externalLinks/externalLink1.xml"] = (
        f'<externalLink xmlns="{MAIN}" xmlns:r="{REL}"><externalBook r:id="rId1">'
        '<sheetNames><sheetName val="ExternalSheet"/></sheetNames>'
        "</externalBook></externalLink>"
    ).encode()
    parts["xl/externalLinks/_rels/externalLink1.xml.rels"] = (
        f'<Relationships xmlns="{PACKAGE_REL}"><Relationship Id="rId1" '
        f'Type="{REL}/externalLinkPath" Target="file:///E:/never-read-this.xlsx" '
        'TargetMode="External"/></Relationships>'
    ).encode()
    parts["[Content_Types].xml"] = parts["[Content_Types].xml"].replace(
        b"</Types>",
        b'<Override PartName="/xl/externalLinks/externalLink1.xml" '
        b'ContentType="application/vnd.openxmlformats-officedocument.'
        b'spreadsheetml.externalLink+xml"/></Types>',
    )
    parts["xl/worksheets/sheet1.xml"] = parts["xl/worksheets/sheet1.xml"].replace(
        b"</worksheet>",
        b'<hyperlinks><hyperlink ref="B1" r:id="rIdWeb"/></hyperlinks></worksheet>',
    )
    parts["xl/worksheets/_rels/sheet1.xml.rels"] = (
        f'<Relationships xmlns="{PACKAGE_REL}"><Relationship Id="rIdWeb" '
        f'Type="{REL}/hyperlink" Target="https://example.invalid/never-request" '
        'TargetMode="External"/></Relationships>'
    ).encode()
    return parts


def raw(kind=None, value=None, present=True, formula=None, **extra):
    return {
        "type": kind,
        "value_present": present,
        "value": value,
        "formula_present": formula is not None,
        "formula": formula,
        **extra,
    }


def main():
    ROOT.mkdir(parents=True, exist_ok=True)
    original = semantic_parts()
    pack(ROOT / "semantic-1900.xlsx", original)
    mac = base(epoch1904=True, sheets=1)
    mac["xl/worksheets/sheet1.xml"] = worksheet(
        '<row r="1"><c r="A1" s="2"><v>1</v></c></row>', dimension="A1"
    )
    pack(ROOT / "date-1904.xlsx", mac)
    pack(ROOT / "external.xlsx", add_external(original))
    pack(
        ROOT / "unparsed-chart.xlsx",
        {**original, "xl/charts/chart1.xml": b'<chartSpace xmlns="urn:synthetic"/>'},
    )
    sparse = base(sheets=1)
    sparse["xl/worksheets/sheet1.xml"] = worksheet(
        '<row r="1"><c r="A1"><v>7</v></c></row>', dimension="A1:XFD1048576"
    )
    pack(ROOT / "sparse-dimension.xlsx", sparse)
    blank = base(sheets=1)
    blank["xl/worksheets/sheet1.xml"] = worksheet("", dimension="A1")
    pack(ROOT / "blank.xlsx", blank)
    (ROOT / "damaged.xlsx").write_bytes(b"PK\x03\x04intentionally damaged")
    pack(ROOT / "duplicate-member.xlsx", original, duplicate=True)
    pack(ROOT / "parent-path.xlsx", {**original, "../escape.xml": b"<x/>"})
    pack(
        ROOT / "macro.xlsx",
        {**original, "xl/vbaProject.bin": b"synthetic macro marker"},
    )
    dtd = dict(original)
    dtd["xl/worksheets/sheet1.xml"] = (
        b'<!DOCTYPE worksheet [<!ENTITY kei "forbidden">]>'
        + dtd["xl/worksheets/sheet1.xml"].replace(b"123</v>", b"&kei;</v>", 1)
    )
    pack(ROOT / "dtd.xlsx", dtd)
    pack(ROOT / "sheet-budget.xlsx", base(sheets=51))
    area = dict(sparse)
    area["xl/worksheets/sheet1.xml"] = worksheet(
        '<row r="1"><c r="A1"><v>1</v></c></row>',
        '<mergeCells><mergeCell ref="A1:XFD1048576"/></mergeCells>',
    )
    pack(ROOT / "merge-budget.xlsx", area)
    hyperlink = dict(sparse)
    hyperlink["xl/worksheets/sheet1.xml"] = worksheet(
        '<row r="1"><c r="A1"><v>1</v></c></row>',
        extra='<hyperlinks><hyperlink ref="A1:XFD1048576" '
        'location="Semantics!A1"/></hyperlinks>',
    )
    pack(ROOT / "hyperlink-budget.xlsx", hyperlink)
    nodes = dict(sparse)
    nodes["xl/worksheets/sheet1.xml"] = worksheet("<row/>" * 1000001)
    pack(ROOT / "xml-node-budget.xlsx", nodes)
    pack(
        ROOT / "zip-member-budget.xlsx",
        {**sparse, **{f"unused/{index}.txt": b"x" for index in range(1001)}},
    )
    pack(
        ROOT / "zip-item-size-budget.xlsx",
        {**sparse, "oversize.bin": b"0" * (32 * 1024**2 + 1)},
    )
    pack(
        ROOT / "zip-total-size-budget.xlsx",
        {
            **sparse,
            **{f"large{index}.bin": b"0" * (23 * 1024**2) for index in range(3)},
        },
    )
    many = dict(sparse)
    many["xl/worksheets/sheet1.xml"] = worksheet(
        "".join(
            f'<row r="{index}"><c r="A{index}"><v>{index}</v></c></row>'
            for index in range(1, 100002)
        ),
        dimension="A1:A100001",
    )
    pack(ROOT / "cell-budget.xlsx", many)
    output = dict(original)
    output["xl/sharedStrings.xml"] = (
        f'<sst xmlns="{MAIN}" count="20000" uniqueCount="1"><si><t>'
        + "X" * 4000
        + "</t></si></sst>"
    ).encode()
    output["xl/worksheets/sheet1.xml"] = worksheet(
        "".join(
            f'<row r="{index}"><c r="A{index}" t="s"><v>0</v></c></row>'
            for index in range(1, 20001)
        ),
        dimension="A1:A20000",
    )
    pack(ROOT / "output-budget.xlsx", output)
    # Mark local and central headers encrypted without implementing encryption.
    # Preflight must reject the flag before attempting to decode member bytes.
    encrypted = bytearray((ROOT / "sparse-dimension.xlsx").read_bytes())
    for signature, offset in ((b"PK\x03\x04", 6), (b"PK\x01\x02", 8)):
        start = 0
        while (start := encrypted.find(signature, start)) >= 0:
            flags = struct.unpack_from("<H", encrypted, start + offset)[0]
            struct.pack_into("<H", encrypted, start + offset, flags | 1)
            start += 4
    (ROOT / "encrypted-member.xlsx").write_bytes(encrypted)
    selected = {
        "A1": {"raw": raw(value="123"), "decoded": {"kind": "integer", "value": "123"}},
        "A2": {
            "raw": raw("inlineStr", present=False),
            "decoded": {"kind": "string", "value": "00123"},
        },
        "A3": {
            "raw": raw(value="123"),
            "decoded": {"kind": "integer", "value": "123"},
            "number_format": "00000",
        },
        "A4": {
            "raw": raw(value="45292"),
            "decoded": {"kind": "datetime", "value": "2024-01-01T00:00:00"},
            "number_format": "yyyy-mm-dd",
        },
        "A5": {
            "raw": raw(value="123456789012345678901234567890"),
            "decoded": {"kind": "integer", "value": "123456789012345678901234567890"},
        },
        "A6": {"raw": raw("b", "1"), "decoded": {"kind": "boolean", "value": True}},
        "A7": {
            "raw": raw("e", "#DIV/0!"),
            "decoded": {"kind": "error", "value": "#DIV/0!"},
        },
        "A8": {"raw": raw("n", present=False)},
        "A9": {"raw": raw("inlineStr", present=False)},
        "A10": {
            "raw": raw("s", "0"),
            "decoded": {"kind": "string", "value": "shared 00123"},
        },
        "A11": {
            "raw": raw(value="3", formula="SUM(1,2)"),
            "cached": {
                "status": "present",
                "decoded": {"kind": "integer", "value": "3"},
            },
        },
        "A12": {
            "raw": raw("str", "ab", formula='CONCAT("a","b")'),
            "cached": {
                "status": "present",
                "decoded": {"kind": "string", "value": "ab"},
            },
        },
        "A13": {
            "raw": raw(value=None, formula="1+1"),
            "cached": {"status": "missing", "decoded": None},
        },
        "A14": {
            "raw": raw(present=False, formula="2+2"),
            "cached": {"status": "missing", "decoded": None},
        },
        "A15": {
            "raw": raw(
                value="5",
                formula="B15+1",
                formula_attributes={"t": "shared", "ref": "A15:A16", "si": "0"},
            )
        },
        "A16": {
            "raw": {
                "formula_present": True,
                "formula": None,
                "formula_attributes": {"t": "shared", "si": "0"},
                "value": "6",
            }
        },
        "A17": {
            "raw": raw(
                value="17",
                formula="ROW(A17:A18)",
                formula_attributes={"t": "array", "ref": "A17:A18"},
            )
        },
        "A19": {
            "raw": raw(value="1.2300E+03"),
            "decoded": {"kind": "number", "value": "1230.0"},
        },
        "A20": {"raw": raw(value="60")},
        "A22": {"raw": raw("b", "0"), "decoded": {"kind": "boolean", "value": False}},
        "F2": {"raw": raw("inlineStr", present=False), "merge_anchor": "E1"},
    }
    failures = {
        "blank.xlsx": "table_empty",
        "damaged.xlsx": "table_invalid",
        "duplicate-member.xlsx": "table_invalid",
        "parent-path.xlsx": "table_invalid",
        "macro.xlsx": "table_unsupported",
        "dtd.xlsx": "table_invalid",
        "encrypted-member.xlsx": "table_invalid",
        "sheet-budget.xlsx": "table_limit_exceeded",
        "cell-budget.xlsx": "table_limit_exceeded",
        "merge-budget.xlsx": "table_limit_exceeded",
        "hyperlink-budget.xlsx": "table_limit_exceeded",
        "xml-node-budget.xlsx": "table_limit_exceeded",
        "zip-member-budget.xlsx": "table_limit_exceeded",
        "zip-item-size-budget.xlsx": "table_limit_exceeded",
        "zip-total-size-budget.xlsx": "table_limit_exceeded",
        "output-budget.xlsx": "table_limit_exceeded",
    }
    external_source = PROJECT / ".tmp/BPE_2025_detailed_tables.xlsx"
    external = None
    if external_source.exists():
        assert digest(external_source.read_bytes()) == EXTERNAL_HASH
        shutil.copyfile(external_source, ROOT / external_source.name)
        external = {
            "path": external_source.name,
            "sha256": EXTERNAL_HASH,
            "provider": "UK Department for Business and Trade",
            "title": "Business population estimates 2025: detailed tables",
            "source": "https://www.gov.uk/government/statistics/business-population-estimates-2025",
            "attachment": "https://assets.publishing.service.gov.uk/media/68dbccc9c487360cc70c9f4e/BPE_2025_detailed_tables.xlsx",
            "license": "https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/",
            "attribution": (
                "Contains public sector information licensed under "
                "the Open Government Licence v3.0."
            ),
            "sheet": "Table 1",
            "part": "xl/worksheets/sheet3.xml",
            "selected_cells": {
                "B5": {
                    "raw": {"type": None, "value": "5690265"},
                    "decoded": {"kind": "integer", "value": "5690265"},
                },
                "F5": {
                    "raw": {"type": None, "value": "5524662"},
                    "decoded": {"kind": "integer", "value": "5524662"},
                },
                "F4": {
                    "raw": {"type": "s", "value": "2104"},
                    "decoded": {
                        "kind": "string",
                        "value": "Turnover \n(£ millions)\n[Note 1][Note 4]\n[Note 7]",
                    },
                },
            },
            "expected_sheets": 33,
            "expected_stored_cells": 82932,
            "external_relationship_part": (
                "xl/externalLinks/_rels/externalLink1.xml.rels"
            ),
            "truth_method": (
                "固定附件ZIP/XML词法值与shared-string文本人工选定；仅这3格为内容真值。"
            ),
        }
    records = [
        {"path": p.name, "sha256": digest(p.read_bytes()), "bytes": p.stat().st_size}
        for p in sorted(ROOT.glob("*.xlsx"))
    ]
    truth = {
        "schema_version": "m3-xlsx-truth-1",
        "author": "KEI-Curator original fixtures",
        "license": "CC0-1.0 (original fixtures only)",
        "files": records,
        "semantic": {
            "path": "semantic-1900.xlsx",
            "epoch": "1900",
            "selected_cells": selected,
            "absent_cell": "A21",
            "merge": {"range": "E1:F2", "anchor": "E1"},
        },
        "date1904": {
            "path": "date-1904.xlsx",
            "epoch": "1904",
            "serial": "1",
            "iso": "1904-01-02T00:00:00",
        },
        "failures": failures,
        "external": external,
        "truth_method": (
            "原创建格XML词法与预期解码为本文件独立常量；"
            "不由加工器或openpyxl读取结果生成。"
        ),
        "limitation": "原创小样本和官方3格不代表行业准确率；不重算公式或访问外链。",
    }
    (ROOT / "truth.json").write_text(
        json.dumps(truth, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(json.dumps({"root": str(ROOT), "files": records}, ensure_ascii=False))


if __name__ == "__main__":
    main()
