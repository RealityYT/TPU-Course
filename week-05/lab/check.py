#!/usr/bin/env python3
"""Lab 5 checker. Usage: python3 check.py [--dir starter]"""
import argparse, importlib.util, pathlib, random, sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE / "common"))
import machine

def network(rng, N, widths):
    layers = [dict(K=k, M=m, mult=rng.randint(16384, 32767), shift=rng.randint(21, 24), relu=i < len(widths) - 2)
              for i, (k, m) in enumerate(zip(widths, widths[1:]))]
    memory = {"x": [[rng.randint(-128, 127) for _ in range(widths[0])] for _ in range(N)]}
    for i, l in enumerate(layers):
        memory[f"w{i}"] = [[rng.randint(-128, 127) for _ in range(l["M"])] for _ in range(l["K"])]
        memory["y" if i == len(layers) - 1 else f"h{i+1}"] = [[99] * l["M"] for _ in range(N)]
    return dict(N=N, layers=layers), memory

def expected(net, memory):
    h = memory["x"]
    for i, l in enumerate(net["layers"]):
        cols = list(zip(*memory[f"w{i}"]))
        h = [[max(-128, min(127, (sum(a * b for a, b in zip(row, col)) * l["mult"] + (1 << (l["shift"] - 1))) >> l["shift"]))
              for col in cols] for row in h]
        if l["relu"]:
            h = [[max(0, v) for v in row] for row in h]
    return h

# (name, batch, layer widths, buffer bytes, accumulator words, cycle limit)
BENCH = [
    ("small classifier", 64, [64, 32, 10], 24576, 2048, 2900),
    ("wide layers", 32, [256, 256, 256], 24576, 2048, 44200),
    ("big batch", 512, [128, 64, 16], 49152, 8192, 37800),
]

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--dir", default="starter")
    a = p.parse_args()
    spec = importlib.util.spec_from_file_location("compiler", (HERE / a.dir).resolve() / "compiler.py")
    mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
    failures = 0
    def report(ok, text):
        nonlocal failures
        failures += not ok
        print(("ok    " if ok else "FAIL  ") + text)

    def attempt(net, memory, buf, acc, rng=None):
        program = mod.compile_network(net, buf, acc)
        want = expected(net, memory)
        duration = (lambda ins: rng.randint(1, 500)) if rng else machine.cycles
        took = machine.run(program, memory, buf, acc, duration)
        if memory["y"] != want:
            raise machine.Fault("wrong result")
        return took

    print("Part A: the right answers, whatever each instruction's running time")
    rng = random.Random(10)
    bad = None
    for trial in range(100):
        widths = [rng.randint(1, 80) for _ in range(rng.randint(2, 4))]
        N, buf, acc = rng.randint(1, 80), rng.choice([1536, 6144, 24576]), rng.choice([512, 2048])
        seed = rng.random()
        try:
            for r in (None, random.Random(seed), random.Random(seed + 1)):
                net, memory = network(random.Random(seed), N, widths)
                attempt(net, memory, buf, acc, r)
        except NotImplementedError:
            bad = "compile_network() is not written yet"
            break
        except machine.Fault as e:
            bad = f"batch {N}, widths {widths}, buffer {buf}, accumulator {acc}: {e}"
            break
    report(bad is None, "100 random networks, three timings each" + (f"\n      {bad}" if bad else ""))

    print("Part B: fast enough")
    for name, N, widths, buf, acc, limit in BENCH:
        try:
            net, memory = network(random.Random(1), N, widths)
            took = attempt(net, memory, buf, acc)
            report(took <= limit, f"{name}: {took:,} cycles, limit {limit:,}")
        except NotImplementedError:
            report(False, f"{name}: not written yet")
        except machine.Fault as e:
            report(False, f"{name}: {e}")
    print("\nAll checks passed." if not failures else f"\n{failures} checks failed.")
    sys.exit(bool(failures))

if __name__ == "__main__":
    main()
