"""Lab 8, Part D: one crossbar column in SPICE.

                 cell 0        cell 1        cell 2
    row 0 ---[ R0 ]---+  row 1 --[ R1 ]--+   ...
                      |                  |
   Vsense (0 V) ------+---[ Rwire ]------+---[ Rwire ]--- ...

Cell i is a resistor with conductance weights[i] * 10 microsiemens. A weight of
0 means no cell. Row i is driven to 0.2 V if inputs[i] is 1, and to 0 V if not.
The column wire has wire_ohms of resistance between neighbouring cells. The
near end of the column is held at 0 V by a source called Vsense, and the
current that flows into it is the answer.
"""

def netlist(weights, inputs, wire_ohms):
    """Return an ngspice deck, as text, that finds the operating point and
    prints i(Vsense). The first line of a deck is always taken as its title.
    When wire_ohms is 0, connect the cells straight to one node."""
    raise NotImplementedError

def ideal_current(weights, inputs):
    """The current in amperes with a perfect wire, from Ohm's and Kirchhoff's laws."""
    raise NotImplementedError
