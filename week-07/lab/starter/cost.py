"""Lab 7, Part A: what a layer costs, on paper and on your grid.

A layer is a dict:
    kind   "conv" (every output channel sees every input channel) or
           "depthwise" (each channel has its own filter and sees only itself)
    H, W   height and width of the picture; the output has the same size
    C      input channels
    M      output channels (equal to C for depthwise)
    k      the filter is k x k. A pointwise layer is a conv with k = 1.

How a layer becomes matrix multiplies A (N x K) times B (K x M'):
    one row of A per output position, so N = H * W
    conv:       one multiply, K = k * k * C and M' = M
    depthwise:  C separate multiplies, one per channel, K = k * k and M' = 1
The multiplies run one after another as ONE stream of tiles, with the next tile
loading during the current pass, as in Lab 1. The grid is S x S and weight
memory delivers one row of S weights per cycle.
"""

def macs(layer):
    """Multiply-adds in the layer."""
    raise NotImplementedError

def weights(layer):
    """Weights in the layer. There are no biases."""
    raise NotImplementedError

def grid_cycles(layer, S):
    """Cycles on an S x S grid, from the first weight shift to the last sum."""
    raise NotImplementedError

def utilization(layer, S):
    """Share of the grid's multiply slots that do useful work, from 0 to 1."""
    raise NotImplementedError
