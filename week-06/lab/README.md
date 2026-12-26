# Lab 6: Skip the zeros

Much of the data in a network is zero. First you stop a multiplier from switching when it has nothing to do, which saves energy but no time. Then you pack a sparse matrix so that the grid skips whole tiles. Then you build a unit that visits only the useful pairs, and share its work out evenly. Plan on about 9 hours.

Slides: [week 6](../slides.pdf). Run every command from this folder. You need Python 3 and Icarus Verilog.

| File | What it is |
| --- | --- |
| `starter/gated_mac.sv` | Part A. You write it. |
| `starter/sparse.py` | Part B. You write it. |
| `starter/sparse_dot.sv` | Part C. You write it. |
| `starter/balance.py` | Part D. You write it. |
| `common/tb_gated.sv`, `common/tb_dot.sv` | Test benches. The first also counts bit flips. Do not edit. |
| `check.py` | Runs the tests. |

## Part A: gating

Hold the multiplier's two input registers still whenever either operand is zero. The awkward part is that the sum must still be right, and `clr` may arrive with a zero.

    python3 check.py a

## Part B: packing

Choose which rows and columns of the weight matrix go into the grid together. The test has four kinds of matrix.

    python3 check.py b

Before you run it, predict the passes for each kind. For the scattered one, work out the chance that an 8 × 8 tile is entirely zero when 10% of weights are not.

## Part C: a dot product that skips

Two vectors arrive as bitmasks with packed values. Do one multiply per cycle, and only for elements where both are nonzero. Draw the block diagram first: which pair is next, which slot holds each value, and what is stored between cycles.

    python3 check.py c

Try these cases by hand before you trust the checker: both vectors full, no pair in common, and only element 15 in common.

## Part D: sharing uneven rows

Eight lanes work side by side and the slowest decides when the matrix is done. Assign rows to lanes.

    python3 check.py d

## On the board

Parts A and C are ordinary logic and can be built for the Urbana board. We have checked them in simulation only. Synthesize `sparse_dot` and a plain multiply-accumulate unit, and compare the lookup tables: that is the overhead in the break-even slide.

**Hand in:** your four files, your prediction for Part B, the measured overhead of Part C if you have Vivado, and one paragraph on when skipping would be worth its hardware.
