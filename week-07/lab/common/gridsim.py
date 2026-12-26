"""Runs a layer on the grid the slow way: pass by pass, on a clock.

It uses the timing of the Lab 1 grid with G = 1. It is right but slow, so your
formulas in Part A have to match it without copying it.
"""

def run(layer, S):
    """Return (multiply-adds done, weights loaded, cycles)."""
    N = layer["H"] * layer["W"]
    k2 = layer["k"] ** 2
    if layer["kind"] == "depthwise":
        jobs = [(k2, 1)] * layer["C"]
    else:
        jobs = [(k2 * layer["C"], layer["M"])]
    done = loaded = 0
    memory_free = 0                      # first cycle the weight port is free
    grid_free = 0                        # first cycle a new pass may enter
    spare_free = 0                       # first cycle the spare weights may move
    end = 0
    for K, M in jobs:
        for k0 in range(0, K, S):
            for m0 in range(0, M, S):
                rows, cols = min(S, K - k0), min(S, M - m0)
                shift = max(memory_free, spare_free)
                memory_free = shift + S              # S rows of weights, one per cycle
                start = max(memory_free, grid_free)
                grid_free = start + N                # N rows of A, one per cycle
                spare_free = start + S - 1           # the swap must pass every row first
                end = start + N + 2 * S - 2          # last sum leaves the grid
                done += N * rows * cols
                loaded += rows * cols
    return done, loaded, end
