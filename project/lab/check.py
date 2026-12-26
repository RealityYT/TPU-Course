#!/usr/bin/env python3
"""Project checker: your whole stack, from a picture to a digit.

    python3 check.py               your own parts from weeks 1, 2 and 5, and your plan.py
    python3 check.py --solutions   the worked answers instead

Needs Python 3 and Icarus Verilog. Takes a minute or two.
"""
import argparse, importlib.util, pathlib, subprocess, sys, tempfile

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent.parent
sys.path[:0] = [str(ROOT / "week-02/lab/common"), str(ROOT / "week-05/lab/common")]
import digits, machine

SIZE = 16            # the grid size in the week 5 machine
BUF, ACC = 24576, 2048

def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod

def grid_sim(parts, A, B):
    """Multiply A x B on the week 1 grid in Verilog. Returns (ok, cycles or message)."""
    N, K, M = len(A), len(B), len(B[0])
    Kp, Mp = -(-K // SIZE) * SIZE, -(-M // SIZE) * SIZE
    Ap = [r + [0] * (Kp - K) for r in A]
    Bp = [[B[k][m] if k < K and m < M else 0 for m in range(Mp)] for k in range(Kp)]
    C = [[sum(x * y for x, y in zip(r, col)) for col in zip(*Bp)] for r in Ap]
    common = ROOT / "week-01/lab/common"
    with tempfile.TemporaryDirectory() as t:
        t = pathlib.Path(t)
        for name, mat, mask, w in (("a", Ap, 0xFF, 2), ("b", Bp, 0xFF, 2), ("c", C, 0xFFFFFFFF, 8)):
            (t / f"{name}.hex").write_text("\n".join(f"{v & mask:0{w}x}" for r in mat for v in r))
        params = [f"-Ptb.{k}={v}" for k, v in dict(S=SIZE, G=1, N=N, K=K, M=M).items()]
        src = [common / "tb.v", common / "grid.v", parts[1] / "pe.v", parts[1] / "sequencer.v"]
        b = subprocess.run(["iverilog", "-g2005", "-o", t / "sim", *params, *src], capture_output=True, text=True)
        if b.returncode:
            return False, b.stderr.strip()
        out = subprocess.run(["vvp", "-n", "sim"], cwd=t, capture_output=True, text=True, timeout=600).stdout
    for line in out.splitlines():
        if line.startswith("PASS"):
            return True, int(line.split("=")[1])
    return False, out.strip()

def requant_sim(parts, cases):
    """Run (value, mult, shift) cases through the week 2 rescale unit."""
    with tempfile.TemporaryDirectory() as t:
        t = pathlib.Path(t)
        (t / "in.txt").write_text("".join(f"{x} {m} {s}\n" for x, m, s in cases))
        b = subprocess.run(["iverilog", "-g2012", "-o", t / "sim", ROOT / "week-02/lab/common/tb.v",
                            parts[2] / "requant.v"], capture_output=True, text=True)
        if b.returncode:
            sys.exit(b.stderr)
        subprocess.run(["vvp", "-n", "sim"], cwd=t, check=True, capture_output=True)
        return [int(v) if v.lstrip("-").isdigit() else None for v in (t / "out.txt").read_text().split()]

def rescale(x, m, s):
    return max(-128, min(127, (x * m + (1 << (s - 1))) >> s))

def run_layer(compiler, rows, weights, layer):
    """Compile one layer and run it on the machine. Returns (program, outputs, cycles)."""
    N, K, M = len(rows), len(weights), len(weights[0])
    net = {"N": N, "layers": [dict(K=K, M=M, **layer)]}
    memory = {"x": rows, "w0": weights, "y": [[0] * M for _ in range(N)]}
    program = compiler.compile_network(net, BUF, ACC)
    took = machine.run(program, memory, BUF, ACC)
    return program, memory["y"], took

def chip_sim(parts, own, rows, w0, w1, layers):
    """Run both layers on the student's chip. Returns (outputs, cycles) or (None, message)."""
    N, S = len(rows), 8
    pad = lambda n: -(-n // S) * S
    lines, X, H, Y, W0, W1 = [], 0, 4096, 8192, 0, 4096
    def write(sel, addr, v):
        lines.append(f"0 {sel} {addr} {v & 255} 0 0 0 0 0 0")
    for r, row in enumerate(rows):
        for c, v in enumerate(row + [0] * (pad(66) - 66)):
            write(0, X + r * pad(66) + c, v)
        for c, v in enumerate([0] * 16 + [127, 1] + [0] * (pad(18) - 18)):
            write(0, H + r * pad(18) + c, v)
    for base, w in ((W0, w0), (W1, w1)):
        K, M = len(w), len(w[0])
        for k in range(pad(K)):
            for m in range(pad(M)):
                write(1, base + k * pad(M) + m, w[k][m] if k < K and m < M else 0)
    def instr(op, src, dst, k, m, stride=0, layer=None):
        mult, last = (layer["mult"], layer["shift"] + 64 * layer["relu"]) if layer else (0, 0)
        lines.append(f"1 {op} {src} {dst} {N} {k} {m} {stride} {mult} {last}")
    instr(1, X, W0, 66, 16)
    instr(2, 0, H, 66, 16, pad(18), layers[0])
    instr(1, H, W1, 18, 10)
    instr(2, 0, Y, 18, 10, pad(10), layers[1])
    for r in range(N):
        for c in range(10):
            lines.append(f"2 {Y + r * pad(10) + c} 0 0 0 0 0 0 0 0")
    common = ROOT / "week-01/lab/common"
    with tempfile.TemporaryDirectory() as t:
        t = pathlib.Path(t)
        (t / "prog.txt").write_text("\n".join(lines) + "\n")
        src = [HERE / "common/tpu_tb.v", own / "tpu.v", common / "grid.v",
               parts[1] / "pe.v", parts[1] / "sequencer.v", parts[2] / "requant.v"]
        b = subprocess.run(["iverilog", "-g2012", "-s", "tb", "-o", t / "sim", *src], capture_output=True, text=True)
        if b.returncode:
            return None, b.stderr.strip()
        out = subprocess.run(["vvp", "-n", "sim"], cwd=t, capture_output=True, text=True, timeout=900).stdout.split("\n")
    vals = [l.split()[1] for l in out if l.startswith("R ")]
    done = [int(l.split()[1]) for l in out if l.startswith("CYCLES")]
    if len(vals) != N * 10 or not done or not all(v.isdigit() for v in vals):
        return None, "the chip did not finish with a full set of outputs"
    v = [int(x) - 256 * (int(x) > 127) for x in vals]
    return [v[i * 10:i * 10 + 10] for i in range(N)], done[0]

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--solutions", action="store_true")
    p.add_argument("--dir", default="starter", help="where your plan.py is")
    a = p.parse_args()
    if a.solutions and not (ROOT / "solutions").exists():
        sys.exit("This copy does not include the worked answers.")
    parts = {n: ROOT / (f"solutions/week-{n:02d}/lab" if a.solutions else f"week-{n:02d}/lab/starter")
             for n in (1, 2, 5)}
    own = ROOT / "solutions/project/lab" if a.solutions else (HERE / a.dir).resolve()
    failures = 0
    def report(ok, text):
        nonlocal failures
        failures += not ok
        print(("ok    " if ok else "FAIL  ") + text)

    try:
        quantize = load(parts[2] / "quantize.py", "quantize")
        compiler = load(parts[5] / "compiler.py", "compiler")
        planner = load(own / "plan.py", "plan")
        model = digits.train()
        calibration = [x for x, _ in digits.data(200, seed=3)]
        test = digits.data(2048, seed=4)
        qm = quantize.quantize(model, calibration)
        pl = planner.plan(qm, calibration)
    except NotImplementedError:
        sys.exit("FAIL  one of quantize(), compile_network() or plan() is not written yet")

    print("Part A: the plan")
    w0, w1, layers = pl["w0"], pl["w1"], pl["layers"]
    shape = (len(w0), len(w0[0]), len(w1), len(w1[0]))
    report(shape == (66, 16, 18, 10), f"weight shapes {shape}, want (66, 16, 18, 10)")
    report(all(isinstance(v, int) and -128 <= v <= 127 for w in (w0, w1) for r in w for v in r), "all weights are int8")
    exact = all(127 * w[-2][j] + w[-1][j] == b[j] for w, b in ((w0, qm["b1"]), (w1, qm["b2"])) for j in range(len(b)))
    exact &= all(w0[k][j] == qm["W1"][j][k] for j in range(16) for k in range(64))
    exact &= all(w1[k][j] == qm["W2"][j][k] for j in range(10) for k in range(16))
    report(exact, "the folded weights and biases equal your week 2 network")

    print("Part B: the whole test set on the machine")
    xq = lambda pics: [[round(v * 127) for v in x] + [127, 1] for x in pics]
    guesses, total = [], 0
    try:
        for i in range(0, len(test), 64):
            rows = xq([x for x, _ in test[i:i + 64]])
            _, h, t1 = run_layer(compiler, rows, w0, layers[0])
            _, y, t2 = run_layer(compiler, [r + [127, 1] for r in h], w1, layers[1])
            total += t1 + t2
            guesses += [r.index(max(r)) for r in y]
    except machine.Fault as e:
        sys.exit(f"FAIL  the machine stopped: {e}")
    acc = sum(g == y for g, (_, y) in zip(guesses, test)) / len(test)
    ref = sum(digits.float_predict(model, x) == y for x, y in test) / len(test)
    report(ref - acc < 0.015, f"accuracy {acc:.1%} on the machine, {ref:.1%} in floating point")
    print(f"      {total:,} machine cycles for {len(test)} pictures, {total / len(test):.1f} per picture")

    print("Part C: the same numbers from your Verilog (16 pictures)")
    rows = xq([x for x, _ in test[:16]])
    for number, (weights, layer) in enumerate(zip((w0, w1), layers), 1):
        _, out, _ = run_layer(compiler, rows, weights, layer)
        ok, info = grid_sim(parts, rows, weights)
        report(ok, f"layer {number} matrix multiply on your grid" + (f", {info} cycles" if ok else f"\n      {info}"))
        sums = [sum(x * y for x, y in zip(r, col)) for r in rows for col in zip(*weights)]
        got = requant_sim(parts, [(s, layer["mult"], layer["shift"]) for s in sums])
        if layer["relu"]:
            got = [None if v is None else max(0, v) for v in got]
        report(got == [v for r in out for v in r], f"layer {number} rescale on your unit matches the machine")
        rows = [r + [127, 1] for r in out]

    print("Part D: your TPU, one chip running instructions (16 pictures)")
    rows = xq([x for x, _ in test[:16]])
    _, h, _ = run_layer(compiler, rows, w0, layers[0])
    _, want, _ = run_layer(compiler, [r + [127, 1] for r in h], w1, layers[1])
    got, info = chip_sim(parts, own, rows, w0, w1, layers)
    report(got == want, "both layers on your chip match the machine" + (f", {info} cycles" if got == want else
           f"\n      {info if got is None else 'outputs differ'}"))

    print("\nAll checks passed." if not failures else f"\n{failures} checks failed.")
    sys.exit(bool(failures))

if __name__ == "__main__":
    main()
