# Syllabus: build Google's first TPU

By the end of this course you should be able to build a small version of Google's first-generation TPU (TPU v1) and explain what each part does and why it is there. The last week compares TPU v1 with the generations that followed.

The structure starts from [MIT 6.5930, Hardware Architecture for Deep Learning](https://csg.csail.mit.edu/6.5930/syllabus.html). The material is written for this course, and MIT's is linked, not copied. This course is not affiliated with MIT.

## Texts

- **Book:** Sze, Chen, Yang and Emer, *Efficient Processing of Deep Neural Networks*, 2020. Chapters are named below by title. Its free companion paper is [the 2017 tutorial and survey](https://arxiv.org/abs/1703.09039).
- **The chip:** Jouppi and others, [In-Datacenter Performance Analysis of a Tensor Processing Unit](https://arxiv.org/pdf/1704.04760), 2017. Called "the TPU paper" below.

## Schedule

| Week | Topic (6.5930 lectures) | Read | Lab | Lab goal: done when | TPU v1 part |
| --- | --- | --- | --- | --- | --- |
| 1 | Workloads and the matrix unit (L01, L02) | Book: Overview of Deep Neural Networks; Key Metrics and Design Objectives. TPU paper, sections 1 and 2 | A grid that never stops | your grid multiplies correctly, loads the next weights while working, and your formula predicts its cycles exactly | Matrix unit, weight FIFO idea |
| 2 | Numeric precision (L12) | Book: Reducing Precision. [Integer-only inference](https://arxiv.org/abs/1712.05877) | From 32-bit sums back to 8 bits | your rescale hardware matches Python bit for bit, and an int8 digit classifier loses under 1 point of accuracy | 8-bit arithmetic |
| 3 | Buffers and data movement (L05, L06) | Book: Designing DNN Accelerators. TPU paper, section 4 | Banked buffers | random traffic is served correctly and sums drain while new ones collect | Unified buffer, accumulators |
| 4 | Operations around the grid (L02) | Book: Kernel Computation. TPU paper, section 2 | The vector unit | ReLU, add, table functions and pooling match Python | Activation and pooling unit |
| 5 | Instructions and control (L06) | TPU paper, section 2 | Instructions that run themselves | three units run at once and no dependency is ever broken | Instruction set, control, DMA order |
| 6 | Mapping, partitioning and fusion (L03 to L06) | Book: Operation Mapping on Specialized Hardware. [TVM](https://arxiv.org/abs/1802.04799) | A compiler | 100 random networks give exact results and three benchmarks meet their cycle limits | Software stack |
| Project | Assemble your TPU | TPU paper, sections 4 and 7 | Design project | a chip built from your grid and rescale unit runs a digit classifier from instructions, and one design change is measured | The whole chip |
| 7 | TPU generations compared (L07 to L11 as background) | [TPU v2 to Ironwood](https://arxiv.org/pdf/2606.15870); [TPU 8t and 8i](https://cloud.google.com/blog/products/compute/tpu-8t-and-tpu-8i-technical-deep-dive). Book: Exploiting Sparsity; Advanced Technologies | Written comparison | you can say what changed in each generation, what it cost, and why | What came next |

Lab time is about 47 hours, and the project 25 to 40.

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
- Sparsity and compute in memory are in week 7 and the optional units, because TPU v1 has neither.

## Grading

Half is the labs and half is the project. To pass, every lab's checker passes and the project scores 70 of 100.
