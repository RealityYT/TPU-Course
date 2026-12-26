#!/usr/bin/env python3
"""Lab 2 checker. Usage: python3 check.py [a|b|c|d|e|all] [--dir starter]

Needs Python 3 and Icarus Verilog. The first run trains the network (under a minute).
"""
import argparse, importlib.util, pathlib, random, subprocess, sys, tempfile

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE / "common"))
import digits

def rescale(x, m, shift):
    """The definition: round(x * m / 2**shift), halves rounding up, clamped to int8."""
    return max(-128, min(127, (x * m + (1 << (shift - 1))) >> shift))

def hardware(d, cases):
    with tempfile.TemporaryDirectory() as t:
        t = pathlib.Path(t)
        (t / "in.txt").write_text("".join(f"{x} {m} {s}\n" for x, m, s in cases))
        b = subprocess.run(["iverilog", "-g2012", "-o", t / "sim", HERE / "common/tb.v", d / "requant.v"],
                           capture_output=True, text=True)
        if b.returncode:
            sys.exit(b.stderr)
        subprocess.run(["vvp", "-n", "sim"], cwd=t, check=True, capture_output=True)
        return [int(v) if v.lstrip("-").isdigit() else None for v in (t / "out.txt").read_text().split()]

def cases(n):
    rng = random.Random(7)
    out = []
    for x in (-2**31, -2**31 + 1, -1, 0, 1, 2**31 - 1):
        for m in (16384, 32767):
            for s in (1, 14, 15, 16, 31, 40, 47):
                out.append((x, m, s))
    for _ in range(n):
        s, m = rng.randint(15, 30), rng.randint(16384, 32767)
        kind = rng.random()
        if kind < 0.4:                       # results that land inside int8
            x = int(rng.randint(-200, 200) * 2**s / m) + rng.randint(-3, 3)
        elif kind < 0.6:                     # exact halves, where rounding matters
            m = 16384; s = rng.randint(15, 30); x = (2 * rng.randint(-100, 100) + 1) << (s - 15)
        else:
            x = rng.randint(-2**31, 2**31 - 1)
        out.append((max(-2**31, min(2**31 - 1, x)), m, s))
    return out

def main():
    p = argparse.ArgumentParser()
    p.add_argument("part", nargs="?", default="all", choices=["a", "b", "c", "d", "e", "all"])
    p.add_argument("--dir", default="starter")
    a = p.parse_args()
    d = (HERE / a.dir).resolve()
    failures = 0
    def report(ok, text):
        nonlocal failures
        failures += not ok
        print(("ok    " if ok else "FAIL  ") + text)

    if a.part in ("a", "all"):
        print("Part A: the rescale unit")
        c = cases(200000)
        got = hardware(d, c)
        wrong = [(k, g) for k, g in zip(c, got) if g != rescale(*k)]
        report(len(got) == len(c) and not wrong, f"{len(c)} inputs, {len(wrong)} wrong")
        for (x, m, s), g in wrong[:3]:
            print(f"      x={x} m={m} shift={s}: got {g}, want {rescale(x, m, s)}")
    if a.part in ("b", "c", "all"):
        spec = importlib.util.spec_from_file_location("quantize", d / "quantize.py")
        q = importlib.util.module_from_spec(spec); spec.loader.exec_module(q)
        model = digits.train()
        calib, test = digits.data(200, seed=3), digits.data(2000, seed=4)
        try:
            qm = q.quantize(model, [x for x, _ in calib])
        except NotImplementedError:
            report(False, "quantize() is not written yet")
            qm = None
    if a.part in ("b", "all") and qm:
        print("Part B: the network in integers")
        flat = [v for row in qm["W1"] + qm["W2"] for v in row]
        report(all(isinstance(v, int) and -127 <= v <= 127 for v in flat), "weights are integers in -127..127")
        report(16384 <= qm["m"] <= 32767 and 1 <= qm["shift"] <= 47, f"multiplier {qm['m']}, shift {qm['shift']}")
        f = sum(digits.float_predict(model, x) == y for x, y in test) / len(test)
        i = sum(q.predict(qm, x, rescale) == y for x, y in test) / len(test)
        report(f - i < 0.01, f"float accuracy {f:.1%}, integer accuracy {i:.1%}, loss must be under 1 point")
    if a.part in ("c", "all") and qm:
        print("Part C: the hardware inside the network")
        seen = []
        def record(x, m, s):
            seen.append((x, m, s))
            return rescale(x, m, s)
        for x, _ in test[:500]:
            q.predict(qm, x, record)
        got = hardware(d, seen)
        wrong = sum(g != rescale(*k) for k, g in zip(seen, got))
        report(len(seen) > 0 and len(got) == len(seen) and not wrong, f"{len(seen)} rescales from real pictures, {wrong} wrong")
    if a.part in ("d", "e", "all"):
        r = subprocess.run([sys.executable, str(HERE / "check_activation.py"), a.part, "--dir", str(d)], capture_output=True, text=True)
        lines = r.stdout.strip().split("\n")
        print("\n".join(l for l in lines[:-1] if l) + r.stderr)
        failures += r.stdout.count("FAIL  ") or bool(r.returncode)
    print("\nAll checks passed." if not failures else f"\n{failures} checks failed.")
    sys.exit(bool(failures))

if __name__ == "__main__":
    main()
