#!/usr/bin/env python3
"""Lab 8, for your report: accuracy against converter bits and cell spread.
Usage: python3 sweep.py [--dir starter]"""
import argparse, pathlib
import check, digits

p = argparse.ArgumentParser()
p.add_argument("--dir", default="starter")
mod = check.load((check.HERE / p.parse_args().dir).resolve(), "inmemory")
net = check.Network()
print("Accuracy with perfect cells, 1,000 pictures")
for bits in range(3, 10):
    print(f"  {bits}-bit converter  {check.classify(mod, net, digits.data(1000, seed=4), bits)[0]:.1%}")
print("Accuracy with uneven cells, 9-bit converter, 300 pictures, average of 3 arrays")
for spread in (0.02, 0.05, 0.08, 0.1, 0.15, 0.2):
    runs = [check.classify(mod, net, digits.data(300, seed=4), 9, spread, seed)[0] for seed in (0, 10, 20)]
    print(f"  spread {spread:.0%}  {sum(runs) / 3:.1%}")
