"""Avalanche measurements: how much output changes when one input bit changes."""
import numpy as np


def flip_bit(data, i):
    out = bytearray(data)
    out[i // 8] ^= 1 << (i % 8)
    return bytes(out)


def bit_difference(a, b):
    """Fraction of differing bits."""
    x = np.frombuffer(a, np.uint8) ^ np.frombuffer(b, np.uint8)
    return float(np.unpackbits(x).mean())


def avalanche(f, base, n_bits=None):
    """Differing-output fraction for every single-bit flip of `base`. f: bytes -> bytes."""
    reference = f(base)
    n_bits = n_bits or 8 * len(base)
    return np.array([bit_difference(reference, f(flip_bit(base, i))) for i in range(n_bits)])
