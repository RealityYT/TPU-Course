"""Lab 2, Part E: build the 256-entry table for any activation function.

The hardware sees an int8 code q that means q * in_scale, and must produce the int8
code for f(q * in_scale) at out_scale, rounded to nearest (halves to even, as
Python's round does) and clamped to -128..127. Entry i of the table is read when
the 8 bits of q, taken as an unsigned number, equal i.
"""

def table(f, in_scale, out_scale):
    """Return a list of 256 ints."""
    raise NotImplementedError
