# Bàn giao từ Kali sang Windows (06/12/2026, cập nhật 07/12/2026)

Phiên Claude trên Kali đã chạy xong toàn bộ mô phỏng và viết xong nội dung báo cáo, slide. Phần còn lại cần Word, PowerPoint và skill `diagram-design`, nên phải làm trên Windows. Đọc file này trước, sau đó đọc `CLAUDE.md`, `docs/VAN_DE_BAN_GIUA_KY.md` (backlog, trạng thái từng mục) và `docs/PROJECT-REQUIREMENTS.md`.

**Hạn nộp:** 12/12/2026 (báo cáo, slide, demo). Mô phỏng đã dừng, **không chạy thêm**.

## 1. Trạng thái

| Phần | Trạng thái |
|---|---|
| Mô phỏng (Shadow, quy mô 0,5%, 2 lần lặp) | Xong: 6 run (a) + 2 run G1, tất cả đủ 1 giờ mô phỏng |
| Số liệu, biểu đồ | Đã chép vào repo: `sim/results/` (CSV, PNG, PDF) và `report/figures/results/` (3 hình dùng trong báo cáo) |
| Nội dung báo cáo `report/src/content_final.txt` | Viết xong toàn bộ, không còn `> TODO` |
| `report/BaoCao_CuoiKy_Nhom6.docx` | Đã dựng trên Kali (12 hình, 23 tài liệu tham khảo), **chưa** chạy `update_fields.ps1` (mục lục, danh mục hình/bảng chưa cập nhật), chưa xuất PDF |
| Slide `slides/src/build_slides.js` | 24 slide. Demo dời lên slide 17 (07/12, xem mục 2). Slide kết quả 21 (a, d2) và 22 (g) đã có biểu đồ và số liệu thật. Chỉ mới `node --check`, **chưa dựng .pptx** (Kali không có node module), chưa xem bố cục |

## 2. Việc đã làm ở phiên Kali (05–06/12/2026)

### Báo cáo
- Viết lại toàn bộ theo giọng "cuối kỳ": Tóm tắt, Mở đầu, Chương 6 (6.1 kết quả, Bảng 6.1, hướng phát triển).
- Rà toàn bài về văn phong (có dùng skill humanizer): bỏ gạch ngang nối câu, bớt in đậm, thêm câu dẫn trước bảng. Các mục viết lại theo kiểu từng bước cho dễ hiểu: 2.2.1 (mã hoá đối xứng, running digest), 3.3.3 (mã hoá nhiều lớp, 3 bước), 3.4.3 (dựng circuit, **dùng bản người dùng tự viết**, chỉ chuẩn hoá chính tả "khoá/hoá/thoả"), 3.4.5 (nối với bước ①② của Hình 3.1), đoạn VPN và Tor ở Chương 1.
- Chương 4: thêm Hình 4.2, 4.3 (ảnh chụp `screenshots/shot_00_check_env.png`, `shot_01_example.png`), mục "vấn đề gặp phải" (containerd làm đầy ổ; máy tắt không sạch 06/12 và chạy lại run).
- Chương 5: chốt quy mô 0,5% và lý do; kết quả (a) Hình 5.1 + Bảng 5.3; (d2) Bảng 5.4; (g) Hình 5.2, 5.3 + Bảng 5.5; mục Giới hạn.
- `build_report.py`: hàng tiêu đề bảng **không còn tô màu** (người dùng yêu cầu), chỉ in đậm, căn giữa.

### Số liệu chính (đã ghi vào `references/verified-facts.md`)
- (a), trung bình 2 lần lặp, tải 1,0 / 1,5 / 2,0: lỗi 0%; dựng circuit ~0,58 s; goodput lượt tải 5 MiB 37,1 / 33,8 / 32,4 Mbit/s; tải 5 MiB 3,01 / 3,20 / 3,17 s; tải 1 MiB lệch giữa 2 seed (~1,7 s và ~2,0–2,1 s) lớn hơn lệch giữa các mức tải.
- (d2), f = 5 / 10 / 20%: mô phỏng 1,52 / 2,84 / 7,13% so với lý thuyết g × e 1,58 / 2,84 / 7,14%.
- (g), f = 10%: client bị lộ ≥ 1 lần cuối phiên: không guard 98%, có guard 18% (g thực tế 18,3%).
- Mỗi run 84–142 phút, RAM cả máy 14,4–22,4 GB.

### Thứ tự thuyết trình (người dùng chốt 07/12/2026)
- Lý thuyết (slide 3–16) → **demo trực tiếp (slide 17)** → mô phỏng (slide 18 "Vì sao mô phỏng", 19 môi trường, 20 ba thí nghiệm, 21 kết quả (a) và (d2), 22 kết quả (g)) → kết luận (23) → cảm ơn (24).
- Demo theo thứ tự: (1) Tor Browser + Wireshark, (2) onion service v3, (3) mạng Tor nhỏ trên Shadow. Phần 3 dùng để chuyển sang slide 18: "Vừa rồi là mạng Tor thật. Còn đây là mạng Tor chạy hoàn toàn trên máy này; nhóm phóng to chính cách này lên để làm thí nghiệm."
- Đã sửa theo: `build_slides.js` (dời slide, đổi thứ tự thẻ, ghi chú người nói, mục lục slide 2, slide Kết luận có section riêng), `docs/HUONG_DAN_DEMO.md` (thứ tự phần, câu mở đầu, câu chuyển), backlog mục D8, `CLAUDE.md`, `PROJECT-REQUIREMENTS.md`.
- Gợi ý thời lượng (~25 phút): lý thuyết 10, demo 8, cách chạy mô phỏng 3, kết quả 4, kết luận 1.

### Hình mới (người dùng đã duyệt)
- `report/figures/results/a_perf.png` (Hình 5.1, slide 21): sinh bởi `sim/scripts/analyze_a.py`, có nhãn "seed 1/seed 2" cạnh chấm theo yêu cầu người dùng.
- `report/figures/results/g_time.png`, `g_circuits.png` (Hình 5.2, 5.3; `g_time.png` ở slide 22): sinh bởi `analyze_g.py`.
- Các hình này là biểu đồ matplotlib, không thuộc bộ `diagram-design`, nên không chạy `self_check.py` cho chúng. Muốn vẽ lại phải chạy trong container trên Kali (cần dữ liệu thô ở `/data/nt140-data`, không có trong repo).

### Script mô phỏng (chỉ để tham khảo, không cần chạy trên Windows)
- Mới: `analyze_a.py`, `analyze_g.py`, `run_priority.sh`, `run_experiment_g.sh`, `collect_results.sh`, `tests/test_analyze_g.py`.
- Sửa: `06_parse_plot.sh` coi file rỗng là chưa parse; `run_experiment_d2.sh` không báo lỗi giả khi thiếu lệnh `column`.
- `python -m unittest sim/scripts/tests/test_analyze_d2.py sim/scripts/tests/test_analyze_g.py` chạy được trên Windows (8 bài, đã qua trên Kali).

## 3. Việc cần làm trên Windows (theo thứ tự)

1. **Hình 4.1 (G5 trong backlog):** chạy kiểm tra của skill `diagram-design` cho `report/figures/dd/fig_simulation.html` (đã sửa thành khối "Script (d2, g)"). Cả hai phải 0 lỗi:
   - `python self_check.py report/figures/dd/fig_simulation.html`
   - `python verify_geometry.py report/figures/dd/fig_simulation.html`

   Nếu sửa gì thì `python gen_dd.py simulation` rồi `python export_png.py fig_simulation`. PNG hiện tại xuất bằng Chrome headless trên Kali, người dùng đã tạm duyệt.
2. **Dựng báo cáo:**
   ```
   cd report/src
   python build_report.py content_final.txt ../BaoCao_CuoiKy_Nhom6.docx --kind=final
   powershell -ExecutionPolicy Bypass -File update_fields.ps1 ../BaoCao_CuoiKy_Nhom6.docx
   ```
3. **Kiểm tra PDF báo cáo** bằng cách render ra ảnh (PyMuPDF trong venv tạm). Chú ý: mục lục, danh mục hình (12 hình) và bảng; Hình 5.1 (ảnh rộng, tỉ lệ 2,5:1) có đọc được chữ không; các bảng 5.3–5.5 không tràn lề; hàng tiêu đề bảng không có màu.
4. **Dựng slide** (nhớ đặt `APPLY_THEME`):
   ```
   cd slides/src
   APPLY_THEME=<đường dẫn apply_theme.js> node build_slides.js
   powershell -ExecutionPolicy Bypass -File export_pdf.ps1 ../Slide_Nhom6_Tor.pptx
   ```
   Xem kỹ **slide 2** (mục lục: 04 "Demo", 05 "Mô phỏng với Shadow và kết luận"), **slide 17** (Demo, 3 thẻ theo thứ tự mới), **slide 21** (biểu đồ (a) bên trái 7,6 × 3,04 in, 3 gạch đầu dòng bên dưới, thẻ (d2) có bảng 4 hàng bên phải) và **slide 22** (biểu đồ (g) + thẻ 98%/18%). Đây là lần đầu hai slide này được dựng thật; nếu chữ chồng nhau thì chỉnh toạ độ trong `build_slides.js`.
5. **Đọc lại toàn bộ PDF báo cáo một lượt cuối** (yêu cầu người dùng: văn phong học thuật, mạch lạc, dễ hiểu, đúng cấu trúc mẫu). Phiên Kali đã rà toàn bài trên file nguồn nhưng chưa xem bản dàn trang.
6. Cập nhật trạng thái trong `docs/VAN_DE_BAN_GIUA_KY.md` (D7, D8, G5, D5 cột trạng thái Bảng 6.1) sau khi xong.

## 4. Mục còn mở trong backlog
- **C5:** chữ trong hình `dd/` chỉ khoảng 7pt khi in. Chưa quyết.
- **E2–E4** (tuỳ chọn): tên pluggable transport meek/WebTunnel, phiên bản Conflux, số liệu Tor Metrics mới. Không bắt buộc.
- **E5:** `.gitignore` đang bỏ qua `CLAUDE.md`, nên `CLAUDE.md` **không** đi theo git. Người dùng sẽ tự dán `CLAUDE.md` từ Kali sang (đã có thứ tự slide mới); mục 5 dưới đây là bản tóm tắt dự phòng. Người dùng quyết định có bỏ dòng đó không.
- **G7:** chi tiết giao diện demo chưa kiểm chứng (xem `docs/HUONG_DAN_DEMO.md`), kiểm tra khi tập demo.

## 5. Ghi chú mà `CLAUDE.md` trên Windows có thể chưa có
- Chạy chính: `SCALE=0.005 REPS=2 bash run_priority.sh` (mỗi lần lặp R dùng seed R: a-l1.0, g1-l1.0, a-l1.5, a-l2.0, rồi phân tích). Đã xong, không chạy lại.
- (g): tornettools ghi `UseEntryGuards 0` cho mọi client; `GUARDS=1 04_generate.sh` đổi thành 1 cho run G1. `analyze_g.py` chỉ xét `markovclient`; `analyze_d2.py` xét mọi host khớp `client` (cả `perfclient`), vì vậy báo cáo **không** đưa tỉ lệ client bị lộ của (d2) để tránh mâu thuẫn với (g).
- `--seed` của tornettools quyết định relay nào được lấy mẫu vào mạng và host đặt ở nút mạng nào; không đổi seed của Shadow.
- Sự cố 06/12/2026 19:32: máy Kali khởi động lại không sạch, nhiều file thành 0 byte. Đã chạy lại `a-s0.005-l2.0-r2` (seed 2) và parse lại l1.0-r2, l1.5-r2; số liệu trong repo là bản sau khi sửa. `sim/results/run_priority-s0.005.log` rỗng vì sự cố này (có thể xoá); log lần chạy lại nằm trên Kali ở `/data/nt140-data/rerun-l2.0-r2.log`.
- Quy tắc vẫn giữ: kiểm chứng nguồn chính trước khi viết; người dùng duyệt hình mới; không sửa `content_midterm.txt`; không commit nếu người dùng không yêu cầu.

---

## Prompt dán vào Claude trên Windows

```
Mình vừa clone repo nt140-tor-privacy từ máy Kali. Phiên Claude bên Kali đã chạy xong mô phỏng, viết xong content_final.txt (Chương 5 có kết quả (a), (d2), (g)), dời slide Demo lên slide 17 và điền slide 21–21, nhưng chưa dựng được docx/pptx thật vì Kali không có Word, PowerPoint. Bạn đọc docs/HANDOFF_WINDOWS.md trước (rồi CLAUDE.md, docs/VAN_DE_BAN_GIUA_KY.md), sau đó làm lần lượt các việc ở mục 3 của file đó: kiểm tra Hình 4.1 bằng self_check/verify_geometry, dựng báo cáo + update_fields + PDF, dựng slide với APPLY_THEME + PDF, xem kỹ slide 20, 21 và đọc lại toàn bộ PDF báo cáo. Không chạy lại mô phỏng, không sửa số liệu. Báo mình ngay nếu có gì không rõ, không đoán mò. Không commit.
```
