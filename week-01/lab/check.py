#!/usr/bin/env python3
"""Lab 1 checker. Usage: python3 check.py [a|b|c|all] [--dir starter]

Needs Python 3 and Icarus Verilog (iverilog). No other packages.
"""
import argparse, importlib.util, pathlib, random, subprocess, sys, tempfile

HERE = pathlib.Path(__file__).resolve().parent


def slow_cycles(N, K, M, S, G):
    """The schedule you start with: load, stream, drain, repeat."""
    tiles = -(-K // S) * -(-M // S)
    return tiles * ((S - 1) * G + 1 + N + 2 * S - 2)


def simulate(d, N, K, M, S, G, seed, extreme=False):
    rng = random.Random(seed)
    pick = (lambda: -128) if extreme else (lambda: rng.randint(-128, 127))
    Kp, Mp = -(-K // S) * S, -(-M // S) * S
    A = [[pick() if k < K else 0 for k in range(Kp)] for _ in range(N)]
    B = [[pick() if k < K and m < M else 0 for m in range(Mp)] for k in range(Kp)]
    cols = list(zip(*B))
    C = [[sum(x * y for x, y in zip(row, col)) for col in cols] for row in A]
    with tempfile.TemporaryDirectory() as t:
        t = pathlib.Path(t)
        for name, mat, mask, w in (("a", A, 0xFF, 2), ("b", B, 0xFF, 2), ("c", C, 0xFFFFFFFF, 8)):
            (t / f"{name}.hex").write_text("\n".join(f"{v & mask:0{w}x}" for r in mat for v in r))
        params = [f"-Ptb.{k}={v}" for k, v in dict(S=S, G=G, N=N, K=K, M=M).items()]
        src = [HERE / "common/tb.v", HERE / "common/grid.v", d / "pe.v", d / "sequencer.v"]
        b = subprocess.run(["iverilog", "-g2005", "-o", t / "sim", *params, *src],
                           capture_output=True, text=True)
        if b.returncode:
            return None, b.stderr.strip()
        out = subprocess.run(["vvp", "-n", "sim"], cwd=t, capture_output=True, text=True).stdout
    for line in out.splitlines():
        if line.startswith("PASS"):
            return int(line.split("=")[1]), ""
    return None, out.strip()


#        N   K   M   S  G
SHAPES = [(64, 64, 64, 8, 1), (64, 64, 64, 4, 1), (15, 16, 16, 8, 1), (16, 24, 8, 8, 1),
          (14, 16, 16, 8, 1), (3, 16, 24, 8, 1), (1, 9, 5, 4, 1), (20, 13, 11, 4, 1),
          (64, 32, 32, 8, 4), (20, 32, 16, 8, 6), (40, 32, 32, 16, 1), (7, 8, 8, 4, 3)]


def main():
    p = argparse.ArgumentParser()
    p.add_argument("part", nargs="?", default="all", choices=["a", "b", "c", "all"])
    p.add_argument("--dir", default="starter")
    a = p.parse_args()
    d = (HERE / a.dir).resolve()
    spec = importlib.util.spec_from_file_location("perf", d / "perf.py")
    perf = importlib.util.module_from_spec(spec); spec.loader.exec_module(perf)
    failures = 0

    def report(ok, text):
        nonlocal failures
        failures += not ok
        print(("ok    " if ok else "FAIL  ") + text)

    if a.part in ("a", "all"):
        print("Part A: the answers are right")
        for i, s in enumerate(SHAPES):
            n, msg = simulate(d, *s, seed=i)
            report(n is not None, "N=%d K=%d M=%d S=%d G=%d" % s + (f"\n{msg}" if msg else ""))
        n, msg = simulate(d, 64, 64, 64, 8, 1, seed=0, extreme=True)
        report(n is not None, "every input is -128, the largest sums possible" + (f"\n{msg}" if msg else ""))
    if a.part in ("b", "all"):
        print("Part B: the grid never waits when it does not have to")
        for limit, s in ((4118, (64, 64, 64, 8, 1)), (82, (15, 16, 16, 8, 1)), (70, (3, 16, 16, 8, 1)),
                         (427, (20, 32, 16, 8, 6))):
            n, msg = simulate(d, *s, seed=1)
            report(n is not None and n <= limit,
                   "N=%d K=%d M=%d S=%d G=%d" % s + f": {n} cycles, limit {limit}, "
                   f"starting schedule {slow_cycles(*s)}")
    if a.part in ("c", "all"):
        print("Part C: your model predicts your hardware exactly")
        for i, s in enumerate(SHAPES):
            n, _ = simulate(d, *s, seed=i)
            try:
                guess = perf.cycles(*s)
            except NotImplementedError:
                guess = None
            report(n is not None and guess == n,
                   "N=%d K=%d M=%d S=%d G=%d" % s + f": model {guess}, hardware {n}")
    print("\nAll checks passed." if not failures else f"\n{failures} checks failed.")
    sys.exit(bool(failures))


if __name__ == "__main__":
    main()
