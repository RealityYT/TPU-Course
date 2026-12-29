# Week 2: Number formats: speaker notes

## 1. 8-bit numbers and activation




## 2. Why this week: the same answers from a much cheaper chip

Last week the grid multiplied 8-bit integers and added them into wide sums. We did not say where those integers came from. This week does.

17 times: 1.69 pJ for a 32-bit float multiply-add against 0.10 pJ for the 8-bit one with a 32-bit sum. A later slide works it out.

Memory matters as much as arithmetic. Week 3 shows that TPU v1 spent much of its time waiting for weights, and 8-bit weights arrive four times faster than 32-bit ones.

Training usually stays in floating point. TPU v1 only runs networks that are already trained.

The zero point, bias and rescaling steps follow Jacob and others, 2017, more closely than the textbook.


## 3. Neural networks on a chip




## 4. A neural network is layers of weighted sums

Count the lines: 4 inputs × 3 hidden values is 12 weights, and 3 × 2 is 6 more. A layer's weights form a table, which is why the chip sees each layer as a matrix multiplication.

The hidden values are the outputs of the first layer and the inputs of the second. They are called hidden only because nobody outside the network sees them.

ReLU turns negative sums into 0. Without a step like it between the layers, two layers of multiply and add would be equal to one, so the extra layer would add nothing.

Lab 2: 64 × 16 + 16 × 10 = 1,184 weights. Each sum also adds one constant, called a bias, which is not drawn.


## 5. Weights are a pattern, and the sum is a score

Do both sums by hand. Left side: 9 + 0 + 9 + 0 = 18. Top row: 9 + 0 - 9 + 0 = 0.

This is exactly last week's grid. The four pixels are the a_in values, one per row. Each set of weights fills one column, and the score is the sum that leaves the bottom of that column.

Weights in a trained network are found by training and are often not as tidy as these two patterns.


## 6. Where the weights come from

The question "do the training data or the training result decide the weights?" has one answer: the weights are the training result, and the data shape them.

The network starts with random weights and guesses badly. Each guess is compared with the known answer, and every weight moves a little. The next slide does this for one weight.

After training the weights normally stay fixed. Using the finished network is called inference, and that is all TPU v1 does.

The picture data themselves are not stored in the weights file as pictures. What is kept is the numbers they led to.

Because training is the expensive part, the weights file is the valuable part: whoever has the weights, the network's design and enough chips can run the model without training it.


## 7. Training: the error tells each weight how to move

The right answer is never stored as a weight. It is only used to measure how wrong the output was.

Work the first row: the output is 2 × 1 = 2, the error is 2 - 10 = -8, and the change is -0.1 × -8 × 2 = 1.6. The next weight is 2.6. After four changes the weight is about 4.48.

The rule is gradient descent on half the squared error: the slope with respect to the weight is error × input.

For a picture of a 7, the right answer is a list of ten targets: 1 for the digit 7 and 0 for the others. With several layers, the error is passed backward from the last layer to the first so that every weight gets its own change. That is backpropagation. Training is done in floating point because the changes become very small.


## 8. Where the 8-bit work happens in the chip

Follow the loop once. An 8-bit input leaves the buffer, meets an 8-bit weight in the grid, and joins a 32-bit sum in the accumulators. Before that sum can become an input to the next layer it has to shrink back to 8 bits.

In TPU v1 the shrinking and the activation function sit side by side after the accumulators, so this lab builds them together. The TPU paper does not describe the circuit, so the split into two boxes is ours.


## 9. Two layers take turns on the same grid

This is the previous slide unrolled in time. There is one matrix unit, drawn twice because it is used twice.

The values have to be back at 8 bits before pass 2, because each cell multiplies an 8-bit input by an 8-bit weight. A 32-bit sum would not fit, and it would take four times the space in the buffer.

The last layer is not rescaled here. The program only needs to know which of the ten sums is largest.


## 10. Number formats




## 11. Smaller numbers make a big grid affordable

1.31 divided by 0.07 is about 19.

Multiplier size grows roughly with the square of the fraction width, so cutting 23 fraction bits to 7 saves much more than half. The exponent only needs an adder, so keeping all 8 exponent bits is cheap.

Because the exponent is unchanged, converting FP32 to bfloat16 means dropping the low 16 bits, with rounding if you want better accuracy.

TPU v1 was int8 only and could not train. TPU v2 brought bfloat16 and training. Newer chips add FP8 and FP4 as well.

On the Urbana, one DSP block does one int8 multiply-add easily, which is why the lab uses int8.


## 12. Example: the energy for one AlexNet picture

Do one line by hand: 0.07 pJ for the multiply plus 0.03 pJ for a 32-bit integer add is 0.10 pJ. Times 666 million is 66.6 million pJ, which is 0.067 mJ. For FP32, 1.31 + 0.38 = 1.69 pJ, which gives 1.13 mJ.

The int8 line uses a 32-bit add because the sum is 32 bits wide, as in the grid.

The multiply-add count is for the convolution layers only. AlexNet's fully connected layers add more weights but few multiply-adds.


## 13. Floating point: sign, exponent, fraction

A floating-point value is (-1)^sign x 1.fraction x 2^(exponent - bias). The steps between neighbours grow with the size of the number, so relative error is roughly constant. Integers have a constant absolute step, so relative error is large for small values. FP8 E4M3 is from Micikevicius and others, FP8 Formats for Deep Learning, 2022.


## 14. Example: one byte, four meanings

The survey is by the textbook's authors. Its Figure 38 shows this byte with 3 and with 9 fraction bits: 102 / 8 = 12.75 and 102 / 512 = 0.19921875.

For the FP8 row, split the byte as 0, 1100, 110. The exponent is 12 - 7 = 5 and the fraction is 1 + 6/8 = 1.75, so the value is 1.75 × 32 = 56. Its neighbour is 1.875 × 32 = 60, a step of 4.

The textbook repeats this figure as Figure 7.9. Use the book for its 32-bit float example: the survey printed a wrong value there, and the book corrects it to about -1.11 × 10^-16.


## 15. Scale, bias and zero point




## 16. A scale is the size of one step

Think of the scale as a unit of measurement. A length of 0.80 m and one of 80 cm are the same length. Only the unit changed, and in the smaller unit the number is whole.

Try one: with a scale of 0.02, how is 0.50 stored? 0.50 / 0.02 = 25.

When the division does not come out whole, we round, and that is where the error comes from. The next slides look at that error.

Reach: with a scale of 0.02 the largest value is 127 × 0.02 = 2.54.


## 17. Quantizing turns a smooth line into stairs

The drawing has 8 stairs so you can see them; int8 with a symmetric scale has 255, from -127 to 127.

The largest error is at the edge between two stairs, where the true value sits exactly halfway. That is why choosing the scale is the whole game: the number of stairs is fixed, so the only thing you control is how much range they have to cover.


## 18. Example: quantize eight numbers by hand

Try this one with a pencil before looking at the rows.

8 is exactly halfway. The book sends it down to 6. Sending it to 10 gives the same error.

If you check this against the book: it states an average squared error of 0.625 for this example, but its own numbers give 9 / 8 = 1.125. We think the book has a misprint, so the slide shows the value you get by working it out.

The last line: the levels cover 0 to 16, and 16 / 256 = 0.0625.


## 19. How to choose the scale: three weights

The rule in one line: scale = largest magnitude / 127. The lab uses this rule for the weights.

Ask yourself: what happens to the second weight if the first had been 12.7? The scale becomes 0.1, so -0.404 is stored as -4 and reads back as -0.4. The error is the same here by luck, but the third weight and anything below 0.05 is lost.


## 20. One large weight spoils the steps for all the others

Both lines are drawn for the same stretch of values, so more ticks means finer steps.

Check the numbers: 1.27 / 127 = 0.01 and 12.7 / 127 = 0.1. With the coarse step 0.34 / 0.1 = 3.4, which rounds to 3 and reads back as 0.3. The small weight 0.034 becomes 0.34 of a step and rounds to zero, so it is lost completely.


## 21. What shares a scale

Per-block scaling is the idea behind the Microscaling formats (Rouhani and others, 2023). It does not fit the grid as neatly, because one column then adds products with different scales.


## 22. Example: one scale per layer against one per channel

This is the previous slide on a real network. MobileNet goes from 70.9% to 0.1%, which is no better than guessing among 1,000 classes, and one scale per channel brings it back to 70.3%.

Both 8-bit columns use zero points for the weights, so the only difference between them is how many values share a scale. Activations use one scale per layer in both.

MobileNet is built from depthwise convolutions, where each filter sees a single channel, so its channels can end up with very different ranges. Optional week 7 looks at those layers.


## 23. A bias is a fixed number added to every sum

Some people find it easier to see a bias as a threshold: how much evidence a sum needs before it counts.

In the grid the bias is not a multiply. It is one extra number added to the sum in the accumulator.

The next slide does this same calculation with whole numbers only, so keep 0.38 in mind.


## 24. The same sum in whole numbers

It is the same reason you cannot add 5 cm to 3 m and call it 8.

The rule for the lab: scale of the bias = scale of the inputs × scale of the weights. Then divide the real bias by that scale and round.

The steps are so small that the bias does not fit in 8 bits: 1,250 is already too large. That is why a bias is stored with 32 bits, the same width as the sum.

A common mistake is to store the bias with the scale of the inputs. Here that would give 25 instead of 1,250, and the result would be 675 × 0.0002 = 0.135, which is wrong.


## 25. A zero point slides the ruler so no codes are wasted

A zero point is worth having only when the values are lopsided. Weights are usually spread evenly on both sides of zero, so they are normally stored without one.

Without a zero point: 2.55 / 127 is about 0.02. With one: 2.55 / 255 = 0.01. The steps are half as wide, so the rounding error is halved too.

With zero point 0 the formula is the one from the start of this section: real value = scale × stored integer.


## 26. Optional detail: what a zero point costs

Check: 27,000 - 30,720 - 30,000 + 30,720 = -3,000.

The weights are fixed before the chip runs, so everything that depends only on weights and zero points can be folded into the bias. The sum of the inputs changes with every picture, so that part has to be computed while running.

Jacob and others make the same point for whole matrices: for N by N matrices, the row and column sums cost on the order of N squared additions, against N cubed for the products, so the overhead is small. Lab 2 uses zero point 0 everywhere, so all three extra parts disappear.


## 27. Scale, bias and zero point side by side

If one of these four is still unclear, go back to its slide before starting the next section, because that section uses all but the zero point.

"Chosen after training" is the simple method used in Lab 2. Some methods adjust the scales during training as well.


## 28. From 32 bits back to 8




## 29. Why the sum needs 32 bits

The bits needed are about 14 (product magnitude) + log2(number of terms) + 1 sign bit. The TPU v1 grid has 256 rows, and its accumulators are 32 bits wide.


## 30. Example: how wide the sum gets in three real networks

An 8-bit times an 8-bit number needs 16 bits. Doubling the number of terms can add one bit, so the extra bits are the base-2 logarithm of the number of products, rounded up.

VGG-16: 25,088 is 7 × 7 × 512 and is below 2 to the 15th, 32,768. GoogLeNet: 1,728 is below 2,048, 2 to the 11th.

24-bit accumulators would be too narrow for all three if every product were at its largest. In practice positive and negative products partly cancel, and some chips use narrower sums on purpose.


## 31. Sums need 32 bits, then shrink back to 8

16,384 is 2 to the 14th. The largest signed 32-bit number is 2 to the 31st minus 1. Divide and you get 131,071 worst-case products, far more than any normal layer sums.

The scale step uses no floating point: multiply the 32-bit sum by a 32-bit integer, then shift right with rounding. The paper by Jacob and others, linked in the sources, gives the exact arithmetic.

A common bug, in this lab too, is keeping only 16 bits of the sum. Small tests pass and large ones fail by exactly 65,536.

The activation function, such as ReLU, usually becomes part of the clamp.


## 32. Getting back to 8 bits is a change of unit

Like converting 1,900 mm to 190 cm: the length stays the same and the count gets smaller.

Work the factor: 0.01 × 0.02 / 0.01 = 0.02. Then 1,900 × 0.02 = 38.

The scale of the outputs is found by running a few sample pictures and looking at the largest value that appears. Section 5 comes back to that.


## 33. Worked example: one column, then back to 8 bits

Only three cells are shown; a real column has one cell for every weight in it. All the inputs and weights fit in 8 bits, but the products and the sum do not.

The factor 0.0025 is chosen beforehand from how large the sums get. Hardware has no decimals, so it multiplies by a whole number and then drops bits.

Rounding is done by adding half of 2 to the 23rd before shifting. A result above 127 would become 127, and below −128 would become −128.


## 34. A factor without decimals: 0.0028

2^23 means 23 doublings, 8,388,608. Fewer doublings give a smaller whole number and a cruder factor: 0.0028 × 2^10 is 2.87, and rounding that to 3 would be off by 5%.

Stopping between 16,384 and 32,767 means the number always has 15 useful bits, so the relative error is at most about 1 in 32,768.

The last line is the formula you build in Lab 2. >> means shift right, which drops bits.

In Python, math.frexp gives the number of doublings directly. Watch the corner case where rounding gives 32,768: halve it and subtract one from the shift.


## 35. The hardware: one multiply, one add, one shift, one clamp

One rescale unit per grid column runs at the same rate as the column produces sums. In the TPU this stage sits with the activation unit, after the accumulators.


## 36. Rounding is not a detail

In the lab, try truncation and watch the accuracy. In a two-layer network the effect is small. In a deep one it is not.


## 37. Where the error comes from




## 38. Choosing the scale of the hidden values

The lab uses the maximum over 200 pictures. If the accuracy test had failed, clipping would be the next thing to try.


## 39. Example: how much of the range should you cut off?

Cutting off 0.01% means the range is set to the 99.99th percentile of the absolute values seen in calibration. Anything larger becomes 127 or -127.

Compare the columns row by row. ResNet-50 barely cares. Inception v4 needs clipping. BERT Large needs very little: at 99.9% its score falls to 26.18.

The weights use one scale per channel in every column, so only the activation range changes. The paper is by NVIDIA engineers and tests 19 networks.


## 40. Where the error comes from

This is a real advantage over floating point for checking hardware: the int8 grid and the Python model must agree on every bit.


## 41. One picture through the lab’s integer network

64 × 16 = 1,024 and 16 × 10 = 160, so 1,184 multiply-adds in total. Lab 2 part C uses 500 pictures: 500 × 16 = 8,000 rescales.

Every integer sum carries the scale input scale × weight scale. Comparing the ten outputs needs no rescale because they all share one scale, and multiplying all of them by the same positive number would not change which is largest.


## 42. Going further: real networks




## 43. Example: what 8 bits cost on real networks

These numbers are from the paper that most integer inference follows. The networks were trained with rounding simulated during training, which usually gives better results than rounding a finished network.

Why ReLU6 helps: with plain ReLU the largest activation can be anything, and one rare large value stretches the scale. With ReLU6 the top of the range is always 6, so with 255 steps each step is about 0.024.

ReLU6 loses 3.0 points at 8 bits and plain ReLU loses 4.1. Later methods do better than these 2017 results.


## 44. Training is different

Newer TPUs also support int8 and FP8. The course lab hardware stays with int8.


## 45. Example: a language model where int8 went wrong

BERT Base falls by 11.3 points with int8 and by 0.1 with FP8.

Both formats used one scale per channel for weights and one scale per tensor for activations. For int8 the authors tried three ways of choosing the activation scale and kept the best.

This does not prove that int8 cannot work for language models. Jouppi and others, 2021, report a BERT that lost under 1% after 8-bit quantization. It shows that the result depends on the model and on how the scales are chosen, and that floating point is more forgiving.


## 46. Example: moving the outlier from the values to the weights

Before: the largest value is 16, so one step is 16 / 127 = 0.126. 0.2 / 0.126 = 1.59, which rounds to 2 and reads back as 0.25.

After: the largest value is 4, so one step is 0.0315. 0.2 / 0.0315 = 6.35, which rounds to 6 and reads back as 0.19.

The paper reports that a few channels in large language models have activations about 100 times larger than the rest, and always the same channels. That is what makes this trick possible: the factor for each channel can be chosen ahead of time.

Where does 4 come from? The paper balances the two sides. With an exponent of one half, the factor is the square root of (largest value / largest weight) for that channel: the square root of 16 / 1 is 4. LAMBADA and HellaSwag are two standard language tests.


## 47. Example: going below 8 bits on AlexNet

With 1-bit weights and values, a multiplication becomes a single XNOR gate, which is why people keep trying. The table shows what it costs.

Several of these methods keep the first and last layers at higher precision, so they are not 1-bit throughout: HWGQ-Net and XNOR-Net are marked that way in the survey.

The textbook, section 7.5, describes the scale factors in XNOR-Net as one for the weights of each layer and one for the activations at each position. The 2017 survey says one per filter.

These are results up to 2017 on an old network. Newer work does much better at 4 bits, mostly by giving small groups of weights their own scale.


## 48. Example: 16 weights stored with 2 bits each

Each shared value is the average of its group. Check the green one: (2.09 + 2.12 + 1.92 + 1.87) / 4 = 2.00.

The four values do not need to be evenly spaced, which is the difference from a scale. That fits the weights better, but the hardware has to look the real value up before multiplying, so it saves memory more than it saves arithmetic.

AlexNet used 256 shared values in convolution layers, so 8-bit indices, and 32 in fully connected layers, so 5-bit indices. The textbook calls this weight sharing.


## 49. Example: a 4-bit multiplier made of 2-bit ones

This is long multiplication with 2-bit digits instead of decimal ones. The shifts put each product in its column.

Bit Fusion builds a unit from 16 of these 2-bit multipliers. All 16 together make one 8-bit by 8-bit product; used separately they make 16 products of 2 bits. The paper reports a 3.9 times speedup and 5.1 times less energy than Eyeriss, a fixed 16-bit design, for the same area and frequency.

The TPU paper gives the half and quarter speeds. Counting 2 and 4 partial products is our explanation of them.

The textbook, section 7.4, adds a warning: the extra shifters and adders cost area and energy at full precision too, and one study (Camus et al.) found that this takes away a large part of the benefit.

Try it: do 13 × 7 the same way. 13 is 11|01 and 7 is 01|11.


## 50. The activation unit




## 51. What happens besides multiplying

The first four are in the lab. The last two need several passes and reductions across a vector.


## 52. Example: what Google’s six programs asked for

MLP means multilayer perceptron, a network made only of fully connected layers. LSTM is a network with memory for sequences such as text. CNN is a convolutional network for images. Week 3 looks at these six in more detail.

The vector layers in the LSTMs multiply and add element by element, without a matrix.

The paper says the activation unit offers ReLU, sigmoid and so on, and that dedicated hardware does the pooling. It does not say how sigmoid is computed, so the table is our design.


## 53. One activation lane: four answers, one choice

All four units see the input every cycle and compute something. The operation code only chooses which answer reaches the output register. That is the usual hardware habit: compute in parallel, then select.

Three of the four answers depend only on the current input. Max pooling is different, because it has to remember values from the row above, and that is where most of the work in Lab 2 part D goes.


## 54. Saturate, do not wrap




## 55. Any function of 8 bits is a table

For 16-bit formats the table would be too big, so hardware uses piecewise approximation instead.


## 56. Example: filling the sigmoid table for an LSTM

The address is the same byte read as an unsigned number: -40 is stored as 256 - 40 = 216.

With input scale 1/16 the codes cover x from -8 to about 7.94. Outside that range sigmoid is within 0.0004 of 0 or 1, so nothing useful is cut off.

The row for q = 0 is exactly halfway, 63.5. Rounding half up stores 64.


## 57. Pooling needs memory of the row above




## 58. Max pooling, pixel by pixel

Walk through it with your finger on the pixels, left to right, top row first.

Row 0: 3 and 9 arrive, keep 9. Then 4 and 1, keep 4. Row 1: 5 and 2 arrive; the best of this pair is 5, and the stored 9 is larger, so 9 comes out. Then 8 and 7 beat the stored 4, so 8 comes out.

The maximum is safe to take early because max(a, b, c, d) = max(max(a, b), max(c, d)). An average would need sums, so its entries would have to be wider.


## 59. In TPU v1




## 60. Lab and review




## 61. Lab 2: rescale, then activate

Predict the accuracy loss before running part B. The pictures are generated by the lab itself, so nothing needs downloading.


## 62. Check yourself

Answer these on your own before moving on.


## 63. Sources and further reading

Read the first of these for your one-page note this week.

