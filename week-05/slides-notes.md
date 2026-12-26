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




## 8. Tiling a layer that does not fit evenly

20 × 12 = 240 useful weights. Six passes of an 8 × 8 grid have room for 384. 240 / 384 = 0.625.

Down a column of tiles the outputs are the same and the inputs differ, so partial sums add up. Across a row the inputs are the same and the outputs differ. Which direction the compiler walks first decides whether it reuses inputs or finishes outputs early.


## 9. Buffer allocation

The general problem is a form of 2-D bin packing. Compilers use greedy heuristics.


## 10. Values that are never alive together can share space

Layer 1 reads the input (4) and writes hidden 1 (8), so 12 KB are in use. Layer 2 reads hidden 1 (8) and writes hidden 2 (4), again 12. Layer 3 needs 4 + 2 = 6.

Hidden 2 can take the space the input used, because the input is dead once layer 1 is done. This is the same idea as register allocation in an ordinary compiler, except the pieces have different sizes.


## 11. Two slots make a pipeline




## 12. Program order is part of the schedule

This single reordering makes a large difference in the lab. It is a small case of instruction scheduling.


## 13. Tokens: how units wait for each other

Week 4 builds the hardware that does this.


## 14. A transformer block as tensor operations

Week 2 builds the unit for the blue boxes and counts their time.


## 15. Where the tokens come from

This is Lab 4’s rule with address ranges instead of names.


## 16. One layer compiled by hand

From week 1, a pass of N rows on an S × S grid takes N + 2S - 2 cycles: 64 + 14 = 78. Loading a tile takes S = 8 cycles.

Overlapped, W1 loads into the spare weight registers while W0 is working, and its rows follow directly behind. Only the last pass has to drain, which gives 8 + 64 + 64 + 14 = 150.

The first multiply writes the sums and the second adds to them. Getting that flag wrong is a classic compiler bug: the results include leftovers from the previous layer.


## 17. Predicting the cycle count

Kaufman and others, A learned performance model for tensor processing units, 2021.


## 18. Kernels and graphs: two levels




## 19. What the compiler cannot do




## 20. Lab 5: write it




## 21. Check yourself

Answer these on your own before moving on.


## 22. Sources and further reading



