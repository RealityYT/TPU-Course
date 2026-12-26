# Midterm exam: units 1 to 7

3 hours, one page of your own notes, no other help. 100 points; 70 to pass. Show your reasoning.

1. **(15) Energy.** Off-chip memory costs 30 pJ per byte, on-chip 1 pJ per byte, and a multiply-add 0.1 pJ. A 16 × 16 weight-stationary grid runs passes of N = 128 rows. Weights come from off chip and inputs from on chip. Find the energy per multiply-add. What batch size N makes the weight cost equal to the multiply-add cost?
2. **(15) Cycles.** A 6-row by 6-column grid multiplies A (50 × 18) by B (18 × 24). Weights load one row per cycle and nothing overlaps. How many passes, and how many cycles?
3. **(15) Quantization.** Inputs have scale 1/127, weights 0.01, hidden values 0.05. Find the rescale factor, a 15-bit m and a shift. What is the output for a sum of 4,000?
4. **(15) Dataflow.** Draw an output-stationary 2 × 2 grid and fill a table of which operation each cell does in each cycle for K = 3.
5. **(15) Mapping.** For matrix multiply with loop order m, n, k, which tensor is reused most, and why? Give the bytes moved for N = K = M = 1024 with all tiles 256.
6. **(10) Banking.** 4 requesters, 4 banks, random addresses. What is the chance that all four are served in one cycle?
7. **(15) Memory.** A chip does 10¹³ multiply-adds per second with 100 GB/s of bandwidth and 200 ns latency. A layer has an intensity of 40. What fraction of peak does it reach, and how many bytes must be in flight to reach it?
