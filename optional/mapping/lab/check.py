#!/usr/bin/env python3
"""The mapping lab checker. Usage: python3 check.py [a|b|all] [--dir starter]"""
import argparse, importlib.util, pathlib, random, sys, time
from itertools import permutations

HERE = pathlib.Path(__file__).resolve().parent

def walk(p, mapping):
    """The definition: run the tile loops and count what crosses the chip's edge."""
    order, tn, tk, tm = mapping
    N, K, M, S = p["N"], p["K"], p["M"], p["S"]
    dims = {"n": (N, tn), "k": (K, tk), "m": (M, tm)}
    blocks = {d: [(i, min(t, n - i * t)) for i in range(-(-n // t))] for d, (n, t) in dims.items()}
    held_a = held_b = held_c = None
    written, traffic, cycles = set(), 0, 0
    outer, mid, inner = order
    for x in blocks[outer]:
        for y in blocks[mid]:
            for z in blocks[inner]:
                at = {outer: x, mid: y, inner: z}
                (n, sn), (k, sk), (m, sm) = at["n"], at["k"], at["m"]
                if held_a != (n, k):
                    traffic, held_a = traffic + sn * sk, (n, k)
                if held_b != (k, m):
                    traffic, held_b = traffic + sk * sm, (k, m)
                if held_c is None or held_c[0] != (n, m):
                    if held_c:
                        traffic += 4 * held_c[1]
                        written.add(held_c[0])
                    if (n, m) in written:
                        traffic += 4 * sn * sm
                    held_c = ((n, m), sn * sm)
                cycles += -(-sk // S) * -(-sm // S) * (sn + 2 * S - 2)
    return traffic + 4 * held_c[1], cycles

# Three layers, and the best time any mapping reaches on each, in cycles.
SEARCH = [
    ("a large square layer", dict(N=1024, K=1024, M=1024, S=16, buf=262144, bw=16)),
    ("a wide layer, small batch", dict(N=16, K=4096, M=4096, S=16, buf=262144, bw=16)),
    ("a large batch, few outputs", dict(N=8192, K=512, M=64, S=8, buf=65536, bw=4)),
]
BEST = [4317184, 3014656, 4423680]

def main():
    p = argparse.ArgumentParser()
    p.add_argument("part", nargs="?", default="all", choices=["a", "b", "all"])
    p.add_argument("--dir", default="starter")
    a = p.parse_args()
    spec = importlib.util.spec_from_file_location("mapper", (HERE / a.dir).resolve() / "mapper.py")
    mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
    failures = 0
    def report(ok, text):
        nonlocal failures
        failures += not ok
        print(("ok    " if ok else "FAIL  ") + text)
    if a.part in ("a", "all"):
        print("Part A: the cost model is exact")
        rng = random.Random(5)
        wrong = []
        try:
            for _ in range(3000):
                prob = dict(N=rng.randint(1, 40), K=rng.randint(1, 40), M=rng.randint(1, 40), S=rng.choice([1, 2, 4, 8]))
                size = lambda n: rng.choice([1, n, rng.randint(1, n)])
                m = ("".join(rng.choice(list(permutations("nkm")))), size(prob["N"]), size(prob["K"]), size(prob["M"]))
                got, want = tuple(mod.cost(prob, m)), walk(prob, m)
                if got != want:
                    wrong.append((prob, m, got, want))
            report(not wrong, f"3,000 random mappings, {len(wrong)} wrong")
            for prob, m, got, want in wrong[:2]:
                print(f"      {prob} {m}: got {got}, want {want}")
        except NotImplementedError:
            report(False, "cost() is not written yet")
    if a.part in ("b", "all"):
        print("Part B: the search finds the best mapping")
        for (name, prob), best in zip(SEARCH, BEST):
            try:
                start = time.time()
                order, tn, tk, tm = m = mod.search(prob)
            except NotImplementedError:
                report(False, "search() is not written yet")
                break
            took = time.time() - start
            tn_, tk_, tm_ = min(tn, prob["N"]), min(tk, prob["K"]), min(tm, prob["M"])
            fits = tn_ * tk_ + tk_ * tm_ + 4 * tn_ * tm_ <= prob["buf"]
            traffic, cycles = walk(prob, m) if (prob["N"] // tn_) * (prob["K"] // tk_) * (prob["M"] // tm_) < 10**6 else (None, None)
            score = max(cycles, traffic / prob["bw"]) if traffic is not None else float("inf")
            report(fits and score <= best * 1.0001 and took < 30,
                   f"{name}: {order} {tn}x{tk}x{tm}, {score:,.0f} cycles (best is {best:,.0f}), {took:.1f} s" + ("" if fits else ", does not fit"))
    print("\nAll checks passed." if not failures else f"\n{failures} checks failed.")
    sys.exit(bool(failures))

if __name__ == "__main__":
    main()
