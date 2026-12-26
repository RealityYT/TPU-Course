# Lab 7: Make the work fit the chip

You work out what a layer really costs on your grid, build a small unit for the kind of layer the grid is bad at, and train a network that needs half the passes. Plan on about 9 hours.

Slides: [week 7](../slides.pdf). Run every command from this folder. You need Python 3 and Icarus Verilog, and no Python packages.

| File | What it is |
| --- | --- |
| `starter/cost.py` | Part A. You write it. |
| `starter/depthwise.sv` | Part B. You write it. |
| `starter/shrink.py` | Part C. You write it. |
| `common/gridsim.py` | A slow, step-by-step model of the Lab 1 grid that your formulas must match. |
| `common/digits.py` | The digit pictures and the big network, as in Lab 2. |
| `common/tb.sv` | Test bench. Do not edit. |
| `check.py` | Runs the tests. |

## Part A: what a layer costs

Write formulas for multiply-adds, weights and cycles. Your cycle formula from Lab 1 does most of the work, but a depthwise layer is many small jobs in a row.

    python3 check.py a

Before you run it, rank the six layers in `check.py` from busiest grid to idlest.

## Part B: a depthwise unit

A 3 × 3 filter that takes one pixel per cycle. You may remember two rows and the nine pixels under the filter, and nothing more. Decide what happens at the start of each row, when the window still holds pixels from the row before.

    python3 check.py b

## Part C: a smaller network

Train a network with at most 8 hidden values that reaches 92%. You have 500 labelled pictures, 2,500 without labels, and a trained network with 16 hidden values. The labels alone give about 80% on average.

    python3 check.py c

Do not use the test pictures in `check.py` to choose between your networks. Use the labelled ones.

## Explore

- How many copies of your depthwise unit would make the depthwise step as fast as the pointwise step that follows it?
- Repeat the size experiment from the slides on a 16 × 16 grid. Which sizes are worth training now?

## On the board

Part B can be built for the Urbana board. We have checked it in simulation only.

**Hand in:** your three files, your ranking for Part A with one sentence on each surprise, and a plot of accuracy against passes for at least four network sizes.
