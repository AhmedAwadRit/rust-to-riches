"""Where the town meets the water: quays, seawall, beach, rocks, breakwater, harbor light, the sea itself and the land beyond the map."""
import math, random
import numpy as np
from plan import *
from tk import *
from ground import noise, COAST
S = P['sea']; TOP = -.15

def outn(a, b): d = unit(b - a); return np.array([-d[1], d[0]])  # sea is on the right
def quay(M, C, poly, top=TOP):
    r = random.Random(4); P0 = [np.array(p, float) for p in poly]
    for i in range(len(P0) - 1):
        a, b = P0[i], P0[i + 1]; n = outn(a, b); d = unit(b - a); L = np.linalg.norm(b - a); ry = math.degrees(math.atan2(-d[1], d[0])); k = max(1, round(L / 3)); s = np.linspace(0, L, k + 1); rows = [(-.40, .0, (.92, .91, .88)), (-1.6, .03, (.80, .80, .77)), (-2.45, .06, (.52, .55, .47)), (-3.3, .09, (.30, .35, .27)), (-7.0, .25, (.22, .26, .22))]
        M.foot = -3.4
        with M.at(a[0], 0, a[1], ry):  # local x along the quay, z toward the sea
            M.mat('granite')
            for (y1, o1, t1), (y0, o0, t0) in zip(rows, rows[1:]):
                V = np.array([[(x, y0, o0), (x, y1, o1)] for x in s]).reshape(-1, 3); T = np.array([[j * 2, j * 2 + 2, j * 2 + 3] for j in range(k)] + [[j * 2, j * 2 + 3, j * 2 + 1] for j in range(k)]); M.add(V, T, (0, 0, 1), V[:, :2] / M.tile, tint=np.array([t0, t1] * (k + 1)))
            c = max(1, round(L / 1.6)); M.foot = top - .2
            for j in range(c):
                x0, x1 = L * j / c + .006, L * (j + 1) / c - .006; dy = r.uniform(-.008, .006); t = r.uniform(.92, 1.06); M.mat('curb', (t, t * .99, t * .96)); M.box(x0, top - .38, -.62, x1, top + .006 + dy, .07 + r.uniform(-.01, .01), .022, 'xXYzZy')
        m = (a + b) / 2 - n * .45; C.append([m[0], top - 1.99, m[1], L + .0, 4.0, 1.0, ry])
    M.foot = None
def fenders(M, a, b, step=4.6, y0=-4.2, y1=-.45, tires=False):
    a, b = np.array(a, float), np.array(b, float); n = outn(a, b); d = unit(b - a); L = np.linalg.norm(b - a); ry = math.degrees(math.atan2(-d[1], d[0])); r = random.Random(int(L * 7))
    with M.at(a[0], 0, a[1], ry), M.ground(-3.2):
        x = step / 2
        while x < L - .5:
            M.mat('wood_dark', (.8, .8, .78)); M.box(x - .13, y0, .10, x + .13, y1 + r.uniform(-.1, .1), .36, .015); M.mat('steel', (.5, .45, .42), decay=.9)
            for y in (-.9, -2.2): M.cyl(.03, 0, .02, 8) if False else M.box(x - .04, y - .04, .355, x + .04, y + .04, .375, .006)
            if tires and r.random() < .8: tire(M, x + 1.9, -1.55 + r.uniform(-.15, .15), .24)
            x += step
def tire(M, x, y, z, R=.31, w=.17, chain=True):
    with M.at(x, y, z, rx=90):
        M.mat('rubber', (.9, .9, .9)); M.lathe([(R * .60, -w * .42), (R * .8, -w / 2), (R * .96, -w * .42), (R, -w * .25), (R, w * .25), (R * .96, w * .42), (R * .8, w / 2), (R * .60, w * .42), (R * .58, 0), (R * .60, -w * .42)], 18)
    if chain: M.mat('steel', (.45, .38, .34), decay=.95); M.tube([(x - .1, y + R * .7, z), (x - .03, y + 1.0, z - .1), (x, y + 1.15, z - .16)], .012, 5); M.tube([(x + .1, y + R * .7, z), (x + .03, y + 1.0, z - .1), (x, y + 1.15, z - .16)], .012, 5)
def ladder(M, x, z, ry, y0=-4.0, y1=-.1):
    with M.at(x, 0, z, ry), M.ground(-3.2):
        M.mat('steel', (.55, .48, .44), decay=.85)
        for s in (-.2, .2): M.tube([(s, y0, .16), (s, y1 - .1, .16), (s, y1 + .02, .10), (s, y1 + .03, -.3), (s, y1 - .03, -.34)], .02, 6, bend=.06)
        y = y0 + .2
        while y < y1 - .1: M.tube([(-.2, y, .16), (.2, y, .16)], .014, 6, caps=False); y += .3
def bollard(M):
    M.mat('steel', (.36, .36, .37), decay=.55); M.lathe([(.26, 0), (.26, .03), (.17, .06), (.14, .12), (.13, .26), (.16, .33), (.22, .37), (.235, .41), (.21, .455), (.12, .48), (.0001, .485)], 18)
def boulder(seed, n=2):
    """Lump of rock: a subdivided block, pushed about."""
    g = (1 + 5 ** .5) / 2; V = [(-1, g, 0), (1, g, 0), (-1, -g, 0), (1, -g, 0), (0, -1, g), (0, 1, g), (0, -1, -g), (0, 1, -g), (g, 0, -1), (g, 0, 1), (-g, 0, -1), (-g, 0, 1)]; V = [unit(np.array(v, float)) for v in V]
    F = [(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6), (7, 1, 8), (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)]
    for _ in range(n):
        mid, F2 = {}, []
        def m(a, b):
            k = (min(a, b), max(a, b))
            if k not in mid: mid[k] = len(V); V.append(unit(V[a] + V[b]))
            return mid[k]
        for a, b, c in F: x, y, z = m(a, b), m(b, c), m(c, a); F2 += [(a, x, z), (b, y, x), (c, z, y), (x, y, z)]
        F = F2
    V = np.array(V); F = [list(f) for f in F]; r = np.random.default_rng(seed); D = unit(r.normal(size=(9, 3))); h = r.uniform(.55, .95, 9)
    for d, k in zip(D, h): p = V @ d; V = V - np.maximum(p - k, 0)[:, None] * d  # flat broken faces
    V *= np.array([1.0, .75, .9]); V = V[:, [0, 2, 1]] * [1, .9, 1]; F = [f[::-1] for f in F]; return V, F
def boulder_mesh(seed):
    M = Mesh(seed); V, F = boulder(seed); V = np.asarray(V); a = V[np.array(F)]; n = np.cross(a[:, 1] - a[:, 0], a[:, 2] - a[:, 0]); s = np.sign((n * a.mean(1)).sum()); F = np.array(F) if s > 0 else np.array(F)[:, ::-1]; a = V[F]; fn = unit(np.cross(a[:, 1] - a[:, 0], a[:, 2] - a[:, 0])); N = np.zeros_like(V); [np.add.at(N, F[:, i], fn) for i in range(3)]; N = unit(N); M.mat('rock', (.86, .86, .87)); ax = np.abs(fn).argmax(1)
    P3 = a.reshape(-1, 3); axx = np.repeat(ax, 3); uv = np.where((axx == 0)[:, None], P3[:, [2, 1]], np.where((axx == 1)[:, None], P3[:, [0, 2]], P3[:, [0, 1]])); nn = unit(N[F].reshape(-1, 3) * .55 + np.repeat(fn, 3, 0) * .45); M.add(P3, np.arange(len(P3)).reshape(-1, 3), nn, uv / M.tile * 1.0); M.C[-1][:, 3] = .5; return M

def build(out):
    M = Mesh(3); C = []; quays = [e for e in S['edges'] if e['kind'] == 'quay'][0]['points']; quay(M, C, quays)
    fenders(M, (-25, 47), (26, 47), 4.6, tires=True); fenders(M, (-90, 80), (-90, 24), 5.2); fenders(M, (-90, 24), (-25, 24), 6.5); fenders(M, (-204, 80), (-90, 80), 9)
    for x, z, ry in [(-21.5, 47, 0), (12.6, 47, 0), (-25, 33, -90), (-60, 24, 0), (-90, 50, 90), (-90, 72, 90), (30, 38, 0), (-150, 80, 0)]: ladder(M, x, z, ry)
    # concrete strip between the sidewalk and the water's edge
    M.mat('concrete', (.96, .95, .93))
    for x0, x1, z1 in ((-90, -25, 23.4), (44, 176, 23.55), (24, 28, 23.4)):
        n = round((x1 - x0) / 3); 
        for i in range(n): a, b = x0 + (x1 - x0) * i / n, x0 + (x1 - x0) * (i + 1) / n; M.box(a + .004, -.5, 22.99, b - .004, -.138, z1, .008, 'xXYzZ')
    out.append(('quays', M, 'town_solid', dict(boxes=C, shadow=0)))
    # seawall with a railing
    M = Mesh(6); C = []; x0, x1, z = 44, 176, 24; prof = [(0, -7), (.55, -7), (.50, -1.6), (.34, -1.05), (.16, -.62), (.10, -.42), (.20, -.34), (.20, -.10), (.17, -.07), (-.42, -.07), (-.45, -.10), (-.45, -.5), (0, -.5)]; r = random.Random(8); n = 44; stairs = ((71.0, 73.4), (131.0, 133.4))
    for i in range(n):
        a, b = x0 + (x1 - x0) * i / n, x0 + (x1 - x0) * (i + 1) / n; t = r.uniform(.86, 1.02); M.mat('concrete', (t, t * .99, t * .96), decay=r.choice([0, .12, .2, .3]))
        with M.at(a + .006, 0, z, 90), M.ground(-1.2): pass
        m = np.array([[0, 0, 1, 0], [0, 1, 0, 0], [-1, 0, 0, 0], [0, 0, 0, 1.]]); m2 = np.eye(4); m2[:3, 0] = (0, 0, 1); m2[:3, 1] = (0, 1, 0); m2[:3, 2] = (-1, 0, 0); m2[:3, 3] = (b - .006, 0, z)
        with M.at(m=m2), M.ground(-1.2): M.extrude(prof, 0, b - a - .012, 0, True)
    C.append([(x0 + x1) / 2, -3.57, z + .05, x1 - x0, 7.0, .9])
    M.mat('plain', '#6E7A7C', decay=.62); L = [q for q in np.arange(x0 + 1.0, x1, 2.2) if not any(a - .2 < q < b + .2 for a, b in stairs)]
    for q in L: M.cyl(.024, -.08, .92, 7, q, z - .12); M.box(q - .06, -.075, z - .18, q + .06, -.06, z - .06, .003)
    for a, b in ((x0 + .3, stairs[0][0]), (stairs[0][1], stairs[1][0]), (stairs[1][1], x1 - .3)):
        for y, rr in ((.93, .026), (.50, .017)): M.tube([(v, y, z - .12) for v in np.linspace(a, b, max(2, int((b - a) / 8)))], rr, 7)
        C.append([(a + b) / 2, .45, z - .12, b - a, 1.0, .06, 0, 'metal'])
    for a, b in stairs:  # steps down to the beach, along the wall
        M.mat('concrete', (.88, .87, .84))
        for k in range(8): y = -.15 - .17 * (k + 1); M.box(a, y - .8, z + .2 + k * .28, b, y, z + .2 + (k + 1) * .28 + .03, .012, 'xXYZ')
        for s in (a, b): M.box(s - .12, -2.2, z + .2, s + .12, -.12, z + .55, .015); M.mat('plain', '#6E7A7C', decay=.6); M.tube([(s, -.1, z - .1), (s, .85, z + .1), (s, -.62, z + 2.5), (s, -1.5, z + 2.5)], .022, 7, bend=.1); M.mat('concrete', (.88, .87, .84))
        C.append([(a + b) / 2, -1.6, z + 1.2, b - a, .6, 2.4, 0])
    out.append(('seawall', M, 'town_solid', dict(boxes=C, shadow=0)))
    # beach
    xs, zs = np.arange(42, 182.1, 2.0), np.concatenate([np.arange(24, 33, 1.0), np.arange(33, 41, .5), np.arange(41, 70, 3.)]); X, Z = np.meshgrid(xs, zs); q = np.stack([X.ravel(), Z.ravel()], 1); y = np.interp(q[:, 1], [24, 27, 30, 36, 50, 70], [-1.15, -1.45, -1.62, -3.0, -4.9, -6.8]) + (noise(q, 14, 5) - .5) * .30 + (noise(q, 4, 6) - .5) * .10 * smooth((33 - q[:, 1]) / 4) + .10 * np.sin(q[:, 0] * .42) * smooth((q[:, 1] - 27) / 4)
    M = Mesh(); H = y.reshape(X.shape); nn = unit(np.stack([-np.gradient(H, xs, axis=1), np.ones_like(H), -np.gradient(H, zs, axis=0)], 2)).reshape(-1, 3); col = np.zeros((len(q), 4)); up = smooth((29.5 - q[:, 1]) / 4); col[:, 1] = .75 * up * noise(q, 4, 3); col[:, 0] = np.clip(up * 1.2 - .5, 0, .6) * noise(q, 5, 9); w = len(xs); i = (np.arange(len(zs) - 1)[:, None] * w + np.arange(w - 1)[None]).ravel(); T = np.stack([i, i + w, i + w + 1, i, i + w + 1, i + 1], 1).reshape(-1, 3)
    M.V.append(np.stack([q[:, 0], y, q[:, 1]], 1)); M.N.append(nn); M.U.append(q); M.D.append(np.stack([np.full(len(q), 8.), np.zeros(len(q))], 1)); M.C.append(col); M.T.append(T); M.n = len(q); out.append(('beach', M, 'town_ground', dict(col='mesh', surface='gravel', grip=.6, shadow=0)))
    M = Mesh(12)  # groynes
    for x in (58, 92, 116, 150):
        for k in range(12): z0 = 26 + k * 1.25; yb = np.interp(z0, [24, 30, 36, 50], [-1.1, -1.6, -3, -4.9]); M.mat('wood_dark', (.75, .77, .72)); h = .9 - .03 * k; M.cyl(.13, yb - 1, yb + h + M.r.uniform(-.12, .1), 8, x + M.r.uniform(-.04, .04), z0, .02)
        for k in range(4): M.mat('wood_dark', (.6, .64, .56)); M.beam((x + .15, -1.05 - k * .23, 26), (x + .15, -2.75 - k * .23, 39.7), .06, .2, .008)
    out.append(('groynes', M, 'town_solid', dict(boxes=[[x, -1.9, 32, .4, 2.4, 13] for x in (58, 92, 116, 150)], surface='wood')))
    # natural rock edges and their boulders
    rocks = [[] for _ in range(4)]; r = random.Random(21); M = Mesh(7)
    for e in S['edges'] + [dict(kind='rock', face=1, points=[[184, 28.5], [179.4, 35.5], [179.2, 56], [179.2, 76], [184, 79]])]:
        if e['kind'] != 'rock': continue
        P0 = [np.array(p, float) for p in e['points']]
        if 'face' in e: pass
        elif P0[0][0] > 200 or P0[0][0] == 176: P0[-1] = P0[-1] + (40, 0)
        else: P0[0] = P0[0] - (40, 0)
        P2, NN = [], []
        for a, b in zip(P0, P0[1:]): k = max(2, round(np.linalg.norm(b - a) / 1.8)); P2 += [a + (b - a) * j / k for j in range(k)]; NN += [outn(a, b)] * k
        P2.append(P0[-1]); NN.append(NN[-1]); P2, NN = np.array(P2), np.array(NN); 
        for _ in range(4): NN[1:-1] = unit(NN[:-2] + NN[1:-1] * 2 + NN[2:])
        yt = free_height(P2 - NN * (1.0 if 'face' in e else .3)) + (.12 if 'face' in e else 0); yt = np.maximum(yt, TOP - .2); rows = []
        big = np.clip((yt - 1) / 7, 0, 1)  # the headland: a broken cliff with ledges; low edges stay low
        for f in np.linspace(0, 1, 12):
            led = f + .055 * math.sin(f * 6 * math.pi) * (1 if 0 < f < 1 else 0); out_ = (noise(P2, 11, 8) - .3) * 7.5 * big * min(f * 3, 1) + (noise(P2 + f * 31, 3.2, 3) - .5) * (2.6 if f else 0)
            o = led * 6.5 * (.6 + .4 * np.clip((yt + 3) / 8, .3, 1.4)) + np.maximum(out_, -led * 5); yy = yt * (1 - f) + -6.8 * f + (noise(P2 + f * 17, 3, 4) - .5) * (1.6 if 0 < f < 1 else 0) + (1.2 * math.sin(f * math.pi)) * (1 - .5 * big); rows.append(np.stack([P2[:, 0] + NN[:, 0] * o, yy, P2[:, 1] + NN[:, 1] * o], 1))
        M.mat('rock', (.82, .81, .79)); G = np.array(rows[::-1]); s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P2, axis=0), axis=1))]); UV = np.stack([np.broadcast_to(s[None], G.shape[:2]), np.cumsum(np.concatenate([np.zeros((1, G.shape[1])), np.linalg.norm(np.diff(G, axis=0), axis=2)]), 0)], 2) / 2.7; M.grid(G, UV, flip=False)
        g = M.N[-1]; 
        if (g[:, 1].mean() < 0): M.N[-1] = -g; M.T[-1] = M.T[-1][:, ::-1]
        for i in range(0, len(P2)):
            if big[i] > .4 and i % 2 == 0: o = r.uniform(3.5, 9.5); rocks[r.randrange(4)].append([P2[i][0] + NN[i][0] * o, -3.0 + max(0, 8 - o) * .5, P2[i][1] + NN[i][1] * o, r.uniform(0, 360), r.uniform(1.8, 3.2), r.uniform(-25, 25), r.uniform(-25, 25)])
            for _ in range(2): o = r.uniform(2.0, 6.0); rocks[r.randrange(4)].append([P2[i][0] + NN[i][0] * o + r.uniform(-1, 1), -3.1 + (4.4 - o) * .42 + r.uniform(-.4, .3), P2[i][1] + NN[i][1] * o + r.uniform(-1, 1), r.uniform(0, 360), r.uniform(.5, 1.5), r.uniform(-25, 25), r.uniform(-25, 25)])
    out.append(('rock_edge', M, 'town_solid', dict(col='mesh', surface='concrete', grip=.8)))
    # breakwater: rubble on both sides, a cap and a parapet toward the open sea
    B = np.array(S['breakwater']['points'], float); L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(B, axis=0), axis=1))]); M = Mesh(8); s = np.arange(0, L[-1] + .01, 3.0); c = np.stack([np.interp(s, L, B[:, 0]), np.interp(s, L, B[:, 1])], 1); t = unit(np.gradient(c, axis=0)); n = np.stack([-t[:, 1], t[:, 0]], 1); top = S['breakwater']['top']
    pr = [(-9.5, -7), (-3.2, .7), (3.2, .7), (9.5, -7)]; G = np.array([np.stack([c[:, 0] + n[:, 0] * o, np.full(len(c), y), c[:, 1] + n[:, 1] * o], 1) for o, y in pr]); M.mat('rock', (.55, .55, .55)); M.grid(G, flip=True, smooth=False); g = np.concatenate(M.N)
    if g[:, 1].mean() < 0: M.N = [-q for q in M.N]; M.T = [q[:, ::-1] for q in M.T]
    for i in range(len(s) - 1):
        a, b = c[i], c[i + 1]; m = (a + b) / 2; ry = math.degrees(math.atan2(-t[i][1], t[i][0])); q = np.linalg.norm(b - a); k = r.uniform(.84, .98); M.mat('concrete', (k, k, k * .97), decay=.15)
        with M.at(m[0], top, m[1], ry + r.uniform(-.4, .4)), M.ground(top - 1): M.box(-q / 2 - .02, -1.0, -2.6, q / 2 + .02, r.uniform(-.02, .02), 2.6, .04, 'xXYzZ'); M.box(-q / 2, -.1, 1.75, q / 2 - .015, 1.0, 2.45, .05)
    boxes = [[(c[i] + c[i + 1])[0] / 2, top - .5, (c[i] + c[i + 1])[1] / 2, float(np.linalg.norm(c[i + 1] - c[i])) + .1, 1.0, 5.2, math.degrees(math.atan2(-t[i][1], t[i][0]))] for i in range(len(c) - 1)]
    for i in range(len(c)):
        for sg in (-1, 1):
            for _ in range(7 if sg > 0 else 5): o = r.uniform(2.6, 8.0); p = c[i] + n[i] * sg * o + t[i] * r.uniform(-1.6, 1.6); rocks[r.randrange(4)].append([p[0], .9 - (o - 2.6) * .95 + r.uniform(-.2, .35), p[1], r.uniform(0, 360), r.uniform(.7, 1.35), r.uniform(-30, 30), r.uniform(-30, 30)])
    for a in np.linspace(-1.9, 1.9, 9):
        for o in (4, 5.6, 7): d = t[-1] * math.cos(a) + n[-1] * math.sin(a); p = c[-1] + d * o; rocks[r.randrange(4)].append([p[0], .9 - (o - 2.6) * .9, p[1], r.uniform(0, 360), r.uniform(.8, 1.4), r.uniform(-30, 30), r.uniform(-30, 30)])
    out.append(('breakwater', M, 'town_solid', dict(boxes=boxes)))
    for i, k in enumerate(rocks): out.append((f'boulder_{i}', boulder_mesh(40 + i), 'town_solid', dict(shadow=0, bake='rocks', inst=[[round(v, 2) for v in q] for q in k], cell=60)))
    out.append(('harbor_light', harbor_light(*S['harbor_light']['at'], top), 'town_solid', dict(boxes=[[*[S['harbor_light']['at'][0], top + 4.5, S['harbor_light']['at'][1]], 2.6, 9, 2.6]])))
    M = Mesh(); M.mat('plain', (1, .95, .85), lit=1.0); hx, hz = S['harbor_light']['at']; M.lathe([(.0001, top + 8.62), (.22, top + 8.7), (.30, top + 9.0), (.22, top + 9.3), (.0001, top + 9.38)], 14, x=hx, z=hz); out.append(('beacon', M, 'town_beacon', dict(shadow=0)))
    # the sea: fine near the town, coarse toward the horizon
    g = lambda a, b, st, n, k: np.concatenate([np.arange(a, b, st), b + st * np.cumsum(k ** np.arange(n))]); xs = g(0, 260, 4, 18, 1.36); xs = np.concatenate([-xs[::-1], xs[1:]]); zs = np.concatenate([[16], g(20, 190, 4, 19, 1.36)]); X, Z = np.meshgrid(xs, zs); M = Mesh(); M.mat('plain'); w = len(xs); i = (np.arange(len(zs) - 1)[:, None] * w + np.arange(w - 1)[None]).ravel(); T = np.stack([i, i + w, i + w + 1, i, i + w + 1, i + 1], 1).reshape(-1, 3); M.add(np.stack([X.ravel(), np.full(X.size, SEA), Z.ravel()], 1), T, (0, 1, 0)); out.append(('sea', M, 'town_sea', dict(shadow=0, lod_bias=8)))
    # sea bed close in, so shallow water has something to show
    M = Mesh(); M.mat('soil', (.30, .32, .26)); M.quad((-260, -6.9, 90), (230, -6.9, 90), (230, -6.9, 20), (-260, -6.9, 20)); out.append(('sea_bed', M, 'town_solid', dict(shadow=0)))

def harbor_light(x, z, y0):
    M = Mesh(15); W, R = '#E9E6DC', '#9C3A33'
    with M.at(x, y0, z), M.ground(y0):
        M.mat('concrete', (.9, .89, .86)); M.lathe([(2.1, -1), (2.1, .25), (2.05, .3), (1.55, .3)], 20); prof = lambda y: 1.32 - .055 * y
        for a, b, c in ((.3, 2.1, W), (2.1, 3.9, R), (3.9, 5.7, W), (5.7, 7.2, R)): M.mat('render', c, decay=.28); M.lathe([(prof(a), a), (prof((a + b) / 2), (a + b) / 2), (prof(b), b)], 24)
        M.mat('render', W, decay=.2); M.lathe([(prof(7.2), 7.2), (1.0, 7.35), (1.42, 7.6), (1.5, 7.62), (1.5, 7.78), (1.46, 7.8), (.0001, 7.8)], 24)
        M.mat('plain', '#40464A', decay=.45)
        for i in range(14): a = i / 14 * math.tau; M.cyl(.016, 7.8, 8.72, 6, 1.4 * math.cos(a), 1.4 * math.sin(a))
        for h in (8.28, 8.72): M.tube([(1.4 * math.cos(a), h, 1.4 * math.sin(a)) for a in np.linspace(0, math.tau, 25)], .018, 6, caps=False)
        M.mat('plain', R, decay=.25); M.lathe([(.72, 7.8), (.72, 8.45), (.66, 8.5)], 12)
        for i in range(8): a = i / 8 * math.tau; M.beam((.68 * math.cos(a), 8.45, .68 * math.sin(a)), (.68 * math.cos(a), 9.45, .68 * math.sin(a)), .045, .045, .004, up=(math.cos(a), 0, math.sin(a)))
        M.lathe([(.66, 9.4), (.86, 9.45), (.84, 9.52), (.5, 9.86), (.12, 10.05), (.1, 10.2), (.14, 10.28), (.0001, 10.36)], 16); M.cyl(.012, 10.3, 11.1, 5)
        with M.at(ry=205): M.mat('plain', '#5E6B66', decay=.4); M.box(-.42, .3, 1.18, .42, 2.25, 1.36, .012); M.mat('concrete', (.85, .84, .8)); M.box(-.55, .0, 1.2, .55, .3, 1.75, .02)
        for h, a in ((3.0, 40), (5.0, 130), (3.0, 220), (5.0, 310)):
            with M.at(ry=a): r = prof(h); M.mat('render', W); M.box(-.28, h - .42, r - .12, .28, h + .42, r + .05, .02); M.mat('plain', '#1C2224'); M.box(-.18, h - .30, r - .1, .18, h + .30, r + .054, .004, 'Z')
    return M

def far(out):
    """Land outside the map: hills behind, headlands either side, the other shore. Only seen, never reached."""
    M = Mesh(); r = np.random.default_rng(5); xs = np.concatenate([[-2600, -1900, -1400, -1050], np.arange(-800, 801, 25), [1050, 1400, 1900, 2600]]); zs = np.concatenate([[-2000, -1500, -1150], np.arange(-900, 151, 25)]); X, Z = np.meshgrid(xs, zs); q = np.stack([X.ravel(), Z.ravel()], 1); c = np.clip(q, [-224, -253], [224, 39]); d = np.linalg.norm(q - c, axis=1); base = lattice(c)
    hill = 42 * smooth((d - 60) / 700) * (.5 + 1.1 * noise(q, 260, 2)) + 10 * smooth(d / 160) * (noise(q, 90, 3) - .35); y = (base + np.maximum(hill, -1)) - np.where(d <= 0, 1.6, .06); side = smooth((np.abs(q[:, 0]) - 240) / 160); coast = 44 + side * (90 * noise(np.stack([q[:, 0], q[:, 0] * 0], 1), 210, 6) - 62); k_ = smooth((coast - q[:, 1]) / (26 + 60 * side)); y = -7 + (y + 7) * k_
    col = np.array([92, 98, 66]) / 255 * (.8 + .4 * noise(q, 60, 7))[:, None]; wood = noise(q, 140, 11) > .47; col = np.where(wood[:, None], np.array([54, 66, 46]) / 255 * (.85 + .3 * noise(q, 20, 9))[:, None], col); y = y + np.where(wood & (d > 40), 7, 0) * smooth((d - 40) / 60); rock = smooth((1.5 - y) / 3); col = col * (1 - rock[:, None]) + np.array([104, 98, 88]) / 255 * rock[:, None]; H = y.reshape(X.shape); N = unit(np.stack([-np.gradient(H, xs, axis=1), np.ones_like(H), -np.gradient(H, zs, axis=0)], 2)).reshape(-1, 3); w = len(xs); i = (np.arange(len(zs) - 1)[:, None] * w + np.arange(w - 1)[None]).ravel(); T = np.stack([i, i + w, i + w + 1, i, i + w + 1, i + 1], 1).reshape(-1, 3); inside = (np.abs(q[T].mean(1)[:, 0]) < 212) & (q[T].mean(1)[:, 1] > -240); T = T[~inside]; M.mat('plain'); k = len(M.V); M.add(np.stack([q[:, 0], y, q[:, 1]], 1), T, N, tint=None); M.C[-1][:, :3] = col; out.append(('land_beyond', M, 'town_far', dict(shadow=0)))
    M = Mesh(); M.mat('plain')  # other shore of the bay, three ridges one behind the other
    for dist, h0, sd, colr, a0, a1 in ((1500, 26, 1, (74, 84, 72), -74, -38), (2300, 60, 2, (84, 96, 92), -80, -6), (3300, 105, 3, (98, 112, 116), -58, 38), (2700, 44, 4, (86, 98, 94), 30, 80), (900, 14, 5, (70, 78, 62), 52, 82)):
        a = np.radians(np.linspace(a0, a1, 90)); e = smooth((np.arange(90)) / 14) * smooth((89 - np.arange(90)) / 14); p = np.stack([np.arange(90) * .13, np.full(90, sd * 7.7)], 1); h = h0 * e * (.35 + .5 * noise(p, 1.6, sd) + .32 * noise(p, .5, sd + 3) + .12 * noise(p, .16, sd + 5)) + 1; x, z = np.sin(a) * dist, np.cos(a) * dist; G = np.array([np.stack([x, np.full(90, SEA - 1.), z], 1), np.stack([x * 1.02, SEA + h * .55, z * 1.02], 1), np.stack([x * 1.06, SEA + h, z * 1.06], 1)]); M.grid(G, np.zeros((3, 90, 2)), flip=True); M.C[-1][:, :3] = np.array(colr) / 255
        n = M.N[-1]; s = -1 if (n[:, 2] * np.cos(np.tile(a, 3)) + n[:, 0] * np.sin(np.tile(a, 3))).mean() > 0 else 1
        if s < 0: M.N[-1] = -n; M.T[-1] = M.T[-1][:, ::-1]
    r = random.Random(3)
    for _ in range(70): a = math.radians(r.uniform(-36, 4)); D = 2290; x, z = math.sin(a) * D, math.cos(a) * D; s = r.uniform(7, 16); M.mat('plain', r.choice(['#C9C6BC', '#B7B1A4', '#A8887A', '#D5D3CC', '#8D9698'])); M.box(x - s, SEA - 1, z - 6, x + s, SEA + r.uniform(8, 17) + r.choice([0, 0, 0, 18]), z + 6, 0)
    out.append(('other_shore', M, 'town_far', dict(shadow=0)))
