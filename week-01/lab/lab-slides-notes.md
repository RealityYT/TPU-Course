# TPU Lab T1: a grid that never stops: speaker notes

## 1. A grid that never stops

Watch the concepts deck, How TPUs work, first. Slides 5 to 19 there are the background for this lab.

You need the code in week-01/lab, Python 3 and Icarus Verilog. Part D also needs Vivado. No board is needed for this lab.

Colours match the concepts deck: blue is input data, amber is weights, green is sums.


## 2. The goal: the same answers in 1,386 fewer cycles

262,144 multiply-adds divided by 64 cells = 4,096 cycles. That is the floor.

5,504 cycles means the grid is 74% busy. 4,118 cycles means 99.5%.

You add no multipliers to get there. The gain comes from one extra 8-bit register per cell and a better schedule. That is a good first lesson in where performance comes from.


## 3. You write three files and leave the rest alone

Read common/grid.v before you write anything. It is short, and it shows exactly how your cell is connected: a, valid and swap move right, sums move down, and weights shift down through the spare registers.

The grid also delays the inputs of row r by r cycles, so your sequencer sends a whole row at once and does not think about the stagger.


## 4. Set up, then do the parts in order

On Ubuntu or WSL: sudo apt install iverilog. On a Mac with Homebrew: brew install icarus-verilog. On Windows there is an installer.

The checker takes a folder option, so you can keep several versions: python3 check.py a --dir my_version

A failed check prints the first few wrong entries of C with the expected values. Those numbers are your best clue, as slide 9 shows.


## 5. Where the 5,504 cycles go

The numbers come straight from the starter sequencer: load, stream, wait for the grid to empty, start again.

22 times 64 = 1,408. You will win back all but 22 of them: 5,504 − 4,118 = 1,386. One load at the start and one drain at the end can never be avoided.

For the 64-row job the waste is 26%. Work out the same share for N = 8 rows and you will see why short jobs hurt.


## 6. Part A: write one cell

Every output is registered. w_out is simply the spare register, so weights shift down the column one row per cycle.

a_in and the weight are 8 bits signed. The sum is 32 bits signed.

Blue wires go straight through a register to the next cell on the right. They are drawn as one line to keep the picture simple. The multiplier takes a_in directly, before that register.

Rule 4 is the hard one. The next two slides are about it.

One question to settle early: what should s_out do when v_in is low? Read the test bench to see whether it matters.


## 7. Two weights per cell let loading hide behind work

This trick is called double buffering. You will see it again and again: in display hardware, in DMA engines, and in TPU v1's own cells, which hold one active tile and one waiting.

Cost: 8 flip-flops per cell. Benefit: up to a quarter of the run time in our example.

Notice that during a swap different cells are on different tiles. The top left cell may already be working on tile 2 while the bottom right cell still finishes tile 1. That is correct and it is the point.


## 8. The swap must apply to the value that carries it

Draw this as a waveform on paper before you write the code. Put clk, a_in, sw_in, spare, active and s_out on it.

The cost of the answer is one 8-bit multiplexer in front of the multiplier. In Part D you will see whether it lands on your slowest path.


## 9. Read the failures: each bug leaves a pattern

We broke the working cell in each of these four ways and ran the checker, so these are observed patterns, not guesses.

Why does the all −128 test pass with an unsigned bug? −128 as an unsigned byte is 128, and 128 × 128 = 16,384 = (−128) × (−128). The bug cancels itself. A test full of extreme values is not automatically a good test, which is why the checker also uses random matrices.

In Verilog, if any operand of an expression is unsigned, all of them are treated as unsigned. A part select such as s[15:0] is always unsigned, even when s is signed.


## 10. Part B: load the next tile while this one runs

The starter version uses one counter for everything, which is why it cannot overlap. Two counters with a small handshake are easier to get right than one clever state machine.

The picture shows the easy case, where streaming takes much longer than loading. The harder case is a short N, on the next slide.

Weights go in with row S−1 first, because it has the furthest to travel. With G greater than 1, the weight memory gives one row every G cycles, so shift pulses must be spaced out.


## 11. The key question: how soon can the next pass start?

This is the heart of the lab, so the answer is not here or in the starter code.

A useful way to start: draw a small grid, S = 3, and mark the cycle at which each cell swaps, counting from the first row of the pass. You know the formula for when row 0 reaches a cell.

Then mark the cycle at which each shift pulse overwrites each row of spare registers. Shift pulses hit the whole grid at once; the swap crosses it diagonally. The two patterns must not collide.

You can be more or less careful about this. A simple safe rule is enough to meet the limits in the checker.

Once you have a formula, test it at N much larger than 2S and N much smaller. Those are the two sides of the later-one-wins rule.


## 12. Part B passes when these four jobs are fast enough

Do them in this order. The first job only needs loading to overlap streaming. The second and third need your answer to the key question. The last needs it with slow weights.

Cycles are counted from the first weight shift to the last multiply, inclusive.

You can look at waves with GTKWave or in Vivado's simulator. Add $dumpfile and $dumpvars to a copy of the test bench.

In real TPUs the weight memory is nearly always the slow part, so G greater than 1 is the realistic case. In TPU v1 a tile takes about 1,349 cycles to arrive from memory.


## 13. Part C: predict the cycle count without simulating

Exact is a deliberate choice. A model that is roughly right hides misunderstandings. A model that is exactly right on 12 shapes means you know what the hardware does.

Architects write such a model before the hardware exists, and use it to choose S, the memory bandwidth and the buffer sizes. Later units build on yours.

The function utilization, already in the file, uses your cycle count to work out how busy the grid is.


## 14. Use your formula to explore the design

Predict each column before you run it. Being surprised is where the learning is.

For the first table, relate the bend in the numbers to the two limits from Part B.

For the second, compute cycles as well as the busy share. A bigger grid can be faster and less efficient at the same time, and someone has to decide which matters.

For the third, set N = 20 and try every G from 1 to 8. The lab keeps G no larger than S. Then ask what N you would need to hide a slow weight memory. That is the batch size question in real life.


## 15. Part D: build the grid in Vivado

Run it from the lab folder. It reads starter/pe.v, so do it after Part A passes. Results land in utilization.txt and timing.txt; the slowest path is printed at the end.

Honest warning: we have not been able to run this script in Vivado ourselves, only the same Verilog in the free tool Yosys, which used 64 DSP blocks. If the script complains about the part name, compare it with the marking on your chip. Send any error message and we will fix the script.

If worst slack is negative, the formula still works: subtracting a negative number makes the path longer than 10 ns.

Then look at where the slowest path runs. Is it the multiply-add inside the DSP block, the weight multiplexer, or a wire between cells? One pipeline register might fix it. What would that do to the timing of the grid?


## 16. Stuck? Go through these in order

The order goes from the smallest thing that can be wrong to the largest.

The checker chooses its own shapes. To try a tiny one, look at how check.py passes sizes to the test bench and copy that command.

You can also ask in the project chat. Paste the first few wrong entries that the checker prints; they usually identify the bug.


## 17. What to finish, and what comes next

Budget: Part A usually takes an evening, Part B is the longest, and Parts C and D are shorter. These are estimates; nobody has taken this lab yet, so tell us how long each part really took.

The written guide in week-01/notes.md has the same steps in more detail, along with problem set 1.

Lab code, figures and numbers are our own. The design follows the weight-stationary grid in the TPU v1 paper, Jouppi et al., 2017, https://arxiv.org/pdf/1704.04760

