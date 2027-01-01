"""Image helpers: stream encryption of pixels, and a permutation-only scheme for contrast."""
import numpy as np

from ..maps import cat
from .keystream import keystream, xor_bytes


def encrypt_pixels(image, key, nonce):
    """XOR the raw pixel bytes with the keystream (the same call decrypts)."""
    img = np.asarray(image, dtype=np.uint8)
    data = img.tobytes()
    return np.frombuffer(xor_bytes(data, keystream(key, nonce, len(data))), np.uint8).reshape(img.shape)


def keyed_permutation(shape, key, nonce):
    n = int(np.prod(shape))
    words = np.frombuffer(keystream(key, nonce, 8 * n), dtype="<u8")
    return np.argsort(words, kind="stable")


def permute_pixels(image, perm):
    img = np.asarray(image)
    return img.ravel()[perm].reshape(img.shape)


def recover_permutation(oracle, shape):
    """Chosen-plaintext attack on any fixed permutation of a uint8 image.

    Each query image encodes one base-256 digit of every pixel's own index, so
    ceil(log_256(pixels)) queries reveal where every pixel went.
    """
    n = int(np.prod(shape))
    index = np.arange(n, dtype=np.int64)
    found = np.zeros(n, dtype=np.int64)
    queries, shift = 0, 0
    while (n - 1) >> shift or queries == 0:
        probe = ((index >> shift) & 0xFF).astype(np.uint8).reshape(shape)
        found |= oracle(probe).ravel().astype(np.int64) << shift
        queries += 1
        shift += 8
    return found, queries


__all__ = ["cat", "encrypt_pixels", "keyed_permutation", "permute_pixels", "recover_permutation"]
