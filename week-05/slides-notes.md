# Week 5: Instructions and control: speaker notes

## 1. Instructions and control




## 2. This week




## 3. A small instruction set

The TPU v1 paper lists Read_Host_Memory, Read_Weights, MatrixMultiply/Convolve, Activate and Write_Host_Memory as the key ones.


## 4. Long instructions, short programs




## 5. Hazards: when order matters

These are the same three hazards as in a CPU pipeline, at the scale of whole buffers.


## 6. Option 1: hardware checks




## 7. Option 2: the compiler says so

Explicit dependency tokens appear in several accelerators, for example the VTA design in Apache TVM and the set and wait flags of some commercial AI cores.


## 8. Tokens are counting semaphores




## 9. Worked example

This is double buffering written as a program.


## 10. One queue per unit




## 11. Deadlock

The lab’s Part B rule satisfies this by construction.


## 12. Option 3: no checks at all

Removing DRAM from the chip is one way to get fixed timing: Groq uses on-chip SRAM only.


## 13. How much does overlap buy?




## 14. In TPU v1

Your dispatcher’s three units play the roles of these data movers and compute units.


## 15. Lab 5: dispatcher and tokens




## 16. Check yourself

Answer these on your own before moving on.


## 17. Sources and further reading



