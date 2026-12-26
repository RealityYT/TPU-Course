"""An analog crossbar, simulated. Read this first.

Each cell stores 0, 1, 2 or 3 as a conductance. A read puts a 0 or a 1 on every
row at once. The current in a column is the sum of its cells on the rows that got
a 1. A converter (ADC) then turns each column current into a whole number.
"""
import random

class Crossbar:
    def __init__(self, cells, adc_bits, spread=0.0, seed=0):
        """cells[row][column] is 0 to 3. spread is the relative error of a
        cell's conductance, fixed when the cell is programmed."""
        if any(c not in (0, 1, 2, 3) for row in cells for c in row):
            raise ValueError("a cell holds 0, 1, 2 or 3")
        if len(cells) > 128:
            raise ValueError("the array has 128 rows")
        self.rows, self.columns = len(cells), len(cells[0])
        self.top = 2 ** adc_bits - 1             # largest number the converter can give
        self.adc_bits, self.spread, self.conversions = adc_bits, spread, 0
        if spread:
            rng = random.Random(seed)
            self.real = [[c * (1 + rng.gauss(0, spread)) for c in row] for row in cells]
        else:                                    # one bit mask per bit of the cells, for speed
            self.masks = [[sum(1 << r for r in range(self.rows) if cells[r][c] >> b & 1) for b in (0, 1)]
                          for c in range(self.columns)]

    def read(self, bits):
        """bits[row] is 0 or 1. Returns one converted number per column. A sum
        too large for the converter comes back as its largest number."""
        self.conversions += self.columns
        if self.spread:
            on = [r for r, b in enumerate(bits) if b]
            sums = [round(sum(self.real[r][c] for r in on)) for c in range(self.columns)]
        else:
            x = sum(1 << r for r, b in enumerate(bits) if b)
            sums = [(x & lo).bit_count() + 2 * (x & hi).bit_count() for lo, hi in self.masks]
        return [min(self.top, max(0, s)) for s in sums]

    @property
    def energy(self):
        """Converter energy only, in made-up units: each extra bit doubles it."""
        return self.conversions * 2 ** self.adc_bits
