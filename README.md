# TPU design course

Public Graduate level TPU course made by William C., Claude Opus, and Claude Sonnet. Based on MIT Openwire Deep Neural Networks course

Build a small version of Google's first TPU and understand every part of it: five weeks with a lab each, a final project, and a closing lecture on the TPU generations. **Start with the [syllabus](SYLLABUS.md).**

The structure starts from [MIT 6.5930, Hardware Architecture for Deep Learning](https://csg.csail.mit.edu/6.5930/syllabus.html). The material is written for this course. This course is not affiliated with MIT.

## Weeks

| Week | Topic | Slides | Lab |
| --- | --- | --- | --- |
| [1](week-01/) | The matrix unit | [PDF](week-01/slides.pdf), [PowerPoint](week-01/slides.pptx) | [A grid that never stops](week-01/lab/README.md) |
| [2](week-02/) | 8-bit numbers and the activation unit | [PDF](week-02/slides.pdf), [PowerPoint](week-02/slides.pptx) | [From 32-bit sums to 8-bit outputs](week-02/lab/README.md) |
| [3](week-03/) | Memory, and what limits the chip | [PDF](week-03/slides.pdf), [PowerPoint](week-03/slides.pptx) | [Banked buffers](week-03/lab/README.md) |
| [4](week-04/) | Instructions and control | [PDF](week-04/slides.pdf), [PowerPoint](week-04/slides.pptx) | [Instructions that run themselves](week-04/lab/README.md) |
| [5](week-05/) | The compiler | [PDF](week-05/slides.pdf), [PowerPoint](week-05/slides.pptx) | [A compiler](week-05/lab/README.md) |
| [Final project](project/README.md) | Build your TPU | | [Your TPU and the whole stack](project/lab/README.md) |
| [Closing lecture](closing/) | TPU generations compared | [PDF](closing/slides.pdf), [PowerPoint](closing/slides.pptx) | a section of the project report |
| [6](week-06/), optional | Sparsity | [PDF](week-06/slides.pdf), [PowerPoint](week-06/slides.pptx) | [Skip the zeros](week-06/lab/README.md) |
| [7](week-07/), optional | Efficient models | [PDF](week-07/slides.pdf), [PowerPoint](week-07/slides.pptx) | [Make the work fit the chip](week-07/lab/README.md) |
| [8](week-08/), optional | New technologies | [PDF](week-08/slides.pdf), [PowerPoint](week-08/slides.pptx) | [Multiply inside a memory](week-08/lab/README.md) |

## How to work through a week

1. Read the slides. The speaker notes beside them hold the explanations.
2. Read the paper and write one page: the problem, the idea, the evidence, and one thing you doubt.
3. Answer the key question with numbers, on paper.
4. Do the lab: predict what your design will do, build it, and explain any gap.

Every lab runs in simulation with [Icarus Verilog](https://github.com/steveicarus/iverilog) and Python 3. No FPGA board is needed. One part of the optional lab 8 also uses ngspice, which is free.

## Grading

Half is the labs and half is the project. To pass, every lab's `check.py` passes and the project scores 70 of 100. The optional weeks are not graded.

## Before you start

You need one class, lab or project in Verilog or SystemVerilog, and basic computer architecture. The [syllabus](SYLLABUS.md) has a short self-check. The [GPU course](gpu-course/) is useful background and is not required.

## Optional units

More depth on single topics, in any order.

| Unit | Slides | Lab |
| --- | --- | --- |
| [Mapping](optional/mapping/) | [slides](optional/mapping/slides.pdf) | [lab](optional/mapping/lab/README.md) |
| [Arithmetic circuits](optional/arithmetic-circuits/) | [slides](optional/arithmetic-circuits/slides.pdf) | [lab](optional/arithmetic-circuits/lab/README.md) |
| [Systolic arrays](optional/systolic-arrays/) | [slides](optional/systolic-arrays/slides.pdf) | [lab](optional/systolic-arrays/lab/README.md) |
| [Off-chip memory](optional/off-chip-memory/) | [slides](optional/off-chip-memory/slides.pdf) | [lab](optional/off-chip-memory/lab/README.md) |
| [Networks of chips](optional/chip-networks/) | [slides](optional/chip-networks/slides.pdf) | [lab](optional/chip-networks/lab/README.md) |
| [Splitting a model](optional/splitting-models/) | [slides](optional/splitting-models/slides.pdf) | [lab](optional/splitting-models/lab/README.md) |
| [Layout, power and cost](optional/layout-power-cost/) | [slides](optional/layout-power-cost/slides.pdf) | [lab](optional/layout-power-cost/lab/README.md) |
| [Transformers and the vector unit](optional/transformers/) | [slides](optional/transformers/slides.pdf) | |

Also optional: [a harder project on the MLPerf Tiny benchmark](optional/mlperf-project/README.md) and [exams and more practice problems](optional/exams-and-problem-sets/).

## Rebuilding the slides

The PDFs are built from the HTML sources in each `slides-src` folder:

    pip install playwright && playwright install chromium
    python3 tools/build_slides.py week-01/slides-src week-01/slides.pdf week-01/slides-notes.md

Textbooks and papers are linked, not copied into this repository.
