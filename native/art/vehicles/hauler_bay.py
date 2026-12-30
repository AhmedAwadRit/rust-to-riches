"""Engine bay of the Hauler, everything but the V8: upright radiator with its shroud, battery, brakes, bottles, fuse box, loom, hoses, brackets for the engine.
Places on the engine are given as the engine shop writes them: E(x, up, back) from mount_engine."""
import common_bay as C
from common_bay import hose, uvfit
from hauler_inner import WALL, FIRE, SUP, ZSH
from common_wheels import solid
from car import *
from kit import *
ZN, BL = 'steel_zinc', 'steel_black'; EX, EY, EZ = ENGINE; X_, Y_, Z_ = V(1, 0, 0), V(0, 1, 0), V(0, 0, 1)
E = lambda x, up, back: V(EX + x, EY - back, EZ + up)
def mv(d): M = np.eye(4); M[:3, 3] = d; return M
def turn(at, frm, a):
    """Moves a piece drawn around `frm` to `at`, turned by a degrees about the vertical."""
    c, q = math.cos(math.radians(a)), math.sin(math.radians(a)); R = np.eye(4); R[:2, :2] = [[c, -q], [q, c]]; return mv(at) @ R @ mv(-A(frm))
S_ = lambda P, n: smooth_path(A([tuple(p) for p in P], float), n=n)
RC, RW, RH, RT = V(0, SUP - .044, .820), .305, .172, .042      # radiator: middle of the core, half width, half height, thickness
NECK_T, NECK_B = V(.215, RC[1] - .030, RC[2] + RH + .026), V(-.235, RC[1] - .030, RC[2] - RH - .024)
def radiator():
    """Brass core between two soldered tanks, in a black steel frame."""
    m = MB(); x, y, z = RC
    for s in (-1, 1): sheet(m, np.array([[[x + a, y + s * RT / 2, z + b] for b in (-RH, RH)] for a in (-RW + .012, RW - .012)]), V(0, s, 0), 0, 'rad_core')
    for d, h in ((RH + .026, .056), (-RH - .023, .050)): rbox(m, (x, y, z + d), (RW * 2 + .010, .062, h), .013, 3, None, BL); rbox(m, (x, y, z + d - np.sign(d) * (h / 2 + .001)), (RW * 2 + .022, .070, .007), .002, 1, None, BL)
    for s in (-1, 1): plate(m, rpoly([(-.034, -RH - .05, .006), (.034, -RH - .05, .006), (.034, RH + .05, .006), (-.034, RH + .05, .006)], .3), .003, (), np.array([[0, 0, s, x + s * (RW - .004)], [s, 0, 0, y], [0, 1, 0, z], [0, 0, 0, 1.]]), .0008, BL)
    for p, r in ((NECK_T, .0185), (NECK_B, .0205)): lathe(m, [(r + .004, -.002), (r + .002, .004), (r, .006), (r, .034), (r + .0015, .037), (r, .040), (r - .002, .040), (r - .002, .010)], 16, xf(p, -Y_), BL)
    p = V(-.12, y, z + RH + .054); lathe(m, [(.018, -.004), (.018, .008), (.026, .009), (.027, .012), (.027, .017), (.024, .021), (.010, .022), (.008, .025), (0, .025)], 20, xf(p), ZN); rbox(m, p + V(0, 0, .019), (.064, .016, .005), .002, 1, None, ZN); lathe(m, [(.0042, 0), (.0042, .022), (0, .022)], 8, xf(p + V(-.022, 0, .003), (-1, 0, 0)), 'brass')
    for s in (-1, 1): rbox(m, (s * (RW + .012), SUP - .010, z + .10), (.030, .004, .040), .001, 1, None, BL); rbox(m, (s * (RW + .012), SUP - .010, z - .10), (.030, .004, .040), .001, 1, None, BL)
    lathe(m, [(.010, 0), (.010, .010), (.005, .012), (.005, .020), (0, .020)], 10, xf((.20, y - .02, z - RH - .048), -Z_), 'brass'); return m
FC = E(0, .16, -.45)                                           # middle of the fan
def shroud():
    """Funnel from the core to the fan."""
    m = MB(); n = 48; t = np.arange(n) / n * 2 * np.pi + np.pi / 4; y1 = RC[1] - RT / 2 - .002; a, b = RW - .014, RH - .004; c, s = np.cos(t), np.sin(t); k = np.minimum(a / np.maximum(np.abs(c), 1e-6), b / np.maximum(np.abs(s), 1e-6)); q = np.stack([RC[0] + c * k, 0 * t + y1, RC[2] + s * k], 1); out = np.stack([RC[0] + c * k + np.sign(c) * .012 * (np.abs(c * k) > a - 1e-6), 0 * t + y1, RC[2] + s * k + np.sign(s) * .010 * (np.abs(s * k) > b - 1e-6)], 1); r = .224; ring = lambda rr, y: np.stack([FC[0] + rr * c, 0 * t + y, FC[2] + rr * s], 1)
    sheet(m, rows(out, q, lerp(q, ring(r + .02, y1 - .036), .75) - V(0, .006, 0), ring(r + .008, y1 - .044), ring(r, y1 - .050), ring(r, y1 - .088), ring(r + .004, y1 - .090)), ('from', V(RC[0], y1 - .02, RC[2])), .0025, 'plastic_black', 40, cv=True); return m
BAT = V(.512, 2.055, .800); SERVO = V(-.445, FIRE + .012, .945); WASH = V(-.520, 2.075, .880); TANK_ = V(.572, 1.420, .965); FUSE = V(-WALL + .004, 1.480, .945); HORN = V(-.42, SUP - .030, .66)
def battery():
    b, t, cl, leads, ends, c0, c1 = C.battery(); M = mv(BAT - V(.343, .906, .612)); mk = lambda m: m.moved(M); d = M[:3, 3]; t = mk(t); x = BAT[0]; bracket = MB()
    for y in (-.06, .06): sweep(bracket, [V(WALL - .002, BAT[1] + y, BAT[2] - .110), V(WALL - .004, BAT[1] + y, BAT[2] - .010), V(x - .08, BAT[1] + y, BAT[2] - .010)], [(-.012, -.0015), (.012, -.0015), (.012, .0015), (-.012, .0015)], V(0, 0, 1), mat=BL); tube(bracket, [V(WALL - .006, BAT[1] + y, BAT[2] - .105), V(x - .05, BAT[1] + y, BAT[2] - .012)], .006, 6, BL)
    return mk(b), t.join(bracket), mk(cl), {k: mk(q) for k, q in leads.items()}, {k: p + d for k, p in ends.items()}, c0 + d, c1 + d
def bottles():
    a, w = C.bottles(); return a.moved(turn(TANK_, (.085, .862, .728), 90)), w.moved(turn(WASH, (-.432, 1.555, .560), 0))
def brakes():
    m, r, c = C.brakes(); M = mv(SERVO - c); return m.moved(M), r.moved(M), SERVO
def fuse():
    """The box of the shared bay, hung on the left wall."""
    c = V(-.605, .905, .741); R = np.array([[0, 0, 1, 0], [0, 1, 0, 0], [-1, 0, 0, 0], [0, 0, 0, 1.]]); M = mv(FUSE) @ R @ mv(-c); return C.fusebox().moved(M), M
def heater():
    """Supply from the back of the manifold, return along the valve cover to the water pump."""
    a = hose([E(.100, .330, -.178), E(.100, .331, -.12), E(.103, .336, 0), E(.120, .350, .13), (.215, 1.330, .985), (.290, 1.235, 1.008), (.300, FIRE + .035, 1.010), (.300, FIRE + .004, 1.010)], .0105, n=28); b = hose([(.352, FIRE + .004, .985), (.352, FIRE + .040, .985), (.392, 1.290, .972), (.418, 1.42, .958), (.422, 1.62, .940), (.412, 1.780, .885), (.372, 1.880, .790), E(.280, .150, -.316), E(.200, .141, -.309), E(.142, .140, -.308)], .0105, n=34)
    for y in (1.45, 1.63): rbox(b, (.421, y, .952), (.028, .012, .030), .004, 1, None, 'plastic_black')
    return a.join(b)
CLUTCH = E(-.233, .156, .348)                                  # end of the sleeve on the engine's piece of the clutch cable
def loom():
    m = MB(); T = 'tape_black'; w = -WALL + .014; f = FIRE + .014
    tube(m, S_([(w + .02, 1.44, .985), (w, 1.36, 1.035), (w, 1.24, 1.045), (w + .03, 1.19, 1.048), (-.50, f, 1.062), (-.15, f, 1.064), (.15, f, 1.064), (.45, f, 1.058), (.60, 1.20, 1.045), (WALL - .014, 1.28, 1.040)], 44), .0085, 8, T)
    tube(m, S_([(w + .015, 1.53, .985), (w, 1.62, 1.030), (w, 1.90, 1.022), (w, 2.10, 1.010), (w + .02, SUP - .020, 1.000), (-.52, SUP - .014, 1.012), (-.30, SUP - .012, 1.026), (0, SUP - .012, 1.028), (.35, SUP - .012, 1.026), (.52, SUP - .014, 1.012), (.60, SUP - .016, .990)], 46), .0078, 8, T)
    for s in (-1, 1): (ax, az), _ = LAMPS; tube(m, S_([(s * .56, SUP - .014, 1.005), (s * .545, SUP - .004, .960), (s * .565, SUP + .05, .930), (s * (ax - .01), 2.385, az + .010), (s * ax, 2.405, az)], 14), .0042, 6, T); lathe(m, [(.026, 0), (.026, .012), (.021, .016), (0, .016)], 16, xf((s * ax, 2.424, az), -Y_), 'rubber')
    # to the engine: plug on the bulkhead, coil, alternator, switch of the backup lamps
    rbox(m, (.040, FIRE + .020, 1.020), (.052, .030, .038), .005, 2, None, 'plastic_black'); tube(m, S_([(.040, f, 1.062), (.040, f + .006, 1.035)], 3), .0060, 7, T); tube(m, S_([(.045, FIRE + .034, 1.018), (.060, 1.255, 1.012), (.078, 1.36, .955), E(.082, .325, .140), E(.082, .306, .129)], 14), .0048, 7, T)
    for q in (.113, .145): tube(m, S_([E(.082, .322, .136), E(.088, .318, q), E(.082, .308, q)], 5), .0020, 5, 'cable_black')
    tube(m, S_([(w, 1.92, 1.022), (-.560, 1.93, 1.000), (-.420, 1.90, .930), (-.300, 1.862, .862), E(-.215, .262, -.235), E(-.200, .250, -.252)], 18), .0045, 7, T); tube(m, S_([(-.150, f, 1.064), (-.160, f, .980), (-.158, FIRE + .012, .860), (-.150, 1.120, .700), (-.135, 1.060, .590), E(-.097, -.030, .588)], 16), .0036, 6, T)
    p = SERVO + V(-.050, .072, .058); tube(m, S_([p, p + V(.010, .030, .035), (-.330, 1.315, 1.045), E(-.185, .425, .235), E(-.125, .350, .170), E(-.075, .305, .140), E(-.032, .283, .118), E(-.022, .280, .094)], 24), .0080, 8, 'rubber')      # servo; round the distributor
    tube(m, S_([(-.265, FIRE + .004, 1.020), (-.262, FIRE + .035, 1.020), E(-.170, .400, .220), E(-.095, .350, .080), E(-.081, .334, .000), E(-.080, .332, -.030)], 18), .0036, 6, 'rubber'); tube(m, [E(-.080, .332, -.028), E(-.080, .332, -.060)], .0012, 5, 'steel_bare')                    # throttle
    d = CLUTCH; tube(m, S_([d, d + V(-.012, -.030, .022), (-.292, FIRE + .030, .795), (-.300, FIRE + .003, .800)], 8), .0048, 7, 'rubber'); lathe(m, [(.012, 0), (.012, .006), (.007, .012), (0, .012)], 12, xf((-.300, FIRE + .004, .800), Y_), 'rubber')
    g = E(.168, .062, .274); sweep(m, S_([(.402, 1.235, .555), (.375, 1.235, .580), (.300, 1.290, .610), g + V(.030, -.006, -.010), g], 10), [(-.007, -.0012), (.007, -.0012), (.007, .0012), (-.007, .0012)], X_, mat='copper')
    tube(m, S_([(.412, 2.140, .720), (.405, 2.060, .600), (.392, 1.860, .548), (.350, 1.640, .520), E(.225, -.085, .060), E(.196, -.082, .108), E(.190, -.080, .126)], 24), .0056, 7, 'cable_red'); lathe(m, [(.0085, 0), (.0085, .003), (.004, .003)], 10, xf(E(.190, -.080, .133), Y_), 'copper')
    for y in (1.30, 1.74, 2.00): rbox(m, (w + .001, y, 1.034), (.012, .026, .014), .003, 1, None, 'plastic_black')
    for x in (-.40, -.10, .28): rbox(m, (x, FIRE + .013, 1.063), (.024, .016, .022), .003, 1, None, 'plastic_black')
    return m
def stay():
    """Rod that holds the hood up, lying in its clip on the slam panel. Turns round its left end."""
    z = 1.046; m = MB(); a = V(-.700, 2.335, z + .010); tube(m, S_([a + V(0, -.012, 0), a, a + V(.02, .002, 0), V(-.30, 2.345, z + .010), V(.060, 2.345, z + .010), V(.072, 2.345, z + .004), V(.082, 2.345, z + .010)], 20), .0040, 7, ZN); rbox(m, a + V(0, -.002, -.004), (.022, .028, .012), .003, 1, None, 'plastic_black'); c = MB(); rbox(c, (.020, 2.345, z + .006), (.016, .018, .018), .003, 1, None, 'plastic_black'); return m, c, a
def mounts():
    """Brackets on the frame for the rubber mounts of the engine."""
    m = MB(); x = FRAME['x']
    for s in (-1, 1):
        sweep(m, [(s * (x - .014), EY, .515), (s * .330, EY, .522), (s * .255, EY, EZ - .044), (s * .185, EY, EZ - .0392)], rpoly([(-.045, -.016, .005), (.045, -.016, .005), (.045, .016, .005), (-.045, .016, .005)], .1, arc=2), Z_, mat=BL, scale=np.stack([[1.5, 1.2, 1, .9], [2.6, 1.5, .9, .7]], 1)); F_ = xf((s * (x - .024), EY, .512), (-s, 0, 0), Y_); plate(m, rpoly([(-.082, -.055, .012), (.082, -.055, .012), (.082, .055, .012), (-.082, .055, .012)], .1), .005, (), F_, .001, BL)
        for u in (-.068, .068): [hexhead(m, F_ @ xf((u, v, .005)), .015, .009, ZN, True) for v in (-.036, .036)]
    return m
def stickers():
    m = MB(); M = xf((.42, 2.355, 1.0465), Z_, (-1, 0, 0)); plate(m, rpoly([(-.055, -.014, .002), (.055, -.014, .002), (.055, .014, .002), (-.055, .014, .002)], .2), .0005, (), M, .0001, 'label_vin', False); uvfit(m, .11, .028); return m
def make():
    o = dict(rad=radiator(), shroud=shroud(), bat=battery(), bot=bottles(), brk=brakes(), fuse=fuse(), heat=heater(), loom=loom(), stay=stay(), mounts=mounts(), stick=stickers()); h = C.horn(); o['horn'] = h.moved(mv(HORN - V(.300, 1.690, .435)))
    t = E(0, .34, -.29); b = E(-.11, .07, -.33); r0, r1 = HOSE_TOP / 2 + .0032, HOSE_BOTTOM / 2 + .0032
    o['top'] = hose([t + V(0, .002, 0), t + V(0, .035, .002), t + V(.030, .085, .040), (.120, 2.035, 1.022), (.190, 2.075, 1.026), NECK_T - V(0, .040, 0), NECK_T - V(0, .004, 0)], r0, n=30); o['bottom'] = hose([b + V(-.002, 0, 0), b + V(-.035, .001, -.010), b + V(-.120, .010, -.034), (-.292, 1.990, .610), (-.268, 2.060, NECK_B[2] - .002), NECK_B - V(0, .040, 0), NECK_B - V(0, .004, 0)], r1, n=30); return o
def build(s, B):
    o = B.cached('bay', make, 'common_bay', 'common_inner', 'common_wheels', 'hauler_inner', 'hauler_bay'); scr = lambda *a, **k: B.screw(s, *a, **k)
    b, t, cl, leads, ends, c0, c1 = o['bat']; s.add('part_battery', b, BAT); s.add('body_battery_tray', t); s.add('part_battery_clamp', cl, BAT + V(0, 0, .182))
    for k in leads: sg = 1 if k == 'pos' else -1; s.add('part_battery_lead_' + k, leads[k], ends[k]); scr('battery_lead_%s_1' % k, 10, 6, 14, ends[k] + V(.011 * sg, .020, 0), V(sg, 0, 0), None, True)
    scr('battery_clamp_1', 10, 6, 0, c0, Z_, None, True); scr('battery_clamp_2', 10, 6, 0, c1, Z_, None, True); s.add('part_radiator', o['rad'], RC); s.add('part_fan_shroud', o['shroud'], V(0, RC[1] - .06, RC[2])); s.add('part_hose_top', o['top'], (NECK_T + E(0, .34, -.29)) / 2); s.add('part_hose_bottom', o['bottom'], (NECK_B + E(-.11, .07, -.33)) / 2)
    for i, (u, v) in enumerate(((-1, 1), (1, 1), (-1, -1), (1, -1))): scr(f'radiator_{i+1}', 13, 8, 20, V(u * (RW + .012), SUP - .0122, RC[2] + v * .10), -Y_); scr(f'fan_shroud_{i+1}', 10, 6, 14, V(u * (RW - .040), RC[1] - RT / 2 - .012, RC[2] + v * (RH - .020)), -Y_)
    s.add('part_coolant_tank', o['bot'][0], TANK_); s.add('part_washer_bottle', o['bot'][1], WASH); m, r, c = o['brk']; s.add('part_brake_servo', m, c); s.add('part_brake_reservoir', r, c + V(0, .148, .03)); f, M = o['fuse']; s.add('part_fuse_box', f, FUSE); s.fuse = M; s.add('part_loom', o['loom'], (0, FIRE + .02, 1.05)); s.add('part_horn', o['horn'], HORN); s.add('part_hose_heater', o['heat'], (.38, 1.45, .97)); s.add('hood_stay', o['stay'][0], o['stay'][2]); s.add('hood_stay_clip', o['stay'][1]); s.add('body_engine_mounts', o['mounts']); s.add('label_vin', o['stick'])
    for i, y in enumerate((-.086, .086)): scr(f'coolant_tank_{i+1}', 10, 6, 14, TANK_ + V(.030, y, .030), -X_)
    for i, x in enumerate((-.075, .075)): scr(f'brake_servo_{i+1}', 13, 8, 0, SERVO + V(x, .0395, -.078), Y_, None, True)
    for n, p, r in (('hose_top_1', NECK_T - V(0, .018, 0), HOSE_TOP / 2 + .0032), ('hose_bottom_1', NECK_B - V(0, .018, 0), HOSE_BOTTOM / 2 + .0032)): scr(n, 0, 5, 14, p + V(r + .0088, 0, 0), X_)
    scr('hose_top_2', 0, 5, 14, E(HOSE_TOP / 2 + .012, .34, -.306), X_); scr('hose_bottom_2', 0, 5, 14, E(-.126, .07 + .012 + HOSE_BOTTOM / 2, -.33), Z_)
