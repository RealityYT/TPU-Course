"""Project: fit your week 2 network onto the week 6 machine.

The machine has matrix multiply, rescale and ReLU. It has no "add a bias".
So each layer's inputs get two extra columns that always hold 127 and 1, and you
put the bias into the weights of those two columns:
    bias = 127 * p + 1 * q      with p and q both in int8
"""

def plan(qm, calibration):
    """qm is what your week 2 quantize() returned. Return a dict:
      "w0": 66 x 16 int8 weights: rows are inputs, columns are hidden values
      "w1": 18 x 10 int8 weights
      "layers": two dicts {"mult", "shift", "relu"} for the two rescale steps
    Choose the second rescale from `calibration` (a list of pictures) so that the
    ten outputs use the int8 range without all sticking at the ends.
    """
    raise NotImplementedError
