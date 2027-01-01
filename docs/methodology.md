# Methodology

## Numerical assumptions

* Floating point is IEEE 754. `float64` unless a notebook says otherwise. No fast-math.
* Results that depend on exact bit patterns of float orbits (the baseline keystreams, the attack) depend on the order of operations written in the code.
* STL-128 uses only 64-bit unsigned integer arithmetic, so its output does not depend on the floating-point unit. A known-answer test fixes one keystream.
* Lorenz integration is classical RK4, checked against SciPy's DOP853 (observed order about 4).
* Lyapunov exponents are in natural units (nats per step or per time unit).
* Divergence slopes are fitted only between a noise floor and a ceiling below saturation.

## STL-128

1. `HKDF-SHA256(key, salt = nonce)` gives 72 bytes: four 32-bit sites, four breakpoints mapped into $[2^{30}, 3\cdot2^{30})$, a 64-bit counter start and a 32-byte MAC key.
2. A round advances the counter by an odd constant and updates the sites in order:
   $x_i \leftarrow x_i + \mathrm{rotl}(T_{p_i}(x_{i+1}), s_i) + w_i \pmod{2^{32}}$, with $s = (7, 11, 19, 23)$, $w_0, w_2$ the low and high counter words and $w_1=w_3=0$.
3. After 32 warm-up rounds, every second round emits $x_0\oplus x_1\oplus x_2\oplus x_3$ (little-endian).
4. Ciphertext is plaintext XOR keystream. The tag is HMAC-SHA256 over magic, nonce, associated data (length-prefixed) and ciphertext.

Why these choices:

| Choice | Reason |
|---|---|
| Integers, not floats | Sender and receiver must get identical bits on any machine |
| Tent map | Uniform invariant measure and exactly known exponent, unlike the logistic map |
| Each site updated using a different site | The round is invertible, so states never merge (iterating a tent map alone is 2-to-1) |
| Weyl counter | Period of at least $2^{64}$ rounds, independent of the chaotic part |
| HKDF for initial conditions | Related keys or nonces do not give related orbits |
| HMAC-SHA256 | A standard MAC; a home-made chaotic hash would add an unproven component |

The chaotic map contributes the nonlinearity. Once states are integers mod $2^{32}$ and combined by rotation and addition, "Lyapunov exponent" no longer describes the cipher. This is an ARX-like construction that uses a tent map, not a physical chaotic system.

## Statistics

The NIST tests are implemented from SP 800-22 Rev. 1a and checked against the worked examples in the text (frequency, block frequency, runs, serial, approximate entropy, cumulative sums). Longest-run and spectral tests have no such unit test here. The other seven tests of the suite are not implemented.

## Reproducing

Notebooks use fixed seeds for sampled parameters. Timings, and the attack's run time, depend on the machine. The challenge message and `encrypt()` use fresh randomness by design.
