"""Logistic map x -> r x (1 - x) on [0, 1], 0 <= r <= 4."""
import numpy as np


def step(x, r):
    return r * x * (1.0 - x)


def derivative(x, r):
    return r * (1.0 - 2.0 * x)


def orbit(x0, r, n, discard=0, dtype=np.float64):
    """Return x_{discard+1} ... x_{discard+n}, rounding to `dtype` after every operation."""
    if not 0.0 <= x0 <= 1.0 or not 0.0 <= r <= 4.0:
        raise ValueError("need 0 <= x0 <= 1 and 0 <= r <= 4")
    x, r, one = dtype(x0), dtype(r), dtype(1.0)
    out = np.empty(n, dtype=dtype)
    for i in range(discard + n):
        x = r * x * (one - x)
        if i >= discard:
            out[i - discard] = x
    return out


def fixed_points(r):
    """Fixed points in [0, 1]: 0 always, and 1 - 1/r when r > 1."""
    return [0.0] if r <= 1 else [0.0, 1.0 - 1.0 / r]


def is_stable_fixed_point(x, r):
    return abs(derivative(x, r)) < 1.0
