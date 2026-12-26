#!/usr/bin/env python3
"""Lab 3 checker. Usage: python3 check.py [a|b|c|all] [--dir starter]"""
import argparse, pathlib, re, subprocess, sys, tempfile

HERE = pathlib.Path(__file__).resolve().parent

def simulate(tb, src, **params):
    with tempfile.TemporaryDirectory() as t:
        t = pathlib.Path(t)
        flags = [f"-Ptb.{k}={v}" for k, v in params.items()]
        b = subprocess.run(["iverilog", "-g2012", "-o", t / "sim", *flags, HERE / "common" / tb, HERE / "common/ram1r1w.v", src],
                           capture_output=True, text=True)
        if b.returncode:
            sys.exit(b.stderr)
        return subprocess.run(["vvp", "-n", "sim"], cwd=t, capture_output=True, text=True, timeout=300).stdout

def own_memory(path):
    code = re.sub(r"//.*", "", path.read_text())
    return re.search(r"\breg\b[^;]*\]\s*\w+\s*\[[^\]]*AW[^\]]*\]", code) is not None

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
    def read(out, key):
        m = re.search(key + r" (\d+)", out)
        return int(m.group(1)) if m else -1
    if a.part in ("a", "all"):
        print("Part A: the banked buffer")
        report(not own_memory(d / "banked_buffer.v"), "stores data only in ram1r1w blocks")
        for ports, banks in ((2, 2), (4, 4), (4, 8), (8, 4)):
            out = simulate("tb_bank.v", d / "banked_buffer.v", PORTS=ports, BANKS=banks)
            ok = read(out, "WRONG") == 0
            report(ok, f"{ports} ports, {banks} banks" + ("" if ok else "\n" + out.strip()[:500]))
    if a.part in ("b", "all"):
        print("Part B: the double accumulator")
        report(not own_memory(d / "accum.v"), "stores sums only in ram1r1w blocks")
        for aw in (1, 3, 6):
            out = simulate("tb_accum.v", d / "accum.v", AW=aw)
            ok = read(out, "WRONG") == 0 and read(out, "CHECKED") > 0
            report(ok, f"{1 << aw} entries, {read(out, 'CHECKED')} values drained" + ("" if ok else "\n" + out.strip()[:500]))
    if a.part in ("c", "all"):
        print("Part C: measured accesses per cycle when every port always wants a random bank")
        for banks in (4, 8, 16):
            out = simulate("tb_bank.v", d / "banked_buffer.v", PORTS=4, BANKS=banks, FLOOD=1)
            rate = read(out, "RATE") / 100
            report(read(out, "WRONG") == 0 and rate > 0, f"4 ports, {banks:2} banks: {rate:.2f} per cycle")
    print("\nAll checks passed." if not failures else f"\n{failures} checks failed.")
    sys.exit(bool(failures))

if __name__ == "__main__":
    main()
