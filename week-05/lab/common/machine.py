"""The machine your compiler targets. Read it: it is the specification.

Off-chip memory holds named matrices. On the chip are a byte buffer and an
accumulator memory of 32-bit words. Matrices in either are row major.

Instructions are tuples:
    ("load",   name, row0, col0, rows, cols, addr)   memory -> buffer
    ("store",  addr, name, row0, col0, rows, cols)   buffer -> memory
    ("matmul", a, b, c, n, k, m, fresh)              acc[c] = (0 if fresh else acc[c]) + buf[a] x buf[b]
                                                     a is n x k, b is k x m, the result n x m
    ("post",   c, addr, n, m, mult, shift, relu)     acc -> buffer as int8: rescale, then ReLU if relu
A program is a list of (instruction, wait_mask, signal_mask), tokens as in week 4.
"""
import isa

GRID_SIZE = 16
UNIT = {"load": isa.MEM, "store": isa.MEM, "matmul": isa.GRID, "post": isa.VEC}

def ceil(a, b):
    return -(-a // b)

def cycles(ins):
    op = ins[0]
    if op == "load":
        return 40 + ceil(ins[4] * ins[5], 8)
    if op == "store":
        return 40 + ceil(ins[5] * ins[6], 8)
    if op == "matmul":
        n, k, m = ins[4:7]
        return ceil(k, GRID_SIZE) * ceil(m, GRID_SIZE) * (n + 2 * GRID_SIZE - 2)
    n, m = ins[3:5]
    return ceil(n * m, 16) + 5

class Fault(Exception):
    pass

def span(addr, count, size, what):
    if addr < 0 or count <= 0 or addr + count > size:
        raise Fault(f"{what}: {count} words at {addr} does not fit in {size}")
    return slice(addr, addr + count)

def block(tensor, row0, col0, rows, cols):
    if row0 < 0 or col0 < 0 or row0 + rows > len(tensor) or col0 + cols > len(tensor[0]):
        raise Fault(f"block {rows}x{cols} at ({row0},{col0}) is outside a {len(tensor)}x{len(tensor[0])} matrix")
    return [(r, col0, col0 + cols) for r in range(row0, row0 + rows)]

def run(program, memory, buf_size, acc_size, duration=cycles):
    """Run the program as the hardware would. Data is read when an instruction
    starts and written when it finishes, so a missing token gives wrong answers.
    Returns the total cycle count; `memory` is updated in place."""
    buf, acc = [None] * buf_size, [None] * acc_size
    units = [UNIT[i[0]] for i, _, _ in program]
    times = isa.schedule(units, [(w, s) for _, w, s in program], [duration(i) for i, _, _ in program])
    if times is None:
        raise Fault("deadlock: some instruction waits for a token that never comes")
    events = sorted([(s, 1, i) for i, (s, f) in enumerate(times)] + [(f, 0, i) for i, (s, f) in enumerate(times)])
    pending = {}

    def values(mem, where):
        data = mem[where]
        if None in data:
            raise Fault("an instruction read data that was never written")
        return data

    for _, is_start, i in events:
        ins = program[i][0]
        op = ins[0]
        if is_start:
            if op == "load":
                _, name, row0, col0, rows, cols, addr = ins
                data = [v for r, a, b in block(memory[name], row0, col0, rows, cols) for v in memory[name][r][a:b]]
                pending[i] = (buf, span(addr, rows * cols, buf_size, "load"), data)
            elif op == "store":
                _, addr, name, row0, col0, rows, cols = ins
                data = values(buf, span(addr, rows * cols, buf_size, "store"))
                pending[i] = (name, block(memory[name], row0, col0, rows, cols), data)
            elif op == "matmul":
                _, a, b, c, n, k, m, fresh = ins
                A = values(buf, span(a, n * k, buf_size, "matmul A"))
                B = values(buf, span(b, k * m, buf_size, "matmul B"))
                where = span(c, n * m, acc_size, "matmul result")
                base = [0] * (n * m) if fresh else values(acc, where)
                cols = [B[j::m] for j in range(m)]
                data = [base[r * m + j] + sum(x * y for x, y in zip(A[r * k:(r + 1) * k], cols[j]))
                        for r in range(n) for j in range(m)]
                pending[i] = (acc, where, data)
            else:
                _, c, addr, n, m, mult, shift, relu = ins
                data = values(acc, span(c, n * m, acc_size, "post input"))
                out = [max(-128, min(127, (v * mult + (1 << (shift - 1))) >> shift)) for v in data]
                if relu:
                    out = [max(0, v) for v in out]
                pending[i] = (buf, span(addr, n * m, buf_size, "post output"), out)
        else:
            target, where, data = pending.pop(i)
            if isinstance(target, str):
                for n, (r, a, b) in enumerate(where):
                    memory[target][r][a:b] = data[n * (b - a):(n + 1) * (b - a)]
            else:
                target[where] = data
    return max(f for _, f in times)
