# Hướng dẫn cài đặt và chạy mô phỏng Tor (Shadow + tornettools)

Tài liệu dành cho **Khoa** (chạy thử trên Kali 16 GB) và **Dũng** (chạy thí nghiệm chính thức trên Kali 24 GB).
Mọi lệnh đã được đối chiếu với tài liệu chính thức (xem mục "Nguồn" cuối trang).

> Quy ước: lệnh có dấu `host$` chạy trên **Kali**; lệnh có dấu `ctr#` chạy **bên trong container**.

---

## 0. Tổng quan quy trình

```
Kali (host) ──► Docker image "nt140-shadow" (Ubuntu 24.04 + Shadow + tor + tgen + oniontrace + tornettools)
                     │
                     ├─ 01  ví dụ Tor nhỏ của Shadow (kiểm tra môi trường, ~vài phút)
                     ├─ 02  tải dữ liệu Tor Metrics tháng 2026-10 (~480 MB)
                     ├─ 03  tornettools stage            (1 lần)
                     ├─ 04  tornettools generate          (mỗi cấu hình 1 lần)
                     ├─ 05  tornettools simulate          (lâu nhất – chạy qua đêm)
                     └─ 06  tornettools parse + plot      → biểu đồ PDF
```

Vì sao dùng Docker: Shadow chỉ hỗ trợ chính thức Ubuntu 22.04/24.04, Debian 12/13, Fedora 42 – **không có Kali**.
Tài liệu Shadow cho phép chạy trong Docker nếu tăng `/dev/shm` và tắt seccomp của container.

---

## 1. Chuẩn bị trên Kali

### 1.1. Kiểm tra phần cứng và kernel

```bash
host$ uname -r          # cần >= 5.15
host$ nproc; free -h
host$ df -h /           # cần trống >= 30 GB (image ~6–8 GB + dữ liệu + kết quả)
```

Nếu phân vùng `/` ít chỗ, đặt dữ liệu sang phân vùng trống (ví dụ `/data`) bằng biến `DATA_DIR` ở bước 3.

### 1.2. Cài Docker

```bash
host$ sudo apt update
host$ sudo apt install -y docker.io git
host$ sudo systemctl enable --now docker
host$ sudo usermod -aG docker $USER     # sau đó ĐĂNG XUẤT / ĐĂNG NHẬP lại
host$ docker run --rm hello-world       # kiểm tra
```

> Nếu ổ `/` nhỏ, có thể chuyển thư mục dữ liệu của Docker sang phân vùng khác
> (`/etc/docker/daemon.json` → `{"data-root": "/data/docker"}`, rồi `sudo systemctl restart docker`).

### 1.3. Lấy repo nhóm

```bash
host$ git clone https://github.com/<tài-khoản-của-Dũng>/nt140-tor-privacy.git
host$ cd nt140-tor-privacy
```

---

## 2. Dựng Docker image

```bash
host$ bash sim/docker/build.sh
```

- Lần đầu mất khoảng **20–40 phút** (biên dịch Shadow bằng Rust, tor, tgen, oniontrace).
- Log lưu tại `sim/docker/build-latest.log` – nếu lỗi, gửi file này cho nhóm.
- Cấu hình mặc định: Ubuntu 24.04 + **Shadow v3.3.0** + tor 0.4.9.17 + tgen/oniontrace/tornettools nhánh main.

**Nếu dựng hoặc chạy bị lỗi** do không tương thích phiên bản, dùng cấu hình dự phòng – đúng bộ phiên bản
mà CI chính thức của tornettools đã chạy thành công (Ubuntu 22.04, tor 0.4.7.13, Shadow commit 7ba17fb):

```bash
host$ bash sim/docker/build.sh ci-pinned
```

---

## 3. Vào container

```bash
host$ DATA_DIR=$HOME/nt140-data bash sim/docker/run.sh          # hoặc: ... run.sh ci-pinned
```

- Repo được gắn vào `/work/repo`, dữ liệu mô phỏng ghi vào `/work/data` (trên host là `$DATA_DIR`).
- Container bị xoá khi thoát (`--rm`) nhưng **dữ liệu trong `$DATA_DIR` vẫn còn**.
- Nên mở trong `tmux` để chạy lâu không sợ mất phiên: `host$ sudo apt install tmux; tmux new -s sim`.

Kiểm tra nhanh:

```bash
ctr# bash /work/repo/sim/scripts/00_check_env.sh
```

📸 **Chụp màn hình** kết quả lệnh này cho báo cáo (Chương 4).

---

## 4. Bước 01 – Ví dụ mạng Tor nhỏ của Shadow

```bash
ctr# bash /work/repo/sim/scripts/01_example.sh
```

Mạng gồm 1 directory authority, 2 exit, 4 relay, 1 fileserver, 1 client thường và 1 torclient; mô phỏng 30 phút.
Kết quả mong đợi theo tài liệu Shadow: **50 stream thành công** ở cả phía client và fileserver.

📸 Chụp màn hình kết quả. Đây cũng là phần **demo trực tiếp** (chạy nhanh).

---

## 5. Bước 02–03 – Dữ liệu và stage (chạy 1 lần)

```bash
ctr# bash /work/repo/sim/scripts/02_fetch_data.sh                    # tháng mặc định 2026-10
ctr# bash /work/repo/sim/scripts/03_stage.sh
```

- Muốn stage nhanh hơn khi chạy thử: `KEEP_CONSENSUSES=100 bash .../02_fetch_data.sh` (giống CI của tornettools).
  ⚠️ Nếu đã giải nén đủ, lệnh này sẽ **xoá bớt** consensus – dùng cho máy chạy thử, không dùng cho thí nghiệm chính thức.
- Kết quả stage nằm ở `$DATA_DIR/staging/2026-10/` (relayinfo, userinfo, networkinfo, tor_metrics).

---

## 6. Bước 04–06 – Chạy thử quy mô 0,1% (Khoa)

```bash
ctr# cd /work/repo/sim/scripts
ctr# bash 04_generate.sh 0.001 1.0 test-s0.001
ctr# bash 05_simulate.sh test-s0.001          # ghi lại thời gian và RAM cao nhất
ctr# bash 06_parse_plot.sh test test-s0.001
```

Sau khi chạy xong, mở `$DATA_DIR/runs/test-s0.001/nt140_params.txt` để xem:

- `wall_seconds` – thời gian chạy thật,
- `peak_used_mem_mb` – RAM dùng cao nhất.

➡️ **Báo lại cho nhóm 2 con số này.** Dựa vào đó chọn quy mô chính thức (0,001–0,005) cho máy 24 GB.
Tham khảo: README tornettools ghi mạng 1% chạy 60 phút mô phỏng có thể cần tới 30 GiB RAM.

Biểu đồ PDF ở `$DATA_DIR/plots/`.

---

## 7. Thí nghiệm (a) chính thức (Dũng, máy 24 GB, chạy qua đêm)

```bash
ctr# SCALE=0.001 REPS=2 bash /work/repo/sim/scripts/run_experiment_a.sh
```

- Chạy lần lượt `--load_scale` = 1.0, 1.5, 2.0; mỗi mức `REPS` lần (seed khác nhau).
- Script tự bỏ qua run đã xong → nếu bị ngắt, chạy lại lệnh cũ là tiếp tục.
- Biểu đồ so sánh: `$DATA_DIR/plots/expA-s0.001.*.pdf`.
- Log sự kiện `CIRC` của OnionTrace (dùng cho thí nghiệm d2) nằm trong
  `$DATA_DIR/runs/<run>/shadow.data/hosts/*/oniontrace.*.stdout`.

---

## 7b. Thí nghiệm (d2) – kẻ tấn công kiểm soát 5%, 10%, 20% băng thông

Chạy sau khi thí nghiệm (a) xong (dùng lại dữ liệu, không cần mô phỏng thêm):

```bash
ctr# bash /work/repo/sim/scripts/run_experiment_d2.sh
```

- Script đọc consensus trong `shadow.data/hosts/*/cached-*consensus` và sự kiện `650 CIRC ... BUILT`
  (PURPOSE=GENERAL) trong log OnionTrace của các host client.
- Với mỗi mức f, chọn ngẫu nhiên relay Guard và Exit tới khi đủ f băng thông (lặp 30 lần), đếm tỉ lệ circuit có
  **cả Guard và Exit** thuộc kẻ tấn công, so với ước lượng lý thuyết g × e.
- Kết quả: `$DATA_DIR/runs/<run>/d2/d2_plot.png` (dùng cho báo cáo/slide) và bảng gộp `$DATA_DIR/plots/d2_all.csv`.
- Script đã được kiểm thử với dữ liệu giả lập: `python3 -m unittest sim/scripts/tests/test_analyze_d2.py`.

---

## 8. Xử lý sự cố thường gặp

| Hiện tượng | Cách xử lý |
|---|---|
| `permission denied ... docker.sock` | Chưa đăng xuất/đăng nhập lại sau `usermod -aG docker` |
| Shadow báo lỗi liên quan seccomp / shm | Đảm bảo vào container bằng `run.sh` (có `--shm-size` và `seccomp=unconfined`) |
| Dựng image lỗi ở bước Shadow/tor | Gửi `build-latest.log`; thử `build.sh ci-pinned` |
| Hết RAM (máy treo, process bị kill) | Giảm `network_scale` (vd 0.0005) hoặc tắt ứng dụng khác |
| `tornettools generate` lỗi thiếu `tor-gencert`/`faketime` | Kiểm tra bằng `00_check_env.sh` |
| Hết dung lượng | Xoá run cũ trong `$DATA_DIR/runs/`, hoặc `tornettools archive <run>` để nén |

---

## Nguồn

- Shadow – Supported platforms (Docker: `--shm-size`, `seccomp=unconfined`): https://shadow.github.io/docs/guide/supported_platforms.html
- Shadow – Install dependencies / Install Shadow: https://shadow.github.io/docs/guide/install_dependencies.html
- Shadow – Simple Tor network example: https://shadow.github.io/docs/guide/getting_started_tor.html
- tornettools README: https://github.com/shadow/tornettools
- CI của tornettools (bộ phiên bản dự phòng): https://github.com/shadow/tornettools/blob/main/.github/workflows/run_all_steps.yml
- TGen: https://github.com/shadow/tgen · OnionTrace: https://github.com/shadow/oniontrace
