#!/usr/bin/env bash
# tornettools simulate: chạy Shadow cho một run đã generate.
#   ./05_simulate.sh <tên_run>
# Mẹo: chạy trong tmux/screen hoặc thêm "nohup ... &" vì có thể mất nhiều giờ.
source "$(dirname "$0")/common.sh"
NAME="${1:?tên run}"; OUT="$RUNS/$NAME"
[ -f "$OUT/shadow.config.yaml" ] || die "Không thấy $OUT/shadow.config.yaml"

# Theo dõi RAM cao nhất trong lúc chạy (ghi vào nt140_mem.log)
( while sleep 30; do echo "$(date +%s) $(free -m | awk '/Mem:/{print $3}')"; done ) > "$OUT/nt140_mem.log" &
MON=$!
trap 'kill $MON 2>/dev/null || true' EXIT

log "simulate $NAME (parallelism=$(nproc))"
start=$(date +%s)
tornettools --seed "$SEED" simulate \
    --args "--parallelism=$(nproc) --seed=$SEED --template-directory=shadow.data.template --progress=true" \
    "$OUT"
dur=$(( $(date +%s) - start ))
peak=$(sort -k2 -n "$OUT/nt140_mem.log" | tail -1 | awk '{print $2}')
echo "wall_seconds=$dur" >> "$OUT/nt140_params.txt"
echo "peak_used_mem_mb=${peak:-?}" >> "$OUT/nt140_params.txt"
log "Xong sau $((dur/60)) phút; RAM dùng cao nhất ~${peak:-?} MB"
