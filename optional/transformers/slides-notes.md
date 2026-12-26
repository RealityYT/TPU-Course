# Transformers and the vector unit: speaker notes

## 1. A transformer block

Vaswani and others, Attention Is All You Need, 2017.


## 2. Counting the work: model width d, sequence n

Exact constants depend on the model. The point is the ratio: grid work grows with d squared, vector work with d.


## 3. A worked ratio

These are estimates with round factors and ignore memory stalls. Real shares depend on the design. That the non-matrix share is large is the finding of the full-stack transformer paper.


## 4. Making softmax cheaper



