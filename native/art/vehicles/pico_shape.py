"""The Fazzari Pico as a surface: one implicit body, the charts panels are drawn on, and every line two panels share.
All lines are for the right side (+X); the left side is mirrored. Sizes and places come from pico_numbers.py."""
from kit import *
from common_shape import *
from pico_numbers import *
zs = lambda y: .772 - .038 * np.asarray(y, float)              # shoulder crease; the hood is cut along it
_T = Spline([(-1.80, -.050), (-1.45, -.022), (-1.0, -.007), (-.4, 0), (.3, -.001), (.8, -.008), (1.2, -.020), (1.5, -.036), (1.85, -.066)])
WIDE = lambda y: .772 + _T(y)          # half width at the widest height, without the wheel flares
def S(y, z):
    """Half width of the side, sill to roof."""
    y, z = np.asarray(y, float), np.asarray(z, float); t = hinge(z - zs(y), .0035); q = np.minimum(z, zs(y))
    w = .772 - .180 * (q - .54) ** 2 - .32 * hinge(.285 - z, .012) - .30 * t - .085 * t * t + _T(y)
    for yc, h in ((YF, .0150), (YR, .0135)):
        d = arch_d(y, z, yc); fade = np.where((y - yc) * np.sign(yc) > 0, sstep((z - .480) / .10), .35 + .65 * sstep((z - .175) / .09)); w = w + h * fade * (1 - sstep((d - .020) / .034)) * np.where(d < .3, 1, 0)
    return w
def smooth_side(y, z):
    """The side without wheel flares: inner panels follow this."""
    z = np.asarray(z, float); y = np.asarray(y, float); t = hinge(z - zs(y), .02); q = np.minimum(z, zs(y)); return .772 - .180 * (q - .54) ** 2 - .32 * hinge(.285 - z, .012) - .30 * t - .085 * t * t + _T(y)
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
SIDE = side_chart(body, S, YB, YA, RHO)
HOOD = dome(body, .57, .17, .3, 1.62, .665)
ROOFC = dome(body, .42, .16, -1.27, .17, 1.22)
HATCH = hatch_chart(body, -1.26, 1.16, .24)
FACE = flat_chart(body, 1.3, 1)
TAIL = flat_chart(body, -1.3, -1)
def w_tail(x, z):
    """Side chart w of a point on the tail."""
    x, z = np.atleast_1d(np.asarray(x, float)), np.atleast_1d(np.asarray(z, float)); x, z = np.broadcast_arrays(x, z); P, _ = TAIL(np.stack([x, z], 1)); return SIDE.inv(P, np.stack([YB(z) - Q - np.maximum(.555 - x, -.12), z], 1))
def w_face(x, z):
    """Side chart w of a point on the nose."""
    x, z = np.atleast_1d(np.asarray(x, float)), np.atleast_1d(np.asarray(z, float)); x, z = np.broadcast_arrays(x, z); P, _ = FACE(np.stack([x, z], 1)); return SIDE.inv(P, np.stack([YA + Q + np.maximum(.55 - x, -.12), z], 1))
def ws_pt(x, z): x, z = np.broadcast_arrays(np.asarray(x, float), np.asarray(z, float)); return np.stack([x, WS(x, z), z], 1)
SCREEN = Screen(ws_pt)

# ---- lines
A_DIR = unit(V(-.418, .432))         # the pillar in side view
A0 = V(.706, .888)                   # rail starts here
RAIL_ROOF = Spline([(.24, 1.329), (.0, 1.3365), (-.25, 1.3395), (-.60, 1.3390), (-1.0, 1.330), (-1.40, 1.303)])
XS = lambda z: .66 - (z - .9) * .355     # half width of the windshield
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
def hatch_loop(ds=.04):
    """In the hatch chart (x, b)."""
    s = [(float(XG(z)), z) for z in np.linspace(.60, 1.16, 9)]; q = [(float(XG(z)), z) for z in (1.21, 1.26)]; bt = 1.355
    r = [(.585, HZ0, .045)] + s + q + [(.506, bt, .075)]; l = [(-p[0],) + tuple(p[1:]) for p in r[::-1]]; return rpoly(r + l, ds)
def hood_line(w): return np.maximum(zs(np.clip(w, .5, 1.72)), .7066)
HOOD_BACK = lambda x: .852 - .052 * (np.minimum(np.abs(x), .72) / .7) ** 2
hood_outline = lambda: lid_outline(HOOD, .57, 1.62, .17, .72, HOOD_BACK, hood_line, 1.75, .7066)
def tail_loop(ds=.025, g=0):
    a, b = w_tail(.602 + g, .56)[0, 0], w_tail(.602 + g, .80)[0, 0]; return rpoly([(-1.590 - g, .560 + g, .014 - g), (-1.590 - g, .800 - g, .014 - g), (b, .800 - g, .014 - g), (a, .560 + g, .014 - g)], ds)
def flap_loop(ds=.03): return rpoly([(-1.300, .690, .018), (-1.300, .800, .018), (-1.440, .800, .018), (-1.440, .690, .018)], ds)
def hatch_window(ds=.035): return rpoly([(.520, .925, .045), (.466, 1.262, .060), (-.466, 1.262, .060), (-.520, .925, .045)], ds)
def screen_loop(g=0, ds=.03):
    """Windshield opening in (x, z), g inside the line where the body skin ends."""
    x = lambda z: XS(z) - .02 * sstep((z - 1.30) / .06) - g; zz = np.linspace(.96, 1.27, 7); tp = [(q, 1.3500 + .0135 * (1 - (q / .485) ** 2) - g) for q in np.linspace(.40, -.40, 9)]
    r = [(float(x(.917)), .9165 + g, .030)] + [(float(x(z)), z) for z in zz] + [(float(x(1.35)) - .004, 1.3495 - g, .045)]; l = [(-p[0],) + tuple(p[1:]) for p in r[::-1]]; return rpoly(r + tp + l, ds)
