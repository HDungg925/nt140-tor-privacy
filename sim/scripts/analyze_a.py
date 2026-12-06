#!/usr/bin/env python3
"""Thí nghiệm (a): gộp số liệu hiệu năng theo mức tải (load_scale) từ tornet.plot.data của tornettools.

Đọc các file do `tornettools parse` sinh ra trong <run>/tornet.plot.data/ (chỉ phía perfclient, circuit ra Exit):
  - time_to_last_byte_recv.exit.json   {"51200": [...], "1048576": [...], "5242880": [...], "ALL": [...]} (giây)
  - perfclient_circuit_build_time.exit.json   [...] (giây)
  - perfclient_goodput_5MiB.exit.json         [...] (Mbit/s, MiB thứ 5 của lượt tải 5 MiB, theo nhãn của tornettools)
  - error_rate.exit.json                      {"ALL": [[tỉ lệ lỗi %, độ phân giải], ...]} (mỗi phần tử là một client)

Mức tải và lần lặp lấy từ tên run: a-s<scale>-l<load>-r<rep>.
Đầu ra (--out): a_results.csv (mỗi run một dòng), a_summary.csv (trung bình theo mức tải), a_perf.png.

Ví dụ: python3 analyze_a.py /work/data/runs/a-s0.005-l*-r* --out /work/data/plots/a-s0.005
"""
import argparse
import csv
import json
import os
import re
import statistics

COLOR = {"ink": "#1F1530", "bar": "#6A3D9A", "dot": "#C8553D", "grid": "#D9CCEA", "edge": "#5E4F77"}
NAME_RE = re.compile(r"a-s(?P<scale>[\d.]+)-l(?P<load>[\d.]+)-r(?P<rep>\d+)$")
METRICS = [  # (khoá, nhãn trên biểu đồ, đơn vị)
    ("ttlb_1mib", "Thời gian tải 1 MiB", "s"),
    ("ttlb_5mib", "Thời gian tải 5 MiB", "s"),
    ("circ_build", "Thời gian dựng circuit", "s"),
]


def load_json(path):
    with open(path, encoding="utf-8") as fh:
        text = fh.read()
    if not text.strip():
        raise ValueError(f"file rỗng: {path}")
    return json.loads(text)


def run_metrics(run_dir):
    d = os.path.join(run_dir, "tornet.plot.data")
    ttlb = load_json(os.path.join(d, "time_to_last_byte_recv.exit.json"))
    build = load_json(os.path.join(d, "perfclient_circuit_build_time.exit.json"))
    gput = load_json(os.path.join(d, "perfclient_goodput_5MiB.exit.json"))
    err = load_json(os.path.join(d, "error_rate.exit.json"))
    return {
        "ttlb_1mib": statistics.median(ttlb["1048576"]),
        "ttlb_5mib": statistics.median(ttlb["5242880"]),
        "n_1mib": len(ttlb["1048576"]),
        "n_5mib": len(ttlb["5242880"]),
        "circ_build": statistics.median(build),
        "goodput_5mib": statistics.median(gput),
        "error_pct": statistics.mean(e[0] for e in err["ALL"]),
    }


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("runs", nargs="+")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)

    rows = []
    for r in a.runs:
        m = NAME_RE.search(os.path.basename(os.path.normpath(r)))
        if not m:
            print("Bỏ qua (tên không đúng mẫu a-s*-l*-r*):", r)
            continue
        try:
            met = run_metrics(r)
        except (OSError, ValueError, KeyError) as e:
            print("Bỏ qua", r, "-", e)
            continue
        rows.append({"run": os.path.basename(os.path.normpath(r)), "load": float(m["load"]), "rep": int(m["rep"]), **met})
    if not rows:
        raise SystemExit("Không đọc được run nào")
    rows.sort(key=lambda x: (x["load"], x["rep"]))

    keys = ["run", "load", "rep", "ttlb_1mib", "ttlb_5mib", "n_1mib", "n_5mib", "circ_build", "goodput_5mib", "error_pct"]
    with open(os.path.join(a.out, "a_results.csv"), "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=keys)
        w.writeheader()
        for x in rows:
            w.writerow({k: (round(x[k], 4) if isinstance(x[k], float) else x[k]) for k in keys})

    loads = sorted({x["load"] for x in rows})
    summ = []
    for L in loads:
        g = [x for x in rows if x["load"] == L]
        s = {"load": L, "reps": len(g)}
        for k in ("ttlb_1mib", "ttlb_5mib", "circ_build", "goodput_5mib", "error_pct"):
            s[k] = round(statistics.mean(x[k] for x in g), 4)
        summ.append(s)
    with open(os.path.join(a.out, "a_summary.csv"), "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(summ[0].keys()))
        w.writeheader()
        w.writerows(summ)
    for s in summ:
        print(s)

    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.ticker import FuncFormatter
    plt.rcParams.update({"font.size": 14, "text.color": COLOR["ink"], "axes.labelcolor": COLOR["ink"],
                         "xtick.color": COLOR["ink"], "ytick.color": COLOR["ink"], "axes.edgecolor": COLOR["edge"]})
    fig, axes = plt.subplots(1, len(METRICS), figsize=(13, 5.2))
    pos = list(range(len(loads)))
    for ax, (k, label, unit) in zip(axes, METRICS):
        ax.bar(pos, [s[k] for s in summ], 0.6, color=COLOR["bar"], label="Trung bình các lần lặp")
        for i, L in enumerate(loads):
            g = [x for x in rows if x["load"] == L]
            pts = [x[k] for x in g]
            ax.scatter([i] * len(pts), pts, s=60, color=COLOR["dot"], edgecolor=COLOR["ink"], zorder=3,
                       label="Từng lần lặp" if i == 0 else None)
            for x in g:  # lần lặp thứ R dùng seed R (common.sh)
                ax.annotate(f"seed {x['rep']}", (i, x[k]), xytext=(9, 0), textcoords="offset points",
                            ha="left", va="center", fontsize=11, color=COLOR["ink"], zorder=4,
                            bbox=dict(boxstyle="round,pad=0.15", fc="white", ec="none", alpha=0.85))
        ax.set_xticks(pos)
        ax.set_xlim(-0.5, len(loads) - 0.2)  # chừa chỗ cho nhãn seed của cột cuối
        ax.set_xticklabels([f"{L:g}".replace(".", ",") for L in loads])
        ax.set_xlabel("Mức tải (load_scale)")
        ax.set_title(f"{label} ({unit}, trung vị)", fontsize=14)
        ax.set_ylim(0, max(x[k] for x in rows) * 1.25)
        ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:g}".replace(".", ",")))  # dấu phẩy thập phân
        ax.grid(axis="y", color=COLOR["grid"], linewidth=1)
        ax.set_axisbelow(True)
    axes[0].legend(frameon=False, loc="upper left", fontsize=12)
    fig.tight_layout()
    fig.savefig(os.path.join(a.out, "a_perf.png"), dpi=200)
    print("Đã vẽ", os.path.join(a.out, "a_perf.png"))


if __name__ == "__main__":
    main()
