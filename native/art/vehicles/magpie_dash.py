"""Cabin of the Magpie: a flat board of wood with round dials in bright rings, a wheel with three drilled spokes and a wooden rim, low tub seats with piping, a carpeted box behind them. An open car: no lining overhead, but a padded roll all the way round the cockpit."""
from common_dash import *
from common_cabin import *
from car import *
from kit import *
import common_cabin as C_
import magpie_inner as MI, magpie_numbers as NU_
from common_dash import stack as C_stack
W = np.linspace; CH, WD, VB, CD, PI, BK = 'chrome', 'wood', 'plastic_dash_top', 'chrome_dull', 'piping', 'steel_black'
def un(m):
    """From this car back to the Pico: the shared stage bends these pieces once more."""
    for q in m.p: q['P'] = RM.back(q['P']); q['N'] = None
    return m
ZC = lambda x: T(np.abs(A(x, float)), SCUT(x))          # rear edge of the scuttle, seen from behind
# ---- the board: x across the car, y up, z toward the seats, zero in the middle of the big dials
YB, ZB, BW = .405, .706, .548                            # where it stands, half its width
BM = xf((0, YB, ZB), unit(V(0, -1, .10)), (1, 0, 0)); LO = -.066
GB = .196, .480, -.050, .032                             # lid of the glovebox: left, right, lower, upper edge
def wooden(m, k=0, s=(1.2, .30), o=(0, 0)):
    """The picture of the veneer covers 1.2 by 0.3 meters."""
    for q in m.p[k:]:
        if q['mat'] == WD: q['UV'] = q['UV'] / V(*s) + V(*o)
    return m
def gb_loop(g=0): a, b, c, d = GB; return rpoly([(a - g, c - g, .012), (b + g, c - g, .012), (b + g, d + g, .012), (a - g, d + g, .012)], .05)
def dash():
    m = MB(); x = np.r_[-BW, W(-BW + .012, BW - .012, 29), BW]; zt = ZC(x); sy = SCUT(x); row = lambda y, z: np.stack([x, 0 * x + y, 0 * x + z], 1)
    pad = [(sy + .022, zt - .016), (sy + .004, zt - .0135), (sy - .003, zt - .006), (sy - .012, zt - .001), (YB + .080, zt + .002), (YB + .030, zt + .001), (YB + .008, zt - .004), (YB - .006, zt - .013), (YB - .011, zt - .025), (YB - .006, zt - .037), (YB + .004, zt - .043), (YB + .024, zt - .044)]
    sheet(m, rows(*[row(*p) for p in pad]), ('from', V(0, YB + .10, .74)), 0, VB, 40)
    zl = ZB + LO; low = [(YB + .012, zl + .006), (YB - .005, zl + .003), (YB - .011, zl - .006), (YB - .010, zl - .017), (YB - .001, zl - .026), (YB + .030, zl - .030), (YB + .140, zl - .026), (YB + .168, zl + .010)]; sheet(m, rows(*[row(*p) for p in low]), ('from', V(0, YB + .09, zl + .010)), 0, VB, 40)
    for s in (-1, 1): i = 0 if s < 0 else -1; g = lambda v: float(np.asarray(v)[i]) if np.ndim(v) else float(v); o = [(g(a), g(b)) for a, b in pad + low]; plate(m, A(o), .002, (), np.array([[0, 0, s, s * (BW - .002)], [1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 0, 1.]]), .0004, VB, True)
    k = len(m.p); xb = W(-BW + .004, BW - .004, 27); top = (ZC(xb) - .0405 - ZB); o = np.vstack([[(BW - .004, LO)], np.stack([xb, top], 1)[::-1], [(-BW + .004, LO)]]); o = ccw(o); plate(m, o, .010, [gb_loop(.0022)], BM @ xf((0, 0, -.010)), .0012, WD, True); wooden(m, k, o=(.5, .5))
    sweep(m, app(BM, np.stack([xb, 0 * xb + LO + .0045, 0 * xb + .0004], 1)), rpoly([(-.0040, -.001), (.0040, -.001), (.0040, .0012, .001), (0, .0030, .003), (-.0040, .0012, .001)], .1, arc=2), BM[:3, 2], mat=CH)
    g = ccw(gb_loop(.0022)); R = [app(BM, np.column_stack([g, 0 * g[:, 0] + z])) for z in (-.006, -.110)]; q = MB(); grid(q, np.stack(R, 1), cu=True, mat=DB); face(q.p[0], ('to', app(BM, [[.34, 0, -.05]])[0])); m.join(q); plate(m, g, .001, (), BM @ xf((0, 0, -.111)), .0001, DB, False)
    # pulls beside the radio, each with a bright collar and its letter
    for i, (u, v) in enumerate(((-.128, .046), (-.128, .003), (-.128, -.040), (.128, .046), (.128, .003), (.128, -.040))): K_ = BM @ xf((u, v, 0)); lathe(m, [(.0098, 0), (.0098, .0022), (.0078, .0036), (.0046, .0036), (.0040, .0120)], 18, K_, CH); lathe(m, [(.0045, .0120), (.0098, .0135), (.0108, .0165), (.0100, .0215), (.0070, .0235), (0, .0240)], 18, K_, DB); lathe(m, [(.0042, .02375), (0, .0246)], 12, K_, 'enamel_white')
    # handle for the passenger
    H_ = [(.215, .060, 0), (.215, .060, .020), (.235, .060, .030), (.335, .060, .032), (.440, .060, .030), (.460, .060, .020), (.460, .060, 0)]; tube(m, app(BM, smooth_path(A(H_), n=25)), .0055, 9, CH); [lathe(m, [(.0110, 0), (.0110, .002), (.0080, .0040), (.0056, .0044)], 16, BM @ xf((u, .060, 0)), CH) for u in (.215, .460)]
    # side walls of the footwells, from the bulkhead to the door post
    for s in (-1, 1):
        f = lambda z: lerp(.588, .597, sstep((z - .20) / .35)); zs_ = W(.200, .768, 8); sheet(m, rows(*[np.stack([s * (f(zs_) + dx), 0 * zs_ + y, np.minimum(zs_, 9)], 1) for y, dx in ((.608, 0), (.560, 0), (.512, 0), (.506, .003), (.503, .010), (.501, .070))]), V(-s, -.05, 0), 0, 'vinyl', 50); lathe(m, [(.0070, 0), (.0062, .0020), (0, .0030)], 12, xf((s * .5965, .540, .60), (-s, 0, 0)), CH)
    return m
RADIO = tuple(app(BM, [(0, -.021, .0025)])[0])
def stack():
    """-> nothing more on the board, the radio in it"""
    m = MB(); rbox(m, app(BM, [(0, -.021, .0008)])[0], (.200, .0030, .064), .001, 1, None, DB); r = C_stack()[1]; T_ = np.eye(4); T_[:3, 3] = V(*RADIO) - V(0, .4385, .640); return m, r.moved(T_)
def glovebox():
    m = MB(); o = ccw(gb_loop()); plate(m, o, .009, (), BM @ xf((0, 0, -.0082)), .0014, WD, True); wooden(m, 0, o=(.5, .5)); xm = (GB[0] + GB[1]) / 2
    q = offset2(o, .014); tray = [app(BM, np.column_stack([q, 0 * q[:, 0] + z])) for z in (-.009, -.030)]; g = MB(); grid(g, np.stack(tray, 1), cu=True, mat=DB); face(g.p[0], ('from', app(BM, [[xm, 0, -.02]])[0])); m.join(g); K_ = BM @ xf((xm, .017, 0)); lathe(m, [(.0135, .0008), (.0130, .0030), (.0080, .0045), (.0070, .0110), (.0105, .0140), (.0110, .0170), (.0080, .0200), (0, .0208)], 22, K_, CH); return m, app(BM, [(xm, GB[2] + .001, -.007)])[0]
# ---- instruments: places on the board, seen from the middle of the driver's side
CLM = BM @ xf((DX, 0, 0)); CL = CLM[:3, 3].copy(); RB, RS = .0500, .0262
BIG = (-.0725, -.004), (.0725, -.004); SMALL = (-DX - .0665, .0465), (-DX, .0465), (-DX + .0665, .0465)          # speed, revs; fuel, clock, temperature
SHEET = .21, .16; ON = (.0525, .1075), (.1575, .1075), (.035, .0275), (.105, .0275), (.175, .0275)          # the picture and where the five faces are in it
NEEDLES = ('needle_speed', 0, (*BIG[0], .0010), 126), ('needle_rpm', 0, (*BIG[1], .0010), 126), ('needle_fuel', 1, (*SMALL[0], .0010), 60), ('needle_temp', 1, (*SMALL[2], .0010), 60)
def needle(l, w=.0026, tail=.012):
    m = MB(); plate(m, A([(-w * .7, -tail), (w * .7, -tail), (w * .42, l * .62), (.0004, l), (-.0004, l), (-w * .42, l * .62)]), .0009, (), None, .0002, 'marking_white', False); lathe(m, [(.0058, 0), (.0056, .0026), (.0042, .0034), (0, .0036)], 16, None, CH); return m
def cluster():
    m = MB(); g = MB(); L_ = {}
    for (x, y), r, (u, v) in zip((*BIG, *SMALL), (RB, RB, RS, RS, RS), ON):
        M = CLM @ xf((x, y, 0)); n = 44 if r > .04 else 30; k = len(m.p); plate(m, circle2((0, 0), r, n), .0004, (), M, .0001, 'face_gauges', False)
        for q in m.p[k:]: q['UV'] = (q['UV'] + V(u, v)) / V(*SHEET)
        lathe(m, [(r + .0052, 0), (r + .0050, .0040), (r + .0032, .0074), (r + .0010, .0082), (r - .0010, .0070), (r - .0012, .0004)], n, M, CH, ang=50); lathe(g, [(r - .0010, .0062), (r * .6, .0071), (0, .0076)], n, M, 'glass_gauges')
    for i, k in enumerate(('oil', 'battery', 'temp', 'brake', 'high_beam', 'indicator')):
        p = ((-1) ** (i + 1) * .0082, .020 - (i // 2) * .024); M = CLM @ xf((*p, 0)); lathe(m, [(.0066, 0), (.0064, .0020), (.0052, .0030), (.0046, .0018)], 16, M, CH); x = MB(); lathe(x, [(.0047, .0012), (.0042, .0030), (.0024, .0042), (0, .0046)], 14, M, 'lamp_' + ('red' if i < 4 else 'blue' if k == 'high_beam' else 'green')); L_[k] = (x, app(CLM, [(*p, 0)])[0])
    return m, L_, g
# ---- steering wheel
def wheel():
    m = MB(); M = WM_; R_ = .186; t = np.arange(64) / 64 * 2 * np.pi; prof = [(.0098 * math.cos(a), .0118 * math.sin(a)) for a in np.arange(10) / 10 * 2 * np.pi]; sweep(m, app(M, np.stack([R_ * np.cos(t), R_ * np.sin(t), 0 * t], 1)), prof, M[:3, 2], True, mat=WD, ang=60); wooden(m, 0, (.6, .15))
    z0, a_ = -.034, math.atan2(.034, R_)
    for a in (0, math.pi, math.pi * 1.5):
        c, s = math.cos(a), math.sin(a); X, Z_ = V(c * math.cos(a_), s * math.cos(a_), math.sin(a_)), V(-c * math.sin(a_), -s * math.sin(a_), math.cos(a_)); Q = np.eye(4); Q[:3, 0], Q[:3, 2], Q[:3, 1], Q[:3, 3] = X, Z_, np.cross(Z_, X), V(0, 0, z0)
        o = rpoly([(.020, -.0190), (.070, -.0150, .05), (.150, -.0125, .05), (.186, -.0185), (.186, .0185), (.150, .0125, .05), (.070, .0150, .05), (.020, .0190)], .03); plate(m, o, .0026, [circle2((q, 0), r, 16) for q, r in ((.076, .0086), (.103, .0072), (.127, .0062), (.147, .0050))], M @ Q @ xf((0, 0, -.0013)), .0006, CD, True)
        for v in (-.009, .009): lathe(m, [(.0032, .0012), (.0028, .0024), (0, .0028)], 10, M @ Q @ xf((.168, v, 0)), 'brass')
    lathe(m, [(.024, -.110), (.026, -.050), (.044, -.040), (.0455, -.030), (.0440, -.0245), (.0405, -.0225)], 36, M, DB, ang=34); lathe(m, [(.0405, -.0225), (.0400, -.0170), (.0370, -.0140), (.0345, -.0150)], 36, M, CH); lathe(m, [(.0345, -.0160), (.0300, -.0115), (.0180, -.0085), (0, -.0078)], 32, M, 'enamel_black'); m.join(own('trim').badge(M @ xf((0, 0, -.0080)), .52)); return m
# ---- seats
def pad(m, M, o, h, thick, us, vs, mt):
    """A stuffed pad with piping in another color along its edge."""
    m.join(soft(M, o, h, thick, us, vs, mt, pipe=0)); r = .022; o = ccw(A(o)); i = offset2(o, r * .9); tube(m, app(M, np.column_stack([i - normals2(i) * r * .9 * .72, h(i) - r * .20])), .0034, 6, PI, closed=True)
RUN_IN = .148                                            # inner runner, from the middle of the seat: beside the tunnel, not in it (magpie_finish puts its bolts there)
def seat():
    """Low tub, passenger side, built round its own middle: cushion and back with six channels, a roll all round, no headrest."""
    m = MB(); C = V(0, -.215, .333); M = xf(C, unit(V(0, -.13, 1)), (1, 0, 0)); w, n = .132, 6; e = W(-w, w, n + 1); us = np.unique(np.round(np.r_[np.concatenate([[q - .009, q - .003, q + .003, q + .009] for q in e]), (e[1:] + e[:-1]) / 2, -.178, -.160, .160, .178], 4)); mt = lambda c: np.where(np.abs(c[:, 0]) < w, 'fabric_seat', 'vinyl')
    roll = lambda x: .024 * sstep((np.abs(x) - w) / .030) * (1 - .45 * sstep((np.abs(x) - .172) / .03)); h = lambda ab: .060 + pleats(ab[:, 0], w, n, .008) + roll(ab[:, 0]) - .026 * sstep((ab[:, 1] - .13) / .12) + .010 * np.cos(ab[:, 1] * 7)
    pad(m, M, rpoly([(-.200, -.235, .05), (.200, -.235, .05), (.203, .245, .07), (-.203, .245, .07)], .035), h, .034, us, np.r_[-.19, -.14, -.09, -.04, .01, .06, .10, .14, .17, .20, .22], mt)
    B = xf(C + V(0, -.222, .045), unit(V(0, .94, .34)), (1, 0, 0)); B[:3, :3] = B[:3, :3] if B[2, 1] > 0 else B[:3, :3] @ np.diag([-1, -1, 1.]); hb = lambda ab: .048 + pleats(ab[:, 0], w, n, .008) * (1 - sstep((ab[:, 1] - .345) / .02)) + roll(ab[:, 0]) * (1 - .7 * sstep((ab[:, 1] - .30) / .10)) + .014 * np.exp(-((ab[:, 1] - .14) / .10) ** 2) + .012 * sstep((ab[:, 1] - .350) / .03) - .006 * (1 - sstep((np.abs(ab[:, 1] - .352) - .003) / .008)) * (np.abs(ab[:, 0]) < w)
    pad(m, B, rpoly([(-.196, 0, .05), (.196, 0, .05), (.206, .25, .2), (.186, .440, .11), (-.186, .440, .11), (-.206, .25, .2)], .035), hb, .036, us, np.r_[.045, .09, .14, .19, .24, .29, .325, .340, .3475, .3565, .365, .385, .41], lambda c: np.where((np.abs(c[:, 0]) < w) & (c[:, 1] < .352), 'fabric_seat', 'vinyl'))
    F_ = C[2] - .333 + .385          # the runners stand where the bolts are
    for s in (-1, 1):
        lathe(m, [(.024, -.004), (.024, .004), (.019, .008), (0, .009)], 20, xf(C + V(s * .203, -.212, .022), (s, 0, 0)), CH); rbox(m, V(s * .196, C[1] - .212, F_ - .052 + .020), (.012, .060, .062), .003, 1, None, 'steel_black')
        q = .205 if s > 0 else RUN_IN; rbox(m, V(s * q, C[1] - .02, F_ - .120), (.040, .50, .016), .003, 1, None, 'steel_black'); rbox(m, V(s * q, C[1] - .02, F_ - .106), (.024, .46, .014), .002, 1, None, 'steel_zinc'); rbox(m, V(s * (q - .015 if s > 0 else q), C[1], F_ - .092), (.026, .42, .018), .003, 1, None, 'steel_black')
    tube(m, [C + V(-RUN_IN, .225, -.040), C + V(-RUN_IN, .262, -.046), C + V(.05, .262, -.046)], .0048, 8, CH, ds=.03); lathe(m, [(.0048, 0), (.0085, .004), (.0095, .012), (.0070, .018), (0, .019)], 14, xf(C + V(.05, .262, -.046), (1, 0, 0)), DB); return m
def small(): m = MB(); rbox(m, (0, 0, .5), (.004, .004, .004), .001, 1, None, DB); return m          # the shared stage asks for pieces this car has not; magpie_stages takes them out again
def bench(): return small(), small()
# ---- lining of the tub
YQ, ZX = -.722, .556                                     # where side and back meet; top of the carpeted box behind the seats
def rim(n=30):
    """The painted edge of the cockpit behind the right door, from the door to the middle: points, and the way into the cockpit."""
    c = cockpit(.02); c = c[c[:, 0] >= -1e-6]; c = resample(c, n=n); d = normals2(c, False); d = d if d[len(d) // 2] @ V(-1, 1) > 0 else -d; return np.column_stack([c, T(c[:, 0], c[:, 1])]), np.column_stack([d, 0 * d[:, 0]])
def lined(top, bot, z0, z1, mat, m, n=9): K_ = [t for t in W(0, 1, n)]; z = lambda t: lerp(z0, z1, t); k = lambda t: sstep((z(t) - .50) / .28); sheet(m, rows(*[np.column_stack([lerp(bot[:, :2], top[:, :2], np.reshape(k(t), (-1, 1))), z(t)]) for t in K_]), ('to', V(0, -.50, .60)), 0, mat, 50)
def pillars():
    """Padded roll round the rear of the cockpit and the panel below it. Right half."""
    m = MB(); P, d = rim(); sweep(m, P + d * .0085 - V(0, 0, .0070), circle2((0, 0), .0120, 10), V(0, 0, 1), mat=VB, ang=60); i = P[:, 1] <= YQ + .012; Q = P[i] + d[i] * .003; b = resample(rpoly([(.602, YQ), (.602, -.800, .05), (.560, -.836, .03), (0, -.836)], .02, closed=False), n=len(Q)); lined(Q, b, ZX - .004 + 0 * Q[:, 0], Q[:, 2] - .010, 'vinyl', m)
    for x in (.12, .36): lathe(m, [(.0070, 0), (.0062, .0020), (0, .0030)], 12, xf((x, float(np.interp(-x, -Q[:, 0], Q[:, 1])) + .0012, .775), (0, 1, 0)), CH)
    return m
def quarter():
    """Between door and carpeted box, right side: lining with a pocket."""
    m = MB(); y = np.r_[W(YE - .006, YQ, 8), YQ - .016]; P, _ = rim(60); q = P[P[:, 1] > YQ - .06]; xt = np.interp(-y, -q[:, 1], q[:, 0]) - .003; zt = np.interp(-y, -q[:, 1], q[:, 2]) - .010; b_ = .0025 * (y < YQ - .001); top, bot = np.column_stack([xt + b_, y]), np.column_stack([.604 + b_, y]); lined(top, bot, 0 * y + .268, zt, 'vinyl', m, 14)
    L, out = MI.door_edge(); k = (L[:, 0] < YE + .001) & (L[:, 1] > SILL + .03); p, n_ = SIDE(L[k]); p = p - n_ * .024; p = p[(p[:, 2] < zt[0] - .002) & (p[:, 2] > .268)]; p = p[np.argsort(p[:, 2])]; skin_ = np.vstack([p[:, [0, 2]], [[x, min(float(T(x, y[0])) - .016, zt[0] + .004)] for x in (p[-1, 0] - .004, .575)]])
    e = np.vstack([[(lerp(.604, xt[0], sstep((z - .50) / .28)), z) for z in W(.268, zt[0], 14)], skin_[::-1]]); plate(m, e, .002, (), np.array([[1, 0, 0, 0], [0, 0, -1, y[0] + .0012], [0, 1, 0, 0], [0, 0, 0, 1.]]), .0004, 'vinyl', True)          # its front edge, seen with the door open
    for y_, z_ in ((-.575, .44), (-.700, .44)): lathe(m, [(.0070, 0), (.0062, .0020), (0, .0030)], 12, xf((.6035, y_, z_), (-1, 0, 0)), CH)
    return un(m)
def box():
    """Carpeted ledge behind the seats, over floor and wheel housings."""
    m = MB(); x = W(-.601, .601, 15); sheet(m, rows(*[np.stack([x, 0 * x + y, 0 * x + z], 1) for y, z in ((-.646, .3640), (-.690, .3650), (-.703, .378), (-.706, .42), (-.708, ZX - .018), (-.711, ZX - .006), (-.720, ZX), (-.76, ZX + .001), (-.800, ZX + .001), (-.842, ZX))]), V(0, .6, 1), 0, CA, 50)
    for s in (-1, 1): sweep(m, [(s * .20, -.707, .36), (s * .20, -.7075, .535)], [(-.012, -.001), (.012, -.001), (.012, .0014), (-.012, .0014)], V(1, 0, 0), mat='webbing')
    return m
MAT = float(RM.z(.352)) + .052          # top of the trunk mat
SPARE = np.array([[0, 0, -1, NU_.WELL[0]], [0, 1, 0, NU_.WELL[1]], [1, 0, 0, MAT + .0800], [0, 0, 0, 1.]])
def clamp():
    """Rod through the middle of the spare wheel, a pressed bar across it and a wing nut."""
    from common_wheels import FACE_X
    m = MB(); x, y = NU_.WELL; z = MAT + .0800 + FACE_X + .003; lathe(m, [(.0055, MAT - .002), (.0055, z + .034), (.0045, z + .036), (0, z + .036)], 12, xf((x, y, 0)), 'steel_zinc'); rbox(m, (0, 0, .004), (.150, .034, .006), .0025, 2, xf((x, y, z), (0, 0, 1), (.8, .6, 0)), BK); lathe(m, [(.017, .007), (.017, .009), (.0100, .011), (.0095, .022), (.0070, .024), (.0055, .024)], 18, xf((x, y, z)), 'steel_zinc')
    for s in (-1, 1): rbox(m, (s * .0175, 0, .0215), (.020, .0035, .015), .0016, 2, xf((x, y, z), (0, 0, 1), (.3, 1, 0)), 'steel_zinc')
    return m
def trunk():
    m = MB(); q_ = float(MI.WALL_R) - .006
    o = rpoly([(q_, -.856, .02), (q_, YR - RA_R - .010, .012), (.545, YR - RA_R - .022, .015), *[(q, float(REAR(q, .38)) + .056, .03 if abs(q) > .4 else 0) for q in (.505, .30, 0, -.30, -.505)], (-.545, YR - RA_R - .022, .015), (-q_, YR - RA_R - .010, .012), (-q_, -.856, .02)], .08); plate(m, o, .008, (), xf((0, 0, float(RM.z(.352)) + .052)), .003, CA); return un(m)
def lining():
    """Mirror on the windshield frame, a lamp under the board. The first two are for cars with a roof."""
    z = 1.092; r, g, l = MB(), MB(), MB(); y0 = float(WS(0, ZT)) - .012; c = V(0, float(WS(0, z)) - .062, z); lathe(r, [(.0130, 0), (.0125, .003), (.0080, .006), (0, .006)], 16, xf((0, y0, ZT - .012), (0, -1, -.3)), CH); tube(r, [V(0, y0, ZT - .012), V(0, y0 - .026, ZT - .022), c + V(0, .016, .004)], .0048, 8, CH, ds=.012)
    M = xf(c, unit(V(-.21, -.97, -.05)), (1, 0, 0)); o = rpoly([(-.098, -.024, .022), (.098, -.024, .022), (.098, .024, .022), (-.098, .024, .022)], .04); plate(r, o, .014, (), M @ xf((0, 0, -.012)), .005, CH); plate(g, offset2(ccw(o), .0040), .0006, (), M @ xf((0, 0, .0020)), .0001, 'mirror', False)
    D = xf(DOME, (0, -.3, -1), (1, 0, 0)); lathe(r, [(.0190, 0), (.0190, .004), (.0165, .006), (.0150, .005)], 22, D, CH); lathe(l, [(.0152, .004), (.0120, .0090), (.0060, .0115), (0, .0120)], 20, D, 'lens_milk'); return small(), small(), r, g, l
DOME = V(.235, YB + .055, ZB + LO - .0285)
def belts():
    """A strap from the lining behind the door to the floor, with its tongue; the buckle beside the tunnel. Right side."""
    m = MB(); pr = [(-.0235, -.0006), (.0235, -.0006), (.0235, .0006), (-.0235, .0006)]; y = -.640; P, _ = rim(60); xq = lambda z: lerp(.604, float(np.interp(-y, -P[:, 1], P[:, 0])) - .003, float(sstep((z - .50) / .28))) - .006
    sweep(m, smooth_path([V(xq(.70), y, .700), V(xq(.60) - .004, y + .002, .60), V(xq(.45) - .006, y + .010, .45), V(.594, y + .020, .285)], n=12), pr, V(1, 0, 0), mat='webbing'); T_ = xf((xq(.70) + .003, y, .712), (-1, 0, 0), (0, 1, 0)); plate(m, rpoly([(-.030, -.018, .006), (.030, -.018, .006), (.022, .024, .010), (-.022, .024, .010)], .1), .004, [rpoly([(-.025, -.012, .002), (.025, -.012, .002), (.025, -.006, .002), (-.025, -.006, .002)], .1)], T_, .001, CH); hexhead(m, T_ @ xf((0, .010, .004)), .017, .006, 'chrome', False)
    k = xf((xq(.52) - .008, y + .006, .52), (-1, 0, 0), (0, 1, 0)); plate(m, rpoly([(-.028, -.012, .005), (.028, -.012, .005), (.028, .014, .006), (-.028, .014, .006)], .1), .005, (), k @ xf((0, 0, -.002)), .0015, CD); plate(m, rpoly([(-.011, -.040, .003), (.011, -.040, .003), (.011, -.010), (-.011, -.010)], .1), .0025, [rpoly([(-.006, -.033, .001), (.006, -.033, .001), (.006, -.027, .001), (-.006, -.027, .001)], .1)], k, .0005, CH); hexhead(m, xf((.606, y + .020, .272), (-1, 0, 0)), .017, .008, 'chrome', True)
    b = V(.112, -.470, .300); sweep(m, smooth_path([b + V(.004, -.060, -.075), b + V(.002, -.030, -.035), b], n=6), [(-.011, -.003), (.011, -.003), (.011, .003), (-.011, .003)], V(1, 0, 0), mat=DB); Bk = xf(b + V(0, .014, .030), unit(V(-.10, .5, .86)), (0, 1, 0)); rbox(m, (0, 0, -.004), (.044, .018, .060), .005, 2, Bk, CD); rbox(m, (0, 0, .027), (.026, .012, .006), .002, 1, Bk, 'cable_red'); return m
# ---- doors
def card():
    """Right door card: plain panel with a piped field, a bright strip, a pull strap; padded roll on top."""
    m = MB(); ch = Func(lambda ab: np.stack([MI.IN(ab[:, 0], ab[:, 1]) - .0050, ab[:, 0], ab[:, 1]], 1), 1); _, N = ch(np.array([[0, .5]])); ch.sign = 1 if N[0][0] < 0 else -1; y0, y1, zb = .452, -.500, .288; yt = W(y1 + .02, y0 - .02, 12); o = np.vstack([rpoly([(y1, float(MI.ZI(y1)) - .006), (y1, zb, .030), (y0, zb, .030), (y0, float(MI.ZI(y0)) - .006)], .05, closed=False), np.stack([yt, MI.ZI(yt) - .004], 1)[::-1]])
    panel(m, ch, o, us=W(y1 + .03, y0 - .03, 18), vs=np.r_[.31, .36, .42, .48, .54, .57, .60, .63, .66, .69, .72], e=edge(gap=0, r=.003, fold=.005), mat='vinyl'); f = ccw(rpoly([(-.440, .335, .030), (.395, .335, .030), (.395, .560, .030), (-.440, .560, .030)], .04)); q = MB(); panel(q, ch.shifted(.0012), f, us=W(-.41, .36, 14), vs=W(.36, .54, 6), e=edge(gap=0, r=.001, fold=.001, seg=1), mat='fabric_seat'); m.join(q); P, N = ch(f, .0014); tube(m, P, .0032, 6, PI, closed=True)
    y = W(y0 - .012, y1 + .012, 13); P, _ = ch(np.stack([y, 0 * y + .598], 1), .0004); sweep(m, P, [(-.0045, 0), (.0045, 0), (.0028, .0026), (-.0028, .0026)], V(-1, 0, 0), mat=CH)
    y = W(y0 + .018, y1 - .012, 16); z = MI.ZI(y); sweep(m, np.stack([MI.IN(y, z) - .0125, y, z + .0045], 1), circle2((0, 0), .0110, 10), V(0, 0, 1), mat=VB, ang=60)
    # strap to pull the door shut
    p = ch(np.array([[-.03, .652], [-.27, .652]]), .001)[0]; mid = (p[0] + p[1]) / 2 + V(-.022, 0, -.006); sweep(m, smooth_path([p[0], lerp(p[0], mid, .55) + V(-.004, 0, 0), mid, lerp(p[1], mid, .55) + V(-.004, 0, 0), p[1]], n=15), [(-.0015, -.0105), (.0015, -.0105), (.0015, .0105), (-.0015, .0105)], V(0, 0, 1), mat='vinyl')
    for v in p: rbox(m, v + V(-.003, 0, 0), (.006, .024, .027), .0022, 2, None, CH)
    P, _ = ch(np.array([[.125, .652]])); H_ = xf(P[0], (-1, 0, 0), (0, 1, 0)); lathe(m, [(.0240, 0), (.0235, .0030), (.0170, .0060), (.0110, .0066)], 26, H_, CH); lv = MB(); lathe(lv, [(.0105, .0050), (.0100, .0150), (.0060, .0175), (0, .0180)], 18, H_, CH); rbox(lv, (-.040, -.003, .0145), (.082, .0125, .0060), .0026, 2, H_, CH, taper=lambda Q_: Q_ * V(1, 1, 1) + np.stack([0 * Q_[:, 0], 0 * Q_[:, 0], .006 * (Q_[:, 0] / .041) ** 2], 1))
    P, _ = ch(np.array([[.290, .625]])); W_ = xf(P[0], (-1, 0, 0), (0, -.35, -1)); wd = MB(); lathe(wd, [(.0220, .0010), (.0215, .0040), (.0130, .0090), (.0110, .0220), (.0080, .0245), (0, .0250)], 20, W_, CH); rbox(wd, (.046, 0, .0190), (.100, .0120, .0055), .0024, 2, W_, CH); lathe(wd, [(.0050, .0210), (.0085, .0250), (.0105, .0360), (.0090, .0430), (0, .0440)], 16, W_ @ xf((.086, 0, 0)), DB)
    y_ = -.455; P = V(float(MI.IN(y_, MI.ZI(y_))) - .0125, y_, float(MI.ZI(y_)) + .013); kn = MB(); lathe(kn, [(.0030, -.010), (.0030, .006), (.0058, .009), (.0064, .015), (.0045, .020), (0, .021)], 12, xf(P), CH); return m, lv, H_, wd, W_, kn, P
