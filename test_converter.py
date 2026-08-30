"""converter 单元测试：各格式往返 + JPEG 白底合成 + 中文文件名无关（字节流）。"""
import io

from PIL import Image

from converter import convert_bytes, detect_format

RED = (255, 0, 0, 255)


def make_img(mode: str, size=(8, 8), color=RED) -> bytes:
    buf = io.BytesIO()
    Image.new(mode, size, color).save(buf, "PNG")
    return buf.getvalue()


def roundtrip(data: bytes, out_fmt: str) -> tuple:
    out = convert_bytes(data, out_fmt)
    assert isinstance(out, bytes) and len(out) > 0
    with Image.open(io.BytesIO(out)) as img:
        return out, img.format, img.size


def test_png_roundtrip():
    _, fmt, size = roundtrip(make_img("RGBA"), "PNG")
    assert fmt == "PNG" and size == (8, 8)


def test_jpeg_white_background_for_transparent():
    # 全透明红色：合成后必须是白底
    buf = io.BytesIO()
    Image.new("RGBA", (8, 8), (255, 0, 0, 0)).save(buf, "PNG")
    out, fmt, _ = roundtrip(buf.getvalue(), "JPEG")
    assert fmt == "JPEG"
    with Image.open(io.BytesIO(out)) as img:
        assert img.mode == "RGB"  # 不能带 alpha
        assert img.getpixel((0, 0)) == (255, 255, 255)  # 透明区合成白底


def test_jpeg_rgb():
    out, fmt, _ = roundtrip(make_img("RGB"), "JPEG")
    assert fmt == "JPEG"
    with Image.open(io.BytesIO(out)) as img:
        assert img.mode == "RGB"


def test_webp_and_tiff():
    assert roundtrip(make_img("RGB"), "WEBP")[1] == "WEBP"
    assert roundtrip(make_img("RGB"), "TIFF")[1] == "TIFF"


def test_bmp_and_ico():
    assert roundtrip(make_img("RGB"), "BMP")[1] == "BMP"
    # 小图（8×8）也必须得到有效 ICO（Pillow 默认会写出空文件）
    _, fmt, size = roundtrip(make_img("RGBA"), "ICO")
    assert fmt == "ICO" and size == (8, 8)


def test_ico_large_image_capped_at_256():
    # 超大图（小图体会被放大，这里验证 2000×600 被限制在 256 内）
    big = make_img("RGBA", size=(2000, 600), color=(0, 128, 255, 255))
    _, fmt, size = roundtrip(big, "ICO")
    assert fmt == "ICO"
    assert size[0] <= 256 and size[1] <= 256


def test_detect_format_by_content():
    data = make_img("RGB")
    assert detect_format(data) == "PNG"


if __name__ == "__main__":
    import sys

    tests = [v for k, v in sorted(globals().items()) if k.startswith("test_") and callable(v)]
    failed = 0
    for t in tests:
        try:
            t()
            print("PASS -", t.__name__)
        except Exception as e:
            failed += 1
            print("FAIL -", t.__name__, "|", repr(e))
    print("ALL PASS" if not failed else f"{failed} FAILED")
    sys.exit(1 if failed else 0)