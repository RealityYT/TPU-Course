# Week 6: Compilers: speaker notes

## 1. Compilers




## 2. This week

Google’s compiler is XLA. Its real pipeline has more stages; these are the ideas.


## 3. The compiler does what a CPU does in hardware

The compiler for TPUs is called XLA. Its real pipeline: turn the model into a graph called HLO, optimise and fuse operations, schedule them, assign buffers, and emit code. The slide simplifies the names.

Fusion is often the largest win. If a matrix multiply is followed by an addition and a ReLU, running them as one step means the result never makes an extra trip through memory.

Groq's chip takes the idea to the extreme: the compiler knows what every unit does in every cycle, and there are no caches or arbiters at all.

TPU v2 and later run bundles of eight operations in one 322-bit instruction, which the compiler fills.


## 4. The graph

A change of shape means compiling again.


## 5. Fusion

XLA’s fusion is often its biggest single gain. In the lab, "post" fuses rescaling and ReLU.


## 6. Fusion removes trips through memory

Count the trips before: write, read, write, read, write, which is five. After fusion only the final write is left.

On TPU v1 this matches the hardware: the accumulators feed the activation unit directly. The compiler’s job is to notice when a chain of operations in the graph fits that path.


## 7. Tiling




## 8. Same arithmetic, different order: 16 weight loads or 4

The number of other accesses between two uses of the same value is called the reuse distance. It is 4 for the weights in the first order and 1 in the second. A value can be reused only if the store is big enough to hold it that long.

The first order keeps the output in place (output-stationary). The second keeps the weight in place (weight-stationary), like the grid in TPU v1.

Count the sums: in the first order each output is finished before the next begins, so there are 4 to store. In the second, all four outputs are open at once, so with room for only one sum it is written 16 times. A real chip avoids this with accumulators that have room for many sums.


## 9. A mapping answers three questions

The book's words for the three steps are dataflow, tile sizes and binding. The set of all legal answers is the map space.

On a CPU, the cache size affects speed but not correctness. Here the sizes of the buffers are part of the rules, more like the number of registers in a CPU.

The optional mapping unit builds a small mapper that tries every plan for one layer.


## 10. Tiling a layer that does not fit evenly

20 × 12 = 240 useful weights. Six passes of an 8 × 8 grid have room for 384. 240 / 384 = 0.625.

Down a column of tiles the outputs are the same and the inputs differ, so partial sums add up. Across a row the inputs are the same and the outputs differ. Which direction the compiler walks first decides whether it reuses inputs or finishes outputs early.


## 11. Buffer allocation

The general problem is a form of 2-D bin packing. Compilers use greedy heuristics.


## 12. Values that are never alive together can share space

Layer 1 reads the input (4) and writes hidden 1 (8), so 12 KB are in use. Layer 2 reads hidden 1 (8) and writes hidden 2 (4), again 12. Layer 3 needs 4 + 2 = 6.

Hidden 2 can take the space the input used, because the input is dead once layer 1 is done. This is the same idea as register allocation in an ordinary compiler, except the pieces have different sizes.


## 13. Two slots make a pipeline




## 14. Program order is part of the schedule

This single reordering makes a large difference in the lab. It is a small case of instruction scheduling.


## 15. Tokens: how units wait for each other

Week 4 builds the hardware that does this.


## 16. A transformer block as tensor operations

Week 2 builds the unit for the blue boxes and counts their time.


## 17. Where the tokens come from

This is Lab 4’s rule with address ranges instead of names.


## 18. One layer compiled by hand

From week 1, a pass of N rows on an S × S grid takes N + 2S - 2 cycles: 64 + 14 = 78. Loading a tile takes S = 8 cycles.

Overlapped, W1 loads into the spare weight registers while W0 is working, and its rows follow directly behind. Only the last pass has to drain, which gives 8 + 64 + 64 + 14 = 150.

The first multiply writes the sums and the second adds to them. Getting that flag wrong is a classic compiler bug: the results include leftovers from the previous layer.


## 19. Predicting the cycle count

Kaufman and others, A learned performance model for tensor processing units, 2021.


## 20. Kernels and graphs: two levels




## 21. What the compiler cannot do




## 22. Lab 5: write it




## 23. Check yourself

Answer these on your own before moving on.


## 24. Sources and further reading



