"""Modeling kit for the garage: small functions that make beveled parts with real thickness, meter UVs and wear masks.
Blender axes: Z up, a prop's front faces +Y. Every primitive goes into a B (builder); B.done() makes one object of it.
UV1 = meters on the surface. UV 'mask' = (edge 0..1, 1 - openness), read by assets/materials/shaders/worn.gdshaderinc. 'Col' = paint, sRGB."""
import bpy, bmesh, math, json, os, random, sys
import numpy as np
from mathutils import Vector as V, Matrix as M, Euler, Quaternion, noise
from mathutils.bvhtree import BVHTree
from mathutils.geometry import tessellate_polygon
HERE = os.path.dirname(os.path.abspath(__file__)); NAT = os.path.normpath(HERE + '/../..'); OUT = NAT + '/assets/garage'
PI = math.pi; TAU = 2 * PI
def rad(*a): return tuple(math.radians(x) for x in a) if len(a) > 1 else math.radians(a[0])
def hexc(h): return tuple(int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)) if isinstance(h, str) else tuple(h)
def T(x=0, y=0, z=0): return M.Translation((x, y, z))
def R(x=0, y=0, z=0): return Euler(rad(x, y, z), 'XYZ').to_matrix().to_4x4()
def S(x, y=None, z=None): y = x if y is None else y; z = x if z is None else z; return M.Diagonal((x, y, z, 1))
def aim(d, up=(0, 0, 1)):  # matrix whose +Z looks along d
    return V(d).normalized().to_track_quat('Z', 'Y').to_matrix().to_4x4()
def fillet(pts, r, seg=4, closed=False):
    """Rounds the corners of a polyline."""
    pts = [V(p) for p in pts]; n = len(pts); out = []
    for i, p in enumerate(pts):
        if not closed and i in (0, n - 1): out.append(p); continue
        a, b = pts[i - 1] - p, pts[(i + 1) % n] - p; la, lb = a.length, b.length; a.normalize(); b.normalize(); ang = a.angle(b)
        if ang > PI - .02: out.append(p); continue
        t = min(r / math.tan(ang / 2), la * .49, lb * .49); q0, q1 = p + a * t, p + b * t
        for k in range(seg + 1): u = k / seg; out.append(q0 * (1 - u) ** 2 + p * 2 * u * (1 - u) + q1 * u ** 2)
    return out
def circle(r, n, a0=0): return [(r * math.cos(a0 + TAU * i / n), r * math.sin(a0 + TAU * i / n)) for i in range(n)]
def rrect(w, h, r, seg=3):
    r = min(r, w / 2 - 1e-5, h / 2 - 1e-5); out = []
    for cx, cy, a in ((w / 2 - r, h / 2 - r, 0), (-w / 2 + r, h / 2 - r, 90), (-w / 2 + r, -h / 2 + r, 180), (w / 2 - r, -h / 2 + r, 270)):
        for k in range(seg + 1): t = math.radians(a + 90 * k / seg); out.append((cx + r * math.cos(t), cy + r * math.sin(t)))
    return out
def ibeam(h, b, tf, tw): h /= 2; b /= 2; tw /= 2; return [(-b, -h), (b, -h), (b, -h + tf), (tw, -h + tf), (tw, h - tf), (b, h - tf), (b, h), (-b, h), (-b, h - tf), (-tw, h - tf), (-tw, -h + tf), (-b, -h + tf)]
def channel(h, b, t): h /= 2; return [(0, -h), (b, -h), (b, -h + t), (t, -h + t), (t, h - t), (b, h - t), (b, h), (0, h)]
def angle_(a, b, t): return [(0, 0), (a, 0), (a, t), (t, t), (t, b), (0, b)]
ATLAS = None
def atlas():
    global ATLAS
    if ATLAS is None: p = OUT + '/print_atlas.json'; ATLAS = json.load(open(p)) if os.path.exists(p) else {}
    return ATLAS

class B:
    def __init__(s, name, seed=None):
        s.name = name; s.v = []; s.f = []; s.fm = []; s.uv = []; s.wear = []; s.col = []; s.gr = []; s.mats = []; s.m = M.Identity(4); s.r = random.Random(seed if seed is not None else name)
        s.flat = []
    # -- bookkeeping
    def mat(s, n):
        if n not in s.mats: s.mats.append(n)
        return s.mats.index(n)
    class _At:
        def __init__(s, b, m): s.b, s.k = b, m
        def __enter__(s): s.o = s.b.m; s.b.m = s.o @ s.k; return s.b
        def __exit__(s, *a): s.b.m = s.o
    def at(s, *a): m = M.Identity(4); [m := m @ x for x in a]; return B._At(s, m)
    def raw(s, verts, faces, uvs, mat, col, wear=None, grime=0., m=None):
        """verts: vectors, faces: index lists, uvs/wear: one entry a corner, face by face"""
        m = s.m @ m if m is not None else s.m; o = len(s.v); mi = s.mat(mat); c = hexc(col) if col is not None else (1, 1, 1); flip = m.determinant() < 0
        s.v += [m @ V(p) for p in verts]; k = 0
        for f in faces:
            n = len(f); u = uvs[k:k + n]; w = wear[k:k + n] if wear else [0.] * n; f = [o + i for i in f]
            if flip: f, u, w = f[::-1], u[::-1], w[::-1]
            s.f.append(f); s.fm.append(mi); s.uv += u; s.wear += w; s.col += [c] * n; s.gr += [grime] * n; k += n
    def bm(s, bm, mat, col, m=None, wear=1., grime=0., bevf=(), grain=None, uvs=None):
        """Takes over a small bmesh. UV by box projection in its own space, long side along U, each piece with its own offset."""
        bm.verts.index_update(); vs = [v.co.copy() for v in bm.verts]
        if grain is None:
            lo = [min(v[i] for v in vs) for i in range(3)]; hi = [max(v[i] for v in vs) for i in range(3)]; ext = [hi[i] - lo[i] for i in range(3)]; grain = ext.index(max(ext))
        ou, ov = s.r.random() * 3, s.r.random() * 3; fs, us, ws = [], [], []; bevf = set(bevf)
        for f in bm.faces:
            fs.append([v.index for v in f.verts]); n = f.normal; a = max(range(3), key=lambda i: abs(n[i])); ax = [i for i in range(3) if i != a]
            if grain in ax and ax[0] != grain: ax.reverse()
            w = wear if f in bevf else 0.
            for v in f.verts: us.append((v.co[ax[0]] + ou, v.co[ax[1]] + ov)); ws.append(w)
        s.raw(vs, fs, uvs or us, mat, col, ws, grime, m); bm.free()
    # -- primitives
    def box(s, size, at=(0, 0, 0), mat='steel_painted', col=None, bev=.003, seg=1, rot=None, wear=1., grime=0., base=False, taper=None, m=None, shear=None):
        x, y, z = (d / 2 for d in size); bm = bmesh.new(); vs = []
        for k in range(8):
            t = taper if taper and k & 4 else (1, 1); p = V((x * (1 if k & 1 else -1) * t[0], y * (1 if k & 2 else -1) * t[1], z * (1 if k & 4 else -1)))
            if shear and k & 4: p += V((shear[0], shear[1], 0))
            vs.append(bm.verts.new(p))
        for f in ((0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5)): bm.faces.new([vs[i] for i in f])
        bv = []; bev = min(bev, min(size) * .32)
        if bev > 0: bv = bmesh.ops.bevel(bm, geom=list(bm.edges), offset=bev, segments=seg, profile=.5, affect='EDGES', clamp_overlap=True)['faces']
        bm.normal_update(); k = T(*at) @ (R(*rot) if rot else M.Identity(4)) @ (T(0, 0, z) if base else M.Identity(4))
        s.bm(bm, mat, col, (m @ k) if m is not None else k, wear, grime, bv)
    def poly(s, pts, depth, at=(0, 0, 0), mat='steel_painted', col=None, bev=.002, rot=None, holes=(), wear=1., grime=0., seg=1, center=True, m=None):
        """Outline in XY (counterclockwise), pushed out along Z."""
        k = T(*at) @ (R(*rot) if rot else M.Identity(4)); k = m @ k if m is not None else k; z0, z1 = (-depth / 2, depth / 2) if center else (0, depth); bm = bmesh.new()
        if not holes:
            a = [bm.verts.new((x, y, z0)) for x, y in pts]; b = [bm.verts.new((x, y, z1)) for x, y in pts]; n = len(pts); bm.faces.new(a[::-1]); bm.faces.new(b)
            for i in range(n): bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]))
        else:
            loops = [list(pts)] + [list(h)[::-1] for h in holes]; flat = [p for l in loops for p in l]
            a = [bm.verts.new((x, y, z0)) for x, y in flat]; b = [bm.verts.new((x, y, z1)) for x, y in flat]
            for t in tessellate_polygon([[V((x, y, 0)) for x, y in l] for l in loops]):
                p, q, r = (V(flat[i]).to_3d() for i in t); t = t if (q - p).cross(r - p).z > 0 else t[::-1]
                try: bm.faces.new([b[i] for i in t]); bm.faces.new([a[i] for i in t[::-1]])
                except ValueError: pass
            o = 0
            for l in loops:
                n = len(l)
                for i in range(n): bm.faces.new((a[o + i], a[o + (i + 1) % n], b[o + (i + 1) % n], b[o + i]))
                o += n
        bm.normal_update(); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bv = []
        if bev > 0:
            es = [e for e in bm.edges if len(e.link_faces) == 2 and e.calc_face_angle(0) > .6 and e.is_convex]
            if es: bv = bmesh.ops.bevel(bm, geom=es, offset=min(bev, depth * .3), segments=seg, profile=.5, affect='EDGES', clamp_overlap=True)['faces']
        bm.normal_update(); s.bm(bm, mat, col, k, wear, grime, bv, grain=None)
    def lathe(s, prof, at=(0, 0, 0), axis=(0, 0, 1), n=24, mat='steel_painted', col=None, bev=.002, wear=1., grime=0., a0=0., arc=TAU, m=None, cols=None):
        """prof: (radius, height) from bottom to top along the outside; corners sharper than 30 degrees get a chamfer. Turn it around Z, then aim Z at axis."""
        P = [V(p) for p in prof]; pts = [(P[0], 0)]
        for i in range(1, len(P) - 1):
            a, b = P[i - 1] - P[i], P[i + 1] - P[i]
            if bev > 0 and a.length > 1e-6 and b.length > 1e-6 and a.angle(b) < PI - .5:
                t = min(bev, a.length * .35, b.length * .35); cr = a.x * b.y - a.y * b.x; w = 1 if cr < 0 else 0
                pts.append((P[i] + a.normalized() * t, w)); pts.append((P[i] + b.normalized() * t, 0))
            else: pts.append((P[i], 0))
        pts.append((P[-1], 0)); full = arc > TAU - 1e-4; nn = n if full else n + 1; rm = max(p.x for p, _ in pts); vs, rings = [], []; loop = len(pts) > 3 and (pts[0][0] - pts[-1][0]).length < 1e-6
        for q, (p, _) in enumerate(pts):
            if loop and q == len(pts) - 1: rings.append(rings[0]); continue
            if p.x < 1e-6: rings.append([len(vs)]); vs.append(V((0, 0, p.y)))
            else: rings.append(list(range(len(vs), len(vs) + nn))); vs += [V((p.x * math.cos(a0 + arc * i / n), p.x * math.sin(a0 + arc * i / n), p.y)) for i in range(nn)]
        fs, us, ws = [], [], []; ou, ov = s.r.random() * 3, s.r.random() * 3; L = 0.; cc = []
        for j in range(len(pts) - 1):
            p, q = pts[j][0], pts[j + 1][0]; d = (q - p).length
            if d < 1e-7: continue
            w = wear * pts[j][1]; A, C = rings[j], rings[j + 1]; cap = abs(q.y - p.y) < abs(q.x - p.x) * .4
            for i in range(n):
                i2 = (i + 1) % nn if full else i + 1; k = [A[i % len(A)], A[i2 % len(A)], C[i2 % len(C)], C[i % len(C)]]
                uu = [(rm * arc * i / n, L), (rm * arc * (i + 1) / n, L), (rm * arc * (i + 1) / n, L + d), (rm * arc * i / n, L + d)]
                if len(A) == 1: k.pop(1); uu.pop(1)
                elif len(C) == 1: k.pop(2); uu.pop(2)
                if len(k) < 3: continue
                if cap: uu = [(vs[h].x, vs[h].y) for h in k]
                fs.append(k); us += [(a + ou, b + ov) for a, b in uu]; ws += [w] * len(k)
            L += d
        k = T(*at) @ aim(axis); s.raw(vs, fs, us, mat, col, ws, grime, m @ k if m is not None else k)
    def cyl(s, r, h, at=(0, 0, 0), axis=(0, 0, 1), mat='steel_painted', col=None, n=20, bev=.002, r2=None, hole=0., base=False, **k):
        r2 = r if r2 is None else r2; z0 = 0 if base else -h / 2
        p = [(hole, z0), (r, z0), (r2, z0 + h), (hole, z0 + h)] + ([(hole, z0)] if hole else []); s.lathe(p, at, axis, n, mat, col, bev, **k)
    def ball(s, r, at=(0, 0, 0), mat='plastic', col=None, n=14, sq=1., axis=(0, 0, 1), half=False, **k):
        h = max(4, n // 2); a0 = 0 if half else -PI / 2; s.lathe([(0 if (not half or i) and i in (0, h) and not (half and i == 0) else r * math.cos(a0 + (PI / 2 - a0) * i / h), r * sq * math.sin(a0 + (PI / 2 - a0) * i / h)) for i in range(h + 1)], at, axis, n, mat, col, 0, **k)
    def torus(s, R_, r, at=(0, 0, 0), axis=(0, 0, 1), mat='rubber', col=None, n=24, k=8, m=None, **kw):
        s.lathe([(R_ + r * math.cos(TAU * i / k - PI / 2 * 0), r * math.sin(TAU * i / k)) for i in range(k + 1)], at, axis, n, mat, col, 0, m=m, **kw)
    def tube(s, pts, r, mat='steel_painted', col=None, n=8, closed=False, r_end=None, caps=True, wear=0., grime=0., m=None, prof=None):
        """Round bar or hose along a path. prof: any closed outline instead of a circle."""
        P = [V(p) for p in pts]; P = [p for i, p in enumerate(P) if i == 0 or (p - P[i - 1]).length > 1e-6]; c = len(P)
        tan = []
        for i in range(c):
            a = P[(i + 1) % c] if closed or i < c - 1 else P[i]; b = P[i - 1] if closed or i > 0 else P[i]; tan.append((a - b).normalized())
        up = V((0, 0, 1)) if abs(tan[0].z) < .9 else V((0, 1, 0)); nrm = (up - tan[0] * up.dot(tan[0])).normalized(); vs = []; L = [0.]; prof = prof or circle(1, n); n = len(prof)
        for i in range(c):
            if i: q = tan[i - 1].rotation_difference(tan[i]); nrm = (q @ nrm); nrm = (nrm - tan[i] * nrm.dot(tan[i])).normalized(); L.append(L[-1] + (P[i] - P[i - 1]).length)
            bi = tan[i].cross(nrm); rr = r if r_end is None else r + (r_end - r) * i / max(1, c - 1); vs += [P[i] + nrm * x * rr + bi * y * rr for x, y in prof]
        fs, us, ws = [], [], []; ou = s.r.random() * 3
        for i in range(c if closed else c - 1):
            j = (i + 1) % c; lj = L[j] if j else L[-1] + (P[0] - P[-1]).length
            for a in range(n):
                b = (a + 1) % n; fs.append([i * n + a, i * n + b, j * n + b, j * n + a]); w = TAU * r / n; us += [(L[i] + ou, a * w), (L[i] + ou, (a + 1) * w), (lj + ou, (a + 1) * w), (lj + ou, a * w)]; ws += [wear] * 4
        if caps and not closed:
            for ring, rev in ((range(n), True), (range((c - 1) * n, c * n), False)):
                k = list(ring); k = k[::-1] if rev else k; fs.append(k); us += [(vs[h].x, vs[h].y) for h in k]; ws += [wear] * n
        s.raw(vs, fs, us, mat, col, ws, grime, m)
    def sheet(s, fn, nu, nv, mat, col=None, thick=0., uvs=None, wear_edge=0., grime=0., m=None, wearf=None, soft=0, floor=None):
        """A surface from fn(u, v) with u, v in 0..1. With a thickness it gets a back and edges."""
        g = [[V(fn(i / nu, j / nv)) for i in range(nu + 1)] for j in range(nv + 1)]
        for _ in range(soft):   # cloth: rounds the corners where one fold rule meets the next
            h = [[p.copy() for p in r] for r in g]
            for j in range(nv + 1):
                for i in range(nu + 1):
                    q = [h[j][k] for k in (i - 1, i + 1) if 0 <= k <= nu] if j in (0, nv) else ([h[k][i] for k in (j - 1, j + 1)] if i in (0, nu) else [h[j][i - 1], h[j][i + 1], h[j - 1][i], h[j + 1][i]]); p = sum(q, V()) / len(q); g[j][i] = h[j][i].lerp(p, .6)
                    if floor is not None and g[j][i].z < floor: g[j][i].z = floor
        lu = [0.]; lv = [0.]; jm, im = nv // 2, nu // 2
        for i in range(nu): lu.append(lu[-1] + (g[jm][i + 1] - g[jm][i]).length)
        for j in range(nv): lv.append(lv[-1] + (g[j + 1][im] - g[j][im]).length)
        ou, ov = (s.r.random() * 3, s.r.random() * 3) if uvs is None else (0, 0); uv = uvs or (lambda i, j: (lu[i] + ou, lv[j] + ov)); W = nu + 1; vs = [p for r in g for p in r]; fs, us, ws = [], [], []
        def we(i, j): return wearf(i / nu, j / nv) if wearf else (wear_edge if i in (0, nu) or j in (0, nv) else 0.)
        for j in range(nv):
            for i in range(nu):
                q = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]; fs.append([b * W + a for a, b in q]); us += [uv(a, b) for a, b in q]; ws += [we(a, b) for a, b in q]
        if thick:
            nr = [V() for _ in vs]
            for f in fs: k = (vs[f[1]] - vs[f[0]]).cross(vs[f[3]] - vs[f[0]]); [nr.__setitem__(h, nr[h] + k) for h in f]
            o = len(vs); vs += [p - n.normalized() * thick for p, n in zip(vs, nr)]
            for h in range(len(fs)): fs.append([i + o for i in fs[h]][::-1]); us += us[h * 4:h * 4 + 4][::-1]; ws += ws[h * 4:h * 4 + 4][::-1]
            rim = [i for i in range(W)] + [j * W + nu for j in range(1, nv + 1)] + [nv * W + i for i in range(nu - 1, -1, -1)] + [j * W for j in range(nv - 1, 0, -1)]
            for a, b in zip(rim, rim[1:] + rim[:1]): fs.append([a, a + o, b + o, b]); us += [(0, 0), (0, thick), (.05, thick), (.05, 0)]; ws += [max(wear_edge, .3)] * 4
        s.raw(vs, fs, us, mat, col, ws, grime, m)
    def quad(s, w, h, at=(0, 0, 0), rot=None, mat='print', col=None, uv=None, m=None, nu=1, nv=1, bend=0., grime=0.):
        """A flat sheet in XZ that looks along +Y; uv = (u0, v0, u1, v1)."""
        u0, v0, u1, v1 = uv or (0, 0, w, h); k = T(*at) @ (R(*rot) if rot else M.Identity(4)); k = m @ k if m is not None else k; vs, fs, us = [], [], []
        for j in range(nv + 1):
            for i in range(nu + 1): a, b = i / nu, j / nv; vs.append((w * (.5 - a), bend * (math.sin(a * PI) * .3 + (1 - b) ** 2 * .7), h * (b - .5)))
        for j in range(nv):
            for i in range(nu):
                q = [(i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j)][::-1]; fs.append([b * (nu + 1) + a for a, b in q]); us += [(u0 + (u1 - u0) * a / nu, v0 + (v1 - v0) * b / nv) for a, b in q]
        s.raw(vs, fs, us, mat, col, None, grime, k)
    def pr(s, name, w=None, h=None, at=(0, 0, 0), rot=None, m=None, bend=0., nu=1, nv=1, grime=0., col=None):
        """A printed thing from the atlas; give one side, the other follows."""
        a = atlas().get(name)
        if not a: print('ATLAS MISSING', name); return
        x, y, pw, ph, W, H = a
        if h is None: h = w * ph / pw
        if w is None: w = h * pw / ph
        s.quad(w, h, at, rot, 'print', col, (x / W, 1 - (y + ph) / H, (x + pw) / W, 1 - y / H), m, nu, nv, bend, grime)
    def bolt(s, at, axis=(0, 0, 1), size=.013, mat='steel_bare', col=None, washer=True, nut=False, m=None):
        r = size / 2 / math.cos(PI / 6); h = size * .62
        k = T(*at) @ aim(axis); k = m @ k if m is not None else k
        if washer: s.cyl(size * .95, size * .14, (0, 0, 0), n=12, mat=mat, col=col, bev=0, base=True, m=k)
        s.lathe([(0, 0), (r, 0), (r, h * .8), (r * .8, h), (0, h)], (0, 0, size * .13), n=6, mat=mat, col=col, bev=0, a0=s.r.random(), m=k)
        if nut: s.cyl(size * .32, size * .5, (0, 0, h), n=8, mat=mat, col=col, bev=.0005, base=True, m=k)
    def screw(s, at, axis=(0, 1, 0), r=.004, mat='steel_bare', m=None):
        k = T(*at) @ aim(axis); k = m @ k if m is not None else k; s.lathe([(r, 0), (r * .9, r * .35), (r * .5, r * .6), (0, r * .65)], n=8, mat=mat, bev=0, m=k)
    def add(s, o, m=None):
        m = s.m @ m if m is not None else s.m; k = len(s.v); flip = m.determinant() < 0; s.v += [m @ p for p in o.v]; mm = [s.mat(n) for n in o.mats]; c = 0
        for f, fm in zip(o.f, o.fm):
            n = len(f); sl = slice(c, c + n); f = [i + k for i in f]; st = -1 if flip else 1; s.f.append(f[::st]); s.fm.append(mm[fm])
            for a, b in ((s.uv, o.uv), (s.wear, o.wear), (s.col, o.col), (s.gr, o.gr)): a.extend(b[sl][::st])
            c += n
        return s
    # -- finish
    def done(s, at=(0, 0, 0), rot=None, parent=None, name=None, ao=True, ground=None, dist=.35, rays=20, smooth=38, origin=(0, 0, 0), keep=(), occ=None, uv2=None, ao_min=0.):
        """Makes the object. origin: the point in builder space that becomes the pivot. keep: other builders that shade this one. occ: ready BVH."""
        name = name or s.name; me = bpy.data.meshes.new(name); o = V(origin); co = np.array([(p - o)[:] for p in s.v], np.float32); me.from_pydata([tuple(c) for c in co], [], s.f); nl = len(me.loops)
        if nl != len(s.uv): print('LOOPS DIFFER', name, nl, len(s.uv))
        me.polygons.foreach_set('material_index', np.array(s.fm, np.int32)); u = me.uv_layers.new(name='UVMap'); u.data.foreach_set('uv', np.array(s.uv, np.float32).ravel())
        open_ = np.ones(len(co), np.float32)
        if ao and len(co):
            tree = occ or BVHTree.FromPolygons([tuple(p) for p in s.v] + [tuple(p) for k in keep for p in k.v], [list(f) for f in s.f] + [[i + sum(len(q.v) for q in keep[:n]) + len(s.v) for i in f] for n, k in enumerate(keep) for f in k.f]); me.calc_normals_split() if hasattr(me, 'calc_normals_split') else None
            nr = np.zeros(len(co) * 3, np.float32); me.vertices.foreach_get('normal', nr); nr = nr.reshape(-1, 3); rnd = np.random.default_rng(3); dirs = rnd.standard_normal((rays, 3)); dirs /= np.linalg.norm(dirs, axis=1)[:, None]
            cache = {}
            for i, p in enumerate(s.v):
                n = V(nr[i]); key = (round(p.x, 3), round(p.y, 3), round(p.z, 3), round(n.x, 1), round(n.y, 1), round(n.z, 1))
                if key in cache: open_[i] = cache[key]; continue
                if n.length < .1: continue
                hit = 0.; st = p + n * .004; back = 0
                for d in dirs:
                    d = V(d) + n * 1.05; d.normalize(); _, hn, _, h = tree.ray_cast(st, d, dist)
                    if h is not None and hn.dot(d) > 0: back += 1; h = None   # started inside another piece: no information
                    if ground is not None and d.z < -1e-3: g = (ground - st.z) / d.z; h = g if (h is None and g < dist) or (h is not None and g < h) else h
                    if h is not None: hit += 1 - (h / dist) ** 1.0 * .85
                open_[i] = cache[key] = 1 - hit / max(1, rays - back) if back < rays * .5 else .72
            if ao_min: open_ = np.maximum(open_, ao_min)   # loose cloth: rays that catch a fold would leave dark diamonds
        lv = np.zeros(nl, np.int32); me.loops.foreach_get('vertex_index', lv); op = open_[lv] * (1 - np.array(s.gr, np.float32)); k = me.uv_layers.new(name='mask')
        k.data.foreach_set('uv', np.stack([np.array(s.wear, np.float32), 1 - op], -1).ravel() if uv2 is None else np.array([uv2(s.v[i]) for i in lv], np.float32).ravel())
        c = me.color_attributes.new('Col', 'FLOAT_COLOR', 'CORNER'); cc = np.ones((nl, 4), np.float32); cc[:, :3] = np.array(s.col, np.float32).reshape(-1, 3); c.data.foreach_set('color', cc.ravel()); me.color_attributes.active_color = c; me.color_attributes.render_color_index = 0
        for n in s.mats: me.materials.append(material(n))
        me.polygons.foreach_set('use_smooth', np.ones(len(me.polygons), bool)); me.update(); me.validate()
        me.set_sharp_from_angle(angle=math.radians(smooth)); ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob); ob.location = at
        if rot: ob.rotation_euler = rad(*rot)
        if parent: ob.parent = parent
        w = ob.modifiers.new('wn', 'WEIGHTED_NORMAL'); w.keep_sharp = True; w.weight = 60
        dg = bpy.context.evaluated_depsgraph_get(); m2 = bpy.data.meshes.new_from_object(ob.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg); ob.modifiers.clear(); ob.data = m2; m2.name = name; bpy.data.meshes.remove(me)
        return ob

PREVIEW = {'steel_painted': (.8, .8, .8, .45, 0), 'steel_bare': (.55, .54, .52, .35, 1), 'rubber': (.03, .03, .03, .8, 0), 'cast_iron': (.25, .24, .23, .6, .6), 'chrome': (.8, .8, .8, .1, 1), 'steel_dark': (.2, .2, .2, .4, .8), 'steel_galv': (.6, .62, .63, .45, 1),
    'wood_ply': (.45, .32, .19, .7, 0), 'wood_bench': (.22, .12, .07, .6, 0), 'wood_planks': (.2, .17, .14, .8, 0), 'cardboard': (.4, .28, .15, .9, 0), 'alloy_cast': (.6, .6, .6, .5, .8), 'glass_jar': (.8, .9, .9, .1, 0), 'pegboard': (.5, .4, .25, .7, 0), 'steel_rust': (.25, .1, .04, .9, 0)}
def material(n):
    m = bpy.data.materials.get(n)
    if m: return m
    m = bpy.data.materials.new(n); m.use_nodes = True; nt = m.node_tree; p = next(x for x in nt.nodes if x.type == 'BSDF_PRINCIPLED'); a = PREVIEW.get(n, (.8, .8, .8, .6, 0))
    c = nt.nodes.new('ShaderNodeVertexColor'); c.layer_name = 'Col'; g = nt.nodes.new('ShaderNodeGamma'); g.inputs[1].default_value = 2.2; x = nt.nodes.new('ShaderNodeMix'); x.data_type = 'RGBA'; x.blend_type = 'MULTIPLY'; x.inputs[0].default_value = 1
    nt.links.new(c.outputs[0], g.inputs[0]); nt.links.new(g.outputs[0], x.inputs[6]); x.inputs[7].default_value = (*a[:3], 1); nt.links.new(x.outputs[2], p.inputs['Base Color']); p.inputs['Roughness'].default_value = a[3]; p.inputs['Metallic'].default_value = a[4]
    return m
def empty(name, at=(0, 0, 0), rot=None, parent=None):
    o = bpy.data.objects.new(name, None); o.empty_display_size = .1; o.location = at; bpy.context.scene.collection.objects.link(o)
    if rot: o.rotation_euler = rad(*rot)
    if parent: o.parent = parent
    return o
def link(o, name, at=None, rot=None, parent=None):
    """Another object with the same mesh; Godot draws all of them in one call."""
    n = bpy.data.objects.new(name, o.data); bpy.context.scene.collection.objects.link(n); n.location = at or o.location
    if rot: n.rotation_euler = rad(*rot)
    if parent: n.parent = parent
    return n
def save(name):
    d = HERE + '/blend'; os.makedirs(d, exist_ok=True); bpy.ops.wm.save_as_mainfile(filepath=f'{d}/{name}.blend', compress=True)
_cn = [0]
def col(size, at=(0, 0, 0), parent=None, rot=None, name=None, base=True):
    """A box that only collides. at = bottom center."""
    _cn[0] += 1; x, y, z = (d / 2 for d in size); me = bpy.data.meshes.new('c'); zz = z if base else 0
    me.from_pydata([(x * a, y * b, z * c + zz) for c in (-1, 1) for b in (-1, 1) for a in (-1, 1)], [], [(0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5)])
    o = bpy.data.objects.new(f'col_{name or (parent.name if parent else "x")}_{_cn[0]}', me); o.location = at; bpy.context.scene.collection.objects.link(o); o.display_type = 'WIRE'; o.hide_render = True
    if rot: o.rotation_euler = rad(*rot)
    if parent: o.parent = parent
    return o
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True); _cn[0] = 0
def tris(obs): return sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in obs if o.type == 'MESH' and not o.name.startswith(('col_', 'occ_')))
def export(root, path):
    """Writes the object and everything below it as one .glb with the pivot at the origin."""
    bpy.ops.object.select_all(action='DESELECT'); all_ = [root] + list(root.children_recursive); keep = root.matrix_world.copy()
    root.matrix_world = M.Identity(4)
    for o in all_: o.select_set(True)
    bpy.context.view_layer.objects.active = root; os.makedirs(os.path.dirname(path), exist_ok=True)
    bpy.ops.export_scene.gltf(filepath=path, export_format='GLB', use_selection=True, export_apply=False, export_yup=True, export_texcoords=True, export_normals=True, export_tangents=False, export_materials='EXPORT',
        export_vertex_color='ACTIVE', export_all_vertex_colors=True, export_active_vertex_color_when_no_material=True, export_animations=False, export_lights=False, export_cameras=False, export_skins=False, export_morph=False)
    root.matrix_world = keep; t = tris(all_); print(f'EXPORT {os.path.basename(path)} tris={t} mats={len(set(s.material.name for o in all_ if o.type == "MESH" for s in o.material_slots if s.material))}'); return t
