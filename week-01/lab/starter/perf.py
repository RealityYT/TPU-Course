"""Predict the cycle count without simulating. YOUR JOB: Part C."""


def cycles(N, K, M, S, G=1):
    """Cycles from the first weight shift to the last multiply, inclusive.

    A is N x K, B is K x M, the grid is S x S, and the weight memory delivers
    one row of S weights every G cycles.
    """
    raise NotImplementedError("Part C")


def utilization(N, K, M, S, G=1):
    """Useful multiply-adds divided by the most the grid could have done."""
    return N * K * M / (S * S * cycles(N, K, M, S, G))
