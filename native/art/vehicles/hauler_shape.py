"""The Stallard Hauler as two surfaces: the cab with its nose (body) and the bed (bbody). Both have the same side S, so every line runs on from one to the other.
All lines are for the right side (+X); the left side is mirrored. Sizes and places come from hauler_numbers.py."""
from kit import *
from common_shape import *
from hauler_numbers import *
_zs = Spline([(-2.7, 1.112), (-1.2, 1.120), (.3, 1.122), (1.2, 1.119), (1.9, 1.108), (2.4, 1.088), (2.6, 1.078)])
zs = lambda y: _zs(np.asarray(y, float))                        # shoulder crease, lamp to lamp
_T = Spline([(-2.62, -.016), (-2.2, -.006), (-1.5, 0), (0, 0), (1.2, -.001), (1.8, -.008), (2.2, -.022), (2.55, -.046)])
WIDE = lambda y: .985 + _T(y)
RIBS = .892, .938                                               # the two pressed ribs every Stallard wears along its side
def ribs(y, z):
    r = sum(1 - sstep((np.abs(z - c) - .008) / .0075) for c in RIBS); return .0058 * r * sstep((2.335 - y) / .07) * sstep((y + 2.435) / .06)
def _side(y, z, e): t = hinge(z - zs(y), e); q = np.minimum(z, zs(y)); return .985 - .105 * (q - .84) ** 2 - .27 * hinge(.560 - z, .016) - .275 * t - .070 * t * t + _T(y)
def S(y, z):
    """Half width of the side, sill to roof."""
    y, z = np.asarray(y, float), np.asarray(z, float); w = _side(y, z, .005) + ribs(y, z)
    for yc, h in ((YF, .0165), (YR, .0165)):
        d = arch_d(y, z, yc); fade = np.where((y - yc) * np.sign(yc) > 0, sstep((z - .585) / .11), sstep((z - .485) / .11)); w = w + h * fade * (1 - sstep((d - .026) / .022)) * np.where(d < .3, 1, 0)
    return w
def smooth_side(y, z): return _side(np.asarray(y, float), np.asarray(z, float), .02)
_H = Spline([(.9, 1.204), (1.2, 1.194), (1.5, 1.187), (1.8, 1.177), (2.1, 1.163), (2.35, 1.144), (2.6, 1.112)])
BROW = .395                                                     # half width of the raised middle of the hood
def H(x, y): u = np.abs(x) / .93; return _H(y) - .024 * u ** 2 - .020 * u ** 6 + .011 * (1 - sstep((np.abs(x) - BROW) / .032)) * sstep((2.60 - y) / .13)
_R = Spline([(1.0, 1.680), (.78, 1.7225), (.55, 1.7465), (.2, 1.7585), (-.1, 1.7570), (-.35, 1.7430), (-.6, 1.722)])
def ROOF(x, y): u = np.abs(x) / .76; return _R(np.minimum(y, .98)) - .024 * u ** 2 - .016 * u ** 4
def WS(x, z): return 1.110 - .660 * (z - 1.197) + .050 * (z - 1.197) ** 2 - .060 * (np.asarray(x) / .8) ** 2       # windshield y
def FRONT(x, z): u = np.abs(x) / .9; return 2.530 - .034 * u ** 2 - .034 * u ** 4 - .05 * (z - .85) - .40 * hinge(z - 1.072, .010)
def CB(x, z): u = np.abs(x) / .8; return -.420 + .010 * u ** 2 + .150 * hinge(z - 1.190, .015)                        # cab back
def REAR(x, z): u = np.abs(x) / .9; return BB + .012 * u ** 2 + .012 * u ** 4                                       # bed, seen from behind
def body(P):
    x, y, z = np.abs(P[:, 0]), P[:, 1], P[:, 2]
    side = (x - S(y, z)) * .97; top = np.minimum(rmax(z - ROOF(x, y), (y - WS(x, z)) * .80, .030), (z - H(x, y)) * .985)
    f = rmax(side, top, np.where(y > 1.1, .046, .036)); f = rmax(f, y - FRONT(x, z), .046); return rmax(f, CB(x, z) - y, .060)
def bbody(P):
    x, y, z = np.abs(P[:, 0]), P[:, 1], P[:, 2]; f = rmax((x - S(y, z)) * .97, z - BT, .022); return rmax(f, REAR(x, z) - y, .040)
# ---- charts
RHO = .165; Q = RHO * math.pi / 2; YA = 2.335
YB = lambda z: CB(.80, z) + .140
SIDE = side_chart(body, S, YB, YA, RHO)
YBb = lambda z: REAR(.85, z) + .140
BSIDE = side_chart(bbody, S, YBb, 9., RHO)
HOOD = dome(body, .78, .17, .9, 2.33, .88)
ROOFC = dome(body, .64, .17, -.205, .615, 1.565)
BTOP = dome(bbody, .87, .10, -2.47, 9., 1.03)
FACE = flat_chart(body, 2.0, 1)
CABB = flat_chart(body, .10, -1)
BTAIL = flat_chart(bbody, -2.3, -1)
def _w(flat, ch, x, z, s, y0):
    x, z = np.broadcast_arrays(np.atleast_1d(np.asarray(x, float)), np.atleast_1d(np.asarray(z, float))); P, _ = flat(np.stack([x, z], 1)); y = y0(z) if callable(y0) else y0 + 0 * z
    x0 = S(y, np.clip(z, .3, 1.3)) - .17; return ch.inv(P, np.stack([y + s * (Q + np.maximum(x0 - x, -.12)), z], 1))
w_face = lambda x, z: _w(FACE, SIDE, x, z, 1, YA)               # side chart w of a point on the nose
w_back = lambda x, z: _w(CABB, SIDE, x, z, -1, YB)              # ... on the back of the cab
w_tail = lambda x, z: _w(BTAIL, BSIDE, x, z, -1, YBb)           # bed chart w of a point on its tail
def ws_pt(x, z): x, z = np.broadcast_arrays(np.asarray(x, float), np.asarray(z, float)); return np.stack([x, WS(x, z), z], 1)
SCREEN = Screen(ws_pt)
# ---- lines
A_DIR = unit(V(-.628, 1.)); A0 = V(1.012, 1.180)                # the pillar in side view; the drip rail starts here
RAIL_ROOF = Spline([(.72, 1.663), (.5, 1.6765), (.2, 1.6830), (-.1, 1.6815), (-.36, 1.669)])
RAIL_END = -.300
XS = lambda z: .858 - (z - 1.197) * .300                        # half width of the windshield
def rail(ds=.03):
    """Drip rail, base of the A pillar to the rear corner of the cab, in the side chart."""
    b = meet(A0, A_DIR, RAIL_ROOF); r = [(y, float(RAIL_ROOF(y))) for y in np.linspace(b[0] - .09, RAIL_END, 16)]; return resample(rpoly([tuple(A0), (*b, .10)] + r, .02, closed=False, arc=8), ds)
def _shift(p, d): return p + V(-A_DIR[1], A_DIR[0]) * d         # d > 0: down and back
def door_loop(ds=.04):
    p = _shift(A0, .026); a = along(p, A_DIR, YD); top = lambda y: float(RAIL_ROOF(y)) - .028; b = meet(p, A_DIR, top)
    return rpoly([(YD, SILL, .014), (YD, float(zs(YD))), (*a, .025), (b[0], b[1], .075), (.5, top(.5)), (.3, top(.3)), (.1, top(.1)), (YE + .010, top(YE), .048), (YE + .003, 1.20, .2), (YE, SILL, .050)], ds)
def door_window(ds=.035):
    p = _shift(A0, .026 + .040); q = p + A_DIR * ((1.197 - p[1]) / A_DIR[1]); top = lambda y: float(RAIL_ROOF(y)) - .070; b = meet(p, A_DIR, top)
    return rpoly([(*q, .012), (b[0], b[1], .050), (.45, top(.45)), (.2, top(.2)), (YE + .056, top(YE), .036), (YE + .050, 1.205, .020)], ds)
XB = lambda z: .845 - .300 * np.maximum(np.asarray(z, float) - 1.19, 0)     # seam between the side of the cab and its back, on the back
ZT = lambda x: 1.690 - .012 * (np.asarray(x) / .7) ** 2          # seam between the back and the roof
def back_window(ds=.035): return rpoly([(.650, 1.245, .050), (.580, 1.592, .055), (-.580, 1.592, .055), (-.650, 1.245, .050)], ds)
HX = .846                                                       # half width of the hood: the fender keeps a strip of its own beside it
HOOD_BACK = lambda x: 1.165 - .052 * (np.minimum(np.abs(x), HX) / HX) ** 2
ZF = 1.066                                                      # lower edge of the hood on the nose
def glass_foot(p, d=0):
    """y where the hood surface meets the glass, for places p across the hood chart (beyond the flat middle these are not x any more)."""
    p = np.asarray(p, float); y = 0 * p + 1.20
    for _ in range(14): X = HOOD.raw(np.stack([p, y], 1)); y = WS(X[:, 0], X[:, 2]) + .0015
    return y - .0015 + d
def drop(ch, p, z, lo, hi):
    """Hood chart q where the surface at p has come down to height z in front."""
    p = np.atleast_1d(np.asarray(p, float)); lo, hi = np.full(len(p), lo), np.full(len(p), hi)
    for _ in range(40): m = (lo + hi) / 2; u = ch.raw(np.stack([p, m], 1))[:, 2] > z; lo = np.where(u, m, lo); hi = np.where(u, hi, m)
    return lo
def hood_edge(q0, q1): return np.r_[np.linspace(q0, 2.30, 20), [q for q in np.arange(2.33, 2.60, .013) if q < q1 - .004], q1]      # both sides of the gap use the same points, or it would open in the rounding
def hood_outline():
    qf = float(drop(HOOD, HX, ZF, 2.33, 2.595)[0]); qs = hood_edge(HOOD_BACK(HX), qf); sd = np.stack([0 * qs + HX, qs], 1); pf = np.r_[HX - A([.007, .016, .027, .040, .056, .075]), np.linspace(HX - .10, .10 - HX, 28), A([.075, .056, .040, .027, .016, .007]) - HX]; fr = np.stack([pf, drop(HOOD, pf, ZF, 2.33, 2.595)], 1)
    pb = np.linspace(-HX, HX, 30)[:-1]; return np.vstack([np.stack([pb, HOOD_BACK(pb)], 1), sd, fr, (sd * [-1, 1])[::-1][:-1]])
def hood_side(z): return HOOD.raw(np.array([[HX, float(drop(HOOD, HX, z, 2.33, 2.595)[0])]]))[0]      # the hood's side edge where it has come down to height z: the chart is bent there, so x is not HX
zj = lambda y: zs(np.minimum(y, 2.40)) - .006                   # seam in the rounding between fender side and fender top
def fender_top(n=34, y0=1.128):
    """That seam in space: from the cowl to the nose and round to the edge of the hood; and its place in the side chart."""
    X = hood_side(float(zj(2.45))); w1 = float(w_face(X[0], X[2])[0, 0]); w = np.linspace(y0, w1, n * 8)[:-1]; q = np.stack([w, zj(w)], 1); J = SIDE.raw(q); k = int(np.nonzero(np.linalg.norm(J - X, axis=1) > .013)[0][-1]) + 1; i = np.unique(np.r_[np.arange(0, k, 8), k - 1]); return J[i], q[i]       # stops where the strip beside the hood gets too thin: the corner belongs to the side
TIP = 1.092                                                     # height on the hood's edge where that strip ends
def ind_loop(ds=.02, g=0): a = float(w_face(HX + .017, .87)[0, 0]) + g; return rpoly([(2.352 - g, .786 - g, .010), (2.352 - g, 1.022 + g, .010), (a, 1.022 + g, .010), (a, .786 - g, .010)], ds)
def tail_loop(ds=.022, g=0): a = float(w_tail(.822, .9)[0, 0]) - g; return rpoly([(-2.452 + g, .792 - g, .012), (-2.452 + g, 1.062 + g, .012), (a, 1.062 + g, .012), (a, .792 - g, .012)], ds)
def flap_loop(ds=.03): return rpoly([(-.740, .960, .016), (-.740, 1.090, .016), (-.880, 1.090, .016), (-.880, .960, .016)], ds)
GX = .789                                                       # tailgate, half width
def gate_loop(ds=.04): return rpoly([(GX, HZ0, .012), (GX, BT - .004, .006), (-GX, BT - .004, .006), (-GX, HZ0, .012)], ds)
def screen_loop(g=0, ds=.03):
    """Windshield opening in (x, z), g inside the line where the body skin ends."""
    x = lambda z: XS(z) - .02 * sstep((z - 1.62) / .06) - g; zz = np.r_[np.linspace(1.25, 1.61, 7), 1.624, 1.636, 1.648, 1.660]; tp = [(q, 1.6760 + .0150 * (1 - (q / .69) ** 2) - g) for q in np.linspace(.60, -.60, 11)]
    r = [(float(x(1.200)), 1.1985 + g, .030)] + [(float(x(z)), z) for z in zz] + [(float(x(1.675)) - .004, 1.6755 - g, .012)]; l = [(-p[0],) + tuple(p[1:]) for p in r[::-1]]; return rpoly(r + tp + l, ds)
