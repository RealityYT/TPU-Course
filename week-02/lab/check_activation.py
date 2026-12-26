#!/usr/bin/env python3
"""Lab 2, parts D and E: the activation unit. check.py runs this for you."""
import argparse, importlib.util, math, pathlib, random, subprocess, sys, tempfile

HERE = pathlib.Path(__file__).resolve().parent
clamp = lambda v: max(-128, min(127, v))

def definition(f, in_scale, out_scale):
    return [clamp(round(f((i if i < 128 else i - 256) * in_scale) / out_scale)) for i in range(256)]

def run(d, op, width, pairs, lut):
    with tempfile.TemporaryDirectory() as t:
        t = pathlib.Path(t)
        (t / "lut.hex").write_text("".join(f"{v & 255:02x}\n" for v in lut))
        (t / "in.txt").write_text("".join(f"{a} {b}\n" for a, b in pairs))
        b = subprocess.run(["iverilog", "-g2012", "-o", t / "sim", f"-Ptb.OP={op}", f"-Ptb.WIDTH={width}", HERE / "common/tb_vector.v", d / "vector.v"],
                           capture_output=True, text=True)
        if b.returncode:
            sys.exit(b.stderr)
        subprocess.run(["vvp", "-n", "sim"], cwd=t, capture_output=True, timeout=300)
        return [int(v) if v.lstrip("-").isdigit() else None for v in (t / "out.txt").read_text().split()]

def main():
    p = argparse.ArgumentParser()
    p.add_argument("part", nargs="?", default="all", choices=["d", "e", "all"])
    p.add_argument("--dir", default="starter")
    a = p.parse_args()
    d = (HERE / a.dir).resolve()
    failures = 0
    def report(ok, text):
        nonlocal failures
        failures += not ok
        print(("ok    " if ok else "FAIL  ") + text)
    rng = random.Random(9)
    value = lambda: rng.choice([-128, 127, -1, 0, 1]) if rng.random() < 0.1 else rng.randint(-128, 127)
    pairs = [(value(), value()) for _ in range(3000)]
    def check(label, got, want):
        bad = [i for i, (g, w) in enumerate(zip(got, want)) if g != w]
        ok = len(got) == len(want) and not bad
        extra = "" if ok else f": {len(got)} results, want {len(want)}" + (f"; first wrong is number {bad[0]}: got {got[bad[0]]}, want {want[bad[0]]}" if bad else "")
        report(ok, label + extra)
    if a.part in ("d", "all"):
        print("Part D: the four operations")
        noise = [rng.randint(-128, 127) for _ in range(256)]
        check("ReLU", run(d, 0, 8, pairs, noise), [max(x, 0) for x, _ in pairs])
        check("saturating add", run(d, 1, 8, pairs, noise), [clamp(x + y) for x, y in pairs])
        check("table lookup", run(d, 2, 8, pairs, noise), [noise[x & 255] for x, _ in pairs])
        for width, height, images in ((2, 2, 20), (8, 6, 5), (64, 4, 3), (26, 26, 2)):
            imgs = [[[rng.randint(-128, 127) for _ in range(width)] for _ in range(height)] for _ in range(images)]
            stream = [(v, 0) for img in imgs for row in img for v in row]
            want = [max(img[r][c], img[r][c+1], img[r+1][c], img[r+1][c+1])
                    for img in imgs for r in range(0, height, 2) for c in range(0, width, 2)]
            check(f"max pool, {images} images of {width} x {height}", run(d, 3, width, stream, noise), want)
    if a.part in ("e", "all"):
        print("Part E: activation tables")
        spec = importlib.util.spec_from_file_location("tables", d / "tables.py")
        mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
        gelu = lambda x: 0.5 * x * (1 + math.erf(x / math.sqrt(2)))
        for name, f, si, so in (("sigmoid", lambda x: 1 / (1 + math.exp(-x)), 0.05, 1 / 127), ("GELU", gelu, 0.04, 0.04), ("tanh", math.tanh, 0.03, 1 / 127)):
            try:
                t = mod.table(f, si, so)
            except NotImplementedError:
                report(False, "table() is not written yet")
                break
            report(list(t) == definition(f, si, so), f"{name} table matches the definition")
            if (d / "vector.v").exists():
                got = run(d, 2, 8, pairs[:500], t)
                worst = max((abs(g * so - f(x * si)) for g, (x, _) in zip(got, pairs) if g is not None and -128 < g < 127), default=9)
                report(len(got) == 500 and None not in got and worst <= so / 2 + 1e-9, f"{name} through your hardware: worst error {worst:.4f}, half a step is {so/2:.4f}")
    print("\nAll checks passed." if not failures else f"\n{failures} checks failed.")
    sys.exit(bool(failures))

if __name__ == "__main__":
    main()
