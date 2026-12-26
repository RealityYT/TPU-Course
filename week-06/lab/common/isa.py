"""The toy machine of weeks 5 and 6: three units that run at the same time."""
MEM, GRID, VEC = 0, 1, 2           # load/store, matrix multiply, vector operations
NAMES = ["mem", "grid", "vec"]

def token(producer, consumer):
    """Bit number (0..5) of the token that `producer` hands to `consumer`."""
    assert producer != consumer
    return producer * 2 + (consumer - (consumer > producer))

def schedule(units, masks, durations):
    """Run a program on an ideal dispatcher.
    units[i] is the unit of instruction i, masks[i] = (wait, signal).
    Each unit runs its instructions in program order. An instruction starts when its
    unit is free and every token it waits for is there; it consumes them. Its signals
    appear when it finishes. Returns a list of (start, finish), or None on deadlock."""
    queues = [[i for i, u in enumerate(units) if u == q] for q in range(3)]
    tokens = [[] for _ in range(6)]          # finish times of signals not yet consumed
    head, free = [0, 0, 0], [0, 0, 0]
    times = [None] * len(units)
    progress = True
    while progress:
        progress = False
        for q in range(3):
            while head[q] < len(queues[q]):
                i = queues[q][head[q]]
                wait, signal = masks[i]
                need = [b for b in range(6) if wait >> b & 1]
                if not all(tokens[b] for b in need):
                    break
                start = max([free[q]] + [tokens[b].pop(0) for b in need])
                free[q] = start + durations[i]
                times[i] = (start, free[q])
                for b in range(6):
                    if signal >> b & 1:
                        tokens[b].append(free[q])
                head[q] += 1
                progress = True
    return times if all(times) else None
