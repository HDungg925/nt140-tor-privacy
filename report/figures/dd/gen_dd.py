"""Sinh 6 sơ đồ diagram-design (fig_circuit ... fig_simulation) theo chuẩn fig_architecture.html. Chạy: python gen_dd.py [circuit ...]"""
import os, sys

OUT = os.path.dirname(os.path.abspath(__file__))
PAPER, INK, MUTED, ACCENT, LINK = "#f6f3fa", "#1f1530", "#5e4f77", "#9a5700", "#6a3d9a"
SANS = "'Geist', system-ui, sans-serif"
MONO = "'Geist Mono', ui-monospace, monospace"
CH = 10.9  # approx width of one Geist Mono char at 18px


HEAD = """<!DOCTYPE html>
<html lang="vi">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{title}</title>
  <link href="https://fonts.googleapis.com/css2?family=Instrument+Serif:ital@0;1&family=Geist:wght@400;500;600&family=Geist+Mono:wght@400;500;600&family=Noto+Serif:ital@0;1&display=swap" rel="stylesheet">
  <style>
    *, *::before, *::after {{ box-sizing: border-box; margin: 0; padding: 0; }}
    :root {{
      --color-paper:   #f6f3fa;   /* lavender-white (profile nt140-tor) */
      --color-ink:     #1f1530;   /* deep plum */
      --color-muted:   #5e4f77;   /* dusk violet */
      --color-accent:  #9a5700;   /* deep amber */
      --font-sans:     'Geist', system-ui, sans-serif;
      /* Instrument Serif has no Vietnamese subset: Noto Serif carries the diacritics */
      --font-serif:    'Noto Serif', 'Instrument Serif', serif;
      --font-mono:     'Geist Mono', ui-monospace, monospace;
    }}
    body {{
      font-family: var(--font-sans);
      background: var(--color-paper);
      color: var(--color-ink);
      min-height: 100vh;
      display: flex;
      align-items: center;
      justify-content: center;
      padding: 3rem 2rem;
    }}
    .frame {{ max-width: 1320px; width: 100%; }}
    .diagram-container {{ width: 100%; overflow-x: auto; }}
    .eyebrow {{
      font-family: var(--font-mono);
      font-size: 0.66rem;
      font-weight: 500;
      letter-spacing: 0.18em;
      text-transform: uppercase;
      color: var(--color-muted);
      margin-bottom: 0.5rem;
    }}
    h1 {{
      font-family: var(--font-serif);
      font-size: clamp(1.5rem, 2.4vw + 0.75rem, 2rem);
      font-weight: 400;
      letter-spacing: -0.02em;
      line-height: 1.15;
      color: var(--color-ink);
      margin-bottom: 1.5rem;
    }}
    svg {{ width: 100%; min-width: 1280px; display: block; }}
    @media print {{
      .diagram-container {{ overflow-x: visible; }}
      svg {{ min-width: 0; }}
    }}
  </style>
</head>
<body>
  <div class="frame">
    <p class="eyebrow">{eyebrow} · NT140 nhóm 6 · bản cho máy chiếu</p>
    <h1>{title}</h1>

    <!-- Projector variant, same conventions as fig_architecture.html (docs/VAN_DE_BAN_GIUA_KY.md, C6):
         names 24, sublabels/arrow labels 18, zone labels 22/600, legend 20; strokes 1.6-2.4; no type tags. -->
    <div class="diagram-container">
      <svg viewBox="0 0 1280 720" xmlns="http://www.w3.org/2000/svg" role="img" aria-labelledby="{slug}-title {slug}-desc">
        <title id="{slug}-title">{title}</title>
        <desc id="{slug}-desc">{desc}</desc>
        <defs>
          <marker id="arrow" markerWidth="8" markerHeight="6" refX="7" refY="3" orient="auto"><polygon points="0 0, 8 3, 0 6" fill="#5e4f77"/></marker>
          <marker id="arrow-accent" markerWidth="8" markerHeight="6" refX="7" refY="3" orient="auto"><polygon points="0 0, 8 3, 0 6" fill="#9a5700"/></marker>
          <marker id="arrow-link" markerWidth="8" markerHeight="6" refX="7" refY="3" orient="auto"><polygon points="0 0, 8 3, 0 6" fill="#6a3d9a"/></marker>
          <marker id="arrow-ink" markerWidth="8" markerHeight="6" refX="7" refY="3" orient="auto"><polygon points="0 0, 8 3, 0 6" fill="#1f1530"/></marker>
        </defs>

        <rect width="100%" height="100%" fill="#f6f3fa"/>
"""

TAIL = """      </svg>
    </div>
  </div>
</body>
</html>
"""

MARK = {MUTED: "arrow", ACCENT: "arrow-accent", LINK: "arrow-link", INK: "arrow-ink"}


class D:
    def __init__(self, slug, title, eyebrow, desc):
        self.slug, self.title, self.eyebrow, self.desc = slug, title, eyebrow, desc
        self.o = []

    def c(self, s):
        self.o.append(f"\n        <!-- {s} -->")

    def raw(self, s):
        self.o.append("        " + s)

    # --- primitives ---
    def zone(self, x, y, w, h, label=None, lx=None, lw=None, dash=False, strength=0.28, fill=0.04):
        d = ' stroke-dasharray="6,4"' if dash else ""
        self.raw(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="rgba(31,21,48,{fill})" '
                 f'stroke="rgba(31,21,48,{strength})" stroke-width="1.2"{d}/>')
        if label:
            lx = x + 12 if lx is None else lx
            lw = lw or int(len(label) * 12.4 + 24)
            lw = (lw + 3) // 4 * 4
            self.raw(f'<rect x="{lx}" y="{y - 16}" width="{lw}" height="32" rx="2" fill="{PAPER}"/>')
            self.raw(f'<text x="{lx + lw / 2:g}" y="{y + 8}" fill="{MUTED}" font-size="22" font-weight="600" '
                     f'font-family="{SANS}" text-anchor="middle">{label}</text>')

    def line(self, x1, y1, x2, y2, color=MUTED, sw=2, dash=False, marker=True):
        d = ' stroke-dasharray="6,4"' if dash else ""
        m = f' marker-end="url(#{MARK[color]})"' if marker else ""
        self.raw(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{color}" stroke-width="{sw}"{d}{m}/>')

    def path(self, d_, color=MUTED, sw=2, dash=False):
        d = ' stroke-dasharray="6,4"' if dash else ""
        self.raw(f'<path d="{d_}" fill="none" stroke="{color}" stroke-width="{sw}"{d} marker-end="url(#{MARK[color]})"/>')

    def label(self, cx, base, text, color=MUTED, w=None):
        """Arrow label: mask rect 24 high, text baseline at base (mask y = base-18)."""
        w = w or int(len(text) * CH + 16)
        w = (w + 3) // 4 * 4
        self.raw(f'<rect x="{cx - w / 2:g}" y="{base - 18}" width="{w}" height="24" rx="2" fill="{PAPER}"/>')
        self.raw(f'<text x="{cx:g}" y="{base}" fill="{color}" font-size="18" font-family="{MONO}" '
                 f'text-anchor="middle">{text}</text>')

    def badge(self, cx, cy, n, color=INK):
        tf = "#ffffff" if color == ACCENT else PAPER
        self.raw(f'<circle cx="{cx}" cy="{cy}" r="14" fill="{color}"/>')
        self.raw(f'<text x="{cx}" y="{cy + 6}" fill="{tf}" font-size="16" font-weight="600" font-family="{SANS}" '
                 f'text-anchor="middle">{n}</text>')

    def node(self, x, y, w, h, name, sub=None, kind="backend", ny=None):
        fills = {
            "backend": ("#ffffff", INK, ""),
            "input": ("rgba(94,79,119,0.14)", MUTED, ""),
            "store": ("rgba(31,21,48,0.07)", MUTED, ""),
            "external": ("rgba(31,21,48,0.05)", "rgba(31,21,48,0.50)", ""),
            "focal": ("rgba(154,87,0,0.08)", ACCENT, ""),
            "optional": ("rgba(31,21,48,0.03)", MUTED, ' stroke-dasharray="6,4"'),
        }
        f, s, d = fills[kind]
        self.raw(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="{PAPER}"/>')
        self.raw(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="{f}" stroke="{s}" stroke-width="1.6"{d}/>')
        cx = x + w / 2
        if ny is None:
            ny = y + h / 2 - 4 if sub else y + h / 2 + 8
        self.raw(f'<text x="{cx:g}" y="{ny:g}" fill="{INK}" font-size="24" font-weight="600" font-family="{SANS}" '
                 f'text-anchor="middle">{name}</text>')
        if sub:
            self.raw(f'<text x="{cx:g}" y="{ny + 30:g}" fill="{INK}" font-size="18" font-family="{MONO}" '
                     f'text-anchor="middle">{sub}</text>')

    def text(self, x, y, s, size=20, color=INK, weight=None, anchor="start", font=SANS):
        w = f' font-weight="{weight}"' if weight else ""
        self.raw(f'<text x="{x:g}" y="{y:g}" fill="{color}" font-size="{size}"{w} font-family="{font}" '
                 f'text-anchor="{anchor}">{s}</text>')

    def legend_rule(self, y=620):
        self.raw(f'<line x1="40" y1="{y}" x2="1240" y2="{y}" stroke="rgba(31,21,48,0.20)" stroke-width="1"/>')

    def legend_arrow(self, x, y, s, color=MUTED, dash=False, sw=2):
        self.line(x, y - 7, x + 36, y - 7, color, sw, dash)
        self.text(x + 48, y, s)

    def save(self):
        html = HEAD.format(title=self.title, eyebrow=self.eyebrow, slug=self.slug, desc=self.desc)
        html += "\n".join(self.o) + "\n" + TAIL
        with open(os.path.join(OUT, self.slug + ".html"), "w", encoding="utf-8", newline="\n") as f:
            f.write(html)
        print("wrote", self.slug)


# ======================================================================
# 1. Ai biết gì trong một circuit
# ======================================================================
def fig_circuit():
    d = D("fig_circuit", "Ai biết gì trong một circuit", "Architecture",
          "Người dùng đi qua Guard, Middle, Exit tới website; Guard biết IP người dùng, Exit biết đích đến, "
          "không relay nào biết cả hai.")
    xs = [40, 292, 544, 796, 1048]
    W = 192
    top, nh = 64, 104
    d.c("Zone: public relay network")
    d.zone(272, 40, 736, 512, "Circuit 3 chặng", lx=284, lw=200)
    d.c("Arrows (behind boxes): circuit = accent, Exit -> website = link")
    y = top + nh // 2
    for i in range(3):
        d.line(xs[i] + W, y, xs[i + 1] - 12, y, ACCENT, 2.4)
    d.line(xs[3] + W, y, xs[4] - 12, y, LINK, 2)
    d.c("Arrow labels: channel type, above the stroke")
    for i, t in enumerate(["TLS", "TLS", "TLS"]):
        d.label(xs[i] + W + 30, y - 12, t)
    d.label(xs[3] + W + 30, y - 12, "TCP", LINK)

    d.c("Nodes: name row")
    names = [("Người dùng", "Tor Browser", "input"), ("Guard", "chặng vào", "backend"),
             ("Middle", "chặng giữa", "backend"), ("Exit", "chặng ra", "backend"),
             ("Website", "máy đích", "external")]
    for x, (n, s, k) in zip(xs, names):
        d.node(x, top, W, nh, n, s, k)

    d.c("Knowledge cards: BIẾT / KHÔNG BIẾT under each party")
    knows = [["cả đường đi"], ["IP người dùng"], ["Guard và Exit"], ["đích đến"], ["IP của Exit"]]
    nots = [["—"], ["đích đến"], ["người dùng,", "đích đến"], ["IP người dùng"], ["IP người dùng"]]
    focal = {1: "“AI”", 3: "“ĐI ĐÂU”"}
    ky, kh = 216, 152
    for i, x in enumerate(xs):
        kind = "focal" if i in focal else ("external" if i == 4 else ("input" if i == 0 else "backend"))
        f, s = {"focal": ("rgba(154,87,0,0.08)", ACCENT), "backend": ("#ffffff", "rgba(31,21,48,0.50)"),
                "input": ("rgba(94,79,119,0.08)", MUTED), "external": ("rgba(31,21,48,0.03)", "rgba(31,21,48,0.50)")}[kind]
        sw = 2.4 if i in focal else 1.6
        d.raw(f'<rect x="{x}" y="{ky}" width="{W}" height="{kh}" rx="6" fill="{PAPER}"/>')
        d.raw(f'<rect x="{x}" y="{ky}" width="{W}" height="{kh}" rx="6" fill="{f}" stroke="{s}" stroke-width="{sw}"/>')
        cx = x + W / 2
        d.text(cx, ky + 32, "BIẾT", 18, MUTED, None, "middle", MONO)
        for j, t in enumerate(knows[i]):
            col = ACCENT if i in focal else INK
            d.text(cx, ky + 66 + j * 26, t, 20, col, 600 if i in focal else None, "middle")
        if i in focal:
            d.text(cx, ky + 96, focal[i], 18, ACCENT, 600, "middle", MONO)
        # nothing else in the card: the "không biết" part goes in a second card
    ky2, kh2 = 392, 136
    for i, x in enumerate(xs):
        d.raw(f'<rect x="{x}" y="{ky2}" width="{W}" height="{kh2}" rx="6" fill="{PAPER}"/>')
        d.raw(f'<rect x="{x}" y="{ky2}" width="{W}" height="{kh2}" rx="6" fill="rgba(31,21,48,0.03)" '
              f'stroke="rgba(31,21,48,0.50)" stroke-width="1.6" stroke-dasharray="6,4"/>')
        cx = x + W / 2
        d.text(cx, ky2 + 32, "KHÔNG BIẾT", 18, MUTED, None, "middle", MONO)
        lines = nots[i]
        y0 = ky2 + 70 if len(lines) == 1 else ky2 + 66
        for j, t in enumerate(lines):
            d.text(cx, y0 + j * 26, t, 20, INK, None, "middle")

    d.c("Takeaway + legend strip")
    d.text(640, 588, "Không relay nào biết cả “ai” (IP người dùng) lẫn “đi đâu” (đích đến)", 24, INK, 600, "middle")
    d.legend_rule(620)
    d.legend_arrow(40, 664, "Circuit 3 chặng", ACCENT, sw=2.4)
    d.legend_arrow(308, 664, "Ra Internet", LINK)
    d.raw(f'<rect x="528" y="644" width="36" height="24" rx="4" fill="rgba(154,87,0,0.08)" stroke="{ACCENT}" stroke-width="2.4"/>')
    d.text(576, 664, "Mảnh thông tin bị tách")
    d.raw(f'<rect x="868" y="644" width="36" height="24" rx="4" fill="rgba(31,21,48,0.03)" stroke="rgba(31,21,48,0.50)" stroke-width="1.6" stroke-dasharray="6,4"/>')
    d.text(916, 664, "Thông tin bị giấu")
    d.save()


# ======================================================================
# 2. Mã hoá nhiều lớp
# ======================================================================
def fig_onion_layers():
    d = D("fig_onion_layers", "Mã hoá nhiều lớp và gỡ lớp tại từng relay", "Nested",
          "Client bọc dữ liệu bằng ba lớp K1, K2, K3; Guard gỡ lớp K1, Middle gỡ lớp K2, Exit gỡ lớp K3 "
          "và chuyển dữ liệu gốc tới website.")
    rows = [("Client gửi đi", 3), ("Sau Guard", 2), ("Sau Middle", 1), ("Sau Exit", 0)]
    RY = [48, 184, 320, 456]
    RH = 88
    # data box fixed on the right, layers extend to the left
    DX, DW = 872, 200
    layer = {  # k -> (left x, inset, stroke, fill, label)
        1: (360, 0, INK, "#ffffff"),
        2: (528, 0, INK, "rgba(94,79,119,0.10)"),
        3: (696, 0, INK, "rgba(94,79,119,0.20)"),
    }
    names = {1: ("Lớp K1", "Guard"), 2: ("Lớp K2", "Middle"), 3: ("Lớp K3", "Exit")}
    d.c("Peel arrows (behind boxes): left column, one per relay")
    peel = ["Guard gỡ lớp K1", "Middle gỡ lớp K2", "Exit gỡ lớp K3"]
    AX = 92
    for i in range(3):
        y1, y2 = RY[i] + RH, RY[i + 1]
        d.line(AX, y1 + 4, AX, y2 - 4, ACCENT, 2.4)
    d.c("Peel labels: right of the vertical stroke, 10px gap")
    for i, t in enumerate(peel):
        ym = (RY[i] + RH + RY[i + 1]) / 2
        w = int(len(t) * 11.6 + 16)
        w = (w + 3) // 4 * 4
        d.raw(f'<rect x="{AX + 10}" y="{ym - 12:g}" width="{w}" height="24" rx="2" fill="{PAPER}"/>')
        d.raw(f'<text x="{AX + 10 + w / 2:g}" y="{ym + 6:g}" fill="{ACCENT}" font-size="20" font-weight="600" '
              f'font-family="{SANS}" text-anchor="middle">{t}</text>')

    d.c("Rows: nested layers, outermost first")
    for r, (title, n) in enumerate(rows):
        y = RY[r]
        d.text(40, y + RH / 2 + 8, title, 24, INK, 600)
        outer = 3 - n + 1  # first layer index present
        depth = 0
        right = DX + DW + 16 * n
        for k in range(outer, 4):
            lx = layer[k][0]
            ins = depth * 8
            rr = DX + DW + 16 * (3 - k + 1)
            d.raw(f'<rect x="{lx}" y="{y + ins}" width="{rr - lx}" height="{RH - 2 * ins}" rx="6" fill="{PAPER}"/>')
            d.raw(f'<rect x="{lx}" y="{y + ins}" width="{rr - lx}" height="{RH - 2 * ins}" rx="6" '
                  f'fill="{layer[k][3]}" stroke="{INK}" stroke-width="1.6"/>')
            nm, who = names[k]
            d.text(lx + 84, y + RH / 2 - 2, nm, 22, INK, 600, "middle")
            d.text(lx + 84, y + RH / 2 + 22, who, 18, INK, None, "middle", MONO)
            depth += 1
        ins = depth * 8
        kind_fill = "rgba(154,87,0,0.08)" if n == 0 else "rgba(31,21,48,0.07)"
        kind_stroke = ACCENT if n == 0 else MUTED
        d.raw(f'<rect x="{DX}" y="{y + ins}" width="{DW}" height="{RH - 2 * ins}" rx="6" fill="{PAPER}"/>')
        d.raw(f'<rect x="{DX}" y="{y + ins}" width="{DW}" height="{RH - 2 * ins}" rx="6" fill="{kind_fill}" '
              f'stroke="{kind_stroke}" stroke-width="{2.4 if n == 0 else 1.6}"/>')
        d.text(DX + DW / 2, y + RH / 2 + 8, "Dữ liệu gốc", 24, INK, 600, "middle")
    d.c("Website hand-off for the last row")
    d.line(DX + DW + 4, RY[3] + RH / 2, 1144, RY[3] + RH / 2, LINK, 2)
    d.node(1156, RY[3] + 12, 84, 64, "Web", None, "external", ny=RY[3] + RH / 2 + 8)

    d.c("Key note + legend strip")
    d.legend_rule(584)
    d.text(40, 622, "K1, K2, K3: khoá chung riêng giữa client và Guard, Middle, Exit (tạo bằng bắt tay ntor).", 20)
    d.text(40, 656, "Client bọc theo thứ tự K3 → K2 → K1. Chiều về: mỗi relay thêm 1 lớp, client gỡ cả 3.", 20)
    d.line(40, 685, 76, 685, ACCENT, 2.4)
    d.text(88, 692, "Relay gỡ 1 lớp bằng khoá của mình", 20)
    d.line(520, 685, 556, 685, LINK, 2)
    d.text(568, 692, "Exit gửi dữ liệu gốc ra Internet", 20)
    d.save()


# ======================================================================
# 3. Cell 514 byte
# ======================================================================
def fig_cell():
    d = D("fig_cell", "Cấu trúc cell 514 byte và body của relay cell", "Layer stack",
          "Cell cố định gồm CircID 4 byte, Command 1 byte, Body 509 byte; body của relay cell gồm "
          "Relay cmd, Recognized, StreamID, Digest, Length, Data tối đa 498 byte và Padding.")

    def field(x, y, w, h, name, size, kind="plain", sub2=None):
        f, s, sw = {"plain": ("#ffffff", INK, 1.6), "head": ("rgba(31,21,48,0.07)", INK, 1.6),
                    "focal": ("rgba(154,87,0,0.08)", ACCENT, 2.4), "pad": ("rgba(31,21,48,0.03)", MUTED, 1.6)}[kind]
        d.raw(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{PAPER}"/>')
        dash = ' stroke-dasharray="6,4"' if kind == "pad" else ""
        d.raw(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{f}" stroke="{s}" stroke-width="{sw}"{dash}/>')
        cx = x + w / 2
        d.text(cx, y + h / 2 - 4, name, 24, INK, 600, "middle")
        d.text(cx, y + h / 2 + 26, size, 18, INK, None, "middle", MONO)

    d.c("Zone labels")
    d.text(40, 64, "Cell cố định (link protocol ≥ 4): 514 byte", 22, MUTED, 600)
    d.c("Arrow: Body expands into the relay-cell body (behind boxes)")
    d.line(840, 188, 840, 296, MUTED, 2)
    d.label(840 + 10 + 150, 248, "KHI LÀ RELAY CELL", MUTED)  # placeholder, re-positioned below
    d.o.pop(); d.o.pop()
    w = int(len("KHI LÀ RELAY CELL") * CH + 16); w = (w + 3) // 4 * 4
    d.raw(f'<rect x="852" y="230" width="{w}" height="24" rx="2" fill="{PAPER}"/>')
    d.raw(f'<text x="{852 + w / 2:g}" y="248" fill="{MUTED}" font-size="18" font-family="{MONO}" text-anchor="middle">KHI LÀ RELAY CELL</text>')

    d.c("Cell header + body")
    field(40, 84, 200, 104, "CircID", "4 byte", "head")
    field(240, 84, 200, 104, "Command", "1 byte", "head")
    field(440, 84, 800, 104, "Body", "509 byte")

    d.c("Relay-cell body")
    d.text(40, 336, "Body của relay cell (sau khi gỡ đúng lớp): 509 byte", 22, MUTED, 600)
    parts = [("Relay cmd", "1 byte", 152, "head"), ("Recognized", "2 byte", 160, "head"),
             ("StreamID", "2 byte", 140, "head"), ("Digest", "4 byte", 120, "head"),
             ("Length", "2 byte", 120, "head"), ("Data", "≤ 498 byte", 324, "focal"),
             ("Padding", "phần còn lại", 184, "pad")]
    x = 40
    xs = []
    for n, s, w_, k in parts:
        field(x, 356, w_, 104, n, s, k)
        xs.append((x, w_))
        x += w_
    d.c("Bracket: 11-byte header")
    hx2 = xs[4][0] + xs[4][1]
    d.raw(f'<path d="M 40,476 V 488 H {hx2} V 476" fill="none" stroke="{MUTED}" stroke-width="2"/>')
    d.text((40 + hx2) / 2, 516, "tiêu đề relay: 11 byte", 18, INK, None, "middle", MONO)
    d.raw(f'<path d="M {xs[6][0]},476 V 488 H 1240 V 476" fill="none" stroke="{MUTED}" stroke-width="2"/>')
    d.text(xs[6][0] + xs[6][1] / 2, 516, "509 − 11 − Length", 18, INK, None, "middle", MONO)

    d.c("Legend strip")
    d.legend_rule(584)
    d.text(40, 622, "Hình không theo tỉ lệ. Mọi cell dài bằng nhau nên kẻ quan sát không suy ra được độ dài thật của dữ liệu.", 20)
    d.raw(f'<rect x="40" y="644" width="36" height="24" fill="rgba(31,21,48,0.07)" stroke="{INK}" stroke-width="1.6"/>')
    d.text(88, 664, "Trường tiêu đề")
    d.raw(f'<rect x="300" y="644" width="36" height="24" fill="rgba(154,87,0,0.08)" stroke="{ACCENT}" stroke-width="2.4"/>')
    d.text(348, 664, "Dữ liệu ứng dụng")
    d.raw(f'<rect x="580" y="644" width="36" height="24" fill="rgba(31,21,48,0.03)" stroke="{MUTED}" stroke-width="1.6" stroke-dasharray="6,4"/>')
    d.text(628, 664, "Đệm cho đủ 509 byte")
    d.save()


# ======================================================================
# 4. Dựng circuit với ntor (sequence, 3 bước + mở stream)
# ======================================================================
def fig_telescoping():
    d = D("fig_telescoping", "Dựng circuit từng chặng với ntor", "Sequence",
          "Client nối Guard bằng CREATE2/CREATED2, mở rộng tới Middle rồi Exit bằng EXTEND2/EXTENDED2, "
          "sau đó mở stream bằng BEGIN và gửi DATA.")
    L = {"C": 336, "G": 584, "M": 832, "E": 1080}
    TOP, BOT = 140, 600
    d.c("Lifelines")
    for k, x in L.items():
        d.raw(f'<line x1="{x}" y1="{TOP}" x2="{x}" y2="{BOT}" stroke="rgba(31,21,48,0.32)" stroke-width="1.6" stroke-dasharray="3,3"/>')
    d.c("Step bands")
    bands = [(152, 252), (264, 364), (376, 476), (488, 588)]
    for (a, b) in bands:
        d.raw(f'<rect x="40" y="{a}" width="1200" height="{b - a}" rx="6" fill="rgba(31,21,48,0.03)" stroke="rgba(31,21,48,0.16)" stroke-width="1"/>')
    d.c("Messages (behind actor boxes; return = dashed)")

    def msg(a, b, y, text, color=MUTED, dash=False, lab_between=None, sw=2):
        x1, x2 = L[a], L[b]
        sgn = 1 if x2 > x1 else -1
        d.line(x1 + 4 * sgn, y, x2 - 6 * sgn, y, color, sw, dash)
        if lab_between:
            p, q = lab_between
            cx = (L[p] + L[q]) / 2
        else:
            cx = (x1 + x2) / 2
        d.label(cx, y - 12, text, color)

    # step 1
    msg("C", "G", 192, "CREATE2")
    msg("G", "C", 236, "CREATED2", dash=True)
    # step 2
    msg("C", "G", 304, "EXTEND2")
    msg("G", "M", 304, "CREATE2")
    msg("M", "G", 348, "CREATED2", dash=True)
    msg("G", "C", 348, "EXTENDED2", dash=True)
    # step 3
    msg("C", "M", 416, "EXTEND2", lab_between=("C", "G"))
    msg("M", "E", 416, "CREATE2")
    msg("E", "M", 460, "CREATED2", dash=True)
    msg("M", "C", 460, "EXTENDED2", dash=True, lab_between=("C", "G"))
    # step 4
    msg("C", "E", 528, "BEGIN", lab_between=("M", "E"))
    msg("C", "E", 572, "DATA", ACCENT, lab_between=("M", "E"), sw=2.4)
    d.c("Pass-through dots where a message crosses an intermediate relay")
    for (x, y) in [(L["G"], 416), (L["G"], 460), (L["G"], 528), (L["M"], 528), (L["G"], 572), (L["M"], 572)]:
        d.raw(f'<circle cx="{x}" cy="{y}" r="4" fill="{PAPER}" stroke="{MUTED}" stroke-width="1.6"/>')

    d.c("Actors")
    for k, (n, s, kind) in {"C": ("Client", "Tor Browser", "input"), "G": ("Guard", "relay 1", "backend"),
                            "M": ("Middle", "relay 2", "backend"), "E": ("Exit", "relay 3", "backend")}.items():
        d.node(L[k] - 96, 36, 192, 96, n, s, kind)

    d.c("Step labels (left column) with badges")
    steps = [("Nối Guard", "→ có K1"), ("Tới Middle", "→ có K2"), ("Tới Exit", "→ có K3"), ("Mở stream", "qua 3 lớp")]
    for i, ((a, b), (t1, t2)) in enumerate(zip(bands, steps)):
        cy = (a + b) / 2
        d.badge(72, cy - 10, i + 1, ACCENT if i == 3 else INK)
        d.text(98, cy - 4, t1, 22, INK, 600)
        d.text(98, cy + 24, t2, 18, INK, None, "start", MONO)

    d.c("Legend strip")
    d.legend_rule(620)
    d.legend_arrow(40, 664, "Lệnh gửi đi")
    d.legend_arrow(268, 664, "Trả lời", dash=True)
    d.raw(f'<circle cx="474" cy="657" r="4" fill="{PAPER}" stroke="{MUTED}" stroke-width="1.6"/>')
    d.text(488, 664, "Chỉ chuyển tiếp")
    d.text(700, 664, "EXTEND2 luôn nằm trong cell RELAY_EARLY", 20)
    d.save()


# ======================================================================
# 5. Onion service v3
# ======================================================================
def fig_onion_service():
    d = D("fig_onion_service", "Kết nối tới onion service v3", "Architecture",
          "Service lập introduction point và công bố descriptor lên HSDir; client tải descriptor, lập "
          "rendezvous point, gửi INTRODUCE1; service nối tới rendezvous point và hai circuit được ghép lại.")
    P1, P2, P3 = INK, LINK, ACCENT  # Chuẩn bị, Tìm, Hẹn gặp
    # nodes
    C = (40, 284, 216, 112)
    S = (1024, 284, 216, 112)
    H = (532, 56, 216, 104)
    I = (532, 284, 216, 112)
    R = (532, 496, 216, 104)
    d.c("Arrows (behind boxes); colour = phase")
    # 1 ESTABLISH_INTRO: S -> I, y=312
    d.line(1024, 312, 748 + 12, 312, P1, 2.4)
    # 6 INTRODUCE2: I -> S, y=368
    d.line(748, 368, 1024 - 12, 368, P3, 2.4)
    # 5 INTRODUCE1: C -> I, y=340
    d.line(256, 340, 532 - 12, 340, P3, 2.4)
    # 2 publish descriptor: S top -> H right
    d.path("M 1132,284 V 116 Q 1132,108 1124,108 H 760", P1, 2.4)
    # 3 fetch descriptor: H left -> C top
    d.path("M 532,108 H 156 Q 148,108 148,116 V 272", P2, 2.4)
    # 4 ESTABLISH_RENDEZVOUS: C bottom -> R left (outer)
    d.path("M 92,396 V 572 Q 92,580 100,580 H 520", P3, 2.4)
    # 8 RENDEZVOUS2: R left -> C bottom (inner)
    d.path("M 532,524 H 212 Q 204,524 204,516 V 408", P3, 2.4)
    # 7 RENDEZVOUS1: S bottom -> R right
    d.path("M 1132,396 V 540 Q 1132,548 1124,548 H 760", P3, 2.4)

    d.c("Arrow labels + step badges (badge left of label)")

    def lab(cx, base, text, n, color):
        w = int(len(text) * CH + 16); w = (w + 3) // 4 * 4
        d.label(cx, base, text, color)
        d.badge(cx - w / 2 - 20, base - 6, n, color)

    lab(902, 300, "ESTABLISH_INTRO", 1, P1)
    lab(940, 96, "DESCRIPTOR", 2, P1)
    lab(352, 96, "DESCRIPTOR", 3, P2)
    lab(330, 612, "ESTABLISH_RENDEZVOUS", 4, P3)
    lab(400, 328, "INTRODUCE1", 5, P3)
    lab(900, 398, "INTRODUCE2", 6, P3)
    lab(936, 536, "RENDEZVOUS1", 7, P3)
    lab(380, 512, "RENDEZVOUS2", 8, P3)

    d.c("Nodes")
    d.node(*C, "Client", "biết địa chỉ .onion", "input")
    d.node(*S, "Onion service", "máy chủ ẩn", "input")
    d.node(*H, "HSDir", "lưu descriptor", "store")
    d.node(*I, "Intro Point", "điểm giới thiệu", "backend")
    d.node(*R, "Rendezvous", "điểm hẹn", "focal")

    d.c("Legend strip")
    d.legend_rule(636)
    d.legend_arrow(40, 680, "Chuẩn bị (1–2)", P1, sw=2.4)
    d.legend_arrow(300, 680, "Tìm (3)", P2, sw=2.4)
    d.legend_arrow(484, 680, "Hẹn gặp (4–8)", P3, sw=2.4)
    d.text(760, 680, "Mọi mũi tên đều đi qua circuit Tor", 20)
    d.save()


# ======================================================================
# 6. Môi trường mô phỏng
# ======================================================================
def fig_simulation():
    d = D("fig_simulation", "Môi trường mô phỏng của nhóm", "Architecture",
          "Dữ liệu Tor Metrics được tornettools stage và generate thành cấu hình; Shadow chạy tor, tgen, "
          "oniontrace trong Docker Ubuntu 24.04 trên Kali; log được tornettools parse/plot và script (d2, g) phân tích.")
    d.c("Zones: Kali host > Docker container")
    d.zone(260, 40, 980, 536, "Máy Kali Linux", lw=196)
    d.zone(284, 100, 932, 452, "Docker · Ubuntu 24.04", lw=268, dash=True, strength=0.40, fill=0.03)
    # columns
    c1, c2, c3 = (316, 264), (628, 264), (940, 244)
    r1, r2 = (148, 112), (348, 112)
    d.c("Arrows (behind boxes)")
    y1 = r1[0] + 56
    d.line(212, y1, c1[0] - 12, y1, LINK, 2)               # data -> tornettools (download)
    d.line(c1[0] + c1[1], y1, c2[0] - 12, y1, MUTED, 2)    # config -> Shadow
    d.line(c2[0] + c2[1], y1, c3[0] - 12, y1, ACCENT, 2.4)  # Shadow -> log
    # log -> d2 (straight down) and log -> parse/plot (elbow)
    d.line(1144, r1[0] + r1[1], 1144, r2[0] - 12, MUTED, 2)
    d.path(f"M 980,{r1[0] + r1[1]} V 296 Q 980,304 972,304 H 768 Q 760,304 760,312 V {r2[0] - 12}", MUTED, 2)
    d.c("Arrow labels")
    d.label(1144 + 10 + 60, 320, "CIRC", MUTED)
    d.o.pop(); d.o.pop()
    d.raw(f'<rect x="1154" y="302" width="60" height="24" rx="2" fill="{PAPER}"/>')
    d.raw(f'<text x="1184" y="320" fill="{MUTED}" font-size="18" font-family="{MONO}" text-anchor="middle">CIRC</text>')

    d.c("Nodes")
    d.node(40, r1[0], 172, r1[1], "Tor Metrics", "CollecTor", "external")
    d.node(c1[0], r1[0], c1[1], r1[1], "tornettools", "stage → generate", "backend")
    d.node(c2[0], r1[0], c2[1], r1[1], "Shadow", "tor · tgen · oniontrace", "focal")
    d.node(c3[0], r1[0], c3[1], r1[1], "Log", "shadow.data", "store")
    d.node(c2[0], r2[0], c2[1], r2[1], "tornettools", "parse → plot", "backend")
    d.node(c3[0], r2[0], c3[1], r2[1], "Script (d2, g)", "analyze_*.py", "backend")
    d.c("Results row")
    d.line(c2[0] + c2[1] / 2, r2[0] + r2[1], c2[0] + c2[1] / 2, 488 - 12, MUTED, 2)
    d.line(1062, r2[0] + r2[1], 1062, 488 - 12, MUTED, 2)
    d.node(c2[0], 488, c2[1], 48, "Biểu đồ (a)", None, "external", ny=520)
    d.node(c3[0], 488, c3[1], 48, "Tỉ lệ lộ (d2, g)", None, "external", ny=520)
    d.c("Run order note, left of results")
    d.text(316, 384, "Chạy bằng các script", 20, INK, 600)
    d.text(316, 414, "sim/scripts/00 → 06", 18, INK, None, "start", MONO)
    d.text(316, 444, "thí nghiệm (a): đổi", 18, INK, None, "start", MONO)
    d.text(316, 470, "--load_scale", 18, INK, None, "start", MONO)

    d.c("Legend strip")
    d.legend_rule(620)
    d.legend_arrow(40, 664, "Tải dữ liệu thật", LINK)
    d.legend_arrow(328, 664, "Kết quả mô phỏng", ACCENT, sw=2.4)
    d.legend_arrow(628, 664, "Xử lý tiếp")
    d.raw(f'<rect x="860" y="644" width="36" height="24" rx="4" fill="rgba(31,21,48,0.03)" stroke="rgba(31,21,48,0.40)" stroke-width="1.2" stroke-dasharray="6,4"/>')
    d.text(908, 664, "Container Docker")
    d.save()


if __name__ == "__main__":
    which = sys.argv[1:] or ["circuit", "onion_layers", "cell", "telescoping", "onion_service", "simulation"]
    for w in which:
        globals()["fig_" + w]()
