"""Carriageways, curbs and sidewalks. All strips and corner fillets go through one constrained triangulation, heights come from plan.road_height()."""
import math
import numpy as np
from plan import *
import roadmap
from tk import Mesh, LAYERS, unit

# where a curb is dropped for cars: road, side, middle (world x, or z on Market Street), half width
def drops():
    D = [('harbor_road', 'left', 2.5, 10.5), ('harbor_road', 'left', 66, 8), ('harbor_road', 'left', 95, 4), ('harbor_road', 'left', 121, 4), ('harbor_road', 'left', -132, 9), ('harbor_road', 'left', -25.5, 3),
         ('harbor_road', 'right', -21, 2.6), ('harbor_road', 'right', 8, 3.4), ('harbor_road', 'right', 37, 2.2), ('caulkers_row', 'left', -100, 3), ('caulkers_row', 'left', -14, 13), ('caulkers_row', 'right', -14, 4),
         ('railside', 'right', -104, 6), ('railside', 'right', -72, 5), ('railside', 'right', -37, 9), ('railside', 'right', 16, 29), ('railside', 'right', 82, 5), ('railside', 'right', 138, 6), ('railside', 'right', -134, 3)]
    for p in P['plots']:
        s = sorted(q['at'][0] for q in P['spots'] if q['plot'] == p['id'] and q['id'].startswith('caulkers'))
        if not s: continue
        groups = [[s[0]]]
        for x in s[1:]: groups[-1].append(x) if x - groups[-1][-1] < 5 else groups.append([x])
        for g in groups: D.append(('caulkers_row', 'left' if p['z'][0] < -95 else 'right', (g[0] + g[-1]) / 2, (g[-1] - g[0]) / 2 + 1.7))
    out = []
    for r, side, c, h in D: q = 17 - c if r == 'market_street' else c - ROADS[r].P0[0][0]; out.append((r, 1 if side == 'right' else -1, q, h))
    return out
DROPS = drops()
def dropped(road, sg, q):
    f = np.zeros(np.shape(q))
    for r, s, c, h in DROPS:
        if r == road: f = np.maximum(f, np.where(np.sign(sg) == s, smooth((h + .9 - np.abs(q - c)) / .9), 0))
    return f

def fillet(minor, end, major, skip=()):
    r, R = ROADS[minor], ROADS[major]; q = 0 if end == 0 else r.length; e = r.at(np.array(q)); dm = r.dir(np.array(q)) * (1 if end == 0 else -1); Q, _ = R.project(e[None]); Q = float(np.clip(Q[0], 0, R.length)); t = R.dir(np.array(Q)); n = np.array([-t[1], t[0]]); sg = np.sign(dm @ n); c = R.at(np.array(Q)) + n * sg * float(R.half(np.array(Q))); out = []
    for side in (-1, 1):
        if side in skip: continue
        nm = np.array([-dm[1], dm[0]]) * side; p0 = e + nm * float(r.half(np.array(q))); b = t * np.sign(nm @ t)
        A = np.stack([dm, -t], 1); k = np.linalg.solve(A, c - p0); C = p0 + dm * k[0]; cos = np.clip(dm @ b, -1, 1); th = math.acos(cos); L = RJ / math.tan(th / 2); m = unit(dm + b); O = C + m * RJ / math.sin(th / 2); Ta, Tb = C + dm * L, C + b * L
        a0 = math.atan2(*(Ta - O)[::-1]); a1 = math.atan2(*(Tb - O)[::-1]); da = (a1 - a0 + math.pi) % (2 * math.pi) - math.pi; arc = [O + RJ * np.array([math.cos(a0 + da * i / 8), math.sin(a0 + da * i / 8)]) for i in range(9)]; out.append([C] + arc)
    return out

def carriage():
    """Triangulated carriageways: points (n, 2) and triangles."""
    from mathutils.geometry import delaunay_2d_cdt; from mathutils import Vector
    V, F = [], []
    def strip(r, S, LAT):
        b = len(V); G = [r.at(np.array(q), np.array(l * float(r.half(np.array(q))))) for q in S for l in LAT]; V.extend(G); k = len(LAT)
        for i in range(len(S) - 1):
            for j in range(k - 1): a = b + i * k + j; F.append([a, a + 1, a + k + 1, a + k])
    for name in ORDER:
        r = ROADS[name]; S = set(np.round(np.arange(0, r.length, 4), 3)) | {round(r.length, 4)}
        for a, b, _ in r.banks: S = {q for q in S if not a - .4 < q < b + .4 or q in (0,)} | set(np.round(np.linspace(a, b, max(3, int((b - a) / 1.6))), 3))
        for n, a, b, *_ in roadmap.SEG:
            if n == name and a > 0: S.add(a)
        if name == 'slip_lane':
            for i in range(1, 24): S |= {round(i * 5 - .012, 3), round(i * 5 + .012, 3)}
            S = {q for q in S if min(abs(q % 5), 5 - q % 5) < .02 or min(abs(q % 5), 5 - q % 5) > .4 or q == round(r.length, 4)}
        S = sorted(S); S = [q for i, q in enumerate(S) if i == 0 or q - S[i - 1] > .015]; strip(r, S, np.linspace(-1, 1, 7 if name == 'slip_lane' else 5) if r.width > 4 else (-1, 0, 1))
    V.extend(np.array(p, float) for p in [(166.5, -204), (174, -204), (174, -196), (166.5, -196)]); n = len(V); F.append([n - 4, n - 3, n - 2, n - 1])
    for m, e, M, skip in [('market_street', 0, 'harbor_road', ()), ('market_street', 1, 'caulkers_row', ()), ('caulkers_row', 1, 'customs_hill', ()), ('customs_hill', 0, 'harbor_road', ()), ('ropewalk_bends', 1, 'harbor_road', ()), ('slip_lane', 0, 'harbor_road', ()), ('slip_lane', 1, 'harbor_road', ()), ('farm_track', 0, 'railside', ())]:
        for p in fillet(m, e, M, skip): b = len(V); V.extend(p); F.append(list(range(b, b + len(p))))
    # inner corner of Railside and Customs Hill
    c = np.array([166.5, -196.0]); O = c + (-RJ, RJ); b = len(V); V.append(c); V.extend(O + RJ * np.array([math.cos(a), math.sin(a)]) for a in np.linspace(-math.pi / 2, 0, 9)); F.append(list(range(b, b + 10)))
    E = []
    for h in HOLES:  # real craters
        o = np.array(h['at'], float); w = h['width'] / 2
        for k in (0, .3, .55, .7, .85, 1.0, 1.15): V.extend([o] if k == 0 else [o + w * k * np.array([math.cos(a), math.sin(a)]) for a in np.linspace(0, 2 * math.pi, 14, endpoint=False) + k])
    def ccw(f): A = np.array([V[i] for i in f]); return f if (np.roll(A[:, 1], -1) * A[:, 0] - np.roll(A[:, 0], -1) * A[:, 1]).sum() > 0 else f[::-1]
    v, e, f, _, _, of = delaunay_2d_cdt([Vector((float(a), float(b))) for a, b in V], E, [ccw(x) for x in F], 1, 1e-4, True)
    X = np.array([tuple(p) for p in v]); T = np.array([t for t, o in zip(f, of) if len(o)]); a = X[T]; area = ((a[:, 1] - a[:, 0])[:, 0] * (a[:, 2] - a[:, 0])[:, 1] - (a[:, 1] - a[:, 0])[:, 1] * (a[:, 2] - a[:, 0])[:, 0]) / 2
    T = T[np.abs(area) > 1e-6]; T = np.where((area[np.abs(area) > 1e-6] > 0)[:, None], T[:, ::-1], T); return X, T  # x east, z south: clockwise on paper is up

def loops(T):
    """Boundary loops of a triangulation, in order."""
    e = {}
    for t in T:
        for i in range(3): a, b = int(t[i]), int(t[(i + 1) % 3]); e[(a, b)] = 1
    out = {}; [out.setdefault(a, []).append(b) for a, b in e if (b, a) not in e]; L = []
    while out:
        s = next(iter(out)); c = [s]; k = s
        while True:
            n = out[k].pop(); 
            if not out[k]: del out[k]
            if n == s: break
            c.append(n); k = n
        L.append(c)
    return L

def normals(X, eps=.2):
    d = np.array([[eps, 0], [0, eps]]); hx = (road_height(X + d[0])[0] - road_height(X - d[0])[0]) / (2 * eps); hz = (road_height(X + d[1])[0] - road_height(X - d[1])[0]) / (2 * eps); return unit(np.stack([-hx, np.ones(len(X)), -hz], 1))

def edge_lines(X, T):
    """Curb lines: list of dicts with points going round every loop, sidewalk width, curb drop and direction outward."""
    out = []
    for L in loops(T):
        A = X[L]; keep = [0]
        for i in range(1, len(A)):
            if np.linalg.norm(A[i] - A[keep[-1]]) > .06: keep.append(i)
        A = A[keep]; B = np.roll(A, -1, 0); Q = []
        for a, b in zip(A, B):
            l = np.linalg.norm(b - a); n = max(1, int(math.ceil(l / 1.25))); Q += [a + (b - a) * i / n for i in range(n)]
        Q = np.array(Q); n = len(Q); d = unit(np.roll(Q, -1, 0) - Q); nr = np.stack([d[:, 1], -d[:, 0]], 1); m = unit(nr + np.roll(nr, 1, 0)); m = m / np.maximum((m * nr).sum(1, keepdims=True), .5)
        Y, dist, best = road_height(Q); w = np.zeros(n); f = np.zeros(n); sd = np.zeros(n); qq = np.zeros(n)
        mid = Q
        for i, name in enumerate(ORDER):
            r = ROADS[name]; k = best == i
            if not k.any(): continue
            q, l = r.project(mid); s = np.where(l > 0, r.side['right'], r.side['left']); end = (q < .05) | (q > r.length - .05); end &= np.abs(l) < r.half(q) - .1; s = np.where(end, 0, s); w[k] = s[k]; f[k] = dropped(name, l, q)[k]; sd[k] = np.sign(l[k]); qq[k] = q[k]
        step = np.linalg.norm(np.roll(Q, -1, 0) - Q, axis=1)
        for _ in range(5): w = np.where(np.minimum(np.roll(w, 1), np.roll(w, -1)) == w, w, .25 * np.roll(w, 1) + .5 * w + .25 * np.roll(w, -1))
        # outward must point away from the road
        t = road_height(Q + m * .3)[1] - road_height(Q - m * .3)[1]; m = m if t.sum() > 0 else -m
        out.append(dict(P=Q, Y=Y, out=m, w=w, drop=f, road=best, side=sd, q=qq, S=np.concatenate([[0], np.cumsum(step)[:-1]]), left=t.sum() > 0))
    return out

PLOT_EDGE = ('A1', 'A2', 'A3', 'A4', 'B1', 'B2', 'B3', 'D1', 'C1', 'F1', 'N1', 'N2', 'N3', 'N4', 'N5', 'S1', 'S2', 'S3', 'S4', 'S5', 'H0', 'H1', 'E1', 'E2')
def outer_height(e):
    """Back edge of the sidewalk: 2% up from the curb, or exactly the plot's floor where that is close."""
    y = e['Y'] + CURB + .02 * e['w']; p = plot_of(e['P'] + e['out'] * (e['w'] + .25)[:, None]); t = y.copy()
    for i, a in enumerate(p):
        if a in PLOT_EDGE and abs(PLOTS[a]['floor'] - y[i]) < .32: t[i] = PLOTS[a]['floor']
        elif a and e['drop'][i] > 0: t[i] = y[i] + np.clip(PLOTS[a]['floor'] - y[i], -.2, .2)
    for _ in range(3): t = .25 * np.roll(t, 1) + .5 * t + .25 * np.roll(t, -1)
    return t

def build(out):
    """Fills `out` with (node name, Mesh, material, props)."""
    X, T = carriage(); N = normals(X, .2); Y, _, _ = road_height(X); c = X[T].mean(1); own, S, L = owner(c); best = road_height(c)[2]; own = np.where(own < 0, best, own)
    grip = {'dirt_ruts': ('gravel', .72), 'concrete_ribbed': ('concrete', 1.0), 'concrete_slabs_broken': ('concrete', 1.0), 'setts_under_asphalt': ('asphalt', .97)}; lines = edge_lines(X, T)
    KIND = {'asphalt_old': 0, 'asphalt_trenched': .1, 'asphalt_coarse': .2, 'asphalt_leaves': .3, 'concrete_ribbed': .4, 'concrete_slabs_broken': .5, 'setts_under_asphalt': .6, 'dirt_ruts': .7}
    for i, name in enumerate(ORDER):
        r = ROADS[name]; m = own == i; q, _ = r.project(c[m]); seg = roadmap.seg_of(name, q); chunk = np.floor(q / 60).astype(int); surf, g = grip.get(r.surface, ('asphalt', 1.0)); TT = T[m]
        for k in np.unique(chunk):
            M = Mesh(); 
            for sgm in np.unique(seg[chunk == k]):
                t = TT[(chunk == k) & (seg == sgm)]; u, inv = np.unique(t, return_inverse=True); x = X[u]; qv, lv = r.project(x); y = Y[u]
                V = np.stack([x[:, 0], y, x[:, 1]], 1); nn = N[u]
                if name == 'slip_lane': nn = normals(x, .03)
                M.V.append(V); M.N.append(nn); M.U.append(np.stack([lv, qv], 1)); M.D.append(roadmap.uv(np.full(len(u), sgm), qv, lv)); C = np.ones((len(u), 4)); C[:, 0] = KIND[r.surface]; C[:, 1] = np.clip((r.half(qv) - np.abs(lv)) / 2, 0, 1); C[:, 2] = r.fall(qv) * 10; M.C.append(C); M.T.append(inv.reshape(-1, 3) + M.n); M.n += len(u)
            out.append((f'road_{name}_{k}', M, 'town_road', dict(col='mesh', surface=surf, grip=g, shadow=0)))
    # curbs and sidewalks
    for li, e in enumerate(lines):
        n = len(e['P']); w = e['w']; on = w > .02; yo = outer_height(e); Yg = e['Y']; hc = (CURB * (1 - e['drop']) + DROPPED * e['drop']) * smooth(w / 1.0); k = smooth(w / .8)
        # profile: (distance outward, height, normal outward, normal up, layer)
        for a in range(0, n):
            pass
        idx = np.arange(n); nx = np.roll(idx, -1); segs = idx[on | on[nx]]
        if not len(segs): continue
        Pp, O = e['P'], e['out']; hin = Yg + hc; back = np.maximum(w - .12, .16)
        ring = lambda d, y: np.stack([Pp[:, 0] + O[:, 0] * d, y, Pp[:, 1] + O[:, 1] * d], 1)
        f = lambda d: (d - .16) / np.maximum(w - .16, .05); yy = lambda d: hin + .004 + (yo - hin - .004) * np.clip(f(d), 0, 1)
        prof = [('curb', ring(np.full(n, -.004), Yg - .10), ring(np.full(n, .0), hin - .018 * k), -1), ('curb', ring(np.full(n, .0), hin - .018 * k), ring(np.full(n, .02), hin), -.5), ('curb', ring(np.full(n, .02), hin), ring(np.full(n, .15), hin + .003), 0),
                ('paving', ring(np.full(n, .15), yy(.16) - .003), ring(back, yy(back) - .001), 0), ('curb', ring(back, yy(back) + .002), ring(w, yo + .004), 0), ('curb', ring(w, yo + .004), ring(w + .002, yo - .30), 1)]
        S = e['S'].copy(); wrap = S[-1] + np.linalg.norm(Pp[0] - Pp[-1]); chunks = {}
        for s in segs: p = Pp[s]; chunks.setdefault((ORDER[e['road'][s]], int(np.floor(p[0] / 60)), int(np.floor(p[1] / 60))), []).append(s)
        for key, ids in chunks.items():
            M = Mesh(); M.foot = float(Yg.min()) - 6.0; ids = np.array(ids); j = nx[ids]
            for layer, A, B, face in prof:
                M.mat(layer, (1, 1, 1)); a, b, c2, d = A[ids], A[j], B[j], B[ids]; sj = np.where(j == 0, wrap, S[j]); o3 = np.stack([O[:, 0], np.zeros(n), O[:, 1]], 1)
                nrm = lambda i: unit(o3[i] * face + np.array([0, 1 - abs(face) if abs(face) < 1 else 0, 0])[None]) if face else np.tile([0., 1, 0], (len(i), 1))
                wa = np.zeros(n) if face == -1 else np.linalg.norm((B - A), axis=1); oa = np.full(n, {'paving': 0.}.get(layer, .3)); tl = LAYERS[layer][1]; uv = [np.stack([S[ids], oa[ids]], 1), np.stack([sj, oa[j]], 1), np.stack([sj, oa[j] + wa[j]], 1), np.stack([S[ids], oa[ids] + wa[ids]], 1)]
                Vv = np.stack([a, b, c2, d], 1).reshape(-1, 3); Nn = np.stack([nrm(ids), nrm(j), nrm(j), nrm(ids)], 1).reshape(-1, 3); U = np.stack(uv, 1).reshape(-1, 2) / tl; q = np.arange(len(ids)) * 4; t = np.stack([np.stack([q, q + 1, q + 2], 1), np.stack([q, q + 2, q + 3], 1)], 1).reshape(-1, 3)
                g3 = np.cross(Vv[t[:, 1]] - Vv[t[:, 0]], Vv[t[:, 2]] - Vv[t[:, 0]]); s = (g3 * Nn[t[:, 0]]).sum()
                M.add(Vv, t if s > 0 else t[:, ::-1], Nn, U)
                M.C[-1][:, 3] = .15
            out.append((f'walk_{li}_{key[0]}_{key[1]}_{key[2]}'.replace('-', 'm'), M, 'town_solid', dict(col='mesh', surface='concrete', grip=1.0, shadow=0)))
    return X, T, lines
