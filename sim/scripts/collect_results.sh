#!/usr/bin/env bash
# Gom các kết quả nhỏ từ $DATA_DIR vào sim/results/ của repo để commit, rồi đổi PDF sang PNG.
# Chạy trên Kali (máy host, NGOÀI container), vì cần pdftoppm của Kali:
#   bash sim/scripts/collect_results.sh /data/nt140-data
# Không chép log Shadow, consensus hay shadow.data (rất lớn).
set -euo pipefail
DATA_DIR="${1:-${DATA_DIR:-$HOME/nt140-data}}"
REPO="$(cd "$(dirname "$0")/../.." && pwd)"
OUT="$REPO/sim/results"
[ -d "$DATA_DIR/runs" ] || { echo "Không thấy $DATA_DIR/runs" >&2; exit 1; }
command -v pdftoppm >/dev/null || { echo "Thiếu pdftoppm: sudo apt install poppler-utils" >&2; exit 1; }
mkdir -p "$OUT/plots" "$OUT/params" "$OUT/d2" "$OUT/guard"

# 1. Tham số và thời gian/RAM của từng run
for p in "$DATA_DIR"/runs/*/nt140_params.txt; do
    [ -f "$p" ] || continue
    cp "$p" "$OUT/params/$(basename "$(dirname "$p")").txt"
done

# 2. Biểu đồ của tornettools (PDF) -> giữ PDF và thêm PNG 150 dpi
#    (tornettools plot ghi vào plots/<tên>/, ví dụ plots/expA-s0.005/; bỏ qua trang gộp tornet.plot.pages.pdf)
for d in "$DATA_DIR"/plots/*/; do
    ls "$d"*.pdf >/dev/null 2>&1 || continue
    sub="$(basename "$d")"; mkdir -p "$OUT/plots/$sub"
    for f in "$d"*.pdf; do
        cp "$f" "$OUT/plots/$sub/"
        case "$(basename "$f")" in tornet.plot.pages.pdf) continue ;; esac
        pdftoppm -png -r 150 -singlefile "$f" "$OUT/plots/$sub/$(basename "${f%.pdf}")"
    done
done

# 3. Thí nghiệm (d2): bảng gộp và kết quả từng run
[ -f "$DATA_DIR/plots/d2_all.csv" ] && cp "$DATA_DIR/plots/d2_all.csv" "$OUT/d2/"
for d in "$DATA_DIR"/runs/*/d2; do
    [ -d "$d" ] || continue
    run="$(basename "$(dirname "$d")")"
    mkdir -p "$OUT/d2/$run"
    cp "$d"/* "$OUT/d2/$run/"
done

# 4. Thí nghiệm guard
for d in "$DATA_DIR"/plots/g-*; do
    [ -d "$d" ] || continue
    mkdir -p "$OUT/guard/$(basename "$d")"
    cp "$d"/* "$OUT/guard/$(basename "$d")/"
done

echo "Đã gom vào $OUT:"
du -sh "$OUT"
find "$OUT" -type f | sed "s|$REPO/||" | sort
