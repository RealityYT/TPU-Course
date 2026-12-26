#!/usr/bin/env python3
"""The arithmetic circuits lab checker. Usage: python3 check.py [a|b|all] [--dir starter]
Needs Icarus Verilog. Part B's last test also needs Yosys and is skipped without it."""
import argparse, pathlib, re, shutil, subprocess, sys, tempfile

HERE = pathlib.Path(__file__).resolve().parent

def simulate(tb, src):
    with tempfile.TemporaryDirectory() as t:
        t = pathlib.Path(t)
        b = subprocess.run(["iverilog", "-g2012", "-o", t / "sim", tb, src], capture_output=True, text=True)
        if b.returncode:
            sys.exit(b.stderr)
        out = subprocess.run(["vvp", "-n", "sim"], cwd=t, capture_output=True, text=True).stdout
    wrong = int(re.search(r"WRONG (\d+)", out).group(1))
    return wrong, out[:out.index("WRONG")].rstrip()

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
        print("Part A: a multiplier from gates")
        report("*" not in re.sub(r"//.*", "", (d / "mult8.v").read_text()), "no * operator in mult8.v")
        wrong, shown = simulate(HERE / "common/tb_mult.v", d / "mult8.v")
        report(wrong == 0, f"all 65,536 input pairs, {wrong} wrong" + (f"\n{shown}" if shown else ""))
    if a.part in ("b", "all"):
        print("Part B: two multiplies in one")
        report(re.sub(r"//.*", "", (d / "dual_mult.v").read_text()).count("*") == 1, "exactly one * operator")
        wrong, shown = simulate(HERE / "common/tb_dual.v", d / "dual_mult.v")
        report(wrong == 0, f"1,048,576 input sets, {wrong} wrong" + (f"\n{shown}" if shown else ""))
        if shutil.which("yosys"):
            out = subprocess.run(["yosys", "-p", f"read_verilog {d / 'dual_mult.v'}; synth_xilinx -family xc7 -top dual_mult; stat"],
                                 capture_output=True, text=True).stdout
            last = out[out.rindex("Printing statistics"):]
            used = sum(int(w) for line in last.splitlines() for w in line.split()
                       if w.isdigit() and line.split()[::-1 if line.split()[0].isdigit() else 1][0] == "DSP48E1")
            report(used == 1, f"synthesizes to {used} DSP48E1 block(s)")
        else:
            print("skip  Yosys not found, DSP count not checked")
    print("\nAll checks passed." if not failures else f"\n{failures} checks failed.")
    sys.exit(bool(failures))

if __name__ == "__main__":
    main()
