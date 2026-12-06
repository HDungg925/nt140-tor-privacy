#!/usr/bin/env bash
# Thí nghiệm guard (mục F1): so sánh client không guard (G0) và có guard (G1).
#   SCALE=0.001 REPS=2 bash run_experiment_g.sh            # chạy các run G1 còn thiếu rồi phân tích
#   ANALYZE_ONLY=1 SCALE=0.001 bash run_experiment_g.sh    # chỉ phân tích các run đã xong
# G0 = các run a-s<SCALE>-l1.0-r<R> của thí nghiệm (a) (tornettools mặc định UseEntryGuards 0).
# G1 = g1-s<SCALE>-l1.0-r<R>: cùng scale, load_scale 1.0 và seed R, nhưng GUARDS=1 (UseEntryGuards 1).
# Script tự bỏ qua run đã xong: bị ngắt thì chạy lại đúng lệnh cũ.
# Kết quả: $DATA/plots/g-s<SCALE>/{g_results.csv,g_timeseries.csv,g_summary.json,g_time.png,g_circuits.png}
source "$(dirname "$0")/common.sh"
HERE="$(cd "$(dirname "$0")" && pwd)"
SCALE="${SCALE:-0.001}"
REPS="${REPS:-1}"

if [ "${ANALYZE_ONLY:-0}" != 1 ]; then
    for R in $(seq 1 "$REPS"); do
        run_one "g1-s${SCALE}-l1.0-r${R}" "$SCALE" 1.0 "$R" 1
    done
fi

g0=(); g1=()
for d in "$RUNS"/a-s"${SCALE}"-l1.0-r*; do [ -d "$d" ] && run_done "$(basename "$d")" && g0+=("$d"); done
for d in "$RUNS"/g1-s"${SCALE}"-l1.0-r*; do [ -d "$d" ] && run_done "$(basename "$d")" && g1+=("$d"); done
[ ${#g0[@]} -ge 1 ] || log "Chưa có run G0 nào xong (a-s${SCALE}-l1.0-r*) – chạy run_experiment_a.sh"
[ ${#g1[@]} -ge 1 ] || log "Chưa có run G1 nào xong (g1-s${SCALE}-l1.0-r*)"
[ $(( ${#g0[@]} + ${#g1[@]} )) -ge 1 ] || die "Không có run nào để phân tích"

OUT="$DATA/plots/g-s${SCALE}"
log "Phân tích guard: G0=${#g0[@]} run, G1=${#g1[@]} run -> $OUT"
python3 "$HERE/analyze_g.py" --g0 "${g0[@]}" --g1 "${g1[@]}" --out "$OUT" \
    --fractions 0.05 0.10 0.20 --main-fraction 0.10 --trials 30 --seed 1
