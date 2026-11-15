#!/usr/bin/env bash
# tornettools stage: xử lý dữ liệu Tor Metrics thành thông tin relay/người dùng để sinh mạng.
# Chỉ cần chạy 1 lần cho mỗi tháng dữ liệu.
source "$(dirname "$0")/common.sh"
[ -d "$NETDATA/consensuses-$MONTH" ] || die "Chưa có dữ liệu – chạy 02_fetch_data.sh trước."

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
