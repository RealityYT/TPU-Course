# Lab: From Verilog to gates and area

A design is only as fast as its longest path and only as cheap as its area. You measure both for the grid cell, cut the path with a register without breaking the grid, and see how area and wiring grow with size. Plan on about 6 hours.

Slides: [this unit](../slides.pdf). Run every command from this folder. You need Python 3, Icarus Verilog and [Yosys](https://github.com/YosysHQ/yosys).

| File | What it is |
| --- | --- |
| `starter/pe_pipe.v` | The cell you change. |
| `common/pe_base.v`, `common/grid.v` | The plain cell and the grid around it. |
| `area.py` | Synthesizes a cell or a grid and reports gates, flip-flops and depth. |
| `check.py` | Runs the tests. |

## Part A: measure

    python3 area.py common/pe_base.v
    python3 area.py common/pe_base.v 4

Before you run them, predict which part of the cell holds the longest path.

## Part B: pipeline

Add a register inside the cell so the longest path is at most 80% of what it was. Work out on paper why the grid around it needs no change, or what change it needs.

    python3 check.py

After your change, which part holds the longest path? What would you do next?

## Part C: how it scales

Measure grids of size 2, 4 and 8, both cells. Plot gates against S. Then estimate, on paper, how the longest wire grows if (a) each value goes only to the next cell, and (b) one input is broadcast to a whole row.

## Part D (optional): a real layout

The [GPU course](../../../gpu-course/) takes a small block through LibreLane to a layout with the SkyWater 130 nm process. Run your 4 × 4 grid through the same flow, starting from [its configuration](../../../gpu-course/starter/config.json), and compare area and timing with the gate counts here. This part has not been tested by the course.

**Hand in:** your cell, the three plots or tables, and your answers.
