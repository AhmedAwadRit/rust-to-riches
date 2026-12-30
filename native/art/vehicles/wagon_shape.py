"""The Vollmer 240 Wagon as a surface: an upright two-box car with flat sides, a square nose and a nearly vertical tailgate.
All lines are for the right side (+X); the left side is mirrored. Sizes and places come from wagon_numbers.py."""
from kit import *
from common_shape import *
from wagon_numbers import *
zs = lambda y: .848 - .023 * np.clip(np.asarray(y, float), -2.30, 2.19)              # the shoulder; the hood is cut along it
_T = Spline([(-2.50, -.040), (-2.15, -.020), (-1.65, -.006), (-.8, 0), (.5, 0), (1.1, -.005), (1.6, -.015), (2.0, -.030), (2.25, -.046), (2.45, -.062)])
WIDE = lambda y: .858 + _T(y)          # half width at the widest height, without the wheel flares
def _side(y, z, e):
    t = hinge(z - zs(y), e); q = np.minimum(z, zs(y)); return .858 - .050 * hinge(q - .640, .030) - .070 * hinge(.560 - q, .020) - .32 * hinge(.285 - z, .012) - .255 * t - .080 * t * t + _T(y)
def S(y, z):
    """Half width of the side, sill to roof."""
    y, z = np.asarray(y, float), np.asarray(z, float); w = _side(y, z, .0070)
    for yc, h in ((YF, .0160), (YR, .0150)):
        d = arch_d(y, z, yc); fade = np.where((y - yc) * np.sign(yc) > 0, sstep((z - .480) / .10), .35 + .65 * sstep((z - .175) / .09)); w = w + h * fade * (1 - sstep((d - .026) / .012)) * np.where(d < .3, 1, 0)
    return w
def smooth_side(y, z):
    """The side without wheel flares: inner panels follow this."""
    return _side(np.asarray(y, float), np.asarray(z, float), .02)
_H = Spline([(.6, .945), (.85, .936), (1.1, .924), (1.4, .908), (1.7, .890), (2.0, .868), (2.2, .846), (2.4, .816)])
def H(x, y):
    """Hood height: flat, with a low ridge in the middle that ends at the grille."""
    x = np.abs(x); u = x / .70; f = .150 + .050 * (np.asarray(y, float) - .85); return _H(y) - .60 * (.016 * u ** 2 + .016 * u ** 4) + .0100 * (1 - sstep((x - f) / .030)) * sstep((2.25 - y) / .16)
_R = Spline([(.52, 1.378), (.32, 1.412), (.02, 1.436), (-.45, 1.445), (-1.1, 1.443), (-1.7, 1.434), (-2.1, 1.421), (-2.4, 1.404)])
def ROOF(x, y): u = np.abs(x) / .62; return _R(np.minimum(y, .52)) - .026 * u ** 2 - .012 * u ** 4
def WS(x, z): return .800 - 1.00 * (z - .940) + .09 * (z - .940) ** 2 - .060 * (np.asarray(x) / .69) ** 2          # windshield y
def FRONT(x, z): u = np.abs(x) / .80; return 2.262 - .026 * u ** 2 - .020 * u ** 4 - .035 * (z - .55) - .25 * hinge(z - .800, .01)
def REAR(x, z): u = np.abs(x) / .80; return -2.372 + .026 * u ** 2 + .022 * u ** 4 + .035 * (z - .5) + .235 * hinge(z - .945, .020)
def body(P):
    x, y, z = np.abs(P[:, 0]), P[:, 1], P[:, 2]
    side = (x - S(y, z)) * .97; top = np.minimum(rmax(z - ROOF(x, y), (y - WS(x, z)) * .68, .030), (z - H(x, y)) * .985)
    f = rmax(side, top, np.where(y > .7, .036, .030)); f = rmax(f, y - FRONT(x, z), .046); return rmax(f, (REAR(x, z) - y) * .97, .050)

# ---- charts
RHO = .165; Q = RHO * math.pi / 2; YA = 2.050
YB = lambda z: REAR(.70, z) + .172                              # where the side starts to turn into the tail; follows the rear pillar
SIDE = side_chart(body, S, YB, YA, RHO)
HOOD = dome(body, .695, .17, .3, 2.088, .70)
ROOFC = dome(body, .555, .16, -2.055, .18, 1.25)
HATCH = hatch_chart(body, -2.020, 1.200, .24)
FACE = flat_chart(body, 1.75, 1)
TAIL = flat_chart(body, -1.9, -1)
def w_tail(x, z):
    """Side chart w of a point on the tail."""
    x, z = np.atleast_1d(np.asarray(x, float)), np.atleast_1d(np.asarray(z, float)); x, z = np.broadcast_arrays(x, z); P, _ = TAIL(np.stack([x, z], 1)); return SIDE.inv(P, np.stack([YB(z) - Q - np.maximum(.690 - x, -.12), z], 1))
def w_face(x, z):
    """Side chart w of a point on the nose."""
    x, z = np.atleast_1d(np.asarray(x, float)), np.atleast_1d(np.asarray(z, float)); x, z = np.broadcast_arrays(x, z); P, _ = FACE(np.stack([x, z], 1)); return SIDE.inv(P, np.stack([YA + Q + np.maximum(.69 - x, -.12), z], 1))
def ws_pt(x, z): x, z = np.broadcast_arrays(np.asarray(x, float), np.asarray(z, float)); return np.stack([x, WS(x, z), z], 1)
SCREEN = Screen(ws_pt)

# ---- lines
A_DIR = unit(V(-.386, .432))         # the pillar in side view
A0 = V(.706, .919)                   # rail starts here
RAIL_ROOF = Spline([(.28, 1.3640), (.0, 1.3730), (-.35, 1.3765), (-.8, 1.3760), (-1.3, 1.3700), (-1.8, 1.3580), (-2.25, 1.3420)])
XS = lambda z: .792 - (z - .93) * .315     # half width of the windshield
def rail(ds=.03):
    """Drip rail, base of the A pillar to the top rear corner, in the side chart."""
    b = meet(A0, A_DIR, RAIL_ROOF); r = [(y, float(RAIL_ROOF(y))) for y in np.linspace(b[0] - .09, -2.165, 44)]
    return resample(rpoly([tuple(A0), (*b, .10)] + r, .02, closed=False, arc=8), ds)
def _shift(p, d): return p + V(-A_DIR[1], A_DIR[0]) * d      # d > 0: down and back
_top = lambda y, d=.027: float(RAIL_ROOF(y)) - d
def door_loop(ds=.04):
    p = _shift(A0, .025); a = along(p, A_DIR, YD); b = meet(p, A_DIR, _top)
    return rpoly([(YD, .262, .012), (YD, float(zs(YD))), (*a, .030), (b[0], b[1], .060), (.12, _top(.12)), (0, _top(0)), (-.2, _top(-.2)), (YE, _top(YE)), (YE, .92), (YE, .262)], ds)
def door_window(ds=.035):
    p = _shift(A0, .025 + .036); q = p + A_DIR * ((.936 - p[1]) / A_DIR[1]); t = lambda y: _top(y, .064); b = meet(p, A_DIR, t)
    return rpoly([(*q, .010), (b[0], b[1], .035), (.05, t(.05)), (-.15, t(-.15)), (YE + .044, t(YE + .044), .018), (YE + .044, .941, .015)], ds)
def _arch_cut(d, y0):
    """The wheel opening, d outside it, from the height where it passes y0 down to its front end."""
    a = np.linspace(0, math.pi / 2, 40); k = 2 / ARCH_N; r = ARCH_R + d; P = np.stack([YR + r * np.cos(a) ** k, ARCH_Z + r * np.sin(a) ** k], 1)[::-1]; P = P[P[:, 0] > y0]; return P
def _rear_edge(ds):
    """Rear and lower edge of the rear door, from the roof down to the sill."""
    c = _arch_cut(.040, YR2 + .012); return rpoly([(YR2, _top(YR2), .030), (YR2, .935), (YR2, .840), (YR2 + .002, c[0, 1] + .030, .035), *map(tuple, c[::5]), (c[-1, 0], .262, .020), (c[-1, 0] + .06, .262)], ds, closed=False)
def resample_loop(P, d=.006):
    """Drops points that lie on top of each other."""
    k = np.linalg.norm(P - np.roll(P, 1, 0), axis=1) > d; return P[k]
def door_loop_r(ds=.04):
    e = _rear_edge(ds); return resample_loop(np.vstack([[(YE, z) for z in np.linspace(.262, _top(YE), 24)], [(y, _top(y)) for y in np.linspace(YE, YR2 + .05, 15)[1:]], e, [(y, .262) for y in np.linspace(e[-1, 0], YE, 9)[1:-1]]]))
def opening(ds=.04):
    """Both doors as one opening."""
    f = door_loop(ds); f = f if area2(f) > 0 else f[::-1]; e = _rear_edge(ds); j = int(np.argmin(np.abs(f - [YD, .262]).sum(1)))
    f = np.roll(f, -j, 0); i = int(np.argmin(np.abs(f - [YE, _top(YE)]).sum(1))); return resample_loop(np.vstack([f[:i + 1], [(y, _top(y)) for y in np.linspace(YE, YR2 + .05, 15)[1:]], e, [(y, .262) for y in np.linspace(e[-1, 0], YD, 32)[1:-1]]]))
def door_window_r(ds=.035):
    t = lambda y: _top(y, .064); return rpoly([(YE - .044, .944, .015), (YE - .044, t(YE - .044), .018), (-.65, t(-.65)), (-.85, t(-.85)), (YR2 + .046, t(YR2 + .046), .030), (YR2 + .046, .953, .018)], ds)
def quarter_window(ds=.035):
    t = lambda y: float(RAIL_ROOF(y)) - .060
    return rpoly([(-1.140, t(-1.14), .030), (-1.140, .953, .018), (-1.6, .960), (-2.085, .968, .040), (-2.018, t(-2.018), .050), (-1.6, t(-1.6))], ds)
XG = Spline([(.25, .655), (.86, .655), (1.0, .649), (1.15, .631), (1.30, .606), (1.38, .590)])     # hatch gap, half width by height
def hatch_loop(ds=.04):
    """In the hatch chart (x, b)."""
    s = [(float(XG(z)), z) for z in np.linspace(.63, 1.20, 10)]; q = [(float(XG(z)), z) for z in (1.25, 1.30)]; bt = 1.400
    r = [(HEIGHTS['hatch_foot'], HZ0, .045)] + s + q + [(.584, bt, .070)]; l = [(-p[0],) + tuple(p[1:]) for p in r[::-1]]; return rpoly(r + l, ds)
HOOD_BACK = lambda x: .852 - .052 * (np.minimum(np.abs(x), .78) / .78) ** 2
hood_outline = lambda: lid_outline(HOOD, .695, 2.088, .17, .800, HOOD_BACK, zs, 2.215, float(zs(2.215)), np.linspace(.70, .85, 9))
def tail_loop(ds=.025, g=0):
    zl, zh = .598, .872; a, b = w_tail(.672 + g, zl)[0, 0], w_tail(.672 + g, zh)[0, 0]; w = -2.262; return rpoly([(w - g, zl + g, .012 - g), (w - g, zh - g, .012 - g), (b, zh - g, .012 - g), (a, zl + g, .012 - g)], ds)
def flap_loop(ds=.03): return rpoly([(-1.690, .712, .018), (-1.690, .828, .018), (-1.830, .828, .018), (-1.830, .712, .018)], ds)
def hatch_window(ds=.035): return rpoly([(.592, .968, .045), (.532, 1.312, .055), (-.532, 1.312, .055), (-.592, .968, .045)], ds)
def screen_loop(g=0, ds=.03):
    """Windshield opening in (x, z), g inside the line where the body skin ends."""
    x = lambda z: XS(z) - .02 * sstep((z - 1.335) / .06) - g; zz = np.linspace(.99, 1.305, 7); tp = [(q, 1.3850 + .0135 * (1 - (q / .57) ** 2) - g) for q in np.linspace(.47, -.47, 9)]
    r = [(float(x(.947)), .9465 + g, .030)] + [(float(x(z)), z) for z in zz] + [(float(x(1.385)) - .004, 1.3845 - g, .045)]; l = [(-p[0],) + tuple(p[1:]) for p in r[::-1]]; return rpoly(r + tp + l, ds)
