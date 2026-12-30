"""Meshes as plain arrays: turned, extruded and swept shapes, drilling and milling (booleans), clean normals, box UVs.

A Piece is triangles + a material per triangle + a normal per corner. Millimeters throughout; export.py turns it into meters.
"""
import bpy, bmesh, numpy as np
from mathutils import Vector
from mathutils.geometry import tessellate_polygon, delaunay_2d_cdt
from .sdf import unit, frame, AX

MATS = ['cast_iron_painted', 'cast_iron', 'alloy_cast', 'alloy_machined', 'steel_bare', 'steel_zinc', 'steel_black', 'steel_painted',
        'rubber', 'plastic_black', 'plastic_brown', 'gasket_paper', 'gasket_metal', 'friction', 'ceramic', 'brass',
        'filter_paper', 'filter_paint', 'steel_thread', 'spring_steel', 'plastic_yellow', 'iron_machined', 'copper', 'plastic_red', 'steel_chrome', 'iron_raw', 'plastic_orange', 'plastic_green',
        'g_alloy', 'g_iron', 'g_black', 'g_steel']
# g_*: the same materials while a part is being machined; tidy() leaves their edges alone, so bores and holes stay round
ALIAS = {'g_alloy': 'alloy_machined', 'g_iron': 'iron_machined', 'g_black': 'steel_black', 'g_steel': 'steel_bare'}
MI = {n: i for i, n in enumerate(MATS)}


def settle(p):
    """Machining names back to real materials."""
    for a, b in ALIAS.items():
        p.m[p.m == MI[a]] = MI[b]
    return p


TILE = {'cast_iron_painted': 110, 'cast_iron': 110, 'alloy_cast': 100, 'alloy_machined': 70, 'iron_machined': 70, 'iron_raw': 90}  # mm per texture repeat


class Piece:
    def __init__(self, v, t, m, n=None, uv=None):
        self.v = np.asarray(v, float).reshape(-1, 3)
        self.t = np.asarray(t, int).reshape(-1, 3)
        self.m = np.full(len(self.t), MI[m]) if isinstance(m, str) else np.asarray(m, int)
        self.n, self.uv = n, uv

    def __len__(self):
        return len(self.t)

    @property
    def lo(self): return self.v.min(0)
    @property
    def hi(self): return self.v.max(0)

    def fn(self):
        a, b, c = (self.v[self.t[:, i]] for i in range(3))
        n = np.cross(b - a, c - a)
        return n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12)

    def copy(self):
        return Piece(self.v.copy(), self.t.copy(), self.m.copy(), None if self.n is None else self.n.copy(), None if self.uv is None else self.uv.copy())

    def move(self, d):
        p = self.copy()
        p.v = p.v + np.asarray(d, float)
        return p

    def turn(self, x, y, z, o=(0, 0, 0)):
        """Local axes become x, y, z; origin goes to o. A mirrored frame flips the winding."""
        M = np.stack([np.asarray(a, float) for a in (x, y, z)])
        p = self.copy()
        p.v = p.v @ M + np.asarray(o, float)
        if p.n is not None:
            p.n = p.n @ M
        if np.linalg.det(M) < 0:
            p.t = p.t[:, ::-1]
            p.n = None if p.n is None else p.n[:, ::-1]
            p.uv = None if p.uv is None else p.uv[:, ::-1]
        return p

    def along(self, d, o=(0, 0, 0), up=None):
        """Local +Z points along d."""
        u, v, d = frame(d)
        if up is not None:
            u = unit(np.cross(up, d)); v = np.cross(d, u)
        return self.turn(u, v, d, o)

    def mirror(self, axis):
        a = np.eye(3)
        i = 'xyz'.index(axis)
        a[i, i] = -1
        return self.turn(*a)

    def scale(self, k):
        """The same amount in all directions, about the origin."""
        p = self.copy()
        p.v = p.v * k
        return p

    def rot(self, axis, deg, c=(0, 0, 0)):
        u, v, d = frame(axis)
        a = np.radians(deg)
        B = np.stack([u, v, d])
        Rz = np.array([[np.cos(a), np.sin(a), 0], [-np.sin(a), np.cos(a), 0], [0, 0, 1]])
        M = B.T @ Rz @ B
        c = np.asarray(c, float)
        p = self.copy()
        p.v = (p.v - c) @ M + c
        if p.n is not None:
            p.n = p.n @ M
        return p

    def paint(self, m):
        p = self.copy()
        p.m[:] = MI[m]
        return p


def join(*ps):
    ps = [p for q in ps for p in (q if isinstance(q, (list, tuple)) else [q]) if len(p)]
    off = np.cumsum([0] + [len(p.v) for p in ps[:-1]])
    full = [p if p.n is not None else shade(p) for p in ps]
    uv = None
    if any(p.uv is not None for p in full):
        uv = np.concatenate([p.uv if p.uv is not None else box_uv(p) for p in full])
    return Piece(np.concatenate([p.v for p in ps]), np.concatenate([p.t + o for p, o in zip(full, off)]),
                 np.concatenate([p.m for p in full]), np.concatenate([p.n for p in full]), uv)


# ---- Blender round trips -------------------------------------------------------------------------------------------
def bmat(i):
    n = 'tmp_' + MATS[i]
    return bpy.data.materials.get(n) or bpy.data.materials.new(n)


def to_obj(p, name='tmp'):
    me = bpy.data.meshes.new(name)
    me.vertices.add(len(p.v)); me.vertices.foreach_set('co', p.v.astype(np.float32).ravel())
    me.loops.add(len(p.t) * 3); me.loops.foreach_set('vertex_index', p.t.astype(np.int32).ravel())
    me.polygons.add(len(p.t)); me.polygons.foreach_set('loop_start', np.arange(0, len(p.t) * 3, 3, dtype=np.int32))
    used = sorted(set(p.m.tolist()))
    for i in used:
        me.materials.append(bmat(i))
    me.polygons.foreach_set('material_index', np.searchsorted(used, p.m).astype(np.int32))
    me.update(calc_edges=True)
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    return ob


def from_mesh(me):
    me.calc_loop_triangles()
    T = len(me.loop_triangles)
    v = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', v)
    t = np.empty(T * 3, np.int32); me.loop_triangles.foreach_get('vertices', t)
    m = np.empty(T, np.int32); me.loop_triangles.foreach_get('material_index', m)
    li = np.empty(T * 3, np.int32); me.loop_triangles.foreach_get('loops', li)
    cn = np.empty(len(me.loops) * 3, np.float32); me.corner_normals.foreach_get('vector', cn)
    lut = np.array([MI[s.name[4:].split('.')[0]] if s else 0 for s in me.materials] or [0])
    return Piece(v.reshape(-1, 3), t.reshape(-1, 3), lut[np.clip(m, 0, len(lut) - 1)], cn.reshape(-1, 3)[li].reshape(-1, 3, 3).astype(float))


def drop(ob):
    me = ob.data
    bpy.data.objects.remove(ob)
    bpy.data.meshes.remove(me)


def evaluated(ob):
    dg = bpy.context.evaluated_depsgraph_get()
    return bpy.data.meshes.new_from_object(ob.evaluated_get(dg), depsgraph=dg)


def shade(p, angle=32):
    """Smooth within an angle, big faces win: the 'weighted normals' look that makes bevels read."""
    ob = to_obj(p)
    ob.data.polygons.foreach_set('use_smooth', np.ones(len(ob.data.polygons), bool))
    ob.data.set_sharp_from_angle(angle=np.radians(angle))
    w = ob.modifiers.new('w', 'WEIGHTED_NORMAL'); w.keep_sharp = True; w.weight = 50; w.mode = 'FACE_AREA'
    me = evaluated(ob)
    q = from_mesh(me)
    bpy.data.meshes.remove(me); drop(ob)
    if p.uv is not None and len(q) == len(p):
        q.uv = p.uv
    return q


def solid(sdf, mat, h=1.6, tris=4000, keep=None, normals=True):
    """An Sdf as a decimated casting with exact normals."""
    P, T, Q = sdf.mesh(h)
    t = np.concatenate([T.reshape(-1, 3), Q[:, [0, 1, 2]], Q[:, [0, 2, 3]]]) if len(Q) else T
    p = Piece(P, t, mat)
    c = p.v[p.t].mean(1)
    k = np.linspace(0, len(c) - 1, min(len(c), 4000)).astype(int)
    if (sdf.normals(c[k]) * p.fn()[k]).sum(-1).mean() < 0:
        p.t = p.t[:, ::-1]
    if keep is not None:
        p = keep(p)
    p = decimate(p, tris)
    p.n = None
    return cast_normals(p, sdf) if normals else p


def decimate(p, tris):
    if len(p) <= tris:
        return p
    ob = to_obj(p)
    d = ob.modifiers.new('d', 'DECIMATE'); d.ratio = tris / len(p); d.use_collapse_triangulate = True
    me = evaluated(ob)
    q = from_mesh(me)
    bpy.data.meshes.remove(me); drop(ob)
    return q


def cast_normals(p, sdf, mats=None, e=0.35):
    """Corners of cast faces take their normal from the field; milled faces keep theirs."""
    if p.n is None:
        p = shade(p)
    sel = np.ones(len(p.t), bool) if mats is None else np.isin(p.m, [MI[m] for m in mats])
    N = sdf.normals(p.v, e).astype(float)[p.t[sel]]
    fn = p.fn()[sel][:, None]
    bad = (N * fn).sum(-1) < 0.45
    p.n[sel] = np.where(bad[..., None], np.broadcast_to(fn, N.shape), N)
    return p


def boolean(p, cutters, op='DIFFERENCE', solver='MANIFOLD'):
    """Apply many cutters, those that do not touch each other in one go."""
    if isinstance(cutters, Piece):
        cutters = [cutters]
    groups = []
    for c in cutters:
        for g in groups:
            if all(np.any(c.lo > o.hi + .01) or np.any(c.hi < o.lo - .01) for o in g):
                g.append(c); break
        else:
            groups.append([c])
    for g in groups:
        off = np.cumsum([0] + [len(c.v) for c in g[:-1]])
        cut = Piece(np.concatenate([c.v for c in g]), np.concatenate([c.t + o for c, o in zip(g, off)]), np.concatenate([c.m for c in g]))
        a, b = to_obj(p, 'a'), to_obj(cut, 'b')
        for i in sorted(set(cut.m.tolist())):
            if bmat(i).name not in a.data.materials:
                a.data.materials.append(bmat(i))
        mo = a.modifiers.new('b', 'BOOLEAN'); mo.operation = op; mo.object = b; mo.solver = solver; mo.material_mode = 'TRANSFER'
        me = evaluated(a)
        q = from_mesh(me)
        bpy.data.meshes.remove(me); drop(a); drop(b)
        if len(q) < 4 or (len(q) == len(p) and np.allclose(q.v[:3], p.v[:3]) and op == 'DIFFERENCE' and solver == 'MANIFOLD' and not _touch(p, cut)):
            print('  boolean had no effect or failed:', len(p), '->', len(q), cut.lo.round(1), cut.hi.round(1))
            if len(q) < 4:
                continue
        p = q
    p.n = None
    return p


def _touch(a, b):
    return np.all(a.hi > b.lo) and np.all(b.hi > a.lo)


def tidy(p, tris=None, weld=0.02, angle=32, guard=tuple(ALIAS)):
    """Weld, thin out to a triangle count (flat milled faces go first, they cost nothing), rebuild normals.
    guard: materials whose edges are dearer to remove, so drilled holes stay round while leftovers of the cut still go."""
    ob = to_obj(p)
    bm = bmesh.new(); bm.from_mesh(ob.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=weld)
    bmesh.ops.dissolve_degenerate(bm, dist=weld, edges=bm.edges)
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3])
    n = len(bm.faces)
    bm.to_mesh(ob.data); bm.free()
    slots = [i for i, m in enumerate(ob.data.materials) if m.name[4:] in guard]
    if tris and n > tris:
        d = ob.modifiers.new('d', 'DECIMATE'); d.ratio = tris / n; d.use_collapse_triangulate = True
        if slots:
            keep = sorted({v for f in ob.data.polygons if f.material_index in slots for v in f.vertices})
            g = ob.vertex_groups.new(name='free'); g.add(range(len(ob.data.vertices)), 1.0, 'REPLACE')
            if keep:
                g.add(keep, 0.5, 'REPLACE')
            small = [i for i in slots if ob.data.materials[i].name[4:] == 'g_black']      # tapped holes: small, and they show
            keep = sorted({v for f in ob.data.polygons if f.material_index in small for v in f.vertices})
            if keep:
                g.add(keep, 0.05, 'REPLACE')
            d.vertex_group = 'free'; d.vertex_group_factor = .03
    me = evaluated(ob)
    q = from_mesh(me)
    bpy.data.meshes.remove(me); drop(ob)
    q.n = None
    return shade(settle(q), angle)


# ---- Constructed shapes ---------------------------------------------------------------------------------------------
def polys(v, faces, mat):
    """Mixed polygons to a Piece. faces: index lists, or (indices, material)."""
    v = np.asarray(v, float)
    t, m = [], []
    for f in faces:
        mm = mat
        if isinstance(f, tuple) and isinstance(f[1], str):
            f, mm = f
        f = list(f)
        if len(f) == 3:
            t.append(f); m.append(MI[mm])
        elif len(f) == 4:
            a, b, c, d = f
            if np.sum((v[a] - v[c]) ** 2) <= np.sum((v[b] - v[d]) ** 2):
                t += [[a, b, c], [a, c, d]]
            else:
                t += [[a, b, d], [b, c, d]]
            m += [MI[mm]] * 2
        else:
            n = np.zeros(3)
            for i in range(len(f)):
                n += np.cross(v[f[i - 1]], v[f[i]])
            for tr in tessellate_polygon([[Vector(v[i]) for i in f]]):
                tr = [f[i] for i in tr]
                if np.cross(v[tr[1]] - v[tr[0]], v[tr[2]] - v[tr[0]]) @ n < 0:
                    tr = tr[::-1]
                t.append(tr); m.append(MI[mm])
    return Piece(v, t, np.array(m))


# Turned and bent parts are never collapsed: that would leave them with uneven corners. They are made with fewer, even steps instead.
# Share of the full number of steps, by the name of the function that builds the part.
STEPS = dict(distributor=.74, alternator=.72, clutch=.68, air_cleaner=.7, air_box_lid=.72, oil_filter=.84, crank_pulley=.74, water_pump=.8, vacuum_hose=.7,
             thermostat=.8, belt_tensioner=.8, spray_gun=.74, spray_wand=.74, grinder=.8, sander=.8, polisher=.8, fuel_pump=.76)
DETAIL = 1.0


def steps(n, least):
    return n if DETAIL >= 1 or n <= least else max(least, 2 * round(n * DETAIL / 2))


def lathe(prof, p0=(0, 0, 0), d=(0, 0, 1), segs=24, mat='steel_bare', closed=False, mats=None, wave=None, up=None, full=False):
    """Turn a profile [(r, h), ...] going up the outside; r = 0 closes at the axis. closed: the profile is a loop (a ring). full: all steps, whatever STEPS says, for outlines that everybody sees."""
    u, w, d = frame(d)
    if up is not None:
        u = unit(np.asarray(up, float) - d * np.dot(up, d)); w = np.cross(d, u)
    if wave is None and not full:
        segs = steps(segs, 14)
    p0 = np.asarray(p0, float)
    a = np.arange(segs) * 2 * np.pi / segs
    v, rows = [], []
    for i, (r, h) in enumerate(prof):
        if r < 1e-6:
            rows.append([len(v)]); v.append(p0 + d * h)
        else:
            rows.append(list(range(len(v), len(v) + segs)))
            rr = r if wave is None else wave(i, r, a)
            v += list(p0 + d * h + np.outer(np.cos(a) * rr, u) + np.outer(np.sin(a) * rr, w))
    fs = []
    N = len(prof)
    for i in range(N if closed else N - 1):
        A, B = rows[i], rows[(i + 1) % N]
        mm = mat if mats is None else (mats[i] or mat)
        for j in range(segs):
            k = (j + 1) % segs
            if len(A) == 1 and len(B) == 1:
                break
            f = [A[0], B[k], B[j]] if len(A) == 1 else [A[j], A[k], B[0]] if len(B) == 1 else [A[j], A[k], B[k], B[j]]
            fs.append((f, mm))
    return polys(v, fs, mat)


def offset_poly(pts, c):
    """Move every side of a counterclockwise outline inward by c."""
    p = np.asarray(pts, float)
    a, b = p - np.roll(p, 1, 0), np.roll(p, -1, 0) - p
    a /= np.maximum(np.linalg.norm(a, axis=1, keepdims=True), 1e-9); b /= np.maximum(np.linalg.norm(b, axis=1, keepdims=True), 1e-9)
    na, nb = np.stack([-a[:, 1], a[:, 0]], 1), np.stack([-b[:, 1], b[:, 0]], 1)
    n = na + nb
    n /= np.maximum((n * na).sum(1, keepdims=True), 0.35)
    return p + n * c


def ccw(pts):
    p = np.asarray(pts, float)
    x, y = p[:, 0], p[:, 1]
    return p if np.sum(x * np.roll(y, -1) - y * np.roll(x, -1)) > 0 else p[::-1]


def round_poly(pts, r, n=4):
    """Fillet the corners of an outline. r: one radius or one per corner."""
    p = np.asarray(pts, float)
    r = np.broadcast_to(r, (len(p),))
    out = []
    for i in range(len(p)):
        a, b, c = p[i - 1], p[i], p[(i + 1) % len(p)]
        d1, d2 = unit(a - b), unit(c - b)
        ang = np.arccos(np.clip(d1 @ d2, -1, 1))
        if r[i] < 1e-6 or ang > np.pi - 1e-3:
            out.append(b); continue
        t = min(r[i] / np.tan(ang / 2), np.linalg.norm(a - b) * .499, np.linalg.norm(c - b) * .499)
        rr = t * np.tan(ang / 2)
        cc = b + unit(d1 + d2) * rr / np.sin(ang / 2)
        s, e = b + d1 * t - cc, b + d2 * t - cc
        a0 = np.arctan2(s[1], s[0]); da = np.arctan2(e[1], e[0]) - a0
        da = (da + np.pi) % (2 * np.pi) - np.pi
        k = max(1, int(np.ceil(n * abs(da) / (np.pi / 2))))
        for j in range(k + 1):
            q = a0 + da * j / k
            out.append(cc + rr * np.array([np.cos(q), np.sin(q)]))
    return np.array(out)


def rect(x0, y0, x1, y1, r=0, n=4):
    p = [[x0, y0], [x1, y0], [x1, y1], [x0, y1]]
    return round_poly(p, r, n) if r else np.array(p, float)


def circle(c, r, n=24, a0=0):
    a = np.radians(a0) + np.arange(n) * 2 * np.pi / n
    return np.stack([c[0] + r * np.cos(a), c[1] + r * np.sin(a)], 1)


def hull(*circles, n=20):
    """Belt around circles: the outline of a flange with ears."""
    pts = np.concatenate([circle(c, r, n) for c, r in circles])
    pts = pts[np.lexsort((pts[:, 1], pts[:, 0]))]

    def half(ps):
        h = []
        for q in ps:
            while len(h) > 1 and (h[-1][0] - h[-2][0]) * (q[1] - h[-2][1]) - (h[-1][1] - h[-2][1]) * (q[0] - h[-2][0]) <= 1e-6:
                h.pop()
            h.append(q)
        return h
    a, b = half(pts), half(pts[::-1])
    return np.array(a[:-1] + b[:-1])


def ears(c, r, pts, re, n=10, k=None):
    """Round flange with bolt ears, as a union outline sampled by angle."""
    a = np.arange(n * 12) * 2 * np.pi / (n * 12)
    d = np.stack([np.cos(a), np.sin(a)], 1)
    R = np.full(len(a), float(r))
    for p in pts:
        q = np.asarray(p, float) - c
        L = np.linalg.norm(q)
        hh = hull(((0, 0), r * .8), (q, re), n=48)
        for i in range(len(hh)):
            e0, e1 = hh[i - 1], hh[i]
            e = e1 - e0
            den = d[:, 0] * e[1] - d[:, 1] * e[0]
            with np.errstate(all='ignore'):
                s = (e0[0] * e[1] - e0[1] * e[0]) / den
                w = (e0[0] * d[:, 1] - e0[1] * d[:, 0]) / den
            ok = (s > 0) & (w >= -1e-9) & (w <= 1 + 1e-9)
            R[ok] = np.maximum(R[ok], s[ok])
    return np.asarray(c, float) + d * R[:, None]


def fill(loops):
    """Triangles between outlines and holes that use every point (counterclockwise, indices into the joined loops)."""
    P = np.concatenate(loops)
    es, o = [], 0
    for l in loops:
        n = len(l)
        es += [(o + i, o + (i + 1) % n) for i in range(n)]
        o += n
    vs, _, fs, ov, _, _ = delaunay_2d_cdt([Vector(q) for q in P], es, [], 1, 1e-7)
    A = np.array([list(v) for v in vs])
    T = np.array([f for f in fs if len(f) == 3])
    c = A[T].mean(1)
    a, b = P[[e[0] for e in es]], P[[e[1] for e in es]]
    inside = np.zeros(len(c), bool)
    for p, q in zip(a, b):
        hit = (p[1] > c[:, 1]) != (q[1] > c[:, 1])
        with np.errstate(all='ignore'):
            x = (q[0] - p[0]) * (c[:, 1] - p[1]) / (q[1] - p[1]) + p[0]
        inside ^= hit & (c[:, 0] < x)
    T = T[inside]
    T = np.array([[ov[i][0] if ov[i] else -1 for i in t] for t in T])
    if (T < 0).any():
        print('   fill: outlines cross', len(P)); T = T[(T >= 0).all(1)]
    d1, d2 = P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]
    neg = d1[:, 0] * d2[:, 1] - d1[:, 1] * d2[:, 0] < 0
    T[neg] = T[neg][:, ::-1]
    return T


def dedupe(p, e=1e-3):
    p = np.asarray(p, float)
    return p[np.linalg.norm(p - np.roll(p, 1, 0), axis=1) > e]


def extrude(poly, axis, lo, hi, ch=0.5, holes=(), mat='steel_bare', side=None, top=None, bot=None, steps=1):
    """Flat part with a real edge break. ch: chamfer, one number or (low end, high end). steps > 1 rounds it."""
    c0, c1 = (ch, ch) if np.isscalar(ch) else ch
    u, v, t = AX[axis]
    flip = axis == 'y'
    side = side or mat
    loops = [(dedupe(ccw(poly)), 1)] + [(dedupe(ccw(h)), -1) for h in holes]
    rings_all, V, fs = [], [], []
    for pts, sg in loops:
        rings = []
        if c0:
            rings += [(c0 * (1 - np.sin(a)), lo + c0 * (1 - np.cos(a))) for a in np.linspace(0, np.pi / 2, steps + 1)] if steps > 1 else [(c0, lo), (0, lo + c0)]
        else:
            rings += [(0, lo)]
        if c1:
            rings += [(c1 * (1 - np.cos(a)), hi - c1 * (1 - np.sin(a))) for a in np.linspace(0, np.pi / 2, steps + 1)] if steps > 1 else [(0, hi - c1), (c1, hi)]
        else:
            rings += [(0, hi)]
        idx = []
        for off, h in rings:
            q = offset_poly(pts, off * sg) if off > 1e-9 else pts
            P = np.zeros((len(q), 3)); P[:, u], P[:, v], P[:, t] = q[:, 0], q[:, 1], h
            idx.append(np.arange(len(V), len(V) + len(q))); V += list(P)
        n = len(pts)
        for A, B in zip(idx[:-1], idx[1:]):
            for i in range(n):
                j = (i + 1) % n
                f = [A[i], A[j], B[j], B[i]]
                fs.append((f if (sg > 0) != flip else f[::-1], side))
        rings_all.append((idx[0], idx[-1]))
    V = np.array(V)
    for w, mm in ((0, bot or mat), (1, top or mat)):
        ls = [r[w] for r in rings_all]
        flat = np.concatenate(ls)
        for tr in fill([V[l][:, [u, v]] for l in ls]):
            f = [flat[i] for i in tr]
            if (w == 1) == flip:
                f = f[::-1]
            fs.append((f, mm))
    return polys(V, fs, mat)


def spline(pts, n=8, closed=False):
    """Catmull-Rom through points."""
    p = np.asarray(pts, float)
    n = n if DETAIL >= 1 else max(3, round(n * DETAIL))
    q = np.concatenate([p[-1:], p, p[:2]]) if closed else np.concatenate([2 * p[:1] - p[1:2], p, 2 * p[-1:] - p[-2:-1]])
    out = []
    for i in range(1, len(q) - 2):
        for t in np.arange(n) / n:
            a, b, c, d = q[i - 1:i + 3]
            out.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    if not closed:
        out.append(p[-1])
    return np.array(out)


def sweep(path, r, sides=8, mat='rubber', caps=True, section=None, closed=False, up=None, hollow=0.0):
    """Tube (or any section) along a path without twist. hollow: wall thickness, open ends show the bore."""
    P = np.asarray(path, float)
    n = len(P)
    T = np.roll(P, -1, 0) - np.roll(P, 1, 0) if closed else np.gradient(P, axis=0)
    T /= np.maximum(np.linalg.norm(T, axis=1, keepdims=True), 1e-9)
    r = np.broadcast_to(np.asarray(r, float), (n,))
    sides = steps(sides, 7) if section is None else sides
    sec = circle((0, 0), 1, sides) if section is None else ccw(section)
    u = frame(T[0])[0] if up is None else unit(np.asarray(up, float) - T[0] * np.dot(up, T[0]))
    U = []
    for i in range(n):
        u = unit(u - T[i] * (u @ T[i]))
        U.append(u)
    U = np.array(U)
    if closed:  # spread the leftover twist
        e = unit(U[-1] - T[0] * (U[-1] @ T[0]))
        a = np.arctan2(np.cross(e, U[0]) @ T[0], e @ U[0])
        for i in range(n):
            b = a * i / n
            U[i] = U[i] * np.cos(b) + np.cross(T[i], U[i]) * np.sin(b)
    W = np.cross(T, U)

    def ring(k, sgn=1):
        return [P[i] + (sec[:, :1] * U[i] + sec[:, 1:] * W[i]) * (r[i] - k if section is None else r[i]) for i in range(n)]
    V = np.concatenate(ring(0))
    m = len(sec)
    fs = []
    for i in range(n if closed else n - 1):
        k = (i + 1) % n
        for j in range(m):
            l = (j + 1) % m
            fs.append([i * m + j, i * m + l, k * m + l, k * m + j])
    if hollow:
        o = len(V)
        V = np.concatenate([V] + ring(hollow))
        for i in range(n - 1):
            for j in range(m):
                l = (j + 1) % m
                fs.append([o + i * m + l, o + i * m + j, o + (i + 1) * m + j, o + (i + 1) * m + l])
        for j in range(m):
            l = (j + 1) % m
            fs += [[l, j, o + j, o + l], [(n - 1) * m + j, (n - 1) * m + l, o + (n - 1) * m + l, o + (n - 1) * m + j]]
    elif caps and not closed:
        fs += [list(range(m))[::-1], list(range((n - 1) * m, n * m))]
    return polys(V, fs, mat)


def drill(p, d, r, depth, ch=0.5, out=30, mat='g_alloy', tip=True, segs=14):
    """Cutter for a hole: mouth at p, d points out of the metal, with a countersink and a drill-point bottom."""
    pr = [(0, -depth - (r * .55 if tip else 0)), (r, -depth), (r, -ch)] + ([(r + ch, 0), (r + ch, .02)] if ch else []) 
    pr += [(r + ch, out), (0, out)] if ch else [(r, out), (0, out)]
    return lathe(pr, p, d, segs, mat)


def spotface(p, d, r, up=25, mat='g_alloy', segs=16):
    return lathe([(0, 0), (r, 0), (r, up), (0, up)], p, d, segs, mat)


def slab(lo, hi, mat='alloy_machined'):
    """Plain block for milling a face flat."""
    lo, hi = np.minimum(lo, hi).astype(float), np.maximum(lo, hi).astype(float)
    return extrude(rect(lo[0], lo[1], hi[0], hi[1]), 'z', lo[2], hi[2], 0, mat=mat)


def shell(p, th, mat=None):
    """Give a pressed sheet its thickness (inward)."""
    ob = to_obj(p)
    s = ob.modifiers.new('s', 'SOLIDIFY'); s.thickness = th; s.offset = -1; s.use_even_offset = True; s.use_quality_normals = True
    me = evaluated(ob)
    q = from_mesh(me)
    bpy.data.meshes.remove(me); drop(ob)
    q.n = None
    return shade(q, 50)


def box_uv(p):
    """Even texel density from three sides, on each triangle's own dominant axis."""
    n = np.abs(p.fn())
    ax = n.argmax(1)
    v = p.v[p.t]
    s = np.array([TILE.get(m, 60) for m in MATS], float)[p.m][:, None]
    uv = np.empty((len(p.t), 3, 2))
    for k, (a, b) in enumerate(((1, 2), (0, 2), (0, 1))):
        i = ax == k
        uv[i, :, 0], uv[i, :, 1] = v[i][:, :, a], v[i][:, :, b]
    return uv / s[..., None]


def text(s, size, depth, mat):
    """Raised lettering lying in XY, facing +Z, centered."""
    cu = bpy.data.curves.new('t', 'FONT'); cu.body = s; cu.size = size; cu.extrude = depth; cu.resolution_u = 2; cu.align_x = 'CENTER'; cu.align_y = 'CENTER'
    ob = bpy.data.objects.new('t', cu); bpy.context.scene.collection.objects.link(ob)
    me = evaluated(ob)
    me.materials.clear(); me.materials.append(bmat(MI[mat]))
    p = from_mesh(me)
    p.m[:] = MI[mat]
    bpy.data.meshes.remove(me); bpy.data.objects.remove(ob); bpy.data.curves.remove(cu)
    p.n = None
    return shade(p)
