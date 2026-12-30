"""The Fazzari Cuneo as a surface: one wedge from the nose to a cut-off tail and a glass cabin far forward on it. The roof runs on to the tail as a fastback, and a channel is cut out of its middle: what is left are two thin fins, with the engine lid sunk between them.
All lines are for the right side (+X); the left side is mirrored. Sizes and places come from cuneo_numbers.py."""
from kit import *
from common_shape import *
from cuneo_numbers import *
_z = Spline([(-2.2, .800), (-1.8, .806), (-1.37, .800), (-.9, .776), (-.4, .752), (.2, .728), (.7, .710), (1.15, .696), (1.6, .620), (2.0, .508), (2.2, .450)])
zs = lambda y: _z(y)                                           # shoulder line: here the side starts to lean in
_W = Spline([(-2.2, .905), (-2.0, .922), (-1.7, .940), (-1.37, .948), (-1.0, .938), (-.6, .915), (-.1, .896), (.4, .888), (.8, .888), (1.15, .888), (1.5, .872), (1.8, .838), (2.1, .780)])
def _side(y, z):
    t = z - zs(y); up = hinge(t - .004, .016); d = .530 + .02 * y
    return _W(y) - .040 * (z - d) ** 2 - .19 * hinge(d - z, .010) - .30 * hinge(.235 - z, .012) - .030 * sstep((t + .060) / .075) - 1.02 * up + .12 * up * up
def smooth_side(y, z): return _side(np.asarray(y, float), np.asarray(z, float))          # without wheel flares: inner panels follow this
def S(y, z):
    """Half width of the side, sill to roof."""
    y, z = np.asarray(y, float), np.asarray(z, float); w = _side(y, z)
    for yc, h in ((YF, .016), (YR, .020)):
        d = arch_d(y, z, yc); w = w + (h + .10 * np.maximum(.45 - z, 0)) * sstep((z - .15) / .06) * (1 - sstep((d - .018) / .055)) * (1 - sstep((z - zs(y) + .035) / .050)) * np.where(d < .3, 1, 0)
    return w
_H = Spline([(.60, .738), (.80, .7300), (1.15, .6960), (1.50, .6310), (1.80, .5560), (2.00, .4960), (2.20, .428)])
_D = Spline([(-2.20, .868), (-2.05, .8720), (-1.70, .8800), (-1.20, .8880), (-.60, .8920), (-.40, .8930)])
def H(x, y):
    """Top of the wedge: hood between two fender crowns; behind the cabin the flat deck."""
    x, y = np.abs(np.asarray(x, float)), np.asarray(y, float); u = x / .7
    f = _H(np.clip(y, .5, 2.2)) - .014 * u ** 2 - .010 * u ** 4 + .046 * np.exp(-(np.abs(x - .725) / .122) ** 3) * np.exp(-((y - 1.10) / .42) ** 2)
    r = _D(np.clip(y, -2.2, -.4)) - .004 * u ** 2; return np.where(y > 0, f, r)
_R = Spline([(.20, 1.030), (.05, 1.0760), (-.05, 1.0955), (-.18, 1.1060), (-.32, 1.1050), (-.46, 1.0940), (-.62, 1.0770), (-.80, 1.0560), (-1.20, 1.0010), (-1.60, .9420), (-1.90, .8960), (-2.05, .8760), (-2.20, .857)])
_WT = Spline([(-2.2, .74), (-1.6, .68), (-1.0, .58), (-.46, .505), (.2, .50)])
def ROOF(x, y): y = np.clip(y, -2.2, .2); u = np.abs(x) / _WT(y); return _R(y) - .018 * u ** 2 - .012 * u ** 4                # roof and, behind it, the tops of the fins
def WS(x, z): u = np.abs(np.asarray(x)) / .6; return .772 - 2.32 * (z - .745) - .55 * (z - .745) ** 2 - .105 * u ** 2 - .055 * u ** 4       # windshield y
def RW(x, z): return -.505 + .16 * (z - .900) + .012 * (np.asarray(x) / .5) ** 2                                                                 # rear window y
def FRONT(x, z): u = np.abs(x) / .8; return 2.066 - .075 * u ** 2 - .085 * u ** 4 - .30 * hinge(.400 - z, .02) - .8 * np.maximum(z - .430, 0) ** 1.5
def REAR(x, z): u = np.abs(x) / .8; return -2.094 + .030 * u ** 2 + .030 * u ** 4 + .13 * np.maximum(.845 - z, 0) + .30 * hinge(.40 - z, .02)
XF = lambda z: .500 + .30 * np.maximum(z - .890, 0)            # inner face of the fins
def _parts(P):
    """The two answers the top can give: cabin with its fins, and wedge."""
    x, y, z = np.abs(P[:, 0]), P[:, 1], P[:, 2]
    cab = rmax(z - ROOF(x, y), (y - WS(x, z)) * .40, .020); return rmax(cab, np.minimum(RW(x, z) - y, XF(z) - x) * .95, .012), (z - H(x, y)) * .97
def _join(P, top):
    x, y, z = np.abs(P[:, 0]), P[:, 1], P[:, 2]
    f = rmax((x - S(y, z)) * .80, top, lerp(.050, .026, sstep((z - .82) / .06))); f = rmax(f, y - FRONT(x, z), .040); return rmax(f, REAR(x, z) - y, .034)
def smin(a, b, k): h = np.clip(.5 + .5 * (b - a) / k, 0, 1); return lerp(b, a, h) - k * h * (1 - h)
def body(P): return _join(P, smin(*_parts(P), .0004 + .040 * sstep((-1.50 - P[:, 1]) / .50)))      # toward the tail the fins melt into the deck
cabin = lambda P: _join(P, _parts(P)[0])                       # cabin and fins alone, going on straight down through the wedge
tub = lambda P: _join(P, _parts(P)[1])                         # the wedge alone, closed under the cabin

# ---- charts
RHO = .090; Q = RHO * math.pi / 2; YA = 1.860
YB = lambda z: -1.975 + .13 * np.maximum(.845 - np.asarray(z, float), 0) + .30 * np.maximum(.40 - np.asarray(z, float), 0)
SIDE = side_chart(body, S, YB, YA, RHO)
HOOD = dome(tub, .62, .20, .30, 1.86, .40, .12)                                           # hood, fender crowns, cowl
DECK = dome(body, .60, .20, -2.10, -.40, .60, .10)                                         # floor of the channel, engine lid, rear edge
FACE = flat_chart(body, 1.70, 1)
TAIL = flat_chart(body, -1.80, -1)
TAILC = hatch_chart(body, -1.80, .80, .10)                                                 # tail and, folding forward, its upper edge: (x, b)
BACK = flat_chart(cabin, -.30, -1)                                                         # the cabin's back, around the rear window: (x, z)
def w_tail(x, z):
    """Side chart w of a point on the tail."""
    x, z = np.broadcast_arrays(np.atleast_1d(np.asarray(x, float)), np.atleast_1d(np.asarray(z, float))); P, _ = TAIL(np.stack([x, z], 1)); return SIDE.inv(P, np.stack([YB(z) - Q - np.maximum(.72 - x, -.10), z], 1))
def w_face(x, z):
    """Side chart w of a point on the nose."""
    x, z = np.broadcast_arrays(np.atleast_1d(np.asarray(x, float)), np.atleast_1d(np.asarray(z, float))); P, _ = FACE(np.stack([x, z], 1)); return SIDE.inv(P, np.stack([YA + Q + np.maximum(.66 - x, -.10), z], 1))
def ws_pt(x, z): x, z = np.broadcast_arrays(np.asarray(x, float), np.asarray(z, float)); return np.stack([x, WS(x, z), z], 1)
def rw_pt(x, z): x, z = np.broadcast_arrays(np.asarray(x, float), np.asarray(z, float)); return np.stack([x, RW(x, z), z], 1)
SCREEN, RSCREEN = Screen(ws_pt), Screen(rw_pt)

CAB = side_chart(cabin, S, YB, YA, RHO)

# ---- the edge between side and top, from the foot of the A pillar over the door and along the fin
def _edge(y):
    """Height where the lean of the side would meet windshield, roof or fin without any rounding."""
    y = np.atleast_1d(np.asarray(y, float)); lo, hi = np.full(len(y), .60), np.full(len(y), 1.12)
    for _ in range(40): m = (lo + hi) / 2; x = S(y, m); i = np.maximum(m - ROOF(x, y), (y - WS(x, m)) * .4) < 0; lo = np.where(i, m, lo); hi = np.where(i, hi, m)
    return lo
_ys = np.r_[np.linspace(-2.04, -.60, 25), np.linspace(-.55, .62, 40)]; EDGE = Spline(list(zip(_ys, _edge(_ys))))
def _tope(y):
    """Height where side and hood would meet without rounding: the upper edge of the front fender."""
    y = np.atleast_1d(np.asarray(y, float)); lo, hi = np.full(len(y), .30), np.full(len(y), .90)
    for _ in range(40): m = (lo + hi) / 2; i = m < H(S(y, m), y); lo = np.where(i, m, lo); hi = np.where(i, hi, m)
    return lo
_yt = np.linspace(.20, 2.0, 40); TOPE = Spline(list(zip(_yt, _tope(_yt))))
def foot():
    """Where the crease between cabin and wedge runs out on the shoulder, in the side chart."""
    lo, hi = .30, .62
    for _ in range(40):
        y = (lo + hi) / 2; z = float(EDGE(y)); x = S(y, z); lo, hi = (y, hi) if z - H(x, y) > 0 else (lo, y)
    return V(y, float(EDGE(y)))
FOOT = foot()
A_DIR = unit(V(-.30, float(EDGE(FOOT[0] - .30)) - FOOT[1]))     # the pillar in side view
def _down(d, y0, y1, n):
    """The edge line, d lower at right angles, between two y."""
    y = np.linspace(y0 + .06, y1 - .06, n); q = offset2(np.stack([y, EDGE(y)], 1), -d, False); q = q if q[n // 2, 1] < EDGE(q[n // 2, 0]) else offset2(np.stack([y, EDGE(y)], 1), d, False); k = (q[:, 0] > y0) & (q[:, 0] < y1); return q[k]
GAP = .034                            # door gap below that edge
BELT = lambda y: TOPE(y) - .040     # the door gap runs this far below the edge of the fender
def door_top(d=GAP):
    """Upper gap of the door, from the foot of the pillar to the B pillar: along the pillar and the roof."""
    q = _down(d, YE - .02, FOOT[0] - .02, 60)[::-1]; t = unit(q[0] - q[2]); return np.vstack([q[:1] + t * np.linspace(.12, .005, 12)[:, None], q])
def door_loop(ds=.04):
    t = door_top(); t = t[(t[:, 0] > YE + .035) & (t[:, 1] > BELT(t[:, 0]))]; e = float(np.interp(YE + .008, t[::-1, 0], t[::-1, 1])); return rpoly([(YD, .215, .016), (YD, .45), (YD, float(BELT(YD)), .024), (*t[0], .050)] + [tuple(p) for p in resample(t, n=16)[1:-1]] + [(YE + .010, e, .030), (YE, .80, .2), (YE, .50), (YE, .215, .050)], ds)
def door_window(ds=.035):
    t = door_top(.066); t = t[(t[:, 0] > YE + .070) & (t[:, 1] > .800)]; low = lambda y: float(zs(y)) + .052; f = t[0]; e = float(np.interp(YE + .048, t[::-1, 0], t[::-1, 1]))
    return rpoly([(f[0] + .050, low(f[0] + .05), .012)] + [tuple(p) for p in resample(t, n=12)[:-1]] + [(YE + .050, e, .030), (YE + .042, low(YE + .042), .020), (-.10, low(-.10)), (.15, low(.15))], ds)
def crease(x):
    """y where the windshield would meet the wedge, for places x across the car."""
    x = np.abs(np.asarray(x, float)); lo, hi = np.full(x.shape, .30), np.full(x.shape, .95)
    for _ in range(40): m = (lo + hi) / 2; i = m < WS(x, H(x, m)); lo = np.where(i, m, lo); hi = np.where(i, hi, m)
    return lo
def _xs(z):
    lo, hi = np.full(z.shape, .30), np.full(z.shape, .95)
    for _ in range(40): m = (lo + hi) / 2; i = m < S(WS(m, z), z); lo = np.where(i, m, lo); hi = np.where(i, hi, m)
    return lo
_zz = np.linspace(.70, 1.08, 20); _XE = Spline(list(zip(_zz, _xs(_zz)))); XS = lambda z: _XE(z) - .036      # half width of the windshield
ZT = lambda x: 1.0560 - .020 * (np.asarray(x) / .5) ** 2          # upper edge of the windshield
def screen_loop(g=0, ds=.03):
    """Windshield opening in (x, z), g inside the line where the body skin ends."""
    x = lambda z: float(XS(z)) - g; zb = lambda q: float(H(q, crease(q))) + .008 + g; xb = .735
    for _ in range(20): xb = x(zb(xb))
    zt = float(ZT(.45)); xt = x(zt)
    r = [(xb, zb(xb), .020)] + [(x(z), z) for z in np.linspace(zb(xb) + .05, zt - .05, 7)] + [(xt, float(ZT(xt)) - g, .035)]; l = [(-p[0],) + tuple(p[1:]) for p in r[::-1]]
    return rpoly([(q, zb(q)) for q in np.linspace(-xb + .08, xb - .08, 11)] + r + [(q, float(ZT(q)) - g) for q in np.linspace(xt - .07, .07 - xt, 9)] + l, ds)
def rear_window(ds=.035):
    """Opening of the rear window in (x, z)."""
    return rpoly([(.452, .912, .030), (.462, 1.026, .034), (.25, 1.0385), (0, 1.0430), (-.25, 1.0385), (-.462, 1.026, .034), (-.452, .912, .030)], ds)
hatch_window = lambda ds=.035: rear_window(ds)
def hatch_loop(ds=.04):
    """The engine lid in the deck chart (x, y)."""
    x = LID_X; return rpoly([(x, -1.800, .035), (x, -.525, .020), (-x, -.525, .020), (-x, -1.800, .035)], ds)
HOOD_BACK = lambda x: crease(np.asarray(x)) + .062
def hood_outline(ds=.04):
    """The trunk lid in the hood chart (x, y): as wide as the space between the lamps."""
    b = [(x, float(HOOD_BACK(x))) for x in np.linspace(-.36, .36, 9)]; r = [(.432, float(HOOD_BACK(.432)), .030), (.424, 1.30), (.402, 1.880, .040)]; f = [(.20, 1.892), (0, 1.896), (-.20, 1.892)]; l = [(-p[0],) + tuple(p[1:]) for p in r[::-1]]; return rpoly(b + r + f + l, ds)
def lamp_loop(ds=.03):
    """Lid of the right pop-up lamp in the hood chart."""
    x, y = LAMP_AT; return rpoly([(x - .102, y - .088, .012), (x + .100, y - .088, .012), (x + .084, y + .092, .012), (x - .102, y + .096, .012)], ds)
# ---- what the shared cabin asks for: the roof from inside, and a line .026 above the upper gap of the door
ROOFC = dome(cabin, .40, .12, -.40, -.10, 1.00, .10)
_dt = door_top(); _dt = _dt[_dt[:, 0] < .10][::-1]; RAIL_ROOF = Spline([(float(a), float(b) + .026) for a, b in _dt[::4]])
