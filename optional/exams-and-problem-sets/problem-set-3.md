# Problem set 3: Memory

Covers units 5 to 7. Show your reasoning.

1. **Loop order.** N = K = M = 2048, all tiles 512. Find the bytes moved for orders `n,k,m` and `n,m,k`. C has 4 bytes per element.
2. **Banks.** 8 requesters each ask for a random one of 16 banks. How many are served per cycle on average? How many banks are needed to serve 7.5?
3. **Little's law.** A memory delivers 16 GB/s with a delay of 500 ns. How many 64-byte requests must be in flight to use all of it?
4. **Prefetch.** A grid consumes one 8-byte row every cycle at 700 MHz. Memory delay is 200 ns and bandwidth 8 GB/s. How far ahead, in bytes, must fetching start so the grid never waits? What if bandwidth is 4 GB/s?
5. **Double buffering.** A pass produces 256 sums of 4 bytes in 320 cycles. The drain port is 2 bytes wide. Is one spare half of the accumulators enough for back-to-back passes?
