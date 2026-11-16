"""原创已知真值样本；字体许可和附件摘要由样本清单保存。"""

import hashlib
import json
import urllib.request
from pathlib import Path

import pypdfium2 as pdfium
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas

ROOT = Path("E:/Codex存储/KEICurator-data/samples/m3-2")


def main():
    ROOT.mkdir(parents=True, exist_ok=True)
    font_sources = [
        (
            "NotoSansSC%5Bwght%5D.ttf",
            "font.ttf",
            "a3041811a78c361b1de50f953c805e0244951c21c5bd412f7232ef0d899af0da",
        ),
        (
            "OFL.txt",
            "OFL.txt",
            "1c05c68c34f9708415aada51f17e1b0092d2cea709bf4a94cd38114f9e73d7d9",
        ),
    ]
    records = []
    for remote, local, expected in font_sources:
        url = (
            "https://raw.githubusercontent.com/google/fonts/a85815a42757630ce188fdad368c2dfc444d4773/ofl/notosanssc/"
            + remote
        )
        path = ROOT / local
        if not path.exists():
            with urllib.request.urlopen(url, timeout=60) as response:
                content = response.read()
            if hashlib.sha256(content).hexdigest() != expected:
                raise ValueError("字体下载摘要不一致。")
            path.write_bytes(content)
        if hashlib.sha256(path.read_bytes()).hexdigest() != expected:
            raise ValueError("字体缓存摘要不一致。")
        records.append(
            {
                "source": url,
                "path": local,
                "sha256": expected,
                "bytes": path.stat().st_size,
            }
        )
    (ROOT / "font-source.json").write_text(
        json.dumps(records, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    pdfmetrics.registerFont(TTFont("Noto", str(ROOT / "font.ttf")))
    target = ROOT / "digital.pdf"
    pdf = canvas.Canvas(str(target), pagesize=(600, 800), invariant=True)
    pdf.setFont("Noto", 18)
    pdf.drawString(40, 750, "季度收入核对 KEI Q3 2026")
    pdf.setFont("Noto", 12)
    pdf.drawString(40, 710, "营业收入 1,234.50 万元；同比 12.5%。")
    pdf.drawString(40, 680, "English revenue: CNY 12,345,000.")
    pdf.drawString(40, 640, "左栏第一段：原始数字需要人工核对。")
    pdf.drawString(330, 640, "Right column: source evidence.")
    rows = [
        ["项目 Item", "2025 万元", "2026 万元"],
        ["收入 Revenue", "1,000.00", "1,234.50"],
        ["成本 Cost", "700.00", "800.25"],
    ]
    for row_no, row in enumerate(rows):
        y = 560 - row_no * 35
        for col, text in enumerate(row):
            pdf.rect(40 + col * 170, y - 12, 170, 35)
            pdf.drawString(46 + col * 170, y, text)
    pdf.showPage()
    pdf.setFont("Noto", 16)
    pdf.drawString(40, 750, "第二页：跨页说明 Page 2")
    pdf.setFont("Noto", 12)
    pdf.drawString(40, 710, "核对值 98.76 kg；前页收入 1,234.50 万元。")
    pdf.save()
    original = pdfium.PdfDocument(str(target))
    page = original[0]
    image = page.render(scale=2).to_pil()
    page.close()
    original.close()
    for name, rotation in [("scanned.pdf", 0), ("rotated.pdf", 90)]:
        pic = image.rotate(rotation, expand=True)
        size = (600, 800) if not rotation else (800, 600)
        output = canvas.Canvas(str(ROOT / name), pagesize=size, invariant=True)
        output.drawImage(ImageReader(pic), 0, 0, width=size[0], height=size[1])
        output.save()
    mixed = pdfium.PdfDocument.new()
    source = pdfium.PdfDocument(str(target))
    scanned = pdfium.PdfDocument(str(ROOT / "scanned.pdf"))
    mixed.import_pages(source, pages=[1])
    mixed.import_pages(scanned)
    mixed.save(str(ROOT / "mixed.pdf"))
    mixed.close()
    source.close()
    scanned.close()
    blank = canvas.Canvas(str(ROOT / "blank.pdf"), invariant=True)
    blank.showPage()
    blank.save()
    encrypted = canvas.Canvas(
        str(ROOT / "encrypted.pdf"), encrypt="sample-password", invariant=True
    )
    encrypted.drawString(30, 700, "Encrypted input")
    encrypted.save()
    (ROOT / "damaged.pdf").write_bytes(b"%PDF-1.7\nintentionally truncated\n")
    files = []
    for path in sorted(ROOT.glob("*.pdf")):
        files.append(
            {
                "path": path.name,
                "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
                "bytes": path.stat().st_size,
            }
        )
    truth = {
        "author": "KEI-Curator project, original synthetic fixtures",
        "license": "CC0-1.0",
        "files": files,
        "digital": {
            "pages": 2,
            "required_text": [
                "季度收入",
                "1,234.50",
                "12.5%",
                "12,345,000",
                "98.76",
                "kg",
            ],
            "table": rows,
            "reading_order": [
                "季度收入",
                "营业收入",
                "English revenue",
                "项目",
                "第二页",
            ],
        },
        "scanned": {
            "pages": 1,
            "required_text": ["季度收入", "1,234.50", "12.5%", "12,345,000"],
            "ocr_required": True,
        },
        "mixed": {"pages": 2, "ocr_pages": [2]},
        "rotated": {"pages": 1, "rotation": 90, "ocr_required": True},
        "failures": [
            "blank has no text",
            "encrypted requires password",
            "damaged is not a valid PDF",
        ],
        "limitation": "原创小样本不代表行业或外部文档准确率。",
    }
    (ROOT / "truth.json").write_text(
        json.dumps(truth, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(json.dumps({"root": str(ROOT), "samples": files}, ensure_ascii=False))


if __name__ == "__main__":
    main()
