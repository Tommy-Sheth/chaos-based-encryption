"""Lorenz system dx/dt = sigma (y - x), dy/dt = x (rho - z) - y, dz/dt = x y - beta z."""
import numpy as np
from numba import njit

SIGMA, RHO, BETA = 10.0, 28.0, 8.0 / 3.0


def rhs(t, u, sigma=SIGMA, rho=RHO, beta=BETA):
    x, y, z = u
    return np.array([sigma * (y - x), x * (rho - z) - y, x * y - beta * z])


def jacobian(u, sigma=SIGMA, rho=RHO, beta=BETA):
    x, y, z = u
    return np.array([[-sigma, sigma, 0.0], [rho - z, -1.0, -x], [y, x, -beta]])


@njit(cache=True)
def _rk4(x, y, z, h, n, sigma, rho, beta):
    out = np.empty((n + 1, 3))
    out[0, 0], out[0, 1], out[0, 2] = x, y, z
    for i in range(1, n + 1):
        k1x, k1y, k1z = sigma * (y - x), x * (rho - z) - y, x * y - beta * z
        xa, ya, za = x + 0.5 * h * k1x, y + 0.5 * h * k1y, z + 0.5 * h * k1z
        k2x, k2y, k2z = sigma * (ya - xa), xa * (rho - za) - ya, xa * ya - beta * za
        xb, yb, zb = x + 0.5 * h * k2x, y + 0.5 * h * k2y, z + 0.5 * h * k2z
        k3x, k3y, k3z = sigma * (yb - xb), xb * (rho - zb) - yb, xb * yb - beta * zb
        xc, yc, zc = x + h * k3x, y + h * k3y, z + h * k3z
        k4x, k4y, k4z = sigma * (yc - xc), xc * (rho - zc) - yc, xc * yc - beta * zc
        x += h / 6 * (k1x + 2 * k2x + 2 * k3x + k4x)
        y += h / 6 * (k1y + 2 * k2y + 2 * k3y + k4y)
        z += h / 6 * (k1z + 2 * k2z + 2 * k3z + k4z)
        out[i, 0], out[i, 1], out[i, 2] = x, y, z
    return out


def trajectory(u0, h, n, sigma=SIGMA, rho=RHO, beta=BETA):
    """Classical fourth-order Runge-Kutta, n steps of size h. Shape (n + 1, 3)."""
    return _rk4(*map(float, u0), float(h), int(n), float(sigma), float(rho), float(beta))


def fixed_points(rho=RHO, beta=BETA):
    pts = [(0.0, 0.0, 0.0)]
    if rho > 1:
        c = np.sqrt(beta * (rho - 1))
        pts += [(c, c, rho - 1), (-c, -c, rho - 1)]
    return pts


def hopf_rho(sigma=SIGMA, beta=BETA):
    """Value of rho at which C+ and C- lose stability (requires sigma > beta + 1)."""
    return sigma * (sigma + beta + 3) / (sigma - beta - 1)
