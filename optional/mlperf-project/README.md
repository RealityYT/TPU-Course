# Final project

This harder project is optional. The course project is in [project/](../../project/README.md). "Unit" numbers below follow the long version of the course.

Your accelerator runs the image classifier from [MLPerf Tiny](https://arxiv.org/pdf/2106.07597), an industry benchmark for small devices. Its published target is 85% accuracy on CIFAR-10, a set of 32 × 32 color photos in 10 classes. That gives you an outside standard to meet.

Use the 16-filter network from [benchmark release v1.1](https://github.com/mlcommons/tiny/tree/v1.1). It has 77,360 weights and 12.5 million multiply-adds per image, so an 8 × 8 grid at 100 MHz needs at least 1.95 ms per image.

No starter code is given for the project. It builds on your labs. The course has not run it on a board.

## Two parts

1. **Make it run.** The network runs on the board from start to finish, compiled by your own compiler, and matches your Python model bit for bit.
2. **Study one design choice.** Freeze that version as the baseline, state a claim as a number, change one thing, and measure it. A well-measured "no" earns full marks.

| Idea to study | What it attacks | How it could fail |
| --- | --- | --- |
| 4-bit weights with 8-bit data | memory for weights | accuracy drops below 85% |
| Two 4 × 8 grids instead of one 8 × 8 | wasted cells on narrow layers | control logic doubles |
| Keeping sums still instead of weights | reloading weights on small layers | more wires for reading results out |
| Skipping columns that are all zero | wasted multiplies after ReLU | few columns are entirely zero |
| Running two layers at once, a few rows at a time | buffer size | the compiler gets much harder |

## Milestones

| By the end of | Deliver |
| --- | --- |
| Week 4 | One-page proposal: the claim, the baseline and the planned measurements |
| The optional networks of chips unit | A prediction from your cycle model. If it shows no gain, change the idea now |
| The optional layout, power and cost unit | The full network, correct in simulation |
| After the optional how tpus evolved unit | Board demo, a 6 to 8 page paper, the code, and a 45-minute defense |

## Scoring (75 of 100 to pass)

| Criterion | Points |
| --- | --- |
| Network runs correctly on the board at 85% accuracy or better | 30 |
| Measured cycles are within 5% of your model | 15 |
| Fair, complete study of one design choice | 25 |
| Explanation of why it did or didn't work | 20 |
| Writing and comparison with earlier work | 10 |
