# Week 5: Instructions and control: speaker notes

## 1. Instructions and control




## 2. This week




## 3. A small instruction set

The TPU v1 paper lists Read_Host_Memory, Read_Weights, MatrixMultiply/Convolve, Activate and Write_Host_Memory as the key ones.


## 4. Where an instruction comes from, and where it goes

These five are the main instructions the paper names. It mentions a few others, such as synchronization and configuration, without details.

Because the host sends the instructions, TPU v1 needs no instruction fetch, no branch logic and no program counter. The authors describe it as closer to a floating-point coprocessor than to a GPU.


## 5. Long instructions, short programs




## 6. Hazards: when order matters

These are the same three hazards as in a CPU pipeline, at the scale of whole buffers.


## 7. The hazard: using data before it exists

The multiply would have started at cycle 3 and now starts at 8, so the wait is 5 cycles.

The dangerous part is the silence. A CPU programmer never sees this because the hardware checks every register. An accelerator that skips the checks to save area has to get the order right some other way.


## 8. Option 1: hardware checks




## 9. Option 2: the compiler says so

Explicit dependency tokens appear in several accelerators, for example the VTA design in Apache TVM and the set and wait flags of some commercial AI cores.


## 10. Tokens are counting semaphores




## 11. A token is permission to start

The count can go above 1. If the load unit is ahead by two tiles the counter shows 2, and the matrix unit can start twice without waiting.

A counter has a largest value, so a unit that is far ahead must stop adding. That limit is part of the design, and it is a good corner case for your test plan: what happens on the exact cycle when the counter is full and both sides act at once?


## 12. Worked example

This is double buffering written as a program.


## 13. One queue per unit




## 14. Deadlock

The lab’s Part B rule satisfies this by construction.


## 15. Deadlock: everyone is waiting politely

Follow the arrows: the matrix unit cannot finish until the activation unit empties an accumulator. The activation unit has nothing to do until the dispatcher sends its instruction. That instruction is stuck behind one for the matrix unit, whose queue is full.

A simulation of this does not crash. It simply stops making progress, so a test bench needs a timeout. In an on-chip network the same circle can form between routers.


## 16. Option 3: no checks at all

Removing DRAM from the chip is one way to get fixed timing: Groq uses on-chip SRAM only.


## 17. How much does overlap buy?




## 18. Overlap in numbers: 72 cycles become 44

Check it by hand. Loads end at 8, 16 and 24. Multiplies run 8 to 18, 18 to 28 and 28 to 38. Activations run 18 to 24, 28 to 34 and 38 to 44.

The total for n jobs is 24 + 10 × (n - 1). At n = 3 that is 44. The gain is limited by the slowest unit, so speeding up loading would change nothing here.


## 19. In TPU v1

Your dispatcher’s three units play the roles of these data movers and compute units.


## 20. Lab 4: dispatcher and tokens




## 21. Check yourself

Answer these on your own before moving on.


## 22. Sources and further reading



