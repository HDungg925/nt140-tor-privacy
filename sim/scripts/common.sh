#!/usr/bin/env bash
# Biến dùng chung cho các script mô phỏng (chạy BÊN TRONG container).
set -euo pipefail

export DATA="${DATA:-/work/data}"                      # gắn ra host: $DATA_DIR (mặc định ~/nt140-data)
export MONTH="${MONTH:-2026-10}"             # tháng dữ liệu Tor Metrics dùng để dựng mạng
export NETDATA="$DATA/netdata/$MONTH"        # dữ liệu tải về
export STAGING="$DATA/staging/$MONTH"        # kết quả tornettools stage
export RUNS="$DATA/runs"                     # mỗi lần mô phỏng một thư mục
export TMODEL=/opt/tmodel-ccs2018.github.io
export GEOIP=/root/.local/share/tor/geoip
export SEED="${SEED:-1}"

log() { echo -e "\033[1;32m[$(date +%H:%M:%S)]\033[0m $*"; }
die() { echo -e "\033[1;31m[LỖI]\033[0m $*" >&2; exit 1; }

# Run đã chạy xong khi nt140_params.txt có wall_seconds (05_simulate.sh ghi ở cuối).
run_done() { [ -f "$RUNS/$1/nt140_params.txt" ] && grep -q wall_seconds "$RUNS/$1/nt140_params.txt"; }

# run_one <tên> <network_scale> <load_scale> <seed> <guards 0|1>
# Bỏ qua nếu đã xong; nếu run dở dang (bị ngắt) thì xoá và chạy lại từ đầu.
run_one() {
    local name="$1" scale="$2" load="$3" seed="$4" guards="$5"
    local here; here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
    if run_done "$name"; then log "Bỏ qua $name (đã chạy xong)"; return 0; fi
    rm -rf "${RUNS:?}/$name"
    check_free_space
    SEED="$seed" GUARDS="$guards" bash "$here/04_generate.sh" "$scale" "$load" "$name"
    SEED="$seed" bash "$here/05_simulate.sh" "$name"
    compress_run_logs "$name"
}

# Dừng nếu phân vùng chứa $DATA còn ít hơn MIN_FREE_GB (mặc định 12 GB) trước khi sinh run mới.
check_free_space() {
    local min="${MIN_FREE_GB:-12}" free
    free=$(df -BG --output=avail "$DATA" | tail -1 | tr -dc 0-9)
    [ "$free" -ge "$min" ] || die "Chỉ còn ${free} GB trống ở $DATA (cần >= ${min} GB). Dọn bớt run cũ rồi chạy lại đúng lệnh cũ."
    log "Dung lượng trống ở $DATA: ${free} GB"
}

# Nén (gzip) các log không còn cần sau khi mô phỏng xong, để tiết kiệm đĩa:
#   - log tor của mọi host;
#   - log tgen của mọi host TRỪ perfclient (tornettools parse chỉ đọc tgen của perfclient).
# Giữ nguyên log oniontrace (parse, analyze_d2.py, analyze_g.py đều đọc) và log tgen của perfclient.
# Xem bằng: zcat <file>.gz | less
compress_run_logs() {
    local hosts="$RUNS/$1/shadow.data/hosts" before after
    [ -d "$hosts" ] || return 0
    before=$(du -sm "$RUNS/$1" | cut -f1)
    find "$hosts" -type f \( -name 'tor.*.stdout' -o \( -name 'tgen.*.stdout' -not -path '*/perfclient*/*' \) \) -print0 \
        | xargs -0 -r -P "$(nproc)" -n 20 gzip -f
    after=$(du -sm "$RUNS/$1" | cut -f1)
    log "Đã nén log tor/tgen của $1: ${before} MB -> ${after} MB"
}
