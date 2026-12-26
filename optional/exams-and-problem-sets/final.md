# Final exam

Three hours, one page of notes, a calculator, no other help. It covers the whole course. Pass mark: 70%.

**1. Bandwidth (20 points).** A grid of 128 × 128 cells holds weights still and runs at 1 GHz. Weights are 8 bits and arrive at 100 GB/s. A fully connected layer has 512 × 512 weights.
(a) What is the smallest batch that keeps the grid from waiting, ignoring fill and drain? (b) About how long does the layer take at half that batch?

**2. Control (15 points).** In a weight-stationary grid, the cells of column 3, and only they, see the weight-swap signal one cycle late. The data is on time. Which results come out wrong, and which weights did they use?

**3. Numbers (15 points).** Sums are rescaled with a 16-bit multiplier and a shift. (a) The real factor is 0.0042. Give a multiplier between 16,384 and 32,767 and the shift. (b) Why is the multiplier kept in that range?

**4. Compiling (15 points).** A program loads a tile, multiplies it, rescales it and stores it, for 100 tiles. Each step takes 100, 300, 50 and 100 cycles. Loads and stores share one unit. (a) Time with no overlap. (b) Best time per tile with full overlap, and which unit limits it.

**5. Chips (20 points).** Sixty-four chips form a 4 × 4 × 4 torus. Each must end with the sum of all 64 copies of a 1 GB array. Every link carries 50 GB/s in each direction. (a) Give a lower bound on the time. (b) Describe a method that gets close. (c) What changes if the third dimension has no wrap-around links?

**6. Judgment (15 points).** A team proposes replacing on-chip software-managed memory with a cache "so the compiler is simpler". Give two things that get worse and one that gets better, and say what you would measure before deciding.
