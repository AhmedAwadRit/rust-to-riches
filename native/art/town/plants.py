"""Everything that grows. Cards from plants_sheet.py on real twigs; density by place: weeds where nobody works, clipped hedges where somebody cares.
Colors: rgb tint, alpha how far the wind moves it. UV2: phase, shade."""
import json, math, os, random
import numpy as np
import plants_sheet as PS
from plan import *
from tk import *
import ground as GR, roads as RD

class Leaf(Mesh):
    def card(s, name, base, up, right, w, h, center=None, tint=(1, 1, 1), sway=(0, .06), shade=(.5, 1), phase=None, cols=1, bow=0.0, half=False, nrm=None):
        """A card standing on `base`, h along `up`, w along `right`; normals point away from `center` for a round, soft crown."""
        base, up, right = np.array(base, float), unit(np.array(up, float)), unit(np.array(right, float)); u0, v0, u1, v1 = PS.rect(name); n = unit(np.cross(right, up)); ph = s.r.random() if phase is None else phase; rows = 2 if bow else 1; V, U, N, D, C = [], [], [], [], []
        for j in range(rows + 1):
            t = j / rows
            for i in (0, 1): p = base + right * (i - .5) * w + up * h * t + n * bow * t * t; V.append(p); U.append((u0 + (u1 - u0) * i, v0 + (v1 - v0) * t)); q = n if nrm is None else np.array(nrm, float); q = unit(p - np.array(center, float)) if center is not None else q; N.append(q); D.append((ph, shade[0] + (shade[1] - shade[0]) * t)); C.append((*tint, sway[0] + (sway[1] - sway[0]) * t))
        T = [t for j in range(rows) for t in ((j * 2, j * 2 + 1, j * 2 + 3), (j * 2, j * 2 + 3, j * 2 + 2))]; V = np.array(V); W = V @ s.x[:3, :3].T + s.x[:3, 3]; s.V.append(W); s.N.append(np.array(N) @ s.x[:3, :3].T); s.U.append(np.array(U)); s.D.append(np.array(D)); s.C.append(np.array(C)); s.T.append(np.array(T) + s.n); s.n += len(V)

def hvec(a): return np.array([math.cos(a), 0, math.sin(a)])
LEE = unit(np.array([.75, 0, -.62]))  # away from the sea wind
def tuft(name, w, h, seed, n=3, tint=(1, 1, 1), lean=.14, sway=.07):
    M = Leaf(seed); r = M.r
    for i in range(n): a = math.pi * i / n + r.uniform(-.2, .2); M.card(name if isinstance(name, str) else r.choice(name), (r.uniform(-.05, .05) * w, -.03, r.uniform(-.05, .05) * w), np.array([0, 1, 0]) + LEE * lean + hvec(a + 1.57) * r.uniform(-.12, .12), hvec(a), w * r.uniform(.85, 1.1), h * r.uniform(.85, 1.1), tint=np.array(tint) * r.uniform(.9, 1.08), sway=(0, sway), shade=(.35, 1), nrm=(0, 1, 0))
    return M
def bush(names, R, H, seed, n=16, tint=(1, 1, 1), lean=.2, size=.8, core=True):
    """Round shrub: cards set around a dark middle."""
    M = Leaf(seed); r = M.r; c = np.array([0, H * .35, 0])
    for i in range(n):
        a = i * 2.399 + r.uniform(-.2, .2); e = (i + .5) / n; y = H * (.02 + .60 * e); q = R * .55 * math.sqrt(1 - e * .8); b = np.array([0, y * .6, 0]) + hvec(a) * q * .55 + LEE * lean * y; up = unit(hvec(a) * (1.1 - e) + np.array([0, .55 + .9 * e, 0]) + LEE * lean); rt = np.cross(up, hvec(a)); rt = rt if np.linalg.norm(rt) > .1 else hvec(a + 1.57); k = size * r.uniform(.85, 1.15); M.card(r.choice(names), b, up, rt, k, k, center=c + LEE * lean * y - np.array([0, H * .3, 0]), tint=np.array(tint) * r.uniform(.82, 1.08), sway=(.01, .05 + .05 * e), shade=(.30, .7 + .3 * e))
    return M
def limb(W, pts, r0, r1, seg=6):
    P_ = np.array(pts, float); n = len(P_); W.mat('bark', (.72, .70, .68)); rings = []
    for i in range(n): d = unit(P_[min(i + 1, n - 1)] - P_[max(i - 1, 0)]); a = unit(np.cross(d, (.31, .2, .93))); b = np.cross(d, a); q = r0 + (r1 - r0) * i / (n - 1); rings.append([P_[i] + (a * math.cos(t) + b * math.sin(t)) * q for t in np.linspace(0, math.tau, seg + 1)])
    G_ = np.array(rings); L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P_, axis=0), axis=1))]); UV = np.array([[(j / seg * max(1, round(6.28 * r0 / 1.0)) , L[i] / 1.6) for j in range(seg + 1)] for i in range(n)]); C_ = np.array([[unit(G_[i, j] - P_[i]) for j in range(seg + 1)] for i in range(n)]); W.grid(G_, UV, C_); T = W.T[-1]; V = G_.reshape(-1, 3); q = T[0] - (W.n - len(V)); 
    if np.cross(V[q[1]] - V[q[0]], V[q[2]] - V[q[0]]) @ C_.reshape(-1, 3)[q[0]] < 0: W.T[-1] = T[:, ::-1]
def pine(seed, H=8.5, lean=.30):
    """Wind-bent pine: bare toward the sea, flat layers of needles to the lee."""
    W, M = Mesh(seed), Leaf(seed); r = random.Random(seed); n = 9; tr = [np.array([0, -.4, 0])]; p = np.array([0, 0, 0.]); 
    for i in range(1, n + 1): t = i / n; p = p + np.array([0, H / n, 0]) * (1 - .25 * t) + LEE * lean * H / n * (.35 + 1.3 * t) + hvec(r.uniform(0, 6.3)) * .10; tr.append(p.copy())
    limb(W, tr, .20 * H / 8.5, .035, 8); tr = np.array(tr); 
    for k in range(15):
        t = .34 + .64 * k / 14; b = np.array([np.interp(t * n, range(n + 1), tr[:, j]) for j in range(3)]); a = k * 2.4 + r.uniform(-.3, .3); d = unit(hvec(a) + LEE * .75); face = d @ LEE; L = H * (.30 - .20 * t) * (.65 + .55 * max(0, face)) * r.uniform(.8, 1.15); e = b + d * L + np.array([0, L * r.uniform(-.02, .30), 0]); m = (b + e) / 2 + np.array([0, -.05 * L, 0]); limb(W, [b, m, e], .045 * (1.2 - t), .012, 4)
        if face < -.35 and r.random() < .6: continue  # broken stubs on the weather side
        for q in range(max(6, int(L * 5.2))):
            f = .30 + .70 * (q + .5) / max(6, int(L * 5.2)); c = m + (e - m) * (2 * f - 1) if f > .5 else b + (m - b) * 2 * f; s = r.choice((-1, 1)); side = np.cross(d, (0, 1, 0)); up = unit(d * .9 + side * s * r.uniform(.2, .9) + np.array([0, r.uniform(.25, .7), 0])); rt = unit(np.cross(up, (0, 1, 0)) + np.array([0, r.uniform(-.25, .25), 0])); k_ = r.uniform(.85, 1.25) * H / 8.5; M.card(r.choice(('pine_a', 'pine_b')), c, up, rt, k_, k_ * 1.05, center=b - np.array([0, 1.1, 0]), tint=np.array([.86, .92, .84]) * r.uniform(.8, 1.1), sway=(.02, .09), shade=(.35, .75 + .25 * t), bow=-.08)
    for q in range(9): M.card('pine_b', tr[-1] - np.array([0, .25, 0]), np.array([0, 1, 0]) + hvec(q * 1.25) * (.4 + .06 * q) + LEE * .3, hvec(q * 1.25 + 1.57), .9, .9, center=tr[-1] - np.array([0, 1, 0]), tint=(.88, .94, .84), sway=(.03, .1), shade=(.6, 1))
    return W, M
def street_tree(seed, H=5.6):
    W, M = Mesh(seed), Leaf(seed); r = random.Random(seed); h0 = 2.0; limb(W, [(0, -.3, 0), (.03, 1, .02), np.array([0, h0, 0]) + LEE * .12], .105, .075, 8); top = np.array([0, h0, 0]) + LEE * .12; cen = top + np.array([0, 1.3, 0]) + LEE * .35
    for k in range(8):
        a = k * 2.399; e = top + unit(hvec(a) * .9 + np.array([0, r.uniform(.5, 1.6), 0]) + LEE * .35) * r.uniform(1.2, 2.0); m = (top + e) / 2 + np.array([0, .12, 0]); limb(W, [top, m, e], .045, .014, 5)
        for q in range(8): c = m + (e - m) * r.uniform(0, 1); up = unit(c - cen + hvec(r.uniform(0, 6.3)) * .7 + np.array([0, .35, 0])); rt = unit(np.cross(up, hvec(r.uniform(0, 6.3)))); s = r.uniform(.85, 1.25); M.card(r.choice(('spray_a', 'spray_b')), c, up, rt, s, s, center=cen - np.array([0, .8, 0]), tint=np.array([.95, .95, .85]) * r.uniform(.8, 1.1), sway=(.02, .08), shade=(.35, 1), bow=.10)
    return W, M

def hedges(M):
    here = os.path.dirname(os.path.abspath(__file__)); r = random.Random(4)
    for f in ('made_houses.json', 'made_front.json', 'made_works.json', 'made_shops.json', 'made_rail.json'):
        if not os.path.exists(os.path.join(here, f)): continue
        for a, b, h, w in json.load(open(os.path.join(here, f)))['hedges']:
            a, b = np.array(a), np.array(b); L = np.linalg.norm(b - a); d = (b - a) / L; s = np.cross(d, (0, 1, 0)); n = max(2, round(L / .36)); up = np.array([0, 1., 0])
            for i in range(n):
                c = a + d * L * (i + .5) / n
                for sg in (-1, 1):
                    for y in (.02, .42): q = c + s * sg * (w / 2 - .06) + d * r.uniform(-.1, .1) + up * y * h / 1.05; k = .62 * r.uniform(.9, 1.15); u = unit(up + s * sg * r.uniform(-.05, .28)); M.card(r.choice(('hedge_a', 'hedge_b')), q, u, d * -sg if (np.cross(d, u) @ s) * sg < 0 else d, k, k, tint=np.array([.86, .92, .80]) * r.uniform(.82, 1.08), sway=(.0, .012), shade=(.35 + .4 * y, .75 + .4 * y), nrm=unit(s * sg + up * .4))
                for _ in range(2): q = c + up * (h - .10) + d * r.uniform(-.15, .15) - s * .3 + s * r.uniform(-.06, .06); M.card(r.choice(('hedge_a', 'hedge_b')), q, unit(s + up * r.uniform(-.05, .2)), d, .6, .64, tint=np.array([.95, 1, .88]) * r.uniform(.85, 1.08), sway=(.01, .015), shade=(.85, 1), nrm=up)
            for e, sg in ((a, -1), (b, 1)):
                for y in (.02, .42): M.card('hedge_a', e + d * sg * (-.05) + up * y * h / 1.05, up, s, .62, .6, tint=(.82, .88, .76), sway=(0, .012), shade=(.4 + .4 * y, .8 + .3 * y), nrm=d * sg)
def beds():
    here = os.path.dirname(os.path.abspath(__file__)); o = []
    for f in ('made_houses.json', 'made_front.json', 'made_works.json', 'made_shops.json', 'made_rail.json', 'made_yards.json'):
        if os.path.exists(os.path.join(here, f)): o += json.load(open(os.path.join(here, f)))['beds']
    return o
# The slopes between the coast road and the houses. Nothing tall west of x = 10: the overlook has to see the harbor.
ROWS = [((50.6, -33.5), (47.4, -59.6), 1), ((87, -33.2), (90, -59.6), 1), ((127.5, -33.0), (125.5, -59.8), 1), ((158.6, -35), (157.6, -60), 0), ((-36.6, -33), (-36.8, -58.6), 0), ((-98.2, -48), (-98.8, -86), 1), ((-120, -50), (-141, -86), 1), ((-15, -33.4), (34.6, -33.4), 0), ((52, -33.0), (86, -33.0), 0), ((-52, -196.6), (-20, -196.4), 0), ((112, -148.6), (158, -148.8), 0)]
GROVES = [(61, -47, 4), (74, -41.5, 3), (106, -50, 5), (117.5, -39.5, 3), (146, -46, 5), (139, -54.6, 2), (27.5, -51, 3), (32, -44.5, 2), (-109, -57, 4), (-128, -73, 5), (-106, -83, 3), (-150, -56, 3), (-46, -141, 3), (170, -52, 0)]
def fields(I, r):
    """Hedges of thorn along the old field lines, heath in drifts, long grass where nobody mows: at the fences and round the thickets."""
    fr = lambda x, z, m=1.0: (lambda q: plot_of(q, .4)[0] == '' and road_height(q)[1][0] > m and min(path_at(p, q)[1][0] for p in PATHS) > .7 and abs(z + 209) > 3.2)(np.array([[x, z]], float)); y = lambda x, z: round(float(H0(x, z)), 3)
    def put(k, x, z, s): I[k].append([round(x, 2), y(x, z), round(z, 2), r.randrange(360) if k == 'tall' else r.randrange(-28, 28), round(s, 2)])
    for a, b, _ in ROWS:
        a, b = np.array(a), np.array(b); L = np.linalg.norm(b - a); d = (b - a) / L; n = np.array([-d[1], d[0]]); t = 0
        while t < L:
            x, z = a + d * t + n * r.gauss(0, .3); t += r.uniform(.75, 1.25)
            if r.random() < .07: t += r.uniform(1.5, 3)
            if fr(x, z, 2.6): put('thorn' if r.random() < .8 else 'bramble', x, z, r.uniform(.75, 1.25)); [put('tall', x + n[0] * q + r.uniform(-.4, .4), z + n[1] * q, r.uniform(.7, 1.1)) for q in (-1.1, 1.1) if r.random() < .75 and fr(x + n[0] * q, z + n[1] * q, 2.2)]
    # behind the garden fences
    for x in np.arange(12.6, 147.8, .55):
        if GR.noise(np.array([[x, 3.]]), 4, 8)[0] > .34: q = -60.7 + abs(r.gauss(0, .35)); (put('tall', x, q, r.uniform(.65, 1.1)) if fr(x, q) else None)
        if r.random() < .05 and fr(x, -60.0): put('bramble', x, -60.0, r.uniform(.7, 1.1))
    # drifts
    rng = np.random.default_rng(21); Q = np.concatenate([np.stack([rng.uniform(-34, 163, 5200), rng.uniform(-60, -31, 5200)], 1), np.stack([rng.uniform(-165, -97, 3000), rng.uniform(-90, -46, 3000)], 1), np.stack([rng.uniform(-60, 165, 1500), rng.uniform(-127, -123, 1500)], 1), np.stack([rng.uniform(-60, 163, 2600), rng.uniform(-215, -204, 2600)], 1)]); g1, g2 = GR.noise(Q, 9, 31), GR.noise(Q, 3.1, 32)
    for (x, z), u, v in zip(Q, g1, g2):
        if u * .65 + v * .35 > .60 and r.random() < .30 and fr(x, z, 2.4): put('heath', x, z, r.uniform(.55, 1.25))
        elif .50 < u * .65 + v * .35 < .60 and r.random() < .42 and fr(x, z, 2.2): put('tall', x, z, r.uniform(.6, 1.05))
def groves(TR, put_, r):
    """Trees in groups, close together, the outer ones smaller."""
    for cx, cz, n in GROVES:
        k = 0
        for _ in range(n * 30):
            if k >= n: break
            x, z = cx + r.gauss(0, 2.6), cz + r.gauss(0, 2.2); q = np.array([[x, z]]); d = math.hypot(x - cx, z - cz)
            if plot_of(q, 1.8)[0] or road_height(q)[1][0] < 3.4 or min(path_at(p, q)[1][0] for p in PATHS) < 1.8 or any((x - a) ** 2 + (z - b) ** 2 < 5.3 for a, b in put_): continue
            put_.append((x, z)); TR[r.choice(('tree', 'tree_b'))].append([round(x, 2), round(float(H0(x, z)) - .05, 2), round(z, 2), r.randrange(360), round(r.uniform(1.15, 1.55) - .09 * d, 2)]); k += 1
    for a, b, tall in ROWS:
        if not tall: continue
        a, b = np.array(a), np.array(b); L = np.linalg.norm(b - a); t = r.uniform(2, 5)
        while t < L - 1: x, z = a + (b - a) * t / L; t += r.uniform(5.5, 10); TR[r.choice(('tree', 'tree_b'))].append([round(x, 2), round(float(H0(x, z)) - .05, 2), round(z, 2), r.randrange(360), round(r.uniform(.8, 1.15), 2)])
def build(out):
    r = random.Random(12); I = {k: [] for k in ('lawn', 'dry', 'marram', 'marram2', 'dock', 'nettle', 'dandelion', 'bramble', 'buddleia', 'garden', 'garden2', 'tall', 'heath', 'thorn')}
    def put(k, x, y, z, s=1.0):
        if k == 'nettle': k, s = 'bramble', s * r.uniform(.35, .55)  # nettles as cards read as green boards: low bramble instead
        I[k].append([round(x, 2), round(y, 3), round(z, 2), round(r.uniform(0, 360)) if k not in ('marram', 'marram2', 'bramble', 'buddleia') else round(r.uniform(-28, 28)), round(s * r.uniform(.8, 1.25), 2)])
    # free ground: tufts, thicker away from feet
    rng = np.random.default_rng(8); q = np.stack([rng.uniform(-222, 222, 95000), rng.uniform(-251, 23, 95000)], 1); y, d, i = road_height(q); pl = plot_of(q, .15); free = (pl == '') & (d > 0)
    w = np.zeros(len(q)); 
    for k in range(len(q)):
        if free[k]: rd = ROADS[ORDER[int(i[k])]].id; w[k] = {'harbor_road': 2.2, 'market_street': 2.7, 'caulkers_row': 2.0, 'railside': 2.0, 'customs_hill': 2.0}.get(rd, .9)
    ok = free & (d > w); q, d = q[ok], d[ok]; ph = np.min([path_at(p, q)[1] for p in PATHS], axis=0); ok = ph > .3; q, d = q[ok], d[ok]; rail = np.abs(q[:, 1] + 209) < 2.6; q, d = q[~rail], d[~rail]; h = free_height(q); wood = (q[:, 1] < -127) & (q[:, 1] > -151) | (q[:, 0] < -152) & (q[:, 1] > -196) & (q[:, 1] < -20); g = GR.noise(q, 14, 6); reach = np.exp(-d / 22)
    for (x, z), yy, wd, gg, dd, rc in zip(q, h, wood, g, d, reach):
        u = r.random()
        if wd:
            if u < .30: put('dry', x, yy, z, 1.0)
            elif u < .33: put('nettle' if gg > .62 else 'bramble', x, yy, z, .9)
            elif u < .37: put('bramble', x, yy, z, 1.25)
            continue
        if u > .35 + .65 * rc: continue
        put('lawn' if gg < .52 else 'dry', x, yy, z, .8 + .5 * gg + .25 * (dd > 6))
        if u < .03: put(r.choice(('dock', 'nettle', 'dandelion')), x, yy, z)
    fields(I, r)
    # weeds in the cracks of yards and car parks, where the lot mask has them
    f_ = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'made_lots.json')
    for pid, x, z in (json.load(open(f_)) if os.path.exists(f_) else []):
        if r.random() < .62: put(r.choice(('dry', 'dry', 'lawn', 'dandelion', 'dock')), x, PLOTS[pid]['floor'] - .02, z, r.uniform(.32, .68))
    # planted beds and waste ground
    for x0, z0, x1, z1, kind, f in beds():
        A = (x1 - x0) * (z1 - z0)
        for _ in range(int(A * {'garden': 3.2, 'rough': 1.5, 'waste': .62}[kind])):
            x, z = r.uniform(x0, x1), r.uniform(z0, z1); u = r.random()
            if kind == 'garden': put(r.choice(('garden', 'garden', 'garden2')), x, f, z, 1)
            elif kind == 'rough': put('dry' if u < .55 else 'lawn' if u < .86 else r.choice(('dock', 'nettle', 'dandelion')), x, f, z, 1.15)
            elif GR.noise(np.array([[x, z]]), 5, 3)[0] > .43: put('dry' if u < .5 else 'dock' if u < .68 else 'nettle' if u < .8 else 'dandelion' if u < .93 else 'bramble', x, f, z, 1.1)
    # grassy plots: short tufts except on drives and under houses
    for p in P['plots']:
        if p['id'][0] not in 'NS' and p['id'] != 'H0': continue
        n = int((p['x'][1] - p['x'][0]) * (p['z'][1] - p['z'][0]) * .55)
        for _ in range(n):
            x, z = r.uniform(p['x'][0] + .3, p['x'][1] - .3), r.uniform(p['z'][0] + .3, p['z'][1] - .3); inb = any(abs(x - b['center'][0]) < b['size'][0] / 2 + .3 and abs(z - b['center'][1]) < b['size'][1] / 2 + (2.6 if p['id'][0] == 'S' and z < b['center'][1] else .4) for b in p['buildings']); drv = any(abs(x - s_['at'][0]) < 2.1 and (z > -110 if p['id'][0] == 'N' else z < -80.5) for s_ in P['spots'] if s_['plot'] == p['id']); ent = abs(x - p['entrance'][0]) < .8 and (z > -110 if p['id'][0] == 'N' else z < -82)
            if inb or drv or ent and p['id'] != 'H0': continue
            put('lawn', x, p['floor'], z, .62 if p['id'][0] == 'N' and z > -110 else .85)
    # weeds in joints: foot of walls, fences, back of the sidewalk
    def line(a, b, y, dens=.7, off=.12, kinds=('dry', 'dock', 'dandelion', 'lawn'), s=.62):
        a, b = np.array(a, float), np.array(b, float); L = np.linalg.norm(b - a); d_ = (b - a) / L; n_ = np.array([-d_[1], d_[0]])
        for _ in range(int(L * dens)):
            t = r.uniform(0, L); p_ = a + d_ * t + n_ * abs(r.gauss(0, off))
            if GR.noise(p_[None], 3, 5)[0] > .40: put(r.choice(kinds), p_[0], y, p_[1], s)
    line((-14, -31.8), (36, -31.8), 0, 1.6); line((36, 11.0), (8.2, 11.0), 0, 2.6, .045); line((-7.6, 11.0), (-14, 11.0), 0, 2.2, .04); line((-15.2, 11.0), (-22, 11.0), -.1, 2.4, .045); line((-28, 11.0), (-35.8, 11.0), -.1, 2.4, .045); line((-23.8, 23.0), (4.4, 23.0), -.15, 1.8, .05); line((61, 11.0), (46.2, 11.0), 0, 1.8, .045); line((83.8, 11.0), (71, 11.0), 0, 1.8, .045); line((36.3, -30), (36.3, 9), -.08, .8); line((-90, 23.2), (-28, 23.2), -.14, .8, .1); line((-15.2, 10.6), (-36, 10.6), -.1, 1.5); line((44, 23.4), (176, 23.4), -.14, .7, .1, ('dry', 'dandelion')); line((-24.3, 24), (-24.3, 46), -.15, 1.0); line((24, 46.4), (-24, 46.4), -.15, .7, .1); line((28.3, 24), (28.3, 36), -.15, 1); line((0, -100.6), (12, -100.6), 6.6, 1.2); line((7.5, -121), (7.5, -101), 6.6, 1.4); line((-35.4, -101), (-35.4, -121), 6.6, 1.4); line((-26.8, -118.9), (-1.2, -118.9), 6.6, 1.2)
    for p in P['plots']:
        for b in p['buildings']:
            if p['id'] in ('A1', 'A2', 'A4', 'H1', 'I6') or p['id'][0] in 'NS' or b.get('part_of') or b.get('open'): continue
            x, z = b['center']; w_, d_ = b['size'][0] / 2 + .06, b['size'][1] / 2 + .06; C_ = [(x - w_, z - d_), (x - w_, z + d_), (x + w_, z + d_), (x + w_, z - d_)]; [line(C_[k], C_[(k + 1) % 4], p['floor'], .8) for k in range(4)]
    # beach grass at the seawall foot, clear of the stairs
    for _ in range(620):
        x = r.uniform(44.5, 175); z = 24.5 + abs(r.gauss(0, 1.9))
        if any(abs(x - s_) < 2.0 for s_ in (72.2, 132.2)) or GR.noise(np.array([[x, z]]), 8, 2)[0] < .44: continue
        yb = float(np.interp(z, [24, 27, 30, 36], [-1.15, -1.45, -1.62, -3.0])); put('marram' if r.random() < .6 else 'marram2', x, yb, z, 1.0 - .08 * (z - 24.5))
    for _ in range(130): x, z = r.uniform(-150, -92), r.uniform(26, 31); (put('marram2', x, float(H0(x, z)), z, .9) if plot_of(np.array([[x, z]]))[0] == '' and road_height(np.array([[x, z]]))[1][0] > .6 else None)
    # buddleia and bramble where nobody works
    for x, z, k, s in ((-33.8, -26, 'buddleia', 1.1), (-34.6, -19, 'bramble', 1.3), (-17, -26.4, 'buddleia', .9), (-16, -20, 'bramble', 1.1), (-34.8, -11.8, 'bramble', 1.0), (35, -30.9, 'buddleia', .85), (24, -31.0, 'bramble', .9), (-13.2, -30.8, 'bramble', 1.0), (38.6, -26, 'bramble', 1.0), (43.4, -20, 'buddleia', .9), (43.6, -52, 'bramble', 1.2), (37.4, -55, 'buddleia', 1.1), (43.9, -36, 'bramble', 1.1), (-33, -99.8, 'bramble', .8), (6.2, -119.6, 'buddleia', 1.0), (-34.2, -119.8, 'bramble', 1.1)): I[k].append([x, float(H0(x, z)), z, r.randrange(-25, 25), s])
    for _ in range(46): x = r.choice((r.uniform(-14, 52), r.uniform(112, 165), r.uniform(-120, -20))); I[r.choice(('buddleia', 'bramble', 'bramble'))].append([round(x, 1), float(H0(x, -206.9)), round(r.uniform(-207.2, -206.4), 2), r.randrange(-25, 25), round(r.uniform(.7, 1.2), 2)])
    for _ in range(30): x, z = r.uniform(-14, 11), r.uniform(-60, -36); I[r.choice(('bramble', 'bramble', 'buddleia'))].append([round(x, 1), float(H0(x, z)), round(z, 1), r.randrange(-25, 25), round(r.uniform(.8, 1.3), 2)])
    # cars are parked and driven out at every spot: nothing tall there, a little short grass at most
    for q in P['spots']:
        t = math.radians(q.get('rotation', 0)); nx, nz = -math.sin(t), -math.cos(t); X, Z = q['at']
        for k, v in I.items():
            keep = []
            for e in v:
                dx, dz = e[0] - X, e[2] - Z
                if abs(dx) > 9 or abs(dz) > 9: keep.append(e); continue
                f, w = dx * nx + dz * nz, abs(dx * nz - dz * nx)
                if f < -2.9 or f > 7.5 or w > (2.3 if f < 4.6 else 1.5): keep.append(e)
                elif k in ('lawn', 'dry') and w > .95 and r.random() < .35: keep.append(e[:4] + [round(e[4] * .5, 2)])
            v[:] = keep
    G_ = dict(lawn=(tuft('tuft_a', .50, .26, 1, tint=(.80, .90, .80)), 38, 30), dry=(tuft(('tuft_b', 'tuft_a'), .62, .46, 2, tint=(.84, .86, .82)), 46, 30), marram=(tuft('marram_a', 1.0, .95, 3, 4, lean=.35, sway=.16), 90, 60), marram2=(tuft('marram_b', .95, .80, 4, 3, lean=.35, sway=.14), 80, 60), dock=(tuft('weed_dock', .55, .50, 5), 40, 30), nettle=(tuft('weed_nettle', .55, .62, 6, 4, tint=(.8, .88, .8), lean=.2), 50, 30), dandelion=(tuft('weed_flower', .36, .24, 7), 30, 30), bramble=(bush(('bramble',), 1.1, 1.0, 8, 34, tint=(.86, .90, .84), size=.66), 100, 60), buddleia=(bush(('buddleia', 'buddleia', 'spray_a'), 1.0, 2.0, 9, 26, tint=(.9, .94, .9), size=1.0), 130, 60), garden=(tuft('garden', .85, .75, 10, 3), 60, 60), garden2=(bush(('garden', 'hedge_a'), .5, .7, 11, 9, size=.62), 70, 60), tall=(tuft(('tuft_b', 'tuft_b', 'marram_b'), .95, .92, 12, 4, tint=(.86, .84, .72), lean=.24, sway=.12), 95, 40), heath=(bush(('hedge_b', 'bramble'), .85, .55, 13, 13, tint=(.62, .60, .46), lean=.35, size=.52), 170, 40), thorn=(bush(('hedge_a', 'hedge_b', 'spray_b'), 1.05, 1.75, 14, 24, tint=(.66, .76, .58), lean=.42, size=.92), 170, 40))
    for k, (m, far, cell) in G_.items():
        if I[k]: out.append(('plant_' + k, m, 'town_leaf', dict(inst=I[k], cell=40, **(dict(bake='field', vis_end=170, shadow=1) if k in ('heath', 'thorn') else dict(bake='bush', vis_end=95, shadow=1) if k in ('bramble', 'buddleia', 'garden2', 'marram', 'marram2', 'tall') else dict(bake='low', vis_end=55, shadow=0)))))
    print('  plants:', {k: len(v) for k, v in I.items()})
    # trees
    TR = {k: [] for k in ('pine_0', 'pine_1', 'pine_2', 'tree', 'tree_b')}; put_ = []
    def far_(x, z, m): return all((x - a) ** 2 + (z - b) ** 2 > m * m for a, b in put_)
    def pines(n, box, gap, lo=.75, hi=1.2):
        for _ in range(n * 14):
            if n <= 0: break
            x, z = r.uniform(*box[0]), r.uniform(*box[1]); q_ = np.array([[x, z]])
            if plot_of(q_, 1.6)[0] or road_height(q_)[1][0] < 3.2 or path_at('back_lane', q_)[1][0] < 1.6 or not far_(x, z, gap): continue
            put_.append((x, z)); TR[f'pine_{r.randrange(3)}'].append([round(x, 2), round(float(H0(x, z)) - .05, 2), round(z, 2), r.randrange(-22, 22), round(r.uniform(lo, hi), 2)]); n -= 1
    pines(64, ((-60, 165), (-149, -128.5)), 3.4); pines(34, ((-192, -156), (-190, -60)), 4.2); pines(9, ((-140, -92), (-148, -130)), 4); pines(7, ((-146, -116), (-92, -50)), 5.5, .7, 1.0); pines(5, ((-215, -204), (-190, -60)), 7)
    for x, z in ((-56.7, -45), (-56.7, -58.5), (-56.7, -71.5), (-56.7, -84)): TR['tree'].append([x, float(H0(x, z, True)), z, r.randrange(360), round(r.uniform(.8, .95), 2)])
    for x, z, s in ((184.5, 38.5, .8), (187, 42.5, .95), (185, 68.5, 1.0), (189, 71.5, .8), (211.5, 39, .9), (213, 44.5, .75), (212, 70, 1.05), (186, 61, .7)): TR[f'pine_{r.randrange(3)}'].append([x, 8.95, z, r.randrange(-22, 22), s])
    groves(TR, put_, r)
    for i in range(3): W, M = pine(20 + i, (8.5, 9.6, 7.2)[i], (.30, .24, .36)[i]); out.append((f'pine_{i}_wood', W, 'town_solid', dict(bake='wood', inst=TR[f'pine_{i}'], cell=60))); out.append((f'pine_{i}_leaf', M, 'town_leaf', dict(bake='crown', inst=TR[f'pine_{i}'], cell=60)))
    for k, sd in (('tree', 31), ('tree_b', 38)): W, M = street_tree(sd); out.append((k + '_wood', W, 'town_solid', dict(bake='wood', inst=TR[k], cell=60))); out.append((k + '_leaf', M, 'town_leaf', dict(bake='crown', inst=TR[k], cell=60)))
    B = Mesh(); B.mat('sheet', (.20, .20, .20), decay=.4); [B.box(-.6 + k * .06, -.01, s * .6 - .02, -.6 + k * .06 + .03, .012, s * .6 + .02, 0, 'Y') for k in range(20) for s in (-1, 1)]; [B.box(s * .6 - .02, -.01, -.6 + k * .06, s * .6 + .02, .012, -.6 + k * .06 + .03, 0, 'Y') for k in range(20) for s in (-1, 1)]; B.mat('soil', (.42, .36, .29)); B.box(-.56, -.02, -.56, .56, .006, .56, 0, 'Y'); out.append(('tree_pit', B, 'town_solid', dict(inst=[[*t[:3], 0, 1] for t in TR['tree']], cell=200, shadow=0)))
    C_ = Mesh(); C_.mat('plain'); C_.box(0, 0, 0, .01, .01, .01, 0); out.append(('tree_bodies', C_, 'town_solid', dict(hidden=1, surface='wood', boxes=[[t[0], t[1] + 1.5, t[2], .34, 3.4, .34, 0] for v in TR.values() for t in v]))); M = Leaf(3); hedges(M); out.append(('hedge_leaves', M, 'town_leaf', dict(vis_end=130)))
def H0(x, z, curb=False):
    import street; return street.H_(x, z)
