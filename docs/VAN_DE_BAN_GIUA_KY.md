# Các vấn đề còn tồn tại trong báo cáo giữa kỳ (cần xử lý trước/trong bản cuối kỳ)

Cập nhật: 05/12/2026 · Người tổng hợp: agent chính (quản lý dự án); từ 05/12 phiên làm việc trên Kali cập nhật dần

**Hạn nộp tất cả (báo cáo, slide, demo): 12/12/2026.** Hạn chót mô phỏng: 09/12/2026. Thực tế Dũng làm toàn bộ; phân công trong báo cáo (Bảng 6.1) chỉ để trình bày.

## Hướng dẫn cho phiên xử lý

- Đọc `CLAUDE.md` trước. Đặc biệt lưu ý **quy tắc kiểm chứng nguồn**: mọi thông tin kỹ thuật phải được kiểm tra lại với nguồn chính thức **tại thời điểm sửa**, rồi ghi vào `references/verified-facts.md` kèm ngày truy cập.
- Không sửa trực tiếp `.docx` / `.pptx`. Hãy sửa file nguồn rồi dựng lại theo thứ tự:
  1. hình (`report/figures/src/make_figures.py`, rồi `render_png.ps1`);
  2. báo cáo (`report/src/build_report.py`, rồi `update_fields.ps1`);
  3. slide (`slides/src/build_slides.js`, rồi `export_pdf.ps1`).
- Báo cáo giữa kỳ đã được viết ngày 15/11/2026. **Bản cuối kỳ chưa được làm**: nên tạo `report/src/content_final.txt` từ `content_midterm.txt` và dựng bằng `--kind=final`. Bản giữa kỳ thì để nguyên như đã nộp.
- Mỗi mục bên dưới có trạng thái: ☐ chưa làm · ◐ đang làm · ☑ xong. Khi xử lý xong mục nào, cập nhật trạng thái mục đó ngay trong file này.

---

## A. Thông tin sai hoặc đã lỗi thời

### A1. Số directory authority ☑ (báo cáo cuối kỳ, slide, hình mới, CLAUDE.md: xong 01/12/2026; `make_figures.py` cũ không còn được dùng nên để nguyên)

**Đã xử lý (01/12/2026, phiên phụ):** kiểm chứng lại bằng `git clone` nhánh main của tor (HEAD eb9e11d, 30/11/2026): đúng 9 authority bỏ phiếu + Serge (cờ `bridge`); lịch sử commit khớp 81b703c / 471ec9c / 1472b4c. Đã sửa: `report/src/content_final.txt` mục 3.2.3 (đúng câu đề xuất bên dưới) và mục tham khảo `tor-authdirs` (commit 1472b4cc, truy cập 01/12/2026); `slides/src/build_slides.js` slide 7 (ô "9 + 1" và ghi chú người nói); `references/verified-facts.md` (dòng cũ ghi "lỗi thời từ 17/11/2026", thêm dòng mới). Hình kiến trúc mới (`dd/fig_architecture`) đã ghi "9 máy chủ". **Chưa sửa** (ngoài phạm vi phiên): `CLAUDE.md` mục Accuracy rule; `make_figures.py` (hình cũ, không còn dùng trong bản cuối kỳ). Số authority ký consensus trên mạng thật vẫn chưa kiểm chứng.

**Hiện trạng:** đồ án ghi "8 directory authority + 1 bridge authority". Con số này đúng khi kiểm tra ngày 15/11/2026, nhưng đến nay đã lỗi thời.

**Bằng chứng** (agent chính đã kiểm tra lại ngày 01/12/2026):
- Nguồn: file `src/app/config/auth_dirs.inc`, nhánh main của tor.
  https://gitlab.torproject.org/tpo/core/tor/-/blob/main/src/app/config/auth_dirs.inc
- Hiện file có **9 authority bỏ phiếu** (moria1, tor26, dizum, gabelmoo, dannenberg, maatuska, longclaw, faravahar, sekhmet) và **1 bridge authority** (Serge).
- Lịch sử commit của file:
  - `81b703c0` (08/11/2026): xoá bastet;
  - `471ec9ca` (12/11/2026): đổi IP của maatuska;
  - `1472b4cc` (17/11/2026): thêm sekhmet.

**Lưu ý về phạm vi:** đây là danh sách **ghi cứng trong mã nguồn nhánh main**. Các bản tor đã phát hành có thể chưa có sekhmet. Danh sách này cũng không cho biết bao nhiêu authority đang thực sự ký consensus trên mạng thật. Muốn ghi con số của mạng thật thì phải đếm số dòng `dir-source` trong consensus mới nhất (lấy tại collector.torproject.org/recent/relay-descriptors/consensuses/). Ngày 01/12 agent chính thử tải nhưng kết nối thất bại, nên phần này **chưa kiểm chứng**.

**Cách ghi đề xuất:**
> Theo mã nguồn tor (nhánh main, commit 1472b4cc ngày 17/11/2026), danh sách gồm 9 directory authority (moria1, tor26, dizum, gabelmoo, dannenberg, maatuska, longclaw, faravahar, sekhmet) và 1 bridge authority (Serge). Danh sách này thay đổi theo thời gian: trong tháng 11/2026, bastet bị xoá và sekhmet được thêm vào.

Bỏ cách nói "không phải 9 như nhiều tài liệu cũ": đó là suy luận, không có nguồn.

**Những chỗ cần sửa:**

| Vị trí | Nội dung hiện tại |
|---|---|
| `report/src/content_midterm.txt`, mục 3.2.3 (khi tạo bản cuối kỳ) | "danh sách gồm 8 authority (moria1, ...)" |
| `report/figures/src/make_figures.py`, hàm `fig_architecture` | "8 máy chủ tin cậy (moria1, tor26, gabelmoo, ...)" |
| `slides/src/build_slides.js`, slide 7 | ô "8 + 1" (dòng `const stats = ...`) |
| `slides/src/build_slides.js`, ghi chú slide 7 | "...liệt kê 8 directory authority và 1 bridge authority (Serge)" |
| Slide 8 | dùng ảnh `fig_architecture.png`: tự đúng khi dựng lại hình rồi dựng lại slide |
| `references/verified-facts.md` | dòng "Danh sách directory authority..."; giữ dòng cũ, ghi chú "lỗi thời từ 17/11/2026", thêm dòng mới |
| `CLAUDE.md`, mục Accuracy rule | "lists **8** directory authorities + 1 bridge authority, not 9" |
| Các file đã dựng | `fig_architecture.png/.svg/.drawio`, `.docx/.pdf` báo cáo, `.pptx/.pdf` slide: chỉ cần dựng lại |

### A2. Hình 3.1: mũi tên từ Bridge chỉ vào Guard là sai ☑

**Đã xử lý (01/12/2026):** hình mới vẽ Bridge → Middle, nhãn "thay Guard". Đã kiểm chứng guard-spec (state-instances: khi bật `UseBridges` tập {GUARDS} được thay bằng danh sách bridge; guard-selection: guard là nút duy nhất client nối trực tiếp, circuit exit 3 chặng) và ghi vào `verified-facts.md`. Mục 3.2.4 của `content_final.txt` đã thêm câu "Khi dùng bridge, bridge thay cho Guard làm chặng vào; đường đi vẫn 3 chặng" kèm câu dẫn guard-spec.

- Hình hiện tại khiến người xem hiểu đường đi có 4 chặng: Bridge → Guard → Middle → Exit.
- Phiên phụ cho biết guard-spec ghi rằng khi bật `UseBridges`, danh sách bridge **thay thế** tập guard. Nghĩa là bridge chính là chặng vào, đường đi vẫn 3 chặng: Bridge → Middle → Exit. **Cần kiểm chứng lại câu này trong guard-spec trước khi sửa.**
- Cách sửa: mũi tên từ Bridge chỉ vào Middle, kèm nhãn "Bridge thay cho Guard".
- Trong bài (mục 3.2.4 Bridge) thêm câu: *khi dùng bridge, bridge thay cho Guard làm chặng vào; đường đi vẫn 3 chặng.*

---

## B. Hình thiếu giải thích trong bài

Phiên phụ đã rà toàn bộ 7 hình. Hình nào cũng có chú thích và được nhắc tới trong bài, nhưng mức giải thích không đều.

| Mục | Hình | Vấn đề | Đề xuất | Trạng thái |
|---|---|---|---|---|
| B1 | 3.1 Kiến trúc tổng thể | Chỉ có một câu tóm tắt; bài không nhắc các số ①–④ trên hình | Thêm đoạn "cách đọc hình" theo đúng ①–④ | ☑ `content_final.txt`, ngay sau Hình 3.1: 4 gạch đầu dòng ①–④ + câu về nhánh bridge |
| B2 | 3.3 Mã hoá nhiều lớp | Bài dùng K1, K2, K3 từ mục 3.3.3, nhưng đến mục 3.4.3 mới giải thích cách tạo các khoá này | Thêm câu báo trước: K1–K3 là khoá chung giữa client và từng relay, tạo bằng bắt tay ntor (xem mục 3.4.3) | ☑ đầu mục 3.3.3 của `content_final.txt` |
| B3 | 3.6 Onion service | Bài chỉ ghi "gồm 8 bước như Hình 3.6"; 8 bước chỉ có trong khung chú thích của hình | Viết 8 bước thành danh sách đánh số ngay trong bài, khớp số trên hình | ☑ mục 3.4.6 của `content_final.txt`: 3 nhóm Chuẩn bị (1–2) / Tìm (3) / Hẹn gặp (4–8), mỗi bước một dòng "Bước n: ..." (builder chỉ có gạch đầu dòng, không có danh sách số tự động); đã kiểm chứng từng message trong rend-spec |
| B4 | 4.1 Môi trường mô phỏng | Đoạn sau hình chỉ nói vì sao dùng Docker | Thêm đoạn đọc hình theo luồng: dữ liệu Tor Metrics → tornettools → Shadow → log → biểu đồ và script (d2) | ☑ ngay sau Hình 4.1 của `content_final.txt` |

Nên làm phần B cùng lúc với phần C, để chữ trong bài khớp với hình sau khi sửa.

## C. Hình khó hiểu với người mới

| Mục | Hình | Vấn đề | Đề xuất | Trạng thái |
|---|---|---|---|---|
| C1 | Kiến trúc tổng thể | Mũi tên ② trông như "gửi lên", trong khi ý là "tải về"; "directory cache" được nhắc nhưng không vẽ; ô Bridge Authority không nối với gì | Đảo chiều ②; nối Bridge Authority với Bridge (nhãn "phát địa chỉ bridge"); thêm chú thích màu | ☑ (hình mới trong `report/figures/dd/`, đã duyệt 01/12) |
| C2 | Mã hoá nhiều lớp | K1–K3 không được giải thích trong hình; mũi tên giữa các cột không có nhãn | Thêm dòng giải thích K1–K3; ghi nhãn "Guard gỡ lớp K1"... lên mũi tên | ☑ (hình mới trong `report/figures/dd/`, đã duyệt 01/12) |
| C3 | Dựng circuit (ntor) | Sơ đồ dày; trên slide chữ chỉ còn khoảng 8pt | Làm thêm bản rút gọn 3 bước cho slide; giữ bản chi tiết trong báo cáo | ☑ (hình mới trong `report/figures/dd/`, đã duyệt 01/12) |
| C4 | Onion service | Người xem phải dò 8 số với bảng bên dưới; đường 5 cắt đường 2 | Tô màu theo 3 giai đoạn: Chuẩn bị (1–2), Tìm (3), Hẹn gặp (4–8) | ☑ (hình mới trong `report/figures/dd/`, đã duyệt 01/12) |
| C5 | Tất cả | Khi in trong báo cáo, chữ trong hình chỉ khoảng 7pt (canvas rộng 1600px, chữ 22–24px) | Cân nhắc tăng cỡ chữ trong hình, hoặc chấp nhận vì slide dùng bản lớn | ☐ |

---

### C6. Vẽ lại toàn bộ sơ đồ bằng skill `diagram-design` ☑ (01/12/2026: đã xuất PNG và thay vào báo cáo cuối kỳ và slide)

> **Quy ước trình bày (màu, font, cỡ chữ, nét, đánh số, ngoại lệ, quy trình dựng và xuất hình) nay nằm ở [`DESIGN-SYSTEM.md`](DESIGN-SYSTEM.md) trong thư mục `docs/` (03/12/2026). File đó là nguồn chuẩn.** Phần bên dưới chỉ còn là lịch sử quyết định. Nếu có chỗ khác nhau, làm theo `DESIGN-SYSTEM.md`.

**Kết quả tích hợp (01/12/2026, phiên phụ):**
- PNG 2560×1440 (chỉ phần `<svg>`, font Geist qua Google Fonts, Edge headless `--force-device-scale-factor=2`): `report/figures/dd/png/fig_*.png` (7 file). Script xuất nằm ngoài repo (scratchpad); cách làm: trang tạm chỉ chứa svg 1280×720, body không lề.
- Báo cáo cuối kỳ: `report/src/content_final.txt` → `report/BaoCao_CuoiKy_Nhom6.docx` + `.pdf` (38 trang). 7 dòng chèn hình trỏ `dd/png/...`, số và tên hình giữ nguyên. Bản giữa kỳ không đổi.
- Slide: `slides/src/build_slides.js` trỏ `dd/png/...`; slide 10, 13, 14, 15 đổi sang bố cục hình 16:9 bên trái (8,7 × 4,9 in) + thẻ bên phải; slide 14 đánh số thẻ "1 / 2–3 / 4" khớp huy hiệu trong hình; ghi chú slide 15 liệt kê 8 bước theo 3 giai đoạn. Slide 8, 11, 18 giữ khung cũ (hình tự co theo 16:9). Dựng với `APPLY_THEME`; 22 slide, đã xem PDF.
- C5 (cỡ chữ khi in): hình rộng 15,5 cm trong báo cáo, nên tên khối 24px ≈ 8pt, nhãn 18px ≈ 6pt khi in. Đọc được nhưng nhỏ; chưa xử lý.

- **Yêu cầu của người dùng (01/12/2026):** các sơ đồ hiện tại chưa đạt. Cần vẽ lại bằng skill `diagram-design`, kết quả là file HTML/SVG kèm bản xuất PNG.
- **Cách làm:** vẽ thử 1 hình trước để người dùng duyệt kiểu dáng, sau đó mới làm các hình còn lại. Khi vẽ lại, sửa luôn các lỗi ở A1 (số authority), A2 (bridge thay cho Guard) và C1–C4.
- **Quyết định đã chốt (01/12/2026):**
  - **Bảng màu theo slide.** Được lưu thành profile `nt140-tor` tại `~/.diagram-design/profiles/nt140-tor.md`. File `.diagram-design` ở gốc repo (`profile: nt140-tor`) để các phiên sau tự dùng đúng profile này.
    - Ánh xạ màu: paper `#f6f3fa`, ink `#1f1530`, muted `#5e4f77`, soft `#665a7e`, link `#6a3d9a` (màu tím của slide), accent `#9a5700`.
    - Accent là màu vàng cam `#E8A33D` của slide được làm đậm, vì bản gốc chỉ đạt độ tương phản 1,96:1, không đủ cho chữ.
    - Profile `default.md` (bản gốc của skill) được giữ lại để khôi phục khi cần.
  - **Khổ hình:** slide 16:9 (viewBox 1280×720, bộ cỡ chữ cho trình chiếu: tên khối 16px, nhãn 12px).
  - **Không đặt tiêu đề bên trong hình**, vì báo cáo và slide đã có tiêu đề riêng. Font Instrument Serif không có dấu tiếng Việt, trong khi Geist và Geist Mono có (đã kiểm tra trên Google Fonts).
  - **Hình vẽ thử:** kiến trúc tổng thể, loại Architecture, 8 khối.
    - Đã sửa A1 (ghi 9 máy chủ), A2 (Bridge → Middle, nhãn "thay cho Guard") và C1 (mũi tên ② đi từ authority về người dùng).
    - Lược bỏ khỏi hình: Bridge Authority/BridgeDB, tên từng authority, các cờ relay. Những nội dung này để lời giải thích trong bài.
- **Kết quả vẽ thử:** `report/figures/dd/fig_architecture.html`.
  - Đã qua `self_check.py` và `verify_geometry.py` của skill (0 lỗi). Đã xem bản render bằng Edge headless.
  - Script `export_png.py` của skill cần Playwright, máy này chưa cài. Khi xuất PNG chính thức thì cài Playwright, hoặc dùng Edge headless.
- **Điều chỉnh cho máy chiếu (01/12/2026, theo yêu cầu người dùng: ngồi cuối lớp vẫn đọc được, màu không bị nhạt khi chiếu):**
  - **Cỡ chữ nâng vượt mức "presentation" của skill.** Đây là chủ động lệch khỏi quy tắc của skill, và `self_check` vẫn đạt.

    | Thành phần | Skill quy định | Bản cho máy chiếu |
    |---|---|---|
    | Tên khối | 16px | 24px |
    | Nhãn phụ, nhãn mũi tên | 12px | 18px |
    | Chú thích | 7–11px | 16px |

  - **Bỏ nhãn loại 8px trên từng khối** (CLIENT, RELAY...), vì tên khối đã đủ rõ.
  - **Chữ phụ dưới tên khối** (ví dụ "chặng vào"): màu đen (ink `#1f1530`), không dùng màu xám muted.
  - **Nhãn vùng ("Mạng relay công khai")**: 22px, đậm 600, màu muted.
  - **Nhãn mũi tên và nhãn vùng giữ màu xám tím (muted)**: người dùng đã xác nhận ngày 01/12/2026. Riêng nhãn trên mũi tên ra Internet dùng màu link (tím).
  - **Chú thích ở đáy hình**: 20px, bỏ chữ "Chú thích", mỗi mục tối đa khoảng 20 ký tự.
  - **Đánh số bước 1–4 bằng huy hiệu tròn**, khớp với ①–④ sẽ dùng trong lời giải thích của báo cáo.
  - **Làm đậm các chi tiết dễ mất khi chiếu:**
    - nét kẻ: 1–1,2px → 1,6–2,4px;
    - viền vùng: độ đậm 10% → 28%;
    - khối Bridge: viền độ đậm 20% → màu muted đậm, nét đứt 6,4;
    - viền khối Website: 30% → 50%.
  - **Bảng màu giữ nguyên:** các màu chữ đều đạt từ 5:1 trở lên trên nền.
  - **Áp dụng cùng quy ước này cho 6 hình còn lại.**
- **6 hình còn lại (01/12/2026, phiên phụ): người dùng đã duyệt cả 6 ngày 01/12/2026**, kèm 2 ngoại lệ so với quy tắc của skill: hình onion service tô 3 màu theo giai đoạn, và giữ nguyên tên lệnh dài như `ESTABLISH_RENDEZVOUS`. Agent chính đã kiểm tra lại: chạy lại 2 bước kiểm tra cho cả 7 hình (0 lỗi), xem từng bản render, và xác nhận bước EXTENDED2 trong tor-spec. Tất cả nằm trong `report/figures/dd/`, sinh bằng `python gen_dd.py`. Đã qua `self_check.py` và `verify_geometry.py` (0 lỗi mỗi hình), đã soát bằng Edge headless.

  | File | Loại hình | Ghi chú, nội dung đã cắt |
  |---|---|---|
  | `fig_circuit.html` | Architecture | 5 khối + thẻ "Biết"/"Không biết" dưới mỗi khối. Hai ô điểm nhấn là Guard ("ai") và Exit ("đi đâu"). Câu chốt ở đáy hình. |
  | `fig_onion_layers.html` | Nested (4 hàng lồng lớp) | **Sửa C2**: mũi tên có nhãn "Guard gỡ lớp K1", "Middle gỡ lớp K2", "Exit gỡ lớp K3"; dòng chú thích giải thích K1–K3 là khoá chung giữa client và từng relay (tạo bằng ntor). |
  | `fig_cell.html` | Layer stack (2 thanh byte) | Đủ các trường và kích thước như verified-facts. Thêm ngoặc "tiêu đề relay: 11 byte" và "509 − 11 − Length" cho Padding (có trong tor-spec). |
  | `fig_telescoping.html` | Sequence (4 lifeline, 12 message) | **Sửa C3**: chỉ còn 4 bước (nối Guard, tới Middle, tới Exit, mở stream), chữ giữ 18–24px. Cắt: lifeline Website, CONNECTED, END; "RELAY_EARLY" chuyển xuống dòng chú thích; chặng Exit → website chỉ ghi trong lời. Hình này dùng được cho cả báo cáo, nên chưa làm bản chi tiết riêng. |
  | `fig_onion_service.html` | Architecture (bố cục K₂,₃) | **Sửa C4**: Client và Service ở hai bên, HSDir/Intro Point/RP ở cột giữa, nên không có đường nào cắt nhau. Màu theo giai đoạn: Chuẩn bị (1–2) màu ink, Tìm (3) màu link, Hẹn gặp (4–8) màu accent. Đủ 8 bước, số in trên huy hiệu. Bỏ bảng 8 bước dưới hình (chuyển vào bài, xem B3). |
  | `fig_simulation.html` | Architecture + vùng lồng | Kali › Docker Ubuntu 24.04; luồng Tor Metrics → tornettools stage/generate → Shadow (tor · tgen · oniontrace) → Log → parse/plot và Script (d2) → kết quả. Cắt: tên tham số generate, danh sách loại dữ liệu CollecTor, RAM của máy. |

  - **Lệch quy tắc của skill (tự quyết):**
    - ở `fig_onion_service`, màu accent phủ 5 mũi tên của giai đoạn Hẹn gặp, vì yêu cầu tô màu theo giai đoạn cần 3 màu phân biệt;
    - nhãn `ESTABLISH_RENDEZVOUS` (20 ký tự) và `ESTABLISH_INTRO` vượt giới hạn 14 ký tự, vì đó là tên lệnh trong spec;
    - các thẻ "Biết"/"Không biết" ở `fig_circuit` và các trường byte ở `fig_cell` không tính là khối riêng.
  - Thông tin mới (BEGIN/DATA, EXTEND2 → CREATE2, 8 bước onion service, mã lệnh 32–37) đã được kiểm chứng và ghi vào `references/verified-facts.md`.
- **Việc tiếp theo:** ~~xuất PNG → thay hình trong báo cáo cuối kỳ và slide, viết B1–B4~~ đã xong 01/12/2026 (xem đầu mục C6).

---

## D. Phần còn trống hoặc chỉ là giữ chỗ (cần cho bản cuối kỳ)

| Mục | Vị trí | Việc cần làm | Phụ thuộc | Trạng thái |
|---|---|---|---|---|
| D1 | Ch5 mục "Kết quả" | Chèn biểu đồ và nhận xét của thí nghiệm (a), (d2) và (g) | Mô phỏng (Dũng) | ☑ 06/12: kết quả (a) (Hình 5.1 `results/a_perf.png`, người dùng duyệt 06/12; Bảng 5.3), (d2) (Bảng 5.4), (g) (Hình 5.2, 5.3, Bảng 5.5); Hình 5.1 cũng ở slide 20 |
| D2 | Ch4 mục 4.3 | Ảnh chụp màn hình cài đặt và kết quả chạy ví dụ Shadow | Dũng | ☑ 06/12: chèn ảnh `screenshots/shot_00_check_env.png`, `shot_01_example.png` thành Hình 4.2, 4.3 |
| D3 | Bảng 4.1 | CPU máy Khoa đang ghi "(Khoa bổ sung)" | Dũng | ☑ 05/12: bảng chỉ còn máy thực nghiệm (i5-12450H, 24 GB, Kali kernel 7.1.5, Docker 29, Shadow 3.3.0, tor 0.4.9.17) |
| D4 | Bảng 5.1 | Chốt quy mô chính thức (0,001–0,005) và số lần lặp (2 hay 3), dựa trên lần chạy thử 0,1% | `wall_seconds`, `peak_used_mem_mb` của run thử | ☑ 05/12: chạy thử 0,001 xong: 41 phút, RAM cả máy cao nhất 11,1 GB, 1,4 GB/run (tgen 596 MB, tor 449 MB, oniontrace 255 MB). **Mạng 0,001 chỉ có 9 relay + 3 authority (3 ứng viên Guard, 3 Exit)** nên kẻ tấn công không chia được thành 5/10/20%: g×e thực tế ~0,11–0,15 ở mọi f. Script d2/g đọc log thật được (12 439 circuit, 200 client). Cần quy mô lớn hơn. **05/12 20:40 người dùng chọn thử 0,005, REPS=2**; mạng 0,005: 46 relay (15 guard, 8 exit, 6 exitguard, 17 middle), 100 markovclient, 100 perfclient, 10 server. `run_one` nay kiểm tra còn ≥ 12 GB trống trước mỗi run và nén log tor/tgen (trừ tgen của perfclient) sau mỗi run. Run đầu bị Ctrl-C lúc 21 phút, chạy lại 21:03. **05/12 22:31 run `a-s0.005-l1.0-r1` xong: 5319 s (88 phút), RAM cả máy cao nhất 15 752 MB, log nén 2451 MB → 837 MB, /data còn 45 GB.** 7 run còn lại × ~89 phút ≈ 10,5 giờ → dự kiến xong ~09:00 06/12, trước hạn 09/12. **Chốt 0,005, REPS=2.** |
| D5 | Ch6, Bảng 6.1 | Các mốc thời gian (17/11, 29/11...) chỉ là giả định ban đầu, đã qua. Cập nhật theo tiến độ và hạn thật | Hạn thật 12/12/2026 | ◐ 05/12: đã viết lại theo hạn 12/12 và phân công đã chốt (Khoa: demo phần 2–3 + video; Hiệp: review, phân tích, câu hỏi vấn đáp). **Cột trạng thái phải cập nhật lần cuối ngày 11/12** |
| D6 | Ch6, mục 6.1, và phần Tóm tắt | Đang ghi theo góc nhìn "giữa kỳ"; cần viết lại thành kết quả cuối cùng | D1 | ☑ 06/12: viết lại Tóm tắt, Mở đầu, 6.1 theo kết quả (a), (d2), (g) |
| D7 | Slide 19–21 (từ 07/12 là slide 20–22, xem D8) | Khung nét đứt chờ biểu đồ | D1 | ◐ 05/12: slide 19 thành "Ba thí nghiệm mô phỏng" (a, d2, g); slide 20 khung kết quả (a), (d2); slide 21 khung kết quả (g). Deck nay 24 slide. Đã `node --check`, chưa dựng trên Windows. 06/12: slide 20 có biểu đồ (a) đã duyệt, số liệu (a) và bảng (d2); slide 21 có biểu đồ (g) và số 98%/18% |
| D8 | Slide, thứ tự trình bày | Người dùng chốt (07/12/2026): demo trực tiếp nằm **ngay sau lý thuyết, trước phần mô phỏng**, thứ tự Tor Browser + Wireshark → onion service → Shadow (phần Shadow dẫn sang "Vì sao mô phỏng") | D7 | ◐ 07/12: `build_slides.js` đã dời slide Demo thành slide 17 ("Demo: Tor hoạt động thực tế ra sao", section "Demo"), đổi thứ tự 3 thẻ, ghi chú người nói có câu mở đầu và câu chuyển; phần mô phỏng thành slide 18–22 (kết quả (a), (d2) là slide 21, (g) là slide 22), slide Kết luận có section riêng; mục lục (slide 2) đổi mục 04 "Demo", 05 "Mô phỏng với Shadow và kết luận" (thêm (g)). `docs/HUONG_DAN_DEMO.md` đã đổi thứ tự phần và thêm câu chuyển. Đã `node --check`. **Còn:** dựng .pptx trên Windows, xem lại slide 2, 17, 21, 22 |

## E. Chưa kiểm chứng hoặc rủi ro

| Mục | Nội dung | Trạng thái |
|---|---|---|
| E1 | Dockerfile và toàn bộ script mô phỏng **chưa được chạy thử trên Linux thật** | ☑ 06/12: đã chạy thật toàn bộ luồng `00`–`06`, `run_priority.sh` (8 run 0,005), (d2), (g) và `collect_results.sh` trên Kali; xem D4, F1 |
| E2 | Tên pluggable transport meek, WebTunnel chưa kiểm chứng (trang tb-manual không truy cập được), nên đồ án chỉ nhắc obfs4 và Snowflake | ☐ (tuỳ chọn) |
| E3 | Phiên bản tor đầu tiên có Conflux chưa kiểm chứng; slide chỉ ghi "Proposal 329" | ☐ (tuỳ chọn) |
| E4 | Số liệu Tor Metrics (9 372 relay, 2 525 bridge, ~3,26 triệu người dùng) lấy ngày 11/11/2026. Bản cuối kỳ có thể cập nhật số mới, ghi rõ ngày | ☐ (tuỳ chọn) |
| E5 | `.gitignore` hiện bỏ qua `CLAUDE.md`. Nếu muốn các thành viên khác (và phiên Claude trên máy khác) dùng được file này thì cần bỏ dòng đó | ☐ (người dùng quyết định) |

---

## F. Thí nghiệm mới: guard (người dùng quyết định làm, 05/12/2026)

### F1. So sánh có guard và không có guard ☑ (06/12: kết quả đã vào Ch5, slide 21)

**Đã duyệt 05/12/2026** (người dùng): số lần lặp của G1 bằng `REPS` của (a) (2 hoặc 3, chốt sau chạy thử); G1 dùng cùng seed với G0; phân tích ở f = 5/10/20%, biểu đồ chính f = 10%; "bị lộ" và cách chọn kẻ tấn công giống (d2) (30 lần). Tên trong báo cáo: **thí nghiệm (g)**, mục 5.3.

**Đã làm (05/12/2026):**
- `04_generate.sh`: biến `GUARDS=1` đổi `UseEntryGuards 0` → `1` trong `conf/tor.client.torrc` của run, ghi `guards=` vào `nt140_params.txt`.
- `run_experiment_g.sh` (G1 + phân tích), `run_priority.sh` (chạy a-l1.0, g1, a-l1.5, a-l2.0 cho mỗi lần lặp, phân tích sau mỗi lần lặp), hàm `run_one` trong `common.sh`.
- `analyze_g.py` (dùng lại hàm của `analyze_d2.py`; mặc định chỉ xét `markovclient`; in số Guard khác nhau/client để kiểm tra guard đã bật) và `tests/test_analyze_g.py` (5 bài, dữ liệu giả lập: G0 lên ~98%, G1 dừng ~11% ở f = 10%). Đã chạy thử toàn bộ luồng shell bằng tornettools giả.
- Báo cáo: mục 5.3, Bảng 5.2, mục Giới hạn. Slide 19, 21.
- **Kết quả lần lặp 1 (06/12/2026, 0,005, f = 10%):** G0 có 14,1 Guard khác nhau/client, G1 đúng 1 → guard đã bật đúng. Tỉ lệ circuit lộ gần như bằng nhau (G0 2,77%, G1 2,55%, lý thuyết g×e 2,77%), nhưng **client bị lộ ≥ 1 lần cuối phiên: G0 99,7%, G1 16,0%** (f = 5%: 96,4% / 12,9%; f = 20%: 100% / 26,0%). (d2) trên 3 run (a): mô phỏng khớp g×e sai lệch ≤ 0,0011.
- **Giới hạn cần ghi vào báo cáo:** mạng 0,005 chỉ có 15 ứng viên Guard và 14 Exit, mỗi relay chiếm phần băng thông lớn, nên khi chọn relay cho tới khi đạt f, phần thực tế g, e vượt f (f = 5% → g ≈ 0,12–0,14; f = 10% → ≈ 0,16–0,18; f = 20% → ≈ 0,25–0,28). So sánh với lý thuyết vẫn đúng vì lý thuyết dùng g×e thực tế; trục x của biểu đồ là f *mục tiêu*.
- `run_experiment_d2.sh` báo lỗi giả vì container không có lệnh `column` (kết quả d2 vẫn đủ); đã sửa 06/12 để in thẳng CSV khi thiếu `column`.
- **Lần lặp 2 (06/12/2026, f = 10%):** client bị lộ ≥ 1 lần: G0 96,7%, G1 20,3%; circuit lộ G0 2,60%, G1 3,70% (lý thuyết 2,58% / 3,67%). 8/8 run xong 06/12 11:17; kết quả trong `sim/results/` (`collect_results.sh` đã sửa để đọc PDF trong `plots/<tên>/`). Lúc 05:07 driver NVIDIA lỗi làm Xorg treo (màn hình đen) nhưng mô phỏng không bị ảnh hưởng.
- **06/12/2026 người dùng đã duyệt** 2 biểu đồ `g_time.png`, `g_circuits.png` (màu G0 `#C8553D`, G1 `#2E8B7A` theo DESIGN-SYSTEM mục 2.2; nhãn trục x đổi thành "Tỉ lệ băng thông mục tiêu mà kẻ tấn công muốn kiểm soát ở mỗi vị trí" theo yêu cầu người dùng, áp dụng cả cho `d2_plot.png`; đã vẽ lại 06/12 19:49 từ log cũ, số liệu không đổi). Bản dùng cho báo cáo/slide là bản vẽ lại sau lần lặp 2 trong `sim/results/`.
- **Đã xong 06/12:** 2 biểu đồ và số liệu đã vào chương 5 và slide 21. Hàng tiêu đề bảng trong docx không còn tô màu (`build_report.py`).

- **Câu hỏi:** cơ chế guard của Tor bảo vệ người dùng trước kẻ tấn công kiểm soát một phần băng thông như thế nào?
- **Kiểm chứng khả thi (05/12/2026, agent chính, đã ghi vào `references/verified-facts.md`):**
  - Tor vẫn hỗ trợ `UseEntryGuards 0|1` cho client, mặc định là 1.
  - **tornettools mặc định tắt guard cho mọi client:** ghi `UseEntryGuards 0` vào `conf/tor.client.torrc`. Hệ quả: thí nghiệm (a) và (d2) hiện tại đều chạy **không có guard**, nên phần mô tả (d2) trong báo cáo phải nói rõ điều này.
- **Thiết kế đề xuất (chờ người dùng duyệt):**
  - G0 (không guard) = dùng lại các run của thí nghiệm (a) ở `load_scale` 1,0.
  - G1 (có guard) = cùng cấu hình, sau `generate` sửa `conf/tor.client.torrc` thành `UseEntryGuards 1`. Chạy 2–3 lần với seed khác nhau.
  - Chỉ số đo:
    1. tỉ lệ circuit bị lộ (dự kiến hai bên gần bằng nhau, xấp xỉ g × e);
    2. **tỉ lệ tiến trình client bị lộ ít nhất một lần theo thời gian**: dự kiến G0 tăng dần, còn G1 dừng ở mức thấp. Đây là điểm chính của thí nghiệm.
  - Việc cần làm:
    - thêm tuỳ chọn bật guard vào `04_generate.sh`;
    - tạo `run_experiment_g.sh`;
    - mở rộng `analyze_d2.py`: đo theo thời gian từ timestamp trong log OnionTrace, vẽ biểu đồ so sánh G0/G1, thêm bài kiểm thử;
    - cập nhật hướng dẫn, Ch5 của báo cáo và slide 19.
- **Giới hạn cần ghi trong báo cáo:**
  - mỗi tiến trình client giả lập 100 người dùng (`--process_scale` 0,01), nên "client" ở đây là tiến trình, không phải từng người;
  - mô phỏng dài 1 giờ, trong khi guard tồn tại tới 120 ngày;
  - ở quy mô 0,001 chỉ có ít tiến trình client, nên cần lặp nhiều lần chọn kẻ tấn công.

---

## G. Sự cố và quyết định khi chạy thật (từ 05/12/2026)

| Mục | Nội dung | Trạng thái |
|---|---|---|
| G1 | Docker 29 mặc định dùng containerd image store, lưu ngoài `data-root` → lần dựng đầu làm đầy ổ `/`. Đã thêm `"features": {"containerd-snapshotter": false}` vào `/etc/docker/daemon.json`; ghi vào hướng dẫn cài đặt | ☑ 05/12 |
| G2 | Ví dụ Shadow cho **20/20** stream, không phải 50/50: tài liệu Shadow v3.3.0 ghi tổng 20 (client 10 + torclient 10). Đã sửa `01_example.sh`, hướng dẫn, `PROJECT-REQUIREMENTS.md`, `CLAUDE.md`, slide demo; ghi `verified-facts.md` | ☑ 05/12 |
| G3 | Các script `.sh` trong git có mode 644 nhưng `run_experiment_a.sh` gọi thẳng `"$HERE/04_generate.sh"` → sẽ lỗi Permission denied. Đã đổi thành gọi qua `bash` và `chmod +x` | ☑ 05/12 |
| G4 | Demo phần 3 dùng gói `tor` của Kali (0.4.9.16): kho deb của Tor Project chỉ có codename Debian/Ubuntu, không có `kali-rolling` | ☑ 05/12 (ghi trong `HUONG_DAN_DEMO.md`) |
| G5 | Hình 4.1 chỉ có khối "Script (d2)"; cần thành "Script (d2, g)" | ◐ 05/12: đã sửa `gen_dd.py` (khối "Script (d2, g)" / `analyze_*.py`, ô kết quả "Tỉ lệ lộ (d2, g)"), sinh lại HTML, xuất PNG bằng Chrome headless trên Kali (`export_png.py` nay tự dùng Chrome khi không có Edge) và đã xem ảnh; bỏ TODO trong bài. Người dùng **tạm duyệt** 05/12. **Còn:** chạy `self_check.py` + `verify_geometry.py` trên Windows (skill chỉ cài ở đó); dựng lại báo cáo và slide 18 |
| G6 | Tóm tắt, Mở đầu, Ch6 mục 6.1 chưa nhắc thí nghiệm (g); viết khi có kết quả (cùng D6) | ☑ 06/12 |
| G7 | Chi tiết giao diện demo chưa kiểm chứng: sơ đồ circuit của Tor Browser có hiện IP không; vị trí `/etc/tor/torrc` của gói Kali. Đánh dấu [kiểm tra khi tập] trong `HUONG_DAN_DEMO.md` | ☐ |
