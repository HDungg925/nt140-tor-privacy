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
slides/
  Slide_Nhom6_Tor.pptx / .pdf        slide thuyết trình (22 slide, có ghi chú người nói)
  src/build_slides.js                script dựng slide (pptxgenjs)
  src/export_pdf.ps1                 xuất PDF bằng PowerPoint (Windows)
sim/docker/                          Dockerfile + build.sh + run.sh
sim/scripts/                         các bước mô phỏng 00 → 06, run_experiment_a.sh,
                                     analyze_d2.py + run_experiment_d2.sh (thí nghiệm d2)
sim/scripts/tests/                   kiểm thử analyze_d2.py bằng dữ liệu giả lập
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

## Dựng lại slide (cần Node.js; PowerPoint để xuất PDF)

```bash
cd slides/src
npm install pptxgenjs@3.12.0 react-icons@5.3.0 react@18.3.1 react-dom@18.3.1 sharp@0.33.5
node build_slides.js     # tuỳ chọn: APPLY_THEME=<đường dẫn apply_theme.js> để ghi bảng màu theme vào file
powershell -ExecutionPolicy Bypass -File export_pdf.ps1 ../Slide_Nhom6_Tor.pptx
```

Cách đơn giản hơn: sửa trực tiếp file .pptx bằng PowerPoint.

## Mô phỏng

Xem [docs/HUONG_DAN_CAI_DAT.md](docs/HUONG_DAN_CAI_DAT.md).

Kiểm thử script thí nghiệm (d2): `python -m unittest sim/scripts/tests/test_analyze_d2.py`
