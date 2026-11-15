#!/usr/bin/env bash
# Dựng Docker image mô phỏng. Chạy trên Kali (máy host), trong thư mục sim/docker.
#   ./build.sh            -> cấu hình mặc định (Ubuntu 24.04 + Shadow v3.3.0 + bản mới nhất)
#   ./build.sh ci-pinned  -> cấu hình dự phòng đúng như CI của tornettools
# Thời gian dựng lần đầu: khoảng 20–40 phút tuỳ máy và mạng.
set -euo pipefail
cd "$(dirname "$0")"

PROFILE="${1:-latest}"
if [ "$PROFILE" = "ci-pinned" ]; then
    TAG=nt140-shadow:ci-pinned
    ARGS=(--build-arg BASE=ubuntu:22.04
          --build-arg SHADOW_REF=7ba17fb598d930c1368a6af08bb701ac7d16051d
          --build-arg TOR_REF=tor-0.4.7.13
          --build-arg TGEN_REF=3d7788bad362b4487d1145da93ab2fdb73c9b639
          --build-arg ONIONTRACE_REF=9e0e83ceb0765bc915a2888bcc02e68a5a9b848f)
else
    TAG=nt140-shadow:latest
    ARGS=()
fi

docker build "${ARGS[@]}" -t "$TAG" . 2>&1 | tee "build-${PROFILE}.log"
echo
echo "Đã dựng image: $TAG   (log: sim/docker/build-${PROFILE}.log)"
