"""Dựng báo cáo .docx từ file mẫu của trường + file nội dung dạng văn bản đơn giản.

Cách dùng:
    python build_report.py <content.txt> <output.docx> [--kind midterm|final]

Mẫu: report/template/MAU_BAO_CAO.docx (bản sao file mẫu GV cung cấp).
Sau khi dựng, chạy update_fields.ps1 để Word cập nhật Mục lục / Danh mục hình / bảng
và xuất PDF.

Cú pháp file nội dung (mỗi khối cách nhau bởi dòng trống):
    === TOM_TAT | MO_DAU | BODY | ABBR | REFS     bắt đầu một phần
    # / ## / ### / ####                           tiêu đề cấp 1..4 (chỉ trong BODY)
    - nội dung                                    gạch đầu dòng
    ! file.png | Hình 1.1: chú thích              chèn hình (file trong report/figures)
    TABLE: Bảng 1.1: chú thích                     bảng; các dòng sau dạng | a | b | (dòng đầu là tiêu đề)
    > TODO: ...                                   ghi chú cần bổ sung (tô vàng)
    **đậm**, *nghiêng*, `mã`, [@khoa]             định dạng trong dòng; [@khoa] -> số trích dẫn IEEE
    ABBR: dòng "VIẾT TẮT | Tiếng Anh | Tiếng Việt"
    REFS: dòng "khoa | nội dung tham khảo theo IEEE"
"""
import os
import re
import struct
import sys
import zipfile
from xml.sax.saxutils import escape

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, ".."))
TEMPLATE = os.path.join(ROOT, "template", "MAU_BAO_CAO.docx")
FIGDIR = os.path.join(ROOT, "figures")

TITLE_VI = "QUYỀN RIÊNG TƯ VÀ MẠNG ẨN DANH TOR: PHÂN TÍCH KIẾN TRÚC VÀ MÔ PHỎNG BẰNG SHADOW"
TITLE_EN = "PRIVACY AND THE TOR NETWORK: ARCHITECTURE ANALYSIS AND SIMULATION WITH SHADOW"

TEXT_W = 11906 - 1985 - 1134  # độ rộng vùng chữ (DXA)
FONT = "Times New Roman"

RPR = f'<w:rFonts w:ascii="{FONT}" w:cs="{FONT}" w:eastAsia="{FONT}" w:hAnsi="{FONT}"/>'


# ---------------------------------------------------------------- inline
def runs(text, extra_rpr=""):
    """Chuyển văn bản có **đậm**, *nghiêng*, `mã` thành các <w:r>."""
    out = []
    for tok in re.split(r"(\*\*.+?\*\*|`.+?`|\*[^*\s][^*]*?\*)", text):
        if not tok:
            continue
        rpr = RPR + extra_rpr
        if tok.startswith("**") and tok.endswith("**") and len(tok) > 4:
            tok, rpr = tok[2:-2], rpr + "<w:b/><w:bCs/>"
        elif tok.startswith("`") and tok.endswith("`") and len(tok) > 2:
            tok = tok[1:-1]
            rpr = ('<w:rFonts w:ascii="Consolas" w:cs="Consolas" w:eastAsia="Consolas" w:hAnsi="Consolas"/>'
                   '<w:sz w:val="22"/><w:szCs w:val="22"/>' + extra_rpr)
        elif tok.startswith("*") and tok.endswith("*") and len(tok) > 2:
            tok, rpr = tok[1:-1], rpr + "<w:i/><w:iCs/>"
        out.append(f'<w:r><w:rPr>{rpr}</w:rPr><w:t xml:space="preserve">{escape(tok)}</w:t></w:r>')
    return "".join(out)


def para(text, jc="both", extra_ppr="", extra_rpr="", style=None):
    st = f'<w:pStyle w:val="{style}"/>' if style else ""
    return (f'<w:p><w:pPr>{st}{extra_ppr}<w:jc w:val="{jc}"/><w:rPr>{RPR}</w:rPr></w:pPr>'
            f"{runs(text, extra_rpr)}</w:p>")


HEADING_PPR = {
    1: '<w:pStyle w:val="Heading1"/><w:numPr><w:ilvl w:val="0"/><w:numId w:val="1"/></w:numPr><w:ind w:left="360" w:hanging="360"/>',
    2: '<w:pStyle w:val="Heading2"/><w:numPr><w:ilvl w:val="1"/><w:numId w:val="1"/></w:numPr><w:ind w:left="720" w:hanging="720"/>',
    3: '<w:pStyle w:val="Heading3"/><w:numPr><w:ilvl w:val="2"/><w:numId w:val="1"/></w:numPr><w:ind w:left="1080" w:hanging="1080"/>',
    4: '<w:pStyle w:val="Heading4"/><w:numPr><w:ilvl w:val="3"/><w:numId w:val="1"/></w:numPr><w:ind w:left="1440" w:hanging="1440"/>',
}


class Ctx:
    def __init__(self):
        self.bm = 1000
        self.images = []  # (rid, src path, target name)
        self.ref_order = []
        self.refs = {}
        self.docpr = 500


def heading(level, text, ctx):
    ctx.bm += 1
    pb = '<w:r><w:br w:type="page"/></w:r>' if level == 1 else ""
    return (f'<w:p><w:pPr>{HEADING_PPR[level]}<w:rPr>{RPR}</w:rPr></w:pPr>'
            f'<w:bookmarkStart w:id="{ctx.bm}" w:name="_h{ctx.bm}"/><w:bookmarkEnd w:id="{ctx.bm}"/>'
            f"{pb}{runs(text)}</w:p>")


def bullet(text):
    return (f'<w:p><w:pPr><w:numPr><w:ilvl w:val="0"/><w:numId w:val="90"/></w:numPr>'
            f'<w:spacing w:after="60"/><w:ind w:left="720" w:hanging="360"/><w:jc w:val="both"/>'
            f'<w:rPr>{RPR}</w:rPr></w:pPr>{runs(text)}</w:p>')


def todo(text):
    return para(text, extra_rpr='<w:i/><w:iCs/><w:color w:val="9C5700"/><w:highlight w:val="yellow"/>')


def caption(text, kind):
    style = "CaptionFig" if kind == "fig" else "CaptionTbl"
    return (f'<w:p><w:pPr><w:pStyle w:val="{style}"/><w:jc w:val="center"/></w:pPr>'
            f'{runs(text, "<w:i/><w:iCs/>")}</w:p>')


def png_size(path):
    with open(path, "rb") as f:
        head = f.read(24)
    return struct.unpack(">II", head[16:24])


def image(fname, cap, ctx):
    src = os.path.join(FIGDIR, fname)
    pw, ph = png_size(src)
    cm = 360000
    w = 15.5 * cm
    h = w * ph / pw
    if h > 12.5 * cm:
        h = 12.5 * cm
        w = h * pw / ph
    w, h = int(w), int(h)
    rid = f"rIdImg{len(ctx.images) + 1}"
    target = f"media/fig{len(ctx.images) + 1}_{fname}"
    ctx.images.append((rid, src, target))
    ctx.docpr += 1
    drawing = (
        f'<w:r><w:drawing><wp:inline distT="0" distB="0" distL="0" distR="0">'
        f'<wp:extent cx="{w}" cy="{h}"/><wp:docPr id="{ctx.docpr}" name="{escape(fname)}"/>'
        f'<wp:cNvGraphicFramePr><a:graphicFrameLocks noChangeAspect="1"/></wp:cNvGraphicFramePr>'
        f'<a:graphic><a:graphicData uri="http://schemas.openxmlformats.org/drawingml/2006/picture">'
        f'<pic:pic><pic:nvPicPr><pic:cNvPr id="{ctx.docpr}" name="{escape(fname)}"/><pic:cNvPicPr/></pic:nvPicPr>'
        f'<pic:blipFill><a:blip r:embed="{rid}"/><a:stretch><a:fillRect/></a:stretch></pic:blipFill>'
        f'<pic:spPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="{w}" cy="{h}"/></a:xfrm>'
        f'<a:prstGeom prst="rect"><a:avLst/></a:prstGeom></pic:spPr></pic:pic>'
        f'</a:graphicData></a:graphic></wp:inline></w:drawing></w:r>')
    return (f'<w:p><w:pPr><w:keepNext/><w:spacing w:before="120" w:after="60" w:line="240" w:lineRule="auto"/>'
            f'<w:jc w:val="center"/></w:pPr>{drawing}</w:p>' + caption(cap, "fig"))


def table(cap, rows):
    ncol = len(rows[0])
    # độ rộng cột theo độ dài nội dung, tối thiểu 12%
    lens = [max(len(r[i]) if i < len(r) else 0 for r in rows) for i in range(ncol)]
    # độ rộng tối thiểu = từ dài nhất trong cột (để không bị ngắt giữa từ như "17/11/20 26")
    minw = [max(len(w) for r in rows for w in ((r[i] if i < len(r) else "") + " x").split()) * 125 + 200
            for i in range(ncol)]
    rest = TEXT_W - sum(minw)
    tot = sum(max(l, 6) for l in lens)
    widths = [minw[i] + max(0, int(rest * max(lens[i], 6) / tot)) for i in range(ncol)]
    widths[-1] += TEXT_W - sum(widths)
    border = ''.join(f'<w:{b} w:val="single" w:sz="6" w:space="0" w:color="808080"/>'
                     for b in ("top", "left", "bottom", "right", "insideH", "insideV"))
    out = [caption(cap, "tbl"),
           f'<w:tbl><w:tblPr><w:tblW w:w="{TEXT_W}" w:type="dxa"/><w:jc w:val="center"/>'
           f'<w:tblBorders>{border}</w:tblBorders><w:tblLayout w:type="fixed"/>'
           f'<w:tblCellMar><w:left w:w="80" w:type="dxa"/><w:right w:w="80" w:type="dxa"/></w:tblCellMar>'
           f'</w:tblPr><w:tblGrid>' + "".join(f'<w:gridCol w:w="{w}"/>' for w in widths) + "</w:tblGrid>"]
    for ri, r in enumerate(rows):
        hdr = ri == 0
        out.append("<w:tr>" + ('<w:trPr><w:tblHeader/></w:trPr>' if hdr else ""))
        for ci in range(ncol):
            txt = r[ci] if ci < len(r) else ""
            shade = ""  # hàng tiêu đề trong suốt (yêu cầu người dùng 06/12/2026); chỉ in đậm, căn giữa
            cell_paras = "".join(
                f'<w:p><w:pPr><w:spacing w:before="40" w:after="40" w:line="264" w:lineRule="auto"/>'
                f'<w:jc w:val="{"center" if hdr else "left"}"/></w:pPr>'
                f'{runs(seg, "<w:b/><w:bCs/><w:sz w:val=\"24\"/><w:szCs w:val=\"24\"/>" if hdr else "<w:sz w:val=\"24\"/><w:szCs w:val=\"24\"/>")}</w:p>'
                for seg in txt.split("<br>"))
            out.append(f'<w:tc><w:tcPr><w:tcW w:w="{widths[ci]}" w:type="dxa"/>{shade}</w:tcPr>{cell_paras}</w:tc>')
        out.append("</w:tr>")
    out.append("</w:tbl>")
    out.append('<w:p><w:pPr><w:spacing w:after="60"/></w:pPr></w:p>')
    return "".join(out)


# ---------------------------------------------------------------- content
def parse_content(path):
    sections, cur = {}, None
    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.rstrip("\n")
            m = re.match(r"^=== (\w+)", line)
            if m:
                cur = m.group(1)
                sections[cur] = []
                continue
            if cur and not line.startswith("%%"):  # %% = chú thích nội bộ, bỏ qua
                sections[cur].append(line)
    return sections


def cite(text, ctx):
    def rep(m):
        keys = [k.strip().lstrip("@") for k in m.group(1).split(";")]
        nums = []
        for k in keys:
            if k not in ctx.refs:
                raise KeyError("Thiếu tài liệu tham khảo: " + k)
            if k not in ctx.ref_order:
                ctx.ref_order.append(k)
            nums.append(str(ctx.ref_order.index(k) + 1))
        return "[" + "], [".join(nums) + "]"
    return re.sub(r"\[(@[^\]]+)\]", rep, text)


def render_block(lines, ctx, allow_headings=True):
    out = []
    i = 0
    buf = []

    def flush():
        if buf:
            out.append(para(cite(" ".join(buf), ctx)))
            buf.clear()

    while i < len(lines):
        ln = lines[i]
        s = ln.strip()
        if not s:
            flush()
        elif allow_headings and re.match(r"^#{1,4} ", s):
            flush()
            lvl = len(s.split(" ")[0])
            out.append(heading(lvl, cite(s[lvl + 1:], ctx), ctx))
        elif s.startswith("- "):
            flush()
            out.append(bullet(cite(s[2:], ctx)))
        elif s.startswith("! "):
            flush()
            fname, cap = [x.strip() for x in s[2:].split("|", 1)]
            out.append(image(fname, cite(cap, ctx), ctx))
        elif s.startswith("TABLE:"):
            flush()
            cap = s[6:].strip()
            rows = []
            i += 1
            while i < len(lines) and lines[i].strip().startswith("|"):
                cells = [c.strip() for c in lines[i].strip().strip("|").split("|")]
                rows.append([cite(c, ctx) for c in cells])
                i += 1
            out.append(table(cite(cap, ctx), rows))
            continue
        elif s.startswith("> "):
            flush()
            out.append(todo(cite(s[2:], ctx)))
        elif s.startswith("+ "):  # tiểu mục không đánh số (in đậm)
            flush()
            out.append(para("**" + s[2:] + "**", jc="left", extra_ppr='<w:keepNext/>'))
        else:
            buf.append(s)
        i += 1
    flush()
    return "".join(out)


# ---------------------------------------------------------------- template surgery
def top_elements(body):
    return [(m.start(), m.end(), m.group(0)) for m in
            re.finditer(r"<w:p[ >].*?</w:p>|<w:tbl>.*?</w:tbl>|<w:sectPr.*?</w:sectPr>", body, re.S)]


def text_of(el):
    return "".join(re.findall(r"<w:t[^>]*>([^<]*)</w:t>", el))


def toc_field(instr, placeholder):
    return (f'<w:p><w:pPr><w:rPr>{RPR}</w:rPr></w:pPr>'
            f'<w:r><w:fldChar w:fldCharType="begin" w:dirty="true"/></w:r>'
            f'<w:r><w:instrText xml:space="preserve"> {escape(instr)} </w:instrText></w:r>'
            f'<w:r><w:fldChar w:fldCharType="separate"/></w:r>'
            f'<w:r><w:rPr>{RPR}</w:rPr><w:t>{escape(placeholder)}</w:t></w:r>'
            f'<w:r><w:fldChar w:fldCharType="end"/></w:r></w:p>')


SECT_MAIN = ('<w:p><w:pPr><w:sectPr><w:footerReference r:id="rId7" w:type="default"/><w:type w:val="nextPage"/>'
             '<w:pgSz w:h="16838" w:w="11906" w:orient="portrait"/>'
             '<w:pgMar w:bottom="1985" w:top="1701" w:left="1985" w:right="1134" w:header="708" w:footer="708"/>'
             '<w:pgNumType w:start="1"/></w:sectPr></w:pPr></w:p>')


def build(content_path, out_path, kind):
    sec = parse_content(content_path)
    ctx = Ctx()
    for ln in sec.get("REFS", []):
        if "|" in ln:
            k, v = ln.split("|", 1)
            ctx.refs[k.strip()] = v.strip()

    zin = zipfile.ZipFile(TEMPLATE)
    files = {n: zin.read(n) for n in zin.namelist()}
    doc = files["word/document.xml"].decode("utf-8")
    head, body_start = doc[:doc.index("<w:body>") + 8], doc.index("<w:body>") + 8
    body = doc[body_start:doc.index("</w:body>")]
    els = top_elements(body)

    def find(pred, start=0):
        for idx in range(start, len(els)):
            if pred(els[idx][2]):
                return idx
        raise ValueError("không tìm thấy phần tử mẫu")

    is_title = lambda t: (lambda e: 'w:val="Title"' in e and text_of(e).strip() == t)
    i_fig = find(is_title("DANH MỤC HÌNH VẼ"))
    i_tbl = find(is_title("DANH MỤC BẢNG"))
    i_abbr = find(is_title("DANH MỤC TỪ VIẾT TẮT"))
    i_sum = find(is_title("TÓM TẮT KHÓA LUẬN"))
    i_mo = find(lambda e: 'w:val="Title"' in e and "MỞ ĐẦU" in text_of(e))
    i_h1 = find(lambda e: 'w:val="Heading1"' in e)
    i_ref = find(is_title("TÀI LIỆU THAM KHẢO"))

    def sect_after(i):
        return find(lambda e: "<w:sectPr" in e, i + 1)

    # --- render content (BODY trước để đánh số trích dẫn theo thứ tự xuất hiện) ---
    tomtat = render_block(sec.get("TOM_TAT", []), ctx, False)
    modau = render_block(sec.get("MO_DAU", []), ctx, False)
    bodyxml = render_block(sec.get("BODY", []), ctx, True)
    abbr_rows = [[c.strip() for c in ln.split("|")] for ln in sec.get("ABBR", []) if "|" in ln]
    abbr_rows.sort(key=lambda r: r[0].upper())
    abbr = table("Bảng: Danh mục từ viết tắt", [["Viết tắt", "Tiếng Anh", "Ý nghĩa"]] + abbr_rows) if abbr_rows else ""
    abbr = re.sub(r'<w:p><w:pPr><w:pStyle w:val="CaptionTbl"/>.*?</w:p>', "", abbr, count=1)  # bỏ caption
    abbr = abbr.replace('<w:p><w:pPr><w:spacing w:after="60"/></w:pPr></w:p>', "")  # tránh tràn sang trang trắng
    refs = "".join(
        f'<w:p><w:pPr><w:ind w:left="567" w:hanging="567"/><w:spacing w:after="80" w:line="276" w:lineRule="auto"/>'
        f'<w:jc w:val="left"/></w:pPr>{runs(f"[{n + 1}]\t" + ctx.refs[k])}</w:p>'
        for n, k in enumerate(ctx.ref_order))
    unused = [k for k in ctx.refs if k not in ctx.ref_order]
    if unused:
        print("Cảnh báo – tài liệu chưa được trích dẫn (không in):", ", ".join(unused))

    # --- assemble new body ---
    E = [e[2] for e in els]
    new = []
    new += E[:i_fig + 1]
    new.append(toc_field('TOC \\h \\z \\t "CaptionFig,1"', "Nhấn chuột phải → Update Field để tạo danh mục hình."))
    new += E[sect_after(i_fig):i_tbl + 1]
    new.append(toc_field('TOC \\h \\z \\t "CaptionTbl,1"', "Nhấn chuột phải → Update Field để tạo danh mục bảng."))
    new += E[sect_after(i_tbl):i_abbr + 1]
    new.append(abbr)
    new += E[sect_after(i_abbr):i_sum]
    new.append(E[i_sum].replace("TÓM TẮT KHÓA LUẬN", "TÓM TẮT ĐỒ ÁN"))
    new.append(tomtat)
    mo = E[i_mo].replace('<w:r w:rsidDel="00000000" w:rsidR="00000000" w:rsidRPr="00000000"><w:br w:type="page"/></w:r>', "")
    new.append('<w:p><w:r><w:br w:type="page"/></w:r></w:p>' + mo)
    new.append(modau)
    new.append(bodyxml)
    new.append(SECT_MAIN)
    new.append(E[i_ref])
    new.append(refs)
    new.append(E[-1])  # sectPr cuối
    body2 = "".join(new)

    # --- trang bìa ---
    body2 = body2.replace("&lt;TÊN TIẾNG VIỆT&gt;", escape(TITLE_VI)).replace("&lt;TÊN TIẾNG ANH&gt;", escape(TITLE_EN))
    if kind == "midterm":
        body2 = body2.replace(">ĐỒ ÁN MÔN HỌC<", ">ĐỒ ÁN MÔN HỌC – BÁO CÁO GIỮA KỲ<")

    doc2 = head + body2 + "</w:body></w:document>"
    if 'xmlns:pic=' not in head:
        doc2 = doc2.replace("<w:document ", '<w:document xmlns:pic="http://schemas.openxmlformats.org/drawingml/2006/picture" ', 1)
    files["word/document.xml"] = doc2.encode("utf-8")

    # --- styles: caption styles ---
    styles = files["word/styles.xml"].decode("utf-8")
    cap_style = ('<w:style w:type="paragraph" w:customStyle="1" w:styleId="{id}"><w:name w:val="{id}"/>'
                 '<w:basedOn w:val="Normal"/><w:next w:val="Normal"/><w:qFormat/>'
                 '<w:pPr><w:keepNext w:val="{kn}"/><w:spacing w:before="60" w:after="200" w:line="240" w:lineRule="auto"/><w:jc w:val="center"/></w:pPr>'
                 f'<w:rPr>{RPR}<w:i/><w:iCs/><w:sz w:val="24"/><w:szCs w:val="24"/></w:rPr></w:style>')
    styles = styles.replace(
        '<w:style w:type="paragraph" w:styleId="TableofFigures"><w:name w:val="table of figures"/><w:basedOn w:val="Normal"/><w:next w:val="Normal"/></w:style>',
        '<w:style w:type="paragraph" w:styleId="TableofFigures"><w:name w:val="table of figures"/><w:basedOn w:val="Normal"/><w:next w:val="Normal"/>'
        f'<w:rPr>{RPR}</w:rPr></w:style>')
    styles = styles.replace("</w:styles>", cap_style.format(id="CaptionFig", kn=0) + cap_style.format(id="CaptionTbl", kn=1) + "</w:styles>")
    files["word/styles.xml"] = styles.encode("utf-8")

    # --- numbering: bullet list ---
    num = files["word/numbering.xml"].decode("utf-8")
    absn = ('<w:abstractNum w:abstractNumId="90"><w:multiLevelType w:val="hybridMultilevel"/>'
            '<w:lvl w:ilvl="0"><w:start w:val="1"/><w:numFmt w:val="bullet"/><w:lvlText w:val="•"/>'
            '<w:lvlJc w:val="left"/><w:pPr><w:ind w:left="720" w:hanging="360"/></w:pPr>'
            '<w:rPr><w:rFonts w:ascii="Arial" w:hAnsi="Arial"/></w:rPr></w:lvl></w:abstractNum>')
    first_num = num.index("<w:num ")
    num = num[:first_num] + absn + num[first_num:]
    num = num.replace("</w:numbering>", '<w:num w:numId="90"><w:abstractNumId w:val="90"/></w:num></w:numbering>')
    files["word/numbering.xml"] = num.encode("utf-8")

    # --- images ---
    rels = files["word/_rels/document.xml.rels"].decode("utf-8")
    add = "".join(f'<Relationship Id="{rid}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/image" Target="{t}"/>'
                  for rid, _, t in ctx.images)
    files["word/_rels/document.xml.rels"] = rels.replace("</Relationships>", add + "</Relationships>").encode("utf-8")
    for _, src, t in ctx.images:
        with open(src, "rb") as f:
            files["word/" + t] = f.read()

    os.makedirs(os.path.dirname(os.path.abspath(out_path)), exist_ok=True)
    with zipfile.ZipFile(out_path, "w", zipfile.ZIP_DEFLATED) as z:
        for n in ["[Content_Types].xml"] + [n for n in files if n != "[Content_Types].xml"]:
            if n.endswith("/"):
                continue
            z.writestr(n, files[n])
    print(f"Đã ghi {out_path}: {len(ctx.images)} hình, {len(ctx.ref_order)} tài liệu tham khảo")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    kind = "final"
    args = [a for a in sys.argv[1:] if not a.startswith("--kind")]
    for a in sys.argv[1:]:
        if a.startswith("--kind"):
            kind = a.split("=", 1)[1] if "=" in a else "midterm"
    build(args[0], args[1], kind)
