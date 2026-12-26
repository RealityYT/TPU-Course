# Lab 8: Multiply inside a memory

You run the digit classifier on a simulated analog memory array, find the cheapest converter that still works, build the digital version in SystemVerilog, and simulate one analog column in SPICE. Plan on about 9 hours.

Slides: [week 8](../slides.pdf). Run every command from this folder. You need Python 3.10 or newer, Icarus Verilog and, for Part D, [ngspice](https://ngspice.sourceforge.io/), which is free. Without ngspice the checker skips Part D and says so.

| File | What it is |
| --- | --- |
| `starter/inmemory.py` | Parts A and B. You write it. |
| `starter/cim_macro.sv` | Part C. You write it. |
| `starter/column.py` | Part D. You write it. |
| `common/crossbar.py` | The simulated analog array. Read it first. |
| `common/int8_net.json` | The digit network in 8-bit integers. |
| `common/tb.sv` | Test bench. Do not edit. |
| `check.py` | Runs the tests. |
| `sweep.py` | Accuracy against converter bits and cell errors, for your report. |

## What is real here and what is not

| Part | What it is | Can it go on the board? |
| --- | --- | --- |
| A, B | a Python model of an analog array | no. The memory cells are not in any FPGA, and you cannot buy them as parts |
| C | digital logic | yes, as a function. An FPGA cannot show the energy or area gain |
| D | a circuit simulation of resistors | no, but you could wire four rows on a breadboard |

The converter energy in `crossbar.py` follows one simple rule, that each extra bit doubles it. The results are only as good as that rule.

## Part A: exact products from two-bit cells

Cells hold 0 to 3 and rows take only 0 or 1. Store signed 8-bit weights, send 7-bit inputs, and recover exact sums.

    python3 check.py a

## Part B: a cheaper converter

Lower `ADC_BITS` until the network breaks, then take one step back.

    python3 check.py b
    python3 sweep.py

Before you run it, work out how many bits the worst case needs with 64 rows, and guess how many are needed in practice.

## Part C: the digital version

Weights stay in the memory, inputs arrive one bit per cycle, and an adder tree adds the rows. No multiplier is allowed.

    python3 check.py c

## Part D: one column in SPICE

Write a function that produces a netlist for a column of any length, with and without wire resistance.

    python3 check.py d

Then plot the lost current against the number of cells, from 16 to 256. How long may a column be if you accept an error of 1%?

**Hand in:** your three files, the two tables from `sweep.py` with a paragraph on each, your plot from Part D, and a short answer: would you put this in your TPU?
