#!/usr/bin/env bash
# Chạy ví dụ "Simple Tor Network" trong tài liệu Shadow:
# 1 directory authority, 2 exit, 4 relay, 1 fileserver, 1 client (không qua Tor), 1 torclient (qua Tor);
# 30 phút thời gian mô phỏng.  https://shadow.github.io/docs/guide/getting_started_tor.html
source "$(dirname "$0")/common.sh"

SRC=/opt/src/shadow/examples/docs/tor
[ -d "$SRC" ] || die "Không thấy $SRC (bản Shadow này không có ví dụ docs/tor; dùng image latest)."

OUT="$DATA/example-tor"
rm -rf "$OUT" && cp -r "$SRC" "$OUT" && cd "$OUT"

log "Chạy Shadow (ví dụ Tor nhỏ) – log: $OUT/shadow.log"
start=$(date +%s)
rm -rf shadow.data/
shadow --template-directory shadow.data.template shadow.yaml > shadow.log
log "Xong sau $(( $(date +%s) - start )) giây (thời gian thực)"

ok_client=$(for d in shadow.data/hosts/*client*; do grep "stream-success" "${d}"/*.stdout; done | wc -l)
ok_server=$(for d in shadow.data/hosts/fileserver*; do grep "stream-success" "${d}"/*.stdout; done | wc -l)
log "Số stream thành công – phía client: $ok_client, phía fileserver: $ok_server"
echo "  (tài liệu Shadow cho kết quả mẫu là 50 / 50)"

log "Circuit mà torclient đã dựng (trích log tor, để chụp minh hoạ đường đi 3 chặng):"
grep -h "CIRC" shadow.data/hosts/torclient/*.stdout 2>/dev/null | grep BUILT | head -5 || \
    echo "  (log tor ở mức info không in sự kiện CIRC; xem shadow.data/hosts/torclient/ để tìm dòng 'circuit')"
