"""仅由父worker在独立环境调用，读取本机固定PDF及离线模型。"""

import hashlib
import importlib.metadata
import json
import math
import socket
import sys
from pathlib import Path


class ConversionFailure(Exception):
    def __init__(self, code, detail):
        self.code, self.detail = code, detail


def save(folder, name, value):
    (folder / name).write_text(
        json.dumps(value, ensure_ascii=False) + "\n", encoding="utf-8"
    )


def no_network(*args, **kwargs):
    raise OSError("文档解析仅允许已准备的离线模型。")


def convert(folder):
    request = json.loads((folder / "request.json").read_text(encoding="utf-8"))
    models = Path(request["models"])
    bundle_bytes = (models / "bundle.json").read_bytes()
    bundle = json.loads(bundle_bytes)
    if hashlib.sha256(bundle_bytes).hexdigest() != request["model_revision"]:
        raise ConversionFailure("processor_unavailable", "固定模型摘要不一致。")
    if importlib.metadata.version("docling-slim") != "2.150.0":
        raise ConversionFailure("processor_unavailable", "文档解析器版本不匹配。")
    for name, expected in bundle["packages"].items():
        if importlib.metadata.version(name) != expected:
            raise ConversionFailure(
                "processor_unavailable", "文档依赖与固定模型环境不匹配。"
            )
    socket.socket.connect = no_network
    socket.create_connection = no_network

    import pypdfium2 as pdfium
    from docling.backend.pypdfium2_backend import PyPdfiumDocumentBackend
    from docling.datamodel.accelerator_options import AcceleratorOptions
    from docling.datamodel.base_models import ConversionStatus, InputFormat
    from docling.datamodel.pipeline_options import (
        PdfPipelineOptions,
        RapidOcrOptions,
        TableFormerMode,
    )
    from docling.document_converter import DocumentConverter, PdfFormatOption
    from docling.models.stages.ocr.rapid_ocr_model import RapidOcrModel

    # The pipeline releases page.cells before returning. Observe the pinned OCR
    # adapter where inference and post-processing actually occur, without changing
    # their inputs or outputs. Configuration alone is not evidence that OCR ran.
    ocr_trace = {"calls": 0, "cells": {}, "orientations": []}
    original_read = RapidOcrModel._read
    original_post = RapidOcrModel.post_process_cells
    original_upright = RapidOcrModel._read_upright

    def observed_read(self, image):
        ocr_trace["calls"] += 1
        return original_read(self, image)

    def observed_post(self, cells, page, conversion):
        ocr_trace["cells"][str(page.page_no)] = len(cells)
        return original_post(self, cells, page, conversion)

    def observed_upright(self, image, result):
        output = original_upright(self, image, result)
        ocr_trace["orientations"].append(output[1])
        return output

    RapidOcrModel._read = observed_read
    RapidOcrModel.post_process_cells = observed_post
    RapidOcrModel._read_upright = observed_upright

    options = request["config"]
    try:
        pdf = pdfium.PdfDocument(request["input"])
    except Exception as exc:
        raise ConversionFailure(
            "document_invalid", "PDF损坏、加密或无法打开。"
        ) from exc
    try:
        count = len(pdf)
        if count == 0 or count > options["max_pages"]:
            raise ConversionFailure("document_limit_exceeded", "PDF页数超出本次预算。")
        for index in range(count):
            page = pdf[index]
            width, height = page.get_size()
            page.close()
            if (
                not all(math.isfinite(x) and 0 < x <= 14400 for x in (width, height))
                or width * height * 9 > 40_000_000
            ):
                raise ConversionFailure(
                    "document_limit_exceeded", "PDF页面尺寸超出本次像素预算。"
                )
    finally:
        pdf.close()
    pipeline = PdfPipelineOptions(
        artifacts_path=models,
        enable_remote_services=False,
        allow_external_plugins=False,
        accelerator_options=AcceleratorOptions(device="cpu", num_threads=2),
        do_ocr=options["ocr_mode"] != "off",
        do_table_structure=True,
        generate_page_images=False,
        generate_picture_images=False,
        ocr_options=RapidOcrOptions(
            backend="onnxruntime",
            lang=["ch"],
            force_full_page_ocr=options["ocr_mode"] == "force",
            det_model_path=str(models / bundle["ocr_paths"]["det"]),
            cls_model_path=str(models / bundle["ocr_paths"]["cls"]),
            rec_model_path=str(models / bundle["ocr_paths"]["rec"]),
        ),
    )
    pipeline.table_structure_options.mode = TableFormerMode.ACCURATE
    pipeline.ocr_options.detect_orientation = True
    converter = DocumentConverter(
        allowed_formats=[InputFormat.PDF],
        format_options={
            InputFormat.PDF: PdfFormatOption(
                pipeline_options=pipeline, backend=PyPdfiumDocumentBackend
            )
        },
    )
    result = converter.convert(
        Path(request["input"]),
        raises_on_error=False,
        max_num_pages=options["max_pages"],
        max_file_size=10 * 1024**2,
    )
    if result.status != ConversionStatus.SUCCESS or result.errors:
        print(
            json.dumps(
                {
                    "conversion_status": str(result.status),
                    "errors": [
                        error.model_dump(mode="json") for error in result.errors
                    ],
                }
            ),
            flush=True,
        )
        raise ConversionFailure(
            "document_partial_failed", "PDF未完整解析，部分结果不登记为成功产物。"
        )
    document = result.document
    markdown = document.export_to_markdown()
    if not markdown.strip():
        raise ConversionFailure(
            "document_empty", "PDF未提取到正文，需检查扫描件或OCR配置。"
        )
    mapped = []
    orientation_review_refs = []
    for item, level in document.iterate_items():
        if not hasattr(item, "prov"):
            continue
        if not item.prov:
            raise ConversionFailure(
                "document_location_invalid", "解析内容缺少原始页位置。"
            )
        locators = []
        for prov in item.prov:
            page = document.pages[prov.page_no]
            bbox = prov.bbox.to_top_left_origin(page.size.height)
            coords = [bbox.l, bbox.t, bbox.r, bbox.b]
            if (
                not all(math.isfinite(x) for x in coords)
                or not (1 <= prov.page_no <= count)
                or bbox.r < bbox.l
                or bbox.b < bbox.t
            ):
                raise ConversionFailure(
                    "document_location_invalid", "解析内容的页码或坐标无效。"
                )
            locators.append(
                {
                    "page": prov.page_no,
                    "bbox": coords,
                    "coord_origin": "TOPLEFT",
                    "page_width": page.size.width,
                    "page_height": page.size.height,
                    "charspan": list(prov.charspan),
                }
            )
            if len(getattr(item, "text", "")) >= 4 and bbox.b - bbox.t > 2 * (
                bbox.r - bbox.l
            ):
                orientation_review_refs.append(item.self_ref)
        mapped.append(
            {
                "ref": item.self_ref,
                "label": str(item.label.value),
                "level": level,
                "locations": locators,
            }
        )
    ocr_cells = {
        str(page.page_no): ocr_trace["cells"].get(str(page.page_no), 0)
        for page in result.pages
    }
    report = {
        "rule_version": "m3-pdf-1",
        "integrity_status": "passed",
        "semantic_status": "needs_review",
        "scope": (
            "结构提取完成；事实、数字单位、阅读顺序和表格口径仍需人工对照，不自动发布。"
        ),
        "checks": [
            {"code": "complete_parse", "passed": True},
            {"code": "nonempty_text", "passed": True},
            {"code": "source_locations", "passed": True},
        ],
        "ocr_mode": options["ocr_mode"],
        "ocr_cells_by_page": ocr_cells,
        "ocr_observed": ocr_trace["calls"] > 0,
        "ocr_inference_calls": ocr_trace["calls"],
        "ocr_orientation_degrees": ocr_trace["orientations"],
        "issues": (
            [
                {
                    "code": "orientation_review",
                    "status": "needs_review",
                    "detail": (
                        "存在竖向长文本框或OCR方向变化，"
                        "须核对竖排/旋转、表格行列和阅读顺序。"
                    ),
                    "source_refs": sorted(set(orientation_review_refs)),
                }
            ]
            if any(ocr_trace["orientations"]) or orientation_review_refs
            else []
        ),
        "ocr_language_profile": "PP-OCRv6 multilingual (ch)",
        "page_count": count,
        "table_count": len(document.tables),
        "manual_checks": [
            "关键数字与单位",
            "阅读顺序",
            "表格行列及跨页关联",
            "OCR错漏字",
        ],
        "model_revision": request["model_revision"],
    }
    native = document.export_to_dict()
    # CAS objects have no filename suffix. Keep a neutral source name in the artifact.
    native["name"] = "input.pdf"
    save(folder, "docling-document.json", native)
    (folder / "document.md").write_text(markdown, encoding="utf-8")
    save(
        folder,
        "source-map.json",
        {
            "schema_version": "m3-pdf-source-map-1",
            "coordinate_system": "PDF points, top-left origin",
            "items": mapped,
            "model_revision": request["model_revision"],
        },
    )
    save(folder, "document-quality.json", report)
    return {
        "quality_report": report,
        "resources": {
            "page_count": count,
            "table_count": len(document.tables),
            "cpu_threads": 2,
            "ocr_cells": sum(ocr_cells.values()),
            "ocr_inference_calls": ocr_trace["calls"],
        },
    }


def main():
    folder = Path(sys.argv[1])
    try:
        result = convert(folder)
        save(folder, "result.json", result)
        return 0
    except ConversionFailure as exc:
        save(folder, "result.json", {"error": {"code": exc.code, "detail": exc.detail}})
    except MemoryError:
        save(
            folder,
            "result.json",
            {
                "error": {
                    "code": "document_memory_limit",
                    "detail": "文档解析超过内存预算。",
                }
            },
        )
    except Exception:
        # Keep parser diagnostics in the parent-owned temporary folder, not the API.
        import traceback

        traceback.print_exc()
        save(
            folder,
            "result.json",
            {
                "error": {
                    "code": "document_worker_failed",
                    "detail": "文档解析失败，输入与历史已保留。",
                }
            },
        )
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
