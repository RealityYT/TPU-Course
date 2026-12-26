#!/usr/bin/env python3
"""The networks of chips lab checker. Usage: python3 check.py [a|b|all] [--dir starter]"""
import argparse, importlib.util, pathlib, random, re, subprocess, sys, tempfile

HERE = pathlib.Path(__file__).resolve().parent

def simulate(d, L, D):
    with tempfile.TemporaryDirectory() as t:
        t = pathlib.Path(t)
        b = subprocess.run(["iverilog", "-g2012", "-o", t / "sim", f"-Ptb.L={L}", f"-Ptb.D={D}", HERE / "common/tb.v", d / "node.v"],
                           capture_output=True, text=True)
        if b.returncode:
            sys.exit(b.stderr)
        out = subprocess.run(["vvp", "-n", "sim"], cwd=t, capture_output=True, text=True, timeout=600).stdout
    m = re.search(r"WRONG (\d+) CYCLES (\d+)", out)
    return (int(m.group(1)), int(m.group(2)), out) if m else (1, 0, out)

def run_ring(schedule, p, rng):
    chips = [[rng.randint(-1000, 1000) for _ in range(p)] for _ in range(p)]     # one number stands for a chunk
    want = [sum(col) for col in zip(*chips)]
    steps = schedule(p)
    for step in steps:
        moves = [step(i) for i in range(p)]
        sent = [chips[i][moves[i][0]] for i in range(p)]
        for i in range(p):
            _, chunk, add = moves[i]
            if moves[(i - 1) % p][0] != chunk:
                return f"chip {i} expects chunk {chunk} but its neighbour sends chunk {moves[(i-1)%p][0]}"
            chips[i][chunk] = chips[i][chunk] + sent[(i - 1) % p] if add else sent[(i - 1) % p]
    if any(c != want for c in chips):
        return "some chip ends with a wrong sum"
    if len(steps) > 2 * (p - 1):
        return f"{len(steps)} steps, at most {2 * (p - 1)} allowed"
    return None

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
        print("Part A: four chips, one sum")
        for L, D in ((4, 1), (64, 10), (256, 3), (1024, 50), (16, 100)):
            wrong, cycles, out = simulate(d, L, D)
            limit = 3 * L // 2 + 6 * D + 30
            report(wrong == 0 and cycles <= limit, f"{L} words, link delay {D}: {cycles} cycles (limit {limit})"
                   + ("" if wrong == 0 else "\n" + out.strip()[:400]))
    if a.part in ("b", "all"):
        print("Part B: any number of chips")
        spec = importlib.util.spec_from_file_location("ring", d / "ring.py")
        mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
        rng = random.Random(12)
        for n in (2, 3, 4, 7, 16, 64):
            try:
                fault = run_ring(mod.schedule, n, rng)
            except NotImplementedError:
                fault = "not written yet"
            report(fault is None, f"{n} chips" + (f": {fault}" if fault else ""))
    print("\nAll checks passed." if not failures else f"\n{failures} checks failed.")
    sys.exit(bool(failures))

if __name__ == "__main__":
    main()
