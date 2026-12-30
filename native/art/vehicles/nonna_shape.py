"""The Fazzari Nonna as a surface: a round tub with a shoulder all the way round, a separate small cabin on it with an upright rear window under a brow, and a short deck over the engine.
All lines are for the right side (+X); the left side is mirrored. Sizes and places come from nonna_numbers.py."""
from kit import *
from common_shape import *
from nonna_numbers import *
_z = Spline([(-1.5, .762), (-1.0, .796), (-.4, .808), (.3, .806), (.9, .790), (1.5, .750)])
zs = lambda y: _z(y)                                           # shoulder line: here the side starts to turn in
_T = Spline([(-1.60, -.105), (-1.30, -.046), (-.95, -.013), (-.45, 0), (.10, -.001), (.60, -.012), (1.00, -.034), (1.30, -.068), (1.60, -.125)])
WIDE = lambda y: .680 + _T(y)                                  # half width at the widest height, without the wheel flares
_G = Spline([(-1.05, -.050), (-.80, -.021), (-.40, 0), (0, 0), (.30, -.010), (.60, -.034)])      # the cabin narrows to both ends
def _side(y, z, e):
    t = z - zs(y); q = np.minimum(z, zs(y)); up = hinge(t - .030, e)
    return .680 - .155 * (q - .53) ** 2 - .34 * hinge(.262 - z, .014) - .066 * sstep((t + .032) / .112) - .245 * up - .10 * up * up + _T(y) + _G(np.clip(y, -1.05, .60)) * sstep((t - .01) / .09)
def smooth_side(y, z): return _side(np.asarray(y, float), np.asarray(z, float), .02)          # without wheel flares: inner panels follow this
def S(y, z):
    """Half width of the side, sill to roof."""
    y, z = np.asarray(y, float), np.asarray(z, float); w = _side(y, z, .02)
    for yc, h in ((YF, .0135), (YR, .0150)):
        d = arch_d(y, z, yc); w = w + h * sstep((z - .165) / .06) * (1 - sstep((d - .016) / .050)) * np.where(d < .3, 1, 0)
    return w
# hood, cowl and rear deck: the top of the tub
_H = Spline([(.50, .8705), (.70, .8590), (.90, .8330), (1.10, .7930), (1.28, .7400), (1.42, .6800), (1.55, .610)])
_D = Spline([(-1.60, .660), (-1.48, .7350), (-1.34, .7960), (-1.20, .8390), (-1.06, .8680), (-.90, .8880), (-.70, .900)])
def H(x, y):
    """Top of the tub: domed hood between two soft fender crowns, and the rear deck."""
    x, y = np.abs(np.asarray(x, float)), np.asarray(y, float); u = x / .6
    f = _H(np.clip(y, .4, 1.6)) - .046 * u ** 2 - .020 * u ** 4 + .0165 * np.exp(-((x - .475) / .085) ** 2) * sstep((y - .60) / .25)
    r = _D(np.clip(y, -1.65, -.7)) - .040 * u ** 2 - .030 * u ** 4; return np.where(y > 0, f, r)
_R = Spline([(.55, 1.205), (.36, 1.2560), (.20, 1.2900), (0, 1.3200), (-.25, 1.3390), (-.50, 1.3420), (-.75, 1.3290), (-.93, 1.3060), (-1.05, 1.282)])
def ROOF(x, y): u = np.abs(x) / .5; return _R(np.clip(y, -1.1, .6)) - .034 * u ** 2 - .016 * u ** 4
def WS(x, z): return .660 - .74 * (z - .875) - .10 * (z - .875) ** 2 - .105 * (np.asarray(x) / .55) ** 2 - .035 * (np.asarray(x) / .55) ** 4       # windshield y
def RW(x, z): return -1.022 + .315 * (z - .905) + .070 * (np.asarray(x) / .5) ** 2 + .050 * (np.asarray(x) / .5) ** 4                          # rear window y
def _brow(x, z): return RW(x, z) - .030 * sstep((z - 1.226) / .022)                                                                                   # the roof ends in a brow over the glass
def FRONT(x, z): u = np.abs(x) / .6; return 1.480 - .058 * u ** 2 - .034 * u ** 4 - .30 * np.maximum(z - .50, 0) ** 2 - .165 * hinge(.40 - z, .03)
def REAR(x, z): u = np.abs(x) / .6; return -1.500 + .046 * u ** 2 + .030 * u ** 4 + .25 * np.maximum(z - .50, 0) ** 2 + .16 * hinge(.40 - z, .03)
POD = LAMP_R + .0190                  # the head lamps sit in short pods that grow out of the fender crowns
POD_Y = 1.4620                        # where the pods end
def _pod(x, y, z):
    r = np.sqrt((x - LAMP_AT[0]) ** 2 + (z - LAMP_AT[1]) ** 2) - POD + .010 * hinge(1.40 - y, .05) * 4; return rmax(r, y - POD_Y, .012)
def smin(a, b, k): h = np.clip(.5 + .5 * (b - a) / k, 0, 1); return lerp(b, a, h) - k * h * (1 - h)
def _parts(P):
    """The two answers the top can give: cabin and tub."""
    x, y, z = np.abs(P[:, 0]), P[:, 1], P[:, 2]
    cab = rmax(z - ROOF(x, y), (y - WS(x, z)) * .80, .030); return rmax(cab, (_brow(x, z) - y) * .95, .022), (z - H(x, y)) * .96
def _join(P, top):
    x, y, z = np.abs(P[:, 0]), P[:, 1], P[:, 2]; k = sstep((z - .865) / .05)
    f = rmax((x - S(y, z)) * .95, top, lerp(.085, .042, k)); f = rmax(f, y - FRONT(x, z), .150); f = rmax(f, REAR(x, z) - y, .135); n = y > 1.15; f[n] = smin(f[n], _pod(x[n], y[n], z[n]), .050); return f
def body(P): return _join(P, np.minimum(*_parts(P)))
cabin = lambda P: _join(P, _parts(P)[0])                       # the cabin alone, going on straight down through the tub
tub = lambda P: _join(P, _parts(P)[1])                         # the tub alone, closed under the cabin
def flank(P):
    """What the side panel follows: the tub up to the seam on the shoulder, above it behind the door only the cabin."""
    c, t = _parts(P); y = P[:, 1]; return _join(P, np.where((y < -.70) & (P[:, 2] > zs(y) - .008), c, np.minimum(c, t)))

# ---- charts
RHO = .24; Q = RHO * math.pi / 2; YA = 1.150
YB = lambda z: lerp(-1.160, -.790, sstep((np.asarray(z, float) - .800) / .034))             # above the deck the side turns into the rear window, below it into the tail
SIDE = side_chart(flank, S, YB, YA, RHO)
HOOD = dome(tub, .42, .22, .55, 1.14, .50)
DECK = dome(tub, .42, .22, -1.16, -.95, .50)
ROOFC = dome(cabin, .34, .18, -.76, .16, 1.10, .20)
HATCH = hatch_chart(tub, -1.060, .560, .30)                                               # the engine lid, seen from behind and folding forward over the deck: (x, b)
FACE = flat_chart(body, 1.10, 1)
TAIL = flat_chart(body, -1.15, -1)
BACK = flat_chart(cabin, -.55, -1)                                                           # the cabin's back, around the rear window: (x, z)
def w_tail(x, z):
    """Side chart w of a point on the tail."""
    x, z = np.broadcast_arrays(np.atleast_1d(np.asarray(x, float)), np.atleast_1d(np.asarray(z, float))); P, _ = TAIL(np.stack([x, z], 1)); return SIDE.inv(P, np.stack([YB(z) - Q - np.maximum(.47 - x, -.10), z], 1))
def w_face(x, z):
    """Side chart w of a point on the nose."""
    x, z = np.broadcast_arrays(np.atleast_1d(np.asarray(x, float)), np.atleast_1d(np.asarray(z, float))); P, _ = FACE(np.stack([x, z], 1)); return SIDE.inv(P, np.stack([YA + Q + np.maximum(.45 - x, -.10), z], 1))
def ws_pt(x, z): x, z = np.broadcast_arrays(np.asarray(x, float), np.asarray(z, float)); return np.stack([x, WS(x, z), z], 1)
def rw_pt(x, z): x, z = np.broadcast_arrays(np.asarray(x, float), np.asarray(z, float)); return np.stack([x, RW(x, z), z], 1)
SCREEN, RSCREEN = Screen(ws_pt), Screen(rw_pt)

# ---- lines
A_DIR = unit(V(-.190, .330))         # the pillar in side view
A0 = V(.502, .830)                   # rail starts here
RAIL_ROOF = Spline([(.30, 1.214), (.10, 1.2520), (-.20, 1.2790), (-.50, 1.2840), (-.75, 1.2720), (-.93, 1.2520)])
XS = lambda z: .558 - (z - .88) * .300     # half width of the windshield
def rail(ds=.03):
    """Drip rail, base of the A pillar to the top rear corner, in the side chart."""
    b = meet(A0, A_DIR, RAIL_ROOF); r = [(y, float(RAIL_ROOF(y))) for y in np.linspace(b[0] - .09, -.790, 24)]
    return resample(rpoly([tuple(A0), (*b, .11)] + r, .02, closed=False, arc=8), ds)
def _shift(p, d): return p + V(-A_DIR[1], A_DIR[0]) * d      # d > 0: down and back
CAB = side_chart(cabin, S, YB, YA, RHO)
def crease(w):
    """Height at which the cabin meets the rear deck, for places w along the side chart."""
    w = np.asarray(w, float); lo, hi = np.full(len(w), .775), np.full(len(w), .900)
    for _ in range(30): m = (lo + hi) / 2; P, _n = CAB(np.stack([w, m], 1)); up = tub(P) < 0; lo = np.where(up, m, lo); hi = np.where(up, hi, m)
    return lo
def door_loop(ds=.04):
    p = _shift(A0, .024); a = along(p, A_DIR, YD); top = lambda y: float(RAIL_ROOF(y)) - .026; b = meet(p, A_DIR, top)
    return rpoly([(YD, .250, .016), (YD, .55), (*a, .020), (b[0], b[1], .080), (.10, top(.10)), (0, top(0)), (-.20, top(-.20)), (YE + .030, top(-.38), .055), (YE + .002, .90, .3), (YE, .60), (YE, .250, .075)], ds)
def door_window(ds=.035):
    p = _shift(A0, .024 + .034); q = p + A_DIR * ((.900 - p[1]) / A_DIR[1]); top = lambda y: float(RAIL_ROOF(y)) - .060; b = meet(p, A_DIR, top)
    return rpoly([(*q, .012), (b[0], b[1], .050), (.02, top(.02)), (-.15, top(-.15)), (YE + .060, top(-.36), .045), (YE + .038, .905, .030)], ds)
def quarter_window(ds=.03):
    t = lambda y: float(RAIL_ROOF(y)) - .055
    return rpoly([(-.500, t(-.5), .040), (-.508, .912, .030), (-.800, .918, .055), (-.752, t(-.75), .060), (-.62, t(-.62))], ds)
def hatch_loop(ds=.04):
    """The engine lid in its chart (x, b): wide at the bumper, narrower and rounded on the deck."""
    x = LID_X; r = [(x, HZ0, .030), (x, .60), (x - .006, .72), (x - .020, .82), (x - .040, 1.000, .090)]; l = [(-p[0],) + tuple(p[1:]) for p in r[::-1]]; return rpoly(r + l, ds)
hatch_window = lambda ds=.035: rear_window(ds)
def rear_window(ds=.035):
    """Opening of the rear window in (x, z)."""
    return rpoly([(.405, .930, .055), (.372, 1.222, .060), (-.372, 1.222, .060), (-.405, .930, .055)], ds)
HOOD_BACK = lambda x: .700 - .030 * (np.minimum(np.abs(x), .45) / .45) ** 2
def hood_outline(ds=.04):
    """The trunk lid in the hood chart (x, y): a rounded shield, wide at the back."""
    b = [(x, float(HOOD_BACK(x))) for x in np.linspace(-.30, .30, 7)]; r = [(.432, .675, .050), (.420, .95), (.372, 1.18, .4), (.292, 1.352, .090)]; f = [(.15, 1.368), (0, 1.373), (-.15, 1.368)]; l = [(-p[0],) + tuple(p[1:]) for p in r[::-1]]; return rpoly(b + r + f + l, ds)
def screen_loop(g=0, ds=.03):
    """Windshield opening in (x, z), g inside the line where the body skin ends."""
    x = lambda z: XS(z) - g; zz = np.linspace(.93, 1.17, 7); tp = [(q, 1.2350 + .0150 * (1 - (q / .42) ** 2) - g) for q in np.linspace(.33, -.33, 9)]; bt = [(q, .8930 + .010 * (np.abs(q) / .5) ** 2 + g) for q in np.linspace(-.40, .40, 9)]
    r = [(float(x(.90)), .9030 + g, .040)] + [(float(x(z)), z) for z in zz] + [(float(x(1.235)) - .002, 1.2340 - g, .060)]; l = [(-p[0],) + tuple(p[1:]) for p in r[::-1]]; return rpoly(bt + r + tp + l, ds)
