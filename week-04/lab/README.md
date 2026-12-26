# Lab 4: Instructions that run themselves

Your accelerator has three parts that can work at once: the copy engine, the grid and the vector unit. You build the control that starts each one in order, and then decide where they must wait for each other. Plan on about 8 hours.

Slides: [week 4](../slides.pdf). Run every command from this folder.

| File | What it is |
| --- | --- |
| `starter/dispatch.v` | Part A: three queues and six token counters. You write it. |
| `starter/sync.py` | Part B: choose the tokens. You write it. |
| `common/isa.py` | The three units, the token numbering, and an ideal dispatcher. Read it first. |
| `common/tb.v` | Plays the three units. Do not edit. |
| `check.py` | Runs the tests. |

## Part A: the dispatcher

Each unit has its own queue. An instruction at the head of a queue starts when its unit is idle and every token in its wait mask is there. When it finishes, it gives the tokens in its signal mask.

    python3 check.py a

## Part B: enough synchronization, and no more

Given which buffers each instruction reads and writes, produce the masks. Too few tokens and results are wrong. Too many and the units take turns instead of working together. Tokens are counted, not named, so think about which signal each wait will consume.

    python3 check.py b

The test compares your program's running time with the best possible on 1,000 random programs.

**Hand in:** both files, and a drawing of a case where one missing token gives a wrong answer only for some running times.
