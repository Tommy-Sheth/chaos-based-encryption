"""Arnold cat map (i, j) -> (i + j, i + 2 j) mod N, used as a pixel permutation."""
import numpy as np


def permute(image, iterations=1):
    img = np.asarray(image)
    n = img.shape[0]
    if img.shape[1] != n:
        raise ValueError("the cat map needs a square image")
    i, j = np.indices((n, n))
    ni, nj = (i + j) % n, (i + 2 * j) % n
    for _ in range(iterations):
        out = np.empty_like(img)
        out[ni, nj] = img[i, j]
        img = out
    return img


def period(n):
    """Smallest k > 0 with A^k = I mod n, where A = [[1, 1], [1, 2]]."""
    if n < 2:
        return 1
    a, b, c, d = 1, 1, 1, 2
    k = 1
    while (a % n, b % n, c % n, d % n) != (1, 0, 0, 1):
        a, b, c, d = (a + c) % n, (b + d) % n, (a + 2 * c) % n, (b + 2 * d) % n
        k += 1
    return k
