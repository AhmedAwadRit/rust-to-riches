"""Noise on 3D points, so patterns run across UV seams without a break."""
import numpy as np
from scipy.ndimage import binary_dilation, map_coordinates
from scipy.spatial import cKDTree

_L = np.random.default_rng(7).random((64, 64, 64)).astype(np.float32)


def value(p, seed=0):
    """Smooth noise 0..1 with features about one unit wide."""
    p = np.asarray(p, np.float32) + np.array([17.13, 5.71, 31.9], np.float32) * (seed + 1); i = np.floor(p); f = p - i
    return map_coordinates(_L, (i + f * f * (3 - 2 * f)).T % 64, order=1, mode="grid-wrap", prefilter=False)


def fbm(p, octaves=4, seed=0, gain=0.5):
    s, a, t = 0, 1, 0
    for o in range(octaves):
        s = s + a * value(p * 2 ** o, seed + o); t += a; a *= gain
    return s / t


def cells(p, seed=0, jitter=0.9):
    """Worley on a jittered grid with unit cells. Returns distance to the border between cells (0 on it), and a random number per cell."""
    lo = np.floor(p.min(0)).astype(np.int64) - 2; n = np.ceil(p.max(0)).astype(np.int64) + 3 - lo; full = np.zeros(n, bool); c = np.floor(p).astype(np.int64) - lo
    full[c[:, 0], c[:, 1], c[:, 2]] = True
    g = np.argwhere(binary_dilation(full, np.ones((3, 3, 3), bool))) + lo; r = np.random.default_rng(seed)
    q = g + 0.5 + (r.random(g.shape) - 0.5) * jitter; d, i = cKDTree(q).query(p, k=2, workers=4)
    return (d[:, 1] ** 2 - d[:, 0] ** 2) / np.maximum(2 * np.linalg.norm(q[i[:, 1]] - q[i[:, 0]], axis=1), 1e-6), r.random(len(q))[i[:, 0]]


def polyline(p, pts, far=15.0):
    """Distance from 2D or 3D points to a polyline (999 beyond `far`), and where along it (0..1)."""
    pts = np.asarray(pts, float); c = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))]); s = np.linspace(0, c[-1], int(c[-1] / .12) + 2)
    q = np.stack([np.interp(s, c, pts[:, k]) for k in range(pts.shape[1])], 1); d, i = cKDTree(q).query(p, distance_upper_bound=far, workers=4)
    return np.where(np.isinf(d), 999.0, d), np.where(np.isinf(d), 0, np.minimum(i, len(s) - 1) / (len(s) - 1))


def smooth_line(pts, n=24):
    """Catmull-Rom through the points."""
    p = np.asarray(pts, float); p = np.concatenate([[2 * p[0] - p[1]], p, [2 * p[-1] - p[-2]]]); out = []
    for i in range(1, len(p) - 2):
        t = np.linspace(0, 1, n, endpoint=i == len(p) - 3)[:, None]; a, b, c, d = p[i - 1:i + 3]
        out.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t ** 2 + (3 * b - a - 3 * c + d) * t ** 3))
    return np.concatenate(out)
