# Problem set 1

Work on paper and show each step. Do problem 6 after Lab T1.

1. **Energy.** An 8 × 8 grid reads A from an 8 KB on-chip memory and weights from HBM2 at 250 pJ per 64 bits. Each pass has 64 rows of A. Using the 7 nm table, find the energy per multiply-add and the share spent on weights. You may double either the grid width or the number of rows. Which saves more?
2. **Cycle count.** Prove that a pass takes N + 2S − 2 cycles. Then prove that each partial sum meets the right value of A in every cell.
3. **Why averages mislead.** A network does almost all its work in layers with unlimited intensity. A small share of its multiply-adds sits in fully connected layers with an intensity of 32. Its average intensity is 1,750, like CNN1. Using TPU v1’s two limits, find that small share. Then find the network’s speed as a percentage of peak, assuming layers run one after another.
4. **Waiting for weights.** TPU v1 moves weights in tiles of 65,536 bytes. How many cycles does one tile take to arrive? If the next tile loads while the current one is in use, what batch size keeps the grid from waiting? What fraction of the time does a batch of 200 keep it busy, before and after making weight memory 4 times faster?
5. **A bigger grid.** A layer has a 600 × 600 weight matrix. Compare a 256 × 256 grid with a 512 × 512 grid on TPU v1’s memory: the number of tiles, the time to load them all, and the share of cells holding useful weights. What does this say about building bigger grids?
6. **Faster loading.** In Lab T1, weights reach the bottom row by shifting down through every row above it. Suppose you could write any row directly instead. What is the shortest possible time between the starts of two passes, compared with your Lab T1 result? What does this cost in wires?
