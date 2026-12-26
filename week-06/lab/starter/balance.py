"""Lab 6, Part D: share uneven rows between lanes.

A row of a sparse matrix takes as many cycles as it has nonzero weights. Eight
lanes work side by side, and the matrix is finished when the slowest lane is.
"""

def assign(work, lanes):
    """work[r] is the number of cycles row r takes. Return a list with one entry
    per lane: the row numbers that lane does. Every row goes to exactly one lane."""
    raise NotImplementedError
