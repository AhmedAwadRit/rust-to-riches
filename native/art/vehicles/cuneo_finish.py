"""Last stage of the Cuneo: loose fasteners, clips, empties that say where things go, collision shapes. All places are this car's own; the patterns are those of common_finish."""
import common_bay as B
from common_finish import hull, box
from common_wheels import CF, CR, FACE_X, caliper
import cuneo_bay as Y
import cuneo_chassis as C
import cuneo_dash as D
from cuneo_inner import FL, TF, WL, FIRE, fy
from cuneo_shape import SCREEN, screen_loop, smooth_side, ROOF, H, RW, WS, FRONT, REAR, hood_outline, hatch_loop, HOOD, DECK, door_loop, SIDE
from cuneo_numbers import *
from kit import *
X_, Y_, Z_ = V(1, 0, 0), V(0, 1, 0), V(0, 0, 1); F_ = V(-1, 1, 1)
def fasteners(s, screw):
    _, CM = caliper(); BIG = lambda p: A(p) * C.BRK + V(FACE_X * (1 - C.BRK), 0, 0)                  # discs and calipers are the Pico's, larger
    for k, c, right in (('fr', CF, 1), ('fl', CF * F_, 0), ('rr', CR, 1), ('rl', CR * F_, 0)):
        g = V(1, 1, 1) if right else F_; front = k[0] == 'f'; K = ('knuckle_' if front else 'carrier_') + k; put = lambda fid, af, d, L, p, n, parent=K, nut=False: screw(s, fid, af, d, L, A(p) * g, A(n) * g, parent, nut); O = CF if front else CR; at = lambda *p: O + V(*p)
        put(f'hub_{k}_1', 22, 16, 0, at(FACE_X + .0022, 0, 0), X_, K, True); bu = C.BU if front else C.BUR; put(f'hub_{k}_2', 17, 10, 0, bu + V(0, 0, -.0405 if front else -.0345), -Z_, K, True); put(f'hub_{k}_3', 13, 8, 30, at(-.026, .0175, -.098), Y_)
        for i, z in enumerate((-.052, .052)): q = CM @ xf((-.0525, .093, z), (-1, 0, 0)); put(f'caliper_{k}_{i+1}', 13, 8, 34, O + BIG(q[:3, 3]), q[:3, 2])
        put(f'disc_{k}_1', 0, 6, 9, at(FACE_X, 0, .0480 * C.BRK), X_); lo, hi = C.COIL_F if front else C.COIL_R; n = 'strut' if front else 'shock'
        for i, p in enumerate((hi, lo)): put(f'{n}_{k}_{i+1}', 17, 10, 56, p + V(0, .0245, 0), Y_, None)
        for i, (p, sg) in enumerate(((C.P1, 1), (C.P2, -1), (C.U1, 1), (C.U2, -1)) if front else ((C.R1, 1), (C.R2, -1), (C.V1, 1), (C.V2, -1))): put(f'arm_{k}_{i+1}', 19 if i < 2 else 17, 12 if i < 2 else 10, 56, p + V(0, sg * (.0268 if i < 2 else .0258), 0), Y_ * sg, None)
        if front: put(f'tie_rod_{k}_1', 17, 10, 0, C.TIE_ + V(0, 0, .036), Z_, None, True)
    y, z = C.RACK_[1:]
    for i, (sx, u) in enumerate(((-1, 1), (-1, -1), (1, 1), (1, -1))): screw(s, f'rack_{i+1}', 13, 8, 30, V(sx * .215 * C.RX, y - .004 + u * .027, z - .030), -Z_); screw(s, f'crossmember_{i+1}', 17, 10, 30, V(sx * .424, C.TAILM[1] + u * .0200, .2158), -Z_)
    for i, (e, sx) in enumerate(((C.EXH[0], 1), (C.EXH[0], -1), (C.EXH[1], 1), (C.EXH[1], -1))): screw(s, f'exhaust_front_{i+1}', 13, 8, 24, e + V(sx * .042, 0, -.0092), -Z_)
    for fid, q in s.seats.items(): screw(s, fid, 13, 8, 26, q[0], q[1])
    for i, sx in enumerate((-1, 1)):
        screw(s, f'brake_servo_{i+1}', 13, 8, 0, Y.MC + V(sx * .034, .0066, 0), Y_, None, True); screw(s, f'radiator_{i+1}', 10, 6, 18, app(Y.RR, [(sx * .388, 0, -.0902)])[0], -Y.UPV); screw(s, f'coolant_tank_{i+1}', 0, 5, 14, V(Y.OVER[0] + sx * .0805, -1.7644, Y.OVER[2] - .005), Y_); screw(s, f'tank_{i+1}', 13, 8, 28, C.TANK_B + V(0, C.TANK[0][1] + sx * .105, 0), -Z_)
    for i, (sx, sz) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1))): p = app(Y.FM, [B.FAN + V(sx * .165 * .7071 * 1.08 * .97, -.0146, sz * .165 * .7071 * .92 * .97)])[0]; screw(s, f'fan_{i+1}', 0, 5, 12, p, -Y.NV)
    d = unit(V(-.75, 0, -.66))
    for h, r, (a, b) in (('top', .0220, ((C.WTOP + V(0, .012, 0), Y_), (C.PIPE[1] + V(0, 0, .012), -Z_))), ('bottom', .0235, ((C.WLOW + d * .012, d), (C.PIPE[-1] + V(0, 0, .012), -Z_)))):
        for i, (p, n) in enumerate((a, b)): M = xf(p, n); screw(s, f'hose_{h}_{i+1}', 0, 5, 10, app(M, [(r + .0045, .0075, 0)])[0], M[:3, 1])
    for k, sx in (('l', -1), ('r', 1)):
        for i, (u, v) in enumerate(((-1, -1), (1, -1), (1, 1), (-1, 1))): screw(s, f'seat_{k}_{i+1}', 13, 8, 22, V(sx * D.SEAT[0] + u * D.BOLT_X, D.SEAT[1] + v * D.BOLT_Y, FL + (.0406 if v > 0 else .0146)), Z_)
def clips(s):
    """Spring clips, plugs, the end of the locking strip. Origin at the seat, local +z is the way it pulls off."""
    def put(fid, M, fn): m = MB(); fn(m, M); s.add('bolt_' + fid, m, None, None, M)
    def clip(m, M): rbox(m, (0, 0, .0016), (.013, .030, .0032), .001, 1, M, 'steel_zinc'); rbox(m, (0, .0125, .0050), (.013, .005, .0045), .001, 1, M, 'steel_zinc'); rbox(m, (0, -.0135, .0032), (.017, .005, .0064), .001, 1, M, 'steel_zinc')
    def plug(m, M): rbox(m, (-.010, 0, .006), (.018, .021, .015), .002, 1, M, 'plastic_ivory'); rbox(m, (.010, 0, .006), (.018, .024, .018), .002, 1, M, 'plastic_black'); rbox(m, (.004, 0, .0158), (.016, .006, .0025), .0006, 1, M, 'plastic_black')
    Q = Y.about(s.bay['fuse_M'], (-.605, .905, .741)) @ xf((-.5512, .905, .770), (1, 0, 0), (0, 1, 0)); put('fuse_box_1', xf(Q[:3, 3], Q[:3, 2], Q[:3, 0]), clip); put('heater_core_1', xf((-.140, .5494, .530), (0, -1, 0), (1, 0, 0)), clip)
    put('loom_1', xf((WL - .017, -1.380, .7985), (-1, 0, .1), (0, 1, 0)), plug); put('loom_2', xf((-.215, -1.7560, .753), (0, 1, .15), (1, 0, 0)), plug)
    P, N = SCREEN(screen_loop(.009), .0085); k = np.argmin(np.abs(P[:, 0] - .30) + 9 * (P[:, 2] - P[:, 2].min())); put('seal_windshield_1', xf(P[k], N[k], P[k + 1] - P[k - 1]), lambda m, M: rbox(m, (0, 0, .0006), (.034, .0075, .0022), .0008, 1, M, 'chrome'))
def mounts(s):
    e = V(*EYE); s.empty('mount_driver_eye', e); s.empty('mount_passenger_eye', e * F_)
    for k, sx in (('l', -1), ('r', 1)):
        for n, p in (('jack_f', (.800, .420, .146)), ('jack_r', (.800, -.380, .146)), ('lift_f', (.402, .560, .1155)), ('lift_r', (.404, -.380, .1200)), ('stand_f', (.402, .880, .1800)), ('stand_r', (.430, -.980, .2410))): s.empty('mount_' + n + k, V(sx * p[0], *p[1:]))
    for k in 'fr': s.empty('mount_plate_' + k, None, None, s.world['plate_' + k])
    s.empty('mount_dipstick_view', V(0, -2.25, 1.62)); s.empty('mount_spare', V(0, Y.SPARE_Y, .392)); s.empty('mount_hood_stay', V(-.40, 1.30, 1.10))
def collision(s):
    """Open cabin, open trunk in the nose, open engine bay in front of the tail."""
    w = lambda y, z: float(smooth_side(y, z)); h = s.h; hl = lambda n, p, *a: hull(n, p, s, *a, here=True); T = lambda P, sx: A(P, float) * V(sx, 1, 1)
    hl('col_floor', box(-.72, .72, -.40, .78, .125, .178)); hl('col_tunnel', [(sx * x, y, z) for sx in (-1, 1) for y in (-.36, .47) for x, z in ((.112, .17), (.090, .395))]); hl('col_bulkhead', box(-.74, .74, .775, .802, .17, .70)); hl('col_dash', [(sx * x, y, z) for sx in (-1, 1) for x, y, z in ((.76, .46, .60), (.70, .46, .75), (.76, .72, .59), (.70, .745, .745))])
    hl('col_seat_wall', [(sx * .70, y + d, z) for sx in (-1, 1) for z, y in ((.17, -.385), (.45, -.419), (.88, -.462)) for d in (0, -.030)]); hl('col_trunk_floor', box(-.40, .40, .90, 1.70, .300, .334)); hl('col_trunk_wall', box(-.42, .42, .885, .906, .30, .68))
    hl('col_front', [(x, y, z) for sx in (-1, 1) for x, y in ((sx * .80, 1.88), (sx * .55, float(FRONT(.55, .40)) - .01), (sx * .42, 1.88)) for z in (.17, .46)]); hl('col_tail', [(x, y, z) for sx in (-1, 1) for x, y in ((sx * .86, -1.80), (sx * .60, float(REAR(.60, .50)) + .01)) for z in (.24, .86)])
    for k, sx in (('l', -1), ('r', 1)):
        hl('col_wing_' + k, T([(x, y, z) for y, zt in ((.80, .70), (1.15, .66), (1.70, .53), (1.88, .48)) for x in (.42, w(y, .55)) for z in (.46 if y > 1.6 else .60, zt)], sx)); hl('col_sill_' + k, T(box(.735, .815, -.42, .56, .150, .215), sx)); a = [(.500, .770), (-.010, 1.040)]; hl('col_apillar_' + k, T([(w(y, z) - d, y + e, z) for y, z in a for d in (.006, .075) for e in (-.010, .055)], sx)); q = lambda y, z, d=.10: [(w(y, z) - .008, y, z), (w(y, z) - d, y, z)]
        hl('col_quarter_' + k, T(q(-.450, .24) + q(-.450, .74) + q(-1.00, .24) + q(-1.00, .74), sx)); hl('col_side_' + k, T(q(-1.00, .72, .30) + q(-1.80, .72, .30) + q(-1.00, .80, .26) + q(-1.80, .80, .26), sx)); hl('col_fin_' + k, T([(x, y, z) for y, z in ((-.47, 1.055), (-1.00, .985), (-1.60, .90)) for x in (.505, w(y, z) - .01)] + [(x, y, .80) for y in (-.47, -1.60) for x in (.505, w(y, .80) - .01)], sx))
        P, _ = SIDE(door_loop(.12), .004); hl('col_door_' + k, np.vstack([P, P - V(.085, 0, 0)]) * V(sx, 1, 1), h['door'] * V(sx, 1, 1), 'hinge_door_' + k)
    hl('col_roof', [(sg * x, y, float(ROOF(x, y)) - d) for sg in (-1, 1) for x, y in ((.47, -.03), (.30, -.02), (.47, -.46), (.30, -.47), (.25, -.22)) for d in (0, .035)]); hl('col_rear_window', [(sg * x, float(RW(x, z)) + d, z) for sg in (-1, 1) for x, z in ((.45, .905), (.46, 1.030)) for d in (.0, .02)])
    P, _ = HOOD(hood_outline(.10)); mid, _ = HOOD(A([(x, y) for x in (0, .25, -.25) for y in (.95, 1.25, 1.55)])); hl('col_hood', np.vstack([P, P - V(0, 0, .022), mid]), h['hood'], 'hinge_hood'); P, _ = DECK(hatch_loop(.10)); hl('col_engine', np.vstack([P, P - V(0, 0, .024)]), h['engine'], 'hinge_engine')
def finish(s, screw): fasteners(s, screw); clips(s); mounts(s); collision(s)
