# NT140 - Đồ án: Privacy & Tor Network

**Đề tài:** Quyền riêng tư và mạng ẩn danh Tor: phân tích kiến trúc và mô phỏng bằng Shadow
**Môn:** An toàn mạng – NT140.R11.ANTT – GVHD: Lê Đức Thịnh

| Thành viên | MSSV |
|---|---|
| Phan Hoàng Dũng | 24520348 |
| Huỳnh Đăng Khoa | 24520815 |
| Nguyễn Đức Hiệp | 24520482 |

## Cấu trúc thư mục

```
report/
  BaoCao_GiuaKy_Nhom6.docx / .pdf   báo cáo giữa kỳ (đã dựng)
  template/MAU_BAO_CAO.docx          mẫu báo cáo của môn
  src/content_midterm.txt            NỘI DUNG báo cáo (sửa ở đây rồi dựng lại)
  src/build_report.py                script dựng .docx từ mẫu + nội dung
  src/update_fields.ps1              cập nhật mục lục/danh mục bằng Word + xuất PDF (Windows)
  figures/*.png | *.drawio | *.svg   hình vẽ (mở .drawio bằng draw.io để chỉnh)
  figures/src/make_figures.py        script sinh hình
slides/                              slide thuyết trình (sẽ bổ sung)
sim/docker/                          Dockerfile + build.sh + run.sh
sim/scripts/                         các bước mô phỏng 00 → 06, run_experiment_a.sh
docs/HUONG_DAN_CAI_DAT.md            hướng dẫn cài đặt & chạy mô phỏng từng bước
references/verified-facts.md         danh sách thông tin kỹ thuật đã kiểm chứng + nguồn
```

## Dựng lại báo cáo (Windows, cần Python 3 và Microsoft Word)

```bash
cd report/src
python build_report.py content_midterm.txt ../BaoCao_GiuaKy_Nhom6.docx --kind=midterm
powershell -ExecutionPolicy Bypass -File update_fields.ps1 ../BaoCao_GiuaKy_Nhom6.docx
```

## Dựng lại hình

```bash
cd report/figures/src
python make_figures.py                                   # sinh .svg + .drawio
powershell -ExecutionPolicy Bypass -File render_png.ps1  # SVG -> PNG (Microsoft Edge headless)
```

## Mô phỏng

Xem [docs/HUONG_DAN_CAI_DAT.md](docs/HUONG_DAN_CAI_DAT.md).
