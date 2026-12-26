"""A small digit data set and a float network, in plain Python (no packages)."""
import json, math, pathlib, random

FONT = ["01110 10001 10011 10101 11001 10001 01110", "00100 01100 00100 00100 00100 00100 01110",
        "01110 10001 00001 00010 00100 01000 11111", "11110 00001 00001 01110 00001 00001 11110",
        "00010 00110 01010 10010 11111 00010 00010", "11111 10000 11110 00001 00001 10001 01110",
        "00110 01000 10000 11110 10001 10001 01110", "11111 00001 00010 00100 01000 01000 01000",
        "01110 10001 10001 01110 10001 10001 01110", "01110 10001 10001 01111 00001 00010 01100"]

def sample(rng):
    """One 8x8 picture of a digit: shifted, with faded strokes and noise."""
    label = rng.randrange(10)
    rows = FONT[label].split()
    dx, dy, ink = rng.randrange(3), rng.randrange(2), rng.uniform(0.6, 1.0)
    img = [rng.gauss(0, 0.18) for _ in range(64)]
    for r, row in enumerate(rows):
        for c, bit in enumerate(row):
            if bit == "1" and rng.random() > 0.05:
                img[(r + dy) * 8 + c + dx] += ink
    return [min(1.0, max(0.0, v)) for v in img], label

def data(n, seed):
    rng = random.Random(seed)
    return [sample(rng) for _ in range(n)]

def train(hidden=16, epochs=6, seed=1):
    """Train a 64 -> hidden -> 10 network with ReLU. Cached in model.json."""
    cache = pathlib.Path(__file__).with_name("model.json")
    if cache.exists():
        return json.loads(cache.read_text())
    rng = random.Random(seed)
    W1 = [[rng.gauss(0, 0.12) for _ in range(64)] for _ in range(hidden)]
    W2 = [[rng.gauss(0, 0.25) for _ in range(hidden)] for _ in range(10)]
    b1, b2 = [0.0] * hidden, [0.0] * 10
    train_set = data(3000, seed=2)
    for epoch in range(epochs):
        rate = 0.05 / (1 + 0.5 * epoch)
        for x, y in train_set:
            h = [max(0.0, sum(w * v for w, v in zip(row, x)) + b) for row, b in zip(W1, b1)]
            z = [sum(w * v for w, v in zip(row, h)) + b for row, b in zip(W2, b2)]
            top = max(z)
            p = [math.exp(v - top) for v in z]
            total = sum(p)
            d = [v / total - (i == y) for i, v in enumerate(p)]
            dh = [sum(d[k] * W2[k][j] for k in range(10)) if h[j] > 0 else 0.0 for j in range(hidden)]
            for k in range(10):
                g = rate * d[k]
                W2[k] = [w - g * v for w, v in zip(W2[k], h)]
                b2[k] -= g
            for j in range(hidden):
                if dh[j]:
                    g = rate * dh[j]
                    W1[j] = [w - g * v for w, v in zip(W1[j], x)]
                    b1[j] -= g
    model = {"W1": W1, "b1": b1, "W2": W2, "b2": b2}
    cache.write_text(json.dumps(model))
    return model

def float_hidden(model, x):
    return [max(0.0, sum(w * v for w, v in zip(row, x)) + b) for row, b in zip(model["W1"], model["b1"])]

def float_predict(model, x):
    h = float_hidden(model, x)
    z = [sum(w * v for w, v in zip(row, h)) + b for row, b in zip(model["W2"], model["b2"])]
    return z.index(max(z))
