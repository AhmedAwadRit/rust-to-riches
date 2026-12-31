"""The Hobday Goshawk as one surface. Seen from the side it is a hood with a cabin at its end: the roof is highest over the driver's head and runs down in one line to a cut-off tail.
Seen from the front it is a bird of prey: a ridge down the hood that ends in a beak over the mouth, and round lamps far back under the brows of the fenders.
All lines are for the right side (+X); the left side is mirrored. Sizes and places come from goshawk_numbers.py."""
from kit import *
from common_shape import *
from goshawk_numbers import *
y_ = lambda y: np.asarray(y, float)
WAIST = .830
_zs = Spline([(-2.15, .8000), (-1.95, .8160), (-1.60, .8330), (-1.25, .8320), (-.95, .8080), (-.60, .7720), (-.20, .7530), (.30, .7540), (.80, .7660), (1.30, .7760), (1.65, .7680), (1.92, .7420), (2.11, .7210), (2.35, .7120)])
zs = lambda y: _zs(y_(y))                                       # shoulder: low at the door, high over the rear wheel. The hood is cut along it
_T = Spline([(-2.15, -.165), (-1.95, -.096), (-1.70, -.030), (-1.40, .016), (-1.10, .018), (-.75, -.010), (-.30, -.034), (.20, -.036), (.70, -.022), (1.15, -.006), (1.50, .001), (1.80, -.014), (2.05, -.052), (2.35, -.135)])
WIDE = lambda y: .800 + _T(y)          # half width at the widest height, without the wheel flares
def _side(y, z, e):
    """Barrel side: widest a hand above the sill, leaning in above the shoulder."""
    c = zs(y); t = hinge(z - c, e); q = np.minimum(z, c + .02); line = .0050 * sstep((q - (c - .118)) / .016) * sstep((c - .020 - q) / .080) * sstep((1.075 - y) / .16) * sstep((y + .800) / .16)          # a pressed line that starts at the slots behind the front wheel and dies before the rear one
    return .800 - .40 * hinge(.590 - q, .06) ** 2 - .26 * hinge(q - .590, .06) ** 2 - .33 * hinge(.290 - z, .020) - .40 * t - .42 * t * t + _T(y) + line
def S(y, z):
    """Half width of the side, sill to roof."""
    y, z = y_(y), y_(z); w = _side(y, z, .018)
    for yc, h in ((YF, .0135), (YR, .0150)):
        d = arch_d(y, z, yc); fade = np.where((y - yc) * np.sign(yc) > 0, sstep((z - .400) / .12), sstep((z - .280) / .12)); w = w + h * fade * (1 - sstep((d - .012) / .030)) * np.where(d < .3, 1, 0)
    return w
def smooth_side(y, z):
    """The side without wheel flares: inner panels follow this."""
    return _side(y_(y), y_(z), .025)
_H = Spline([(.15, .8860), (.40, .8820), (.80, .8770), (1.15, .8650), (1.45, .8430), (1.75, .8080), (2.00, .7650), (2.18, .7220), (2.35, .6700)])
def H(x, y):
    """Hood height: a ridge down the middle that narrows to a beak, a valley beside it, and the round tops of the fenders."""
    x, y = np.abs(y_(x)), np.maximum(y_(y), .15); u = x / .70; f = sstep((y - .60) / .70); g = sstep((y - 1.15) / .95); w = .185 - .062 * (y - .9)          # w: half width of the ridge; g: how far the brows have risen
    ridge = .0240 * (1 - sstep((x - w) / .060)) * sstep((y - .46) / .34); crown = (.0170 * f + .0240 * g) * np.exp(-((x - .575) / .108) ** 2)
    return _H(y) - .016 * u ** 2 - .020 * u ** 6 - (.0090 * f + .0050 * g) * np.exp(-((x - .335) / .13) ** 2) + ridge + crown
_D = Spline([(-1.2, .8890), (-1.55, .8820), (-1.75, .8770), (-1.90, .8760), (-1.99, .8800), (-2.10, .8870)])
def DECK(x, y): u = np.abs(x) / .72; return _D(y_(y)) - .022 * u ** 2 - .016 * u ** 6          # turns up into a small lip at its end
_R = Spline([(.25, 1.092), (.08, 1.1480), (-.10, 1.1900), (-.30, 1.2150), (-.50, 1.2220), (-.70, 1.2150), (-.90, 1.1910), (-1.12, 1.1480), (-1.35, 1.088)])
def ROOF(x, y): u = np.abs(x) / .52; return _R(np.minimum(y_(y), .25)) - .026 * u ** 2 - .013 * u ** 4
def WS(x, z): return .372 - 1.480 * (z - .862) + .16 * (z - .862) ** 2 - .075 * (y_(x) / .62) ** 2          # windshield y
def RW(x, z): return -1.765 + 2.950 * (z - .872) - .60 * (z - .872) ** 2 + .070 * (y_(x) / .60) ** 2        # rear window y: long and flat
BEAK = lambda x: .046 * np.exp(-(y_(x) / .105) ** 2)
def FRONT(x, z): u = np.abs(x) / .75; return 2.250 - .075 * u ** 2 - .085 * u ** 5 + .170 * (z - .600) - .55 * hinge(z - .706, .016) - .34 * hinge(.400 - z, .030) + BEAK(x) * sstep((z - .520) / .13)
def REAR(x, z): u = np.abs(x) / .75; return -2.040 + .060 * u ** 2 + .050 * u ** 4 - .150 * (z - .600) + .42 * hinge(.430 - z, .030)
(LX, LZ), LR = LAMPS[0], LAMP_R + .0110                         # head lamp: middle, radius of its tunnel, which runs straight back into the fender
LY = 2.100                                                      # plane of the lamp glass
def body(P):
    x, y, z = np.abs(P[:, 0]), P[:, 1], P[:, 2]
    side = (x - S(y, z)) * .93; cab = rmax(rmax(z - ROOF(x, y), (y - WS(x, z)) * .55, .040), (RW(x, z) - y) * .31, .050); lid = (z - np.where(y > -.4, H(x, y), DECK(x, y))) * .985
    top = np.where(y > -.4, np.minimum(cab, lid), -rmax(-cab, -lid, .050)); f = rmax(side, top, .046 + .022 * sstep((y - .45) / .35) + .010 * sstep((-1.35 - y) / .2)); f = rmax(f, y - FRONT(x, z), .050)
    return rmax(f, (REAR(x, z) - y) * .97, .034)
# ---- charts
RHO = .165; Q = RHO * math.pi / 2; YA = 2.040
YB = lambda z: REAR(.62, np.minimum(z, .84)) + .160
SIDE = side_chart(body, S, YB, YA, RHO)
HOOD = dome(body, .600, .16, .15, 2.045, .56)
LIDC = dome(body, .600, .16, -1.895, -1.30, .64)                # trunk lid, seen from above
ROOFC = dome(body, .390, .15, -.920, -.11, 1.04)
FACE = flat_chart(body, 1.70, 1)
TAIL = flat_chart(body, -1.75, -1)
W0, WU = V(0, -1.765, .872), unit(V(0, 2.800, 1)); WN = V(0, -WU[2], WU[1])
BACK = Chart(body, lambda ab: (W0 - WN * .24 + V(1, 0, 0) * ab[:, :1] + WU * ab[:, 1:], np.broadcast_to(WN, (len(ab), 3))), .8)          # rear window with its frame: (x, t), t goes up the glass
back_ab = lambda P: np.stack([P[:, 0], (P - W0) @ WU], 1)

def _w(flat, x, z, s, y0):
    """Side chart w of a point on the nose (s = 1) or the tail (s = -1)."""
    x, z = np.broadcast_arrays(np.atleast_1d(y_(x)), np.atleast_1d(y_(z))); P, _ = flat(np.stack([x, z], 1)); y = y0(z) if callable(y0) else y0 + 0 * z
    x0 = S(y, np.clip(z, .3, 1.3)) - .17; return SIDE.inv(P, np.stack([y + s * (Q + np.maximum(x0 - x, -.12)), z], 1))
w_face = lambda x, z: _w(FACE, x, z, 1, YA)
w_tail = lambda x, z: _w(TAIL, x, z, -1, YB)
def ws_pt(x, z): x, z = np.broadcast_arrays(y_(x), y_(z)); return np.stack([x, WS(x, z), z], 1)
SCREEN = Screen(ws_pt)
# ---- lines
A_DIR = unit(V(-.385, .294)); A0 = V(.300, .8460)               # the pillar in side view; the drip rail starts here
RAIL_ROOF = lambda y: _R(y_(y)) - .0600
Y_RAIL = -.920                                                  # the drip rail ends here, and the roof skin with it
XS = lambda z: .662 - (y_(z) - .860) * .520                     # half width of the windshield
def rail(ds=.03):
    """Drip rail, base of the A pillar to the rear end of the roof, in the side chart."""
    b = meet(A0, A_DIR, RAIL_ROOF); r = [(y, float(RAIL_ROOF(y))) for y in np.linspace(b[0] - .10, Y_RAIL, 24)]; return resample(rpoly([tuple(A0), (*b, .16)] + r, .02, closed=False, arc=8), ds)
def _shift(p, d): return p + V(-A_DIR[1], A_DIR[0]) * d         # d > 0: down and back
_top = lambda y, d=.027: float(RAIL_ROOF(y)) - d
LINE = (-.120, -.110, -.102)                                    # heights of the pressed line, from the shoulder: every edge that crosses it has points there
def door_loop(ds=.04):
    p = _shift(A0, .025); a = along(p, A_DIR, YD - .001); b = meet(p, A_DIR, _top)
    f = float(zs(YD)); g = float(zs(YE)); return rpoly([(YD, SILL, .040), *[(YD, f + d) for d in LINE], (YD, f), (YD - .003, .806, .02), (*_shift(along(A0, A_DIR, YD - .030), .025), .020), (b[0], b[1], .100), (-.24, _top(-.24)), (-.40, _top(-.40)), (-.55, _top(-.55)), (YE + .030, _top(YE + .030), .040), (YE + .010, WAIST, .3), *[(YE + .0035 * (z - .60) / .06 if z > .60 else YE, z) for z in [g + d for d in LINE[::-1]]], (YE, SILL, .050)], ds)
def door_window(ds=.035):
    p = _shift(A0, .025 + .034); q = p + A_DIR * ((WAIST + .003 - p[1]) / A_DIR[1]); t = lambda y: _top(y, .060); b = meet(p, A_DIR, t)
    return rpoly([(*q, .010), (b[0], b[1], .080), (-.28, t(-.28)), (-.45, t(-.45)), (YE + .070, t(YE + .070), .024), (YE + .052, WAIST + .003, .018)], ds)
def quarter_window(ds=.025):
    """A wing: straight in front, running out to a point behind."""
    return rpoly([(YE - .028, WAIST + .008, .016), (-1.215, .8720, .012), (-1.030, .9960, .20), (YE - .010, _top(YE - .010, .062), .024)], ds)
HOOD_BACK = lambda x: .392 - .050 * (np.minimum(np.abs(x), .70) / .70) ** 2
ZF, YH = .7205, 2.110                                           # lower edge of the hood on the nose, and where its side meets it
def fine(q, chart, end, z, n=90):
    """More points along the straight end of a lid outline (the edge at height z): the coarse one runs in steps round beak and lip."""
    P = chart.raw(q); k = np.abs(P[:, 2] - z) < 2e-5; i = np.nonzero(k & (np.abs(q[:, 1]) > end))[0]; i0, i1 = i[0], i[-1]; p = np.linspace(q[i0, 0], q[i1, 0], n)[1:-1]; lo, hi = np.full(n - 2, end - .06), np.full(n - 2, end + .26); s_ = np.sign(q[i0, 1])
    for _ in range(40): m = (lo + hi) / 2; u = chart.raw(np.stack([p, s_ * m], 1))[:, 2] > z; lo = np.where(u, m, lo); hi = np.where(u, hi, m)
    return np.vstack([q[:i0 + 1], np.stack([p, s_ * lo], 1), q[i1:]])
hood_outline = lambda: fine(lid_outline(HOOD, .600, 2.045, .16, .700, HOOD_BACK, lambda y: np.maximum(zs(y), ZF), YH, ZF, np.linspace(.62, .72, 6)), HOOD, 2.075, ZF)
LID_FRONT = lambda x: -1.496 + .022 * (np.minimum(np.abs(x), .64) / .64) ** 2          # front edge of the trunk lid, across the slope under the rear window
_l = Spline([(-2.20, .7970), (-1.95, .8160), (-1.84, .8240), (-1.72, .8480), (-1.60, .8850), (-1.47, .9270), (-1.30, .985)])
zl = lambda y: _l(y_(y))                                        # side edge of the lid: on the edge of the slope, then along the shoulder
YLT = -1.975                                                    # where the side of the lid meets its edge on the tail
class _Turned:
    """The lid chart with front and rear swapped, so that the hood's outline works for it."""
    raw = staticmethod(lambda ab: LIDC.raw(A(ab, float) * [1, -1]))
def lid_loop(): return fine(lid_outline(_Turned, .600, 1.895, .16, .640, lambda x: -LID_FRONT(x), lambda y: zl(-y_(y)), -YLT, float(zl(YLT)), np.linspace(.56, .68, 7)) * [1, -1], LIDC, 1.925, float(zl(YLT)))
def lid_corner():
    """Front corner of the lid, right side, in space."""
    l = lid_loop(); l = l[np.abs(l[:, 1] - LID_FRONT(l[:, 0])) < 1e-6]; return LIDC.raw(l[np.argmax(l[:, 0])][None])[0]
def c_seam(ds=.03):
    """Where side and rear window frame meet, in the side chart: from the front corner of the lid up the rear pillar to the end of the drip rail."""
    y0, z0 = lid_corner()[1:]; c = rpoly([(y0, z0), (-1.330, .9760, .3), (-1.130, 1.0480, .3), (Y_RAIL, float(RAIL_ROOF(Y_RAIL)))], ds, closed=False)
    return np.vstack([c[:1], *[c[:1] + unit(c[1] - c[0]) * d for d in (.0025, .009, .018)], c[1:-1], c[-1:] - unit(c[-1] - c[-2]) * .0025, c[-1:]])
def back_window(ds=.035):
    """In the chart BACK (x, t)."""
    a, b, x = .352, .815, lambda t: .560 - (t - .352) * .270; return rpoly([(x(a), a, .060), (x(b), b, .070), (-x(b), b, .070), (-x(a), a, .060)], ds)
XF = .430                                                       # seam between fender and nose panel: the fenders carry the lamps
XT = .300                                                       # seam between side and the middle of the tail
ZB, ZE = .270, .300                                             # lower edges of nose and tail
def ring_loop(c, r, n=32, face=True):
    """A round hole in the nose or the tail, seen from the front, in the side chart."""
    q = circle2(c, r, n); return (w_face if face else w_tail)(q[:, 0], q[:, 1])
lamp_loop = lambda r=LR: ring_loop((LX, LZ), r, 40)
def mouth(g=0, ds=.022):
    """Opening under the beak, (x, z): wide, its ends drawn down like the corners of a bill."""
    t = np.arange(96) / 96 * 2 * np.pi; c, s = np.cos(t), np.sin(t); k = 2 / 2.35; x = (.365 - g) * np.sign(c) * np.abs(c) ** k; h = np.where(s > 0, .0700, .0480) - g; P = np.stack([x, .4600 + h * np.sign(s) * np.abs(s) ** k - .046 * (x / .365) ** 2 + .010 * np.exp(-(x / .10) ** 2) * (s < 0)], 1); return resample(np.vstack([P, P[:1]]), ds)[:-1]
TL = (.335, .655), (.6230, .7170)                               # rear lamp: x and z of its almond shape
def tail_xz(g=0, ds=.012):
    """Rear lamp seen from behind, g inside: blunt at the outer end, drawn out toward the middle."""
    (a, b), (c, d) = TL; t = (1 - np.cos(np.linspace(0, np.pi, 90))) / 2; h = (d - c) / 2 * np.sqrt(np.clip(1 - t ** 5, 0, 1)) * (.10 + .90 * np.sin(np.minimum(t / .62, 1) * np.pi / 2) ** 1.15) * (1 - (1 - t) ** 30); x = a + (b - a) * t; m = (c + d) / 2 - .010 * (1 - t) ** 2
    q = np.vstack([np.stack([x, m - h], 1), np.stack([x, m + h], 1)[::-1][1:-1]]); q = resample(np.vstack([q, q[:1]]), ds)[:-1]; return offset2(ccw(q), -g) if g else q
def tail_loop(ds=.02, g=0): q = tail_xz(g, ds); return w_tail(q[:, 0], q[:, 1])
def flap_loop(ds=.03): return circle2((FUEL[0], FUEL[1]), .050, 28)
ZH, ZW, RTOP = 1.1350, .8660, .040                              # windshield opening: upper edge at its corners, lower edge, corner radius
def xs_top(z): z = y_(z); return XS(z) - RTOP + np.sqrt(np.maximum(RTOP ** 2 - np.clip(z - (ZH - RTOP), 0, RTOP) ** 2, 0))
def screen_loop(g=0, ds=.03):
    """Windshield opening in (x, z), g inside the line where the body skin ends."""
    x = lambda z: float(XS(z)) - g; zz = np.linspace(ZW + .04, 1.085, 6); tp = [(q, ZH + .0200 * (1 - (q / .50) ** 2) - g) for q in np.linspace(.42, -.42, 9)]
    r = [(x(ZW), ZW + g, .028)] + [(x(z), z) for z in zz] + [(x(ZH), ZH - g, RTOP - g)]; l = [(-p[0],) + tuple(p[1:]) for p in r[::-1]]; return rpoly(r + tp + l, ds)
