"""Eight tests from NIST SP 800-22 Rev. 1a, implemented from the text.

These are sanity checks. NIST has stated that the suite should not be used to
assess cryptographic random number generators: passing shows only that these
particular statistics look ordinary.
"""
import numpy as np
from scipy.special import erfc, gammaincc
from scipy.stats import norm


def bits_from_bytes(data):
    return np.unpackbits(np.frombuffer(bytes(data), dtype=np.uint8))


def frequency(b):
    s = abs(2 * int(b.sum()) - b.size)
    return float(erfc(s / np.sqrt(2 * b.size)))


def block_frequency(b, m=128):
    n = b.size // m
    pi = b[:n * m].reshape(n, m).mean(axis=1)
    return float(gammaincc(n / 2, 4 * m * ((pi - 0.5) ** 2).sum() / 2))


def runs(b):
    n, pi = b.size, b.mean()
    if abs(pi - 0.5) >= 2 / np.sqrt(n):
        return 0.0
    v = 1 + int((b[1:] != b[:-1]).sum())
    return float(erfc(abs(v - 2 * n * pi * (1 - pi)) / (2 * np.sqrt(2 * n) * pi * (1 - pi))))


def longest_run(b):
    """128-bit blocks (the form for 6272 <= n < 750000)."""
    m, k = 128, 5
    probs = np.array([0.1174, 0.2430, 0.2493, 0.1752, 0.1027, 0.1124])
    n = b.size // m
    v = np.zeros(6)
    for block in b[:n * m].reshape(n, m):
        zeros = np.flatnonzero(np.concatenate(([0], block, [0])) == 0)
        longest = int(np.diff(zeros).max()) - 1
        v[min(max(longest, 4), 9) - 4] += 1
    stat = ((v - n * probs) ** 2 / (n * probs)).sum()
    return float(gammaincc(k / 2, stat / 2))


def spectral(b):
    n = b.size
    mod = np.abs(np.fft.rfft(2.0 * b - 1))[:n // 2]
    threshold = np.sqrt(np.log(1 / 0.05) * n)
    d = ((mod < threshold).sum() - 0.95 * n / 2) / np.sqrt(n * 0.95 * 0.05 / 4)
    return float(erfc(abs(d) / np.sqrt(2)))


def _pattern_counts(b, m):
    ext = np.concatenate([b, b[:m - 1]]).astype(np.int64)
    codes = np.zeros(b.size, dtype=np.int64)
    for i in range(m):
        codes = (codes << 1) | ext[i:i + b.size]
    return np.bincount(codes, minlength=1 << m)


def serial(b, m=5):
    def psi(k):
        if k <= 0:
            return 0.0
        return float((2 ** k / b.size) * (_pattern_counts(b, k).astype(float) ** 2).sum() - b.size)

    d1 = psi(m) - psi(m - 1)
    d2 = psi(m) - 2 * psi(m - 1) + psi(m - 2)
    return float(gammaincc(2 ** (m - 2), d1 / 2)), float(gammaincc(2 ** (m - 3), d2 / 2))


def approximate_entropy(b, m=5):
    def phi(k):
        p = _pattern_counts(b, k) / b.size
        p = p[p > 0]
        return (p * np.log(p)).sum()

    stat = 2 * b.size * (np.log(2) - (phi(m) - phi(m + 1)))
    return float(gammaincc(2 ** (m - 1), stat / 2))


def cumulative_sums(b):
    n = b.size
    z = int(np.abs(np.cumsum(2 * b.astype(np.int64) - 1)).max())
    root = np.sqrt(n)
    lo = lambda a: int(a / 4)  # truncation toward zero, as in the NIST reference code
    k1 = np.arange(lo(-n / z + 1), lo(n / z - 1) + 1)
    k2 = np.arange(lo(-n / z - 3), lo(n / z - 1) + 1)
    s1 = (norm.cdf((4 * k1 + 1) * z / root) - norm.cdf((4 * k1 - 1) * z / root)).sum()
    s2 = (norm.cdf((4 * k2 + 3) * z / root) - norm.cdf((4 * k2 + 1) * z / root)).sum()
    return float(1 - s1 + s2)


def run_all(bits):
    s1, s2 = serial(bits)
    return {"frequency": frequency(bits), "block frequency": block_frequency(bits), "runs": runs(bits),
            "longest run": longest_run(bits), "spectral": spectral(bits), "serial 1": s1, "serial 2": s2,
            "approx. entropy": approximate_entropy(bits), "cumulative sums": cumulative_sums(bits)}


def pass_proportions(make_stream, sequences=100, n_bytes=12_500, alpha=0.01):
    """Fraction of `sequences` passing each test. make_stream(i, n) returns n bytes."""
    passed = {}
    for i in range(sequences):
        for name, p in run_all(bits_from_bytes(make_stream(i, n_bytes))).items():
            passed[name] = passed.get(name, 0) + (p >= alpha)
    return {k: v / sequences for k, v in passed.items()}


def minimum_pass_proportion(sequences, alpha=0.01):
    """Lower edge of the three-sigma band in SP 800-22 section 4.2.1."""
    return (1 - alpha) - 3 * np.sqrt(alpha * (1 - alpha) / sequences)
