# Lab 1: A grid that never stops

You build the cell, remove the waiting between passes, and write a formula that predicts your hardware exactly. Plan on about 8 hours.

Run every command from this folder (`week-01/lab`).

| File | What it is |
| --- | --- |
| `starter/pe.v` | Part A: one cell. You write it. |
| `starter/sequencer.v` | Part B: the schedule. It works but is slow. You replace it. |
| `starter/perf.py` | Part C: your cycle formula. |
| `common/grid.v` | Wires the cells together and delays the inputs. Do not edit. |
| `common/tb.v` | Test bench. Do not edit. |
| `check.py` | Runs the tests. |
| `synth.tcl` | Part D: area and clock speed in Vivado. |

### Set up

The slides for this lab are in [lab-slides.pdf](lab-slides.pdf). You need Python 3 and [Icarus Verilog](https://github.com/steveicarus/iverilog), a free simulator. You don’t need the board. Parts A to C run on your computer, and part D uses Vivado.

### Part A: The cell

Fill in `starter/pe.v`. The cell stores two weights: an **active** one it multiplies by, and a **spare** one that can load at the same time.

The hard part is the swap. A swap signal travels through the grid beside the first row of each pass. The value of A that arrives with the signal must already use the new weight. The value one cycle earlier must still use the old one.

Draw the timing for three cycles before you write any Verilog. Then run `python3 check.py a`.

### Part B: The schedule

`starter/sequencer.v` works, but it loads, streams, drains and only then loads again. Replace it with one that loads the next tile during the current pass.

Before coding, answer this on paper: in column 0, what is the first cycle when shifting in new weights can’t corrupt a weight that is still waiting to be swapped in? Then run `python3 check.py b`.

### Part C: The formula

Write `cycles(N, K, M, S, G)` in `starter/perf.py`. A is N × K, B is K × M, the grid is S × S, and the weight memory delivers one row of S weights every G cycles. Run `python3 check.py c`. It must match the hardware exactly on 12 shapes.

### Part D: Area and clock speed

Run `synth.tcl` in Vivado. It builds the grid for your Urbana’s chip without using any pins, and writes two reports.

1. Before running it, predict the number of multiplier blocks and flip-flops.
2. Find the slowest path in the timing report. Does the choice between active and spare weight sit on it?
3. Add one register inside the cell to shorten that path. What else must change so that sums still line up?

Parts A to C are tested. The Vivado script has not been run yet.

### What to measure

| Experiment | What to look for |
| --- | --- |
| N = 8, 15, 32 and 64 with 64 × 64 weights | The size below which short passes stop the grid from staying busy |
| Grid sizes 4, 8, 16 and 32 on the same 64 × 64 job | Where a bigger grid stops being worth its area |
| N = 20, with G from 1 to 8 | The point where weight memory becomes the limit, as on TPU v1 |

Plot each one against your formula, then hand in one page explaining the shapes.

**You understand it when** you can look at a layer size and a memory speed and say which limit applies, before running anything.
