"""The country behind the town: fields between hedges, woods, three farms, a road that goes on. Only seen, never reached, but it follows the rules of
real land: a field ends at a hedge or a wall, a wood fills whole fields and stands where the plow does not go, a farm lies at a track among its trees.
  python native/art/town/farland.py     paints assets/town/textures/far_land.webp (one pixel a meter) and tells how much there is.
The same split of the land paints the map and sets the hedges, so both agree. build.py far puts the shapes into far.glb."""
import math, os, random
import numpy as np
from plan import *
from tk import *
from ground import noise
X0, Z0, W_, H_ = -1024., -960., 2048, 1088   # what the map shows, in meters; the shader (land.gdshader) knows the same four numbers
HERE = os.path.dirname(os.path.abspath(__file__)); PNG = os.path.normpath(os.path.join(HERE, '..', '..', 'assets', 'town', 'textures', 'far_land.webp'))
BOX = np.array([[-224., -253.], [224., 39.]])   # the town

# ---------- the ground ----------
def edge(q):
    """How far outside of the town, and the nearest point of its edge."""
    c = np.clip(q, *BOX); return np.linalg.norm(q - c, axis=1), c
def height(q):
    q = np.asarray(q, float).reshape(-1, 2); d, c = edge(q); hill = 42 * smooth((d - 60) / 700) * (.5 + 1.1 * noise(q, 260, 2)) + 10 * smooth(d / 160) * (noise(q, 90, 3) - .35); y = lattice(c) + np.maximum(hill, -1) - np.where(d <= 0, 1.6, .06)
    return -7 + (y + 7) * smooth((shore(q) - q[:, 1]) / (26 + 60 * smooth((np.abs(q[:, 0]) - 240) / 160)))
def shore(q):
    """z where the land goes under water."""
    side = smooth((np.abs(q[:, 0]) - 240) / 160); return 44 + side * (90 * noise(np.stack([q[:, 0], q[:, 0] * 0], 1), 210, 6) - 62)

# ---------- who owns what ----------
TURN = math.radians(14); C_, S_ = math.cos(TURN), math.sin(TURN); BIG = 1700.
def bend(p):
    """The old boundaries are not straight: they follow the ground."""
    return p + 170 * np.stack([noise(p, 460, 31) - .5, noise(p, 460, 32) - .5], 1)
def to_map(p): p = np.asarray(p, float).reshape(-1, 2); q = bend(p); return np.stack([q[:, 0] * C_ - q[:, 1] * S_, q[:, 0] * S_ + q[:, 1] * C_], 1)
def to_land(q):
    q = np.asarray(q, float).reshape(-1, 2); w = np.stack([q[:, 0] * C_ + q[:, 1] * S_, -q[:, 0] * S_ + q[:, 1] * C_], 1); p = w.copy()
    for _ in range(14): p = p - .8 * (bend(p) - w)
    return p
FIELDS, LINES = [], []   # [u0, v0, u1, v1] and [axis, where, from, to]
def split(r, b):
    w, h = b[2] - b[0], b[3] - b[1]
    if max(w, h) < 420 and w * h < r.lognormvariate(math.log(9500), .45) or min(w, h) < 52: FIELDS.append(tuple(b)); return
    k = r.uniform(.36, .64); a = 0 if w > h * r.uniform(.8, 1.25) else 1; m = b[a] + k * (b[a + 2] - b[a]); LINES.append((a, m, b[1 - a], b[3 - a])); one, two = list(b), list(b); one[a + 2] = m; two[a] = m; split(r, one); split(r, two)
split(random.Random(41), [-BIG, -BIG, BIG, BIG])
F_ = np.array(FIELDS)
KIND = {'pasture': (101, 109, 66), 'meadow': (116, 121, 74), 'cut': (146, 139, 92), 'stubble': (163, 145, 98), 'plow': (103, 87, 69), 'crop': (92, 111, 62), 'heath': (104, 97, 70), 'wood': (47, 58, 40)}
def kinds():
    m = to_map((F_[:, :2] + F_[:, 2:]) / 2); y = height(m); s = np.abs(height(m + (12, 0)) - height(m - (12, 0))) / 24 + np.abs(height(m + (0, 12)) - height(m - (0, 12))) / 24; d = edge(m)[0]; r = random.Random(7); o = []
    for yy, ss, dd in zip(y, s, d):
        if r.random() < .09 + .50 * float(smooth((yy - 38) / 26)) + .5 * float(smooth((ss - .22) / .2)) and dd > 45: o.append('wood'); continue
        o.append('heath' if yy > 44 and r.random() < .35 else r.choices(('pasture', 'meadow', 'cut', 'stubble', 'plow', 'crop'), (34, 18, 15, 13, 11, 9))[0])
    return o
KINDS = kinds(); WOOD = np.array([k == 'wood' for k in KINDS])
def field_at(p):
    """Number of the field for points in the land's own directions, and how far they are from its edge."""
    p = np.asarray(p, float).reshape(-1, 2); n = np.full(len(p), -1); g = 48.; box = {}
    for i, (a, b, c, d) in enumerate(FIELDS):
        for u in range(int(a // g), int(c // g) + 1):
            for v in range(int(b // g), int(d // g) + 1): box.setdefault((u, v), []).append(i)
    k = np.floor(p / g).astype(int); key = k[:, 0] * 10000 + k[:, 1]; o = np.argsort(key, kind='stable'); cut = np.flatnonzero(np.diff(key[o])) + 1
    for part in np.split(o, cut):
        for i in box.get(tuple(k[part[0]]), ()): a, b, c, d = FIELDS[i]; q = p[part]; m = (q[:, 0] >= a) & (q[:, 0] < c) & (q[:, 1] >= b) & (q[:, 1] < d); n[part[m]] = i
    f = F_[np.maximum(n, 0)]; return n, np.minimum(np.minimum(p[:, 0] - f[:, 0], f[:, 2] - p[:, 0]), np.minimum(p[:, 1] - f[:, 1], f[:, 3] - p[:, 1]))
def what(l):
    """What stands on a boundary: hedge, wall or only a wire."""
    r = random.Random(int(l[1] * 100) ^ int(l[2])); q = r.random(); return 'hedge' if q < .74 else 'wall' if q < .88 else 'wire'

FARMS = [(-392, -318, 24, '#D6D0C0', '#7C3B30'), (88, -462, -12, '#CFC8B6', '#5E6A66'), (452, -286, 70, '#DAD6CA', '#6E4438'), (-560, -96, -30, '#C9C2B2', '#74726C')]
ROADS_ = [([(-224, 17), (-300, 6), (-420, -34), (-560, -52), (-760, -40), (-1024, -70)], 7, (98, 97, 94)), ([(224, 17), (300, 2), (420, -46), (560, -70), (800, -52), (1024, -96)], 7, (98, 97, 94)), ([(224, -209), (420, -214), (700, -190), (1024, -230)], 3.6, (112, 104, 95)), ([(-224, -209), (-420, -216), (-700, -240), (-1024, -210)], 3.6, (112, 104, 95)), ([(100, -252), (104, -330), (86, -400), (92, -456)], 3.2, (142, 128, 104)), ([(-418, -34), (-436, -140), (-404, -240), (-396, -310)], 3.2, (142, 128, 104)), ([(436, -50), (468, -160), (446, -230), (450, -280)], 3.2, (142, 128, 104))]
def near_line(q, pts):
    best = np.full(len(q), 1e9)
    for a, b in zip(np.array(pts[:-1], float), np.array(pts[1:], float)): d = b - a; t = np.clip((q - a) @ d / (d @ d), 0, 1); best = np.minimum(best, np.linalg.norm(q - a - t[:, None] * d, axis=1))
    return best
def round_(pts, n=6):
    """A road without corners."""
    p = np.array(pts, float)
    for _ in range(3): p = np.concatenate([p[:1], np.stack([.75 * p[:-1] + .25 * p[1:], .25 * p[:-1] + .75 * p[1:]], 1).reshape(-1, 2), p[-1:]])
    return p
ROUTES = [(round_(a), w, c) for a, w, c in ROADS_]
def busy(q, m=5.0):
    """On a road, at a farm, in the water or in the town."""
    q = np.asarray(q, float).reshape(-1, 2); b = (edge(q)[0] < 9) | (height(q) < 1.6)
    for p, w, _ in ROUTES: b |= near_line(q, p) < w / 2 + m
    for f in FARMS: b |= np.linalg.norm(q - np.array(f[:2]), axis=1) < 19 + m
    return b

# ---------- the map ----------
def paint():
    from PIL import Image
    gx, gz = np.meshgrid(X0 + .5 + np.arange(W_), Z0 + .5 + np.arange(H_)); q = np.stack([gx.ravel(), gz.ravel()], 1); p = to_land(q); n, e = field_at(p); r = np.random.default_rng(3)
    base = np.array([KIND[k] for k in KINDS], float) * r.uniform(.90, 1.10, len(KINDS))[:, None] * r.uniform(.97, 1.03, (len(KINDS), 3)); col = base[n]; k = np.array(KINDS)[n]
    way = r.random(len(KINDS))[n] < .5; along = np.where(way, p[:, 0], p[:, 1]); row = np.array([dict(plow=.055, stubble=.05, cut=.04, crop=.045).get(a, 0) for a in KINDS])[n]; wide = r.uniform(7, 12, len(KINDS))[n]; col *= (1 + row * np.sin(along / wide * math.tau + 2 * noise(p, 90, 5)))[:, None]
    f1, f2, f3 = noise(p, 74, 7), noise(p, 21, 9), noise(p, 6, 10); col *= (.80 + .22 * f1 + .14 * f2 + .10 * f3)[:, None]
    dry = smooth((f1 - .55) / .3) * np.isin(k, ('pasture', 'meadow', 'heath')); col = col * (1 - .35 * dry[:, None]) + np.array([139, 128, 86.]) * .35 * dry[:, None]                     # thin grass on the humps
    wood = WOOD[n]; col = np.where(wood[:, None], np.array(KIND['wood']) * (.7 + .5 * f3)[:, None], col)
    head = smooth((5 - e) / 3) * np.where(wood, .3, .5); col = col * (1 - head[:, None]) + np.array([84, 88, 56.]) * (.8 + .4 * f3)[:, None] * head[:, None]                                 # the strip along the hedge that no machine reaches
    d, _ = edge(q); y = height(q); k_ = smooth((52 + 70 * (noise(q, 34, 12) - .5) + 26 * (f3 - .5) - d) / 30) * .92; g_ = smooth((noise(q, 26, 13) - .35) / .3)[:, None]; col = col * (1 - k_[:, None]) + (np.array([113, 104, 74]) * (1 - g_) + np.array([88, 92, 58]) * g_) * (.86 + .28 * f3)[:, None] * k_[:, None]               # at the town: its own rough grass
    for pts, w, c in ROUTES: m = near_line(q, pts); a = smooth((w / 2 + 2.2 - m) / 1.6) * .6; col = col * (1 - a[:, None]) + np.array([116, 110, 82.]) * a[:, None]; a = smooth((w / 2 - m) / .9 + .5); col = col * (1 - a[:, None]) + np.array(c, float) * (.92 + .16 * f3)[:, None] * a[:, None]
    for x, z, *_ in FARMS: m = np.linalg.norm((q - (x, z)) * (1, 1.15), axis=1) + 9 * (f2 - .5); a = smooth((20 - m) / 5) * .9; col = col * (1 - a[:, None]) + np.array([128, 117, 97.]) * (.85 + .3 * f3)[:, None] * a[:, None]
    rock = smooth((2.4 - y) / 3); col = col * (1 - rock[:, None]) + np.array([112, 106, 95]) * (.75 + .5 * f3)[:, None] * rock[:, None]
    Image.fromarray(np.clip(col, 0, 255).astype('uint8').reshape(H_, W_, 3)).save(PNG, quality=92, method=6); print('far_land.webp', os.path.getsize(PNG) // 1024, 'kB,', len(FIELDS), 'fields,', int(WOOD.sum()), 'woods')

# ---------- the shapes ----------
_ICO = None
def ball(n=0):
    """An icosahedron, n times finer."""
    t = (1 + 5 ** .5) / 2; V = unit(np.array([(-1, t, 0), (1, t, 0), (-1, -t, 0), (1, -t, 0), (0, -1, t), (0, 1, t), (0, -1, -t), (0, 1, -t), (t, 0, -1), (t, 0, 1), (-t, 0, -1), (-t, 0, 1)], float)); T = np.array([(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6), (7, 1, 8), (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)])
    for _ in range(n):
        L, M_, out = [tuple(v) for v in V], {}, []
        def mid(a, b):
            k = (min(a, b), max(a, b))
            if k not in M_: M_[k] = len(L); L.append(tuple(unit(np.array(L[a]) + np.array(L[b]))))
            return M_[k]
        for a, b, c in T: d, e, f = mid(a, b), mid(b, c), mid(c, a); out += [(a, d, f), (b, e, d), (c, f, e), (d, e, f)]
        V, T = np.array(L), np.array(out)
    return V, T
BALL = [ball(0), ball(1)]
class Heap:
    """Collects loose shapes as arrays: position, normal, color (0..1)."""
    def __init__(s): s.V, s.N, s.C, s.T, s.n = [], [], [], [], 0
    def add(s, V, N, C, T): s.V.append(V); s.N.append(N); s.C.append(np.broadcast_to(C, V.shape)); s.T.append(np.asarray(T) + s.n); s.n += len(V)
    def mesh(s):
        M = Mesh(); M.mat('plain'); M.add(np.concatenate(s.V), np.concatenate(s.T), unit(np.concatenate(s.N))); M.C[-1][:, :3] = np.concatenate(s.C); return M
LEE = unit(np.array([.75, 0, -.62]))
def crown(H, r, x, y, z, w, h, col, fine=0):
    """One crown: a lumpy ball, dark below, bright on top, pushed a little to the lee."""
    B, T = BALL[fine]; k = 1 + np.array([r.uniform(-.20, .20) for _ in B]); a = r.uniform(0, 6.3); c, s = math.cos(a), math.sin(a); V = B * k[:, None]; V = np.stack([V[:, 0] * c + V[:, 2] * s, V[:, 1], -V[:, 0] * s + V[:, 2] * c], 1); P_ = V * (w / 2, h / 2, w / 2) + LEE * (V[:, 1:2] * h * .10) + (x, y + h * .46, z); H.add(P_, unit(B + (0, .35, 0)), np.array(col)[None] / 255 * (.60 + .46 * (V[:, 1:2] * .5 + .5)), T)
def sheep(H, r, x, y, z):
    """Black face, black legs, the head mostly in the grass."""
    a = r.uniform(0, 6.3); f = np.array([math.cos(a), 0, math.sin(a)]); s = np.array([-f[2], 0, f[0]]); g = r.uniform(.88, 1.08); p = np.array([x, y, z]); B, T = BALL[0]; low = r.random() < .7
    def lump(c, l, w, h, col): V = p + g * (np.array(c)[0] * f + np.array([0, c[1], 0]) + B[:, :1] * l * f + B[:, 2:] * w * s + B[:, 1:2] * h * np.array([[0, 1, 0]])); H.add(V, unit(B[:, :1] * f + B[:, 2:] * s + B[:, 1:2] * np.array([[0, 1., 0]])), np.array(col)[None] / 255 * (.72 + .30 * (B[:, 1:2] * .5 + .5)), T)
    lump((0, .66), .54, .30, .33, (188, 180, 160)); lump((.66, .34 if low else .92), .17, .10, .12, (62, 57, 52))
    for u in (-.32, .30):
        for v in (-.15, .15): q = p + g * (u * f + v * s); V = np.stack([q + g * (np.cos(b) * .045 * f + np.sin(b) * .045 * s) + np.array([0, k, 0]) for k in (-.06, .48) for b in (0, 2.09, 4.19)]); H.add(V, unit(V - q + np.array([0, .01, 0])), np.array([[62, 57, 52]]) / 255, [(0, 3, 1), (1, 3, 4), (1, 4, 2), (2, 4, 5), (2, 5, 0), (0, 5, 3)])
def spruce(H, r, x, y, z, w, h, col):
    n = 6; a = np.arange(n) * math.tau / n + r.uniform(0, 1)
    for lo, hi, k in ((.08, .62, 1.0), (.40, 1.0, .66)): b = np.stack([np.cos(a) * w / 2 * k + x, np.full(n, y + h * lo), np.sin(a) * w / 2 * k + z], 1); V = np.concatenate([b, [[x + LEE[0] * h * .05, y + h * hi, z + LEE[2] * h * .05]]]); H.add(V, np.concatenate([np.stack([np.cos(a), np.full(n, .3), np.sin(a)], 1), [[0, 1, 0]]]), np.array(col)[None] / 255 * np.concatenate([np.full((n, 1), .72), [[1.05]]]), [(i, n, (i + 1) % n) for i in range(n)])
LEAF = [(74, 86, 50), (66, 80, 48), (84, 92, 52), (92, 90, 52), (60, 72, 46), (98, 88, 54)]
NEEDLE = [(46, 60, 44), (52, 66, 46), (42, 54, 42)]
def seen(q, m=0.0):
    """The part of the land that shows from the town's streets: not the far side of the first ridge."""
    return (np.abs(q[:, 0]) < 780) & (q[:, 1] > -700) & (edge(q)[0] > 14)
NEAR = 185.   # up to here from the town trees and hedges are the town's own plants with leaves, behind it they are lumps
REAL = {}
def real(k, x, y, z, turn, s): REAL.setdefault(k, []).append([round(x, 2), round(y, 2), round(z, 2), round(turn), round(s, 2)])
def tree(H, r, x, z, w, kind='leaf'):
    y = float(height([[x, z]])[0]) - .5; d = float(edge(np.array([[x, z]]))[0][0]); h = w * r.uniform(.95, 1.25)
    if d < NEAR: real('pine' if kind == 'spruce' or r.random() < .12 else r.choice(('tree', 'tree_b')), x, y + .2, z, r.uniform(0, 360), r.uniform(.8, 1.15) if kind == 'spruce' else h / 5.4); return
    if kind == 'spruce': spruce(H, r, x, y, z, w * .72, w * r.uniform(1.4, 1.9), r.choice(NEEDLE)); return
    c = r.choice(LEAF)
    if d > 340: crown(H, r, x, y, z, w, h, c); return
    a = r.uniform(0, 6.3)  # still close enough to have a shape: a trunk's crown in three parts, not one ball
    for k, (o, W, up) in enumerate(((.10, .72, .12), (.30, .60, 0), (.27, .52, .30))): b = a + k * 2.1 + r.uniform(-.4, .4); crown(H, r, x + math.cos(b) * w * o, y + h * up, z + math.sin(b) * w * o, w * W, h * W * 1.05, tuple(q * (.90 + .10 * k) for q in c))
def hedge(H, r, l):
    """Along one boundary: a low uneven body, gaps for gates, a tree now and then. Walls are thinner, gray and even."""
    a, m, v0, v1 = l; how = what(l)
    if how == 'wire': return
    t = np.arange(v0, v1 + 1, 7.0); p = np.stack([np.full(len(t), m), t], 1) if a == 0 else np.stack([t, np.full(len(t), m)], 1); q = to_map(p); ok = seen(q) & ~busy(q)
    if ok.sum() < 3: return
    n1 = field_at(p + ((3, 0) if a == 0 else (0, 3)))[0]; n0 = field_at(p - ((3, 0) if a == 0 else (0, 3)))[0]; ok &= ~(WOOD[n0] & WOOD[n1]) & (n0 >= 0) & (n1 >= 0); y = height(q); s = unit(np.gradient(q, axis=0)); s = np.stack([-s[:, 1], s[:, 0]], 1); wall = how == 'wall'; near = (edge(q)[0] < NEAR) & (not wall); col = np.array((138, 134, 124) if wall else r.choice([(70, 80, 46), (62, 74, 44), (78, 82, 50)])) / 255.; run = []
    def close():
        if len(run) >= 2:
            V, N, C = [], [], []
            for i in run:
                end = .45 if i in (run[0], run[-1]) and not wall else 1; w = .35 if wall else r.uniform(.9, 1.7) * end; h = r.uniform(1.0, 1.3) if wall else r.uniform(1.5, 3.4) * end; o = 0 if wall else r.gauss(0, .5); c = q[i] + s[i] * o
                for k, (u, up, nn) in enumerate(((-w, -.7, (-1, .1)), (-w * .8, h * .8, (-1, .7)), (0, h, (0, 1)), (w * .8, h * .8, (1, .7)), (w, -.7, (1, .1)))): V.append((c[0] + s[i][0] * u, y[i] + up, c[1] + s[i][1] * u)); N.append((s[i][0] * nn[0], nn[1], s[i][1] * nn[0])); C.append(col * (.62 if k in (0, 4) else 1.05 if k == 2 else .9) * r.uniform(.9, 1.1))
            T = [f for i in range(len(run) - 1) for k in range(4) for f in ((i * 5 + k, i * 5 + 5 + k, i * 5 + 6 + k), (i * 5 + k, i * 5 + 6 + k, i * 5 + 1 + k))]; V = np.array(V); T = np.array(T); nf = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]); flip = (nf * np.array(N)[T[:, 0]]).sum(1) < 0; T[flip] = T[flip][:, ::-1]; H.add(V, np.array(N), np.array(C), T)
        run.clear()
    for i in range(len(q)):
        if ok[i] and near[i] and i + 1 < len(q):
            close()
            if r.random() < .05: continue   # a gate
            for k in range(4):
                if r.random() < .08: continue
                e = (k + r.uniform(.2, .8)) / 4; x, z = q[i] + (q[i + 1] - q[i]) * e + s[i] * r.gauss(0, .35); real('thorn' if r.random() < .88 else 'bramble', x, float(y[i] + (y[i + 1] - y[i]) * e) - .15, z, r.uniform(-28, 28), r.uniform(1.05, 1.75))
        elif ok[i] and r.random() > .035: run.append(i)
        else: close()
    close()
    if wall: return
    k = r.uniform(4, 60) / 7
    while k < len(q):
        i = int(k); k += r.choice((r.uniform(1.0, 2.2), r.uniform(5, 14), r.uniform(5, 14)))  # in twos and threes, then none for a while
        if ok[i]: x, z = q[i] + s[i] * r.gauss(0, .6); tree(H, r, x, z, r.uniform(5, 9.5))
def woods(H, r):
    """Trees stand closest at the rim, and only the rim and the crowns show."""
    for (a, b, c, d), w, i in zip(FIELDS, WOOD, range(len(FIELDS))):
        if not w or not seen(to_map([((a + c) / 2, (b + d) / 2)]))[0]: continue
        fir = random.Random(i).random() < .3; far = float(edge(to_map([((a + c) / 2, (b + d) / 2)]))[0][0]); g = 8.5 if far < 200 else 11.5 if far < 420 else 14.5; big = g / 8.5; U, V = np.meshgrid(np.arange(a + 2.5, c - 1, g), np.arange(b + 2.5, d - 1, g)); p = np.stack([U.ravel(), V.ravel()], 1) + np.array([[r.uniform(-.3, .3) * g, r.uniform(-.3, .3) * g] for _ in range(U.size)]); q = to_map(p); ok = seen(q) & ~busy(q, 3)
        for (x, z), k, (u, v) in zip(q, ok, p):
            if not k or r.random() < .06: continue
            rim = min(u - a, c - u, v - b, d - v) < 9; tree(H, r, x, z, r.uniform(7.5, 11.5) * (.82 if rim else 1) * big ** .8, 'spruce' if (r.random() < (.85 if fir else .08)) else 'leaf')
def loose(H, r):
    """Single old trees and thickets in the pastures, gorse on the heath, sheep where there is grass."""
    for i, ((a, b, c, d), k) in enumerate(zip(FIELDS, KINDS)):
        if k not in ('pasture', 'heath', 'meadow'): continue
        for _ in range(r.choice((0, 0, 1, 2)) if k != 'heath' else 9):
            q = to_map([(r.uniform(a + 8, c - 8), r.uniform(b + 8, d - 8))])
            if not seen(q)[0] or busy(q)[0]: continue
            x, z = q[0]
            if k == 'heath' and edge(q)[0][0] < NEAR: real('thorn', x, float(height(q)[0]) - .1, z, r.uniform(-28, 28), r.uniform(.6, 1.1))
            elif k == 'heath': crown(H, r, x, float(height(q)[0]) - .4, z, r.uniform(2.5, 5), r.uniform(1.4, 2.4), (82, 84, 48))
            else: tree(H, r, x, z, r.uniform(7, 11)); [tree(H, r, x + r.gauss(0, 7), z + r.gauss(0, 6), r.uniform(4, 7)) for _ in range(r.choice((0, 0, 2, 4)))]
        q0 = to_map([((a + c) / 2, (b + d) / 2)])
        if k == 'pasture' and r.random() < .28 and seen(q0)[0] and edge(q0)[0][0] < 420:
            for _ in range(r.randint(9, 22)):
                q = to_map([(np.clip(r.gauss((a + c) / 2, (c - a) * .2), a + 5, c - 5), np.clip(r.gauss((b + d) / 2, (d - b) * .2), b + 5, d - 5))])
                if not busy(q)[0] and edge(q)[0][0] > 34: sheep(H, r, q[0][0], float(height(q)[0]), q[0][1])
def house(M, x, z, ry, w, d, h, rise, wall, roof, sink=1.2):
    """Walls, a gable roof that stands over, a chimney for people, dark openings where doors and windows are."""
    y = float(height([[x, z]])[0]) - .2; W = np.array(srgb(wall)); R_ = np.array(srgb(roof))
    with M.at(x, y, z, ry):
        def q(a, b, c, e, col): M.quad(a, b, c, e); M.C[-1][:, :3] = col
        a, b = w / 2, d / 2
        for s in (1, -1): q((-a * s, -sink, b * s), (a * s, -sink, b * s), (a * s, h, b * s), (-a * s, h, b * s), W); M.poly([(a * s, -sink, b * s), (a * s, -sink, -b * s), (a * s, h, -b * s), (a * s, h + rise, 0), (a * s, h, b * s)]); M.C[-1][:, :3] = W * .97; o = .4; k = rise / b; q((-(a + o) * s, h - k * o, (b + o) * s), ((a + o) * s, h - k * o, (b + o) * s), ((a + o) * s, h + rise + .15, 0), (-(a + o) * s, h + rise + .15, 0), R_)
        for s in (1, -1): [q((u * s - .55, .9, b * s + s * .03), (u * s + .55, .9, b * s + s * .03), (u * s + .55, 2.3, b * s + s * .03), (u * s - .55, 2.3, b * s + s * .03), np.array([.17, .19, .20])) if s > 0 else q((u + .55, .9, -b - .03), (u - .55, .9, -b - .03), (u - .55, 2.3, -b - .03), (u + .55, 2.3, -b - .03), np.array([.17, .19, .20])) for u in np.arange(-a + 1.6, a - 1, 2.6)]
        return y
def farms(H, r):
    M = Mesh(); M.mat('plain')
    for x, z, ry, wall, roof in FARMS:
        c, s = math.cos(math.radians(ry)), math.sin(math.radians(ry)); at = lambda u, v: (x + u * c + v * s, z - u * s + v * c)
        house(M, *at(-9, 2), ry, 11, 7, 5.2, 3.0, wall, '#4E5458'); y = house(M, *at(9, -6), ry + 90, 17, 10, 4.6, 4.2, '#8C8576' if x < 0 else '#7C4034', roof); house(M, *at(3, 11), ry, 12, 5.5, 2.8, 1.7, '#9A9484', '#7E8486')
        u, v = at(17.5, -9); g = np.arange(12) * math.tau / 12; ring = lambda R, yy: np.stack([u + np.cos(g) * R, np.full(12, yy), v + np.sin(g) * R], 1); V = np.concatenate([ring(2.2, y - 1), ring(2.2, y + 10.5), ring(1.2, y + 12), [[u, y + 12.4, v]]]); N = np.concatenate([np.stack([np.cos(g), 0 * g, np.sin(g)], 1)] * 2 + [np.stack([np.cos(g) * .5, 0 * g + .8, np.sin(g) * .5], 1), [[0, 1, 0]]]); T = [f for k in (0, 12) for i in range(12) for f in ((k + i, k + 12 + i, k + 12 + (i + 1) % 12), (k + i, k + 12 + (i + 1) % 12, k + (i + 1) % 12))] + [(24 + i, 36, 24 + (i + 1) % 12) for i in range(12)]; M.add(V, T, N); M.C[-1][:, :3] = (.60, .62, .61)
        for _ in range(9):
            a = r.uniform(0, 6.3); q = (x + math.cos(a) * r.uniform(19, 26), z + math.sin(a) * r.uniform(18, 25))
            if min(float(near_line(np.array([q]), p)[0]) for p, w, _c in ROUTES) > 5: tree(H, r, *q, r.uniform(6, 10))
    return M
def railway(M):
    """The track goes on: a bank with its ballast, sleepers and rails until nobody can tell them apart, then only the bank."""
    base = lambda x: P['railway']['elevation'] + .20
    for sg in (1, -1):
        x = sg * np.concatenate([np.arange(209, 300, 6.), np.arange(300, 660, 12.)]); route = ROUTES[2 if sg > 0 else 3][0]; o = np.argsort(route[:, 0]); z = np.interp(x, route[o, 0], route[o, 1]); g = np.max([height(np.stack([x, z + k], 1)) for k in (-7, 0, 7)], 0) + .5
        for _ in range(30): g[1:-1] = (g[:-2] + 2 * g[1:-1] + g[2:]) / 4
        k = smooth((np.abs(x) - 225) / 90); y = base(x) * (1 - k) + g * k - .10 * (np.abs(x) < 220); d = unit(np.stack([np.gradient(x), np.gradient(z)], 1)); n = np.stack([-d[:, 1], d[:, 0]], 1)
        off = np.array([-13, -2.6, -1.9, 0, 1.9, 2.6, 13.]); dy = np.array([-7.2, -.55, -.22, -.16, -.22, -.55, -7.2]); k2 = smooth((np.abs(x) - 221) / 34); out_ = [np.sign(a) * (2.75 + 10.25 * k2) if abs(a) > 5 else np.full(len(x), a) for a in off]; G_ = np.stack([np.stack([x + n[:, 0] * a, y + b, z + n[:, 1] * a], 1) for a, b in zip(out_, dy)]); M.grid(G_, np.zeros((7, len(x), 2)))  # begins with the steep flanks of the bank in town
        col = np.array([[88, 92, 58], [104, 98, 76], [103, 97, 90], [92, 86, 79], [103, 97, 90], [104, 98, 76], [88, 92, 58]]) / 255.; c2 = np.repeat(col[:, None], len(x), 1); c2 = c2 * k2[None, :, None] + np.array([103, 97, 90]) / 255. * (1 - k2[None, :, None]); M.C[-1][:, :3] = c2.reshape(-1, 3)
        rr = random.Random(5 + sg)
        for i in range(2, len(x)):
            for s_ in (-1, 1):
                if not 226 < abs(x[i]) < 400 or rr.random() > .62: continue
                o_ = rr.uniform(5.5, 10); wide = 2.75 + 10.25 * k2[i]; X, Z_ = x[i] + n[i, 0] * o_ * s_, z[i] + n[i, 1] * o_ * s_; low = float(height([[X, Z_]])[0]); up = y[i] - .55 - 6.65 * (o_ - 2.6) / (wide - 2.6)
                real(rr.choice(('bramble', 'bramble', 'thorn')), X, max(low, up) - .15, Z_, rr.uniform(0, 360), rr.uniform(.7, 1.2))
        t = M.T[-1] - (M.n - len(M.V[-1])); V = M.V[-1]; f = np.cross(V[t[:, 1]] - V[t[:, 0]], V[t[:, 2]] - V[t[:, 0]])[:, 1]
        if f.mean() < 0: M.T[-1] = M.T[-1][:, ::-1]
        if M.N[-1][:, 1].mean() < 0: M.N[-1] = -M.N[-1]
        for i in range(len(x) - 1):
            if abs(x[i]) > 430: break
            if abs(x[i]) < 220: continue  # inside the bank in town
            a, b = np.array([x[i], y[i], z[i]]), np.array([x[i + 1], y[i + 1], z[i + 1]]); w = np.array([n[i, 0], 0, n[i, 1]]); L = np.linalg.norm(b - a)
            for s in (-.7175, .7175): M.beam(a + w * s - (0, .03, 0), b + w * s - (0, .03, 0), .07, .13, 0); M.C[-1][:, :3] = (.34, .27, .22)
            if abs(x[i]) < 330:
                for q in np.arange(0, L, .68 if abs(x[i]) < 270 else 1.36): c = a + (b - a) * q / L; M.beam(c - w * 1.3 - (0, .16, 0), c + w * 1.3 - (0, .16, 0), .24, .14, 0); M.C[-1][:, :3] = (.30, .26, .22)
def real_plants(out):
    """Trees and hedges near the town: the same meshes the town uses, joined in blocks of 140 m."""
    import plants as PL; o = dict(cell=140, shadow=0)
    for i, (k, (W, M)) in enumerate((('tree', PL.street_tree(31)), ('tree_b', PL.street_tree(38)), ('pine', PL.pine(20, 8.5, .30)))): out.append((f'far_{k}_wood', W, 'town_solid', dict(bake='farwood', inst=REAL[k], **o))); out.append((f'far_{k}_leaf', M, 'town_leaf', dict(bake='farcrown', inst=REAL[k], **o)))
    for k, M in (('thorn', PL.bush(('hedge_a', 'hedge_b', 'spray_b'), 1.05, 1.75, 14, 13, tint=(.66, .76, .58), lean=.42, size=1.15)), ('bramble', PL.bush(('bramble',), 1.1, 1.0, 8, 12, tint=(.86, .90, .84), size=.95))): out.append((f'far_{k}', M, 'town_leaf', dict(bake='farhedge', inst=REAL[k], **o)))
    print('real plants:', {k: len(v) for k, v in REAL.items()})
def build(out):
    """far.glb: the ground with the map on it, and what stands on it, in three pieces so that only what lies ahead is drawn."""
    xs = np.concatenate([[-2600, -1900, -1400, -1150], np.arange(-1000, -620, 40), np.arange(-600, 601, 16), np.arange(640, 1001, 40), [1150, 1400, 1900, 2600]]); zs = np.concatenate([[-2000, -1500, -1150], np.arange(-940, -620, 40), np.arange(-600, 153, 16)]); X, Z = np.meshgrid(xs, zs); q = np.stack([X.ravel(), Z.ravel()], 1); y = height(q); H = y.reshape(X.shape)
    N = unit(np.stack([-np.gradient(H, xs, axis=1), np.ones_like(H), -np.gradient(H, zs, axis=0)], 2)).reshape(-1, 3); w = len(xs); i = (np.arange(len(zs) - 1)[:, None] * w + np.arange(w - 1)[None]).ravel(); T = np.stack([i, i + w, i + w + 1, i, i + w + 1, i + 1], 1).reshape(-1, 3); c = q[T].mean(1); T = T[~((np.abs(c[:, 0]) < 212) & (c[:, 1] > -240))]; M = Mesh(); M.mat('plain'); M.add(np.stack([q[:, 0], y, q[:, 1]], 1), T, N); out.append(('land_beyond', M, 'town_land', dict(shadow=0)))
    r = random.Random(17); H = Heap(); REAL.clear(); [hedge(H, r, l) for l in LINES]; woods(H, r); loose(H, r); F = farms(H, r); railway(F); real_plants(out); M = H.mesh(); V, N_, U, D, C, T = M.arrays(); c = V[T].mean(1); side = np.where(c[:, 0] < -224, 0, np.where(c[:, 0] > 224, 2, 1))
    from blocks import Done, pick
    for k, n in enumerate(('west', 'north', 'east')): out.append((f'trees_{n}', Done(pick((V, N_, U, D, C, T), side == k)), 'town_far', dict(shadow=0)))
    out.append(('farms', F, 'town_far', dict(shadow=0))); print('far land:', len(T), 'triangles in trees and hedges')

if __name__ == '__main__': paint()
