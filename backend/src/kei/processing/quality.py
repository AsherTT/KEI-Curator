import csv
import io
import warnings

from PIL import Image, UnidentifiedImageError

from kei.contracts.catalog import AssetKind, QualityCheck, QualityReport
from kei.processing.image_structure import ImageContainerError, inspect_container

# 进程初始化时配置 CSV 字符上限；请求字节数另受 10 MiB 上传限制约束。
csv.field_size_limit(10 * 1024 * 1024)


def inspect_content(content: bytes, kind: AssetKind) -> tuple[str, QualityReport]:
    checks = [
        QualityCheck(
            code="file.nonempty",
            passed=bool(content),
            detail=f"原件 {len(content)} 字节。",
        )
    ]
    media_type = "application/octet-stream"
    if kind in ("text", "table"):
        media_type = "text/plain; charset=utf-8" if kind == "text" else "text/csv"
        try:
            text = content.decode("utf-8-sig")
        except UnicodeDecodeError:
            checks.append(
                QualityCheck(code="text.utf8", passed=False, detail="不是有效 UTF-8。")
            )
        else:
            checks.append(QualityCheck(code="text.utf8", passed=True, detail="UTF-8。"))
            if kind == "text":
                checks.append(
                    QualityCheck(
                        code="text.nonblank",
                        passed=bool(text.strip()),
                        detail="非空正文。",
                    )
                )
            else:
                checks.extend(_inspect_csv(text))
    else:
        media_type, image_checks = _inspect_image(content)
        checks.extend(image_checks)
    return media_type, QualityReport(
        rule_version="m3-image-1" if kind == "image" else "m1-basic-4",
        passed=all(check.passed for check in checks),
        checks=checks,
    )


def _inspect_csv(text: str) -> list[QualityCheck]:
    try:
        rows = csv.reader(io.StringIO(text, newline=""), strict=True)
        header = next(rows, [])
        columns = [name.strip() for name in header]
        checks = [
            QualityCheck(
                code="csv.header",
                passed=bool(columns)
                and all(columns)
                and len(set(columns)) == len(columns),
                detail="表头非空、各列有名称且不重复。",
            )
        ]
        count = 0
        inconsistent: int | None = None
        for line, row in enumerate(rows, start=2):
            if not row:
                continue
            if len(row) != len(header):
                inconsistent = line
                break
            if any(cell.strip() for cell in row):
                count += 1
        checks.extend(
            [
                QualityCheck(
                    code="csv.columns",
                    passed=inconsistent is None,
                    detail="列数一致。"
                    if inconsistent is None
                    else f"第 {inconsistent} 行列数错误。",
                ),
                QualityCheck(
                    code="csv.records",
                    passed=count > 0,
                    detail=f"已检查 {count} 个数据行。",
                ),
            ]
        )
        return checks
    except csv.Error:
        return [
            QualityCheck(code="csv.parse", passed=False, detail="CSV 结构无法解析。")
        ]


def _inspect_image(content: bytes) -> tuple[str, list[QualityCheck]]:
    try:
        inspect_container(content)
        with warnings.catch_warnings():
            warnings.simplefilter("error", Image.DecompressionBombWarning)
            with Image.open(io.BytesIO(content)) as image:
                supported = image.format in ("PNG", "JPEG")
                pixels_ok = image.width * image.height <= 20_000_000
                single_frame = (
                    supported
                    and image.get_format_mimetype() != "image/apng"
                    and getattr(image, "n_frames", 1) == 1
                )
                checks = [
                    QualityCheck(
                        code="image.format",
                        passed=supported,
                        detail="仅允许 PNG/JPEG。",
                    ),
                    QualityCheck(
                        code="image.pixels",
                        passed=pixels_ok,
                        detail=f"{image.width}×{image.height}，上限 2,000 万像素。",
                    ),
                    QualityCheck(
                        code="image.frames",
                        passed=single_frame,
                        detail="本阶段仅支持单帧 PNG/JPEG，不支持 APNG。",
                    ),
                ]
                if not supported or not pixels_ok or not single_frame:
                    return "application/octet-stream", checks
                media_type = "image/png" if image.format == "PNG" else "image/jpeg"
                image.verify()
            with Image.open(io.BytesIO(content)) as image:
                image.load()
                checks.append(
                    QualityCheck(
                        code="image.decode", passed=True, detail="完整解码成功。"
                    )
                )
                return media_type, checks
    except ImageContainerError as exc:
        return "application/octet-stream", [
            QualityCheck(code=exc.code, passed=False, detail=exc.detail)
        ]
    except (
        UnidentifiedImageError,
        OSError,
        ValueError,
        SyntaxError,
        Image.DecompressionBombError,
        Image.DecompressionBombWarning,
    ):
        return "application/octet-stream", [
            QualityCheck(
                code="image.decode", passed=False, detail="图片无法安全完整解码。"
            )
        ]
