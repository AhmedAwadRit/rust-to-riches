"""Last stage: loose fasteners, empties that say where things go, and simple collision shapes."""
import bmesh, bpy, common_bay as B
from common_cabin import WC, WELL
from car import *
C = __import__('common_' + LAYOUT); FWD = LAYOUT == 'fwd'
from kit import *
def fasteners(s, screw):
    """Every fastener the data file names, except wheels and battery, which are placed with their parts. un() and rm() take places as they are in the Pico."""
    f = V(-1, 1, 1); X, Y, Z = V(1, 0, 0), V(0, 1, 0), V(0, 0, 1); un, rm = (lambda fid, *a: screw(s, fid, *a[:3], s.un.seat(fid, a[3]), *a[4:])), (lambda fid, *a: screw(s, fid, *a[:3], s.rm.seat(fid, a[3]), *a[4:])); _, CM = C.caliper(); SM, SL = s.strut
    for k, c, right in (('fr', C.CF, 1), ('fl', C.CF * f, 0), ('rr', C.CR, 1), ('rl', C.CR * f, 0)):
        g = V(1, 1, 1) if right else f; front = k[0] == 'f'; K = ('knuckle_' if front else 'carrier_') + k; put = lambda fid, af, d, L, p, n, parent=K, nut=False: screw(s, fid, af, d, L, A(p) * g, A(n) * g, parent, nut); at = lambda *p: (C.CF if front else C.CR) + V(*p)
        put(f'hub_{k}_1', 22, 16, 0, at(C.FACE_X + .0022, 0, 0), X, K, True)
        if front:
            for i, z in enumerate((-.052, .052)): q = CM @ xf((-.0525, .093, z), (-1, 0, 0)); put(f'caliper_{k}_{i+1}', 13, 8, 34, C.CF + q[:3, 3], q[:3, 2])
            put(f'disc_{k}_1', 0, 6, 9, at(C.FACE_X, 0, .0480), X)
            put(f'strut_{k}_1', 17, 10, 0, app(SM, [(0, 0, SL + .006)])[0], SM[:3, 2], None, True)
            for i, z in enumerate((-.032, .012)): put(f'hub_{k}_{i+2}', 17, 10, 40, app(SM, [(.038, .0212, z)])[0], SM[:3, 1])
            for i, y in enumerate((1.250, .990)): put(f'arm_{k}_{i+1}', 19, 12, 46, UN.v(.398, y, .212) + V(0, .0215, 0), Y, None)
            put(f'hub_{k}_4', 13, 8, 30, at(-.026, .0175, -.098), Y); put(f'tie_rod_{k}_1', 17, 10, 0, C.CF + C.TIE + V(0, 0, .036), Z, None, True)
        else:
            if C.BRAKE_R == 'disc':
                for i, z in enumerate((-.052, .052)): q = CM @ xf((-.0525, .093, z), (-1, 0, 0)); put(f'caliper_{k}_{i+1}', 13, 8, 34, C.CR + q[:3, 3], q[:3, 2])
                put(f'disc_{k}_1', 0, 6, 9, at(C.FACE_X, 0, .0480), X)
            else:
              for i, a in enumerate((0, np.pi)): put(f'drum_{k}_{i+1}', 0, 6, 9, at(C.FACE_X, .056 * np.cos(a), .056 * np.sin(a)), X)
            hi, lo = C.shock_ends(); d = hi - lo; L = np.linalg.norm(d); put(f'shock_{k}_1', 13, 8, 0, hi + unit(d) * .012, unit(d), None, True); put(f'shock_{k}_2', 17, 10, 38, lo + V(.0165, 0, 0), X, None)
    if not FWD: C.bolts(s, screw, un)
    y, z = C.RACK[1:]
    for i, (sx, u) in enumerate(((-1, 1), (-1, -1), (1, 1), (1, -1)) if FWD else ()): un(f'rack_{i+1}', 13, 8, 30, V(sx * .215, y - .004 + u * .027, z - .030), -Z); un(f'antiroll_{i+1}', 13, 8, 22, V(sx * .285, .888 + u * .0275, .2445), -Z)
    for i, sx in enumerate((-1, 1)):
        if FWD: un(f'beam_{i+1}', 19, 12, 56, C.PIV * V(sx, 1, 1) + V(sx * .0265, 0, 0), V(sx, 0, 0)); un(f'exhaust_front_{i+1}', 13, 8, 24, C.EX[0] + V(sx * .036, 0, -.0092), -Z)
        un(f'brake_servo_{i+1}', 13, 8, 0, V(-.335 + sx * .036, .806 + .0932, .668), Y, None, True); un(f'radiator_{i+1}', 10, 6, 18, V((B.RX0 + .09, B.RX1 - .09)[i], B.RY + .006, B.RZ1 + .033), Z); un(f'coolant_tank_{i+1}', 0, 5, 14, V(.085 + sx * .087, .828, .760), Y); FWD and un(f'tank_{i+1}', 13, 8, 28, V(-.175 + (-.14, .13)[i], -.765 + .1235, .262 - .058), unit(V(0, .5, -1)))
    for fid, (p, n) in s.seats.items() if FWD else (): un(fid, 13, 8, 26, p, n)
    for i, (sx, sz) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1))): un(f'fan_{i+1}', 0, 5, 12, B.FAN + V(sx * .165 * .7071 * 1.08 * .97 * 1, -.0146, sz * .165 * .7071 * .92 * .97), -Y)
    for h, p, n in (('top', (B.RX0 + .020, B.RY - .050, B.RZ1 - .055), (0, -1, 0)), ('bottom', (B.RX1 + .027, B.RY, B.RZ0 + .045), (1, 0, 0))) if FWD else (): M = xf(p, n); r = .0192 if h == 'top' else .0180; un(f'hose_{h}_1', 0, 5, 10, app(M, [(r + .0045, .0075, 0)])[0], M[:3, 1])
    for h, p, n in (('top', (-.106, 1.4116, .5958), (0, .97, .24)), ('bottom', (.300, 1.4820, .4622), (0, .99, .12))) if FWD else (): M = xf(p, n); r = .0192 if h == 'top' else .0180; un(f'hose_{h}_2', 0, 5, 10, app(M, [(r + .0045, .0075, 0)])[0], M[:3, 1])
    for k, sx in (('l', -1), ('r', 1)):
        for i, (u, v) in enumerate(((-1, -.245), (1, -.245), (1, .205), (-1, .205))): rm(f'seat_{k}_{i+1}', 13, 8, 22, V(sx * .34 + u * .205, -.215 + v, .2732), Z)
def clips(s):
    """What holds without a thread: spring clips, plugs and the end of the locking strip. Origin at the seat, local +z is the way it pulls off."""
    def put(fid, p, n, x, fn, w=None): M = xf(p if w is None else w.seat(fid, p), n, x); m = MB(); fn(m, M); s.add('bolt_' + fid, m, None, None, M)
    def clip(m, M): rbox(m, (0, 0, .0016), (.013, .030, .0032), .001, 1, M, 'steel_zinc'); rbox(m, (0, .0125, .0050), (.013, .005, .0045), .001, 1, M, 'steel_zinc'); rbox(m, (0, -.0135, .0032), (.017, .005, .0064), .001, 1, M, 'steel_zinc')
    def plug(m, M): rbox(m, (-.010, 0, .006), (.018, .021, .015), .002, 1, M, 'plastic_ivory'); rbox(m, (.010, 0, .006), (.018, .024, .018), .002, 1, M, 'plastic_black'); rbox(m, (.004, 0, .0158), (.016, .006, .0025), .0006, 1, M, 'plastic_black')
    put('fuse_box_1', V(-.5512, .905, .770), (1, 0, 0), (0, 1, 0), clip, s.un); put('heater_core_1', V(-.050, .6230, .590), (0, -1, 0), (1, 0, 0), clip, s.rm); put('loom_1', V(-.395, .8255, .806), (0, .15, 1), (1, 0, 0), plug, s.un); put('loom_2', V(-.5855, 1.545, .7225), (.15, 0, 1), (0, 1, 0), plug, s.un)
    P, N = SCREEN(screen_loop(.009), .0085); k = np.argmin(np.abs(P[:, 0] - RF.x(.30)) + 9 * (P[:, 2] - P[:, 2].min())); put('seal_windshield_1', P[k], N[k], P[k + 1] - P[k - 1], lambda m, M: rbox(m, (0, 0, .0006), (.034, .0075, .0022), .0008, 1, M, 'chrome'))
def mounts(s):
    s.empty('mount_driver_eye', EYE); s.empty('mount_passenger_eye', V(*EYE) * [-1, 1, 1])
    for k, sx in (('l', -1), ('r', 1)): s.empty('mount_jack_f' + k, RM.v(sx * .690, .500, .172)); s.empty('mount_jack_r' + k, RM.v(sx * .690, -.700, .172)); s.empty('mount_lift_f' + k, RM.v(sx * .660, .420, .168)); s.empty('mount_lift_r' + k, RM.v(sx * .660, -.640, .168)); s.empty('mount_stand_f' + k, RM.v(sx * .400, .560, .153)); s.empty('mount_stand_r' + k, RM.v(sx * .480, -.840, .250))
    for k, o in (('f', 'plate_f'), ('r', 'plate_r')): M = s.world[o]; s.empty('mount_plate_' + k, None, getattr(own('trim'), 'PLATE_ON', 'hinge_hatch' if LID == 'hatch' else None) if k == 'r' else None, M)
    s.empty('mount_dipstick_view', UN.v(0, 2.05, 1.35)); s.empty('mount_spare', V(*WELL, RM.z(.322))); s.empty('mount_hood_stay', UN.v(-.52, 1.33, 1.10))
def hull(name, pts, s, at=(0, 0, 0), parent=None, here=False):
    """Convex piece round points given as in the Pico, or in this car (here)."""
    bm = bmesh.new(); [bm.verts.new(p) for p in (A(pts, float) if here else RM.p(A(pts, float)))]; r = bmesh.ops.convex_hull(bm, input=bm.verts); bmesh.ops.delete(bm, geom=list({*r['geom_interior'], *r['geom_unused']}), context='VERTS'); bm.normal_update(); bmesh.ops.triangulate(bm, faces=bm.faces)
    P = A([v.co[:] for v in bm.verts]); F = A([[v.index for v in f.verts] for f in bm.faces]) if bm.verts.index_update() is None else None; bm.free(); m = MB(); m.add(P, F, P[F][:, :, :2], None, 'collision'); o = s.add(name, m, at, parent); o.display_type = 'WIRE'; o.hide_render = True; return o
def box(x0, x1, y0, y1, z0, z1): return [(x, y, z) for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)]
def collision(s):
    """Open cabin, open engine bay, open trunk. Names say what they are, each piece is convex."""
    hull('col_floor', box(-.62, .62, -.60, .80, .165, .235), s); hull('col_floor_rear', box(-.60, .60, -1.66, -.60, .27, .425), s); hull('col_bulkhead', box(-.66, .66, .775, .815, .20, .86), s)
    hull('col_dash', [(x, y, z) for x in (-.655, .655) for y, z in ((.45, .87), (.45, .60), (.78, .60), (.80, .885), (.60, .885))], s); hull('col_front', [(x, y, z) for x in (-.70, .70) for y, z in ((1.60, .27), (1.60, .70), (1.74, .70), (1.80, .55), (1.82, .30), (1.76, .22))], s)
    for k, sx in (('l', -1), ('r', 1)):
        T = lambda P: [(sx * p[0], p[1], p[2]) for p in P]
        hull('col_wing_' + k, T(box(.50, .77, .70, 1.62, .60, .735)), s); hull('col_sill_' + k, T(box(.62, .755, -.60, .72, .165, .285)), s); hull('col_apillar_' + k, T([(.655, .70, .86), (.72, .70, .86), (.72, .78, .86), (.655, .80, .86), (.52, .24, 1.31), (.58, .24, 1.31), (.58, .30, 1.31), (.52, .32, 1.31)]), s)
        if DOORS == 4: continue
        hull('col_quarter_' + k, T([(.60, -.555, .25), (.765, -.555, .25), (.60, -1.70, .32), (.745, -1.66, .32), (.62, -.555, .90), (.745, -.555, .90), (.60, -1.52, .90), (.715, -1.52, .90)]), s); hull('col_bpillar_' + k, T([(.63, -.55, .90), (.73, -.55, .90), (.63, -1.50, .90), (.71, -1.50, .90), (.54, -.50, 1.33), (.60, -.50, 1.33), (.54, -1.36, 1.33), (.58, -1.36, 1.33)]), s)
    if LID != 'trunk': hull('col_roof', [(x, y, z) for x, y, z in ((-.59, .28, 1.315), (.59, .28, 1.315), (-.58, -1.38, 1.325), (.58, -1.38, 1.325), (-.50, .22, 1.395), (.50, .22, 1.395), (-.50, -1.34, 1.395), (.50, -1.34, 1.395), (0, -.55, 1.412))], s)
    hull('col_tail', [(x, y, z) for x in (-.70, .70) for y, z in ((-1.64, .24), (-1.64, .52), (-1.76, .54), (-1.80, .40), (-1.78, .24))], s)
    h = s.h; hood = [(x, y, z) for x in (-.70, .70) for y, z in ((.85, .84), (.85, .775), (1.70, .69), (1.735, .715), (1.70, .765))] + [(x, y, z) for x in (-.4, .4) for y, z in ((.85, .905), (1.66, .80))]; hull('col_hood', hood, s, h['hood'], 'hinge_hood')
    if DOORS == 4: collision4(s, box)
    if LID == 'trunk': return
    hull('col_hatch', [(x, y, z) for x in (-.56, .56) for y, z in ((-1.40, 1.345), (-1.44, 1.385), (-1.64, .88), (-1.60, .86), (-1.745, .56), (-1.70, .55), (-1.72, .86))], s, h['hatch'], 'hinge_hatch')
    if DOORS == 2:
     for k, sx in (('l', -1), ('r', 1)): d = [(.655, .625, .30), (.765, .640, .30), (.655, .640, .86), (.745, .640, .86), (.665, -.515, .30), (.775, -.520, .30), (.650, -.515, .90), (.750, -.520, .90), (.55, .235, 1.300), (.585, .235, 1.300), (.55, -.470, 1.305), (.590, -.475, 1.305)]; hull('col_door_' + k, [(sx * p[0], p[1], p[2]) for p in d], s, h['door'] * V(sx, 1, 1), 'hinge_door_' + k)
def collision4(s, box):
    """Four doors, their posts, and the trunk if it has a lid of its own."""
    h = s.h; w = lambda y, z: float(smooth_side(y, z)); top = lambda y: float(RAIL_ROOF(y)) - .01; ye = YR2; zw = .90
    for k, sx in (('l', -1), ('r', 1)):
        f = V(sx, 1, 1); post = lambda y, z, d, e: [(w(y, z) - a, y + b, z) for a in (.012, d) for b in (-e, e)]
        hull('col_bpillar_' + k, A(post(YE, .30, .075, .02) + post(YE, zw, .075, .02) + post(YE, top(YE), .075, .02)) * f, s, here=True)
        for n, lp, at, p in (('door_', door_loop(.12), h['door'], 'hinge_door_'), ('door_r', door_loop_r(.12), h['door_r'], 'hinge_door_r')): P, _ = SIDE(lp, .004); hull('col_' + n + k, np.vstack([P, P - V(.085, 0, 0)]) * f, s, at * f, p + k, True)
        yt = float(REAR(.6, .5)) + .06; q = [(w(y, z) - a, y, z) for y, z in ((YR + .36, .28), (ye - .02, .86), (yt, .30), (yt, .84)) for a in (.01, .13)]; hull('col_quarter_' + k, A(q) * f, s, here=True)
        if LID == 'trunk': cs = c_seam(.1); a, b = cs[0], cs[-1]; hull('col_cpillar_' + k, A([(w(y, z) - d, y, z) for y, z in ((ye - .02, .86), (a[0] + .01, a[1]), (b[0], b[1]), (b[0] - .05, b[1] - .03)) for d in (.01, .08)]) * f, s, here=True)
    if LID != 'trunk': return
    B = lambda x, t: BACK(A([[x, t]]))[0][0]; t0, t1 = back_window()[:, 1].min() - .03, back_window()[:, 1].max() + .03; hull('col_rear_window', [tuple(B(sg * x, t) - V(0, d * .6, d * .8)) for sg in (-1, 1) for x, t in ((.68, t0), (.56, t1)) for d in (0, .025)], s, here=True)
    yr = Y_RAIL - .05; hull('col_roof', [(sg * x, y, z) for sg in (-1, 1) for x, y, z in ((.60, .27, 1.31), (.60, yr, 1.30), (.50, .20, float(ROOF(.5, .2))), (.50, yr, float(ROOF(.5, yr))))] + [(0, -.45, float(ROOF(0, -.45)))], s, here=True)
    import common_trunk as T; y0 = float(T.SEAT(.86)); hull('col_shelf', box(-.68, .68, float(LID_FRONT(0)) + .06, y0 + .05, .845, .895), s, here=True); hull('col_seat_wall', [(sg * .69, y, z) for sg in (-1, 1) for y, z in ((float(T.SEAT(.40)), .40), (float(T.SEAT(.40)) + .12, .40), (y0, .86), (y0 + .12, .86))], s, here=True)
    L, _ = LIDC(lid_loop()[::4]); hull('col_trunk', np.vstack([L, L - V(0, 0, .02), LIDC(np.stack([np.repeat([-.6, 0, .6], 2), np.tile([float(LID_FRONT(0)), -2.05], 3)], 1))[0]]), s, h['hatch'], 'hinge_trunk', True)
def finish(s, screw): fasteners(s, screw); clips(s); mounts(s); collision(s)
