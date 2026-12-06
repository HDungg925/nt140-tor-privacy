"""Kiểm thử analyze_g.py (thí nghiệm guard) bằng dữ liệu giả lập, không cần Shadow.

Chạy:  python3 -m unittest sim/scripts/tests/test_analyze_g.py
Sinh 2 run giả có cùng consensus:
  - G0: mỗi circuit chọn Guard mới theo trọng số băng thông (giống UseEntryGuards 0);
  - G1: mỗi client chọn 1 Guard lúc đầu rồi giữ nguyên (giống UseEntryGuards 1).
Kết quả dự kiến: tỉ lệ circuit bị lộ của hai bên đều ≈ g × e; tỉ lệ client bị lộ ít nhất một lần
của G0 tăng dần lên cao, còn của G1 dừng ở mức thấp (≈ tỉ lệ client có Guard thuộc kẻ tấn công).
"""
import base64
import csv
import json
import os
import random
import subprocess
import sys
import tempfile
import unittest

SCRIPT = os.path.join(os.path.dirname(__file__), "..", "analyze_g.py")
T0 = 946684800  # 2000-01-01 00:00:00 UTC


def make_relays(rng, n_guard=60, n_middle=40, n_exit=30):
    relays, i = [], 0
    for kind, n in (("guard", n_guard), ("middle", n_middle), ("exit", n_exit)):
        for _ in range(n):
            flags = ["Fast", "Running", "Stable", "Valid"] + (["Guard"] if kind == "guard" else []) \
                + (["Exit"] if kind == "exit" else [])
            relays.append({"fp": "%040X" % (0xB0000000 + i), "nick": f"{kind}{i}", "flags": sorted(flags),
                           "bw": rng.randint(100, 20000), "kind": kind})
            i += 1
    return relays


def make_run(root, relays, fixed_guard, guards_param, n_clients=40, circs=300, seed=11):
    rng = random.Random(seed)
    hosts = os.path.join(root, "shadow.data", "hosts")
    auth = os.path.join(hosts, "4uthority1")
    os.makedirs(auth)
    with open(os.path.join(auth, "cached-consensus"), "w") as f:
        f.write("network-status-version 3\nvalid-after 2000-01-01 01:00:00\n")
        for r in relays:
            ident = base64.b64encode(bytes.fromhex(r["fp"])).decode().rstrip("=")
            f.write(f"r {r['nick']} {ident} AAAA 2000-01-01 00:00:00 11.0.0.1 9001 0\n")
            f.write("s " + " ".join(r["flags"]) + "\n")
            f.write(f"w Bandwidth={r['bw']}\n")
    with open(os.path.join(root, "nt140_params.txt"), "w") as f:
        f.write(f"network_scale=0.001\nload_scale=1.0\nseed=1\nguards={guards_param}\nwall_seconds=1\n")

    def wchoice(pool):
        return rng.choices(pool, weights=[r["bw"] for r in pool])[0]

    guards = [r for r in relays if r["kind"] == "guard"]
    middles = [r for r in relays if r["kind"] == "middle"]
    exits = [r for r in relays if r["kind"] == "exit"]
    for c in range(n_clients):
        d = os.path.join(hosts, f"markovclient{c}exit")
        os.makedirs(d)
        my_guard = wchoice(guards)
        with open(os.path.join(d, "oniontrace.1000.stdout"), "w") as f:
            for k in range(circs):
                g = my_guard if fixed_guard else wchoice(guards)
                path = ",".join(f"${r['fp']}~{r['nick']}" for r in (g, wchoice(middles), wchoice(exits)))
                ts = T0 + 300 + k * 10 + c * 0.01
                f.write(f"2000-01-01 00:05:00 {ts:.6f} [message] [_oniontracelogger_logControlLine] "
                        f"Logger: 650 CIRC {k + 1} BUILT {path} BUILD_FLAGS=NEED_CAPACITY PURPOSE=GENERAL\n")
    # perfclient phải bị bỏ qua với --client-pattern mặc định (markovclient)
    d = os.path.join(hosts, "perfclient1exit")
    os.makedirs(d)
    with open(os.path.join(d, "oniontrace.1000.stdout"), "w") as f:
        g, m, x = guards[0], middles[0], exits[0]
        f.write(f"2000-01-01 00:05:00 {T0 + 300:.6f} [message] [x] Logger: 650 CIRC 1 BUILT "
                f"${g['fp']}~a,${m['fp']}~b,${x['fp']}~c PURPOSE=GENERAL\n")


class TestAnalyzeG(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        relays = make_relays(random.Random(3))
        cls.g0 = os.path.join(cls.tmp.name, "a-s0.001-l1.0-r1")
        cls.g1 = os.path.join(cls.tmp.name, "g1-s0.001-l1.0-r1")
        make_run(cls.g0, relays, fixed_guard=False, guards_param=0)
        make_run(cls.g1, relays, fixed_guard=True, guards_param=1)
        cls.out = os.path.join(cls.tmp.name, "g")
        cls.proc = subprocess.run([sys.executable, SCRIPT, "--g0", cls.g0, "--g1", cls.g1, "--out", cls.out,
                                   "--trials", "20", "--fractions", "0.1", "0.2"],
                                  capture_output=True, text=True, encoding="utf-8")
        if cls.proc.returncode == 0:
            cls.summary = json.load(open(os.path.join(cls.out, "g_summary.json"), encoding="utf-8"))

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_runs_ok(self):
        self.assertEqual(self.proc.returncode, 0, self.proc.stdout + self.proc.stderr)
        self.assertNotIn("CẢNH BÁO", self.proc.stdout)
        for name in ("g_results.csv", "g_timeseries.csv", "g_summary.json"):
            self.assertTrue(os.path.isfile(os.path.join(self.out, name)), name)

    def test_inputs_parsed(self):
        g0, g1 = self.summary["runs"]["G0"][0], self.summary["runs"]["G1"][0]
        self.assertEqual(g0["n_clients"], 40)            # perfclient bị bỏ qua
        self.assertEqual(g0["n_circuits"], 40 * 300)
        self.assertEqual(g1["distinct_first_hops_mean"], 1)
        self.assertGreater(g0["distinct_first_hops_mean"], 10)
        self.assertEqual(g1["guards_param"], "1")
        self.assertAlmostEqual(g0["duration_s"], 299 * 10 + 39 * 0.01, places=3)

    def test_circuit_share_matches_theory_for_both(self):
        for grp in ("G0", "G1"):
            for f, v in self.summary["aggregate"][grp].items():
                th = v["theory_ge_mean"]
                # G1: ít client nên sai số giữa các lần chọn lớn hơn; so trung bình 20 lần chọn
                self.assertAlmostEqual(v["compromised_share_mean"], th, delta=0.5 * th + 0.003, msg=(grp, f))

    def test_guard_limits_exposed_clients(self):
        a0, a1 = self.summary["aggregate"]["G0"], self.summary["aggregate"]["G1"]
        for f in a0:
            self.assertGreater(a0[f]["final_hit_share_mean"], 0.8, f)
            self.assertLess(a1[f]["final_hit_share_mean"], 0.5, f)
            self.assertGreater(a0[f]["final_hit_share_mean"], a1[f]["final_hit_share_mean"] + 0.3, f)

    def test_curves_shape(self):
        rows = list(csv.DictReader(open(os.path.join(self.out, "g_timeseries.csv"), encoding="utf-8")))
        for grp in ("G0", "G1"):
            ys = [float(r["hit_share_mean"]) for r in rows if r["group"] == grp and float(r["fraction"]) == 0.1]
            self.assertTrue(all(b >= a for a, b in zip(ys, ys[1:])), grp)   # không giảm
        ys0 = [float(r["hit_share_mean"]) for r in rows if r["group"] == "G0" and float(r["fraction"]) == 0.1]
        ys1 = [float(r["hit_share_mean"]) for r in rows if r["group"] == "G1" and float(r["fraction"]) == 0.1]
        mid = len(ys0) // 2
        # G0 còn tăng rõ ở nửa sau; G1 gần như đã dừng (tăng ít hơn hẳn G0)
        self.assertGreater(ys0[-1] - ys0[mid // 2], 0.15)
        self.assertLess(ys1[-1] - ys1[mid], ys0[-1] - ys0[mid])

    def test_same_adversary_across_runs(self):
        rows = list(csv.DictReader(open(os.path.join(self.out, "g_results.csv"), encoding="utf-8")))
        by = {(r["group"], r["fraction"]): r for r in rows}
        for f in ("0.1", "0.2"):
            self.assertEqual(by[("G0", f)]["g_mean"], by[("G1", f)]["g_mean"])
            self.assertEqual(by[("G0", f)]["e_mean"], by[("G1", f)]["e_mean"])


if __name__ == "__main__":
    unittest.main()
