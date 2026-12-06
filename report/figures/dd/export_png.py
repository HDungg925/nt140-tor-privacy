"""Xuất sơ đồ diagram-design (report/figures/dd/*.html) thành PNG 2560×1440 trong ./png/.

Chỉ lấy phần <svg> (bỏ dòng eyebrow và tiêu đề h1 của trang). Font Geist được tải từ Google Fonts,
nên máy cần có mạng. Dùng Microsoft Edge headless, vì script export_png.py của skill cần Playwright
mà máy này chưa cài.

Chạy:
    python export_png.py                  # xuất cả 7 hình
    python export_png.py fig_cell         # xuất một hình
"""
import os
import re
import struct
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "png")
EDGE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
# Trên Linux (Kali) không có Edge: dùng Chrome/Chromium headless, hoặc đặt biến BROWSER
if not os.path.exists(EDGE):
    import shutil
    EDGE = os.environ.get("BROWSER") or next(
        (p for p in (shutil.which(b) for b in ("google-chrome", "chromium", "chromium-browser", "microsoft-edge")) if p), EDGE)
FONTS = ('<link href="https://fonts.googleapis.com/css2?family=Geist:wght@400;500;600'
         '&family=Geist+Mono:wght@400;500;600&display=swap" rel="stylesheet">')


def export(name, tmpdir):
    src = os.path.join(HERE, name + ".html")
    html = open(src, encoding="utf-8").read()
    m = re.search(r"<svg\b.*?</svg>", html, re.S)
    if not m:
        raise SystemExit(f"{name}: không tìm thấy <svg>")
    page = ("<!DOCTYPE html><html><head><meta charset='utf-8'>" + FONTS +
            "<style>html,body{margin:0;padding:0;background:#f6f3fa}"
            "svg{display:block;width:1280px;height:720px}</style></head><body>" + m.group(0) + "</body></html>")
    tmp = os.path.join(tmpdir, name + ".html")
    open(tmp, "w", encoding="utf-8").write(page)
    out = os.path.join(OUT, name + ".png")
    subprocess.run([EDGE, "--headless=new", "--disable-gpu", "--hide-scrollbars",
                    "--force-device-scale-factor=2", "--window-size=1280,720",
                    "--virtual-time-budget=8000", "--screenshot=" + out,
                    "file:///" + tmp.replace("\\", "/").lstrip("/")], capture_output=True)
    with open(out, "rb") as f:
        w, h = struct.unpack(">II", f.read(24)[16:24])
    status = "OK" if (w, h) == (2560, 1440) else "SAI KÍCH THƯỚC"
    print(f"{status} {name}.png {w}x{h}")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    os.makedirs(OUT, exist_ok=True)
    names = sys.argv[1:] or sorted(f[:-5] for f in os.listdir(HERE) if f.startswith("fig_") and f.endswith(".html"))
    with tempfile.TemporaryDirectory() as tmpdir:
        for n in names:
            export(n, tmpdir)
