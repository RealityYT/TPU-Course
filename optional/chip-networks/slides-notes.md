# Optional unit: Networks of chips: speaker notes

## 1. Networks of chips




## 2. This week

A torus is a grid whose edges wrap around.


## 3. The job: all-reduce

The vector can be billions of values: one per weight of the model.


## 4. Two costs for a link




## 5. Naive ways




## 6. The ring algorithm

Each step moves M/p bytes per link, and there are 2(p-1) steps.


## 7. Four chips, step by step (reduce-scatter)




## 8. Why the bandwidth term is optimal

Patarasuk and Yuan, 2009.


## 9. Torus: run rings along each dimension

Without the wraparound links, the longest distance doubles and bandwidth across the middle halves.


## 10. Worked example

1.97/300 = 6.56 ms; 1.97/50 = 39 ms.


## 11. Circuit switches




## 12. What breaks at scale

The reading on managing TPU v4 covers this.


## 13. The networks of chips lab: build the ring




## 14. Check yourself

Answer these on your own before moving on.


## 15. Sources and further reading



