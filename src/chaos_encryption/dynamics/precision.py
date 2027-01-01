"""What finite precision does to a chaotic map."""
import numpy as np
from numba import njit


@njit(cache=True)
def _cycle_float32(x0, r, limit):
    """Brent's algorithm. Returns (transient length, period); (-1, -1) if not found."""
    one = np.float32(1.0)
    power = lam = 1
    tortoise = x0
    hare = r * x0 * (one - x0)
    steps = 0
    while tortoise != hare:
        if power == lam:
            tortoise = hare
            power *= 2
            lam = 0
        hare = r * hare * (one - hare)
        lam += 1
        steps += 1
        if steps > limit:
            return -1, -1
    tortoise = hare = x0
    for _ in range(lam):
        hare = r * hare * (one - hare)
    mu = 0
    while tortoise != hare:
        tortoise = r * tortoise * (one - tortoise)
        hare = r * hare * (one - hare)
        mu += 1
    return mu, lam


def cycle_float32(x0, r=4.0, limit=10_000_000):
    return _cycle_float32(np.float32(x0), np.float32(r), limit)


def cycle_generic(f, x0, limit=10_000_000):
    """Transient and period of the orbit of x0 under f on a finite set."""
    seen = {}
    x = x0
    for i in range(limit):
        if x in seen:
            return seen[x], i - seen[x]
        seen[x] = i
        x = f(x)
    return -1, -1


def fixed_point_logistic(bits):
    """Logistic map at r = 4 on the integers 0 .. 2^bits - 1, with truncation."""
    top = (1 << bits) - 1
    return lambda x: min(top, 4 * x * (top - x) // top)


def divergence_step(a, b, threshold=0.1):
    """First index at which two orbits differ by more than `threshold`."""
    idx = np.nonzero(np.abs(np.asarray(a, float) - np.asarray(b, float)) > threshold)[0]
    return int(idx[0]) if idx.size else None


def logistic_forms(x0, r, n):
    """Three algebraically identical formulas, iterated in double precision."""
    forms = {
        "(r x)(1 - x)": lambda x: (r * x) * (1.0 - x),
        "r (x (1 - x))": lambda x: r * (x * (1.0 - x)),
        "r x - r x x": lambda x: r * x - r * x * x,
    }
    out = {}
    for name, f in forms.items():
        x, xs = x0, np.empty(n)
        for i in range(n):
            x = f(x)
            xs[i] = x
        out[name] = xs
    return out


def logistic_reference(x0, r, n, digits=400):
    """High-precision orbit (mpmath), accurate for roughly digits / log10(2) steps at r = 4."""
    import mpmath

    with mpmath.workdps(digits):
        x, r = mpmath.mpf(x0), mpmath.mpf(r)
        out = np.empty(n)
        for i in range(n):
            x = r * x * (1 - x)
            out[i] = float(x)
    return out
