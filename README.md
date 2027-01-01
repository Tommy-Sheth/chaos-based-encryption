# Chaos-based encryption: a computational physics study

How do nonlinear maps become chaotic, what does a computer do to that chaos, and is it enough to build a cipher?

This repository studies the logistic, tent, Henon and Lorenz systems numerically, builds a stream cipher around a tent-map lattice, and attacks the simpler constructions until they break.

> This is coursework-level research code. **Do not use it to protect real data.** Use AES-GCM or ChaCha20-Poly1305.

## Main results

* Logistic map: period-doubling points and Feigenbaum's constant (4.669202 from superstable orbits), with about 10% of sampled `r` in (3.57, 4] falling in periodic windows.
* Finite precision: `float64` leaves the exact orbit (error above 0.1) after 51 steps; three algebraically identical formulas disagree after about 60; a `float32` logistic map repeats within 7040 steps for all 400 seeds tried.
* A keystream of the form `floor(10^6 x) mod 256` is **broken by known plaintext**. With one map, 80 bytes recover the state in under a second. With two coupled maps seeded by a random 32-byte key, 200 bytes recover it in under a minute on 2 cores.
* The STL-128 cipher here passes the same statistical checks as AES-CTR. So does the broken coupled-map stream, which is the point: statistics are not security.

## Research question

Chaotic systems are deterministic, sensitive to initial conditions and statistically irregular. Which of these properties survive on a digital computer, and which of them matter for secrecy?

Three things are kept separate throughout:

* **Chaos** is a property of a dynamical system over the real numbers.
* **Pseudorandom generation** is an algorithm whose output looks random under chosen tests.
* **Cryptographic security** means that someone who knows the algorithm, and sees output, still cannot predict or distinguish it without the key.

Neither of the first two implies the third. Equations and derivations are in [docs/mathematical_background.md](docs/mathematical_background.md).

## Systems studied

| System | Role here |
|---|---|
| Logistic map | Route to chaos; the baseline cipher that gets broken |
| Skew tent map | Uniform density and exact Lyapunov exponent; nonlinearity of STL-128 |
| Henon map | Two-dimensional strange attractor |
| Lorenz system | Continuous time, numerical integration |
| Arnold cat map | Pixel permutation, and why it is periodic |

Numerical methods: direct iteration, RK4, Benettin/QR for Lyapunov spectra, Newton's method for superstable orbits, Grassberger-Procaccia for correlation dimension, Brent's algorithm for cycles, and 400-digit reference orbits with mpmath.

## The cipher (STL-128)

```
key (32 bytes) + nonce (16 bytes)
        | HKDF-SHA256
        v
sites x0..x3, breakpoints p0..p3, counter, MAC key
        |
        v   x_i <- x_i + rotl(T_p(x_{i+1}), s_i) + w_i   (mod 2^32), 2 rounds per word
keystream = x0 ^ x1 ^ x2 ^ x3
        |
ciphertext = plaintext ^ keystream
tag = HMAC-SHA256(MAC key, header, nonce, associated data, ciphertext)
```

Integer arithmetic makes it exactly reproducible. Each round is invertible, so no state is lost, and the counter guarantees a period of at least 2^64 rounds. Design reasons are in [docs/methodology.md](docs/methodology.md).

## Experiments

| Notebook | Question |
|---|---|
| [01](experiments/01_logistic_map.ipynb) | Which parameters give which behaviour? |
| [02](experiments/02_sensitivity.ipynb) | How fast do nearby orbits separate? |
| [03](experiments/03_phase_space.ipynb) | What do the attractors look like? |
| [04](experiments/04_sequence_analysis.ipynb) | How random are the sequences and byte streams? |
| [05](experiments/05_numerical_precision.ipynb) | What does finite precision change? |
| [06](experiments/06_encryption_analysis.ipynb) | How does the cipher behave on images and under small changes? |
| [07](experiments/07_attacks.ipynb) | Can the logistic-map ciphers be broken? |
| [08](experiments/08_performance.ipynb) | What does it cost? |

## Results

### Route to chaos
![Bifurcation diagram and Lyapunov exponent](results/figures/01_bifurcation_lyapunov.png)

Orbit-average Lyapunov exponents agree with direct divergence fits (0.691 against ln 2 = 0.693 at r = 4).

### Attractors
![Lorenz attractor and divergence](results/figures/03_lorenz.png)

| Quantity | Computed |
|---|---|
| Henon largest exponent | 0.418 |
| Henon correlation dimension | 1.20 |
| Lorenz spectrum | 0.908, -0.001, -14.574 |

### Finite precision
![Formula divergence](results/figures/05_formula_divergence.png)
![Cycle length against word size](results/figures/05_cycle_length.png)

Cycle lengths of a fixed-point logistic map grow roughly like 2^(n/2), not 2^n.

### Statistics
![NIST pass proportions](results/figures/04_nist.png)

Thresholding the logistic map at 1/2 fails badly for r = 3.99. Taking digits deep in the mantissa looks uniform, yet is exactly what the attack exploits.

### Images
![Image encryption](results/figures/06_image.png)

| Image | Horizontal correlation | Entropy (bits/byte) |
|---|---|---|
| Plain | 0.971 | 5.96 |
| Permutation only | 0.001 | 5.96 |
| STL-128 | -0.007 | 7.997 |

Permutation alone is fully recovered with 2 chosen images.

### Performance
![Throughput](results/figures/08_throughput.png)

STL-128 with HMAC runs at about 110 MB/s, against 3.1 GB/s for ChaCha20-Poly1305 and 7.7 GB/s for AES-256-GCM on the same machine.

## Security analysis

Read [docs/security_limitations.md](docs/security_limitations.md). In short: the logistic constructions are broken; for STL-128 no attack has been found, but none has been seriously attempted by anyone else, and no security claim is made.

## Installation

Python 3.10 or newer.

```bash
git clone https://github.com/Tommy-Sheth/chaos-based-encryption
cd chaos-based-encryption
python -m venv .venv && source .venv/bin/activate     # Windows: .venv\Scripts\activate
pip install -e ".[dev]"
pytest
```

## Usage

```bash
python -m chaos_encryption keygen my.key
python -m chaos_encryption encrypt my.key message.txt message.bin
python -m chaos_encryption decrypt my.key message.bin recovered.txt
```

```python
from chaos_encryption.encryption import encrypt, decrypt, generate_key

key = generate_key()
message = encrypt(key, b"attack at dawn", aad=b"to: bob")
assert decrypt(key, message, aad=b"to: bob") == b"attack at dawn"
```

Never commit a key. `*.key` is in `.gitignore`.

## Reproducing the results

```bash
pip install -r requirements.txt && pip install -e .
for f in experiments/*.ipynb; do jupyter nbconvert --to notebook --execute --inplace "$f"; done
```

`requirements.txt` pins the versions used for the committed results. Timings vary between machines.

## Cipher challenge

One STL-128 message, key not published. Details in [challenge/](challenge/).

```
53544c317f216929c008442ace3863f881667ef32557a54969fdaac211247eab
71b3279be58372b94827e01aac5609cf5edef416edf1c61702a02dfb3cf6aec3
f9292ba73de9789eaf42075309f8eb274494f669873bd1c9ddbedfd59b1f1c72
2d1f5ead8007348bb01d51edba128216a14af2315531e69d912780862bf1cf55
19eb81acb0901370ea306eea920a5d9555cea73c5db981a9135a5435a885975e
8b12b602741237eab886d62479620f2e7df2597214eca80a2ad166ecc532c4fc
63416b1925e9412a0c7799136720a9d15d4e659a088d7d3e7cf936b19f1dfb51
7355bbe3f2c4fc3d778c8148272b7ca91f22d50e90197009d1ab25283040c5ac
e5468371531bd850978d2a551c127ec9187019e7e2
```

## Limitations

* STL-128 has had no independent cryptanalysis.
* Pure Python with numba; no protection against side channels.
* No asymmetric encryption or key exchange. (Public-key schemes built on Chebyshev polynomials over the reals have been broken; see Bergamo et al.)
* The NIST suite is only partly implemented (8 tests).
* Lorenz stable manifolds and the homoclinic bifurcation are not studied.

## References

1. R. M. May, "Simple mathematical models with very complicated dynamics", *Nature* 261, 459 (1976).
2. E. N. Lorenz, "Deterministic nonperiodic flow", *J. Atmos. Sci.* 20, 130 (1963).
3. M. Henon, "A two-dimensional mapping with a strange attractor", *Commun. Math. Phys.* 50, 69 (1976).
4. M. J. Feigenbaum, "Quantitative universality for a class of nonlinear transformations", *J. Stat. Phys.* 19, 25 (1978).
5. G. Benettin, L. Galgani, A. Giorgilli, J.-M. Strelcyn, "Lyapunov characteristic exponents for smooth dynamical systems", *Meccanica* 15, 9 (1980).
6. P. Grassberger, I. Procaccia, "Characterization of strange attractors", *Phys. Rev. Lett.* 50, 346 (1983).
7. S. M. Hammel, J. A. Yorke, C. Grebogi, "Do numerical orbits of chaotic dynamical processes represent true orbits?", *J. Complexity* 3, 136 (1987).
8. W. Tucker, "A rigorous ODE solver and Smale's 14th problem", *Found. Comput. Math.* 2, 53 (2002).
9. S. H. Strogatz, *Nonlinear Dynamics and Chaos*.
10. G. Alvarez, S. Li, "[Some basic cryptographic requirements for chaos-based cryptosystems](https://arxiv.org/abs/nlin/0311039)", *Int. J. Bifurc. Chaos* 16, 2129 (2006).
11. S. Li, G. Chen, X. Mou, "On the dynamical degradation of digital piecewise linear chaotic maps", *Int. J. Bifurc. Chaos* 15, 3119 (2005).
12. K. J. Persohn, R. J. Povinelli, "Analyzing logistic map pseudorandom number generators for periodicity induced by finite precision floating-point representation", *Chaos Solitons Fractals* 45, 238 (2012).
13. P. Bergamo, P. D'Arco, A. De Santis, L. Kocarev, "[Security of public-key cryptosystems based on Chebyshev polynomials](https://arxiv.org/abs/cs/0411030)", *IEEE Trans. Circuits Syst. I* 52, 1382 (2005).
14. NIST SP 800-22 Rev. 1a, and the [2022 decision to revise it](https://csrc.nist.gov/news/2022/decision-to-revise-nist-sp-800-22-rev-1a).
15. RFC 5869 (HKDF) and RFC 2104 (HMAC).

## Acknowledgements

The project follows the course [Computational Physics: Chaos-Based Encryption](https://github.com/Arham-cyber/Computational-Physics-Project-Chaos-based-encryption) by Arham Nimani, which supplied the question, the weekly programme and the step-by-step logistic-map cipher. That repository has no licence, so none of its code, text or files is copied here. The baseline keystreams in `encryption/baselines.py` are re-implementations of the construction its Week 3 notebook teaches, written so that it can be analysed; they match its output byte for byte.

This repository was developed with AI assistance (Claude).

## Licence

MIT. See [LICENSE](LICENSE).
