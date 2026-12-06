#!/usr/bin/env python3
"""Thí nghiệm (d2): ước lượng tỉ lệ circuit có thể bị tấn công tương quan lưu lượng.

Ý tưởng: sau khi mô phỏng xong, giả sử một kẻ tấn công kiểm soát một nhóm relay chiếm
tỉ lệ f băng thông ở vị trí Guard và f băng thông ở vị trí Exit. Một circuit "bị lộ"
nếu cả chặng đầu (Guard) và chặng cuối (Exit) đều thuộc kẻ tấn công.

Đầu vào (trong thư mục một run của tornettools, vd /work/data/runs/a-s0.001-l1.0-r1):
  - shadow.data/hosts/<host>/*oniontrace*.stdout  : log OnionTrace, dòng dạng
        ... Logger: 650 CIRC <id> BUILT $FP~nick,$FP~nick,$FP~nick BUILD_FLAGS=... PURPOSE=GENERAL ...
    (định dạng LongName "$" 40*HEXDIG "~" Nickname theo control-spec)
  - shadow.data/hosts/<host>/cached-consensus hoặc cached-microdesc-consensus :
        dòng "r <nick> <identity-base64> ...", "s <flags>", "w Bandwidth=<n> ..."

Đầu ra (thư mục --out, mặc định <run>/d2):
  - d2_results.csv   : mỗi dòng = 1 mức f, gồm g, e thực tế, lý thuyết g*e, tỉ lệ mô phỏng
  - d2_summary.json  : số liệu tổng quát (số circuit, số client, consensus dùng)
  - d2_plot.png      : biểu đồ (nếu có matplotlib)

Ví dụ:
  python3 analyze_d2.py /work/data/runs/a-s0.001-l1.0-r1
  python3 analyze_d2.py RUN --fractions 0.05 0.10 0.20 --trials 30 --strategy random
"""
import argparse
import base64
import csv
import glob
import json
import os
import random
import re
import statistics
import sys

CIRC_RE = re.compile(r"Logger:\s650\sCIRC\s(\S+)\s(BUILT)\s(\S+)(.*)$")
PURPOSE_RE = re.compile(r"\sPURPOSE=(\S+)")
HOP_RE = re.compile(r"^\$([0-9A-Fa-f]{40})(?:[~=](\S+))?$")


# ------------------------------------------------------------------ consensus
def parse_consensus(path):
    """Trả về (valid_after, {FP_HEX: {"nick","flags","bw"}})."""
    relays, cur, valid_after = {}, None, ""
    with open(path, encoding="utf-8", errors="replace") as f:
        for line in f:
            if line.startswith("valid-after "):
                valid_after = line.split(" ", 1)[1].strip()
            elif line.startswith("r "):
                p = line.split()
                ident = p[2]
                fp = base64.b64decode(ident + "=" * (-len(ident) % 4)).hex().upper()
                cur = relays.setdefault(fp, {"nick": p[1], "flags": set(), "bw": 0})
            elif line.startswith("s ") and cur is not None:
                cur["flags"] = set(line.split()[1:])
            elif line.startswith("w ") and cur is not None:
                m = re.search(r"Bandwidth=(\d+)", line)
                if m:
                    cur["bw"] = int(m.group(1))
    return valid_after, relays


def find_consensus(hosts_dir):
    """Chọn consensus mới nhất (valid-after lớn nhất) trong các host."""
    best = None
    for path in glob.glob(os.path.join(hosts_dir, "*", "cached-*consensus")):
        va, relays = parse_consensus(path)
        if relays and (best is None or va > best[0]):
            best = (va, relays, path)
    if best is None:
        sys.exit("Không tìm thấy cached-consensus / cached-microdesc-consensus trong " + hosts_dir)
    return best


# ------------------------------------------------------------------ circuits
def parse_line_ts(line):
    """Thời điểm (unix, giây) của một dòng log OnionTrace: cột thứ 3, như
    oniontracetools/analysis.py (unix_ts = float(parts[2])). Trả về None nếu không đọc được."""
    parts = line.split(None, 3)
    try:
        return float(parts[2])
    except (IndexError, ValueError):
        return None


def parse_circuit_events(hosts_dir, client_pattern):
    """Đọc circuit BUILT, PURPOSE=GENERAL, >=3 chặng từ log OnionTrace của các host client.
    Trả về (danh sách (host, guard_fp, exit_fp, ts), tập host client có circuit)."""
    pat = re.compile(client_pattern)
    circuits, hosts_seen = [], set()
    for host_dir in sorted(glob.glob(os.path.join(hosts_dir, "*"))):
        host = os.path.basename(host_dir)
        if not pat.search(host):
            continue
        seen_ids = set()
        for logf in sorted(glob.glob(os.path.join(host_dir, "*oniontrace*.stdout"))):
            with open(logf, encoding="utf-8", errors="replace") as f:
                for line in f:
                    m = CIRC_RE.search(line)
                    if not m:
                        continue
                    circ_id, _, path, rest = m.groups()
                    pm = PURPOSE_RE.search(rest)
                    if not pm or pm.group(1) != "GENERAL":
                        continue
                    if circ_id in seen_ids:  # circuit bị "cannibalize" -> đã đếm
                        continue
                    hops = [HOP_RE.match(h) for h in path.split(",")]
                    if len(hops) < 3 or not all(hops):
                        continue
                    seen_ids.add(circ_id)
                    hosts_seen.add(host)
                    circuits.append((host, hops[0].group(1).upper(), hops[-1].group(1).upper(),
                                     parse_line_ts(line)))
    return circuits, hosts_seen


def parse_circuits(hosts_dir, client_pattern):
    """Như parse_circuit_events nhưng bỏ thời điểm: trả về danh sách (host, guard_fp, exit_fp)."""
    events, hosts_seen = parse_circuit_events(hosts_dir, client_pattern)
    return [(h, g, x) for h, g, x, _ in events], hosts_seen


# ------------------------------------------------------------------ adversary
def positions(relays):
    """Tập relay ứng viên cho vị trí Guard (cờ Guard, không Exit) và Exit (cờ Exit, không BadExit).
    Đây là xấp xỉ: Tor còn nhân trọng số vị trí (Wgg, Wee, ...) trong consensus."""
    ok = {fp: r for fp, r in relays.items() if "Running" in r["flags"] and "Valid" in r["flags"] and r["bw"] > 0}
    guards = {fp: r["bw"] for fp, r in ok.items() if "Guard" in r["flags"] and "Exit" not in r["flags"]}
    exits = {fp: r["bw"] for fp, r in ok.items() if "Exit" in r["flags"] and "BadExit" not in r["flags"]}
    return guards, exits


def pick(pool, frac, strategy, rng):
    """Chọn relay cho tới khi tổng băng thông >= frac tổng của pool."""
    total = sum(pool.values())
    order = sorted(pool, key=lambda fp: -pool[fp]) if strategy == "top" else rng.sample(list(pool), len(pool))
    chosen, acc = set(), 0
    for fp in order:
        if acc >= frac * total:
            break
        chosen.add(fp)
        acc += pool[fp]
    return chosen, (acc / total if total else 0.0)


def evaluate(circuits, adversary):
    n = len(circuits)
    first = sum(1 for _, g, _ in circuits if g in adversary)
    last = sum(1 for _, _, x in circuits if x in adversary)
    both = [(h, g, x) for h, g, x in circuits if g in adversary and x in adversary]
    clients = {h for h, _, _ in circuits}
    hit_clients = {h for h, _, _ in both}
    return {
        "first_hop_share": first / n if n else 0.0,
        "last_hop_share": last / n if n else 0.0,
        "compromised_share": len(both) / n if n else 0.0,
        "clients_hit_share": len(hit_clients) / len(clients) if clients else 0.0,
    }


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("run_dir", help="thư mục run (chứa shadow.data/)")
    ap.add_argument("--fractions", type=float, nargs="+", default=[0.05, 0.10, 0.20])
    ap.add_argument("--strategy", choices=["random", "top"], default="random",
                    help="random: chọn relay ngẫu nhiên tới khi đủ băng thông (lặp --trials lần); "
                         "top: chọn relay băng thông lớn nhất trước (1 lần)")
    ap.add_argument("--trials", type=int, default=20)
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--client-pattern", default="client",
                    help="regex tên host được coi là client (mặc định khớp markovclient*, perfclient*)")
    ap.add_argument("--out", default=None)
    a = ap.parse_args()

    hosts_dir = os.path.join(a.run_dir, "shadow.data", "hosts")
    if not os.path.isdir(hosts_dir):
        sys.exit("Không thấy " + hosts_dir)
    out = a.out or os.path.join(a.run_dir, "d2")
    os.makedirs(out, exist_ok=True)

    va, relays, cpath = find_consensus(hosts_dir)
    guards, exits = positions(relays)
    circuits, clients = parse_circuits(hosts_dir, a.client_pattern)
    if not circuits:
        sys.exit("Không đọc được circuit nào. Kiểm tra log OnionTrace có sự kiện CIRC (tornettools generate --events BW,CIRC).")
    unknown = sum(1 for _, g, x in circuits if g not in relays or x not in relays)

    print(f"Consensus: {cpath} (valid-after {va}) – {len(relays)} relay, "
          f"{len(guards)} ứng viên Guard, {len(exits)} ứng viên Exit")
    print(f"Circuit GENERAL đã dựng: {len(circuits)} từ {len(clients)} client host"
          + (f" ({unknown} circuit có relay không có trong consensus)" if unknown else ""))

    rng = random.Random(a.seed)
    rows = []
    trials = 1 if a.strategy == "top" else a.trials
    for f in a.fractions:
        res = []
        for _ in range(trials):
            ga, g = pick(guards, f, a.strategy, rng)
            ea, e = pick(exits, f, a.strategy, rng)
            r = evaluate(circuits, ga | ea)
            r.update(g=g, e=e, theory=g * e, n_adv_relays=len(ga | ea))
            res.append(r)

        def mean(k):
            return statistics.mean(x[k] for x in res)

        def sd(k):
            return statistics.stdev(x[k] for x in res) if len(res) > 1 else 0.0

        row = {"fraction": f, "strategy": a.strategy, "trials": trials,
               "adv_relays_mean": round(mean("n_adv_relays"), 1),
               "g_mean": round(mean("g"), 4), "e_mean": round(mean("e"), 4),
               "theory_ge_mean": round(mean("theory"), 5),
               "first_hop_share_mean": round(mean("first_hop_share"), 5),
               "last_hop_share_mean": round(mean("last_hop_share"), 5),
               "compromised_share_mean": round(mean("compromised_share"), 5),
               "compromised_share_sd": round(sd("compromised_share"), 5),
               "clients_hit_share_mean": round(mean("clients_hit_share"), 4)}
        rows.append(row)
        print(f"f={f:.2f}: lý thuyết g×e={row['theory_ge_mean']:.4f} | mô phỏng={row['compromised_share_mean']:.4f}"
              f" ± {row['compromised_share_sd']:.4f} | client có ≥1 circuit lộ: {row['clients_hit_share_mean']:.2%}")

    with open(os.path.join(out, "d2_results.csv"), "w", newline="", encoding="utf-8") as fcsv:
        w = csv.DictWriter(fcsv, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    with open(os.path.join(out, "d2_summary.json"), "w", encoding="utf-8") as fj:
        json.dump({"run_dir": os.path.abspath(a.run_dir), "consensus": cpath, "valid_after": va,
                   "n_relays": len(relays), "n_guard_candidates": len(guards), "n_exit_candidates": len(exits),
                   "n_circuits": len(circuits), "n_client_hosts": len(clients), "unknown_relay_circuits": unknown,
                   "strategy": a.strategy, "seed": a.seed, "results": rows}, fj, ensure_ascii=False, indent=2)

    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        xs = [r["fraction"] * 100 for r in rows]
        fig, ax = plt.subplots(figsize=(8, 5))
        width = 1.2
        ax.bar([x - width / 2 for x in xs], [r["theory_ge_mean"] * 100 for r in rows], width, label="Lý thuyết g × e")
        ax.bar([x + width / 2 for x in xs], [r["compromised_share_mean"] * 100 for r in rows], width,
               yerr=[r["compromised_share_sd"] * 100 for r in rows], capsize=4, label="Mô phỏng (Shadow)")
        ax.set_xlabel("Tỉ lệ băng thông mục tiêu mà kẻ tấn công muốn kiểm soát ở mỗi vị trí (%)", fontsize=13)
        ax.set_ylabel("Circuit có cả Guard và Exit bị kiểm soát (%)", fontsize=13)
        ax.set_xticks(xs)
        ax.legend(fontsize=12)
        ax.grid(axis="y", alpha=0.3)
        fig.tight_layout()
        fig.savefig(os.path.join(out, "d2_plot.png"), dpi=200)
        print("Đã vẽ", os.path.join(out, "d2_plot.png"))
    except ImportError:
        print("(Không có matplotlib – bỏ qua vẽ biểu đồ)")
    print("Kết quả:", out)


if __name__ == "__main__":
    main()
