# Week 1: What limits an accelerator

An accelerator is limited by how fast it can move data, more often than by how fast it can multiply. This week you learn to calculate which limit applies, then build a grid that avoids one of them.

## Moving a byte costs more than using it

Google published [energy figures for a 7 nm chip](https://www.cs.cmu.edu/~18742/papers/Jouppi2021.pdf):

| Operation | Energy (picojoules) |
| --- | --- |
| Multiply two 8-bit integers | 0.07 |
| Add two 32-bit integers | 0.03 |
| Multiply two 32-bit floating-point numbers | 1.31 |
| Read 64 bits from a small 8 KB on-chip memory | 7.5 |
| Read 64 bits from a 1 MB on-chip memory | 14 |
| Read 64 bits from HBM2, stacked memory beside the chip | 250 to 450 |

One 8-bit multiply-add costs 0.07 + 0.03 = 0.1 pJ. One byte from HBM2 costs at least 250 ÷ 8 = 31 pJ, as much as 310 multiply-adds. If each byte is used once, almost all the energy goes to moving it.

So the design goal is **reuse**: fetch a byte once, then use it many times. The grid is a machine for doing that.

## How the grid reuses data

To compute C = A × B, each cell holds one value of B, called a weight, and keeps it still. Values of A move right, and partial sums move down. Each cell does the same thing every cycle:

```math
\text{sum}_{\text{out}} = \text{sum}_{\text{in}} + a \times w
```

Here is a 2 × 2 grid working through 2 rows of A. Cell (r, c) holds weight b with the same two indices. The second row of the grid gets its input one cycle late, so each value of A arrives just as the matching sum comes down.

| Cycle | Cell (0,0) | Cell (0,1) | Cell (1,0) | Cell (1,1) | Finished |
| --- | --- | --- | --- | --- | --- |
| 0 | a00 × b00 |  |  |  |  |
| 1 | a10 × b00 | a00 × b01 | + a01 × b10 |  | C00 |
| 2 |  | a10 × b01 | + a11 × b10 | + a01 × b11 | C10, C01 |
| 3 |  |  |  | + a11 × b11 | C11 |

With an S × S grid and N rows of A, every value of A is read once and used S times. Every weight is read once and used N times. The energy per multiply-add is roughly:

```math
E \approx E_{\text{mac}} + \frac{E_{\text{read } a}}{S} + \frac{E_{\text{read } w}}{N}
```

This leaves out the wires and registers inside the grid, which you will measure in unit 14.

## Counting cycles

In a pass, row n of A reaches cell (r, c) at cycle n + r + c. The last multiply is at row N − 1 in the far corner, so a pass takes N + 2S − 2 cycles. Loading weights one row per cycle adds S more:

```math
\text{cycles per pass} = S + (N + 2S - 2)
```

A large matrix is cut into S × S tiles, one pass each. For 64 × 64 matrices on an 8 × 8 grid, that is 64 passes of 86 cycles, or 5,504 cycles. A perfect grid would need 262,144 ÷ 64 = 4,096.

The extra quarter comes from loading and draining while cells sit empty. Lab T1 removes nearly all of it.

## Two limits, one picture

A chip can’t compute faster than its grid, or faster than its weights arrive. The **roofline model** puts both limits on one graph:

```math
\text{speed} \le \min(\text{peak},\ \text{intensity} \times \text{bandwidth})
```

**Intensity** is the number of multiply-adds done per byte of weights read. For a fully connected layer, each weight byte is used once per row of A, so intensity equals the batch size N.

Google’s [first TPU](https://arxiv.org/pdf/1704.04760) shows why this matters. Its 65,536 cells at 700 MHz can do 45.9 trillion multiply-adds per second. Its weight memory delivers 34 GB/s. The two limits meet at 45,900 ÷ 34 = 1,350 multiply-adds per byte.

*Chart: see the roofline slide in [slides.pdf](slides.pdf). Four of the six programs sit under the memory limit.*

MLP0 has an intensity of only 200, so its limit is 200 × 34 GB/s = 6.8 trillion multiply-adds per second, 15% of peak. Google measured 13%. A bigger grid would not have helped, and the paper found it slightly hurt.

CNN1 is the odd one. Its intensity clears the memory limit, yet it runs at 15% of peak. Problem 3 shows how that happens.

Next: [problem set 1](problem-set.md) and [Lab 1](lab/README.md).
