# Lab 5: A compiler

You have a machine with a copy engine, a grid and a vector unit, a buffer too small for the data, and tokens to keep them in step. Write the program that turns a description of a network into instructions for it. Python only. Plan on about 10 hours.

Slides: [week 5](../slides.pdf). Run every command from this folder.

| File | What it is |
| --- | --- |
| `starter/compiler.py` | You write it. |
| `common/machine.py` | The machine: instructions, their timing, and a simulator. It is the specification. |
| `common/isa.py` | Units and tokens, from week 4. |
| `check.py` | Runs the tests. |

## Part A: right answers

    python3 check.py

The simulator reads each instruction's data when it starts and writes when it finishes, so a missing token produces wrong numbers. Every network is run with three different sets of running times.

Do it in steps: first tile everything and run one instruction at a time (chain every instruction to the one before), then add the real tokens.

## Part B: fast

The cycle limits can only be met if the three units work at the same time. Watch the order of instructions in your program: each unit runs its own in order, so one instruction waiting for a token blocks all those behind it.

Before running the benchmarks, predict the busiest unit for each one.

**Hand in:** the compiler, a timeline of the three units for the "wide layers" benchmark, and what you would do next to make it faster.
