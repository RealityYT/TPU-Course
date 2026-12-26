# Problem set 2: Systolic arrays

Covers units 2 to 4. Show your reasoning.

1. **Scales.** A layer has inputs with scale 0.02 and weights with scale 0.005. Its output scale is 0.04. Give the rescale factor, its `m` and `shift`, and the output for a sum of 12,345.
2. **Widths.** A grid column adds int8 × int8 products. What is the longest column, or largest K, for which a signed 24-bit accumulator can never overflow?
3. **A fourth mapping.** In `C[i][j] += A[i][k] * B[k][j]`, take `pe = (k, i)` and `t = i + j + k`. Which value stays still? Is it a legal grid under the rules of The systolic arrays lab?
4. **Convolution on a line.** A 1-D convolution is `y[i] += w[k] * x[i + k]` for k = 0, 1, 2. Design a line of 3 cells where the weights stay. Give `pe` and `t`, and say how fast `x` and `y` move.
5. **Stationary choice.** On an S × S grid, a weight-stationary pass of N rows takes N + 2S − 2 cycles plus S to load. An output-stationary block with depth K takes K + 2S − 2 cycles plus S to drain. For S = 16, N = 16 and K = 512, how many cycles does each need to produce a 16 × 16 block of results from a 16 × 512 by 512 × 16 multiply?
