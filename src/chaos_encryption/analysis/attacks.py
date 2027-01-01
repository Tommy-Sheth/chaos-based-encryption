"""Known-plaintext state recovery against the float-logistic keystreams.

A byte floor(10^6 x) mod 256 says that x lies in one of about 3900 intervals of
width 10^-6. Iterating an interval forward and keeping only the parts consistent
with the next byte discards wrong guesses within a few bytes. The recovered
state predicts every later byte; neither the seed nor the warm-up matters.
"""
import numpy as np
from numba import njit, prange

CELLS = 1_000_000
EPS = 4e-16


@njit
def _image(lo, hi, r):
    a = r * lo * (1.0 - lo)
    b = r * hi * (1.0 - hi)
    low, high = min(a, b), max(a, b)
    if lo < 0.5 < hi:
        high = r * 0.25
    return low - EPS, high + EPS


# ---------------------------------------------------------------- one map

@njit
def _alive_1d(lo, hi, ks, t, depth, r):
    """Is some orbit starting in [lo, hi] at step t consistent with ks[t+1 : depth]?"""
    if t + 1 >= depth:
        return True
    a, b = _image(lo, hi, r)
    k = ks[t + 1]
    c = int(a * 1e6)
    c += (k - c) % 256
    while c <= int(b * 1e6):
        u, v = max(a, c / 1e6), min(b, (c + 1) / 1e6)
        if u <= v and _alive_1d(u, v, ks, t + 1, depth, r):
            return True
        c += 256
    return False


def recover_logistic_state(stream, r=3.99, depth=80):
    """Return the map value x that produced stream[0], or None."""
    ks = np.frombuffer(bytes(stream[:depth]), np.uint8).astype(np.int64)
    depth = ks.size
    boxes = [(c / 1e6, (c + 1) / 1e6) for c in range(int(ks[0]), CELLS, 256)]
    boxes = [b for b in boxes if _alive_1d(b[0], b[1], ks, 0, min(depth, 12), r)]
    while boxes and boxes[0][1] - boxes[0][0] > 5e-16:
        halves = []
        for lo, hi in boxes:
            mid = 0.5 * (lo + hi)
            halves += [(lo, mid), (mid, hi)]
        boxes = [b for b in halves if _alive_1d(b[0], b[1], ks, 0, depth, r)]
    for lo, hi in boxes:
        x = lo
        for _ in range(64):
            x = np.nextafter(x, 0.0)
        while x <= hi + 64 * 1.2e-16:
            y = x
            for i in range(depth):
                if int(y * 1e6) % 256 != ks[i]:
                    break
                y = r * y * (1.0 - y)
            else:
                return float(x)
            x = np.nextafter(x, 1.0)
    return None


# ---------------------------------------------------------------- two coupled maps

@njit
def _alive_2d(xl, xh, yl, yh, ks, t, depth):
    if t + 1 >= depth:
        return True
    fl, fh = _image(xl, xh, 3.99)
    gl, gh = _image(yl, yh, 3.995)
    al, ah = 0.9 * fl + 0.1 * gl - EPS, 0.9 * fh + 0.1 * gh + EPS
    bl, bh = 0.9 * gl + 0.1 * fl - EPS, 0.9 * gh + 0.1 * fh + EPS
    k = ks[t + 1]
    for i in range(int(al * 1e6), int(ah * 1e6) + 1):
        u, v = max(al, i / 1e6), min(ah, (i + 1) / 1e6)
        if u > v:
            continue
        j = int(bl * 1e6)
        j += (((i & 255) ^ k) - j) % 256
        while j <= int(bh * 1e6):
            w, z = max(bl, j / 1e6), min(bh, (j + 1) / 1e6)
            if w <= z and _alive_2d(u, v, w, z, ks, t + 1, depth):
                return True
            j += 256
    return False


@njit(parallel=True)
def _scan(start, stop, ks, depth):
    """For each x cell in [start, stop), the first surviving y cell or -1."""
    found = np.full(stop - start, -1)
    for n in prange(stop - start):
        i = start + n
        j = (i & 255) ^ ks[0]
        while j < CELLS:
            if _alive_2d(i / 1e6, (i + 1) / 1e6, j / 1e6, (j + 1) / 1e6, ks, 0, depth):
                found[n] = j
                break
            j += 256
    return found


def _matches(x, y, ks):
    for k in ks:
        if (int(x * 1e6) & 255) ^ (int(y * 1e6) & 255) != k:
            return False
        fx, fy = 3.99 * x * (1.0 - x), 3.995 * y * (1.0 - y)
        x, y = 0.9 * fx + 0.1 * fy, 0.9 * fy + 0.1 * fx
    return True


@njit
def _path(xl, xh, yl, yh, ks, t, depth, path):
    """As _alive_2d, but record the box chosen at every step of the surviving path."""
    path[t, 0], path[t, 1], path[t, 2], path[t, 3] = xl, xh, yl, yh
    if t + 1 >= depth:
        return True
    fl, fh = _image(xl, xh, 3.99)
    gl, gh = _image(yl, yh, 3.995)
    al, ah = 0.9 * fl + 0.1 * gl - EPS, 0.9 * fh + 0.1 * gh + EPS
    bl, bh = 0.9 * gl + 0.1 * fl - EPS, 0.9 * gh + 0.1 * fh + EPS
    k = ks[t + 1]
    for i in range(int(al * 1e6), int(ah * 1e6) + 1):
        u, v = max(al, i / 1e6), min(ah, (i + 1) / 1e6)
        if u > v:
            continue
        j = int(bl * 1e6)
        j += (((i & 255) ^ k) - j) % 256
        while j <= int(bh * 1e6):
            w, z = max(bl, j / 1e6), min(bh, (j + 1) / 1e6)
            if w <= z and _path(u, v, w, z, ks, t + 1, depth, path):
                return True
            j += 256
    return False


def _pull_back(path):
    """Inverse iteration of a single point along the recorded path.

    Both Lyapunov exponents are positive, so the error in the starting guess
    (up to the cell width) shrinks on the way back. Pulling whole intervals back
    does not work: interval arithmetic ignores the correlation between x and y and
    its boxes stop shrinking (the wrapping effect).
    """
    x, y = 0.5 * (path[-1, 0] + path[-1, 1]), 0.5 * (path[-1, 2] + path[-1, 3])
    for box in path[-2::-1]:
        fx, fy = (0.9 * x - 0.1 * y) / 0.8, (0.9 * y - 0.1 * x) / 0.8
        dx = np.sqrt(max(0.0, 0.25 - fx / 3.99))
        dy = np.sqrt(max(0.0, 0.25 - fy / 3.995))
        x = 0.5 - dx if box[0] + box[1] < 1.0 else 0.5 + dx
        y = 0.5 - dy if box[2] + box[3] < 1.0 else 0.5 + dy
    return float(x), float(y)


def _neighbours(v, k=160):
    """v and the k doubles on either side of it, nearest first."""
    out, lo, hi = [v], v, v
    for _ in range(k):
        lo, hi = float(np.nextafter(lo, 0.0)), float(np.nextafter(hi, 1.0))
        out += [lo, hi]
    return out


def _refine(i, j, ks, depth):
    path = np.empty((depth, 4))
    if not _path(i / 1e6, (i + 1) / 1e6, j / 1e6, (j + 1) / 1e6, ks, 0, depth, path):
        return None
    xc, yc = _pull_back(path)
    ys = _neighbours(yc)
    for x in _neighbours(xc):
        for y in ys:
            if _matches(x, y, ks):
                return x, y
    return None


def recover_coupled_state(stream, x_cells=(0, CELLS), chunk=20_000, depth=200, progress=None):
    """Search x cells for the state (x, y) that produced stream[0]. Returns (state, cells searched)."""
    ks = np.frombuffer(bytes(stream[:depth]), np.uint8).astype(np.int64)
    depth = ks.size
    searched = 0
    for start in range(x_cells[0], x_cells[1], chunk):
        stop = min(start + chunk, x_cells[1])
        found = _scan(start, stop, ks, min(depth, 14))
        searched += stop - start
        for n in np.nonzero(found >= 0)[0]:
            i, j = start + int(n), int(found[n])
            # the scan reports one y cell per x cell; test all of them for this x
            for jj in range((i & 255) ^ int(ks[0]), CELLS, 256):
                if jj >= j and _alive_2d(i / 1e6, (i + 1) / 1e6, jj / 1e6, (jj + 1) / 1e6, ks, 0, depth):
                    state = _refine(i, jj, ks, depth)
                    if state is not None:
                        return state, searched
        if progress:
            progress(searched)
    return None, searched
