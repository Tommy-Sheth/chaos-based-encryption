import os

import numpy as np
import pytest

from chaos_encryption.analysis import attacks, randomness, statistics
from chaos_encryption.encryption import baselines


def bits(s):
    return np.array([int(c) for c in s], dtype=np.uint8)


# worked examples printed in NIST SP 800-22 Rev. 1a, section 2
def test_nist_examples():
    assert randomness.frequency(bits("1011010101")) == pytest.approx(0.527089, abs=1e-6)
    assert randomness.block_frequency(bits("0110011010"), m=3) == pytest.approx(0.801252, abs=1e-6)
    assert randomness.runs(bits("1001101011")) == pytest.approx(0.147232, abs=1e-6)
    p1, p2 = randomness.serial(bits("0011011101"), m=3)
    assert (p1, p2) == (pytest.approx(0.808792, abs=1e-6), pytest.approx(0.670320, abs=1e-6))
    assert randomness.approximate_entropy(bits("0100110101"), m=3) == pytest.approx(0.261961, abs=1e-6)
    assert randomness.cumulative_sums(bits("1011010111")) == pytest.approx(0.4116588, abs=1e-6)


def test_tests_reject_obviously_bad_data():
    assert min(randomness.run_all(randomness.bits_from_bytes(b"\x0f" * 5000)).values()) < 1e-10
    assert randomness.frequency(np.ones(10_000, np.uint8)) < 1e-10
    assert randomness.runs(bits("01" * 5000)) < 1e-10


def test_entropy_bounds():
    assert statistics.byte_entropy(bytes(1000)) == 0
    assert statistics.byte_entropy(bytes(range(256)) * 4) == pytest.approx(8.0)
    assert statistics.byte_entropy(os.urandom(100_000)) > 7.99


def test_one_map_state_recovery():
    stream = baselines.logistic_warm(0.4321, 2000)
    x = attacks.recover_logistic_state(stream[:80])
    assert baselines.logistic_warm(x, 1999, discard=0) == stream[1:]


def test_two_map_state_recovery_in_a_narrow_window():
    stream = baselines.coupled_from_state(0.3, 0.7, 1000)
    x, y = 0.3, 0.7
    for _ in range(1001):
        fx, fy = 3.99 * x * (1 - x), 3.995 * y * (1 - y)
        x, y = 0.9 * fx + 0.1 * fy, 0.9 * fy + 0.1 * fx
    cell = int(x * 1e6)
    state, _ = attacks.recover_coupled_state(stream[:140], x_cells=(cell - 500, cell + 1), chunk=501)
    assert baselines.coupled_from_state(*state, 999, discard=0) == stream[1:]
