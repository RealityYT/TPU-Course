# How TPUs work: speaker notes

## 1. How TPUs work

This deck covers the ideas behind units 1 to 14 of the course. It assumes you know registers, clocks and basic Verilog, and nothing about CPUs, GPUs or TPUs beyond the outline.

The notes under each slide carry the longer explanation, so read them as you go. Colours keep one meaning throughout: blue is input data, amber is weights, green is sums.

The picture is an 8 by 8 grid seen in one cycle. The bright diagonal is one row of input passing through. Slides 5 to 16 explain why it is a diagonal.


## 2. Most of a neural network is matrix multiply

A fully connected layer is exactly this: N examples in a batch, K inputs, M outputs. Convolutions and attention also turn into matrix multiplies after reshaping.

C[n][m] is the sum over k of A[n][k] times B[k][m].

Two properties matter for hardware. The operation never changes, so a cell can be very simple. And the order is known in advance, so nothing has to be decided while the chip runs. A TPU is what you get when you take both properties seriously.

We write N, K and M the same way in the course and the lab: N rows of input, K inputs each, M outputs.


## 3. Moving a number costs far more than multiplying it

Figures are for a 7 nm process. The source gives memory energy per 64 bits: 7.5 pJ for 8 KB SRAM, 14 pJ for 1 MB SRAM, 250 to 450 pJ for HBM2. The chart divides by eight and uses the low end for HBM2.

The multiply-add is an int8 multiply (0.07 pJ) plus a 32-bit add (0.03 pJ).

31 divided by 0.1 is about 310. Keep that ratio in mind: it explains the grid, the large on-chip memory, and why batch size matters.


## 4. CPU, GPU and TPU differ in who plans the work

This is a simplification, and real chips borrow from each other: GPUs now contain matrix units, CPUs have vector and matrix extensions, and later TPUs have programmable cores beside the grid.

The useful question for any accelerator is: which decisions are made while running, by hardware, and which are made earlier, by software? Every decision made in hardware costs area and energy each cycle. Every decision made in software must be made with less information.

In TPU v1, one MatrixMultiply instruction keeps the grid busy for hundreds of cycles.


## 5. TPU transistor Level

## 6. Start with one cell

The two outputs are registers, so each hop takes one clock cycle. That is what lets a grid of thousands of cells run at the speed of one cell: no signal has to cross the whole chip in a cycle.

This is a weight-stationary cell: the weight stays put while inputs and sums move. Other choices exist. In an output-stationary design the sum stays and the weights move. The course compares them in the dataflow unit.

In Lab T1 you write this cell in Verilog, with a second weight register so the next weight can be loaded early.


## 7. One cell in SPICE: 3,894 transistors

The full netlist is week-01/spice/cell.sp. Run it with: ngspice -b cell.sp

It drives the cell for 8 clock cycles, including a swap, negative numbers and the largest product, and writes the outputs to out.txt. We compared them with a software model of the cell: 37 checks, none wrong.

The transistor models are simple placeholders, so this checks the logic only, not speed or power. For real delays you would swap in the models from a process kit such as SkyWater 130 nm, and adjust the sizes to match it.

The 8 spare-register selectors, which keep the old value unless shift is high, are not drawn here. The selector also feeds the active register, so active needs no selector of its own.

The reset gates only clear the valid and swap bits.


## 8. The small gates, transistor by transistor

T means transistor. A gate with a small circle is a PMOS, which conducts when its gate is low. Without the circle it is an NMOS, which conducts when its gate is high.

Terminals with the same name are the same wire. That is how SPICE works too: you connect things by giving them the same node name.

In the netlist these are .subckt inv, nand2, and2, tg and mux2. Start your own drawing with these and test each one before you build anything on top of it.


## 9. The flip-flop: 16 transistors

Each half is a latch: a switch at the input, and a loop of two inverters that keeps the value when the switch is shut.

clkb is the inverted clock. One inverter in the cell makes it for all 58 flip-flops. On a real chip you would add buffers, because one small inverter cannot drive that many gates quickly. In simulation with the simple models it works.

In the netlist this is .subckt dff.


## 10. The full adder: 28 transistors

This is the standard mirror adder. It first makes the inverted carry, cob, then uses it to make the inverted sum, sb. An inverter on each gives co and s.

In the netlist this is .subckt fa, with every transistor listed and sized. Wider transistors are used where several are in series, to make up for their added resistance.

We simulated all 8 input combinations in ngspice and got the right sum and carry for each.


## 11. Multiplier and adder: the same parts, repeated

You would not draw 89 full adders by hand. In SPICE each is one line that places the fa subcircuit and names its six connections. We generated those lines with a short script.

The signed method is called Baugh-Wooley. The two constant 1s go into columns 8 and 15.

A few of the 57 adders in the multiplier only have two real inputs, with the third tied to ground. A hand-optimised design would use smaller half adders there.


## 12. Wire the cells into a grid

With an S by S grid, only the edges touch memory: S inputs come in and S sums go out per cycle, while S squared multiplies happen. For S = 256 that is 65,536 multiplies per cycle for 256 input bytes.

This is called a systolic array, a name H. T. Kung and Charles Leiserson chose because data pulses through like blood through the heart. Kung's 1982 paper, Why Systolic Architectures, is short and still worth reading.

Row r of the grid holds row r of the weight tile, so grid row = k and grid column = m.


## 13. Example of TPU Cell

## 14. TPU example: A 2 × 2 multiply (cycle 0)

Read every slide the same way. Blue arrows bring this cycle's input from the left. Green arrows bring this cycle's sum from above. Each cell box shows its stored weight and what it computes: a × w + sum from above. Grey arrows carry nothing useful this cycle.

Both a and the sum are held in registers, so what a cell produces in one cycle reaches its neighbour in the next.

A = [1 2; 3 4] is fed one column per grid row: the top row gets 1 then 3, and the bottom row gets 2 then 4, one cycle later. B = [5 6; 7 8] is already loaded.


## 15. A 2 × 2 multiply: cycle 1

Read every slide the same way. Blue arrows bring this cycle's input from the left. Green arrows bring this cycle's sum from above. Each cell box shows its stored weight and what it computes: a × w + sum from above. Grey arrows carry nothing useful this cycle.

Both a and the sum are held in registers, so what a cell produces in one cycle reaches its neighbour in the next.


## 16. A 2 × 2 multiply: cycle 2

Read every slide the same way. Blue arrows bring this cycle's input from the left. Green arrows bring this cycle's sum from above. Each cell box shows its stored weight and what it computes: a × w + sum from above. Grey arrows carry nothing useful this cycle.

Both a and the sum are held in registers, so what a cell produces in one cycle reaches its neighbour in the next.


## 17. A 2 × 2 multiply: cycle 3

Read every slide the same way. Blue arrows bring this cycle's input from the left. Green arrows bring this cycle's sum from above. Each cell box shows its stored weight and what it computes: a × w + sum from above. Grey arrows carry nothing useful this cycle.

Both a and the sum are held in registers, so what a cell produces in one cycle reaches its neighbour in the next.

The whole pass takes 4 cycles for 2 rows on a 2 by 2 grid. Redo the four cycles on paper without looking. If you can do that, you understand the grid.


## 18. Why each row starts one cycle late

This is the first column of the same 2 by 2 example: weights 5 on top and 7 below. The correct outputs are 1×5 + 2×7 = 19 and 3×5 + 4×7 = 43.

On the left, the 2 reaches the bottom cell before the 5 does. It is added to nothing, and the 5 then meets the 4, which belongs to a different row of A.

In general, input row n reaches cell (r, c) at cycle n + r + c. The last useful event is row N − 1 reaching cell (S − 1, S − 1), which gives N + 2S − 2 cycles. With N = 64 and S = 8 that is 78.

In hardware the delay is a triangle of registers: row r gets r extra registers on its input.


## 19. Every fetched value should be used many times

Inputs are read from an 8 KB on-chip memory at 0.94 pJ per byte; weights come from HBM2 at 31 pJ per byte. The multiply-add itself is 0.1 pJ. The formula leaves out the cost of writing sums and passing data between cells.

This is the whole argument for the TPU in one line. S is fixed when you design the chip. N is chosen by the person running the model, and it is roughly the batch size.

That is why a TPU loves large batches: with N = 1 you pay 31 pJ to do 0.1 pJ of work.

The catch is latency. A user waiting for an answer does not want to wait for 1,023 other users to fill the batch.


## 20. The Gridification

## 21. A big matrix is cut into grid-sized tiles

Each output is a sum over 64 inputs, and one pass covers only 8 of them, so eight passes contribute to every output. The accumulators hold 32-bit running sums between passes.

Padding waste is real. For K = 65 and S = 8, 9 tiles are needed where 8.125 would do.

Bigger grids waste more on padding and on the diagonal, so a larger S is not free. From our cycle model of the lab grid with a good schedule, a 64 by 64 multiply uses 99.5% of an 8 by 8 grid but only 73% of a 32 by 32 grid.


## 22. The grid sits idle unless loading overlaps computing

8 cycles to load + 64 to stream + 14 to drain = 86 cycles, times 64 passes = 5,504 cycles for our lab multiply. The least possible is 262,144 divided by 64 cells = 4,096.

The drain part is wasteful because a cell at the top left finishes long before the bottom right cell does.

The overlapped picture is a sketch, not an exact schedule. How closely two passes can follow each other is the main question of Lab T1, so the answer is not here.

TPU v1 did the same thing: its cells keep one tile active while the next one shifts in.


## 23. What a TPU does badly

Each weakness is the other side of a strength. The fixed timing that removes control logic also removes the ability to react.

On embeddings: TPU v4's SparseCores give 5 to 7 times the speed on models that rely on embeddings, for about 5% of the chip's area and power. A small specialised unit beside a large one is a common pattern.

On sparsity: the course looks at designs such as Eyeriss, which save energy by switching off a multiplier when it sees a zero, without trying to skip the cycle.

If you ever judge a new accelerator, look for this list first. Vendors rarely put it on slide one.


## 24. Check yourself

Answer these on your own before moving on.


## 25. Sources and further reading

All figures in this deck are our own drawings. Numbers come from the papers listed and are credited at the foot of each slide.

Suggested order: Kung 1982 first, because it is short. Then the TPU v1 paper, sections 1 to 4. The roofline section comes back in week 3. Leave the 2026 paper until you have finished the lab.

The MIT 6.5930 lectures on dataflow and mapping are the best next step after this deck.

