#!/usr/bin/env bash
# Thí nghiệm (d2): chạy analyze_d2.py trên các run của thí nghiệm (a).
#   bash run_experiment_d2.sh                 # mọi run tên a-* đã chạy xong
#   bash run_experiment_d2.sh a-s0.001-l1.0-r1
# Kết quả: $DATA/runs/<run>/d2/{d2_results.csv,d2_summary.json,d2_plot.png}
#          và bảng gộp $DATA/plots/d2_all.csv
source "$(dirname "$0")/common.sh"
HERE="$(cd "$(dirname "$0")" && pwd)"

if [ $# -ge 1 ]; then names=("$@"); else
    mapfile -t all < <(cd "$RUNS" && ls -d a-* 2>/dev/null)
    names=()
    for n in "${all[@]}"; do run_done "$n" && names+=("$n"); done   # bỏ run chưa xong
fi
[ ${#names[@]} -ge 1 ] || die "Không có run nào trong $RUNS"

mkdir -p "$DATA/plots"
ALL="$DATA/plots/d2_all.csv"; rm -f "$ALL"
for NAME in "${names[@]}"; do
    log "d2: $NAME"
    python3 "$HERE/analyze_d2.py" "$RUNS/$NAME" --fractions 0.05 0.10 0.20 --trials 30 --seed 1
    csv="$RUNS/$NAME/d2/d2_results.csv"
    if [ ! -f "$ALL" ]; then echo "run,$(head -1 "$csv")" > "$ALL"; fi
    tail -n +2 "$csv" | sed "s/^/$NAME,/" >> "$ALL"
done
log "Bảng gộp: $ALL"
if command -v column >/dev/null; then column -s, -t "$ALL" | cut -c1-200; else cat "$ALL"; fi
