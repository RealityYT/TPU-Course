# Problem set 4: Control and compilers

Covers units 8 to 10. Show your reasoning.

1. **Tokens.** A program is: (1) copy: load X; (2) grid: multiply X into acc; (3) vector: post acc into Y; (4) copy: load X again with new data; (5) grid: multiply X into acc; (6) copy: store Y. List every dependence between different units, and the tokens needed.
2. **Pipelining.** Each tile needs 100 cycles of copy, 120 of grid and 40 of vector work. How long for 10 tiles with no overlap? With full overlap?
3. **Vector share.** d = 1024, sequence 256, 16 heads. Using the week 9 estimates, a 128 × 128 grid and a 128-wide vector unit, what share of the time is vector work?
4. **Fusion.** A layer's output is 64 KB. Running multiply and ReLU as two separate operations stores it to off-chip memory and loads it back in between. At 16 GB/s, how much time does fusing them save?
5. **Buffer allocation.** Three tensors live during time steps A: 0–3, B: 2–5, C: 4–7, with sizes 40, 30 and 40 KB. What is the smallest buffer that holds them, and where does each go?
