#!/usr/bin/env python3
"""Lab 7 checker. Usage: python3 check.py [a|b|c|all] [--dir starter]

Needs Python 3 and Icarus Verilog. Part C trains networks and takes under a minute.
"""
import argparse, importlib.util, pathlib, re, subprocess, sys, tempfile, time

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE / "common"))
import digits, gridsim

def load(d, name):
    spec = importlib.util.spec_from_file_location(name, d / f"{name}.py")
    mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
    return mod

def layer(kind, H, W, C, M, k):
    return dict(kind=kind, H=H, W=W, C=C, M=M, k=k)

LAYERS = [("3 x 3 conv, 32 to 64 channels", layer("conv", 14, 14, 32, 64, 3)),
          ("3 x 3 depthwise, 32 channels", layer("depthwise", 14, 14, 32, 32, 3)),
          ("1 x 1 pointwise, 32 to 64", layer("conv", 14, 14, 32, 64, 1)),
          ("small picture, 3 x 3 conv", layer("conv", 2, 2, 5, 9, 3)),
          ("5 x 5 depthwise, tiny picture", layer("depthwise", 3, 3, 7, 7, 5)),
          ("fully connected, 100 to 30", layer("conv", 1, 1, 100, 30, 1))]

def simulate(d, **params):
    with tempfile.TemporaryDirectory() as t:
        t = pathlib.Path(t)
        b = subprocess.run(["iverilog", "-g2012", "-o", t / "sim", *(f"-Ptb.{k}={v}" for k, v in params.items()),
                            HERE / "common/tb.sv", d / "depthwise.sv"], capture_output=True, text=True)
        if b.returncode:
            sys.exit(b.stderr)
        out = subprocess.run(["vvp", "-n", "sim"], cwd=t, capture_output=True, text=True, timeout=300).stdout
    return [int(x) for x in re.findall(r"[A-Z]+ (-?\d+)", out)]

def passes(hidden, S=8):
    up = lambda x: -(-x // S)
    return up(64) * up(hidden) + up(hidden) * up(10)

def accuracy(m, pictures):
    return sum(digits.float_predict(m, x) == y for x, y in pictures) / len(pictures)

def main():
    p = argparse.ArgumentParser()
    p.add_argument("part", nargs="?", default="all", choices=["a", "b", "c", "all"])
    p.add_argument("--dir", default="starter")
    a = p.parse_args()
    d = (HERE / a.dir).resolve()
    failures = 0
    def report(ok, text):
        nonlocal failures
        failures += not ok
        print(("ok    " if ok else "FAIL  ") + text)

    if a.part in ("a", "all"):
        print("Part A: what a layer costs")
        cost = load(d, "cost")
        for name, l in LAYERS:
            for S in (8, 16):
                want = gridsim.run(l, S)
                try:
                    got = (cost.macs(l), cost.weights(l), cost.grid_cycles(l, S))
                    use = cost.utilization(l, S)
                except NotImplementedError:
                    report(False, f"{name}: not written yet")
                    break
                right = got == want and abs(use - want[0] / (S * S * want[2])) < 1e-9
                report(right, f"{name}, {S} x {S} grid: {want[0]:,} multiply-adds, {want[1]:,} weights, "
                       f"{want[2]:,} cycles, {want[0] / (S * S * want[2]):.0%} busy" + ("" if right else f"; you said {got}, {use:.0%}"))
    if a.part in ("b", "all"):
        print("Part B: the depthwise filter")
        for W, H, gaps in ((16, 8, 0), (16, 8, 1), (5, 3, 1), (64, 12, 0)):
            wrong, late, extra, missing, total = simulate(d, W=W, H=H, GAPS=gaps)
            report(not (wrong or late or extra or missing), f"{W} wide, {H} high{', with gaps' if gaps else ''}: "
                   f"{total} sums, {wrong} wrong, {late} late, {missing} missing, {extra} that should not be there")
    if a.part in ("c", "all"):
        print("Part C: a small network taught by a big one")
        teacher = digits.train()
        pool, test = digits.data(3000, seed=2), digits.data(2000, seed=4)
        labelled, unlabelled = pool[:500], [x for x, _ in pool[500:]]
        start = time.time()
        try:
            m = load(d, "shrink").train_small(teacher, labelled, unlabelled)
        except NotImplementedError:
            report(False, "train_small() is not written yet")
        else:
            hidden = len(m["W1"])
            big, small = accuracy(teacher, test), accuracy(m, test)
            report(hidden <= 8, f"{hidden} hidden values: {passes(hidden)} passes on an 8 x 8 grid, against {passes(16)} for the teacher")
            report(small >= 0.92, f"accuracy {small:.1%}, must be at least 92%; the teacher has {big:.1%} ({time.time() - start:.0f} s to train)")
    print("\nAll checks passed." if not failures else f"\n{failures} checks failed.")
    sys.exit(bool(failures))

if __name__ == "__main__":
    main()
