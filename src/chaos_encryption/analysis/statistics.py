"""Descriptive statistics for byte sequences and images."""
from math import factorial

import numpy as np
from scipy.stats import chi2


def _u8(data):
    return np.frombuffer(bytes(data), dtype=np.uint8)


def byte_entropy(data):
    """Plug-in Shannon entropy in bits per byte (biased low for short inputs)."""
    p = np.bincount(_u8(data), minlength=256) / len(data)
    p = p[p > 0]
    return float(-(p * np.log2(p)).sum())


def chi_square_uniform(data):
    """(statistic, p-value) against equally likely byte values."""
    counts = np.bincount(_u8(data), minlength=256)
    expected = len(data) / 256
    stat = float(((counts - expected) ** 2 / expected).sum())
    return stat, float(chi2.sf(stat, 255))


def autocorrelation(x, max_lag=50):
    x = np.asarray(x, dtype=float)
    x = x - x.mean()
    denom = float(x @ x)
    return np.array([float(x[:x.size - k] @ x[k:]) / denom for k in range(max_lag + 1)])


def adjacent_correlation(image):
    """Pearson correlation of horizontal, vertical and diagonal neighbours (2-D array)."""
    a = np.asarray(image, dtype=float)
    pairs = {"horizontal": (a[:, :-1], a[:, 1:]), "vertical": (a[:-1], a[1:]),
             "diagonal": (a[:-1, :-1], a[1:, 1:])}
    return {k: float(np.corrcoef(u.ravel(), v.ravel())[0, 1]) for k, (u, v) in pairs.items()}


def npcr_uaci(a, b):
    """Percentage of changed pixels, and mean absolute change as a percentage of 255."""
    a, b = np.asarray(a, dtype=int), np.asarray(b, dtype=int)
    return float((a != b).mean() * 100), float(np.abs(a - b).mean() / 255 * 100)


def sample_entropy(x, m=2, tol=0.2):
    """Richman-Moorman sample entropy with tolerance tol * std."""
    x = np.asarray(x, dtype=float)
    r = tol * x.std()

    def matches(k):
        t = np.lib.stride_tricks.sliding_window_view(x, k)[:x.size - m]
        d = np.abs(t[:, None, :] - t[None, :, :]).max(axis=2)
        return (d <= r).sum() - len(t)

    return float(-np.log(matches(m + 1) / matches(m)))


def permutation_entropy(x, order=5):
    """Bandt-Pompe permutation entropy, normalised to [0, 1]."""
    windows = np.lib.stride_tricks.sliding_window_view(np.asarray(x), order)
    ranks = np.argsort(windows, axis=1, kind="stable")
    codes = ranks @ (order ** np.arange(order))
    p = np.unique(codes, return_counts=True)[1] / len(codes)
    return float(-(p * np.log(p)).sum() / np.log(factorial(order)))
