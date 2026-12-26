# Lab: DMA and slow memory

Off-chip memory answers in hundreds of cycles. If you wait for each reply before asking again, you get a tiny share of its bandwidth. You build a DMA engine that keeps many requests in flight, then predict its cycle count exactly. Plan on about 6 hours.

Slides: [this unit](../slides.pdf). Run every command from this folder.

| File | What it is |
| --- | --- |
| `starter/dma.v` | Part A. You write it. |
| `starter/predict.py` | Part B: your cycle formula. |
| `common/tb.v` | A model of slow memory, and the checks. Do not edit. |
| `check.py` | Runs the tests. |

## Before you write code

A memory replies 40 cycles after a request and can take one request per cycle. How many requests must be in flight to use it fully? What share of its bandwidth do you get with only 8?

## Part A: the engine

    python3 check.py a

Replies cannot be refused and come in order. The checker tries slow, jittery and busy memories, and then measures your speed.

## Part B: predict it

    python3 check.py b

Your formula must match the hardware exactly, including when the limit on requests in flight is small.

## Optional: your board's DDR3

The Urbana has 128 MB of DDR3 on a 16-bit bus. Generate a controller with Vivado's Memory Interface Generator, connect your engine to its native interface, count the cycles for a 64 KB copy, and compare the bandwidth with the peak on the data sheet. This step has not been tested by the course, and it needs the board.

**Hand in:** both files, your two predictions, and the measured cycles.
