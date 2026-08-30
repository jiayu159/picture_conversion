# 🖼️ picture_conversion

网页版图片格式转换器，基于 **Streamlit**。手机、平板、电脑浏览器都能用：上传图片 → 选择输出格式 → 转换并下载。

支持格式：**PNG / JPEG / WEBP / BMP / TIFF / ICO**

## ✨ 功能

- 📱 手机端友好：可拍照、从相册多选上传，转换结果直接下载
- 🧩 自动识别图片**真实格式**（按文件内容，不只看扩展名）
- 🖼️ 转换规则与桌面版一致：JPEG 自动把透明图合成到白色背景；BMP/ICO 只保留 RGB/RGBA
- 📦 多文件转换，支持一键打包 ZIP 下载

## 🚀 本地运行

```bash
pip install -r requirements.txt
streamlit run app.py
```

浏览器打开 http://localhost:8501 即可使用。

## ☁️ 免费部署（Streamlit Community Cloud）

1. 把这个仓库推送到 GitHub（本仓库即为 public，满足免费部署要求）
2. 打开 https://share.streamlit.io 并登录 GitHub
3. “Create app” → 选择 `picture_conversion` 仓库 → 分支 `main` → 入口文件 `app.py`
4. Deploy 完成后会获得一个公网网址，手机浏览器直接访问即可

也可以部署到 Hugging Face Spaces、Railway、Render 等任何支持 Streamlit 的平台。

## 📁 项目结构

```
picture_conversion/
├── app.py            # Streamlit 页面
├── converter.py      # 转换核心逻辑（内存字节流）
├── requirements.txt
└── .streamlit/config.toml   # 主题配置
```

## 🧪 单元测试

```bash
python -m pytest test_converter.py -q
```