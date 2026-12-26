#!/usr/bin/env python3
"""Lab 5 checker. Usage: python3 check.py [a|b|all] [--dir starter]"""
import argparse, importlib.util, pathlib, random, re, subprocess, sys, tempfile

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE / "common"))
import isa

def program(rng, n, buffers=6):
    out = []
    for _ in range(n):
        names = rng.sample(range(buffers), 3)
        out.append((rng.randrange(3), set(names[:rng.randint(0, 2)]), {names[2]}, rng.randint(1, 30)))
    return out

def hazards(prog):
    for i, (_, r, w, _) in enumerate(prog):
        for j, (_, r2, w2, _) in enumerate(prog[:i]):
            if w2 & (r | w) or r2 & w:
                yield j, i

def ideal_time(prog):
    """Each unit in order, each instruction after the ones it has a hazard with."""
    free, finish = [0, 0, 0], []
    preds = [[] for _ in prog]
    for j, i in hazards(prog):
        preds[i].append(j)
    for i, (u, _, _, d) in enumerate(prog):
        start = max([free[u]] + [finish[j] for j in preds[i]])
        finish.append(start + d)
        free[u] = start + d
    return max(finish)

def hardware(d, prog, masks):
    with tempfile.TemporaryDirectory() as t:
        t = pathlib.Path(t)
        (t / "prog.hex").write_text("".join(
            f"{(p[0] << 20) | (w << 14) | (s << 8) | p[3]:06x}\n" for p, (w, s) in zip(prog, masks)))
        b = subprocess.run(["iverilog", "-g2012", "-o", t / "sim", f"-Ptb.COUNT={len(prog)}", HERE / "common/tb.v", d / "dispatch.v"],
                           capture_output=True, text=True)
        if b.returncode:
            sys.exit(b.stderr)
        out = subprocess.run(["vvp", "-n", "sim"], cwd=t, capture_output=True, text=True, timeout=300).stdout
    m = re.search(r"WRONG (\d+) CYCLES (\d+)", out)
    return (int(m.group(1)), int(m.group(2)), out) if m else (1, 0, out)

def reference_masks(prog):
    """A safe but slow set of masks, to test the hardware on its own: chain everything."""
    wait, signal = [0] * len(prog), [0] * len(prog)
    for i in range(1, len(prog)):
        if prog[i - 1][0] != prog[i][0]:
            bit = 1 << isa.token(prog[i - 1][0], prog[i][0])
            signal[i - 1] |= bit
            wait[i] |= bit
    return list(zip(wait, signal))

def main():
    p = argparse.ArgumentParser()
    p.add_argument("part", nargs="?", default="all", choices=["a", "b", "all"])
    p.add_argument("--dir", default="starter")
    a = p.parse_args()
    d = (HERE / a.dir).resolve()
    failures = 0
    def report(ok, text):
        nonlocal failures
        failures += not ok
        print(("ok    " if ok else "FAIL  ") + text)
    if a.part in ("a", "all"):
        print("Part A: the dispatcher")
        rng = random.Random(8)
        for n in (10, 100, 600):
            prog = program(rng, n)
            for label, masks in (("no tokens", [(0, 0)] * n), ("all chained", reference_masks(prog))):
                wrong, got, out = hardware(d, prog, masks)
                limit = max(t[1] for t in isa.schedule([x[0] for x in prog], masks, [x[3] for x in prog])) + 3 * n + 10
                if label == "no tokens":
                    # The dispatcher takes one instruction a cycle and queues are short,
                    # so a unit can hold the others up; allow for that.
                    limit = sum(x[3] for x in prog) * 2 // 3 + 3 * n + 40
                report(wrong == 0 and got <= limit, f"{n} instructions, {label}: {got} cycles (limit {limit})"
                       + ("" if wrong == 0 else "\n" + out.strip()[:400]))
    if a.part in ("b", "all"):
        print("Part B: tokens that are enough, and no more")
        spec = importlib.util.spec_from_file_location("sync", d / "sync.py")
        mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
        rng = random.Random(9)
        unsafe = slow = 0
        try:
            for trial in range(1000):
                prog = program(rng, rng.randint(2, 30), rng.choice([3, 6, 12]))
                masks = mod.insert_sync(prog)
                times = isa.schedule([x[0] for x in prog], masks, [x[3] for x in prog])
                if times is None or any(times[i][0] < times[j][1] for j, i in hazards(prog)):
                    unsafe += 1
                elif max(t[1] for t in times) > ideal_time(prog):
                    slow += 1
            report(unsafe == 0, f"1,000 random programs, {unsafe} with a hazard or deadlock")
            report(slow == 0 and unsafe == 0, f"{slow} programs run slower than they need to")
        except NotImplementedError:
            report(False, "insert_sync() is not written yet")
        if (d / "sync.py").exists() and not failures:
            prog = program(random.Random(10), 500)
            masks = mod.insert_sync(prog)
            wrong, got, out = hardware(d, prog, masks)
            report(wrong == 0 and got <= ideal_time(prog) + 2 * len(prog),
                   f"500 instructions with your tokens on your hardware: {got} cycles, ideal {ideal_time(prog)}, one after another {sum(x[3] for x in prog)}")
    print("\nAll checks passed." if not failures else f"\n{failures} checks failed.")
    sys.exit(bool(failures))

if __name__ == "__main__":
    main()
