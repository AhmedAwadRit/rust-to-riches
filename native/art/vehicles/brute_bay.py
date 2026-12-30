"""Engine bay of the Brute, everything but the V8: low and wide, so the battery and the bottles sit in front of the spring towers. Works like hauler_bay.py.
Places on the engine are given as the engine shop writes them: E(x, up, back) from mount_engine."""
import common_bay as C
from common_bay import hose, uvfit
from brute_inner import WALL, FIRE, SUP, ZSH, LATCH
from car import *
from kit import *
ZN, BL = 'steel_zinc', 'steel_black'; EX, EY, EZ = ENGINE; X_, Y_, Z_ = V(1, 0, 0), V(0, 1, 0), V(0, 0, 1)
E = lambda x, up, back: V(EX + x, EY - back, EZ + up)
def mv(d): M = np.eye(4); M[:3, 3] = d; return M
def turn(at, frm, a):
    """Moves a piece drawn around `frm` to `at`, turned by a degrees about the vertical."""
    c, q = math.cos(math.radians(a)), math.sin(math.radians(a)); R = np.eye(4); R[:2, :2] = [[c, -q], [q, c]]; return mv(at) @ R @ mv(-A(frm))
S_ = lambda P, n: smooth_path(A([tuple(p) for p in P], float), n=n)
RC, RW, RH, RT = V(0, SUP - .046, .578), .284, .150, .042      # radiator: middle of the core, half width, half height, thickness
NECK_T, NECK_B = V(.205, RC[1] - .030, RC[2] + RH + .026), V(-.215, RC[1] - .030, RC[2] - RH - .024)
def radiator():
    """Brass core between two soldered tanks, in a black steel frame."""
    m = MB(); x, y, z = RC
    for s in (-1, 1): sheet(m, np.array([[[x + a, y + s * RT / 2, z + b] for b in (-RH, RH)] for a in (-RW + .012, RW - .012)]), V(0, s, 0), 0, 'rad_core')
    for d, h in ((RH + .026, .056), (-RH - .023, .050)): rbox(m, (x, y, z + d), (RW * 2 + .010, .062, h), .013, 3, None, BL); rbox(m, (x, y, z + d - np.sign(d) * (h / 2 + .001)), (RW * 2 + .022, .070, .007), .002, 1, None, BL)
    for s in (-1, 1): plate(m, rpoly([(-.034, -RH - .05, .006), (.034, -RH - .05, .006), (.034, RH + .05, .006), (-.034, RH + .05, .006)], .3), .003, (), np.array([[0, 0, s, x + s * (RW - .004)], [s, 0, 0, y], [0, 1, 0, z], [0, 0, 0, 1.]]), .0008, BL)
    for p, r in ((NECK_T, .0185), (NECK_B, .0205)): lathe(m, [(r + .004, -.002), (r + .002, .004), (r, .006), (r, .034), (r + .0015, .037), (r, .040), (r - .002, .040), (r - .002, .010)], 16, xf(p, -Y_), BL)
    p = V(-.12, y, z + RH + .054); lathe(m, [(.018, -.004), (.018, .008), (.026, .009), (.027, .012), (.027, .017), (.024, .021), (.010, .022), (.008, .025), (0, .025)], 20, xf(p), ZN); rbox(m, p + V(0, 0, .019), (.064, .016, .005), .002, 1, None, ZN); lathe(m, [(.0042, 0), (.0042, .022), (0, .022)], 8, xf(p + V(-.022, 0, .003), (-1, 0, 0)), 'brass')
    for s in (-1, 1): rbox(m, (s * (RW + .012), SUP - .010, z + .10), (.030, .004, .040), .001, 1, None, BL); rbox(m, (s * (RW + .012), SUP - .010, z - .05), (.030, .004, .040), .001, 1, None, BL)
    lathe(m, [(.010, 0), (.010, .010), (.005, .012), (.005, .020), (0, .020)], 10, xf((.20, y - .02, z - RH - .048), -Z_), 'brass'); return m
FC = E(0, .16, -.45)                                           # middle of the fan
def shroud():
    """Funnel from the core to the fan. The fan is taller than the core, so its ring stands out above and below."""
    m = MB(); n = 48; t = np.arange(n) / n * 2 * np.pi + np.pi / 4; y1 = RC[1] - RT / 2 - .002; a, b = RW - .014, RH - .004; c, s = np.cos(t), np.sin(t); k = np.minimum(a / np.maximum(np.abs(c), 1e-6), b / np.maximum(np.abs(s), 1e-6)); q = np.stack([RC[0] + c * k, 0 * t + y1, RC[2] + s * k], 1); out = np.stack([RC[0] + c * k + np.sign(c) * .012 * (np.abs(c * k) > a - 1e-6), 0 * t + y1, RC[2] + s * k + np.sign(s) * .010 * (np.abs(s * k) > b - 1e-6)], 1); r = .218; ring = lambda rr, y: np.stack([FC[0] + rr * c, 0 * t + y, FC[2] + rr * s], 1)
    sheet(m, rows(out, q, lerp(q, ring(r + .010, y1 - .036), .70) - V(0, .010, 0), ring(r + .006, y1 - .046), ring(r, y1 - .052), ring(r, y1 - .088), ring(r + .004, y1 - .090)), ('from', V(RC[0], y1 - .02, RC[2])), .0025, 'plastic_black', 40, cv=True); return m
BAT = V(.470, 1.705, .624); SERVO = V(-.462, FIRE + .012, .712); WASH = V(-.515, 1.735, .628); TANK_ = V(.545, 1.150, .738); FUSE = V(-WALL + .004, 1.325, .742); HORN = V(.470, SUP - .030, .545)
def battery():
    b, t, cl, leads, ends, c0, c1 = C.battery(); M = mv(BAT - V(.343, .906, .612)); mk = lambda m: m.moved(M); d = M[:3, 3]; t = mk(t); x = BAT[0]; bracket = MB()
    for y in (-.06, .06): sweep(bracket, [V(WALL - .002, BAT[1] + y, BAT[2] + .040), V(WALL - .004, BAT[1] + y, BAT[2] - .010), V(x - .08, BAT[1] + y, BAT[2] - .010)], [(-.012, -.0015), (.012, -.0015), (.012, .0015), (-.012, .0015)], V(0, 0, 1), mat=BL)
    return mk(b), t.join(bracket), mk(cl), {k: mk(q) for k, q in leads.items()}, {k: p + d for k, p in ends.items()}, c0 + d, c1 + d
def bottles():
    a, w = C.bottles(); return a.moved(turn(TANK_, (.085, .862, .728), 90)), w.moved(turn(WASH, (-.432, 1.555, .560), 0))
def brakes():
    m, r, c = C.brakes(); M = mv(SERVO - c); return m.moved(M), r.moved(M), SERVO
def fuse():
    """The box of the shared bay, hung on the left wall."""
    c = V(-.605, .905, .741); R = np.array([[0, 0, 1, 0], [0, 1, 0, 0], [-1, 0, 0, 0], [0, 0, 0, 1.]]); M = mv(FUSE) @ R @ mv(-c); return C.fusebox().moved(M), M
HEAT = V(.300, FIRE + .004, .806), V(.352, FIRE + .004, .780)  # where the heater hoses go through the firewall
def heater():
    """Supply from the back of the manifold, return along the valve cover to the water pump."""
    h, k = HEAT; a = hose([E(.100, .330, -.178), E(.100, .331, -.12), E(.103, .338, 0), E(.120, .352, .13), (.215, .985, .812), (.285, .920, .812), h + V(0, .031, 0), h], .0105, n=28); b = hose([k, k + V(0, .036, 0), (.388, .945, .786), (.408, 1.060, .796), (.412, 1.270, .798), (.408, 1.430, .772), (.375, 1.525, .690), E(.280, .150, -.316), E(.200, .141, -.309), E(.142, .140, -.308)], .0105, n=34)
    for y in (1.10, 1.28): rbox(b, (.411, y, .797), (.028, .012, .030), .004, 1, None, 'plastic_black')
    return a.join(b)
COIL = .106, .152                                              # how far back the coil's two terminals are, at (.095, .320)
CLUTCH = E(-.233, .156, .348)                                  # end of the sleeve on the engine's piece of the clutch cable
CLUTCH_FW = V(-.262, FIRE + .003, .612)                        # ... and its way through the firewall
THROTTLE_FW = V(-.262, FIRE + .004, .800)
def loom():
    m = MB(); T = 'tape_black'; w = -WALL + .014; f = FIRE + .014
    tube(m, S_([(w + .02, 1.285, .775), (w, 1.21, .812), (w, 1.03, .822), (w + .03, .935, .842), (-.50, f, .852), (-.15, f, .856), (.15, f, .856), (.45, f, .850), (.55, .930, .838), (WALL - .014, 1.00, .824)], 44), .0085, 8, T)
    y = SUP + .030; tube(m, S_([(w + .015, 1.37, .775), (w, 1.46, .806), (w, 1.64, .800), (w + .012, 1.76, .770), (-.525, SUP - .030, .712), (-.485, SUP + .004, .690), (-.440, y, .690), (-.330, y + .004, .744), (0, y + .004, .750), (.330, y + .004, .744), (.440, y, .700), (.500, y + .010, .694)], 50), .0078, 8, T)
    (ax, az), _ = LAMPS; yl = float(FRONT(ax, az)) - .098
    for s in (-1, 1): tube(m, S_([(s * .440, y, .696), (s * .490, y + .050, .700), (s * .560, y + .16, .672), (s * (ax - .008), yl - .065, az + .008), (s * ax, yl - .012, az)], 16), .0042, 6, T); lathe(m, [(.026, 0), (.026, .012), (.021, .016), (0, .016)], 16, xf((s * ax, yl, az), -Y_), 'rubber')
    # to the engine: plug on the bulkhead, coil, alternator, switch of the backup lamps
    rbox(m, (.040, FIRE + .020, .816), (.052, .030, .038), .005, 2, None, 'plastic_black'); tube(m, S_([(.040, f, .855), (.040, f + .006, .830)], 3), .0060, 7, T); tube(m, S_([(.045, FIRE + .034, .814), (.070, .925, .818), (.110, 1.000, .814), E(.144, .374, .150), E(.140, .345, .131), E(.128, .330, .129)], 16), .0048, 7, T)
    for q in COIL: tube(m, S_([E(.130, .333, .129), E(.120, .325, lerp(.129, q, .6)), E(.110, .320, q), E(.098, .320, q)], 9), .0020, 5, 'cable_black'); tube(m, [E(.112, .320, q), E(.096, .320, q)], .0042, 8, 'rubber')
    tube(m, S_([(w, 1.50, .806), (-.560, 1.515, .796), (-.450, 1.525, .760), (-.320, 1.505, .715), E(-.215, .262, -.235), E(-.200, .250, -.252)], 18), .0045, 7, T); tube(m, S_([(-.150, f, .855), (-.170, f, .790), (-.225, f, .690), (-.236, FIRE + .010, .600), (-.232, .872, .500), (-.180, .770, .425), (-.120, .690, .404), E(-.097, -.030, .588)], 22), .0036, 6, T)
    p = SERVO + V(-.050, .072, .058); tube(m, S_([p, p + V(.010, .030, .032), (-.400, 1.010, .832), E(-.185, .420, .235), E(-.125, .350, .170), E(-.075, .305, .140), E(-.032, .283, .118), E(-.022, .280, .094)], 24), .0080, 8, 'rubber')      # servo; round the distributor
    h = THROTTLE_FW; tube(m, S_([h, h + V(.003, .031, 0), E(-.170, .395, .220), E(-.095, .350, .080), E(-.081, .334, .000), E(-.080, .332, -.030)], 18), .0036, 6, 'rubber'); tube(m, [E(-.080, .332, -.028), E(-.080, .332, -.060)], .0012, 5, 'steel_bare')                    # throttle
    d, c = CLUTCH, CLUTCH_FW; tube(m, S_([d, d + V(-.010, -.008, .010), c + V(.002, .010, -.002), c], 6), .0048, 7, 'rubber'); lathe(m, [(.012, 0), (.012, .006), (.007, .012), (0, .012)], 12, xf(c, Y_), 'rubber')
    g = E(.168, .062, .274); sweep(m, S_([(.402, .985, .322), (.378, .985, .345), (.300, .985, .430), g + V(.030, -.006, -.010), g], 10), [(-.007, -.0012), (.007, -.0012), (.007, .0012), (-.007, .0012)], X_, mat='copper')
    tube(m, S_([(BAT[0] - .040, BAT[1] + .104, BAT[2] - .068), (.402, 1.800, .520), (.374, 1.715, .470), (.366, 1.520, .420), (.340, 1.330, .372), E(.225, -.085, .060), E(.196, -.082, .108), E(.190, -.080, .126)], 26), .0056, 7, 'cable_red'); lathe(m, [(.0085, 0), (.0085, .003), (.004, .003)], 10, xf(E(.190, -.080, .133), Y_), 'copper')
    for q in (1.10, 1.56): rbox(m, (w + .001, q, .814 if q < 1.4 else .803), (.012, .026, .014), .003, 1, None, 'plastic_black')
    for x in (-.40, -.10, .28): rbox(m, (x, FIRE + .013, .855), (.024, .016, .022), .003, 1, None, 'plastic_black')
    return m
STAY = 2.060, FIT['slam_z'] - .027                             # the rod that holds the hood lies here, on the cover in front of the radiator
def stay():
    """Rod that holds the hood up, lying in its clip on the cover. Turns round its left end."""
    y, z = STAY; m = MB(); a = V(-.590, y - .010, z + .010); tube(m, S_([a + V(0, -.012, 0), a, a + V(.02, .002, 0), V(-.25, y, z + .010), V(.180, y, z + .010), V(.192, y, z + .004), V(.202, y, z + .010)], 20), .0040, 7, ZN); rbox(m, a + V(0, -.002, -.004), (.022, .028, .012), .003, 1, None, 'plastic_black'); c = MB(); rbox(c, (.140, y, z + .006), (.016, .018, .018), .003, 1, None, 'plastic_black'); return m, c, a
def stickers():
    m = MB(); M = xf((.42, SUP + .078, FIT['slam_z'] - .0265), Z_, (-1, 0, 0)); plate(m, rpoly([(-.055, -.014, .002), (.055, -.014, .002), (.055, .014, .002), (-.055, .014, .002)], .2), .0005, (), M, .0001, 'label_vin', False); uvfit(m, .11, .028); return m
def make():
    o = dict(rad=radiator(), shroud=shroud(), bat=battery(), bot=bottles(), brk=brakes(), fuse=fuse(), heat=heater(), loom=loom(), stay=stay(), mounts=__import__('common_frame').engine_mounts(), stick=stickers()); h = C.horn(); o['horn'] = h.moved(mv(HORN - V(.300, 1.690, .435)))
    t = E(0, .34, -.29); b = E(-.11, .07, -.33); r0, r1 = HOSE_TOP / 2 + .0032, HOSE_BOTTOM / 2 + .0032
    o['top'] = hose([t + V(0, .002, 0), t + V(0, .034, .004), t + V(.030, .066, .034), (.105, 1.645, .826), (.170, 1.690, .806), NECK_T - V(0, .046, -.006), NECK_T - V(0, .004, 0)], r0, n=30); o['bottom'] = hose([b + V(-.002, 0, 0), b + V(-.035, .001, -.010), b + V(-.105, .010, -.030), (-.264, 1.630, .425), (-.246, 1.700, NECK_B[2] - .002), NECK_B - V(0, .036, 0), NECK_B - V(0, .004, 0)], r1, n=30); return o
def build(s, B):
    o = B.cached('bay', make, 'common_bay', 'common_inner', 'common_wheels', 'brute_inner', 'brute_bay', 'common_frame'); scr = lambda *a, **k: B.screw(s, *a, **k)
    b, t, cl, leads, ends, c0, c1 = o['bat']; s.add('part_battery', b, BAT); s.add('body_battery_tray', t); s.add('part_battery_clamp', cl, BAT + V(0, 0, .182))
    for k in leads: sg = 1 if k == 'pos' else -1; s.add('part_battery_lead_' + k, leads[k], ends[k]); scr('battery_lead_%s_1' % k, 10, 6, 14, ends[k] + V(.011 * sg, .020, 0), V(sg, 0, 0), None, True)
    scr('battery_clamp_1', 10, 6, 0, c0, Z_, None, True); scr('battery_clamp_2', 10, 6, 0, c1, Z_, None, True); s.add('part_radiator', o['rad'], RC); s.add('part_fan_shroud', o['shroud'], V(0, RC[1] - .06, RC[2])); s.add('part_hose_top', o['top'], (NECK_T + E(0, .34, -.29)) / 2); s.add('part_hose_bottom', o['bottom'], (NECK_B + E(-.11, .07, -.33)) / 2)
    for i, (u, v) in enumerate(((-1, .10), (1, .10), (-1, -.05), (1, -.05))): scr(f'radiator_{i+1}', 13, 8, 20, V(u * (RW + .012), SUP - .0122, RC[2] + v), -Y_); scr(f'fan_shroud_{i+1}', 10, 6, 14, V(u * (RW - .040), RC[1] - RT / 2 - .012, RC[2] + np.sign(v) * (RH - .020)), -Y_)
    s.add('part_coolant_tank', o['bot'][0], TANK_); s.add('part_washer_bottle', o['bot'][1], WASH); m, r, c = o['brk']; s.add('part_brake_servo', m, c); s.add('part_brake_reservoir', r, c + V(0, .148, .03)); f, M = o['fuse']; s.add('part_fuse_box', f, FUSE); s.fuse = M; s.add('part_loom', o['loom'], (0, FIRE + .02, .85)); s.add('part_horn', o['horn'], HORN); s.add('part_hose_heater', o['heat'], (.38, 1.10, .79)); s.add('hood_stay', o['stay'][0], o['stay'][2]); s.add('hood_stay_clip', o['stay'][1]); s.add('body_engine_mounts', o['mounts']); s.add('label_vin', o['stick'])
    for i, y in enumerate((-.086, .086)): scr(f'coolant_tank_{i+1}', 10, 6, 14, TANK_ + V(.030, y, .030), -X_)
    for i, x in enumerate((-.075, .075)): scr(f'brake_servo_{i+1}', 13, 8, 0, SERVO + V(x, .0395, -.078), Y_, None, True)
    for n, p, r in (('hose_top_1', NECK_T - V(0, .018, 0), HOSE_TOP / 2 + .0032), ('hose_bottom_1', NECK_B - V(0, .018, 0), HOSE_BOTTOM / 2 + .0032)): scr(n, 0, 5, 14, p + V(r + .0088, 0, 0), X_)
    scr('hose_top_2', 0, 5, 14, E(HOSE_TOP / 2 + .012, .34, -.306), X_); scr('hose_bottom_2', 0, 5, 14, E(-.126, .07 + .012 + HOSE_BOTTOM / 2, -.33), Z_)
