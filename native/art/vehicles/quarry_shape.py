"""The Stallard Quarry as one surface: nose, upright cab with flat glass, square tail. The same shoulder, ribs and face as the Hauler, set higher and shorter.
All lines are for the right side (+X); the left side is mirrored. Sizes and places come from quarry_numbers.py."""
from kit import *
from common_shape import *
from quarry_numbers import *
_zs = Spline([(-2.0, 1.158), (-1.2, 1.166), (0, 1.170), (.8, 1.168), (1.3, 1.160), (1.7, 1.147), (1.9, 1.139)])
zs = lambda y: _zs(np.asarray(y, float))                        # shoulder crease, lamp to lamp
_T = Spline([(-1.85, -.014), (-1.5, -.004), (-.9, 0), (.6, 0), (1.1, -.004), (1.5, -.016), (1.8, -.034)])
WIDE = lambda y: .830 + _T(y)
RIBS = .940, .988                                               # the two pressed ribs every Stallard wears along its side
def ribs(y, z):
    r = sum(1 - sstep((np.abs(z - c) - .0085) / .0075) for c in RIBS); return .0062 * r * sstep((1.640 - y) / .06) * sstep((y + 1.660) / .05)
def _side(y, z, e): t = hinge(z - zs(y), e); q = np.minimum(z, zs(y)); return .830 - .075 * (q - .90) ** 2 - .20 * hinge(.660 - z, .016) - .150 * t - .010 * t * t + _T(y)
def S(y, z):
    """Half width of the side, sill to roof."""
    y, z = np.asarray(y, float), np.asarray(z, float); w = _side(y, z, .004) + ribs(y, z)
    for yc in (YF, YR): d = arch_d(y, z, yc); w = w + .024 * sstep((z - np.where(y < yc, LOW + .085 if yc == YF else .745, .725 if yc == YF else LOW + .085)) / .11) * (1 - sstep((d - .040) / .018)) * np.where(d < .3, 1, 0)      # a broad flat lip round each wheel, running out toward the lower edge
    return w
def smooth_side(y, z): return _side(np.asarray(y, float), np.asarray(z, float), .02)
_H = Spline([(.4, 1.243), (.7, 1.238), (1.0, 1.232), (1.3, 1.222), (1.55, 1.208), (1.75, 1.190), (1.95, 1.166)])
BROW = .325                                                     # half width of the raised middle of the hood
def H(x, y): u = np.abs(x) / .78; return _H(y) - .014 * u ** 2 - .020 * u ** 6 + .012 * (1 - sstep((np.abs(x) - BROW) / .028)) * sstep((1.87 - y) / .12)
_R = Spline([(.60, 1.806), (.46, 1.838), (.25, 1.857), (-.1, 1.867), (-.7, 1.868), (-1.1, 1.858), (-1.4, 1.844), (-1.7, 1.822)])
ROOFRIB = .185, .370, .0                                        # pressed ribs along the roof
def ROOF(x, y):
    u = np.abs(x) / .70; r = sum(1 - sstep((np.abs(np.abs(x) - c) - .016) / .012) for c in ROOFRIB); return _R(np.minimum(y, .58)) - .018 * u ** 2 - .014 * u ** 4 + .0055 * r * sstep((.20 - y) / .05) * sstep((y + 1.400) / .05)
def WS(x, z): return .735 - .400 * (z - 1.245) + 0 * np.asarray(x, float)                                          # windshield y: flat glass
def FRONT(x, z): u = np.abs(x) / .75; return 1.800 - .020 * u ** 2 - .020 * u ** 4 - .03 * (z - .90) - .40 * hinge(z - 1.130, .010)
def REAR(x, z): u = np.abs(x) / .8; return -1.800 + .006 * u ** 2 + .010 * u ** 4 + .300 * hinge(z - 1.205, .016)    # tail: upright to the shoulder, then the glass leans in as far as the windshield does
def body(P):
    x, y, z = np.abs(P[:, 0]), P[:, 1], P[:, 2]
    side = (x - S(y, z)) * .98; top = np.minimum(rmax(z - ROOF(x, y), (y - WS(x, z)) * .94, .026), (z - H(x, y)) * .985)
    f = rmax(side, top, np.where(y > .76, .038, .034)); f = rmax(f, y - FRONT(x, z), .040); return rmax(f, (REAR(x, z) - y), .048)
# ---- charts
RHO = .125; Q = RHO * math.pi / 2; YA = 1.660
YB = lambda z: REAR(.72, z) + .112
SIDE = side_chart(body, S, YB, YA, RHO)
HOOD = dome(body, .64, .15, .55, 1.625, .95)
ROOFC = dome(body, .575, .14, -1.440, .330, 1.68)
FACE = flat_chart(body, 1.3, 1)
TAIL = flat_chart(body, -1.4, -1)
def _w(flat, x, z, s, y0):
    x, z = np.broadcast_arrays(np.atleast_1d(np.asarray(x, float)), np.atleast_1d(np.asarray(z, float))); P, _ = flat(np.stack([x, z], 1)); y = y0(z) if callable(y0) else y0 + 0 * z
    x0 = S(y, np.clip(z, .3, 1.3)) - .17; return SIDE.inv(P, np.stack([y + s * (Q + np.maximum(x0 - x, -.12)), z], 1))
w_face = lambda x, z: _w(FACE, x, z, 1, YA)                     # side chart w of a point on the nose
w_back = lambda x, z: _w(TAIL, x, z, -1, YB)                    # ... on the tail
def ws_pt(x, z): x, z = np.broadcast_arrays(np.asarray(x, float), np.asarray(z, float)); return np.stack([x, WS(x, z), z], 1)
SCREEN = Screen(ws_pt)
# ---- lines
A_DIR = unit(V(-.400, 1.)); A0 = V(.672, 1.222)                 # the pillar in side view; the drip rail starts here
RAIL_ROOF = Spline([(.50, 1.784), (.3, 1.7915), (-.1, 1.7965), (-.7, 1.7950), (-1.1, 1.7890), (-1.5, 1.7750)])
RAIL_END = -1.450
XS = lambda z: .748 - (z - 1.245) * .150                        # half width of the windshield
def rail(ds=.03):
    """Drip rail, base of the A pillar to the rear corner, in the side chart."""
    b = meet(A0, A_DIR, RAIL_ROOF); r = [(y, float(RAIL_ROOF(y))) for y in np.linspace(b[0] - .09, RAIL_END, 22)]; return resample(rpoly([tuple(A0), (*b, .075)] + r, .02, closed=False, arc=8), ds)
def _shift(p, d): return p + V(-A_DIR[1], A_DIR[0]) * d         # d > 0: down and back
def door_loop(ds=.04):
    p = _shift(A0, .026); a = along(p, A_DIR, YD); top = lambda y: float(RAIL_ROOF(y)) - .028; b = meet(p, A_DIR, top)
    return rpoly([(YD, SILL, .040), (YD, float(zs(YD))), (*a, .025), (b[0], b[1], .055), (.15, top(.15)), (0, top(0)), (-.15, top(-.15)), (YE, top(YE), .055), (YE, 1.20), (YE, SILL, .050)], ds)
def door_window(ds=.035):
    p = _shift(A0, .026 + .040); q = p + A_DIR * ((1.236 - p[1]) / A_DIR[1]); top = lambda y: float(RAIL_ROOF(y)) - .068; b = meet(p, A_DIR, top)
    return rpoly([(*q, .012), (b[0], b[1], .035), (.05, top(.05)), (-.15, top(-.15)), (YE + .046, top(YE), .035), (YE + .046, 1.236, .020)], ds)
QW = -.500, -1.480, -1.345, 1.262, 1.720                        # side window: front edge, rear edge at the bottom and at the top, lower and upper edge
def quarter_window(ds=.035): a, b, c, z0, z1 = QW; return rpoly([(a, z0, .035), (a, z1, .035), ((a + c) / 2, z1 + .003), (c, z1 - .006, .050), (b, z0, .050)], ds)
XG = .672                                                       # seam between the sides and the frame of the rear door, on the tail
XB = lambda z: XG - .150 * np.maximum(np.asarray(z, float) - 1.20, 0)
ZT = lambda x: 1.776 - .008 * (np.asarray(x) / .6) ** 2          # seam between that frame and the roof
GX = .596                                                       # rear door: half width at the bottom
GX2 = lambda z: GX - .150 * np.maximum(np.asarray(z, float) - 1.20, 0)
HZ1 = 1.735                                                     # its upper edge
def gate_loop(ds=.04): a = float(GX2(HZ1)); return rpoly([(GX, HZ0, .040), (GX, 1.20, .3), (a, HZ1, .045), (-a, HZ1, .045), (-GX, 1.20, .3), (-GX, HZ0, .040)], ds)
def back_window(ds=.035): return rpoly([(.505, 1.268, .045), (.452, 1.688, .045), (-.452, 1.688, .045), (-.505, 1.268, .045)], ds)
HX = .700                                                       # half width of the hood: the fender keeps a strip of its own beside it
HOOD_BACK = lambda x: .790 - .010 * (np.minimum(np.abs(x), HX) / HX) ** 2
ZF = 1.140                                                      # lower edge of the hood on the nose
def drop(ch, p, z, lo, hi):
    """Hood chart q where the surface at p has come down to height z in front."""
    p = np.atleast_1d(np.asarray(p, float)); lo, hi = np.full(len(p), lo), np.full(len(p), hi)
    for _ in range(40): m = (lo + hi) / 2; u = ch.raw(np.stack([p, m], 1))[:, 2] > z; lo = np.where(u, m, lo); hi = np.where(u, hi, m)
    return lo
def hood_edge(q0, q1): return np.r_[np.linspace(q0, 1.60, 16), [q for q in np.arange(1.627, 1.92, .012) if q < q1 - .004], q1]      # both sides of the gap use the same points, or it would open in the rounding
def hood_outline():
    qf = float(drop(HOOD, HX, ZF, 1.635, 1.862)[0]); qs = hood_edge(HOOD_BACK(HX), qf); sd = np.stack([0 * qs + HX, qs], 1); pf = np.r_[HX - A([.007, .016, .027, .040, .056, .075]), np.linspace(HX - .10, .10 - HX, 24), A([.075, .056, .040, .027, .016, .007]) - HX]; fr = np.stack([pf, drop(HOOD, pf, ZF, 1.635, 1.862)], 1)
    pb = np.linspace(-HX, HX, 26)[:-1]; return np.vstack([np.stack([pb, HOOD_BACK(pb)], 1), sd, fr, (sd * [-1, 1])[::-1][:-1]])
def hood_side(z): return HOOD.raw(np.array([[HX, float(drop(HOOD, HX, z, 1.635, 1.862)[0])]]))[0]      # the hood's side edge where it has come down to height z
zj = lambda y: zs(np.minimum(y, 1.68)) - .005                   # seam in the rounding between fender side and fender top
COWL = YD + .158                                                     # rear end of the strip of fender beside the hood
def fender_top(n=34, y0=None):
    """That seam in space: from the cowl to the nose and round to the edge of the hood; and its place in the side chart."""
    X = hood_side(float(zj(1.75))); w1 = float(w_face(X[0], X[2])[0, 0]); w = np.linspace(COWL if y0 is None else y0, w1, n * 8)[:-1]; q = np.stack([w, zj(w)], 1); J = SIDE.raw(q); k = int(np.nonzero(np.linalg.norm(J - X, axis=1) > .013)[0][-1]) + 1; i = np.unique(np.r_[np.arange(0, k, 8), k - 1]); return J[i], q[i]
def glass_foot(p, d=0):
    """y where the hood surface meets the glass, for places p across the hood chart (beyond .64 these are not x any more)."""
    p = np.asarray(p, float); y = 0 * p + .80
    for _ in range(14): X = HOOD.raw(np.stack([p, y], 1)); y = WS(X[:, 0], X[:, 2]) + .0015
    return y - .0015 + d
TIP = 1.150                                                     # height on the hood's edge where that strip ends
def ind_loop(ds=.02, g=0): a = float(w_face(HX + .017, .95)[0, 0]) + g; return rpoly([(1.668 - g, .868 - g, .010), (1.668 - g, 1.102 + g, .010), (a, 1.102 + g, .010), (a, .868 - g, .010)], ds)
def tail_loop(ds=.022, g=0): a = float(w_back(.690, .9)[0, 0]) - g; return rpoly([(-1.700 + g, .790 - g, .012), (-1.700 + g, 1.060 + g, .012), (a, 1.060 + g, .012), (a, .790 - g, .012)], ds)
def flap_loop(ds=.03): return rpoly([(-.475, 1.022, .016), (-.475, 1.130, .016), (-.595, 1.130, .016), (-.595, 1.022, .016)], ds)
def screen_loop(g=0, ds=.03):
    """Windshield opening in (x, z), g inside the line where the body skin ends."""
    x = lambda z: XS(z) - g; r = [(float(x(1.250)), 1.2485 + g, .022), (float(x(1.790)), 1.7900 - g, .045)]; return rpoly(r + [(-a, b, c) for a, b, c in r[::-1]], ds)
