"""Chassis of a car on a ladder frame with the engine lengthwise: rails and crossmembers, front wheels on two arms with coil springs, steering box and linkage,
live rear axle on leaf springs, propeller shaft with middle bearing, Y pipe with silencer, tank beside the shaft, lines. The counterpart of common_fwd.py.

Everything takes its places from FRAME, the wheel numbers and ENGINE in <car>_numbers.py, so nothing is bent afterwards. The right side is drawn, the left is its mirror.
build(s, B) puts it into the scene, with every fastener. The parts list that goes with it is in hauler_parts.py.
"""
from which import own
from common_wheels import *
from common_fwd import bush, hanger, clamp, arm_front
from car import *
from kit import *
F = own('numbers').FRAME; BL, CI, SB = 'steel_black', 'cast_iron', 'steel_bare'; f = V(-1, 1, 1)
EX_, EY, EZ = ENGINE
X_, Y_, Z_ = V(1, 0, 0), V(0, 1, 0), V(0, 0, 1)
P3 = lambda *p: [V(*q) for q in p]
K_DISC, K_DRUM = F.get('disc', 1.28), F.get('drum', 1.42)       # brakes against the ones in common_wheels
def grow(m, k): return MB().join(MB()) if m is None else _grow(m, k)
def _grow(m, k):
    o = MB()
    for q in m.p: o.p.append(dict(q, P=q['P'] * [1, k, k], N=None if q['N'] is None else unit(q['N'] * [k, 1, 1])))
    return o
_r = A(F['rail'], float)[::-1]
def zr(y): return np.interp(y, _r[:, 0], _r[:, 1])              # middle and height of the rail at y
def hr(y): return np.interp(y, _r[:, 0], _r[:, 2])
def bar(m, pts, w, h, up=Z_, mat=BL, n=None, r=.006, ds=.06, caps=True, scale=None, ang=38):
    """Box section along a smooth path: w sideways, h along up."""
    P = smooth_path(pts, ds, n=n) if len(pts) > 2 else A(pts, float); return sweep(m, P, rpoly([(-w / 2, -h / 2, r), (w / 2, -h / 2, r), (w / 2, h / 2, r), (-w / 2, h / 2, r)], .3, arc=2), up, mat=mat, caps=caps, scale=scale, ang=ang)
def rod(m, pts, r, mat=SB, n=8, ds=.05): return tube(m, smooth_path(P3(*pts), ds) if len(pts) > 2 else A(pts, float), r, n, mat)
def knob(m, p, z, prof, n=12, mat=SB): return lathe(m, prof, n, xf(p, z), mat)
def joint(m, p, up=1, r=.0185, mat=CI):
    """Ball joint: housing with a rubber boot, the pin pointing up or down."""
    M = xf(p, (0, 0, up)); lathe(m, [(0, -.018), (r * .85, -.018), (r, -.012), (r, .006), (r * .7, .012)], 14, M, mat); lathe(m, [(r * .85, .006), (r * .95, .013), (r * .62, .021), (r * .46, .024)], 12, M, 'rubber'); lathe(m, [(r * .42, .022), (r * .36, .040), (0, .040)], 8, M, SB); return m
# ---------------------------------------------------------------- frame
def rail():
    """One rail: a C of pressed steel, open to the inside."""
    m = MB(); h = lambda y: hr(y); t = .05; P = smooth_path([V(F['x'], y, z) for y, z, _ in F['rail'][::-1]], ds=.09); k = h(P[:, 1]); a = .5; e = .032; T = .036
    sweep(m, P, np.vstack([rpoly([(-.030, -a), (.030, -a, .009), (.030, a, .009), (-.030, a)], 3, closed=False, arc=2) * 1, A([(-.030, a - T), (.030 - .0045, a - T), (.030 - .0045, -a + T), (-.030, -a + T)])]), Z_, caps=False, mat=BL, scale=np.stack([0 * k + 1, k], 1), ang=32)
    for y in F.get('holes', (1.30, 1.02, .55, .25, -.05, -.62)):
        for s, x in ((1, .0305), (-1, .0250)): cap(m, V(F['x'] + x, y, zr(y)) + np.stack([0 * (q := np.arange(12) / 12 * 2 * np.pi), .020 * np.cos(q), .020 * np.sin(q)], 1), V(s, 0, 0), 'black_void')
    return m
def frame():
    """Crossmembers, rubber mounts, spring hangers and bumper irons: riveted for good."""
    m = MB(); x = F['x']
    for y, kind in F['cross']:
        z = float(zr(y))
        if kind == 'hat': bar(m, [(-x + .026, y, z), (x - .026, y, z)], .052, .075, mat=BL)
        else: rod(m, [(-x + .026, y, z), (x - .026, y, z)], .030, BL, 12); [knob(m, (s * (x - .030), y, z), (-s, 0, 0), [(.046, 0), (.046, .006), (.032, .012)], 14, BL) for s in (-1, 1)]
    if F.get('bridge'):
        y, z = F['bridge']; zf = float(zr(y) + hr(y) / 2); P = rpoly([(-x, y, zf - .03, 0), (-x, y, z + .02, .05), (x, y, z + .02, .05), (x, y, zf - .03, 0)], .5, closed=False, arc=4); sweep(m, P, rpoly([(-.030, -.016, .005), (.030, -.016, .005), (.030, .016, .005), (-.030, .016, .005)], .3, arc=2), Y_, mat=BL)
    for y, top in F['mounts']:
        for s in (-1, 1):
            zb = float(zr(y)) ; c = V(s * (x + .072), y, 0); h = min(top - .045, zb + hr(y) / 2); rbox(m, (s * (x + .062), y, h - .010), (.080, .075, .020), .004, 1, None, BL); rbox(m, (s * (x + .034), y, zb), (.010, .070, hr(y) * .72), .003, 1, None, BL)
            lathe(m, [(.030, h), (.032, h + .004), (.032, top - .010), (.026, top - .004), (.026, top)], 14, xf(c), 'rubber'); lathe(m, [(0, h - .034), (.022, h - .034), (.024, h - .020)], 12, xf(c), 'rubber')
    xl = F['leaf'][0]; a, b, ze = F['rear_eye']
    for s in (-1, 1):
        for y, z0 in ((YR + a, ze), (YR - b - .015, ze + .072)):                                 # leaf spring hangers
            for q in (-.042, .042): zt = float(zr(y)) + .035; plate(m, rpoly([(-.030, z0 - .030, .020), (.030, z0 - .030, .020), (.050, zt, .008), (-.050, zt, .008)], .2, arc=3), .005, (), np.array([[0, 0, 1, s * xl + q - .0025], [1, 0, 0, y], [0, 1, 0, 0], [0, 0, 0, 1.]]), .0012, BL)
            rbox(m, (s * (x + .040), y, float(zr(y)) + .012), (.030, .10, .055), .003, 1, None, BL)
        for y, d in ((F['rail'][0][0], 1), (F['rail'][-1][0], -1)): bar(m, [(s * (x + .002), y - d * .10, float(zr(y))), (s * (x + .002), y + d * F.get('iron', .080), float(zr(y)) + .012)], .012, .070)
    return m
def gearbox_beam():
    """Crossmember under the gearbox, comes off with four bolts."""
    m = MB(); y = EY - F['gearbox'][1]; x = F['x'] - .012; z = float(zr(y) - hr(y) / 2) + .012; zt = EZ - .120 - .034; bar(m, [(-x, y, z), (-x + .09, y, z), (-.16, y, zt - .012), (0, y, zt - .012), (.16, y, zt - .012), (x - .09, y, z), (x, y, z)], .085, .030, ds=.07); knob(m, (0, y, zt), Z_, [(.040, 0), (.040, .006), (.030, .010), (.030, .030), (0, .030)], 16, 'rubber'); return m
# ---------------------------------------------------------------- front wheels on two arms
LB, UB, SA = V(-.091, 0, -.106), V(-.136, 0, .176), V(-.075, -.145, -.050)          # lower and upper ball joint, end of the steering arm, from the wheel center
def flange(m, tail=-.052):
    """Wheel flange with its bearing, outboard of the upright."""
    x = FACE_X; lathe(m, [(0, tail), (.040, tail), (.046, tail + .006), (.046, x - .020), (.084, x - .017), (.0865, x - .015), (.0865, x - .0075), (.084, x - .0062), (.0480, x - .0062), (.0475, x + .012), (.0440, x + .015), (.028, x + .015), (.026, x + .010), (0, x + .010)], 30, wm((0, 0, 0)), SB); lathe(m, [(.0135, 0), (.0135, .022), (.0115, .024), (0, .024)], 12, wm((0, 0, 0), x + .004), SB); return m
def upright():
    m = flange(MB()); lathe(m, [(.040, -.074), (.055, -.070), (.058, -.044), (.052, -.030), (.047, -.028)], 24, wm((0, 0, 0)), CI); lathe(m, [(0, -.074), (.040, -.074)], 24, wm((0, 0, 0)), CI)
    sweep(m, smooth_path(P3(LB + V(0, 0, .014), (-.080, 0, -.060), (-.066, 0, 0), (-.088, 0, .080), (-.122, 0, .140), UB - V(0, 0, .014)), n=11), rpoly([(-.028, -.013, .007), (.028, -.013, .007), (.028, .013, .007), (-.028, .013, .007)], .2, arc=3), Y_, mat=CI, scale=np.interp(np.linspace(0, 1, 11), [0, .3, .5, 1], [.75, 1.3, 1.45, .7]))
    for p in (LB, UB): knob(m, p + V(0, 0, -.013), Z_, [(0, 0), (.017, 0), (.018, .003), (.018, .023), (.017, .026), (0, .026)], 14, CI)
    bar(m, [(-.066, -.030, -.010), (-.078, -.090, -.035), SA + V(0, .010, 0)], .024, .017, mat=CI, n=6); knob(m, SA + V(0, 0, -.009), Z_, [(0, 0), (.014, 0), (.014, .018), (0, .018)], 12, CI)
    sh = MB(); t = np.linspace(math.pi + .55, math.pi * 3 - .95, 30); G = np.stack([np.stack([np.full(30, x), r * np.cos(t), r * np.sin(t)], 1) for r, x in ((.056, -.026), (.080, -.020), (.138, -.018), (.150, -.0165), (.152, -.006))]); grid(sh, G, mat=BL); b = copyp(sh); b.flip(); m.join(sh); return m.join(b)
CW = CF                                                         # front wheel center
def arm_lower():
    x, d, z = F['lower']; bj = CW + LB; m = arm_front(bj + V(0, 0, -.018), V(x, YF + d, z), V(x, YF - d, z)); sx, z0, _ = F['spring']; knob(m, (sx, YF, z0 - .012), Z_, [(.012, 0), (.060, 0), (.066, .006), (.066, .018), (.062, .018), (.060, .009), (.012, .009)], 22, BL); return m
def arm_upper():
    x, d, z = F['upper']; bj = CW + UB + V(0, 0, .016); m = MB(); bar(m, [(x, YF + d, z), (x + .055, YF + d * .92, z + .002), (bj[0] - .055, YF + .030, bj[2] + .008), (bj[0] - .012, YF, bj[2] + .006), (bj[0] - .055, YF - .030, bj[2] + .008), (x + .055, YF - d * .92, z + .002), (x, YF - d, z)], .034, .020, n=17, mat=BL)
    for s in (-1, 1): bush(m, xf((x, YF + s * d, z), Y_), .0175, .044)
    rod(m, [(x, YF - d - .012, z), (x, YF + d + .012, z)], .0095); joint(m, bj, -1); return m
def front_beam():
    """Crossmember under the engine with the towers for springs and upper arms."""
    m = MB(); x = F['x']; zc = EZ - .21 - .072; bar(m, [(-x - .01, YF, zr(YF) - .02), (-x + .03, YF, zr(YF) - .085), (-x + .13, YF, zc + .010), (-.14, YF, zc), (.14, YF, zc), (x - .13, YF, zc + .010), (x - .03, YF, zr(YF) - .085), (x + .01, YF, zr(YF) - .02)], .150, .062, ds=.07); xl, dl, zl = F['lower']; xu, du, zu = F['upper']; sx, _, zt = F['spring']
    for s in (-1, 1):
        for q in (-1, 1): rbox(m, (s * xl, YF + q * (dl - .034), zl + .004), (.060, .010, .066), .003, 1, None, BL); rbox(m, (s * (xl - .010), YF + q * .085, zl + .016), (.090, .080, .030), .004, 1, None, BL)
        lathe(m, [(.018, zt + .010), (.055, zt + .010), (.068, zt + .002), (.070, zt - .050), (.067, zt - .050), (.065, zt - .001), (.018, zt + .004)], 22, xf((s * sx, YF, 0)), BL); rbox(m, (s * (x + .045), YF, zt - .022), (.060, .150, .050), .006, 1, None, BL); bar(m, [(s * xu, YF - du + .036, zu - .018), (s * xu, YF + du - .036, zu - .018)], .044, .032)
        rbox(m, (s * (xu - .012), YF, zu - .045), (.030, .150, .050), .004, 1, None, BL)
    return m
def spring_front(): sx, z0, z1 = F['spring']; return coil(xf((sx, YF, z0)), .054, 0, z1 - z0, 5.4, .0076)
def shock_front():
    sx, z0, z1 = F['spring']; m = MB(); M = xf((sx, YF, z0 - .006)); L = z1 - z0; lathe(m, [(0, -.004), (.018, -.004), (.024, .002), (.024, L * .56), (.022, L * .58), (.008, L * .585)], 16, M, 'steel_zinc'); lathe(m, [(.0065, L * .58), (.0065, L + .046), (0, L + .047)], 8, M, 'chrome'); lathe(m, [(0, L + .017), (.018, L + .018), (.020, L + .023), (.016, L + .032), (0, L + .032)], 12, M, 'rubber'); bar(m, [(sx, YF - .036, z0 - .026), (sx, YF + .036, z0 - .026)], .026, .010); return m
# ---------------------------------------------------------------- steering
def steering_box():
    """Box on the left rail with its arm."""
    m = MB(); c = V(*F['box']); rbox(m, c, (.075, .130, .090), .018, 2, None, 'alloy_cast'); knob(m, c + V(0, 0, .040), Z_, [(.036, 0), (.036, .012), (.028, .018), (.010, .020), (.010, .026), (0, .026)], 16, 'alloy_cast'); d = unit(V(-.05, -.42, .52)); knob(m, c + V(0, -.040, .020), d, [(.030, 0), (.030, .050), (.022, .058), (.0125, .060), (.0125, .095), (0, .095)], 14, 'alloy_cast'); knob(m, c - V(0, 0, .040), -Z_, [(.026, 0), (.026, .020), (.014, .024), (.014, .040), (0, .040)], 14, CI)
    y, z = F['link']; bar(m, [c - V(0, .004, .068), c * V(1, 0, 1) + V(.006, (c[1] + y) / 2, -.080), V(c[0] + .020, y, z + .026)], .026, .016, mat=CI, n=6); rbox(m, c + V(-.045, 0, 0), (.020, .110, .080), .003, 1, None, BL); return m
def link_x(): return abs(F['box'][0]) - .020
def center_link():
    m = MB(); y, z = F['link']; x = link_x(); rod(m, [(-x, y, z), (-x + .05, y, z - .006), (-.16, y, z - .010), (.16, y, z - .010), (x - .05, y, z - .006), (x, y, z)], .0125, SB, 10, .07)
    for s in (-1, 1): joint(m, (s * x, y, z), 1, .015)
    return m
def idler():
    """The arm that carries the other end of the center link."""
    m = MB(); c = V(-F['box'][0], F['box'][1], F['box'][2]); y, z = F['link']; knob(m, c - V(0, 0, .070), Z_, [(0, 0), (.020, 0), (.022, .004), (.022, .090), (.018, .094), (0, .094)], 14, CI); rbox(m, c + V(.030, 0, 0), (.040, .075, .080), .004, 1, None, BL); bar(m, [c - V(0, .004, .068), V((c[0] + link_x()) / 2 + .004, (c[1] + y) / 2, c[2] - .080), V(link_x(), y, z + .026)], .026, .016, mat=CI, n=6); return m
def tie_rod():
    m = MB(); y, z = F['link']; a = V(link_x() - .050, y, z - .008); b = CW + SA + V(0, 0, -.026); d = unit(b - a); L = np.linalg.norm(b - a); M = xf(a, d); lathe(m, [(.0085, .010), (.0085, L * .30), (.0125, L * .31), (.0125, L * .70), (.0085, L * .71), (.0085, L - .012)], 12, M, SB)
    for t in (.34, .67): solid(m, [(.0125, -.006), (.0160, -.006), (.0160, .006), (.0125, .006)], 12, xf(a + d * L * t, d), 'steel_zinc')
    joint(m, b, 1, .0165); joint(m, a, 1, .0150); return m
def antiroll():
    m = MB(); xl, dl, zl = F['lower']; zb = float(zr(2.135 - 1.80 + YF) - hr(2.135 - 1.80 + YF) / 2) - .022; H_ = [(.605, YF + .085, zl - .018), (.598, YF + .20, zl - .004), (.560, YF + .29, zl + .040), (.470, YF + .335, zb - .010), (.400, YF + .340, zb), (0, YF + .340, zb)]; P = np.vstack([A(H_), A(H_)[:-1][::-1] * f]); tube(m, smooth_path(P, n=49), .0125, 8, BL)
    for s in (-1, 1): rbox(m, (s * (F['x'] - .012), YF + .340, zb + .002), (.034, .042, .040), .008, 2, None, 'rubber'); rbox(m, (s * (F['x'] - .012), YF + .340, zb - .020), (.030, .080, .004), .001, 1, None, 'steel_zinc'); lathe(m, [(.013, -.022), (.017, -.015), (.017, .015), (.013, .022)], 12, xf((s * .605, YF + .085, zl - .018), Y_), 'rubber')
    return m
def antiroll_z(): return float(zr(YF + .335) - hr(YF + .335) / 2) - .022
# ---------------------------------------------------------------- rear axle
def housing(y, nose, z=WZ, x0=0, r=.140, w=None):
    """Live axle: tubes, differential with cover, brackets. nose: +1 the pinion looks forward, -1 to the rear. x0 moves the differential sideways."""
    m = MB(); C = V(x0, y, z); D = xf(C, (0, nose, 0)); e = r / .140; w = w or TRACK_R
    lathe(m, [(0, -.150 * e), (.060 * e, -.148 * e), (.108 * e, -.122 * e), (.128 * e, -.090 * e), (.140 * e, -.084 * e), (.140 * e, -.070 * e), (.130 * e, -.062 * e), (.122 * e, 0), (.100 * e, .060 * e), (.072 * e, .105 * e), (.056 * e, .170 * e), (.052, .215), (.058, .222), (.058, .240), (.046, .242), (.046, .250), (0, .250)], 26, D, CI)
    for i in range(10): a = i * .2 * np.pi; knob(m, app(D, [(.129 * e * math.cos(a), .129 * e * math.sin(a), -.086 * e)])[0], (0, -nose, 0), [(.0075, 0), (.0075, .006), (0, .006)], 6, 'steel_zinc')
    knob(m, app(D, [(.085 * e, .02, -.137 * e)])[0], (0, -nose, 0), [(.012, 0), (.012, .008), (0, .008)], 6, 'steel_zinc')
    for s in (-1, 1): x1 = s * w - x0; a = abs(x1); lathe(m, [(.078 * e, .080 * e), (.064, .115), (.046, .185), (.040, .220), (.040, a - .070), (.048, a - .066), (.048, a - .030), (.066, a - .028), (.066, a - .018)], 18, xf(C, (s, 0, 0)), BL)
    return m
def axle():
    m = housing(YR, 1); xl, wl, _ = F['leaf']; zt = WZ + .040
    for s in (-1, 1):
        rbox(m, (s * xl, YR, zt - .006), (wl + .012, .110, .014), .003, 1, None, BL); x, y, z = SHOCK[0]
        for q in (-.022, .022): plate(m, rpoly([(-.022, -.022, .016), (.022, -.022, .016), (.034, .060, .005), (-.034, .060, .005)], .2, arc=3), .005, (), np.array([[0, 0, 1, s * x + q - .0025], [1, 0, 0, y], [0, 1, 0, z], [0, 0, 0, 1.]]), .001, BL)
        rod(m, [(s * .035, YR - .035, zt + .006), (s * .16, YR - .030, zt + .004), (s * .30, YR - .034, zt + .003), (s * (TRACK_R - .16), YR - .034, zt + .003), (s * (TRACK_R - .075), YR - .020, zt + .020), (s * (TRACK_R - .035), YR - .006, zt + .035)], .0024, 'brake_line', 5)
    rbox(m, (0, YR - .036, zt + .010), (.036, .024, .018), .003, 1, None, 'brass'); return m
def leaf():
    """Right leaf spring with its clamp and shackle."""
    m = MB(); x, w, n = F['leaf']; a, b, ze = F['rear_eye']; t = .0078; zc = WZ + .044 + n * (t + .0006) - t / 2
    z = lambda y: zc + (ze - zc) * np.where(y > YR, (y - YR) / a, (YR - y) / b) ** 2
    for i in range(n): k = 1 - i / n * .92; y = np.linspace(YR - b * k, YR + a * k, 15 if i == 0 else 9); P = np.stack([0 * y + x, y, z(y) - i * (t + .0006)], 1); sweep(m, P, [(-w / 2, -t / 2), (w / 2, -t / 2), (w / 2, t / 2), (-w / 2, t / 2)], Z_, mat='spring', ang=30)
    for y in (YR + a, YR - b): bush(m, xf((x, y, ze + .012), X_), .0215, w + .006)
    for q in (-.050, .050): U = rpoly([(x - w / 2 - .008, YR + q, WZ - .062, 0), (x - w / 2 - .008, YR + q, zc + .014, .016), (x + w / 2 + .008, YR + q, zc + .014, .016), (x + w / 2 + .008, YR + q, WZ - .062, 0)], .5, closed=False, arc=3); tube(m, U, .0066, 7, 'steel_zinc')
    rbox(m, (x, YR, zc + .008), (w * .9, .070, .010), .002, 1, None, BL); rbox(m, (x, YR, WZ - .047), (w + .046, .150, .010), .003, 1, None, BL)
    for y in (YR + a * .52, YR - b * .52): h = 3.2 * t; rbox(m, (x, y, float(z(y)) - h / 2 + t), (w + .008, .020, h + .006), .001, 1, None, 'steel_zinc')
    hi = V(x, YR - b - .015, ze + .072)
    for q in (-1, 1): p = V(x + q * (w / 2 + .0055), YR - b, ze + .012); d = hi - V(x, YR - b, ze + .012); L = np.linalg.norm(d); M = np.array([[0, 0, 1, p[0] - .0025], [d[1] / L, -d[2] / L * -1, 0, p[1]], [d[2] / L, d[1] / L * -1, 0, p[2]], [0, 0, 0, 1.]]); M[:3, 1] = np.cross(M[:3, 2], M[:3, 0]); plate(m, rpoly([(-.018, -.016, .015), (L + .018, -.016, .015), (L + .018, .016, .015), (-.018, .016, .015)], .3, arc=4), .005, (), M, .001, BL)
    return m, z, zc
SHOCK = V(.392, YR + .062, WZ - .050), V(.350, YR + .330, float(zr(YR + .33)) + .030)     # lower and upper end of the rear shock absorber
def shock():
    m = MB(); lo, hi = SHOCK; d = hi - lo; L = np.linalg.norm(d); M = xf(lo, d); bush(m, xf(lo, X_), .0165, .036); lathe(m, [(0, .016), (.022, .016), (.0265, .022), (.0265, L * .52), (.0305, L * .525), (.0305, L * .90), (.028, L * .92), (.010, L * .925)], 18, M, BL); lathe(m, [(.0065, L * .92), (.0065, L - .012)], 8, M, 'chrome'); bush(m, xf(hi, X_), .0165, .036); return m
def shock_ears(m, s):
    hi = SHOCK[1]
    for q in (-.024, .024): rbox(m, (s * hi[0] + q, hi[1], hi[2]), (.005, .050, .056), .002, 1, None, BL)
    rbox(m, (s * (hi[0] + F['x'] - .012) / 2, hi[1], hi[2] + .026), (.090, .056, .006), .002, 1, None, BL)
# ---------------------------------------------------------------- propeller shaft
def ujoint(m, p, d0, d1, r=.030):
    """Cross joint at p between two shafts running along d0 and d1."""
    x0 = unit(np.cross(d0, V(1, 0, 0)) if abs(d0[0]) < .9 else np.cross(d0, Z_)); y0 = np.cross(unit(d0), x0)
    for d, ax, sg in ((d0, x0, -1), (d1, y0, 1)):
        d = unit(d); knob(m, p + d * sg * .060, d * -sg, [(r * 1.15, 0), (r * 1.15, .018), (r * .95, .026), (0, .026)], 14, CI)
        for q in (-1, 1): c = p + ax * q * (r + .002); M = xf(c - d * -sg * -.018 * -1 + d * sg * .018, ax, d); rbox(m, (0, 0, 0), (.062, .036, .012), .005, 1, M, CI)
        rod(m, [tuple(p - ax * (r + .010)), tuple(p + ax * (r + .010))], .0110, SB, 10)
    return m
def shaft(a, b, r=.036, bearing=None):
    """Tube from a to b with a joint at each end."""
    m = MB(); d = unit(b - a); L = np.linalg.norm(b - a); lathe(m, [(.026, .070), (r, .100), (r, L - .100), (.026, L - .070)], 18, xf(a, d), SB)
    for t in (.120, L - .120): lathe(m, [(r + .0012, t - .006), (r + .0012, t + .006)], 14, xf(a, d), BL)
    rbox(m, (r + .001, 0, L * .72), (.004, .022, .030), .001, 1, xf(a, d), 'steel_zinc'); return m
def propshaft():
    """Gearbox to rear axle, in two lengths with a rubber mounted bearing between them."""
    m = MB(); a = V(0, EY - F['gearbox'][0] - .055, EZ); pin = V(0, YR + .250, WZ); e = pin + V(0, .075, .012); d0 = -Y_
    knob(m, a + V(0, .085, 0), -Y_, [(.026, 0), (.026, .045), (.034, .050)], 14, SB)
    if F.get('shaft'):
        z, y = F['shaft'][0], F['shaft'][1]; b = V(0, y, z); d1 = unit(b - a); m.join(shaft(a, b + V(0, .035, 0), .036)); c = b - V(0, .060, .004); d2 = unit(e - c); m.join(shaft(c, e, .036)); ujoint(m, a, d0, d1); ujoint(m, c, d1, d2); ujoint(m, e, d2, -Y_)
        B_ = xf(b + V(0, .020, 0), Y_); solid(m, [(.026, -.014), (.050, -.014), (.054, -.008), (.054, .008), (.050, .014), (.026, .014)], 20, B_, 'rubber'); solid(m, [(.054, -.018), (.060, -.018), (.060, .018), (.054, .018)], 20, B_, BL); zt = F['bridge'][1] + .002
        for s in (-1, 1): bar(m, [(s * .056, y + .020, z), (s * .060, y + .022, (z + zt) / 2), (s * .085, y + .024, zt - .006)], .036, .005, up=X_, n=5)
        rbox(m, (0, y + .024, zt - .006), (.210, .040, .006), .001, 1, None, BL)
    else: d1 = unit(e - a); m.join(shaft(a, e)); ujoint(m, a, d0, d1); ujoint(m, e, d1, -Y_)
    knob(m, pin + V(0, .001, 0), Y_, [(0, 0), (.055, 0), (.055, .010), (.030, .014)], 16, CI); return m
# ---------------------------------------------------------------- exhaust and tank
def oval(m, ys, c, a, b, mat='exhaust_steel', n=26, e=.8):
    """Box with rounded ends along y: ys = (y, share of the size)."""
    t = np.arange(n) / n * 2 * np.pi; G = np.stack([np.stack([c[0] + np.sign(np.cos(t)) * np.abs(np.cos(t)) ** e * k * a, 0 * t + y, c[2] + np.sign(np.sin(t)) * np.abs(np.sin(t)) ** e * k * b], 1) for y, k in ys], 1); g = MB(); grid(g, G, cu=True, mat=mat, ang=34); q = g.p[0]; x = q['P'][q['F']]
    if (np.cross(x[:, 1] - x[:, 0], x[:, 2] - x[:, 0]) * (x.mean(1) - A(c)) * V(1, 0, 1)).sum() < 0: g.flip()
    return m.join(g)
PIPE = .0275
def flange2(m, p, r=PIPE): plate(m, rpoly([(-.058, -.016, .015), (0, -.042, .03), (.058, -.016, .015), (.058, .016, .015), (0, .042, .03), (-.058, .016, .015)], .1), .010, [circle2((0, 0), r - .001, 16)], xf(p - V(0, 0, .010)), .001, 'exhaust_steel'); return m
OUT = [V(.260, EY - .010, EZ - .010), V(-.260, EY + .010, EZ - .010)]        # where the engine hands over its exhaust, right and left
def exhaust_v():
    """Two pipes under the gearbox into one, silencer beside the shaft, tail pipe over the axle and out behind the wheel. -> parts, tip, direction, clamps"""
    x = F['exhaust']; o = {}; S = {}; s = np.sign(x); near, far = (OUT[1], OUT[0]) if s < 0 else (OUT[0], OUT[1]); mat = 'exhaust_steel'; zl = F.get('pipe', .345); yc = EY - F['gearbox'][1]
    m = MB(); a = smooth_path(P3(near, near - V(0, 0, .10), (near[0] + s * .002, near[1] - .030, EZ - .150), (near[0], EY - .15, zl + .020), (x, EY - .34, zl), (x, yc + .14, zl), (x, yc - .12, zl + .006), (x, yc - .27, .440), (x, yc - .32, .455)), n=36); tube(m, a, PIPE, 14, mat, caps=False)
    b = smooth_path(P3(far, far - V(0, 0, .10), (far[0] - s * .002, far[1] - .030, EZ - .150), (far[0] - s * -.0, EY - .12, zl + .022), (far[0] * .68, EY - .25, zl), (0, EY - .36, zl), (x * .62, EY - .47, zl), (x * .94, EY - .60, zl)), n=34); tube(m, b, PIPE - .002, 14, mat, caps=False)
    for p in (near, far): flange2(m, p)
    e = V(x, yc - .32, .455); solid(m, [(PIPE - .001, -.008), (.048, -.008), (.048, .002), (PIPE - .001, .002)], 16, xf(e, -Y_), mat); o['part_exhaust_front'] = (m, near)
    m = MB(); y0 = e[1] - .010; L = F.get('box_len', .56); yb = y0 - .075; ys = [(yb, .30), (yb - .008, .62), (yb - .018, .95), (yb - .026, 1.03), (yb - .032, 1.03), (yb - .040, .98), (yb - L + .040, .98), (yb - L + .032, 1.03), (yb - L + .026, 1.03), (yb - L + .018, .95), (yb - L + .008, .62), (yb - L, .30)]; zc = .460
    solid(m, [(PIPE - .001, -.002), (.048, -.002), (.048, .008), (PIPE - .001, .008)], 16, xf(e - V(0, .010, 0), Y_), mat); tube(m, A([V(x, y0, .455), V(x, yb + .002, .457), V(x, yb - .01, zc)]), PIPE - .002, 14, mat, caps=False); oval(m, ys, (x, 0, zc), .108, .068); ye = yb - L - .30; tube(m, smooth_path(P3((x, yb - L + .006, zc), (x, yb - L - .10, zc), (x, ye, zc + .004)), n=5), PIPE - .001, 14, mat, caps=False); S['exhaust_mid_1'] = clamp(m, V(x, ye + .022, zc + .003), Y_, PIPE + .003)
    for y in (yb - .06, yb - L - .05): rod(m, [(x, y, zc + (.066 if y > yb - L else .026)), (x + s * .004, y, zc + .085), (x + s * .05, y, zc + .098)], .0045, mat, 6); hanger(m, (x + s * .050, y, zc + .096), (x + s * .050, y, zc + .125))
    o['part_exhaust_mid'] = (m, V(x, y0, .455)); m = MB(); zt = WZ + .164
    tp = smooth_path(P3((x, ye + .030, zc + .004), (x, ye - .10, zc + .008), (x, YR + .28, zt - .012), (x, YR, zt), (x + s * .005, YR - .24, zt - .040), (x + s * .070, YR - .47, .378), (x + s * .27, YR - .60, .346), (s * (TRACK_R - .10), YR - .70, .344), (s * (TRACK_R + .030), YR - .775, .336)), n=52); tube(m, tp, PIPE, 14, mat, caps=False); q = MB(); tube(q, tp[-5:], PIPE - .002, 14, 'soot', caps=False); m.join(q.flip()); T, _, _ = frames(tp); g = MB(); lathe(g, [(PIPE, 0), (PIPE - .002, 0)], 14, xf(tp[-1], T[-1]), mat); m.join(g); cap(m, app(xf(tp[-5], T[-5]), np.column_stack([circle2((0, 0), PIPE - .002, 14), np.zeros(14)])), T[-5], 'soot')
    k = np.argmin(np.abs(tp[:, 1] - (YR - .30))); p = tp[k]; rod(m, [p + V(0, 0, .024), p + V(s * .03, 0, .050), p + V(s * .06, 0, .055)], .0045, mat, 6); hanger(m, p + V(s * .060, 0, .053), p + V(s * .060, 0, .095)); S['exhaust_rear_1'] = clamp(m, V(x, YR + .34, float(np.interp(-(YR + .34), -tp[:, 1], tp[:, 2]))), Y_, PIPE + .001)
    o['part_exhaust_rear'] = (m, V(x, ye, zc)); return o, tp[-1], T[-1], S
def tank():
    """Pressed tank with a seam between two straps, filler hose to the flap."""
    m = MB(); C, (a, b, c) = V(*F['tank'][0]), F['tank'][1]; t = np.arange(36) / 36 * 2 * np.pi; k = 6; cx = np.sign(np.cos(t)) * np.abs(np.cos(t)) ** (2 / k); cy = np.sign(np.sin(t)) * np.abs(np.sin(t)) ** (2 / k); L = [(-c, 0), (-c, .80), (-c * .94, .93), (-c * .78, .985), (-.006, 1.0), (-.003, 1.03), (0, 1.03), (.003, 1.0), (c * .8, .985), (c * .95, .92), (c, .78), (c, 0)]
    grid(m, np.stack([np.stack([C[0] + cx * (a * s if s < .1 else a - (1 - s) * .10), C[1] + cy * (b * s if s < .1 else b - (1 - s) * .10), 0 * t + C[2] + z], 1) for z, s in L], 1), cu=True, mat='tank_steel', ang=40); q = m.p[0]; x = q['P'][q['F']]
    if (np.cross(x[:, 1] - x[:, 0], x[:, 2] - x[:, 0]) * (x.mean(1) - C)).sum() < 0: m.flip()
    for dy in (-b * .5, b * .5): P = [C + V(u, dy, w) for u, w in ((a + .010, c + .03), (a + .006, -c * .6), (a - .020, -c - .003), (0, -c - .004), (-a + .020, -c - .003), (-a - .006, -c * .6), (-a - .008, c + .03))]; sweep(m, A(P), [(-.0010, -.016), (.0010, -.016), (.0010, .016), (-.0010, .016)], Y_, mat='steel_zinc')
    knob(m, C + V(0, .10, c), Z_, [(.034, 0), (.034, .006), (.014, .008), (.014, .018), (0, .019)], 18, 'steel_zinc'); knob(m, C + V(.04, -b * .8, -c), -Z_, [(.010, 0), (.010, .008), (0, .009)], 8, 'steel_zinc'); rod(m, [C + V(a * .5, -.17, c - .02), C + V(a * .9, -.19, c + .035), C + V(a + .11, -.22, c + .055), *F.get('filler', [(.66, -.800, .80), (.86, -.808, .985), (.945, -.810, 1.024)])], .024, 'rubber', 12, .06); return m
def lines():
    """Brake and fuel runs along the frame, hand brake cable."""
    m = MB(); x = F['x'] - .036; yb = YR + .55; z = lambda y: float(zr(y)) + .012; Yp = [y for y in np.linspace(EY - .30, yb, 9)]; run = lambda d, h: [(-x + d, y, z(y) + h) for y in Yp]
    rod(m, [(-.36, 1.02 + FIT['fire'] - 1.02 + .03, EZ + .26), (-.36, FIT['fire'] + .05, EZ + .05)] + run(0, 0) + [(-.20, YR + .36, z(YR + .36) + .02), (-.05, YR + .25, WZ + .19)], .0026, 'brake_line', 5, .10); rod(m, [(-.05, YR + .25, WZ + .19), (-.015, YR + .14, WZ + .15), (0, YR - .02, WZ + .066)], .0060, 'rubber', 7)
    C, (a, b, c) = V(*F['tank'][0]), F['tank'][1]; s = np.sign(C[0]); rod(m, [C + V(s * .02, .10, c + .012), C + V(s * a * .8, .14, c + .020)] + [(s * x, y, z(y)) for y in np.linspace(C[1] + b * .8, EY - .25, 8)] + [(s * .330, EY - .16, EZ - .055)], .0042, 'fuel_line', 6, .10); q = V(*F.get('fuel', (.166, EY + .094, EZ - .014))); rod(m, [(s * .345, EY - .19, EZ - .055), (s * .290, EY - .10, EZ - .052), q - V(0, .055, .004), q - V(0, .004, 0)], .0065, 'rubber', 8, .03)
    for y in np.linspace(EY - .45, YR + .75, 6): rbox(m, (-x, y, z(y)), (.020, .014, .014), .002, 1, None, 'plastic_black'); rbox(m, (s * x, y, z(y)), (.020, .014, .014), .002, 1, None, 'plastic_black') if y > C[1] + b * .8 else None
    for q in (-1, 1): rod(m, [(q * .03, .18, .575), (q * .06, -.10, .555), (q * .10, YR + .95, .530), (q * .30, YR + .45, .50), (q * (TRACK_R - .14), YR + .12, WZ + .03), (q * (TRACK_R - .035), YR + .03, WZ + .015)], .0050, 'rubber', 6, .10)
    if F['front'] == 'arms':
        for q in (-1, 1): rod(m, [(q * (F['x'] + .034), YF - .19, zr(YF) + .03), (q * (F['x'] + .10), YF - .20, zr(YF) + .02), (q * (TRACK_F - .16), YF - .16, WZ + .09), (q * (TRACK_F - .075), YF - .125, WZ + .045)], .0060, 'rubber', 7)
    return m
# ---------------------------------------------------------------- the whole
def make(kin):
    """All pieces, for the cache. kin gives wheel, cap and what differs."""
    k = K_DISC; o = dict(tire=to_size(tire()), spare=to_size(tire_spare()), rim=kin.wheel15(), cap=kin.hubcap(), disc=grow(disc(), k), drum=grow(drum(), K_DRUM), shoes=grow(shoes(), K_DRUM), hubr=axle_end())
    cal, M = caliper(); o['cal'] = grow(cal, k); o['pads'] = grow(pads(M), k); o['rail'] = rail(); fr = frame(); [shock_ears(fr, s) for s in (-1, 1)]; o['frame'] = fr; o['beam'] = gearbox_beam(); o['axle'] = axle(); o['leaf'] = leaf()[0]; o['shock'] = shock(); o['prop'] = propshaft(); o['ex'] = exhaust_v(); o['tank'] = tank(); o['lines'] = lines(); o['box'] = steering_box(); o['link'] = center_link(); o['idler'] = idler(); o['tie'] = tie_rod()
    if F['front'] == 'arms': o.update(hubf=upright(), sub=front_beam(), lower=arm_lower(), upper=arm_upper(), coil=spring_front(), shockf=shock_front(), arb=antiroll())
    return o
def axle_end():
    """Rear bearing with the wheel flange on its half shaft."""
    m = flange(MB(), -.040); lathe(m, [(0, -.30), (.0165, -.30), (.0165, -.038)], 10, wm((0, 0, 0)), SB); solid(m, [(.030, -.022), (.068, -.022), (.068, -.014), (.030, -.014)], 20, wm((0, 0, 0)), BL); return m
def build(s, B, kin, *mods):
    """Everything into the scene. B is build.py, kin the module with wheel15() and hubcap()."""
    o = B.cached('chassis', lambda: make(kin), 'common_wheels', 'common_fwd', 'common_frame', *mods); me = s.me = {}; TURN = xf((0, 0, 0), (0, 0, 1), (-1, 0, 0)); scr = lambda *a, **k: B.screw(s, *a, **k); nut = True; _, CM = caliper()
    for key, right, c in (('fr', 1, CF), ('fl', 0, CF * f), ('rr', 1, CR), ('rl', 0, CR * f)):
        M0 = np.eye(4); M0[:3, 3] = c; W = M0 if right else M0 @ TURN; front = key[0] == 'f'; K = ('knuckle_' if front else 'carrier_') + key; s.empty(K, c); g = V(1, 1, 1) if right else f; side = (lambda m: m) if right else (lambda m: m.mirrored()); at = lambda m: side(m).moved(M0); C0 = CF if front else CR; put = lambda fid, af, d, L, p, n, par=None, nt=False: scr(fid.replace('#', key), af, d, L, A(p) * g, A(n) * g, par, nt)
        for n, k in (('part_wheel_', 'rim'), ('tire_', 'tire'), ('cap_', 'cap')):
            if k not in me: me[k] = tomesh(k, o[k], s)
            s.inst(n + key, me[k], W, 'part_wheel_' + key if n != 'part_wheel_' else K)
        for i in range(WHEEL_BOLTS): a = i * 2 * np.pi / WHEEL_BOLTS + np.pi / 2; Mb = W @ wm((0, BOLT_R * np.cos(a), BOLT_R * np.sin(a)), .0408); scr(f'wheel_{key}_{i+1}', 21, 14, 22, Mb[:3, 3], Mb[:3, 2], K)
        put('hub_#_1', 27, 20, 0, C0 + V(FACE_X + .016, 0, 0), X_, K, nut) if front else None
        if front:
            s.add('part_disc_' + key, at(o['disc']), c, K); s.add('part_caliper_' + key, at(o['cal']), c, K); s.add('part_pads_' + key, at(o['pads']), c, K); put('disc_#_1', 0, 6, 9, C0 + V(FACE_X, 0, .0480 * K_DISC), X_, K)
            for i, z in enumerate((-.052, .052)): q = CM @ xf((-.0525, .093, z), (-1, 0, 0)); put(f'caliper_#_{i+1}', 13, 8, 34, C0 + q[:3, 3] * V(1, K_DISC, K_DISC), q[:3, 2], K)
            put('tie_rod_#_1', 19, 12, 0, C0 + SA + V(0, 0, .011), Z_, None, nut); s.add('part_tie_rod_' + key, side(o['tie']), V(link_x() - .050, F['link'][0], F['link'][1]) * g)
            if F['front'] == 'arms':
                s.add('part_hub_' + key, at(o['hubf']), c, K); x, d, z = F['lower']; xu, du, zu = F['upper']; sx, z0, z1 = F['spring']; s.add('part_arm_' + key, side(o['lower']), V(x, YF, z) * g); s.add('part_arm_f_upper_' + key, side(o['upper']), V(xu, YF, zu) * g); s.add('part_spring_' + key, side(o['coil']), V(sx, YF, z0) * g); s.add('part_shock_' + key, side(o['shockf']), V(sx, YF, z0) * g)
                put('hub_#_2', 19, 14, 0, C0 + LB + V(0, 0, .014), Z_, K, nut); put('hub_#_3', 19, 12, 0, C0 + UB - V(0, 0, .014), -Z_, K, nut)
                for i, q in enumerate((1, -1)): put(f'arm_#_{i+1}', 19, 14, 60, (x, YF + q * (d + .0215), z), (0, q, 0)); put(f'arm_f_upper_#_{i+1}', 17, 12, 24, (xu, YF + q * (du + .0225), zu), (0, q, 0)); put(f'shock_#_{i+2}', 13, 8, 20, (sx, YF + q * .028, z0 - .0315), -Z_)
                put('shock_#_1', 14, 10, 0, (sx, YF, z1 + .026), Z_, None, nut)
        else:
            s.add('part_hub_' + key, at(o['hubr']), c, K); s.add('part_shoes_' + key, at(o['shoes']), c, K); s.add('part_drum_' + key, at(o['drum']), c, K); s.add('part_shock_' + key, side(o['shock']), SHOCK[0] * g); s.add('part_spring_' + key, side(o['leaf']), V(F['leaf'][0], YR, WZ + .040) * g); x, w, n = F['leaf']; a_, b_, ze = F['rear_eye']
            for i, a in enumerate((0, np.pi)): put(f'drum_#_{i+1}', 0, 6, 9, C0 + V(FACE_X, .056 * K_DRUM * np.cos(a), .056 * K_DRUM * np.sin(a)), X_, K)
            for i in range(4): a = i * np.pi / 2 + np.pi / 4; put(f'hub_#_{i+1}', 14, 10, 22, C0 + V(-.0140, .056 * np.cos(a), .056 * np.sin(a)), X_, K)
            for i, (u, v) in enumerate(((-1, 1), (1, 1), (1, -1), (-1, -1))): put(f'spring_#_{i+1}', 17, 12, 0, (x + u * (w / 2 + .008), YR + v * .050, WZ - .0525), -Z_, None, nut)
            put('spring_#_5', 19, 14, 60, (x + .0455, YR + a_, ze + .012), X_); put('spring_#_6', 19, 14, 60, (x + .0455, YR - b_ - .015, ze + .072), X_); lo, hi = SHOCK; put('shock_#_1', 17, 12, 44, hi + V(-.0265, 0, 0), -X_); put('shock_#_2', 17, 12, 44, lo + V(-.0250, 0, 0), -X_)
    s.add('part_rail_r', o['rail'], (F['x'], .2, .5)); s.add('part_rail_l', o['rail'].mirrored(), (-F['x'], .2, .5)); s.add('body_frame', o['frame']); yg = EY - F['gearbox'][1]; s.add('part_crossmember', o['beam'], (0, yg, float(zr(yg) - hr(yg) / 2))); s.add('part_axle_rear', o['axle'], (0, YR, WZ)); s.add('part_propshaft', o['prop'], (0, EY - F['gearbox'][0] - .055, EZ)); s.add('part_tank', o['tank'], F['tank'][0]); s.add('body_lines', o['lines'])
    for i, (u, v) in enumerate(((-1, 1), (-1, -1), (1, 1), (1, -1))): scr(f'crossmember_{i+1}', 17, 12, 30, V(u * (F['x'] - .030), yg + v * .026, float(zr(yg) - hr(yg) / 2) - .0035), -Z_)
    pin = YR + .250
    for i in range(4): a = i * np.pi / 2 + np.pi / 4; scr(f'propshaft_{i+1}', 14, 10, 0, V(.042 * math.cos(a), pin - .001, WZ + .042 * math.sin(a)), -Y_, None, nut)
    if F.get('shaft'): y = F['shaft'][1] + .024; [scr(f'propshaft_{5+i}', 14, 10, 22, V(u * .088, y, F['bridge'][1] - .0075), -Z_) for i, u in enumerate((-1, 1))]
    ex, tip, td, seats = o['ex']
    for k, (m, p) in ex.items(): s.add(k, m, p)
    for i, (p, u) in enumerate(((OUT[0], 1), (OUT[0], -1), (OUT[1], 1), (OUT[1], -1))): scr(f'exhaust_front_{i+1}', 14, 10, 26, p + V(u * .044, 0, -.0102), -Z_)
    for fid, (p, n) in seats.items(): scr(fid, 13, 8, 26, p, n)
    c = V(*F['box']); s.add('part_steering_box', o['box'], c); s.add('part_center_link', o['link'], (0, *F['link'])); s.add('part_idler_arm', o['idler'], c * f)
    for i, (y, z) in enumerate(((.040, .028), (-.040, .028), (0, -.030))): scr(f'steering_box_{i+1}', 17, 12, 30, V(-F['x'] - .031, c[1] + y, c[2] + z), -X_)
    for i, y in enumerate((.022, -.022)): scr(f'idler_arm_{i+1}', 14, 10, 30, V(F['x'] + .031, c[1] + y, c[2]), X_)
    y, z = F['link']; [scr(f'center_link_{i+1}', 17, 12, 0, V(u * link_x(), y, z + .035), Z_, None, nut) for i, u in enumerate((-1, 1))]
    if F['front'] == 'arms': s.add('part_subframe', o['sub'], (0, YF, .30)); s.add('part_antiroll', o['arb'], (0, YF + .340, antiroll_z())); [scr(f'antiroll_{i+1}', 14, 10, 24, V(u * (F['x'] - .012), YF + .340 + v * .031, antiroll_z() - .0225), -Z_) for i, (u, v) in enumerate(((-1, 1), (-1, -1), (1, 1), (1, -1)))]
    C, (a, b, c_) = V(*F['tank'][0]), F['tank'][1]; [scr(f'tank_{i+1}', 14, 10, 28, C + V(a - .006, dy, -c_ - .004) * V(1, 1, 1) + V(-.03, 0, -.0015), -Z_) for i, dy in enumerate((-b * .5, b * .5))]
    s.empty('mount_exhaust_front', OUT[0]); s.empty('mount_exhaust_tip', None, None, xf(tip, td)); s.empty('mount_engine', None, None, xf(V(*ENGINE), Z_, (0, 1, 0)))
    x, y, z = F['spare']; M = xf((x, y, z), Z_) @ np.array([[0, 0, 1, 0], [0, 1, 0, 0], [-1, 0, 0, 0], [0, 0, 0, 1.]]); s.inst('part_wheel_spare', me['rim'], M); s.add('tire_spare', o['spare'].moved(M), None, 'part_wheel_spare', M); s.empty('mount_spare', (x, y, z)); return o
