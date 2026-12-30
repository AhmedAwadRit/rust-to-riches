"""The Fazzari Pico as a surface: one implicit body, the charts panels are drawn on, and every line two panels share.
All lines are for the right side (+X); the left side is mirrored."""
from kit import *

YF, YR = 1.18, -1.18                 # axles
WR, WZ = .2735, .2735                # 155/70 R13
TRACK_F, TRACK_R = .668, .670        # half
ARCH_R, ARCH_Z, ARCH_N = .322, .286, 2.35

zs = lambda y: .772 - .038 * np.asarray(y, float)              # shoulder crease; the hood is cut along it
_T = Spline([(-1.80, -.050), (-1.45, -.022), (-1.0, -.007), (-.4, 0), (.3, -.001), (.8, -.008), (1.2, -.020), (1.5, -.036), (1.85, -.066)])
def arch_d(y, z, yc):
    """Distance outside a wheel opening: slightly squared circle above, straight down below."""
    dy, dz = np.abs(y - yc), np.maximum(z - ARCH_Z, 0); return (dy ** ARCH_N + dz ** ARCH_N) ** (1 / ARCH_N) - ARCH_R
def S(y, z):
    """Half width of the side, sill to roof."""
    y, z = np.asarray(y, float), np.asarray(z, float); t = hinge(z - zs(y), .0035); q = np.minimum(z, zs(y))
    w = .772 - .180 * (q - .54) ** 2 - .32 * hinge(.285 - z, .012) - .30 * t - .085 * t * t + _T(y)
    for yc, h in ((YF, .0150), (YR, .0135)):
        d = arch_d(y, z, yc); fade = np.where((y - yc) * np.sign(yc) > 0, sstep((z - .480) / .10), .35 + .65 * sstep((z - .175) / .09)); w = w + h * fade * (1 - sstep((d - .020) / .034)) * np.where(d < .3, 1, 0)
    return w
_H = Spline([(.6, .918), (.85, .905), (1.1, .886), (1.35, .857), (1.55, .823), (1.70, .787), (1.82, .752)])
_k = Spline([(.6, .60), (1.2, .62), (1.8, .50)])
def H(x, y):
    """Hood height, with a flat raised middle."""
    u = np.abs(x) / .6; return _H(y) - _k(y) * (.020 * u ** 2 + .012 * u ** 4) + .0065 * (1 - sstep((np.abs(x) - .285) / .030)) * sstep((1.80 - y) / .16)
_R = Spline([(.52, 1.336), (.32, 1.370), (.02, 1.398), (-.45, 1.4085), (-.9, 1.4015), (-1.25, 1.384), (-1.5, 1.362)])
def ROOF(x, y): u = np.abs(x) / .55; return _R(np.minimum(y, .52)) - .030 * u ** 2 - .012 * u ** 4
def WS(x, z): return .800 - 1.09 * (z - .91) + .09 * (z - .91) ** 2 - .068 * (np.asarray(x) / .6) ** 2          # windshield y
def FRONT(x, z): u = np.abs(x) / .7; return 1.797 - .050 * u ** 2 - .036 * u ** 4 - .10 * (z - .55) - .25 * hinge(z - .70, .01)
def REAR(x, z): u = np.abs(x) / .7; return -1.700 + .040 * u ** 2 + .030 * u ** 4 + .05 * (z - .5) + .40 * hinge(z - .905, .018)
def body(P):
    x, y, z = np.abs(P[:, 0]), P[:, 1], P[:, 2]
    side = (x - S(y, z)) * .97; top = np.minimum(rmax(z - ROOF(x, y), (y - WS(x, z)) * .68, .030), (z - H(x, y)) * .985)
    f = rmax(side, top, np.where(y > .7, .042, .030)); f = rmax(f, y - FRONT(x, z), .060); return rmax(f, (REAR(x, z) - y) * .95, .058)

# ---- charts
RHO = .165; Q = RHO * math.pi / 2; YA = 1.58
YB = lambda z: REAR(.62, z) + .172                              # where the side starts to turn into the tail; follows the rear pillar
def _side(ab):
    """(w, z): w is y along the side, then the way round the corner. Continues across the nose and the tail."""
    w, z = ab[:, 0], ab[:, 1]; yb = YB(z); y = np.clip(w, yb, YA); x0 = S(y, np.clip(z, .3, 1.3)) - .17; s = np.maximum(np.maximum(yb - w, w - YA), 0); a = np.minimum(s / RHO, math.pi / 2)
    return np.stack([x0 - np.maximum(s - Q, 0), y, z], 1), np.stack([np.cos(a), np.sin(a) * np.where(w < yb, -1, 1), 0 * a], 1)
SIDE = Chart(body, _side)
def dome(p0, r, q0, q1, zc, ry=None):
    """Seen from above, folding down over all four sides. q runs forward."""
    ry = ry or r
    def rays(ab):
        p, q = ab[:, 0], ab[:, 1]; a = np.clip((np.abs(p) - p0) / r, 0, math.pi / 2) * np.sign(p); b = np.clip((q - q1) / ry, 0, math.pi / 2) - np.clip((q0 - q) / ry, 0, math.pi / 2)
        return np.stack([np.clip(p, -p0, p0), np.clip(q, q0, q1), np.full(len(p), zc)], 1), unit(np.stack([np.sin(a), np.sin(b), np.cos(a) * np.cos(b)], 1))
    return Chart(body, rays)
HOOD = dome(.57, .17, .3, 1.62, .665)
ROOFC = dome(.42, .16, -1.27, .17, 1.22)
def _hatch(ab):
    x, b = ab[:, 0], ab[:, 1]; a = np.clip((b - 1.16) / .24, 0, math.pi / 2); return np.stack([x, np.full(len(x), -1.26), np.minimum(b, 1.16)], 1), np.stack([0 * a, -np.cos(a), np.sin(a)], 1)
HATCH = Chart(body, _hatch)
FACE = Chart(body, lambda ab: (np.stack([ab[:, 0], np.full(len(ab), 1.3), ab[:, 1]], 1), np.broadcast_to(V(0, 1, 0), (len(ab), 3))))
TAIL = Chart(body, lambda ab: (np.stack([ab[:, 0], np.full(len(ab), -1.3), ab[:, 1]], 1), np.broadcast_to(V(0, -1, 0), (len(ab), 3))))
WSC = Chart(body, lambda ab: (np.stack([ab[:, 0], WS(ab[:, 0], ab[:, 1]) - .25, ab[:, 1] - .15], 1), np.broadcast_to(unit(V(0, .8, .5)), (len(ab), 3))))  # not used for panels
def w_tail(x, z):
    """Side chart w of a point on the tail."""
    x, z = np.atleast_1d(np.asarray(x, float)), np.atleast_1d(np.asarray(z, float)); x, z = np.broadcast_arrays(x, z); P, _ = TAIL(np.stack([x, z], 1)); return SIDE.inv(P, np.stack([YB(z) - Q - np.maximum(.555 - x, -.12), z], 1))
def w_face(x, z):
    """Side chart w of a point on the nose."""
    x, z = np.atleast_1d(np.asarray(x, float)), np.atleast_1d(np.asarray(z, float)); x, z = np.broadcast_arrays(x, z); P, _ = FACE(np.stack([x, z], 1)); return SIDE.inv(P, np.stack([YA + Q + np.maximum(.55 - x, -.12), z], 1))
def on(ch, ab, off=0, x=None):
    """4x4 frame on a chart: z out of the surface, x along the first chart axis (or the given vector)."""
    ab = A([ab], float); P, N = ch(ab, off); q, _ = ch(ab + [1e-3, 0], off); return xf(P[0], N[0], q[0] - P[0] if x is None else x)
def ws_pt(x, z): x, z = np.broadcast_arrays(np.asarray(x, float), np.asarray(z, float)); return np.stack([x, WS(x, z), z], 1)
class Screen(Chart):
    """The windshield itself, without the body around it: (x, z)."""
    def __init__(s): pass
    def __call__(s, ab, off=0):
        ab = A(ab, float); h = 1e-3; P = ws_pt(ab[:, 0], ab[:, 1]); a = ws_pt(ab[:, 0] + h, ab[:, 1]) - P; b = ws_pt(ab[:, 0], ab[:, 1] + h) - P; N = unit(np.cross(b, a)); return P + N * off, N
SCREEN = Screen()

# ---- lines
def arch(yc, z0, z1=None, n=26):
    """From the front bottom of a wheel opening over the top to its rear bottom, in (y, z)."""
    t = np.linspace(0, math.pi, n + 1); c, s = np.cos(t), np.sin(t); k = 2 / ARCH_N
    P = np.stack([yc + ARCH_R * np.sign(c) * np.abs(c) ** k, ARCH_Z + ARCH_R * np.abs(s) ** k], 1); z1 = z0 if z1 is None else z1; P = resample(P, n=n + 1); k = len(P) // 2
    def end(Q, z):                                          # Q runs from the top down; stop at z or go on straight
        if z < ARCH_Z: return np.vstack([Q, [[Q[-1, 0], z]]])
        i = np.argmax(Q[:, 1] < z); t = (Q[i-1, 1] - z) / (Q[i-1, 1] - Q[i, 1]); return np.vstack([Q[:i], [lerp(Q[i-1], Q[i], t)]])
    return np.vstack([end(P[k::-1], z0)[::-1], end(P[k:], z1)[1:]])
YD, YE = .655, -.530                 # door gap, front and rear
A_DIR = unit(V(-.418, .432))         # the pillar in side view
A0 = V(.706, .888)                   # rail starts here
def along(p, d, y): return p + d * ((y - p[0]) / d[0])
RAIL_ROOF = Spline([(.24, 1.329), (.0, 1.3365), (-.25, 1.3395), (-.60, 1.3390), (-1.0, 1.330), (-1.40, 1.303)])
def meet(p, d, f):
    """Where a line through p along d reaches the height f(y)."""
    t = 0.
    for _ in range(30): q = p + d * t; t += (float(f(q[0])) - q[1]) / d[1] * .9
    return p + d * t
def rail(ds=.03):
    """Drip rail, base of the A pillar to the top rear corner, in the side chart."""
    b = meet(A0, A_DIR, RAIL_ROOF); r = [(y, float(RAIL_ROOF(y))) for y in np.linspace(b[0] - .09, -1.425, 30)]
    return resample(rpoly([tuple(A0), (*b, .10)] + r, .02, closed=False, arc=8), ds)
def _shift(p, d): return p + V(-A_DIR[1], A_DIR[0]) * d      # d > 0: down and back
def door_loop(ds=.04):
    p = _shift(A0, .025); a = along(p, A_DIR, YD); top = lambda y: float(RAIL_ROOF(y)) - .027; b = meet(p, A_DIR, top)
    return rpoly([(YD, .262, .012), (YD, float(zs(YD))), (*a, .030), (b[0], b[1], .070), (.12, top(.12)), (0, top(0)), (-.25, top(-.25)), (-.492, top(-.49), .040), (YE + .004, .90, .2), (YE, .262, .045)], ds)
def door_window(ds=.035):
    p = _shift(A0, .025 + .036); q = p + A_DIR * ((.905 - p[1]) / A_DIR[1]); top = lambda y: float(RAIL_ROOF(y)) - .064; b = meet(p, A_DIR, top)
    return rpoly([(*q, .010), (b[0], b[1], .045), (.05, top(.05)), (-.2, top(-.2)), (-.452, top(-.45), .030), (-.484, .914, .018)], ds)
def quarter_window(ds=.03):
    t = lambda y: float(RAIL_ROOF(y)) - .058
    return rpoly([(-.605, t(-.6), .030), (-.636, .919, .020), (-1.06, .925, .10), (-1.292, 1.000, .040), (-1.170, t(-1.17), .055)], ds)
XG = Spline([(.25, .585), (.80, .585), (.95, .578), (1.10, .556), (1.25, .527), (1.32, .512)])     # hatch gap, half width by height
HZ0 = .537                           # hatch bottom gap
def hatch_loop(ds=.04):
    """In the hatch chart (x, b)."""
    s = [(float(XG(z)), z) for z in np.linspace(.60, 1.16, 9)]; q = [(float(XG(z)), z) for z in (1.21, 1.26)]; bt = 1.355
    r = [(.585, HZ0, .045)] + s + q + [(.506, bt, .075)]; l = [(-p[0],) + tuple(p[1:]) for p in r[::-1]]; return rpoly(r + l, ds)
def hood_line(w): return np.maximum(zs(np.clip(w, .5, 1.72)), .7066)
HOOD_BACK = lambda x: .852 - .052 * (np.minimum(np.abs(x), .72) / .7) ** 2
