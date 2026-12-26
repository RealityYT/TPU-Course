# GPU Architecture and Design

Slides: [How GPUs work](concepts-slides.pdf) and [Build your first GPU](lab-slides.pdf). Starter files for Lab C1: [starter/](starter/). [Problem sets](problem-sets.md).

This is a graduate-level course in how GPUs are designed, from the architecture down to the chip layout. You can start today with your Urbana board and some Verilog. You don’t need to build a CPU first. You finish with your own GPU, one original improvement to it, and measurements that show whether the improvement worked.

## What you build

Lab G0 gives you a small working GPU. Labs G1 to G5 then improve it one stage at a time, until it has the same main parts as a commercial GPU at a much smaller scale. Labs C1 to C3 take parts of it from Verilog to a chip layout.

## How the course works

The course is a two-week bridge plus 15 units. Expect about 270 hours, which is around 9 months at 7 hours a week. The first six units are a natural stopping point: by then you have a working, measured GPU core.

| Part | Hours (my estimate) |
| --- | --- |
| Bridge: the CPU ideas you need, then a first GPU (Lab G0) | 32 |
| Readings and notes, 15 units | 45 |
| Chip design lectures | 12 |
| Labs G1 to G5, the GPU | 76 |
| Labs C1 to C3, Verilog to chip layout | 24 |
| Problem sets, exams and paper reproduction | 39 |
| Final project | 40 |

**Each unit follows the same routine:**

1. Read the paper and write one page: the problem, the idea, the evidence, and one thing you doubt.
2. Work the matching problems by hand.
3. Predict what the change will do to your GPU, then build or simulate it and compare.

### Tools

| Tool | Use it for | What it needs |
| --- | --- | --- |
| Vivado and your [Urbana board](https://www.amd.com/en/corporate/university-program/aup-boards/realdigital-urbana-board.html) | Running your GPU on real hardware | The Vivado you already used. From version 2026.1, AMD’s [free tier is Windows-only](https://www.tomshardware.com/software/linux/amd-leaves-linux-fpga-users-in-the-lurch-with-controversial-vivado-licensing-update-new-tier-model-restricts-future-free-versions-to-windows), so stay on an earlier version if you use Linux. |
| [LibreLane](https://librelane.readthedocs.io/en/stable/) | Turning Verilog into a chip layout, free, with the open SkyWater 130 nm process | Linux, or Windows with WSL 2. At least 8 GB of memory. |
| [Verilator](https://github.com/verilator/verilator) | Long simulations of your own Verilog | Linux or WSL |
| [Vortex](https://github.com/vortexgpgpu/vortex) | Studying a complete open-source GPU. It has [13 hands-on assignments](https://github.com/vortexgpgpu/vortex_tutorials/blob/main/Exercises/README.md), and this course uses six. | Linux. It doesn’t list your board as supported, so run it in simulation. |
| [Accel-Sim](https://github.com/accel-sim/accel-sim-framework) | Testing ideas on a model of NVIDIA’s H100 and H200 | Linux. You can download recorded AI workloads, so no NVIDIA GPU is needed. |

The textbook is [General-Purpose Graphics Processor Architectures](https://link.springer.com/book/10.1007/978-3-031-01759-9) by Aamodt, Fung and Rogers. The ASU library lists the full text online, so you don’t need to buy it.

## Start here: the bridge

The bridge replaces the CPU course. A GPU core is a simple pipeline copied across lanes, so you only need the pipeline idea, not a finished CPU.

### The four CPU ideas this course uses

| Idea | What to know | Where the GPU uses it |
| --- | --- | --- |
| Pipeline | An instruction moves through fetch, decode, execute and write back, one step per clock. Several instructions overlap. | Every GPU core |
| Hazard | An instruction can’t use a result that isn’t ready yet. A CPU waits or forwards the value. | A GPU runs a different warp instead of waiting |
| Load and store | Only these instructions touch memory, and they take much longer than an add. | Long waits are why GPUs keep many warps |
| Branch | The next instruction depends on a test, so the fetch may be wrong. | Threads in one warp can disagree, which needs a branch stack |

A **warp** is a group of threads that run the same instruction together. A **lane** is the hardware that does the arithmetic for one of those threads.

**Watch, about 6 hours:** ETH Zurich on [pipelining](https://www.youtube.com/watch?v=x64SoeZ5O4M), [SIMD](https://www.youtube.com/watch?v=77DqS3jWOtk) and [GPU architectures](https://www.youtube.com/watch?v=aE0onltJlOo). 

**You are ready when** you can explain why 4 warps keep a 4-cycle pipeline full while 1 warp keeps it only 25% busy.

## Schedule

Plan on about two weeks per unit at 7 hours a week. “Book” means the textbook above.

### Part A: the core

| Unit | Question it answers | Read | Do |
| --- | --- | --- | --- |
| 0. Bridge | What is the smallest thing that counts as a GPU? | The section above | Labs C1 and G0 |
| 1. Limits | What stops a GPU from reaching its peak speed? | Book ch. 1 and 2; [Roofline](https://www2.eecs.berkeley.edu/Pubs/TechRpts/2008/EECS-2008-134.pdf) | Start Lab G1 |
| 2. Modeling | How do you predict a chip before building it, and know the prediction is good? | [Accel-Sim](https://engineering.purdue.edu/tgrogers/papers/khairy.isca2020.pdf) | Finish G1; Problem set 1 |
| 3. Branch divergence | What happens when threads in a warp disagree? | Book 3.1 to 3.3; [Dynamic Warp Formation](https://people.ece.ubc.ca/aamodt/papers/wwlfung.micro2007.pdf) | Start Lab G2 |
| 4. Divergence in real chips | How did NVIDIA move beyond a simple stack, and why? | [Control Flow Management in Modern GPUs](https://arxiv.org/pdf/2407.02944) | Vortex assignment 7 |
| 5. Warp scheduling | Which warp should go next, and why does it change cache behavior? | [Two-Level Warp Scheduling](https://www.cse.iitk.ac.in/users/cs623/2026Autumn/lec623/part1/two-level-scheduling.pdf); [Cache-Conscious Scheduling](https://people.ece.ubc.ca/~aamodt/papers/tgrogers.micro2012.pdf) | Finish G2; Vortex assignment 5; Problem set 2 |
| 6. Register files | How do you feed three operands to every lane without a huge, power-hungry memory? | Book 3.4 to 3.6; [Register file caching](https://research.nvidia.com/sites/default/files/pubs/2011-06_Energy-efficient-Mechanisms-for/2011_06_NVIDIA_ISCA.pdf); [Analyzing Modern NVIDIA GPU Cores](https://arxiv.org/pdf/2503.20481) | Labs G3 and C2 |

### Part B: memory

| Unit | Question it answers | Read | Do |
| --- | --- | --- | --- |
| 7. Caches | How can a cache keep working with dozens of misses outstanding? | Book ch. 4; [Analyzing CUDA Workloads](https://www.academia.edu/259135/Analyzing_CUDA_workloads_using_a_detailed_GPU_simulator) | Start Lab G4 |
| 8. DRAM | Why does the order of requests change memory bandwidth? | Memory Access Scheduling: [authors’ look back](https://bpb-us-w2.wpmucdn.com/sites.coecis.cornell.edu/dist/7/587/files/2023/06/Rixner_2000_Memory.pdf), then the [2000 paper](https://academicweb.nd.edu/~zxu2/acms60212-40212/mem-access-schedu.pdf) | Finish G4; Problem set 3; **Midterm** |
| 9. Ordering and coherence | When does one thread see another thread’s write? | [GPU Concurrency](https://johnwickerson.github.io/papers/gpuconcurrency.pdf); [Cache Coherence for GPUs](https://people.ece.ubc.ca/aamodt/papers/isingh.hpca2013.pdf) | Write three ordering tests and run them on a two-core version of your cycle model |
| 10. Address translation | How do hundreds of lanes share virtual memory? | [Address Translation for 100s of GPU Lanes](https://research.cs.wisc.edu/multifacet/papers/hpca14_gpummu_appendix.pdf) | Add a TLB to your cycle model only |

### Part C: the whole system

| Unit | Question it answers | Read | Do |
| --- | --- | --- | --- |
| 11. Compilers | Which jobs can software take over from hardware? | [gpucc](https://research.google/pubs/gpucc-an-open-source-gpgpu-compiler/); reread the control bits in Modern NVIDIA GPU Cores | Start Lab G5; Problem set 4 |
| 12. Matrix units | How do you add AI speed without building a TPU? | [Volta whitepaper](https://www.ece.lsu.edu/gp/refs/volta-architecture-whitepaper.pdf); [FlashAttention-3](https://arxiv.org/pdf/2407.08608) | Finish G5; Vortex assignment 3 |
| 13. Many GPUs | What happens when one chip isn’t enough? | [MCM-GPU](https://research.nvidia.com/sites/default/files/publications/ISCA_2017_MCMGPU.pdf); [GPU interconnects](https://arxiv.org/pdf/1903.04611) | Paper reproduction |
| 14. Graphics | What is the rest of the chip for? | [A Trip Through the Graphics Pipeline](https://encelo.github.io/trip_through_graphics_pipeline_2011.html), condensed version | Vortex assignment 11, on ray tracing |
| 15. Power and area | What does each feature cost on a real chip? | [AccelWattch](https://paragon.cs.northwestern.edu/papers/2021-MICRO-AccelWattch-Kandiah.pdf) | Lab C3; Problem set 5; **Final exam** |

The final project starts at unit 11 and ends with the defense after unit 15.

### How this compares with university courses

The reading list overlaps most with Penn’s graduate course. This course adds hardware building and chip layout.

| Course | What it grades |
| --- | --- |
| [Penn CIS 6010](https://cis.upenn.edu/~devietti/classes/cis6010-fall2024/index.html), fall 2024 | Project 50%, participation 30%, assignments 20%. Uses the same textbook, then 14 papers. |
| [Georgia Tech CS 7295](https://syllabus.gatech.edu/sites/default/files/2026-08/cs7295-gpu-fall2026.pdf), fall 2026 | Five software projects 80%, quizzes 10%, final exam 10%. One project builds a warp scheduler inside a simulator. |
| This course | Labs 30%, final project 30%, exams 20%, problem sets 10%, paper notes and reproduction 10% |

## GPU labs

For every lab, hand in the code, a one-page prediction written beforehand, the measurements, and an explanation of any gap over 10%. The hours and the fit on your board are estimates, because I haven’t built the full designs.

### Lab G0: Your first GPU (bridge, 24 hours)

Build a GPU with 8 lanes and 4 warps that multiplies two 64 × 64 matrices.

1. Run the test for the starter lane, then read its Verilog until you can explain every line.
2. Give each lane 16 registers of 32 bits for each of the 4 warps. Store them in block RAM.
3. Build one shared fetch and decode stage, with a separate program counter for each warp.
4. Support 15 instructions: the starter lane’s 8 operations, add-immediate, byte load, word load, word store, branch-if-not-equal, read-my-thread-number, and stop.
5. Give turns to ready warps in order. Let each warp have only one instruction in progress, so you need no hazard logic.
6. Build a 64-bit memory port that serves all 8 lanes in one read when they want the same word or 8 neighboring bytes.
7. Add a mask of active lanes and a two-level stack for branches.
8. Run it on the Urbana and send the result to your laptop over USB.

**Done when:** the result matches Python’s, and 4 warps finish at least 3 times faster than 1 warp.

### The six test programs

From Lab G1 on, measure every lab on the same six programs. Each one stresses a different part of the GPU.

| Program | What it stresses |
| --- | --- |
| Matrix multiply, 64 × 64 | Arithmetic and merged reads |
| Vector add | Memory bandwidth |
| Threshold count | Simple branches |
| 5-point stencil, 64 × 64 | Nearby reads and reuse |
| Sparse matrix times vector | Scattered reads and uneven loops |
| Mandelbrot, fixed point | Loops that end at different times per thread |

### Lab G1: A cycle model of your GPU (units 1 and 2, 12 hours)

Real GPU teams test ideas in a software model first, because changing hardware is slow.

1. Write a Python or C++ model of your GPU that counts cycles: warps, issue, latency and the memory port.
2. Add matching counters to the Verilog: instructions issued, active lanes, and stall cycles split by cause.
3. Move the Verilog into Verilator so all six programs run from one command.
4. Do Vortex assignment 6, which teaches you to find a hardware bug by comparing it with a model.

**Done when:** both versions give identical results on all six programs, and the model’s cycle count is within 5% of the Verilog on each.

### Lab G2: Nested branches and warp scheduling (units 3 to 5, 16 hours)

1. Replace the two-level branch stack with one deep enough for any nesting. Problem 2.2 tells you how deep that is.
2. Have your assembler find each branch’s rejoin point: the first instruction that every path must reach.
3. Add a scoreboard, so a warp can issue again before its last result returns.
4. Build two schedulers, round robin and greedy-then-oldest, and choose between them with a parameter.

**Done when:** sparse multiply and Mandelbrot give correct answers, the active-lane counter matches your hand trace, and you can explain which scheduler wins on each program.

### Lab G3: Banked registers (unit 6, 12 hours)

Reading three operands at once from one memory needs three read ports, which are expensive. GPUs split the registers into banks with one port each, then deal with the conflicts.

1. Add a three-input instruction, `mad`, which computes a × b + c.
2. Split the register file into 4 banks with one read port each.
3. Add operand collectors, small buffers that gather an instruction’s inputs over several cycles.
4. Try two layouts: bank = register number mod 4, and bank = (register + warp) mod 4.
5. Count conflict cycles. Then use Vortex assignment 1 to see how a full GPU assigns blame for stalls.

**Done when:** results are still correct, conflict cycles are within 10% of your model, and you can show which layout helps and why.

### Lab G4: Cache and DDR3 (units 7 and 8, 20 hours)

Until now your GPU used fast on-chip memory. This lab moves the data to the Urbana’s 128 MB DDR3 chip. [MIT’s digital lab](https://fpga.mit.edu/6205/F25/assignments/week06/hd_camera) uses this board with an open-source controller called UberDDR3, which moves 128 bits per cycle at 83.33 MHz. That is at most 1,333 MB/s. Eight lanes at the same clock can ask for 2,667 MB/s, so memory becomes the limit.

1. Build a 4 KB cache with 32-byte lines.
2. Add miss-tracking entries (MSHRs), so the cache keeps serving other warps and merges repeat misses to the same line.
3. Write a simple DRAM timing model for simulation, and connect the cache to it.
4. Add a request queue that serves the already-open row first, with an age limit so nothing waits forever.
5. Replace the model with UberDDR3 and run on the board. Stretch goal: show the Mandelbrot picture over HDMI.

**Done when:** in simulation, open-row-first beats arrival order on requests that alternate between two rows, and all six programs run from DDR3 on the board.

### Lab G5: Compiler and dot product (units 11 and 12, 16 hours)

1. Write a small compiler back end that takes a list of simple operations, assigns registers and orders instructions.
2. Have it write a wait count into each instruction, as NVIDIA’s compiler does. Then turn off the scoreboard for fixed-latency instructions.
3. Add an instruction that multiplies four pairs of 8-bit numbers and adds them up.
4. Rewrite the matrix multiply to use it, and compare with Vortex assignment 3, which adds the same kind of instruction.

**Done when:** programs stay correct without the scoreboard, and the inner loop of the matrix multiply drops from 229,376 issued instructions to about 49,152. Problem 5.2 shows where those numbers come from.

### Fitting your board

The Urbana’s [Spartan-7 XC7S50](https://www.amd.com/en/products/adaptive-socs-and-fpgas/fpga/spartan-7.html) has 120 multiplier blocks and 2,700 Kbit of block memory. All 4 warps’ registers need only 16 Kbit, so logic is the likelier limit. If a design doesn’t fit, use 4 lanes on the board and keep 8 in simulation.

### Paper reproduction (unit 13, 9 hours)

Pick one figure from a paper on the schedule and test its main claim in Accel-Sim or in Vortex’s simulator. Check the direction and rough size of the effect, not the exact numbers. Write two pages: what they claimed, what you ran, what you got, and why it differs.

## Chip labs: from Verilog to layout

These labs answer how code becomes physical transistors and wires. An FPGA and a chip start from the same Verilog, but an FPGA configures logic that already exists, while a chip flow places new cells and draws the metal between them.

### What the flow does

1. **Synthesis** turns Verilog into a list of standard cells, such as NAND gates and flip-flops, chosen from the process’s library.
2. **Floorplanning** sets the chip’s size, the pin positions and the power grid.
3. **Placement** puts every cell in a row, keeping connected cells close together.
4. **Clock tree** adds buffers so the clock reaches all flip-flops at nearly the same time.
5. **Routing** draws the metal wires on several layers.
6. **Timing check** adds up the delay of every path, for slow, typical and fast chips.
7. **DRC and LVS** confirm that the shapes can be manufactured and that the layout matches the circuit. The final drawing is a GDS file, which is what a factory receives.

**Learn from:** [Digital VLSI Design](https://www.eng.biu.ac.il/temanad/digital-vlsi-design/) by Adam Teman at Bar-Ilan University, with slides and videos in this same order. For how transistors make gates, use the [CMOS VLSI Design lecture slides](https://pages.hmc.edu/harris/cmosvlsi/4e/lect/index.html) by Weste and Harris.

### Lab C1: Your first layout (bridge, 4 hours)

You take one finished lane through the whole flow before you design anything, so you know where all your later Verilog is going.

1. Install LibreLane from its [Windows](https://librelane.readthedocs.io/en/latest/installation/appimage_installation/installation_win.html) or [Linux](https://librelane.readthedocs.io/en/latest/installation/appimage_installation/installation_linux.html) guide.
2. Follow the README in the starter files, then open the finished layout.
3. Find the slowest path in the timing report, and name the Verilog line it comes from.
4. Delete the two slow-chip settings that the README names, then run it again. Explain which check fails, and why a slower clock alone doesn’t fix it.

**Done when:** you can say what each of the seven steps added, using your own files.

I ran this lab with the starter lane to check that it works. With a 10 ns clock and the tool’s default settings:

| Result | Value |
| --- | --- |
| Logic cell area after synthesis | 10,380 µm² |
| Finished block | 155 × 166 µm |
| Wire length | 43 mm |
| DRC and LVS errors | 0 |
| Time to spare, typical chip | 3.96 ns |
| Time to spare, slow and hot chip | −1.53 ns, so 10 ns fails |

A slower clock alone didn’t fix it: 12, 14 and 16 ns also failed, each by about 1.4 to 1.6 ns. By default the tools only improve timing for a typical chip. The starter settings use 16 ns and tell the tools to design for slow chips. That version passes with 0.59 ns to spare.

The slides [Build your first GPU](lab-slides.pdf) walk through this lab and Lab G0. For the ideas behind them, see [How GPUs work](concepts-slides.pdf).

### Lab C2: Why registers dominate (unit 6, 8 hours)

1. Write one lane’s registers for all 4 warps: 64 words of 32 bits with two reads and one write.
2. Synthesize it and compare its area with the lane’s arithmetic.
3. Compare it with a ready-made SRAM block from the same process, per bit and in total.
4. Take the version you prefer through layout.

**Done when:** you can explain when an SRAM block beats flip-flops, with numbers.

Expect a surprise. In my trial synthesis, these registers took 97,500 µm², about 9 times the area of the arithmetic they feed. That is why GPU papers spend so much effort on register files.

### Lab C3: Lay out your GPU (unit 15, 12 hours)

1. Take a 2-lane version of your finished core through the flow, with SRAM blocks if C2 favors them.
2. Find the slowest path and fix it once in Verilog. Report the clock before and after.
3. Estimate power from the activity in a real program, split into registers, arithmetic, control and clock.
4. Run one test program on the final gate-level circuit.

**Done when:** DRC and LVS are clean, the gate-level run matches your Verilog, and you have a table of area and power by part.

**Optional: have a real chip made.** [Tiny Tapeout](https://tinytapeout.com/chips/) puts many small designs on one shared chip. The run open now closes on March 8, 2027, with chips expected to ship in August 2027. Later runs are planned through 2027. A single small lane is a realistic first entry, but not the whole GPU. Check the current price and size limits first.

## Final project

Take your finished GPU, make one original improvement, and find out whether it worked. A well-measured “no” earns full marks. An improvement with no fair baseline does not.

### Rules

- Freeze a baseline before you start, and change one thing only.
- Write the claim first, as a number: “this cuts cycles on sparse multiply by at least 15% and adds under 5% logic.”
- Run all six programs and report every result, including the ones that got worse.
- Report cycles, highest clock speed, and FPGA logic and memory used. Add chip area from LibreLane for the part you changed. Faster in cycles but slower in clock may be no gain.
- Search for earlier work and say how yours differs. “Original” here means you didn’t copy the idea from one paper. It doesn’t have to be new to the world.

### Starting points

| Idea | Bottleneck it attacks | How it could fail |
| --- | --- | --- |
| Scheduler that favors warps whose data is in the cache | Cache misses on sparse multiply | Leaves too few warps ready |
| Compiler hints that keep short-lived values out of the main registers | Register bank conflicts | Few values qualify |
| Splitting a warp when only some lanes miss | Waiting on the slowest lane | More instructions issued |
| Merging memory requests across warps, not only within one | DDR3 bandwidth | Extra delay on every request |
| Skipping work when all active lanes hold the same value | Wasted arithmetic | Detection logic slows the clock |

### Milestones

| By the end of | Deliver |
| --- | --- |
| Unit 11 | One-page proposal with the claim, baseline and measurements planned |
| Unit 12 | Results from the cycle model. If the model shows no gain, change the idea now. |
| Unit 14 | Working Verilog and results for all six programs |
| After unit 15 | A 6 to 8 page paper, the code, and a 45-minute defense |

### Scoring

| Criterion | Points |
| --- | --- |
| Clear claim, grounded in a measured bottleneck | 20 |
| Correct design with tests | 25 |
| Fair, complete measurements | 25 |
| Explanation of why it did or didn’t work | 20 |
| Writing and comparison with earlier work | 10 |

## Earning the certificate

You earn it by meeting every requirement below. A strong project can’t make up for a failed exam.

| Requirement | To pass | Weight in final score |
| --- | --- | --- |
| Labs G0 to G5 and C1 to C3 | All “done when” tests pass | 30% |
| Final project and defense | 75 of 100 | 30% |
| Midterm and final exam | 70% on each | 20% |
| Five problem sets | 80% average, with corrections allowed | 10% |
| Paper notes and reproduction | 15 notes and one reproduction | 10% |

A final score of 90 or more earns the certificate with distinction.

**How grading works:**

- **Labs** grade themselves, because each test passes or fails.
Try every problem before you look.
- **Exams** should be questions you haven’t seen. Ask me for a fresh one when you are ready. You get 3 hours, one page of notes and no other help. problem-sets.md has a practice exam.
- **The defense** works best with a person. Ask a professor or a working chip engineer to question you for 45 minutes, using the scoring table above. I can run practice rounds.

**What it is worth:** this certificate isn’t accredited, and an employer won’t recognize its name. The proof is what comes with it: a public code repository, your project paper and a video of the GPU running on the board.
