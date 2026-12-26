"""The mapping lab. problem is a dict with N, K, M, S, buf, bw. mapping is (order, tn, tk, tm)."""

def cost(problem, mapping):
    """Return (bytes moved to or from off-chip memory, compute cycles)."""
    raise NotImplementedError

def search(problem):
    """Return the mapping with the smallest max(cycles, bytes / bw) that fits the buffer."""
    raise NotImplementedError
