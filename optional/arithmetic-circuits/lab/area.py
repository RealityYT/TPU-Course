#!/usr/bin/env python3
"""Part C: synthesize N x N multipliers into 2-input gates and report size and depth.
Needs Yosys. Usage: python3 area.py [widths...]   (default: 4 8 11 16 24)"""
import re, subprocess, sys, tempfile, pathlib

def measure(n):
    src = (f"module m(input signed [{n-1}:0] a, input signed [{n-1}:0] b, "
           f"output signed [{2*n-1}:0] p); assign p = a * b; endmodule\n")
    with tempfile.TemporaryDirectory() as t:
        f = pathlib.Path(t) / "m.v"
        f.write_text(src)
        out = subprocess.run(["yosys", "-p", f"read_verilog {f}; synth -flatten; abc -g AND,OR,XOR; opt_clean; stat; ltp -noff"],
                             capture_output=True, text=True, check=True).stdout
    last = out[out.rindex("Printing statistics"):]
    cells = sum(int(a or b) for a, b in re.findall(r"^\s+(\d+)\s+\$_\w+_\s*$|^\s+\$_\w+_\s+(\d+)\s*$", last, re.M))
    depth = int(re.search(r"Longest topological path in m \(length=(\d+)\)", out).group(1))
    return cells, depth

print(f"{'bits':>5} {'gates':>7} {'longest path':>13}")
for n in [int(x) for x in sys.argv[1:]] or [4, 8, 11, 16, 24]:
    g, d = measure(n)
    print(f"{n:>5} {g:>7} {d:>13}")
