# Lab 2: From 32-bit sums back to 8 bits

A grid adds up 8-bit products into 32-bit sums. Before the next layer can use them, each sum has to become 8 bits again. You build the hardware that does this, then run a small digit classifier entirely in integers. Plan on about 6 hours.

Slides: [week 2](../slides.pdf). Run every command from this folder.

| File | What it is |
| --- | --- |
| `starter/requant.v` | Part A: the rescale unit. You write it. |
| `starter/quantize.py` | Part B: convert the network. You write it. |
| `common/digits.py` | Makes the pictures and trains the float network. Read it. |
| `common/tb.v` | Test bench. Do not edit. |
| `check.py` | Runs the tests. The first run trains the network, in under a minute. |

## Before you write code

On paper, answer these:

1. The hidden layer multiplies a 64-value picture by a weight matrix. What is the largest possible size of one sum? How many bits does it need?
2. The rescale factor is a small real number such as 0.0028. How do you write it as `m / 2^shift` with a 15-bit `m`? What is the largest relative error?
3. Predict how many points of accuracy the integer network loses.

## Part A: the rescale unit

`y = round(x * m / 2^shift)`, with halves rounding up, then clamped to -128..127. Watch the widths: the product of a 32-bit and a 16-bit number does not fit in 32 bits, and Verilog will silently cut it off if every operand is narrow.

    python3 check.py a

## Part B: the network in integers

Choose a scale for the inputs, one for each weight matrix, and one for the hidden values. Then work out which scale each bias must use so that it can be added straight into the sum.

    python3 check.py b

The test passes when the integer network loses less than 1 point of accuracy on 2,000 pictures.

## Part C: hardware inside the network

    python3 check.py c

This sends the real sums from 500 pictures through your Verilog.

## Explore

- Drop the weights to 4 bits. How much accuracy goes?
- Replace round-half-up with plain truncation. Measure the accuracy and explain the direction of the error.
- Find a picture that float gets right and integers get wrong. Which step changed the answer?

**Hand in:** your two files, your three predictions, and one paragraph on each gap between prediction and result.
