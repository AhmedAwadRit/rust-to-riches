"""The Bremer 320 as a surface: a three-box saloon with one crease that runs round the whole car. Hood and trunk lid are both cut along it.
All lines are for the right side (+X); the left side is mirrored. Sizes and places come from sedan_numbers.py."""
from kit import *
from common_shape import *
from sedan_numbers import *
zs = lambda y: .792 - .032 * np.clip(np.asarray(y, float), -2.133, 2.033)              # the crease
_T = Spline([(-2.30, -.052), (-1.95, -.024), (-1.45, -.006), (-.6, 0), (.5, 0), (1.1, -.008), (1.6, -.024), (2.0, -.048), (2.25, -.074)])
WIDE = lambda y: .830 + _T(y)          # half width at the widest height, without the wheel flares
def _side(y, z, e):
    t = hinge(z - zs(y), e); q = np.minimum(z, zs(y)); return .830 - .088 * hinge(q - .575, .010) - .125 * hinge(.575 - q, .010) - .32 * hinge(.285 - z, .012) - .30 * t - .085 * t * t + _T(y)
def S(y, z):
    """Half width of the side, sill to roof."""
    y, z = np.asarray(y, float), np.asarray(z, float); w = _side(y, z, .0030)
    for yc, h in ((YF, .0130), (YR, .0120)):
        d = arch_d(y, z, yc); fade = np.where((y - yc) * np.sign(yc) > 0, sstep((z - .480) / .10), .35 + .65 * sstep((z - .175) / .09)); w = w + h * fade * (1 - sstep((d - .012) / .024)) * np.where(d < .3, 1, 0)
    return w
def smooth_side(y, z):
    """The side without wheel flares: inner panels follow this."""
    return _side(np.asarray(y, float), np.asarray(z, float), .02)
_H = Spline([(.6, .913), (.85, .902), (1.1, .887), (1.4, .864), (1.7, .836), (1.95, .806), (2.15, .776)])
def H(x, y):
    """Hood height: two soft folds that run from the windshield to the ends of the grille."""
    x = np.abs(x); u = x / .68; f = .245 + .075 * (np.asarray(y, float) - .85); return _H(y) - .60 * (.018 * u ** 2 + .013 * u ** 4) + .0080 * (1 - sstep((x - f) / .045)) * sstep((2.10 - y) / .20)
_D = Spline([(-1.3, .957), (-1.6, .949), (-1.85, .941), (-2.1, .926), (-2.3, .910)])
def DECK(x, y): u = np.abs(x) / .72; return _D(y) - .016 * u ** 2 - .012 * u ** 4
_R = Spline([(.52, 1.320), (.32, 1.353), (.02, 1.379), (-.45, 1.389), (-.8, 1.383), (-1.1, 1.364), (-1.4, 1.336)])
def ROOF(x, y): u = np.abs(x) / .60; return _R(np.minimum(y, .52)) - .030 * u ** 2 - .012 * u ** 4
def WS(x, z): return .800 - 1.09 * (z - .91) + .09 * (z - .91) ** 2 - .068 * (np.asarray(x) / .66) ** 2          # windshield y
def RW(x, z): return -1.545 + 1.187 * (z - .925) - .10 * (z - .925) ** 2 + .055 * (np.asarray(x) / .66) ** 2      # rear window y
def FRONT(x, z): u = np.abs(x) / .76; return 2.110 - .042 * u ** 2 - .034 * u ** 4 - .09 * (z - .55) - .25 * hinge(z - .735, .01)
def REAR(x, z): u = np.abs(x) / .76; return -2.210 + .036 * u ** 2 + .028 * u ** 4 + .06 * (z - .5) + .25 * hinge(z - .872, .012)
def body(P):
    x, y, z = np.abs(P[:, 0]), P[:, 1], P[:, 2]
    side = (x - S(y, z)) * .97; cab = rmax(rmax(z - ROOF(x, y), (y - WS(x, z)) * .68, .030), (RW(x, z) - y) * .64, .034); lid = (z - np.where(y > -.4, H(x, y), DECK(x, y))) * .985; top = np.where(y > -.4, np.minimum(cab, lid), -rmax(-cab, -lid, .015))          # soft fold between deck and rear window
    f = rmax(side, top, .030 + .012 * (sstep((y - .62) / .12) + sstep((-1.50 - y) / .12))); f = rmax(f, y - FRONT(x, z), .058); return rmax(f, (REAR(x, z) - y) * .95, .050)

# ---- charts
RHO = .165; Q = RHO * math.pi / 2; YA = 1.893; XT = .372         # XT: where the side hands over to the middle of the tail
YB = lambda z: REAR(.66, np.minimum(z, .86)) + .172              # where the side starts to turn into the tail
SIDE = side_chart(body, S, YB, YA, RHO)
HOOD = dome(body, .668, .17, .3, 1.933, .67)
LIDC = dome(body, .668, .17, -2.033, -1.10, .78)                 # trunk lid, seen from above
ROOFC = dome(body, .515, .16, -1.00, .17, 1.20)
FACE = flat_chart(body, 1.6, 1)
TAIL = flat_chart(body, -1.7, -1)
W0, WU = V(0, -1.545, .925), unit(V(0, 1.187, 1)); WN = V(0, -WU[2], WU[1])
BACK = Chart(body, lambda ab: (W0 - WN * .30 + V(1, 0, 0) * ab[:, :1] + WU * ab[:, 1:], np.broadcast_to(WN, (len(ab), 3))), .8)          # rear window with its frame: (x, t), t goes up the glass
back_ab = lambda P: np.stack([P[:, 0], (P - W0) @ WU], 1)        # its rays are parallel, so a point in space has its place in it
def w_tail(x, z):
    """Side chart w of a point on the tail."""
    x, z = np.atleast_1d(np.asarray(x, float)), np.atleast_1d(np.asarray(z, float)); x, z = np.broadcast_arrays(x, z); P, _ = TAIL(np.stack([x, z], 1)); return SIDE.inv(P, np.stack([YB(z) - Q - np.maximum(.655 - x, -.12), z], 1))
def w_face(x, z):
    """Side chart w of a point on the nose."""
    x, z = np.atleast_1d(np.asarray(x, float)), np.atleast_1d(np.asarray(z, float)); x, z = np.broadcast_arrays(x, z); P, _ = FACE(np.stack([x, z], 1)); return SIDE.inv(P, np.stack([YA + Q + np.maximum(.65 - x, -.12), z], 1))
def ws_pt(x, z): x, z = np.broadcast_arrays(np.asarray(x, float), np.asarray(z, float)); return np.stack([x, WS(x, z), z], 1)
SCREEN = Screen(ws_pt)

# ---- lines
A_DIR = unit(V(-.418, .432))         # the pillar in side view
A0 = V(.706, .888)                   # rail starts here
RAIL_ROOF = Spline([(.24, 1.3115), (.0, 1.3190), (-.25, 1.3220), (-.60, 1.3205), (-.85, 1.3125), (-1.05, 1.300), (-1.3, 1.278)])
XS = lambda z: .754 - (z - .9) * .351     # half width of the windshield
Y_RAIL = -1.000                      # the drip rail ends here, and the roof skin with it
def rail(ds=.03):
    """Drip rail, base of the A pillar to the rear end of the roof, in the side chart."""
    b = meet(A0, A_DIR, RAIL_ROOF); r = [(y, float(RAIL_ROOF(y))) for y in np.linspace(b[0] - .09, Y_RAIL, 24)]
    return resample(rpoly([tuple(A0), (*b, .10)] + r, .02, closed=False, arc=8), ds)
def _shift(p, d): return p + V(-A_DIR[1], A_DIR[0]) * d      # d > 0: down and back
_top = lambda y, d=.027: float(RAIL_ROOF(y)) - d
def _front(p, top): return meet(p, A_DIR, top)
def door_loop(ds=.04):
    p = _shift(A0, .025); a = along(p, A_DIR, YD); b = meet(p, A_DIR, _top)
    return rpoly([(YD, .262, .012), (YD, float(zs(YD))), (*a, .030), (b[0], b[1], .070), (.12, _top(.12)), (0, _top(0)), (-.2, _top(-.2)), (YE, _top(YE)), (YE, .90), (YE, .262)], ds)
def door_window(ds=.035):
    p = _shift(A0, .025 + .036); q = p + A_DIR * ((.905 - p[1]) / A_DIR[1]); t = lambda y: _top(y, .064); b = meet(p, A_DIR, t)
    return rpoly([(*q, .010), (b[0], b[1], .045), (.05, t(.05)), (-.15, t(-.15)), (YE + .044, t(YE + .044), .022), (YE + .044, .911, .018)], ds)
def _arch_cut(d, y0):
    """The wheel opening, d outside it, from the height where it passes y0 down to its front end."""
    a = np.linspace(0, math.pi / 2, 40); k = 2 / ARCH_N; r = ARCH_R + d; P = np.stack([YR + r * np.cos(a) ** k, ARCH_Z + r * np.sin(a) ** k], 1)[::-1]; P = P[P[:, 0] > y0]; return P
def _rear_edge(ds):
    """Rear and lower edge of the rear door, from the roof down to the sill."""
    c = _arch_cut(.040, YR2 + .012); return rpoly([(YR2 + .072, _top(YR2 + .07), .045), (YR2 + .003, .905, .30), (YR2, .820), (YR2 + .004, c[0, 1] + .030, .035), *map(tuple, c[::5]), (c[-1, 0], .262, .020), (c[-1, 0] + .06, .262)], ds, closed=False)
def door_loop_r(ds=.04):
    e = _rear_edge(ds); return resample_loop(np.vstack([[(YE, z) for z in np.linspace(.262, _top(YE), 24)], [(y, _top(y)) for y in np.linspace(YE, YR2 + .13, 13)[1:]], e, [(y, .262) for y in np.linspace(e[-1, 0], YE, 9)[1:-1]]]))
def resample_loop(P, d=.006):
    """Drops points that lie on top of each other."""
    k = np.linalg.norm(P - np.roll(P, 1, 0), axis=1) > d; return P[k]
def opening(ds=.04):
    """Both doors as one opening."""
    f = door_loop(ds); f = f if area2(f) > 0 else f[::-1]; e = _rear_edge(ds); j = int(np.argmin(np.abs(f - [YD, .262]).sum(1)))
    f = np.roll(f, -j, 0); i = int(np.argmin(np.abs(f - [YE, _top(YE)]).sum(1))); return resample_loop(np.vstack([f[:i + 1], [(y, _top(y)) for y in np.linspace(YE, YR2 + .13, 13)[1:]], e, [(y, .262) for y in np.linspace(e[-1, 0], YD, 32)[1:-1]]]))
def door_window_r(ds=.035):
    t = lambda y: _top(y, .064); return rpoly([(YE - .044, .914, .018), (YE - .044, t(YE - .044), .022), (-.65, t(-.65)), (-.85, t(-.85)), (YR2 + .118, t(YR2 + .118), .050), (YR2 + .052, .923, .020)], ds)
def quarter_window(ds=.03): return rpoly([(-1.026, 1.232, .022), (-1.095, .926, .018), (-1.370, .936, .030), (-1.105, 1.216, .045)], ds)
HOOD_BACK = lambda x: .852 - .052 * (np.minimum(np.abs(x), .75) / .75) ** 2
hood_outline = lambda: lid_outline(HOOD, .668, 1.933, .17, .775, HOOD_BACK, zs, 2.063, float(zs(2.063)), np.linspace(.68, .83, 9))
LID_FRONT = lambda x: -1.590 + .046 * (np.minimum(np.abs(x), .75) / .75) ** 2         # front edge of the trunk lid
class _Turned:
    """The lid chart with front and rear swapped, so that the hood's outline works for it."""
    raw = staticmethod(lambda ab: LIDC.raw(A(ab, float) * [1, -1]))
def lid_loop(): return lid_outline(_Turned, .668, 2.033, .17, .772, lambda x: -LID_FRONT(x), lambda y: zs(-np.asarray(y)), 2.163, float(zs(-2.163)), np.linspace(.68, .83, 9)) * [1, -1]
FOOT = .904                          # height where the seam of the rear pillar meets the front edge of the lid
def c_seam(ds=.03):
    """Where side and rear window frame meet, in the side chart: from the front edge of the lid, where the surface leans half over, up the pillar to the end of the drip rail."""
    c = rpoly([(LID_FRONT(.772), FOOT), (-1.496, .921, .04), (-1.442, .950, .05), (-1.070, 1.283, .075), (Y_RAIL, float(RAIL_ROOF(Y_RAIL)))], ds, closed=False)
    return np.vstack([c[:1], *[c[:1] + unit(c[1] - c[0]) * d for d in (.0025, .009, .018)], c[1:-1], c[-1:] - unit(c[-1] - c[-2]) * .0025, c[-1:]])          # close points at the ends, where a gap starts
def tail_loop(ds=.025, g=0):
    zl, zh = .612, .806; a, b = w_tail(.400 + g, zl)[0, 0], w_tail(.400 + g, zh)[0, 0]; w = -2.010; return rpoly([(w - g, zl + g, .014 - g), (w - g, zh - g, .014 - g), (b, zh - g, .014 - g), (a, zl + g, .014 - g)], ds)
def flap_loop(ds=.03): return rpoly([(-1.610, .690, .018), (-1.610, .800, .018), (-1.750, .800, .018), (-1.750, .690, .018)], ds)
def back_window(ds=.035):
    """In the chart BACK (x, t)."""
    a, b, x = .083, .612, lambda t: .690 - t * .222; return rpoly([(x(a), a, .045), (x(b), b, .060), (-x(b), b, .060), (-x(a), a, .045)], ds)
def screen_loop(g=0, ds=.03):
    """Windshield opening in (x, z), g inside the line where the body skin ends."""
    x = lambda z: XS(z) - .02 * sstep((z - 1.283) / .06) - g; zz = np.linspace(.96, 1.255, 7); tp = [(q, 1.3330 + .0135 * (1 - (q / .54) ** 2) - g) for q in np.linspace(.44, -.44, 9)]
    r = [(float(x(.917)), .9165 + g, .030)] + [(float(x(z)), z) for z in zz] + [(float(x(1.333)) - .004, 1.3325 - g, .045)]; l = [(-p[0],) + tuple(p[1:]) for p in r[::-1]]; return rpoly(r + tp + l, ds)
