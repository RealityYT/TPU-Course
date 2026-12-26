# Optional unit: Arithmetic circuits: speaker notes

## 1. Arithmetic circuits




## 2. This week

Week 1 drew the cell down to transistors. This week is about how the cost of those parts grows, and what to do about it.


## 3. The full adder is the unit of cost

The transistor-level full adder from week 1 uses 28 transistors.


## 4. Ripple carry: small and slow

Carry-lookahead and prefix adders compute carries in about log2(W) steps at the price of more gates and wiring. FPGAs have a dedicated fast carry chain, which makes plain ripple addition hard to beat there.


## 5. Carry-save: do not propagate until the end

For 8 partial products: 8 -> 6 -> 4 -> 3 -> 2, four levels of full adders, then one carry-propagating add.


## 6. A multiplier is a square of AND gates

This is the whole reason multiplier cost grows with the square of the width, while adder cost grows linearly.


## 7. Signed numbers: the top bit counts negative

Why it works: -x = (NOT x) + 1 - 2 for a single bit treated at weight w means -w·x = w·(NOT x) - w. Summing all the -w terms over the row and column gives the two constants.


## 8. Booth recoding halves the rows

You do not need Booth for the lab. Synthesis tools use it when it pays.


## 9. How cost grows with width

These are the numbers area.py prints. They are gate counts, not silicon area, so treat the ratios as the result and not the absolute values. A real FP32 multiplier also needs exponent logic, normalization and rounding.


## 10. What floating point adds around the multiplier

Norrie and others, The Design Process for Google’s Training Chips: TPUv2 and TPUv3, 2021, describe the choice of bfloat16 multiplication with FP32 accumulation.


## 11. The clock period is set by the longest path

In the week 1 lab, Vivado’s timing report names the start and end registers of this path.


## 12. Pipelining: cut the path with a register

The optional layout, power and cost unit does this and measures the result. The catch: the accumulation loop itself cannot be freely pipelined, because the sum must be back before the next value needs it. In a systolic column the sum only moves forward, which avoids that problem.


## 13. The FPGA gives you multipliers already built

The XC7S50 has 120 DSP48E1 blocks. The 25-bit port is the one we will pack.


## 14. Packing two products

Because an input value is multiplied by the weights of two neighbouring cells, two cells can share one DSP block. Packing chains of accumulated products needs spare guard bits, which limits how many sums can be added before correcting.


## 15. Worked example

Check the arithmetic by hand once. 1,376,241 = 20 x 65536 + 65521, and 65521 is -15 in 16-bit two’s complement.


## 16. The arithmetic circuits lab: build one, then pack two

Do the 4 x 4 partial products on paper before part A.


## 17. Check yourself

Answer these on your own before moving on.


## 18. Sources and further reading

The last of these covers adders and multipliers in more depth.

