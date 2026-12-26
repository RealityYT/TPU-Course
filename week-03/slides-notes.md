# Week 3: On-chip memory: speaker notes

## 1. On-chip memory




## 2. This week

Until now the course treated the buffer as a box that holds tiles. Now we build it.


## 3. SRAM: fast, and small

Energy figures for SRAM (8 KB and 1 MB) and HBM2 are from Table 2 of Ten Lessons. The FPGA’s block RAM is SRAM with one or two ports.


## 4. Your board’s block RAM

The XC7S50 has 75 36-Kbit block RAMs, or 150 of 18 Kbit.


## 5. A read takes a cycle

In the week 1 lab, the sequencer assumed data at once. Adding this delay means issuing addresses one cycle ahead of when the grid needs them.


## 6. One port is not enough




## 7. Banking

The bank number is the low bits of the address, so B should be a power of two.


## 8. Conflicts between unrelated requesters

The formula assumes every cycle starts fresh. In a real buffer a loser asks again for the same bank, which makes conflicts a little more likely than chance. The lab measures this.


## 9. Better than random: schedule around conflicts




## 10. Arbitration and fairness

The lab accepts any rule that keeps the wait within P - 1 cycles.


## 11. Accumulators: adding into memory

This is the same hazard as in a CPU pipeline, solved the same way.


## 12. Two halves, so draining never stops the grid

TPU v1 has 4 MB of 32-bit accumulators under its grid.


## 13. How big should the buffer be?

TPU v1 figures are from the 2017 paper. The TPU v4i has 144 MB of common memory according to Ten Lessons.


## 14. In TPU v1

A weight tile is 64 KiB: 256 by 256 bytes.


## 15. Lab 3: build the buffer

Both parts must use the given RAM model for storage, so the one-cycle delay is real.


## 16. Check yourself

Answer these on your own before moving on.


## 17. Sources and further reading



