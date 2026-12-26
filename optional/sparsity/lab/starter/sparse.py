"""The sparsity lab, Part B: skip weight tiles that are all zero.

A is N x K, W is K x M (lists of lists of ints). The grid is S x S and takes one
S x S tile of W per pass. You may reorder the K side and the M side of W any way
you like, as long as the result C = A x W comes out in the original order.
"""

def plan(W, S):
    """Return a list of passes. Each pass is (rows, cols): the indices into K and
    into M (each at most S of them) whose weights this pass puts in the grid.
    Every nonzero weight W[k][m] must be in exactly one pass, and no (k, m) pair
    may be in two."""
    raise NotImplementedError
