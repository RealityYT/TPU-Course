# How GPUs work: speaker notes

## 1. How GPUs work

This deck teaches the main ideas of GPU design in the order your course uses them. Each slide makes one point, and these notes explain it. The picture is real: it is the starter lane from Lab C1 after the free chip design tools placed and wired it. By the end you should be able to say why a GPU looks the way it does and which part of it limits a given program.


## 2. A CPU and a GPU spend the same silicon differently

The amber squares are the units that do arithmetic. A CPU guesses branches, reorders instructions and keeps big caches so that one thread rarely waits. A GPU accepts that each thread will wait, and keeps enough other threads ready that the arithmetic units stay busy anyway. The drawing shows the idea and is not to scale. Everything later in this deck follows from this one choice.


## 3. You write one thread and launch thousands

This style is often called SIMT, for single instruction, multiple threads. The program reads like ordinary code for one thread. The loop you would write on a CPU is gone, because the launch replaces it. Because each thread works on its own elements, the hardware is free to run them in any order. That freedom is what lets a GPU keep busy.


## 4. A warp runs one instruction on many threads at once

Fetching and decoding an instruction costs energy and area. Sharing that cost across a warp is the main reason a GPU gets more arithmetic from the same chip. Your lab GPU uses 8 threads per warp. NVIDIA GPUs use 32. AMD calls the same thing a wavefront. Every thread still has its own copy of registers r1, r2 and r3, which is why the same add gives 8 different answers.


## 5. One GPU core has five stages and a memory port

Follow one instruction from left to right. The scheduler looks at the warp table and picks a warp that is ready. The core fetches that warp’s next instruction, reads registers for all 8 threads, and sends the values to the 8 lanes. Loads and stores leave through the memory port, and loaded values come back to the registers. The next slides take these boxes one at a time.


## 6. Extra warps fill the time one warp spends waiting

This is the most important idea in the deck. A CPU attacks the wait by forwarding results early and by guessing. A GPU just does something else useful during the wait. Each single warp runs no faster than before, but the core finishes four times as much work. Check that you can explain the 25% and the 100% without looking. That is the readiness test at the end of the bridge.


## 7. Slow memory decides how many warps you need

The rule is Little’s law: the number of things in flight equals the rate times the wait. To issue 1 instruction per cycle when each waits 8.8 cycles, you need 8.8 warps in flight. The bars come from a small simulation I ran with random instructions. Real memory waits are hundreds of cycles, which is why real GPU cores keep dozens of warps. More warps also need more registers, and the registers slide shows what that costs. This is problem 1.3 in your course.


## 8. A branch turns some lanes off

Threads 0 to 5 take the if side, and only threads 0 and 1 also satisfy q. The warp cannot run B and E at the same time, because it has one instruction at a time. So it runs one side with the other threads switched off, then the other side. Count the slots yourself: multiply each block’s instructions by its active threads and add them up. You should get 96. The total is 24 instructions times 8 lanes. This is problem 2.1.


## 9. A stack remembers which threads still have to run

Each entry holds where to continue and which threads are active, with thread 0 on the left. The amber entry on top is the one running. The inner if adds two more entries in the same way. With 8 threads the stack never needs more than 15 entries, however deeply the code nests, because each split must separate at least one thread. NVIDIA’s Volta gave every thread its own program counter, which fixes a case where a simple stack hangs on a lock. That is problem 2.3 and unit 4.


## 10. Which warp goes next can matter more than how many

The earlier slides said more warps are better. This is the exception. When warps share a cache, each extra warp also takes cache space. If the warps together need more than the cache holds, every access can miss. Schedulers that notice this and hold some warps back are called cache-conscious. The example is chosen to be extreme so the effect is easy to see. This is problem 2.4 and part of Lab G2.


## 11. Registers can take more room than the arithmetic

I ran both designs through a free synthesis tool for the SkyWater 130 nm process. The registers were built from ordinary flip-flops, which is the simplest way and also the largest. In Lab C2 you compare that with a ready-made memory block and decide which to use. This is the price of the trick on the earlier slides: extra warps hide waiting time, and registers are how you pay for them.


## 12. Banks make registers cheaper but cause conflicts

mad means multiply and add: it computes a times b plus c, so it reads three registers. A memory with three read ports is large, because every extra port adds wires to every cell. Splitting the registers into single-port banks avoids that, but two inputs in one bank must take turns. The layout here puts register n in bank n mod 4. You can work out the 1.69 by listing all 64 combinations of banks, which is problem 3.2. You build this in Lab G3.


## 13. Eight loads can cost one memory read or eight

Every row is the same instruction: one load per thread. In the first row, 8 words of 4 bytes fill exactly one 32-byte line. In the second row, everyone wants the same word. In the last row the threads are 64 bytes apart, so no two share a line, and the warp waits for all 8. This is why GPU programmers care so much about how arrays are laid out. Problem 3.3 does the same count for 4 warps.


## 14. A miss should delay one warp, not the whole core

A simple cache stops when it misses. A GPU cache cannot afford that, because dozens of warps depend on it. The miss table lets the cache carry on and also merges repeat requests for a line already on its way. The number of entries follows the same rule as the number of warps. If a miss takes 30 cycles and memory can deliver a line every 2 cycles, you need 30 / 2 = 15 entries to use all the bandwidth. The cycle numbers in the table are an example.


## 15. Memory is faster when requests stay in one row

The two rows of blocks show the same six requests on the same time scale. The word open marks time when no data moves. This policy is called first-ready, first-come first-served, or FR-FCFS. It is one reason GPU memory systems reorder requests so aggressively. The cycle counts are practice numbers from problem 3.4, not from a real memory chip. In Lab G4 you build this queue in front of the memory chip on your Urbana board.


## 16. Every program meets one of two ceilings

This chart is called a roofline. The flat part is your GPU’s peak: 8 lanes at 83.33 MHz, or 667 million operations per second. The slopes are memory bandwidth: 1,333 MB/s for the DDR3 chip on your board and 667 MB/s for the simple on-chip port from Lab G0. Find a program’s operations per byte, go straight up, and the first line you meet is the best speed you can hope for. The chart is an upper bound. Real loops also spend instructions on addresses and branches.


## 17. Matrix units raise the ceiling, then memory limits again

This is how GPUs caught up with chips built only for AI. Small numbers take little area to multiply, so one instruction can do many at once. Your version in Lab G5 packs four 8-bit pairs into each 32-bit register. Look at the port row: one more doubling of the arithmetic could gain at most 1.2 times, because the memory port would be full. A TPU takes the other route and passes data between multipliers so it reads memory far less often. This is problem 5.2.


## 18. A real GPU repeats the core and adds memory

The numbers are far apart, but the parts match. A V100 core has the same warp table, scheduler, register banks and coalescing memory port, only larger and more refined. The chip then adds a network that connects the 80 cores to shared cache and memory. V100 is from 2017. I use it because NVIDIA published more detail about it than about most later chips, and it is the example in your reading list.


## 19. Six more topics turn a core into a product

These topics matter once the core works. Ordering is the one that surprises people most. Suppose one thread writes data and then sets a flag, and another waits for the flag and then reads the data. On a GPU the second thread can see the flag set and still read old data. A fence is an instruction that forces the order. Each topic has its own unit and paper in the course.


## 20. Six limits explain most of a GPU’s design

Read each row as a sentence: this goes wrong, so the design adds this, and it costs that. When you study a new GPU, look for the same six limits and ask what the designers did about each. When you choose a final project, pick the row that hurts your own measurements the most.


## 21. Check yourself before you start building

Answer these on your own before moving on.


## 22. Sources and where to read more

All diagrams in this deck were drawn for it, and the worked examples come from the course’s problem sets. The full reading list, with a paper for each unit, is in the course syllabus.

