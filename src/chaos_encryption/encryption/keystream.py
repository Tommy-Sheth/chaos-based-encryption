"""STL-128 keystream: a skew-tent lattice in exact integer arithmetic.

Four 32-bit sites x0..x3 are updated one after another:

    x_i <- x_i + rotl(T(x_{i+1}; p_i), s_i) + w_i    (mod 2^32)

T is the fixed-point skew tent map and w_i comes from a 64-bit Weyl counter.
Each update adds a function of *another* site, so the round is a bijection of
the 128-bit state (no states are merged, unlike iterating the tent map itself),
and the counter forces the period to be at least 2^64 rounds. Two rounds are
run per 32-bit output word x0 ^ x1 ^ x2 ^ x3.

The tent map supplies the nonlinearity. Nothing about its chaos over the reals
proves anything about the security of this construction.
"""
import numpy as np
from numba import njit

from ..maps.tent import integer_step
from .key_generation import derive_material

WEYL = 0x9E3779B97F4A7C15
ROTATIONS = (7, 11, 19, 23)
ROUNDS_PER_WORD = 2
WARMUP_ROUNDS = 32


@njit(cache=True)
def _generate(x, p, counter, weyl, n_words, warmup):
    two32 = np.uint64(1) << np.uint64(32)
    mask = two32 - np.uint64(1)
    rot = (np.uint64(7), np.uint64(11), np.uint64(19), np.uint64(23))
    out = np.empty(n_words, dtype=np.uint32)
    x = x.copy()
    total = warmup + 2 * n_words
    word = 0
    for rnd in range(total):
        counter = counter + weyl
        for i in range(4):
            v = x[(i + 1) % 4]
            if v < p[i]:
                t = (v << np.uint64(32)) // p[i]
            else:
                t = ((mask - v) << np.uint64(32)) // (two32 - p[i])
            t = ((t << rot[i]) | (t >> (np.uint64(32) - rot[i]))) & mask
            w = np.uint64(0)
            if i == 0:
                w = counter & mask
            elif i == 2:
                w = counter >> np.uint64(32)
            x[i] = (x[i] + t + w) & mask
        if rnd >= warmup and (rnd - warmup) % 2 == 1:
            out[word] = np.uint32(x[0] ^ x[1] ^ x[2] ^ x[3])
            word += 1
    return out


def keystream_from_state(state, breakpoints, counter, n_bytes, warmup=WARMUP_ROUNDS):
    if n_bytes < 0:
        raise ValueError("length must be non-negative")
    words = _generate(np.array(state, dtype=np.uint64), np.array(breakpoints, dtype=np.uint64),
                      np.uint64(counter), np.uint64(WEYL), (n_bytes + 3) // 4, warmup)
    return words.astype("<u4").tobytes()[:n_bytes]


def keystream(key, nonce, n_bytes):
    m = derive_material(key, nonce)
    return keystream_from_state(m.state, m.breakpoints, m.counter, n_bytes)


def keystream_reference(state, breakpoints, counter, n_bytes, warmup=WARMUP_ROUNDS):
    """Plain-Python version of the same algorithm, used to cross-check the compiled one."""

    mask = 0xFFFFFFFF
    x = list(state)
    out = bytearray()
    rnd = 0
    while len(out) < n_bytes:
        counter = (counter + WEYL) & 0xFFFFFFFFFFFFFFFF
        added = (counter & mask, 0, counter >> 32, 0)
        for i in range(4):
            t = integer_step(x[(i + 1) % 4], breakpoints[i])
            s = ROTATIONS[i]
            t = ((t << s) | (t >> (32 - s))) & mask
            x[i] = (x[i] + t + added[i]) & mask
        if rnd >= warmup and (rnd - warmup) % ROUNDS_PER_WORD == 1:
            out += (x[0] ^ x[1] ^ x[2] ^ x[3]).to_bytes(4, "little")
        rnd += 1
    return bytes(out[:n_bytes])


def xor_bytes(data, stream):
    a = np.frombuffer(bytes(data), dtype=np.uint8)
    b = np.frombuffer(stream, dtype=np.uint8, count=a.size)
    return (a ^ b).tobytes()
