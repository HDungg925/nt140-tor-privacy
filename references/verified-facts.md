# Thông tin đã kiểm chứng (truy cập ngày 15/11/2026)

Mỗi dòng là một thông tin được dùng trong báo cáo, kèm nguồn gốc đã đọc trực tiếp. Nhóm dùng file này để đối chiếu khi review.

## Tor — đặc tả chính thức (https://spec.torproject.org/, bản in toàn bộ `print.html`)

| Thông tin | Nguồn (mục trong spec) |
|---|---|
| Fixed-length cell = 514 byte với link protocol v≥4: CircID 4 byte + Command 1 byte + Body 509 byte (v<4: 512 byte, CircID 2 byte) | tor-spec › Preliminaries (CELL_LEN, CELL_BODY_LEN, CIRCID_LEN) |
| Relay cell body: Relay command 1B, Recognized 2B, StreamID 2B, Digest 4B, Length 2B, Data, Padding (= 509 − 11 − Length) | tor-spec › Relay cells |
| RELAY_PAYLOAD_SIZE_MAX hiện là 498 byte | tor-spec › Flow control (XON/XOFF) |
| Stream cipher mặc định: AES-128 chế độ counter, IV toàn 0 | tor-spec › Preliminaries › Ciphers |
| Digest relay cell = 4 byte đầu của running digest khởi tạo từ Df/Db | tor-spec › Relay cells |
| Handshake types: 0x0000 TAP (obsolete), 0x0002 ntor (ntor+curve25519+sha256), 0x0003 ntor-v3 | tor-spec › Create/Created cells |
| Mở rộng circuit: CREATE2/CREATED2 cho hop đầu, EXTEND2/EXTENDED2 cho các hop sau | tor-spec › Create/Created, Extend/Extended |
| Cell commands: PADDING, CREATE, RELAY, DESTROY, CREATE_FAST, NETINFO, RELAY_EARLY, CREATE2, VERSIONS... | tor-spec › Cell commands |
| Ràng buộc chọn đường: chỉ chọn relay có cờ Fast; không lặp relay; không 2 relay cùng family; không 2 relay cùng /16 (IPv4) | path-spec |
| Onion v3: onion_address = base32(PUBKEY ‖ CHECKSUM ‖ VERSION), PUBKEY = khoá công khai ed25519 32 byte, VERSION = 0x03, CHECKSUM = SHA3-256(".onion checksum" ‖ PUBKEY ‖ VERSION)[:2] | address-spec |
| Onion service: ESTABLISH_RENDEZVOUS, INTRODUCE1, INTRODUCE2, RENDEZVOUS1...; khoá end-to-end dùng AES-256 + SHA3-256 thay vì AES-128 + SHA1 | rend-spec |
| Congestion control từ Tor 0.4.7, thuật toán dựa trên TCP Vegas (Proposal 324) | tor-spec › Congestion control |
| Conflux: client gộp nhiều circuit tới cùng exit thành conflux set (Proposal 329), lệnh CONFLUX_LINK/LINKED | tor-spec › relay commands |
| Pluggable transport: obfs4, snowflake là ví dụ trong pt-spec | pt-spec |
| Consensus có valid-after / fresh-until / valid-until | dir-spec › Voting timeline |

## Tor — mã nguồn và dữ liệu

| Thông tin | Nguồn |
|---|---|
| Danh sách directory authority trong mã nguồn tor (nhánh main): moria1, tor26, dizum, gabelmoo, dannenberg, maatuska, longclaw, faravahar (8 authority) + Serge (bridge authority) — **lỗi thời từ 17/11/2026**, xem dòng dưới | https://gitlab.torproject.org/tpo/core/tor/-/raw/main/src/app/config/auth_dirs.inc |
| Danh sách directory authority trong mã nguồn tor (nhánh main, HEAD eb9e11d ngày 30/11/2026): 9 authority bỏ phiếu (moria1, tor26, dizum, gabelmoo, dannenberg, maatuska, longclaw, faravahar, sekhmet) + Serge (dòng có cờ `bridge`). Lịch sử file: 81b703c (08/11/2026) xoá bastet; 471ec9c (12/11/2026) đổi IP maatuska; 1472b4c (17/11/2026) thêm sekhmet. Kiểm chứng 01/12/2026 bằng `git clone` (phiên phụ). Chỉ là danh sách ghi cứng trong mã nguồn; số authority đang ký consensus trên mạng thật chưa kiểm chứng | https://gitlab.torproject.org/tpo/core/tor/-/blob/main/src/app/config/auth_dirs.inc |
| Ngày 11/11/2026: 9 372 relay, 2 525 bridge | https://metrics.torproject.org/networksize.csv |
| Ngày 11/11/2026: ước tính ~3,26 triệu người dùng kết nối trực tiếp | https://metrics.torproject.org/userstats-relay-country.csv |
| Tor 0.4.7.7 là bản stable đầu tiên có congestion control (blog 04/05/2022) | https://blog.torproject.org/congestion-contrl-047/ |
| Arti 1.0.0 (Tor viết bằng Rust) phát hành 02/09/2022 | https://blog.torproject.org/arti_100_released/ |
| Trang Research Tools liệt kê: Chutney, Shadow (test network), TorPS (path selection), Stem/txtorcon/jtorctl (controller), Tor Metrics Library/Stem/leekspin/Zoossh (descriptor) | https://research.torproject.org/tools/ |

## Shadow / tornettools

| Thông tin | Nguồn |
|---|---|
| Shadow hỗ trợ chính thức: Ubuntu 22.04/24.04, Debian 12/13, Fedora 42 (x86-64); kernel tối thiểu 5.15; chạy được trong Docker với `--shm-size` lớn và `--security-opt seccomp=unconfined` | https://shadow.github.io/docs/guide/supported_platforms.html |
| Bản Shadow mới nhất: v3.3.0 | https://github.com/shadow/shadow/releases |
| Ví dụ Tor của Shadow: 1 authority, 2 exit, 4 relay, 1 fileserver, 1 client, 1 torclient; stop_time 30 phút | https://shadow.github.io/docs/guide/getting_started_tor.html |
| tornettools: stage → generate → simulate → parse → plot → archive; dữ liệu từ CollecTor (consensuses, server-descriptors, onionperf), metrics (userstats, bandwidth), tmodel-ccs2018 | https://github.com/shadow/tornettools (README) |
| "Simulating a '1%' Tor network for 60 simulation minutes can take as much as 30GiB of RAM" | tornettools README |
| Tham số generate: `--network_scale` (mặc định 0.1), `--process_scale` (0.01), `--server_scale` (0.1), `--load_scale` (1.0) | tornettools/tornettools (argparse) |
| OnionTrace ghi các sự kiện control port (vd. BW, CIRC, STREAM) ở chế độ `log` | https://github.com/shadow/oniontrace (README) |

## Chưa kiểm chứng trực tiếp ở lần đối chiếu này

- Tên các pluggable transport đang có trong Tor Browser (meek, WebTunnel): trang tb-manual.torproject.org không truy cập được lúc kiểm tra.
- Số lượng primary guard mặc định (guard-spec): chưa trích được con số cụ thể.

## Bổ sung (kiểm chứng thêm cùng ngày)

| Thông tin | Nguồn |
|---|---|
| Guard: {N_PRIMARY_GUARDS} = 3; {GUARD_LIFETIME} = 120 ngày (giá trị khuyến nghị) | guard-spec (spec.torproject.org) |
| Cờ relay: Running (kết nối được trong 45 phút gần nhất), Valid, Fast (top 7/8 băng thông hoặc ≥ 100 KB/s), Stable (MTBF ≥ trung vị), Exit (cho phép ra ≥ 1 dải /8 trên cổng 80 và 443), HSDir | dir-spec |
| Client chỉ gửi EXTEND2 bên trong cell RELAY_EARLY | tor-spec › Extend and Extended messages |
| TLS: mọi cài đặt NÊN hỗ trợ TLS 1.3; relay NÊN hỗ trợ TLS 1.2 và 1.3 | tor-spec |
| tornettools generate: mặc định `--events BW,CIRC` (OnionTrace ghi sự kiện CIRC); chương trình được gọi từ `~/.local/bin` | tornettools/tornettools, generate_defaults.py |
| Bộ phiên bản CI của tornettools: ubuntu 22.04, Shadow 7ba17fb (2023-05-03), tor-0.4.7.13, tgen 3d7788b, oniontrace 9e0e83c | tornettools/.github/workflows/run_all_steps.yml |
| Tag tor mới nhất trên GitLab: tor-0.4.9.17 | gitlab.torproject.org API (tags) |
| CollecTor tháng 2026-10: consensuses ~27 MB, server-descriptors ~433 MB, onionperf ~15 MB (nén) | HEAD request tới collector.torproject.org |
| Relay command: BEGIN = 1, DATA = 2, END = 3, CONNECTED = 4, EXTEND2 = 14, EXTENDED2 = 15; ESTABLISH_INTRO = 32, ESTABLISH_RENDEZVOUS = 33, INTRODUCE1 = 34, INTRODUCE2 = 35, RENDEZVOUS1 = 36, RENDEZVOUS2 = 37 (truy cập 01/12/2026) | https://spec.torproject.org/tor-spec/relay-cells.html (bảng "The relay commands are") |
| Client gửi RELAY_BEGIN tới Exit; Exit mở kết nối TCP rồi trả RELAY_CONNECTED (lỗi thì RELAY_END) (01/12/2026) | https://spec.torproject.org/tor-spec/opening-streams.html |
| Relay nhận EXTEND2 tạo cell CREATE2 gửi tới chặng kế tiếp; body của EXTENDED2 giống body của CREATED2 (01/12/2026) | https://spec.torproject.org/tor-spec/create-created-cells.html › Extend and Extended messages |
| Client nhận EXTENDED2 rồi xác minh handshake và tính khoá chung ("When a relay EXTENDED/EXTENDED2 message is received, verify the handshake, and calculate the shared keys. The circuit is now extended.") — agent chính kiểm chứng 01/12/2026 | tor-spec › Creating circuits (bản in spec.torproject.org/print.html) |
| Onion service: service dựng circuit tới các introduction point; tải descriptor lên các HSDir; client lấy descriptor từ HSDir, chọn rendezvous point, gửi yêu cầu giới thiệu qua intro point; service dựng circuit tới RP; RP nối hai circuit (01/12/2026) | https://spec.torproject.org/rend-spec/protocol-overview.html › View from 10,000 feet |
| Bridge thay cho Guard: "If UseBridges is set, then we replace the {GUARDS} set in [Sec:GUARDS] below with the list of configured bridges." Kết hợp với guard-spec › guard-selection: "Entry guards are the only nodes which a client will connect to directly" và "a three-hop exit circuit" → bridge là chặng vào, đường đi vẫn 3 chặng (01/12/2026) | https://spec.torproject.org/guard-spec/state-instances.html ; https://spec.torproject.org/guard-spec/guard-selection/index.html |
| Onion service, từng message (01/12/2026): service gửi ESTABLISH_INTRO khi lập introduction point; client "should establish a rendezvous point BEFORE trying to connect"; client gửi ESTABLISH_RENDEZVOUS (cookie 20 byte); client gửi INTRODUCE1 tới intro point; intro point gửi INTRODUCE2 "with exactly the same contents" tới service; service dựng circuit tới RP và gửi RENDEZVOUS1; RP nối hai circuit và gửi RENDEZVOUS2 về client. Client chỉ lấy descriptor từ HSDir khi chưa có bản còn hạn. Thứ tự 1–8 trong Hình 3.6 là cách đánh số để trình bày | https://spec.torproject.org/rend-spec/introduction-protocol.html ; https://spec.torproject.org/rend-spec/rendezvous-protocol.html ; https://spec.torproject.org/rend-spec/protocol-overview.html |
| Tham chiếu thư mục (Crossref): Chaum CACM 24(2):84–90 (1981); Syverson et al. IEEE S&P 1997 pp. 44–54; Johnson et al. CCS 2013 pp. 337–348; Panchenko et al. WPES 2011 pp. 103–114; Eckersley PETS 2010 LNCS pp. 1–18; RFC 7258 | api.crossref.org |

## Thí nghiệm guard (kiểm chứng 05/12/2026)

| Thông tin | Nguồn |
|---|---|
| `UseEntryGuards 0\|1`: đặt 1 thì client chọn vài entry dài hạn và cố gắng giữ chúng; "constantly changing servers increases the odds that an adversary who owns some servers will observe a fraction of your paths". Mặc định: 1 | tor manual, `doc/man/tor.1.txt`, nhánh main (gitlab.torproject.org/tpo/core/tor) |
| `NumEntryGuards`: 0 nghĩa là lấy từ tham số consensus `guard-n-primary-guards-to-use`, mặc định 1 nếu consensus không có. `NumPrimaryGuards` mặc định 3 | tor manual, như trên |
| **tornettools tắt guard cho mọi client**: `__generate_torrc_client` ghi `UseEntryGuards 0` vào `conf/tor.client.torrc`. Cả perf client và markov client đều `%include` file này (onion service cũng ghi `UseEntryGuards 0`) | tornettools `tornettools/generate_tor.py`, `generate_tgen.py` (nhánh main) |
| `--process_scale` mặc định 0,01: mỗi tiến trình tor/TGen client giả lập 1/0,01 = 100 người dùng | tornettools `tornettools/tornettools` (argparse) |

## Mô phỏng: kiểm chứng khi chạy thật (05/12/2026)

| Thông tin | Nguồn |
|---|---|
| Ví dụ Tor của Shadow v3.3.0: "clients have completed a total of **20** streams"; mỗi tgen client (`client`, `torclient`) có `count` = 10. Chạy thật trên Kali 05/12/2026: 20/20 stream-success, 0 stream-error, fileserver 20. Con số 50 ghi trước đây là của bản tài liệu cũ | `docs/getting_started_tor.md` và `examples/docs/tor/conf/tgen.*.graphml.xml` trong mã nguồn Shadow commit 5a05740ba (v3.3.0) |
| Image dựng ngày 05/12/2026: Shadow 3.3.0 (v3.3.0-0-g5a05740ba), tor 0.4.9.17, Ubuntu 24.04 | `00_check_env.sh`, `sim/docker/build-latest.log` |
| tornettools `__generate_torrc_client` ghi `ClientOnly 1`, `ORPort 0`, `DirPort 0`, `SocksPort`, `UseEntryGuards 0` vào `conf/tor.client.torrc` (thư mục `conf` của run, tham chiếu bằng `../../../conf/...` từ thư mục host) | tornettools `generate_tor.py`, `generate_defaults.py`, commit e0b0b12 (22/10/2026) |
| Perf client có `MaxCircuitDirtiness 10 seconds` (`tor.client.perf.torrc`); markov client có `MaxClientCircuitsPending 1024` | tornettools `generate_tor.py`, commit e0b0b12 |
| Dòng log OnionTrace: cột thứ 3 là unix timestamp (`unix_ts = float(parts[2])`) | oniontrace `tools/oniontracetools/analysis.py` (nhánh main, 05/12/2026) |
| Docker Engine 29.0+: containerd image store là mặc định khi cài mới; "containerd uses a separate storage path from the Docker data directory" | https://docs.docker.com/engine/storage/containerd/ (05/12/2026) |
| tornettools: mô phỏng dài 3600 giây (`SIMULATION_LENGTH_SECONDS`, "stop after 1 hour of simulated time"), 300 giây đầu là giai đoạn khởi động (`BOOTSTRAP_LENGTH_SECONDS`, tắt giới hạn băng thông và mất gói) | tornettools `generate_defaults.py`, `generate.py`, commit e0b0b12 |
| Gói `onionperf-2026-10.tar.xz` trên CollecTor (tải 05/12/2026, file tar kiểm tra `xz -t` đạt) chỉ chứa dữ liệu ngày 28–31/10 (17 file); 2 file bị cụt ngay trong gói: `2026-10-30.op-hk9a-cc…`, `2026-10-31.op-nl9a-conflux…`. `03_stage.sh` chuyển file hỏng sang `onionperf-2026-10.bad/` | kiểm tra trực tiếp trên dữ liệu tải về |
| Mạng tornettools từ dữ liệu 2026-10: `--network_scale 0.001` → 9 relay (cờ trong consensus mô phỏng: 3 Guard không Exit, 3 Exit) + 3 authority, 100 markovclient, 100 perfclient, 10 server; chạy 41 phút thật, RAM cả máy cao nhất 11,1 GB, 1,4 GB đĩa. `0.005` → 46 relay (15 guard, 8 exit, 6 exitguard, 17 middle), vẫn 100 markovclient, 100 perfclient | `shadow.config.yaml`, `nt140_params.txt` của run `test-s0.001`, `a-s0.005-l1.0-r1` (05/12/2026) |
| `tornettools parse` chỉ đọc log oniontrace và log tgen của `perfclient*` | tornettools `parse_oniontrace.py`, `parse_tgen.py` (regex tên file) |
| `tornettools parse` ghi `tornet.plot.data/`: `time_to_last_byte_recv.exit.json` theo cỡ tải (51200, 1048576, 5242880 byte; giây), `perfclient_circuit_build_time.exit.json` (giây), `perfclient_goodput_5MiB.exit.json` (MiB thứ 5 của lượt tải 5 MiB; **lưu theo Mibit/s**, `plot.py` mới nhân 2^20/1e6 để vẽ theo Mbit/s; xem dòng goodput bên dưới), `error_rate.exit.json` (mỗi client một cặp [tỉ lệ lỗi %, độ phân giải]) | tornettools `parse_tgen.py` (`__get_client_goodput`, `__get_error_rate`), `plot.py` (xlabel) trong image 05/12/2026 |
| Kết quả chính thức 0,005 (06/12/2026): run 84–140 phút thật, RAM cả máy cao nhất 14,4–22,4 GB; G1 dùng đúng 1 chặng đầu/client, G0 13–14; f = 10%: client bị lộ cuối phiên G0 98,2%, G1 18,2%; số liệu đầy đủ trong `sim/results/` | `sim/results/params`, `sim/results/guard/g-s0.005/g_summary.json` |
| Máy khởi động lại 06/12/2026 19:32 sau khi driver đồ hoạ treo; các file ghi khoảng 11:15 (giờ máy) thành 0 byte, gồm 358/706 log thô của `a-s0.005-l2.0-r2` và `tornet.plot.data` của các run r2. Run l2.0-r2 được chạy lại cùng seed 2; l1.0-r2, l1.5-r2 được parse lại từ log thô còn nguyên | kiểm tra trực tiếp (`find -size 0`, `uptime -s`) |
| `--seed` của tornettools khởi tạo PRNG chuẩn và numpy cho `generate`: lấy mẫu relay theo tần suất chạy (`__sample_relays`), chọn nút mạng cho host (`random.choice`), seed cho TGen; không đổi seed của Shadow (simulate mặc định `--seed=666`) | `bin/tornettools` dòng 151–155, 601–607; `generate_tor.py` `__sample_relays`; `generate.py` dòng 248 (image 06/12/2026) |
| Goodput trong tornettools (kiểm tra 08/12/2026): với mỗi stream của host `perfclient\d+exit`, `__get_client_goodput` lấy thời điểm (`elapsed_seconds`) nhận đủ 4 MiB và 5 MiB (`payload_bytes_recv`, nếu thiếu thì `payload_progress_recv` 0,8 của 5 MiB), tính `(end_bytes − start_bytes) × 8 / (end − start)` rồi chia 2^20 → Mibit/s, ghi `perfclient_goodput_5MiB.exit.json`; `plot.py` nhân 2^20/1e6 khi vẽ, nhãn "Goodput (Mbit/s): 4 to 5 MiB". `analyze_a.py` từ 08/12 nhân `MIBIT_TO_MBIT`; `sim/results/a/*.csv` đã quy đổi cột `goodput_5mib` | tornettools `parse_tgen.py` (`__get_client_goodput`, `__extract_client_goodput_5MiB`), `util.py` (`tgen_stream_seconds_at_bytes`), `plot.py` (`__plot_client_goodput_5MiB`), nhánh main, truy cập 08/12/2026 |
| Kết quả chính thức 0,005 (6 run a, 06/12/2026): (a) goodput 5 MiB 38,9/35,4/33,9 Mbit/s ở tải 1,0/1,5/2,0 (bản trước 08/12 ghi nhầm 37,1/33,8/32,4 "Mbit/s", thực ra là Mibit/s), lỗi 0%, dựng circuit ~0,58 s; (d2) mô phỏng 1,52/2,84/7,13% vs g×e 1,58/2,84/7,14% (f = 5/10/20%); thời gian chạy 84–142 phút | `sim/results/a/a_results.csv`, `sim/results/d2/d2_all.csv`, `runs/*/nt140_params.txt` |

## Demo (kiểm chứng 05/12/2026, trang chính thức của Tor Project)

| Thông tin | Nguồn |
|---|---|
| Cài Tor Browser trên Linux: tải file `.tar.xz`, (khuyến nghị) kiểm tra chữ ký, `tar -xf`, chạy `./start-tor-browser.desktop`, tuỳ chọn `--register-app`. tb-manual.torproject.org/installation/ chuyển hướng 301 tới một trang 404 | https://support.torproject.org/tor-browser/getting-started/installing/ |
| Khoá ký Tor Browser: fingerprint `EF6E286DDA85EA2A4BA7DE684E2C6E8793298290`; lệnh `gpg --auto-key-locate nodefault,wkd --locate-keys torbrowser@torproject.org`, `gpgv --keyring ./tor.keyring <file>.asc <file>` | https://support.torproject.org/tbb/how-to-verify-signature/ |
| "You can see a diagram of the circuit that Tor Browser is using for the current tab in the site information menu"; Guard là nút đầu tiên; Guard chỉ đổi sau 2–3 tháng. Trang không nói sơ đồ có hiện IP hay không | https://support.torproject.org/tor-browser/features/managing-identities/ |
| Kho gói tor: chỉ cho bản Debian/Ubuntu đang được hỗ trợ, `Suites:` là codename của hệ điều hành; trang không nhắc tới bản phái sinh (Kali). Gói `tor` của Kali ngày 05/12/2026: 0.4.9.16 | https://support.torproject.org/apt/tor-deb-repo/ ; `apt-cache policy tor` |
| Onion service: `HiddenServiceDir /var/lib/tor/my-website/`, `HiddenServicePort 80 127.0.0.1:80`; `sudo systemctl restart tor`; tor tự tạo `HiddenServiceDir`; địa chỉ nằm trong file `hostname`; các file khác là khoá, phải giữ kín; vị trí torrc tuỳ hệ điều hành | https://community.torproject.org/onion-services/setup/ |

## Quyền riêng tư và khuyến nghị (kiểm chứng 25/12/2026)

| Thông tin | Nguồn |
|---|---|
| Warren và Brandeis (1890): "the right to be let alone"; Harvard Law Review 4(5), tr. 193-220, doi 10.2307/1321160 | Thư mục và phần dẫn trong Stanford Encyclopedia of Philosophy, mục "Privacy" (plato.stanford.edu/entries/privacy/); Crossref. Chưa đọc trực tiếp bài gốc |
| Westin (1967, tr. 7): "the claim of individuals, groups, or institutions to determine for themselves when, how and to what extent information about them is communicated to others" | Trích trong Stanford Encyclopedia of Philosophy, như trên. Chưa đọc trực tiếp sách gốc |
| Điều 21 Hiến pháp 2013: bất khả xâm phạm về đời sống riêng tư; bí mật thư tín, điện thoại, điện tín và hình thức trao đổi thông tin riêng tư khác | xaydungchinhsach.chinhphu.vn (toàn văn Hiến pháp) |
| Luật 91/2025/QH15: thông qua 26/6/2025, hiệu lực 01/01/2026; Điều 4 quy định quyền của chủ thể dữ liệu (được biết, đồng ý, rút lại đồng ý, yêu cầu xoá) | Công báo, congbao.chinhphu.vn/van-ban/luat-so-91-2025-qh15-45578.htm |
| Khi dùng Tor Browser: đăng nhập thì website biết người dùng là ai; không torrent qua Tor; không cài thêm add-on; không mở tài liệu vừa tải khi đang trực tuyến | support.torproject.org/tor-browser/security/using-tb-safely/ |
| Gói IPv4: tiêu đề có Source Address, Destination Address (mục 3.1); module internet dùng địa chỉ trong tiêu đề để chuyển datagram tới đích | RFC 791, rfc-editor.org |
| Relay tra circuit theo circID trên từng kết nối; circID chỉ có nghĩa trên một kết nối; RELAY cell có StreamID trong phần mã hoá | spec.torproject.org/tor-spec (routing-relay-cells, cell-packet-format) |
| Hình gói IPv4: Michel Bakni, CC BY-SA 4.0; các trường khớp RFC 791. | commons.wikimedia.org/wiki/File:IPv4_Packet-en.svg |

Ghi chú 26/12/2026: báo cáo rút còn 20 tài liệu tham khảo. Hai định nghĩa của Warren-Brandeis và Westin dẫn qua Stanford Encyclopedia of Philosophy, mục "Privacy" (Roessler và DeCew, bản Winter 2026), đã đọc trực tiếp. Hiến pháp, Luật 91/2025/QH15, các RFC 791, 7258, 7858, 8446, 8484 và OnionTrace nêu tên trong câu, không còn trong danh sách.
