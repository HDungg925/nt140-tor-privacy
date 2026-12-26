# NT140 - Privacy & Tor Network

Đồ án môn An toàn mạng (NT140.R11.ANTT), Trường Đại học Công nghệ Thông tin, ĐHQG-HCM.
Đề tài: quyền riêng tư và mạng ẩn danh Tor, phân tích kiến trúc và mô phỏng bằng Shadow.

Giảng viên hướng dẫn: ThS. Lê Đức Thịnh

| Thành viên nhóm 6 | MSSV |
|---|---|
| Phan Hoàng Dũng | 24520348 |
| Nguyễn Đức Hiệp | 24520482 |
| Huỳnh Đăng Khoa | 24520815 |

## Xem kết quả

- [Báo cáo cuối kỳ (PDF)](report/BaoCao_CuoiKy_Nhom6.pdf), [bản Word](report/BaoCao_CuoiKy_Nhom6.docx)
- [Slide thuyết trình (PDF)](slides/Slide_Nhom6_Tor.pdf), [bản PowerPoint có ghi chú người nói](slides/Slide_Nhom6_Tor.pptx)
- [Poster A0 (PDF)](<report/Poster A0 - Privacy & Tor Network (Nhóm 6).pdf>)

## Ba thí nghiệm

Nhóm dựng một mạng Tor riêng bằng 0,5% mạng thật, chạy hoàn toàn trong trình mô phỏng Shadow, không đụng tới mạng Tor thật.

| Thí nghiệm | Câu hỏi | Kết quả |
|---|---|---|
| 1 | Tăng tải thì hiệu năng thay đổi ra sao? | [sim/results/a](sim/results/a) |
| 2 | Kẻ tấn công nắm một phần băng thông relay thì bao nhiêu circuit bị lộ? | [sim/results/d2](sim/results/d2) |
| 3 | Dùng guard có giúp người dùng ít bị lộ hơn không? | [sim/results/guard](sim/results/guard) |

Tham số, thời gian chạy và RAM của từng run nằm trong [sim/results/params](sim/results/params). Phân tích và giới hạn của kết quả nằm ở Chương 5 của báo cáo.

## Chạy lại mô phỏng

Nhóm chạy mô phỏng bằng Docker trên Linux (Kali) và chưa thử trên Windows, vì vậy các lệnh dưới đây dành cho Linux. Bắt đầu với ví dụ nhỏ để kiểm tra môi trường:

```bash
git clone https://github.com/HDungg925/nt140-tor-privacy.git
cd nt140-tor-privacy
bash sim/docker/build.sh                                  # lần đầu mất khoảng 20-40 phút
DATA_DIR=~/nt140-data bash sim/docker/run.sh              # mở shell trong container
bash /work/repo/sim/scripts/00_check_env.sh               # chạy trong container
bash /work/repo/sim/scripts/01_example.sh                 # kết quả đúng: 20 stream thành công
```

Các bước còn lại, yêu cầu phần cứng và cách xử lý lỗi: [docs/HUONG_DAN_CAI_DAT.md](docs/HUONG_DAN_CAI_DAT.md).
Demo Tor Browser với Wireshark và demo onion service: [docs/HUONG_DAN_DEMO.md](docs/HUONG_DAN_DEMO.md).

Kiểm thử script phân tích (cần Python 3, numpy, matplotlib; không cần Shadow; trên Windows đặt thêm biến môi trường `PYTHONUTF8=1`):

```bash
python3 -m unittest sim/scripts/tests/test_analyze_d2.py sim/scripts/tests/test_analyze_g.py
```

## Cấu trúc thư mục

```
report/       báo cáo, poster, hình vẽ
  figures/    hình trong báo cáo; sơ đồ gốc dạng HTML ở figures/dd/
slides/       slide thuyết trình
sim/
  docker/     Dockerfile, build.sh, run.sh
  scripts/    các bước mô phỏng 00 đến 06, script chạy và phân tích thí nghiệm
  results/    kết quả của nhóm: biểu đồ, bảng số liệu, tham số
docs/         hướng dẫn cài đặt và demo
references/   bảng đối chiếu thông tin kỹ thuật với nguồn gốc
```

## Nguồn hình

Hình cấu trúc gói tin IPv4 (`report/figures/goi_ipv4.png`) của Michel Bakni, [Wikimedia Commons](https://commons.wikimedia.org/wiki/File:IPv4_Packet-en.svg), giấy phép CC BY-SA 4.0.
