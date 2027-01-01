"""Symmetric and skew tent maps.

The skew tent map with breakpoint p is

    x -> x / p               if x < p
    x -> (1 - x) / (1 - p)   otherwise.

It preserves the uniform measure on [0, 1] and its Lyapunov exponent is
-p ln p - (1 - p) ln(1 - p). p = 1/2 gives the usual tent map (ln 2).
"""
import numpy as np


def step(x, p=0.5):
    return np.where(np.asarray(x) < p, np.asarray(x) / p, (1.0 - np.asarray(x)) / (1.0 - p))[()]


def orbit(x0, p, n, discard=0):
    if not 0.0 <= x0 <= 1.0 or not 0.0 < p < 1.0:
        raise ValueError("need 0 <= x0 <= 1 and 0 < p < 1")
    x = float(x0)
    out = np.empty(n)
    for i in range(discard + n):
        x = x / p if x < p else (1.0 - x) / (1.0 - p)
        if i >= discard:
            out[i - discard] = x
    return out


def lyapunov_exact(p):
    return float(-p * np.log(p) - (1 - p) * np.log(1 - p))


def integer_step(x, p, bits=32):
    """Fixed-point skew tent map on {0, ..., 2^bits - 1}, exact on every machine."""
    n = 1 << bits
    return x * n // p if x < p else (n - 1 - x) * n // (n - p)
