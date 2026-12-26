"""Lab 8, Parts A and B: matrix multiply in an analog crossbar.

common/crossbar.py is the array. You decide what goes into it and what to do
with the numbers that come out.
"""

def program(W):
    """W is rows x columns of ints, -128 to 127. Return the cells to store: the
    same number of rows, and four 2-bit cells for each weight. Cells cannot be
    negative, so you need a way to store a negative weight."""
    raise NotImplementedError

def multiply(array, x):
    """x is one int from 0 to 127 per row. Return [sum over r of x[r] * W[r][c]]
    for each column c of W, as exact integers when the converter is good enough.
    array.read() takes only zeros and ones, so x has to go in piece by piece."""
    raise NotImplementedError

# Part B. The smallest converter that still classifies digits.
ADC_BITS = 9
