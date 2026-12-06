// Dựng slide thuyết trình (.pptx) cho đồ án NT140 – Nhóm 6.
// Chạy:  NODE_PATH=<thư mục node_modules có pptxgenjs, react-icons, react, react-dom, sharp> node build_slides.js
// Đầu ra: ../Slide_Nhom6_Tor.pptx
const path = require("path");
const fs = require("fs");
const pptxgen = require("pptxgenjs");
const React = require("react");
const ReactDOMServer = require("react-dom/server");
const sharp = require("sharp");
const fa = require("react-icons/fa");

const FIG = path.join(__dirname, "..", "..", "report", "figures");
const OUT = path.join(__dirname, "..", "Slide_Nhom6_Tor.pptx");

const THEME = {
  name: "NT140 Tor",
  headFontFace: "Cambria",
  bodyFontFace: "Calibri",
  colors: {
    dk1: "1F1530", lt1: "FFFFFF", dk2: "33204D", lt2: "F4F0F9",
    accent1: "6A3D9A", accent2: "E8A33D", accent3: "2E8B7A", accent4: "C8553D",
    accent5: "8C7BA3", accent6: "D9CCEA", hlink: "6A3D9A", folHlink: "8C7BA3",
  },
};
const H = THEME.colors; // hex (cho icon và các tuỳ chọn chỉ nhận hex)

function pngSize(file) {
  const b = fs.readFileSync(file);
  return { w: b.readUInt32BE(16), h: b.readUInt32BE(20) };
}

async function icon(name, color, px = 256) {
  const svg = ReactDOMServer.renderToStaticMarkup(React.createElement(fa[name], { color: "#" + color, size: px }));
  const buf = await sharp(Buffer.from(svg)).png().toBuffer();
  return "image/png;base64," + buf.toString("base64");
}

(async () => {
  const pres = new pptxgen();
  pres.layout = "LAYOUT_WIDE"; // 13.333 x 7.5 in
  pres.title = "Privacy & Tor Network – Nhóm 6";
  pres.author = "Nhóm 6 – NT140.R11.ANTT";
  pres.theme = { headFontFace: THEME.headFontFace, bodyFontFace: THEME.bodyFontFace };
  const C = pres.SchemeColor;
  const W = 13.333;

  // ------------------------------------------------------------------ layouts
  pres.defineSlideMaster({
    title: "TITLE_DARK",
    background: { color: C.text2 },
    objects: [
      { placeholder: { options: { name: "title", type: "title", x: 0.8, y: 2.0, w: 11.7, h: 1.9, fontSize: 40, bold: true, align: "left",
        color: C.background1, valign: "bottom", fontFace: THEME.headFontFace }, text: "" } },
      { placeholder: { options: { name: "body", type: "body", x: 0.8, y: 4.1, w: 11.7, h: 1.0, fontSize: 22,
        color: C.accent6, valign: "top" }, text: "" } },
    ],
  });
  pres.defineSlideMaster({
    title: "CONTENT",
    background: { color: C.background1 },
    objects: [
      { placeholder: { options: { name: "title", type: "title", x: 0.6, y: 0.35, w: 12.1, h: 0.9, fontSize: 36, bold: true,
        color: C.text2, valign: "middle", fontFace: THEME.headFontFace, margin: 0 }, text: "" } },
      { text: { text: "NT140 · Nhóm 6 · Privacy & Tor Network", options: { x: 0.6, y: 7.0, w: 6, h: 0.3, fontSize: 10, color: C.accent5, margin: 0 } } },
    ],
    slideNumber: { x: 12.2, y: 7.0, w: 0.5, h: 0.3, fontSize: 10, color: C.accent5, align: "right" },
  });
  pres.defineSlideMaster({
    title: "CLOSING_DARK",
    background: { color: C.text2 },
    objects: [
      { placeholder: { options: { name: "title", type: "title", x: 0.6, y: 0.35, w: 12.1, h: 0.9, fontSize: 36, bold: true,
        color: C.background1, valign: "middle", fontFace: THEME.headFontFace, margin: 0 }, text: "" } },
    ],
    slideNumber: { x: 12.2, y: 7.0, w: 0.5, h: 0.3, fontSize: 10, color: C.accent6, align: "right" },
  });

  // ------------------------------------------------------------------ helpers
  let section = "";
  const add = (master, title, sec) => {
    if (sec && sec !== section) { pres.addSection({ title: sec }); section = sec; }
    const s = pres.addSlide({ masterName: master, sectionTitle: section });
    if (title) s.addText(title, { placeholder: "title" });
    return s;
  };
  const shadow = () => ({ type: "outer", color: "000000", opacity: 0.12, blur: 6, offset: 2, angle: 90 });
  const card = (s, x, y, w, h, fill = C.background2, name = "card") =>
    s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w, h, fill: { color: fill }, line: { type: "none" }, rectRadius: 0.12, shadow: shadow(), objectName: name });
  const iconCircle = async (s, x, y, d, name, bg = C.accent1, fg = "FFFFFF") => {
    s.addShape(pres.shapes.OVAL, { x, y, w: d, h: d, fill: { color: bg }, line: { type: "none" }, objectName: "icon-circle" });
    s.addImage({ data: await icon(name, fg), x: x + d * 0.25, y: y + d * 0.25, w: d * 0.5, h: d * 0.5, objectName: "icon" });
  };
  // Chữ thân bài được phóng 1,15 lần (tối thiểu ~18pt) cho dễ đọc khi chiếu; tiêu đề lớn giữ nguyên
  const up = (n) => (n && n <= 20 ? Math.round(n * 1.15) : n);
  const text = (s, t, o) => {
    o = Object.assign({ isTextBox: true, fontSize: 16, color: C.text1, valign: "top", margin: 0 }, o);
    o.fontSize = up(o.fontSize);
    if (Array.isArray(t)) t = t.map(r => (r.options && r.options.fontSize ? Object.assign({}, r, { options: Object.assign({}, r.options, { fontSize: up(r.options.fontSize) }) }) : r));
    return s.addText(t, o);
  };
  const fig = (s, file, x, y, maxW, maxH, alt) => {
    const p = path.join(FIG, file);
    const { w, h } = pngSize(p);
    let ww = maxW, hh = maxW * h / w;
    if (hh > maxH) { hh = maxH; ww = maxH * w / h; }
    s.addImage({ path: p, x: x + (maxW - ww) / 2, y, w: ww, h: hh, altText: alt, objectName: path.basename(file) });
    return { w: ww, h: hh };
  };
  const bullets = (items, o = {}) => items.map((t, i) => ({
    text: t, options: Object.assign({ bullet: { indent: 18 }, paraSpaceAfter: 8, breakLine: i < items.length - 1 }, o) }));

  // ================================================================== 1. Title
  let s = add("TITLE_DARK", null, "Mở đầu");
  s.addText("Quyền riêng tư và mạng ẩn danh Tor", { placeholder: "title" });
  s.addText("Phân tích kiến trúc và mô phỏng bằng Shadow", { placeholder: "body" });
  s.addImage({ data: await icon("FaUserSecret", H.accent2), x: 0.8, y: 0.8, w: 1.0, h: 1.0, objectName: "logo-icon" });
  text(s, [
    { text: "Nhóm 6 · NT140.R11.ANTT · GVHD: Lê Đức Thịnh", options: { breakLine: true, bold: true } },
    { text: "Phan Hoàng Dũng (24520348) · Nguyễn Đức Hiệp (24520482) · Huỳnh Đăng Khoa (24520815)" },
  ], { x: 0.8, y: 5.6, w: 11.7, h: 0.9, fontSize: 16, color: C.background1 });
  s.addNotes("Giới thiệu nhóm và đề tài số 8: Privacy & Tor Network. Thời lượng dự kiến 20–25 phút, còn lại hỏi đáp.");

  // ================================================================== 2. Agenda
  s = add("CONTENT", "Nội dung trình bày");
  const agenda = [
    ["FaEyeSlash", "Quyền riêng tư trên Internet", "Siêu dữ liệu, các phương pháp bảo vệ, ẩn danh có khả thi?"],
    ["FaSitemap", "Kiến trúc mạng Tor", "Thành phần, circuit, mã hoá nhiều lớp, chọn đường"],
    ["FaExchangeAlt", "Các giao thức của Tor", "Cell, dựng circuit (ntor), onion service v3"],
    ["FaPlay", "Demo", "Tor Browser + Wireshark, onion service, mạng Tor nhỏ trên Shadow"],
    ["FaFlask", "Mô phỏng với Shadow và kết luận", "Môi trường, thí nghiệm (a) hiệu năng, (d2) tấn công, (g) guard"],
  ];
  for (let i = 0; i < agenda.length; i++) {
    const y = 1.55 + i * 1.05;
    await iconCircle(s, 0.9, y, 0.75, agenda[i][0], i % 2 ? C.accent5 : C.accent1);
    text(s, [{ text: `0${i + 1}  ${agenda[i][1]}`, options: { bold: true, fontSize: 22, color: C.text2, breakLine: true } },
             { text: agenda[i][2], options: { fontSize: 15, color: C.accent5 } }],
         { x: 1.9, y: y - 0.02, w: 10.5, h: 0.85 });
  }
  s.addNotes("Bài trình bày đi theo 5 phần, bám sát 5 yêu cầu trong mô tả đề tài của giảng viên.");

  // ================================================================== 3. Metadata
  s = add("CONTENT", "HTTPS che nội dung, nhưng không che ai nói với ai", "Quyền riêng tư");
  const chain = [["FaUser", "Người dùng"], ["FaWifi", "Wi-Fi / ISP"], ["FaGlobe", "Internet"], ["FaServer", "Website"]];
  for (let i = 0; i < chain.length; i++) {
    const x = 0.9 + i * 3.1;
    await iconCircle(s, x + 0.55, 1.6, 1.1, chain[i][0], i === 0 ? C.accent3 : C.accent1);
    text(s, chain[i][1], { x, y: 2.8, w: 2.2, h: 0.4, align: "center", bold: true, fontSize: 18 });
    if (i < chain.length - 1) s.addShape(pres.shapes.RIGHT_ARROW, { x: x + 2.2, y: 1.95, w: 0.8, h: 0.4, fill: { color: C.accent6 }, line: { type: "none" }, objectName: "arrow" });
  }
  const seen = [["Ai?", "Địa chỉ IP nguồn – thấy được ở mọi chặng"],
                ["Đi đâu?", "IP đích, tên miền qua DNS / SNI"],
                ["Khi nào, bao nhiêu?", "Thời gian và khối lượng dữ liệu"]];
  for (let i = 0; i < 3; i++) {
    const x = 0.9 + i * 3.95;
    card(s, x, 3.75, 3.6, 2.0);
    text(s, [{ text: seen[i][0], options: { bold: true, fontSize: 22, color: C.accent4, breakLine: true } },
             { text: seen[i][1], options: { fontSize: 16 } }], { x: x + 0.3, y: 3.95, w: 3.0, h: 1.6 });
  }
  text(s, "Cộng đồng IETF coi giám sát diện rộng là một dạng tấn công (RFC 7258)", { x: 0.9, y: 6.1, w: 11.5, h: 0.4, italic: true, color: C.accent5, fontSize: 14 });
  s.addNotes("Kể cả khi dùng HTTPS, siêu dữ liệu (metadata) vẫn lộ: IP của mình, nơi mình truy cập, thời điểm và lượng dữ liệu. Chỉ riêng metadata đã đủ để dựng hồ sơ hành vi.");

  // ================================================================== 4. Terms
  s = add("CONTENT", "Riêng tư, bảo mật nội dung và ẩn danh khác nhau");
  const terms = [["FaUserSecret", "Ẩn danh (anonymity)", "Không bị nhận diện trong một tập ẩn danh; tập càng lớn càng an toàn"],
                 ["FaUnlink", "Không liên kết được (unlinkability)", "Không xác định được người gửi và người nhận có liên quan"],
                 ["FaEyeSlash", "Không quan sát được", "Không biết một hành động có đang diễn ra hay không"],
                 ["FaIdBadge", "Bí danh (pseudonymity)", "Dùng định danh thay thế, không dẫn về danh tính thật"]];
  for (let i = 0; i < 4; i++) {
    const x = 0.7 + (i % 2) * 6.1, y = 1.55 + Math.floor(i / 2) * 2.55;
    card(s, x, y, 5.8, 2.25);
    await iconCircle(s, x + 0.3, y + 0.35, 0.8, terms[i][0], i === 1 ? C.accent2 : C.accent1);
    text(s, [{ text: terms[i][1], options: { bold: true, fontSize: 19, color: C.text2, breakLine: true } },
             { text: terms[i][2], options: { fontSize: 16 } }], { x: x + 1.35, y: y + 0.3, w: 4.2, h: 1.7 });
  }
  text(s, "Tor nhắm tới unlinkability: không điểm quan sát đơn lẻ nào biết cả người dùng lẫn đích đến (Pfitzmann & Hansen)",
       { x: 0.7, y: 6.45, w: 11.9, h: 0.4, italic: true, color: C.accent5, fontSize: 14 });
  s.addNotes("Mã hoá đầu cuối chỉ cho bảo mật nội dung. Ẩn danh là bài toán khác: che mối liên hệ. Thuật ngữ theo Pfitzmann & Hansen.");

  // ================================================================== 5. Comparison table
  s = add("CONTENT", "So sánh các phương pháp bảo vệ quyền riêng tư");
  const hdr = (t) => ({ text: t, options: { bold: true, color: "FFFFFF", fill: { color: H.dk2 }, fontSize: 16 } });
  const rows = [
    [hdr("Phương pháp"), hdr("Che giấu được"), hdr("Không che giấu được"), hdr("Phải tin tưởng")],
    ["HTTPS / TLS 1.3", "Nội dung với website", "IP hai đầu; tên miền (SNI, DNS)", "Website"],
    ["DNS mã hoá (DoT, DoH)", "Tên miền với ISP", "IP đích, IP người dùng", "Máy chủ DNS"],
    ["Mã hoá đầu cuối", "Nội dung tin nhắn", "Ai liên lạc với ai, khi nào", "Nhà cung cấp (metadata)"],
    ["VPN / proxy", "IP với website; nội dung với ISP", "Mọi thứ với nhà cung cấp VPN", "Một nhà cung cấp duy nhất"],
    ["Mạng ẩn danh (Tor)", "Liên hệ người dùng – đích, IP người dùng", "Chặng cuối nếu không TLS; tương quan toàn cục", "Phân tán qua 3 relay độc lập"],
  ];
  s.addTable(rows.map((r, i) => r.map(c => typeof c === "string"
      ? { text: c, options: { fontSize: 16, color: H.dk1, fill: { color: i === 5 ? "F7E7CC" : (i % 2 ? "FFFFFF" : H.lt2) }, bold: i === 5 } } : c)),
    { x: 0.6, y: 1.5, w: 12.1, colW: [2.6, 3.3, 3.6, 2.6], rowH: 0.75, border: { type: "solid", pt: 0.75, color: "D9CCEA" }, valign: "middle", margin: 0.08, objectName: "compare-table" });
  s.addNotes("Điểm khác biệt cốt lõi giữa VPN và Tor là mô hình tin cậy: VPN chuyển toàn bộ niềm tin sang một nhà cung cấp; Tor phân tán niềm tin qua ba relay do người khác nhau vận hành.");

  // ================================================================== 6. Limits
  s = add("CONTENT", "Ẩn danh trên mạng có khả thi?");
  const lim = [["FaGlobe", "Kẻ tấn công toàn cục", "Quan sát được cả lưu lượng vào và ra khỏi mạng thì đối chiếu được thời gian. Tor không đặt mục tiêu chống đối thủ này."],
               ["FaFingerprint", "Dấu vân tay", "Website fingerprinting từ kích thước, thời gian gói tin; dấu vân tay trình duyệt gần như duy nhất."],
               ["FaUserTimes", "Lỗi người dùng", "Đăng nhập tài khoản thật, mở tài liệu tự tải tài nguyên bên ngoài, cài thêm plugin."]];
  for (let i = 0; i < 3; i++) {
    const x = 0.7 + i * 4.05;
    card(s, x, 1.6, 3.75, 4.6);
    await iconCircle(s, x + 1.425, 1.9, 0.9, lim[i][0], C.accent4);
    text(s, lim[i][1], { x: x + 0.25, y: 3.0, w: 3.25, h: 0.5, bold: true, fontSize: 20, align: "center", color: C.text2 });
    text(s, lim[i][2], { x: x + 0.3, y: 3.6, w: 3.15, h: 2.4, fontSize: 16 });
  }
  s.addNotes("Tor không chống kẻ tấn công thụ động toàn cục (theo bài báo thiết kế 2004). Ngoài ra còn website fingerprinting (Panchenko 2011), browser fingerprinting (Eckersley 2010) và lỗi người dùng.");

  // ================================================================== 7. Stats
  s = add("CONTENT", "Tor là mạng ẩn danh độ trễ thấp lớn nhất hiện nay", "Kiến trúc Tor");
  const stats = [["9 372", "relay công khai"], ["2 525", "bridge"], ["~3,26 triệu", "người dùng kết nối trực tiếp / ngày"], ["9 + 1", "directory authority + bridge authority"]];
  for (let i = 0; i < 4; i++) {
    const x = 0.7 + i * 3.05;
    card(s, x, 1.9, 2.8, 3.3, i === 2 ? "F7E7CC" : C.background2);
    text(s, stats[i][0], { x: x + 0.1, y: 2.3, w: 2.6, h: 1.2, fontSize: i === 2 ? 34 : 48, bold: true, align: "center", valign: "middle", color: i === 2 ? C.accent4 : C.accent1, fontFace: THEME.headFontFace });
    text(s, stats[i][1], { x: x + 0.2, y: 3.7, w: 2.4, h: 1.2, fontSize: 16, align: "center", color: C.text2 });
  }
  text(s, "Nguồn: Tor Metrics (số liệu ngày 11/11/2026); danh sách authority trong mã nguồn tor (auth_dirs.inc)", { x: 0.7, y: 5.7, w: 11.9, h: 0.4, italic: true, fontSize: 12, color: C.accent5 });
  s.addNotes("Số liệu lấy trực tiếp từ metrics.torproject.org ngày 11/11/2026. Mã nguồn tor (nhánh main, commit 1472b4cc ngày 17/11/2026) liệt kê 9 directory authority và 1 bridge authority (Serge). Danh sách này thay đổi theo thời gian: trong tháng 11/2026, bastet bị xoá và sekhmet được thêm vào.");

  // ================================================================== 8. Architecture fig
  s = add("CONTENT", "Kiến trúc: danh bạ chung và mạng relay tình nguyện");
  fig(s, "dd/png/fig_architecture.png", 0.6, 1.4, 12.1, 5.45, "Kiến trúc tổng thể mạng Tor");
  s.addNotes("(1) Relay gửi server descriptor lên directory authority. (2) Các authority bỏ phiếu ra consensus, client tải qua directory cache. (3) Client chọn 3 relay dựng circuit. (4) Exit kết nối website thay người dùng. Khi Tor bị chặn, dùng bridge + pluggable transport.");

  // ================================================================== 9. Components
  s = add("CONTENT", "Bốn thành phần chính của mạng Tor");
  const comp = [["FaLaptop", "Onion Proxy (client)", "Tải consensus, chọn đường, dựng circuit; mở cổng SOCKS cho ứng dụng (Tor Browser)"],
                ["FaServer", "Relay: Guard, Middle, Exit", "Gỡ hoặc thêm một lớp mã; được gắn cờ Fast, Stable, Guard, Exit, HSDir..."],
                ["FaBook", "Directory Authority", "Nhận descriptor, bỏ phiếu, ký consensus; client chỉ tin consensus đủ chữ ký đa số"],
                ["FaDoorOpen", "Bridge + pluggable transport", "Relay không công khai, ngụy trang lưu lượng (obfs4, Snowflake) để vượt kiểm duyệt"]];
  for (let i = 0; i < 4; i++) {
    const x = 0.7 + (i % 2) * 6.1, y = 1.55 + Math.floor(i / 2) * 2.6;
    card(s, x, y, 5.8, 2.3);
    await iconCircle(s, x + 0.3, y + 0.35, 0.85, comp[i][0], [C.accent3, C.accent1, C.accent5, C.accent2][i]);
    text(s, [{ text: comp[i][1], options: { bold: true, fontSize: 19, color: C.text2, breakLine: true } },
             { text: comp[i][2], options: { fontSize: 16 } }], { x: x + 1.4, y: y + 0.3, w: 4.15, h: 1.8 });
  }
  s.addNotes("Cờ Fast: băng thông thuộc 7/8 cao nhất hoặc tối thiểu 100 KB/s. Exit: cho phép ra ít nhất một dải /8 trên cả cổng 80 và 443 (theo dir-spec).");

  // ================================================================== 10. Circuit
  s = add("CONTENT", "Không relay nào biết cả hai đầu");
  // Hình 16:9 bên trái, thẻ kết luận bên phải (cùng chiều cao với hình)
  fig(s, "dd/png/fig_circuit.png", 0.5, 1.45, 8.7, 4.9, "Thông tin từng thành phần nắm được trong circuit");
  card(s, 9.45, 1.45, 3.3, 4.9);
  text(s, [{ text: "Guard biết IP người dùng", options: { fontSize: 16, breakLine: true } },
           { text: " ", options: { fontSize: 8, breakLine: true } },
           { text: "Middle chỉ biết hai bên", options: { fontSize: 16, breakLine: true } },
           { text: " ", options: { fontSize: 8, breakLine: true } },
           { text: "Exit biết đích", options: { fontSize: 16, breakLine: true } },
           { text: " ", options: { fontSize: 14, breakLine: true } },
           { text: "Muốn liên kết hai đầu, kẻ tấn công phải nắm cả Guard lẫn Exit", options: { fontSize: 18, bold: true, color: C.accent4 } }],
       { x: 9.7, y: 1.75, w: 2.8, h: 4.3, color: C.text2, valign: "middle" });
  s.addNotes("Đây là ý quan trọng nhất của onion routing. Câu cuối cũng là tiền đề cho thí nghiệm (d2).");

  // ================================================================== 11. Onion layers
  s = add("CONTENT", "Mã hoá nhiều lớp: mỗi relay gỡ đúng một lớp");
  fig(s, "dd/png/fig_onion_layers.png", 0.6, 1.5, 12.1, 4.9, "Mã hoá nhiều lớp và bóc lớp tại từng relay");
  text(s, "AES-128-CTR cho từng chặng · relay nhận ra cell của mình nhờ trường Recognized = 0 và Digest khớp", { x: 0.9, y: 6.45, w: 11.5, h: 0.4, fontSize: 15, color: C.accent5, align: "center" });
  s.addNotes("Client mã hoá theo thứ tự K3, K2, K1. Chiều về mỗi relay thêm một lớp, client gỡ cả ba.");

  // ================================================================== 12. Path selection
  s = add("CONTENT", "Chọn đường theo băng thông, có ràng buộc");
  text(s, bullets([
    "Xác suất được chọn tỉ lệ với băng thông đo được",
    "Chỉ chọn relay có cờ Fast, không lặp relay trong một circuit",
    "Không chọn hai relay cùng family (cùng người vận hành)",
    "Không chọn hai relay trong cùng dải mạng /16 (IPv4)",
    "Guard dùng cố định lâu dài để giảm xác suất gặp guard độc hại theo thời gian",
  ]), { x: 0.8, y: 1.7, w: 6.9, h: 4.5, fontSize: 18 });
  for (const [i, [n, l]] of [["3", "primary guard (khuyến nghị)"], ["120 ngày", "thời gian sống của guard"]].entries()) {
    const y = 1.7 + i * 2.4;
    card(s, 8.3, y, 4.3, 2.1, "F7E7CC");
    text(s, n, { x: 8.4, y: y + 0.2, w: 4.1, h: 1.0, fontSize: 48, bold: true, align: "center", color: C.accent4, fontFace: THEME.headFontFace });
    text(s, l, { x: 8.5, y: y + 1.25, w: 3.9, h: 0.6, fontSize: 16, align: "center", color: C.text2 });
  }
  s.addNotes("Các ràng buộc lấy từ path-spec; tham số guard (N_PRIMARY_GUARDS = 3, GUARD_LIFETIME = 120 ngày) từ guard-spec.");

  // ================================================================== 13. Cell
  s = add("CONTENT", "Mọi dữ liệu đi trong cell cố định 514 byte", "Giao thức");
  // Hình 16:9 bên trái, 3 thẻ xếp dọc bên phải (tổng chiều cao bằng hình)
  fig(s, "dd/png/fig_cell.png", 0.5, 1.45, 8.7, 4.9, "Cấu trúc cell cố định và relay cell");
  const cellPts = [["TLS", "Kênh giữa hai nút chạy trên TLS (khuyến nghị TLS 1.3); nhiều circuit chung một kênh"],
                   ["514 byte", "CircID 4 + Command 1 + Body 509; kích thước cố định che độ dài thật"],
                   ["≤ 498 byte", "dữ liệu ứng dụng trong mỗi relay cell"]];
  for (let i = 0; i < 3; i++) {
    const y = 1.45 + i * 1.67;
    card(s, 9.45, y, 3.3, 1.55);
    text(s, [{ text: cellPts[i][0], options: { bold: true, fontSize: 20, color: C.accent1, breakLine: true } },
             { text: cellPts[i][1], options: { fontSize: 14 } }], { x: 9.65, y: y + 0.1, w: 2.95, h: 1.35 });
  }
  s.addNotes("Theo tor-spec: CELL_LEN = 514 với link protocol từ phiên bản 4. Relay cell: lệnh 1 byte, Recognized 2, StreamID 2, Digest 4, Length 2, dữ liệu, padding.");

  // ================================================================== 14. Telescoping
  s = add("CONTENT", "Dựng circuit từng chặng với bắt tay ntor");
  // Hình 16:9 bên trái, 3 thẻ bên phải; số trên thẻ khớp huy hiệu 1–4 trong hình
  const tf = fig(s, "dd/png/fig_telescoping.png", 0.5, 1.45, 8.7, 4.9, "Dựng circuit với CREATE2/EXTEND2");
  const steps = [["1", "CREATE2 → CREATED2", "Bắt tay ntor với Guard (Curve25519 + SHA-256) → K1"],
                 ["2–3", "EXTEND2 → EXTENDED2", "Trong cell RELAY_EARLY; relay cuối gửi CREATE2 tiếp → K2, K3"],
                 ["4", "BEGIN → CONNECTED", "Exit mở TCP tới đích; dữ liệu đi bằng DATA"]];
  for (let i = 0; i < 3; i++) {
    const y = 1.45 + i * 1.67;
    card(s, 9.45, y, 3.3, 1.55);
    text(s, [{ text: `${steps[i][0]}. ${steps[i][1]}`, options: { bold: true, fontSize: 16, color: C.accent1, breakLine: true } },
             { text: steps[i][2], options: { fontSize: 14 } }], { x: 9.65, y: y + 0.1, w: 2.95, h: 1.35 });
  }
  s.addNotes("Mỗi chặng có khoá riêng; khoá tạm thời giúp forward secrecy. Guard không biết K2, K3.");

  // ================================================================== 15. Onion service
  s = add("CONTENT", "Onion service v3: máy chủ cũng ẩn danh");
  fig(s, "dd/png/fig_onion_service.png", 0.5, 1.45, 8.7, 4.9, "Kết nối tới onion service v3");
  card(s, 9.45, 1.45, 3.3, 4.9);
  text(s, [{ text: "Địa chỉ .onion v3", options: { bold: true, fontSize: 19, color: C.text2, breakLine: true } },
           { text: "base32(PUBKEY ‖", options: { fontSize: 13, fontFace: "Courier New", color: C.accent1, breakLine: true } },
           { text: "CHECKSUM ‖ VERSION)", options: { fontSize: 13, fontFace: "Courier New", color: C.accent1, breakLine: true } },
           { text: " ", options: { fontSize: 8, breakLine: true } },
           { text: "PUBKEY: khoá công khai Ed25519 32 byte", options: { fontSize: 14, breakLine: true } },
           { text: "VERSION = 3", options: { fontSize: 14, breakLine: true } },
           { text: "CHECKSUM: 2 byte SHA3-256", options: { fontSize: 14, breakLine: true } },
           { text: " ", options: { fontSize: 8, breakLine: true } },
           { text: "Địa chỉ chính là khoá: không cần CA để xác thực máy chủ", options: { fontSize: 14, italic: true, color: C.accent3 } }],
       { x: 9.65, y: 1.65, w: 2.95, h: 4.5 });
  s.addNotes("8 bước, 3 giai đoạn như màu trên hình. Chuẩn bị: (1) service dựng circuit tới introduction point, gửi ESTABLISH_INTRO; (2) tải descriptor lên HSDir. Tìm: (3) client lấy descriptor từ HSDir. Hẹn gặp: (4) client chọn rendezvous point, gửi ESTABLISH_RENDEZVOUS; (5) gửi INTRODUCE1 tới introduction point; (6) introduction point chuyển INTRODUCE2 tới service; (7) service dựng circuit tới RP, gửi RENDEZVOUS1; (8) RP nối hai circuit, gửi RENDEZVOUS2 về client.");

  // ================================================================== 16. Timeline
  s = add("CONTENT", "Tor vẫn đang được cải tiến");
  const tl = [["05/2022", "Congestion control", "Tor 0.4.7.7: kiểm soát tắc nghẽn theo RTT, dựa trên TCP Vegas (Proposal 324)"],
              ["09/2022", "Arti 1.0.0", "Bản cài đặt Tor bằng Rust, sẵn sàng dùng thực tế"],
              ["Prop. 329", "Conflux", "Gộp nhiều circuit tới cùng Exit để chia tải trên nhiều đường"]];
  s.addShape(pres.shapes.LINE, { x: 1.2, y: 3.0, w: 10.9, h: 0, line: { color: C.accent6, width: 3 }, objectName: "timeline" });
  for (let i = 0; i < 3; i++) {
    const x = 0.8 + i * 4.0;
    s.addShape(pres.shapes.OVAL, { x: x + 1.55, y: 2.75, w: 0.5, h: 0.5, fill: { color: C.accent2 }, line: { color: "FFFFFF", width: 3 }, objectName: "dot" });
    text(s, tl[i][0], { x, y: 1.9, w: 3.6, h: 0.6, fontSize: 22, bold: true, align: "center", color: C.accent1, fontFace: THEME.headFontFace });
    card(s, x, 3.6, 3.6, 2.6);
    text(s, [{ text: tl[i][1], options: { bold: true, fontSize: 19, color: C.text2, breakLine: true } },
             { text: tl[i][2], options: { fontSize: 15 } }], { x: x + 0.25, y: 3.8, w: 3.1, h: 2.2 });
  }
  s.addNotes("Nguồn: blog Tor Project (04/05/2022 và 02/09/2022) và tor-spec (Proposal 324, Proposal 329). Phiên bản tor đầu tiên có Conflux chưa được nhóm kiểm chứng nên không ghi trên slide.");

  // ================================================================== 17. Demo (trước phần mô phỏng; thứ tự 2 → 3 → 1 cũ, chốt 07/12/2026)
  s = add("CONTENT", "Demo: Tor hoạt động thực tế ra sao", "Demo");
  const demo = [["FaWifi", "Tor Browser + Wireshark", "Chỉ thấy kết nối TLS tới Guard, không thấy tên miền đích"],
                ["FaLock", "Onion service tự dựng", "Tạo địa chỉ .onion v3 và truy cập qua Tor Browser"],
                ["FaTerminal", "Shadow: mạng Tor nhỏ", "1 authority, 2 exit, 4 relay, client; 30 phút mô phỏng, 20 stream thành công"]];
  for (let i = 0; i < 3; i++) {
    const x = 0.7 + i * 4.05;
    card(s, x, 1.6, 3.75, 4.3);
    text(s, `${i + 1}`, { x: x + 0.25, y: 1.75, w: 0.8, h: 0.9, fontSize: 44, bold: true, color: C.accent2, fontFace: THEME.headFontFace });
    await iconCircle(s, x + 2.6, 1.85, 0.8, demo[i][0], C.accent1);
    text(s, [{ text: demo[i][1], options: { bold: true, fontSize: 19, color: C.text2, breakLine: true } },
             { text: demo[i][2], options: { fontSize: 16 } }], { x: x + 0.3, y: 2.95, w: 3.15, h: 2.8 });
  }
  text(s, "Có video quay sẵn dự phòng nếu demo trực tiếp gặp sự cố", { x: 0.7, y: 6.2, w: 11.9, h: 0.4, italic: true, fontSize: 14, color: C.accent5 });
  s.addNotes("Mở đầu: \"Trước khi vào phần mô phỏng, nhóm demo nhanh xem Tor hoạt động thực tế ra sao: người quan sát mạng thấy gì, và máy chủ ẩn danh thế nào.\" (1) Tor Browser + Wireshark: so với Firefox thường, chỉ thấy TLS tới một Guard, không thấy tên miền (minh hoạ slide \"Không relay nào biết cả hai đầu\"). (2) Onion service: đã bật sẵn máy chủ web và tor trước buổi thuyết trình, chỉ mở file hostname và truy cập (minh hoạ slide onion service v3). (3) Shadow: chạy 01_example.sh trong cửa sổ container mở sẵn. Câu chuyển sang phần mô phỏng: \"Vừa rồi là mạng Tor thật. Còn đây là mạng Tor chạy hoàn toàn trên máy này; nhóm phóng to chính cách này lên để làm thí nghiệm.\"");

  // ================================================================== 18. Why simulate + tools
  s = add("CONTENT", "Vì sao mô phỏng, và mô phỏng bằng gì", "Mô phỏng");
  const tools = [["FaProjectDiagram", "Shadow", "Mô phỏng sự kiện rời rạc, chạy chương trình tor thật trong mạng ảo"],
                 ["FaDatabase", "tornettools", "Sinh mạng Tor thu nhỏ từ dữ liệu Tor Metrics thật"],
                 ["FaTachometerAlt", "TGen", "Tạo lưu lượng nền và đo hiệu năng"],
                 ["FaSearch", "OnionTrace", "Ghi sự kiện BW, CIRC (đường đi của circuit)"]];
  for (let i = 0; i < 4; i++) {
    const x = 0.7 + i * 3.05;
    card(s, x, 1.65, 2.8, 3.6);
    await iconCircle(s, x + 0.95, 1.95, 0.9, tools[i][0], i === 0 ? C.accent3 : C.accent1);
    text(s, tools[i][1], { x: x + 0.15, y: 3.0, w: 2.5, h: 0.5, fontSize: 20, bold: true, align: "center", color: C.text2 });
    text(s, tools[i][2], { x: x + 0.25, y: 3.55, w: 2.3, h: 1.6, fontSize: 15, align: "center" });
  }
  card(s, 0.7, 5.55, 11.9, 1.1, "F7E7CC");
  text(s, "Tor Project khuyến cáo dùng mạng thử nghiệm cô lập (Chutney, Shadow) thay vì thí nghiệm trên mạng công khai, vì có nguy cơ xâm phạm quyền riêng tư của người dùng thật.",
       { x: 1.0, y: 5.65, w: 11.3, h: 0.9, fontSize: 16, valign: "middle", color: C.text2 });
  s.addNotes("Nguồn: research.torproject.org/tools. Shadow v3.3.0; tornettools (Jansen et al., USENIX Security 2021).");

  // ================================================================== 19. Environment fig
  s = add("CONTENT", "Môi trường: Shadow trong Docker trên Kali");
  fig(s, "dd/png/fig_simulation.png", 0.6, 1.4, 12.1, 5.45, "Kiến trúc môi trường mô phỏng");
  s.addNotes("Shadow chỉ hỗ trợ chính thức Ubuntu 22.04/24.04, Debian 12/13, Fedora 42 nên chạy trong Docker Ubuntu 24.04 với --shm-size lớn và seccomp=unconfined. Máy chính 24 GB RAM. README tornettools: mạng 1% chạy 60 phút có thể cần tới 30 GiB RAM, nên chọn quy mô 0,1–0,5%.");

  // ================================================================== 20. Experiments
  s = add("CONTENT", "Ba thí nghiệm mô phỏng");
  const exps = [["FaChartLine", "(a) Ảnh hưởng của tải", ["network_scale: 0,001 – 0,005", "load_scale: 1,0 · 1,5 · 2,0", "Đo: TTFB, TTLB, thông lượng, lỗi"]],
                ["FaUserShield", "(d2) Kẻ tấn công nắm f", ["f = 5%, 10%, 20% ở Guard và Exit", "Circuit có cả Guard và Exit bị nắm", "So với lý thuyết g × e"]],
                ["FaShieldAlt", "(g) Có và không có guard", ["G0: UseEntryGuards 0 (mặc định)", "G1: UseEntryGuards 1, cùng seed", "Client bị lộ ≥ 1 lần theo thời gian"]]];
  for (let i = 0; i < 3; i++) {
    const x = 0.7 + i * 4.05;
    card(s, x, 1.6, 3.75, 4.5);
    await iconCircle(s, x + 0.3, 1.85, 0.8, exps[i][0], [C.accent3, C.accent4, C.accent1][i]);
    text(s, exps[i][1], { x: x + 0.3, y: 2.85, w: 3.2, h: 0.6, fontSize: 19, bold: true, color: C.text2, valign: "middle" });
    text(s, bullets(exps[i][2]), { x: x + 0.3, y: 3.6, w: 3.2, h: 2.4, fontSize: 15 });
  }
  text(s, "tornettools mặc định tắt guard của client, nên (a) và (d2) là trường hợp không guard",
       { x: 0.7, y: 6.3, w: 11.9, h: 0.4, italic: true, fontSize: 14, color: C.accent5 });
  s.addNotes("(d2) dùng lại dữ liệu của (a): đọc sự kiện CIRC từ OnionTrace, chọn ngẫu nhiên relay tới khi đủ f băng thông, lặp 30 lần. tornettools ghi UseEntryGuards 0 vào conf/tor.client.torrc cho mọi client, nên (a) và (d2) mô phỏng client không có guard. (g) bật lại guard (UseEntryGuards 1) ở run mới cùng seed để so sánh. Theo tor manual, guard được bật mặc định vì đổi relay liên tục làm tăng khả năng kẻ tấn công quan sát được một phần đường đi.");

  // Khung chờ biểu đồ kết quả: thay bằng fig(...) khi đã có hình trong sim/results/
  const slot = (x, y, w, h, label, name) => {
    s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w, h, fill: { color: "FFFFFF" }, line: { color: C.accent5, width: 1.5, dashType: "dash" }, rectRadius: 0.12, objectName: name });
    text(s, label, { x: x + 0.3, y: y + 0.1, w: w - 0.6, h: h - 0.2, fontSize: 15, italic: true, align: "center", valign: "middle", color: C.accent5 });
  };

  // ================================================================== 21. Results (a), (d2)
  s = add("CONTENT", "Kết quả (a) và (d2)");
  fig(s, "results/a_perf.png", 0.5, 1.5, 7.6, 3.04, "Thời gian tải 1 MiB, 5 MiB và dựng circuit theo mức tải");  // người dùng duyệt 06/12/2026
  text(s, bullets(["Tải ×1,5 và ×2: lỗi 0%, dựng circuit ~0,58 s", "Goodput lượt tải 5 MiB: 37,1 → 32,4 Mbit/s (−13%)", "Hai seed chênh nhau nhiều hơn các mức tải (tải 1 MiB)"]),
       { x: 0.6, y: 4.65, w: 7.4, h: 1.5, fontSize: 15 });
  card(s, 8.4, 1.55, 4.3, 4.6);
  text(s, "(d2) Circuit bị lộ: mô phỏng so với g × e", { x: 8.65, y: 1.7, w: 3.8, h: 0.8, fontSize: 16, bold: true, color: C.text2 });
  const dh = (t) => ({ text: t, options: { bold: true, color: "FFFFFF", fill: { color: H.dk2 }, fontSize: 15, align: "center" } });
  const drows = [[dh("f"), dh("Mô phỏng"), dh("g × e")], ["5%", "1,52%", "1,58%"], ["10%", "2,84%", "2,84%"], ["20%", "7,13%", "7,14%"]];
  s.addTable(drows.map((r, i) => r.map(c => typeof c === "string"
      ? { text: c, options: { fontSize: 15, color: H.dk1, align: "center", fill: { color: i % 2 ? "FFFFFF" : H.lt2 } } } : c)),
    { x: 8.65, y: 2.6, w: 3.8, colW: [0.9, 1.45, 1.45], rowH: 0.5, border: { type: "solid", pt: 0.75, color: "D9CCEA" }, valign: "middle", margin: 0.05, objectName: "d2-table" });
  text(s, "Trung bình 6 run × 30 lần chọn; khớp ở cả 3 mức tải (lệch ≤ 0,12 điểm %)", { x: 8.65, y: 4.8, w: 3.8, h: 1.1, fontSize: 13, color: C.text1 });
  text(s, "Tải tăng làm chậm nhẹ lượt tải lớn; rủi ro bị lộ chỉ phụ thuộc băng thông kẻ tấn công nắm",
       { x: 0.7, y: 6.3, w: 11.9, h: 0.4, italic: true, fontSize: 14, color: C.accent5 });
  s.addNotes("Mạng 0,5%, 2 lần lặp mỗi mức tải. (a): số liệu từ perfclient, mỗi chỉ số là trung vị trong run rồi lấy trung bình 2 lần lặp. Tải 1,0/1,5/2,0: lỗi 0%; dựng circuit 0,58 s; goodput lượt tải 5 MiB 37,1/33,8/32,4 Mbit/s, giảm ở cả hai seed; tải 5 MiB 3,01/3,20/3,17 s. Thời gian tải 1 MiB: seed 2 chậm hơn seed 1 khoảng 0,35 s ở mọi mức tải, nên cấu trúc mạng (do seed quyết định) ảnh hưởng nhiều hơn tải. Chi phí mô phỏng tăng: 88 → 141 phút, RAM 15,1 → 22,3 GB. (d2): chọn ngẫu nhiên relay tới khi đủ f băng thông ở Guard và Exit, 30 lần; tỉ lệ circuit có cả Guard và Exit của kẻ tấn công khớp g × e (g, e là băng thông thực tế, lớn hơn f vì mạng nhỏ). f tăng 4 lần thì rủi ro tăng gần 5 lần. Mức tải không ảnh hưởng vì tor chọn relay theo trọng số băng thông trong consensus.");

  // ================================================================== 22. Results (g)
  s = add("CONTENT", "Kết quả (g): có guard và không guard");
  fig(s, "results/g_time.png", 0.5, 1.5, 8.0, 4.6, "Tỉ lệ client bị lộ ít nhất một lần theo thời gian, f = 10%");
  card(s, 8.8, 1.55, 3.9, 4.5);
  text(s, "Client bị lộ sau ~1 giờ (f = 10%)", { x: 9.05, y: 1.75, w: 3.4, h: 0.8, fontSize: 16, bold: true, color: C.text2 });
  text(s, "98%", { x: 9.05, y: 2.55, w: 1.7, h: 0.8, fontSize: 40, bold: true, color: C.accent4 });
  text(s, "không guard", { x: 10.75, y: 2.7, w: 1.8, h: 0.5, fontSize: 15, color: C.text1 });
  text(s, "18%", { x: 9.05, y: 3.4, w: 1.7, h: 0.8, fontSize: 40, bold: true, color: C.accent3 });
  text(s, "có guard", { x: 10.75, y: 3.55, w: 1.8, h: 0.5, fontSize: 15, color: C.text1 });
  text(s, bullets(["Circuit bị lộ: cả hai ≈ g × e (2,7% và 3,1%)", "Mỗi client G1 chỉ dùng 1 Guard"]),
       { x: 9.05, y: 4.4, w: 3.45, h: 1.5, fontSize: 14 });
  text(s, "Guard không giảm số circuit bị lộ, nhưng giữ phần lớn client an toàn suốt phiên",
       { x: 0.7, y: 6.3, w: 11.9, h: 0.4, italic: true, fontSize: 14, color: C.accent5 });
  s.addNotes("Mạng 0,5%, tải 1,0, 2 lần lặp × 30 lần chọn kẻ tấn công, mốc 0 là circuit đầu tiên. Không guard (G0): 44% client bị lộ sau 5 phút, 75% sau 10 phút, 98% cuối phiên. Có guard (G1): lên 18% trong 5 phút đầu rồi đứng yên; con số này gần bằng g thực tế ở vị trí Guard (18,3%), vì client chỉ bị lộ khi guard của nó thuộc kẻ tấn công. Tỉ lệ circuit bị lộ của cả hai nhóm bám sát g × e của chính nhóm đó (G0 2,69% so với 2,67%; G1 3,13% so với 3,14%). Giới hạn: mỗi tiến trình client đại diện 100 người dùng; mô phỏng 1 giờ trong khi guard dùng tới 120 ngày; mạng nhỏ nên g thực tế lớn hơn mức f mục tiêu.");

  // ================================================================== 23. Conclusion
  s = add("CLOSING_DARK", "Kết luận", "Kết luận");
  const concl = [["Đã làm", ["Phân tích quyền riêng tư, ẩn danh và giới hạn", "Phân tích kiến trúc, giao thức Tor (đối chiếu đặc tả)", "Dựng môi trường mô phỏng Shadow + tornettools", "Thí nghiệm hiệu năng (a), tương quan (d2), guard (g)"]],
                 ["Hướng phát triển", ["Thêm relay độc hại mới vào mạng (d1)", "So sánh với công cụ chọn đường TorPS", "Đo ảnh hưởng của congestion control, Conflux"]]];
  for (let i = 0; i < 2; i++) {
    const x = 0.7 + i * 6.1;
    s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y: 1.6, w: 5.8, h: 5.05, fill: { color: "4A3266" }, line: { type: "none" }, rectRadius: 0.12, objectName: "dark-card" });
    text(s, concl[i][0], { x: x + 0.35, y: 1.85, w: 5.1, h: 0.6, fontSize: 24, bold: true, color: C.accent2, fontFace: THEME.headFontFace });
    text(s, bullets(concl[i][1], { color: "FFFFFF", paraSpaceAfter: 10 }), { x: x + 0.35, y: 2.6, w: 5.1, h: 3.9, fontSize: 20, color: C.background1 });
  }
  s.addNotes("Nhấn mạnh: Tor mạnh khi kẻ tấn công không nắm cả hai đầu; thí nghiệm (d2) lượng hoá rủi ro này.");

  // ================================================================== 24. Thanks
  s = add("TITLE_DARK", null);
  s.addText("Cảm ơn thầy và các bạn đã lắng nghe", { placeholder: "title" });
  s.addText("Hỏi & đáp", { placeholder: "body" });
  text(s, [
    { text: "Tài liệu chính: ", options: { bold: true } },
    { text: "Dingledine et al., \"Tor: The second-generation onion router\", USENIX Security 2004 · Tor specifications (spec.torproject.org) · Jansen et al., \"Once is never enough\", USENIX Security 2021 · Tài liệu Shadow (shadow.github.io)" },
  ], { x: 0.8, y: 5.6, w: 11.7, h: 1.2, fontSize: 14, color: C.accent6 });

  await pres.writeFile({ fileName: OUT });
  if (process.env.APPLY_THEME) {
    const { applyTheme } = require(process.env.APPLY_THEME);
    await applyTheme(OUT, THEME);
  } else {
    console.warn("APPLY_THEME chưa đặt: màu theme sẽ là bảng màu mặc định của Office cho các màu scheme.");
  }
  console.log("Wrote", OUT);
})().catch(e => { console.error(e); process.exit(1); });
