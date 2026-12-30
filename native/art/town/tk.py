"""Mesh kit for the town. Works in Godot axes (x east, y up, z south, meters) and hands finished meshes to Blender.
Every vertex carries: UV (already divided by the size of its texture), a layer of the texture array, `decay` 0..1 (rust, flaking, stain),
`lit` 0..1 (0 = no lamp, else the order in which it comes on at night), a tint, and its height above the ground for dirt.
A building is modeled around its own middle with its front toward +Z; `at()` turns it into place."""
import math, random, json
import numpy as np
from contextlib import contextmanager

# name: (layer in the array, meters the texture covers). Order must match pack_textures.py.
LAYERS = {n: (i, m) for i, (n, m) in enumerate([
    ('plain', 1.0), ('siding', 2.0), ('render', 2.0), ('concrete', 3.0), ('block', 1.6), ('brick', 1.4), ('brick_paint', 1.4), ('sheet', 2.0),
    ('zinc', 1.5), ('rust', 1.2), ('steel', 1.0), ('shingle', 3.0), ('slate', 1.5), ('tile', 1.5), ('felt', 2.0), ('wood_old', 1.8),
    ('wood_dark', 1.5), ('wood_new', 1.5), ('stone', 1.7), ('granite', 2.4), ('paving', 1.8), ('curb', 2.0), ('fabric', 0.8), ('plaster', 1.5),
    ('floorboard', 2.0), ('rubber', 0.8), ('card', 1.0), ('rock', 2.7), ('bark', 1.6), ('concrete_old', 2.1), ('soil', 2.0), ('rope', 0.3)])}
GRAIN = {'siding', 'board', 'wood_old', 'wood_dark', 'wood_new', 'floorboard'}
IVORY = (.93, .92, .87)

def srgb(h):
    h = h.lstrip('#'); return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))

def rot_y(deg):
    a = math.radians(deg); c, s = math.cos(a), math.sin(a); m = np.eye(4); m[0, 0] = c; m[0, 2] = s; m[2, 0] = -s; m[2, 2] = c; return m
def rot_x(deg):
    a = math.radians(deg); c, s = math.cos(a), math.sin(a); m = np.eye(4); m[1, 1] = c; m[1, 2] = -s; m[2, 1] = s; m[2, 2] = c; return m
def rot_z(deg):
    a = math.radians(deg); c, s = math.cos(a), math.sin(a); m = np.eye(4); m[0, 0] = c; m[0, 1] = -s; m[1, 0] = s; m[1, 1] = c; return m
def move(x, y, z):
    m = np.eye(4); m[:3, 3] = (x, y, z); return m

def unit(v):
    v = np.asarray(v, float); l = np.linalg.norm(v, axis=-1, keepdims=True); return v / np.where(l < 1e-12, 1, l)

class Mesh:
    def __init__(s, seed=1):
        s.V, s.N, s.U, s.D, s.C, s.T = [], [], [], [], [], []
        s.shade = None; s.skip = set()  # shade: a simple stand-in that throws the shadow for the pieces in `skip`
        s.n = 0; s.x = np.eye(4); s.foot = None; s.r = random.Random(seed); s.mat('plain')
    # ---- state
    def mat(s, layer='plain', tint=(1, 1, 1), decay=0.0, lit=0.0):
        if isinstance(tint, str): tint = srgb(tint)
        s.layer, s.tile = LAYERS[layer]; s.name = layer; s.tint = tint; s.decay = decay; s.lit = lit; return s
    @contextmanager
    def using(s, *a, **k):
        o = (s.layer, s.tile, s.name, s.tint, s.decay, s.lit); s.mat(*a, **k)
        try: yield s
        finally: s.layer, s.tile, s.name, s.tint, s.decay, s.lit = o
    @contextmanager
    def at(s, x=0, y=0, z=0, ry=0, rx=0, rz=0, m=None):
        o = s.x; s.x = s.x @ (m if m is not None else move(x, y, z) @ rot_y(ry) @ rot_x(rx) @ rot_z(rz))
        try: yield s
        finally: s.x = o
    @contextmanager
    def ground(s, y):
        """World height that counts as the ground for dirt."""
        o = s.foot; s.foot = y
        try: yield s
        finally: s.foot = o
    # ---- adding
    def add(s, V, T, N, UV=None, tint=None, lit=None):
        V = np.asarray(V, float).reshape(-1, 3); T = np.asarray(T, int).reshape(-1, 3); N = np.asarray(N, float).reshape(-1, 3); k = len(V)
        if len(N) == 1: N = np.repeat(N, k, 0)
        W = V @ s.x[:3, :3].T + s.x[:3, 3]; R = s.x[:3, :3]
        if abs(np.linalg.det(R) - 1) > 1e-3: Ni = np.linalg.inv(R).T; N = unit(N @ Ni.T)
        else: N = N @ R.T
        if UV is None: UV = V[:, :2] / s.tile
        foot = s.foot if s.foot is not None else s.x[1, 3]
        h = np.clip((W[:, 1] - foot) / 8.0, 0, 1)
        t = np.asarray(s.tint if tint is None else tint, float)
        C = np.empty((k, 4)); C[:, :3] = t; C[:, 3] = h
        D = np.empty((k, 2)); D[:, 0] = s.layer + .05 + .9 * min(max(s.decay, 0), 1); D[:, 1] = s.lit if lit is None else lit
        s.V.append(W); s.N.append(N); s.U.append(np.asarray(UV, float)); s.D.append(D); s.C.append(C); s.T.append(T + s.n); s.n += k
    def tris(s): return sum(len(t) for t in s.T)
    def join(s, o):
        """Adds another mesh, placed by the current transform."""
        if not o.n: return
        V, N, U, D, C, T = o.arrays(); s.V.append(V @ s.x[:3, :3].T + s.x[:3, 3]); s.N.append(N @ s.x[:3, :3].T); s.U.append(U); s.D.append(D); s.C.append(C); s.T.append(T + s.n); s.n += len(V)
    @contextmanager
    def stand_in(s):
        """What is added inside throws no shadow itself; yields the mesh for its simple stand-in, or None."""
        a = len(s.V)
        if s.shade is not None: s.shade.x = s.x
        try: yield s.shade
        finally:
            if s.shade is not None: s.skip.update(range(a, len(s.V)))
    def arrays(s):
        q = [np.concatenate(a) for a in (s.V, s.N, s.U, s.D, s.C, s.T)]; l = np.linalg.norm(q[1], axis=1); q[1] = np.where((l < .5)[:, None], [0, 1., 0], q[1] / np.maximum(l, .5)[:, None]); return tuple(q)  # slivers have no direction of their own
    # ---- shapes
    def quad(s, a, b, c, d, uv=None, **k):
        """Four corners, counterclockwise seen from outside. UV runs along a-b and a-d in meters, from `uv` (an offset)."""
        P = np.asarray([a, b, c, d], float); n = unit(np.cross(P[1] - P[0], P[3] - P[0]) if np.linalg.norm(P[1] - P[0]) > 1e-9 and np.linalg.norm(P[3] - P[0]) > 1e-9 else np.cross(P[2] - P[1], P[3] - P[1]))
        e = unit(P[1] - P[0]) if np.linalg.norm(P[1] - P[0]) > 1e-9 else unit(P[2] - P[3]); f = np.cross(n, e); o = np.asarray(uv if uv is not None else (0, 0), float)
        q = P - P[0]; s.add(P, [[0, 1, 2], [0, 2, 3]], n, np.stack([q @ e + o[0], q @ f + o[1]], 1) / s.tile, **k)
    def quads(s, A, B, C, D, N=None, UV=None):
        """Many quads at once: four arrays (k, 3)."""
        A, B, C, D = (np.asarray(a, float).reshape(-1, 3) for a in (A, B, C, D)); k = len(A)
        if N is None: N = unit(np.cross(B - A, D - A))
        N = np.broadcast_to(N, (k, 3)); V = np.stack([A, B, C, D], 1).reshape(-1, 3); NN = np.repeat(N, 4, 0); i = np.arange(k) * 4
        s.add(V, np.stack([np.stack([i, i + 1, i + 2], 1), np.stack([i, i + 2, i + 3], 1)], 1).reshape(-1, 3), NN, UV)
    def grid(s, P, UV=None, N=None, close=False, flip=False, smooth=True):
        """Surface from an array of points (rows, columns, 3). Counterclockwise when columns go right and rows go up."""
        P = np.asarray(P, float); r, c = P.shape[:2]
        if N is None:
            du = np.gradient(P, axis=1); dv = np.gradient(P, axis=0)
            if close: du[:, 0] = du[:, -1] = (P[:, 1] - P[:, -2]) / 2
            N = unit(np.cross(du, dv)); N = -N if flip else N
        if UV is None:
            u = np.concatenate([np.zeros((r, 1)), np.cumsum(np.linalg.norm(np.diff(P, axis=1), axis=2), 1)], 1); v = np.concatenate([np.zeros((1, c)), np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=2), 0)], 0)
            UV = np.stack([u, v], 2) / s.tile
        i = (np.arange(r - 1)[:, None] * c + np.arange(c - 1)[None]).ravel(); q = np.stack([i, i + 1, i + c + 1, i, i + c + 1, i + c], 1).reshape(-1, 3)
        if flip: q = q[:, ::-1]
        if smooth: s.add(P.reshape(-1, 3), q, np.asarray(N).reshape(-1, 3), np.asarray(UV).reshape(-1, 2))
        else:
            V = P.reshape(-1, 3)[q]; n = unit(np.cross(V[:, 1] - V[:, 0], V[:, 2] - V[:, 0])); s.add(V.reshape(-1, 3), np.arange(len(q) * 3).reshape(-1, 3), np.repeat(n, 3, 0), np.asarray(UV).reshape(-1, 2)[q].reshape(-1, 2))
    def box(s, x0, y0, z0, x1, y1, z1, ch=.006, faces='xXyYzZ', uv=None):
        """Box with chamfered edges that catch the light: 24 points, 44 triangles. ch = 0 gives a plain one. faces: which sides to keep (small = minus side)."""
        lo = np.array([min(x0, x1), min(y0, y1), min(z0, z1)], float); hi = np.array([max(x0, x1), max(y0, y1), max(z0, z1)], float); size = hi - lo
        c = min(ch, .45 * size.min()) if ch else 0.0; V, N, UV = [], [], []; o = np.asarray(uv, float) if uv is not None else np.array([s.r.random(), s.r.random()]) * s.tile
        key = {}
        for ax in range(3):
            a, b = [(1, 2), (2, 0), (0, 1)][ax]
            for sg in (0, 1):
                n = np.zeros(3); n[ax] = 1 if sg else -1
                for ca, cb in ((0, 0), (1, 0), (1, 1), (0, 1)):
                    p = np.empty(3); p[ax] = hi[ax] if sg else lo[ax]; p[a] = hi[a] - c if ca else lo[a] + c; p[b] = hi[b] - c if cb else lo[b] + c
                    cor = [0, 0, 0]; cor[ax] = sg; cor[a] = ca; cor[b] = cb; key[(ax, tuple(cor))] = len(V); V.append(p); N.append(n)
                    UV.append({0: (p[2], p[1]), 1: (p[0], p[2]), 2: (p[0], p[1])}[ax])
        T = []; names = 'xXyYzZ'; have = {ax * 2 + sg for ax in range(3) for sg in (0, 1) if names[ax * 2 + sg] in faces}
        for ax in range(3):
            for sg in (0, 1):
                if ax * 2 + sg not in have: continue
                i = (ax * 2 + sg) * 4; q = [i, i + 1, i + 2, i + 3]; q = q if sg else q[::-1]; T += [[q[0], q[1], q[2]], [q[0], q[2], q[3]]]
        if c:
            for ax in range(3):
                a, b = [(1, 2), (2, 0), (0, 1)][ax]
                for ca in (0, 1):
                    for cb in (0, 1):
                        if a * 2 + ca not in have or b * 2 + cb not in have: continue
                        lo_c = [0, 0, 0]; lo_c[a] = ca; lo_c[b] = cb; hi_c = list(lo_c); hi_c[ax] = 1; lo_c, hi_c = tuple(lo_c), tuple(hi_c)
                        q = [key[(a, lo_c)], key[(a, hi_c)], key[(b, hi_c)], key[(b, lo_c)]]; p = np.array([V[k] for k in q]); n = np.zeros(3); n[a] = 2 * ca - 1; n[b] = 2 * cb - 1
                        if np.dot(np.cross(p[1] - p[0], p[2] - p[0]), n) < 0: q = q[::-1]
                        T += [[q[0], q[1], q[2]], [q[0], q[2], q[3]]]
            for cor in [(i, j, k) for i in (0, 1) for j in (0, 1) for k in (0, 1)]:
                if not all(ax * 2 + cor[ax] in have for ax in range(3)): continue
                q = [key[(ax, cor)] for ax in range(3)]; p = np.array([V[k] for k in q]); n = np.array(cor) * 2 - 1
                if np.dot(np.cross(p[1] - p[0], p[2] - p[0]), n) < 0: q = q[::-1]
                T.append(q)
        UV = np.array(UV)
        if s.name in GRAIN and uv is None:  # the grain runs along the piece: a post is not a stack of short boards
            for ax, (p, q) in enumerate(((2, 1), (0, 2), (0, 1))):
                if size[q] > size[p] * 1.5: UV[ax * 8:ax * 8 + 8] = UV[ax * 8:ax * 8 + 8, ::-1]
        s.add(V, T, N, (UV + o) / s.tile)
    def beam(s, a, b, w, h, ch=.005, up=(0, 1, 0)):
        """Rectangular bar from a to b, w across, h along `up`."""
        a = np.asarray(a, float); b = np.asarray(b, float); L = np.linalg.norm(b - a); z = (b - a) / L; u = np.asarray(up, float); x = np.cross(u, z)
        if np.linalg.norm(x) < 1e-6: x = np.cross((1, 0, 0), z)
        x = unit(x); y = np.cross(z, x); m = np.eye(4); m[:3, 0], m[:3, 1], m[:3, 2], m[:3, 3] = x, y, z, a
        with s.at(m=m):
            # grain runs along the bar
            t = s.tile; k = len(s.U); s.box(-w / 2, -h / 2, 0, w / 2, h / 2, L, ch); U = s.U[k]; V = s.V[k]; loc = (V - a) @ np.stack([x, y, z], 1); s.U[k] = np.stack([loc[:, 2], loc[:, 0] + loc[:, 1]], 1) / t + s.r.random()
    def lathe(s, prof, seg=16, caps=True, ang=360, x=0, y=0, z=0, sharp=35):
        """Turns a profile [(radius, y), ...] listed from bottom to top (outside) about the y axis."""
        prof = [tuple(p) for p in prof]; A = np.linspace(0, math.radians(ang), seg + 1); ca, sa = np.cos(A), -np.sin(A); d = np.diff(np.array(prof, float), axis=0); n = np.stack([d[:, 1], -d[:, 0]], 1); n = n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)
        for i in range(len(prof) - 1):
            (r0, y0), (r1, y1) = prof[i], prof[i + 1]
            na = n[i]; nb = n[i]
            if i > 0 and np.dot(n[i - 1], n[i]) > math.cos(math.radians(sharp)): na = unit(n[i - 1] + n[i])
            if i < len(n) - 1 and np.dot(n[i + 1], n[i]) > math.cos(math.radians(sharp)): nb = unit(n[i + 1] + n[i])
            P = np.stack([np.stack([x + r * ca, np.full_like(ca, y + h), z + r * sa], 1) for r, h in ((r0, y0), (r1, y1))]); Nn = np.stack([np.stack([m[0] * ca, np.full_like(ca, m[1]), m[0] * sa], 1) for m in (na, nb)])
            L = math.hypot(r1 - r0, y1 - y0); rr = max(r0, r1); UV = np.stack([np.stack([A * rr, np.full_like(A, y0 if abs(y1 - y0) > abs(r1 - r0) else 0)], 1), np.stack([A * rr, np.full_like(A, (y0 if abs(y1 - y0) > abs(r1 - r0) else 0) + L)], 1)]) / s.tile
            s.grid(P, UV, Nn)
    def disc(s, r, seg=16, y=0, up=True, x=0, z=0):
        A = np.linspace(0, 2 * math.pi, seg, endpoint=False); P = np.stack([x + r * np.cos(A), np.full(seg, y), z - r * np.sin(A)], 1); T = [[0, i, i + 1] for i in range(1, seg - 1)]
        s.add(P, T if up else [t[::-1] for t in T], [0, 1 if up else -1, 0], P[:, [0, 2]] / s.tile)
    def cyl(s, r, y0, y1, seg=16, x=0, z=0, ch=0, r1=None):
        r1 = r if r1 is None else r1
        if ch: s.lathe([(0.0001, y0), (r - ch, y0), (r, y0 + ch), (r1, y1 - ch), (r1 - ch, y1), (0.0001, y1)], seg, x=x, z=z)
        else: s.lathe([(r, y0), (r1, y1)], seg, x=x, z=z); s.disc(r1, seg, y1, True, x, z); s.disc(r, seg, y0, False, x, z)
    def tube(s, path, r, seg=8, caps=True, bend=None):
        """Pipe, wire or rail along points. bend: radius that rounds the corners."""
        P = np.asarray(path, float)
        if bend: P = round_path(P, bend)
        d = np.diff(P, axis=0); d = unit(d); t = unit(np.concatenate([d[:1], d[:-1] + d[1:], d[-1:]])); n = len(P)
        u = np.cross(t[0], (0, 1, 0)); u = unit(u if np.linalg.norm(u) > .1 else np.cross(t[0], (1, 0, 0))); U = [u]
        for i in range(1, n):
            w = U[-1] - t[i] * np.dot(U[-1], t[i]); U.append(unit(w))
        U = np.array(U); W = np.cross(t, U); A = np.linspace(0, 2 * math.pi, seg + 1); rr = np.broadcast_to(np.asarray(r, float), (n,))
        Nn = U[:, None] * np.cos(A)[None, :, None] + W[:, None] * np.sin(A)[None, :, None]; k = np.ones(n); k[1:-1] = 1 / np.maximum(np.sqrt((1 + (d[:-1] * d[1:]).sum(1)) / 2), .5)
        Q = P[:, None] + Nn * (rr * k)[:, None, None]; L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
        UV = np.stack([np.broadcast_to(L[:, None], (n, seg + 1)), np.broadcast_to(A[None] * rr[:, None], (n, seg + 1))], 2) / s.tile; s.grid(Q, UV, Nn)
        if caps:
            for e, sg in ((0, -1), (n - 1, 1)):
                T = [[0, i, i + 1] for i in range(1, seg - 1)]; s.add(Q[e, :-1], T if sg > 0 else [x[::-1] for x in T], t[e] * sg, Q[e, :-1, :2] / s.tile)
    def poly(s, P, uvaxes=None, flip=False):
        """Flat polygon in space, corners counterclockwise seen from outside, may be concave."""
        P = np.asarray(P, float); n = np.zeros(3)
        for i in range(len(P)): n += np.cross(P[i], P[(i + 1) % len(P)])
        n = unit(n); a = np.cross((0, 1, 0), n); a = unit(a) if np.linalg.norm(a) > .01 else np.array([1., 0, 0]); b = np.cross(n, a); Q = np.stack([P @ a, P @ b], 1); T = ears(Q)
        s.add(P, [t[::-1] for t in T] if flip else T, -n if flip else n, Q / s.tile)
    def extrude(s, prof, z0, z1, ch=0, caps=True, sharp=30):
        """Polygon in the xy plane (counterclockwise) pushed from z0 to z1. Rounded corners stay smooth below `sharp` degrees."""
        P = np.asarray(prof, float); k = len(P); d = unit(np.roll(P, -1, 0) - P); n = np.stack([d[:, 1], -d[:, 0]], 1); cs = math.cos(math.radians(sharp)); L = 0
        V, N, UV, T = [], [], [], []
        for i in range(k):
            j = (i + 1) % k; na = unit(n[i] + n[i - 1]) if np.dot(n[i], n[i - 1]) > cs else n[i]; nb = unit(n[i] + n[j]) if np.dot(n[i], n[j]) > cs else n[i]; l = np.linalg.norm(P[j] - P[i]); b = len(V)
            V += [(*P[i], z1 - ch), (*P[i], z0 + ch), (*P[j], z0 + ch), (*P[j], z1 - ch)]; N += [(*na, 0), (*na, 0), (*nb, 0), (*nb, 0)]; UV += [(L, z1), (L, z0), (L + l, z0), (L + l, z1)]; T += [[b, b + 1, b + 2], [b, b + 2, b + 3]]; L += l
        s.add(V, T, N, np.array(UV) / s.tile)
        if caps:
            Q = P if not ch else inset(P, ch); T = ears(Q)
            for z, zz, sg in ((z1, z1 - ch, 1), (z0, z0 + ch, -1)):
                s.add(np.c_[Q, np.full(k, z)], T if sg > 0 else [t[::-1] for t in T], (0, 0, sg), Q / s.tile)
                if ch:
                    for i in range(k):
                        j = (i + 1) % k; q = [(*P[i], zz), (*P[j], zz), (*Q[j], z), (*Q[i], z)]; s.add(q, [[0, 1, 2], [0, 2, 3]] if sg > 0 else [[2, 1, 0], [3, 2, 0]], [(*n[i], 0), (*n[i], 0), (0, 0, sg), (0, 0, sg)])

def inset(P, c):
    P = np.asarray(P, float); d = unit(np.roll(P, -1, 0) - P); n = np.stack([d[:, 1], -d[:, 0]], 1); m = n + np.roll(n, 1, 0); m = m / np.maximum((m * m).sum(1, keepdims=True) / 2, .3); return P - m * c

def ears(Q):
    Q = np.asarray(Q, float); idx = list(range(len(Q))); A = sum(Q[i - 1][0] * Q[i][1] - Q[i][0] * Q[i - 1][1] for i in range(len(Q)))
    if A < 0: idx = idx[::-1]
    cr = lambda a, b, c: (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0]); T = []; guard = 0
    while len(idx) > 3 and guard < 10000:
        guard += 1
        for k in range(len(idx)):
            i, j, l = idx[k - 1], idx[k], idx[(k + 1) % len(idx)]
            if cr(Q[i], Q[j], Q[l]) <= 1e-12: continue
            if any(cr(Q[i], Q[j], Q[m]) >= -1e-12 and cr(Q[j], Q[l], Q[m]) >= -1e-12 and cr(Q[l], Q[i], Q[m]) >= -1e-12 for m in idx if m not in (i, j, l)): continue
            T.append([i, j, l]); idx.pop(k); break
        else: break
    if len(idx) == 3: T.append(idx)
    return [t[::-1] for t in T] if A < 0 else T

def round_path(P, r, n=5):
    P = np.asarray(P, float); out = [P[0]]
    for i in range(1, len(P) - 1):
        a, b, c = P[i - 1], P[i], P[i + 1]; u, v = unit(a - b), unit(c - b); k = min(r, np.linalg.norm(a - b) * .45, np.linalg.norm(c - b) * .45)
        if np.dot(u, v) < -.999: out.append(b); continue
        for t in np.linspace(0, 1, n): out.append((1 - t) ** 2 * (b + u * k) + 2 * t * (1 - t) * b + t * t * (b + v * k))
    out.append(P[-1]); return np.array(out)

def sag(a, b, drop, n=12):
    """Points of a hanging wire."""
    a, b = np.asarray(a, float), np.asarray(b, float); t = np.linspace(0, 1, n + 1)[:, None]; P = a + (b - a) * t; P[:, 1] -= (4 * drop * t * (1 - t))[:, 0]; return P

# ---- to Blender
def to_blender(name, m, material, props=None, collection=None):
    import bpy
    V, N, U, D, C, T = m.arrays(); me = bpy.data.meshes.new(name); k = len(V); f = len(T)
    me.vertices.add(k); me.vertices.foreach_set('co', np.stack([V[:, 0], -V[:, 2], V[:, 1]], 1).astype('f4').ravel()); me.loops.add(f * 3); me.loops.foreach_set('vertex_index', T.astype('i4').ravel())
    me.polygons.add(f); me.polygons.foreach_set('loop_start', (np.arange(f) * 3).astype('i4')); me.polygons.foreach_set('use_smooth', np.ones(f, bool)); L = T.ravel()
    for nm, A in (('uv', U), ('data', D)): l = me.uv_layers.new(name=nm); l.data.foreach_set('uv', np.stack([A[L, 0], 1 - A[L, 1]], 1).astype('f4').ravel())
    ca = me.color_attributes.new('tint', 'FLOAT_COLOR', 'POINT'); ca.data.foreach_set('color', C.astype('f4').ravel()); me.color_attributes.active_color = ca
    me.update(calc_edges=True); me.normals_split_custom_set_from_vertices(np.stack([N[:, 0], -N[:, 2], N[:, 1]], 1).astype('f4'))
    mt = bpy.data.materials.get(material)
    if mt is None: mt = bpy.data.materials.new(material); mt.use_backface_culling = True
    me.materials.append(mt); o = bpy.data.objects.new(name, me)
    for a, b in (props or {}).items(): o[a] = json.dumps(b) if isinstance(b, (list, dict)) else b
    (collection or bpy.context.scene.collection).objects.link(o); return o

def empty(name, props):
    import bpy
    o = bpy.data.objects.new(name, None); bpy.context.scene.collection.objects.link(o)
    for a, b in props.items(): o[a] = b
    return o

def clear():
    import bpy
    bpy.ops.wm.read_factory_settings(use_empty=True)

def export(path, blend=None):
    import bpy, os
    os.makedirs(os.path.dirname(path), exist_ok=True)
    bpy.ops.export_scene.gltf(filepath=path, export_format='GLB', export_yup=True, export_apply=False, export_normals=True, export_tangents=False, export_texcoords=True, export_vertex_color='ACTIVE', export_all_vertex_colors=False,
        export_extras=True, export_materials='EXPORT', export_animations=False, export_skins=False, export_morph=False, export_cameras=False, export_lights=False, check_existing=False)
    if blend: os.makedirs(os.path.dirname(blend), exist_ok=True); bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=blend, compress=True, check_existing=False)
