"""Kiểm thử analyze_d2.py bằng dữ liệu giả lập (không cần Shadow).

Chạy:  python3 -m unittest sim/scripts/tests/test_analyze_d2.py
Sinh một consensus giả + log OnionTrace giả, trong đó mỗi circuit chọn Guard/Exit
theo trọng số băng thông. Khi đó tỉ lệ circuit "bị lộ" phải xấp xỉ g × e.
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

SCRIPT = os.path.join(os.path.dirname(__file__), "..", "analyze_d2.py")


def fp_of(i):
    return ("%040X" % (0xA0000000 + i))


def make_run(root, n_guard=60, n_middle=40, n_exit=30, n_clients=40, circs_per_client=300, seed=7):
    rng = random.Random(seed)
    hosts = os.path.join(root, "shadow.data", "hosts")
    relays = []
    i = 0
    for kind, n in (("guard", n_guard), ("middle", n_middle), ("exit", n_exit)):
        for _ in range(n):
            flags = ["Fast", "Running", "Stable", "Valid"]
            if kind == "guard":
                flags.append("Guard")
            if kind == "exit":
                flags.append("Exit")
            relays.append({"fp": fp_of(i), "nick": f"{kind}{i}", "flags": sorted(flags),
                           "bw": rng.randint(100, 20000), "kind": kind})
            i += 1
    # consensus (dạng ns: r nick identity digest date time ip orport dirport)
    auth = os.path.join(hosts, "4uthority1")
    os.makedirs(auth)
    with open(os.path.join(auth, "cached-consensus"), "w") as f:
        f.write("network-status-version 3\nvalid-after 2000-01-01 01:00:00\n")
        for r in relays:
            ident = base64.b64encode(bytes.fromhex(r["fp"])).decode().rstrip("=")
            f.write(f"r {r['nick']} {ident} AAAA 2000-01-01 00:00:00 11.0.0.{i} 9001 0\n")
            f.write("s " + " ".join(r["flags"]) + "\n")
            f.write(f"w Bandwidth={r['bw']}\n")

    def wchoice(pool):
        return rng.choices(pool, weights=[r["bw"] for r in pool])[0]

    guards = [r for r in relays if r["kind"] == "guard"]
    middles = [r for r in relays if r["kind"] == "middle"]
    exits = [r for r in relays if r["kind"] == "exit"]
    for c in range(n_clients):
        d = os.path.join(hosts, f"markovclient{c}exit")
        os.makedirs(d)
        with open(os.path.join(d, "oniontrace.1000.stdout"), "w") as f:
            f.write("2000-01-01 00:05:00 946684800.000000 [message] [x] Logger: 650 BW 0 0\n")
            for k in range(circs_per_client):
                g, m, x = wchoice(guards), wchoice(middles), wchoice(exits)
                path = ",".join(f"${r['fp']}~{r['nick']}" for r in (g, m, x))
                f.write(f"2000-01-01 00:10:00 946685400.000000 [message] [_oniontracelogger_logControlLine] "
                        f"Logger: 650 CIRC {k + 1} BUILT {path} BUILD_FLAGS=NEED_CAPACITY PURPOSE=GENERAL "
                        f"TIME_CREATED=2000-01-01T00:09:59.000000\n")
            # các dòng phải bị bỏ qua
            f.write("2000-01-01 00:10:01 946685401.000000 [message] [x] Logger: 650 CIRC 1 BUILT "
                    f"${g['fp']}~a,${m['fp']}~b,${x['fp']}~c PURPOSE=GENERAL\n")          # trùng ID
            f.write("2000-01-01 00:10:02 946685402.000000 [message] [x] Logger: 650 CIRC 999 BUILT "
                    f"${g['fp']}~a,${m['fp']}~b,${x['fp']}~c PURPOSE=HS_CLIENT_REND\n")     # không GENERAL
            f.write("2000-01-01 00:10:03 946685403.000000 [message] [x] Logger: 650 CIRC 998 FAILED "
                    f"${g['fp']}~a REASON=TIMEOUT PURPOSE=GENERAL\n")                      # FAILED
    # relay host có oniontrace nhưng không phải client -> phải bị bỏ qua
    d = os.path.join(hosts, "relay1")
    os.makedirs(d)
    with open(os.path.join(d, "oniontrace.1000.stdout"), "w") as f:
        f.write(f"t 0.0 [message] [x] Logger: 650 CIRC 5 BUILT ${guards[0]['fp']}~a,${middles[0]['fp']}~b,"
                f"${exits[0]['fp']}~c PURPOSE=GENERAL\n")
    return n_clients * circs_per_client


class TestAnalyzeD2(unittest.TestCase):
    def test_matches_theory(self):
        with tempfile.TemporaryDirectory() as tmp:
            expected_n = make_run(tmp)
            out = subprocess.run([sys.executable, SCRIPT, tmp, "--trials", "15", "--fractions", "0.1", "0.3"],
                                 capture_output=True, text=True, encoding="utf-8")
            self.assertEqual(out.returncode, 0, out.stdout + out.stderr)
            summ = json.load(open(os.path.join(tmp, "d2", "d2_summary.json"), encoding="utf-8"))
            self.assertEqual(summ["n_circuits"], expected_n)          # bỏ trùng / HS / FAILED / relay host
            self.assertEqual(summ["n_client_hosts"], 40)
            self.assertEqual(summ["n_guard_candidates"], 60)
            self.assertEqual(summ["n_exit_candidates"], 30)
            for r in summ["results"]:
                self.assertGreaterEqual(r["g_mean"], r["fraction"])
                self.assertGreaterEqual(r["e_mean"], r["fraction"])
                # chọn độc lập theo băng thông -> mô phỏng ≈ g*e (sai số tương đối < 20%)
                self.assertAlmostEqual(r["compromised_share_mean"], r["theory_ge_mean"],
                                       delta=0.2 * r["theory_ge_mean"] + 0.002)
            rows = list(csv.DictReader(open(os.path.join(tmp, "d2", "d2_results.csv"), encoding="utf-8")))
            self.assertEqual(len(rows), 2)

    def test_top_strategy(self):
        with tempfile.TemporaryDirectory() as tmp:
            make_run(tmp, circs_per_client=50)
            out = subprocess.run([sys.executable, SCRIPT, tmp, "--strategy", "top", "--fractions", "0.2"],
                                 capture_output=True, text=True, encoding="utf-8")
            self.assertEqual(out.returncode, 0, out.stdout + out.stderr)
            summ = json.load(open(os.path.join(tmp, "d2", "d2_summary.json"), encoding="utf-8"))
            self.assertEqual(summ["results"][0]["trials"], 1)


if __name__ == "__main__":
    unittest.main()
