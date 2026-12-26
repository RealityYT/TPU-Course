"""The networks of chips lab, Part B: the same all-reduce for a ring of any number of chips.

The vector is cut into p chunks. A schedule is a list of steps. Each step is a
function of the chip number: step(i) returns (send_chunk, recv_chunk, add).
Chip i sends send_chunk to chip (i+1) % p, and receives recv_chunk from chip
(i-1) % p, which it adds into its own copy (add=True) or copies over it.
"""

def schedule(p):
    """Return a list of at most 2*(p-1) steps after which every chip has every sum."""
    raise NotImplementedError
