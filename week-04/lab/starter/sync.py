"""Lab 4, Part B: decide which instructions give and wait for tokens.

program is a list of (unit, reads, writes, duration) in program order, where
reads and writes are sets of buffer names. Return a list of (wait, signal) masks,
using isa.token(producer, consumer) for bit numbers.

Two instructions that touch the same buffer, at least one writing it, must run in
program order. Do not order anything that does not need it. Do not use the
durations: a real program does not know them.
"""
import isa

def insert_sync(program):
    raise NotImplementedError
