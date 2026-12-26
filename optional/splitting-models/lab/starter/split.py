"""The splitting a model lab: three ways to run  y = relu(x @ W1) @ W2  on p chips.

x is B x d, W1 is d x 4d, W2 is 4d x d, all small integers. p divides B and d.

Strategies, by what each chip holds at the start and at the end:
  "batch"   rows i of x and ALL the weights          -> rows i of y
  "tensor"  ALL of x and a 1/p share of each weight  -> all of y
  "both"    rows i of x and a 1/p share of each weight -> rows i of y
"""
import cluster as c

def place(strategy, x, W1, W2, p):
    """Return a list of p dicts with keys "x", "W1", "W2": what each chip starts with."""
    raise NotImplementedError

def forward(strategy, cl, chips):
    """Return a list of p matrices: each chip's part of y. Use cl's collectives
    to move data; a chip may only compute with what it holds or has received."""
    raise NotImplementedError

def bytes_sent(strategy, B, d, p):
    """Predict how many bytes each chip sends."""
    raise NotImplementedError
