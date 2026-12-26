# Week 7: Efficient models: speaker notes

## 1. Efficient models

This week is optional. It covers a chapter of the book that TPU v1 did not need, so skipping it costs you nothing in the final project.


## 2. Two ways to finish sooner

The book calls this co-design: the network and the hardware are chosen together.

The trap this week is a network that looks cheap by some count, such as multiply-adds, and turns out slow on the grid. You will measure one yourself in Lab 7, Part A.


## 3. What you can shrink

The first two rows are earlier weeks. This week is about the other three.

Shorter passes are a mixed blessing: week 1 showed that a pass needs enough rows to hide the loading of the next tile.


## 4. A convolution slides one small filter over the picture

The bright 3 x 3 patch and the filter give the one dark green output value. Move the patch one step to the right and you get the next value.

A 6 x 6 picture gives a 4 x 4 output here because the filter has to stay inside. Many networks add a border of zeros so that the output keeps the size of the input. Our lab's Part A assumes that, and Part B does not.


## 5. What an ordinary convolution costs

14 x 14 = 196. 196 x 9 = 1,764. Times 32 is 56,448. Times 64 is 3,612,672.

196 uses of each weight is good news for the grid: that is N, the number of rows in a pass from week 1.


## 6. Split it: filter each channel, then mix the channels

Four input channels and three outputs are drawn. The colours stay separate on the left and mix on the right.

The two steps together are called a depthwise separable convolution. The result is not identical to an ordinary convolution: the split version can express fewer functions, which is why some accuracy is lost.


## 7. On paper, the split is 8 times cheaper

Depthwise: 196 x 9 x 32 = 56,448. Pointwise: 196 x 1 x 32 x 64 = 401,408. Sum 457,856. 3,612,672 / 457,856 = 7.89, and 1 / 0.1267 = 7.89.

Nearly nine tenths of the remaining work is in the pointwise step.


## 8. What it did for a real network

4,866 / 569 = 8.55. 29.3 / 4.2 = 7.0.

MobileNet was designed for phone processors. The question for us is whether the same trade is good on a systolic grid.


## 9. On a grid, a depthwise layer uses one column

In matrix form a depthwise layer is C separate multiplies, each with K = 9 and M = 1. On an 8 x 8 grid the first pass uses 8 cells and the second uses 1, out of 64 each time: 9 / 128 = 7% at best.

Sharing one input across a whole row of cells is what makes a systolic grid cheap in week 1. Here it is what makes it slow.


## 10. Measured in cycles, the gain is 3 times and not 8

Ordinary 56,470 cycles, depthwise 12,566, pointwise 6,294, each run as its own job. 12,566 / 18,860 = 67%. 56,448 / 457,856 = 12%.

The split is still faster here. On a larger grid the picture changes: at 16 x 16 the ordinary layer takes 14,158 cycles and the split 6,318 + 1,614 = 7,932, so the gain is only 1.8 times.

A bigger grid speeds up everything except the depthwise step, which barely fills one column whatever the size.


## 11. Counting multiply-adds does not tell you the time

The first figure is one example from the NetAdapt paper, measured on a Pixel 1: 81% of the baseline's multiply-adds, 6.01 ms against 4.65 ms.

The second is from Google's description of EfficientNet-EdgeTPU, and holds for certain input and output shapes, not all.

The third is from your own lab: 401,408 / 56,448 = 7.1 and 12,566 / 6,294 = 2.0.


## 12. Fix 1: give depthwise its own small unit

This is Lab 7, Part B. The row memory is the same trick as the line buffer for max pooling in week 2.

6,272 leaves out the border and a few cycles of start-up per channel. Several such units side by side would work on several channels at once: eight units use 72 multipliers and take about 800 cycles.

Adding a unit like this costs area and one more thing for the compiler to schedule. A chip meant for phones may well want it. TPU v1 had no such unit; the grid computed its convolutions.


## 13. Following one pixel through the row memories

Rows and columns count from 0. Pixel 14 is row 2, column 3. The orange pixels and pixel 14 are the 3 x 3 patch.

The usual bug is at the edge: in column 0 of a new row the window still holds the end of the previous row. The numbers look plausible and are wrong. The checker's 5-wide picture catches it.

Memory needed: 2 x W pixels plus 9 in the window.


## 14. Fix 2: change the network to suit the grid

The right-hand block merges the first two steps into one ordinary convolution. It has more weights and more multiply-adds, but no depthwise step.

It pays in the early layers, where there are few channels, so the ordinary convolution is not too large. Later, with hundreds of channels, the split version wins again.

The Edge TPU is Google's small chip for devices. It is a different design from the data center TPUs.


## 15. A grid sees network sizes in steps

Passes: the first layer has 64 inputs, so 8 tiles down for every 8 hidden values. The second has H inputs and 10 outputs, so 2 tiles across for every 8 hidden values. 8 + 2 = 10 up to H = 8, and 16 + 4 = 20 up to H = 16.

This is the rounding up in your week 1 formula. A network designer who does not know the grid size will pick 100 or 1,000 and waste part of the last tile.

The accuracies come from training the lab's network from scratch on 3,000 labelled pictures, four times per size.


## 16. Distillation: a small network learns from a big one

The probabilities drawn here are made up to show the idea.

After training, the teacher is thrown away. Only the student runs on the chip.

Because no human labels are needed, all your unlabelled data becomes useful. That is the situation in Lab 7, Part C: 500 labelled pictures and 2,500 without labels.


## 17. Softening the answers

T = 1: e^6, e^4, e^1 in proportion 1 : 0.135 : 0.0067, so 87.6%, 11.8%, 0.6%.

T = 4: divide first: 1.5, 1, 0.25. In proportion 1 : 0.607 : 0.287, so 52.8%, 32.0%, 15.1%.

Both teacher and student use the same T while training, and the student goes back to T = 1 afterwards. Softer targets give smaller gradients, by about 1/T squared, so the loss is multiplied by T squared to make up for it.


## 18. How much does a teacher help?

In Hinton's test the large network had two layers of 1,200 values and the small one two layers of 800. The distilled small network made 74 errors, close to the large one's 67.

Our figures come from the course's own digit set, which is small and noisy, so expect a different size of gain elsewhere. We report the honest finding: compare the green and grey bars.

A single training run varies by a few points, so train several students and pick one using the labelled pictures. Do not pick it on the test set.


## 19. Letting a program find the network

This family of methods is called neural architecture search. Some versions train thousands of candidates, some shrink an existing network as shown here, and some train one large network that contains all the candidates.

For your grid, the lookup table is replaced by something better: a formula that is exact.


## 20. The same ideas in language models

This slide is a summary of common practice, not of one paper.

When a language model writes one word at a time, nearly all the time goes into fetching weights and earlier keys and values, as in the week 3 roofline. That is why shrinking bytes matters more there than shrinking multiply-adds.


## 21. Lab 7: make the work fit the chip

Predict before you run Part A: which of the six layers will leave the grid most idle?

For Part C, 500 labels alone give about 80% on average, so you will need the unlabelled pictures.


## 22. Check yourself

Answer these on your own before moving on.


## 23. Sources and further reading

Cycle counts, the size steps and the digit results are ours, from the Lab 7 code.

