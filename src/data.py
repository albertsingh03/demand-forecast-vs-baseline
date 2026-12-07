"""Invented weekly demand for 12 products over 3 years. Fixed seed."""
import math, random

SHAPES = {  # name: (base, trend per week, seasonal amplitude, noise sd as share of base, intermittent)
    "P01 steady": (100, 0.0, 0.0, 0.08, False),
    "P02 growing": (80, 0.4, 0.0, 0.10, False),
    "P03 declining": (150, -0.5, 0.0, 0.10, False),
    "P04 seasonal": (120, 0.0, 0.35, 0.10, False),
    "P05 seasonal + growth": (90, 0.3, 0.30, 0.12, False),
    "P06 strong seasonal": (60, 0.0, 0.60, 0.15, False),
    "P07 noisy": (100, 0.0, 0.0, 0.45, False),
    "P08 noisy seasonal": (110, 0.0, 0.30, 0.40, False),
    "P09 intermittent": (6, 0.0, 0.0, 1.0, True),
    "P10 slow mover": (12, 0.0, 0.2, 0.5, True),
    "P11 steady high": (400, 0.1, 0.1, 0.06, False),
    "P12 volatile growth": (50, 0.5, 0.0, 0.35, False),
}
WEEKS = 156


def series(seed=3):
    rng = random.Random(seed)
    out = {}
    for name, (base, trend, amp, noise, inter) in SHAPES.items():
        vals = []
        for w in range(WEEKS):
            level = base + trend * w
            level *= 1 + amp * math.sin(2 * math.pi * w / 52)
            v = rng.gauss(level, noise * base)
            if inter and rng.random() < 0.5:
                v = 0
            vals.append(max(0, round(v)))
        out[name] = vals
    return out
