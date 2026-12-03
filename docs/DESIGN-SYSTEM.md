# DESIGN-SYSTEM — Quy ước trình bày của đồ án

Đồ án NT140 nhóm 6, "Privacy & Tor Network". File này là **nguồn chuẩn duy nhất** cho cách trình bày sơ đồ, slide và hình trong báo cáo. Ai sửa hoặc vẽ thêm hình đều làm theo file này: người trong nhóm (Dũng, Khoa, Hiệp) và các phiên Claude.

- Cập nhật lần cuối: 03/12/2026.
- Mọi quy ước dưới đây **đã được người dùng duyệt** ngày 01/12/2026, trừ chỗ nào ghi khác.
- Lịch sử thảo luận nằm ở mục C6 của `docs/VAN_DE_BAN_GIUA_KY.md`.

---

## 1. Nguyên tắc chung

1. **Đọc được từ cuối lớp khi chiếu bằng máy chiếu.** Đây là yêu cầu gốc. Chữ to, nét đậm, không dùng chi tiết quá nhạt.
2. **Một hình, một ý.** Cái gì cắt được thì cắt, phần giải thích chi tiết để trong lời của bài báo cáo.
3. **Chữ tiếng Việt, thuật ngữ giữ tiếng Anh** (relay, circuit, cell, consensus...).
4. **Mọi thông tin kỹ thuật trên hình phải khớp với `references/verified-facts.md`.**
5. **Hình dùng chung cho báo cáo và slide.** Mỗi sơ đồ có một file nguồn duy nhất.

## 2. Bảng màu

### 2.1. Sơ đồ (skill `diagram-design`, profile `nt140-tor`)

Bảng màu lấy từ theme của slide. Profile gốc nằm ở `~/.diagram-design/profiles/nt140-tor.md` trên máy của Dũng. File `.diagram-design` ở gốc repo (một dòng `profile: nt140-tor`) chọn profile này. **Bảng dưới đây là bản chép vào repo**, để máy khác cũng có đủ thông tin.

| Vai trò | Mã màu | Độ tương phản trên nền | Dùng cho |
|---|---|---|---|
| `paper` (nền) | `#f6f3fa` | – | Nền hình (tím rất nhạt, không dùng trắng tinh) |
| `ink` (chữ chính) | `#1f1530` | 15,8:1 | Tên khối, chữ phụ dưới tên khối, viền khối relay |
| `muted` | `#5e4f77` | 6,7:1 | Mũi tên thường, nhãn mũi tên, nhãn vùng |
| `soft` | `#665a7e` | 5,7:1 | Chữ phụ cấp thấp (ít dùng) |
| `accent` (điểm nhấn) | `#9a5700` | 5,1:1 | Đường chính (circuit), ô cần chú ý. **Tối đa 1–2 chỗ mỗi hình.** |
| `link` | `#6a3d9a` | 7,0:1 | Kết nối ra Internet (Exit → website) |
| `rule-solid` | `#c9beda` | – | Viền phụ |

- **Màu điểm nhấn** là màu vàng cam `#E8A33D` của slide được làm đậm. Bản gốc chỉ đạt độ tương phản 1,96:1 trên nền, không đủ cho chữ.
- **Kiểu tô cho từng loại khối:**

  | Loại khối | Nền | Viền |
  |---|---|---|
  | Người dùng (input) | `rgba(94,79,119,0.14)` | `muted`, 1,6px |
  | Relay / thành phần chính | `#ffffff` | `ink`, 1,6px |
  | Danh bạ, kho dữ liệu | `rgba(31,21,48,0.07)` | `muted`, 1,6px |
  | Bên ngoài (website) | `rgba(31,21,48,0.05)` | `rgba(31,21,48,0.50)`, 1,6px |
  | Dự phòng, không công khai (bridge) | `rgba(31,21,48,0.03)` | `muted`, nét đứt `6,4` |
  | Vùng bao | `rgba(31,21,48,0.04)` | `rgba(31,21,48,0.28)`, 1,2px |

### 2.2. Slide (`slides/src/build_slides.js`, `THEME`)

| Màu theme | Mã | Dùng cho |
|---|---|---|
| dk1 | `#1F1530` | Chữ |
| dk2 | `#33204D` | Nền tối của slide tiêu đề và kết luận |
| lt2 | `#F4F0F9` | Nền thẻ |
| accent1 | `#6A3D9A` | Tím chủ đạo |
| accent2 | `#E8A33D` | Vàng cam (chỉ dùng cho hình khối và chữ lớn trên nền tối, **không** dùng cho chữ nhỏ trên nền sáng) |
| accent3 / accent4 | `#2E8B7A` / `#C8553D` | Xanh "an toàn" / đỏ "tấn công" |
| accent5 / accent6 | `#8C7BA3` / `#D9CCEA` | Chữ phụ / viền nhạt |

Khi dựng slide **bắt buộc** đặt `APPLY_THEME`, nếu không màu sẽ bị đổi sang bảng màu mặc định của Office.

## 3. Font

| Nơi dùng | Font | Ghi chú |
|---|---|---|
| Sơ đồ: tên khối, chú thích | Geist (sans) | Có bộ ký tự tiếng Việt (đã kiểm tra trên Google Fonts) |
| Sơ đồ: chữ phụ, nhãn mũi tên | Geist Mono | Có bộ ký tự tiếng Việt |
| Sơ đồ: tiêu đề | **Không đặt tiêu đề bên trong hình** | Instrument Serif của skill không có dấu tiếng Việt. Tiêu đề nằm ở chú thích "Hình x.y" của báo cáo và tiêu đề slide. |
| Slide | Cambria (tiêu đề), Calibri (thân) | |
| Báo cáo | Times New Roman 13pt | Theo mẫu của môn |

## 4. Khổ hình và cỡ chữ của sơ đồ

**Khổ:** 16:9, viewBox `1280×720`. Xuất PNG ×2, tức 2560×1440.

Cỡ chữ được **chủ động đặt lớn hơn** mức "presentation" của skill để đọc được trên máy chiếu:

| Thành phần | Cỡ | Đậm | Font | Màu |
|---|---|---|---|---|
| Tên khối | **24px** | 600 | Geist | `ink` |
| Nhãn vùng (ví dụ "Mạng relay công khai") | **22px** | 600 | Geist | `muted` |
| Chú thích ở đáy hình | **20px** | 400 | Geist | `ink` |
| Chữ phụ dưới tên khối | **18px** | 400 | Geist Mono | **`ink` (đen)** |
| Nhãn mũi tên | **18px** | 400 | Geist Mono | `muted` (nhãn ra Internet dùng `link`) |
| Số trên huy hiệu | **16px** | 600 | Geist | Trắng hoặc `paper` trên nền đậm |

Quy định đi kèm:
- **Bỏ nhãn loại 8px** (CLIENT, RELAY...) trên từng khối, vì tên khối đã đủ rõ.
- **Chú thích ở đáy hình:** không ghi chữ "Chú thích", mỗi mục tối đa khoảng 20 ký tự, cả hàng nằm gọn trong bề ngang 1200px.
- **Khối cao 96–104px** để vừa 2 dòng chữ 24px và 18px.

## 5. Nét và mũi tên

| Thành phần | Độ dày | Kiểu |
|---|---|---|
| Mũi tên thường (`muted`) | 2px | Nét liền |
| Đường chính (`accent`) | 2,4px | Nét liền |
| Kết nối ra Internet (`link`) | 2px | Nét liền |
| Đường dự phòng hoặc trả lời | 2px | Nét đứt `6,4` |
| Viền khối | 1,6px | |
| Viền vùng | 1,2px | Độ đậm 28% |

- **Chỉ dùng đường vuông góc**, góc bo r=8. Không dùng đường chéo.
- **Nhãn mũi tên có nền che**, cách đường kẻ 6–10px.
- **Vẽ mũi tên trước, khối sau**, để đường kẻ nằm dưới khối.

## 6. Đánh số bước

- Đánh số các bước bằng **huy hiệu tròn** (bán kính 14px, số 16px đậm), đặt cạnh nhãn mũi tên.
- Màu huy hiệu theo màu của đường kẻ: `ink` cho bước thường, `accent` cho bước trên đường chính.
- Trong bài báo cáo dùng **①–④** (hoặc "Bước 1…") **khớp đúng số trên hình**.

## 7. Giới hạn nội dung (theo skill `diagram-design`)

- Tối đa **9 khối**, **12 mũi tên**, **1–2 điểm nhấn màu** mỗi hình. Vượt giới hạn thì tách hình hoặc cắt bớt.
- Nhãn mũi tên tối đa **14 ký tự**, viết hoa.
- **Ngoại lệ đã được người dùng duyệt (01/12/2026), chỉ áp dụng cho `fig_onion_service`:**
  1. Tô 3 màu theo giai đoạn: Chuẩn bị (1–2) `ink`, Tìm (3) `link`, Hẹn gặp (4–8) `accent`. Vì vậy màu `accent` phủ 5 mũi tên.
  2. Giữ nguyên tên lệnh dài trong spec như `ESTABLISH_RENDEZVOUS` (20 ký tự) và `ESTABLISH_INTRO`.

## 8. Danh sách sơ đồ

| File (`report/figures/dd/`) | Loại hình | Hình trong báo cáo | Slide |
|---|---|---|---|
| `fig_architecture.html` (viết tay) | Architecture | 3.1 | 8 |
| `fig_circuit.html` | Architecture | 3.2 | 10 |
| `fig_onion_layers.html` | Nested | 3.3 | 11 |
| `fig_cell.html` | Layer stack | 3.4 | 13 |
| `fig_telescoping.html` | Sequence | 3.5 | 14 |
| `fig_onion_service.html` | Architecture | 3.6 | 15 |
| `fig_simulation.html` | Architecture + vùng lồng | 4.1 | 18 |

Bộ hình cũ (`report/figures/*.png`, `report/figures/src/make_figures.py`) **không còn được dùng**. Chỉ giữ lại để tham khảo.

## 9. Quy trình sửa hoặc vẽ thêm hình

```bash
# 1. Sửa nguồn
#    - fig_architecture.html: sửa trực tiếp file HTML
#    - 6 hình còn lại: sửa hàm tương ứng trong gen_dd.py, rồi sinh lại
cd report/figures/dd
python gen_dd.py                 # sinh lại cả 6 hình; hoặc: python gen_dd.py circuit

# 2. Kiểm tra bằng 2 script của skill (chạy trong thư mục cài skill diagram-design)
cd ~/.claude/plugins/cache/diagram-design/diagram-design/<phiên bản>/skills/diagram-design
python scripts/self_check.py     D:/Claude/ATM/report/figures/dd/<file>.html
python scripts/verify_geometry.py D:/Claude/ATM/report/figures/dd/<file>.html
#    Yêu cầu: OK và 0 lỗi

# 3. Xuất PNG 2560×1440 (Edge headless; cần mạng để tải font Geist)
cd D:/Claude/ATM/report/figures/dd
python export_png.py             # hoặc: python export_png.py fig_cell

# 4. Dựng lại báo cáo và slide (xem CLAUDE.md)
```

- **Luôn xem ảnh PNG sau khi xuất.** Kiểm tra: chữ bị cắt hay chồng nhau, nhãn xa mũi tên của nó, mũi tên chạy qua khối không liên quan.
- **Hình mới phải được người dùng duyệt** trước khi thay vào báo cáo hoặc slide.

## 10. Việc còn mở

- **C5 – cỡ chữ khi in:** trong báo cáo, hình rộng 15,5 cm, nên tên khối khi in chỉ khoảng 8pt và nhãn khoảng 6pt. Vẫn đọc được nhưng nhỏ. Chưa quyết định cách xử lý.
