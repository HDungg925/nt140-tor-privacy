#!/usr/bin/env python3
"""Thí nghiệm (a): gộp số liệu hiệu năng theo mức tải (load_scale) từ tornet.plot.data của tornettools.

Đọc các file do `tornettools parse` sinh ra trong <run>/tornet.plot.data/ (chỉ phía perfclient, circuit ra Exit):
  - time_to_last_byte_recv.exit.json   {"51200": [...], "1048576": [...], "5242880": [...], "ALL": [...]} (giây)
  - perfclient_circuit_build_time.exit.json   [...] (giây)
  - perfclient_goodput_5MiB.exit.json         [...] goodput của MiB thứ 5 (từ byte 4 MiB tới 5 MiB) mỗi lượt tải 5 MiB.
      tornettools ghi theo Mibit/s (chia 2**20) và chỉ đổi sang Mbit/s khi vẽ (nhân 2**20/1e6, plot.py);
      script này đổi sang Mbit/s ngay khi đọc (MIBIT_TO_MBIT).
  - error_rate.exit.json                      {"ALL": [[tỉ lệ lỗi %, độ phân giải], ...]} (mỗi phần tử là một client)

Mức tải và lần lặp lấy từ tên run: a-s<scale>-l<load>-r<rep>.
Đầu ra (--out): a_results.csv (mỗi run một dòng), a_summary.csv (trung bình theo mức tải),
a_perf.png (1 hàng 4 ô, dùng trong báo cáo) và a_perf_grid.png (lưới 2×2, dùng trên slide).

Ví dụ: python3 analyze_a.py /work/data/runs/a-s0.005-l*-r* --out /work/data/plots/a-s0.005
Vẽ lại từ a_results.csv có sẵn (không cần dữ liệu thô): python3 analyze_a.py --from-csv sim/results/a --out sim/results/a
"""
import argparse
import csv
import json
import os
import re
import statistics

COLOR = {"ink": "#1F1530", "bar": "#6A3D9A", "dot": "#C8553D", "grid": "#D9CCEA", "edge": "#5E4F77"}
NAME_RE = re.compile(r"a-s(?P<scale>[\d.]+)-l(?P<load>[\d.]+)-r(?P<rep>\d+)$")
SEED_MARKER = ["o", "^"]  # seed 1: chấm tròn đặc, seed 2: tam giác rỗng
MIBIT_TO_MBIT = 2**20 / 1e6  # tornettools lưu goodput theo Mibit/s
METRICS = [  # (khoá, nhãn trên biểu đồ, đơn vị)
    ("ttlb_1mib", "Thời gian tải 1 MiB", "s"),
    ("ttlb_5mib", "Thời gian tải 5 MiB", "s"),
    ("circ_build", "Thời gian dựng circuit", "s"),
    ("goodput_5mib", "Goodput MiB thứ 5", "Mbit/s"),
]
FLOAT_KEYS = ("ttlb_1mib", "ttlb_5mib", "circ_build", "goodput_5mib", "error_pct")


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
        "goodput_5mib": statistics.median(gput) * MIBIT_TO_MBIT,
        "error_pct": statistics.mean(e[0] for e in err["ALL"]),
    }


def read_results(path):
    rows = []
    with open(path, encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            rows.append({"run": r["run"], "load": float(r["load"]), "rep": int(r["rep"]),
                         "n_1mib": int(r["n_1mib"]), "n_5mib": int(r["n_5mib"]),
                         **{k: float(r[k]) for k in FLOAT_KEYS}})
    return rows


def collect_runs(runs):
    rows = []
    for r in runs:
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
    return rows


def summarize(rows):
    summ = []
    for L in sorted({x["load"] for x in rows}):
        g = [x for x in rows if x["load"] == L]
        s = {"load": L, "reps": len(g)}
        for k in FLOAT_KEYS:
            s[k] = round(statistics.mean(x[k] for x in g), 4)
        summ.append(s)
    return summ


def plot(rows, summ, path, ncols, figsize, font):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.ticker import FuncFormatter
    plt.rcParams.update({"font.size": font, "text.color": COLOR["ink"], "axes.labelcolor": COLOR["ink"],
                         "xtick.color": COLOR["ink"], "ytick.color": COLOR["ink"], "axes.edgecolor": COLOR["edge"]})
    nrows = (len(METRICS) + ncols - 1) // ncols
    fig, axes = plt.subplots(nrows, ncols, figsize=figsize, squeeze=False)
    axes = axes.ravel()
    loads = [s["load"] for s in summ]
    pos = list(range(len(loads)))
    for ax, (k, label, unit) in zip(axes, METRICS):
        ax.bar(pos, [s[k] for s in summ], 0.6, color=COLOR["bar"], label="Trung bình 2 lần lặp")
        # Lần lặp thứ R dùng seed R (common.sh). Mỗi seed một kiểu chấm, lệch hai bên tâm cột,
        # thay cho nhãn chữ cạnh chấm (chữ chồng nhau khi tăng cỡ chữ).
        reps = sorted({x["rep"] for x in rows})
        for j, R in enumerate(reps):
            dx = (j - (len(reps) - 1) / 2) * 0.22
            pts = [(i + dx, x[k]) for i, L in enumerate(loads) for x in rows if x["load"] == L and x["rep"] == R]
            ax.scatter([p[0] for p in pts], [p[1] for p in pts], s=font * 7, marker=SEED_MARKER[j % len(SEED_MARKER)],
                       color=COLOR["dot"] if j == 0 else "white", edgecolor=COLOR["ink"], linewidth=1.5,
                       zorder=3, label=f"Seed {R}")
        ax.set_xticks(pos)
        ax.set_xlim(-0.5, len(loads) - 0.5)
        ax.set_xticklabels([f"{L:g}".replace(".", ",") for L in loads])
        ax.set_xlabel("Mức tải (load_scale)")
        ax.set_title(f"{label}\n({unit}, trung vị)", fontsize=font)
        ax.set_ylim(0, max(x[k] for x in rows) * 1.25)
        ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:g}".replace(".", ",")))  # dấu phẩy thập phân
        ax.grid(axis="y", color=COLOR["grid"], linewidth=1)
        ax.set_axisbelow(True)
    for ax in axes[len(METRICS):]:
        ax.set_visible(False)
    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(handles, labels, frameon=False, loc="upper center", ncol=len(handles), fontsize=font - 1)
    fig.tight_layout(rect=(0, 0, 1, 1 - 0.55 / figsize[1]))  # chừa một dòng trên cùng cho chú giải
    fig.savefig(path, dpi=200)
    plt.close(fig)
    print("Đã vẽ", path)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("runs", nargs="*")
    ap.add_argument("--from-csv", metavar="DIR", help="đọc DIR/a_results.csv thay cho thư mục run")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)

    if a.from_csv:
        rows = read_results(os.path.join(a.from_csv, "a_results.csv"))
    else:
        rows = collect_runs(a.runs)
    if not rows:
        raise SystemExit("Không đọc được run nào")
    rows.sort(key=lambda x: (x["load"], x["rep"]))

    keys = ["run", "load", "rep", "ttlb_1mib", "ttlb_5mib", "n_1mib", "n_5mib", "circ_build", "goodput_5mib", "error_pct"]
    with open(os.path.join(a.out, "a_results.csv"), "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=keys)
        w.writeheader()
        for x in rows:
            w.writerow({k: (round(x[k], 4) if isinstance(x[k], float) else x[k]) for k in keys})

    summ = summarize(rows)
    with open(os.path.join(a.out, "a_summary.csv"), "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(summ[0].keys()))
        w.writeheader()
        w.writerows(summ)
    for s in summ:
        print(s)

    # Khổ hình nhỏ + chữ 20pt để chữ còn đủ to sau khi co: báo cáo rộng 15,5 cm, slide rộng ~5,9 in
    plot(rows, summ, os.path.join(a.out, "a_perf.png"), ncols=4, figsize=(15, 5.8), font=20)
    plot(rows, summ, os.path.join(a.out, "a_perf_grid.png"), ncols=2, figsize=(10, 8.6), font=20)


if __name__ == "__main__":
    main()
