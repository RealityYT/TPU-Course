# Syllabus: build Google's first TPU

By the end of this course you should be able to build a small version of Google's first-generation TPU (TPU v1) and explain what each part does and why it is there. It takes five weeks, with one lab a week, and then a final project where you assemble the whole chip. The closing lecture compares TPU v1 with the generations that followed. Three optional weeks cover the rest of the book.

The structure starts from [MIT 6.5930, Hardware Architecture for Deep Learning](https://csg.csail.mit.edu/6.5930/syllabus.html). The material is written for this course, and MIT's is linked, not copied. This course is not affiliated with MIT.

## Texts

- **Book:** Sze, Chen, Yang and Emer, *Efficient Processing of Deep Neural Networks*, 2020. Chapter and section numbers below are from this edition. Its free companion paper is [the 2017 tutorial and survey](https://arxiv.org/abs/1703.09039).
- **The chip:** Jouppi and others, [In-Datacenter Performance Analysis of a Tensor Processing Unit](https://arxiv.org/pdf/1704.04760), 2017. Called "the TPU paper" below.

## Before you start

You need some Verilog or SystemVerilog experience: one class, lab or project is enough. As a check, you should be able to write a counter, a small state machine and a simple test bench without help. You also need basic digital logic (registers, adders, clocks) and basic Python. The course doesn't teach Verilog from the start, and it doesn't assume that you know machine learning.

## Schedule

| Week | Topic (6.5930 lectures) | Read | Lab | Lab goal: done when | TPU v1 part |
| --- | --- | --- | --- | --- | --- |
| 1 | The matrix unit (L01, L02) | Book: sections 1.2, 2.3, 3.2, 3.3, 4.1, 5.7.1 and 5.7.2. TPU paper, sections 1 and 2 | A grid that never stops | your grid multiplies correctly, loads the next weights while working, and your formula predicts its cycles exactly | Matrix unit, weight FIFO idea |
| 2 | 8-bit numbers and the activation unit (L02, L12) | Book: sections 2.3.3 and 2.3.4, and chapter 7. [Integer-only inference](https://arxiv.org/abs/1712.05877) | From 32-bit sums to 8-bit outputs | your rescale and activation hardware matches Python bit for bit, and an int8 digit classifier loses under 1 point of accuracy | 8-bit arithmetic, activation unit |
| 3 | Memory, and what limits the chip (L05, L06) | Book: sections 3.2, 5.1 to 5.4, 5.8 and 5.9. TPU paper, section 4 | Banked buffers and the network that feeds them | random traffic from several units reaches the banks through your network, nothing is lost, and sums drain while new ones collect | Unified buffer, accumulators, weight memory |
| 4 | Instructions and control (L06) | TPU paper, section 2 | Instructions that run themselves | three units run at once and no dependency is ever broken | Instruction set, control, DMA order |
| 5 | The compiler (L03 to L06) | Book: section 4.2 and chapter 6. [TVM](https://arxiv.org/abs/1802.04799) | A compiler | 100 random networks give exact results and three benchmarks meet their cycle limits | Software stack |
| Final project | Build your TPU | TPU paper, sections 4 and 7 | The whole chip | a chip built from your own parts runs a digit classifier from instructions, and one design change is measured | The whole chip |
| Closing lecture | TPU generations compared (L07 to L11 as background) | [TPU v2 to Ironwood](https://arxiv.org/pdf/2606.15870); [TPU 8t and 8i](https://cloud.google.com/blog/products/compute/tpu-8t-and-tpu-8i-technical-deep-dive) | None: a section of the project report | you can say what changed in each generation, what it cost, and why | What came next |
| 6, optional | Sparsity | Book: chapter 8 (Exploiting Sparsity). [TPU v4](https://arxiv.org/abs/2304.01433), the SparseCore sections | Skip the zeros | your unit computes a dot product with no cycle spent on a zero, and eight lanes finish within 5% of the best possible time | None: TPU v1 multiplied every zero |
| 7, optional | Efficient models | Book: chapter 9 (Designing Efficient DNN Models). [MobileNets](https://arxiv.org/abs/1704.04861) | Make the work fit the chip | your cost formulas match the grid, your filter unit takes a pixel every cycle, and a network half the size reaches 92% | None: a change to the network, not the chip |
| 8, optional | New technologies | Book: chapter 10 (Advanced Technologies). [ISAAC](https://users.cs.utah.edu/~rajeev/pubs/isca16.pdf) | Multiply inside a memory | the digit classifier runs on a simulated analog array, and your digital version is exact | None: an alternative to the grid |

Each lab is planned at 8 to 10 hours, and the project at 25 to 40. Take the optional weeks after the project, or skip them: nothing in the project depends on them.

## Job skills

The course is a side project that builds the skills used in chip design jobs, so that you are a stronger candidate for internships and new-graduate roles. It does not replace work experience. All hardware is written in SystemVerilog, and from week 1 you write tests as well as designs.

| Week | Skill you practice | What you hand in for it |
| --- | --- | --- |
| 1 | SystemVerilog design and your first test bench | a test bench that catches three planted bugs in a cell |
| 2 | Checking hardware against a reference model | random tests that compare your unit with Python, and a list of the corner cases they hit |
| 3 | On-chip networks | the arbiters and crossbar between the requesters and the banks, with assertions that no request is lost or waits forever |
| 4 | Verification planning | a test plan for the dispatcher, and counters that show which cases your tests reached |
| 5 | Performance modeling | a cycle prediction for a compiled program, compared with the measured one |
| Final project | Synthesis, timing and design for test | the longest path in your grid and one fix that shortens it; then a scan chain through the grid and the share of planted faults your test patterns catch |

### Shared across the three courses

TPU, GPU and CPU are separate courses, and each one leads on different skills. The GPU and CPU columns are proposals until those syllabuses are final.

| Skill | CPU course | GPU course | TPU course |
| --- | --- | --- | --- |
| Architecture and SystemVerilog design | yes | yes | yes |
| Verification | **leads**: reference models, random tests, assertions, coverage | tests its own blocks | tests its own blocks |
| On-chip networks | | | **leads** |
| Design for test (scan chains, test patterns) | | | **leads**, on the grid of identical cells |
| Timing | the basics, on a pipeline | **leads**: closing timing on a layout | longest path of the grid |
| Power | | **leads**, block by block | |
| Layout, DRC, LVS and design for manufacturing | | **leads** | optional last step: your grid through the GPU course's layout flow |

What none of them can offer is work on advanced process nodes or with the commercial tools companies use.

## What each week's slides cover

| Week | Slides |
| --- | --- |
| 1 | Why matrix multiply needs its own chip; one cell, down to its transistors; the grid; a 2 × 2 multiply cycle by cycle; why rows are staggered; tiles; overlapping load and compute |
| 2 | How a small network works and where its weights come from; number formats; scales and zero points; why sums need 32 bits; rescaling, with a worked example; where the error comes from; ReLU, table functions and pooling |
| 3 | The rest of the chip; block RAM, ports and banks; the unified buffer and accumulators; arbiters, crossbars and on-chip networks; off-chip weights; Google's six test programs; the roofline; why TPU v1 sat idle |
| 4 | TPU v1's instructions; hazards; queues and tokens; deadlock; a program followed cycle by cycle |
| 5 | From network to graph; fusion; tiling, loop order and mapping; buffer allocation; scheduling; predicting cycles; one layer compiled by hand |
| 6 | Where zeros come from; gating and skipping; patterns a grid can use; ways to store sparse rows; a unit that skips; sharing uneven work; when it pays |
| 7 | What a convolution costs; splitting it in two; why that leaves a grid idle; a filter unit; sizes that fit the grid; teaching a small network with a big one; searching for a network |
| 8 | Computing next to the memory, inside it, in the sensor and in light; converters; cell errors and wire loss; the digital version; why TPUs still use ordinary cells |
| Closing | TPU v1 to generation 8: what survived, what changed, and why; where your own design stands |

## What is scaled down

| | TPU v1 | What you build |
| --- | --- | --- |
| Matrix unit | 256 × 256 int8 multiply-adds | 8 × 8 on the board; other sizes in simulation |
| Clock | 700 MHz | about 100 MHz on the board (not yet tried) |
| On-chip buffer | 24 MiB | tens to hundreds of KB |
| Accumulators | 4 MiB | a few KB |
| Weight memory | 8 GiB of DDR3 off chip | block RAM on the chip; off-chip memory is an optional unit |
| Host link | PCIe Gen3 x16 | simulation; a serial port on the board is yours to write |
| Operations | matrix multiply and convolution | matrix multiply; convolution is explained, not built |

## What nobody outside Google can know

The TPU paper does not publish everything. It gives only the main instructions (and names a few others), one instruction's field layout, and no circuit detail for the control logic or the activation unit. Where the course fills these gaps, it uses its own design and says so.

## How it differs from 6.5930

- Numeric precision comes second, not near the end, because TPU v1 is an 8-bit chip.
- Sparsity, efficient models and new technologies are optional weeks at the end, because TPU v1 was not built for them. Transformers are an optional unit.

## Grading

Half is the labs and half is the project. To pass, every lab's checker passes and the project scores 70 of 100. The optional weeks are not graded.
