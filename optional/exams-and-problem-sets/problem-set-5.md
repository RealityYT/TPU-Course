# Problem set 5: The whole system

Covers units 11 to 13. Show your reasoning.

1. **Skipping.** A weight matrix has 95% zeros placed at random. What share of 4 × 4 tiles can be skipped? Of 4 × 1 columns?
2. **All-reduce.** 256 chips in a 16 × 16 torus must each get the sum of 512 MB. Each chip has four links of 100 GB/s in each direction. Give a lower bound on the time.
3. **Latency.** For the same network with 1 µs per hop, for what message size do the delay and bandwidth parts of a single ring all-reduce over all 256 chips become equal at 100 GB/s?
4. **Memory.** A model has 70 billion parameters in bfloat16. How many chips with 64 GB each are needed just to hold it? With training state of 4 times the weights?
5. **Strategy.** With "both" splitting in The splitting a model lab, B = 1,024, d = 4,096 and p = 16, how many bytes does each chip send? How does it compare with "tensor" splitting?
