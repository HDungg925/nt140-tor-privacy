# Hướng dẫn demo

Demo gồm 3 phần độc lập, làm trên máy Linux (nhóm dùng Kali):

| Phần | Nội dung | Thời lượng |
|---|---|---|
| 1 | Tor Browser và Wireshark: người quan sát mạng chỉ thấy kết nối TLS tới Guard, không thấy tên miền đích | khoảng 3 phút |
| 2 | Tự dựng một onion service v3 và truy cập bằng Tor Browser | khoảng 3 phút |
| 3 | Mạng Tor nhỏ chạy trên Shadow (`01_example.sh`) | khoảng 2 phút |

**Nguyên tắc an toàn:** không thử nghiệm hay tấn công trên mạng Tor thật, theo khuyến cáo của Tor Project (research.torproject.org/tools). Demo chỉ dùng Tor Browser như người dùng bình thường và chỉ bắt gói tin trên máy của mình.

---

## Chuẩn bị

Cần có Wireshark (user thuộc nhóm `wireshark` để bắt gói không cần `sudo`), Firefox để so sánh, và Docker image `nt140-shadow:latest` cho phần 3 (xem [hướng dẫn cài đặt](HUONG_DAN_CAI_DAT.md)).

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

- **Vì sao dùng gói `tor` của Kali:**
  - Trang cài đặt chính thức (support.torproject.org/apt/tor-deb-repo/) chỉ phát hành gói cho các bản Debian và Ubuntu đang được hỗ trợ, và yêu cầu điền codename của hệ điều hành vào `Suites:`.
  - Kali có codename `kali-rolling`, không có trong kho đó. Trang này cũng không nói gì về các bản phái sinh như Kali.
  - Gói `tor` của Kali hiện là bản 0.4.9.16 (kiểm tra bằng `apt-cache policy tor` ngày 05/12/2026), đủ cho một onion service v3 đơn giản.
- Sau khi cài, kiểm tra file cấu hình: `ls -l /etc/tor/torrc`. Trang hướng dẫn onion service ghi rằng vị trí file torrc có thể khác nhau tuỳ hệ điều hành.

---

## Phần 1. Tor Browser + Wireshark: người quan sát mạng thấy gì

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
   - Cách chắc chắn trong Wireshark: vào **Statistics → Conversations → IPv4**, sắp theo Bytes. Địa chỉ trao đổi nhiều dữ liệu nhất trong lúc tải trang là Guard.
4. **Lọc theo Guard:**
   ```
   ip.addr == <IP của Guard>
   ```
   Kết quả: chỉ có TCP và TLS (Application Data) tới một địa chỉ IP duy nhất.
5. **Lọc lại theo tên miền** (hai bộ lọc của bước 1): **không còn gói nào** chứa `uit.edu.vn`.

**Ý nghĩa:** người quan sát mạng cục bộ biết máy này đang dùng Tor, nhưng không biết đang vào trang nào. Đây là điều quan sát được trong demo; xem thêm Hình 3.2 của báo cáo.

### Lưu ý

- Một số mạng có thể chặn kết nối trực tiếp tới Tor. Khi đó Tor Browser cần bridge: "Configure Connection" → mục "Bridges". Wireshark lúc này thấy kết nối tới bridge thay vì Guard (bridge thay cho Guard, xem mục 3.2.4 của báo cáo).
- Không mở trang cá nhân hay đăng nhập tài khoản thật trong lúc bắt gói. File `.pcapng` chứa toàn bộ lưu lượng của máy.

---

## Phần 2. Tự dựng onion service v3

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

### Dọn dẹp sau khi thử

- Xoá hai dòng `HiddenService*` khỏi `/etc/tor/torrc`, rồi `sudo systemctl restart tor` (hoặc `sudo systemctl stop tor` nếu không dùng nữa).
- Không chia sẻ thư mục khoá `/var/lib/tor/nt140-demo/`.

---

## Phần 3. Mạng Tor nhỏ trên Shadow

```bash
# host
DATA_DIR=/data/nt140-data bash sim/docker/run.sh
# trong container
bash /work/repo/sim/scripts/01_example.sh
```

Chạy khoảng 5 giây thời gian thật, cho 30 phút thời gian mô phỏng. Kết quả đúng (theo tài liệu Shadow v3.3.0): **20 stream thành công** phía client (client 10 + torclient 10), fileserver thấy 20.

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
