"""显式运行真实离线解析样本；不混入轻量后端回归计数。"""

import hashlib
import json
import time
from pathlib import Path

from kei.contracts.processing import PdfConfig
from kei.processing.documents import DocumentError, DocumentProcessor

SAMPLES = Path("E:/Codex存储/KEICurator-data/samples/m3-2")
EVIDENCE = Path("E:/Codex存储/KEICurator-audits/M3.2/evidence/verified-samples")


def compact(value):
    return "".join(value.split())


def main():
    EVIDENCE.mkdir(parents=True, exist_ok=True)
    truth = json.loads((SAMPLES / "truth.json").read_text(encoding="utf-8"))
    for item in truth["files"]:
        assert (
            hashlib.sha256((SAMPLES / item["path"]).read_bytes()).hexdigest()
            == item["sha256"]
        )
    processor = DocumentProcessor()
    revision = processor.identity()
    cases = [
        ("digital", "digital.pdf", PdfConfig(ocr_mode="off"), None),
        ("scanned", "scanned.pdf", PdfConfig(), None),
        ("mixed", "mixed.pdf", PdfConfig(), None),
        ("rotated", "rotated.pdf", PdfConfig(), None),
        ("force", "digital.pdf", PdfConfig(ocr_mode="force"), None),
        ("blank", "blank.pdf", PdfConfig(), "document_empty"),
        ("encrypted", "encrypted.pdf", PdfConfig(), "document_invalid"),
        ("damaged", "damaged.pdf", PdfConfig(), "document_invalid"),
        ("ocr_off_scan", "scanned.pdf", PdfConfig(ocr_mode="off"), "document_empty"),
        (
            "page_limit",
            "digital.pdf",
            PdfConfig(max_pages=1),
            "document_limit_exceeded",
        ),
        ("timeout", "digital.pdf", PdfConfig(timeout_seconds=1), "document_timeout"),
    ]
    external = SAMPLES / "external/manifest.json"
    if external.exists():
        manifest = json.loads(external.read_text(encoding="utf-8"))
        for entry in manifest["files"]:
            path = external.parent / entry["path"]
            assert hashlib.sha256(path.read_bytes()).hexdigest() == entry["sha256"]
        pdfs = list((SAMPLES / "external").glob("*.pdf"))
        assert len(pdfs) == 1
        cases.append(("external", str(pdfs[0]), PdfConfig(ocr_mode="off"), None))
    results = []
    for name, filename, config, expected_error in cases:
        start = time.perf_counter()
        item = {"sample": name, "config": config.model_dump(mode="json")}
        try:
            result = processor.convert(SAMPLES / filename, config, revision)
            assert expected_error is None, f"Expected {expected_error}"
            artifacts = {a[0]: a[3] for a in result.artifacts}
            folder = EVIDENCE / name
            folder.mkdir(exist_ok=True)
            for path, content in artifacts.items():
                (folder / path).write_bytes(content)
            text = artifacts["document.md"].decode("utf-8")
            native = json.loads(artifacts["docling-document.json"])
            mapping = json.loads(artifacts["source-map.json"])
            report = result.quality_report
            assert report["semantic_status"] == "needs_review"
            assert mapping["items"]
            for block in mapping["items"]:
                for loc in block["locations"]:
                    left, top, right, bottom = loc["bbox"]
                    assert loc["coord_origin"] == "TOPLEFT"
                    assert 0 <= left <= right <= loc["page_width"] + 1
                    assert 0 <= top <= bottom <= loc["page_height"] + 1
            if name in ("digital", "scanned", "force"):
                required = truth["digital" if name != "scanned" else "scanned"][
                    "required_text"
                ]
                assert all(compact(token) in compact(text) for token in required)
                cells = native["tables"][0]["data"]["table_cells"]
                grid = {
                    (c["start_row_offset_idx"], c["start_col_offset_idx"]): compact(
                        c["text"]
                    )
                    for c in cells
                }
                for row, values in enumerate(truth["digital"]["table"]):
                    for col, value in enumerate(values):
                        assert grid[row, col] == compact(value), (
                            name,
                            row,
                            col,
                            grid[row, col],
                            value,
                        )
                positions = [
                    compact(text).index(compact(token))
                    for token in truth["digital"]["reading_order"]
                    if token != "第二页" or name != "scanned"
                ]
                assert positions == sorted(positions)
            if name == "digital":
                assert not report["ocr_observed"] and report["ocr_inference_calls"] == 0
            if name in ("scanned", "mixed", "rotated", "force"):
                assert report["ocr_observed"] and report["ocr_inference_calls"] > 0
            if name == "mixed":
                assert report["ocr_cells_by_page"]["1"] == 0
                assert report["ocr_cells_by_page"]["2"] > 0
                assert "98.76" in text and "1,234.50" in text
            if name == "rotated":
                assert "1,234.50" in text and "12.5%" in text
                assert any(i["code"] == "orientation_review" for i in report["issues"])
                # The rotated table is transposed by the layout model; preserve it
                # and require review rather than calling it semantically correct.
                item["known_semantic_limit"] = (
                    "旋转表格转置/双栏顺序需人工核对；未自动修正。"
                )
            if name == "external":
                reference = json.loads(
                    (external.parent / "truth-reference.json").read_text(
                        encoding="utf-8"
                    )
                )
                for cell in reference["selected_cells"]:
                    target = compact(cell["text"])
                    assert target in compact(text)
                    refs = {
                        block["self_ref"]
                        for block in native["texts"]
                        if target in compact(block["text"])
                    }
                    x, y, w, h = cell["bbox_xywh_pdf_points_derived"]
                    cx, cy = x + w / 2, y + h / 2
                    assert any(
                        loc["page"] == 1
                        and loc["bbox"][0] - 2 <= cx <= loc["bbox"][2] + 2
                        and loc["bbox"][1] - 2 <= cy <= loc["bbox"][3] + 2
                        for block in mapping["items"]
                        if block["ref"] in refs
                        for loc in block["locations"]
                    )
                item["external_reference_cells"] = len(reference["selected_cells"])
            item.update(result="pass", quality=report, resources=result.resources)
        except DocumentError as exc:
            item.update(
                result="pass" if exc.code == expected_error else "fail",
                actual_error=exc.code,
                expected_error=expected_error,
            )
        except Exception as exc:
            item.update(result="fail", error=str(exc))
        item["elapsed_seconds"] = round(time.perf_counter() - start, 3)
        results.append(item)
        print(json.dumps(item, ensure_ascii=False), flush=True)
        (EVIDENCE / "results.json").write_text(
            json.dumps(results, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )
    assert all(item["result"] == "pass" for item in results), (
        "真实样本核对存在失败，见results.json。"
    )


if __name__ == "__main__":
    main()
