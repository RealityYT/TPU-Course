# Problem sets and practice exam

Work these by hand and show your reasoning. “Your GPU” means 8 lanes, 4 warps of 8 threads, and an 83.33 MHz clock. All latencies and energies are made up for practice unless a source is named.

## Problem set 1: Limits and models (units 1 and 2)

**1.1 Roofline.** Each lane does one operation per cycle. Memory is either the on-chip port (8 bytes per cycle) or DDR3 (1,333 MB/s).

1. Find the peak speed, and the operations per byte needed to reach it with each memory.
2. Predict the speed of 32-bit vector add, `c = a + b`, with each memory.
3. Predict the matrix multiply on 8-bit inputs, counting a multiply and an add as two operations. Do it first with one byte of A and one of B read per lane, then with A shared by all 8 lanes.

**1.2 Requests in flight.** A [V100](https://www.ece.lsu.edu/gp/refs/volta-architecture-whitepaper.pdf) has 900 GB/s of memory bandwidth and 80 processors. Assume a 400 ns memory latency and 128-byte lines. How many line requests must be outstanding to use all the bandwidth, in total and per processor?

**1.3 How many warps?** A program is 30% loads (result ready after 20 cycles) and 70% other instructions (4 cycles). Each instruction needs the one before it.

1. How many warps would keep the issue stage full, on average? What do you get with 4?
2. Now each load also holds the memory port for 4 cycles. What is the ceiling, however many warps you add?
3. Simulate both cases with random instructions. Explain why the results fall short of the formulas.

**1.4 Is the model any good?** Your Verilog takes 1,000, 2,000, 4,000, 8,000 and 16,000 cycles on five programs. Your model says 1,300, 2,600, 5,200, 10,400 and 20,800. Find the average error and the correlation. When could you still trust this model, and when not?

## Problem set 2: Branches and scheduling (units 3 to 5)

**2.1 Nested branch.** Eight threads run the code below. Threads 0 to 5 satisfy `p`, and threads 0 and 1 also satisfy `q`. Block sizes are in instructions. Write each step’s active mask, then find the share of lane slots doing useful work.

```
A            (2)
if (p) {
    B        (4)
    if (q)
        C    (6)
    D        (2)
} else
    E        (8)
F            (2)
```

**2.2 Stack depth.** Each split turns the top entry into a rejoin entry and pushes one entry for each side. How deep can the stack get with 8 threads, however deeply the code nests?

**2.3 A lock that never opens.** Threads in one warp each spin on a lock with an atomic compare-and-swap. One thread gets it. Explain why the program can hang on a GPU with a branch stack. Then explain how [Volta’s per-thread program counters](https://www.ece.lsu.edu/gp/refs/volta-architecture-whitepaper.pdf) and the [YIELD instruction](https://arxiv.org/pdf/2407.02944) help.

**2.4 Scheduling and the cache.** Four warps each loop 10 times over their own 8 cache lines. The cache holds 16 lines and evicts the least recently used. Accesses happen one at a time: a hit takes 1 cycle and a miss takes 20. Compare round robin over all 4 warps with running 2 warps to completion, then the other 2.

## Problem set 3: Registers, caches and DRAM (units 6 to 8)

**3.1 Register bandwidth.** Find the size of your GPU’s register file in bits. Then find the read bandwidth one V100 processor needs to issue one 32-thread `a × b + c` every cycle at 1.53 GHz.

**3.2 Bank conflicts.** Registers sit in 4 banks with one read port each. An instruction reads 3 registers from random banks. How many cycles does the read take on average? Give an instruction that always takes the maximum when bank = register number mod 4.

**3.3 Misses.** Four warps each load one 32-bit word per thread, so 32 threads in all. Lines are 32 bytes, DDR3 delivers 16 bytes per cycle, and the cache starts empty. For each pattern, find the lines fetched, the DDR3 cycles, and the miss-tracking entries needed to avoid a stall:

1. Thread *t* loads `a[t]`.
2. Every thread loads `b[0]`.
3. Thread *t* loads `a[16 × t]`.

**3.4 Request order.** Six requests to one DRAM bank arrive in the order row 1, 2, 1, 2, 1, 2. Each needs 8 cycles to transfer. Switching rows adds 6 cycles, and a different row is open at the start. Compare arrival order with open-row-first. What could go wrong with the faster policy?

## Problem set 4: Ordering, translation and compilers (units 9 to 11)

**4.1 Message passing.** Thread 0 writes `x = 1`, then `flag = 1`. Thread 1 reads `flag`, then reads `x`. Both start at 0. List every possible result if memory keeps program order. Which extra result can appear on a GPU that doesn’t, and where must the fences go?

**4.2 Leases.** In [time-based coherence](https://people.ece.ubc.ca/aamodt/papers/isingh.hpca2013.pdf), an L1 copy expires at a set time. A copy of `x` is valid until cycle 100. Another core writes `x` at cycle 40 and reaches a fence at cycle 45. When do the write and the fence finish under TC-Strong and under TC-Weak? Ignore network delay.

**4.3 TLB reach.** How much memory does a 64-entry TLB cover with 4 KB, 64 KB and 2 MB pages? Then 32 threads miss on 32 different pages, each walk needs 4 memory reads of 100 cycles, and one walker handles them one at a time. How long does that take? What if a cache already holds the top three levels?

**4.4 Wait counts.** Every instruction takes 4 cycles. The compiler attaches a wait count: how many cycles before this warp may issue its next instruction. Write the counts for this order. Then reorder the code to finish sooner, and write the new counts.

```
a: r1 = r0 + 1
b: r2 = r1 + 1
c: r3 = r0 + 2
d: r4 = r3 + 1
e: r5 = r2 * r4
```

## Problem set 5: The whole chip (units 12 to 15)

**5.1 Feeding a matrix unit.** V100 has 640 tensor cores, each doing 64 multiply-adds per cycle at 1.53 GHz. Find the peak speed in TFLOPS, and the operations per byte needed to sustain it from 900 GB/s of memory. For an n × n multiply on 16-bit numbers, reading A and B once and writing C once, how large must n be?

**5.2 Your dot product.** The basic inner loop has 7 instructions per multiply-add per thread. The dot-product loop has 6 instructions (two word loads, dot product, two address updates, branch) and does 4 multiply-adds. B is stored transposed, so each thread reads its own word of B.

1. Find the instructions issued for the full 64 × 64 job in both cases.
2. The on-chip port moves 8 bytes per cycle. How many port cycles does one pass of each loop need, per warp? Which resource limits each version?

**5.3 Chiplets.** A GPU is split into 4 modules, each with 768 GB/s of its own memory, joined in a ring. Every module uses its full memory bandwidth.

1. If pages are placed at random, what share of traffic is remote, and how much data flows on each one-way link? Opposite modules are two hops apart, and that traffic splits evenly between both directions.
2. What does each link carry if better placement makes 80% of traffic local?

**5.4 Register energy.** One `a × b + c` costs 1.5 pJ for arithmetic and 1.0 pJ for each of 4 register accesses. Add a small cache in front of the registers that costs 0.1 pJ per access. It serves 60% of reads, every result is written to it, and half of the results never need the main register file. What is the new energy per instruction?

**5.5 Pixel blocks.** GPUs shade pixels in 2 × 2 blocks. A triangle covers the pixels of a 4 × 4 tile where x + y ≤ 3, with x and y from 0 to 3. How many blocks run, and what share of lanes does useful work?

**5.6 Reading a chip report.** The starter lane was laid out with a 10 ns clock. The report showed 3.96 ns to spare for typical chips and a 1.53 ns shortfall for slow, hot, low-voltage chips. What clock speed does each case allow? Which would you promise a customer?

## Practice final exam

Three hours, one page of notes, 100 points. Your real exam will use different questions.

1. **Uneven loops (20 points).** The 8 threads of a warp run a 5-instruction loop body 1, 2, 3, 4, 5, 6, 7 and 8 times. Find the instructions issued and the share of useful lane slots. Now you have 4 such warps and may regroup all 32 threads. What is the best you can do?
2. **Sizing warps (20 points).** One in 4 instructions is a load that takes 40 cycles. The rest take 4. Every instruction needs the one before it. How many warps keep a core full? What does a core with 8 warps achieve, and how many register bits would the missing warps cost, at 16 registers of 32 bits per thread?
3. **Miss tracking (20 points).** A miss takes 30 cycles, and memory can deliver one 32-byte line every 2 cycles. How many miss-tracking entries are needed for full bandwidth? What share do you get with 4?
4. **Stale flag (20 points).** Core 0 spins on a flag that sits in its own L1 cache. Core 1 sets the flag in shared memory. There is no hardware coherence. Explain what goes wrong, give two fixes, and state the cost of each.
5. **Choose one change (20 points).** A core issues in 40% of cycles. It waits for data in 45%, on register bank conflicts in 10% and on branches in 5%. The memory port is busy 95% of the time. You can afford one: twice the warps, a larger cache, or more register banks. Defend your choice, and bound the gain from more banks.
