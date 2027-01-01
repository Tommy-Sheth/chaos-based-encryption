"""Henon map (x, y) -> (1 - a x^2 + y, b x)."""
import numpy as np


def step(state, a=1.4, b=0.3):
    x, y = state
    return np.array([1.0 - a * x * x + y, b * x])


def jacobian(state, a=1.4, b=0.3):
    return np.array([[-2.0 * a * state[0], 1.0], [b, 0.0]])


def orbit(x0, y0, n, a=1.4, b=0.3, discard=0):
    """Array of shape (n, 2). Raises if the orbit leaves the basin and escapes."""
    x, y = float(x0), float(y0)
    out = np.empty((n, 2))
    for i in range(discard + n):
        x, y = 1.0 - a * x * x + y, b * x
        if abs(x) > 1e6:
            raise ValueError("orbit diverged: initial point or parameters outside the bounded region")
        if i >= discard:
            out[i - discard] = x, y
    return out


def fixed_points(a=1.4, b=0.3):
    disc = (1 - b) ** 2 + 4 * a
    if disc < 0:
        return []
    return [(x, b * x) for x in ((-(1 - b) + s * np.sqrt(disc)) / (2 * a) for s in (1, -1))]
