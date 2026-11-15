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
| Danh sách directory authority trong mã nguồn tor (nhánh main): moria1, tor26, dizum, gabelmoo, dannenberg, maatuska, longclaw, faravahar (8 authority) + Serge (bridge authority) | https://gitlab.torproject.org/tpo/core/tor/-/raw/main/src/app/config/auth_dirs.inc |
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

## Chưa kiểm chứng trực tiếp — đánh dấu [CẦN KIỂM TRA] trong báo cáo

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
| Tham chiếu thư mục (Crossref): Chaum CACM 24(2):84–90 (1981); Syverson et al. IEEE S&P 1997 pp. 44–54; Johnson et al. CCS 2013 pp. 337–348; Panchenko et al. WPES 2011 pp. 103–114; Eckersley PETS 2010 LNCS pp. 1–18; RFC 7258 | api.crossref.org |
