# Optional unit: Off-chip memory: speaker notes

## 1. Off-chip memory




## 2. This week

The midterm follows this week.


## 3. Bandwidth and latency are different things




## 4. Inside DRAM: rows and banks

Your GPU course covers DRAM scheduling in more detail: serving requests to the open row first.


## 5. From DDR3 to HBM

The Urbana figure assumes DDR3 at 650 MT/s on 16 bits, as used by the RealDigital and MIT reference designs; check your own controller settings. Other figures are from the TPU papers.


## 6. One request at a time wastes almost everything




## 7. Little’s law: keep enough in flight

The 500 ns is an example round-trip delay, chosen to show the scaling.


## 8. With fewer in flight

With L = 40, a round trip is 41 cycles in the lab’s model. The lab asks for the exact cycle count, including the last partial burst.


## 9. The DMA engine

TPU v1 had a DMA path for host data and a separate interface for weight memory.


## 10. Prefetch: fetch before you need

A CPU has to guess what to prefetch. Here there is nothing to guess.


## 11. The roofline, once more




## 12. Worked example

Your board is small enough that its DDR3 can feed it for most layers, but not for single-input fully connected ones.


## 13. The off-chip memory lab: a DMA engine

Predict the efficiency with 8 requests in flight before you run it.


## 14. Check yourself

Answer these on your own before moving on.


## 15. Sources and further reading



