#!/usr/bin/env python3
"""The layout, power and cost lab checker. Usage: python3 check.py [--dir starter]   Needs Icarus Verilog and Yosys."""
import argparse, pathlib, random, re, subprocess, sys, tempfile

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import area

def latency(cell, S, N, seed):
    rng = random.Random(seed)
    v = lambda: rng.choice([-128, 127]) if rng.random() < 0.1 else rng.randint(-128, 127)
    A = [[v() for _ in range(S)] for _ in range(N)]
    W = [[v() for _ in range(S)] for _ in range(S)]
    C = [[sum(a * w for a, w in zip(row, col)) for col in zip(*W)] for row in A]
    with tempfile.TemporaryDirectory() as t:
        t = pathlib.Path(t)
        for name, mat, mask, digits in (("a", A, 255, 2), ("w", W, 255, 2), ("c", C, 2**32 - 1, 8)):
            (t / f"{name}.hex").write_text("".join(f"{x & mask:0{digits}x}\n" for r in mat for x in r))
        b = subprocess.run(["iverilog", "-g2012", "-o", t / "sim", f"-Ptb.S={S}", f"-Ptb.N={N}",
                            HERE / "common/tb.v", HERE / "common/grid.v", cell], capture_output=True, text=True)
        if b.returncode:
            sys.exit(b.stderr)
        out = subprocess.run(["vvp", "-n", "sim"], cwd=t, capture_output=True, text=True, timeout=300).stdout
    return int(re.search(r"LAT (-?\d+)", out).group(1))

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--dir", default="starter")
    a = p.parse_args()
    cell = (HERE / a.dir).resolve() / "pe_pipe.v"
    failures = 0
    def report(ok, text):
        nonlocal failures
        failures += not ok
        print(("ok    " if ok else "FAIL  ") + text)
    lats = [latency(cell, S, N, S) for S, N in ((2, 20), (4, 50), (8, 60))]
    report(all(x >= 0 for x in lats), f"the grid still multiplies correctly (extra cycles: {lats})")
    base, mine = area.measure(HERE / "common/pe_base.v"), area.measure(cell)
    report(mine[2] <= 0.8 * base[2], f"longest path {mine[2]} gates, was {base[2]}; must be at most {int(0.8 * base[2])}")
    report(mine[1] - base[1] <= 24, f"{mine[1] - base[1]} more flip-flops per cell, at most 24")
    print("\nAll checks passed." if not failures else f"\n{failures} checks failed.")
    sys.exit(bool(failures))

if __name__ == "__main__":
    main()
