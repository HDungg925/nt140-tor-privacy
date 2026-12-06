# Hướng dẫn cài đặt và chạy mô phỏng Tor (Shadow + tornettools)

Toàn bộ mô phỏng chạy trên **máy Kali 24 GB của Dũng**: dựng image, chạy thử, chạy chính thức, phân tích.
Mọi lệnh đã được đối chiếu với tài liệu chính thức (xem mục "Nguồn" cuối trang), hoặc đã chạy thật trên máy này (ghi rõ ở từng chỗ).

> Quy ước: lệnh có dấu `host$` chạy trên **Kali**; lệnh có dấu `ctr#` chạy **bên trong container**.
> Đường dẫn trên máy Dũng: repo `/data/ATM/nt140-tor-privacy`, dữ liệu `DATA_DIR=/data/nt140-data`.

---

## Trạng thái hiện tại (cập nhật 05/12/2026)

| Bước | Trạng thái |
|---|---|
| Chuyển dữ liệu Docker sang `/data` | ☑ 05/12 (xem mục 1.2: bắt buộc tắt containerd image store) |
| Dựng image `nt140-shadow:latest` (cấu hình mặc định) | ☑ 05/12, dựng thành công ngay lần đầu, image 7,34 GB. Shadow 3.3.0, tor 0.4.9.17 |
| `00_check_env.sh` | ☑ 05/12, đủ công cụ, 12 lõi, 23 GiB RAM, kernel 7.1.5 |
| `01_example.sh` | ☑ 05/12, **20/20** stream thành công, không lỗi (client 10 + torclient 10; fileserver 20), chạy 5 giây |
| Tải dữ liệu, `stage` | ☑ 05/12 (2 file OnionPerf hỏng được tự chuyển sang `.bad/`) |
| Chạy thử 0,1% → chốt quy mô, số lần lặp | ☑ 05/12: 41 phút, RAM cả máy 11,1 GB, 1,4 GB đĩa; mạng chỉ 9 relay (3 Guard, 3 Exit) → quá nhỏ cho (d2), (g). Chọn 0,005, REPS=2 |
| Chạy chính thức `run_priority.sh` | ☑ `SCALE=0.005 REPS=2`, 8/8 run xong 06/12 11:17 (84–140 phút/run, RAM cả máy cao nhất 22,4 GB ở tải 2.0). Kết quả đã gom vào `sim/results/` |
| Gom kết quả về `sim/results/` | ☐ |

Lịch dự kiến: 05/12 tới bước stage; 06/12 chạy thử rồi bắt đầu chạy chính thức qua đêm; 07–08/12 chạy tiếp; **09/12 dừng mô phỏng**, từ 10/12 dùng kết quả đã có.

---

## 0. Tổng quan quy trình

```
Kali (host) ──► Docker image "nt140-shadow" (Ubuntu 24.04 + Shadow + tor + tgen + oniontrace + tornettools)
                     │
                     ├─ 01  ví dụ Tor nhỏ của Shadow (kiểm tra môi trường, vài phút)
                     ├─ 02  tải dữ liệu Tor Metrics tháng 2026-10 (~480 MB nén)
                     ├─ 03  tornettools stage            (1 lần)
                     ├─ 04  tornettools generate          (mỗi run 1 lần; GUARDS=1 để bật guard)
                     ├─ 05  tornettools simulate          (lâu nhất, chạy qua đêm)
                     ├─ 06  tornettools parse + plot      → biểu đồ PDF của (a)
                     ├─ analyze_d2.py                     → thí nghiệm (d2)
                     └─ analyze_g.py                      → thí nghiệm guard
```

Vì sao dùng Docker: Shadow chỉ hỗ trợ chính thức Ubuntu 22.04/24.04, Debian 12/13, Fedora 42, **không có Kali**.
Tài liệu Shadow cho phép chạy trong Docker nếu tăng `/dev/shm` và tắt seccomp của container.

---

## 1. Chuẩn bị trên Kali

### 1.1. Kiểm tra phần cứng và kernel

```bash
host$ uname -r          # cần >= 5.15
host$ nproc; free -h
host$ df -h / /data     # image ~7,3 GB + dữ liệu + kết quả: cần >= 30 GB trống ở phân vùng chứa Docker và DATA_DIR
```

Máy Dũng: ổ `/` chỉ còn khoảng 3,7 GB, nên **cả dữ liệu Docker lẫn `DATA_DIR` đều phải đặt ở `/data`**.

### 1.2. Cài Docker và đặt chỗ lưu dữ liệu

```bash
host$ sudo apt update
host$ sudo apt install -y docker.io git tmux
host$ sudo systemctl enable --now docker
host$ sudo usermod -aG docker $USER     # sau đó ĐĂNG XUẤT / ĐĂNG NHẬP lại
host$ docker run --rm hello-world       # kiểm tra
```

**Chuyển dữ liệu Docker sang phân vùng lớn (bắt buộc trên máy Dũng):**

```bash
host$ sudo systemctl stop docker docker.socket
host$ echo '{"data-root": "/data/docker", "features": {"containerd-snapshotter": false}}' | sudo tee /etc/docker/daemon.json
host$ sudo systemctl start docker
host$ docker info --format '{{.Driver}} {{.DockerRootDir}}'     # phải in: overlay2 /data/docker
```

⚠️ **Chỉ đổi `data-root` là chưa đủ.** Từ Docker Engine 29.0, cài mới sẽ mặc định dùng *containerd image store*, và "containerd uses a separate storage path from the Docker data directory" (tài liệu Docker). Nghĩa là image vẫn bị ghi vào ổ `/`, không vào `data-root`.
- Ngày 05/12/2026, lần dựng đầu (chỉ đổi `data-root`) làm ổ `/` đầy 100% sau khoảng 7,4 GB cache. Phải dừng bản dựng và xoá cache (`docker builder prune -af`).
- Tài liệu Docker chỉ ghi cách *bật* tính năng này (`"containerd-snapshotter": true`). Việc đặt `false` để tắt **đã được kiểm chứng trên máy này**: sau khi đặt, `docker info` báo `overlay2 /data/docker`, bản dựng chỉ ghi vào `/data`, còn ổ `/` đứng yên.

### 1.3. Lấy repo nhóm

```bash
host$ cd /data/ATM && git clone https://github.com/<tài-khoản-của-Dũng>/nt140-tor-privacy.git
host$ cd nt140-tor-privacy
```

---

## 2. Dựng Docker image

```bash
host$ tmux new -s sim                 # chạy lâu nên luôn dùng tmux
host$ bash sim/docker/build.sh
```

- Lần đầu mất khoảng **20–40 phút** (biên dịch Shadow bằng Rust, tor, tgen, oniontrace).
- Log lưu tại `sim/docker/build-latest.log`.
- Cấu hình mặc định: Ubuntu 24.04 + **Shadow v3.3.0** + tor 0.4.9.17 + tgen/oniontrace/tornettools nhánh main. Đã dựng thành công ngày 05/12/2026.

**Nếu dựng hoặc chạy bị lỗi** do không tương thích phiên bản, dùng cấu hình dự phòng – đúng bộ phiên bản
mà CI chính thức của tornettools đã chạy thành công (Ubuntu 22.04, tor 0.4.7.13, Shadow commit 7ba17fb):

```bash
host$ bash sim/docker/build.sh ci-pinned
```

---

## 3. Vào container

```bash
host$ DATA_DIR=/data/nt140-data bash sim/docker/run.sh          # hoặc: ... run.sh ci-pinned
```

- Repo được gắn vào `/work/repo`, dữ liệu mô phỏng ghi vào `/work/data` (trên host là `$DATA_DIR`).
- Container bị xoá khi thoát (`--rm`) nhưng **dữ liệu trong `$DATA_DIR` vẫn còn**.
- Luôn chạy trong `tmux` (session `sim`): tắt cửa sổ terminal không làm dừng mô phỏng; mở lại bằng `tmux attach -t sim`.
- File do container tạo trong `$DATA_DIR` thuộc về `root`. Đọc và chép được bình thường; muốn xoá trên host thì cần `sudo`.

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
Kết quả mong đợi theo tài liệu Shadow v3.3.0 (đúng bản trong image): các client hoàn tất **tổng cộng 20 stream** (client 10 + torclient 10, mỗi bên tải 10 lần theo `count` trong cấu hình tgen); fileserver cũng thấy 20. Con số "50" trong các ghi chép trước đây là của bản tài liệu cũ. Máy Dũng (05/12/2026): 20/20, 0 lỗi, chạy 5 giây.

Thư mục host của tor (`shadow.data/hosts/torclient`...) thuộc root với quyền 700, nên muốn xem log tor thì đọc trong container (hoặc `docker exec`).

📸 Chụp màn hình kết quả. Đây cũng là phần 1 của **demo trực tiếp** (xem `HUONG_DAN_DEMO.md`).

---

## 5. Bước 02–03 – Dữ liệu và stage (chạy 1 lần)

```bash
ctr# bash /work/repo/sim/scripts/02_fetch_data.sh                    # tháng mặc định 2026-10
ctr# bash /work/repo/sim/scripts/03_stage.sh
```

- Kết quả stage nằm ở `$DATA_DIR/staging/2026-10/` (relayinfo, userinfo, networkinfo, tor_metrics).
- ⚠️ **Không dùng `KEEP_CONSENSUSES` cho dữ liệu chính thức.** Biến này (giống CI của tornettools) **xoá hẳn** mọi consensus sau N file đầu trong `netdata/2026-10/consensuses-2026-10/` để stage nhanh hơn. Dữ liệu bị xoá không tự quay lại: muốn có lại thì phải xoá thư mục đó và chạy lại `02_fetch_data.sh` để giải nén lại. Mạng dựng từ ít consensus hơn sẽ khác mạng dựng từ cả tháng.

---

## 6. Bước 04–06 – Chạy thử quy mô 0,1%

```bash
ctr# cd /work/repo/sim/scripts
ctr# bash 04_generate.sh 0.001 1.0 test-s0.001
ctr# bash 05_simulate.sh test-s0.001          # ghi lại thời gian và RAM cao nhất
ctr# bash 06_parse_plot.sh test test-s0.001
```

Sau khi chạy xong, mở `$DATA_DIR/runs/test-s0.001/nt140_params.txt` để xem:

- `wall_seconds`: thời gian chạy thật;
- `peak_used_mem_mb`: RAM dùng cao nhất (của cả máy, đo mỗi 30 giây).

Dựa vào hai số này để chốt **quy mô chính thức** (0,001–0,005) và **số lần lặp `REPS`** (2 hoặc 3).
Một lần lặp gồm 4 run (mục 7), và phải xong hết trước **09/12/2026**.
Tham khảo: README tornettools ghi mạng 1% chạy 60 phút mô phỏng có thể cần tới 30 GiB RAM.

Có thể chạy thử luôn phần phân tích trên run này:

```bash
ctr# python3 analyze_d2.py $DATA/runs/test-s0.001 --trials 5
ctr# python3 analyze_g.py --g0 $DATA/runs/test-s0.001 --out $DATA/plots/g-test --trials 5
```

---

## 7. Chạy chính thức: (a), (d2) và guard theo thứ tự ưu tiên

```bash
ctr# SCALE=0.001 REPS=2 bash /work/repo/sim/scripts/run_priority.sh
```

(thay `SCALE` và `REPS` bằng giá trị đã chốt ở mục 6)

**Nên chạy ở chế độ nền** để lỡ bấm Ctrl-C trong khung tmux không làm dừng mô phỏng (đã gặp 05/12/2026, mất 21 phút):

```bash
ctr# setsid nohup env SCALE=0.005 REPS=2 bash /work/repo/sim/scripts/run_priority.sh >> /work/data/run_priority-s0.005.log 2>&1 < /dev/null &
ctr# tail -f /work/data/run_priority-s0.005.log      # Ctrl-C ở đây chỉ dừng việc xem log
```

- ⚠️ **Không gõ `exit` trong khung chứa container.** Container được tạo với `--rm`, nên thoát shell chính là dừng container, và mô phỏng chạy nền bên trong cũng dừng theo.
- **Chặn máy ngủ trong lúc chạy:** mở một cửa sổ tmux khác (`Ctrl-b` rồi `c`) trên Kali, rồi chạy `systemd-inhibit --what=sleep:idle:handle-lid-switch --who=nt140 --why="Mo phong Shadow" sleep infinity`. Khung này phải để chạy suốt; bấm Ctrl-C trong khung này thì máy lại được phép ngủ.

Mỗi lần lặp `R` (seed = `R`) chạy 4 run theo thứ tự:

| # | Run | Dùng cho |
|---|---|---|
| 1 | `a-s<SCALE>-l1.0-rR` | (a), (d2) và G0 của thí nghiệm guard |
| 2 | `g1-s<SCALE>-l1.0-rR` | G1 của thí nghiệm guard (`UseEntryGuards 1`) |
| 3 | `a-s<SCALE>-l1.5-rR` | (a) |
| 4 | `a-s<SCALE>-l2.0-rR` | (a) |

- Xong mỗi lần lặp, script **tự phân tích ngay** với các run đã có: biểu đồ (a), (d2), guard. Vì vậy, nếu phải dừng giữa chừng (ví dụ tới hạn 09/12), vẫn có kết quả dùng được.
- Run đã xong (có `wall_seconds` trong `nt140_params.txt`) được bỏ qua. Nếu bị ngắt, **chạy lại đúng lệnh cũ** là chạy tiếp; run dở dang sẽ bị xoá và chạy lại từ đầu.
- Sau mỗi run, log tor và log tgen (trừ tgen của `perfclient*`, mà `tornettools parse` cần) được nén gzip để tiết kiệm đĩa; xem bằng `zcat`. Log oniontrace giữ nguyên. Trước mỗi run, script dừng nếu còn dưới `MIN_FREE_GB` (mặc định 12) GB trống.
- Kết quả:
  - (a): `$DATA_DIR/plots/expA-s<SCALE>.*.pdf`
  - (d2): `$DATA_DIR/runs/<run>/d2/d2_plot.png` và bảng gộp `$DATA_DIR/plots/d2_all.csv`
  - guard: `$DATA_DIR/plots/g-s<SCALE>/` (`g_time.png`, `g_circuits.png`, `g_results.csv`, `g_timeseries.csv`, `g_summary.json`)

Các script riêng vẫn dùng được khi cần chạy lẻ: `run_experiment_a.sh`, `run_experiment_d2.sh`, `run_experiment_g.sh`.

### 7a. Thí nghiệm (a): ảnh hưởng của tải

`--load_scale` = 1,0; 1,5; 2,0. Biểu đồ PDF do `tornettools plot` vẽ (thời gian tải, thông lượng, lỗi...).

### 7b. Thí nghiệm (d2): kẻ tấn công kiểm soát 5%, 10%, 20% băng thông

Dùng lại các run của (a), không cần mô phỏng thêm:

```bash
ctr# bash /work/repo/sim/scripts/run_experiment_d2.sh          # mọi run a-* đã xong
```

- Script đọc consensus trong `shadow.data/hosts/*/cached-*consensus` và sự kiện `650 CIRC ... BUILT` (PURPOSE=GENERAL) trong log OnionTrace của các host client.
- Với mỗi mức f, chọn ngẫu nhiên relay Guard và Exit tới khi đủ f băng thông (lặp 30 lần), đếm tỉ lệ circuit có **cả Guard và Exit** thuộc kẻ tấn công, so với ước lượng lý thuyết g × e.
- ⚠️ Các run của (a) **không dùng guard**: tornettools mặc định ghi `UseEntryGuards 0` vào `conf/tor.client.torrc` cho mọi client.

### 7c. Thí nghiệm guard (G0 so với G1)

```bash
ctr# SCALE=0.001 REPS=2 bash /work/repo/sim/scripts/run_experiment_g.sh            # chạy G1 còn thiếu + phân tích
ctr# ANALYZE_ONLY=1 SCALE=0.001 bash /work/repo/sim/scripts/run_experiment_g.sh    # chỉ phân tích
```

- **G0** = các run `a-s<SCALE>-l1.0-r*` của (a) (không guard).
- **G1** = `g1-s<SCALE>-l1.0-r*`: cùng quy mô, `load_scale` 1,0 và seed với G0, chỉ khác là `GUARDS=1`.
  - `04_generate.sh` đổi `UseEntryGuards 0` thành `1` trong `conf/tor.client.torrc` của run đó, sau khi `tornettools generate` chạy xong. Mã nguồn tornettools không bị sửa.
  - `nt140_params.txt` ghi `guards=0` hoặc `guards=1`.
- `analyze_g.py` chọn kẻ tấn công giống (d2). Lần chọn thứ k dùng cùng một seed ở mọi run, nên G0 và G1 cùng seed gặp cùng một kẻ tấn công. Script tính:
  1. tỉ lệ circuit bị lộ: dự kiến G0 ≈ G1 ≈ g × e;
  2. tỉ lệ **tiến trình client bị lộ ít nhất một lần** theo thời gian mô phỏng (mốc 0 là circuit đầu tiên của run, mỗi điểm cách nhau 1 phút): dự kiến G0 tăng dần, G1 dừng ở mức thấp.
- Mặc định chỉ xét host `markovclient*` (client mô phỏng người dùng). Host `perfclient*` là client đo hiệu năng, đổi circuit mỗi 10 giây (`MaxCircuitDirtiness 10 seconds`); muốn tính cả chúng thì thêm `--client-pattern client`.
- **Kiểm tra guard đã bật thật:** script in "số Guard khác nhau/client" của từng run. Với G1, con số này phải nhỏ (khoảng 1–3), còn G0 thì lớn. Nếu G1 không nhỏ hơn G0, script in `CẢNH BÁO`.

---

## 8. Đưa kết quả về báo cáo (Kali → git → Windows)

Báo cáo và slide được dựng trên Windows, còn kết quả nằm trên Kali. Chỉ commit **file nhỏ**: biểu đồ, bảng CSV/JSON, tham số. Không commit `runs/` hay log Shadow.

1. Trên Kali (**ngoài container**), gom kết quả và đổi PDF sang PNG:
   ```bash
   host$ bash sim/scripts/collect_results.sh /data/nt140-data
   ```
   Kết quả vào `sim/results/`:
   - `plots/`: PDF của tornettools + PNG 150 dpi;
   - `d2/`: `d2_all.csv` và thư mục `d2/` của từng run;
   - `guard/`: thư mục `g-s<SCALE>/`;
   - `params/`: `nt140_params.txt` của từng run (thời gian, RAM, seed, guards).
2. Xem lại danh sách file và dung lượng script in ra, rồi commit và push từ Kali:
   ```bash
   host$ git add sim/results && git commit -m "Ket qua mo phong" && git push
   ```
3. Khởi động sang Windows, `git pull`, rồi chèn hình vào `report/src/content_final.txt` và `slides/src/build_slides.js` (xem `CLAUDE.md`).

---

## 9. Xử lý sự cố thường gặp

| Hiện tượng | Cách xử lý |
|---|---|
| Ổ `/` đầy khi dựng image dù đã đổi `data-root` | Docker 29 dùng containerd image store, lưu ngoài `data-root`. Dừng bản dựng (Ctrl-C), chạy `docker builder prune -af`, rồi thêm `"features": {"containerd-snapshotter": false}` như mục 1.2 (gặp ngày 05/12/2026) |
| `tornettools stage` dừng với `EOFError: Compressed file ended before the end-of-stream marker` ở một file `onionperf...json.xz` | File OnionPerf bị cụt ngay trong gói CollecTor (tháng 2026-10 có 2/17 file như vậy). Từ 05/12/2026 `03_stage.sh` tự chuyển file hỏng sang `netdata/<MONTH>/onionperf-<MONTH>.bad/` và ghi danh sách vào `onionperf_bad_files.txt`; chạy lại `03_stage.sh` |
| `permission denied ... docker.sock` | Chưa đăng xuất/đăng nhập lại sau `usermod -aG docker` |
| `Permission denied` khi script gọi `04_generate.sh`... | Đã sửa 05/12/2026: các script gọi nhau qua `bash`, không cần quyền thực thi |
| Shadow báo lỗi liên quan seccomp / shm | Đảm bảo vào container bằng `run.sh` (có `--shm-size` và `seccomp=unconfined`) |
| Dựng image lỗi ở bước Shadow/tor | Xem `sim/docker/build-latest.log`; thử `build.sh ci-pinned` |
| Hết RAM (máy treo, process bị kill) | Giảm `SCALE` (ví dụ 0.0005) hoặc tắt ứng dụng khác |
| `tornettools generate` lỗi thiếu `tor-gencert`/`faketime` | Kiểm tra bằng `00_check_env.sh` |
| `04_generate.sh` báo không thấy `UseEntryGuards 0` | Phiên bản tornettools đã đổi cách ghi torrc; mở `$DATA_DIR/runs/<run>/conf/tor.client.torrc` để xem |
| Phân tích guard in `CẢNH BÁO ... Guard/client` | Kiểm tra `conf/tor.client.torrc` của run `g1-*` có `UseEntryGuards 1` |
| Hết dung lượng | Xoá run cũ trong `$DATA_DIR/runs/` (cần `sudo` vì file thuộc root), hoặc `tornettools archive <run>` để nén |

---

## Nguồn

- Shadow – Supported platforms (Docker: `--shm-size`, `seccomp=unconfined`): https://shadow.github.io/docs/guide/supported_platforms.html
- Shadow – Install dependencies / Install Shadow: https://shadow.github.io/docs/guide/install_dependencies.html
- Shadow – Simple Tor network example: https://shadow.github.io/docs/guide/getting_started_tor.html
- Docker – containerd image store (mặc định từ Engine 29.0 khi cài mới; lưu tách khỏi data directory): https://docs.docker.com/engine/storage/containerd/ (truy cập 05/12/2026)
- tornettools README: https://github.com/shadow/tornettools
- tornettools `generate_tor.py` (`UseEntryGuards 0` trong `tor.client.torrc`), commit e0b0b12 (22/10/2026)
- CI của tornettools (bộ phiên bản dự phòng): https://github.com/shadow/tornettools/blob/main/.github/workflows/run_all_steps.yml
- tor manual (`UseEntryGuards`, `NumEntryGuards`): `doc/man/tor.1.txt`, https://gitlab.torproject.org/tpo/core/tor
- OnionTrace `tools/oniontracetools/analysis.py` (cột unix timestamp của dòng log): https://github.com/shadow/oniontrace
- TGen: https://github.com/shadow/tgen
