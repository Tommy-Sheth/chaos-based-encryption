# Security analysis and limitations

**STL-128 is a teaching construction. Do not protect real data with it.** Use AES-GCM or ChaCha20-Poly1305 from a maintained library.

## Threat model

The attacker knows the algorithm and all constants, sees ciphertexts and nonces, and may know or choose plaintexts. Only the 32-byte key is secret.

## Findings against the logistic-map constructions

| Finding | Evidence |
|---|---|
| A decimal $x_0$ is a small, guessable key | About $2^{52}$ doubles lie in $[0.25, 0.75]$ at best, and people pick far fewer |
| $x_0$ and $1-x_0$ are often the same key | Identical keystream for 49.8% of 2000 sampled values |
| No warm-up: a key wrong by $10^{-12}$ reads the first 22 bytes | Notebook 07 |
| One map: state from 80 known bytes | Under 1 s; all later bytes predicted |
| Two coupled maps, 32-byte key and nonce: state from 200 known bytes | 28 s on 2 cores in the recorded run (full sweep about 44 s); all later bytes predicted |
| Float orbits repeat | In `float32`, periods of at most a few thousand steps |

The attack recovers the internal state of one message, not the key, and does not affect the separate MAC key. A longer key does not help, because the generator's state after seeding is only two doubles and the output leaks them.

## STL-128: what can and cannot be said

**Structural facts**

* Nominal key: 256 bits. Hidden per-message generator state: 128 bits of sites, about 124 bits of breakpoints and a 64-bit counter.
* Keystream period is at least $2^{64}$ rounds.
* The round function is a bijection of the site state.

**Observed**

* Byte histogram, entropy and the implemented NIST tests look like AES-CTR at the sample sizes used.
* One flipped state bit changes about half of the first output bits.

**Not established**

* No lower bound on attack cost. No reduction to a hard problem.
* No serious attempt at differential, linear, algebraic, correlation or guess-and-determine cryptanalysis. The tent map is piecewise linear in each branch, up to integer truncation, which is the obvious place to start.
* Passing statistics says nothing about predictability. The broken coupled-map stream also passes them.

## General limitations

* Reusing a (key, nonce) pair reveals the XOR of two plaintexts. Nonces are 128-bit random values.
* Ciphertext length equals plaintext length.
* No replay protection, no key exchange, no forward secrecy.
* No side-channel hardening: the generator branches and divides on secret data, and Python cannot wipe keys from memory.
* A stream cipher has no diffusion, so image metrics such as NPCR are near zero for a one-pixel change under the same nonce.
