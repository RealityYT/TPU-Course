# Week 4: Vector unit and transformers: speaker notes

## 1. Vector unit and transformers




## 2. This week




## 3. What happens besides multiplying

The first four are in the lab. The last two need several passes and reductions across a vector.


## 4. A vector unit is many simple lanes

TPU v2 onward has a 128-wide vector unit beside each matrix unit, sharing the same on-chip memory.


## 5. Saturate, do not wrap




## 6. Any function of 8 bits is a table

For 16-bit formats the table would be too big, so hardware uses piecewise approximation instead.


## 7. Pooling needs memory of the row above




## 8. A transformer block

Vaswani and others, Attention Is All You Need, 2017.


## 9. Counting the work: model width d, sequence n

Exact constants depend on the model. The point is the ratio: grid work grows with d squared, vector work with d.


## 10. A worked ratio

These are estimates with round factors and ignore memory stalls. Real shares depend on the design. That the non-matrix share is large is the finding of the full-stack transformer paper.


## 11. Making softmax cheaper




## 12. In TPU v1




## 13. Lab 4: one lane




## 14. Check yourself

Answer these on your own before moving on.


## 15. Sources and further reading



