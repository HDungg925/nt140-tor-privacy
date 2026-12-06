#!/usr/bin/env bash
# tornettools stage: xử lý dữ liệu Tor Metrics thành thông tin relay/người dùng để sinh mạng.
# Chỉ cần chạy 1 lần cho mỗi tháng dữ liệu.
source "$(dirname "$0")/common.sh"
[ -d "$NETDATA/consensuses-$MONTH" ] || die "Chưa có dữ liệu – chạy 02_fetch_data.sh trước."

# Một số file OnionPerf trong gói CollecTor có thể bị cụt ngay từ nguồn (gặp ở tháng 2026-10:
# 2/17 file). tornettools stage sẽ dừng với EOFError, nên chuyển các file hỏng sang thư mục riêng
# (không xoá) và ghi danh sách vào onionperf_bad_files.txt để báo cáo.
OP="$NETDATA/onionperf-$MONTH"; BAD="$NETDATA/onionperf-$MONTH.bad"
if [ -d "$OP" ]; then
    : > "$NETDATA/onionperf_bad_files.txt"
    while IFS= read -r f; do
        if ! python3 -c 'import lzma,sys; lzma.open(sys.argv[1]).read()' "$f" 2>/dev/null; then
            mkdir -p "$BAD"; mv "$f" "$BAD/"
            echo "$(basename "$f")" >> "$NETDATA/onionperf_bad_files.txt"
            log "File OnionPerf hỏng, đã chuyển sang $BAD: $(basename "$f")"
        fi
    done < <(find "$OP" -name '*.xz' | sort)
    log "OnionPerf: $(find "$OP" -name '*.xz' | wc -l) file dùng được, $(wc -l < "$NETDATA/onionperf_bad_files.txt") file hỏng"
fi

mkdir -p "$STAGING" && cd "$STAGING"
log "tornettools stage (tháng $MONTH) – có thể mất 10–40 phút"
tornettools --seed "$SEED" stage \
    "$NETDATA/consensuses-$MONTH" \
    "$NETDATA/server-descriptors-$MONTH" \
    "$NETDATA/userstats-relay-country.csv" \
    "$TMODEL" \
    --onionperf_data_path "$NETDATA/onionperf-$MONTH" \
    --bandwidth_data_path "$NETDATA/bandwidth-$MONTH.csv" \
    --geoip_path "$GEOIP"
ls -la "$STAGING"
