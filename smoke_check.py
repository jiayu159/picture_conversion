"""快速冒烟：Streamlit 页面代码能否正常载入（不真正打开浏览器）。"""
import ast
import sys

for mod in ("streamlit", "PIL"):
    try:
        __import__(mod)
    except ImportError as e:
        print(f"missing {mod}: {e}")
        sys.exit(1)

# 至少保证语法正确
with open("app.py", encoding="utf-8") as f:
    ast.parse(f.read())
print("app.py syntax OK")
print("imports OK")