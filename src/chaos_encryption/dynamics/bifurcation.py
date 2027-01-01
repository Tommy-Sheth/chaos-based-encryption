"""Bifurcation diagrams, superstable orbits and Feigenbaum's constant."""
import numpy as np

from ..maps import lorenz


def logistic_diagram(r_values, x0=0.2, discard=1_000, keep=300):
    """Return (r, x) point clouds."""
    r = np.asarray(r_values, dtype=float)
    x = np.full(r.shape, x0)
    for _ in range(discard):
        x = r * x * (1 - x)
    xs = np.empty((keep, r.size))
    for i in range(keep):
        x = r * x * (1 - x)
        xs[i] = x
    return np.tile(r, keep), xs.ravel()


def henon_diagram(a_values, b=0.3, discard=1_000, keep=200):
    a_out, x_out = [], []
    for a in a_values:
        x = y = 0.1
        for i in range(discard + keep):
            x, y = 1 - a * x * x + y, b * x
            if abs(x) > 1e6:
                break
            if i >= discard:
                a_out.append(a)
                x_out.append(x)
    return np.array(a_out), np.array(x_out)


def lorenz_maxima(rho_values, h=0.005, transient=50.0, sample=30.0):
    """Local maxima of z(t) for each rho, after discarding the transient."""
    rs, zs = [], []
    for rho in rho_values:
        u = lorenz.trajectory((1.0, 1.0, 1.0), h, int(transient / h), rho=rho)[-1]
        z = lorenz.trajectory(u, h, int(sample / h), rho=rho)[:, 2]
        peaks = z[1:-1][(z[1:-1] > z[:-2]) & (z[1:-1] >= z[2:])]
        rs.extend([rho] * peaks.size)
        zs.extend(peaks)
    return np.array(rs), np.array(zs)


def superstable_parameters(n_max=10):
    """r values R_n at which x = 1/2 lies on an orbit of period 2^n (Newton's method)."""
    r = [2.0, 1.0 + np.sqrt(5.0)]
    delta = 4.7
    for n in range(2, n_max + 1):
        guess = r[-1] + (r[-1] - r[-2]) / delta
        for _ in range(60):
            x, dx = 0.5, 0.0
            for _ in range(2 ** n):
                x, dx = guess * x * (1 - x), x * (1 - x) + guess * (1 - 2 * x) * dx
            shift = (x - 0.5) / dx
            guess -= shift
            if abs(shift) < 1e-15:
                break
        r.append(guess)
        delta = (r[-2] - r[-3]) / (r[-1] - r[-2])
    return np.array(r)


def feigenbaum_estimates(r):
    d = np.diff(r)
    return d[:-1] / d[1:]


def period_doubling_points(n_max=6):
    """Bifurcation points r_n where the 2^(n-1) cycle loses stability (multiplier -1)."""
    superstable = superstable_parameters(n_max)
    points = []
    for n in range(1, n_max + 1):
        period = 2 ** (n - 1)
        lo, hi = superstable[n - 1], superstable[n]
        for _ in range(45):
            mid = 0.5 * (lo + hi)
            # follow the attracting 2^(n-1) cycle; past r_n it is no longer attracting
            x = 0.5
            for _ in range(period):
                x = mid * x * (1 - x)
            x = 0.5
            for _ in range(60):
                y, dy = x, 1.0
                for _ in range(period):
                    y, dy = mid * y * (1 - y), dy * mid * (1 - 2 * y)
                step = (y - x) / (dy - 1.0)
                x -= step
                if abs(step) < 1e-14:
                    break
            y, mult = x, 1.0
            for _ in range(period):
                y, mult = mid * y * (1 - y), mult * mid * (1 - 2 * y)
            lo, hi = (mid, hi) if mult > -1 else (lo, mid)
        points.append(0.5 * (lo + hi))
    return np.array(points)
