#!/usr/bin/env bash
# Chạy toàn bộ thí nghiệm (a), (d2) và guard theo thứ tự ưu tiên, để dừng giữa chừng vẫn có kết quả dùng được.
#   SCALE=0.001 REPS=2 bash run_priority.sh
# Mỗi lần lặp R (seed = R) chạy 4 run theo thứ tự:
#   a-s<SCALE>-l1.0-rR  (dùng chung cho (a), (d2) và G0)
#   g1-s<SCALE>-l1.0-rR (guard)
#   a-s<SCALE>-l1.5-rR
#   a-s<SCALE>-l2.0-rR
# Xong mỗi lần lặp thì phân tích ngay (06 parse+plot cho (a), d2, guard) với các run đã có.
# Run đã xong được bỏ qua: bị ngắt thì chạy lại đúng lệnh cũ.
source "$(dirname "$0")/common.sh"
HERE="$(cd "$(dirname "$0")" && pwd)"
SCALE="${SCALE:-0.001}"
REPS="${REPS:-1}"

analyze() {
    local a_runs=() n
    for L in 1.0 1.5 2.0; do
        for n in $(cd "$RUNS" && ls -d "a-s${SCALE}-l${L}-r"* 2>/dev/null); do
            run_done "$n" && a_runs+=("$n")
        done
    done
    if [ ${#a_runs[@]} -ge 1 ]; then
        bash "$HERE/06_parse_plot.sh" "expA-s${SCALE}" "${a_runs[@]}" || log "06_parse_plot lỗi – xem log ở trên"
        bash "$HERE/run_experiment_d2.sh" "${a_runs[@]}" || log "d2 lỗi – xem log ở trên"
    fi
    ANALYZE_ONLY=1 SCALE="$SCALE" bash "$HERE/run_experiment_g.sh" || log "phân tích guard lỗi – xem log ở trên"
}

for R in $(seq 1 "$REPS"); do
    log "=== Lần lặp $R/$REPS (seed $R) ==="
    run_one "a-s${SCALE}-l1.0-r${R}"  "$SCALE" 1.0 "$R" 0
    run_one "g1-s${SCALE}-l1.0-r${R}" "$SCALE" 1.0 "$R" 1
    run_one "a-s${SCALE}-l1.5-r${R}"  "$SCALE" 1.5 "$R" 0
    run_one "a-s${SCALE}-l2.0-r${R}"  "$SCALE" 2.0 "$R" 0
    analyze
done
log "Hoàn tất. Biểu đồ và bảng trong $DATA/plots/"
