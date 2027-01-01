import numpy as np
import pytest

from chaos_encryption.dynamics import bifurcation, dimension, lyapunov, precision
from chaos_encryption.maps import henon, tent


def test_logistic_lyapunov_at_r4_is_ln2():
    assert lyapunov.logistic(4.0, n=200_000) == pytest.approx(np.log(2), abs=0.01)


def test_logistic_lyapunov_negative_when_periodic():
    assert lyapunov.logistic(3.2) < 0


def test_tent_lyapunov_formula_matches_orbit():
    p = 0.3
    x = tent.orbit(0.2, p, 200_000)
    average = np.where(x < p, -np.log(p), -np.log(1 - p)).mean()
    assert average == pytest.approx(tent.lyapunov_exact(p), abs=0.01)


def test_henon_spectrum():
    spectrum = lyapunov.henon_spectrum()
    assert spectrum[0] == pytest.approx(0.419, abs=0.01)
    assert spectrum.sum() == pytest.approx(np.log(0.3), abs=1e-9)


def test_lorenz_spectrum():
    spectrum = lyapunov.lorenz_spectrum(t_total=200.0)
    assert spectrum[0] == pytest.approx(0.906, abs=0.05)
    assert abs(spectrum[1]) < 0.02
    assert spectrum.sum() == pytest.approx(-(10 + 1 + 8 / 3), abs=0.01)


def test_feigenbaum_and_period_doubling():
    estimates = bifurcation.feigenbaum_estimates(bifurcation.superstable_parameters(10))
    assert estimates[-1] == pytest.approx(4.669201609, abs=1e-3)
    points = bifurcation.period_doubling_points(4)
    assert points[0] == pytest.approx(3.0, abs=1e-6)
    assert points[1] == pytest.approx(1 + np.sqrt(6), abs=1e-6)
    assert points[2] == pytest.approx(3.5440903596, abs=1e-6)


def test_henon_correlation_dimension():
    d2, _, _ = dimension.correlation_dimension(henon.orbit(0.1, 0.1, 20_000, discard=1000))
    assert 1.1 < d2 < 1.35


def test_cycle_finders_agree():
    f32 = np.float32
    step = lambda x: f32(4.0) * x * (f32(1.0) - x)
    assert precision.cycle_float32(0.3) == precision.cycle_generic(step, f32(0.3))
    mu, lam = precision.cycle_generic(precision.fixed_point_logistic(16), 12345)
    assert 0 < lam < 2**16 and mu >= 0


def test_algebraic_forms_diverge_but_each_is_reproducible():
    a = precision.logistic_forms(0.3, 3.99, 200)
    b = precision.logistic_forms(0.3, 3.99, 200)
    assert all(np.array_equal(a[k], b[k]) for k in a)
    first, second = list(a.values())[:2]
    assert precision.divergence_step(first, second) is not None
