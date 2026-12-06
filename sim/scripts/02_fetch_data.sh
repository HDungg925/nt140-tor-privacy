#!/usr/bin/env bash
# Tải dữ liệu Tor Metrics cho một tháng (mặc định MONTH=2026-10, ~480 MB nén) theo README tornettools.
#   MONTH=2026-10 ./02_fetch_data.sh
#   KEEP_CONSENSUSES=100 ./02_fetch_data.sh   # chỉ giữ 100 consensus để stage nhanh hơn (giống CI)
source "$(dirname "$0")/common.sh"

mkdir -p "$NETDATA" && cd "$NETDATA"
Y="${MONTH%-*}"; M="${MONTH#*-}"
LAST_DAY=$(date -d "$Y-$M-01 +1 month -1 day" +%d)

get() { [ -s "$2" ] && { log "Đã có $2"; return; }; log "Tải $2"; wget -q --show-progress -O "$2.part" "$1" && mv "$2.part" "$2"; }

get "https://collector.torproject.org/archive/relay-descriptors/consensuses/consensuses-$MONTH.tar.xz" "consensuses-$MONTH.tar.xz"
get "https://collector.torproject.org/archive/relay-descriptors/server-descriptors/server-descriptors-$MONTH.tar.xz" "server-descriptors-$MONTH.tar.xz"
get "https://collector.torproject.org/archive/onionperf/onionperf-$MONTH.tar.xz" "onionperf-$MONTH.tar.xz"
get "https://metrics.torproject.org/userstats-relay-country.csv" "userstats-relay-country.csv"
get "https://metrics.torproject.org/bandwidth.csv?start=$MONTH-01&end=$MONTH-$LAST_DAY" "bandwidth-$MONTH.csv"

for f in consensuses server-descriptors onionperf; do
    [ -d "$f-$MONTH" ] || { log "Giải nén $f-$MONTH.tar.xz"; tar xaf "$f-$MONTH.tar.xz"; }
done

if [ -n "${KEEP_CONSENSUSES:-}" ]; then
    log "Chỉ giữ $KEEP_CONSENSUSES consensus đầu tiên"
    find "consensuses-$MONTH"/ -type f | sort | tail -n +"$((KEEP_CONSENSUSES + 1))" | xargs -r rm
fi
du -sh "$NETDATA"
