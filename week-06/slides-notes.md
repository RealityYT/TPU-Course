# Week 6: Compilers: speaker notes

## 1. Compilers




## 2. This week

Google’s compiler is XLA. Its real pipeline has more stages; these are the ideas.


## 3. The graph

A change of shape means compiling again.


## 4. Fusion

XLA’s fusion is often its biggest single gain. In the lab, "post" fuses rescaling and ReLU.


## 5. Tiling




## 6. Buffer allocation

The general problem is a form of 2-D bin packing. Compilers use greedy heuristics.


## 7. Two slots make a pipeline




## 8. Program order is part of the schedule

This single reordering makes a large difference in the lab. It is a small case of instruction scheduling.


## 9. Tokens: how units wait for each other

Week 5 builds the hardware that does this.


## 10. A transformer block as tensor operations

Week 4 builds the unit for the blue boxes and counts their time.


## 11. Where the tokens come from

This is Lab 5’s rule with address ranges instead of names.


## 12. Predicting the cycle count

Kaufman and others, A learned performance model for tensor processing units, 2021.


## 13. Kernels and graphs: two levels




## 14. What the compiler cannot do




## 15. Lab 6: write it




## 16. Check yourself

Answer these on your own before moving on.


## 17. Sources and further reading



