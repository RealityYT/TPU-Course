# Optional unit: Systolic arrays: speaker notes

## 1. Systolic arrays




## 2. This week

Weeks 1 to 3 used one grid as given. This week shows it is one choice among several, and how to find the others systematically.


## 3. The idea: give each operation a place and a time

This method comes from the systolic array literature of the 1980s. H. T. Kung’s 1982 paper is the reading for this week.


## 4. Three rules a placement must obey

The lab checker enforces the first two rules and, through the second, the third.


## 5. Follow each value through the mapping

The method: for each tensor, find the index it does not contain. Stepping that index visits every use of one element.


## 6. Choose differently: keep the sums still

This is the grid you build in the lab. It is used in several accelerators, especially where K is large and each output needs a long accumulation.


## 7. And the third: keep the inputs still

With one tensor held still there are exactly three choices for a matrix multiply, one per tensor.


## 8. Drawn: where the values travel

Sketch each with the indices of the stationary value written in the cells. You will need it for the lab.


## 9. Why the inputs are skewed

In the lab’s test bench the skew is done for you. In week 1, common/grid.v did it.


## 10. Getting results in and out

Week 1’s energy formula showed the same thing: a fetched value should be used many times.


## 11. Other points in the design space

Sze and others, Efficient Processing of Deep Neural Networks, 2017, classify accelerators this way.


## 12. Convolution is the same problem

Kung’s paper walks through seven designs for exactly this example. Problem 4 of the problem set asks you to find one.


## 13. The systolic arrays lab: derive three, build one

The checker for part A accepts any legal placement, not one fixed answer.


## 14. Check yourself

Answer these on your own before moving on.


## 15. Sources and further reading

Read Kung’s paper this week. It is short.

