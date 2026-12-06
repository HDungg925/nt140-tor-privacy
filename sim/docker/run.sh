#!/usr/bin/env bash
# Mở shell bên trong container mô phỏng.
#   ./run.sh                 -> dùng image nt140-shadow:latest
#   ./run.sh ci-pinned       -> dùng image nt140-shadow:ci-pinned
# Thư mục gốc của repo được gắn vào /work/repo; dữ liệu mô phỏng ghi vào /work/data
# (trên host là $DATA_DIR, mặc định ~/nt140-data – nên đặt ở phân vùng còn trống nhiều).
#
# Shadow yêu cầu khi chạy trong Docker: tăng /dev/shm và tắt seccomp của container
# (https://shadow.github.io/docs/guide/supported_platforms.html).
set -euo pipefail
cd "$(dirname "$0")"

PROFILE="${1:-latest}"
REPO_DIR="$(cd ../.. && pwd)"
DATA_DIR="${DATA_DIR:-$HOME/nt140-data}"
SHM_SIZE="${SHM_SIZE:-1024g}"   # giá trị theo ví dụ trong tài liệu Shadow; tmpfs chỉ chiếm RAM khi thực sự dùng
mkdir -p "$DATA_DIR"

docker run -it --rm \
    --name "nt140-sim-$$" \
    --shm-size="$SHM_SIZE" \
    --security-opt seccomp=unconfined \
    -v "$REPO_DIR":/work/repo \
    -v "$DATA_DIR":/work/data \
    -w /work/data \
    "nt140-shadow:${PROFILE}" \
    bash
