"""Castings as signed distance fields: add lumps, cut hollows, get fillets for free, then mesh and decimate.

All lengths are millimeters. An Sdf is a list of operations; each one only touches the box around its primitive,
so a block with a hundred primitives still evaluates in seconds. The same field later gives exact normals.
"""
import numpy as np

F = np.float32
AX = {'x': (1, 2, 0), 'y': (0, 2, 1), 'z': (0, 1, 2)}  # (u, v, t) columns for a profile extruded along an axis


def unit(v):
    v = np.asarray(v, float)
    return v / np.linalg.norm(v)


def frame(d):
    """Two unit vectors square to d."""
    d = unit(d)
    a = np.array([0, 0, 1.0]) if abs(d[2]) < 0.9 else np.array([1.0, 0, 0])
    u = unit(np.cross(a, d))
    return u, np.cross(d, u), d


class Prim:
    def __init__(self, f, lo, hi):
        self.f, self.lo, self.hi = f, np.asarray(lo, float), np.asarray(hi, float)


def _poly2(U, V, pts):
    pts = np.asarray(pts, F)
    d = np.full(U.shape, 1e9, F)
    s = np.ones(U.shape, bool)
    n = len(pts)
    for i in range(n):
        a, b = pts[i], pts[i - 1]
        ex, ey = b[0] - a[0], b[1] - a[1]
        wx, wy = U - a[0], V - a[1]
        t = np.clip((wx * ex + wy * ey) / max(ex * ex + ey * ey, 1e-9), 0, 1)
        bx, by = wx - ex * t, wy - ey * t
        np.minimum(d, bx * bx + by * by, out=d)
        c1, c2, c3 = V >= a[1], V < b[1], ex * wy > ey * wx
        s ^= (c1 & c2 & c3) | (~c1 & ~c2 & ~c3)
    d = np.sqrt(d)
    return np.where(s, d, -d)


def _cap(d2, dt, r):
    """Extrude a 2D distance: rounded where the wall meets the end."""
    a, b = d2 + r, dt + r
    return np.minimum(np.maximum(a, b), 0) + np.sqrt(np.maximum(a, 0) ** 2 + np.maximum(b, 0) ** 2) - r


def ext(poly, axis, lo, hi, r=1.5, draft=0.0, ref=None):
    """Profile extruded along an axis. draft in degrees narrows it as t grows (negative: as t falls)."""
    u, v, t = AX[axis]
    poly = np.asarray(poly, float)
    k = np.tan(np.radians(draft))
    ref = lo if ref is None else ref
    mid, half = (lo + hi) / 2, (hi - lo) / 2
    grow = max(0, -k * (hi - ref), -k * (lo - ref))
    L, H = np.zeros(3), np.zeros(3)
    L[u], L[v], L[t] = poly[:, 0].min() - grow, poly[:, 1].min() - grow, lo
    H[u], H[v], H[t] = poly[:, 0].max() + grow, poly[:, 1].max() + grow, hi

    def f(P):
        d2 = _poly2(P[..., u], P[..., v], poly)
        if k:
            d2 = d2 + F(k) * (P[..., t] - F(ref))
        return _cap(d2, np.abs(P[..., t] - F(mid)) - F(half), F(r))
    return Prim(f, L, H)


def box(lo, hi, r=1.5):
    lo, hi = np.minimum(lo, hi).astype(float), np.maximum(lo, hi).astype(float)
    c, h = ((lo + hi) / 2).astype(F), ((hi - lo) / 2 - r).astype(F)

    def f(P):
        q = np.abs(P - c) - h
        return np.sqrt((np.maximum(q, 0) ** 2).sum(-1)) + np.minimum(q.max(-1), 0) - F(r)
    return Prim(f, lo, hi)


def rev(profile, p0, d, r=0.0):
    """Turned shape. profile = [(radius, height), ...] from bottom to top, closed to the axis by itself."""
    u, v, d = frame(d)
    p0 = np.asarray(p0, float)
    pr = np.asarray(profile, float)
    poly = np.concatenate([pr, pr[::-1] * [-1, 1]])
    R = pr[:, 0].max()
    a, b = p0 + d * pr[:, 1].min(), p0 + d * pr[:, 1].max()
    e = R * np.sqrt(np.maximum(1 - d * d, 0)) + 0.01

    def f(P):
        q = P - p0.astype(F)
        h = q @ d.astype(F)
        rad = np.sqrt(np.maximum((q * q).sum(-1) - h * h, 0))
        return _poly2(rad, h, poly) - F(r)
    return Prim(f, np.minimum(a, b) - e - r, np.maximum(a, b) + e + r)


def cyl(p0, p1, r0, r1=None, r=1.5):
    r1 = r0 if r1 is None else r1
    p0, p1 = np.asarray(p0, float), np.asarray(p1, float)
    L = np.linalg.norm(p1 - p0)
    return rev([(max(r0 - r, .01), r), (max(r1 - r, .01), L - r)], p0, p1 - p0, r)


def tube(pts, rad):
    """Round bar along a polyline, radius may change per point."""
    pts = np.asarray(pts, float)
    rad = np.broadcast_to(np.asarray(rad, float), (len(pts),))

    def f(P):
        out = None
        for a, b, ra, rb in zip(pts[:-1], pts[1:], rad[:-1], rad[1:]):
            ab = (b - a).astype(F)
            q = P - a.astype(F)
            t = np.clip((q @ ab) / F(ab @ ab), 0, 1)
            dd = q - t[..., None] * ab
            d = np.sqrt((dd * dd).sum(-1)) - (F(ra) + F(rb - ra) * t)
            out = d if out is None else np.minimum(out, d)
        return out
    return Prim(f, (pts - rad[:, None]).min(0), (pts + rad[:, None]).max(0))


def sphere(c, R):
    return tube([c, np.asarray(c, float) + [0, 0, 1e-3]], R)


def torus(c, d, R, r):
    u, v, d = frame(d)
    c = np.asarray(c, float)
    e = R * np.sqrt(np.maximum(1 - d * d, 0)) + r + 0.01

    def f(P):
        q = P - c.astype(F)
        h = q @ d.astype(F)
        rad = np.sqrt(np.maximum((q * q).sum(-1) - h * h, 0))
        return np.sqrt((rad - F(R)) ** 2 + h * h) - F(r)
    return Prim(f, c - e, c + e)


def placed(prim, origin, x, y=None, z=None):
    """The same primitive in a turned frame: x (and y) are the directions its axes take."""
    x = unit(x)
    if z is None:
        z = unit(np.cross(x, y))
    z = unit(z)
    y = np.cross(z, x)
    M = np.stack([x, y, z])
    o = np.asarray(origin, float)
    cs = np.array([[a, b, c] for a in (prim.lo[0], prim.hi[0]) for b in (prim.lo[1], prim.hi[1]) for c in (prim.lo[2], prim.hi[2])])
    w = cs @ M + o
    MT = M.T.astype(F)
    return Prim(lambda P: prim.f((P - o.astype(F)) @ MT), w.min(0), w.max(0))


def mirror(prim, axis):
    i = 'xyz'.index(axis)
    s = np.ones(3, F)
    s[i] = -1
    lo, hi = prim.lo.copy(), prim.hi.copy()
    lo[i], hi[i] = -prim.hi[i], -prim.lo[i]
    return Prim(lambda P: prim.f(P * s), lo, hi)


class Sdf:
    """add() welds with a fillet of radius k, cut() hollows with an edge rounding of radius k, clip() keeps the inside."""

    def __init__(self):
        self.ops = []

    def add(self, *prims, k=4.0):
        self.ops += [('+', p, float(k)) for p in prims]
        return self

    def cut(self, *prims, k=1.5):
        self.ops += [('-', p, float(k)) for p in prims]
        return self

    def clip(self, *prims, k=1.0):
        self.ops += [('&', p, float(k)) for p in prims]
        return self

    @property
    def lo(self):
        return np.min([p.lo for o, p, k in self.ops if o == '+'], 0)

    @property
    def hi(self):
        return np.max([p.hi for o, p, k in self.ops if o == '+'], 0)

    @staticmethod
    def _mix(op, d, b, k):
        if op == '+':
            u, v = np.maximum(k - d, 0), np.maximum(k - b, 0)
            return np.maximum(k, np.minimum(d, b)) - np.sqrt(u * u + v * v)
        if op == '-':
            b = -b
        u, v = np.maximum(k + d, 0), np.maximum(k + b, 0)
        return np.minimum(-k, np.maximum(d, b)) + np.sqrt(u * u + v * v)

    def f(self, P):
        P = np.asarray(P, F)
        d = np.full(P.shape[:-1], 1e3, F)
        for op, p, k in self.ops:
            k = F(max(k, 1e-3))
            if op == '&':
                d = self._mix(op, d, p.f(P), k)
                continue
            m = np.all((P > (p.lo - k - 6).astype(F)) & (P < (p.hi + k + 6).astype(F)), -1)
            if m.any():
                d[m] = self._mix(op, d[m], p.f(P[m]), k)
        return d

    def grid(self, h):
        lo, hi = self.lo - 3 * h, self.hi + 3 * h
        n = np.ceil((hi - lo) / h).astype(int) + 1
        ax = [(lo[i] + h * np.arange(n[i])).astype(F) for i in range(3)]
        d = np.full(n, 1e3, F)
        for op, p, k in self.ops:
            k = F(max(k, 1e-3))
            m = k + 3 * h
            a = [0, 0, 0] if op == '&' else np.clip(np.floor((p.lo - m - lo) / h).astype(int), 0, n)
            b = n if op == '&' else np.clip(np.ceil((p.hi + m - lo) / h).astype(int) + 1, 0, n)
            if np.any(np.asarray(b) <= np.asarray(a)):
                continue
            s = tuple(slice(i, j) for i, j in zip(a, b))
            P = np.stack(np.meshgrid(*(ax[i][s[i]] for i in range(3)), indexing='ij'), -1)
            d[s] = self._mix(op, d[s], p.f(P), k)
        return d, lo

    def grad(self, P, e=0.25):
        P = np.asarray(P, F)
        g = np.empty(P.shape, F)
        for i in range(3):
            o = np.zeros(3, F)
            o[i] = e
            g[..., i] = self.f(P + o) - self.f(P - o)
        return g / (2 * e)

    def normals(self, P, e=0.35):
        g = self.grad(P, e)
        return g / np.maximum(np.linalg.norm(g, axis=-1, keepdims=True), 1e-6)

    def mesh(self, h=1.6):
        """Vertices on the surface and outward triangles/quads."""
        import openvdb
        d, lo = self.grid(h)
        g = openvdb.FloatGrid(3 * h)
        g.copyFromArray(np.clip(d, -3 * h, 3 * h))
        pts, tris, quads = g.convertToPolygons(isovalue=0.0, adaptivity=0.0)
        P = (pts * h + lo).astype(F)
        for _ in range(1):
            v = self.f(P)
            n = self.grad(P, 0.2)
            P = P - np.clip(v / np.maximum((n * n).sum(-1), 0.2), -h, h)[:, None] * n
        return P, tris, quads
