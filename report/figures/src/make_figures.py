"""Sinh các hình vẽ của báo cáo ở 2 dạng: SVG (để render PNG) và .drawio (để chỉnh sửa).

Chạy:  python make_figures.py  -> ghi ../<tên>.svg và ../<tên>.drawio
Sau đó render PNG bằng render_png.ps1 (Microsoft Edge headless).

Quy ước: canvas rộng 1600 px, chữ tối thiểu 24 px để đọc rõ khi trình chiếu.
"""
import html
import os

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
FONT = "Arial"

# Bảng màu mặc định của draw.io (fill, stroke) để file .drawio chỉnh sửa dễ
C = {
    "client": ("#DAE8FC", "#6C8EBF"),
    "guard": ("#D5E8D4", "#82B366"),
    "middle": ("#FFF2CC", "#D6B656"),
    "exit": ("#FFE6CC", "#D79B00"),
    "server": ("#F5F5F5", "#666666"),
    "adv": ("#F8CECC", "#B85450"),
    "dir": ("#E1D5E7", "#9673A6"),
    "white": ("#FFFFFF", "#333333"),
    "none": ("none", "none"),
}


class Fig:
    def __init__(self, name, w, h):
        self.name, self.w, self.h = name, w, h
        self.items = []  # (kind, dict)

    # ---------- primitives ----------
    def box(self, x, y, w, h, text, color="white", size=26, bold=False, rounded=True,
            dashed=False, valign="middle", align="center", sw=3):
        self.items.append(("box", dict(x=x, y=y, w=w, h=h, text=text, color=color, size=size,
                                       bold=bold, rounded=rounded, dashed=dashed,
                                       valign=valign, align=align, sw=sw)))

    def text(self, x, y, w, h, text, size=24, bold=False, align="center", color="#222222",
             valign="middle"):
        self.items.append(("text", dict(x=x, y=y, w=w, h=h, text=text, size=size, bold=bold,
                                        align=align, color=color, valign=valign)))

    def arrow(self, x1, y1, x2, y2, label="", size=22, dashed=False, color="#333333",
              both=False, sw=3, lx=0, ly=-18):
        self.items.append(("arrow", dict(x1=x1, y1=y1, x2=x2, y2=y2, label=label, size=size,
                                         dashed=dashed, color=color, both=both, sw=sw,
                                         lx=lx, ly=ly)))

    def line(self, x1, y1, x2, y2, dashed=True, color="#999999", sw=2):
        self.items.append(("line", dict(x1=x1, y1=y1, x2=x2, y2=y2, dashed=dashed,
                                        color=color, sw=sw)))

    # ---------- SVG ----------
    @staticmethod
    def _lines(t):
        return t.split("\n")

    def _svg_text(self, cx, top, h, lines, size, bold, align, color, valign, x_left, w):
        lh = size * 1.25
        total = lh * len(lines)
        if valign == "top":
            y0 = top + 12 + size
        else:
            y0 = top + (h - total) / 2 + size * 0.95
        if align == "left":
            x, anchor = x_left + 16, "start"
        else:
            x, anchor = cx, "middle"
        out = []
        for i, ln in enumerate(lines):
            b = bold
            if ln.startswith("**") and ln.endswith("**"):
                ln, b = ln[2:-2], True
            out.append(
                f'<text x="{x:.1f}" y="{y0 + i * lh:.1f}" font-family="{FONT}" font-size="{size}" '
                f'font-weight="{"bold" if b else "normal"}" fill="{color}" text-anchor="{anchor}">'
                f"{html.escape(ln)}</text>")
        return "\n".join(out)

    def svg(self):
        o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.w}" height="{self.h}" '
             f'viewBox="0 0 {self.w} {self.h}">',
             '<defs><marker id="a" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" '
             'markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" '
             'fill="context-stroke"/></marker></defs>',
             f'<rect width="{self.w}" height="{self.h}" fill="#FFFFFF"/>']
        for kind, d in self.items:
            if kind == "box":
                fill, stroke = C[d["color"]]
                rx = 18 if d["rounded"] else 0
                dash = ' stroke-dasharray="12 8"' if d["dashed"] else ""
                o.append(f'<rect x="{d["x"]}" y="{d["y"]}" width="{d["w"]}" height="{d["h"]}" '
                         f'rx="{rx}" fill="{fill}" stroke="{stroke}" stroke-width="{d["sw"]}"{dash}/>')
                o.append(self._svg_text(d["x"] + d["w"] / 2, d["y"], d["h"], self._lines(d["text"]),
                                        d["size"], d["bold"], d["align"], "#111111", d["valign"],
                                        d["x"], d["w"]))
            elif kind == "text":
                o.append(self._svg_text(d["x"] + d["w"] / 2, d["y"], d["h"], self._lines(d["text"]),
                                        d["size"], d["bold"], d["align"], d["color"], d["valign"],
                                        d["x"], d["w"]))
            elif kind in ("arrow", "line"):
                dash = ' stroke-dasharray="10 7"' if d["dashed"] else ""
                mk = ""
                if kind == "arrow":
                    mk = ' marker-end="url(#a)"' + (' marker-start="url(#a)"' if d["both"] else "")
                o.append(f'<line x1="{d["x1"]}" y1="{d["y1"]}" x2="{d["x2"]}" y2="{d["y2"]}" '
                         f'stroke="{d["color"]}" stroke-width="{d["sw"]}"{dash}{mk}/>')
                if kind == "arrow" and d["label"]:
                    mx = (d["x1"] + d["x2"]) / 2 + d["lx"]
                    my = (d["y1"] + d["y2"]) / 2 + d["ly"]
                    lines = self._lines(d["label"])
                    n = len(lines)
                    lh = d["size"] * 1.25
                    tw = max(len(s) for s in lines) * d["size"] * 0.56 + 16
                    o.append(f'<rect x="{mx - tw / 2:.1f}" y="{my - lh * n / 2 - 4:.1f}" '
                             f'width="{tw:.1f}" height="{lh * n + 8:.1f}" fill="#FFFFFF" '
                             f'fill-opacity="0.92"/>')
                    o.append(self._svg_text(mx, my - lh * n / 2, lh * n, lines, d["size"], False,
                                            "center", "#111111", "middle", 0, 0))
        o.append("</svg>")
        return "\n".join(o)

    # ---------- draw.io ----------
    def drawio(self):
        cells = ['<mxCell id="0"/>', '<mxCell id="1" parent="0"/>']
        n = 2

        def val(t):
            parts = []
            for ln in t.split("\n"):
                if ln.startswith("**") and ln.endswith("**"):
                    parts.append("<b>" + html.escape(ln[2:-2]) + "</b>")
                else:
                    parts.append(html.escape(ln))
            return html.escape("<br>".join(parts), quote=True)

        for kind, d in self.items:
            cid = f"c{n}"
            n += 1
            if kind == "box":
                fill, stroke = C[d["color"]]
                st = (f"rounded={1 if d['rounded'] else 0};whiteSpace=wrap;html=1;fillColor={fill};"
                      f"strokeColor={stroke};strokeWidth={d['sw']};fontSize={d['size']};"
                      f"fontFamily={FONT};verticalAlign={d['valign']};align={d['align']};"
                      f"fontStyle={1 if d['bold'] else 0};arcSize=12;"
                      + ("dashed=1;" if d["dashed"] else "") + ("spacingLeft=12;" if d["align"] == "left" else ""))
                cells.append(f'<mxCell id="{cid}" value="{val(d["text"])}" style="{st}" vertex="1" parent="1">'
                             f'<mxGeometry x="{d["x"]}" y="{d["y"]}" width="{d["w"]}" height="{d["h"]}" as="geometry"/></mxCell>')
            elif kind == "text":
                st = (f"text;html=1;whiteSpace=wrap;fontSize={d['size']};fontFamily={FONT};"
                      f"align={d['align']};verticalAlign={d['valign']};fontColor={d['color']};"
                      f"fontStyle={1 if d['bold'] else 0};")
                cells.append(f'<mxCell id="{cid}" value="{val(d["text"])}" style="{st}" vertex="1" parent="1">'
                             f'<mxGeometry x="{d["x"]}" y="{d["y"]}" width="{d["w"]}" height="{d["h"]}" as="geometry"/></mxCell>')
            else:
                arrow = kind == "arrow"
                st = (f"html=1;endArrow={'block' if arrow else 'none'};"
                      f"startArrow={'block' if arrow and d['both'] else 'none'};endFill=1;startFill=1;"
                      f"strokeColor={d['color']};strokeWidth={d['sw']};fontSize={d.get('size', 22)};"
                      f"fontFamily={FONT};" + ("dashed=1;" if d["dashed"] else "") + "labelBackgroundColor=#FFFFFF;")
                label = val(d.get("label", "")) if arrow else ""
                cells.append(f'<mxCell id="{cid}" value="{label}" style="{st}" edge="1" parent="1">'
                             f'<mxGeometry relative="1" as="geometry">'
                             f'<mxPoint x="{d["x1"]}" y="{d["y1"]}" as="sourcePoint"/>'
                             f'<mxPoint x="{d["x2"]}" y="{d["y2"]}" as="targetPoint"/>'
                             f'</mxGeometry></mxCell>')
        return ('<mxfile host="make_figures.py"><diagram name="' + self.name + '" id="' + self.name + '">'
                f'<mxGraphModel dx="{self.w}" dy="{self.h}" grid="1" gridSize="10" page="1" '
                f'pageWidth="{self.w}" pageHeight="{self.h}"><root>' + "".join(cells) +
                "</root></mxGraphModel></diagram></mxfile>")

    def save(self):
        with open(os.path.join(OUT, self.name + ".svg"), "w", encoding="utf-8") as f:
            f.write(self.svg())
        with open(os.path.join(OUT, self.name + ".drawio"), "w", encoding="utf-8") as f:
            f.write(self.drawio())
        print("saved", self.name)


# =====================================================================
# Hình 1: Circuit 3 chặng và "ai biết gì"
# =====================================================================
def fig_circuit():
    f = Fig("fig_circuit", 1600, 560)
    xs = [30, 350, 670, 990, 1310]
    names = [("Người dùng\n(Tor client)", "client"), ("Guard\n(relay vào)", "guard"),
             ("Middle\n(relay giữa)", "middle"), ("Exit\n(relay ra)", "exit"),
             ("Website\n(đích)", "server")]
    for x, (t, c) in zip(xs, names):
        f.box(x, 110, 260, 130, "**" + t.split("\n")[0] + "**\n" + t.split("\n")[1], c, size=28)
    labels = ["TLS", "TLS", "TLS", "TCP"]
    for i in range(4):
        f.arrow(xs[i] + 262, 175, xs[i + 1] - 2, 175, labels[i], size=22, both=True, ly=-38)
    knows = ["Biết toàn bộ\nđường đi", "Biết: IP người dùng\nKhông biết: đích", "Chỉ biết\nGuard và Exit",
             "Biết: đích\nKhông biết: IP\nngười dùng", "Chỉ thấy\nIP của Exit"]
    for x, t in zip(xs, knows):
        f.box(x, 290, 260, 140, t, "white", size=24, dashed=True)
    f.text(0, 30, 1600, 50, "Mỗi relay chỉ biết chặng liền trước và liền sau nó", size=28, bold=True)
    f.text(0, 460, 1600, 80, "Không relay đơn lẻ nào biết đồng thời \"ai\" (IP người dùng) và \"đi đâu\" (đích đến)",
           size=26, color="#B85450", bold=True)
    f.save()


# =====================================================================
# Hình 2: Mã hoá nhiều lớp (onion) và bóc lớp tại từng relay
# =====================================================================
def fig_onion_layers():
    f = Fig("fig_onion_layers", 1600, 620)
    cols = [(30, "Client gửi đi", 3), (420, "Sau khi qua Guard", 2), (810, "Sau khi qua Middle", 1),
            (1200, "Sau khi qua Exit", 0)]
    layer_col = [("guard", "Lớp K1 (Guard)"), ("middle", "Lớp K2 (Middle)"), ("exit", "Lớp K3 (Exit)")]
    for x, title, n in cols:
        f.text(x, 40, 370, 50, title, size=28, bold=True)
        top, left, w, h = 110, x, 370, 380
        k = 0
        for i in range(3 - n, 3):
            c, lab = layer_col[i]
            f.box(left + k * 28, top + k * 62, w - k * 56, h - k * 82, "", c, size=22, valign="top")
            f.text(left + k * 28, top + k * 62 + 4, w - k * 56, 48, lab, size=24, bold=True)
            k += 1
        f.box(left + k * 28, top + k * 62, w - k * 56, h - k * 82, "Dữ liệu\n(gói tin gốc)", "server",
              size=26, bold=True)
    f.arrow(402, 300, 418, 300, "", sw=4)
    f.arrow(792, 300, 808, 300, "", sw=4)
    f.arrow(1182, 300, 1198, 300, "", sw=4)
    f.text(0, 520, 1600, 80, "Client mã hoá 3 lớp (K3 → K2 → K1). Mỗi relay chỉ gỡ được đúng 1 lớp bằng khoá của mình.\n"
           "Chiều về làm ngược lại: mỗi relay thêm 1 lớp, client gỡ cả 3.", size=24)
    f.save()


# =====================================================================
# Hình 3: Kiến trúc tổng thể mạng Tor
# =====================================================================
def fig_architecture():
    f = Fig("fig_architecture", 1600, 900)
    # Directory authorities
    f.box(480, 30, 640, 170, "**Directory Authorities**\n8 máy chủ tin cậy (moria1, tor26, gabelmoo, ...)\n"
          "bỏ phiếu → consensus (danh bạ relay)", "dir", size=24)
    f.box(1230, 50, 340, 130, "**Bridge Authority**\n(Serge) – quản lý bridge,\nkhông công khai", "dir", size=22)
    # Relay network container
    f.box(380, 330, 840, 380, "", "white", dashed=True, rounded=True)
    f.text(380, 336, 840, 50, "Mạng relay công khai (~9 400 relay, 11/2026)", size=26, bold=True)
    f.box(430, 430, 220, 120, "**Guard**", "guard", size=28)
    f.box(690, 430, 220, 120, "**Middle**", "middle", size=28)
    f.box(950, 430, 220, 120, "**Exit**", "exit", size=28)
    f.text(400, 590, 800, 100, "Relay do tình nguyện viên vận hành; được gắn cờ\n(Guard, Exit, Fast, Stable, HSDir, ...) trong consensus",
           size=22)
    f.arrow(652, 490, 688, 490, "", sw=4)
    f.arrow(912, 490, 948, 490, "", sw=4)
    # descriptors up
    f.arrow(800, 328, 800, 204, "① Relay gửi\nserver descriptor", size=22, lx=150, ly=0)
    # client
    f.box(30, 430, 260, 130, "**Người dùng**\nTor Browser /\nTor client", "client", size=24)
    f.arrow(160, 428, 560, 205, "② Tải consensus\n(qua directory cache)", size=22, lx=-120, ly=-10)
    f.arrow(292, 490, 428, 490, "③", size=24)
    # website
    f.box(1340, 430, 230, 130, "**Website**\n(Internet)", "server", size=24)
    f.arrow(1172, 490, 1338, 490, "④", size=24)
    # bridge
    f.box(30, 700, 300, 150, "**Bridge**\nrelay không công khai\n+ pluggable transport\n(obfs4, Snowflake, ...)",
          "guard", size=22, dashed=True)
    f.arrow(160, 562, 160, 698, "Khi Tor bị chặn", size=22, dashed=True, lx=0, ly=0)
    f.arrow(332, 775, 520, 552, "", dashed=True)
    f.text(560, 750, 1010, 110, "① relay công bố thông tin  ② client tải danh bạ  ③ client dựng circuit 3 chặng\n"
           "④ Exit kết nối tới website thay cho người dùng", size=22, align="left")
    f.save()


# =====================================================================
# Hình 4: Dựng circuit kiểu "telescoping" (ntor + EXTEND2)
# =====================================================================
def fig_telescoping():
    f = Fig("fig_telescoping", 1600, 1080)
    xs = [140, 480, 800, 1120, 1450]
    names = [("Client", "client"), ("Guard (R1)", "guard"), ("Middle (R2)", "middle"),
             ("Exit (R3)", "exit"), ("Website", "server")]
    for x, (t, c) in zip(xs, names):
        f.box(x - 120, 20, 240, 80, "**" + t + "**", c, size=26)
        f.line(x, 100, x, 1050)

    def msg(y, a, b, label, dashed=False):
        f.arrow(xs[a] + (6 if b > a else -6), y, xs[b] + (-6 if b > a else 6), y, label, size=22,
                dashed=dashed, ly=-22)

    def note(y, i, t):
        f.box(xs[0] - 135, y - 28, 270, 56, t, "adv" if False else "white", size=22, bold=True)

    y = 170
    msg(y, 0, 1, "CREATE2 (ntor)")
    msg(y + 60, 1, 0, "CREATED2", dashed=True)
    note(y + 110, 0, "Có khoá K1")
    y = 380
    msg(y, 0, 1, "RELAY_EARLY{EXTEND2}")
    msg(y, 1, 2, "CREATE2")
    msg(y + 60, 2, 1, "CREATED2", dashed=True)
    msg(y + 60, 1, 0, "RELAY{EXTENDED2}", dashed=True)
    note(y + 110, 0, "Có khoá K2")
    y = 590
    f.arrow(xs[0] + 6, y, xs[2] - 6, y, "RELAY_EARLY{EXTEND2} (qua R1)", size=22, ly=-22)
    msg(y, 2, 3, "CREATE2")
    msg(y + 60, 3, 2, "CREATED2", dashed=True)
    f.arrow(xs[2] - 6, y + 60, xs[0] + 6, y + 60, "RELAY{EXTENDED2}", size=22, dashed=True, ly=-22)
    note(y + 110, 0, "Có khoá K3")
    y = 800
    f.arrow(xs[0] + 6, y, xs[3] - 6, y, "BEGIN (mã hoá 3 lớp K1, K2, K3)", size=22, ly=-22)
    msg(y + 20, 3, 4, "TCP connect")
    f.arrow(xs[3] - 6, y + 70, xs[0] + 6, y + 70, "CONNECTED", size=22, dashed=True, ly=-22)
    f.arrow(xs[0] + 6, y + 150, xs[4] - 6, y + 150, "DATA ⇄ DATA (dữ liệu ứng dụng)", size=22, both=True,
            ly=-22)
    f.text(0, 1010, 1600, 60, "Client mở rộng circuit từng chặng; mỗi chặng trao đổi khoá riêng bằng ntor (Curve25519 + SHA-256)",
           size=22, bold=True)
    f.save()


# =====================================================================
# Hình 5: Onion service v3 (introduction & rendezvous)
# =====================================================================
def fig_onion_service():
    f = Fig("fig_onion_service", 1600, 960)
    f.box(30, 330, 290, 150, "**Client**\n(biết địa chỉ .onion)", "client", size=24)
    f.box(1280, 330, 290, 150, "**Onion Service**\n(máy chủ ẩn)", "exit", size=24)
    f.box(540, 30, 400, 120, "**HSDir**\n(lưu descriptor đã ký)", "dir", size=24)
    f.box(1180, 30, 390, 120, "**Introduction Point**", "guard", size=24)
    f.box(620, 570, 360, 120, "**Rendezvous Point**\n(do client chọn)", "middle", size=24)
    big = 30
    f.arrow(1500, 328, 1500, 152, "1", size=big, lx=0, ly=0)                 # ESTABLISH_INTRO
    f.arrow(1300, 328, 942, 130, "2", size=big, lx=0, ly=0)                  # publish descriptor
    f.arrow(240, 328, 538, 130, "3", size=big, lx=0, ly=0)                   # fetch descriptor
    f.arrow(220, 482, 618, 600, "4", size=big, lx=0, ly=0)                   # ESTABLISH_RENDEZVOUS
    f.arrow(322, 360, 1178, 110, "5", size=big, dashed=True, lx=0, ly=0)     # INTRODUCE1
    f.arrow(1300, 152, 1300, 328, "6", size=big, dashed=True, lx=0, ly=0)    # INTRODUCE2
    f.arrow(1380, 482, 982, 610, "7", size=big, lx=0, ly=0)                  # RENDEZVOUS1
    f.arrow(618, 670, 120, 484, "8", size=big, dashed=True, lx=0, ly=0)      # RENDEZVOUS2
    f.box(30, 730, 1540, 210, "", "white")
    f.text(30, 740, 1540, 40, "Các bước (mọi mũi tên đều đi qua circuit Tor nhiều chặng)", size=24, bold=True)
    f.text(40, 790, 760, 220,
           "1. Service dựng circuit tới Intro Point (ESTABLISH_INTRO)\n"
           "2. Service công bố descriptor lên HSDir\n"
           "3. Client tải descriptor theo địa chỉ .onion\n"
           "4. Client chọn RP, gửi ESTABLISH_RENDEZVOUS", size=22, align="left", valign="top")
    f.text(800, 790, 760, 220,
           "5. Client gửi INTRODUCE1 (địa chỉ RP + cookie)\n"
           "6. Intro Point chuyển INTRODUCE2 tới Service\n"
           "7. Service dựng circuit tới RP, gửi RENDEZVOUS1\n"
           "8. RP nối 2 circuit, gửi RENDEZVOUS2 về Client", size=22, align="left", valign="top")
    f.save()


# =====================================================================
# Hình 6: Cấu trúc cell 514 byte
# =====================================================================
def fig_cell():
    f = Fig("fig_cell", 1600, 470)
    f.text(30, 20, 1540, 50, "Cell cố định (link protocol ≥ 4): 514 byte", size=28, bold=True, align="left")
    f.box(30, 80, 260, 100, "**CircID**\n4 byte", "client", size=24, rounded=False)
    f.box(290, 80, 220, 100, "**Command**\n1 byte", "dir", size=24, rounded=False)
    f.box(510, 80, 1060, 100, "**Body**\n509 byte", "server", size=24, rounded=False)
    f.text(30, 230, 1540, 50, "Body của RELAY cell (sau khi giải mã đúng lớp):", size=26, bold=True, align="left")
    parts = [("Relay\ncmd", "1", 150, "middle"), ("Recog-\nnized", "2", 160, "middle"), ("StreamID", "2", 180, "middle"),
             ("Digest", "4", 170, "middle"), ("Length", "2", 160, "middle"),
             ("Data", "≤ 498", 420, "exit"), ("Padding", "", 300, "white")]
    x = 30
    for name, size, w, c in parts:
        t = "**" + name.replace("\n", "**\n**") + "**" + ("\n" + size + " B" if size else "")
        f.box(x, 290, w, 130, t, c, size=22, rounded=False)
        x += w
    f.text(30, 425, 1540, 40, "Hình không theo tỉ lệ. Kích thước cố định giúp che giấu độ dài thật của dữ liệu.",
           size=22, align="left", color="#555555")
    f.save()


# =====================================================================
# Hình 7: Kiến trúc mô phỏng Shadow + tornettools
# =====================================================================
def fig_simulation():
    f = Fig("fig_simulation", 1600, 860)
    f.box(20, 20, 1560, 820, "", "white", dashed=False)
    f.text(40, 26, 900, 50, "Máy Kali Linux (24 GB RAM) – dual boot", size=26, bold=True, align="left")
    f.box(60, 90, 1480, 720, "", "client", dashed=True)
    f.text(80, 96, 900, 50, "Docker container: Ubuntu 24.04", size=26, bold=True, align="left")
    # inputs
    f.box(100, 170, 330, 200, "**Dữ liệu Tor Metrics**\nconsensus, server\ndescriptor, onionperf,\nuserstats, bandwidth",
          "dir", size=22)
    f.box(100, 420, 330, 150, "**tornettools**\nstage → generate\n(--network_scale,\n--load_scale)", "middle", size=22)
    f.arrow(265, 372, 265, 418, "")
    # shadow
    f.box(520, 170, 620, 420, "", "guard")
    f.text(520, 178, 620, 50, "Shadow (mô phỏng sự kiện rời rạc)", size=26, bold=True)
    f.box(550, 240, 270, 90, "tor relay\n(Guard/Middle/Exit)", "white", size=22)
    f.box(840, 240, 270, 90, "tor directory\nauthority", "white", size=22)
    f.box(550, 350, 270, 90, "tor client\n+ tgen (tạo tải)", "white", size=22)
    f.box(840, 350, 270, 90, "tgen server\n(máy đích)", "white", size=22)
    f.box(550, 460, 560, 90, "oniontrace: ghi sự kiện BW, CIRC, STREAM", "white", size=22)
    f.arrow(432, 495, 518, 420, "cấu hình\nmạng", size=20, lx=0, ly=-40)
    # outputs
    f.box(1220, 170, 290, 160, "**tornettools**\nparse → plot\n(biểu đồ PDF)", "middle", size=22)
    f.box(1220, 380, 290, 210, "**Script (d2)**\nchọn relay\n\"kẻ tấn công\",\nđếm circuit bị lộ", "adv", size=22)
    f.arrow(1142, 300, 1218, 250, "log", size=20)
    f.arrow(1142, 505, 1218, 485, "log CIRC", size=20, ly=-24)
    f.box(520, 640, 990, 140, "Kết quả: thời gian tải (TTFB, TTLB), thông lượng, tỉ lệ lỗi theo mức tải (a)\n"
          "+ tỉ lệ circuit có cả Guard và Exit thuộc kẻ tấn công (d2)", "white", size=22, align="left")
    f.arrow(1365, 592, 1365, 638, "")
    f.save()


if __name__ == "__main__":
    fig_circuit()
    fig_onion_layers()
    fig_architecture()
    fig_telescoping()
    fig_onion_service()
    fig_cell()
    fig_simulation()
