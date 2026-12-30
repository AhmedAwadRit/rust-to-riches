"""Last stage of the Nonna: loose fasteners, clips, empties that say where things go, collision shapes. All places are this car's own; the patterns are those of common_finish."""
import common_bay as B
from common_finish import hull, box
from common_wheels import CF, CR, FACE_X, caliper
import nonna_bay as Y
import nonna_chassis as C
import nonna_dash as D
from nonna_inner import FL, LEDGE, WL, rim, shelf_y
from nonna_shape import SCREEN, screen_loop, smooth_side, RAIL_ROOF, ROOF, H, RW, WS, FRONT, REAR, hood_outline, hatch_loop, HOOD, HATCH, door_loop, SIDE
from nonna_numbers import *
from kit import *
X_, Y_, Z_ = V(1, 0, 0), V(0, 1, 0), V(0, 0, 1); F_ = V(-1, 1, 1)
def fasteners(s, screw):
    _, CM = caliper(); SM, SL = s.strut; K9 = lambda p: A(p) * .94 + V(FACE_X * .06, 0, 0)          # discs, calipers and drums are the Pico's, 6 % smaller
    for k, c, right in (('fr', CF, 1), ('fl', CF * F_, 0), ('rr', CR, 1), ('rl', CR * F_, 0)):
        g = V(1, 1, 1) if right else F_; front = k[0] == 'f'; K = ('knuckle_' if front else 'carrier_') + k; put = lambda fid, af, d, L, p, n, parent=K, nut=False: screw(s, fid, af, d, L, A(p) * g, A(n) * g, parent, nut); O = CF if front else CR; at = lambda *p: O + V(*p)
        put(f'hub_{k}_1', 22, 16, 0, at(FACE_X + .0022, 0, 0), X_, K, True)
        if front:
            for i, z in enumerate((-.052, .052)): q = CM @ xf((-.0525, .093, z), (-1, 0, 0)); put(f'caliper_{k}_{i+1}', 13, 8, 34, O + K9(q[:3, 3]), q[:3, 2])
            put(f'disc_{k}_1', 0, 6, 9, at(FACE_X, 0, .0480 * .94), X_); put(f'strut_{k}_1', 17, 10, 0, app(SM, [(0, 0, SL + .006)])[0], SM[:3, 2], None, True)
            for i, z in enumerate((-.032, .012)): put(f'hub_{k}_{i+2}', 17, 10, 40, app(SM, [(.038, .0212, z)])[0], SM[:3, 1])
            put(f'hub_{k}_4', 13, 8, 30, at(-.026, .0175, -.098), Y_); put(f'tie_rod_{k}_1', 17, 10, 0, C.TIE_ + V(0, 0, .036), Z_, None, True)
            for i, (p, sg) in enumerate(((C.P1, 1), (C.P2, -1))): put(f'arm_{k}_{i+1}', 19, 12, 52, p + V(0, sg * .0268, 0), Y_ * sg, None)
        else:
            for i, a in enumerate((0, np.pi)): put(f'drum_{k}_{i+1}', 0, 6, 9, at(FACE_X, .0526 * np.cos(a), .0526 * np.sin(a)), X_)
            put(f'shock_{k}_1', 17, 10, 38, C.SHK_HI + V(.0165, 0, 0), X_, None); put(f'shock_{k}_2', 17, 10, 38, C.SHK_LO + V(.0165, 0, 0), X_, None); d = unit(C.PO - C.PI)
            for i, (p, sg) in enumerate(((C.PO, 1), (C.PI, -1))): put(f'arm_{k}_{i+1}', 19, 12, 62, p + d * sg * .0272, d * sg, None)
    y, z = C.RACK_[1:]
    for i, (sx, u) in enumerate(((-1, 1), (-1, -1), (1, 1), (1, -1))): screw(s, f'rack_{i+1}', 13, 8, 30, V(sx * .215 * C.RX, y - .004 + u * .027, z - .030), -Z_)
    for i, (sx, u) in enumerate(((-1, 1), (-1, -1), (1, 1), (1, -1))): screw(s, f'crossmember_{i+1}', 17, 10, 30, V(sx * .324, C.NOSE[1] + u * .0215, .1655), -Z_)
    for i, sx in enumerate((-1, 1)):
        screw(s, f'exhaust_front_{i+1}', 13, 8, 24, C.EXH + V(sx * .036, 0, -.0092), -Z_); screw(s, f'brake_servo_{i+1}', 13, 8, 0, Y.MC + V(sx * .034, .0066, 0), Y_, None, True); screw(s, f'radiator_{i+1}', 10, 6, 18, V(Y.RAD[0] + .006, Y.RAD[1] + sx * (Y.RH + .0215), LEDGE + .0077), Z_)
        c = Y.OVER; screw(s, f'coolant_tank_{i+1}', 0, 5, 14, V(c[0] + sx * .0445, shelf_y(c[2]) - .0102, c[2] - .005), -Y_); t, (hx, hy, hz) = C.TANK; screw(s, f'tank_{i+1}', 13, 8, 28, t + V((-.15, .13)[i], hy + .0055, -hz * .62), Y_)
    for i, x in enumerate((-.345, -.225, -.110, .110, .225, .345)): M = rim(HATCH, (x, HZ0), (0, 1), .0205, .0302); screw(s, f'tail_panel_{i+1}', 10, 6, 16, M[:3, 3], M[:3, 2], 'part_tail_panel')
    for fid, q in s.seats.items(): screw(s, fid, 13, 8, 26, q[0], q[1])
    for i, (sx, sz) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1))): p = app(Y.FM, [B.FAN + V(sx * .165 * .7071 * 1.08 * .97, -.0146, sz * .165 * .7071 * .92 * .97)])[0]; screw(s, f'fan_{i+1}', 0, 5, 12, p, X_)
    for h, r, (a, b) in (('top', .0185, (Y.IN_T + V(.018, 0, 0), Y.WTOP + V(-.012, 0, 0))), ('bottom', .0205, (Y.IN_B + V(.018, 0, 0), Y.WLOW + V(-.012, 0, 0)))):
        for i, (p, n) in enumerate(((a, X_), (b, -X_))): M = xf(p, n); screw(s, f'hose_{h}_{i+1}', 0, 5, 10, app(M, [(r + .0045, .0075, 0)])[0], M[:3, 1])
    for k, sx in (('l', -1), ('r', 1)):
        for i, (u, v) in enumerate(((-1, -1), (1, -1), (1, 1), (-1, 1))): screw(s, f'seat_{k}_{i+1}', 13, 8, 22, V(sx * D.SEAT[0] + u * .165, D.SEAT[1] + v * .206, FL + (.0463 if v > 0 else .0203)), Z_)
def clips(s):
    """Spring clips, plugs, the end of the locking strip. Origin at the seat, local +z is the way it pulls off."""
    def put(fid, M, fn): m = MB(); fn(m, M); s.add('bolt_' + fid, m, None, None, M)
    def clip(m, M): rbox(m, (0, 0, .0016), (.013, .030, .0032), .001, 1, M, 'steel_zinc'); rbox(m, (0, .0125, .0050), (.013, .005, .0045), .001, 1, M, 'steel_zinc'); rbox(m, (0, -.0135, .0032), (.017, .005, .0064), .001, 1, M, 'steel_zinc')
    def plug(m, M): rbox(m, (-.010, 0, .006), (.018, .021, .015), .002, 1, M, 'plastic_ivory'); rbox(m, (.010, 0, .006), (.018, .024, .018), .002, 1, M, 'plastic_black'); rbox(m, (.004, 0, .0158), (.016, .006, .0025), .0006, 1, M, 'plastic_black')
    Q = Y.about(s.bay['fuse_M'], (-.605, .905, .741)) @ xf((-.5512, .905, .770), (1, 0, 0), (0, 1, 0)); put('fuse_box_1', xf(Q[:3, 3], Q[:3, 2], Q[:3, 0]), clip); put('heater_core_1', xf((-.076, .5118, .598), (0, -1, 0), (1, 0, 0)), clip)
    y = shelf_y(.80) - .009; put('loom_1', xf((WL - .015, -1.262, .698), (-1, 0, .1), (0, 1, 0)), plug); put('loom_2', xf((-.105, y - .004, .812), (0, -1, .15), (1, 0, 0)), plug)
    P, N = SCREEN(screen_loop(.009), .0085); k = np.argmin(np.abs(P[:, 0] - .22) + 9 * (P[:, 2] - P[:, 2].min())); put('seal_windshield_1', xf(P[k], N[k], P[k + 1] - P[k - 1]), lambda m, M: rbox(m, (0, 0, .0006), (.034, .0075, .0022), .0008, 1, M, 'chrome'))
def mounts(s):
    e = V(*EYE); s.empty('mount_driver_eye', e); s.empty('mount_passenger_eye', e * F_)
    for k, sx in (('l', -1), ('r', 1)):
        for n, p in (('jack_f', (.590, .390, .173)), ('jack_r', (.590, -.500, .173)), ('lift_f', (.560, .330, .168)), ('lift_r', (.560, -.430, .168)), ('stand_f', (.330, .600, .148)), ('stand_r', (.330, -.500, .150))): s.empty('mount_' + n + k, V(sx * p[0], *p[1:]))
    for k, o, p in (('f', 'plate_f', None), ('r', 'plate_r', 'hinge_engine')): s.empty('mount_plate_' + k, None, p, s.world[o])
    s.empty('mount_dipstick_view', V(0, -2.05, 1.30)); s.empty('mount_spare', V(0, 1.085, .368)); s.empty('mount_hood_stay', V(-.40, 1.10, 1.02))
def collision(s):
    """Open cabin, open trunk in the nose, open engine bay in the tail."""
    w = lambda y, z: float(smooth_side(y, z)); h = s.h; hl = lambda n, p, *a: hull(n, p, s, *a, here=True); T = lambda P, sx: A(P, float) * V(sx, 1, 1)
    hl('col_floor', box(-.56, .56, -.44, .64, .145, .205)); hl('col_floor_rear', box(-.40, .40, -.96, -.44, .30, .47)); hl('col_bulkhead', box(-.60, .60, .605, .645, .19, .86)); hl('col_dash', [(x, y, z) for x in (-.54, .54) for y, z in ((.46, .865), (.46, .69), (.60, .69), (.60, .885))])
    hl('col_front', [(x, y, z) for x, y in ((-.64, 1.33), (.64, 1.33), (-.40, float(FRONT(.40, .45)) + .04), (.40, float(FRONT(.40, .45)) + .04)) for z in (.22, .66)]); hl('col_trunk_floor', box(-.40, .40, .64, 1.36, .24, .325)); hl('col_seat_wall', [(x, y, z) for x in (-.54, .54) for y, z in ((-.94, .46), (-.98, .46), (-.985, .872), (-1.03, .872))]); hl('col_shelf', box(-.50, .50, -1.03, -.86, .845, .878))
    hl('col_tail', [(x, y, z) for x, y in ((-.62, -1.38), (.62, -1.38), (-.42, float(REAR(.42, .40)) - .05), (.42, float(REAR(.42, .40)) - .05)) for z in (.25, .41)])
    for k, sx in (('l', -1), ('r', 1)):
        hl('col_wing_' + k, T([(x, y, z) for y, zt in ((.64, .84), (1.05, .80), (1.34, .70)) for x in (.42, w(y, .55)) for z in (.60, zt - (.03 if x > .5 else 0))], sx)); hl('col_sill_' + k, T(box(.555, .665, -.42, .48, .165, .250), sx))
        a = [(.502, .830), (.300, 1.215)]; hl('col_apillar_' + k, T([(w(y, z) - d, y + e, z) for y, z in a for d in (.006, .075) for e in (-.010, .055)], sx)); q = lambda y, z, d=.10: [(w(y, z) - .008, y, z), (w(y, z) - d, y, z)]
        hl('col_quarter_' + k, T(q(-.440, .26) + q(-.440, .88) + q(-1.30, .33, .20) + q(-1.30, .78, .20) + q(-.95, .84, .16), sx)); hl('col_bpillar_' + k, T(q(-.440, .88, .08) + q(-.95, .88, .12) + q(-.415, 1.25, .08) + q(-.88, 1.23, .10), sx))
        P, _ = SIDE(door_loop(.12), .004); hl('col_door_' + k, np.vstack([P, P - V(.085, 0, 0)]) * V(sx, 1, 1), h['door'] * V(sx, 1, 1), 'hinge_door_' + k)
    hl('col_roof', [(sg * x, y, z - d) for sg in (-1, 1) for x, y in ((.47, .27), (.40, .32), (.47, -.84), (.40, -.90), (.25, -.45)) for z in (float(ROOF(x, y)),) for d in (0, .045)]); hl('col_rear_window', [(sg * x, float(RW(x, z)) + d, z) for sg in (-1, 1) for x, z in ((.44, .885), (.41, 1.235)) for d in (.0, .03)])
    P, _ = HOOD(hood_outline(.10)); mid, _ = HOOD(A([(0, .75), (0, .95), (0, 1.15), (.2, .95), (-.2, .95)])); hl('col_hood', np.vstack([P, P - V(0, 0, .022), mid]), h['hood'], 'hinge_hood'); P, _ = HATCH(hatch_loop(.10)); mid, _ = HATCH(A([(x, b) for x in (-.25, .25) for b in (.55, .75, .90)])); hl('col_engine', np.vstack([P, P + V(0, .022, 0), mid]), h['engine'], 'hinge_engine')
def finish(s, screw): fasteners(s, screw); clips(s); mounts(s); collision(s)
