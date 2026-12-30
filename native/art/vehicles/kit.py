"""Modelling kit for the cars of Rust to Riches. Pure geometry: numpy in, Blender meshes out.

MB        collects patches (vertices, faces, metric UVs, normals, material) and turns them into one mesh
Chart     a 2D drawing plane wrapped onto an implicit surface by rays; every outside panel is drawn on one
panel()   cuts an outline with holes out of a chart: even quads inside, exact edges, rolled and folded rim
The rest  sweeps, tubes, lathes, plates, rounded boxes, bolts

Blender axes: front +Y, right +X, up +Z, meters.
"""
import os
import bpy, bmesh, math, itertools
import numpy as np
from mathutils import Matrix, Vector
from mathutils.geometry import delaunay_2d_cdt

A = np.asarray
def V(*a): return np.array(a, float)
def unit(v, axis=-1):
    v = np.asarray(v, float); n = np.linalg.norm(v, axis=axis, keepdims=True); return v / np.where(n < 1e-12, 1, n)
def sstep(t): t = np.clip(t, 0, 1); return t * t * t * (t * (6 * t - 15) + 10)
def hinge(t, e): return .5 * (t + np.sqrt(t * t + e * e))          # 0 below, t above, rounded over about e
def lerp(a, b, t): return a + (b - a) * t

class Spline:
    """Natural cubic through points, straight beyond its ends. Curvature is continuous, so highlights are too."""
    def __init__(s, pts):
        pts = sorted(pts); s.x = A([p[0] for p in pts], float); s.y = A([p[1] for p in pts], float)
        n = len(s.x); h = np.diff(s.x); M = np.eye(n); r = np.zeros(n)
        for i in range(1, n - 1):
            M[i, i-1], M[i, i], M[i, i+1] = h[i-1], 2 * (h[i-1] + h[i]), h[i]
            r[i] = 6 * ((s.y[i+1] - s.y[i]) / h[i] - (s.y[i] - s.y[i-1]) / h[i-1])
        s.m = np.linalg.solve(M, r)
    def __call__(s, t):
        t = np.asarray(t, float); i = np.clip(np.searchsorted(s.x, t) - 1, 0, len(s.x) - 2); h = s.x[i+1] - s.x[i]
        a, b = (s.x[i+1] - t) / h, (t - s.x[i]) / h
        y = a * s.y[i] + b * s.y[i+1] + ((a**3 - a) * s.m[i] + (b**3 - b) * s.m[i+1]) * h * h / 6
        k0 = (s.y[1] - s.y[0]) / (s.x[1] - s.x[0]) - (s.x[1] - s.x[0]) * (2 * s.m[0] + s.m[1]) / 6
        k1 = (s.y[-1] - s.y[-2]) / (s.x[-1] - s.x[-2]) + (s.x[-1] - s.x[-2]) * (2 * s.m[-1] + s.m[-2]) / 6
        return np.where(t < s.x[0], s.y[0] + (t - s.x[0]) * k0, np.where(t > s.x[-1], s.y[-1] + (t - s.x[-1]) * k1, y))

# ---------------------------------------------------------------- curves
def seglen(P): return np.linalg.norm(np.diff(P, axis=0), axis=1)
def arclen(P): return np.concatenate([[0], np.cumsum(seglen(P))])
def resample(P, ds=None, n=None):
    P = A(P, float); s = arclen(P); n = n or max(2, int(round(s[-1] / ds)) + 1); t = np.linspace(0, s[-1], n)
    return np.stack([np.interp(t, s, P[:, k]) for k in range(P.shape[1])], 1)
def smooth_path(P, ds=.02, closed=False, n=None):
    """Catmull-Rom (centripetal) through points, then evenly resampled."""
    P = A(P, float)
    if len(P) == 2: return resample(P, ds, n)
    Q = np.vstack([P[-1], P, P[0], P[1]]) if closed else np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]])
    out = []
    for i in range(1, len(Q) - 2):
        p0, p1, p2, p3 = Q[i-1:i+3]; t = [0]
        for a, b in ((p0, p1), (p1, p2), (p2, p3)): t.append(t[-1] + max(1e-6, np.linalg.norm(b - a)) ** .5)
        u = np.linspace(t[1], t[2], 13)[:-1, None]
        a1 = (t[1]-u)/(t[1]-t[0])*p0 + (u-t[0])/(t[1]-t[0])*p1; a2 = (t[2]-u)/(t[2]-t[1])*p1 + (u-t[1])/(t[2]-t[1])*p2
        a3 = (t[3]-u)/(t[3]-t[2])*p2 + (u-t[2])/(t[3]-t[2])*p3; b1 = (t[2]-u)/(t[2]-t[0])*a1 + (u-t[0])/(t[2]-t[0])*a2
        b2 = (t[3]-u)/(t[3]-t[1])*a2 + (u-t[1])/(t[3]-t[1])*a3; out.append((t[2]-u)/(t[2]-t[1])*b1 + (u-t[1])/(t[2]-t[1])*b2)
    out.append(P[:1] if closed else P[-1:]); return resample(np.vstack(out), ds, n)
def rpoly(pts, ds=.04, closed=True, arc=5):
    """Polygon from (a, b[, radius]) corners with rounded corners; straight parts are split every ds. Works in 2D and 3D (then radius is last)."""
    dim = 2 if closed is not None and len(pts[0]) <= 3 else 3
    P = A([p[:dim] for p in pts], float); R = [p[dim] if len(p) > dim else 0 for p in pts]; n = len(P); out = []
    for i in range(n):
        if not closed and i in (0, n - 1): out.append(P[i:i+1]); continue
        p, a, b = P[i], P[i-1], P[(i+1) % n]; r = R[i]
        if r <= 0: out.append(p[None]); continue
        da, db = unit(a - p), unit(b - p); c = np.clip(da @ db, -1, 1); th = math.acos(c)
        t = min(r / math.tan(th / 2), .49 * np.linalg.norm(a - p), .49 * np.linalg.norm(b - p)); r = t * math.tan(th / 2)
        cen = p + unit(da + db) * r / math.sin(th / 2); s, e = p + da * t - cen, p + db * t - cen
        phi = math.pi - th; k = max(2, int(math.ceil(arc * phi / (math.pi / 2)))); u = np.linspace(0, 1, k + 1)[:, None]
        out.append(cen + (np.sin((1 - u) * phi) * s + np.sin(u * phi) * e) / math.sin(phi) if phi > 1e-3 else p[None])
    Q = np.vstack(out); Q2 = []
    m = len(Q)
    for i in range(m if closed else m - 1):
        a, b = Q[i], Q[(i+1) % m]; k = max(1, int(round(np.linalg.norm(b - a) / ds)))
        Q2.append(a + (b - a) * np.linspace(0, 1, k + 1)[:-1, None])
    if not closed: Q2.append(Q[-1:])
    return np.vstack(Q2)
def circle2(c, r, n=24, r2=None, a0=0): t = a0 + np.arange(n) / n * 2 * np.pi; return np.stack([c[0] + r * np.cos(t), c[1] + (r2 or r) * np.sin(t)], 1)
def area2(P): x, y = P[:, 0], P[:, 1]; return .5 * np.sum(x * np.roll(y, -1) - np.roll(x, -1) * y)
def turned(X): return X[:, np.r_[0, X.shape[1] - 1:0:-1]]      # the other side of a face, starting at the same corner: both sides of a sheet are then split along the same diagonal
def ccw(P): return P if area2(P) > 0 else P[::-1]
def inside(poly, Q):
    x, y = Q[:, 0][:, None], Q[:, 1][:, None]; a, b = poly, np.roll(poly, -1, 0)
    c = ((a[:, 1] > y) != (b[:, 1] > y)) & (x < (b[:, 0] - a[:, 0]) * (y - a[:, 1]) / np.where(b[:, 1] == a[:, 1], 1e-30, b[:, 1] - a[:, 1]) + a[:, 0])
    return c.sum(1) % 2 == 1
def dist_poly(poly, Q, closed=True):
    a = poly if closed else poly[:-1]; b = np.roll(poly, -1, 0) if closed else poly[1:]; d = b - a
    t = np.clip(((Q[:, None] - a) * d).sum(2) / np.maximum((d * d).sum(1), 1e-20), 0, 1)
    return np.linalg.norm(Q[:, None] - (a + t[..., None] * d), axis=2).min(1)
def normals2(P, closed=True):
    """Left-hand normals: inward for a counter-clockwise loop. Mitred so an offset keeps its distance."""
    a, b = (np.roll(P, 1, 0), np.roll(P, -1, 0)) if closed else (np.vstack([2*P[0]-P[1], P[:-1]]), np.vstack([P[1:], 2*P[-1]-P[-2]]))
    r = lambda d: np.stack([-d[:, 1], d[:, 0]], 1); n0, n1 = r(unit(P - a)), r(unit(b - P)); m = unit(n0 + n1)
    return m / np.maximum((m * n0).sum(1, keepdims=True), .5)
def offset2(P, d, closed=True): return P + normals2(P, closed) * (A(d)[..., None] if np.ndim(d) else d)

# ---------------------------------------------------------------- mesh builder
class MB:
    def __init__(s): s.p = []
    def add(s, P, F, UV, N=None, mat='steel_bare', ang=38):
        """P (n,3), F (m,3|4) indices, UV (m,k,2) per corner, N (m,k,3) per corner or None"""
        F = A(F, int)
        if len(F): s.p.append(dict(P=A(P, float), F=F, UV=A(UV, float), N=None if N is None else A(N, float), mat=mat, ang=ang))
        return s
    def join(s, o): s.p += o.p; return s
    def mirrored(s):
        o = MB(); f = V(-1, 1, 1)
        for q in s.p: o.p.append(dict(q, P=q['P'] * f, F=turned(q['F']), UV=turned(q['UV']), N=None if q['N'] is None else turned(q['N']) * f))
        return o
    def moved(s, M):
        """Same patches through a 4x4 matrix (no mirroring)."""
        M = A(M, float); o = MB()
        for q in s.p: o.p.append(dict(q, P=q['P'] @ M[:3, :3].T + M[:3, 3], N=None if q['N'] is None else q['N'] @ M[:3, :3].T))
        return o
    def tris(s): return sum(len(q['F']) * (q['F'].shape[1] - 2) for q in s.p)
    def flip(s):
        for q in s.p: q['F'] = turned(q['F']); q['UV'] = turned(q['UV']); q['N'] = None if q['N'] is None else -turned(q['N'])
        return s
    def setmat(s, m):
        for q in s.p: q['mat'] = m
        return s

def corner_normals(P, F, ang):
    """Area weighted, smooth across edges flatter than ang."""
    X = P[F]; k = F.shape[1]; fn = np.zeros((len(F), 3))
    for i in range(k): fn += np.cross(X[:, i], X[:, (i+1) % k])
    ar = np.linalg.norm(fn, axis=1); un = fn / np.maximum(ar, 1e-20)[:, None]
    cv = F.ravel(); cf = np.repeat(np.arange(len(F)), k); o = np.argsort(cv, kind='stable'); v, st, ct = np.unique(cv[o], return_index=True, return_counts=True)
    out = np.zeros((len(cv), 3)); c = math.cos(math.radians(ang))
    for d in np.unique(ct):
        idx = o[st[ct == d][:, None] + np.arange(d)]; f = cf[idx]; n = un[f]; w = ar[f]
        m = (np.einsum('aic,ajc->aij', n, n) > c) * w[:, None, :]; out[idx.ravel()] = np.einsum('aij,ajc->aic', m, n).reshape(-1, 3)
    out = unit(out); bad = np.linalg.norm(out, axis=1) < .5; out[bad] = un[cf[bad]]
    return out.reshape(len(F), k, 3)

# ---------------------------------------------------------------- primitives (each adds to an MB)
def grid(mb, P, cu=False, cv=False, flip=False, mat='steel_bare', N=None, ang=38, uv=None, uvo=(0, 0)):
    P = A(P, float); nu, nv = P.shape[:2]; i, j = np.meshgrid(np.arange(nu if cu else nu - 1), np.arange(nv if cv else nv - 1), indexing='ij'); i, j = i.ravel(), j.ravel()
    id = lambda a, b: (a % nu) * nv + b % nv; F = np.stack([id(i, j), id(i+1, j), id(i+1, j+1), id(i, j+1)], 1)
    if uv is None:
        Pu = np.concatenate([P, P[:1]]) if cu else P; Pv = np.concatenate([P, P[:, :1]], 1) if cv else P
        u = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(Pu, axis=0), axis=2).mean(1))]); v = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(Pv, axis=1), axis=2).mean(0))])
        g = lambda a, b: np.stack([u[a] + uvo[0], v[b] + uvo[1]], 1)
    else: g = lambda a, b: uv[a, b]
    UV = np.stack([g(i, j), g(i+1, j), g(i+1, j+1), g(i, j+1)], 1); Q = P.reshape(-1, 3)
    d = np.linalg.norm(Q[F[:, 0]] - Q[F[:, 2]], axis=1) * np.linalg.norm(Q[F[:, 1]] - Q[F[:, 3]], axis=1); 
    Nn = None if N is None else A(N, float).reshape(-1, 3)[F]
    tmp = MB().add(Q, F, UV, Nn, mat, ang)
    # collapse degenerate quads (poles) to triangles
    keep = np.ones(len(F), bool); tri = []; tuv = []; tn = []
    for a in range(4):
        z = keep & (np.linalg.norm(Q[F[:, a]] - Q[F[:, (a+1) % 4]], axis=1) < 1e-7); keep &= ~z
        c = [(a + 1) % 4, (a + 2) % 4, (a + 3) % 4]; tri.append(F[z][:, c]); tuv.append(UV[z][:, c]); tn.append(Nn[z][:, c] if Nn is not None else None)
    q = tmp.p[0] if tmp.p else None
    if q is None: return mb
    q['F'], q['UV'] = F[keep], UV[keep]; q['N'] = None if Nn is None else Nn[keep]; T = np.vstack(tri)
    out = MB()
    if len(q['F']): out.p.append(q)
    if len(T): out.add(Q, T, np.vstack(tuv), None if Nn is None else np.vstack(tn), mat, ang)
    if flip: out.flip()
    if N is not None and flip:                              # given normals already point the right way
        for x in out.p: x['N'] = -x['N']
    mb.join(out); return mb

def frames(P, up=None, closed=False):
    """Tangent, side, up at every point. up: a fixed vector, one per point, or None for the least twist."""
    P = A(P, float); T = np.roll(P, -1, 0) - np.roll(P, 1, 0) if closed else np.gradient(P, axis=0); T = unit(T)
    if up is not None:
        U = np.broadcast_to(A(up, float), P.shape); S = unit(np.cross(T, U)); return T, S, np.cross(S, T)
    r = V(0, 0, 1) if abs(T[0][2]) < .9 else V(1, 0, 0); S = [unit(np.cross(T[0], r))]
    for a, b in zip(T, T[1:]):
        x = np.cross(a, b); c = a @ b; s = S[-1]
        if np.linalg.norm(x) > 1e-9: s = s * c + np.cross(x, s) + x * (x @ s) / (1 + c) if c > -.999 else s
        S.append(unit(s - b * (b @ s)))
    S = A(S)
    if closed:                                              # spread the leftover twist
        x = np.cross(T[-1], T[0]); e = math.atan2(np.dot(np.cross(S[-1], S[0]), T[0]), np.dot(S[-1], S[0])); t = (np.arange(len(P)) / len(P) * e)[:, None]
        S = S * np.cos(t) + np.cross(T, S) * np.sin(t)
    return T, S, np.cross(S, T)
def cap(mb, ring, nrm, mat, bulge=0):
    ring = A(ring); c = ring.mean(0) + A(nrm) * bulge; n = len(ring); P = np.vstack([ring, c]); F = [(i, (i+1) % n, n) for i in range(n)]
    a = unit(ring[0] - c); b = np.cross(nrm, a); uv = np.stack([(P - c) @ a, (P - c) @ b], 1); f = A(F)
    if np.dot(np.cross(P[f[0][1]] - P[f[0][0]], P[f[0][2]] - P[f[0][0]]), nrm) < 0: f = f[:, ::-1]
    mb.add(P, f, uv[f], None, mat)
def sweep(mb, path, prof, up=None, closed=False, cprof=True, caps=True, mat='rubber', scale=None, ang=38, bulge=0):
    """prof points are (side, up); counter-clockwise seen along the path gives outward faces."""
    P = A(path, float); T, S, U = frames(P, up, closed); pr = A(prof, float); k = np.ones(len(P)) if scale is None else A(scale, float)
    k = k[:, None] if k.ndim == 1 else k
    G = P[:, None] + S[:, None] * (pr[None, :, 0] * k[:, :1])[..., None] + U[:, None] * (pr[None, :, 1] * k[:, -1:])[..., None]
    grid(mb, G, cu=closed, cv=cprof, mat=mat, ang=ang, flip=(area2(pr) < 0) if cprof else False)
    if caps and cprof and not closed: cap(mb, G[0], -T[0], mat, bulge); cap(mb, G[-1], T[-1], mat, bulge)
    return mb
def ring2(r, n, r2=None): return circle2((0, 0), r, n, r2)
def tube(mb, path, r, n=8, mat='rubber', closed=False, caps=True, ds=None, up=None, bulge=0):
    P = A(path, float); P = smooth_path(P, ds, closed) if ds else P
    if closed and ds: P = P[:-1]
    R = np.broadcast_to(A(r, float), len(P)) if np.ndim(r) == 0 or len(r) == len(P) else np.interp(np.linspace(0, 1, len(P)), np.linspace(0, 1, len(r)), r)
    return sweep(mb, P, ring2(1, n), up, closed, True, caps, mat, R, bulge=bulge)
def basis(z, x=None):
    """Rotation whose columns are x, y, z with z given."""
    z = unit(A(z, float)); x = A(x, float) if x is not None else (V(1, 0, 0) if abs(z[0]) < .9 else V(0, 1, 0)); x = unit(x - z * (x @ z)); return np.stack([x, np.cross(z, x), z], 1)
def xf(o, z=(0, 0, 1), x=None): M = np.eye(4); M[:3, :3] = basis(z, x); M[:3, 3] = o; return M
def app(M, P): P = A(P, float); return P @ M[:3, :3].T + M[:3, 3]
def lathe(mb, prof, n=24, M=None, mat='steel_bare', a0=0, a1=2 * math.pi, ang=38, closed=False):
    """prof points are (radius, height along local z), going up along the outside."""
    pr = A(prof, float); full = abs(a1 - a0 - 2 * math.pi) < 1e-6; t = a0 + (np.arange(n) / n if full else np.linspace(0, 1, n + 1)) * (a1 - a0)
    G = np.stack([np.cos(t)[:, None] * pr[:, 0], np.sin(t)[:, None] * pr[:, 0], np.broadcast_to(pr[:, 1], (len(t), len(pr)))], 2)
    G = G if M is None else app(M, G.reshape(-1, 3)).reshape(G.shape); return grid(mb, G, cu=full, cv=closed, mat=mat, ang=ang)
_cache = {}
def _boxmesh(size, r, seg):
    k = (tuple(np.round(size, 5)), round(r, 5), seg)
    if k not in _cache:
        bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); bmesh.ops.scale(bm, vec=size, verts=bm.verts)
        if r > 0: bmesh.ops.bevel(bm, geom=bm.edges[:] + bm.verts[:], offset=min(r, .49 * min(size)), segments=seg, profile=.5, affect='EDGES', clamp_overlap=True)
        bm.verts.index_update(); _cache[k] = (A([v.co[:] for v in bm.verts]), [[v.index for v in f.verts] for f in bm.faces]); bm.free()
    return _cache[k]
def boxuv(P, F):
    X = P[F]; n = np.cross(X[:, 1] - X[:, 0], X[:, -1] - X[:, 0]); a = np.abs(n).argmax(1); return np.stack([np.where(a[:, None] == 0, X[..., 1], X[..., 0]), np.where(a[:, None] == 2, X[..., 1], X[..., 2])], 2)
_GRP = itertools.count(1)          # a number per box, never used twice: id() of an array comes back once the array is gone
def rbox(mb, c, size, r=.003, seg=2, M=None, mat='steel_bare', ang=60, taper=None):
    """Rounded box around c. taper(P) may bend the points before placing."""
    P, F = _boxmesh(size, r, seg); P = P.copy()
    if taper: P = taper(P)
    P = P + A(c); P = P if M is None else app(M, P)
    g = (os.getpid(), next(_GRP))          # with the run in it: pieces from an earlier run's store join new ones
    for k in (3, 4):
        f = A([q for q in F if len(q) == k], int)
        if len(f):
            mb.p.append(dict(P=P, F=f, UV=boxuv(P, f), N=None, mat=mat, ang=ang, grp=g))
    return mb
def fill2(outer, holes=()):
    """Triangles over a polygon with holes. Returns points and triangles, counter-clockwise."""
    loops = [ccw(A(outer))] + [ccw(A(h))[::-1] for h in holes]; P = np.vstack(loops); E = []; o = 0
    for l in loops: n = len(l); E += [(o + i, o + (i+1) % n) for i in range(n)]; o += n
    v, _, f, ov, _, _ = delaunay_2d_cdt([Vector(p) for p in P], E, [], 0, 1e-7, True); Q = A([p[:] for p in v]); T = A([t for t in f if len(t) == 3], int)
    c = Q[T].mean(1); ok = inside(loops[0], c)
    for h in loops[1:]: ok &= ~inside(h, c)
    return Q, T[ok]
def plate(mb, outer, t, holes=(), M=None, bev=.001, mat='steel_bare', both=True):
    """Flat plate from an outline in local xy, thickness t along +z from 0, with beveled rims."""
    loops = [ccw(A(outer, float))] + [ccw(A(h, float))[::-1] for h in holes]; ins = [offset2(l, bev) for l in loops]
    P, T = fill2(ins[0], ins[1:]); M = np.eye(4) if M is None else M; z = lambda p, h: app(M, np.column_stack([p, np.full(len(p), h)])); nz = M[:3, 2]
    mb.add(z(P, t), T, P[T], np.broadcast_to(nz, T.shape + (3,)), mat)
    if both: mb.add(z(P, 0), T[:, ::-1], P[T[:, ::-1]] + [0, 5], np.broadcast_to(-nz, T.shape + (3,)), mat)
    for l, i in zip(loops, ins):
        rows = [z(i, t), z(l, t - bev), z(l, bev), z(i, 0)] if both and bev > 0 else [z(i, t), z(l, t - bev), z(l, 0)]
        grid(mb, np.stack(rows), cv=True, mat=mat, ang=50, flip=False)
    return mb
def hexhead(mb, M, af, h=None, mat='steel_zinc', flange=True, n=6, hole=0):
    """Hex head, seat at local z=0, pointing out along +z. af: across flats."""
    h = h or af * .62; R = af / math.sqrt(3); z0 = 0
    if flange: lathe(mb, [(af * .86, 0), (af * .86, h * .12), (af * .62, h * .3), (R * .9, h * .34)], 16, M, mat); z0 = h * .2
    t = np.arange(12) / 12 * 2 * np.pi; r1 = np.where(np.arange(12) % 2 == 0, R, af / 2 * 1.0)
    rows = [(r1, z0), (r1, h * .88), (np.minimum(r1, af / 2) * .97, h), (r1 * 0 + (hole or af * .3), h), (r1 * 0 + (hole or 1e-9), h * (.96 if not hole else .5))]
    G = np.stack([np.stack([np.cos(t) * r, np.sin(t) * r, np.full(12, z)], 1) for r, z in rows], 1); G = app(M, G.reshape(-1, 3)).reshape(G.shape)
    return grid(mb, G, cu=True, mat=mat, ang=35)

# ---------------------------------------------------------------- charts and panels
def fastener(af, d, L, nut=False, mat='steel_zinc'):
    """Bolt, nut or (af = 0) cross-head screw of about 100 triangles. Seat at z = 0, thread below, head above."""
    m = MB(); r = d / 2
    if af == 0:
        lathe(m, [(r * 1.95, 0), (r * 1.8, r * .6), (r * 1.1, r * 1.0), (0, r * 1.05)], 9, None, mat)
        for a in (0, math.pi / 2): c, s_ = math.cos(a), math.sin(a); rbox(m, (0, 0, r * 1.03), (r * 2.2, r * .42, r * .14), 0, 0, np.array([[c, -s_, 0, 0], [s_, c, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1.]]), mat)
    else:
        h = max(af * .60, .0045); R = af / math.sqrt(3); lathe(m, [(af * .84, h * .05), (af * .56, h * .30)], 10, None, mat); t = np.arange(6) / 6 * 2 * np.pi
        rows_ = [(R, h * .16), (R, h * .90), (R * .86, h), (r * 1.02 if nut else 1e-9, h)] + ([(r * .98, h * .55)] if nut else []); G = np.stack([np.stack([np.cos(t) * q, np.sin(t) * q, 0 * t + z], 1) for q, z in rows_], 1); grid(m, G, cu=True, mat=mat, ang=35)
        if nut: lathe(m, [(r * .97, h * .5), (r * .97, h * 1.45), (0, h * 1.5)], 7, None, mat)
    if L > 0 and not nut: lathe(m, [(0, -L), (r * .9, -L), (r * .97, 0)], 7, None, mat)
    return m
def rmax(a, b, r, p=2.4):
    """Greater of two distances with a soft fillet of about radius r where both are near zero."""
    x, y = np.maximum(a + r, 0), np.maximum(b + r, 0); m = np.maximum(a, b)
    return np.where((a > -r) & (b > -r), (x ** p + y ** p + 1e-30) ** (1 / p) - r, m)
class Chart:
    """rays(ab) -> origins, directions. field(P) < 0 inside. Points are where the ray leaves the body."""
    def __init__(s, field, rays, reach=1.2, off=0): s.f, s.rays, s.reach, s.off = field, rays, reach, off
    def raw(s, ab):
        O, D = s.rays(A(ab, float)); lo = np.zeros(len(O)); hi = np.full(len(O), s.reach)
        for _ in range(9):
            m = (lo + hi) / 2; i = s.f(O + D * m[:, None]) < 0; lo = np.where(i, m, lo); hi = np.where(i, hi, m)
        a, b = s.f(O + D * lo[:, None]), s.f(O + D * hi[:, None])
        for _ in range(5):                                  # false position, always between the two ends
            t = np.clip(a / np.where(a == b, -1e-12, a - b), .02, .98); m = lo + (hi - lo) * t; c = s.f(O + D * m[:, None]); i = c < 0
            lo, a, hi, b = np.where(i, m, lo), np.where(i, c, a), np.where(i, hi, m), np.where(i, b, c)
        return O + D * (lo + (hi - lo) * np.clip(a / np.where(a == b, -1e-12, a - b), 0, 1))[:, None]
    def nrm(s, P, h=2e-4):
        g = np.stack([s.f(P + h * e) - s.f(P - h * e) for e in np.eye(3)], 1); return unit(g)
    def __call__(s, ab, off=0):
        P = s.raw(ab); N = s.nrm(P); return P + N * (s.off + off), N
    def shifted(s, off): return Shift(s, off)
    def inv(s, P, guess):
        ab = A(guess, float).copy(); h = 1e-4
        for _ in range(14):
            p = s.raw(ab); J = np.stack([(s.raw(ab + e) - p) / h for e in np.eye(2) * h], 2); r = P - p
            JT = np.swapaxes(J, 1, 2); d = np.linalg.solve(JT @ J + np.eye(2) * 1e-9, (JT @ r[..., None]))[..., 0]; ab += np.clip(d, -.05, .05)
            if np.abs(d).max() < 2e-6: break
        return ab
class Shift(Chart):
    def __init__(s, base, off): s.b, s.o = base, off
    def __call__(s, ab, off=0): return s.b(ab, s.o + off)
class Flat(Chart):
    """A plain plane: local x, y of a matrix, normal +z."""
    def __init__(s, M): s.M = M
    def __call__(s, ab, off=0): ab = A(ab, float); return app(s.M, np.column_stack([ab, np.full(len(ab), off)])), np.broadcast_to(s.M[:3, 2], (len(ab), 3)).copy()
class Func(Chart):
    """Explicit surface: fn(ab) -> points; normals by differences, flipped with sign."""
    def __init__(s, fn, sign=1): s.fn, s.sign = fn, sign
    def __call__(s, ab, off=0):
        ab = A(ab, float); h = 3e-4; P = s.fn(ab); du = s.fn(ab + [h, 0]) - s.fn(ab - [h, 0]); dv = s.fn(ab + [0, h]) - s.fn(ab - [0, h])
        N = unit(np.cross(du, dv)) * s.sign; return P + N * off, N

def edge(gap=.002, r=.0025, fold=.012, hem=0, seg=2): return dict(gap=gap, r=r, fold=fold, hem=hem, seg=seg)
BUTT = dict(gap=0, r=0, fold=0, hem=0, seg=0)              # meets another patch of the same skin, no visible edge
def panel(mb, ch, outer, holes=(), us=None, vs=None, cell=.045, e=None, he=None, layers=(), mat='paint_body', back=None, clear=.4, warp=None, backmat=None):
    """Cuts a panel out of a chart.
    outer: one loop, or a list of (open polyline, edge()) pieces that together make the loop, counter-clockwise or not.
    holes: list of loops, or (loop, edge()).   us, vs: grid lines; vs may be functions of u.
    layers: [(first, last, [d1, d2, ...])] rows of quads that follow part of the outer loop (wheel arches), indices into the loop
    back: distance of a second, reversed skin behind this one, or None
    warp: fn(points) that bends the grid lines, for instance along a leaning pillar
    """
    e = e or edge(); he = he or e
    def loop(l, dflt, hole):
        if isinstance(l, tuple): l, dflt = l
        if isinstance(l, list) and isinstance(l[0], tuple) and len(l[0]) == 2 and isinstance(l[0][1], dict):
            P = []; S = []
            for q, sp in l:
                q = A(q); q = q[1:] if len(P) and np.linalg.norm(P[-1] - q[0]) < 1e-6 else q
                P += list(q); S += [sp] * len(q)
            last = S[0]
            if np.linalg.norm(P[0] - P[-1]) < 1e-6: P.pop(); last = S.pop()                 # what runs from the last point back to the first
            P = A(P)
        else: P = A(l, float); S = [dflt] * len(P); last = dflt
        G = [S[(i + 1) % len(S)] for i in range(len(S))]            # what runs from point i to the next one: a point where two pieces meet carries the first one's
        if (area2(P) > 0) == bool(hole): P = P[::-1]; S = S[::-1]; G = list(S)
        G[-1] = last; return P, S, G
    loops = [loop(outer, e, 0)] + [loop(h, he, 1) for h in holes]; rings = []
    for P, S, G in loops:
        d = A([x['gap'] + x['r'] for x in S]); n = normals2(P); R = P + n * d[:, None]; S = list(S); along = {}; m = len(P); left = lambda t: A([-t[1], t[0]])
        for i in range(m):                                  # where a gap ends at a welded seam, the corner slides along the seam, so that the pieces on both sides still meet
            a, b = G[i - 1], G[i]
            if (a['seg'] == 0) == (b['seg'] == 0) or m < 4: continue
            t0, t1 = unit(P[i] - P[i - 1]), unit(P[(i + 1) % m] - P[i]); c = t0[0] * t1[1] - t0[1] * t1[0]; k = 1 if b['seg'] == 0 else -1; ed, t, no = (a, t1, left(t0)) if k == 1 else (b, -t0, left(t1)); S[i] = ed
            if abs(c) < .3: continue
            q3 = ch(P[[i, (i + k) % m, (i - k) % m]])[0]; l3 = np.linalg.norm(q3[1] - q3[0]); s3, e3 = (q3[1] - q3[0]) / l3, unit(q3[2] - q3[0])          # measured on the metal, not in the chart: the two pieces have different charts
            w = np.sign(t @ no) * (ed['gap'] + ed['r']) / max(np.linalg.norm(s3 - e3 * (s3 @ e3)), .3) * np.linalg.norm(P[(i + k) % m] - P[i]) / l3; R[i] = P[i] + t * w; along[i] = t / float(t @ no); js = []; j = (i + k) % m
            if w <= 0: R[i] = P[i] - t * -w; continue
            while len(js) < 6 and np.linalg.norm(P[j] - P[i]) < w + .0015 and G[j if k == 1 else (j - 1) % m]['seg'] == 0: js.append(j); j = (j + k) % m
            for q, j_ in enumerate(js): R[j_] = R[i] + (P[j] - R[i]) * (q + 1) / (len(js) + 1)
        rings.append((R, S, n, G, along))
    R0 = rings[0][0]; LL = []; region = R0
    for (i0, i1, ds) in layers:                             # structured rows along part of the rim
        i1 = i1 if i1 > i0 else i1 + len(R0); idx = np.arange(i0, i1 + 1) % len(R0); n = normals2(R0)[idx]
        a, s = R0, np.roll(R0, -1, 0) - R0; f = np.full(len(idx), 9.)                    # how far it is across to the other edge: in a narrow strip the outer rows move in
        for q, i in enumerate(idx):
            w = a - R0[i]; c = n[q, 0] * s[:, 1] - n[q, 1] * s[:, 0]; c = np.where(np.abs(c) < 1e-9, 1e-9, c); t = (w[:, 0] * s[:, 1] - w[:, 1] * s[:, 0]) / c; u = (w[:, 0] * n[q, 1] - w[:, 1] * n[q, 0]) / c
            hit = (t > 5e-4) & (u > -.001) & (u < 1.001); hit[[i, i - 1]] = False; f[q] = np.clip((t[hit].min() if hit.any() else 9) - .006, .006, max(ds) + .02)
        g = np.pad(f, 1, 'edge'); f = np.minimum(f, (g[:-2] + g[2:] + f) / 3); K = len(ds)
        LL.append((idx, [R0[idx]] + [R0[idx] + n * np.minimum(d, f - (K - 1 - k) * np.minimum(.0022, f / (K + 1)))[:, None] for k, d in enumerate(ds)]))
    if LL:
        keep = np.ones(len(R0), bool); ins = {}
        for idx, rows in LL:
            keep[idx[1:-1]] = False; ins[idx[0]] = [r[0] for r in rows[1:-1]] + list(rows[-1]) + [r[-1] for r in rows[-2:0:-1]]
        q = []
        for i in range(len(R0)):
            if keep[i]: q.append(R0[i])
            if i in ins: q += ins[i]
        region = A(q)
    bounds = [region] + [r[0] for r in rings[1:]]
    # grid cells that fit completely
    B = np.vstack(bounds); lo, hi = B.min(0), B.max(0)
    us = np.arange(lo[0] + cell / 2, hi[0], cell) if us is None else A(us, float)
    if vs is None: vs = np.arange(lo[1] + cell / 2, hi[1], cell)
    G = np.stack([np.stack([us, np.broadcast_to(v(us) if callable(v) else v, us.shape)], 1) for v in vs], 1); nu, nv = G.shape[:2]; G = warp(G.reshape(-1, 2)).reshape(G.shape) if warp else G; Q = G.reshape(-1, 2)
    ok = inside(region, Q)
    for h in bounds[1:]: ok &= ~inside(h, Q)
    du = np.median(np.diff(us)) if nu > 1 else cell; clr = clear * min(du, cell) * .6; dm = np.full(len(Q), 9.)
    for b in bounds: dm = np.minimum(dm, dist_poly(b, Q))
    ok &= dm > np.minimum(clr, .012); ok = ok.reshape(nu, nv); C = ok[:-1, :-1] & ok[1:, :-1] & ok[1:, 1:] & ok[:-1, 1:]
    for i, j in zip(*np.nonzero(C)):                        # something small inside the cell?
        c = A([G[i, j], G[i+1, j], G[i+1, j+1], G[i, j+1]]); near = B[(np.abs(B - c.mean(0)) < np.ptp(c, 0) / 2 + 1e-6).all(1)]
        if len(near) and inside(c, near).any(): C[i, j] = False
    P2 = list(B); E = []; o = 0
    for b in bounds: n = len(b); E += [(o + i, o + (i+1) % n) for i in range(n)]; o += n
    gid = -np.ones((nu, nv), int); cells = []
    def g(i, j):
        if gid[i, j] < 0: gid[i, j] = len(P2); P2.append(G[i, j])
        return gid[i, j]
    for i, j in zip(*np.nonzero(C)):
        q = (g(i, j), g(i+1, j), g(i+1, j+1), g(i, j+1)); cells.append(q)
        for (di, dj), (a, b) in (((0, -1), (0, 1)), ((1, 0), (1, 2)), ((0, 1), (2, 3)), ((-1, 0), (3, 0))):
            x, y = i + di, j + dj
            if not (0 <= x < nu - 1 and 0 <= y < nv - 1 and C[x, y]): E.append((q[a], q[b]))
    P2 = A(P2); used = np.zeros(len(P2), bool); used[:o] = True
    for a, b in E: used[a] = used[b] = True
    mp = np.nonzero(used)[0]; im = -np.ones(len(P2), int); im[mp] = np.arange(len(mp))
    v, _, f, ov, _, _ = delaunay_2d_cdt([Vector(p) for p in P2[mp]], [(int(im[a]), int(im[b])) for a, b in E], [], 0, 1e-7, True)
    X = A([p[:] for p in v]); T = A([t for t in f if len(t) == 3], int); c = X[T].mean(1); k = inside(region, c)
    for h in bounds[1:]: k &= ~inside(h, c)
    if cells:
        cc = P2[A(cells)]; lo_, hi_ = cc.min(1), cc.max(1)
        for t in np.nonzero(k)[0]:
            m = ((c[t] > lo_ - 1e-9) & (c[t] < hi_ + 1e-9)).all(1)
            if m.any() and any(inside(cc[q], c[t][None])[0] for q in np.nonzero(m)[0]): k[t] = False
    extra = {}
    def vid(i):
        if ov[i]: return int(mp[ov[i][0]])
        extra.setdefault(i, len(P2) + len(extra)); return extra[i]
    tri = [[vid(i) for i in t] for t in T[k]]
    if extra: P2 = np.vstack([P2, A([X[i] for i in extra])])
    quads, tri = pair(P2, tri, {tuple(sorted(x)) for x in E}); quads += cells
    base = len(P2); blocks = []
    for idx, rows in LL:
        W = np.stack(rows); n0 = len(P2); P2 = np.vstack([P2, W.reshape(-1, 2)]); r, m = W.shape[:2]
        for a in range(r - 1):
            for b in range(m - 1): quads.append([n0 + a*m + b, n0 + a*m + b + 1, n0 + (a+1)*m + b + 1, n0 + (a+1)*m + b])
    P3, N3 = ch(P2)
    def orient(F):
        if not len(F): return A(F, int)
        F = A(F, int); x = P2[F]; s = sum(x[:, i, 0] * x[:, (i+1) % F.shape[1], 1] - x[:, (i+1) % F.shape[1], 0] * x[:, i, 1] for i in range(F.shape[1])); F[s < 0] = turned(F[s < 0])
        y = P3[F]; n = np.cross(y[:, 1] - y[:, 0], y[:, -1] - y[:, 0]); d = (n * N3[F[:, 0]]).sum(1); return F if np.median(d) > 0 else turned(F)
    for F in (orient(quads), orient(tri)):
        if len(F):
            mb.add(P3, F, P2[F], N3[F], mat)
            if back is not None: B = turned(F); mb.add(P3 - N3 * back, B, P2[B], -N3[B], backmat or mat)
    # rims
    for R, S, n, G, along in rings:
        m = len(R); nn = normals2(R); nn = A([along.get(i, nn[i]) for i in range(m)]); p, N = ch(R); q, _ = ch(R - nn * 1e-3); Tn = q - p; Tn = unit(Tn - N * (Tn * N).sum(1, keepdims=True)); rows = []
        sg = max(x['seg'] for x in S)
        if sg == 0: continue
        r = A([x['r'] for x in S])[:, None]; fo = A([x['fold'] for x in S])[:, None]; he_ = A([x['hem'] for x in S])[:, None]
        for i in range(sg + 1): t = i / sg * math.pi / 2; rows.append((p + Tn * r * math.sin(t) - N * r * (1 - math.cos(t)), N * math.cos(t) + Tn * math.sin(t), R - nn * r * t))
        s = r * math.pi / 2; q = p + Tn * r - N * r; rows += [(q, Tn, R - nn * s), (q - N * fo, Tn, R - nn * (s + fo))]
        if he_.max() > 0: q = q - N * fo; rows += [(q, -N, R - nn * (s + fo)), (q - Tn * he_, -N, R - nn * (s + fo + he_))]
        a = np.arange(m); b = (a + 1) % m; sel = A([x['seg'] > 0 for x in G]); a, b = a[sel], b[sel]
        for (p0, n0, u0), (p1, n1, u1) in zip(rows, rows[1:]):
            if np.abs(p0 - p1).max() < 1e-9: continue
            Q3 = np.vstack([p0, p1]); F = np.stack([a, b, b + m, a + m], 1); UV = np.stack([u0[a], u0[b], u1[b], u1[a]], 1); Nn = np.stack([n0[a], n0[b], n1[b], n1[a]], 1)
            x = Q3[F]; g_ = np.cross(x[:, 2] - x[:, 0], x[:, 3] - x[:, 1]); d = (g_ * Nn.mean(1)).sum(1)
            if np.median(d) < 0: F, UV, Nn = turned(F), turned(UV), turned(Nn)
            mb.add(Q3, F, UV, Nn, mat)
    return mb
def pair(P, tri, fixed):
    """Joins neighbouring triangles to quads, best shaped first."""
    ed = {}
    for t, f in enumerate(tri):
        for i in range(3): ed.setdefault(tuple(sorted((f[i], f[(i+1) % 3]))), []).append(t)
    cand = []
    for (a, b), ts in ed.items():
        if len(ts) != 2 or (a, b) in fixed: continue
        c, d = [next(x for x in tri[t] if x not in (a, b)) for t in ts]; q = P[[a, c, b, d]]; x = unit(np.roll(q, -1, 0) - q); y = np.abs((x * np.roll(x, -1, 0)).sum(1)).max()
        cr = x[:, 0] * np.roll(x, -1, 0)[:, 1] - x[:, 1] * np.roll(x, -1, 0)[:, 0]
        if y < .8 and (np.all(cr > .3) or np.all(cr < -.3)): cand.append((y, ts, (a, c, b, d)))
    done = set(); quads = []
    for y, ts, q in sorted(cand, key=lambda c: c[0]):
        if ts[0] in done or ts[1] in done: continue
        done |= set(ts); quads.append(list(q))
    return quads, [f for t, f in enumerate(tri) if t not in done]
def on_chart(mb, ch, path, prof, off=0, closed=False, mat='rubber', caps=True, ang=38, bulge=0):
    """A molding or seal along a path drawn on a chart; profile up is away from the surface."""
    P, N = ch(path, off); return sweep(mb, P, prof, N, closed, True, caps, mat, ang=ang, bulge=bulge)

# ---------------------------------------------------------------- scene
class Scene:
    def __init__(s, root, mats=None):
        s.mats = mats or {}; s.world = {}; s.o = {}; s.col = bpy.context.scene.collection
        s.root = bpy.data.objects.new(root, None); s.col.objects.link(s.root); s.world[root] = np.eye(4); s.o[root] = s.root
    def mat(s, name):
        m = bpy.data.materials.get(name)
        if not m:
            m = bpy.data.materials.new(name); m.use_nodes = True; b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'); d = s.mats.get(name)
            if d is None: print('!! material without a look:', name); d = dict(c=(1, 0, 1))
            b.inputs['Base Color'].default_value = (*d['c'], 1); b.inputs['Metallic'].default_value = d.get('m', 0); b.inputs['Roughness'].default_value = d.get('r', .5)
            if 'a' in d: b.inputs['Alpha'].default_value = d['a']; m.surface_render_method = 'BLENDED'
            if 'e' in d: b.inputs['Emission Color'].default_value = (*d['e'], 1); b.inputs['Emission Strength'].default_value = d.get('es', 1)
            for key, sock in (('tex', 'Base Color'), ('ntex', 'Normal')):
                if key in d:
                    p = next(x for x in (os.path.join(TEXDIR, s.root.name, d[key] + '.png'), os.path.join(TEXDIR, d[key] + '.png')) if os.path.exists(x));          # a car's own picture wins
                    im = bpy.data.images.load(p, check_existing=True); t = m.node_tree.nodes.new('ShaderNodeTexImage'); t.image = im; u = m.node_tree.nodes.new('ShaderNodeUVMap'); u.uv_map = 'UV1'; m.node_tree.links.new(u.outputs[0], t.inputs[0])
                    if key == 'tex': m.node_tree.links.new(t.outputs[0], b.inputs[sock])
                    else: im.colorspace_settings.name = 'Non-Color'; nm = m.node_tree.nodes.new('ShaderNodeNormalMap'); nm.uv_map = 'UV1'; nm.inputs['Strength'].default_value = d.get('ns', 1); m.node_tree.links.new(t.outputs[0], nm.inputs['Color']); m.node_tree.links.new(nm.outputs[0], b.inputs[sock])
            m.diffuse_color = (*d['c'], d.get('a', 1)); m.metallic = d.get('m', 0); m.roughness = d.get('r', .5); m.use_backface_culling = True
        return m
    def _place(s, o, M, parent):
        parent = parent or s.root.name; s.world[o.name] = M; s.o[o.name] = o; o.parent = s.o[parent]; o.matrix_local = Matrix(np.linalg.inv(s.world[parent]) @ M); s.col.objects.link(o)
    def empty(s, name, at, parent=None, M=None, size=.05):
        o = bpy.data.objects.new(name, None); o.empty_display_size = size; m = np.eye(4) if M is None else A(M, float).copy()
        if at is not None: m[:3, 3] = at
        s._place(o, m, parent); return o
    def add(s, name, mb, at=(0, 0, 0), parent=None, M=None):
        """Makes an object from patches given in world space; its origin goes to `at` (or the full matrix M)."""
        m = np.eye(4) if M is None else A(M, float).copy()
        if M is None: m[:3, 3] = at
        me = tomesh(name, mb, s, np.linalg.inv(m)); o = bpy.data.objects.new(name, me); assert o.name == name, 'double name ' + name
        s._place(o, m, parent); return o
    def inst(s, name, me, M, parent=None):
        o = bpy.data.objects.new(name, me); assert o.name == name, 'double name ' + name; s._place(o, A(M, float), parent); return o
TEXDIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'textures')
GRAIN = .055
UVSCALE = {'fabric_seat': .16, 'carpet': .09, 'headliner': .06, **{k: GRAIN for k in ('plastic_dash_top', 'plastic_dash', 'plastic_dash_dark', 'plastic_vent', 'vinyl', 'plastic_trim')}}   # meters per texture repeat, for materials that bring their own picture
def tomesh(name, mb, sc, inv=np.eye(4)):
    P = []; loops = []; ls = []; mi = []; UV = []; N = []; o = 0; mats = []; groups = {}; ps = []
    for q in mb.p: groups.setdefault(q.get('grp') or id(q), []).append(q)
    for gl in groups.values():                               # tri and quad halves of one box share vertices and smoothing
        if len(gl) > 1:
            p = gl[0]['P']; F4 = [np.column_stack([q['F'], q['F'][:, :1]]) if q['F'].shape[1] == 3 else q['F'] for q in gl]; n = corner_normals(p, np.vstack(F4), gl[0]['ang']); k = 0
            for q in gl: m = len(q['F']); q = dict(q, N=n[k:k+m, :q['F'].shape[1]]); k += m; ps.append(q)
        else: ps.append(gl[0])
    for q in ps:
        F = q['F']; k = F.shape[1]; p = q['P']; u, iv = np.unique(F, return_inverse=True); n = q['N'] if q['N'] is not None else corner_normals(p, F, q['ang'])
        if q['mat'] not in mats: mats.append(q['mat'])
        P.append(app(inv, p[u])); loops.append(iv.reshape(-1) + o); ls.append(np.full(len(F), k)); mi.append(np.full(len(F), mats.index(q['mat']))); UV.append(q['UV'].reshape(-1, 2) / UVSCALE.get(q['mat'], 1)); N.append(n.reshape(-1, 3) @ inv[:3, :3].T); o += len(u)
    me = bpy.data.meshes.new(name); P = np.vstack(P); L = np.concatenate(loops); ls = np.concatenate(ls); me.vertices.add(len(P)); me.vertices.foreach_set('co', P.ravel())
    me.loops.add(len(L)); me.loops.foreach_set('vertex_index', L.astype(np.int32)); me.polygons.add(len(ls)); me.polygons.foreach_set('loop_start', (np.cumsum(ls) - ls).astype(np.int32))
    for m in mats: me.materials.append(sc.mat(m))
    me.polygons.foreach_set('material_index', np.concatenate(mi).astype(np.int32)); me.update(calc_edges=True)
    uv = me.uv_layers.new(name='UV1'); uv.data.foreach_set('uv', np.vstack(UV).astype(np.float32).ravel())
    nn = unit(np.vstack(N)); before = len(me.polygons)
    me.polygons.foreach_set('use_smooth', np.ones(len(ls), bool)); me.normals_split_custom_set(nn.astype(np.float32)); return me
class Rev(Chart):
    """The same chart seen from inside: off mm under the skin, normal pointing in. For pressed inner panels."""
    def __init__(s, base, off=0): s.b, s.o = base, off
    def __call__(s, ab, off=0): P, N = s.b(ab, -s.o); return P - N * off, -N
def face(q, d):
    """Turns a patch so that most of it faces direction d (a vector) or away from a point given as ('from', p) or toward one ('to', p)."""
    x = q['P'][q['F']]; n = np.cross(x[:, 1] - x[:, 0], x[:, 2] - x[:, 0]); c = x.mean(1); e = d if not isinstance(d, tuple) else (c - A(d[1])) * (1 if d[0] == 'from' else -1)
    if (n * e).sum() < 0: q['F'] = turned(q['F']); q['UV'] = turned(q['UV']); q['N'] = None if q['N'] is None else turned(q['N'])
    return q
def sheet(mb, G, d, t=0, mat='paint_body', ang=38, cu=False, cv=False):
    """A pressed sheet from a grid of points, facing d; with t > 0 also its other side."""
    g = MB(); grid(g, G, cu, cv, mat=mat, ang=ang)
    for q in g.p: face(q, d)
    mb.join(g)
    if t > 0:
        b = MB(); b.p = [dict(q) for q in g.p]
        for q in b.p: n = corner_normals(q['P'], q['F'], 180); m = np.zeros_like(q['P']); np.add.at(m, q['F'].ravel(), n.reshape(-1, 3)); q['P'] = q['P'] - unit(m) * t
        mb.join(b.flip())
    return mb
def rows(*r): return np.stack([A(x, float) for x in r])
