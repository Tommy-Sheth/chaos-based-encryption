# Benchmarks

Source: `experiments/08_performance.ipynb`. Raw timings: `results/data/08_performance.json`.

Recorded run: 2 x86_64 cores, Python 3.13.18, best of five, 4 MiB messages.

| Scheme | Encrypt MB/s | Decrypt MB/s | Peak memory per input byte |
|---|---|---|---|
| STL-128 + HMAC-SHA256 | 110 | 107 | 4.0 |
| AES-256-GCM | 7736 | 7467 | 1.0 |
| ChaCha20-Poly1305 | 3071 | 3169 | 1.0 |

Memory is what `tracemalloc` sees (Python and NumPy allocations). AES and ChaCha20 are native code with hardware support, so the comparison reflects implementations as much as algorithms. Every keystream here is O(n) in time. The pure-Python STL-128 reference runs at about 1 MB/s.
