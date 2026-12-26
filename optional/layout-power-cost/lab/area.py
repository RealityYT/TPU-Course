#!/usr/bin/env python3
"""Synthesize with Yosys and report size and longest path.
Usage: python3 area.py cell.v      one cell: gates, flip-flops, path depth
       python3 area.py cell.v 4    a 4 x 4 grid of that cell"""
import pathlib, re, subprocess, sys

HERE = pathlib.Path(__file__).resolve().parent

def measure(cell, size=None):
    top = "pe" if size is None else "grid"
    files = f"{cell}" if size is None else f"{cell} {HERE / 'common/grid.v'}"
    set_size = "" if size is None else f"chparam -set S {size} grid; "
    script = f"read_verilog {files}; {set_size}synth -flatten -top {top}; abc -g AND,OR,XOR; opt_clean; stat; ltp -noff"
    out = subprocess.run(["yosys", "-p", script], capture_output=True, text=True, check=True).stdout
    stats = out[out.rindex("Printing statistics"):]
    gates = flops = 0
    for line in stats.splitlines():
        words = line.split()
        if len(words) == 2:
            name, count = (words if words[1].isdigit() else words[::-1])
            if name.startswith("$_") and count.isdigit():
                if "DFF" in name: flops += int(count)
                else: gates += int(count)
    depth = int(re.search(r"Longest topological path in \S+ \(length=(\d+)\)", out).group(1))
    return gates, flops, depth

if __name__ == "__main__":
    cell = pathlib.Path(sys.argv[1]).resolve()
    size = int(sys.argv[2]) if len(sys.argv) > 2 else None
    g, f, d = measure(cell, size)
    print(f"gates {g}, flip-flops {f}, longest path {d} gates")
