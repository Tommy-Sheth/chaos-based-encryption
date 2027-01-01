import numpy as np
import pytest
from scipy.integrate import solve_ivp

from chaos_encryption.maps import cat, henon, logistic, lorenz, tent


@pytest.mark.parametrize("r", [0.5, 2.0, 2.8, 3.5])
def test_logistic_fixed_points(r):
    for x in logistic.fixed_points(r):
        assert logistic.step(x, r) == pytest.approx(x, abs=1e-15)


def test_logistic_stability_changes_at_three():
    assert logistic.is_stable_fixed_point(1 - 1 / 2.9, 2.9)
    assert not logistic.is_stable_fixed_point(1 - 1 / 3.1, 3.1)


def test_logistic_converges_and_has_period_two():
    assert logistic.orbit(0.3, 2.8, 1, discard=500)[0] == pytest.approx(1 - 1 / 2.8)
    o = logistic.orbit(0.3, 3.2, 4, discard=1000)
    assert o[0] == pytest.approx(o[2]) and abs(o[0] - o[1]) > 0.1


def test_logistic_r4_matches_closed_form():
    x0, n = 0.3, 20
    theta = np.arcsin(np.sqrt(x0))
    exact = np.sin(theta * 2.0 ** np.arange(1, n + 1)) ** 2
    assert np.allclose(logistic.orbit(x0, 4.0, n), exact, atol=1e-8)


def test_logistic_rejects_bad_input():
    with pytest.raises(ValueError):
        logistic.orbit(5.0, 3.9, 10)
    with pytest.raises(ValueError):
        logistic.orbit(0.5, 4.5, 10)


def test_float_tent_map_collapses_to_zero():
    """With p = 1/2 each step shifts one bit out of the mantissa."""
    assert tent.orbit(0.3, 0.5, 100)[-1] == 0.0


def test_skew_tent_stays_uniform():
    x = tent.orbit(0.123, 0.4, 200_000)
    hist = np.histogram(x, bins=20, range=(0, 1))[0] / x.size
    assert np.allclose(hist, 0.05, atol=0.004)


def test_integer_tent_range():
    for p in (1 << 30, 3 << 29, (3 << 30) - 1):
        for x in (0, 1, p - 1, p, p + 1, 2**32 - 1):
            assert 0 <= tent.integer_step(x, p) < 2**32


def test_henon_fixed_points():
    for point in henon.fixed_points():
        assert np.allclose(henon.step(point), point)


def test_henon_escape_is_reported():
    with pytest.raises(ValueError):
        henon.orbit(5.0, 5.0, 100)


def test_lorenz_fixed_points():
    for point in lorenz.fixed_points():
        assert np.allclose(lorenz.rhs(0, point), 0, atol=1e-12)
    assert lorenz.hopf_rho() == pytest.approx(470 / 19)


def test_rk4_against_scipy_and_fourth_order():
    ref = solve_ivp(lorenz.rhs, (0, 1), (1, 1, 1), method="DOP853", rtol=1e-13, atol=1e-13).y[:, -1]
    errors = [np.linalg.norm(lorenz.trajectory((1, 1, 1), 1 / n, n)[-1] - ref) for n in (200, 400, 800)]
    assert errors[-1] < 1e-6
    orders = np.log2(np.array(errors[:-1]) / errors[1:])
    assert np.all((orders > 3.6) & (orders < 4.4))


@pytest.mark.parametrize("n", [2, 5, 64, 101])
def test_cat_map_period(n):
    img = np.arange(n * n).reshape(n, n)
    k = cat.period(n)
    assert np.array_equal(cat.permute(img, k), img)
    assert all(not np.array_equal(cat.permute(img, j), img) for j in range(1, min(k, 40)))
