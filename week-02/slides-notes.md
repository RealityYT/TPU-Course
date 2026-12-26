# Week 2: Number formats: speaker notes

## 1. 8-bit numbers and activation




## 2. This week in one picture

Last week the grid multiplied 8-bit integers and added them into wide sums. We did not say where those integers came from. This week does.


## 3. A neural network is layers of weighted sums

Count the lines: 4 inputs × 3 hidden values is 12 weights, and 3 × 2 is 6 more. A layer's weights form a table, which is why the chip sees each layer as a matrix multiplication.

The hidden values are the outputs of the first layer and the inputs of the second. They are called hidden only because nobody outside the network sees them.

ReLU turns negative sums into 0. Without a step like it between the layers, two layers of multiply and add would be equal to one, so the extra layer would add nothing.

Lab 2: 64 × 16 + 16 × 10 = 1,184 weights. Each sum also adds one constant, called a bias, which is not drawn.


## 4. Weights are a pattern, and the sum is a score

Do both sums by hand. Left side: 9 + 0 + 9 + 0 = 18. Top row: 9 + 0 - 9 + 0 = 0.

This is exactly last week's grid. The four pixels are the a_in values, one per row. Each set of weights fills one column, and the score is the sum that leaves the bottom of that column.

Weights in a trained network are found by training and are often not as tidy as these two patterns.


## 5. Training: the error tells each weight how to move

The right answer is never stored as a weight. It is only used to measure how wrong the output was.

Work the first row: the output is 2 × 1 = 2, the error is 2 - 10 = -8, and the change is -0.1 × -8 × 2 = 1.6. The next weight is 2.6. After four changes the weight is about 4.48.

The rule is gradient descent on half the squared error: the slope with respect to the weight is error × input.

For a picture of a 7, the right answer is a list of ten targets: 1 for the digit 7 and 0 for the others. With several layers, the error is passed backward from the last layer to the first so that every weight gets its own change. That is backpropagation. Training is done in floating point because the changes become very small.


## 6. Where the 8-bit work happens in the chip

Follow the loop once. An 8-bit input leaves the buffer, meets an 8-bit weight in the grid, and joins a 32-bit sum in the accumulators. Before that sum can become an input to the next layer it has to shrink back to 8 bits.

In TPU v1 the shrinking and the activation function sit side by side after the accumulators, so this lab builds them together. The TPU paper does not describe the circuit, so the split into two boxes is ours.


## 7. Two layers take turns on the same grid

This is the previous slide unrolled in time. There is one matrix unit, drawn twice because it is used twice.

The values have to be back at 8 bits before pass 2, because each cell multiplies an 8-bit input by an 8-bit weight. A 32-bit sum would not fit, and it would take four times the space in the buffer.

The last layer is not rescaled here. The program only needs to know which of the ten sums is largest.


## 8. Smaller numbers make a big grid affordable

1.31 divided by 0.07 is about 19.

Multiplier size grows roughly with the square of the fraction width, so cutting 23 fraction bits to 7 saves much more than half. The exponent only needs an adder, so keeping all 8 exponent bits is cheap.

Because the exponent is unchanged, converting FP32 to bfloat16 means dropping the low 16 bits, with rounding if you want better accuracy.

TPU v1 was int8 only and could not train. TPU v2 brought bfloat16 and training. Newer chips add FP8 and FP4 as well.

On the Urbana, one DSP block does one int8 multiply-add easily, which is why the lab uses int8.


## 9. Floating point: sign, exponent, fraction

A floating-point value is (-1)^sign x 1.fraction x 2^(exponent - bias). The steps between neighbours grow with the size of the number, so relative error is roughly constant. Integers have a constant absolute step, so relative error is large for small values. FP8 E4M3 is from Micikevicius and others, FP8 Formats for Deep Learning, 2022.


## 10. A scale turns integers into real numbers

The lab uses symmetric scales throughout. With a zero point, a matrix product grows three extra terms: each needs a row or column sum. Those can often be folded into the bias ahead of time. Jacob and others, 2017, work this out.


## 11. Quantizing turns a smooth line into stairs

The drawing has 8 stairs so you can see them; int8 with a symmetric scale has 255, from -127 to 127.

The largest error is at the edge between two stairs, where the true value sits exactly halfway. That is why choosing the scale is the whole game: the number of stairs is fixed, so the only thing you control is how much range they have to cover.


## 12. Worked example: quantize three weights

This is why the choice of what shares a scale matters. Ask: what happens to the third weight if the first had been 12.7?


## 13. What shares a scale

Per-block scaling is the idea behind the Microscaling formats (Rouhani and others, 2023). It does not fit the grid as neatly, because one column then adds products with different scales.


## 14. One large weight spoils the steps for all the others

Both lines are drawn for the same stretch of values, so more ticks means finer steps.

Check the numbers: 1.27 / 127 = 0.01 and 12.7 / 127 = 0.1. With the coarse step 0.34 / 0.1 = 3.4, which rounds to 3 and reads back as 0.3. The small weight 0.034 becomes 0.34 of a step and rounds to zero, so it is lost completely.


## 15. Scales multiply, so the bias has to match

This is the step people most often get wrong in the lab. If the bias used its own int8 scale, you would need a multiply before adding it.


## 16. Why the sum needs 32 bits

The bits needed are about 14 (product magnitude) + log2(number of terms) + 1 sign bit. The TPU v1 grid has 256 rows, and its accumulators are 32 bits wide.


## 17. Sums need 32 bits, then shrink back to 8

16,384 is 2 to the 14th. The largest signed 32-bit number is 2 to the 31st minus 1. Divide and you get 131,071 worst-case products, far more than any normal layer sums.

The scale step uses no floating point: multiply the 32-bit sum by a 32-bit integer, then shift right with rounding. The paper by Jacob and others, linked in the sources, gives the exact arithmetic.

A common bug, in this lab too, is keeping only 16 bits of the sum. Small tests pass and large ones fail by exactly 65,536.

The activation function, such as ReLU, usually becomes part of the clamp.


## 18. Worked example: one column, then back to 8 bits

Only three cells are shown; a real column has one cell for every weight in it. All the inputs and weights fit in 8 bits, but the products and the sum do not.

The factor 0.0025 is chosen beforehand from how large the sums get. Hardware has no decimals, so it multiplies by a whole number and then drops bits.

Rounding is done by adding half of 2 to the 23rd before shifting. A result above 127 would become 127, and below −128 would become −128.


## 19. Getting back to 8 bits

Keeping m between 2^14 and 2^15 means it always carries 15 significant bits, whatever the size of the factor. The relative error of the factor is then at most 2^-15.


## 20. Worked example: the factor 0.0028

Python has math.frexp, which returns the mantissa and exponent directly. Watch the corner case where rounding the mantissa gives 32768: halve it and subtract one from the shift.


## 21. The hardware: one multiply, one add, one shift, one clamp

One rescale unit per grid column runs at the same rate as the column produces sums. In the TPU this stage sits with the activation unit, after the accumulators.


## 22. Rounding is not a detail

In the lab, try truncation and watch the accuracy. In a two-layer network the effect is small. In a deep one it is not.


## 23. Choosing the scale of the hidden values

The lab uses the maximum over 200 pictures. If the accuracy test had failed, clipping would be the next thing to try.


## 24. Where the error comes from

This is a real advantage over floating point for checking hardware: the int8 grid and the Python model must agree on every bit.


## 25. One picture through the lab’s integer network

64 × 16 = 1,024 and 16 × 10 = 160, so 1,184 multiply-adds in total. Lab 2 part C uses 500 pictures: 500 × 16 = 8,000 rescales.

Every integer sum carries the scale input scale × weight scale. Comparing the ten outputs needs no rescale because they all share one scale, and multiplying all of them by the same positive number would not change which is largest.


## 26. Training is different

Newer TPUs also support int8 and FP8. The course lab hardware stays with int8.


## 27. What happens besides multiplying

The first four are in the lab. The last two need several passes and reductions across a vector.


## 28. One activation lane: four answers, one choice

All four units see the input every cycle and compute something. The operation code only chooses which answer reaches the output register. That is the usual hardware habit: compute in parallel, then select.

Three of the four answers depend only on the current input. Max pooling is different, because it has to remember values from the row above, and that is where most of the work in Lab 2 part D goes.


## 29. Saturate, do not wrap




## 30. Any function of 8 bits is a table

For 16-bit formats the table would be too big, so hardware uses piecewise approximation instead.


## 31. Pooling needs memory of the row above




## 32. Max pooling, pixel by pixel

Walk through it with your finger on the pixels, left to right, top row first.

Row 0: 3 and 9 arrive, keep 9. Then 4 and 1, keep 4. Row 1: 5 and 2 arrive; the best of this pair is 5, and the stored 9 is larger, so 9 comes out. Then 8 and 7 beat the stored 4, so 8 comes out.

The maximum is safe to take early because max(a, b, c, d) = max(max(a, b), max(c, d)). An average would need sums, so its entries would have to be wider.


## 33. In TPU v1




## 34. Lab 2: rescale, then activate

Predict the accuracy loss before running part B. The pictures are generated by the lab itself, so nothing needs downloading.


## 35. Check yourself

Answer these on your own before moving on.


## 36. Sources and further reading

Read the first of these for your one-page note this week.

