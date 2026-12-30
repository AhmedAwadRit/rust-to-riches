"""What is bolted or glued to the outside of any car: bumper sweep, lenses, bulbs, panes and their rubber, moldings, handles, mirrors, cowl, wipers, plates, aerial."""
from car import *
from kit import *
BUMP = getattr(own('numbers'), 'BUMP', (.078, .056))          # how far the bumpers stand out, front and rear
PB, RU = 'plastic_black', 'rubber'; BM = getattr(own('numbers'), 'BUMPER_MAT', PB)          # 'chrome' for bright bumpers
def bumper_path(front, ds=.03):
    """Half path, from the wheel opening to the middle, at its outermost line, z = 0."""
    sx = lambda y: WIDE(y) + .0165
    if front: f = lambda P: rmax(np.abs(P[:, 0]) - sx(P[:, 1]), P[:, 1] - FRONT(P[:, 0], .5) - BUMP[0], .085); y0, c = YF + ARCH_R + .004, V(.50, UN.y(1.60)); sg = 1
    else: f = lambda P: rmax(np.abs(P[:, 0]) - sx(P[:, 1]), REAR(P[:, 0], .5) - BUMP[1] - P[:, 1], .085); y0, c = YR - ARCH_R - .005, V(.50, UN.y(-1.50)); sg = -1
    def rays(ab):
        w = ab[:, 0]; L = abs(c[1] - y0); s = np.maximum(w - L, 0); a = np.minimum(s / .25, math.pi / 2); y = np.where(w < L, y0 + sg * w, c[1]); return np.stack([c[0] - np.maximum(s - .25 * math.pi / 2, 0), y, 0 * w], 1), np.stack([np.cos(a), sg * np.sin(a), 0 * a], 1)
    L = abs(c[1] - y0) + .25 * math.pi / 2 + c[0]; P = Chart(f, rays, 2).raw(np.stack([np.linspace(0, L, 160), np.zeros(160)], 1)); s = arclen(P)
    # close spacing round the corner, wide across the flat
    k = np.interp(np.linspace(0, 1, 26), [0, .12, .62, 1], [0, .085 / s[-1] * 1.3, .42 / s[-1], 1]); return np.stack([np.interp(k * s[-1], s, P[:, i]) for i in range(3)], 1)
def full(P): return np.vstack([P * [-1, 1, 1], P[::-1][1:]])
def bumper(front, prof_):
    """prof_(rpoly) gives the section: (out, z) from the upper inside round the face to the lower inside."""
    m = MB(); P = bumper_path(front); F = full(P); F = F if front else F[::-1]                    # keeps the outside on the same hand
    o = rpoly(prof_, .06, closed=False, arc=4)
    prof = np.stack([-o[:, 0], o[:, 1]], 1)                                                        # side axis points inward for this winding
    sweep(m, F, np.vstack([prof]), V(0, 0, 1), cprof=False, mat=BM, caps=False, ang=40)
    if (np.cross(m.p[0]['P'][m.p[0]['F'][0][1]] - m.p[0]['P'][m.p[0]['F'][0][0]], m.p[0]['P'][m.p[0]['F'][0][2]] - m.p[0]['P'][m.p[0]['F'][0][0]]) @ V(0, 0, 1)) < 0: m.flip()
    # closed ends at the wheel openings
    T, Sd, U = frames(F, V(0, 0, 1))
    for i, sg in ((0, -1), (-1, 1)):
        r = F[i] + Sd[i] * prof[:, :1] + U[i] * prof[:, 1:]; n = T[i] * sg; x = np.stack([(r - F[i]) @ Sd[i], r[:, 2]], 1); v, t = fill2(x)
        t = t if (np.cross(*(np.diff(F[i] + Sd[i] * v[t[0]][:, :1] + U[i] * v[t[0]][:, 1:], axis=0))) @ n) > 0 else t[:, ::-1]; m.add(F[i] + Sd[i] * v[:, :1] + U[i] * v[:, 1:], t, v[t], None, BM)
    return m, F
def flutes(P, N, u, amp, pitch, ax):
    """Bends normals like molded prism ribs in a lens."""
    return unit(N + ax * (amp * np.sin(u / pitch * 2 * np.pi))[:, None])
def lens(mb, ch, loop, us, vs, mat, off, amp=.35, pitch=.011, ax=V(1, 0, 0), along=0, thick=.004):
    k = len(mb.p); panel(mb, ch.shifted(off), loop, us=us, vs=vs, e=edge(gap=.0006, r=.0012, fold=thick), mat=mat)
    for q in mb.p[k:k+2]:
        if q['F'].shape[1] in (3, 4) and len(q['F']): u = q['UV'][..., along]; q['N'] = unit(q['N'] + A(ax) * (amp * np.sin(u / pitch * 2 * np.pi))[..., None])
    return mb
def bulb(mb, M, r=.009, l=.02, mat='bulb_glass'):
    lathe(mb, [(r * .8, 0), (r, l * .35), (r * .98, l * .7), (r * .7, l * .95), (0, l * 1.05)], 10, M, mat); lathe(mb, [(r * .95, -.012), (r * .95, 0), (r * .8, .001)], 10, M, 'steel_zinc')
def copy(m): o = MB(); o.p = [dict(q) for q in m.p]; return o
def fixf(q, d):
    """Turns a flat patch to face direction d."""
    x = q['P'][q['F'][len(q['F']) // 2]]; n = np.cross(x[1] - x[0], x[2] - x[0])
    if n @ d < 0: q['F'] = q['F'][:, ::-1]; q['UV'] = q['UV'][:, ::-1]; q['N'] = None if q['N'] is None else q['N'][:, ::-1]
def letters(txt, M, h, mat='chrome', t=.0016, sp=.12):
    """Block letters as small plates; only the few the car needs."""
    s = .19; L = {'P': [[(0,0),(s,0),(s,.36),(.62,.36),(.72,.46),(.72,.90),(.62,1),(0,1)], [(s,.52),(.50,.52),(.53,.55),(.53,.81),(.50,.84),(s,.84)]], 'i': [[(0,0),(s,0),(s,1),(0,1)]], 'c': [[(.1,0),(.62,0),(.72,.1),(.72,.30),(.53,.30),(.53,.17),(s,.17),(s,.83),(.53,.83),(.53,.70),(.72,.70),(.72,.90),(.62,1),(.1,1),(0,.9),(0,.1)]],
         'o': [[(.1,0),(.62,0),(.72,.1),(.72,.9),(.62,1),(.1,1),(0,.9),(0,.1)], [(s,.17),(.53,.17),(.53,.83),(s,.83)]], 'F': [[(0,0),(s,0),(s,.42),(.60,.42),(.60,.58),(s,.58),(s,.84),(.72,.84),(.72,1),(0,1)]], 'a': [[(0,0),(s,0),(s,.30),(.53,.30),(.53,0),(.72,0),(.72,.9),(.62,1),(.1,1),(0,.9)], [(s,.46),(.53,.46),(.53,.84),(s,.84)]],
         'z': [[(0,0),(.72,0),(.72,.17),(.24,.17),(.72,.80),(.72,1),(0,1),(0,.83),(.48,.83),(0,.2)]], 'r': [[(0,0),(s,0),(s,.36),(.34,.36),(.53,0),(.74,0),(.54,.38),(.62,.38),(.72,.48),(.72,.90),(.62,1),(0,1)], [(s,.52),(.50,.52),(.53,.55),(.53,.81),(.50,.84),(s,.84)]],
         'B': [[(0,0),(.62,0),(.72,.1),(.72,.42),(.64,.5),(.72,.58),(.72,.9),(.62,1),(0,1)], [(s,.17),(.53,.17),(.53,.42),(s,.42)], [(s,.58),(.53,.58),(.53,.83),(s,.83)]], 'e': [[(.1,0),(.72,0),(.72,.17),(s,.17),(s,.42),(.72,.42),(.72,.9),(.62,1),(.1,1),(0,.9),(0,.1)], [(s,.58),(.53,.58),(.53,.83),(s,.83)]],
         'm': [[(0,0),(s,0),(s,.83),(.41,.83),(.41,0),(.60,0),(.60,.83),(.82,.83),(.82,0),(1.01,0),(1.01,.9),(.91,1),(0,1)]], '2': [[(0,0),(.72,0),(.72,.17),(s,.17),(s,.42),(.62,.42),(.72,.52),(.72,.9),(.62,1),(0,1),(0,.83),(.53,.83),(.53,.58),(.1,.58),(0,.48)]],
         '3': [[(0,0),(.62,0),(.72,.1),(.72,.42),(.64,.5),(.72,.58),(.72,.9),(.62,1),(0,1),(0,.83),(.53,.83),(.53,.58),(.16,.58),(.16,.42),(.53,.42),(.53,.17),(0,.17)]], '0': [[(.1,0),(.62,0),(.72,.1),(.72,.9),(.62,1),(.1,1),(0,.9),(0,.1)], [(s,.17),(.53,.17),(.53,.83),(s,.83)]],
         '1': [[(.1,0),(.1+s,0),(.1+s,1),(.14,1),(-.02,.84),(-.02,.70),(.1,.78)]], '.': [[(0,0),(s,0),(s,.19),(0,.19)]], 'S': [[(0,0),(.62,0),(.72,.1),(.72,.49),(.62,.58),(s,.58),(s,.83),(.72,.83),(.72,1),(.1,1),(0,.9),(0,.52),(.1,.42),(.53,.42),(.53,.17),(0,.17)]]}
    L.update({'V': [[(.26,0),(.46,0),(.72,1),(.53,1),(.36,.24),(.19,1),(0,1)]], 'l': L['i'], 'L': [[(0,0),(.66,0),(.66,.17),(s,.17),(s,1),(0,1)]], '4': [[(.44,0),(.63,0),(.63,.22),(.76,.22),(.76,.39),(.63,.39),(.63,1),(.40,1),(0,.36),(0,.22),(.44,.22)], [(.21,.39),(.44,.39),(.44,.74)]],
              'K': [[(0,0),(s,0),(s,.36),(.28,.46),(.52,0),(.74,0),(.42,.60),(.70,1),(.48,1),(s,.58),(s,1),(0,1)]], 'a': [[(0,0),(s,0),(s,.36),(.53,.36),(.53,0),(.72,0),(.72,.90),(.62,1),(.1,1),(0,.90)], [(s,.53),(.53,.53),(.53,.83),(s,.83)]], 'n': [[(0,0),(s,0),(s,.83),(.53,.83),(.53,0),(.72,0),(.72,.9),(.62,1),(0,1)]]})
    m = MB(); x = 0
    for c in txt:
        if c == ' ': x += .4; continue
        g = L[c]; T = M.copy(); sh = lambda p: np.stack([(A(p)[:, 0] + x + A(p)[:, 1] * .16) * h, A(p)[:, 1] * h], 1); plate(m, sh(g[0]), t, [sh(q) for q in g[1:]], T, h * .012, mat, False); x += max(p[0] for p in g[0]) + sp
    return m, x * h
SEALP = lambda w, h: A([(-w, -.004), (-w, h * .35), (-w * .72, h * .88), (-w * .3, h), (w * .3, h * .86), (w * .8, h * .45), (w, h * .1), (w, -.004)])
def pane(ch, loop, us, vs, t=.004, off=0, mat='glass_clear'):
    m = MB(); panel(m, ch.shifted(off), loop, us=us, vs=vs, e=edge(gap=0, r=.0008, fold=t - .0008, seg=1), mat=mat, back=t); return m
def glasses():
    """name -> MB (glass), and seals"""
    g = {}; s = {}
    g['glass_windshield'] = pane(SCREEN, screen_loop(.010), np.linspace(-.6, .6, 19), DR.z(np.linspace(.94, 1.33, 9)), .0055, -.0035)
    m = MB(); P, N = SCREEN(screen_loop(.009), .001); sweep(m, P, SEALP(.0125, .0075), N, True, mat=RU); s['seal_windshield'] = m
    if LID != 'trunk': hw = hatch_window(); g['glass_hatch'] = pane(HATCH, offset2(ccw(hw), -.006 + .012), HT.x(np.linspace(-.48, .48, 14)), HT.z(np.linspace(.95, 1.25, 8)), .004, -.004); m = MB(); on_chart(m, HATCH, ccw(hw), SEALP(.0105, .006), .0005, True); s['seal_hatch_glass'] = m
    else: import common_trunk; common_trunk.rear_glass(g, s)
    qw = ccw(quarter_window()); g['glass_quarter_r'] = pane(SIDE, offset2(qw, .005), RM.y(np.linspace(-1.25, -.64, 12)) if DOORS == 2 else np.linspace(qw[:, 0].min() + .02, qw[:, 0].max() - .02, 10), DR.z(np.linspace(.95, 1.26, 6)), .004, -.004); m = MB(); on_chart(m, SIDE, qw, SEALP(.0100, .0055), .0005, True, ); s['seal_quarter_r'] = m
    door_glass(g, s); return g, s
def door_glass(g, s):
    dw = ccw(door_window()); g['glass_door_r'] = pane(SIDE, offset2(dw, -.006), DR.y(np.linspace(-.46, .56, 16)), DR.z(np.linspace(.93, 1.26, 6)), .004, -.013)
    m = MB(); q = offset2(dw, .002); on_chart(m, SIDE, q, rpoly([(-.006, -.018), (-.006, .0015, .002), (.003, .001, .002), (.006, -.007, .001), (.006, -.018)], .1, arc=2), 0, True); s['seal_door_glass_r'] = m
    k = dw[np.abs(dw[:, 1] - np.where(dw[:, 0] > -9, DR.z(.905) + (dw[:, 0] - DR.y(.6)) * -.008, 0)) < .012]; y = np.linspace(k[:, 0].max() + .005, k[:, 0].min() - .008, 12); z = np.interp(y, *zip(*sorted(map(tuple, k)))); m = MB(); on_chart(m, SIDE, np.stack([y, z - .001], 1), rpoly([(-.011, -.002), (-.011, .004, .002), (.004, .0065, .003), (.010, -.004, .001), (.008, -.012)], .1, arc=2)); zi = DR.z(.8985) + .0018; y = np.linspace(y[0], y[-1], 9); z = np.interp(y, *zip(*sorted(map(tuple, k)))); at = lambda d, h: np.stack([smooth_side(y, h) - d, y, h], 1); sheet(m, rows(at(.0262, 0 * y + zi), at(.0255, z), at(.0215, z + .005), at(.0172, z + .004), at(.0170, z - .008)), V(-1, 0, .5), 0, RU, 50); s['seal_waist_r'] = m          # with the lip inside: it closes the slot between glass and door
    return g, s
def drip():
    m = MB(); r = rail(.028); on_chart(m, SIDE, r, rpoly([(.0075, -.003), (.0075, .0075, .002), (.0045, .0085, .001), (.003, .0035, .001), (-.0045, .003, .001), (-.0075, -.003)], .1, arc=2), 0, mat='paint_body'); return m
def rub(y0, y1, z=lambda y: .478 - .010 * y):
    """Black molding with a groove along the lower side; z(y) is its line."""
    m = MB(); y = np.linspace(y0, y1, max(3, int(abs(y1 - y0) / .06))); on_chart(m, SIDE, np.stack([y, z(y)], 1), rpoly([(.026, -.002), (.026, .006, .003), (.021, .0105, .003), (.004, .0105, .001), (.003, .0085, .001), (-.003, .0085, .001), (-.004, .0105, .001), (-.021, .0105, .003), (-.026, .006, .003), (-.026, -.002)], .1, arc=2), mat=PB, ang=50, bulge=.003); return m
def handle(at=(-.430, .803)):
    """Pull flap in a black dish with a lock beside it. Right door."""
    m = MB(); ab = (DR.y(at[0]), DR.z(at[1])); M = on(SIDE, ab, 0, V(0, 1, 0)); d = rpoly([(-.070, -.029, .010), (.072, -.029, .010), (.072, .029, .010), (-.070, .029, .010)], .03); hole = rpoly([(-.062, -.021, .008), (.036, -.021, .008), (.036, .021, .008), (-.062, .021, .008)], .03); plate(m, d, .0055, [hole], M, .0018, PB, False)
    T = M.copy(); T[:3, 3] -= M[:3, 2] * .016; plate(m, offset2(ccw(hole), -.001), .001, (), T, .0002, PB, False); lathe(m, [(.0125, .004), (.0125, .0075), (.0110, .0085), (.0095, .0080), (0, .0080)], 18, M @ xf(V(.054, 0, 0)), 'chrome'); rbox(m, (.054, 0, .0082), (.0016, .009, .0012), .0003, 1, M, 'black_void')
    f = MB(); rbox(f, (-.013, .003, .0015), (.094, .031, .006), .0024, 2, M, PB, taper=lambda P: P + np.stack([0 * P[:, 0], 0 * P[:, 0], .003 * (1 - (P[:, 0] / .047) ** 2)], 1)); rbox(f, (-.013, -.0145, -.0015), (.094, .004, .010), .0015, 1, M, PB); return m, f
def mirror():
    """Right mirror on its sail plate. -> body, glass, pivot point"""
    m = MB(); dw = ccw(door_window()); z0 = DR.z(.9085); p = _shift(A0, .025 + .030); q = p + A_DIR * ((z0 - p[1]) / A_DIR[1]); a = V(q[0] + .003, z0); b = a + A_DIR * .150; c = V(b[0] + .004, z0 + .001)
    panel(m, SIDE.shifted(.0035), rpoly([(*a, .006), (*b, .012), (*c, .008)], .03), cell=.03, e=edge(gap=0, r=.0025, fold=.014), mat=PB); C, N = SIDE(np.array([[(a[0] * .42 + c[0] * .58), z0 + .040]]), .004); C = C[0]
    # arm and shell: a soft box, tapering outward, open toward the back
    n = 28; t = np.arange(n) / n * 2 * np.pi; ex = lambda k: (np.sign(np.cos(t)) * np.abs(np.cos(t)) ** (2 / k), np.sign(np.sin(t)) * np.abs(np.sin(t)) ** (2 / k)); cx, cz = ex(4.2); O = C + V(.108, -.010, .030); R = []
    for y, k, dx in ((-.028, 1.0, 0), (-.026, 1.03, 0), (-.018, 1.035, 0), (.006, 1.0, 0), (.026, .90, -.003), (.040, .72, -.008), (.048, .45, -.014), (.050, .0, -.018)): R.append(np.stack([O[0] + dx + cx * .084 * k - .006 * cz * k, O[1] + y + 0 * t - .10 * (cx * .084 * k) * .22, O[2] + cz * .051 * k + .004 * cx], 1))
    grid(m, np.stack(R, 1), cu=True, mat=PB, ang=60); g = m.p[-1]
    x = g['P'][g['F'][len(g['F']) // 2]]; nn = np.cross(x[1] - x[0], x[2] - x[0])
    if nn @ (x.mean(0) - O) < 0: tmp = MB(); tmp.p = m.p[-2:] if m.p[-1]['F'].shape[1] == 3 else m.p[-1:]; tmp.flip()
    R0 = R[0]; Ri = (R0 - R0.mean(0)) * .955 + R0.mean(0); Rj = Ri + V(0, .010, 0); r = MB(); grid(r, np.stack([R0, Ri, Rj], 1), cu=True, mat=PB); fx = r.p[0]; x = fx['P'][fx['F'][0]]
    if np.cross(x[1] - x[0], x[2] - x[0])[1] > 0: r.flip()
    m.join(r); gl = MB(); cap(gl, (R0 - R0.mean(0)) * .952 + R0.mean(0) + V(0, .006, 0), unit(V(.10 * .22, -1, 0)), 'mirror', .0016)
    A_ = [C + V(-.004, .002, -.004), C + V(.020, .006, .000), C + V(.045, .008, .010)]; sweep(m, smooth_path(A_, n=5), rpoly([(-.020, -.020, .010), (.020, -.020, .010), (.020, .020, .010), (-.020, .020, .010)], .1, arc=3), V(0, 0, 1), mat=PB); return m, gl, C
class Soft(Chart):
    """A chart with its hollow creases rounded off: every point is the mean of a small ring around it, but never under the surface."""
    def __init__(s, base, r=.018): s.b, s.d = base, np.vstack([[[0, 0]], np.stack([np.cos(np.arange(8) * math.pi / 4), np.sin(np.arange(8) * math.pi / 4)], 1)]) * r
    def raw(s, ab): ab = A(ab, float); return s.b.raw((ab[:, None] + s.d).reshape(-1, 2)).reshape(len(ab), 9, 3).mean(1)
    def __call__(s, ab, off=0): ab = A(ab, float); h = 2e-3; P = s.raw(ab); a, b = s.raw(ab + [h, 0]) - P, s.raw(ab + [0, h]) - P; N = unit(np.cross(a, b)); return P + N * (off + np.maximum(-s.b.f(P), 0)[:, None] * 1.1), N
def cowl_corner(tip):
    """Molded piece over the foot of the right pillar. It laps over the pillar, the side and the air intake, and its inner edge lies under the rubber. tip = (y, z) where hood, side and this piece meet, in the side chart."""
    t = V(*tip); up = lambda d: A0 + A_DIR * d; side = np.vstack([up(.062), up(.040), up(.016), up(.002) - [.002, .011], *[lerp(A0, t, k) - [0, .013] for k in (.15, .4, .6, .8)], t - [0, .010]]); side[:3] += V(-A_DIR[1], A_DIR[0]) * -.0095          # beside the rain gutter, then over the edge of the side
    P, _ = SIDE(side); zt = P[0, 2] - .004; zb = DR.z(.9135) + .003; z = np.array([zb + .034, lerp(zb + .034, zt, .5), zt]); g = ws_pt(XS(z) - .006, z); xi = XS(zb) - A([.100, .062, .034]); lo = ws_pt(xi, 0 * xi + zb); hb = lambda x: np.stack([x, HOOD_BACK(x) - .0075], 1)
    inv = lambda Q: HOOD.inv(Q, np.stack([Q[:, 0], Q[:, 1]], 1)); x = np.linspace(xi[0], inv(P[-1:])[0, 0] - .012, 6); rr = [0, 0, .010, .012, .010, .010, .010, .008, .004]; o = rpoly([(*p, r) for p, r in zip(inv(P), rr)] + [*map(tuple, hb(x[::-1]))] + [*map(tuple, inv(lo))] + [*map(tuple, inv(g))], .012)
    m = MB(); panel(m, Soft(HOOD).shifted(.0042), o, cell=.014, e=edge(gap=0, r=.002, fold=.011), mat=PB); return m
class Sunk(Chart):
    """The hood's chart, 4 mm deep, and 12 mm deep outside |x| = x0, where the corner pieces lie on it."""
    def __init__(s, x0): s.x0 = x0
    def __call__(s, ab, off=0): P, N = HOOD(ab, off); return P - N * (.004 + .008 * sstep((np.abs(P[:, :1]) - s.x0) / .025)), N
def cowl():
    """Black air intake between hood and windshield, with slots."""
    m = MB(); zw = DR.z(.9135); w_ = .694 if getattr(own('numbers'), 'COWL_CORNERS', None) else .700; x = HD.x(np.linspace(-w_, w_, 29)); yb = HOOD_BACK(x) - .0045; yf = WS(x, zw) - .002; o = [(np.stack([x, yf], 1), edge(gap=0, r=.002, fold=.006)), (np.stack([x[::-1], yb[::-1]], 1), edge(gap=0, r=.003, fold=.022))]; H_ = []
    for c in HD.x(np.r_[np.arange(-.555, -.20, .044), np.arange(.20, .57, .044)]):
        a = (HOOD_BACK(c) - .0045 + WS(c, zw)) / 2; H_.append(rpoly([(c - .017, a - .010, .003), (c + .017, a - .010, .003), (c + .017, a + .012, .003), (c - .017, a + .012, .003)], .1, arc=2))
    panel(m, Sunk(float(XS(zw)) - .092) if w_ < .7 else HOOD.shifted(-.004), [(A([*map(tuple, o[0][0]), ]), o[0][1]), (o[1][0], o[1][1])], [(h, edge(gap=0, r=.001, fold=.006, seg=1)) for h in H_], us=x[1:-1], cell=.03, mat=PB)
    q = np.stack([[HOOD(np.array([[a, lerp(HOOD_BACK(a) - .006, WS(a, zw), k)]]), -.017)[0][0] for k in (0, 1)] for a in HD.x(np.linspace(-.60, .60, 15))]); grid(m, q, mat='black_void'); fixf(m.p[-1], V(0, 0, 1))
    if getattr(own('numbers'), 'COWL_CORNERS', None): q = cowl_corner(own('numbers').COWL_CORNERS); m.join(q); m.join(q.mirrored())
    for x_ in (HD.x(-.27), HD.x(.27)):                                                      # washer jets
        J = on(HOOD, (x_, (HOOD_BACK(x_) - .0045 + WS(x_, zw)) / 2 - .016), -.004, V(1, 0, 0)); rbox(m, (0, 0, .0030), (.020, .013, .0065), .0025, 2, J, PB); rbox(m, (0, .0060, .0040), (.006, .003, .0025), .0008, 1, J, 'black_void')
    return m
def wiper(pivot, blade, ch=SCREEN):
    """Arm from the pivot to the middle of the blade; blade ends given in chart coordinates."""
    m = MB(); Pb, Nb = ch(np.linspace(blade[0], blade[1], 13), .0095); P0, N0 = ch(np.array([pivot]), 0); mid = Pb[6]; Nm = Nb[6]; base = P0[0] + N0[0] * .002
    lathe(m, [(.0135, -.02), (.0135, .004), (.0105, .012), (.0105, .017), (.0085, .020), (0, .021)], 14, xf(base, N0[0]), 'steel_black'); p = [base + N0[0] * .013, base + N0[0] * .020 + (mid - base) * .10, base + (mid - base) * .32 + N0[0] * .022, base + (mid - base) * .70 + N0[0] * .020, mid + Nm * .012]
    p = smooth_path(p, n=11); k = np.interp(np.linspace(0, 1, 11), [0, .25, .35, 1], [1.25, 1.2, .72, .55]); sweep(m, p, rpoly([(-.0065, -.0028, .001), (.0065, -.0028, .001), (.0065, .0030, .002), (-.0065, .0030, .002)], .1, arc=2), N0[0], mat='steel_black', scale=k)
    sweep(m, Pb, rpoly([(-.0040, .000, .001), (.0040, .000, .001), (.0032, .0050, .001), (-.0032, .0050, .001)], .1, arc=2), Nb, mat='steel_black'); sweep(m, Pb - Nb * .0045, [(-.0028, .0045), (-.0028, .0015), (-.0007, 0), (-.0005, -.0045), (.0005, -.0045), (.0007, 0), (.0028, .0015), (.0028, .0045)], Nb, mat=RU)
    q = Pb[[2, 4, 6, 8, 10]] + Nb[[2, 4, 6, 8, 10]] * A([.004, .009, .012, .009, .004])[:, None]; sweep(m, q, rpoly([(-.0045, -.0015), (.0045, -.0015), (.0045, .0015, .001), (-.0045, .0015, .001)], .1), Nb[[2, 4, 6, 8, 10]], mat='steel_black'); return m, base, N0[0]
def plate_no(front, z):
    """Number plate at height z in the middle: on the front bumper, or on the hatch."""
    m = MB(); M = xf(V(0, float(FRONT(0, .5)) + BUMP[0] + .004, z), V(0, 1, 0), V(-1, 0, 0)) if front else xf(V(0, float(REAR(0, z + .010)) - .003, z), TAIL(np.array([[0, z]]))[1][0], V(1, 0, 0)); o = rpoly([(-.260, -.055, .008), (.260, -.055, .008), (.260, .055, .008), (-.260, .055, .008)], .3, arc=3)
    plate(m, o, .0016, (), M, .0004, 'plate', True)
    for q in m.p[:1]: q['UV'] = q['UV'] / V(.52, .11) + .5
    f = MB(); plate(f, rpoly([(-.268, -.063, .012), (.268, -.063, .012), (.268, .063, .012), (-.268, .063, .012)], .3, arc=3), .006, [rpoly([(-.2595, -.0545, .008), (.2595, -.0545, .008), (.2595, .0545, .008), (-.2595, .0545, .008)], .3, arc=3)], M @ xf(V(0, 0, -.0035)), .001, PB, False)
    for x in (-.19, .19): lathe(m, [(.0055, .0016), (.0055, .0032), (.004, .0040), (0, .0040)], 10, M @ xf(V(x, .0, 0)), 'steel_zinc')
    return m, f, M
def aerial(at=(-.36, .20)):
    m = MB(); P, N = ROOFC(np.array([at])); p, n = P[0], N[0]; d = unit(V(-.02, -.62, .78)); lathe(m, [(.015, -.001), (.015, .004), (.011, .010), (.0085, .022), (.0065, .030), (0, .031)], 14, xf(p, unit(n * .7 + d * .3)), RU); tube(m, [p + d * .02, p + d * .20, p + d * .46], [.0022, .0017, .0011], 6, 'steel_bare'); lathe(m, [(0, 0), (.0026, .001), (.0026, .005), (0, .006)], 8, xf(p + d * .457, d), 'steel_bare'); return m
