# Design project

Assemble your own small TPU v1, run a digit classifier on it, then improve one thing and measure the gain. It uses your grid from [week 1](../week-01/), your 8-bit network and rescale unit from [week 2](../week-02/) and your compiler from [week 5](../week-05/). The buffers, activation unit and dispatcher of weeks 2 to 4 are what a larger version of the chip would use; reusing them inside your chip is a good design change to study. The stages follow the project in [MIT 6.5930](https://csg.csail.mit.edu/6.5930/syllabus.html). Plan on 25 to 40 hours.

## Stages

| Stage | Deliver |
| --- | --- |
| Proposal | One page: the design change, your claim as a number, the baseline and how you will measure it |
| Milestone 1 | The baseline: [your chip and the whole stack](lab/README.md) pass in simulation |
| Milestone 2 | A prediction from a cycle or area model. If it shows no gain, change the idea now |
| Milestone 3 | The change built and measured, in simulation or on the board |
| Report and presentation | 4 to 6 pages, the code, and a 20-minute talk with questions |

## Ideas for the design change

| Idea | What it attacks | How it could fail |
| --- | --- | --- |
| Skip weight tiles that are zero (the optional sparsity unit) | wasted multiplies | too few tiles are zero |
| Two 8 × 8 grids in place of one 16 × 16 | wasted cells on narrow layers | control gets harder |
| 4-bit weights | memory for weights | accuracy drops |
| A better loop order in the compiler (the optional mapping unit) | data movement | the buffer was never the limit |

## The board (stretch goal)

The Urbana board is optional. To run there you need to write the top level yourself: a serial link to load pictures, a controller that runs the two matrix multiplies, and the rescale unit. The network's weights are small enough for block RAM. No starter code is given, and the course has not tried any of this on a board.

## Scoring (70 of 100 to pass)

| Criterion | Points |
| --- | --- |
| The baseline runs and matches bit for bit | 30 |
| Prediction made before measuring, and compared with the result | 20 |
| Fair, complete study of one change | 25 |
| Explanation of why it did or didn't work | 15 |
| Writing and presentation | 10 |

For something harder, see the [MLPerf Tiny project](../optional/mlperf-project/README.md).
