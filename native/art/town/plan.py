"""The plan as functions: where a road is, how high the ground is, what a plot is made of. Everything comes from world/town/plan.json.
Heights are the crown of the road, crossfall, banking, plot floors, stairs and free ground, all through `height()`."""
import json, os, math
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.normpath(os.path.join(HERE, '..', '..'))
P = json.load(open(os.path.join(ROOT, 'world', 'town', 'plan.json'), encoding='utf8'))
CURB = P['curb']['height']; DROPPED = P['curb']['dropped']; RJ = P['curb']['junction_radius']; SEA = P['sea']['level']
PLOTS = {p['id']: p for p in P['plots']}; SPOTS = {s['id']: s for s in P['spots']}
smooth = lambda t: (lambda x: x * x * (3 - 2 * x))(np.clip(t, 0, 1))

class Road:
    def __init__(s, r):
        s.id = r['id']; s.d = r; s.width = r['width']; s.cf = r['crossfall'] / 100; s.side = r['sidewalks']; s.surface = r['surface']
        pts = np.array([p[:2] for p in r['points']], float); el = [p[2] for p in r['points']]; corners = {c['point']: c for c in r['corners']}
        path, key = [pts[0]], [(0, None)]  # key: (index in path, elevation) of the points that carry an elevation
        marks = [(0, el[0])]; s.banks = []
        for i in range(1, len(pts)):
            if i in corners:
                c = corners[i]; o = np.array(c['center']); a, b = np.array(c['arc_from']), np.array(c['arc_to']); a0 = math.atan2(*(a - o)[::-1]); a1 = math.atan2(*(b - o)[::-1]); da = (a1 - a0 + math.pi) % (2 * math.pi) - math.pi
                n = max(6, int(abs(da) * c['radius'] / 1.0)); i0 = len(path)
                for k in range(n + 1): t = a0 + da * k / n; path.append(o + c['radius'] * np.array([math.cos(t), math.sin(t)]))
                marks.append((i0 + n / 2, el[i])); s.banks.append((i0, i0 + n, c['bank'] / 100 * (1 if da > 0 else -1)))  # da > 0: turning right (z is south)
            else: path.append(pts[i]); marks.append((len(path) - 1, el[i]))
        P0 = np.array(path); L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P0, axis=0), axis=1))]); s.length = L[-1]
        at = lambda i: np.interp(i, np.arange(len(L)), L); s.es = np.array([at(i) for i, _ in marks]); s.ee = np.array([e for _, e in marks])
        s.P0, s.L = P0, L; s.lo, s.hi = P0.min(0), P0.max(0); s.memo = {}; s.banks = [(L[a], L[b], k) for a, b, k in s.banks]
        g = np.arange(-20, s.length + 20.01, .5); e = s._lin(g); k = np.ones(21) / 21; s.gs = g; s.ge = np.convolve(np.pad(e, 10, mode='reflect', reflect_type='odd'), k, 'valid')
        s.secs = r.get('sections', [])
    def _lin(s, q):
        e = np.interp(q, s.es, s.ee); a = (s.ee[1] - s.ee[0]) / (s.es[1] - s.es[0]); b = (s.ee[-1] - s.ee[-2]) / (s.es[-1] - s.es[-2])
        return np.where(q < 0, s.ee[0] + a * q, np.where(q > s.length, s.ee[-1] + b * (q - s.length), e))
    def crown(s, q): return np.interp(q, s.gs, s.ge)
    def at(s, q, lat=0.0):
        """Point(s) at distance q and lateral offset (right positive)."""
        q = np.asarray(q, float); i = np.clip(np.searchsorted(s.L, q, 'right') - 1, 0, len(s.L) - 2); t = (q - s.L[i]) / (s.L[i + 1] - s.L[i]); p = s.P0[i] + (s.P0[i + 1] - s.P0[i]) * t[..., None]; d = s.dir(q); return p + np.stack([-d[..., 1], d[..., 0]], -1) * np.asarray(lat, float)[..., None]
    def dir(s, q):
        q = np.asarray(q, float); D = np.diff(s.P0, axis=0); D = D / np.linalg.norm(D, axis=1, keepdims=True); mid = (s.L[1:] + s.L[:-1]) / 2; d = np.stack([np.interp(q, mid, D[:, 0]), np.interp(q, mid, D[:, 1])], -1); return d / np.linalg.norm(d, axis=-1, keepdims=True)
    def project(s, X):
        """Distance along and lateral offset of points (n, 2). Beyond the ends the first and last piece go on straight."""
        X = np.asarray(X, float).reshape(-1, 2); key = (len(X), X[:64].tobytes(), X[-64:].tobytes(), float(X.sum()))
        if key in s.memo: return s.memo[key]
        near = np.all((X > s.lo - 16) & (X < s.hi + 16), 1); S, T = np.zeros(len(X)), np.full(len(X), 99.); c = np.clip(X, s.lo, s.hi)
        if near.any(): S[near], T[near] = s._project(X[near])
        if len(s.memo) > 24: s.memo.clear()
        s.memo[key] = (S, T); return S, T
    def _project(s, X):
        A = s.P0[:-1]; D = np.diff(s.P0, axis=0); l = np.linalg.norm(D, axis=1); U = D / l[:, None]; best = np.full(len(X), 1e18); S = np.zeros(len(X)); T = np.zeros(len(X)); n = len(A)
        for i in range(n):
            v = X - A[i]; t = v @ U[i]; lo = -1e9 if i == 0 else 0; hi = 1e9 if i == n - 1 else l[i]; t = np.clip(t, lo, hi); q = v - t[:, None] * U[i]; d = (q * q).sum(1); m = d < best; best[m] = d[m]; S[m] = s.L[i] + t[m]; T[m] = (np.sqrt(d) * np.sign(U[i][0] * v[:, 1] - U[i][1] * v[:, 0] + 1e-12))[m]
        return S, T
    def half(s, q):
        w = np.full(np.shape(q), s.width / 2)
        if s.id == 'ropewalk_bends': w = 4 - .5 * smooth(np.asarray(q) / 14)  # Railside is a meter wider
        return w
    def bank(s, q):
        """(weight, slope to the right)"""
        q = np.asarray(q, float); w = np.zeros_like(q); k = np.zeros_like(q)
        for a, b, v in s.banks: x = smooth(1 - np.maximum(np.maximum(a - q, q - b), 0) / 12); k = np.where(x > w, v, k); w = np.maximum(w, x)
        return w, k
    def fall(s, q):
        c = np.full(np.shape(q), s.cf)
        for z in s.secs:
            x = s.at(q)[..., 0 if z['axis'] == 'x' else 1]; w = smooth((np.minimum(x - z['from'], z['to'] - x) + 5) / 10); c = c * (1 - w) + z['crossfall'] / 100 * w
        return c
    def surf(s, q, lat):
        """Height of the road surface."""
        w, k = s.bank(q); return s.crown(q) - np.abs(lat) * s.fall(q) * (1 - w) - w * k * lat

ROADS = {r['id']: Road(r) for r in P['roads']}
ORDER = ['harbor_road', 'customs_hill', 'railside', 'ropewalk_bends', 'caulkers_row', 'market_street', 'slip_lane', 'farm_track']  # who gives way: later ones bend to earlier ones
HOLES = P['test_loop']['slip_lane']['holes']
def slabs(q, x):
    """Slip Lane: broken slabs, each tilted its own way, 5 m long. The step at the joint is what the wheels feel."""
    i = np.floor(np.asarray(q) / 5.0); f = np.asarray(q) / 5.0 - i; r = np.sin(i * 12.9898) * 43758.5453; r = r - np.floor(r); return (f - .5) * (.012 + .014 * r) * np.where(r > .3, 1, -1) + (r - .5) * .012
def holes(X):
    d = np.zeros(len(X))
    for h in HOLES:
        v = X - np.array(h['at']); r = np.linalg.norm(v, axis=1) / (h['width'] / 2); a = np.arctan2(v[:, 1], v[:, 0]); r = r * (1 + .12 * np.sin(a * 3 + h['at'][0]) + .07 * np.sin(a * 5 + 1)); d = np.maximum(d, h['depth'] * smooth((1.0 - r) / .45))
    return d

def along(r, end=0): return ROADS[r].project
def owner(X):
    """Index in ORDER of the road each point lies on, -1 if none, with distance along and offset."""
    X = np.asarray(X, float).reshape(-1, 2); o = np.full(len(X), -1); S = np.zeros(len(X)); L = np.zeros(len(X))
    for i in range(len(ORDER) - 1, -1, -1):
        r = ROADS[ORDER[i]]; q, l = r.project(X); m = (np.abs(l) <= r.half(q) + 1e-3) & (q > -.01) & (q < r.length + .01); o[m] = i; S[m] = q[m]; L[m] = l[m]
    return o, S, L
def road_height(X, limit=None):
    """Height of the carriageway at any point near a road, blended at junctions. Works a little beyond the edges too (sidewalks, verges)."""
    X = np.asarray(X, float).reshape(-1, 2); n = len(X); Y = np.full(n, np.nan); gap = np.full(n, 1e9)
    info = []
    for i, name in enumerate(ORDER):
        r = ROADS[name]; q, l = r.project(X); h = r.half(q); over = np.maximum(np.abs(l) - h, 0); end = np.maximum(np.maximum(-q, q - r.length), 0); d = np.hypot(over, end); info.append((r, q, l, h, d))
    # own surface of every road, then the nearest road wins and gives way to earlier ones within 9 m
    D = np.stack([k[4] for k in info]); E = []
    for r, q, l, h, d in info: E.append(r.surf(np.clip(q, 0, r.length), np.clip(l, -h, h)))
    E = np.stack(E); best = np.argmin(D + np.arange(len(ORDER))[:, None] * 1e-6, 0); Y = E[best, np.arange(n)]
    for i in range(len(ORDER) - 1, -1, -1):
        w = np.where(best > i, 1 - smooth(D[i] / 9.0), 0); Y = Y * (1 - w) + E[i] * w
    j = ORDER.index('slip_lane'); m = best == j
    if m.any(): q = info[j][1]; f = smooth(D[0] / 4); Y[m] += (slabs(q, X[:, 0]) * f)[m] - holes(X[m])
    return Y, D.min(0), best

# ---- free ground
gx, gz = np.array(P['ground']['x'], float), np.array(P['ground']['z'], float); GY = np.array([p[2] for p in P['ground']['points']], float).reshape(len(gz), len(gx))
def lattice(X):
    X = np.asarray(X, float); x = np.clip(X[:, 0], gx[0], gx[-1]); z = np.clip(X[:, 1], gz[0], gz[-1]); i = np.clip(np.searchsorted(gx, x, 'right') - 1, 0, len(gx) - 2); j = np.clip(np.searchsorted(gz, z, 'right') - 1, 0, len(gz) - 2)
    a = (x - gx[i]) / (gx[i + 1] - gx[i]); b = (z - gz[j]) / (gz[j + 1] - gz[j]); return (GY[j, i] * (1 - a) + GY[j, i + 1] * a) * (1 - b) + (GY[j + 1, i] * (1 - a) + GY[j + 1, i + 1] * a) * b
PATHS = {p['id']: p for p in P['footpaths']}
def path_at(pid, X):
    """(height, distance outside the path) for a footpath: a polyline with elevations."""
    p = PATHS[pid]; Q = np.array(p['points'], float); X = np.asarray(X, float).reshape(-1, 2); best = np.full(len(X), 1e9); Y = np.zeros(len(X))
    for i in range(len(Q) - 1):
        a, b = Q[i], Q[i + 1]; d = b[:2] - a[:2]; l = np.linalg.norm(d); t = np.clip((X - a[:2]) @ d / l / l, 0, 1); e = np.linalg.norm(X - (a[:2] + t[:, None] * d), axis=1) - p['width'] / 2; m = e < best; best[m] = e[m]; Y[m] = (a[2] + (b[2] - a[2]) * t)[m]
    return Y, np.maximum(best, 0)
def plot_of(X, grow=0.0):
    X = np.asarray(X, float).reshape(-1, 2); o = np.full(len(X), '', dtype='U3')
    for p in P['plots']: m = (X[:, 0] >= p['x'][0] - grow) & (X[:, 0] <= p['x'][1] + grow) & (X[:, 1] >= p['z'][0] - grow) & (X[:, 1] <= p['z'][1] + grow); o[m] = p['id']
    return o
STEP = .6
def free_height(X):
    """Ground outside plots and roads: the lattice, led onto roads, paths and plot floors over 3 m. Where the step is over 0.6 m the lattice stays and a wall stands there."""
    X = np.asarray(X, float).reshape(-1, 2); Y = lattice(X); W = np.full(len(X), 1e-3); S = Y * 1e-3; near = np.full(len(X), 9.)
    def put(L, d, m=None):
        nonlocal W, S
        w = 1 / np.maximum(d, .02) ** 2; w = np.where(d < 3, w, 0) * (1 if m is None else m); W = W + w; S = S + w * L; near[:] = np.where(w > 0, np.minimum(near, d), near)
    ry, rd, best = road_height(X); side = np.zeros(len(X))
    for i, n in enumerate(ORDER):
        m = best == i; q, l = ROADS[n].project(X); w = np.where(l > 0, ROADS[n].side['right'], ROADS[n].side['left']); side = np.where(m, w, side)
    put(ry + np.where(side > 0, CURB + .02, -.03), np.maximum(rd - side, 0))
    for n in PATHS: y, d = path_at(n, X); put(y, d)
    for p in P['plots']:
        dx = np.maximum(np.maximum(p['x'][0] - X[:, 0], X[:, 0] - p['x'][1]), 0); dz = np.maximum(np.maximum(p['z'][0] - X[:, 1], X[:, 1] - p['z'][1]), 0); d = np.hypot(dx, dz); m = d < 3
        if m.any():
            C = np.stack([np.clip(X[m, 0], *p['x']), np.clip(X[m, 1], *p['z'])], 1); step = np.abs(lattice(C) - p['floor']); k = np.zeros(len(X)); k[m] = (step < STEP) | (p['build'] == 'far'); put(p['floor'], d, k)
    f = smooth(near / 3.0); y = np.where(near < 3, S / W * (1 - f) + Y * f, Y); off = np.abs(X[:, 1] + 209)
    bed = smooth((3.4 - off) / 1.2) * np.clip((rd - side) / .8, 0, 1); return y + bed * (np.minimum(y, track_y(X[:, 0]) - .20) - y)  # the ground stays below the ballast of the railway
def track_y(x):
    """Top of the rails: level with the farm road where it crosses, clear of the ground elsewhere."""
    return P['railway']['elevation'] - .10 + .30 * np.clip((np.abs(np.asarray(x, float) - 100) - 2.6) / 6, 0, 1)
