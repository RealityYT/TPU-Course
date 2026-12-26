# Lab: Search for the best mapping

The same layer on the same chip can move ten times more data under one schedule than under another. You write a cost model that gets the data traffic exactly right without simulating, then use it to search every schedule. Python only. Plan on about 7 hours.

Slides: [this unit](../slides.pdf). Run every command from this folder.

## The machine

- The job is `C = A × B`, with `A` of N × K bytes, `B` of K × M bytes and `C` of N × M 4-byte sums.
- An S × S weight-stationary grid. A tile of `tn` rows by `tk` by `tm` takes `ceil(tk/S) * ceil(tm/S)` passes of `tn + 2S - 2` cycles.
- An on-chip buffer of `buf` bytes holds **one tile of each** of A, B and C. So `tn*tk + tk*tm + 4*tn*tm <= buf`.
- Off-chip memory moves `bw` bytes per cycle.

A **mapping** is `(order, tn, tk, tm)`. `order` is a string such as `"nmk"`: the tile loops from outermost to innermost. Edge tiles are smaller.

A tensor's tile is read from memory only when it differs from the tile already in the buffer. When the C tile changes, the old one is written out. If a C tile that was written earlier comes back, it must be read in again, because it holds partial sums.

The layer's time is `max(compute cycles, total bytes / bw)`.

## What you write (`starter/mapper.py`)

- **Part A:** `cost(problem, mapping)` returns `(bytes, compute_cycles)`. It must equal what `check.py` gets by walking the loops one tile at a time, for hundreds of random mappings. Walking the loops inside `cost` is not allowed: Part B would take hours.
- **Part B:** `search(problem)` returns the best mapping that fits, choosing `tn`, `tk` and `tm` from powers of two and the full dimension.

        python3 check.py a
        python3 check.py b

## Hints

Ask, for each tensor, which loops it does not depend on, and whether they sit outside or inside the loops it does depend on. Take care with a loop that runs only once.

**Hand in:** your file, and for each of the three search problems a sentence on why the winning order wins.
