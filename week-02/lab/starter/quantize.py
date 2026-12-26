"""Lab 2, Part B: run the float network using 8-bit integers.

Inputs are pictures with values in 0..1. Use symmetric scales (zero maps to zero):
    real value = scale * integer
"""
# digits.py in ../common is on the path when check.py runs you
import digits

def quantize(model, calibration):
    """Return a dict with at least:
    W1, W2   weights as lists of lists of ints in -127..127
    b1, b2   biases as ints (which scale must each one use?)
    m, shift the fixed-point form of the hidden layer's rescale factor,
             with 16384 <= m <= 32767
    plus anything predict() needs. `calibration` is a list of pictures to use
    for choosing the scale of the hidden layer.
    """
    raise NotImplementedError

def predict(q, x, rescale):
    """Classify one picture using only integer arithmetic after the input is quantized.
    Call rescale(sum, q["m"], q["shift"]) to bring each hidden sum back to int8,
    then apply ReLU. Return the digit."""
    raise NotImplementedError
