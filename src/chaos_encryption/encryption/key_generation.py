"""Key handling. A key is 32 random bytes, never a hand-picked decimal number.

HKDF-SHA256 (RFC 5869) turns (key, nonce) into the parameters of the chaotic
generator, and a separate HMAC key. Using a standard KDF keeps related keys and
nonces from giving related initial conditions, which a chaotic warm-up alone
does not guarantee.
"""
import secrets
from dataclasses import dataclass

from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.hkdf import HKDF

KEY_BYTES = 32
NONCE_BYTES = 16


@dataclass(frozen=True)
class Material:
    state: tuple      # four 32-bit lattice sites
    breakpoints: tuple  # four tent-map breakpoints, each in [1/4, 3/4) of 2^32
    counter: int      # 64-bit Weyl counter start
    mac_key: bytes


def generate_key():
    return secrets.token_bytes(KEY_BYTES)


def check_key(key):
    if not isinstance(key, (bytes, bytearray)) or len(key) != KEY_BYTES:
        raise ValueError(f"key must be {KEY_BYTES} bytes")


def derive_material(key, nonce):
    check_key(key)
    if len(nonce) != NONCE_BYTES:
        raise ValueError(f"nonce must be {NONCE_BYTES} bytes")
    okm = HKDF(algorithm=hashes.SHA256(), length=72, salt=bytes(nonce),
               info=b"chaos-encryption/stl128/v1").derive(bytes(key))
    words = [int.from_bytes(okm[i:i + 4], "little") for i in range(0, 32, 4)]
    return Material(
        state=tuple(words[:4]),
        breakpoints=tuple((1 << 30) + (w >> 1) for w in words[4:]),
        counter=int.from_bytes(okm[32:40], "little"),
        mac_key=okm[40:72],
    )
