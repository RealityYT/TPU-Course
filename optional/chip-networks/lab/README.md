# Lab: Four chips in a ring

Training and serving large models means many chips agreeing on sums. You build the exchange between four chips joined in a ring, at the speed the links allow, then generalize it to any number. Plan on about 8 hours.

Slides: [this unit](../slides.pdf). Run every command from this folder.

| File | What it is |
| --- | --- |
| `starter/node.v` | Part A: one chip's part of the exchange. You write it. |
| `starter/ring.py` | Part B: the schedule for p chips. You write it. |
| `common/tb.v` | Four chips and the links between them. Do not edit. |
| `check.py` | Runs the tests. |

## Before you write code

Each chip holds L words and every link carries one word per cycle with a delay of D cycles. What is the least number of cycles any method could take? How long does it take to pass whole vectors round the ring?

## Part A

    python3 check.py a

The limit is `1.5 L + 6 D + 30` cycles. Passing whole vectors around cannot meet it: cut the vector into four pieces and keep all four links busy.

## Part B

    python3 check.py b

## Part C: when is it worth it?

One chip multiplies an n × n matrix by an n × n matrix in about n³ / 16² cycles on a 16 × 16 grid. Four chips each do a quarter and then exchange partial results of n² words with 32-bit sums over links of 4 bytes per cycle. Predict the n at which four chips stop being slower than one, with D = 1,000.

**Hand in:** both files, a timeline of the four links, and your answer to part C.
