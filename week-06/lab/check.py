#!/usr/bin/env python3
"""Lab 6 checker. Usage: python3 check.py [a|b|c|d|all] [--dir starter]"""
import argparse, importlib.util, pathlib, random, re, subprocess, sys, tempfile

HERE = pathlib.Path(__file__).resolve().parent

def simulate(d, bench, design, pattern, **params):
    with tempfile.TemporaryDirectory() as t:
        t = pathlib.Path(t)
        b = subprocess.run(["iverilog", "-g2012", "-o", t / "sim", *(f"-Ptb.{k}={v}" for k, v in params.items()),
                            HERE / "common" / bench, d / design], capture_output=True, text=True)
        if b.returncode:
            sys.exit(b.stderr)
        out = subprocess.run(["vvp", "-n", "sim"], cwd=t, capture_output=True, text=True, timeout=300).stdout
    m = re.search(pattern, out)
    if not m:
        sys.exit("The simulation stopped early:\n" + out[-2000:])
    return [int(x) for x in m.groups()]

def load(d, name):
    spec = importlib.util.spec_from_file_location(name, d / f"{name}.py")
    mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
    return mod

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
    p.add_argument("part", nargs="?", default="all", choices=["a", "b", "c", "d", "all"])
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
            wrong, moved, toggles, useful = simulate(d, "tb_gated.sv", "gated_mac.sv", r"WRONG (\d+) MOVED (\d+) TOGGLES (\d+) USEFUL (\d+)", ZERO=zero)
            report(wrong == 0, f"{zero}% zero inputs: sums are {'right' if not wrong else 'wrong'}")
            report(wrong == 0 and moved == 0, f"{zero}% zero inputs: multiplier inputs moved {moved} times when they should not; "
                   f"{toggles:,} bit flips for {useful:,} useful multiplies")
    if a.part in ("b", "all"):
        print("Part B: fewer passes, same answer")
        mod = load(d, "sparse")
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
    if a.part in ("c", "all"):
        print("Part C: the dot product that skips")
        for density in (100, 50, 20, 5):
            wrong, late, cycles, useful, runs = simulate(d, "tb_dot.sv", "sparse_dot.sv",
                r"WRONG (\d+) LATE (\d+) CYCLES (\d+) USEFUL (\d+) RUNS (\d+)", DENSITY=density)
            report(wrong == 0 and late == 0, f"{density}% of values nonzero: {wrong} of {runs} sums wrong, {late} too slow; "
                   f"{cycles / runs:.1f} cycles for {useful / runs:.1f} useful pairs (a dense unit takes 16)")
    if a.part in ("d", "all"):
        print("Part D: sharing uneven rows between 8 lanes")
        mod = load(d, "balance")
        for kind, limit in (("even", 1.03), ("random", 1.05), ("a few heavy rows", 1.05)):
            rng = random.Random(5)
            work = {"even": [13] * 64, "random": [sum(rng.random() < 0.2 for _ in range(64)) for _ in range(64)],
                    "a few heavy rows": [rng.randint(40, 64) if r % 8 == 0 else rng.randint(0, 8) for r in range(64)]}[kind]
            try:
                lanes = mod.assign(list(work), 8)
            except NotImplementedError:
                report(False, f"{kind}: not written yet")
                continue
            legal = len(lanes) == 8 and sorted(r for lane in lanes for r in lane) == list(range(64))
            slowest = max(sum(work[r] for r in lane) for lane in lanes) if legal else 0
            best = max(max(work), -(-sum(work) // 8))
            simple = max(sum(work[lane::8]) for lane in range(8))
            report(legal and slowest <= limit * best, f"{kind}: {slowest} cycles; no plan can beat {best}, and dealing rows out in turn takes {simple}"
                   + ("" if legal else ", and the plan is not legal"))
    print("\nAll checks passed." if not failures else f"\n{failures} checks failed.")
    sys.exit(bool(failures))

if __name__ == "__main__":
    main()
