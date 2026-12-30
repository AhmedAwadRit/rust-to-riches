"""Chassis of the Cuneo: wishbones and coil-overs at all four wheels, V8 lengthwise behind the seats with the gearbox behind it, silencer across the tail, tank ahead of the right rear wheel, water pipes to a radiator in the nose."""
from common_rear import *
import common_wheels as WH
from cuneo_numbers import *
from kit import *
E = V(*ENGINE_AT)                    # middle of the crank; the engine shop's (x, y, z) is here (x, -z, y)
AL = 'alloy_wheel'
FLANGE = E + V(.130, -.470, -.040)   # where a driveshaft leaves the gearbox
EXH = E + V(.260, -.010, -.010), E + V(-.260, .010, -.010)                # exhaust, right and left bank, pointing down
MOUNTS = E + V(.190, 0, -.010)       # rubber mounts on both sides
TAILM = E + V(0, -.700, -.120)       # mount under the end of the gearbox
WTOP, WLOW = E + V(0, .290, .340), E + V(-.110, .330, .070)               # water: hot out, pointing forward; cold in, pointing left and down
BRK = 1.18                           # discs and calipers against the Pico's
BJ, P1, P2 = CF + V(-.026, 0, -.108), V(.402, 1.262, .192), V(.402, 1.038, .192)      # front, lower arm: ball joint, body pivots
BU, U1, U2 = CF + V(-.090, -.006, .150), V(.440, 1.235, .452), V(.440, 1.062, .452)   # upper arm
COIL_F = V(.555, 1.150, .226), V(.488, 1.140, .612)                                   # coil-over: lower and upper eye
BJR, R1, R2 = CR + V(-.026, 0, -.108), V(.472, -1.240, .200), V(.472, -1.510, .200)
BUR, V1, V2 = CR + V(-.090, .004, .142), V(.478, -1.262, .452), V(.478, -1.440, .452)
COIL_R = V(.590, -1.486, .232), V(.520, -1.500, .668)
TIE_ = CF + V(-.062, -.128, .010); RACK_ = V(0, .968, .286); RX = .94                 # tie rod end, rack, its width against the Pico's
RAIL = [(.402, 1.800, .300), (.402, 1.50, .262), (.402, 1.27, .222), (.402, 1.02, .222), (.402, .80, .150), (.402, .62, .116), (.402, .10, .115), (.402, -.34, .116), (.410, -.50, .165), (.428, -.66, .232), (.430, -.85, .240), (.430, -1.60, .246), (.430, -1.880, .262)]
SIL = V(0, -1.868, .312)             # silencer, across the car
TANK = V(.588, -.735, .420), (.128, .205, .150); TANK_B = V(.754, 0, .2960)       # its bolts, y from the middle of the tank
FILL = V(.735, -1.052, .850)         # under the flap
PIPE = {1: V(.386, -.560, .470), -1: V(-.380, -.505, .300)}          # upper ends of the water pipes, right hot, left cold
def k_(p, s): return A(p) * V(s, 1, 1)
def rim15():
    """Cast wheel, 15 inches: a flat face with fifteen small slots near its edge and a deep polished lip. In the Pico's size, brought to this car's afterwards."""
    m = MB()
    o = [(.1375, .0165), (.1395, .0330), (.1430, .0362), (.1470, .0330), (.1492, .0200), (.1530, .0195), (.1565, .0360), (.1600, .0520), (.1660, .0590), (.1735, .0602), (.1738, .0630), (.1690, .0642), (.1595, .0590), (.1530, .0400), (.1500, .0110), (.1375, .0100), (.1375, -.004), (.1485, -.015), (.1502, -.050), (.1600, -.0590), (.1715, -.0637), (.1738, -.0610), (.1690, -.0575), (.1585, -.0520), (.1560, -.012), (.1405, -.002)]
    solid(m, o, 40, wm((0, 0, 0)), AL, 40)
    h = Spline([(.028, .0405), (.058, .0405), (.0635, .0425), (.0690, .0485), (.0760, .0505), (.0900, .0508), (.1050, .0500), (.1200, .0478), (.1320, .0420), (.1376, .0340)]); Rm = .10; L = 2 * np.pi * Rm; n = 15
    for s, off in ((1, 0), (-1, -.0100)):
        fn = lambda ab, off=off: np.stack([h(ab[:, 1]) + off * sstep((ab[:, 1] - .064) / .010) - .0036 * (off < 0), ab[:, 1] * np.cos(ab[:, 0] / Rm), ab[:, 1] * np.sin(ab[:, 0] / Rm)], 1); ch = Func(fn, 1); _, N = ch(np.array([[.1, .05]])); ch.sign = s if N[0][0] > 0 else -s
        k = 30; u = np.linspace(0, L, k + 1); vs = [.036, .058, .0635, .069, .076, .103, .1335] if s > 0 else [.066, .078]; sm = np.r_[.0290, vs, .1376]; outer = [(np.stack([u, u * 0 + .0290], 1), BUTT), (np.stack([0 * sm + L, sm], 1), BUTT), (np.stack([u[::-1], u * 0 + .1376], 1), BUTT), (np.stack([0 * sm, sm[::-1]], 1), BUTT)]; hs = []
        for i in range(n):
            a = (i + .5) * L / n; P = [(a + (r - .117) * .62 + sg * .0044 * Rm / r, r) for r, sg in ((.1075, -1), (.1075, 1), (.1265, 1), (.1265, -1))]; hs.append((rpoly([(*p, .0036) for p in P], .03, arc=2), edge(gap=0, r=.0018, fold=.0090 if s > 0 else 0, seg=1 if s > 0 else 0)))
        g = MB(); panel(g, ch, outer, hs, us=u[1:-1:1 if s > 0 else 5], vs=vs, cell=.022, mat=AL, clear=.2); m.join(g)
    for i in range(4): a = i * np.pi / 2 + np.pi / 4; lathe(m, [(.0135, .0004), (.0125, .0012), (.0085, .0000)], 14, wm((0, .049 * np.cos(a), .049 * np.sin(a)), .0405), AL, ang=20)
    a = -1.15; tube(m, [(.036, .1445 * np.cos(a), .1445 * np.sin(a)), (.052, .142 * np.cos(a), .142 * np.sin(a)), (.066, .139 * np.cos(a), .139 * np.sin(a))], [.0052, .0042, .0034], 8, 'rubber'); return m
def cap15():
    """Low black cap with the shield of the make."""
    from cuneo_trim import badge
    m = MB(); lathe(m, [(.0300, .0405), (.0305, .0440), (.0290, .0485), (.0255, .0500), (.0245, .0495), (0, .0495)], 24, wm((0, 0, 0)), 'plastic_black', ang=30); fixout(m, V(1, 0, 0)); return m.join(badge(xf((.0493, 0, 0), (1, 0, 0), (0, 1, 0)), .62))
def wide(m):
    """to_size for the rear wheels, which are wider."""
    w = WH.TIRE_W; WH.TIRE_W = TIRE_WR
    try: return to_size(m)
    finally: WH.TIRE_W = w
def big(m): return m.moved(np.diag([BRK, BRK, BRK, 1.])).moved(xf((FACE_X * (1 - BRK), 0, 0)))
def coilover(lo, hi, r=.0450):
    """-> damper, spring, matrix, length. Eyes along the car at both ends, the spring round the damper."""
    m = MB(); d = hi - lo; L = np.linalg.norm(d); M = xf(lo, d, (0, 1, 0)); q = 'steel_black'
    for p in (lo, hi): bush(m, xf(p, (0, 1, 0)), .0135, .034)
    lathe(m, [(0, .012), (.017, .012), (.0215, .018), (.0215, L * .60), (.0200, L * .60 + .004), (.0090, L * .60 + .006)], 18, M, 'enamel_orange'); lathe(m, [(.0060, L * .60), (.0060, L - .014)], 10, M, 'chrome'); a, b = L * .27, L - .040
    lathe(m, [(.0215, a - .016), (.0265, a - .015), (.0265, a - .006), (.0225, a - .005), (.0470, a - .005), (.0500, a - .002), (.0500, a + .004), (.0480, a + .004), (.0465, a), (.0215, a)], 22, M, 'alloy_dull', ang=30); lathe(m, [(.0110, b - .040), (.0170, b - .036), (.0190, b - .010), (.0110, b - .002)], 12, M, 'rubber')
    lathe(m, [(.0465, b), (.0480, b - .004), (.0500, b - .004), (.0500, b + .002), (.0440, b + .007), (.0160, b + .012), (.0100, b + .024)], 22, M, q, ang=30); lathe(m, [(.0110, b), (.0465, b)][::-1], 22, M, q); face(m.p[-1], -unit(d)); return m, coil(M, r, a + .0062, b - .0062, max(4.5, (b - a) / .040), .0062, 'spring', seg=12), M, L
def wish(bj, p1, p2, r=.0125):
    """Upper wishbone: two tubes to a ball joint."""
    m = MB(); e = bj + V(-.034, 0, 0)
    for p in (p1, p2): tube(m, smooth_path([p, lerp(p, e, .5) + V(0, 0, .002), e], n=6), r, 10, BK); bush(m, xf(p, (0, 1, 0)), .0150, .038)
    rbox(m, bj + V(-.022, 0, 0), (.040, .034, .016), .005, 2, None, 'cast_iron'); lathe(m, [(0, -.013), (.0150, -.013), (.0175, -.008), (.0175, .008), (.0130, .012), (0, .012)], 16, xf(bj), 'cast_iron'); lathe(m, [(.0165, -.008), (.0150, -.016), (.0095, -.021)], 14, xf(bj), 'rubber'); return m
def seat_ear(m, p):
    """Ears on a lower arm that take the lower eye of the coil-over."""
    for s in (-1, 1): rbox(m, p + V(0, s * .0215, -.012), (.046, .005, .048), .002, 1, None, BK)
def arm_f(): m = arm_front(BJ, P1, P2); seat_ear(m, COIL_F[0]); return m.join(wish(BU, U1, U2))
def arm_r(): m = arm_front(BJR, R1, R2); seat_ear(m, COIL_R[0]); return m.join(wish(BUR, V1, V2))
def upright_f():
    """The Pico's upright, its upper arm bent to the upper ball joint."""
    m = hub_front(); lathe(m, [(.0130, -.014), (.0150, -.010), (.0150, .008), (.0100, .012), (0, .012)], 14, xf(BU - CF + V(0, 0, -.026)), 'cast_iron'); return m
def upright_r():
    """Bearing housing between the two rear ball joints, relative to the wheel's center."""
    m = hub_rear(); ci = 'alloy_dull'; lathe(m, [(0, -.056), (.041, -.056), (.0465, -.050), (.0470, .004), (.0420, .012), (.0310, .013)], 24, wm((0, 0, 0)), ci); rb = lambda h: rpoly([(-.024, -.012, .006), (.024, -.012, .006), (.024, .012, .006), (-.024, .012, .006)], .1, arc=2)
    sweep(m, smooth_path([(-.030, .002, .034), (-.046, .003, .070), (-.074, .004, .104), (-.090, .004, .122)], n=7), rb(0), V(0, 1, 0), mat=ci, scale=np.linspace(1.3, .75, 7)); sweep(m, smooth_path([(-.028, 0, -.032), (-.030, 0, -.064), (-.026, 0, -.094)], n=5), rb(0), V(0, 1, 0), mat=ci, scale=np.linspace(1.3, .75, 5))
    lathe(m, [(0, -.012), (.0150, -.012), (.0170, -.008), (.0170, .008), (.0150, .012), (0, .012)], 14, xf((-.026, 0, -.098)), ci); lathe(m, [(0, -.010), (.0130, -.010), (.0150, -.006), (.0150, .008), (0, .010)], 14, xf(BUR - CR + V(0, 0, -.024)), ci); sweep(m, smooth_path([(-.034, -.030, .0), (-.044, -.080, .004), (-.040, -.108, .010)], n=5), rb(0), V(0, 0, 1), mat=ci, scale=np.linspace(1.0, .8, 5)); return m
def crossmember():
    """Under the trunk, between the front wheels: carries the lower arms and the rack."""
    m = MB(); y = 1.150; box_sweep(m, smooth_path([(-.402, y, .226), (-.350, y, .196), (-.24, y, .186), (.24, y, .186), (.350, y, .196), (.402, y, .226)], n=17), .110, .046, .010)
    for s in (-1, 1):
        for p in (P1, P2): q = k_(p, s); sg = 1 if p[1] > y else -1; box_sweep(m, [V(q[0] - s * .030, y + sg * .040, .194), q + V(-s * .026, -sg * .030, .006)], .046, .030, .005); [rbox(m, q + V(-s * .004, j * .0245, .010), (.044, .004, .056), .002, 1, None, BK) for j in (-1, 1)]
        box_sweep(m, [V(s * .200, 1.110, .196), V(s * .200, .985, .250)], .044, .022, .004)
    return m
def crossmember_r():
    """Under the end of the gearbox, from rail to rail, with its rubber block."""
    m = MB(); y, z = TAILM[1], TAILM[2] - .050; box_sweep(m, smooth_path([(-.440, y, .234), (-.380, y, .226), (-.24, y, z), (.24, y, z), (.380, y, .226), (.440, y, .234)], n=17), .070, .030, .007); rbox(m, TAILM + V(0, 0, -.020), (.064, .046, .032), .004, 2, None, 'rubber'); rbox(m, TAILM + V(0, 0, -.002), (.078, .052, .004), .001, 1, None, BK); return m
def brackets():
    """On the body: rubber engine mounts on arms from the rails, inner eyes of the rear arms, upper eyes of the coil-overs."""
    m = MB(); B_ = 'paint_under'
    for s in (-1, 1):
        q = k_(MOUNTS, s); box_sweep(m, smooth_path([V(s * .402, -.770, .266), V(s * .310, -.782, .264), V(s * .222, -.835, .270), q + V(s * .004, .030, -.036), q + V(0, -.024, -.036)], n=9), .052, .014, .003); rbox(m, q + V(0, 0, -.015), (.050, .050, .030), .006, 2, None, 'rubber'); rbox(m, (s * .403, -.770, .266), (.008, .090, .056), .002, 1, None, BK)
        for p, h in ((R1, .240), (R2, .244)): c = k_(p, s); [rbox(m, c + V(-s * .012, j * .0245, .014), (.060, .004, .068), .002, 1, None, B_) for j in (-1, 1)]
        for p in (V1, V2, U1, U2): c = k_(p, s); x = .447 if p[1] < 0 else .417; [rbox(m, V(s * (p[0] + .010 + x) / 2, c[1] + j * .0235, c[2]), (p[0] + .010 - x, .004, .040), .002, 1, None, B_) for j in (-1, 1)]
        for (_, p), x in ((COIL_F, .417), (COIL_R, .447)): c = k_(p, s); [sheet(m, [[V(s * x, c[1] + j * .0215, p[2] - .060), V(s * x, c[1] + j * .0215, p[2] + .030)], [V(s * (p[0] + .022), c[1] + j * .0215, p[2] - .016), V(s * (p[0] + .022), c[1] + j * .0215, p[2] + .026)]], V(0, j, 0), .004, B_) for j in (-1, 1)]; rbox(m, V(s * (x + p[0] + .022) / 2, c[1], p[2] + .028), (p[0] + .022 - x, .047, .004), .001, 1, None, B_)
    for y in (-.105, .105): rbox(m, (.788, TANK[0][1] + y, .3022), (.104, .030, .004), .001, 1, None, B_)                                  # the tank's straps are bolted under these
    return m
def exhaust():
    """name -> (patches, place); then tip, its direction, seats of the clamps"""
    o = {}; seats = {}; X = 'exhaust_steel'; m = MB(); r = .0235; j = {}
    for s, e in ((1, EXH[0]), (-1, EXH[1])):
        P = smooth_path([e, e + V(0, 0, -.050), e + V(s * .012, -.012, -.105), V(s * .300, -1.010, .172), V(s * .306, -1.180, .164), V(s * .306, -1.560, .164), V(s * .300, -1.660, .180), V(s * .290, -1.735, .232), V(s * .286, -1.775, .282), V(s * .286, -1.800, .300)], n=34); tube(m, P, r, 14, X, caps=False); flange2(m, xf(e - V(0, 0, .009)), r - .0005, .042); T, _, _ = frames(P); j[s] = P[-1], T[-1]; solid(m, [(r, -.018), (r + .0028, -.018), (r + .0028, .010), (r, .010)], 16, xf(P[-2], T[-2]), X)
    for y in (-1.10, -1.52): hanger(m, (.306, y, .164 + r), (.306, y, .164 + r + .024)); hanger(m, (-.306, y, .164 + r), (-.306, y, .164 + r + .024))
    o['part_exhaust_front'] = (m, EXH[0]); m = silencer(SIL, .860, .078, .074, axis=0)
    for s in (1, -1): p, t = j[s]; lathe(m, [(r + .0008, -.012), (r + .0008, .050)], 16, xf(p, t), X); seats['exhaust_mid_%d' % (1 if s > 0 else 2)] = clamp(m, p - t * .004, t, r + .0030); hanger(m, (s * .360, SIL[1], SIL[2] + .076), (s * .360, SIL[1], SIL[2] + .104))
    o['part_exhaust_mid'] = (m, SIL); m = MB(); q = {}
    for s in (1, -1): P = smooth_path([V(s * .056, -1.930, .286), V(s * .056, -1.965, .274), V(s * .056, -2.005, .256), V(s * .056, -2.060, .250), V(s * .056, -2.110, .250)], n=14); tube(m, P, np.interp(np.arange(14), [0, 5, 7, 13], [.0215, .0215, .0300, .0300]), 18, 'chrome', caps=False); pipe_end(m, P, .0300, 'chrome'); lathe(m, [(.0222, -.016), (.0222, .014)], 16, xf(P[1], P[2] - P[0]), X); q[s] = P
    rbox(m, (0, -2.000, .266), (.070, .010, .018), .002, 1, None, X); seats['exhaust_rear_1'] = clamp(m, q[1][2], unit(q[1][3] - q[1][1]), .0245); o['part_exhaust_rear'] = (m, V(0, -1.98, .27)); return o, q[1][-1], unit(q[1][-1] - q[1][-2]), seats
def tank():
    """Tall tank between the cabin's rear wall and the right rear wheel."""
    c, (hx, hy, hz) = TANK; m = tank_box(c, hx, hy, hz)
    for y in (-.105, .105): sweep(m, smooth_path([c + V(-hx - .003, y, hz * .75), c + V(-hx - .004, y, -hz * .6), c + V(-hx + .010, y, -hz - .003), c + V(hx - .010, y, -hz - .003), c + V(hx + .004, y, -hz * .6), c + V(hx + .003, y, hz * .75)], n=20), [(-.0011, -.012), (.0011, -.012), (.0011, .012), (-.0011, .012)], V(0, 1, 0), mat='steel_zinc'); rbox(m, c + V(hx + .028, y, -hz + .0280), (.054, .024, .004), .001, 1, None, 'steel_zinc')
    lathe(m, [(.028, -.002), (.028, .005), (.011, .007), (.011, .015), (0, .016)], 18, xf(c + V(-.03, .06, hz)), 'steel_zinc'); rbox(m, c + V(-.03, .06, hz + .013), (.006, .012, .008), .001, 1, None, 'brass')
    P = smooth_path([c + V(.050, -hy + .050, hz - .004), c + V(.054, -hy + .040, hz + .040), V(.672, -.935, .690), V(.706, -1.000, .790), FILL], n=20); tube(m, P, .0235, 12, 'rubber', caps=False); T, _, _ = frames(P); lathe(m, [(.0245, -.010), (.0265, 0), (.0305, .001), (.0305, .012), (.0280, .016), (0, .017)], 20, xf(P[-1], T[-1]), 'steel_zinc'); return m
def lines():
    """Under the floor: two water pipes, brake and fuel lines, gear rod, handbrake cable, clutch pipe."""
    m = MB(); p = lambda *q, ds=.075: smooth_path([V(*x) for x in q], ds=ds); B, FU, RB, ZI = 'brake_line', 'fuel_line', 'rubber', 'steel_zinc'; z = .205
    # water: hot on the right, cold on the left, side by side through the tunnel
    tube(m, p(PIPE[1], PIPE[1] - V(0, 0, .070), (.386, -.545, .300), (.372, -.470, .205), (.300, -.425, .182), (.120, -.408, .186), (.052, -.36, z), (.052, .60, z), (.080, .800, .232), (.200, .905, .246), (.310, 1.02, .272), (.330, 1.300, .275), (.350, 1.52, .298), (.350, 1.620, .301)), .0165, 10, ZI, caps=False)
    tube(m, p(PIPE[-1], PIPE[-1] - V(0, -.010, .050), (-.350, -.455, .212), (-.280, -.425, .184), (-.120, -.408, .186), (-.052, -.36, z), (-.052, .60, z), (-.080, .800, .232), (-.200, .905, .246), (-.310, 1.02, .272), (-.330, 1.300, .275), (-.350, 1.52, .280), (-.350, 1.620, .280)), .0165, 10, ZI, caps=False)
    tube(m, p((-.215, .830, .455), (-.210, .815, .300), (-.170, .770, .230), (-.110, .66, .176), (-.110, -.34, .176), (-.160, -.44, .186), (-.370, -.50, .232), (-.392, -.70, .300), (-.392, -1.20, .304), (-.20, -1.300, .262), (0, -1.262, .192)), .0024, 4, B)
    for s in (-1, 1):
        tube(m, p((s * .150, .830, .455), (s * .160, .860, .33), (s * .300, .900, .300), (s * .385, .960, .315), (s * .430, 1.060, .330), (s * .520, 1.075, .345)), .0024, 4, B); tube(m, p((s * .520, 1.075, .345), (s * .580, 1.060, .350), (s * .640, 1.060, .330)), .0054, 6, RB)
        tube(m, p((0, -1.262, .192), (s * .24, -1.262, .200), (s * .40, -1.245, .232), (s * .440, -1.235, .300), (s * .500, -1.232, .335)), .0024, 4, B); tube(m, p((s * .500, -1.232, .335), (s * .570, -1.262, .345), (s * .660, -1.300, .335)), .0054, 6, RB)
        tube(m, p((s * .018, -.20, .238), (s * .030, -.36, .220), (s * .140, -.440, .176), (s * .330, -.500, .205), (s * .398, -.70, .206), (s * .398, -1.12, .212), (s * .500, -1.235, .285), (s * .640, -1.300, .300)), .0050, 5, RB)
    tube(m, p((.470, -.70, .262), (.440, -.60, .225), (.360, -.500, .200), (.300, -.60, .180), (.330, -.72, .230), (.300, -.770, .250), E + V(.200, .094, -.020)), .0040, 5, FU); tube(m, p((-.240, .800, .420), (-.236, .780, .300), (-.130, .66, .186), (-.130, -.33, .186), (-.200, -.44, .200), (-.386, -.52, .260), (-.394, -.80, .318), (-.394, -1.10, .330), (-.340, -1.240, .400), E + V(-.262, -.348, .156)), .0036, 5, RB)
    tube(m, [V(0, .02, .236), V(0, -.38, .236)], .0095, 10, 'steel_bare'); lathe(m, [(.015, 0), (.018, .006), (.018, .030), (.014, .036)], 14, xf(V(0, -.36, .236), (0, -1, 0)), RB); tube(m, p((0, -.39, .236), (-.10, -.43, .230), (-.300, -.470, .240), (-.372, -.56, .262), (-.372, -1.18, .300), (-.250, -1.300, .330), (-.120, -1.340, .350)), .0070, 8, 'steel_bare')
    rbox(m, (0, -1.262, .192), (.030, .016, .014), .003, 1, None, 'brass'); [rbox(m, (0, y, .197), (.150, .016, .008), .002, 1, None, BK) for y in (.46, .06, -.26)]; return m
def build():
    o = dict(tire=to_size(tire()), tire_r=wide(tire()), rim=to_size(rim15()), rim_r=wide(rim15()), cap=to_size(cap15()), spare=to_size(tire_spare()), hubf=upright_f(), hubr=upright_r(), disc=big(disc())); cal, M = caliper(); o['cal'] = big(cal); o['pads'] = big(pads(M))
    o['cf'], o['cr'] = coilover(*COIL_F), coilover(*COIL_R); o['arm_f'], o['arm_r'] = arm_f(), arm_r(); a = V(.405 * RX, RACK_[1], RACK_[2]); o['tie'] = tie_rod(TIE_, a), a; o['rack'] = rack(RACK_, -.250 / RX, (0, -.93, .36)).moved(np.diag([RX, 1, 1, 1.])); o['cross'] = crossmember(); o['gmount'] = crossmember_r(); o['half'] = halfshaft(FLANGE, CR + V(-.057, 0, 0), (.0475, .046)); o['rail'] = rail_(RAIL); o['ex'] = exhaust(); o['tank'] = tank(); o['lines'] = lines(); o['ebr'] = brackets(); return o
