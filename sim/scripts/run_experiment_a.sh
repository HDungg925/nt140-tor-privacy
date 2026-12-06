#!/usr/bin/env bash
# Thí nghiệm (a): ảnh hưởng của tải (--load_scale) lên hiệu năng.
#   SCALE=0.001 REPS=1 ./run_experiment_a.sh
# Mặc định: load_scale 1.0 1.5 2.0, mỗi mức REPS lần. Có thể chạy qua đêm.
source "$(dirname "$0")/common.sh"
HERE="$(cd "$(dirname "$0")" && pwd)"
SCALE="${SCALE:-0.001}"
REPS="${REPS:-1}"
LOADS="${LOADS:-1.0 1.5 2.0}"

names=()
for L in $LOADS; do
  for R in $(seq 1 "$REPS"); do
    NAME="a-s${SCALE}-l${L}-r${R}"
    names+=("$NAME")
    run_one "$NAME" "$SCALE" "$L" "$R" 0
  done
done

bash "$HERE/06_parse_plot.sh" "expA-s${SCALE}" "${names[@]}"
log "Hoàn tất thí nghiệm (a). Biểu đồ trong $DATA/plots/"
