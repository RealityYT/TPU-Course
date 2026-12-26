"""Lab 5: turn a network into a program for common/machine.py.

net is a dict:
    N       number of input rows (the batch)
    layers  list of dicts with K (inputs), M (outputs), mult, shift, relu
Memory holds: "x" (N x K of layer 0), "w0", "w1", ... (K x M), intermediate
matrices "h1", "h2", ... (N x M of the layer before), and "y" for the output.
They are already allocated.

Layer i computes  post(in x w_i)  where `in` is "x" or "h{i}", into "h{i+1}" or "y".
"""

def compile_network(net, buf_size, acc_size):
    """Return a list of (instruction, wait_mask, signal_mask)."""
    raise NotImplementedError
