# Lab 3: Banked buffers

Your grid from week 1 read from an ideal memory that answered at once, to as many readers as it liked. A real block RAM answers a cycle later and serves one address at a time. You build a buffer split into banks, then an accumulator that can be read out while it fills. Plan on about 8 hours.

Slides: [week 3](../slides.pdf). Run every command from this folder.

| File | What it is |
| --- | --- |
| `starter/banked_buffer.v` | Part A. You write it. |
| `starter/accum.v` | Part B. You write it. |
| `common/ram1r1w.v` | A model of a block RAM. Do not edit. |
| `common/tb_*.v` | Test benches. Do not edit. |
| `check.py` | Runs the tests. |

## Part A: many readers, few banks

The rules are in the file's header. The hard parts are fairness (no port may wait forever) and routing each bank's data back to the port that asked, one cycle later.

    python3 check.py a

## Part B: fill one half, drain the other

The RAM answers a cycle late, so an add takes two cycles: read, then add and write. Two adds to the same entry in a row will read a stale value unless you deal with it. Draw the timing before you write code.

    python3 check.py b

## Part C: predict the conflicts

With P ports each asking for a random one of B banks, how many are served per cycle on average? Derive a formula on paper, predict the values for P = 4 and B = 4, 8, 16, then run:

    python3 check.py c

The measured numbers come out a little below the simple formula. Explain why.

**Hand in:** both files, your timing sketch for part B, and your predictions.
