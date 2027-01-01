import numpy as np
import pytest

from chaos_encryption.encryption import derive_material, encrypt, generate_key
from chaos_encryption.encryption import keystream as ks
from chaos_encryption.encryption.image import keyed_permutation, permute_pixels, recover_permutation

KEY = bytes(range(32))
NONCE = bytes(range(16))


def test_known_answer():
    """Fixed vector: a change here means old ciphertexts can no longer be read."""
    assert ks.keystream(KEY, NONCE, 32).hex() == "ba16091e0b48dac7f44f21683525008c2067be1ca1446c34828343759ff5e44d"


@pytest.mark.parametrize("n", [0, 1, 3, 4, 5, 4097])
def test_compiled_matches_reference(n):
    m = derive_material(KEY, NONCE)
    assert ks.keystream(KEY, NONCE, n) == ks.keystream_reference(m.state, m.breakpoints, m.counter, n)


def test_keystream_prefix_property():
    assert ks.keystream(KEY, NONCE, 1000)[:77] == ks.keystream(KEY, NONCE, 77)


def test_round_is_invertible():
    """Undo the generator's round to confirm that no states are merged."""
    p = derive_material(KEY, NONCE).breakpoints
    rot = lambda t, s: ((t << s) | (t >> (32 - s))) & 0xFFFFFFFF
    start = [1, 2**31, 7, 2**32 - 1]
    added = (11, 0, 13, 0)
    x = list(start)
    for i in range(4):
        x[i] = (x[i] + rot(ks.integer_step(x[(i + 1) % 4], p[i]), ks.ROTATIONS[i]) + added[i]) % 2**32
    for i in reversed(range(4)):
        x[i] = (x[i] - rot(ks.integer_step(x[(i + 1) % 4], p[i]), ks.ROTATIONS[i]) - added[i]) % 2**32
    assert x == start


def test_different_keys_and_nonces_give_different_output():
    a = encrypt(KEY, b"x" * 64, nonce=NONCE)
    assert a != encrypt(bytes(32), b"x" * 64, nonce=NONCE)
    assert a != encrypt(KEY, b"x" * 64, nonce=bytes(16))
    assert encrypt(KEY, b"x" * 64) != encrypt(KEY, b"x" * 64)


@pytest.mark.parametrize("bad", [b"", b"short", bytes(31), bytes(33), "a" * 32, 12345])
def test_invalid_keys(bad):
    with pytest.raises((ValueError, TypeError)):
        encrypt(bad, b"data")


def test_invalid_plaintext_and_nonce():
    with pytest.raises(TypeError):
        encrypt(generate_key(), "text")
    with pytest.raises(ValueError):
        encrypt(KEY, b"data", nonce=b"short")


def test_chosen_plaintext_breaks_fixed_permutation():
    shape = (300, 300)
    perm = keyed_permutation(shape, KEY, NONCE)
    found, queries = recover_permutation(lambda img: permute_pixels(img, perm), shape)
    assert queries == 3
    secret = np.random.default_rng(1).integers(0, 256, shape, dtype=np.uint8)
    restored = np.empty(secret.size, np.uint8)
    restored[found] = permute_pixels(secret, perm).ravel()
    assert np.array_equal(restored.reshape(shape), secret)
