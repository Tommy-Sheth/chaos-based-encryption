import subprocess
import sys

import pytest

from chaos_encryption.encryption import AuthenticationError, decrypt, encrypt, generate_key


@pytest.mark.parametrize("n", [0, 1, 15, 16, 17, 100_003])
def test_round_trip_binary(n):
    key = generate_key()
    data = (bytes(range(256)) * (n // 256 + 1))[:n]
    assert decrypt(key, encrypt(key, data)) == data


def test_associated_data_is_authenticated():
    key = generate_key()
    message = encrypt(key, b"payload", aad=b"to: alice")
    assert decrypt(key, message, aad=b"to: alice") == b"payload"
    with pytest.raises(AuthenticationError):
        decrypt(key, message, aad=b"to: mallory")


@pytest.mark.parametrize("position", [0, 5, 21, -33, -1])
def test_any_modification_is_rejected(position):
    key = generate_key()
    message = bytearray(encrypt(key, b"PAY 100 to account 7"))
    message[position] ^= 1
    with pytest.raises(AuthenticationError):
        decrypt(key, bytes(message))


def test_truncation_and_wrong_key_are_rejected():
    key = generate_key()
    message = encrypt(key, b"hello world")
    for bad in (message[:-1], message[:40], b"", b"STL1"):
        with pytest.raises(AuthenticationError):
            decrypt(key, bad)
    with pytest.raises(AuthenticationError):
        decrypt(generate_key(), message)


def test_command_line(tmp_path):
    run = lambda *a: subprocess.run([sys.executable, "-m", "chaos_encryption", *map(str, a)],
                                    capture_output=True, text=True)
    (tmp_path / "plain").write_bytes(b"\x00\x01binary\xff")
    assert run("keygen", tmp_path / "k").returncode == 0
    assert run("keygen", tmp_path / "k").returncode == 1  # never overwrites
    assert run("encrypt", tmp_path / "k", tmp_path / "plain", tmp_path / "ct").returncode == 0
    assert run("decrypt", tmp_path / "k", tmp_path / "ct", tmp_path / "out").returncode == 0
    assert (tmp_path / "out").read_bytes() == b"\x00\x01binary\xff"
    assert run("decrypt", tmp_path / "k", tmp_path / "plain", tmp_path / "out").returncode == 1
