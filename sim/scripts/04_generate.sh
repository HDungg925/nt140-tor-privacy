#!/usr/bin/env bash
# tornettools generate: sinh một mạng Tor riêng.
#   ./04_generate.sh <network_scale> <load_scale> <tên_run>
#   ví dụ: ./04_generate.sh 0.001 1.0 s0.001-l1.0-r1
#   GUARDS=1 ./04_generate.sh ...   -> bật guard cho client (thí nghiệm guard, mục F1)
# Mặc định tornettools ghi "UseEntryGuards 0" vào conf/tor.client.torrc (mọi client chạy không guard).
# GUARDS=1 chỉ sửa file cấu hình của run vừa sinh, không đụng tới mã nguồn tornettools.
source "$(dirname "$0")/common.sh"
SCALE="${1:?network_scale, vd 0.001}"; LOAD="${2:?load_scale, vd 1.0}"; NAME="${3:?tên run}"
GUARDS="${GUARDS:-0}"
[[ "$GUARDS" == 0 || "$GUARDS" == 1 ]] || die "GUARDS phải là 0 hoặc 1"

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

CLIENT_TORRC="$OUT/conf/tor.client.torrc"
[ -f "$CLIENT_TORRC" ] || die "Không thấy $CLIENT_TORRC"
if [ "$GUARDS" = 1 ]; then
    grep -qx 'UseEntryGuards 0' "$CLIENT_TORRC" \
        || die "$CLIENT_TORRC không có dòng 'UseEntryGuards 0' như dự kiến – kiểm tra phiên bản tornettools"
    sed -i 's/^UseEntryGuards 0$/UseEntryGuards 1/' "$CLIENT_TORRC"
    log "Đã bật guard: $(grep UseEntryGuards "$CLIENT_TORRC") trong $CLIENT_TORRC"
fi
grep -q "^UseEntryGuards $GUARDS$" "$CLIENT_TORRC" || die "UseEntryGuards trong $CLIENT_TORRC không khớp GUARDS=$GUARDS"

# ghi lại tham số để báo cáo
cat > "$OUT/nt140_params.txt" <<EOF
month=$MONTH
network_scale=$SCALE
load_scale=$LOAD
seed=$SEED
guards=$GUARDS
generated_at=$(date -Is)
EOF
grep -E "stop_time" "$OUT/shadow.config.yaml" || true
