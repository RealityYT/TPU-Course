# Week 3: On-chip memory: speaker notes

## 1. Memory, and what limits the chip




## 2. This week

Until now the course treated the buffer as a box that holds tiles. Now we build it.


## 3. The rest of the chip exists to feed the grid

This is TPU v1, in use in Google data centres since 2015 and still the clearest example. Each multiply-add counts as two operations: 65,536 times 0.7 GHz times 2 = 92 trillion.

A weight tile is 256 by 256 bytes = 64 KiB. At 34 GB/s it takes about 1,349 cycles to arrive, while the grid needs only 256 cycles to shift it in. So a tile must be reused for more than a thousand rows, or the grid waits for memory.

The unified buffer is a scratchpad, not a cache. The program says exactly what goes where.

Later TPUs keep the shape and change the parts: off-chip HBM, a programmable vector unit in place of the fixed activation block, and floating point.


## 4. Every step away from the grid is bigger and slower

65,536 bytes / 34 billion bytes per second = 1.93 microseconds. At 700 MHz a cycle is 1.43 nanoseconds, so that is about 1,350 cycles.

Keep this number. It is the same 1,350 that marks the corner of the roofline later in this deck: a program that uses each weight fewer than about 1,350 times has the grid waiting for the next tile.


## 5. SRAM: fast, and small

Energy figures for SRAM (8 KB and 1 MB) and HBM2 are from Table 2 of Ten Lessons. The FPGA’s block RAM is SRAM with one or two ports.


## 6. Your board’s block RAM

The XC7S50 has 75 36-Kbit block RAMs, or 150 of 18 Kbit.


## 7. A read takes a cycle

In the week 1 lab, the sequencer assumed data at once. Adding this delay means issuing addresses one cycle ahead of when the grid needs them.


## 8. One port is not enough




## 9. Banking

The bank number is the low bits of the address, so B should be a power of two.


## 10. Two readers, one bank: somebody waits

A bank is a block RAM with one read port, so it serves one address per cycle. On the left both readers finish in one cycle. On the right the second one has to be told to hold its request and try again.

That reply, granted or not granted, is the ready signal in Lab 3. Forgetting to hold the request while it waits is the most common bug.


## 11. The on-chip network: any reader to any bank

Read a row as one reader’s request wire and a column as one bank’s input. A closed switch joins them for a cycle. At most one switch per column may be closed, which is what the arbiter guarantees.

The four names are examples of units that would share a buffer. On the return trip the design must remember who asked, because the block RAM answers a cycle later. A one-cycle-old copy of the grant is enough.


## 12. Three ways to connect many units

The three designs trade the same three things: how many transfers fit in a cycle, how much wiring they need, and how long a trip takes.

With N units on each side, a crossbar needs N × N switch points: 16 for 4, 10,000 for 100. A mesh needs one small router per unit, and an average trip gets longer as the mesh grows.

Real networks also need flow control, so a router never receives data it has no room for, and routing rules that cannot deadlock. The same question comes back in week 4 for instructions.


## 13. Conflicts between unrelated requesters

The formula assumes every cycle starts fresh. In a real buffer a loser asks again for the same bank, which makes conflicts a little more likely than chance. The lab measures this.


## 14. Better than random: schedule around conflicts




## 15. Arbitration and fairness

The lab accepts any rule that keeps the wait within P - 1 cycles.


## 16. A fair arbiter takes turns

With P requesters all asking all the time, round robin serves each one every P cycles, so the longest wait is P - 1 cycles. That gives you something you can check: an assertion that no request waits longer than P - 1 grants of its bank.

A test with light random traffic will not reveal starvation. You have to aim traffic at one bank on purpose. This is a small example of why test planning is a skill of its own.


## 17. Accumulators: adding into memory

This is the same hazard as in a CPU pipeline, solved the same way.


## 18. Who decides what is in the buffer?

The book's names are implicit or explicit (who decides what is kept) and coupled or decoupled (whether the unit that asks is the unit that receives). The last column is explicit and decoupled, which the book calls the most common choice in accelerators.

Placing the TPU and Lab 3 in the last column is our reading, not a statement from the book.

The next slides are about partial sums, which are harder than inputs or weights because the same entry is read and written many times before it leaves. A plain FIFO cannot do that.


## 19. Adding into memory: the second add reads too early

10 + 5 + 3 = 18, but the memory ends up holding 13. Nothing is wrong with either add; the problem is only the timing.

CPU designers call this a read-after-write hazard and use the same cure. In Lab 3 the check is one comparator between the address being read and the address being written, plus a multiplexer.

Test it with two adds to the same entry in a row, then three, then with a one-cycle gap.


## 20. Two halves, so draining never stops the grid

TPU v1 has 4 MB of 32-bit accumulators under its grid.


## 21. Two halves trade jobs

You have seen this trick already. In week 1 each cell held two weights: one in use, one loading. Here it is two halves of the accumulators. It is called double buffering.

Ask what decides the swap. It is safe when the collecting half has every sum of its tile and the draining half is empty. If either is not true, someone has to wait.


## 22. How big should the buffer be?

TPU v1 figures are from the 2017 paper. The TPU v4i has 144 MB of common memory according to Ten Lessons.


## 23. In TPU v1

A weight tile is 64 KiB: 256 by 256 bytes.


## 24. Alphabet TPU Gen 1 Internal testing

## 25. The six test programs: real work from Google

These six stood for 95% of the neural network work on Google’s TPUs in July 2016. All of them are inference: using an already trained network.

The paper names RankBrain, part of the translation system, Inception and AlphaGo, but does not say which number each one is.

Batch is how many requests are processed together. In the MLP and LSTM programs each weight is used once per request, so math per weight byte equals the batch size. CNNs reuse each weight across the picture, so their number is far higher.

Element-wise means one value at a time, such as adding two lists, which the matrix grid does not do.


## 26. The roofline shows what is holding you back

Both axes are logarithmic. The height of the slope at intensity I is 34 GB/s times I times 2 operations per multiply-add.

The corner is where the two limits meet: 45.9 trillion multiply-adds per second divided by 34 billion bytes per second = 1,350.

MLP and LSTM are fully connected and recurrent networks: each weight is used only once per example, so their intensity is about the batch size. CNN weights are reused across the image, so CNN intensity is high.

CNN1 is the interesting one. It sits right of the corner but far below the roof, because many of its layers use only part of the grid and it also waits for weights. A roofline gives an upper limit, not a prediction.

You can draw this for any chip from two numbers: peak speed and memory bandwidth.


## 27. For most programs, TPU v1’s grid was waiting

These are the array active percentages from the paper's performance counter table. For the four MLP and LSTM programs the grid worked roughly a tenth of the time.

The averages come from the paper's own what-if model, in which each part of the design is scaled in turn.

Why can a bigger grid be slower? Tiles get larger, so more of each tile is padding, and there are more rows and columns to fill and drain. It is the same effect as in the tiling slide.

TPU v2 used HBM and two 128 by 128 grids instead of one 256 by 256: fewer cells but far better fed.

This is the main design lesson of the deck: balance beats size.


## 28. Lab 3: build the buffer

Both parts must use the given RAM model for storage, so the one-cycle delay is real.


## 29. Check yourself

Answer these on your own before moving on.


## 30. Sources and further reading



