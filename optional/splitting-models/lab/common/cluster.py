"""A pretend cluster: matrices are lists of rows, and each collective takes a list
with one entry per chip and returns a list with one entry per chip.
Every exchange is counted, using the ring costs from the optional networks of chips unit."""

def matmul(a, b):
    cols = list(zip(*b))
    return [[sum(x * y for x, y in zip(row, col)) for col in cols] for row in a]

def relu(a):
    return [[max(0, v) for v in row] for row in a]

def add(a, b):
    return [[x + y for x, y in zip(r, s)] for r, s in zip(a, b)]

def split_rows(a, p):
    n = len(a) // p
    return [a[i * n:(i + 1) * n] for i in range(p)]

def split_cols(a, p):
    n = len(a[0]) // p
    return [[row[i * n:(i + 1) * n] for row in a] for i in range(p)]

def _size(a):
    return len(a) * len(a[0])

def _total(parts):
    out = parts[0]
    for x in parts[1:]:
        out = add(out, x)
    return out

class Cluster:
    """sent: bytes each chip has sent. int8 data is 1 byte, sums are 4."""
    def __init__(self, p):
        self.p, self.sent = p, 0

    def all_gather(self, parts):
        """Every chip gets all the rows, in chip order. int8 data."""
        full = [row for part in parts for row in part]
        self.sent += (self.p - 1) * _size(parts[0])
        return [full] * self.p

    def reduce_scatter(self, parts):
        """Sum the chips' matrices; chip i gets row block i of the sum. 4-byte sums."""
        total = _total(parts)
        self.sent += 4 * (self.p - 1) * _size(total) // self.p
        return split_rows(total, self.p)

    def all_reduce(self, parts):
        """Sum the chips' matrices; every chip gets all of it. 4-byte sums."""
        total = _total(parts)
        self.sent += 4 * 2 * (self.p - 1) * _size(total) // self.p
        return [total] * self.p
