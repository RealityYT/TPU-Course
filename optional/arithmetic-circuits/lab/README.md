# Lab: Two multiplies in one block

Your board has 120 DSP multiplier blocks. An 8 × 8 grid uses 64 of them for numbers that are far smaller than the blocks can handle. You first build a multiplier from gates, to see what one costs, then fit two 8-bit multiplies into one block. Plan on about 6 hours.

Slides: [this unit](../slides.pdf). Run every command from this folder.

| File | What it is |
| --- | --- |
| `starter/mult8.v` | Part A. You write it. |
| `starter/dual_mult.v` | Part B. You write it. |
| `area.py` | Part C: size and depth of multipliers of each width. |
| `common/` | Test benches. Do not edit. |
| `check.py` | Runs the tests. |

You need Python 3 and Icarus Verilog. Part C and the last test of Part B also need [Yosys](https://github.com/YosysHQ/yosys) (`sudo apt install yosys`).

## Part A: a multiplier from gates

Multiply two signed 8-bit numbers using only logic operators and adders. Start by writing out the partial products of a 4 × 4 case on paper. Then deal with the two sign bits, which carry negative weight. The Baugh-Wooley method is one clean answer.

    python3 check.py a

## Part B: two products from one multiplier

`p0 = a * b0` and `p1 = a * b1` share the operand `a`. Put `b0` and `b1` into one wide operand with a gap between them, multiply once, and cut the two results back out. Before coding, answer:

1. How large must the gap be?
2. What goes wrong in the upper result when the lower one is negative, and what single bit fixes it?
3. Why does this need one of the operands to be shared?

    python3 check.py b

## Part C: how cost grows

Predict how the gate count of an N × N multiplier grows from 8 bits to 24 (the fraction width of FP32 with its hidden bit). Then run:

    python3 area.py

Plot gates and longest path against N. Explain both shapes, and compare the 8-bit and 24-bit counts with the energy table in week 2.

**Hand in:** your two Verilog files, the plot, and your three answers.
