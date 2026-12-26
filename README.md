# TPU design course

Public Graduate level TPU course made by William C., Claude Opus, and Claude Sonnet. Based on MIT Openwire Deep Neural Networks course

Build a small version of Google's first TPU and understand every part of it: six lab weeks, a project, and a week comparing the TPU generations. **Start with the [syllabus](SYLLABUS.md).**

The structure starts from [MIT 6.5930, Hardware Architecture for Deep Learning](https://csg.csail.mit.edu/6.5930/syllabus.html). The material is written for this course. This course is not affiliated with MIT.

## Weeks

| Week | Topic | Lab |
| --- | --- | --- |
| [1](week-01/) | Workloads and the matrix unit | [A grid that never stops](week-01/lab/README.md) |
| [2](week-02/) | Numeric precision | [From 32-bit sums back to 8 bits](week-02/lab/README.md) |
| [3](week-03/) | Buffers and data movement | [Banked buffers](week-03/lab/README.md) |
| [4](week-04/) | Operations around the grid | [The vector unit](week-04/lab/README.md) |
| [5](week-05/) | Instructions and control | [Instructions that run themselves](week-05/lab/README.md) |
| [6](week-06/) | Mapping, partitioning and fusion | [A compiler](week-06/lab/README.md) |
| [Project](project/README.md) | Assemble your TPU | [Your TPU and the whole stack](project/lab/README.md) |
| [7](week-07/) | TPU generations compared | written comparison |

## How to work through a week

1. Read the slides. The speaker notes beside them hold the explanations.
2. Read the paper and write one page: the problem, the idea, the evidence, and one thing you doubt.
3. Answer the key question with numbers, on paper.
4. Do the lab: predict what your design will do, build it, and explain any gap.

Every lab runs in simulation with [Icarus Verilog](https://github.com/steveicarus/iverilog) and Python 3. No FPGA board is needed.

## Grading

Half is the labs and half is the project. To pass, every lab's `check.py` passes and the project scores 70 of 100.

## Before you start

You should know Verilog and basic computer architecture. The [GPU course](gpu-course/) is useful background and is not required.

## Optional units

More depth on single topics, in any order.

| Unit | Slides | Lab |
| --- | --- | --- |
| [Mapping](optional/mapping/) | [slides](optional/mapping/slides.pdf) | [lab](optional/mapping/lab/README.md) |
| [Sparsity](optional/sparsity/) | [slides](optional/sparsity/slides.pdf) | [lab](optional/sparsity/lab/README.md) |
| [Arithmetic circuits](optional/arithmetic-circuits/) | [slides](optional/arithmetic-circuits/slides.pdf) | [lab](optional/arithmetic-circuits/lab/README.md) |
| [Systolic arrays](optional/systolic-arrays/) | [slides](optional/systolic-arrays/slides.pdf) | [lab](optional/systolic-arrays/lab/README.md) |
| [Off-chip memory](optional/off-chip-memory/) | [slides](optional/off-chip-memory/slides.pdf) | [lab](optional/off-chip-memory/lab/README.md) |
| [Networks of chips](optional/chip-networks/) | [slides](optional/chip-networks/slides.pdf) | [lab](optional/chip-networks/lab/README.md) |
| [Splitting a model](optional/splitting-models/) | [slides](optional/splitting-models/slides.pdf) | [lab](optional/splitting-models/lab/README.md) |
| [Layout, power and cost](optional/layout-power-cost/) | [slides](optional/layout-power-cost/slides.pdf) | [lab](optional/layout-power-cost/lab/README.md) |

Also optional: [a harder project on the MLPerf Tiny benchmark](optional/mlperf-project/README.md) and [exams and more practice problems](optional/exams-and-problem-sets/).

## Rebuilding the slides

The PDFs are built from the HTML sources in each `slides-src` folder:

    pip install playwright && playwright install chromium
    python3 tools/build_slides.py week-01/slides-src week-01/slides.pdf week-01/slides-notes.md

Textbooks and papers are linked, not copied into this repository.
