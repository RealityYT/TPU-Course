# Lab: Two grids from three loops

The week 1 grid is one of several that fall out of the same three loops. You derive three of them on paper, check them by program, then build the one that keeps the sums still. Plan on about 7 hours.

Slides: [this unit](../slides.pdf). Run every command from this folder.

| File | What it is |
| --- | --- |
| `starter/mapping.py` | Part A: where and when each multiply-add happens. You write it. |
| `starter/os_pe.v` | Part B: one output-stationary cell. You write it. |
| `common/tb.v` | Wires the cells into a grid and tests it. Do not edit. |
| `check.py` | Runs the tests. |

## Part A: space-time mappings

For `C[i][j] += A[i][k] * B[k][j]`, choose for each operation a cell and a cycle. The checker does not compare your answer with a fixed one. It checks the rules of a real grid: one operation per cell per cycle, the stationary value never leaves its cell, and every other value moves to a neighbouring cell each cycle.

    python3 check.py a

## Part B: the output-stationary cell

Each cell keeps its own sum. The difficulty is knowing when to start a new one, because jobs run back to back. The `first` signal marks the first pair of a job and travels with `a`.

    python3 check.py b

## Part C: compare

Using your mappings and the week 1 formula, answer with numbers for an 8 × 8 grid:

1. A layer has K = 8, and another has K = 1,000. For each, which grid needs fewer cycles per 8 × 8 block of results?
2. How does each grid get its results out? Count the wires or cycles the output-stationary grid needs for this.
3. Which grid would you choose for a chip that mostly runs very large fully connected layers, and why?

**Hand in:** both files, your sketches of the three grids with the directions of data movement, and the three answers.
