#!/usr/bin/env python3
"""The off-chip memory lab checker. Usage: python3 check.py [a|b|all] [--dir starter]"""
import argparse, importlib.util, pathlib, re, subprocess, sys, tempfile

HERE = pathlib.Path(__file__).resolve().parent

def simulate(src, **params):
    with tempfile.TemporaryDirectory() as t:
        t = pathlib.Path(t)
        flags = [f"-Ptb.{k}={v}" for k, v in params.items()]
        b = subprocess.run(["iverilog", "-g2012", "-o", t / "sim", *flags, HERE / "common/tb.v", src], capture_output=True, text=True)
        if b.returncode:
            sys.exit(b.stderr)
        out = subprocess.run(["vvp", "-n", "sim"], cwd=t, capture_output=True, text=True, timeout=600).stdout
    m = re.search(r"WRONG (\d+) CYCLES (\d+)", out)
    return (int(m.group(1)), int(m.group(2)), out) if m else (1, 0, out)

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
        print("Part A: every word arrives, at any memory speed")
        for params in (dict(), dict(JITTER=30, READY=60), dict(MAX_OUT=4, JITTER=5), dict(MAX_OUT=1, LATENCY=7, READY=40), dict(LATENCY=1)):
            wrong, _, out = simulate(d / "dma.v", **params)
            label = ", ".join(f"{k}={v}" for k, v in params.items()) or "latency 40, always ready"
            report(wrong == 0, label + ("" if not wrong else "\n" + out.strip()[:500]))
        print("        and fast enough: within 10 cycles of the best possible")
        for length, latency, max_out in ((1024, 40, 64), (1024, 100, 128), (512, 40, 8), (300, 90, 16)):
            wrong, got, _ = simulate(d / "dma.v", LATENCY=latency, MAX_OUT=max_out, FIXED_LEN=length, JOBS=1)
            bursts, place = divmod(length - 1, max_out)
            best = bursts * max(max_out, latency + 1) + place + latency + 2
            report(wrong == 0 and got <= best + 10, f"{length} words, latency {latency}, {max_out} outstanding: {got} cycles (limit {best + 10})")
    if a.part in ("b", "all"):
        print("Part B: your formula matches your hardware")
        spec = importlib.util.spec_from_file_location("predict", d / "predict.py")
        mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
        for length, latency, max_out in ((1, 40, 64), (100, 40, 64), (1000, 40, 8), (999, 25, 25), (77, 3, 1), (513, 200, 32)):
            _, got, _ = simulate(d / "dma.v", LATENCY=latency, MAX_OUT=max_out, FIXED_LEN=length, JOBS=1)
            try:
                guess = mod.cycles(length, latency, max_out)
            except NotImplementedError:
                guess = None
            report(guess == got, f"{length} words, latency {latency}, {max_out} outstanding: formula {guess}, hardware {got}")
    print("\nAll checks passed." if not failures else f"\n{failures} checks failed.")
    sys.exit(bool(failures))

if __name__ == "__main__":
    main()
