"""The Bremer Kanzler as a surface: a long formal saloon. Softer than the 320, with a level shoulder, a raised hood that ends in an upright grille, and a heavy tail.
All lines are for the right side (+X); the left side is mirrored. Sizes and places come from kanzler_numbers.py."""
from kit import *
from common_shape import *
from kanzler_numbers import *
zs = lambda y: .832 - .018 * np.clip(np.asarray(y, float), -2.39, 2.31)              # the shoulder
_T = Spline([(-2.58, -.066), (-2.20, -.032), (-1.65, -.010), (-.7, 0), (.4, 0), (1.1, -.007), (1.7, -.022), (2.15, -.044), (2.40, -.064), (2.55, -.082)])
WIDE = lambda y: .908 + _T(y)          # half width at the widest height, without the wheel flares
def _side(y, z, e):
    t = hinge(z - zs(y), e); q = np.minimum(z, zs(y)); return .908 - .070 * hinge(q - .600, .030) - .090 * hinge(.560 - q, .030) - .32 * hinge(.285 - z, .012) - .34 * t - .085 * t * t + _T(y)
def S(y, z):
    """Half width of the side, sill to roof."""
    y, z = np.asarray(y, float), np.asarray(z, float); w = _side(y, z, .0100)
    for yc, h in ((YF, .0120), (YR, .0110)):
        d = arch_d(y, z, yc); fade = np.where((y - yc) * np.sign(yc) > 0, sstep((z - .480) / .10), .35 + .65 * sstep((z - .175) / .09)); w = w + h * fade * (1 - sstep((d - .012) / .024)) * np.where(d < .3, 1, 0)
    return w
def smooth_side(y, z):
    """The side without wheel flares: inner panels follow this."""
    return _side(np.asarray(y, float), np.asarray(z, float), .025)
_H = Spline([(.6, .930), (.85, .922), (1.1, .912), (1.4, .898), (1.7, .882), (2.0, .863), (2.25, .842), (2.45, .816)])
def H(x, y):
    """Hood height: a raised middle, as wide as the grille at the nose, that widens toward the windshield."""
    x = np.abs(x); u = x / .75; f = .236 + .100 * (2.38 - np.asarray(y, float)); return _H(y) - .60 * (.014 * u ** 2 + .022 * u ** 4) + .0150 * (1 - sstep((x - f + .018) / .078))
_D = Spline([(-1.5, .974), (-1.8, .967), (-2.05, .959), (-2.3, .946), (-2.55, .928)])
def DECK(x, y): u = np.abs(x) / .80; return _D(y) - .016 * u ** 2 - .012 * u ** 4
_R = Spline([(.52, 1.350), (.32, 1.385), (.02, 1.413), (-.45, 1.426), (-.85, 1.421), (-1.2, 1.404), (-1.6, 1.372)])
def ROOF(x, y): u = np.abs(x) / .65; return _R(np.minimum(y, .52)) - .030 * u ** 2 - .012 * u ** 4
def WS(x, z): return .800 - 1.07 * (z - .925) + .09 * (z - .925) ** 2 - .070 * (np.asarray(x) / .72) ** 2          # windshield y
def RW(x, z): return -1.770 + 1.080 * (z - .943) - .10 * (z - .943) ** 2 + .060 * (np.asarray(x) / .72) ** 2      # rear window y
def FRONT(x, z): u = np.abs(x) / .84; return 2.395 - .040 * u ** 2 - .034 * u ** 4 - .05 * (z - .55) - .25 * hinge(z - .800, .01)
def REAR(x, z): u = np.abs(x) / .84; return -2.470 + .036 * u ** 2 + .030 * u ** 4 + .04 * (z - .5) + .25 * hinge(z - .895, .012)
def body(P):
    x, y, z = np.abs(P[:, 0]), P[:, 1], P[:, 2]
    side = (x - S(y, z)) * .97; cab = rmax(rmax(z - ROOF(x, y), (y - WS(x, z)) * .68, .030), (RW(x, z) - y) * .64, .034); lid = (z - np.where(y > -.4, H(x, y), DECK(x, y))) * .985; top = np.where(y > -.4, np.minimum(cab, lid), -rmax(-cab, -lid, .015))          # soft fold between deck and rear window
    f = rmax(side, top, .030 + .012 * (sstep((y - .62) / .12) + sstep((-1.72 - y) / .12))); f = rmax(f, y - FRONT(x, z), .058); return rmax(f, (REAR(x, z) - y) * .95, .050)

# ---- charts
RHO = .165; Q = RHO * math.pi / 2; YA = 2.178; XT = .400         # XT: where the side hands over to the middle of the tail
YB = lambda z: REAR(.74, np.minimum(z, .88)) + .172              # where the side starts to turn into the tail
SIDE = side_chart(body, S, YB, YA, RHO)
HOOD = dome(body, .745, .17, .3, 2.218, .70)
LIDC = dome(body, .745, .17, -2.293, -1.32, .80)                 # trunk lid, seen from above
ROOFC = dome(body, .565, .16, -1.17, .17, 1.23)
FACE = flat_chart(body, 1.88, 1)
TAIL = flat_chart(body, -1.95, -1)
W0, WU = V(0, -1.770, .943), unit(V(0, 1.080, 1)); WN = V(0, -WU[2], WU[1])
BACK = Chart(body, lambda ab: (W0 - WN * .30 + V(1, 0, 0) * ab[:, :1] + WU * ab[:, 1:], np.broadcast_to(WN, (len(ab), 3))), .8)          # rear window with its frame: (x, t), t goes up the glass
back_ab = lambda P: np.stack([P[:, 0], (P - W0) @ WU], 1)        # its rays are parallel, so a point in space has its place in it
def w_tail(x, z):
    """Side chart w of a point on the tail."""
    x, z = np.atleast_1d(np.asarray(x, float)), np.atleast_1d(np.asarray(z, float)); x, z = np.broadcast_arrays(x, z); P, _ = TAIL(np.stack([x, z], 1)); return SIDE.inv(P, np.stack([YB(z) - Q - np.maximum(.735 - x, -.12), z], 1))
def w_face(x, z):
    """Side chart w of a point on the nose."""
    x, z = np.atleast_1d(np.asarray(x, float)), np.atleast_1d(np.asarray(z, float)); x, z = np.broadcast_arrays(x, z); P, _ = FACE(np.stack([x, z], 1)); return SIDE.inv(P, np.stack([YA + Q + np.maximum(.73 - x, -.12), z], 1))
def ws_pt(x, z): x, z = np.broadcast_arrays(np.asarray(x, float), np.asarray(z, float)); return np.stack([x, WS(x, z), z], 1)
SCREEN = Screen(ws_pt)

# ---- lines
A_DIR = unit(V(-.412, .432))         # the pillar in side view
A0 = V(.706, .903)                   # rail starts here
RAIL_ROOF = Spline([(.24, 1.3390), (.0, 1.3480), (-.3, 1.3520), (-.70, 1.3500), (-1.0, 1.3410), (-1.25, 1.3260), (-1.5, 1.302)])
XS = lambda z: .822 - (z - .915) * .372     # half width of the windshield
Y_RAIL = -1.175                      # the drip rail ends here, and the roof skin with it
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
    p = _shift(A0, .025 + .036); q = p + A_DIR * ((.922 - p[1]) / A_DIR[1]); t = lambda y: _top(y, .064); b = meet(p, A_DIR, t)
    return rpoly([(*q, .010), (b[0], b[1], .045), (.05, t(.05)), (-.15, t(-.15)), (YE + .044, t(YE + .044), .022), (YE + .044, .928, .018)], ds)
def _arch_cut(d, y0):
    """The wheel opening, d outside it, from the height where it passes y0 down to its front end."""
    a = np.linspace(0, math.pi / 2, 40); k = 2 / ARCH_N; r = ARCH_R + d; P = np.stack([YR + r * np.cos(a) ** k, ARCH_Z + r * np.sin(a) ** k], 1)[::-1]; P = P[P[:, 0] > y0]; return P
def _rear_edge(ds):
    """Rear and lower edge of the rear door, from the roof down to the sill."""
    c = _arch_cut(.040, YR2 + .012); return rpoly([(YR2 + .072, _top(YR2 + .07), .045), (YR2 + .003, .922, .30), (YR2, .840), (YR2 + .004, c[0, 1] + .030, .035), *map(tuple, c[::5]), (c[-1, 0], .262, .020), (c[-1, 0] + .06, .262)], ds, closed=False)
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
    t = lambda y: _top(y, .064); return rpoly([(YE - .044, .931, .018), (YE - .044, t(YE - .044), .022), (-.70, t(-.70)), (-.95, t(-.95)), (YR2 + .118, t(YR2 + .118), .050), (YR2 + .052, .940, .020)], ds)
def quarter_window(ds=.03): return rpoly([(-1.176, 1.258, .022), (-1.246, .943, .018), (-1.590, .955, .030), (-1.285, 1.240, .045)], ds)
HOOD_BACK = lambda x: .852 - .052 * (np.minimum(np.abs(x), .83) / .83) ** 2
hood_outline = lambda: lid_outline(HOOD, .745, 2.218, .17, .850, HOOD_BACK, zs, 2.345, float(zs(2.345)), np.linspace(.75, .91, 9))
LID_FRONT = lambda x: -1.815 + .048 * (np.minimum(np.abs(x), .83) / .83) ** 2         # front edge of the trunk lid
class _Turned:
    """The lid chart with front and rear swapped, so that the hood's outline works for it."""
    raw = staticmethod(lambda ab: LIDC.raw(A(ab, float) * [1, -1]))
def lid_loop(): return lid_outline(_Turned, .745, 2.293, .17, .846, lambda x: -LID_FRONT(x), lambda y: zs(-np.asarray(y)), 2.420, float(zs(-2.420)), np.linspace(.75, .905, 9)) * [1, -1]
FOOT = .918                          # height where the seam of the rear pillar meets the front edge of the lid
def c_seam(ds=.03):
    """Where side and rear window frame meet, in the side chart: from the front edge of the lid, where the surface leans half over, up the pillar to the end of the drip rail."""
    c = rpoly([(LID_FRONT(.846), FOOT), (-1.722, .933, .04), (-1.668, .962, .05), (-1.262, 1.316, .075), (Y_RAIL, float(RAIL_ROOF(Y_RAIL)))], ds, closed=False)
    return np.vstack([c[:1], *[c[:1] + unit(c[1] - c[0]) * d for d in (.0025, .009, .018)], c[1:-1], c[-1:] - unit(c[-1] - c[-2]) * .0025, c[-1:]])          # close points at the ends, where a gap starts
def tail_loop(ds=.025, g=0):
    zl, zh = .630, .838; a, b = w_tail(.430 + g, zl)[0, 0], w_tail(.430 + g, zh)[0, 0]; w = -2.255; return rpoly([(w - g, zl + g, .014 - g), (w - g, zh - g, .014 - g), (b, zh - g, .014 - g), (a, zl + g, .014 - g)], ds)
def flap_loop(ds=.03): return rpoly([(-1.830, .715, .018), (-1.830, .822, .018), (-1.970, .822, .018), (-1.970, .715, .018)], ds)
def back_window(ds=.035):
    """In the chart BACK (x, t)."""
    a, b, x = .083, .600, lambda t: .752 - t * .232; return rpoly([(x(a), a, .045), (x(b), b, .060), (-x(b), b, .060), (-x(a), a, .045)], ds)
def screen_loop(g=0, ds=.03):
    """Windshield opening in (x, z), g inside the line where the body skin ends."""
    x = lambda z: XS(z) - .02 * sstep((z - 1.312) / .06) - g; zz = np.linspace(.975, 1.285, 7); tp = [(q, 1.3620 + .0135 * (1 - (q / .59) ** 2) - g) for q in np.linspace(.49, -.49, 9)]
    r = [(float(x(.932)), .9315 + g, .030)] + [(float(x(z)), z) for z in zz] + [(float(x(1.362)) - .004, 1.3615 - g, .045)]; l = [(-p[0],) + tuple(p[1:]) for p in r[::-1]]; return rpoly(r + tp + l, ds)
