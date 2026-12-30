"""Free ground, plot floors, retaining walls, the two footpaths. One constrained triangulation, cut out where roads and paths lie."""
import math
import numpy as np
from plan import *
from tk import Mesh, unit
import roads as R

import lotmap as LM
COAST = [(-225, 40), (-204, 40), (-204, 80), (-90, 80), (-90, 24), (-25, 24), (-25, 47), (26, 47), (26, 38), (44, 38), (44, 24), (176, 24), (176, 78), (218, 78), (218, 40), (225, 40)]
# what a plot is covered with: (grass, dirt, gravel, leaves), rest is the hard layer
HARD = dict(asphalt=0, asphalt_new=1, concrete=2, setts=3, concrete_old=11)
FLOOR = {'A1': ((0, .25, .55, 0), 'concrete_old'), 'A2': ((0, 0, .04, 0), 'asphalt'), 'A3': ((.38, .3, .12, 0), 'concrete_old'), 'A4': ((0, .05, 0, 0), 'concrete'), 'B1': ((0, 0, 0, 0), 'concrete'), 'B2': ((0, 0, 0, 0), 'concrete'),
         'B3': ((.1, 0, .6, 0), 'setts'), 'E1': ((0, 0, 0, .05), 'setts'), 'E2': ((.05, 0, .05, 0), 'asphalt'), 'F1': ((0, .06, .05, 0), 'concrete_old'), 'F2': ((0, .55, .3, 0), 'concrete_old'), 'F3': ((.2, .15, .1, 0), 'concrete_old'),
         'H0': ((.8, .1, .05, 0), 'asphalt'), 'H1': ((.02, .1, .25, 0), 'concrete_old'), 'I1': ((.6, .1, .2, 0), 'asphalt'), 'I2': ((.02, .3, .35, 0), 'asphalt'), 'I3': ((.02, .2, .3, 0), 'asphalt'), 'I4': ((.85, .1, .05, 0), 'concrete'),
         'I5': ((0, 0, .05, 0), 'asphalt'), 'I6': ((.03, .22, .7, 0), 'concrete_old'), 'I7': ((0, .05, .05, 0), 'asphalt'), 'I8': ((.25, .2, .1, 0), 'concrete_old'), 'J1': ((.25, .55, .15, 0), 'concrete_old'), 'K1': ((.15, .75, .1, 0), 'concrete'), 'K2': ((.95, .05, 0, 0), 'concrete')}
for k in ('C1', 'C2', 'C3', 'C4', 'C5', 'D1', 'D2', 'D3', 'D4', 'D5'): FLOOR[k] = ((.04, .1, .06, 0), 'concrete_old')
for k in ('N1', 'N2', 'N3', 'N4', 'N5', 'S1', 'S2', 'S3', 'S4', 'S5'): FLOOR[k] = ((.92, .08, 0, 0), 'concrete')
GARAGE = (-14, 8, -10.2, 11)  # built by the garage artist: our ground stays under it
def yard_drop(x):
    """The yard lies 6 cm under the garage floor and comes up to the sidewalk and to the lot beside it over a meter and a half, so there is no step left at its edges."""
    return -.06 * np.clip(np.minimum(GARAGE[3] - x[:, 1], GARAGE[1] - x[:, 0]) / 1.5, 0, 1)

def pip(X, polys):
    """Even-odd test against all loops together."""
    c = np.zeros(len(X), bool)
    for P in polys:
        A = np.asarray(P, float); B = np.roll(A, -1, 0)
        for a, b in zip(A, B):
            if a[1] == b[1]: continue
            m = (a[1] > X[:, 1]) != (b[1] > X[:, 1]); c ^= m & (X[:, 0] < (b[0] - a[0]) * (X[:, 1] - a[1]) / (b[1] - a[1]) + a[0])
    return c
def noise(X, s=1.0, seed=0):
    """Smooth value noise 0..1."""
    q = np.asarray(X, float) / s; i = np.floor(q).astype(int); f = q - i; f = f * f * (3 - 2 * f)
    h = lambda a, b: (lambda v: v - np.floor(v))(np.sin(a * 127.1 + b * 311.7 + seed * 74.7) * 43758.5453)
    return (h(i[:, 0], i[:, 1]) * (1 - f[:, 0]) + h(i[:, 0] + 1, i[:, 1]) * f[:, 0]) * (1 - f[:, 1]) + (h(i[:, 0], i[:, 1] + 1) * (1 - f[:, 0]) + h(i[:, 0] + 1, i[:, 1] + 1) * f[:, 0]) * f[:, 1]

def strip_of(pid, grow=0.0):
    p = PATHS[pid]; Q = np.array(p['points'], float)[:, :2]; d = unit(np.diff(Q, axis=0)); t = unit(np.concatenate([d[:1], d[:-1] + d[1:], d[-1:]])); n = np.stack([-t[:, 1], t[:, 0]], 1); w = p['width'] / 2 + grow; return np.concatenate([Q + n * w, (Q - n * w)[::-1]])

def build(out, lines):
    from mathutils.geometry import delaunay_2d_cdt; from mathutils import Vector
    V, E = [], []
    def ring(Q, close=True, step=3.0):
        Q = [np.array(q, float) for q in Q]; P2 = []
        for i in range(len(Q) if close else len(Q) - 1):
            a, b = Q[i], Q[(i + 1) % len(Q)]; n = max(1, int(math.ceil(np.linalg.norm(b - a) / step))); P2 += [a + (b - a) * k / n for k in range(n)]
        if not close: P2.append(Q[-1])
        b0 = len(V); V.extend(P2); k = len(P2); E.extend((b0 + i, b0 + (i + 1) % k) for i in range(k if close else k - 1))
    outline = []
    for e in lines:
        d = np.where(e['w'] > .02, e['w'] - .12, -.12); Q = e['P'] + e['out'] * d[:, None]; k = [0]
        for i in range(1, len(Q)):
            if np.linalg.norm(Q[i] - Q[k[-1]]) > .25: k.append(i)
        outline.append(Q[k]); ring(Q[k], step=9)
    for p in P['plots']: ring([(p['x'][0], p['z'][0]), (p['x'][1], p['z'][0]), (p['x'][1], p['z'][1]), (p['x'][0], p['z'][1])])
    ring([(GARAGE[0], GARAGE[2]), (GARAGE[1], GARAGE[2]), (GARAGE[1], GARAGE[3]), (GARAGE[0], GARAGE[3])]); ring([(GARAGE[0], GARAGE[2]), (GARAGE[1] - 1.5, GARAGE[2]), (GARAGE[1] - 1.5, GARAGE[3] - 1.5), (GARAGE[0], GARAGE[3] - 1.5)]); steps, lane = strip_of('the_steps', -.05), strip_of('back_lane', -.05); ring(steps); ring(lane)
    for o in (-3.4, -2.2, 2.2, 3.4): ring([(-221.5, -209 + o), (221.5, -209 + o)], close=False)  # the bed of the railway
    land = [(-225, -254)] + COAST + [(225, -254)]; ring(land)
    gx2, gz2 = np.meshgrid(np.arange(-222, 224, 3.0), np.arange(-252, 80, 3.0)); G = np.stack([gx2.ravel(), gz2.ravel()], 1); G = G[pip(G, [land]) & ~pip(G, outline)]; V.extend(G)
    v, _, f, *_ = delaunay_2d_cdt([Vector((float(a), float(b))) for a, b in V], E, [], 0, 1e-3, False)
    X = np.array([tuple(p) for p in v]); T = np.array(f); c = X[T].mean(1); a = X[T]; ar = (a[:, 1] - a[:, 0])[:, 0] * (a[:, 2] - a[:, 0])[:, 1] - (a[:, 1] - a[:, 0])[:, 1] * (a[:, 2] - a[:, 0])[:, 0]
    T = np.where((ar > 0)[:, None], T[:, ::-1], T); keep = (np.abs(ar) > 1e-5) & pip(c, [land]) & ~pip(c, outline) & ~pip(c, [steps]) & ~pip(c, [lane]); T, c = T[keep], c[keep]
    reg = plot_of(c); ing = (c[:, 0] > GARAGE[0]) & (c[:, 0] < GARAGE[1]) & (c[:, 1] > GARAGE[2]) & (c[:, 1] < GARAGE[3]); reg = np.where(ing, 'A1g', reg); FH = free_height(X); eps = .4
    fn = lambda Z: free_height(Z); NX = (fn(X + (eps, 0)) - fn(X - (eps, 0))) / (2 * eps); NZ = (fn(X + (0, eps)) - fn(X - (0, eps))) / (2 * eps); NF = unit(np.stack([-NX, np.ones(len(X)), -NZ], 1)); road_d = road_height(X)[1]; n1, n2 = noise(X, 7, 1), noise(X, 19, 2)
    cx, cz = np.floor((c[:, 0] + 225) / 75).astype(int), np.floor((c[:, 1] + 254) / 75).astype(int)
    for k in sorted(set(zip(cx, cz))):
        M = Mesh(); mk = (cx == k[0]) & (cz == k[1]); hard_only = True
        for rg in np.unique(reg[mk]):
            t = T[mk & (reg == rg)]; u, inv = np.unique(t, return_inverse=True); x = X[u]; n = len(u); col = np.zeros((n, 4)); lay = np.zeros(n)
            if rg == '':
                y = FH[u]; nn = NF[u]; col[:, 0] = 1; steep = 1 - nn[:, 1]; wood = smooth((-124 - x[:, 1]) / 4) * smooth((x[:, 1] + 153) / 4); wood = np.maximum(wood, np.where((x[:, 0] < -140) & (x[:, 1] > -200), .75, 0) * smooth(n1[u] * 2)); vg = 1 - smooth((road_d[u] - .5) / 1.3); sw = np.zeros(n)
                b = road_height(x)[2]
                for i, nm in enumerate(ORDER): q, l = ROADS[nm].project(x); sw = np.where(b == i, np.where(l > 0, ROADS[nm].side['right'], ROADS[nm].side['left']), sw)
                vg = np.where(sw > 0, 0, vg); rail = smooth((5 - np.abs(x[:, 1] + 209)) / 2.0) * (np.abs(x[:, 1] + 209) < 5); dirt = np.clip(smooth((n2[u] - .62) / .15) * .7 + smooth(steep / .12 - 1.2) * .6, 0, .9)
                dirt = dirt * (1 - wood); col[:, 3] = wood * .9; col[:, 1] = dirt; col[:, 0] = 1 - dirt - col[:, 3]; g = np.maximum(vg, rail); col = col * (1 - g[:, None]); col[:, 2] = g
            else:
                pid = rg[:2]; p = PLOTS[pid]; y = np.full(n, float(p['floor'])) + (yard_drop(x) if rg == 'A1g' else 0); nn = np.tile([0., 1, 0], (n, 1)); w, h = FLOOR[pid]; col[:] = w; lay[:] = HARD[h]; e = np.minimum(np.minimum(x[:, 0] - p['x'][0], p['x'][1] - x[:, 0]), np.minimum(x[:, 1] - p['z'][0], p['z'][1] - x[:, 1])); s = np.clip(1.35 - .8 * n1[u] + .5 * (n2[u] - .5), .3, 1.5)[:, None]
                col[:, :3] = np.clip(col[:, :3] * (s if sum(w) < .9 else 1), 0, 1)
                if pid == 'I6': near = smooth(1 - np.abs(x[:, 1] + 186) / 4); col[:, 2] = np.clip(col[:, 2] + .1 * near, 0, 1)
            lot = rg != '' and pid in LM.AT; D = np.stack([lay, np.full(n, float(lot))], 1); M.V.append(np.stack([x[:, 0], y, x[:, 1]], 1)); M.N.append(nn); M.U.append(LM.uv(pid, x) if lot else x.copy()); M.D.append(D); M.C.append(col); M.T.append(inv.reshape(-1, 3) + M.n); M.n += n
        out.append((f'ground_{k[0]}_{k[1]}', M, 'town_ground', dict(shadow=0)))
        kinds = np.array([SURF[r[:2]] if r else ('grass', .6) for r in reg[mk]], dtype=object); tm = T[mk]; rm = reg[mk]
        for kd in sorted(set(map(tuple, kinds))):
            K = Mesh()
            for rg in np.unique(rm[[tuple(a) == kd for a in kinds]]): t = tm[rm == rg]; u, inv = np.unique(t, return_inverse=True); y = FH[u] if rg == '' else np.full(len(u), float(PLOTS[rg[:2]]['floor'])) + (yard_drop(X[u]) if rg == 'A1g' else 0.); K.add(np.stack([X[u][:, 0], y, X[u][:, 1]], 1), inv.reshape(-1, 3), (0, 1, 0))
            out.append((f'hidden_ground_{kd[0]}_{k[0]}_{k[1]}', K, 'town_ground', dict(col='mesh', surface=kd[0], grip=kd[1], hidden=1)))
    walls(out); paths(out); return X, T

SURF = {}  # what a plot feels like underfoot
for k, (w, h) in FLOOR.items(): SURF[k] = ('grass', .6) if w[0] > .5 else ('gravel', .72) if w[1] + w[2] > .5 else ('asphalt' if h.startswith('asphalt') else 'concrete', 1.0)

def level_outside(X, own):
    """Height just outside a plot edge: another plot's floor, a sidewalk, or free ground."""
    o = plot_of(X); y = free_height(X); ry, rd, best = road_height(X); side = np.zeros(len(X))
    for i, nm in enumerate(ORDER): q, l = ROADS[nm].project(X); side = np.where(best == i, np.where(l > 0, ROADS[nm].side['right'], ROADS[nm].side['left']), side)
    y = np.where(rd < side + .3, ry + CURB + .02 * side, y); on = np.zeros(len(X), bool)
    for i, a in enumerate(o):
        if a and a != own: y[i] = PLOTS[a]['floor']; on[i] = True
    for n in PATHS: py, d = path_at(n, X); y = np.where(d <= 0, np.nan, y)
    return y, on, rd < side + .3

ENDS = []  # where a low edge stops: at the corner of a plot two of them leave a notch
WALLS = []  # (a, b, bottom, top, outward normal of the visible face): for props and collision
def walls(out):
    done = set(); M = Mesh(5); C = []
    for p in P['plots']:
        x0, x1, z0, z1 = *p['x'], *p['z']; f = p['floor']
        for a, b, nrm in [((x0, z0), (x1, z0), (0, -1)), ((x1, z0), (x1, z1), (1, 0)), ((x1, z1), (x0, z1), (0, 1)), ((x0, z1), (x0, z0), (-1, 0))]:
            a, b, nrm = np.array(a, float), np.array(b, float), np.array(nrm, float); L = np.linalg.norm(b - a); n = max(1, int(round(L / 1.5))); S = np.linspace(0, 1, n + 1); Q = a + (b - a) * S[:, None]; y, other, walk = level_outside(np.clip(Q, [x0 + .02, z0 + .02], [x1 - .02, z1 - .02]) + nrm * .3, p['id'])
            run = []
            def flush():
                nonlocal run
                if len(run) > 1: wall_run(M, C, run, nrm, f, p['id'][0] in 'BCDE')
                run = []
            for i in range(n + 1):
                if np.isnan(y[i]) or (other[i] and p['id'] > plot_of((Q[i] + nrm * .3)[None])[0]) or p['build'] == 'far': flush(); continue
                run.append((Q[i], y[i]))
            flush()
    for i, (c, a0, a1, nm, tint) in enumerate(ENDS):
        for c2, b0, b1, *_ in ENDS[:i]:
            if np.abs(c - c2).max() > .01 or np.linalg.norm(a0 - b0) < .02 or np.linalg.norm(a0 - b0) > .9: continue
            M.mat(nm, tint); t = [a0, b0, (a1 + b1) / 2]; n = np.cross(t[1] - t[0], t[2] - t[0]); M.poly(t if n[1] > 0 else t[::-1])
    out.append(('walls', M, 'town_solid', dict(boxes=C)))

def wall_run(M, C, run, nrm, f, town=False):
    """One side of a plot. High steps get a stone wall with a coping, low ones an edging stone."""
    n3 = np.array([nrm[0], 0, nrm[1]]); i = 0
    while i < len(run) - 1:
        kind = lambda k: (abs(run[k][1] - f) > STEP or abs(run[k + 1][1] - f) > STEP, run[k][1] + run[k + 1][1] > 2 * f)  # high or low, and which side is the upper one: a sloping sidewalk can pass the floor's height on its way
        hi = kind(i)[0]; j = i + 1
        while j < len(run) - 1 and kind(j) == kind(i): j += 1
        seg = run[i:j + 1]; A = np.array([[q[0], y, q[1]] for q, y in seg]); F = A.copy(); F[:, 1] = f; up = A[:, 1].mean() > f  # outside is higher: the wall faces into the plot
        if np.abs(A[:, 1] - f).max() < .012: i = j; continue
        face = -n3 if up else n3; lo, hi2 = (F, A) if up else (A, F); hi2 = np.maximum(hi2, lo); d = A[-1] - A[0]; L = np.linalg.norm(d[[0, 2]]); u = np.linalg.norm((A - A[0])[:, [0, 2]], axis=1)
        if not hi:
            M.mat('concrete_old', (.62, .61, .58)) if town else M.mat('soil', (.46, .42, .34)); dh = np.maximum(hi2[:, 1] - lo[:, 1], 0)[:, None]; P0, P1 = lo + face * np.minimum(.05 + 1.3 * dh, .30) - [0, .012, 0], hi2 + [0, .003, 0] - face * .03  # a crumbled edge, not a cut
            for k in (0, -1): ENDS.append((np.round(seg[k][0], 2), P0[k], P1[k], M.name, M.tint))
            for k in range(len(seg) - 1):
                q = [P0[k], P0[k + 1], P1[k + 1], P1[k]]; q = q if np.cross(q[1] - q[0], q[3] - q[0]) @ face > 0 else q[::-1]; M.quad(*q, uv=(u[k], 0))
        else:
            t = .38; M.mat('stone', (.78, .77, .74)); bk = -face * t  # wall stands on the higher ground's side of the line
            for k in range(len(seg) - 1):
                a, b, c, e = lo[k] - [0, .5, 0], lo[k + 1] - [0, .5, 0], hi2[k + 1] + [0, .16, 0], hi2[k] + [0, .16, 0]; q = [a, b, c, e]; fl = np.cross(b - a, e - a) @ face > 0; q = q if fl else [b, a, e, c]; M.quad(*q, uv=(u[k] if fl else -u[k + 1], a[1])); q = [x + bk for x in ([b, a, e, c] if fl else [a, b, c, e])]; M.quad(*q, uv=(u[k], a[1]))
                with M.using('concrete', (.86, .85, .82)): M.beam(e + bk / 2 + [0, .04, 0], c + bk / 2 + [0, .04, 0], t + .10, .09, .015)
                WALLS.append((a, b, hi2[k:k + 2, 1].mean(), face)); m = (a + b) / 2 + bk / 2; top = max(c[1], e[1]) + .08; bot = min(a[1], b[1]); s = [t, top - bot, np.linalg.norm(b - a)] if abs(face[0]) > .5 else [np.linalg.norm(b - a), top - bot, t]; C.append([float(v) for v in (m[0], (top + bot) / 2, m[2], *s)])
            for k in (0, -1): q = [lo[k] - [0, .5, 0], lo[k] - [0, .5, 0] + bk, hi2[k] + [0, .16, 0] + bk, hi2[k] + [0, .16, 0]]; e = (A[0] - A[-1]) * (1 if k == 0 else -1); M.quad(*(q if np.cross(q[1] - q[0], q[3] - q[0]) @ e > 0 else [q[1], q[0], q[3], q[2]]))
        i = j

def paths(out):
    # The Steps: ramps and four flights, collision is a ramp
    M = Mesh(9); K = Mesh(); p = PATHS['the_steps']; Q = p['points']; w = p['width'] / 2; x = Q[0][0]; st = {s['segment']: s for s in p['stairs']}; boxes = []
    for i in range(len(Q) - 1):
        z0, y0, z1, y1 = Q[i][1], Q[i][2], Q[i + 1][1], Q[i + 1][2]
        K.mat('concrete'); K.quad([x - w, y0, z0], [x + w, y0, z0], [x + w, y1, z1], [x - w, y1, z1])
        if i in st:
            s = st[i]; n = s['risers']; rise = (y1 - y0) / n; tr = (z0 - z1) / (n - 1)
            for k in range(n):
                zf = z0 - k * tr; y = y0 + (k + 1) * rise; M.mat('concrete', (.80, .79, .76)); zb = zf - tr - .02 if k < n - 1 else zf - .30; M.box(x - w + .18, y - rise - .02, zb, x + w - .18, y, zf, .012, 'xXYZ')
                M.mat('plain', (.62, .60, .55)); M.box(x - w + .2, y - .001, zf - .055, x + w - .2, y + .003, zf - .012, .001, 'YZz')
            for sx in (-1, 1): M.mat('concrete', (.74, .73, .70)); M.extrude([(-z0 - .35, y0 - .4), (-z1 + .35, y1 - .4), (-z1 + .35, y1 + .10), (-z1 + .02, y1 + .10), (-z0 - .05, y0 + .10), (-z0 - .35, y0 + .10)], 0, .18, .01) if False else None
            for sx in (-1, 1):
                xa, xb = (x - w, x - w + .18) if sx < 0 else (x + w - .18, x + w); a = [(z0 + .35, y0 - .4), (z1 - .35, y1 - .4), (z1 - .35, y1 + .12), (z1 + .02, y1 + .12), (z0, y0 + .12 + rise * .4), (z0 + .35, y0 + .12)]
                with M.at(m=np.array([[0, 0, 1, 0], [0, 1, 0, 0], [-1, 0, 0, 0], [0, 0, 0, 1.]])): M.extrude([(-z, y) for z, y in a], xa, xb, .012)
        else:
            n = max(1, round((z0 - z1) / 2.0))
            for k in range(n):
                a, b = k / n, (k + 1) / n; za, zb, ya, yb = z0 + (z1 - z0) * a, z0 + (z1 - z0) * b, y0 + (y1 - y0) * a, y0 + (y1 - y0) * b; M.mat('concrete', (.80, .79, .76))
                M.quad([x - w, ya, za - .006], [x + w, ya, za - .006], [x + w, yb, zb + .006], [x - w, yb, zb + .006], uv=(0, k * 2.0)); M.quad([x - w, ya - .02, za], [x + w, ya - .02, za], [x + w, ya, za - .006], [x - w, ya, za - .006]); M.quad([x - w, yb, zb + .006], [x + w, yb, zb + .006], [x + w, yb - .02, zb], [x - w, yb - .02, zb])
            for sx in (-1, 1):  # edge of the slab, goes into the grass
                a = [x + sx * w, y0, z0]; b = [x + sx * w, y1, z1]; q = [np.array(a) - [0, .5, 0], np.array(b) - [0, .5, 0], np.array(b), np.array(a)]; M.mat('concrete', (.7, .69, .66)); M.quad(*(q if sx > 0 else [q[1], q[0], q[3], q[2]]))
    # handrails, both sides, along the whole climb
    M.mat('plain', '#5C6468', decay=.45); off = [(z, y) for _, z, y in Q if z < -20]
    for sx in (-1, 1):
        for i in range(1, len(Q) - 1):
            if i not in st: continue
            z0, y0, z1, y1 = Q[i][1], Q[i][2], Q[i + 1][1], Q[i + 1][2]; X = x + sx * (w - .09); pts = [(X, y0 + .55, z0 + .42), (X, y0 + .97, z0 + .42), (X, y0 + 1.02, z0 + .1), (X, y1 + .98, z1 + .05), (X, y1 + .98, z1 - .45), (X, y1 + .52, z1 - .45)]; M.tube(pts, .021, 8, bend=.09)
            for t in (0, .5, 1): zz = z0 + .05 + (z1 - z0 - .1) * t; yy = y0 + (y1 - y0) * t; M.tube([(X, yy + .08, zz), (X, yy + 1.0, zz)], .017, 6)
            M.tube([(X, y0 + .52, z0 + .1), (X, y1 + .50, z1 - .45)], .015, 6)
    out.append(('the_steps', M, 'town_solid', dict(boxes=boxes))); out.append(('hidden_steps', K, 'town_solid', dict(col='mesh', surface='concrete', grip=1.0, hidden=1)))
    M = Mesh(11); K = Mesh(); p = PATHS['back_lane']; Q = np.array(p['points'], float); L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(Q[:, :2], axis=0), axis=1))]); s = np.arange(0, L[-1], 1.5); s = np.append(s, L[-1]); C = np.stack([np.interp(s, L, Q[:, i]) for i in range(3)], 1); t = unit(np.gradient(C[:, :2], axis=0)); nn = np.stack([-t[:, 1], t[:, 0]], 1); w = p['width'] / 2
    l = np.stack([C[:, 0] - nn[:, 0] * w, C[:, 2], C[:, 1] - nn[:, 1] * w], 1); r = np.stack([C[:, 0] + nn[:, 0] * w, C[:, 2], C[:, 1] + nn[:, 1] * w], 1); M.mat('concrete', (.78, .77, .73)); UV = lambda o: np.stack([np.stack([s, np.full(len(s), 0.)], 1), np.stack([s, np.full(len(s), 2.4)], 1)]) / M.tile
    M.grid(np.stack([r, l]), UV(0)); K.mat('concrete'); K.grid(np.stack([r, l])); dn = np.array([0, .4, 0]); M.grid(np.stack([r - dn, r])); M.grid(np.stack([l, l - dn])); M.mat('plain', '#5C6468', decay=.5)
    rail = l + [0, .95, 0]; M.tube(rail[1:-1] + np.c_[nn[1:-1, 0], np.zeros(len(nn) - 2), nn[1:-1, 1]] * .08, .02, 7)
    for i in range(1, len(l) - 1, 1): M.tube([l[i] + np.array([nn[i, 0], 0, nn[i, 1]]) * .08 - [0, .1, 0], rail[i] + np.array([nn[i, 0], 0, nn[i, 1]]) * .08], .016, 6)
    out.append(('back_lane', M, 'town_solid', dict(shadow=0))); out.append(('hidden_lane', K, 'town_solid', dict(col='mesh', surface='concrete', grip=1.0, hidden=1)))
