# Lab: Splitting a model

There are three basic ways to spread one layer over many chips. You implement all three on a pretend cluster that counts every byte, predict the traffic of each, and find where the best choice changes. Python only. Plan on about 6 hours.

Slides: [this unit](../slides.pdf). Run every command from this folder.

| File | What it is |
| --- | --- |
| `starter/split.py` | You write it. |
| `common/cluster.py` | Matrices, collectives and the byte counter. Read it. |
| `check.py` | Runs the tests. |

## Before you write code

The layer is `y = relu(x W1) W2`, with `x` of B × d and a hidden width of 4d. For each strategy in `split.py`, write down the weights each chip stores, and the bytes it sends.

## Part A and B

    python3 check.py

## Part C: choose

Take d = 4,096 and 64 chips. Each chip has 2 × 10¹⁵ multiply-adds per second, 3 × 10¹² bytes per second to its memory, and 5 × 10¹¹ bytes per second to the network. For batch sizes from 64 to 65,536, estimate the time of each strategy and plot it. Say where the winner changes and why.

**Hand in:** the code, your table from before coding, and the plot.
