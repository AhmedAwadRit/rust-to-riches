"""Parts of buildings. A wall frame has its origin at the lower left corner seen from outside: x to the right, y up, z out of the wall.
`M` takes everything solid, `G` the glass. All sizes in meters."""
import math, random
import numpy as np
from contextlib import contextmanager
from tk import *

WIRE = {'rubber': (.10, .10, .11), 'rope': (.60, .52, .40), 'steel': (.42, .43, .43), 'zinc': (.68, .70, .71), 'wood_old': (.5, .47, .43)}
def wire(W, path, r, name='rubber', tint=(1, 1, 1), seg=4):
    """Line thinner than a finger: the shader keeps it at least a pixel wide and fades it instead of breaking it into dashes."""
    W.mat('plain', tuple(a * b for a, b in zip(WIRE.get(name, (1, 1, 1)), tint)), lit=float(r)); Mesh.tube(W, path, r, seg, caps=False)
def thin(K, F):
    def tube(path, r, seg=8, caps=True, bend=None):
        if not np.isscalar(r) or r > .0085: return Mesh.tube(F, path, r, seg, caps, bend)
        o = K.W.x; K.W.x = F.x; wire(K.W, path, r, F.name, F.tint, min(seg, 4)); K.W.x = o
    F.tube = tube

def shade(M, least=.05):
    """The shape that throws the shadow: big faces and the stand-ins, without boards, tiles and trim."""
    o = Mesh(); n = 0
    for i, (V, T) in enumerate(zip(M.V, M.T)):
        T = T - n; n += len(V)
        if i in M.skip: continue
        a = np.linalg.norm(np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]), axis=1) / 2; T = T[a > least]
        if len(T): u, k = np.unique(T, return_inverse=True); o.add(V[u], k.reshape(-1, 3), np.array([[0, 1., 0]]), np.zeros((len(u), 2)))
    if M.shade is not None and M.shade.n: o.join(M.shade)
    return o if o.n else None

class Kit:
    """One building or place: solid parts, small parts that vanish at a distance, glass, collision boxes, lamps, occluders."""
    def __init__(s, seed=1): s.M, s.F, s.G, s.N, s.S, s.D, s.W = (Mesh(seed + i) for i in range(7)); s.C = Mesh(seed + 9); thin(s, s.F); thin(s, s.M); s.M.shade = Mesh(seed); s.col, s.occ, s.lamps = [], [], []; s.r = random.Random(seed); s.lit = 0.0
    @contextmanager
    def at(s, x=0, y=0, z=0, ry=0):
        with s.M.at(x, y, z, ry), s.F.at(x, y, z, ry), s.G.at(x, y, z, ry), s.N.at(x, y, z, ry), s.S.at(x, y, z, ry), s.D.at(x, y, z, ry), s.C.at(x, y, z, ry): yield s
    @contextmanager
    def ground(s, y):
        with s.M.ground(y), s.F.ground(y), s.D.ground(y): yield s
    def face(s, which, w, d):
        """Wall frame of one side of a w by d block standing around the current origin. front looks to +z."""
        return s.at(*{'front': (-w / 2, 0, d / 2, 0), 'right': (w / 2, 0, d / 2, 90), 'back': (w / 2, 0, -d / 2, 180), 'left': (-w / 2, 0, -d / 2, -90)}[which])
    def box(s, x0, y0, z0, x1, y1, z1, surface='concrete'):
        """Collision box in the current frame."""
        c = s.M.x @ np.array([(x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2, 1]); a = math.degrees(math.atan2(s.M.x[0, 2], s.M.x[0, 0])); s.col.append([*[round(float(v), 3) for v in c[:3]], round(abs(x1 - x0), 3), round(abs(y1 - y0), 3), round(abs(z1 - z0), 3), round(a, 2), surface])
    def occlude(s, x0, y0, z0, x1, y1, z1):
        c = s.M.x @ np.array([(x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2, 1]); a = math.degrees(math.atan2(s.M.x[0, 2], s.M.x[0, 0])); s.occ.append([*[round(float(v), 3) for v in c[:3]], abs(x1 - x0), abs(y1 - y0), abs(z1 - z0), round(a, 2)])
    def lamp(s, x, y, z, kind='porch', order=.2): c = s.M.x @ np.array([x, y, z, 1]); s.lamps.append([*[round(float(v), 3) for v in c[:3]], kind, order])
    def emit(s, out, name, fine=60, fine_shadow=1, main_shadow=1):
        p = {}
        if s.col: p['boxes'] = s.col
        if s.occ: p['occ'] = s.occ
        if s.lamps: p['lamps'] = s.lamps
        sh = shade(s.M) if main_shadow and s.M.n > 6000 else None
        if s.M.n: out.append((name, s.M, 'town_solid', dict(p, shadow=0 if sh else main_shadow)))
        if sh: out.append((name + '_shade', sh, 'town_solid', dict(shadow=2)))
        if s.F.n: out.append((name + '_fine', s.F, 'town_solid', dict(vis_end=fine, shadow=fine_shadow)))
        if s.C.n: out.append((name + '_cloth', s.C, 'town_solid', dict(vis_end=90, shadow=0)))  # thin cloth would shade itself in stripes
        if s.G.n: out.append((name + '_glass', s.G, 'town_glass', dict(shadow=0, vis_end=150)))
        if s.W.n: out.append((name + '_wire', s.W, 'town_wire', dict(shadow=0, vis_end=max(fine, 90))))
        if s.N.n: out.append((name + '_mesh', s.N, 'town_net', dict(shadow=0, vis_end=90)))
        if s.S.n: out.append((name + '_sign', s.S, 'town_sign', dict(shadow=0)))
        if s.D.n: out.append((name + '_decal', s.D, 'town_decal', dict(shadow=0, vis_end=70)))

def dusk(M, a, d, near=.15, deep=.72, b=None):
    """Less sky light on everything added since piece number `a` (up to `b`): the inside of a barn, darker away from its open front (local z = d / 2). Written as a negative `lit`."""
    R, o = M.x[:3, :3], M.x[:3, 3]
    for i in range(a, b or len(M.V)): k = np.clip((d / 2 - ((M.V[i] - o) @ R)[:, 2]) / d, 0, 1) ** .6; M.D[i][:, 1] = np.where(M.D[i][:, 1] == 0, -(near + (deep - near) * k), M.D[i][:, 1])

# ---------- walls
def _gable(W, H, rise, peak):
    L = lambda v: 0.0 if v <= H or not rise else peak * W * (v - H) / rise; R = lambda v: W if v <= H or not rise else W - (1 - peak) * W * (v - H) / rise; return L, R
def _pieces(v0, v1, L, R, ops):
    """Trapezoids of a band that are left after the openings: (a0, b0, a1, b1), a and b at the bottom, then at the top."""
    cut = sorted((o[0], o[2]) for o in ops if o[1] < v1 - 1e-6 and o[3] > v0 + 1e-6); a0, a1 = L(v0), L(v1); out = []
    for u0, u1 in cut:
        if u0 > max(a0, a1) + 1e-4: out.append((a0, u0, a1, u0))
        a0 = max(a0, u1); a1 = max(a1, u1)
    if R(v0) > a0 + 1e-4: out.append((a0, R(v0), a1, max(R(v1), a1)))
    return out
def flat_shade(P, W, H, ops, rise, peak, base, z):
    L, R = _gable(W, H, rise, peak); e = sorted({v for v in {base, H, H + rise} | {o[1] for o in ops} | {o[3] for o in ops} if base <= v <= H + rise}); q = [(a0, b0, a1, b1, v0, v1) for v0, v1 in zip(e, e[1:]) if v1 - v0 > 1e-4 for a0, b0, a1, b1 in _pieces(v0, v1, L, R, ops)]
    if q: a = np.array(q); f = lambda i, j: np.stack([a[:, i], a[:, j], np.full(len(a), z)], 1); P.quads(f(0, 4), f(1, 4), f(3, 5), f(2, 5), None, np.zeros((len(a) * 4, 2)))
def wall(M, W, H, ops=(), kind='flat', rise=0, peak=.5, lap=.14, base=0.0, z=0.0, uv=None):
    if kind not in ('siding', 'board'): return _wall(M, W, H, ops, kind, rise, peak, lap, base, z, uv)
    with M.stand_in() as P: _wall(M, W, H, ops, kind, rise, peak, lap, base, z, uv); P is not None and flat_shade(P, W, H, ops, rise, peak, base, z)
def _wall(M, W, H, ops=(), kind='flat', rise=0, peak=.5, lap=.14, base=0.0, z=0.0, uv=None):
    """kind: flat (brick, render, block), siding (real boards that overlap), board (upright boards with battens). ops: (u0, v0, u1, v1)."""
    L, R = _gable(W, H, rise, peak); top = H + rise; e = {base, H, top} | {o[1] for o in ops} | {o[3] for o in ops}; e = {v for v in e if base <= v <= top}; o2 = uv or (M.r.random() * 3, 0)
    if kind == 'siding': e |= {base + lap * i for i in range(int((top - base) / lap) + 1)}
    e = sorted(e); e = [v for i, v in enumerate(e) if i == 0 or v - e[i - 1] > 1e-5]; A, B, C, D, U = [], [], [], [], []
    for v0, v1 in zip(e, e[1:]):
        if kind == 'siding': k = math.floor((v0 - base) / lap + 1e-6); f = lambda v: z + .019 - .016 * ((v - base) / lap - k); z0, z1 = f(v0), f(v1); course = abs((v0 - base) / lap - k) < 1e-4; off = (k * .37) % 1 * M.tile
        else: z0 = z1 = z; course = False; off = 0
        for a0, b0, a1, b1 in _pieces(v0, v1, L, R, ops):
            A.append((a0, v0, z0)); B.append((b0, v0, z0)); C.append((b1, v1, z1)); D.append((a1, v1, z1)); U += [(a0 + off, v0), (b0 + off, v0), (b1 + off, v1), (a1 + off, v1)]
            if course: A.append((a0, v0, z + .001)); B.append((b0, v0, z + .001)); C.append((b0, v0, z0)); D.append((a0, v0, z0)); U += [(a0, v0 - .02), (b0, v0 - .02), (b0, v0), (a0, v0)]
    A_, B_, D_ = (np.array(q, float).reshape(-1, 3) for q in (A, B, D)); f_ = unit(np.cross(B_ - A_, D_ - A_)); edge = f_[:, 1] < -.9; NN = np.where(edge[:, None], np.array([[0, -.45, .89]]), f_)
    U = np.array(U) + o2
    if kind == 'siding': U[:, 1] -= base
    if kind == 'board': U = np.stack([U[:, 1], (U[:, 0] - o2[0]) * .14 * round(W / .2) / W], 1)
    C_ = np.array(C, float).reshape(-1, 3); U4 = U.reshape(-1, 4, 2) / M.tile; k_ = ~edge; M.quads(A_[k_], B_[k_], C_[k_], D_[k_], NN[k_], U4[k_].reshape(-1, 2))
    if edge.any():
        o_ = M.tint; M.tint = tuple(.66 * q for q in o_); M.quads(A_[edge], B_[edge], C_[edge], D_[edge], NN[edge], U4[edge].reshape(-1, 2)); M.tint = o_  # the shadow line under each board
    if kind == 'board':
        n = round(W / .2); i0 = len(M.N)
        for i in range(n + 1):
            u = W * i / n; t = H + (rise * (1 - abs(u - peak * W) / (peak * W if u < peak * W else (1 - peak) * W)) if rise else 0); seg = [(base, t)]
            for o in ops:
                if o[0] - .02 < u < o[2] + .02: seg = [s for a, b in seg for s in ((a, min(b, o[1])), (max(a, o[3]), b)) if s[1] - s[0] > .02]
            for a, b in seg: M.box(max(u - .022, 0), a, z, min(u + .022, W), b - (.02 if rise else 0), z + .018, .003, 'xXYZ')
        face = np.asarray(M.x)[:3, 2]  # the sides of the battens are thinner than a pixel from the road: lit for themselves they turn into rows of sparks beside a lamp or in low sun
        for i in range(i0, len(M.N)): M.N[i] = unit(np.asarray(M.N[i], float) * .22 + face * .78)
def sheets(M, W, H, ops=(), rise=0, peak=.5, pitch=.076, amp=.018, seg=6, base=0.0, z=0.0, rib=False, joint=2.4):
    with M.stand_in() as P: _sheets(M, W, H, ops, rise, peak, pitch, amp, seg, base, z, rib, joint); P is not None and flat_shade(P, W, H, ops, rise, peak, base, z)
    if z > .02:  # sheets that stand off the frame: a folded strip closes the corner
        e = z + amp + .012
        for u0, u1 in ((-e + .002, .10), (W - .10, W + e - .002)): M.box(u0, base, 0, u1, H, e, .004, 'xXZ')
def _sheets(M, *a, **k):
    """Waves carry a mark in the light channel (.003 faces along x, .006 along z): from far away the shader takes the mean direction, or they shimmer in rings."""
    o = M.lit; q = M.x[:3, :3] @ np.array([0, 0, 1.0]); M.lit = (.003 if abs(q[0]) > abs(q[2]) else .006) if o == 0 else o
    try: _waves(M, *a, **k)
    finally: M.lit = o
def _waves(M, W, H, ops=(), rise=0, peak=.5, pitch=.076, amp=.018, seg=6, base=0.0, z=0.0, rib=False, joint=2.4):
    """Upright corrugated sheets, real waves. rib: the wide flat-topped kind for big sheds."""
    if rib: pitch, prof = pitch if pitch > .1 else .25, [(0, 0), (.42, 0), (.52, 1), (.90, 1), (1, 0)]
    n = max(1, round(W / pitch)); p = W / n; us, zs = [], []
    if rib:
        for i in range(n): us += [p * (i + a) for a, _ in prof[:-1]]; zs += [z + amp * b for _, b in prof[:-1]]
        us.append(W); zs.append(z)
    else: us = list(np.linspace(0, W, n * seg + 1)); zs = [z + amp / 2 * (1 - math.cos(u / p * 2 * math.pi)) for u in us]
    for o in ops:
        for u in (o[0], o[2]):
            if min(abs(u - a) for a in us) > 1e-4: j = next(i for i, a in enumerate(us) if a > u); t = (u - us[j - 1]) / (us[j] - us[j - 1]); us.insert(j, u); zs.insert(j, zs[j - 1] + (zs[j] - zs[j - 1]) * t)
    us, zs = np.array(us), np.array(zs); top = lambda u: H + (rise * (1 - abs(u - peak * W) / ((peak if u < peak * W else 1 - peak) * W)) if rise else 0); sl = np.gradient(zs, us); A, B, C, D, N, U = [], [], [], [], [], []; js = [base + joint * k for k in range(1, int((top(peak * W) - base) / joint) + 1)]
    for i in range(len(us) - 1):
        a, b = us[i], us[i + 1]; m = (a + b) / 2; seg_ = [(base, 1e9)]
        for o in ops:
            if o[0] - 1e-6 < m < o[2] + 1e-6: seg_ = [s for x, y in seg_ for s in ((x, min(y, o[1])), (max(x, o[3]), y)) if s[1] - s[0] > .01]
        for v0, v1 in seg_:
            for w0, w1 in zip([v0] + [j for j in js if v0 < j < min(v1, max(top(a), top(b)))], [j for j in js if v0 < j < min(v1, max(top(a), top(b)))] + [v1]):
                k = .004 * (len([j for j in js if j <= w0]) % 2); ta, tb = min(w1, top(a)), min(w1, top(b))
                if ta <= w0 and tb <= w0: continue
                A.append((a, w0, zs[i] + k)); B.append((b, w0, zs[i + 1] + k)); C.append((b, max(tb, w0), zs[i + 1] + k)); D.append((a, max(ta, w0), zs[i] + k)); n0, n1 = ((-sl[i], 0, 1), (-sl[i + 1], 0, 1)) if not rib else [(-(zs[i + 1] - zs[i]) / (b - a), 0, 1)] * 2; N += [n0, n1, n1, n0]; U += [(a, w0), (b, w0), (b, tb), (a, ta)]
    A, B, C, D = map(np.array, (A, B, C, D)); k = len(A); i = np.arange(k) * 4; M.add(np.stack([A, B, C, D], 1).reshape(-1, 3), np.stack([np.stack([i, i + 1, i + 2], 1), np.stack([i, i + 2, i + 3], 1)], 1).reshape(-1, 3), unit(np.array(N, float)), np.array(U) / M.tile)
def reveal(M, o, depth=.09, z=0.0, bottom=True):
    """The sides of an opening, going in."""
    u0, v0, u1, v1 = o; a, b = z, z - depth; M.quad((u0, v0, a), (u0, v0, b), (u0, v1, b), (u0, v1, a), uv=(0, v0)); M.quad((u1, v0, b), (u1, v0, a), (u1, v1, a), (u1, v1, b), uv=(0, v0)); M.quad((u0, v1, b), (u1, v1, b), (u1, v1, a), (u0, v1, a))
    if bottom: M.quad((u0, v0, a), (u1, v0, a), (u1, v0, b), (u0, v0, b))
def casing(M, o, b=.10, t=.026, tint=IVORY, sill=True, z=.004, decay=.1, head=True):
    """Boards round an opening in a wooden wall, with a drip cap and a sloping sill."""
    u0, v0, u1, v1 = o; M.mat('siding', tint, decay=decay); M.box(u0 - b, v0 - (0 if sill else 0), z, u0, v1, z + t, .004, 'xXYZy'); M.box(u1, v0, z, u1 + b, v1, z + t, .004, 'xXYZy'); M.box(u0 - b, v1, z, u1 + b, v1 + b * 1.15, z + t + .003, .004)
    if head: M.box(u0 - b - .025, v1 + b * 1.15, z, u1 + b + .025, v1 + b * 1.15 + .022, z + t + .03, .004)
    if sill: M.box(u0 - b - .03, v0 - .05, -.06, u1 + b + .03, v0, z + t + .04, .008); M.box(u0 - b, v0 - .13, z, u1 + b, v0 - .05, z + t * .8, .004, 'xXyZ')
def stone_sill(M, o, tint=(.95, .94, .9), over=.05, lintel=True, z=0.0):
    u0, v0, u1, v1 = o; M.mat('concrete', tint); M.box(u0 - .06, v0 - .09, -.09, u1 + .06, v0, z + over, .01)
    if lintel: M.box(u0 - .12, v1, z - .05, u1 + .12, v1 + .16, z + .012, .008)

ROOMS = ['#B9A98C', '#A7AF9E', '#C2B5A3', '#9FA6AE', '#B8A0A0', '#C9BFA6']
CURTAINS = ['#D9D2C0', '#A9785C', '#8C9A86', '#C7B27A', '#7D8794', '#B5A0A8', '#E4DFD2', '#96513F']
def room(K, o, depth=1.5, z=-.18, tint=None, lit=None, floor=-.65, ceil=.3, side=.35, dark=.42):
    """A shallow room behind a window."""
    M = K.M; u0, v0, u1, v1 = o; r = K.r; c = np.array(srgb(tint or r.choice(ROOMS))); lit = K.lit if lit is None else lit; a, b, y0, y1, zb = u0 - side, u1 + side, v0 + floor, v1 + ceil, z - depth; k = dark
    M.mat('plain', c * k, lit=lit); M.quad((a, y0, zb), (b, y0, zb), (b, y1, zb), (a, y1, zb)); M.mat('plain', c * k * 1.25, lit=lit); M.quad((a, y0, z), (a, y0, zb), (a, y1, zb), (a, y1, z)); M.quad((b, y0, zb), (b, y0, z), (b, y1, z), (b, y1, zb)); M.mat('plain', np.array([.8, .78, .74]) * k * .8, lit=lit); M.quad((a, y1, zb), (b, y1, zb), (b, y1, z), (a, y1, z)); M.mat('floorboard', np.array([.7, .7, .7]) * k * 1.3, lit=lit); M.quad((a, y0, z), (b, y0, z), (b, y0, zb), (a, y0, zb))
    if u1 - u0 > .7:  # something in the room: a picture, a lamp, a cupboard
        M.mat('plain', np.array([.55, .42, .3]) * k); x = r.uniform(a + .3, b - .5); M.box(x, y0, zb, x + r.uniform(.6, 1.0), y0 + r.uniform(.8, 1.7), zb + .4, .01, 'xXYZ'); x = r.uniform(u0, u1 - .4); M.mat('plain', np.array(srgb(r.choice(['#5E6B5A', '#7A5B4A', '#C9B98C', '#4F5E70']))) * .6, lit=lit); M.box(x, v0 + .45, zb, x + .4, v0 + .8, zb + .02, .004, 'xXyYZ')
def drapes(K, o, z=-.2, tint=None, part=.24, lit=None, wave=9, drop=0.0):
    M = K.M; u0, v0, u1, v1 = o; w = u1 - u0; M.mat('fabric', tint or K.r.choice(CURTAINS), lit=(K.lit if lit is None else lit)); f = lambda x: .022 * math.sin(x * 2 * math.pi * wave)
    for a, b in ((u0 - .03, u0 + w * part), (u1 - w * part, u1 + .03)):
        n = max(8, int((b - a) * wave * 5)); xs = np.linspace(a, b, n); G = np.array([[(x, y, z + f(x) * (1 if y > v0 + .1 else 1.3)) for x in xs] for y in (v0 - .05 + drop, v1 + .04)]); M.grid(G)
def blind(K, o, z=-.155, tint='#D8D2C2', drop=.6, lit=None):
    """Venetian blind let down to `drop` of the height."""
    M = K.F; u0, v0, u1, v1 = o; M.mat('plain', tint, lit=(K.lit if lit is None else lit)); y = v1 - .03; end = v1 - (v1 - v0) * drop; A, B, C, D = [], [], [], []
    while y > end: A.append((u0 + .02, y - .014, z + .016)); B.append((u1 - .02, y - .014, z + .016)); C.append((u1 - .02, y + .014, z - .016)); D.append((u0 + .02, y + .014, z - .016)); y -= .046
    if A: M.quads(A, B, C, D)
def net_curtain(K, o, z=-.16, part=1.0, tint='#E9E6DC', lit=None):
    M = K.M; u0, v0, u1, v1 = o; h = (v1 - v0) * part; xs = np.linspace(u0, u1, max(9, int((u1 - u0) * 40))); M.mat('fabric', np.array(srgb(tint)) * .9, lit=(K.lit if lit is None else lit)); M.grid(np.array([[(x, y, z + .012 * math.sin(x * 75) + .006 * math.sin(x * 31)) for x in xs] for y in (v0 - .01, v0 + h)])); M.mat('plain', '#CFC9B8'); M.box(u0, v0 + h, z - .006, u1, v0 + h + .012, z + .006, .002)
def window(K, o, style='sash', tint=IVORY, depth=.09, fill='auto', lit=None, decay=.12, rm=True, munt=None):
    """Frame, sashes, glass and what hangs behind. The opening o is (u0, v0, u1, v1)."""
    M, G = K.M, K.G; u0, v0, u1, v1 = o; w, h = u1 - u0, v1 - v0; f = .05; zf = -depth; r = K.r; M.mat('siding' if style != 'metal' else 'plain', tint, decay=decay); lit = (K.lit * r.uniform(.6, 1.4) if K.lit else 0) if lit is None else lit
    def ring(a, b, c, d, t, z0, z1): M.box(a, b, z0, a + t, d, z1, .004, 'xXYyZ'); M.box(c - t, b, z0, c, d, z1, .004, 'xXYyZ'); M.box(a + t, d - t, z0, c - t, d, z1, .004, 'yYZ'); M.box(a + t, b, z0, c - t, b + t * 1.2, z1, .004, 'yYZ')
    def pane(a, b, c, d, z): G.mat('plain'); G.quad((a, b, z), (c, b, z), (c, d, z), (a, d, z))
    if style == 'metal': f = .035
    ring(u0, v0, u1, v1, f, zf - .06, zf)
    if style in ('sash', 'sash6'):
        m = v0 + h * .5
        for a, b, z in ((m - .02, v1 - f, zf - .022), (v0 + f * 1.2, m + .022, zf - .05)):
            ring(u0 + f, a, u1 - f, b, .042, z - .03, z)
            if style == 'sash6':
                for k in (1, 2): x = u0 + w * k / 3; M.box(x - .009, a + .04, z - .024, x + .009, b - .04, z - .004, .003, 'xXZ')
                M.box(u0 + f + .04, (a + b) / 2 - .009, z - .024, u1 - f - .04, (a + b) / 2 + .009, z - .004, .003, 'yYZ')
            pane(u0 + f + .03, a + .03, u1 - f - .03, b - .03, z - .016)
    elif style in ('casement', 'picture'):
        cuts = {'casement': [0, .5, 1], 'picture': [0, .24, .76, 1]}[style] if w > .75 else [0, 1]
        for a, b in zip(cuts, cuts[1:]):
            x0, x1 = u0 + f + (w - 2 * f) * a, u0 + f + (w - 2 * f) * b; op = style == 'casement' or b - a < .4; z = zf - (.006 if op else .02); ring(x0, v0 + f, x1, v1 - f, .045 if op else .02, z - .04, z); pane(x0 + .03, v0 + f + .03, x1 - .03, v1 - f - .03, z - .02)
    elif style == 'metal':
        nx = munt[0] if munt else max(1, round(w / 1.0)); ny = munt[1] if munt else 1
        for i in range(1, nx): x = u0 + w * i / nx; M.box(x - .016, v0 + f, zf - .05, x + .016, v1 - f, zf - .005, .004, 'xXZ')
        for j in range(1, ny): y = v0 + h * j / ny; M.box(u0 + f, y - .014, zf - .05, u1 - f, y + .014, zf - .008, .004, 'yYZ')
        pane(u0 + f - .01, v0 + f - .01, u1 - f + .01, v1 - f + .01, zf - .028)
    if rm: room(K, o, lit=lit)
    if fill == 'auto': fill = r.choice(['drapes', 'drapes', 'net', 'blind', 'net+drapes'])
    if 'drapes' in fill: drapes(K, o, zf - .13, lit=lit)
    if 'net' in fill: net_curtain(K, o, zf - .10, r.choice([.5, .5, 1.0]), lit=lit)
    if 'blind' in fill: blind(K, o, zf - .09, drop=r.uniform(.25, .95), lit=lit)
    if 'plant' in fill: pot_plant(K.F, u0 + w * r.uniform(.3, .7), v0 + .0, zf - .16)
def pot_plant(M, x, y, z, s=1.0):
    M.mat('plain', '#9A5B41'); M.lathe([(.045 * s, y), (.062 * s, y + .10 * s), (.066 * s, y + .10 * s), (.066 * s, y + .12 * s), (.05 * s, y + .12 * s)], 10, x=x, z=z); r = M.r
    for i in range(11): a = r.uniform(0, 6.28); l = r.uniform(.12, .26) * s; h = r.uniform(.1, .28) * s; d = np.array([math.cos(a), 0, math.sin(a)]); b = np.array([x, y + .12 * s, z]); t = b + d * l + (0, h, 0); m = (b + t) / 2 + (0, .05 * s, 0); p = np.cross(d, (0, 1, 0)) * .022 * s; M.mat('fabric', (.20, .30, .14)); M.quad(b - p * .3, b + p * .3, m + p, m - p); M.quad(m - p, m + p, t + p * .1, t - p * .1); M.quad(m - p, b - p * .3, b + p * .3, m + p) if False else None
def door(K, o, style='panel', tint='#4E6A62', frame=IVORY, depth=.09, knob='right', number=None, decay=.12, lit=None):
    """Door in its frame. style: panel (six panels), half (glass above), flush, plank, glass (shop door), double."""
    M, F, G = K.M, K.F, K.G; u0, v0, u1, v1 = o; f = .06; zf = -depth; M.mat('siding', frame, decay=decay); M.box(u0, v0, zf - .09, u0 + f, v1, zf + .01, .005, 'xXYZ'); M.box(u1 - f, v0, zf - .09, u1, v1, zf + .01, .005, 'xXYZ'); M.box(u0 + f, v1 - f, zf - .09, u1 - f, v1, zf + .01, .005, 'yYZ'); M.mat('concrete', (.8, .79, .75)); M.box(u0, v0 - .02, zf - .12, u1, v0 + .02, .02, .008)
    for n_, x_, z_ in getattr(K, 'numbers', ()):  # the house number beside the door
        c = M.x @ np.array([(u0 + u1) / 2, v0, 0, 1])
        if math.hypot(c[0] - x_, c[2] - z_) < 1.3: from_ = u1 + .25; F.mat('plain', '#23323A'); F.box(from_ - .115, v0 + 1.55, .0, from_ + .115, v0 + 1.73, .046, .003); import houses; houses.sign(K, n_, from_, v0 + 1.64, .048, h=.15)
    leaves = [(u0 + f + .004, u1 - f - .004)] if style != 'double' else [(u0 + f + .004, (u0 + u1) / 2 - .003), ((u0 + u1) / 2 + .003, u1 - f - .004)]; y0, y1 = v0 + .025, v1 - f - .004; z = zf - .03
    for li, (a, b) in enumerate(leaves):
        w = b - a; M.mat('siding' if style != 'glass' else 'plain', tint, decay=decay); s = .105 if w > .6 else .08
        def bar(x0, h0, x1, h1, dz=0): M.box(x0, h0, z - .04, x1, h1, z + dz, .005, 'xXyYZ')
        if style in ('panel', 'half', 'double', 'glass'):
            bar(a, y0, a + s, y1); bar(b - s, y0, b, y1); H = y1 - y0; glass = style in ('half', 'glass'); rails = [(0, .22), (.80, .16), (H - .12, .12)] if style != 'glass' else [(0, .24), (.92, .10), (H - .10, .10)]
            if style in ('panel', 'double'): rails.insert(2, (1.52, .10))
            for k, (q, t) in enumerate(rails): bar(a + s, y0 + q, b - s, y0 + q + t)
            for (q, t), (q2, _) in zip(rails, rails[1:]):
                p0, p1 = y0 + q + t, y0 + q2
                if glass and q >= (.5 if style == 'half' else -1): G.mat('plain'); G.quad((a + s, p0, z - .02), (b - s, p0, z - .02), (b - s, p1, z - .02), (a + s, p1, z - .02))
                else:
                    cols = [(a + s, b - s)] if style == 'half' or w < .55 else [(a + s, (a + b) / 2 - .04), ((a + b) / 2 + .04, b - s)]
                    if len(cols) == 2: bar((a + b) / 2 - .04, p0, (a + b) / 2 + .04, p1, -.002)
                    for c0, c1 in cols: M.quad((c0, p0, z - .018), (c1, p0, z - .018), (c1, p1, z - .018), (c0, p1, z - .018)); M.box(c0 + .035, p0 + .035, z - .02, c1 - .035, p1 - .035, z - .006, .008, 'xXyYZ')
        elif style == 'plank':
            n = max(3, round(w / .13)); [M.box(a + w * i / n + .002, y0, z - .04, a + w * (i + 1) / n - .002, y1, z, .005, 'xXyYZ') for i in range(n)]
        else: bar(a, y0, b, y1)
        side = knob if len(leaves) == 1 else ('right' if li == 0 else 'left'); kx = b - .055 if side == 'right' else a + .055; ky = v0 + 1.0
        with F.at(kx, ky, z, rx=90):
            F.mat('steel', '#C9A86A' if style != 'glass' else '#B9BDC0'); F.cyl(.024, 0, .006, 12); F.lathe([(.009, .006), (.009, .03), (.022, .04), (.028, .052), (.022, .066), (.0001, .07)], 12)
        F.mat('steel', '#B89C62'); F.cyl(.0, 0, .0001, 3) if False else F.box(kx - .014, ky + .10, z, kx + .014, ky + .13, z + .004, .002)
    if style in ('panel', 'half', 'plank', 'flush'):
        a, b = leaves[0]; F.mat('steel', '#B89C62', decay=.2); F.box((a + b) / 2 - .13, v0 + .86 if style != 'panel' else v0 + .875, z + .0, (a + b) / 2 + .13, v0 + .91 if style != 'panel' else v0 + .925, z + .008, .003)
    if style in ('half', 'glass'): room(K, (u0 + f, v0 + .0, u1 - f, v1 - f), depth=2.0, z=zf - .12, floor=0, lit=lit)
def steps(K, w, n, tread=.28, rise=.17, x=0.0, z=0.0, tint=(.95, .94, .9), side=.0, landing=.9, col=True):
    """Steps going down toward +z. The top is at y = 0."""
    M = K.M; M.mat('concrete', tint)
    for i in range(n):
        y = -rise * i; z1 = z + landing + tread * i; M.box(x - w / 2 - side * i, -rise * n - .25, z if i == 0 else z1 - tread - .02, x + w / 2 + side * i, y, z1, .015, 'xXYZ')
    if col: K.box(x - w / 2, -rise * n - .2, z, x + w / 2, 0, z + landing)
    if col and n > 1:  # a ramp for the feet
        for i in range(1, n): K.box(x - w / 2, -rise * n - .2, z + landing + tread * (i - 1), x + w / 2, -rise * i, z + landing + tread * i)

# ---------- roofs
def slope(M, x0, x1, y0, z0, y1, z1, kind, lap, t=.014, under=True, ragged=0.0):
    with M.stand_in() as P:
        _slope(M, x0, x1, y0, z0, y1, z1, kind, lap, t, under, ragged)
        if P is not None: q = [(x0, y0, z0), (x1, y0, z0), (x1, y1, z1), (x0, y1, z1)]; P.quad(*(q if z0 > z1 else [q[1], q[0], q[3], q[2]]))
def _slope(M, x0, x1, y0, z0, y1, z1, kind, lap, t=.014, under=True, ragged=0.0):
    """One roof slope from the eaves (y0, z0) up to the ridge (y1, z1), in overlapping courses."""
    L = math.hypot(y1 - y0, z1 - z0); d = np.array([0, y1 - y0, z1 - z0]) / L; s = 1 if z0 > z1 else -1; n = np.array([0, abs(d[2]), abs(d[1]) * s]); A, B, C, D, U = [], [], [], [], []; k = int(math.ceil(L / lap - 1e-6)); p = lambda u, h: np.array([0, y0, z0]) + d * u + n * h
    for i in range(k):
        u0, u1 = i * lap, min(L, (i + 1) * lap); a, b = p(u0, t), p(u1, 0); a2 = p(u0, -.004 if i == 0 else 0); q = [(x0, a), (x1, a), (x1, b), (x0, b)] if s > 0 else [(x1, a), (x0, a), (x0, b), (x1, b)]
        for lst, (x, w) in zip((A, B, C, D), q): lst.append((x, w[1], w[2]))
        U += [((x if s > 0 else -x), v) for (x, _), v in zip(q, (u0, u0, u1, u1))]; q = [(x0, a2), (x1, a2), (x1, a), (x0, a)] if s > 0 else [(x1, a2), (x0, a2), (x0, a), (x1, a)]
        for lst, (x, w) in zip((A, B, C, D), q): lst.append((x, w[1], w[2]))
        U += [((x if s > 0 else -x), v) for (x, _), v in zip(q, (u0 - .02, u0 - .02, u0, u0))]
    NN = np.tile(np.array([n, unit(n - d * .55)]), (k, 1)); M.quads(A, B, C, D, NN, np.array(U) / M.tile)
def sheet_slope(M, x0, x1, y0, z0, y1, z1, pitch=.076, amp=.018, seg=5, rib=False, over=0.0):
    """Corrugated roof slope, waves run down the slope."""
    L = math.hypot(y1 - y0, z1 - z0); s = 1 if z0 > z1 else -1; a = math.degrees(math.atan2(y1 - y0, abs(z0 - z1))); W = x1 - x0
    with M.at(x0 if s > 0 else x1, y0, z0, 0 if s > 0 else 180): 
        with M.at(rx=-(90 - a)): sheets(M, W, L + over, pitch=pitch, amp=amp, seg=seg, rib=rib, joint=2.2); e = -amp - .003; M.quad((0, 0, e), (W, 0, e), (W, L + over, e), (0, L + over, e))
        with M.at(rx=-(90 - a)), M.using('steel', '#3A3631', decay=.3, lit=-.85): M.quad((W, 0, e - .002), (0, 0, e - .002), (0, L + over, e - .002), (W, L + over, e - .002))  # waves seen from the side would let the sky through
def gable_roof(K, w, d, H, rise, oe=.35, og=.3, kind='shingle', tint='#5A5C5E', trim=IVORY, lap=.30, gut=True, pipes=((-1, 1), (1, 1)), thick=.14, decay=.1, foot=0.0, sheet=None, soffit=True, floor=0.0):
    """Roof with the ridge along x. Gutter, fascia, bargeboards, ridge, soffit. pipes: (side in x, side in z) of the downpipes."""
    M, F = K.M, K.F; k = rise / (d / 2); ye, ze = H - oe * k, d / 2 + oe; yr = H + rise; X = w / 2 + og; up = .05
    for s in (1, -1):
        if sheet: M.mat(kind, tint, decay=decay + .1 * (s > 0)); sheet_slope(M, -X - .02, X + .02, ye + up, s * (ze + .05), yr + up, 0, **sheet)
        else: M.mat(kind, tint, decay=decay); slope(M, -X - .02, X + .02, ye + up - .03 * k, s * (ze + .04), yr + up, 0, kind, lap)
        M.mat('siding', trim, decay=.15 + .15 * (s > 0)); a, b = np.array([0, ye - thick, s * ze]), np.array([0, yr - thick, 0])
        if soffit:
            q = [(-X, *a[1:]), (X, *a[1:]), (X, *b[1:]), (-X, *b[1:])]; M.quad(*(q[::-1] if s > 0 else q))
        M.box(-X, ye - thick - .02, s * ze - .012, X, ye + up - .015, s * ze + .012, .004)
        for g in (-1, 1): M.beam((g * X, ye + up / 2 - thick / 2, s * (ze - .0)), (g * X, yr + up / 2 - thick / 2, 0), .026, thick + up + .03, .005, up=(0, 1, 0))
        if gut:
            gutter(K, -X, X, ye + .01, s * (ze + .075)); 
            for px, pz in pipes:
                if pz == s: downpipe(K, px * (w / 2 - .12), ye - .05, s * (ze + .075), s * (d / 2 + .055), floor)
    # ridge
    M.mat(kind if not sheet else 'zinc', tint if not sheet else (.8, .8, .8), decay=decay); a = math.atan(k); n = round((2 * X) / .32)
    for i in range(n):
        x0, x1 = -X - .02 + (2 * X + .04) * i / n, -X - .02 + (2 * X + .04) * (i + 1) / n + .03; h = M.r.uniform(0, .006); r = .15; y = yr + up + .022 + h; e = [(x0, y - r * math.sin(a), r * math.cos(a)), (x1, y - r * math.sin(a) + .004, r * math.cos(a)), (x1, y + .004, 0), (x0, y, 0)]; M.quad(*e); M.quad(*[(p[0], p[1], -p[2]) for p in (e[1], e[0], e[3], e[2])]); M.quad((x0, e[0][1] - .015, e[0][2]), (x1, e[0][1] - .015, e[0][2]), e[1], e[0]); M.quad((x1, e[0][1] - .015, -e[0][2]), (x0, e[0][1] - .015, -e[0][2]), (x0, e[0][1], -e[0][2]), (x1, e[1][1], -e[0][2]))
def gutter(K, x0, x1, y, z, r=.055, tint='#D8D5CB', decay=.25):
    M = K.M; M.mat('plain', tint, decay=decay); A = np.linspace(math.pi, 2 * math.pi, 8); xs = [x0, x1]
    for R, fl in ((r, False), (r - .006, True)): P = np.array([[(x, y + R * math.sin(a) * 1.0, z + R * math.cos(a)) for x in xs] for a in A]); N = np.array([[(0, math.sin(a), math.cos(a)) for x in xs] for a in A]) * (-1 if fl else 1); M.grid(P, None, N, flip=fl) ; g = M.T[-1]; V = P.reshape(-1, 3); q = g[0] - (M.n - len(V)); nn = np.cross(V[q[1]] - V[q[0]], V[q[2]] - V[q[0]]); M.T[-1] = g if nn @ N.reshape(-1, 3)[q[0]] > 0 else g[:, ::-1]
    M.box(x0, y - .006, z + r - .012, x1, y + .008, z + r + .006, .002, 'yYZz'); M.box(x0, y - .006, z - r - .006, x1, y + .008, z - r + .012, .002, 'yYZz')
    for x in xs: P = [(x, y + r * math.sin(a), z + r * math.cos(a)) for a in A]; M.poly(P); M.poly(P[::-1])
    F = K.F; F.mat('plain', tint, decay=.4); n = max(2, round((x1 - x0) / .9))
    for i in range(n + 1): x = x0 + .1 + (x1 - x0 - .2) * i / n; F.tube([(x, y + (r + .006) * math.sin(a), z + (r + .006) * math.cos(a)) for a in A], .006, 4)
def downpipe(K, x, y, zg, zw, y0=0.0, r=.036, tint='#D3D0C6', decay=.3):
    M = K.M; M.mat('plain', tint, decay=decay); s = 1 if zg > 0 else -1; zz = zw + s * .02
    if abs(zg) - abs(zw) < .05: P = [(x, y, zg), (x, y0 + .22, zg), (x, y0 + .08, zg + s * .12)]
    else: P = [(x, y, zg), (x, y - .10, zg), (x, y - .10 - (abs(zg) - abs(zz)) * .8, zz), (x, y0 + .22, zz), (x, y0 + .09, zz + s * .13)]
    M.tube(P, r, 10, bend=.07); F = K.F; F.mat('plain', tint, decay=.5); h = y - .6
    while h > y0 + .5: F.box(x - .055, h - .015, zz - s * .06, x + .055, h + .015, zz + s * (r + .006), .003); h -= 1.6
    M.cyl(r + .008, y0 + .9, y0 + 1.0, 10, x, zz) if abs(zg) - abs(zw) > .05 else None
def chimney(K, x, z, y0, y1, w=.62, d=.46, pots=1, mat='brick', tint=(1, 1, 1), flash=True):
    M = K.M; M.mat(mat, tint); M.box(x - w / 2, y0, z - d / 2, x + w / 2, y1 - .24, z + d / 2, .006, 'xXZz', uv=(0, 0)); M.box(x - w / 2 - .03, y1 - .24, z - d / 2 - .03, x + w / 2 + .03, y1 - .16, z + d / 2 + .03, .006); M.box(x - w / 2 - .06, y1 - .16, z - d / 2 - .06, x + w / 2 + .06, y1 - .06, z + d / 2 + .06, .006); M.mat('concrete', (.8, .8, .78)); M.box(x - w / 2 - .02, y1 - .06, z - d / 2 - .02, x + w / 2 + .02, y1, z + d / 2 + .02, .025)
    for i in range(pots): px = x + (i - (pots - 1) / 2) * .28; M.mat('plain', '#A5654A', decay=.2); M.lathe([(.10, y1 - .02), (.115, y1 + .04), (.095, y1 + .08), (.085, y1 + .30), (.105, y1 + .33), (.105, y1 + .37), (.08, y1 + .37), (.075, y1 + .1)], 14, x=px, z=z)
def flashing(M, x0, x1, y, z, h=.12): M.mat('zinc', (.55, .56, .58)); M.quad((x0, y, z), (x1, y, z), (x1, y + h, z), (x0, y + h, z))
def aerial(M, x, y, z, h=1.6, ry=20):
    """Television aerial: a mast and a boom of rods."""
    M.mat('steel', (.8, .8, .8), decay=.25)
    with M.at(x, y, z, ry):
        M.cyl(.014, 0, h, 6); M.tube([(-.55, h - .1, 0), (.75, h - .1, 0)], .008, 5); [M.tube([(-.5 + i * .16, h - .1, -.24 + i * .012), (-.5 + i * .16, h - .1, .24 - i * .012)], .005, 4) for i in range(8)]; M.tube([(-.3, h - .55, 0), (.35, h - .55, 0)], .008, 5); [M.tube([(-.28 + i * .2, h - .55, -.42), (-.28 + i * .2, h - .55, .42)], .005, 4) for i in range(4)]
def dish(M, x, y, z, ry=0, r=.42):
    M.mat('plain', '#C9CBC8', decay=.35)
    with M.at(x, y, z, ry):
        M.tube([(0, 0, 0), (0, 0, .22), (0, .12, .30)], .02, 7, bend=.05)
        with M.at(0, .16, .36, rx=62): M.lathe([(.0001, 0), (r * .5, .03), (r * .85, .085), (r, .125)], 18); M.lathe([(r, .127), (r * .85, .089), (r * .5, .034), (.0001, .004)], 18); M.tube([(0, .0, r * .9), (0, .30, .05)], .008, 5); M.cyl(.03, .28, .36, 8)

# ---------- fences and small things
def picket(M, L, h=1.0, tint=IVORY, decay=.3, step=.115, post=2.2, missing=0.0):
    """Picket fence along x from 0 to L."""
    r = M.r; n = max(1, round(L / post)); M.mat('siding', tint, decay=decay)
    for i in range(n + 1): x = L * i / n; M.box(x - .045, -.2, -.045, x + .045, h + .06, .045, .008); M.box(x - .06, h + .06, -.06, x + .06, h + .085, .06, .006)
    for y in (.22, h - .28): M.box(0, y, -.02, L, y + .07, .012, .004)
    k = int(L / step); V, T, N, U = [], [], [], []
    for i in range(k):
        x = (i + .5) * L / k
        if r.random() < missing: continue
        t = r.uniform(-.012, .012); w = .034; q = [(x - w, .06, .014), (x + w, .06, .014), (x + w + t, h - .05, .014), (x + t, h, .014), (x - w + t, h - .05, .014)]; M.extrude([(p[0], p[1]) for p in q], .013, .031, 0)
def board_fence(M, L, h=1.7, tint=(1, 1, 1), mat='wood_old', decay=0, step=.15, post=2.4):
    r = M.r; n = max(1, round(L / post)); k = round(L / step); M.mat(mat, tint, decay=decay)
    for i in range(k):
        x0, x1 = L * i / k, L * (i + 1) / k - .008; t = r.uniform(.8, 1.12); M.mat(mat, np.array(tint) * t, decay=decay); b = len(M.U); M.box(x0, .04, 0, x1, h + r.uniform(-.02, .02), .02, 0, 'xXYZz'); M.U[-1] = M.U[-1][:, ::-1]
    M.mat(mat, np.array(tint) * .85, decay=decay)
    for i in range(n + 1): x = L * i / n; M.box(x - .05, -.2, -.10, x + .05, h - .06, -.0, .008)
    for y in (.3, h - .35): M.box(0, y, -.05, L, y + .09, 0, .004)
def chain_fence(K, L, h=1.8, post=2.8, decay=.35, barb=False, col=True):
    M, N = K.M, K.N; n = max(1, round(L / post)); M.mat('zinc', (.75, .76, .76), decay=decay)
    for i in range(n + 1): x = L * i / n; M.tube([(x, -.2, 0), (x, h + .04, 0)] + ([(x, h + .3, .22)] if barb else []), .028 if i in (0, n) else .022, 7)
    M.tube([(0, h, 0), (L, h, 0)], .017, 6); M.tube([(0, .06, 0), (L, .06, 0)], .003, 4); N.mat('plain'); 
    for q in (((0, .03, .0), (L, .03, .0), (L, h, .0), (0, h, .0)),): N.add(np.array(q), [[0, 1, 2], [0, 2, 3]], (0, 0, 1), np.array([[0, 0], [L, 0], [L, h], [0, h]]) / .5)
    if barb: M.mat('steel', (.5, .45, .42), decay=.7); [M.tube([(0, h + .08 + k * .09, .05 + k * .07), (L, h + .08 + k * .09, .05 + k * .07)], .003, 4) for k in range(3)]
    if col: K.box(0, 0, -.04, L, h, .04, 'metal')
def bin_round(M, x, z, ry=0, tint=(.8, .81, .82), decay=.3, lid=True):
    """Galvanized dustbin."""
    with M.at(x, 0, z, ry):
        M.mat('zinc', tint, decay=decay); M.lathe([(.20, .0), (.20, .03), (.215, .035), (.235, .56), (.25, .57), (.25, .60), (.235, .60)], 20); M.disc(.2, 16, .002, False)
        for h in (.2, .4): M.lathe([(.222 + h * .02, h - .012), (.232 + h * .02, h), (.222 + h * .02, h + .012)], 20)
        if lid: M.lathe([(.262, .575), (.262, .60), (.20, .66), (.08, .69), (.0001, .695)], 20); M.tube([(-.06, .69, 0), (-.05, .735, 0), (.05, .735, 0), (.06, .69, 0)], .007, 5)
        for s in (-1, 1): M.tube([(s * .235, .44, -.06), (s * .285, .43, -.05), (s * .285, .43, .05), (s * .235, .44, .06)], .006, 5)
def wheel_bin(M, x, z, ry=0, tint='#3F5247', decay=0):
    with M.at(x, 0, z, ry):
        M.mat('plain', tint, decay=0); G = [(-.21, .10, -.20, .21, .10, .22), (-.24, .92, -.27, .24, .92, .30)]; a, b = G; c = lambda q: [(q[0], q[1], q[5]), (q[3], q[1], q[5]), (q[3], q[1], q[2]), (q[0], q[1], q[2])]; A, B = c(a), c(b)
        for i in range(4): j = (i + 1) % 4; M.quad(A[i], A[j], B[j], B[i])
        M.box(-.27, .90, -.33, .27, .935, .33, .012); M.box(-.265, .935, -.31, .265, .975, .335, .018); M.tube([(-.2, .95, -.36), (.2, .95, -.36)], .016, 7)
        for s in (-1, 1): M.box(s * .2 - .02, .9, -.38, s * .2 + .02, .96, -.3, .005)
        M.mat('rubber'); [M.at(s * .2, .10, -.22, rz=90).__enter__() if False else None for s in ()]
        for s in (-1, 1):
            with M.at(s * .225, .10, -.22, rz=90): M.cyl(.10, -.025, .025, 14)
def gas_bottle(M, x, z, tint='#C46A3A', h=1.2, r=.16): M.mat('plain', tint, decay=.35); M.lathe([(r * .9, 0), (r, .03), (r, h - .22), (r * .8, h - .1), (r * .35, h - .02), (r * .3, h), (.0001, h)], 14, x=x, z=z); M.mat('steel', (.6, .6, .6)); M.cyl(.02, h, h + .1, 8, x, z); M.mat('plain', tint, decay=.4); M.lathe([(r * .55, h - .05), (r * .55, h + .13), (r * .5, h + .13)], 12, ang=290, x=x, z=z)
def crate(M, x, y, z, ry=0, w=.6, d=.4, h=.3, tint=(1, 1, 1), mat='wood_old'):
    with M.at(x, y, z, ry):
        t = .012
        for i in range(3): a = .02 + i * (h - .02) / 3; M.mat(mat, np.array(tint) * M.r.uniform(.85, 1.1)); b = a + h / 3 - .025; M.box(-w / 2, a, d / 2 - t, w / 2, b, d / 2, .002); M.box(-w / 2, a, -d / 2, w / 2, b, -d / 2 + t, .002); M.box(-w / 2, a, -d / 2 + t, -w / 2 + t, b, d / 2 - t, .002); M.box(w / 2 - t, a, -d / 2 + t, w / 2, b, d / 2 - t, .002)
        M.box(-w / 2 + .01, .005, -d / 2 + .01, w / 2 - .01, .018, d / 2 - .01, .002); [M.box(sx * (w / 2 - .03) - .018, 0, sz * (d / 2 - .03) - .018, sx * (w / 2 - .03) + .018, h - .01, sz * (d / 2 - .03) + .018, .003) for sx in (-1, 1) for sz in (-1, 1)]
def pallet(M, x, y, z, ry=0, tint=(1, 1, 1)):
    with M.at(x, y, z, ry):
        M.mat('wood_old', tint)
        for i in range(7): a = -.6 + i * 1.2 / 6; M.box(-.5, .12, a - .045 if 0 < i < 6 else a - (0 if i == 0 else .1), .5, .142, a + .045 if 0 < i < 6 else a + (.1 if i == 0 else 0), .003)
        for sx in (-.44, 0, .44): M.box(sx - .05, .022, -.6, sx + .05, .12, .6, .004) if sx == 0 else [M.box(sx - .05, .022, z0, sx + .05, .12, z0 + .14, .004) for z0 in (-.6, -.07, .46)]; M.box(sx - .05, 0, -.6, sx + .05, .022, .6, .003)
def drum(M, x, z, tint='#3E5A66', decay=.45, y=0, lid=True):
    with M.at(x, y, z, M.r.uniform(0, 360)): M.mat('plain', tint, decay=decay); M.lathe([(.29, 0), (.295, .012), (.285, .025), (.285, .28), (.296, .295), (.285, .31), (.285, .57), (.296, .585), (.285, .60), (.285, .86), (.295, .875), (.29, .885), (.275, .885), (.275, .865), (.0001, .865)], 22)
def cloth(M, x, y, z, w, h, tint, ry=0, blow=.1, seed=0):
    """Laundry on a line."""
    r = np.random.default_rng(seed); xs, ys = np.linspace(-w / 2, w / 2, 29), np.linspace(0, -h, 13); ph = r.uniform(0, 6)
    with M.at(x, y, z, ry):
        G = np.array([[(a, b + .015 * math.cos(a / w * 6.28), blow * (b / h) ** 2 * -1 * (1 + .4 * math.sin(a * 7 + ph)) + .02 * math.sin(a * 14 + ph + b * 3)) for a in xs] for b in ys]); M.mat('fabric', tint); M.grid(G[::-1] + (0, 0, .003)); M.grid(G[::-1] - (0, 0, .003), flip=True)
        M.mat('wood_new'); [M.box(a - .008, -.03, -.008, a + .008, .05, .008, .002) for a in (-w / 2 + .03, w / 2 - .03)]
def bench(M, tint='#5A6B5C'):
    """Park bench, sits facing +z."""
    M.mat('siding', tint, decay=.3)
    for i in range(5): M.box(-.8, .43, -.20 + i * .095, .8, .46, -.12 + i * .095, .006)
    for i in range(3): y = .56 + i * .115; M.box(-.8, y, -.26 - i * .03, .8, y + .085, -.235 - i * .03, .006)
    M.mat('steel', (.35, .36, .37), decay=.35)
    for s in (-.62, .62): M.tube([(s, 0, .22), (s, .42, .20), (s, .42, -.22), (s, .90, -.345)], .02, 7, bend=.05); M.tube([(s, 0, -.32), (s, .42, -.2)], .02, 7); M.tube([(s, .42, .2), (s, .62, .2), (s, .64, -.26)], .016, 7, bend=.06)
