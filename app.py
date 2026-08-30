"""picture_conversion —— 网页版图片格式转换器（Streamlit）

手机、平板、电脑浏览器通用：上传图片 -> 选择输出格式 -> 转换 -> 下载。
"""
from __future__ import annotations

import io
import zipfile
from datetime import datetime

import streamlit as st
from PIL import Image

from converter import (
    EXTENSIONS,
    MIME_TYPES,
    SUPPORTED_OUTPUTS,
    convert_bytes,
    detect_format,
    detect_size,
)

st.set_page_config(
    page_title="图片格式转换器",
    page_icon="🖼️",
    layout="centered",
    initial_sidebar_state="expanded",
)

st.title("🖼️ 图片格式转换器")
st.caption("上传图片 → 选择格式 → 转换并下载。支持 PNG / JPEG / WEBP / BMP / TIFF / ICO。")

# ---------- 上传 ----------
uploaded = st.file_uploader(
    "上传图片（可多选；手机可直接拍照或从相册选择）",
    type=["png", "jpg", "jpeg", "webp", "bmp", "gif", "tif", "tiff", "ico"],
    accept_multiple_files=True,
)

# ---------- 设置（侧边栏） ----------
with st.sidebar:
    st.header("⚙️ 转换设置")
    output_format = st.selectbox("输出格式", SUPPORTED_OUTPUTS, index=0)
    convert_clicked = st.button("开始转换", type="primary", use_container_width=True)

    st.divider()
    st.caption(
        "转换结果保留原文件名、只更换扩展名。\n\n"
        "JPEG 不支持透明，透明图片会自动合成到白色背景。"
    )

if not uploaded:
    st.info("👆 请先上传图片：点击选择文件，或直接把图片拖进上传框。")
    st.stop()

# ---------- 文件信息 ----------
rows = []
bad_files = []
for f in uploaded:
    data = f.getvalue()
    try:
        fmt = detect_format(data)
        w, h = detect_size(data)
        size_kb = len(data) / 1024
        size_text = f"{size_kb / 1024:.2f} MB" if size_kb >= 1024 else f"{size_kb:.1f} KB"
        rows.append({"文件": f.name, "识别格式": fmt, "尺寸": f"{w}×{h}", "大小": size_text})
    except Exception:
        rows.append({"文件": f.name, "识别格式": "无法识别", "尺寸": "-", "大小": "-"})
        bad_files.append(f.name)

st.subheader("📋 已上传文件")
st.dataframe(rows, use_container_width=True, hide_index=True)

if bad_files:
    st.warning("以下文件无法识别为图片，将被跳过：\n\n" + "\n".join(f"- {n}" for n in bad_files))

# ---------- 转换 ----------
if not convert_clicked:
    st.info("确认设置后，点击左侧「开始转换」。")
    st.stop()

ext = EXTENSIONS[output_format]
mime = MIME_TYPES[output_format]
results: list[tuple[str, bytes]] = []
errors: list[str] = []

with st.spinner("正在转换…"):
    for f in uploaded:
        if f.name in bad_files:
            continue
        try:
            out = convert_bytes(f.getvalue(), output_format)
            base = f.name.rsplit(".", 1)[0] if "." in f.name else f.name
            results.append((f"{base}.{ext}", out))
        except Exception as e:  # noqa: BLE001 —— 逐文件容错，不让单个失败中断整体
            errors.append(f"{f.name}：{e}")

# ---------- 结果下载 ----------
st.subheader("✅ 转换结果")

if not results:
    st.error("没有可下载的转换结果。" + ("\n\n" + "\n".join(errors) if errors else ""))
    st.stop()

for name, data in results:
    col_info, col_btn = st.columns([3, 2])
    col_info.caption(name)
    col_btn.download_button(
        f"⬇️ 下载 {output_format}",
        data,
        file_name=name,
        mime=mime,
        use_container_width=True,
    )

if len(results) > 1:
    zip_buf = io.BytesIO()
    with zipfile.ZipFile(zip_buf, "w", zipfile.ZIP_DEFLATED) as zf:
        for name, data in results:
            zf.writestr(name, data)
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    st.download_button(
        "📦 打包下载全部（ZIP）",
        zip_buf.getvalue(),
        file_name=f"converted_{stamp}.zip",
        mime="application/zip",
        use_container_width=True,
    )

if errors:
    st.warning("部分文件转换失败：\n\n" + "\n".join(f"- {e}" for e in errors))