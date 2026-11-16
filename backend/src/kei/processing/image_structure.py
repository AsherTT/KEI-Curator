"""本机PNG/JPEG容器门禁；API和标注子进程共用，不修复或重编码。"""


class ImageContainerError(ValueError):
    def __init__(self, code: str, detail: str) -> None:
        super().__init__(detail)
        self.code, self.detail = code, detail


def inspect_container(content: bytes) -> None:
    if content.startswith(b"\x89PNG\r\n\x1a\n") and _png_has_animation(content):
        raise ImageContainerError(
            "image.frames", "检测到 PNG 动画控制或帧数据块，仅支持单帧静态图片。"
        )
    if content.startswith(b"\xff\xd8"):
        try:
            trailing = _jpeg_has_trailing_data(content)
        except ValueError as exc:
            raise ImageContainerError(
                "image.jpeg_structure", "JPEG 容器结构不符合门禁；未修复或截断原件。"
            ) from exc
        if trailing:
            raise ImageContainerError(
                "image.frames", "JPEG 主图后有附加数据，不支持多图容器或尾随数据。"
            )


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
