#!/usr/bin/env python3
"""The sparsity lab checker. Usage: python3 check.py [a|b|all] [--dir starter]"""
import argparse, importlib.util, pathlib, random, re, subprocess, sys, tempfile

HERE = pathlib.Path(__file__).resolve().parent

def simulate(d, zero):
    with tempfile.TemporaryDirectory() as t:
        t = pathlib.Path(t)
        b = subprocess.run(["iverilog", "-g2012", "-o", t / "sim", f"-Ptb.ZERO={zero}", HERE / "common/tb.v", d / "gated_mac.v"],
                           capture_output=True, text=True)
        if b.returncode:
            sys.exit(b.stderr)
        out = subprocess.run(["vvp", "-n", "sim"], cwd=t, capture_output=True, text=True, timeout=300).stdout
    m = re.search(r"WRONG (\d+) MOVED (\d+) TOGGLES (\d+) USEFUL (\d+)", out)
    return [int(x) for x in m.groups()]

def matrices(kind, K, M, S, rng):
    W = [[0] * M for _ in range(K)]
    def v():
        return rng.choice([-1, 1]) * rng.randint(1, 127)
    if kind == "dense":
        W = [[v() for _ in range(M)] for _ in range(K)]
    elif kind == "dead rows and columns":
        rows, cols = rng.sample(range(K), K // 2), rng.sample(range(M), M // 2)
        for k in rows:
            for m in cols:
                W[k][m] = v()
    elif kind == "hidden blocks":
        ks, ms = rng.sample(range(K), K), rng.sample(range(M), M)
        for b in range(min(K, M) // S):
            for k in ks[b*S:(b+1)*S]:
                for m in ms[b*S:(b+1)*S]:
                    W[k][m] = v()
    else:                                   # scattered: 10% nonzero, no structure
        W = [[v() if rng.random() < 0.1 else 0 for _ in range(M)] for _ in range(K)]
    return W

def main():
    p = argparse.ArgumentParser()
    p.add_argument("part", nargs="?", default="all", choices=["a", "b", "all"])
    p.add_argument("--dir", default="starter")
    a = p.parse_args()
    d = (HERE / a.dir).resolve()
    failures = 0
    def report(ok, text):
        nonlocal failures
        failures += not ok
        print(("ok    " if ok else "FAIL  ") + text)
    if a.part in ("a", "all"):
        print("Part A: the gated multiply-accumulate unit")
        for zero in (0, 50, 90):
            wrong, moved, toggles, useful = simulate(d, zero)
            report(wrong == 0, f"{zero}% zero inputs: sums are {'right' if not wrong else 'wrong'}")
            report(wrong == 0 and moved == 0, f"{zero}% zero inputs: multiplier inputs moved {moved} times when they should not; "
                   f"{toggles:,} bit flips for {useful:,} useful multiplies")
    if a.part in ("b", "all"):
        print("Part B: fewer passes, same answer")
        spec = importlib.util.spec_from_file_location("sparse", d / "sparse.py")
        mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
        S, K, M = 8, 64, 64
        for kind, limit in (("dense", 64), ("dead rows and columns", 16), ("hidden blocks", 8), ("scattered", 56)):
            rng = random.Random(11)
            W = matrices(kind, K, M, S, rng)
            try:
                passes = mod.plan(W, S)
            except NotImplementedError:
                report(False, f"{kind}: not written yet")
                continue
            seen, legal = set(), True
            for rows, cols in passes:
                legal &= len(rows) <= S and len(cols) <= S
                for k in rows:
                    for m in cols:
                        legal &= (k, m) not in seen
                        seen.add((k, m))
            legal &= all((k, m) in seen for k in range(K) for m in range(M) if W[k][m])
            report(legal and len(passes) <= limit, f"{kind}: {len(passes)} passes, limit {limit}" + ("" if legal else ", and the plan is not legal"))
    print("\nAll checks passed." if not failures else f"\n{failures} checks failed.")
    sys.exit(bool(failures))

if __name__ == "__main__":
    main()
