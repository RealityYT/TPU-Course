# Week 6: Sparsity: speaker notes

## 1. Sparsity

This week is optional. It covers a chapter of the book that TPU v1 did not need, so skipping it costs you nothing in the final project.


## 2. Zeros come from three places

The first two kinds appear in the matrix multiply itself, and most of this week is about them. The third kind is a different problem with the same name, and TPUs handle it with a separate unit.

The split that matters for hardware is when you learn where the zeros are. Weights are known ahead of time. Activations are not.


## 3. ReLU turns negative sums into zeros

ReLU is max(0, x), from week 2. If the sums are spread evenly around zero, about half of them end up as zeros.

Many language models use GELU or SiLU. Those give small negative numbers and not exact zeros, so this kind of sparsity is weaker there.


## 4. Pruning makes zeros on purpose

The paper reports no loss of accuracy on ImageNet at these sizes. Retraining is what makes that possible: cutting the same weights without retraining hurts much sooner.

Most of the weights removed in these two networks were in the large fully connected layers at the end. Networks designed later to be small, such as MobileNet, have less to cut.

The 9 and 13 count weights, not time. The next slides show why the time does not fall by the same factor.


## 5. Two savings: gating and skipping

The input has three useful pairs out of seven. Gating leaves the schedule alone, so it fits a systolic grid without changing anything else. You build it in Lab 6, Part A.

Skipping changes which cycle each value arrives in. In a systolic grid the cells depend on every neighbour being in step, so one cell cannot run ahead. That is the central conflict of this week.


## 6. Why scattered zeros do not help a grid

0.9^4 = 0.656, 0.9^16 = 0.185, 0.9^64 = 0.00118, which is 1 in about 850. 0.99^4 = 0.961, 0.99^16 = 0.851, 0.99^64 = 0.526.

A 256 x 256 tile, the size of TPU v1's grid, has 65,536 cells. Even at 99.9% random zeros, the chance that one is empty is effectively nil.


## 7. Four ways to arrange the same number of zeros

All four pictures keep 32 of the 64 weights. What differs is how much freedom training had in choosing which ones.

The more regular the pattern, the less accuracy survives at the same share of zeros, and the less hardware is needed to use it. Removing whole rows of a weight matrix removes whole inputs, and removing whole columns removes outputs, so the layer just becomes a smaller dense layer.


## 8. Two in every four: a middle way that shipped

Each kept weight carries a 2-bit slot number. 2 x 16 bits of weight plus 2 x 2 bits of slot is 36, against 4 x 16 = 64. For 8-bit weights it is 20 against 32.

The work per group is always exactly two multiplies, so everything stays in step. That is the property scattered sparsity lacks.

The authors report that most networks they tested keep their accuracy after retraining. The gain is close to 2 times for large matrices and smaller for small ones.


## 9. The compiler can move the zeros together

The grid in this picture is 3 x 3, so the 6 x 6 matrix needs 4 tiles. Before reordering each tile holds at least one green square. Afterwards the green squares sit in the top left and bottom right tiles, and the other two can be skipped.

Rows of the weight matrix are the K side: one per input value. Reordering them means fetching the inputs in the new order. Columns are outputs, so reordering them changes the order results are written in.

Finding the best order is a hard problem in general. A greedy method that groups similar rows does well when the zeros have some structure.


## 10. Three ways to write down a sparse row

Bitmask: one bit per element whether it is zero or not, then the nonzero values in order. Hardware can look at many elements at once.

Positions: store the index beside each value. Cheap when almost everything is zero. The compressed sparse row format, common in software, works this way and adds a pointer to the start of each row.

Run lengths: how many zeros to skip before the next value. Compact, but you must read it from the start, so you cannot jump to element 6.


## 11. The best format depends on how sparse you are

Dense is 8 bits always. A bitmask costs 1 bit plus 8 bits for each nonzero: 1 + 8d. A position among 64 needs 6 bits, so each nonzero costs 14: 14d.

The bitmask and the positions cross where 1 + 8d = 14d, so d = 1/6, about 17%.

Check the 10% row: 1 + 0.8 = 1.8 against 1.4.


## 12. Finding the useful pairs: AND the masks

Read the masks left to right as elements 0 to 15. a is set at 1, 2, 4, 7, 13, 14 and w at 0, 1, 4, 6, 11, 13. The AND is set at 1, 4 and 13.

Lowest set bit in one line of hardware: x & -x keeps only that bit. x & (x - 1) clears it. A priority encoder does the same job and is easier to pipeline.


## 13. Finding the value: count the ones before it

The operation is called a prefix sum or population count. For element 4: keep bits 0 to 3 (0, 1, 1, 0) and add: 2.

This is Lab 6, Part C. For 16 elements the counter is small. The size grows with the number of elements examined at once, and so does the delay, so real designs pipeline it.

SparTen (2019) is a published design built around this idea.


## 14. A dot-product unit that skips

This is the block diagram for Lab 6, Part C. In the lab all of it fits in one cycle, because 16 elements is small.

On an FPGA the multiplier is a ready-made DSP block while the rest is built from lookup tables, so the overhead shows up clearly in a synthesis report. Look at it after you finish.


## 15. Uneven rows leave lanes waiting

9 + 4 + 6 + 3 = 22. 22 / 36 = 0.61.

The table is our own small simulation: 2,000 groups of 8 rows, each with 64 weights that are nonzero at random. It takes the average row length divided by the longest row in the group.

Designs fight this with queues between units, so that a fast lane can work ahead, with work stealing, or by pruning so that every row keeps the same number of weights.


## 16. Sharing the work better: longest row first

Dealing in turn: lane 1 gets rows 7 and 6, lane 2 gets 2 and 1, lane 3 gets 3 and 2. Longest first: 7 to lane 1, 6 to lane 2, 3 to lane 3, 2 to lane 3 (it has 3), 2 to lane 3 (it has 5, the least), 1 to lane 2 (it has 6, now the least).

Longest first is not always the best possible plan, but it is never more than a third worse, which is a classic result from scheduling theory.

Lab 6, Part D has a matrix where this step makes a fivefold difference.


## 17. Three chips that took zeros seriously

These figures come from the papers' own comparisons, each against a different baseline, so do not rank the chips by them.

EIE compares with a 2014-era GPU running the network without pruning. SCNN compares with a dense accelerator with a comparable amount of hardware, which is the fairer kind of test for the idea itself.

The lesson from week 1 returns: moving a byte costs more than multiplying it, so the best thing about a zero is not having to fetch it.


## 18. When does skipping pay?

1 / 2.5 = 0.4. The 150% is an example to show how the reasoning goes, not a measurement. In your lab, you can measure it: compare the lookup tables in your sparse unit with those in a plain multiply-accumulate unit.

The model leaves out memory traffic. If the bottleneck is off-chip bandwidth, storing weights compressed can pay even when skipping multiplies does not.


## 19. What TPU v1 did about zeros

TPU v1 went from start to data center in about 15 months. A dense systolic grid is simple to design and to check, and it suits the fully connected and recurrent networks that made up most of Google's work then.

Nothing Google has published describes the grids of later TPUs skipping zeros inside a matrix multiply.


## 20. The other sparsity: looking things up

In matrix form this is a multiply by a matrix that is almost entirely zero, with a few ones per row. Nobody would run it on a grid.

The hard part is that the rows are spread over many chips, so a SparseCore also spends its time gathering rows over the network between chips.


## 21. Coarse sparsity suits a dense grid

This is the same rule as before, seen from the other end: grids like zeros that come in large blocks.

The difficulty moves elsewhere. Different tokens pick different experts, so the work per chip is uneven and tokens must travel between chips.


## 22. Lab 6: skip the zeros

Start with Part A, which is short, and use it to get comfortable with holding a sum right while the multiplier sleeps.

Part C is the main piece. Draw the block diagram from this deck and label every wire with its width before you write any code.


## 23. Check yourself

Answer these on your own before moving on.


## 24. Sources and further reading

The storage table, the lane simulation and the break-even model are ours.

