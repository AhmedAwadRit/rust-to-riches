"""The Kasai Sprint GT as a surface: one implicit body, the charts panels are drawn on, and every line two panels share.
A flat wedge with a small glasshouse: low nose, one straight crease from lamp to lamp, a rear window that runs down to a lip in one line.
All lines are for the right side (+X); the left side is mirrored. Sizes and places come from sprint_numbers.py."""
from kit import *
from common_shape import *
from sprint_numbers import *
WAIST, SILL, LOW = .862, .250, .172                             # window line, lower edge of the door, lower edge of the sill
_zs = Spline([(1.98, .6400), (1.7, .6700), (1.26, .7110), (.6, .7600), (0, .7950), (-.6, .8210), (-1.2, .8350), (-1.95, .8400)])
zs = lambda y: _zs(np.asarray(y, float))                        # shoulder crease; the hood is cut along it
_T = Spline([(-1.95, -.052), (-1.6, -.028), (-1.15, -.010), (-.5, 0), (.3, -.001), (.8, -.007), (1.2, -.017), (1.55, -.034), (2.0, -.078)])
WIDE = lambda y: .800 + _T(y)          # half width at the widest height, without the wheel flares
def _side(y, z, e):
    t = hinge(z - zs(y), e); q = np.minimum(z, zs(y)); return .800 - .200 * (q - .50) ** 2 - .34 * hinge(.280 - z, .010) - .430 * t - .100 * t * t + _T(y) + .0055 * sstep((z - zs(y) + .052) / .046) * sstep((zs(y) + .030 - z) / .030)
def S(y, z):
    """Half width of the side, sill to roof."""
    y, z = np.asarray(y, float), np.asarray(z, float); w = _side(y, z, .0030)
    for yc, h in ((YF, .0190), (YR, .0200)):
        d = arch_d(y, z, yc); fade = np.where((y - yc) * np.sign(yc) > 0, sstep((z - .480) / .10), 1.); w = w + h * fade * (1 - sstep((d - .030) / .022)) * np.where(d < .3, 1, 0)
    return w
def smooth_side(y, z):
    """The side without wheel flares: inner panels follow this."""
    return _side(np.asarray(y, float), np.asarray(z, float), .02)
_H = Spline([(.5, .884), (.80, .8450), (1.05, .8210), (1.30, .7930), (1.55, .7590), (1.78, .7180), (1.97, .6760)])
_k = Spline([(.6, .55), (1.2, .60), (1.9, .36)])
def H(x, y):
    """Hood height: flat, with a raised middle that has straight edges."""
    x, y = np.asarray(x, float), np.maximum(np.asarray(y, float), .55); u = np.abs(x) / .6; return _H(y) - _k(y) * (.020 * u ** 2 + .012 * u ** 4) + .0110 * (1 - sstep((np.abs(x) - .235 - .060 * (y - .8)) / .024)) * sstep((1.80 - y) / .22)
_R = Spline([(.50, 1.196), (.30, 1.2300), (.05, 1.2560), (-.20, 1.2675), (-.45, 1.2660), (-.62, 1.2590), (-1.0, 1.236), (-2.0, 1.150)])
_G = Spline([(-.30, 1.366), (-.62, 1.2620), (-1.0, 1.1360), (-1.35, 1.0270), (-1.58, .9660), (-1.70, .9450), (-1.79, .9440), (-1.90, .9560)])            # rear window, deck and lip
def ROOF(x, y):
    x, y = np.asarray(x, float), np.asarray(y, float); u = np.abs(x) / .55; a = _R(np.minimum(y, .50)); b = _G(np.minimum(y, 0.)); return -rmax(-a, -b, .012) - .022 * u ** 2 - .009 * u ** 4
def WS(x, z): return .812 - 1.660 * (z - WAIST) + .12 * (z - WAIST) ** 2 - .085 * (np.asarray(x) / .6) ** 2          # windshield y
def FRONT(x, z): u = np.abs(x) / .7; return 1.965 - .052 * u ** 2 - .052 * u ** 4 - .16 * (z - .55) - .28 * hinge(z - .640, .008)
def REAR(x, z): u = np.abs(x) / .7; return -1.835 + .034 * u ** 2 + .034 * u ** 4 - .085 * (z - .5)
def body(P):
    x, y, z = np.abs(P[:, 0]), P[:, 1], P[:, 2]; r = .026 + .004 * sstep((y - .2) / .2) + .008 * sstep((y - .52) / .34)
    side = (x - S(y, z)) * .93; top = np.minimum(rmax((z - ROOF(x, y)) * .97, (y - WS(x, z)) * .52, .024), (z - H(x, y)) * .985)
    f = rmax(side, top, r); f = rmax(f, y - FRONT(x, z), .046); return rmax(f, (REAR(x, z) - y) * .99, .030)

# ---- charts
RHO = .165; Q = RHO * math.pi / 2; YA = 1.735
YB = lambda z: REAR(.62, z) + .172                              # where the side starts to turn into the tail
SIDE = side_chart(body, S, YB, YA, RHO)
HOOD = dome(body, .565, .17, .3, 1.775, .585)
ROOFC = dome(body, .400, .15, -.60, .06, 1.110, .20)
FACE = flat_chart(body, 1.45, 1)
TAIL = flat_chart(body, -1.45, -1)
# Hatch, seen from outside: b is the height up the tail face, then the way round the lip, then up along the rear window. x folds down over the sides.
HC, HR, HA, HP = V(-1.710, .8420), .150, math.radians(16.6), (.52, .15)        # turning point, radius of the turn, slope of the window, where the sides fold
HB1 = HC[1] + HR * (math.pi / 2 - HA)
def _hatch_rays(ab):
    x, b = ab[:, 0], ab[:, 1]; a = np.clip((b - HC[1]) / HR, 0, math.pi / 2 - HA); t = np.maximum(b - HB1, 0); k = np.clip((np.abs(x) - HP[0]) / HP[1], 0, math.pi / 2) * np.sign(x)
    return np.stack([np.clip(x, -HP[0], HP[0]), HC[0] + t * math.cos(HA), np.minimum(b, HC[1]) + t * math.sin(HA)], 1), np.stack([np.sin(k), -np.cos(a) * np.cos(k), np.sin(a) * np.cos(k)], 1)
HATCH = Chart(body, _hatch_rays)
def b_of(y): return HB1 + (y - HC[0]) / math.cos(HA)            # about where y lies on the slope, in b
def w_tail(x, z):
    """Side chart w of a point on the tail."""
    x, z = np.atleast_1d(np.asarray(x, float)), np.atleast_1d(np.asarray(z, float)); x, z = np.broadcast_arrays(x, z); P, _ = TAIL(np.stack([x, z], 1)); return SIDE.inv(P, np.stack([YB(z) - Q - np.maximum(.600 - x, -.12), z], 1))
def w_face(x, z):
    """Side chart w of a point on the nose."""
    x, z = np.atleast_1d(np.asarray(x, float)), np.atleast_1d(np.asarray(z, float)); x, z = np.broadcast_arrays(x, z); P, _ = FACE(np.stack([x, z], 1)); return SIDE.inv(P, np.stack([YA + Q + np.maximum(.55 - x, -.12), z], 1))
def ws_pt(x, z): x, z = np.broadcast_arrays(np.asarray(x, float), np.asarray(z, float)); return np.stack([x, WS(x, z), z], 1)
SCREEN = Screen(ws_pt)

# ---- lines
A_DIR = unit(V(-.576, .352))         # the pillar in side view
A0 = V(.735, .8500)                  # rail starts here
RAIL_ROOF = lambda y: ROOF(.52, y) - .036      # drip rail over the doors and down the edge of the rear window
XS = lambda z: .690 - (z - .86) * .430     # half width of the windshield
XF = .628                            # seam between fender and nose panel
YT = -1.795                          # here the line of the rail turns round the corner of the tail
XT = .600                            # hatch gap: lower corner, half width on the tail face
XI = .315                            # seam between the corner of the tail and its middle panel, under the garnish
def rail(ds=.03):
    """Drip rail, base of the A pillar, over the door and down beside the rear window to the lip, in the side chart."""
    b = meet(A0, A_DIR, RAIL_ROOF); r = [(y, float(RAIL_ROOF(y))) for y in np.linspace(b[0] - .09, YT, 46)]
    return resample(rpoly([tuple(A0), (*b, .08)] + r, .02, closed=False, arc=8), ds)
def _shift(p, d): return p + V(-A_DIR[1], A_DIR[0]) * d      # d > 0: down and back
def door_loop(ds=.04):
    p = _shift(A0, .025); a = along(p, A_DIR, YD); top = lambda y: float(RAIL_ROOF(y)) - .027; b = meet(p, A_DIR, top)
    return rpoly([(YD, SILL, .012), (YD, float(zs(YD))), (*a, .030), (b[0], b[1], .060), (.02, top(.02)), (-.12, top(-.12)), (-.30, top(-.30)), (YE + .026, top(YE + .026), .040), (YE + .006, WAIST, .2), (YE, SILL, .045)], ds)
def door_window(ds=.035):
    p = _shift(A0, .025 + .036); q = p + A_DIR * ((WAIST - p[1]) / A_DIR[1]); top = lambda y: float(RAIL_ROOF(y)) - .062; b = meet(p, A_DIR, top)
    return rpoly([(*q, .010), (b[0], b[1], .040), (-.10, top(-.10)), (-.28, top(-.28)), (YE + .066, top(YE + .066), .028), (YE + .046, WAIST + .009, .018)], ds)
def quarter_window(ds=.03):
    t = lambda y: float(RAIL_ROOF(y)) - .056
    return rpoly([(-.636, t(-.636), .026), (-.668, .892, .018), (-1.090, .912, .028), (-.905, t(-.905), .050), (-.77, t(-.77))], ds)
# hatch gap in the hatch chart: beside the window, round the lip, under it
YH = -.668                           # upper edge
def hatch_loop(ds=.04):
    """In the hatch chart (x, b)."""
    bt = b_of(YH) - .012; xg = lambda b: float(np.interp(b, [HZ0, HB1, bt], [XT, .628, .482])); s = [(xg(b), b) for b in np.r_[np.linspace(HZ0 + .05, HB1 + .02, 7), np.linspace(HB1 + .06, bt - .09, 12)]]
    r = [(XT, HZ0, .030)] + s + [(.482, bt, .060)]; l = [(-p[0],) + tuple(p[1:]) for p in r[::-1]]; return rpoly(r + l, ds)
def hatch_window(ds=.035):
    b0, b1 = b_of(-1.545), b_of(-.735); return rpoly([(.560, b0, .055), (.448, b1, .045), (-.448, b1, .045), (-.560, b0, .055)], ds)
ZF = .6480                           # hood gap across the nose
def hood_line(w): return np.maximum(zs(np.clip(w, .5, 1.93)), ZF)
HOOD_BACK = lambda x: .834 - .072 * (np.minimum(np.abs(x), .72) / .7) ** 2
hood_outline = lambda: lid_outline(HOOD, .565, 1.775, .17, .715, HOOD_BACK, hood_line, 1.905, ZF)
TZ = .560, .700                      # rear lamps, lower and upper edge
XL = .345                            # inner end of the rear lamps
def tail_loop(ds=.025, g=0):
    a, b = w_tail(XL + g, TZ[0])[0, 0], w_tail(XL + g, TZ[1])[0, 0]; return rpoly([(-1.700 - g, TZ[0] + g, .012 - g), (-1.690 - g, TZ[1] - g, .012 - g), (b, TZ[1] - g, .012 - g), (a, TZ[0] + g, .012 - g)], ds)
FLAP = -1.400, .690                  # front lower corner of the fuel flap
def flap_loop(ds=.03): y, z = FLAP; return rpoly([(y, z, .014), (y, z + .108, .014), (y - .138, z + .108, .014), (y - .138, z, .014)], ds)
ZH = 1.2175                          # upper edge of the windshield
RTOP = .040                          # corner of the windshield opening
def xs_top(z): return XS(z) - RTOP + np.sqrt(np.maximum(RTOP ** 2 - np.clip(z - (ZH - RTOP), 0, RTOP) ** 2, 0))
ZW = .8720                           # lower edge
def screen_loop(g=0, ds=.03):
    """Windshield opening in (x, z), g inside the line where the body skin ends."""
    x = lambda z: XS(z) - g; zz = np.linspace(ZW + .04, 1.16, 7); tp = [(q, ZH + .012 * (1 - (q / .53) ** 2) - g) for q in np.linspace(.44, -.44, 9)]
    r = [(float(x(ZW)), ZW + g, .028)] + [(float(x(z)), z) for z in zz] + [(float(x(ZH)), ZH - g, RTOP - g)]; l = [(-p[0],) + tuple(p[1:]) for p in r[::-1]]; return rpoly(r + tp + l, ds)
LAMP_AT = (.468, .588); LAMP_HX, LAMP_HZ = .128, .042
def lamp_loop(g=0, ds=.025):
    """Opening for the head lamp in the nose panel, right side, (x, z)."""
    (cx, cz), a, b = LAMP_AT, LAMP_HX - g, LAMP_HZ - g; r = .014 - g * .4; return rpoly([(cx - a, cz - b, r), (cx + a, cz - b, r), (cx + a, cz + b, r), (cx - a, cz + b, r)], ds)
GR = .312, .5560, .6200              # grille opening: half width, lower and upper edge
def grille_loop(g=0, ds=.04): return rpoly([(-GR[0] + g, GR[1] + g, .008), (GR[0] - g, GR[1] + g, .008), (GR[0] - g, GR[2] - g, .008), (-GR[0] + g, GR[2] - g, .008)], ds)
