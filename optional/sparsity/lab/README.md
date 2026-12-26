# Lab: Skipping zeros

Much of the data in a network is zero. You first stop a multiplier from switching when it has nothing to do, which saves energy but no time. Then you pack a sparse weight matrix so that the grid skips it, which saves time but only when the zeros line up. Plan on about 7 hours.

Slides: [this unit](../slides.pdf). Run every command from this folder.

| File | What it is |
| --- | --- |
| `starter/gated_mac.v` | Part A. You write it. |
| `starter/sparse.py` | Part B. You write it. |
| `common/tb.v` | Test bench, which also counts bit flips. |
| `check.py` | Runs the tests. |

## Part A: gating

Hold the multiplier's two input registers still whenever either operand is zero. The awkward part is that the sum must still be right, and `clr` may arrive with a zero.

    python3 check.py a

## Part B: packing

Choose which rows and columns of the weight matrix go into the grid together. The test has four kinds of matrix.

    python3 check.py b

Before you run it, predict the passes for each kind. For the scattered one, work out the chance that an 8 × 8 tile is entirely zero when 10% of weights are not.

**Hand in:** both files, your prediction, and one paragraph on when skipping would be worth its hardware.
