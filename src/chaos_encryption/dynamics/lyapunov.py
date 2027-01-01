"""Lyapunov exponents, in nats per iteration (maps) or per time unit (flows)."""
import numpy as np

from ..maps import henon, lorenz


def logistic(r, x0=0.2, n=100_000, discard=1_000):
    """Orbit average of ln|f'(x)|. Accepts an array of r."""
    r = np.asarray(r, dtype=float)
    x = np.full(r.shape, x0)
    total = np.zeros(r.shape)
    for i in range(discard + n):
        if i >= discard:
            total += np.log(np.maximum(np.abs(r * (1 - 2 * x)), 1e-300))
        x = r * x * (1 - x)
    return (total / n)[()]


def _qr_spectrum(jacobians, dim):
    q = np.eye(dim)
    total = np.zeros(dim)
    count = 0
    for j in jacobians:
        q, r = np.linalg.qr(j @ q)
        total += np.log(np.abs(np.diag(r)))
        count += 1
    return total / count


def henon_spectrum(a=1.4, b=0.3, n=50_000, discard=1_000):
    pts = henon.orbit(0.1, 0.1, n, a, b, discard=discard)
    return _qr_spectrum((henon.jacobian(p, a, b) for p in pts), 2)


def lorenz_spectrum(rho=lorenz.RHO, t_total=500.0, h=0.01, transient=20.0):
    """Benettin/QR method: advance the state and three tangent vectors together with RK4."""
    u = lorenz.trajectory((1.0, 1.0, 1.0), h, int(transient / h), rho=rho)[-1]
    q = np.eye(3)
    total = np.zeros(3)
    steps = int(t_total / h)
    f = lambda v, m: (lorenz.rhs(0, v, rho=rho), lorenz.jacobian(v, rho=rho) @ m)
    for _ in range(steps):
        k1, m1 = f(u, q)
        k2, m2 = f(u + h / 2 * k1, q + h / 2 * m1)
        k3, m3 = f(u + h / 2 * k2, q + h / 2 * m2)
        k4, m4 = f(u + h * k3, q + h * m3)
        u = u + h / 6 * (k1 + 2 * k2 + 2 * k3 + k4)
        q, r = np.linalg.qr(q + h / 6 * (m1 + 2 * m2 + 2 * m3 + m4))
        total += np.log(np.abs(np.diag(r)))
    return total / (steps * h)


def divergence_fit(separation, t, floor, ceiling):
    """Slope of ln(separation) on the first window between `floor` and `ceiling`.

    Restricting the fit to this window keeps saturation at the attractor size out of it.
    """
    sep = np.asarray(separation)
    above = np.nonzero(sep > ceiling)[0]
    end = above[0] if above.size else sep.size
    mask = (np.arange(sep.size) < end) & (sep > floor)
    if mask.sum() < 3:
        raise ValueError("not enough points in the linear window")
    return float(np.polyfit(np.asarray(t)[mask], np.log(sep[mask]), 1)[0])
