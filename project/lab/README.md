# Milestone 1: your TPU and the whole stack

Join your own parts into one stack and classify pictures with it: the integers from [week 2](../../week-02/lab/), the compiler from [week 5](../../week-05/lab/), and the grid from [week 1](../../week-01/lab/). Plan on about 6 hours. Run every command from this folder.

| File | What it is |
| --- | --- |
| `starter/plan.py` | You write it. |
| `starter/tpu.v` | You write it: one chip that runs instructions. Read its header. |
| `common/tpu_tb.v` | Plays the host. Do not edit. |
| `check.py` | Runs everything. It uses your `starter` files from weeks 1, 2 and 5. |

## The one new problem

The week 5 machine cannot add a bias. Give every layer's input two extra columns that always hold 127 and 1, and put each bias into the two matching rows of weights. The checker adds the columns; you choose the weights and the second rescale step.

Before you write code, work out the largest bias this can hold, and check that yours fit.

## Your TPU

`tpu.v` puts a unified buffer, a weight memory and accumulators around your grid, sequencer and rescale unit. A host loads memory and sends two kinds of instruction, MatrixMultiply and Activate, as the host of TPU v1 sends its instructions over PCIe. The checker runs both layers of the network through your chip.

Compared with TPU v1 it has one instruction in flight at a time, memories that answer in the same cycle, no weight DRAM and no pooling. It simulates; it is not ready for the board as it stands.

## Run it

    python3 check.py

It checks your plan, classifies 2,048 pictures on the machine, then repeats 16 of them on your grid and rescale unit, and finally on your chip, comparing every number. This runs in simulation.

**Hand in:** `plan.py`, `tpu.v`, the accuracy, the cycles per picture, and one paragraph on which part of the stack you would improve first and why.
