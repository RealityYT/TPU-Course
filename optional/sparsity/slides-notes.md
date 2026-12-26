# Optional unit: Sparsity: speaker notes

## 1. Sparsity




## 2. This week




## 3. Two different savings

Eyeriss gates its multipliers on zeros. Designs that skip include SCNN and EIE.


## 4. Where the zeros come from

Known-in-advance zeros are the ones a compiler can use.


## 5. Why scattered zeros do not help a grid

0.9^16 = 0.185; 0.9^64 = 0.0012; 0.99^16 = 0.851; 0.99^64 = 0.526.


## 6. Make the zeros line up

The lab’s Part B is the last two.


## 7. Representing a sparse matrix

Indices cost memory traffic too: at 50% zeros with 8-bit values, a 4-bit index per value removes most of the gain.


## 8. Break-even

1/(1+1.5) = 0.4. The overhead figure is an example.


## 9. Uneven work

Load balancing hardware, or balanced pruning that keeps the same number per row, both address this.


## 10. Embeddings are the other kind of sparsity

Figures from the TPU v4 paper.


## 11. Sparse attention and experts




## 12. The sparsity lab: gate, then pack




## 13. Check yourself

Answer these on your own before moving on.


## 14. Sources and further reading



