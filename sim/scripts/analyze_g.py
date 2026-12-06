#!/usr/bin/env python3
"""Thí nghiệm guard (mục F1): so sánh client không dùng guard (G0) và có guard (G1).

Bối cảnh: tornettools mặc định ghi "UseEntryGuards 0" cho mọi client, nên các run của thí
nghiệm (a) là G0. Các run G1 được sinh bằng GUARDS=1 04_generate.sh (UseEntryGuards 1),
cùng network_scale, load_scale và seed với run G0 tương ứng.

Kẻ tấn công được chọn giống thí nghiệm (d2) (dùng lại hàm của analyze_d2.py): chọn ngẫu nhiên
relay ở vị trí Guard và Exit tới khi đủ tỉ lệ f băng thông. Một circuit "bị lộ" nếu cả Guard
và Exit đều thuộc kẻ tấn công. Với mỗi f và mỗi lần chọn kẻ tấn công, script tính:
  1. tỉ lệ circuit bị lộ (dự kiến G0 ≈ G1 ≈ g × e);
  2. theo thời gian mô phỏng: tỉ lệ tiến trình client đã bị lộ ít nhất một lần
     (dự kiến G0 tăng dần, G1 dừng ở mức thấp, xấp xỉ tỉ lệ client có guard thuộc kẻ tấn công).
Lần chọn kẻ tấn công thứ k ở mức f dùng cùng một seed cho mọi run, nên run G0 và G1 cùng seed
mô phỏng (cùng mạng, cùng consensus) gặp cùng một kẻ tấn công.

Thời điểm của circuit lấy từ cột unix timestamp của dòng log OnionTrace (cột thứ 3, như
oniontracetools/analysis.py). Mốc 0 của mỗi run là circuit GENERAL đầu tiên của run đó.

Mặc định chỉ xét host khớp "markovclient" (client mô phỏng người dùng). Host perfclient là
client đo hiệu năng (MaxCircuitDirtiness 10 giây); muốn tính cả chúng thì dùng --client-pattern client.

Ví dụ:
  python3 analyze_g.py --g0 RUNS/a-s0.001-l1.0-r1 --g1 RUNS/g1-s0.001-l1.0-r1 --out PLOTS/g-s0.001
Đầu ra (--out): g_results.csv, g_timeseries.csv, g_summary.json, g_time.png, g_circuits.png
"""
import argparse
import csv
import json
import math
import os
import random
import statistics
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from analyze_d2 import find_consensus, parse_circuit_events, pick, positions  # noqa: E402

GROUPS = ("G0", "G1")
GROUP_LABEL = {"G0": "Không guard (G0)", "G1": "Có guard (G1)"}
# Màu theo docs/DESIGN-SYSTEM.md mục 2.2: accent4 đỏ "tấn công" cho G0 (lộ nhiều),
# accent3 xanh "an toàn" cho G1; chữ dk1, đường lý thuyết màu muted của sơ đồ, lưới accent6.
COLOR = {"G0": "#C8553D", "G1": "#2E8B7A", "theory": "#5E4F77", "ink": "#1F1530", "grid": "#D9CCEA"}


def adversary_rng(seed, fraction, trial):
    """RNG cho lần chọn kẻ tấn công thứ `trial` ở mức `fraction`: giống nhau ở mọi run."""
    return random.Random(f"{seed}-{fraction:.4f}-{trial}")


def load_run(run_dir, client_pattern):
    hosts_dir = os.path.join(run_dir, "shadow.data", "hosts")
    if not os.path.isdir(hosts_dir):
        sys.exit("Không thấy " + hosts_dir)
    va, relays, cpath = find_consensus(hosts_dir)
    guards, exits = positions(relays)
    events, _ = parse_circuit_events(hosts_dir, client_pattern)
    no_ts = sum(1 for e in events if e[3] is None)
    events = [e for e in events if e[3] is not None]
    if not events:
        sys.exit(f"{run_dir}: không đọc được circuit nào (có thời điểm) của host khớp '{client_pattern}'.")
    t0 = min(e[3] for e in events)
    by_host = {}
    for h, g, x, ts in events:
        by_host.setdefault(h, []).append((ts - t0, g, x))
    for lst in by_host.values():
        lst.sort()
    distinct = [len({g for _, g, _ in lst}) for lst in by_host.values()]
    guards_setting = None
    params = os.path.join(run_dir, "nt140_params.txt")
    if os.path.isfile(params):
        for line in open(params, encoding="utf-8"):
            if line.startswith("guards="):
                guards_setting = line.split("=", 1)[1].strip()
    return {
        "run_dir": os.path.abspath(run_dir), "name": os.path.basename(os.path.normpath(run_dir)),
        "consensus": cpath, "valid_after": va, "guards": guards, "exits": exits,
        "by_host": by_host, "n_circuits": len(events), "circuits_without_ts": no_ts,
        "duration_s": max(e[3] for e in events) - t0,
        "distinct_first_hops_mean": statistics.mean(distinct),
        "distinct_first_hops_median": statistics.median(distinct),
        "guards_param": guards_setting,
    }


def first_hit_times(by_host, adversary):
    """{host: thời điểm (giây) của circuit bị lộ đầu tiên, hoặc None}."""
    out = {}
    for h, lst in by_host.items():
        out[h] = next((t for t, g, x in lst if g in adversary and x in adversary), None)
    return out


def hit_curve(first_times, grid):
    """Tỉ lệ host đã bị lộ ít nhất một lần tại mỗi mốc thời gian trong grid."""
    times = sorted(t for t in first_times.values() if t is not None)
    n = len(first_times)
    out, i = [], 0
    for t in grid:
        while i < len(times) and times[i] <= t:
            i += 1
        out.append(i / n if n else 0.0)
    return out


def analyze_run(run, fractions, trials, seed, grid):
    """Trả về {f: {"trials": [ {g,e,theory,compromised_share,curve} ... ]}}."""
    res = {}
    n_circ = run["n_circuits"]
    for f in fractions:
        rows = []
        for k in range(trials):
            rng = adversary_rng(seed, f, k)
            ga, g = pick(run["guards"], f, "random", rng)
            ea, e = pick(run["exits"], f, "random", rng)
            adv = ga | ea
            both = sum(1 for lst in run["by_host"].values() for _, gg, xx in lst if gg in adv and xx in adv)
            curve = hit_curve(first_hit_times(run["by_host"], adv), grid)
            rows.append({"g": g, "e": e, "theory": g * e, "compromised_share": both / n_circ,
                         "curve": curve})
        res[f] = rows
    return res


def mean_sd(xs):
    xs = list(xs)
    return (statistics.mean(xs), statistics.stdev(xs) if len(xs) > 1 else 0.0)


def plot(out, fractions, main_f, grid, agg):
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except ImportError:
        print("(Không có matplotlib – bỏ qua vẽ biểu đồ)")
        return
    plt.rcParams.update({"font.size": 14, "text.color": COLOR["ink"], "axes.labelcolor": COLOR["ink"],
                         "xtick.color": COLOR["ink"], "ytick.color": COLOR["ink"],
                         "axes.edgecolor": COLOR["theory"]})
    xs = [t / 60 for t in grid]

    # 1. tỉ lệ client bị lộ ít nhất một lần theo thời gian, ở mức f chính
    fig, ax = plt.subplots(figsize=(10, 5.6))
    for grp in GROUPS:
        if grp not in agg:
            continue
        m = agg[grp][main_f]["curve_mean"]
        s = agg[grp][main_f]["curve_sd"]
        ax.plot(xs, [v * 100 for v in m], color=COLOR[grp], linewidth=2.6, label=GROUP_LABEL[grp])
        ax.fill_between(xs, [max(0, (a - b) * 100) for a, b in zip(m, s)],
                        [min(100, (a + b) * 100) for a, b in zip(m, s)], color=COLOR[grp], alpha=0.15)
    ax.set_xlabel("Thời gian mô phỏng (phút)")
    ax.set_ylabel("Client bị lộ ít nhất một lần (%)")
    ax.set_ylim(0, 100)
    ax.set_xlim(0, xs[-1])
    ax.grid(color=COLOR["grid"], linewidth=1)
    ax.legend(loc="upper left", frameon=False)
    fig.tight_layout()
    fig.savefig(os.path.join(out, "g_time.png"), dpi=200)
    plt.close(fig)

    # 2. tỉ lệ circuit bị lộ theo f: G0, G1 và lý thuyết g × e
    fig, ax = plt.subplots(figsize=(10, 5.6))
    pos = list(range(len(fractions)))
    width = 0.26
    series = [("theory", "Lý thuyết g × e", "theory_mean", "theory_sd")] + \
             [(g, GROUP_LABEL[g], "circ_mean", "circ_sd") for g in GROUPS if g in agg]
    ref = next(g for g in GROUPS if g in agg)
    for i, (key, label, mk, sk) in enumerate(series):
        src = agg[ref] if key == "theory" else agg[key]
        off = (i - (len(series) - 1) / 2) * width
        ax.bar([p + off for p in pos], [src[f][mk] * 100 for f in fractions], width,
               yerr=[src[f][sk] * 100 for f in fractions], capsize=4, color=COLOR[key], ecolor=COLOR["ink"], label=label)
    ax.set_xticks(pos)
    ax.set_xticklabels([f"{f * 100:g}%" for f in fractions])
    ax.set_xlabel("Tỉ lệ băng thông mục tiêu mà kẻ tấn công muốn kiểm soát ở mỗi vị trí")
    ax.set_ylabel("Circuit có cả Guard và Exit bị kiểm soát (%)")
    ax.grid(axis="y", color=COLOR["grid"], linewidth=1)
    ax.set_axisbelow(True)
    ax.legend(frameon=False)
    fig.tight_layout()
    fig.savefig(os.path.join(out, "g_circuits.png"), dpi=200)
    plt.close(fig)
    print("Đã vẽ", os.path.join(out, "g_time.png"), "và g_circuits.png")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--g0", nargs="*", default=[], help="các run không guard (thí nghiệm (a), load_scale 1.0)")
    ap.add_argument("--g1", nargs="*", default=[], help="các run có guard (GUARDS=1)")
    ap.add_argument("--out", required=True)
    ap.add_argument("--fractions", type=float, nargs="+", default=[0.05, 0.10, 0.20])
    ap.add_argument("--main-fraction", type=float, default=0.10, help="mức f vẽ trên biểu đồ theo thời gian")
    ap.add_argument("--trials", type=int, default=30)
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--step", type=float, default=60.0, help="bước thời gian của đường cong (giây)")
    ap.add_argument("--client-pattern", default="markovclient")
    a = ap.parse_args()
    if not a.g0 and not a.g1:
        sys.exit("Cần ít nhất một run --g0 hoặc --g1")
    if a.main_fraction not in a.fractions:
        a.fractions.append(a.main_fraction)
        a.fractions.sort()
    os.makedirs(a.out, exist_ok=True)

    runs = {grp: [load_run(r, a.client_pattern) for r in getattr(a, grp.lower())] for grp in GROUPS}
    for grp, lst in runs.items():
        for r in lst:
            print(f"[{grp}] {r['name']}: {r['n_circuits']} circuit, {len(r['by_host'])} client, "
                  f"dài {r['duration_s'] / 60:.1f} phút, số Guard khác nhau/client: "
                  f"TB {r['distinct_first_hops_mean']:.1f}, trung vị {r['distinct_first_hops_median']:g}"
                  + (f", guards={r['guards_param']}" if r["guards_param"] is not None else ""))
            expected = {"G0": "0", "G1": "1"}[grp]
            if r["guards_param"] not in (None, expected):
                print(f"  CẢNH BÁO: {r['name']} có guards={r['guards_param']} nhưng được xếp vào {grp}")
    duration = max(r["duration_s"] for lst in runs.values() for r in lst)
    grid = [i * a.step for i in range(int(math.ceil(duration / a.step)) + 1)]

    per_run, agg = [], {}
    for grp in GROUPS:
        if not runs[grp]:
            continue
        pooled = {f: [] for f in a.fractions}
        for r in runs[grp]:
            res = analyze_run(r, a.fractions, a.trials, a.seed, grid)
            for f in a.fractions:
                pooled[f].extend(res[f])
                cm, cs = mean_sd(t["compromised_share"] for t in res[f])
                per_run.append({"group": grp, "run": r["name"], "fraction": f, "trials": a.trials,
                                "n_clients": len(r["by_host"]), "n_circuits": r["n_circuits"],
                                "distinct_first_hops_mean": round(r["distinct_first_hops_mean"], 2),
                                "g_mean": round(statistics.mean(t["g"] for t in res[f]), 4),
                                "e_mean": round(statistics.mean(t["e"] for t in res[f]), 4),
                                "theory_ge_mean": round(statistics.mean(t["theory"] for t in res[f]), 5),
                                "compromised_share_mean": round(cm, 5), "compromised_share_sd": round(cs, 5),
                                "final_hit_share_mean": round(statistics.mean(t["curve"][-1] for t in res[f]), 4)})
        agg[grp] = {}
        for f in a.fractions:
            rows = pooled[f]
            cm, cs = mean_sd(t["compromised_share"] for t in rows)
            tm, ts = mean_sd(t["theory"] for t in rows)
            curves = list(zip(*(t["curve"] for t in rows)))
            agg[grp][f] = {"circ_mean": cm, "circ_sd": cs, "theory_mean": tm, "theory_sd": ts,
                           "curve_mean": [statistics.mean(c) for c in curves],
                           "curve_sd": [statistics.stdev(c) if len(c) > 1 else 0.0 for c in curves]}
            fm = agg[grp][f]["curve_mean"]
            print(f"[{grp}] f={f:.2f}: circuit lộ {cm:.4f} ± {cs:.4f} (lý thuyết g×e {tm:.4f}); "
                  f"client bị lộ ≥1 lần: giữa phiên {fm[len(fm) // 2]:.1%}, cuối phiên {fm[-1]:.1%}")

    if "G0" in agg and "G1" in agg:
        d0 = statistics.mean(r["distinct_first_hops_mean"] for r in runs["G0"])
        d1 = statistics.mean(r["distinct_first_hops_mean"] for r in runs["G1"])
        if d1 >= d0:
            print(f"CẢNH BÁO: G1 dùng trung bình {d1:.1f} Guard/client, không ít hơn G0 ({d0:.1f}). "
                  "Kiểm tra UseEntryGuards trong conf/tor.client.torrc của các run G1.")

    with open(os.path.join(a.out, "g_results.csv"), "w", newline="", encoding="utf-8") as fcsv:
        w = csv.DictWriter(fcsv, fieldnames=list(per_run[0]))
        w.writeheader()
        w.writerows(per_run)
    with open(os.path.join(a.out, "g_timeseries.csv"), "w", newline="", encoding="utf-8") as fcsv:
        w = csv.writer(fcsv)
        w.writerow(["group", "fraction", "t_min", "hit_share_mean", "hit_share_sd"])
        for grp in agg:
            for f in a.fractions:
                for t, m, s in zip(grid, agg[grp][f]["curve_mean"], agg[grp][f]["curve_sd"]):
                    w.writerow([grp, f, round(t / 60, 3), round(m, 5), round(s, 5)])
    summary = {
        "client_pattern": a.client_pattern, "trials": a.trials, "seed": a.seed, "step_s": a.step,
        "fractions": a.fractions, "main_fraction": a.main_fraction,
        "runs": {grp: [{k: v for k, v in r.items() if k not in ("guards", "exits", "by_host")}
                       | {"n_clients": len(r["by_host"])} for r in lst] for grp, lst in runs.items()},
        "aggregate": {grp: {str(f): {"compromised_share_mean": v["circ_mean"], "compromised_share_sd": v["circ_sd"],
                                     "theory_ge_mean": v["theory_mean"],
                                     "final_hit_share_mean": v["curve_mean"][-1],
                                     "final_hit_share_sd": v["curve_sd"][-1]}
                            for f, v in d.items()} for grp, d in agg.items()},
    }
    with open(os.path.join(a.out, "g_summary.json"), "w", encoding="utf-8") as fj:
        json.dump(summary, fj, ensure_ascii=False, indent=2)
    plot(a.out, a.fractions, a.main_fraction, grid, agg)
    print("Kết quả:", a.out)


if __name__ == "__main__":
    main()
