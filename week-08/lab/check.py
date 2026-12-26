#!/usr/bin/env python3
"""Lab 8 checker. Usage: python3 check.py [a|b|c|d|all] [--dir starter]

Needs Python 3.10 and Icarus Verilog. Part D also needs ngspice.
"""
import argparse, importlib.util, json, pathlib, random, re, shutil, subprocess, sys, tempfile

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE / "common"))
import digits
from crossbar import Crossbar

def load(d, name):
    spec = importlib.util.spec_from_file_location(name, d / f"{name}.py")
    mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
    return mod

def product(W, x):
    return [sum(v * row[c] for v, row in zip(x, W)) for c in range(len(W[0]))]

class Network:
    """The int8 digit classifier, with its matrix multiplies done by the caller."""
    def __init__(self):
        q = json.loads((HERE / "common/int8_net.json").read_text())
        self.W1 = [list(r) for r in zip(*q["W1"])]        # now inputs x outputs
        self.W2 = [list(r) for r in zip(*q["W2"])]
        self.b1, self.b2, self.factor = q["b1"], q["b2"], q["factor"]
    def predict(self, picture, first, second):
        x = [round(v * 127) for v in picture]
        h = [max(0, min(127, round((s + b) * self.factor))) for s, b in zip(first(x), self.b1)]
        z = [s + b for s, b in zip(second(h), self.b2)]
        return z.index(max(z))

def classify(mod, net, pictures, adc_bits, spread=0.0, seed=0):
    """Accuracy and converter energy per picture with both layers in crossbars."""
    one = Crossbar(mod.program(net.W1), adc_bits, spread, seed)
    two = Crossbar(mod.program(net.W2), adc_bits, spread, seed + 1)
    right = sum(net.predict(x, lambda v: mod.multiply(one, v), lambda v: mod.multiply(two, v)) == y for x, y in pictures)
    return right / len(pictures), (one.energy + two.energy) / len(pictures)

def column_current(weights, inputs, wire):
    """Solve the column by walking its nodes from the far end to the near end."""
    if not wire:
        return sum(2e-6 * w * x for w, x in zip(weights, inputs))
    g, i = 0.0, 0.0                       # what hangs beyond this node, as a conductance and a current
    for w, x in list(zip(weights, inputs))[:0:-1]:
        g, i = g + w * 1e-5, i + w * 2e-6 * x
        share = 1 / (1 + g * wire)
        g, i = g * share, i * share
    return i + weights[0] * 2e-6 * inputs[0]

def spice(text):
    with tempfile.TemporaryDirectory() as t:
        deck = pathlib.Path(t) / "column.cir"
        deck.write_text(text)
        out = subprocess.run(["ngspice", "-b", str(deck)], cwd=t, capture_output=True, text=True, timeout=60)
    m = re.search(r"i\(vsense\)\s*=\s*(\S+)", out.stdout, re.I)
    return float(m.group(1)) if m else None

def main():
    p = argparse.ArgumentParser()
    p.add_argument("part", nargs="?", default="all", choices=["a", "b", "c", "d", "all"])
    p.add_argument("--dir", default="starter")
    a = p.parse_args()
    d = (HERE / a.dir).resolve()
    failures = 0
    def report(ok, text):
        nonlocal failures
        failures += not ok
        print(("ok    " if ok else "FAIL  ") + text)

    if a.part in ("a", "b", "all"):
        mod = load(d, "inmemory")
        try:
            mod.program([[0]])
            written = True
        except NotImplementedError:
            written = False
            report(False, "Parts A and B: program() is not written yet")
    if a.part in ("a", "all") and written:
        print("Part A: exact with a good converter")
        rng = random.Random(3)
        for rows, columns, kind in ((8, 3, "random"), (128, 4, "random"), (128, 4, "all weights 127"), (128, 4, "all weights -128")):
            fill = {"random": lambda: rng.randint(-128, 127), "all weights 127": lambda: 127, "all weights -128": lambda: -128}[kind]
            W = [[fill() for _ in range(columns)] for _ in range(rows)]
            array = Crossbar(mod.program(W), 9)
            wrong = 0
            for n in range(20):
                x = [127 if n == 0 else rng.randint(0, 127) for _ in range(rows)]
                wrong += mod.multiply(array, x) != product(W, x)
            report(not wrong, f"{rows} rows, {kind}: {wrong} of 20 multiplies wrong")
    if a.part in ("b", "all") and written:
        print("Part B: the cheapest converter that still works")
        net, pictures = Network(), digits.data(1000, seed=4)
        exact = sum(net.predict(x, lambda v: product(net.W1, v), lambda v: product(net.W2, v)) == y for x, y in pictures) / len(pictures)
        full = classify(mod, net, pictures[:20], 9)[1]
        got, energy = classify(mod, net, pictures, mod.ADC_BITS)
        report(exact - got < 0.01, f"{mod.ADC_BITS}-bit converter: accuracy {got:.1%}, exact arithmetic {exact:.1%}, loss must be under 1 point")
        report(energy <= full / 8, f"converter energy is 1/{full / energy:.0f} of a 9-bit one, must be 1/8 or less")
    if a.part in ("c", "all"):
        print("Part C: digital compute in memory")
        source = re.sub(r"//.*|/\*.*?\*/", "", (d / "cim_macro.sv").read_text())
        source = re.sub(r"\[[^\]]*\]|@\s*\(?\s*\*\s*\)?", "", source)
        if "*" in source:
            report(False, "the source uses the * operator")
        for rows in (16, 4, 64):
            with tempfile.TemporaryDirectory() as t:
                b = subprocess.run(["iverilog", "-g2012", "-o", f"{t}/sim", f"-Ptb.ROWS={rows}", HERE / "common/tb.sv", d / "cim_macro.sv"],
                                   capture_output=True, text=True)
                if b.returncode:
                    sys.exit(b.stderr)
                out = subprocess.run(["vvp", "-n", f"{t}/sim"], capture_output=True, text=True, timeout=300).stdout
            wrong, late, total = (int(v) for v in re.findall(r"[A-Z]+ (\d+)", out))
            report(not wrong and not late, f"{rows} rows: {wrong} of {total} sums wrong, {late} later than 10 cycles")
    if a.part in ("d", "all"):
        print("Part D: a column in SPICE")
        mod = load(d, "column")
        if not shutil.which("ngspice"):
            print("skip  ngspice is not installed, so this part was not checked")
        else:
            rng = random.Random(8)
            for rows, wire in ((4, 0), (32, 0), (32, 10), (128, 10)):
                w = [rng.randint(0, 3) for _ in range(rows - 2)] + [0, 3]
                x = [rng.randint(0, 1) for _ in range(rows - 2)] + [1, 1]
                want, ideal = column_current(w, x, wire), column_current(w, x, 0)
                try:
                    said, got = mod.ideal_current(w, x), spice(mod.netlist(w, x, wire))
                except NotImplementedError:
                    report(False, "not written yet")
                    break
                if got is None:
                    report(False, f"{rows} cells: ngspice printed no i(Vsense)")
                    continue
                ok = abs(got - want) < 0.002 * ideal and abs(said - ideal) < 1e-9
                report(ok, f"{rows} cells, {wire} ohm between cells: {got * 1e6:.1f} uA, {1 - got / ideal:.1%} below the ideal {ideal * 1e6:.1f} uA"
                       + ("" if ok else f"; expected {want * 1e6:.1f} uA"))
    print("\nAll checks passed." if not failures else f"\n{failures} checks failed.")
    sys.exit(bool(failures))

if __name__ == "__main__":
    main()
