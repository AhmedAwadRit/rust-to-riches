"""The Kasai Loaf as a surface: one implicit body, the charts panels are drawn on, and every line two panels share.
A tall box with a crust: the roof swells like bread in a tin, the hood is a deep lid over a snub nose, the windshield wraps round the corners.
All lines are for the right side (+X); the left side is mirrored. Sizes and places come from loaf_numbers.py."""
from kit import *
from common_shape import *
from loaf_numbers import *
_zs = Spline([(1.62, .7720), (1.2, .782), (.7, .797), (.1, .810), (-.6, .816), (-1.85, .818)])
zs = lambda y: _zs(np.minimum(np.asarray(y, float), 1.62))      # shoulder: a small ledge along the whole car; the hood is cut along it
WAIST, SILL, LOW = 1.000, .255, .165                            # window line, lower edge of the door, lower edge of the sill
_T = Spline([(-1.86, -.030), (-1.58, -.015), (-1.1, -.005), (-.4, 0), (.3, -.001), (.8, -.007), (1.15, -.018), (1.4, -.034), (1.65, -.060)])
WIDE = lambda y: .712 + _T(y)          # half width at the widest height, without the wheel flares
def _side(y, z, e):
    t = hinge(z - zs(y), e); q = np.minimum(z, zs(y)); return .712 - .110 * (q - .56) ** 2 - .32 * hinge(.275 - z, .012) - .012 * sstep((z - zs(y) - .001) / .026) - .034 * t - .044 * t * t + _T(y)
def S(y, z):
    """Half width of the side, sill to roof."""
    y, z = np.asarray(y, float), np.asarray(z, float); w = _side(y, z, .004)
    for yc, h in ((YF, .0135), (YR, .0125)):
        d = arch_d(y, z, yc); fade = np.where((y - yc) * np.sign(yc) > 0, sstep((z - .440) / .10), .35 + .65 * sstep((z - .165) / .09)); w = w + h * fade * (1 - sstep((d - .018) / .030)) * np.where(d < .3, 1, 0)
    return w
def smooth_side(y, z):
    """The side without wheel flares: inner panels follow this."""
    return _side(np.asarray(y, float), np.asarray(z, float), .02)
_H = Spline([(.6, 1.030), (.90, .992), (1.06, .964), (1.25, .922), (1.42, .878), (1.54, .841), (1.66, .796)])
_k = Spline([(.6, .62), (1.1, .66), (1.64, .52)])
def H(x, y):
    """Hood height: a broad dished middle between two soft ridges."""
    x, y = np.asarray(x, float), np.asarray(y, float); u = np.abs(x) / .58; return _H(y) - _k(y) * (.020 * u ** 2 + .012 * u ** 4) - .0070 * (1 - sstep((np.abs(x) - .275) / .045)) * sstep((1.585 - y) / .14)
_R = Spline([(.64, 1.688), (.46, 1.738), (.22, 1.796), (-.05, 1.836), (-.45, 1.859), (-1.0, 1.857), (-1.45, 1.839), (-1.83, 1.808)])
BEADS = (-.40, -.20, 0, .20, .40)      # pressed ribs along the roof
def ROOF(x, y):
    x, y = np.asarray(x, float), np.asarray(y, float); u = np.abs(x) / .56; b = sum(1 - sstep((np.abs(x - c) - .014) / .016) for c in BEADS); return _R(np.minimum(y, .60)) - .020 * u ** 2 - .008 * u ** 4 + .0055 * b * sstep((.17 - y) / .10) * sstep((y + 1.57) / .10)
def WS(x, z): return .897 - .66 * (z - WAIST) + .05 * (z - WAIST) ** 2 - .140 * (np.asarray(x) / .62) ** 2          # windshield y
def FRONT(x, z): u = np.abs(x) / .65; return 1.610 - .045 * u ** 2 - .040 * u ** 4 - .06 * (z - .55) - .25 * hinge(z - .770, .012)
def REAR(x, z):
    u = np.abs(x) / .65; dish = sstep((.395 - np.abs(x)) / .022) * sstep((z - .555) / .022) * sstep((.775 - z) / .022); return -1.800 + .030 * u ** 2 + .025 * u ** 4 + .015 * (z - .5) + .080 * hinge(z - 1.000, .03) + .0070 * dish
def body(P):
    x, y, z = np.abs(P[:, 0]), P[:, 1], P[:, 2]; r = .062 - .030 * sstep((y - .22) / .10) + .023 * sstep((y - .74) / .08)             # round over the roof, tight at the pillar, round again at the hood
    side = (x - S(y, z)) * .985; top = np.minimum(rmax(z - ROOF(x, y), (y - WS(x, z)) * .82, .032), (z - H(x, y)) * .97)
    f = rmax(side, top, r); f = rmax(f, y - FRONT(x, z), .062); return rmax(f, (REAR(x, z) - y) * .99, .066)

# ---- charts
RHO = .165; Q = RHO * math.pi / 2; YA = 1.393
YB = lambda z: REAR(.60, z) + .172                              # where the side starts to turn into the tail; follows the rear pillar
SIDE = side_chart(body, S, YB, YA, RHO)
HOOD = dome(body, .515, .17, .3, 1.435, .728)
ROOFC = dome(body, .495, .16, -1.54, .30, 1.660)
HATCH = hatch_chart(body, -1.50, 1.600, .24)
FACE = flat_chart(body, 1.15, 1)
TAIL = flat_chart(body, -1.39, -1)
def w_tail(x, z):
    """Side chart w of a point on the tail."""
    x, z = np.atleast_1d(np.asarray(x, float)), np.atleast_1d(np.asarray(z, float)); x, z = np.broadcast_arrays(x, z); P, _ = TAIL(np.stack([x, z], 1)); return SIDE.inv(P, np.stack([YB(z) - Q - np.maximum(.530 - x, -.12), z], 1))
def w_face(x, z):
    """Side chart w of a point on the nose."""
    x, z = np.atleast_1d(np.asarray(x, float)), np.atleast_1d(np.asarray(z, float)); x, z = np.broadcast_arrays(x, z); P, _ = FACE(np.stack([x, z], 1)); return SIDE.inv(P, np.stack([YA + Q + np.maximum(.50 - x, -.12), z], 1))
def ws_pt(x, z): x, z = np.broadcast_arrays(np.asarray(x, float), np.asarray(z, float)); return np.stack([x, WS(x, z), z], 1)
SCREEN = Screen(ws_pt)

# ---- lines
LEDGE = 0, .008, .014, .020, .028      # heights above the shoulder where a line that crosses the ledge needs a point
A_DIR = unit(V(-.581, 1.0))          # the pillar in side view
A0 = V(.719, .985)                   # rail starts here
RAIL_ROOF = lambda y: _R(np.minimum(y, .60)) - .084
XS = lambda z: .625 - (z - 1.0) * .078   # half width of the windshield
XF = .612                            # seam between fender and nose panel
def rail(ds=.03):
    """Drip rail, base of the A pillar to the top rear corner, in the side chart."""
    b = meet(A0, A_DIR, RAIL_ROOF); r = [(y, float(RAIL_ROOF(y))) for y in np.linspace(b[0] - .09, -1.660, 32)]
    return resample(rpoly([tuple(A0), (*b, .10)] + r, .02, closed=False, arc=8), ds)
def _shift(p, d): return p + V(-A_DIR[1], A_DIR[0]) * d      # d > 0: down and back
def door_loop(ds=.04):
    p = _shift(A0, .025); a = along(p, A_DIR, YD); top = lambda y: float(RAIL_ROOF(y)) - .027; b = meet(p, A_DIR, top)
    return rpoly([(YD, SILL, .012), *[(YD, float(zs(YD)) + q) for q in LEDGE], (*a, .030), (b[0], b[1], .080), (.14, top(.14)), (0, top(0)), (-.20, top(-.20)), (YE + .012, top(YE + .012), .050), (YE + .002, WAIST, .1), *[(YE + .0004, float(zs(YE)) + q) for q in LEDGE[::-1]], (YE, SILL, .045)], ds)
def door_window(ds=.035):
    p = _shift(A0, .025 + .036); q = p + A_DIR * ((WAIST - p[1]) / A_DIR[1]); top = lambda y: float(RAIL_ROOF(y)) - .066; b = meet(p, A_DIR, top)
    return rpoly([(*q, .010), (b[0], b[1], .055), (.10, top(.10)), (-.12, top(-.12)), (YE + .052, top(YE + .05), .035), (YE + .046, WAIST + .008, .018)], ds)
def quarter_window(ds=.03):
    return rpoly([(-.550, 1.615, .065), (-.550, 1.040, .055), (-1.085, 1.040, .055), (-1.085, 1.613, .065)], ds)
XG = Spline([(.25, .575), (.9, .575), (1.1, .572), (1.3, .564), (1.55, .549), (1.73, .535)])     # hatch gap, half width by height
HB = 1.795                           # hatch gap, upper edge, in the hatch chart
def hatch_loop(ds=.04):
    """In the hatch chart (x, b)."""
    s = [(float(XG(z)), z) for z in np.linspace(.54, 1.67, 15)]
    r = [(.575, HZ0, .045)] + s + [(.529, HB, .075)]; l = [(-p[0],) + tuple(p[1:]) for p in r[::-1]]; return rpoly(r + l, ds)
ZF = .7700                           # hood gap across the nose
def hood_line(w): return np.maximum(zs(np.clip(w, .5, 1.54)), ZF)
HOOD_BACK = lambda x: .940 - .112 * (np.minimum(np.abs(x), .67) / .65) ** 2
hood_outline = lambda: lid_outline(HOOD, .515, 1.435, .17, .705, HOOD_BACK, hood_line, 1.555, ZF)
TZ = .560, .800                      # rear lamps, lower and upper edge
def tail_loop(ds=.025, g=0):
    a, b = w_tail(.590 + g, TZ[0])[0, 0], w_tail(.590 + g, TZ[1])[0, 0]; return rpoly([(-1.688 - g, TZ[0] + g, .014 - g), (-1.688 - g, TZ[1] - g, .014 - g), (b, TZ[1] - g, .014 - g), (a, TZ[0] + g, .014 - g)], ds)
FLAP = -1.235, .685                  # front lower corner of the fuel flap
def flap_loop(ds=.03): y, z = FLAP; return rpoly([(y, z, .018), (y, z + .105, .018), (y - .135, z + .105, .018), (y - .135, z, .018)], ds)
def hatch_window(ds=.035): return rpoly([(.500, 1.030, .055), (.474, 1.660, .070), (-.474, 1.660, .070), (-.500, 1.030, .055)], ds)
ZH = 1.728                           # upper edge of the windshield
RTOP = .046                          # corner of the windshield opening
def xs_top(z): return XS(z) - RTOP + np.sqrt(np.maximum(RTOP ** 2 - np.clip(z - (ZH - RTOP), 0, RTOP) ** 2, 0))
def screen_loop(g=0, ds=.03):
    """Windshield opening in (x, z), g inside the line where the body skin ends."""
    x = lambda z: XS(z) - g; zz = np.linspace(1.05, 1.64, 9); tp = [(q, ZH + .003 * (1 - (q / .55) ** 2) - g) for q in np.linspace(.46, -.46, 9)]
    r = [(float(x(1.010)), 1.0100 + g, .035)] + [(float(x(z)), z) for z in zz] + [(float(x(ZH)), ZH - g, RTOP - g)]; l = [(-p[0],) + tuple(p[1:]) for p in r[::-1]]; return rpoly(r + tp + l, ds)
LAMP_AT = LAMPS[0]; LAMP_HX, LAMP_HZ = .100, .076
def lamp_loop(g=0, ds=.025):
    """Opening for the head lamp in the nose panel, right side, (x, z)."""
    (cx, cz), a, b = LAMP_AT, LAMP_HX - g, LAMP_HZ - g; r = .036 - g * .5; return rpoly([(cx - a, cz - b, r), (cx + a, cz - b, r), (cx + a - .006, cz + b, r), (cx - a, cz + b, r)], ds)
GR = .292, .652, .7380               # grille opening: half width, lower and upper edge
def grille_loop(g=0, ds=.04): return rpoly([(-GR[0] + g, GR[1] + g, .014), (GR[0] - g, GR[1] + g, .014), (GR[0] - g - .010, GR[2] - g, .014), (-GR[0] + g + .010, GR[2] - g, .014)], ds)
# sliding door on the right side: round the wheel arch and up, with its rail behind it
SY = -.482, -1.158                   # front and rear edge
def slide_loop(ds=.04):
    k = .073; a = np.linspace(.10, 1.72, 13); t = [(YR + (ARCH_R + k) * math.cos(q), ARCH_Z + (ARCH_R + k) * math.sin(q)) for q in a]; t = [p for p in t if p[0] > SY[1] + .05]; top = lambda y: float(RAIL_ROOF(y)) - .045; led = [float(zs(SY[0])) + q for q in LEDGE]
    return rpoly([(SY[0], SILL, .030), (t[0][0] + .004, SILL, .030), *t, (SY[1], t[-1][1] + .006, .030), *[(SY[1], q) for q in led], (SY[1], top(SY[1]), .050), (-.98, top(-.98)), (-.80, top(-.80)), (-.62, top(-.62)), (SY[0], top(SY[0]), .050), *[(SY[0], q) for q in led[::-1]]], ds)
RAIL_Z = .0125                       # the rail lies in the ledge, this far above the shoulder
def slot_loop(ds=.05): z = lambda y: float(zs(y)) + RAIL_Z; return rpoly([(-1.186, z(-1.186) - .011, .004), (-1.186, z(-1.186) + .011, .004), (-1.640, z(-1.640) + .011, .004), (-1.640, z(-1.640) - .011, .004)], ds)
