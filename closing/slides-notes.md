# Week 7: How TPUs evolved: speaker notes

## 1. How TPUs evolved




## 2. What this lecture asks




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


## 7. The grids, drawn to scale

Cells per chip: v1 has one grid of 256 × 256. v2 went down to two of 128 × 128, because its cells do bfloat16 and because smaller grids waste less on layers that do not fill them. The later chips added more grids, and Ironwood returned to the large size.

A cell is not the same thing in each generation: v1’s is int8 only. The figure compares the number of cells, not their speed. Clock rates rose too.


## 8. Speed pulled away from memory

The figures are the table from the previous slides divided by the TPU v2 row: 2,307 / 46 = 50 and 7,300 / 700 = 10.4.

The path was not steady. From v4 to v5p its bandwidth grew 2.3 times and its speed 1.7 times, so the gap narrowed for one generation.

The answer is the one from week 1: use each fetched byte more often. That is why larger on-chip memories and compilers that plan reuse matter more with every generation.


## 9. What survived




## 10. Large models need many chips, joined in a torus

The pattern repeats at a larger scale: chips, like cells, mostly talk to their neighbours, because short links are cheap.

In a ring all-reduce over p chips, the data is cut into p pieces. Each chip sends about 2(p − 1)/p times the data size in total, so the time hardly grows with p for large messages. The course derives this in the unit on scaling out.

TPU v4 connects its blocks with optical switches made of tiny mirrors. The system can route around broken machines and change the torus shape per job. The paper puts these switches below 5% of system cost.

Google's 2026 inference chip, TPU 8i, moves away from the torus to a network with fewer hops, because serving large models needs quick exchanges between all chips.


## 11. What changed

The last column is the course’s explanation, in part; read the paper for the authors’ own reasons.


## 12. Generation 8: two chips

These are the vendor’s own figures.


## 13. Lessons that outlast the chips

Compare with the Ten Lessons paper, linked at the end.


## 14. Where your design stands

The structure is the same; almost every number differs by orders of magnitude.


## 15. Check yourself

Answer these on your own before moving on.


## 16. Sources and further reading



