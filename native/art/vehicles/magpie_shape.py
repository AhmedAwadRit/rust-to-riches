"""The Hobday Magpie as a surface: an open tub with rolled fender tops. The belt dips at the door and rises over the rear wheel, the tail ends in a small upturned lip, the head lamps look out of short tunnels.
The painted car is one implicit body without a roof; windshield, raised and folded top stand on it (magpie_top.py).
All lines are for the right side (+X); the left side is mirrored. Sizes and places come from magpie_numbers.py."""
from kit import *
from common_shape import *
from magpie_numbers import *
WAIST, SILL, LOW = .775, .245, .170                             # window line, lower edge of the door, lower edge of the sill
_c = Spline([(-1.90, .797), (-1.80, .790), (-1.70, .7835), (-1.55, .7905), (-1.30, .8170), (-1.05, .8310), (-.80, .8180), (-.55, .7835), (-.28, .7610), (0, .7560), (.28, .7680), (.55, .7840), (.85, .7870), (1.14, .7760), (1.45, .7500), (1.70, .7180), (1.90, .6850)])
crest = lambda y: _c(np.asarray(y, float))                      # top of the fenders and doors
zs = lambda y: crest(y) - .150 + .020 * sstep((-.35 - np.asarray(y, float)) / .5)          # crease along the side, under the rolled edge
_T = Spline([(-1.90, -.104), (-1.75, -.071), (-1.5, -.030), (-1.2, -.004), (-.95, .001), (-.6, -.005), (-.2, -.013), (.2, -.013), (.6, -.007), (1.0, -.005), (1.25, -.014), (1.5, -.036), (1.75, -.076), (1.95, -.128)])
WIDE = lambda y: .738 + _T(y)          # half width at the widest height, without the wheel flares
def _side(y, z, e):
    c = zs(y); t = hinge(z - c, e); q = np.minimum(z, c); k = .012 * sstep((q - (c - .16)) / .16)          # shallow hollow under the crease
    return .738 - .17 * (q - .47) ** 2 + k - .36 * hinge(.285 - z, .010) - .26 * t - .30 * t * t + _T(y)
def S(y, z):
    """Half width of the side, sill to belt."""
    y, z = np.asarray(y, float), np.asarray(z, float); w = _side(y, z, .0045)
    for yc, h in ((YF, .0150), (YR, .0170)):
        d = arch_d(y, z, yc); fade = np.where((y - yc) * np.sign(yc) > 0, sstep((z - .470) / .10), .45 + .55 * sstep((z - .175) / .09)); w = w + h * fade * (1 - sstep((d - .010) / .034)) * np.where(d < .3, 1, 0)
    return w
def smooth_side(y, z):
    """The side without wheel flares: inner panels follow this."""
    return _side(np.asarray(y, float), np.asarray(z, float), .02)
_m = Spline([(-1.90, .795), (-1.80, .7860), (-1.70, .7770), (-1.55, .7820), (-1.30, .7990), (-1.05, .8100), (-.80, .8090), (-.4, .800), (.2, .820), (.55, .8370), (.80, .8350), (1.00, .8260), (1.20, .8100), (1.45, .7780), (1.65, .7390), (1.80, .6960), (1.95, .6400)])
def T(x, y):
    """Height of everything seen from above: hood, scuttle, deck. The middle at x = 0, the fenders at the sides, a soft valley between them."""
    x, y = np.abs(np.asarray(x, float)), np.asarray(y, float); g = np.minimum(x / .575, 1) ** 2.3; v = .0135 * np.exp(-((x - .425) / .085) ** 2) * (sstep((y - .40) / .35) + .6 * sstep((-.95 - y) / .2) * sstep((y + 1.78) / .15))
    rib = .0085 * (1 - sstep((x - .150 - .045 * (y - .75)) / .040)) * sstep((y - .60) / .12) * sstep((1.72 - y) / .30)          # raised middle of the hood
    return lerp(_m(y), crest(y), g) - v + rib - .10 * hinge(x - .60, .02)
H = DECK = T
FRONT = lambda x, z: (lambda u: 1.880 - .072 * u ** 2 - .042 * u ** 4 - .06 * (z - .5) - .42 * hinge(z - .655, .020) - .22 * hinge(.375 - z, .020))(np.abs(np.asarray(x, float)) / .7)
REAR = lambda x, z: (lambda u: -1.800 + .044 * u ** 2 + .046 * u ** 4 + .150 * (.785 - z) + .16 * hinge(.40 - z, .015))(np.abs(np.asarray(x, float)) / .7)
LX, LZ, LR = .515, .5985, .0880       # head lamp: middle, radius of the opening
LY = lambda z: 1.832 - .13 * (np.asarray(z, float) - LZ)          # plane of the lamp
def body(P):
    x, y, z = np.abs(P[:, 0]), P[:, 1], P[:, 2]; r = .062 + .016 * (sstep((y - .5) / .3) + sstep((-.55 - y) / .3))
    f = rmax((x - S(y, z)) * .96, (z - T(x, y)) * .98, r); f = rmax(f, y - FRONT(x, z), .062)
    pod = rmax((np.hypot(x - LX, (z - LZ) * .97) - .1075 - .10 * hinge(1.70 - y, .06)) * .99, y - LY(z), .017); near_ = (y > 1.35) & (x > .30); f = np.where(near_, -rmax(-f, -pod, .046), f)
    return rmax(f, (REAR(x, z) - y) * .98, .024 + .020 * sstep((x - .42) / .18))

# ---- charts
RC = .100; RHO = .110; Q = RHO * math.pi / 2; YA = 1.735; IN = .120          # radius of the roll over the fender, of the corners seen from above, start of the rays inside the skin
YB = lambda z: REAR(.60, np.minimum(z, .74)) + .118
ZR = lambda y: crest(np.clip(y, -1.74, 1.78)) - RC              # where the side starts to roll over
def _side_rays(ab):
    """(w, b): w along the side and round the corners, b the height, then the way over the fender."""
    w, b = ab[:, 0], ab[:, 1]; yb = YB(b); zr = ZR(w); y = np.clip(w, yb, YA); z = np.minimum(b, zr); x0 = S(y, np.clip(z, .3, 1.)) - IN; s = np.maximum(np.maximum(yb - w, w - YA), 0); a = np.minimum(s / RHO, math.pi / 2)
    c = np.clip((b - zr) / RC, 0, math.pi / 2); t = np.maximum(b - zr - RC * math.pi / 2, 0); return np.stack([x0 - np.maximum(s - Q, 0) - t, y, z], 1), np.stack([np.cos(a) * np.cos(c), np.sin(a) * np.where(w < yb, -1, 1) * np.cos(c), np.sin(c)], 1)
SIDE = Chart(body, _side_rays)
HOOD = dome(body, .560, .17, .3, 1.765, .560)
LIDC = dome(body, .560, .17, -1.745, -.60, .580)
def roll(y0, z0, r, d):
    """Nose (d = 1) or tail (d = -1): (x, b), b is the height up to z0, then the way over the edge, then along the top."""
    def rays(ab): x, b = ab[:, 0], ab[:, 1]; a = np.clip((b - z0) / r, 0, math.pi / 2); t = np.maximum(b - z0 - r * math.pi / 2, 0); return np.stack([x, y0 - d * t, np.minimum(b, z0)], 1), np.stack([0 * a, d * np.cos(a), np.sin(a)], 1)
    return Chart(body, rays)
NY, NZ, NR = 1.665, .560, .130; TY, TZ, TR = -1.625, .640, .100
NOSE = roll(NY, NZ, NR, 1); TAILC = roll(TY, TZ, TR, -1)
nose_b = lambda y: NZ + NR * math.pi / 2 + (NY - np.asarray(y, float)); tail_b = lambda y: TZ + TR * math.pi / 2 + (np.asarray(y, float) - TY)          # b of a place on top
def to_nose(P): P = A(P, float); return NOSE.inv(P, np.stack([P[:, 0], np.where(P[:, 1] < NY, nose_b(P[:, 1]), np.where(P[:, 2] > NZ + .03, NZ + .10, P[:, 2]))], 1))
def to_tail(P): P = A(P, float); return TAILC.inv(P, np.stack([P[:, 0], np.where(P[:, 1] > TY, tail_b(P[:, 1]), np.where(P[:, 2] > TZ + .03, TZ + .09, P[:, 2]))], 1))
FACE = flat_chart(body, 1.60, 1); TAIL = flat_chart(body, -1.60, -1)
# ---- windshield
def WS(x, z): return .628 - .098 * (np.asarray(x) / .6) ** 2 - .860 * (np.asarray(z) - .80) + .06 * (np.asarray(z) - .80) ** 2
XS = lambda z: .612 - (np.asarray(z) - .80) * .135              # half width of the glass
ZT = 1.142                                                      # upper edge of the glass at the sides
def ws_pt(x, z): x, z = np.broadcast_arrays(np.asarray(x, float), np.asarray(z, float)); return np.stack([x, WS(x, z), z], 1)
SCREEN = Screen(ws_pt)
def screen_loop(g=0, ds=.03):
    """Edge of the windshield glass in (x, z), g inside."""
    zb = lambda x: T(x, WS(x, .82)) - .004; x0 = XS(.80) - g; b = [(x, float(zb(x)) + g) for x in np.linspace(-x0 + .03, x0 - .03, 11)]
    r = [(float(XS(z)) - g, z) for z in np.linspace(.86, ZT - .06, 7)]; tp = [(q, ZT + .012 * (1 - (q / .56) ** 2) - g) for q in np.linspace(.50, -.50, 9)]
    return rpoly(b + [(x0, float(zb(x0)) + g, .018)] + r + [(float(XS(ZT)) - g, ZT - g, .034)] + tp + [(-float(XS(ZT)) + g, ZT - g, .034)] + [(-p[0], p[1]) for p in r[::-1]] + [(-x0, float(zb(x0)) + g, .018)], ds)
A_DIR = unit(V(WS(XS(ZT), ZT) - WS(XS(.80), .80), ZT - .80))    # the post in side view
A0 = V(float(WS(XS(.80), .80)), .80)
RAIL_ROOF = lambda y: 1.150 - .10 * np.maximum(-.45 - np.asarray(y, float), 0)          # only for shared pieces that ask how high the car is
def _shift(p, d): return p + V(-A_DIR[1], A_DIR[0]) * d

# ---- lines two panels share
K_ = RC * math.radians(52)            # seam between side and top: this far over the roll
SA, SB = math.radians(38), math.radians(56)          # and this far round the corners, front and rear
seam_b = lambda w: ZR(w) + K_
WN = YA + RHO * SA                    # w of the seam between side and nose
def w_rear(b): return YB(b) - RHO * SB
ZN, ZE = .300, .335                    # lower edge of the nose and of the tail; both rise from the wheel to the end of the car
def seam_front(ds=.030, zl=ZN):
    """From the door gap along the fender, round the corner and down the nose, in the side chart."""
    w = np.linspace(YD, WN - .055, 40); top = float(seam_b(WN)); return resample(rpoly([(q, float(seam_b(q))) for q in w] + [(WN, top - .004, .050), (WN, zl)], .02, closed=False, arc=9), ds)
def seam_rear(ds=.030, zl=ZE):
    """From the door gap along the rear fender, round the corner and down the tail, in the side chart."""
    w0 = float(w_rear(.74)); w = np.linspace(YE, w0 + .055, 44); top = float(seam_b(w0)); return resample(rpoly([(q, float(seam_b(q))) for q in w] + [(w0, top - .002, .050)] + [(float(w_rear(z)), z) for z in np.linspace(.66, zl, 7)], .02, closed=False, arc=9), ds)
SLOT = lambda y: ZR(y) + RC * math.radians(86)                     # upper, inner edge of the door skin, at the glass slot
def over(y, n=15):
    """Points of the door gap where it goes over the rolled edge, close together, up to the glass slot."""
    return [(y, z) for z in np.linspace(float(ZR(y)) - .02, float(SLOT(y)), n)[:-1]]
def door_loop(ds=.035):
    """The door gap in the side chart: over the rolled edge to the glass slot."""
    y = np.linspace(YD, YE, 26); return rpoly([(YE, SILL, .012), (YD, SILL, .016), (YD, .40), (YD, .55)] + over(YD) + [(YD, float(SLOT(YD)))] + [(q, float(SLOT(q))) for q in y[1:-1]] + [(YE, float(SLOT(YE)))] + over(YE)[::-1] + [(YE, .55), (YE, .40)], ds)
HOOD_BACK = lambda x: .752 - .036 * (np.minimum(np.abs(np.asarray(x, float)), .46) / .45) ** 2
_h = Spline([(.60, .503), (.80, .497), (1.10, .482), (1.40, .456), (1.70, .418), (1.80, .404)])
HX = lambda y: _h(np.asarray(y, float))          # the hood is wider at the scuttle
def hood_outline(ds=.032):
    """Hood gap seen from above (x, y): inside the fenders, its front edge behind the nose."""
    f = [(x, 1.738 - .032 * (x / .40) ** 2) for x in np.linspace(.365, -.365, 11)]; b = [(x, float(HOOD_BACK(x))) for x in np.linspace(-.452, .452, 15)]; s = [(float(HX(y)), y) for y in np.linspace(.84, 1.61, 9)]
    return rpoly(b + [(float(HX(.715)), .7165, .034)] + s + [(float(HX(1.705)), 1.7065, .055)] + f + [(-float(HX(1.705)), 1.7065, .055)] + [(-a, c) for a, c in s[::-1]] + [(-float(HX(.715)), .7165, .034)], ds)
LID_FRONT = lambda x: -1.072 + .010 * (np.minimum(np.abs(np.asarray(x, float)), .5) / .47) ** 2
LID_REAR = -1.690
def lid_loop(ds=.032):
    """Trunk lid gap seen from above (x, y)."""
    X = lambda y: np.interp(y, [LID_REAR, -1.07], [.440, .474]); f = [(x, float(LID_FRONT(x))) for x in np.linspace(.40, -.40, 11)]; b = [(x, LID_REAR + .016 * (x / .44) ** 2) for x in np.linspace(-.38, .38, 11)]; s = [(float(X(y)), y) for y in np.linspace(-1.60, -1.16, 6)]
    return rpoly(b + [(.440, LID_REAR + .016, .060)] + s + [(.474, -1.062, .055)] + f + [(-.474, -1.062, .055)] + [(-a, c) for a, c in s[::-1]] + [(-.440, LID_REAR + .016, .060)], ds)
CKX, CKY = .560, -.815                # cockpit: half width behind the doors, rear edge in the middle
def cockpit(ds=.030):
    """Painted edge of the cockpit behind the doors, right end to left end, seen from above."""
    q = lambda s: [(s * CKX, YE), (s * (CKX - .002), -.62)]; return rpoly(q(1) + [(CKX - .02, CKY + .010, .125), (0, CKY)] + [(-CKX + .02, CKY + .010, .125)] + q(-1)[::-1], ds, closed=False)
SCUT = lambda x: .578 - .073 * (np.abs(np.asarray(x, float)) / .6) ** 2          # rear edge of the scuttle, under the dashboard
def mouth(g=0, ds=.022):
    """Opening of the grille, (x, z): wide, its lower edge straighter."""
    t = np.arange(72) / 72 * 2 * np.pi; c, s = np.cos(t), np.sin(t); k = 2 / 2.7; P = np.stack([(.318 - g) * np.sign(c) * np.abs(c) ** k, .5300 + (.0640 - g) * np.sign(s) * np.abs(s) ** k + .010 * np.cos(t) ** 2], 1); return resample(np.vstack([P, P[:1]]), ds)[:-1]
lamp_ring = lambda r=LR, n=40: circle2((LX, LZ), r, n)
def flap_loop(ds=.03): return circle2((FUEL[0], FUEL[1]), .040, 24)
