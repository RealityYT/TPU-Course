# Week 8: New technologies: speaker notes

## 1. New technologies

This week is optional. It covers a chapter of the book that TPU v1 did not need, so skipping it costs you nothing in the final project.


## 2. The problem all of these ideas attack

These are the figures from week 1, for a 7 nm process. One byte from off-chip memory costs about 310 multiply-adds.

Everything this week is an attempt to make the long bars go away. Some of it is on sale, most of it is still in research labs. The slides say which.


## 3. Four places to do the arithmetic

The last line of each column is our own reading of the state of things at the end of 2026, not a figure from one source.

This order follows the book's last technical chapter. We spend most of the week on the second column, because it is the closest relative of a systolic array and you can build a version of it.


## 4. Next to the memory: processors in the stack

Stacked memory such as HBM already sits beside the processor in the same package. This goes a step further and puts simple arithmetic units inside some of the memory layers. The drawing is simplified; the split of the layers is only indicative.

Memory is made with a different process from logic, one that is good at storing charge and poor at fast transistors. So the processors in it are simple and slow, and there must be many of them.


## 5. When computing next to the memory works

TPU v1's fully connected and recurrent networks sat on the slanted part, so in that sense they would have been candidates.

Generating text one word at a time is another: each weight is used once per word per request, so fetching dominates. That is one reason for the new interest in this idea.


## 6. Inside the memory: a resistor can multiply

0.2 V x 20 uS = 4 uA. This is the same physics as any resistor.

In a real device the resistor is a memory cell whose resistance can be set and stays set: resistive RAM, phase-change memory, or a flash transistor. Other designs keep ordinary SRAM and add up charge on small capacitors.

A systolic cell with its weight stored beside the multiplier has the same goal. Here the storage IS the multiplier.


## 7. A crossbar multiplies a whole matrix at once

Second column: 1 + 0 + 3 + 0 = 4. Third: 0 + 0 + 1 + 2 = 3.

Compare it with week 1. There a sum moves down one cell per cycle, and each cell is a digital multiplier and adder. Here the wire is the adder.

What comes out is a current, not a number. Turning it into a number is where the trouble starts.


## 8. Weights: four small cells, and a trick for the sign

The four columns are read separately and combined with shifts: column results times 64, 16, 4 and 1.

The correction: sum of x times (w + 128) = sum of x times w, plus 128 times the sum of x. The last part does not depend on the column, so one adder serves the whole array.

You met the same algebra in week 2 with zero points. Another way is to keep two cells per weight, one for the positive part and one for the negative part, and subtract the currents.


## 9. Inputs: one bit at a time

7 + 8 + 12 = 27. The column values are made up; they include the other rows of the array, not only the one shown.

Multiplying by shifting and adding is how you do long multiplication by hand. The array does the inner part, digital logic does the rest.

Sending inputs bit by bit makes the array 8 times slower and the circuits at its edge far simpler. Most published designs make some version of this trade.


## 10. Reading a column needs a good converter

2^8 = 256 is too few for 385 levels, 2^9 = 512 is enough.

The doubling is the rule our lab uses. Real converters follow it only roughly: at low resolution the energy grows more slowly, and at high resolution it grows faster because noise has to be pushed down.

Way 2 is the same move as clamping in week 2.


## 11. In a full design, the converters dominate

The flipped column: sum of x(3 - w) = 3 times the sum of x, minus the sum of x times w. The sum of x is already being computed for the sign correction.

Because it is a study made with models, treat the improvement figures as an estimate under the authors' assumptions.

The lesson that has held up is the first half of the slide. When someone shows you an in-memory design, ask what the converters cost.


## 12. How small can the converter be? The lab measures it

10 digits, so guessing gives about 10%.

Many inputs are zero after ReLU, and each input bit is a 1 only part of the time, so typical column sums are far below the maximum. This is why measured data matters more than the worst case.

The step from 6 to 5 bits is sudden. When you design with a margin like this, find the edge and stay one bit away from it if you can afford to.


## 13. Analog cells are never exactly right

The 0% bar is the exact network on these pictures, rounded.

An error in a cell of the highest column counts 64 times as much as in the lowest, because of the shifts. So one remedy is to spend more care on those cells only.

For a test engineer this is a change of trade. A digital chip passes or fails a pattern. An analog one needs a limit on how wrong it may be. That connects to design for test in the final project.


## 14. Even the wire gets in the way

The two columns have different random weights and inputs, so compare the last column of the table, not the currents.

10 ohms between cells is a value we picked to make the effect clear, and 10-microsiemens steps are large. Real arrays use much smaller conductances for exactly this reason.

This is a job for SPICE, which solves the circuit. You write the netlist yourself in Part D: resistors, voltage sources, and one 0-volt source that measures the current.


## 15. The digital way: put adders in the memory

Each AND takes the current bit of one input and a whole weight. The adder tree adds all rows in the same cycle.

The reason it saves energy: the weights never leave the array over long shared wires, and there is no full multiplier.

On your FPGA the weights sit in flip-flops, so you can test the function but not the energy or density claims. Those depend on a custom memory layout.


## 16. Bit by bit, with a negative input

0101 = 4 + 1 = 5. 1110 = -8 + 4 + 2 = -2.

Starting from the top bit is handy because the running sum is doubled each cycle and the weights never need shifting. Starting from the bottom works too, with a shift of the new part.

Try 5 x 3 + (-2) x 4 on your own hardware as the first test. Then try -128 everywhere, which is where most first versions fail.


## 17. Analog and digital, side by side

The last sentence is last week's lesson again: a structure with shared inputs is only as good as its utilization, whether it is a grid of digital cells or a crossbar.

The row about newer processes is general knowledge of circuit design: supply voltage and noise have not scaled the way transistor size has.


## 18. A published digital example

An 8-bit by 8-bit multiply is about four 4-bit by 4-bit ones, so a figure quoted for 4 bits shrinks by about four at 8 bits. We could not confirm the precision from an open source, so look it up before you compare.

The macro was measured on silicon, unlike the analog study a few slides back.

Ask for the energy of a whole network on a whole chip. Week 1 made the same point about peak TOPS.


## 19. Inside the sensor: compute before converting

RedEye, from 2016, proposed running whole convolution layers this way; its results came from simulation.

This suits devices that watch all the time and rarely see anything interesting, such as a doorbell.

It is far from a data center TPU, but it is the same idea: do the work where the data already is.


## 20. In light: a matrix multiply with no wires

A beam splitter mixes two beams in a chosen proportion. A mesh of them can carry out any matrix that keeps the total energy, and any other matrix by adding attenuators.

Activation functions need light to act on light, which is weak. The 2024 chip turns a little of the light into current and back on the chip itself.

Do not confuse this with the optical switches in Google's TPU v4 pods. Those steer light between chips. They do no arithmetic.


## 21. Why is your TPU still a grid of ordinary cells?

This table is our own argument, put together from this course, not a published comparison.

SRAM-based arrays can be rewritten quickly and do not wear out, so the second row counts mostly against resistive memories and flash.

If this changes, it will probably start with the digital kind, because a chip company can design, verify and test it with the tools it already has.


## 22. What you can and cannot build at home

You could wire a small crossbar from resistors on a breadboard: four rows, one column, and a multimeter set to microamperes. It is a nice afternoon project, and not part of the lab.


## 23. Lab 8: multiply inside a memory

Do Part A on paper first for one weight and one input. Write the four cell values and the correction term, and check them by hand.

In Part C, test -128 times -128 on every row early. In Part D, start with one cell and check the current with Ohm's law.


## 24. Check yourself

Answer these on your own before moving on.


## 25. Sources and further reading

The converter, cell error and wire results are ours, from the Lab 8 code. MIT 6.5930 has a lab on compute in memory that uses its own tools.

