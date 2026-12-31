"""Engine bay of the Quarry, everything but the four-cylinder: upright radiator with an electric fan, battery, brakes, bottles, fuse box, loom, hoses, brackets for the engine.
Places on the engine are given from the middle of the crankshaft: G(right, forward, up)."""
import common_bay as C, hauler_bay as HB
from common_bay import hose, uvfit
from hauler_bay import mv, turn, S_
from quarry_inner import WALL, FIRE, SUP, ZSH
from car import *
from kit import *
ZN, BL = 'steel_zinc', 'steel_black'; EN = V(*ENGINE); X_, Y_, Z_ = V(1, 0, 0), V(0, 1, 0), V(0, 0, 1); T = 'tape_black'; PB_ = 'plastic_black'
G = lambda x, y, z: EN + V(x, y, z)
ZS = FIT['slam_z'] - .020                                      # top of the slam panel
RC, RW, RH, RT = V(0, SUP - .020, .860), .255, .162, .042      # radiator: middle of the core, half width, half height, thickness
NECK_T, NECK_B = V(-.185, RC[1] - .030, RC[2] + RH + .026), V(-.228, RC[1] - .030, RC[2] - RH - .024)
FM = mv(V(.045, RC[1] - RT / 2 - .008, .872) - C.FAN); FANC = app(FM, [C.FAN])[0]
BAT = V(.430, 1.468, .845); SERVO = V(-.362, FIRE + .012, .955); WASH = V(-.462, 1.492, .860); TANK_ = V(.508, 1.150, 1.005); FUSE = V(-WALL + .004, 1.300, 1.010); HORN = V(-.400, SUP - .030, .800)
TOP, LOW_ = (G(-.1056, -.206, .2508), unit(V(-.97, 0, .24))), (G(-.176, .200, .117), unit(V(-.99, 0, .12)))                      # necks of the engine: thermostat, water pump
def radiator():
    for k, v in dict(RC=RC, RW=RW, RH=RH, RT=RT, SUP=SUP, NECK_T=NECK_T, NECK_B=NECK_B).items(): setattr(HB, k, v)
    return HB.radiator()
def battery():
    b, t, cl, leads, ends, c0, c1 = C.battery(); M = mv(BAT - V(.343, .906, .612)); mk = lambda m: m.moved(M); d = M[:3, 3]; t = mk(t)
    for y in (-.06, .06): p = BAT + V(0, y, 0); sweep(t, [V(WALL - .002, p[1], p[2] - .110), V(WALL - .004, p[1], p[2] - .010), p + V(-.080, 0, -.010)], [(-.012, -.0015), (.012, -.0015), (.012, .0015), (-.012, .0015)], Z_, mat=BL); tube(t, [V(WALL - .006, p[1], p[2] - .105), p + V(-.05, 0, -.012)], .006, 6, BL)
    return mk(b), t, mk(cl), {k: mk(q) for k, q in leads.items()}, {k: p + d for k, p in ends.items()}, c0 + d, c1 + d
def bottles(): a, w = C.bottles(); return a.moved(turn(TANK_, (.085, .862, .728), 90)), w.moved(turn(WASH, (-.432, 1.555, .560), 0))
def brakes(): m, r, c = C.brakes(); M = mv(SERVO - c); return m.moved(M), r.moved(M), SERVO
def fuse(): R = np.array([[0, 0, 1, 0], [0, 1, 0, 0], [-1, 0, 0, 0], [0, 0, 0, 1.]]); M = mv(FUSE) @ R @ mv(-V(-.605, .905, .741)); return C.fusebox().moved(M), M
HX2 = (.365, 1.045), (.310, 1.020)                             # where the heater hoses go through the bulkhead
def heater():
    """Two short hoses from the back of the head, round the distributor, through the bulkhead."""
    (a, az), (b, bz) = HX2; y = FIRE + .004
    m = hose([G(.060, -.225, .235), G(.062, -.252, .238), G(.110, -.290, .262), (.210, .872, 1.000), (.310, .880, 1.040), (a - .004, .874, az), (a, y + .012, az), (a, y, az)], .0105, n=24)
    return m.join(hose([G(-.020, -.225, .215), G(-.018, -.252, .217), G(.030, -.300, .222), (.130, .868, .948), (.235, .866, .990), (b - .006, .866, bz), (b, y + .012, bz), (b, y, bz)], .0105, n=26))
def loom():
    m = MB(); w = -WALL + .014; f = FIRE + .014
    tube(m, S_([(w + .02, 1.240, 1.045), (w, 1.17, 1.078), (w, 1.02, 1.084), (w + .02, .90, 1.086), (-.48, f, 1.094), (-.15, f, 1.096), (.15, f, 1.096), (.42, f, 1.094), (.53, .90, 1.086), (WALL - .014, 1.02, 1.084)], 44), .0085, 8, T)
    tube(m, S_([(w + .015, 1.360, 1.050), (w, 1.41, 1.076), (w, 1.50, 1.076), (w + .012, SUP - .030, 1.074), (-.50, SUP - .014, 1.078), (-.30, SUP - .012, 1.088), (0, SUP - .012, 1.090), (.35, SUP - .012, 1.088), (.48, SUP - .014, 1.080), (.52, SUP - .016, 1.070)], 40), .0078, 8, T)
    (ax, az), (bx, bz) = LAMPS; ya = float(FRONT(A([ax]), az)[0]) - .086; yb = float(FRONT(A([bx]), bz)[0]) - .060
    for s in (-1, 1): tube(m, S_([(s * .44, SUP - .014, 1.080), (s * .43, SUP - .006, 1.045), (s * .45, SUP + .040, 1.010), (s * (ax - .02), ya - .022, az + .012), (s * ax, ya - .014, az)], 14), .0042, 6, T); lathe(m, [(.026, 0), (.026, .012), (.021, .016), (0, .016)], 16, xf((s * ax, ya, az), -Y_), 'rubber'); tube(m, S_([(s * .45, SUP + .038, 1.012), (s * .60, SUP + .050, 1.055), (s * (bx - .05), yb - .02, bz + .03), (s * (bx - .04), yb, bz)], 12), .0032, 6, T)
    rbox(m, (WALL - .010, 1.030, 1.083), (.022, .034, .026), .004, 1, None, PB_)
    # to the engine: plug on the bulkhead, coil and backup lamps, alternator
    rbox(m, (.020, FIRE + .020, 1.045), (.052, .030, .038), .005, 2, None, PB_); tube(m, S_([(.020, f, 1.094), (.020, f + .006, 1.064)], 3), .0060, 7, T); tube(m, S_([(.030, FIRE + .034, 1.040), (.070, .872, 1.000), (.078, .866, .900), G(.060, -.330, .110), G(.055, -.335, .075)], 14), .0048, 7, T); rbox(m, G(.055, -.334, .066), (.020, .024, .018), .003, 1, None, PB_)
    tube(m, S_([(w, 1.440, 1.076), (-.520, 1.440, 1.040), (-.420, 1.425, .940), (-.315, 1.380, .840), G(-.215, .075, .060), G(-.180, .068, .030)], 18), .0045, 7, T); rbox(m, G(-.180, .070, .026), (.018, .018, .020), .003, 1, None, PB_)
    p = SERVO + V(-.050, .072, .058); tube(m, S_([p, p + V(.004, .016, .040), (-.300, .880, 1.130), (-.100, .872, 1.140), (.060, .880, 1.128), G(.130, -.275, .345), G(.150, -.215, .300)], 26), .0062, 8, 'rubber')          # servo, over the distributor to the manifold
    tube(m, S_([(-.215, FIRE + .004, 1.050), (-.210, FIRE + .030, 1.056), (-.050, .895, 1.118), (.130, .930, 1.105), G(.236, -.130, .345), G(.226, -.050, .315)], 22), .0036, 6, 'rubber'); tube(m, [G(.226, -.052, .316), G(.218, -.024, .304)], .0012, 5, 'steel_bare')      # throttle
    c = V(.194, .838, .998); lathe(m, [(.014, 0), (.014, .005), (.008, .012), (0, .012)], 12, xf(c - V(0, .006, -.002), Y_), 'rubber')                                                                          # clutch cable goes through here
    tube(m, S_([(-.140, FIRE + .004, 1.000), (-.142, FIRE + .026, .985), (-.125, .848, .880), (-.080, .790, .765), G(-.062, -.425, -.004)], 14), .0036, 6, 'rubber'); lathe(m, [(.011, 0), (.011, .005), (.006, .010), (0, .010)], 10, xf((-.140, FIRE + .002, 1.000), Y_), 'rubber')
    sweep(m, S_([(.376, .885, .600), (.340, .885, .605), (.230, .850, .640), G(.140, -.372, .012), G(.112, -.375, .004)], 10), [(-.007, -.0012), (.007, -.0012), (.007, .0012), (-.007, .0012)], X_, mat='copper')
    tube(m, S_([BAT + V(.060, -.100, -.070), BAT + V(.040, -.135, -.130), (.400, 1.300, .690), (.330, 1.180, .665), (.230, 1.060, .720), G(.140, -.190, .112), G(.118, -.196, .104)], 24), .0056, 7, 'cable_red')
    for y in (.96, 1.12, 1.46): rbox(m, (w + .001, y, 1.082 if y < 1.3 else 1.076), (.012, .026, .014), .003, 1, None, PB_)
    for x in (-.40, -.06, .22): rbox(m, (x, FIRE + .013, 1.095), (.024, .016, .022), .003, 1, None, PB_)
    return m
def stay():
    """Rod that holds the hood up, lying in its groove on the slam panel. Turns round its left end."""
    z = ZS + .0035; y = SUP + .0625; m = MB(); a = V(-.610, y, z); tube(m, S_([a + V(0, -.010, 0), a, a + V(.02, .001, 0), V(-.25, y, z), V(.080, y, z), V(.092, y, z + .005), V(.102, y, z)], 20), .0038, 7, ZN); rbox(m, a + V(0, 0, -.004), (.022, .026, .012), .003, 1, None, PB_); c = MB(); rbox(c, (.040, y, z - .002), (.016, .018, .016), .003, 1, None, PB_); return m, c, a
def mounts():
    """Arms from the frame to the right mount of the block and the foot of the gearbox; a hanger from the bulkhead to the mount on top of it."""
    m = MB(); x = FRAME['x']; pr = rpoly([(-.030, -.012, .005), (.030, -.012, .005), (.030, .012, .005), (-.030, .012, .005)], .1, arc=2); a = G(.196, .135, .060); f = G(.160, -.370, -.158)
    sweep(m, smooth_path([(x - .016, a[1] - .008, .590), (x - .070, a[1] - .006, .625), (a[0] + .050, a[1], a[2] - .030), a], n=11), pr, Z_, mat=BL, scale=np.linspace(1.3, .85, 11)); rbox(m, a, (.014, .062, .058), .003, 1, None, BL)
    # this one ends in a plate at the outer eye of the torque rod: the gearbox comes out to the rear and needs the room under itself
    sweep(m, smooth_path([(x - .016, f[1], .580), (x - .060, f[1], .575), (.262, f[1], .578)], n=7), pr, Z_, mat=BL, scale=np.linspace(1.25, .95, 7)); rbox(m, (.2565, f[1], .578), (.009, .064, .058), .003, 1, None, BL)
    for y, z in ((a[1] - .008, .590), (f[1], .580)):
        F_ = xf((x - .022, y, z), -X_, Y_); plate(m, rpoly([(-.055, -.042, .010), (.055, -.042, .010), (.055, .042, .010), (-.055, .042, .010)], .1), .005, (), F_, .001, BL); [hexhead(m, F_ @ xf((u, v, .005)), .014, .008, ZN, True) for u in (-.043, .043) for v in (-.030, .030)]
    k = G(.020, -.330, .125); y0 = FIRE + .003; sweep(m, smooth_path([(k[0], y0 + .004, .985), (k[0], y0 + .010, .920), (k[0], k[1] - .010, .866), (k[0], k[1], k[2] + .031)], n=9), rpoly([(-.030, -.004, .003), (.030, -.004, .003), (.030, .004, .003), (-.030, .004, .003)], .1, arc=2), Y_, mat=BL); rbox(m, (k[0], y0 + .003, .985), (.092, .006, .056), .003, 1, None, BL); [hexhead(m, xf((k[0] + u, y0 + .006, .985), Y_), .013, .007, ZN, False) for u in (-.034, .034)]
    lathe(m, [(0, -.004), (.006, -.004), (.006, .009), (.021, .009), (.022, .019), (0, .019)], 16, xf(k + V(0, 0, .010)), 'rubber'); return m          # high enough for the top of the gearbox to pass under it
def stickers():
    m = MB(); plate(m, rpoly([(-.055, -.014, .002), (.055, -.014, .002), (.055, .014, .002), (-.055, .014, .002)], .2), .0005, (), xf((.430, SUP + .112, ZS + .0003), Z_, -X_), .0001, 'label_vin', False); uvfit(m, .11, .028); return m
def make():
    f, bl = C.fan(); o = dict(rad=radiator(), fan=f.moved(FM), blades=bl.moved(FM), bat=battery(), bot=bottles(), brk=brakes(), fuse=fuse(), heat=heater(), loom=loom(), stay=stay(), mounts=mounts(), stick=stickers(), horn=C.horn().moved(mv(HORN - V(.300, 1.690, .435)))); r0, r1 = HOSE_TOP / 2 + .0032, HOSE_BOTTOM / 2 + .0032; (t, dt), (b, db) = TOP, LOW_
    o['top'] = hose([t, t + dt * .036, (-.205, 1.030, .985), (-.240, 1.130, 1.010), (-.246, 1.300, 1.035), (-.225, 1.430, 1.046), NECK_T - V(0, .046, 0), NECK_T - V(0, .004, 0)], r0, n=34); o['bottom'] = hose([b, b + db * .040, b + db * .066 + V(0, .016, -.012), (-.262, 1.452, .745), (-.240, 1.482, NECK_B[2] + .010), NECK_B - V(0, .040, 0), NECK_B - V(0, .004, 0)], r1, n=28); return o
def build(s, B):
    o = B.cached('bay', make, 'common_bay', 'common_inner', 'hauler_inner', 'hauler_bay', 'quarry_inner', 'quarry_bay'); scr = lambda *a, **k: B.screw(s, *a, **k)
    b, t, cl, leads, ends, c0, c1 = o['bat']; s.add('part_battery', b, BAT); s.add('body_battery_tray', t); s.add('part_battery_clamp', cl, BAT + V(0, 0, .182))
    for k in leads: sg = 1 if k == 'pos' else -1; s.add('part_battery_lead_' + k, leads[k], ends[k]); scr('battery_lead_%s_1' % k, 10, 6, 14, ends[k] + V(.011 * sg, .020, 0), V(sg, 0, 0), None, True)
    scr('battery_clamp_1', 10, 6, 0, c0, Z_, None, True); scr('battery_clamp_2', 10, 6, 0, c1, Z_, None, True); s.add('part_radiator', o['rad'], RC); s.add('part_fan', o['fan'], FANC); s.add('fan_blades', o['blades'], None, 'part_fan', xf(FANC, -Y_, X_)); s.add('part_hose_top', o['top'], (NECK_T + TOP[0]) / 2); s.add('part_hose_bottom', o['bottom'], (NECK_B + LOW_[0]) / 2)
    for i, (u, v) in enumerate(((-1, 1), (1, 1), (-1, -1), (1, -1))): scr(f'radiator_{i+1}', 13, 8, 20, V(u * (RW + .020), SUP - .0122, RC[2] + v * .10), -Y_)
    for i, (u, v) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1))): scr(f'fan_{i+1}', 0, 5, 12, FANC + V(u * .165 * .7071 * 1.08 * .97, -.0146, v * .165 * .7071 * .92 * .97), -Y_)
    s.add('part_coolant_tank', o['bot'][0], TANK_); s.add('part_washer_bottle', o['bot'][1], WASH); m, r, c = o['brk']; s.add('part_brake_servo', m, c); s.add('part_brake_reservoir', r, c + V(0, .148, .03)); f, M = o['fuse']; s.add('part_fuse_box', f, FUSE); s.fuse = M; s.add('part_loom', o['loom'], (0, FIRE + .02, 1.09)); s.add('part_horn', o['horn'], HORN); s.add('part_hose_heater', o['heat'], (.20, .87, .98)); s.add('hood_stay', o['stay'][0], o['stay'][2]); s.add('hood_stay_clip', o['stay'][1]); s.add('body_engine_mounts', o['mounts']); s.add('label_vin', o['stick'])
    for i, y in enumerate((-.086, .086)): scr(f'coolant_tank_{i+1}', 10, 6, 14, TANK_ + V(.030, y, .030), -X_)
    for i, x in enumerate((-.075, .075)): scr(f'brake_servo_{i+1}', 13, 8, 0, SERVO + V(x, .0395, -.078), Y_, None, True)
    for n, p, d, r in (('hose_top_1', NECK_T - V(0, .018, 0), Z_, HOSE_TOP / 2), ('hose_bottom_1', NECK_B - V(0, .018, 0), X_, HOSE_BOTTOM / 2), ('hose_top_2', TOP[0] + TOP[1] * .014, Z_, HOSE_TOP / 2), ('hose_bottom_2', LOW_[0] + LOW_[1] * .014, Z_, HOSE_BOTTOM / 2)): scr(n, 0, 5, 14, p + d * (r + .012), d)
