"""图片转换核心逻辑：与桌面版 image_format_converter.py 同源的转换规则，改为内存字节流处理。

规则要点：
- JPEG 不支持透明通道，RGBA/LA 或带透明信息的图先合成到白色背景再转 RGB。
- BMP/ICO 只保留 RGB/RGBA 模式，其余模式先转换。
- 其余格式交给 Pillow 原样保存。
"""
from __future__ import annotations

import io

from PIL import Image

SUPPORTED_OUTPUTS = ["PNG", "JPEG", "WEBP", "BMP", "TIFF", "ICO"]

# 输出格式 -> 下载按钮的 MIME 类型
MIME_TYPES = {
    "PNG": "image/png",
    "JPEG": "image/jpeg",
    "WEBP": "image/webp",
    "BMP": "image/bmp",
    "TIFF": "image/tiff",
    "ICO": "image/x-icon",
}

# 输出格式 -> 文件扩展名
EXTENSIONS = {
    "PNG": "png",
    "JPEG": "jpg",
    "WEBP": "webp",
    "BMP": "bmp",
    "TIFF": "tiff",
    "ICO": "ico",
}


def detect_format(data: bytes) -> str:
    """根据文件内容识别真实图片格式（不只看扩展名）。"""
    with Image.open(io.BytesIO(data)) as img:
        return img.format or "UNKNOWN"


def detect_size(data: bytes) -> tuple[int, int]:
    """读取图片宽高。"""
    with Image.open(io.BytesIO(data)) as img:
        return img.size


def convert_bytes(data: bytes, output_format: str) -> bytes:
    """把内存中的图片数据转换为目标格式，返回新的字节流。"""
    output_format = output_format.upper()
    with Image.open(io.BytesIO(data)) as img:
        if output_format == "JPEG":
            # JPEG 不支持 alpha：透明图先合成到白色背景
            if img.mode in ("RGBA", "LA") or ("transparency" in img.info):
                rgba = img.convert("RGBA")
                bg = Image.new("RGB", rgba.size, "white")
                bg.paste(rgba, mask=rgba.getchannel("A"))
                img = bg
            else:
                img = img.convert("RGB")

        elif output_format in ("BMP", "ICO"):
            if img.mode not in ("RGB", "RGBA"):
                img = img.convert("RGBA" if "A" in img.getbands() else "RGB")

        buf = io.BytesIO()
        if output_format == "ICO":
            # ICO 规范最大 256×256；Pillow 会跳过“大于原图尺寸”的条目，
            # 对 8×8 之类的小图会写出空文件。因此先缩放到 ≤256，
            # 再显式传入精确尺寸，保证任何输入都能得到有效的 .ico。
            img.thumbnail((256, 256), Image.Resampling.LANCZOS)
            img.save(buf, format="ICO", sizes=[img.size])
        else:
            img.save(buf, format=output_format)
        return buf.getvalue()