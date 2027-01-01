"""Comparison keystreams. Several are deliberately weak; they are attack targets.

`logistic_basic`, `logistic_warm` and `coupled_from_state` re-implement, from its
description, the construction taught in the Week 3 tutorial of the reference
course (see README, Acknowledgements). The float operation order matters: a
different order gives a different keystream.
"""
import os

import numpy as np
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from numba import njit

SCALE = 1_000_000.0


@njit(cache=True)
def _logistic(x, r, n, discard):
    out = np.empty(n, dtype=np.uint8)
    for i in range(discard + n):
        x = r * x * (1.0 - x)
        if i >= discard:
            out[i - discard] = int(x * 1000000.0) % 256
    return out


def logistic_basic(x0, n, r=3.99):
    return _logistic(float(x0), float(r), n, 0).tobytes()


def logistic_warm(x0, n, r=3.99, discard=1000):
    return _logistic(float(x0), float(r), n, discard).tobytes()


@njit(cache=True)
def _coupled(x, y, n, discard):
    out = np.empty(n, dtype=np.uint8)
    for i in range(discard + n):
        fx = 3.99 * x * (1.0 - x)
        fy = 3.995 * y * (1.0 - y)
        x, y = 0.9 * fx + 0.1 * fy, 0.9 * fy + 0.1 * fx
        if i >= discard:
            out[i - discard] = (int(x * 1000000.0) % 256) ^ (int(y * 1000000.0) % 256)
    return out


def coupled_from_state(x, y, n, discard=1000):
    return _coupled(float(x), float(y), n, discard).tobytes()


@njit(cache=True)
def _henon(x, y, n, discard):
    out = np.empty(n, dtype=np.uint8)
    for i in range(discard + n):
        x, y = 1.0 - 1.4 * x * x + y, 0.3 * x
        if i >= discard:
            out[i - discard] = int(np.floor(x * 1000000.0)) % 256
    return out


def henon(x0, y0, n):
    return _henon(float(x0), float(y0), n, 1000).tobytes()


def lorenz(u0, n, h=0.005, every=20):
    """One byte from x(t) every `every` RK4 steps (consecutive steps are strongly correlated)."""
    from ..maps.lorenz import trajectory

    x = trajectory(u0, h, 2000 + every * n)[2000 + every::every, 0][:n]
    return (np.floor(x * SCALE).astype(np.int64) % 256).astype(np.uint8).tobytes()


def threshold_logistic(x0, n, r=3.99):
    """One bit per iteration (x > 1/2), a common but strongly biased choice for r < 4."""
    from ..maps.logistic import orbit

    bits = orbit(x0, r, 8 * n, discard=1000) > 0.5
    return np.packbits(bits).tobytes()


def aes_ctr(n, key=None, nonce=None):
    key, nonce = key or os.urandom(32), nonce or os.urandom(16)
    enc = Cipher(algorithms.AES(key), modes.CTR(nonce)).encryptor()
    return enc.update(bytes(n)) + enc.finalize()


def coupled_keyed(seed, n):
    """The tutorial's final keystream: absorb the seed into (x, y), then run the coupled pair."""
    x, y = 0.3, 0.7
    for byte in bytes(seed):
        x = 0.1 + 0.8 * ((x + (byte + 1) / 257) % 1)
        y = 0.1 + 0.8 * ((y + x) % 1)
        for _ in range(20):
            fx = 3.99 * x * (1.0 - x)
            fy = 3.995 * y * (1.0 - y)
            x, y = 0.9 * fx + 0.1 * fy, 0.9 * fy + 0.1 * fx
    return coupled_from_state(x, y, n)
