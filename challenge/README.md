# Cipher challenge

`challenge.hex` is one STL-128 message (`challenge.bin` is the same bytes). Recover the plaintext.

You have the full source: `src/chaos_encryption/encryption/`. The key is 32 random bytes and is not in this repository or its history. The message is `b"STL1" | nonce (16) | ciphertext | HMAC-SHA256 tag (32)`, so the plaintext length is the total length minus 52.

Honest expectation: no attack on STL-128 is known to the author, but it has had no outside review. If you find a distinguisher, a state-recovery method, or anything better than trying keys, that is a result worth reporting, even if it does not open this message.
