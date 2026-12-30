"""The Stallard Brute as one surface: long hood with a raised middle, hips over the rear wheels, a short deck. The two pressed ribs of the family run along the door.
All lines are for the right side (+X); the left side is mirrored. Sizes and places come from brute_numbers.py."""
from kit import *
from common_shape import *
from brute_numbers import *
_zs = Spline([(-2.40, .872), (-2.0, .890), (-1.55, .898), (-1.15, .889), (-.65, .853), (-.1, .820), (.5, .812), (1.0, .824), (1.5, .836), (2.0, .829), (2.35, .812)])
zs = lambda y: _zs(np.asarray(y, float))                        # shoulder: low at the door, high over the rear wheel
_T = Spline([(-2.40, -.076), (-2.1, -.036), (-1.75, -.002), (-1.4, .012), (-1.05, .001), (-.6, -.030), (-.05, -.047), (.5, -.041), (1.0, -.020), (1.45, -.008), (1.8, -.018), (2.1, -.045), (2.35, -.080)])
WIDE = lambda y: .950 + _T(y)
RIBS = .612, .656                                               # the two pressed ribs every Stallard wears along its side; here they stay between the wheels
def ribs(y, z):
    r = sum(1 - sstep((np.abs(z - c) - .008) / .0075) for c in RIBS); return .0058 * r * sstep((1.020 - y) / .10) * sstep((y + .880) / .10)
def _side(y, z, e): t = hinge(z - zs(y), e); q = np.minimum(z, zs(y)); return .950 - .230 * (q - .66) ** 2 - .34 * hinge(.360 - z, .018) - .46 * t - .16 * t * t + _T(y)
def S(y, z):
    """Half width of the side, sill to roof."""
    y, z = np.asarray(y, float), np.asarray(z, float); w = _side(y, z, .006) + ribs(y, z)
    for yc, h in ((YF, .0150), (YR, .0170)):
        d = arch_d(y, z, yc); fade = np.where((y - yc) * np.sign(yc) > 0, sstep((z - .420) / .12), sstep((z - .330) / .12)); w = w + h * fade * (1 - sstep((d - .018) / .026)) * np.where(d < .3, 1, 0)
    return w
def smooth_side(y, z): return _side(np.asarray(y, float), np.asarray(z, float), .02)
_H = Spline([(.6, .964), (.88, .957), (1.2, .946), (1.5, .933), (1.8, .915), (2.1, .888), (2.35, .856)])
BROW = .285                                                     # half width of the raised middle of the hood
def H(x, y): u = np.abs(x) / .90; return _H(y) - .034 * u ** 2 - .030 * u ** 6 + .024 * (1 - sstep((np.abs(x) - BROW + .05 * (np.asarray(y, float) - 1.5)) / .040)) * sstep((2.22 - y) / .30) * sstep((np.asarray(y, float) - .90) / .34)
_D = Spline([(-1.3, .957), (-1.6, .950), (-1.9, .942), (-2.15, .930), (-2.40, .912)])
def DECK(x, y): u = np.abs(x) / .90; return _D(y) - .030 * u ** 2 - .030 * u ** 6
_R = Spline([(.55, 1.222), (.33, 1.271), (.08, 1.307), (-.25, 1.325), (-.55, 1.319), (-.80, 1.297), (-1.1, 1.258)])
def ROOF(x, y): u = np.abs(x) / .62; return _R(np.minimum(y, .52)) - .032 * u ** 2 - .014 * u ** 4
def WS(x, z): return .850 - 1.46 * (z - .945) + .12 * (z - .945) ** 2 - .062 * (np.asarray(x) / .7) ** 2          # windshield y
def RW(x, z): return -1.500 + 1.800 * (z - .945) - .12 * (z - .945) ** 2 + .045 * (np.asarray(x) / .7) ** 2       # rear window y
def FRONT(x, z): u = np.abs(x) / .85; return 2.290 - .030 * u ** 2 - .040 * u ** 4 + .13 * (z - .62) - .55 * hinge(z - .800, .012) - .45 * hinge(.420 - z, .025)         # leans forward at the top
def REAR(x, z): u = np.abs(x) / .85; return -2.270 + .022 * u ** 2 + .022 * u ** 4 - .10 * (z - .62) + .50 * hinge(z - .880, .012) + .45 * hinge(.440 - z, .025)
def body(P):
    x, y, z = np.abs(P[:, 0]), P[:, 1], P[:, 2]
    side = (x - S(y, z)) * .95; cab = rmax(rmax(z - ROOF(x, y), (y - WS(x, z)) * .57, .034), (RW(x, z) - y) * .49, .040); lid = (z - np.where(y > -.4, H(x, y), DECK(x, y))) * .985; top = np.where(y > -.4, np.minimum(cab, lid), -rmax(-cab, -lid, np.where(y > -.4, .018, .040)))
    f = rmax(side, top, np.where(y > .82, .044, .034) + .010 * sstep((-1.45 - y) / .15)); f = rmax(f, y - FRONT(x, z), .040); return rmax(f, (REAR(x, z) - y) * .97, .042)
# ---- charts
RHO = .165; Q = RHO * math.pi / 2; YA = 2.120
YB = lambda z: REAR(.75, np.minimum(z, .86)) + .150
SIDE = side_chart(body, S, YB, YA, RHO)
HOOD = dome(body, .640, .16, .55, 2.100, .66)
LIDC = dome(body, .640, .16, -2.105, -1.10, .68)                # trunk lid, seen from above
ROOFC = dome(body, .500, .15, -.840, .300, 1.13)
FACE = flat_chart(body, 1.8, 1)
TAIL = flat_chart(body, -1.9, -1)
W0, WU = V(0, -1.500, .945), unit(V(0, 1.800, 1)); WN = V(0, -WU[2], WU[1])
BACK = Chart(body, lambda ab: (W0 - WN * .30 + V(1, 0, 0) * ab[:, :1] + WU * ab[:, 1:], np.broadcast_to(WN, (len(ab), 3))), .8)          # rear window with its frame: (x, t), t goes up the glass
back_ab = lambda P: np.stack([P[:, 0], (P - W0) @ WU], 1)
def _w(flat, x, z, s, y0):
    x, z = np.broadcast_arrays(np.atleast_1d(np.asarray(x, float)), np.atleast_1d(np.asarray(z, float))); P, _ = flat(np.stack([x, z], 1)); y = y0(z) if callable(y0) else y0 + 0 * z
    x0 = S(y, np.clip(z, .3, 1.3)) - .17; return SIDE.inv(P, np.stack([y + s * (Q + np.maximum(x0 - x, -.12)), z], 1))
w_face = lambda x, z: _w(FACE, x, z, 1, YA)                     # side chart w of a point on the nose
w_tail = lambda x, z: _w(TAIL, x, z, -1, YB)                    # ... on the tail
def ws_pt(x, z): x, z = np.broadcast_arrays(np.asarray(x, float), np.asarray(z, float)); return np.stack([x, WS(x, z), z], 1)
SCREEN = Screen(ws_pt)
# ---- lines
A_DIR = unit(V(-1.395, 1.)); A0 = V(.792, .916)                 # the pillar in side view; the drip rail starts here
RAIL_ROOF = Spline([(.40, 1.194), (.20, 1.228), (-.05, 1.251), (-.30, 1.258), (-.55, 1.251), (-.80, 1.228), (-1.1, 1.180)])
Y_RAIL = -.800                                                  # the drip rail ends here, and the roof skin with it
XS = lambda z: .812 - (z - .93) * .560                          # half width of the windshield
def rail(ds=.03):
    """Drip rail, base of the A pillar to the rear end of the roof, in the side chart."""
    b = meet(A0, A_DIR, RAIL_ROOF); r = [(y, float(RAIL_ROOF(y))) for y in np.linspace(b[0] - .09, Y_RAIL, 22)]; return resample(rpoly([tuple(A0), (*b, .12)] + r, .02, closed=False, arc=8), ds)
def _shift(p, d): return p + V(-A_DIR[1], A_DIR[0]) * d         # d > 0: down and back
_top = lambda y, d=.027: float(RAIL_ROOF(y)) - d
def door_loop(ds=.04):
    p = _shift(A0, .025); a = along(p, A_DIR, YD - .001); b = meet(p, A_DIR, _top); return rpoly([(YD, SILL, .040), (YD, float(zj(YD))), (YD - .012, .868, .020), (*_shift(along(A0, A_DIR, YD - .075), .025), .030), (b[0], b[1], .085), (.10, _top(.10)), (-.05, _top(-.05)), (-.25, _top(-.25)), (YE + .012, _top(YE), .040), (YE + .010, .90, .3), (YE, .70, .3), (YE, SILL, .055)], ds)
def door_window(ds=.035):
    p = _shift(A0, .025 + .036); q = p + A_DIR * ((.914 - p[1]) / A_DIR[1]); t = lambda y: _top(y, .062); b = meet(p, A_DIR, t)
    return rpoly([(*q, .010), (b[0], b[1], .060), (.05, t(.05)), (-.15, t(-.15)), (-.35, t(-.35)), (YE + .054, t(YE + .054), .024), (YE + .054, .914, .018)], ds)
def quarter_window(ds=.03): return rpoly([(YE - .034, _top(YE - .034, .064), .020), (YE - .034, .918, .018), (-1.010, .934, .030), (-.770, _top(-.770, .064), .050)], ds)
HX = .700                                                       # half width of the hood, in its chart: the fender keeps a strip of its own beside it
HOOD_BACK = lambda x: .890 - .066 * (np.minimum(np.abs(x), HX) / HX) ** 2
ZF = .790                                                       # lower edge of the hood on the nose
def glass_foot(p, d=0):
    """y where the hood surface meets the glass, for places p across the hood chart (beyond the flat middle these are not x any more)."""
    p = np.asarray(p, float); y = 0 * p + .94
    for _ in range(24): X = HOOD.raw(np.stack([p, y], 1)); y = WS(X[:, 0], X[:, 2]) + .0015
    return y - .0015 + d
class Lid:
    """One end of the car round a lid: the hood, or the trunk lid seen from behind. raw is its chart with q pointing outward from the middle of the car; lo and hi are q before and behind the rounding to the end face."""
    def __init__(s, raw, hx, lo, hi, zf, tip, wf, y0, back): s.raw, s.hx, s.lo, s.hi, s.zf, s.tip, s.wf, s.y0, s.back = raw, hx, lo, hi, zf, tip, wf, y0, back
    def drop(s, p, z):
        """q where the surface at p has come down to height z on the end face."""
        p = np.atleast_1d(np.asarray(p, float)); lo, hi = np.full(len(p), s.lo), np.full(len(p), s.hi)
        for _ in range(40): m = (lo + hi) / 2; u = s.raw(np.stack([p, m], 1))[:, 2] > z; lo = np.where(u, m, lo); hi = np.where(u, hi, m)
        return lo
    def side(s, z): return s.raw(np.array([[s.hx, float(s.drop(s.hx, z)[0])]]))[0]
    def edge(s, q0, q1): return np.r_[np.linspace(q0, s.lo - .02, 20), [q for q in np.arange(s.lo + .008, s.hi, .012) if q < q1 - .004], q1]
    def outline(s):
        qf = float(s.drop(s.hx, s.zf)[0]); qs = s.edge(s.back(s.hx), qf); sd = np.stack([0 * qs + s.hx, qs], 1); pf = np.r_[s.hx - A([.007, .016, .027, .040, .056, .075]), np.linspace(s.hx - .10, .10 - s.hx, 26), A([.075, .056, .040, .027, .016, .007]) - s.hx]; fr = np.stack([pf, s.drop(pf, s.zf)], 1)
        pb = np.linspace(-s.hx, s.hx, 28)[:-1]; return np.vstack([np.stack([pb, s.back(pb)], 1), sd, fr, (sd * [-1, 1])[::-1][:-1]])
    def seam(s, n=34):
        """Seam in the rounding between side and top: from y0 to the end of the car and round to the edge of the lid; in space and in the side chart."""
        X = s.side(float(zj(s.y0 * 9))); w1 = float(s.wf(X[0], X[2])[0, 0]); w = np.linspace(s.y0, w1, n * 8)[:-1]; q = np.stack([w, zj(w)], 1); J = SIDE.raw(q); k = int(np.nonzero(np.linalg.norm(J - X, axis=1) > .013)[0][-1]) + 1; i = np.unique(np.r_[np.arange(0, k, 8), k - 1]); return J[i], q[i]
zj = lambda y: zs(np.clip(y, -2.12, 2.16)) - .006                 # that seam's height
COWL = .950                                                     # front end of the cowl beside the windshield; the seam starts here
TX = .690                                                       # half width of the trunk lid in its chart
LID_FRONT = lambda x: -1.598 + .034 * (np.minimum(np.abs(x), .8) / .8) ** 2         # front edge of the trunk lid
FRONTLID = Lid(HOOD.raw, HX, 2.100, 2.345, ZF, .816, w_face, COWL, HOOD_BACK)
REARLID = Lid(lambda ab: LIDC.raw(A(ab, float) * [1, -1]), TX, 2.105, 2.350, .846, .884, w_tail, float(LID_FRONT(TX)), lambda x: -LID_FRONT(x))
hood_outline = FRONTLID.outline
def lid_loop(): return REARLID.outline() * [1, -1]
def hood_side(z): return FRONTLID.side(z)
def c_seam(ds=.03):
    """Where side and rear window frame meet, in the side chart: from the front edge of the trunk lid up the rear pillar to the end of the drip rail."""
    y0 = float(LID_FRONT(TX)); c = rpoly([(y0, float(zj(y0))), (-1.480, .925, .05), (-1.405, .962, .05), (-.985, 1.192, .10), (Y_RAIL, float(RAIL_ROOF(Y_RAIL)))], ds, closed=False)
    return np.vstack([c[:1], c[:1] + unit(c[1] - c[0]) * .0025, c[1:-1], c[-1:] - unit(c[-1] - c[-2]) * .0025, c[-1:]])
NX = .752                                                       # the frame of the nose meets the fender here, half width
XG = .735                                                       # side and tail panel meet here, half width on the tail
ZTAIL = .846                                                    # lower edge of the trunk lid on the tail
def ind_loop(ds=.02, g=0): a = float(w_face(NX + .017, .65)[0, 0]) + g; return rpoly([(2.130 - g, .560 - g, .010), (2.130 - g, .735 + g, .010), (a, .735 + g, .010), (a, .560 - g, .010)], ds)
def tail_loop(ds=.022, g=0):
    """Hole for the right lamp cluster, in the chart TAIL (x, z)."""
    return rpoly([(.300 + g, .640 + g, .014), (.700 - g, .640 + g, .014), (.700 - g, .775 - g, .014), (.300 + g, .775 - g, .014)], ds)
def back_window(ds=.035):
    """In the chart BACK (x, t)."""
    a, b, x = .075, .585, lambda t: .655 - t * .190; return rpoly([(x(a), a, .050), (x(b), b, .060), (-x(b), b, .060), (-x(a), a, .050)], ds)
def flap_loop(ds=.03): y, z = FUEL; return rpoly([(y + .070, z - .060, .016), (y + .070, z + .060, .016), (y - .070, z + .060, .016), (y - .070, z - .060, .016)], ds)
def screen_loop(g=0, ds=.03):
    """Windshield opening in (x, z), g inside the line where the body skin ends."""
    x = lambda z: XS(z) - .02 * sstep((z - 1.185) / .05) - g; zz = np.linspace(.985, 1.165, 6); bz = lambda q: max(.9635 - .034 * (q / .9) ** 2 - .030 * (q / .9) ** 6, .938); bt = [(q, bz(q) + g) for q in np.linspace(-.64, .64, 15)]; tp = [(q, 1.2330 + .0145 * (1 - (q / .54) ** 2) - g) for q in np.linspace(.46, -.46, 9)]
    r = [(float(x(.940)), .938 + g, .030)] + [(float(x(z)), z) for z in zz] + [(float(x(1.2325)) - .004, 1.2325 - g, .045)]; l = [(-p[0],) + tuple(p[1:]) for p in r[::-1]]; return rpoly(r + tp + l + bt, ds)
