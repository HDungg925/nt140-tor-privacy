#!/usr/bin/env bash
# Biến dùng chung cho các script mô phỏng (chạy BÊN TRONG container).
set -euo pipefail

export DATA=/work/data                       # gắn ra host: $DATA_DIR (mặc định ~/nt140-data)
export MONTH="${MONTH:-2026-10}"             # tháng dữ liệu Tor Metrics dùng để dựng mạng
export NETDATA="$DATA/netdata/$MONTH"        # dữ liệu tải về
export STAGING="$DATA/staging/$MONTH"        # kết quả tornettools stage
export RUNS="$DATA/runs"                     # mỗi lần mô phỏng một thư mục
export TMODEL=/opt/tmodel-ccs2018.github.io
export GEOIP=/root/.local/share/tor/geoip
export SEED="${SEED:-1}"

log() { echo -e "\033[1;32m[$(date +%H:%M:%S)]\033[0m $*"; }
die() { echo -e "\033[1;31m[LỖI]\033[0m $*" >&2; exit 1; }
