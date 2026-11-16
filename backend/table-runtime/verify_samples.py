"""真实独立 openpyxl/XML 子进程样本验证；不将其计入后端替身测试。"""

import hashlib
import json
import time
from pathlib import Path

from kei.contracts.processing import XlsxConfig
from kei.processing.documents import DocumentError
from kei.processing.tables import TableProcessor

SAMPLES = Path("E:/Codex存储/KEICurator-data/samples/m3-3")
EVIDENCE = Path("E:/Codex存储/KEICurator-audits/M3.3/evidence/real-samples")


def contains(actual, expected, location=""):
    """按人工给定的真值子集核对，允许输出含额外已声明元数据。"""
    if isinstance(expected, dict):
        assert isinstance(actual, dict), (location, actual, expected)
        for key, value in expected.items():
            assert key in actual, (location, key)
            contains(actual[key], value, f"{location}.{key}")
    else:
        assert actual == expected, (location, actual, expected)


def sheet_cells(workbook, name):
    sheet = next(item for item in workbook["sheets"] if item["name"] == name)
    return sheet, {item["address"]: item for item in sheet["cells"]}


def assert_semantics(workbook, quality, truth):
    assert workbook["schema_version"] == "m3-xlsx-workbook-1"
    assert workbook["epoch"] == "1900"
    sheet, cells = sheet_cells(workbook, "Semantics")
    for address, expected in truth["semantic"]["selected_cells"].items():
        contains(cells[address], expected, f"Semantics!{address}")
    assert truth["semantic"]["absent_cell"] not in cells
    assert truth["semantic"]["merge"] in sheet["merged_ranges"]
    assert cells["E1"]["merge_anchor"] == "E1"
    assert cells["A9"]["raw"]["inline_xml"] is not None
    assert cells["F2"]["raw"]["inline_xml"] is not None
    assert cells["A10"]["raw"]["shared_string"] is not None
    assert cells["A11"]["decoded"] == {"kind": "formula", "value": "=SUM(1,2)"}
    assert cells["A16"]["decoded"] == {"kind": "formula", "value": "=B16+1"}
    hidden, _ = sheet_cells(workbook, "Hidden")
    assert hidden["state"] == "hidden"
    codes = {issue["code"] for issue in quality["issues"]}
    assert {
        "missing_formula_cache",
        "empty_formula_cache",
        "special_formula",
        "unit_conflict",
        "duplicate_field",
    } <= codes
    assert sheet["context"]["status"] == "needs_review"


def main():
    EVIDENCE.mkdir(parents=True, exist_ok=True)
    truth = json.loads((SAMPLES / "truth.json").read_text(encoding="utf-8"))
    for item in truth["files"]:
        content = (SAMPLES / item["path"]).read_bytes()
        assert hashlib.sha256(content).hexdigest() == item["sha256"]
        assert len(content) == item["bytes"]
    processor = TableProcessor()
    revision = processor.identity()
    cases = [
        ("semantic", "semantic-1900.xlsx", XlsxConfig(), None),
        (
            "declared_context",
            "semantic-1900.xlsx",
            XlsxConfig(
                sheet_context={
                    "Semantics": {"unit": "万元", "period": "2026Q3"},
                    "Hidden": {"unit": "text", "period": "2026"},
                }
            ),
            None,
        ),
        ("date1904", "date-1904.xlsx", XlsxConfig(), None),
        ("sparse_dimension", "sparse-dimension.xlsx", XlsxConfig(max_cells=1), None),
        ("external", "external.xlsx", XlsxConfig(), None),
        ("unparsed_chart", "unparsed-chart.xlsx", XlsxConfig(), None),
        (
            "context_unknown",
            "semantic-1900.xlsx",
            XlsxConfig(sheet_context={"MissingSheet": {"unit": "万元"}}),
            "table_context_invalid",
        ),
        (
            "max_sheets",
            "semantic-1900.xlsx",
            XlsxConfig(max_sheets=1),
            "table_limit_exceeded",
        ),
        (
            "max_cells",
            "semantic-1900.xlsx",
            XlsxConfig(max_cells=1),
            "table_limit_exceeded",
        ),
    ]
    for filename, code in truth["failures"].items():
        cases.append((Path(filename).stem, filename, XlsxConfig(), code))
    external = truth["external"]
    if external is not None:
        cases.extend(
            [
                ("official", external["path"], XlsxConfig(), None),
                (
                    "timeout",
                    external["path"],
                    XlsxConfig(timeout_seconds=1),
                    "document_timeout",
                ),
            ]
        )
    results = []
    for name, filename, config, expected_error in cases:
        start = time.perf_counter()
        item = {
            "sample": name,
            "path": filename,
            "input_sha256": hashlib.sha256(
                (SAMPLES / filename).read_bytes()
            ).hexdigest(),
            "runtime_sha256": revision,
            "config": config.model_dump(mode="json"),
        }
        original = (SAMPLES / filename).read_bytes()
        try:
            result = processor.convert(SAMPLES / filename, config, revision)
            assert expected_error is None, f"Expected {expected_error}"
            artifacts = {part[0]: part[3] for part in result.artifacts}
            assert set(artifacts) == {"workbook.json", "table-quality.json"}
            folder = EVIDENCE / name
            folder.mkdir(exist_ok=True)
            for output_name, content in artifacts.items():
                (folder / output_name).write_bytes(content)
            workbook = json.loads(artifacts["workbook.json"])
            quality = json.loads(artifacts["table-quality.json"])
            assert quality["rule_version"] == "m3-xlsx-1"
            assert quality["integrity_status"] == "passed"
            assert quality["semantic_status"] == "needs_review"
            assert result.quality_report == quality
            if name in {"semantic", "declared_context", "external", "unparsed_chart"}:
                assert_semantics(workbook, quality, truth)
            if name == "unparsed_chart":
                assert any(
                    issue["code"] == "unparsed_parts"
                    and "xl/charts/chart1.xml" in issue["parts"]
                    for issue in quality["issues"]
                )
                assert any(
                    part["path"] == "xl/charts/chart1.xml"
                    for part in workbook["package_inventory"]
                )
            if name == "declared_context":
                sheet, _ = sheet_cells(workbook, "Semantics")
                assert sheet["context"]["declared"] == {
                    "unit": "万元",
                    "period": "2026Q3",
                }
            if name == "date1904":
                assert workbook["epoch"] == "1904"
                _, cells = sheet_cells(workbook, "Semantics")
                assert cells["A1"]["raw"]["value"] == truth["date1904"]["serial"]
                assert cells["A1"]["decoded"] == {
                    "kind": "datetime",
                    "value": truth["date1904"]["iso"],
                }
            if name == "sparse_dimension":
                _, cells = sheet_cells(workbook, "Semantics")
                assert set(cells) == {"A1"}
                assert cells["A1"]["decoded"] == {"kind": "integer", "value": "7"}
            if name in {"external", "official"}:
                assert workbook["external_relationships"]
                assert any(
                    issue["code"] == "external_relationship"
                    for issue in quality["issues"]
                )
            if name == "external":
                assert any(
                    rel["target"] == "file:///E:/never-read-this.xlsx"
                    for rel in workbook["external_relationships"]
                )
            if name == "official":
                assert len(workbook["sheets"]) == external["expected_sheets"]
                assert (
                    sum(len(s["cells"]) for s in workbook["sheets"])
                    == external["expected_stored_cells"]
                )
                sheet, cells = sheet_cells(workbook, external["sheet"])
                assert sheet["path"] == external["part"]
                for address, expected in external["selected_cells"].items():
                    contains(
                        cells[address],
                        expected,
                        f"official.{external['sheet']}!{address}",
                    )
                assert any(
                    rel["part"] == external["external_relationship_part"]
                    for rel in workbook["external_relationships"]
                )
                item["content_truth_scope"] = (
                    "官方固定附件Table1 B5/F5/F4三格及单位文本；非全表事实核验。"
                )
            item.update(
                result="pass",
                resources=result.resources,
                issue_codes=sorted({issue["code"] for issue in quality["issues"]}),
                artifacts=[
                    {
                        "name": output_name,
                        "sha256": hashlib.sha256(content).hexdigest(),
                        "bytes": len(content),
                    }
                    for output_name, content in artifacts.items()
                ],
            )
        except DocumentError as exc:
            item.update(
                result="pass" if exc.code == expected_error else "fail",
                actual_error=exc.code,
                expected_error=expected_error,
                detail=exc.detail,
            )
        except Exception as exc:
            item.update(result="fail", error=repr(exc))
        assert (SAMPLES / filename).read_bytes() == original, filename
        item["elapsed_seconds"] = round(time.perf_counter() - start, 3)
        results.append(item)
        print(json.dumps(item, ensure_ascii=False), flush=True)
        (EVIDENCE / "results.json").write_text(
            json.dumps(results, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )
    # Missing environment and revision mismatch are adapter checks, not parser claims.
    for name, target, frozen, code in (
        (
            "missing_runtime",
            TableProcessor(runtime_root=SAMPLES / "missing-runtime"),
            revision,
            "table_runtime_missing",
        ),
        ("revision_mismatch", processor, "0" * 64, "processor_unavailable"),
    ):
        try:
            target.convert(SAMPLES / "semantic-1900.xlsx", XlsxConfig(), frozen)
        except DocumentError as exc:
            assert exc.code == code, (name, exc.code)
            results.append({"sample": name, "result": "pass", "actual_error": exc.code})
        else:
            raise AssertionError(name)
    (EVIDENCE / "results.json").write_text(
        json.dumps(results, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    assert all(item["result"] == "pass" for item in results), (
        "真实样本核对存在失败，见results.json。"
    )


if __name__ == "__main__":
    main()
