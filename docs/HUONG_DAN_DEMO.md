# Hướng dẫn demo (bản cuối kỳ)

Demo trực tiếp trên máy Kali của Dũng, **có video quay sẵn làm dự phòng** (`PROJECT-REQUIREMENTS.md` mục 4.3). Gồm 3 phần:

| Phần | Nội dung | Thời lượng gợi ý |
|---|---|---|
| 1 | Tor Browser + Wireshark: chỉ thấy kết nối TLS tới Guard, không thấy tên miền đích | khoảng 3 phút |
| 2 | Tự dựng một onion service v3 và truy cập bằng Tor Browser | khoảng 3 phút |
| 3 | Mạng Tor nhỏ chạy trên Shadow (`01_example.sh`), dẫn sang phần mô phỏng | khoảng 2 phút |

**Vị trí trong bài thuyết trình (chốt 07/12/2026):** demo nằm ngay sau phần lý thuyết (slide 17 "Demo: Tor hoạt động thực tế ra sao"), trước phần mô phỏng (slide 18–22). Thứ tự 1 → 2 → 3 như bảng trên: hai phần đầu là Tor như người dùng thật vẫn dùng, phần 3 (Shadow) dẫn thẳng sang slide 18 "Vì sao mô phỏng". Câu mở đầu gợi ý: "Trước khi vào phần mô phỏng, nhóm demo nhanh xem Tor hoạt động thực tế ra sao: người quan sát mạng thấy gì, và máy chủ ẩn danh thế nào."

Kết quả các thí nghiệm lớn ((a), (d2), guard) **không chạy trực tiếp**: trình chiếu bằng biểu đồ đã chạy sẵn trên slide.

**Nguyên tắc an toàn:** không thử nghiệm hay tấn công trên mạng Tor thật (khuyến cáo của Tor Project, research.torproject.org/tools). Demo chỉ dùng Tor Browser như người dùng bình thường và bắt gói tin **của chính máy mình**. Onion service chỉ phục vụ một trang tĩnh, và tắt ngay sau buổi demo.

Mọi bước bên dưới lấy từ trang chính thức của Tor Project. Nguồn và ngày truy cập nằm ở cuối trang và trong `references/verified-facts.md`. Chỗ nào ghi **[kiểm tra khi tập]** là chi tiết giao diện chưa kiểm chứng được từ tài liệu: hãy xác nhận trong buổi tập, rồi sửa lại file này.

---

## Chuẩn bị một lần (làm trước buổi tập)

### Công cụ có sẵn trên máy (kiểm tra 05/12/2026)

- Wireshark 4.6 (user `dungx` thuộc nhóm `wireshark`, nên bắt gói được mà không cần sudo);
- OBS Studio 32.2;
- Firefox ESR của Kali (dùng để so sánh với trình duyệt thường);
- Docker image `nt140-shadow:latest` (phần 3).

### Cài Tor Browser

Theo trang cài đặt Tor Browser trên GNU/Linux của Tor Project:

1. Tải file Linux `.tar.xz` và file chữ ký `.asc` đi kèm từ trang tải chính thức (https://www.torproject.org/download/).
2. **(Khuyến nghị) Kiểm tra chữ ký** theo trang "Verify Tor Browser's signature":
   ```bash
   gpg --auto-key-locate nodefault,wkd --locate-keys torbrowser@torproject.org
   gpg --output ./tor.keyring --export 0xEF6E286DDA85EA2A4BA7DE684E2C6E8793298290
   gpgv --keyring ./tor.keyring ~/Downloads/tor-browser-linux-x86_64-<phiên bản>.tar.xz.asc ~/Downloads/tor-browser-linux-x86_64-<phiên bản>.tar.xz
   ```
   Kết quả phải có dòng `Good signature from "Tor Browser Developers (signing key) <torbrowser@torproject.org>"`.
3. Giải nén và chạy:
   ```bash
   tar -xf tor-browser-linux-x86_64-<phiên bản>.tar.xz
   cd tor-browser
   ./start-tor-browser.desktop                  # nếu lỗi: chmod +x start-tor-browser.desktop
   ./start-tor-browser.desktop --register-app   # (tuỳ chọn) thêm vào menu ứng dụng
   ```

### Cài tor (cho phần 2)

```bash
sudo apt update && sudo apt install tor
```

- **Vì sao dùng gói `tor` của Kali, không dùng kho của Tor Project:**
  - Trang cài đặt chính thức (support.torproject.org/apt/tor-deb-repo/) chỉ phát hành gói cho các bản Debian và Ubuntu đang được hỗ trợ, và yêu cầu điền codename của hệ điều hành vào `Suites:`.
  - Kali có codename `kali-rolling`, không có trong kho đó. Trang này cũng không nói gì về các bản phái sinh như Kali.
  - Gói `tor` của Kali hiện là bản 0.4.9.16 (kiểm tra bằng `apt-cache policy tor` ngày 05/12/2026), đủ cho một onion service v3 đơn giản.
- Sau khi cài, kiểm tra file cấu hình: `ls -l /etc/tor/torrc` **[kiểm tra khi tập]**. Trang hướng dẫn onion service ghi rằng vị trí file torrc có thể khác nhau tuỳ hệ điều hành.

---

## Phần 1 — Tor Browser + Wireshark: người quan sát mạng thấy gì

**Mục tiêu:** cho thấy người quan sát trên mạng cục bộ (ISP, wifi) chỉ thấy máy mình nối TLS tới **một** relay (Guard), và không thấy tên miền đang truy cập. So sánh với Firefox thường thì thấy rõ tên miền.

### Các bước

1. **So sánh trước với Firefox thường** (không qua Tor):
   - Mở Wireshark, chọn card mạng đang dùng (`eth0` hoặc `wlan0`), bấm bắt gói.
   - Trong Firefox ESR, mở một trang HTTPS, ví dụ `https://www.uit.edu.vn`.
   - Lọc theo tên miền trong bản tin bắt tay TLS:
     ```
     tls.handshake.extensions_server_name contains "uit.edu.vn"
     ```
   - Kết quả: **thấy** gói tin mang tên miền (SNI) trong ClientHello. Lọc thêm `dns.qry.name contains "uit"` cũng thấy truy vấn DNS.
   - Dừng bắt gói và đóng Firefox.
2. **Bắt gói khi dùng Tor Browser:**
   - Bấm bắt gói mới trong Wireshark.
   - Mở Tor Browser, bấm "Connect" và chờ kết nối xong.
   - Mở lại đúng trang `https://www.uit.edu.vn`.
3. **Tìm Guard:**
   - Trong Tor Browser, mở menu thông tin trang ở thanh địa chỉ để xem **sơ đồ circuit** của tab hiện tại. Theo trang hỗ trợ của Tor Project, Guard là nút đầu tiên trong circuit.
   - Sơ đồ có hiện địa chỉ IP của relay hay không: **[kiểm tra khi tập]**.
   - Cách chắc chắn trong Wireshark: vào **Statistics → Conversations → IPv4**, sắp theo Bytes. Địa chỉ trao đổi nhiều dữ liệu nhất trong lúc tải trang là Guard. Đối chiếu với IP trong sơ đồ circuit nếu Tor Browser có hiện.
4. **Lọc theo Guard:**
   ```
   ip.addr == <IP của Guard>
   ```
   Kết quả: chỉ có TCP và TLS (Application Data) tới một địa chỉ IP duy nhất.
5. **Lọc lại theo tên miền** (hai bộ lọc của bước 1): **không còn gói nào** chứa `uit.edu.vn`.

**Kịch bản nói:**
> "Với trình duyệt thường, chỉ cần lọc theo tên miền là thấy ngay máy này đang vào trang nào: tên miền nằm trong truy vấn DNS và trong bản tin bắt tay TLS. Với Tor Browser, trong Wireshark lọc theo IP của Guard thì chỉ thấy TLS tới đúng một địa chỉ. Lọc theo tên miền thì không có gói nào. Người quan sát mạng cục bộ biết máy này đang dùng Tor, nhưng không biết đang vào trang nào. Ngược lại, website chỉ thấy IP của Exit. Đây chính là Hình 3.2: Guard biết 'ai', Exit biết 'đi đâu', nhưng không relay nào biết cả hai."

Câu "biết đang dùng Tor nhưng không biết vào trang nào" là **điều quan sát được trong demo**, không trích từ tài liệu. Trang "HTTPS encryption and Tor" của Tor Project minh hoạ thông tin nào người nghe lén thấy được khi có và không có Tor; nếu muốn dẫn nguồn, hãy mở và đọc hình minh hoạ của trang đó.

### Lưu ý

- Mạng ở phòng demo có thể chặn kết nối trực tiếp tới Tor. Khi đó Tor Browser cần bridge: "Configure Connection" → mục "Bridges". Wireshark lúc này thấy kết nối tới bridge thay vì Guard (bridge thay cho Guard, xem mục 3.2.4 của báo cáo). Nếu không kịp xử lý, chuyển sang video dự phòng.
- Không mở trang cá nhân hay đăng nhập tài khoản thật trong lúc bắt gói. File `.pcapng` chứa toàn bộ lưu lượng của máy.

---

## Phần 2 — Tự dựng onion service v3

Theo trang "Set up Your Onion Service" của Tor Project (community.torproject.org/onion-services/setup/).

### Các bước

1. **Máy chủ web cục bộ.** Trang chính thức dùng nginx hoặc apache. Demo dùng máy chủ HTTP có sẵn của Python, chỉ nghe trên `127.0.0.1`, cho gọn và không phải sửa cấu hình nginx của máy:
   ```bash
   mkdir -p ~/nt140-onion && cd ~/nt140-onion
   echo '<h1>NT140 nhóm 6 – onion service v3</h1>' > index.html
   python3 -m http.server 8080 --bind 127.0.0.1
   ```
   Kiểm tra bằng Firefox: `http://127.0.0.1:8080/`.
2. **Cấu hình tor.** Thêm vào `/etc/tor/torrc` (cách viết giống ví dụ chính thức `HiddenServicePort 80 127.0.0.1:80`, chỉ đổi cổng thành 8080):
   ```
   HiddenServiceDir /var/lib/tor/nt140-demo/
   HiddenServicePort 80 127.0.0.1:8080
   ```
3. **Khởi động lại tor.** Theo trang chính thức, tor sẽ tự tạo `HiddenServiceDir` nếu chưa có:
   ```bash
   sudo systemctl restart tor
   ```
4. **Lấy địa chỉ .onion** trong file `hostname` của `HiddenServiceDir`:
   ```bash
   sudo cat /var/lib/tor/nt140-demo/hostname
   ```
   Các file còn lại trong thư mục này là **khoá của onion service**, phải giữ kín.
5. **Truy cập:** dán địa chỉ `.onion` vào Tor Browser. Mở sơ đồ circuit để cho thấy kết nối tới onion service.

**Kịch bản nói:**
> "Địa chỉ này gồm 56 ký tự, sinh ra từ khoá công khai ed25519 của service: theo address-spec, đó là base32 của khoá công khai 32 byte, 2 byte checksum và byte phiên bản 0x03. Service không mở cổng nào ra Internet; máy chủ web chỉ nghe trên 127.0.0.1. Tor Browser tìm thấy service qua các bước ở Hình 3.6: lấy descriptor từ HSDir, gửi yêu cầu qua introduction point, rồi gặp service tại rendezvous point. Hai bên không biết IP của nhau."

### Sau buổi demo

- Xoá hai dòng `HiddenService*` khỏi `/etc/tor/torrc`, rồi `sudo systemctl restart tor` (hoặc `sudo systemctl stop tor` nếu không dùng nữa).
- Không công bố địa chỉ `.onion` ở chỗ khác ngoài buổi demo. Không đưa thư mục khoá vào repo.

---

## Phần 3 — Mạng Tor nhỏ trên Shadow (dẫn vào phần mô phỏng)

```bash
# host (trong tmux; mở sẵn container trước buổi thuyết trình)
DATA_DIR=/data/nt140-data bash sim/docker/run.sh
# trong container
bash /work/repo/sim/scripts/01_example.sh
```

Chạy khoảng 5 giây thời gian thật, cho 30 phút thời gian mô phỏng. Kết quả đúng (theo tài liệu Shadow v3.3.0, đã chạy thử ngày 05/12/2026): **20 stream thành công** phía client (client 10 + torclient 10), fileserver thấy 20.

**Kịch bản nói:**
> "Đây là mạng Tor riêng, chạy hoàn toàn trong Shadow trên máy này: 1 directory authority, 2 exit, 4 relay, 1 fileserver và 2 client. Client `torclient` tải file qua Tor, còn `client` tải trực tiếp để so sánh. Shadow chạy chương trình tor thật nhưng giả lập thời gian và mạng, nên 30 phút mô phỏng chỉ mất vài giây. Kết quả: cả 20 lượt tải đều thành công. Các thí nghiệm lớn của nhóm dùng đúng cơ chế này, nhưng với mạng dựng từ dữ liệu Tor Metrics thật."

**Câu chuyển sang slide "Vì sao mô phỏng":**
> "Vừa rồi là mạng Tor thật. Còn đây là mạng Tor chạy hoàn toàn trên máy này; nhóm phóng to chính cách này lên để làm thí nghiệm."

---

## Danh sách kiểm tra trước buổi demo

- [ ] Sạc đầy máy, mang theo sạc; kiểm tra cổng xuất hình (HDMI) với máy chiếu của phòng.
- [ ] Khởi động vào **Kali**.
- [ ] `docker images` có `nt140-shadow:latest`; đã chạy thử `01_example.sh` trong ngày; mở sẵn một terminal đã vào container cho phần 3.
- [ ] Tor Browser kết nối được ở mạng của phòng demo; nếu bị chặn, đã thử bridge.
- [ ] Wireshark: chọn sẵn card mạng; ghi sẵn 3 bộ lọc ra giấy hoặc lưu thành nút lọc.
- [ ] Phần 2: `python3 -m http.server` đang chạy; `tor` đã khởi động lại; địa chỉ `.onion` đã kiểm tra truy cập được trước giờ demo (lần đầu công bố descriptor có thể mất một lúc).
- [ ] Tắt thông báo, đóng các ứng dụng chat và email; phóng to chữ terminal và Wireshark (Ctrl + `+`).
- [ ] Video dự phòng của cả 3 phần có sẵn trên máy **và** trên USB.
- [ ] Biểu đồ (a), (d2), guard đã có trên slide.

---

## Quay video dự phòng (OBS Studio)

1. **Cấu hình một lần:**
   - Settings → Video: độ phân giải ra 1920×1080, 30 fps.
   - Settings → Output: định dạng ghi `mkv`. Nếu OBS bị treo giữa chừng, file `mkv` vẫn dùng được.
2. **Scene:** một nguồn "Screen Capture" (toàn màn hình) và một nguồn "Audio Input Capture" (micro) để thuyết minh.
3. **Quay mỗi phần một file**, nói theo đúng kịch bản ở trên. Hỏng phần nào thì quay lại riêng phần đó.
4. **Đổi sang mp4:** File → Remux Recordings. Phát thử từng file từ đầu tới cuối.
5. Kiểm tra trước khi quay: chữ đọc được ở độ phân giải 1080p, không lộ thông tin cá nhân trên màn hình (tên tài khoản, tab trình duyệt khác).
6. Chép video vào USB. Không đưa video vào repo (file lớn).

---

## Nguồn (truy cập 05/12/2026)

- Cài Tor Browser trên GNU/Linux: https://support.torproject.org/tor-browser/getting-started/installing/ (tb-manual.torproject.org/installation/ hiện chuyển hướng tới một trang lỗi 404)
- Kiểm tra chữ ký Tor Browser: https://support.torproject.org/tbb/how-to-verify-signature/
- Sơ đồ circuit, Guard là nút đầu tiên: https://support.torproject.org/tor-browser/features/managing-identities/
- Bridge: https://support.torproject.org/tor-browser/circumvention/using-bridges/
- Thông tin người nghe lén thấy được khi có và không có Tor: https://support.torproject.org/about-tor/security/https-encryption-and-tor/
- Kho gói tor cho Debian/Ubuntu: https://support.torproject.org/apt/tor-deb-repo/
- Dựng onion service: https://community.torproject.org/onion-services/setup/
- Địa chỉ onion v3: spec.torproject.org, address-spec (xem `references/verified-facts.md`)
- Khuyến cáo không thử nghiệm trên mạng Tor thật: https://research.torproject.org/tools/
