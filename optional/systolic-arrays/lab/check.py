#!/usr/bin/env python3
"""The systolic arrays lab checker. Usage: python3 check.py [a|b|all] [--dir starter]"""
import argparse, importlib.util, pathlib, random, re, subprocess, sys, tempfile

HERE = pathlib.Path(__file__).resolve().parent

def check_mapping(fn, S, still):
    """still: which tensor must stay in one cell. Returns None or a description of the fault."""
    ops = {(i, j, k): fn(i, j, k, S) for i in range(S) for j in range(S) for k in range(S)}
    used = {}
    for op, ((r, c), t) in ops.items():
        if not (0 <= r < S and 0 <= c < S and t >= 0):
            return f"operation {op} is outside the grid or before cycle 0: {((r, c), t)}"
        if ((r, c), t) in used:
            return f"cell {(r, c)} is asked to do {used[((r, c), t)]} and {op} in cycle {t}"
        used[((r, c), t)] = op
    # Follow each value of A, B and each sum of C through the operations that touch it.
    for name, key in (("A", lambda i, j, k: (i, k)), ("B", lambda i, j, k: (k, j)), ("C", lambda i, j, k: (i, j))):
        users = {}
        for op, where in ops.items():
            users.setdefault(key(*op), []).append(where)
        for value, visits in users.items():
            visits.sort(key=lambda v: v[1])
            steps = list(zip(visits, visits[1:]))
            if name == still:
                if len({pe for pe, _ in visits}) != 1:
                    return f"{name}{value} must stay in one cell but visits several"
                if name != "C" and len({t for _, t in visits}) != S:
                    return f"{name}{value} is used twice in one cycle"
            else:
                for (p0, t0), (p1, t1) in steps:
                    hop = (p1[0] - p0[0], p1[1] - p0[1])
                    if t1 - t0 != 1 or abs(hop[0]) + abs(hop[1]) != 1:
                        return f"{name}{value} moves from {p0} at cycle {t0} to {p1} at cycle {t1}; only one neighbour per cycle is allowed"
    span = max(t for _, t in ops.values()) + 1
    if span > 3 * S - 2:
        return f"takes {span} cycles; {3 * S - 2} is enough"
    return None

def simulate(d, S, K, JOBS, seed, extreme=False):
    rng = random.Random(seed)
    pick = (lambda: -128) if extreme else (lambda: rng.randint(-128, 127))
    A = [[[pick() for _ in range(K)] for _ in range(S)] for _ in range(JOBS)]
    B = [[[pick() for _ in range(S)] for _ in range(K)] for _ in range(JOBS)]
    C = [sum(x * y for x, y in zip(row, col)) for a, b in zip(A, B) for row in a for col in zip(*b)]
    flat = lambda m: [v for job in m for row in job for v in row]
    with tempfile.TemporaryDirectory() as t:
        t = pathlib.Path(t)
        for name, vals, mask, w in (("a", flat(A), 255, 2), ("b", flat(B), 255, 2), ("c", C, 2**32 - 1, 8)):
            (t / f"{name}.hex").write_text("".join(f"{v & mask:0{w}x}\n" for v in vals))
        params = [f"-Ptb.{k}={v}" for k, v in dict(S=S, K=K, JOBS=JOBS).items()]
        b = subprocess.run(["iverilog", "-g2012", "-o", t / "sim", *params, HERE / "common/tb.v", d / "os_pe.v"],
                           capture_output=True, text=True)
        if b.returncode:
            return False, b.stderr
        out = subprocess.run(["vvp", "-n", "sim"], cwd=t, capture_output=True, text=True).stdout
    m = re.search(r"WRONG (\d+) CHECKED (\d+)", out)
    ok = bool(m) and m.group(1) == "0" and int(m.group(2)) == JOBS * S * S
    return ok, out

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
        print("Part A: three dataflows from one loop nest")
        spec = importlib.util.spec_from_file_location("mapping", d / "mapping.py")
        m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
        for fn, still in ((m.weight_stationary, "B"), (m.output_stationary, "C"), (m.input_stationary, "A")):
            fault = None
            try:
                for S in (2, 3, 5, 8):
                    fault = fault or check_mapping(fn, S, still)
            except NotImplementedError:
                fault = "not written yet"
            report(fault is None, fn.__name__ + (f": {fault}" if fault else ""))
    if a.part in ("b", "all"):
        print("Part B: an output-stationary grid")
        for n, (S, K, JOBS, extreme) in enumerate([(2, 2, 3, False), (4, 9, 4, False), (8, 16, 5, False), (4, 1, 6, False), (8, 40, 2, True)]):
            ok, out = simulate(d, S, K, JOBS, n, extreme)
            report(ok, f"S={S} K={K} jobs={JOBS}" + (", all inputs -128" if extreme else "") + ("" if ok else "\n" + out.strip()[:400]))
    print("\nAll checks passed." if not failures else f"\n{failures} checks failed.")
    sys.exit(bool(failures))

if __name__ == "__main__":
    main()
