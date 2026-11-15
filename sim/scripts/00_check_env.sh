#!/usr/bin/env bash
# Kiểm tra môi trường trong container: phiên bản công cụ, RAM, /dev/shm.
source "$(dirname "$0")/common.sh"

log "Phiên bản công cụ"
shadow --version 2>&1 | head -3 || die "Không chạy được shadow"
tor --version | head -1
for b in tgen oniontrace tor-gencert tornettools tgentools oniontracetools faketime dstat; do
    printf '  %-16s %s\n' "$b" "$(command -v $b || echo 'KHÔNG TÌM THẤY')"
done

log "Tài nguyên"
echo "  CPU (nproc): $(nproc)"
free -h | sed 's/^/  /'
df -h /dev/shm "$DATA" | sed 's/^/  /'
echo "  Kernel: $(uname -r)  (Shadow yêu cầu >= 5.15)"
