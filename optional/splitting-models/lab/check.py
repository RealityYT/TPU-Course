#!/usr/bin/env python3
"""The splitting a model lab checker. Usage: python3 check.py [--dir starter]"""
import argparse, importlib.util, pathlib, random, sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE / "common"))
import cluster as c

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--dir", default="starter")
    a = p.parse_args()
    spec = importlib.util.spec_from_file_location("split", (HERE / a.dir).resolve() / "split.py")
    mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
    failures = 0
    def report(ok, text):
        nonlocal failures
        failures += not ok
        print(("ok    " if ok else "FAIL  ") + text)
    for strategy in ("batch", "tensor", "both"):
        print(f'Strategy "{strategy}"')
        try:
            right = lean = predicted = True
            for B, d, n in ((8, 4, 2), (16, 8, 4), (8, 16, 8), (6, 6, 3)):
                rng = random.Random(B * d)
                mat = lambda r, k: [[rng.randint(-5, 5) for _ in range(k)] for _ in range(r)]
                x, W1, W2 = mat(B, d), mat(d, 4 * d), mat(4 * d, d)
                y = c.matmul(c.relu(c.matmul(x, W1)), W2)
                chips = mod.place(strategy, x, W1, W2, n)
                size = lambda m: len(m) * len(m[0])
                weights = size(W1) + size(W2)
                lean &= len(chips) == n and all(size(ch["W1"]) + size(ch["W2"]) <= (weights if strategy == "batch" else weights // n)
                                                and size(ch["x"]) <= (size(x) if strategy == "tensor" else size(x) // n) for ch in chips)
                cl = c.Cluster(n)
                out = mod.forward(strategy, cl, chips)
                want = [y] * n if strategy == "tensor" else c.split_rows(y, n)
                right &= list(out) == want
                predicted &= mod.bytes_sent(strategy, B, d, n) == cl.sent
            report(lean, "each chip starts with no more than its share")
            report(right, "each chip ends with the right part of y")
            report(predicted, "bytes_sent() matches what was actually sent")
        except NotImplementedError:
            report(False, "not written yet")
    print("\nAll checks passed." if not failures else f"\n{failures} checks failed.")
    sys.exit(bool(failures))

if __name__ == "__main__":
    main()
