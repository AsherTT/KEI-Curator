import csv
import io
import warnings

from PIL import Image, UnidentifiedImageError

from kei.contracts.catalog import AssetKind, QualityCheck, QualityReport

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
        passed=all(check.passed for check in checks), checks=checks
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
        if content.startswith(b"\x89PNG\r\n\x1a\n") and _png_has_animation(content):
            return "application/octet-stream", [
                QualityCheck(
                    code="image.frames",
                    passed=False,
                    detail="检测到 PNG 动画控制或帧数据块，本阶段仅支持单帧静态图片。",
                )
            ]
        if content.startswith(b"\xff\xd8") and _jpeg_has_trailing_data(content):
            return "application/octet-stream", [
                QualityCheck(
                    code="image.frames",
                    passed=False,
                    detail="JPEG 主图后有附加数据，本阶段不支持多图容器或尾随数据。",
                )
            ]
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


def _png_has_animation(content: bytes) -> bool:
    # 按块边界识别，避免 Pillow 降级丢失动画信息或误判文本中的同名字符串。
    position = 8
    while position + 12 <= len(content):
        size = int.from_bytes(content[position : position + 4], "big")
        end = position + size + 12
        if end > len(content):
            raise ValueError("PNG 数据块不完整。")
        kind = content[position + 4 : position + 8]
        if kind in (b"acTL", b"fcTL", b"fdAT"):
            return True
        if kind == b"IEND":
            if (
                size != 0
                or end != len(content)
                or content[end - 4 : end] != b"\xae\x42\x60\x82"
            ):
                raise ValueError("PNG 结束块损坏或含尾部数据。")
            return False
        position = end
    raise ValueError("PNG 缺少完整结束块。")


def _jpeg_has_trailing_data(content: bytes) -> bool:
    # 跳过长度标记段中的 Exif 缩略图；扫描数据须处理字节填充和重启标记。
    position = 2
    in_scan = False
    while position < len(content):
        if in_scan:
            position = content.find(b"\xff", position)
            if position < 0:
                break
        elif content[position] != 0xFF:
            raise ValueError("JPEG 标记边界错误。")
        while position < len(content) and content[position] == 0xFF:
            position += 1
        if position == len(content):
            break
        marker = content[position]
        position += 1
        if marker == 0x00 or 0xD0 <= marker <= 0xD7:
            if not in_scan:
                raise ValueError("JPEG 扫描标记位置错误。")
            continue
        if marker == 0x01:  # TEM 无长度字段。
            continue
        if marker == 0xD9:  # 首个真正的 EOI，不能用最后一个 EOI 掩盖第二张图。
            return position != len(content)
        if marker == 0xD8 or position + 2 > len(content):
            raise ValueError("JPEG 数据段损坏。")
        size = int.from_bytes(content[position : position + 2], "big")
        if size < 2 or position + size > len(content):
            raise ValueError("JPEG 数据段不完整。")
        position += size
        # 渐进式 JPEG 可有多个 SOS；DNL 后继续寻找扫描结束标记。
        in_scan = marker == 0xDA or (in_scan and marker == 0xDC)
    raise ValueError("JPEG 缺少完整结束标记。")
