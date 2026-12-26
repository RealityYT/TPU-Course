# Optional unit: Mapping: speaker notes

## 1. Mapping




## 2. This week

The same split appears in the literature: the dataflow inside the array, and the loop nest around it.


## 3. Writing the job as an Einsum

A transformer is mostly Einsums like the first and third, plus element-wise work.


## 4. Inside the grid: the dataflow

The optional systolic arrays unit derives all three from the loop nest and has you build an output-stationary cell.


## 5. The problem: the matrix is bigger than the chip

Any of the six orders of the three tile loops gives the right answer.


## 6. Reuse depends on which loop is inside

This is the central fact of the week. Work the next example until it is obvious.


## 7. Worked example: order n, k, m

Check: C is 1 M entries of 4 bytes = 4 MB. Four writes and three reads = 7 x 4 MB = 28 MB.


## 8. Move k inside: order n, m, k

A is now read 4 times, once for each m-tile, which costs much less than what C saved.


## 9. The general count

The lab asks you to turn this into code and check it against a simulator that walks the loops. Watch the case of a loop that runs once.


## 10. Tile size pulls two ways

The best tiles are usually unequal: the tensor that is repeated gets a small tile, the reused one a large tile.


## 11. Intensity, again

This is the classic I/O lower bound for matrix multiplication (Hong and Kung, 1981). The bars show the scaling only, with the constant set to 1.


## 12. Compute and memory run at the same time

The lab scores mappings by time. Energy would be a different score: bytes matter even when they do not slow anything down.


## 13. Searching the space

Timeloop (Parashar and others, 2019) is an analytical model of exactly this kind with a search on top. Interstellar (Yang and others) shows that with good tiles, many dataflows do about equally well.


## 14. Convolution has more loops

The overlap of input windows gives extra reuse that matrix multiply does not have.


## 15. The mapping lab: model, then search

Predict the winning order for each of the three layers before you run the search.


## 16. Check yourself

Answer these on your own before moving on.


## 17. Sources and further reading



