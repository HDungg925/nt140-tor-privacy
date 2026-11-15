#!/usr/bin/env bash
# tornettools parse + plot.
#   ./06_parse_plot.sh <tên_biểu_đồ> <run1> [run2 ...]
# Mỗi run được parse (nếu chưa), rồi vẽ chung lên một bộ biểu đồ PDF trong $DATA/plots/<tên_biểu_đồ>.
source "$(dirname "$0")/common.sh"
PLOT="${1:?tên bộ biểu đồ}"; shift
[ $# -ge 1 ] || die "Cần ít nhất 1 run"

dirs=(); labels=()
for NAME in "$@"; do
    OUT="$RUNS/$NAME"
    if ! ls "$OUT"/tornet.plot.data/*.json >/dev/null 2>&1; then
        log "parse $NAME"
        tornettools parse "$OUT"
    fi
    dirs+=("$OUT"); labels+=("$NAME")
done

mkdir -p "$DATA/plots"
cd "$DATA/plots"
log "plot -> $DATA/plots/$PLOT.*.pdf"
tornettools plot \
    --tor_metrics_path "$(ls "$STAGING"/tor_metrics_*.json | head -1)" \
    --prefix "$PLOT" \
    -l "${labels[@]}" -- "${dirs[@]}"
ls -1 "$DATA/plots" | grep "^$PLOT" || true
