# PROJECT-REQUIREMENTS — Yêu cầu đồ án

Đồ án môn An toàn mạng · NT140.R11.ANTT · Nhóm 6 · GVHD: Lê Đức Thịnh
Cập nhật: 05/12/2026

File này trả lời câu hỏi **đồ án phải giao những gì và thế nào là xong**. Nội dung ít thay đổi.
- Việc còn tồn đọng và trạng thái từng việc: [VAN_DE_BAN_GIUA_KY.md](VAN_DE_BAN_GIUA_KY.md).
- Quy ước trình bày (màu, font, cỡ chữ, hình): [DESIGN-SYSTEM.md](DESIGN-SYSTEM.md).
- Cài đặt và chạy mô phỏng: [HUONG_DAN_CAI_DAT.md](HUONG_DAN_CAI_DAT.md).

---

## 1. Đề tài

**Đề tài số 8: Privacy & Tor Network**

- Tên tiếng Việt: *Quyền riêng tư và mạng ẩn danh Tor: phân tích kiến trúc và mô phỏng bằng Shadow*
- Tên tiếng Anh: *Privacy and the Tor Network: Architecture Analysis and Simulation with Shadow*

| Thành viên | MSSV | Phụ trách |
|---|---|---|
| Phan Hoàng Dũng | 24520348 | Lý thuyết, kiến trúc và giao thức, hình vẽ, slide; dựng môi trường và chạy toàn bộ mô phỏng (máy 24 GB) |
| Huỳnh Đăng Khoa | 24520815 | Demo Tor Browser + Wireshark và onion service (phần 1–2 theo thứ tự mới 07/12), video dự phòng |
| Nguyễn Đức Hiệp | 24520482 | Review nội dung, phân tích kết quả, bộ câu hỏi vấn đáp |

Phân công trên là phân công ghi trong báo cáo (chốt 05/12/2026); thực tế Dũng làm toàn bộ.

## 2. Yêu cầu của giảng viên

Theo mô tả đề tài GV cung cấp:

| # | Yêu cầu |
|---|---|
| R1 | Trình bày các phương pháp để nâng cao tính riêng tư của người dùng trên mạng Internet |
| R2 | Ẩn danh trên mạng? |
| R3 | Phân tích kiến trúc mạng Tor |
| R4 | Các giao thức được sử dụng trong mạng Tor? |
| R5 | Cài đặt mô phỏng |

Tài liệu tham khảo GV gợi ý: torproject.org, github.com/shadow/tornettools, shadow.github.io/docs/guide/getting_started_tor.html, research.torproject.org/tools/.

## 3. Đối chiếu yêu cầu với sản phẩm

| Yêu cầu | Báo cáo cuối kỳ (`content_final.txt`) | Slide | Demo |
|---|---|---|---|
| R1 | Ch1: mục 1.1 Ngữ cảnh, 1.4 Giải pháp bảo mật (bảng so sánh phương pháp) | Phần 01 | — |
| R2 | Ch1 mục 1.4 ("Ẩn danh trên mạng có khả thi?"); Ch2 mục 2.1, 2.3 (mô hình kẻ tấn công, các tấn công) | Phần 01 | Tor Browser + Wireshark |
| R3 | Ch3 mục 3.1–3.3 (thành phần, circuit, mã hoá nhiều lớp, chọn đường) | Phần 02 | — |
| R4 | Ch2 mục 2.2 (mật mã); Ch3 mục 3.4 (link protocol, cell, ntor, stream, thư mục, onion service v3) | Phần 03 | Onion service tự dựng |
| R5 | Ch4 (môi trường, cài đặt); Ch5 (thí nghiệm (a), (d2), (g), kết quả, giới hạn) | Phần 04 | Mạng Tor nhỏ chạy trên Shadow |

Slide chia 5 phần theo trang "Nội dung trình bày": 01 Quyền riêng tư, 02 Kiến trúc, 03 Giao thức, 04 Mô phỏng, 05 Demo và kết luận.

## 4. Sản phẩm phải nộp và tiêu chí hoàn thành

### 4.1. Báo cáo cuối kỳ

- File Word dựng trên **mẫu bắt buộc của môn** (`report/template/MAU_BAO_CAO.docx`). Kèm bản PDF.
- 6 chương: Tổng quan · Cơ sở lý thuyết · Phân tích kiến trúc hệ thống · Hiện thực · Kiểm thử · Kết luận. Mục "Tóm tắt khóa luận" đổi thành "Tóm tắt đồ án".
- Tài liệu tham khảo theo chuẩn IEEE.
- GV không quy định số trang.

**Xong khi:**
- [ ] Không còn đoạn `> TODO` hoặc `> Chưa thực hiện` (tô vàng) trong bản dựng.
- [ ] Ch5 có biểu đồ và nhận xét của thí nghiệm (a), (d2) và (g), kèm mục giới hạn.
- [ ] Tóm tắt và Ch6 viết theo kết quả cuối cùng, không còn giọng "giữa kỳ".
- [ ] Mọi hình có đoạn giải thích trong bài, không chỉ có chú thích.
- [ ] Mục lục, danh mục hình, danh mục bảng đã cập nhật (`update_fields.ps1`).

### 4.2. Slide thuyết trình

- Khoảng **20 slide** cho **20–30 phút** trình bày, file `.pptx` kèm PDF.
- Mỗi slide có ghi chú người nói.

**Xong khi:**
- [x] Slide kết quả (slide 21, 22 theo thứ tự mới 07/12) đã có biểu đồ thật thay cho khung nét đứt.
- [ ] Hình trong slide khớp với hình trong báo cáo (cùng nguồn `report/figures/dd/`).
- [ ] Người ngồi cuối lớp vẫn đọc được chữ (theo [DESIGN-SYSTEM.md](DESIGN-SYSTEM.md)).

### 4.3. Demo

Demo trực tiếp, **có video quay sẵn làm dự phòng**. Gồm 3 phần:
1. Chạy ví dụ mạng Tor nhỏ của Shadow (`sim/scripts/01_example.sh`).
2. Tor Browser + Wireshark: chỉ thấy kết nối TLS tới Guard, không thấy tên miền đích.
3. Tự dựng một onion service v3 và truy cập qua Tor Browser.

Kết quả các thí nghiệm lớn (chạy hàng giờ) được trình chiếu bằng biểu đồ đã chạy sẵn, không chạy trực tiếp.

**Xong khi:**
- [ ] Cả 3 phần đã chạy thử thành công trên máy dùng để demo.
- [ ] Đã có video dự phòng đủ 3 phần.

### 4.4. Mô phỏng

- Shadow + tornettools, chạy trong Docker trên Kali (`sim/`).
- **Thí nghiệm (a)**: ảnh hưởng của tải lên hiệu năng. `--load_scale` = 1,0; 1,5; 2,0 ở quy mô 0,001–0,005.
- **Thí nghiệm (d2)**: kẻ tấn công kiểm soát 5%, 10%, 20% băng thông ở vị trí Guard và Exit. Đo tỉ lệ circuit có cả Guard và Exit bị kiểm soát, so với lý thuyết g × e. Dùng lại dữ liệu của (a). Client **không dùng guard** (mặc định tornettools).
- **Thí nghiệm (g)** (thêm 05/12/2026): so sánh client không guard (G0 = run (a) ở load 1,0) và có guard (G1 = `UseEntryGuards 1`, cùng seed). Đo tỉ lệ circuit bị lộ và tỉ lệ client bị lộ ít nhất một lần theo thời gian.

**Xong khi:**
- [x] Image Docker dựng thành công trên Kali (cấu hình mặc định, 05/12/2026).
- [x] Ví dụ Shadow cho 20/20 stream thành công (đúng con số của tài liệu Shadow v3.3.0; con số 50 là của bản tài liệu cũ). Đạt ngày 05/12/2026.
- [x] Đã chạy thử quy mô 0,1% và ghi lại thời gian, RAM cao nhất → chốt quy mô chính thức.
- [x] Có biểu đồ PDF của (a), `d2_plot.png` của (d2), `g_time.png` và `g_circuits.png` của (g) trong `sim/results/`.

## 5. Ràng buộc

| Ràng buộc | Chi tiết |
|---|---|
| Độ chính xác | Mọi thông tin kỹ thuật phải đối chiếu nguồn chính thức (spec.torproject.org, mã nguồn tor, Tor Metrics, tài liệu Shadow, Crossref) và ghi vào `references/verified-facts.md` kèm ngày truy cập. Không kiểm chứng được thì bỏ hoặc ghi `[CẦN KIỂM TRA]` |
| Không thử nghiệm trên mạng Tor thật | Theo khuyến cáo của Tor Project (research.torproject.org/tools); mọi thí nghiệm chạy trong mạng mô phỏng |
| Ngôn ngữ | Tiếng Việt; thuật ngữ kỹ thuật giữ tiếng Anh, giải thích tiếng Việt ở lần đầu |
| Dùng AI | GV cho phép dùng AI hỗ trợ viết và làm đồ án |
| Phần cứng | Máy thí nghiệm chính 24 GB RAM, máy chạy thử 16 GB. README tornettools: mạng 1% chạy 60 phút có thể cần tới 30 GiB RAM, nên quy mô tối đa 0,5% |
| Nền tảng | Shadow chỉ hỗ trợ chính thức Ubuntu 22.04/24.04, Debian 12/13, Fedora 42, nên chạy trong Docker trên Kali |

## 6. Ngoài phạm vi

- Thêm relay độc hại mới vào cấu hình mạng (phương án d1): chỉ nêu trong Hướng phát triển.
- So sánh với TorPS, đo ảnh hưởng của congestion control hoặc Conflux: Hướng phát triển.
- Mô phỏng ở quy mô 1% trở lên.

## 7. Mốc thời gian

| Mốc | Ngày | Ghi chú |
|---|---|---|
| Kiểm tra tiến độ giữa kỳ | khoảng 17/11/2026 | Báo cáo giữa kỳ: `report/BaoCao_GiuaKy_Nhom6.docx` (giữ nguyên, không sửa) |
| Hạn chót mô phỏng | 09/12/2026 | Từ 10/12 dùng kết quả đã có |
| Nộp báo cáo cuối kỳ + slide + demo | **12/12/2026** | Người dùng xác nhận 05/12/2026 |

## 8. Lịch sử quyết định chính

Chốt khi thống nhất đề tài (15/11/2026), trừ khi có ghi ngày khác.

| Quyết định | Nội dung |
|---|---|
| Cấu trúc báo cáo | Theo 6 chương của mẫu; R1–R2 vào Ch1–Ch2, R3–R4 vào Ch3, R5 vào Ch4–Ch5 |
| Môi trường | Docker Ubuntu 24.04 trên Kali; dự phòng là bộ phiên bản CI của tornettools (Ubuntu 22.04) |
| Thí nghiệm | Chọn (a) + (d2); bỏ (d1) vì phải sửa cấu hình mạng, tốn 2–3 ngày và dễ hỏng |
| Báo cáo giữa kỳ | Chỉ file Word theo mẫu, phần chưa làm để trống, không cần slide |
| Định dạng slide | PowerPoint (.pptx) |
| Hình vẽ | Vẽ lại bằng skill `diagram-design`, bảng màu theo slide (01/12/2026). Chi tiết ở [DESIGN-SYSTEM.md](DESIGN-SYSTEM.md) |
| Số directory authority | Theo mã nguồn tor tại thời điểm truy cập; ngày 01/12/2026 là 9 + 1 bridge authority (commit 1472b4cc). Luôn ghi kèm ngày hoặc commit |
