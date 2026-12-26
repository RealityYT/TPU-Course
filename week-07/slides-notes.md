# Week 7: How TPUs evolved: speaker notes

## 1. How TPUs evolved




## 2. This week




## 3. TPU v1: built to serve




## 4. v2: training changes everything




## 5. Seven years of training chips

bfloat16 rows only; Ironwood also offers FP8 on grids of twice the size.


## 6. Peak speed grew much faster than memory bandwidth

Speeds are bfloat16 except v1, which is int8 only. Ironwood reaches twice its figure in FP8.

2,307 divided by 46 is 50. 7,300 divided by 700 is 10.4. The ratio of the two is about 5. The path was not steady: v5p raised bandwidth faster than speed and closed part of the gap for a while.

On-chip memory grew too: 32 MiB of vector memory in v2 to v4, 128 MiB in v5p and Ironwood. That is one answer to the widening gap.

In 2026 Google split the line: TPU 8t for training and TPU 8i for serving, the latter with 384 MB of on-chip memory and 8,601 GB/s of HBM bandwidth.

Exercise: work out the roofline corner for each row. Peak operations per second divided by bytes per second tells you how much reuse each chip demands.


## 7. What survived




## 8. What changed

The last column is the course’s explanation, in part; read the paper for the authors’ own reasons.


## 9. Generation 8: two chips

These are the vendor’s own figures.


## 10. Lessons that outlast the chips

Compare with Ten Lessons from week 4.


## 11. Where your design stands

The structure is the same; almost every number differs by orders of magnitude.


## 12. Check yourself

Answer these on your own before moving on.


## 13. Sources and further reading



