# Build your first GPU: Labs C1 and G0: speaker notes

## 1. Build your first GPU

Work through these slides with your tools open. Lab C1 comes first because it takes about 4 hours and shows you where all your Verilog is heading. Lab G0 takes about 24 hours. You need the four starter files, Vivado, and Linux or WSL 2 for the chip tools. The hours are my estimates. I ran Lab C1 myself, but I have not built the full Lab G0 design.


## 2. Two labs, two things you can show

If you have not watched the pipelining, SIMD and GPU lectures in the bridge yet, you can still do Lab C1 now. Do watch them before Lab G0. The concepts deck, How GPUs work, covers the ideas you need for G0.


## 3. The same Verilog can become an FPGA design or a chip

This is the bridge from what you know to VLSI. An FPGA is a finished chip full of configurable logic, so Vivado only chooses settings. A chip flow decides where every gate goes and what shape every wire has. That is why chip tools also need steps that Vivado never shows you: a power grid, a clock tree, and checks that the shapes can be manufactured.


## 4. The starter lane is one eighth of your GPU’s arithmetic

Open lane.v beside this slide. Find the three parts: the first always block registers the inputs, the case statement does the arithmetic, and the last always block registers the result. Notice that y only changes when both valid and active are 1. The multiply takes only the low 8 bits of each input and gives a signed 16-bit product, which is what the matrix program needs.


## 5. Lab C1, step 1: test the lane before anything else

Icarus Verilog is a free simulator, and iverilog and vvp are its two commands. The test bench drives random operations, inputs, valid and active bits, and compares every written result with a reference. It also checks that nothing is written when the lane is inactive. A fault that reaches the layout stage costs you minutes. One that reached a factory would cost months, so chip teams spend more effort on testing than on design.


## 6. Step 2: run the flow and follow its seven steps

LibreLane runs about 77 small steps, which group into these seven. The full run took about 6 minutes on a 4-core machine. The first run also downloads the process files. Each numbered folder inside runs shows one small step, so you can open the design at any stage. For each of the seven, write one line on what changed. That is the done-when test for this lab.


## 7. Step 3: open the layout you made

Open it with the README’s OpenInKLayout command and turn layers on and off. The horizontal bands are rows of standard cells. The colored lines above them are metal layers, and neighboring layers run in different directions so they can cross. Find the flip-flops, find the clock buffers, and find the power stripes. The measurements here are from the run with a 10 ns clock, so yours will differ a little.


## 8. Step 4: ask whether signals arrive before the clock

The tools check every path from one flip-flop to the next. A path must finish before the next clock edge, or the wrong value is stored. No two chips from a factory are identical, so the tools repeat the check at several corners: slow, typical and fast transistors, combined with different voltages, temperatures and wire thicknesses. You promise customers the slow number. Problem 5.6 in the course asks you to turn these numbers into clock speeds.


## 9. Step 5: a slower clock alone does not fix it

All six layouts had zero design rule errors and matched the circuit. The only failures were timing on slow chips. I first expected 12 ns to pass, because the 10 ns run needed only 11.53. It failed, and so did 14 and 16, by about the same amount each time. The reason is in the third column: typical chips had plenty of slack, so the tools saw nothing to fix. The setting PNR_CORNERS in config.json names the chip condition to design for, and the slack margin setting keeps some time in reserve for wiring delays the tools can only estimate early on. To repeat the failure yourself, delete those two lines.


## 10. Lab G0: the GPU you will build

Eight copies of the lane you just laid out do the arithmetic. Everything else exists to keep them fed. The one-instruction-per-warp rule is the key simplification. A CPU needs forwarding and stall logic because one thread has several instructions in flight. Your GPU avoids the problem completely, and Lab G2 relaxes the rule later. At 83.33 MHz this design peaks at 667 million operations per second.


## 11. Build it in seven stages, and test each one alone

Resist the urge to write everything and then debug it. If stage 4 breaks and stage 3 passed, you know where to look. Keep every test and rerun all of them after each stage. A simple script that runs them and prints pass or fail will save you hours. Write each test before the block it checks.


## 12. Fifteen instructions are enough

You choose the encoding. This one is a suggestion: 4 bits cover 15 operations, 4 bits cover 16 registers, and the constant always sits in the low 16 bits. A branch has no result, so it compares rs1 and rs2 and uses the constant as its target. Write a small assembler in Python early, because hand-encoding programs gets old after three instructions. Your GPU does not need to match any real instruction set.


## 13. Store all four warps’ registers in one small memory

Switching warps costs nothing here, because it only changes two address bits. That is the hardware trick that lets a GPU change threads every cycle, while a CPU must save and restore registers. The memories are mostly empty, since 64 words of 32 bits is 2 Kbit in an 18 Kbit block. You could use the small memories built from LUTs instead. Try both and compare the Vivado utilization reports. Give each lane its own write enable so inactive lanes keep their old values.


## 14. Give each warp a turn, and skip the ones that wait

Read down any column from cycle 4 on: all four stages are busy, each with a different warp. Clear a warp’s busy bit when its instruction writes back, or when the memory port finishes its load. If you clear it one cycle late, four warps no longer fill the pipeline, and your measured speedup drops. That is a common first bug, and the cycle counter will show it.


## 15. The memory port handles three cases

This is the coalescing idea from the concepts deck, in its simplest form. The loop version needs only one comparator per lane and a register that holds the lanes still waiting. Keep the warp busy until the last lane is served. Merged reads are what make this program fast. Without them, each pass of the inner loop would need 16 port cycles instead of 2.


## 16. The matrix program’s inner loop is seven instructions

Check the count yourself: 4,096 threads divided by 8 per warp is 512 warp-sized jobs, times 64 passes, times 7 instructions, which is 229,376. The rest is setup before each loop and the store after it. All threads in a warp loop the same number of times, so there is no divergence in this program. Use the nested if test from stage 6 to exercise the stack.


## 17. Predict the speed before you measure it

The model assumes 4 cycles for ordinary instructions, 6 for loads, one instruction issued per cycle and the port rules on the earlier slide. Your Verilog may have different delays, so write your own prediction first, then explain any gap over 10%. If 4 warps come out less than 3 times faster, look for a busy bit cleared late or loads that fail to merge. The model is only a sketch. In Lab G1 you write a proper one.


## 18. Move it to your Urbana board

Get a serial link that sends one known byte working before you connect the GPU to it. If the board gives wrong answers while the simulation is right, check timing first, then reset, then whether the memory files were really loaded. The cycle counts should match the simulation exactly, because this version uses only on-chip memory. If they do not match, something in the design depends on an uninitialized value.


## 19. When it breaks, start with these

Find the first wrong value, not the last. Have the software model print every register write with the warp, lane, register and value, and have your Verilog print the same. Then compare the two files and look at the first line that differs. This turns a day of staring at waveforms into a few minutes, and it is how real GPU teams debug.


## 20. What to do this week, and where it leads

The strip at the bottom shows the later labs in the order the course schedules them. Blue ones change your GPU, and amber ones take a part of it to layout. By the end you will have a GPU core that you designed, measured and laid out.


## 21. Sources and links

All diagrams were drawn for this deck. The Lab C1 numbers come from runs I made with the same starter files you have. The Lab G0 numbers come from a software model.
