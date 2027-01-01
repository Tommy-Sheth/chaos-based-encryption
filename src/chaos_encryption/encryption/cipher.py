"""Authenticated encryption: STL-128 keystream, then HMAC-SHA256 over everything sent.

Message layout:  b"STL1" | nonce (16) | ciphertext | tag (32)

The tag is checked in constant time before any decryption. Replayed messages are
not detected; that needs state on the receiver's side.
"""
import hashlib
import hmac
import secrets

from .key_generation import NONCE_BYTES, derive_material
from .keystream import keystream_from_state, xor_bytes

MAGIC = b"STL1"
TAG_BYTES = 32
MAX_BYTES = 1 << 32


class AuthenticationError(ValueError):
    """The message was altered, truncated, or opened with the wrong key."""


def _tag(mac_key, nonce, ciphertext, aad):
    mac = hmac.new(mac_key, digestmod=hashlib.sha256)
    # length prefix keeps the boundary between associated data and ciphertext unambiguous
    for part in (MAGIC, nonce, len(aad).to_bytes(8, "big"), aad, ciphertext):
        mac.update(part)
    return mac.digest()


def _check_bytes(name, value):
    if not isinstance(value, (bytes, bytearray, memoryview)):
        raise TypeError(f"{name} must be bytes, not {type(value).__name__}")
    return bytes(value)


def encrypt(key, plaintext, aad=b"", nonce=None):
    """Encrypt and authenticate. Leave `nonce` as None outside tests."""
    plaintext, aad = _check_bytes("plaintext", plaintext), _check_bytes("aad", aad)
    if len(plaintext) > MAX_BYTES:
        raise ValueError("message too long")
    nonce = secrets.token_bytes(NONCE_BYTES) if nonce is None else _check_bytes("nonce", nonce)
    m = derive_material(key, nonce)
    stream = keystream_from_state(m.state, m.breakpoints, m.counter, len(plaintext))
    ciphertext = xor_bytes(plaintext, stream)
    return MAGIC + nonce + ciphertext + _tag(m.mac_key, nonce, ciphertext, aad)


def decrypt(key, message, aad=b""):
    message, aad = _check_bytes("message", message), _check_bytes("aad", aad)
    if len(message) < len(MAGIC) + NONCE_BYTES + TAG_BYTES or not message.startswith(MAGIC):
        raise AuthenticationError("not an STL1 message")
    nonce = message[4:4 + NONCE_BYTES]
    ciphertext = message[4 + NONCE_BYTES:-TAG_BYTES]
    m = derive_material(key, nonce)
    if not hmac.compare_digest(message[-TAG_BYTES:], _tag(m.mac_key, nonce, ciphertext, aad)):
        raise AuthenticationError("authentication failed")
    return xor_bytes(ciphertext, keystream_from_state(m.state, m.breakpoints, m.counter, len(ciphertext)))
