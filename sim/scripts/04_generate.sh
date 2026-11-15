#!/usr/bin/env bash
# tornettools generate: sinh một mạng Tor riêng.
#   ./04_generate.sh <network_scale> <load_scale> <tên_run>
#   ví dụ: ./04_generate.sh 0.001 1.0 s0.001-l1.0-r1
source "$(dirname "$0")/common.sh"
SCALE="${1:?network_scale, vd 0.001}"; LOAD="${2:?load_scale, vd 1.0}"; NAME="${3:?tên run}"

cd "$STAGING" 2>/dev/null || die "Chưa stage – chạy 03_stage.sh trước."
RELAY=$(ls relayinfo_staging_*.json | head -1); USERINFO=$(ls userinfo_staging_*.json | head -1)
mkdir -p "$RUNS"
OUT="$RUNS/$NAME"
[ -e "$OUT" ] && die "$OUT đã tồn tại – xoá hoặc đặt tên khác."

log "generate: network_scale=$SCALE load_scale=$LOAD -> $OUT"
tornettools --seed "$SEED" generate \
    "$RELAY" "$USERINFO" networkinfo_staging.gml "$TMODEL" \
    --network_scale "$SCALE" \
    --load_scale "$LOAD" \
    --events BW,CIRC \
    --prefix "$OUT"

# ghi lại tham số để báo cáo
cat > "$OUT/nt140_params.txt" <<EOF
month=$MONTH
network_scale=$SCALE
load_scale=$LOAD
seed=$SEED
generated_at=$(date -Is)
EOF
grep -E "stop_time" "$OUT/shadow.config.yaml" || true
