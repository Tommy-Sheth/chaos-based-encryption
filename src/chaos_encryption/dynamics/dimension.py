"""Grassberger-Procaccia correlation dimension."""
import numpy as np
from scipy.spatial import cKDTree


def correlation_integral(points, radii):
    tree = cKDTree(points)
    n = len(points)
    pairs = tree.count_neighbors(tree, radii) - n
    return pairs / (n * (n - 1))


def correlation_dimension(points, radii=None):
    radii = np.logspace(-2.5, -1.0, 12) if radii is None else radii
    c = correlation_integral(points, radii)
    return float(np.polyfit(np.log(radii), np.log(c), 1)[0]), radii, c
