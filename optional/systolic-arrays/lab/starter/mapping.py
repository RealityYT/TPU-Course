"""The systolic arrays lab, Part A: place every multiply-add of C[i][j] += A[i][k] * B[k][j] in space and time.

For each of the three dataflows, return (pe, t) for the operation (i, j, k) on an
S x S grid, where 0 <= i, j, k < S:
    pe = (row, column) of the cell that does it, each in 0..S-1
    t  = the cycle it happens in, starting from 0
The checker verifies that your placement is one a real grid could run.
"""

def weight_stationary(i, j, k, S):
    """B[k][j] never moves. A moves right along rows, partial sums move down."""
    raise NotImplementedError

def output_stationary(i, j, k, S):
    """C[i][j] never moves. A moves right, B moves down."""
    raise NotImplementedError

def input_stationary(i, j, k, S):
    """A[i][k] never moves. B moves right along rows, partial sums move down."""
    raise NotImplementedError
