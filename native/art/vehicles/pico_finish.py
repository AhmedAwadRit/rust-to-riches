"""Last stage of the Pico: loose fasteners, empties that say where things go, and simple collision shapes."""
from pico_shape import *
from pico_cabin import CL, WC
import pico_chassis as C, pico_bay as B
from kit import *
import bmesh, bpy

def fasteners(s, screw):
    """Every fastener the data file names, except wheels and battery, which are placed with their parts."""
    f = V(-1, 1, 1); X, Y, Z = V(1, 0, 0), V(0, 1, 0), V(0, 0, 1); _, CM = C.caliper(); SM, SL = s.strut
    for k, c, right in (('fr', C.CF, 1), ('fl', C.CF * f, 0), ('rr', C.CR, 1), ('rl', C.CR * f, 0)):
        g = V(1, 1, 1) if right else f; front = k[0] == 'f'; K = ('knuckle_' if front else 'carrier_') + k; put = lambda fid, af, d, L, p, n, parent=K, nut=False: screw(s, fid, af, d, L, A(p) * g, A(n) * g, parent, nut); at = lambda *p: (C.CF if front else C.CR) + V(*p)
        put(f'hub_{k}_1', 22, 16, 0, at(C.FACE_X + .0022, 0, 0), X, K, True)
        if front:
            for i, z in enumerate((-.052, .052)): q = CM @ xf((-.0525, .093, z), (-1, 0, 0)); put(f'caliper_{k}_{i+1}', 13, 8, 34, C.CF + q[:3, 3], q[:3, 2])
            put(f'disc_{k}_1', 0, 6, 9, at(C.FACE_X, 0, .0480), X)
            put(f'strut_{k}_1', 17, 10, 0, app(SM, [(0, 0, SL + .006)])[0], SM[:3, 2], None, True)
            for i, z in enumerate((-.032, .012)): put(f'hub_{k}_{i+2}', 17, 10, 40, app(SM, [(.038, .0212, z)])[0], SM[:3, 1])
            for i, y in enumerate((1.250, .990)): put(f'arm_{k}_{i+1}', 19, 12, 46, V(.398, y + .0215, .212), Y, None)
            put(f'hub_{k}_4', 13, 8, 30, at(-.026, .0175, -.098), Y); put(f'tie_rod_{k}_1', 17, 10, 0, C.CF + V(-.062, -.128, .010) + V(0, 0, .036), Z, None, True)
        else:
            for i, a in enumerate((0, np.pi)): put(f'drum_{k}_{i+1}', 0, 6, 9, at(C.FACE_X, .056 * np.cos(a), .056 * np.sin(a)), X)
            d = C.SHOCK_HI - C.SHOCK_LO; L = np.linalg.norm(d); put(f'shock_{k}_1', 13, 8, 0, C.SHOCK_HI + unit(d) * .012, unit(d), None, True); put(f'shock_{k}_2', 17, 10, 38, C.SHOCK_LO + V(.0165, 0, 0), X, None)
    y, z = C.RACK[1:]
    for i, (sx, u) in enumerate(((-1, 1), (-1, -1), (1, 1), (1, -1))): screw(s, f'rack_{i+1}', 13, 8, 30, V(sx * .215, y - .004 + u * .027, z - .030), -Z); screw(s, f'antiroll_{i+1}', 13, 8, 22, V(sx * .285, .888 + u * .0275, .2445), -Z)
    for i, sx in enumerate((-1, 1)): screw(s, f'beam_{i+1}', 19, 12, 56, C.PIV * V(sx, 1, 1) + V(sx * .0265, 0, 0), V(sx, 0, 0)); screw(s, f'exhaust_front_{i+1}', 13, 8, 24, C.EX[0] + V(sx * .036, 0, -.0092), -Z); screw(s, f'brake_servo_{i+1}', 13, 8, 0, V(-.335 + sx * .036, .806 + .0932, .668), Y, None, True); screw(s, f'radiator_{i+1}', 10, 6, 18, V((B.RX0 + .09, B.RX1 - .09)[i], B.RY + .006, B.RZ1 + .033), Z); screw(s, f'coolant_tank_{i+1}', 0, 5, 14, V(.085 + sx * .087, .828, .760), Y); screw(s, f'tank_{i+1}', 13, 8, 28, V(-.175 + (-.14, .13)[i], -.765 + .1235, .262 - .058), unit(V(0, .5, -1)))
    for fid, (p, n) in s.seats.items(): screw(s, fid, 13, 8, 26, p, n)
    for i, (sx, sz) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1))): screw(s, f'fan_{i+1}', 0, 5, 12, B.FAN + V(sx * .165 * .7071 * 1.08 * .97 * 1, -.0146, sz * .165 * .7071 * .92 * .97), -Y)
    for h, p, n in (('top', (B.RX0 + .020, B.RY - .050, B.RZ1 - .055), (0, -1, 0)), ('bottom', (B.RX1 + .027, B.RY, B.RZ0 + .045), (1, 0, 0))): M = xf(p, n); r = .0192 if h == 'top' else .0180; screw(s, f'hose_{h}_1', 0, 5, 10, app(M, [(r + .0045, .0075, 0)])[0], M[:3, 1])
    for h, p, n in (('top', (-.106, 1.4116, .5958), (0, .97, .24)), ('bottom', (.300, 1.4820, .4622), (0, .99, .12))): M = xf(p, n); r = .0192 if h == 'top' else .0180; screw(s, f'hose_{h}_2', 0, 5, 10, app(M, [(r + .0045, .0075, 0)])[0], M[:3, 1])
    for k, sx in (('l', -1), ('r', 1)):
        for i, (u, v) in enumerate(((-1, -.245), (1, -.245), (1, .205), (-1, .205))): screw(s, f'seat_{k}_{i+1}', 13, 8, 22, V(sx * .34 + u * .205, -.215 + v, .2732), Z)

def clips(s):
    """What holds without a thread: spring clips, plugs and the end of the locking strip. Origin at the seat, local +z is the way it pulls off."""
    from pico_trim import screen_loop
    def put(fid, p, n, x, fn): M = xf(p, n, x); m = MB(); fn(m, M); s.add('bolt_' + fid, m, None, None, M)
    def clip(m, M): rbox(m, (0, 0, .0016), (.013, .030, .0032), .001, 1, M, 'steel_zinc'); rbox(m, (0, .0125, .0050), (.013, .005, .0045), .001, 1, M, 'steel_zinc'); rbox(m, (0, -.0135, .0032), (.017, .005, .0064), .001, 1, M, 'steel_zinc')
    def plug(m, M): rbox(m, (-.010, 0, .006), (.018, .021, .015), .002, 1, M, 'plastic_ivory'); rbox(m, (.010, 0, .006), (.018, .024, .018), .002, 1, M, 'plastic_black'); rbox(m, (.004, 0, .0158), (.016, .006, .0025), .0006, 1, M, 'plastic_black')
    put('fuse_box_1', V(-.5512, .905, .770), (1, 0, 0), (0, 1, 0), clip); put('heater_core_1', V(-.050, .6230, .590), (0, -1, 0), (1, 0, 0), clip); put('loom_1', V(-.395, .8255, .806), (0, .15, 1), (1, 0, 0), plug); put('loom_2', V(-.5855, 1.545, .7225), (.15, 0, 1), (0, 1, 0), plug)
    P, N = SCREEN(screen_loop(.009), .0085); k = np.argmin(np.abs(P[:, 0] - .30) + 9 * (P[:, 2] - P[:, 2].min())); put('seal_windshield_1', P[k], N[k], P[k + 1] - P[k - 1], lambda m, M: rbox(m, (0, 0, .0006), (.034, .0075, .0022), .0008, 1, M, 'chrome'))
def mounts(s):
    s.empty('mount_driver_eye', (-.340, -.170, 1.130)); s.empty('mount_passenger_eye', (.340, -.170, 1.130))
    for k, sx in (('l', -1), ('r', 1)): s.empty('mount_jack_f' + k, (sx * .690, .500, .172)); s.empty('mount_jack_r' + k, (sx * .690, -.700, .172)); s.empty('mount_lift_f' + k, (sx * .660, .420, .168)); s.empty('mount_lift_r' + k, (sx * .660, -.640, .168)); s.empty('mount_stand_f' + k, (sx * .400, .560, .153)); s.empty('mount_stand_r' + k, (sx * .480, -.840, .250))
    for k, o in (('f', 'plate_f'), ('r', 'plate_r')): M = s.world[o]; s.empty('mount_plate_' + k, None, 'hinge_hatch' if k == 'r' else None, M)
    s.empty('mount_dipstick_view', (0, 2.05, 1.35)); s.empty('mount_spare', (-.115, -1.385, .322)); s.empty('mount_hood_stay', (-.52, 1.33, 1.10))

def hull(name, pts, s, at=(0, 0, 0), parent=None):
    bm = bmesh.new(); [bm.verts.new(p) for p in A(pts)]; r = bmesh.ops.convex_hull(bm, input=bm.verts); bmesh.ops.delete(bm, geom=list({*r['geom_interior'], *r['geom_unused']}), context='VERTS'); bm.normal_update(); bmesh.ops.triangulate(bm, faces=bm.faces)
    P = A([v.co[:] for v in bm.verts]); F = A([[v.index for v in f.verts] for f in bm.faces]) if bm.verts.index_update() is None else None; bm.free(); m = MB(); m.add(P, F, P[F][:, :, :2], None, 'collision'); o = s.add(name, m, at, parent); o.display_type = 'WIRE'; o.hide_render = True; return o
def box(x0, x1, y0, y1, z0, z1): return [(x, y, z) for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)]
def collision(s):
    """Open cabin, open engine bay, open trunk. Names say what they are, each piece is convex."""
    hull('col_floor', box(-.62, .62, -.60, .80, .165, .235), s); hull('col_floor_rear', box(-.60, .60, -1.66, -.60, .27, .425), s); hull('col_bulkhead', box(-.66, .66, .775, .815, .20, .86), s)
    hull('col_dash', [(x, y, z) for x in (-.655, .655) for y, z in ((.45, .87), (.45, .60), (.78, .60), (.80, .885), (.60, .885))], s); hull('col_front', [(x, y, z) for x in (-.70, .70) for y, z in ((1.60, .27), (1.60, .70), (1.74, .70), (1.80, .55), (1.82, .30), (1.76, .22))], s)
    for k, sx in (('l', -1), ('r', 1)):
        T = lambda P: [(sx * p[0], p[1], p[2]) for p in P]
        hull('col_wing_' + k, T(box(.50, .77, .70, 1.62, .60, .735)), s); hull('col_sill_' + k, T(box(.62, .755, -.60, .72, .165, .285)), s); hull('col_apillar_' + k, T([(.655, .70, .86), (.72, .70, .86), (.72, .78, .86), (.655, .80, .86), (.52, .24, 1.31), (.58, .24, 1.31), (.58, .30, 1.31), (.52, .32, 1.31)]), s)
        hull('col_quarter_' + k, T([(.60, -.555, .25), (.765, -.555, .25), (.60, -1.70, .32), (.745, -1.66, .32), (.62, -.555, .90), (.745, -.555, .90), (.60, -1.52, .90), (.715, -1.52, .90)]), s); hull('col_bpillar_' + k, T([(.63, -.55, .90), (.73, -.55, .90), (.63, -1.50, .90), (.71, -1.50, .90), (.54, -.50, 1.33), (.60, -.50, 1.33), (.54, -1.36, 1.33), (.58, -1.36, 1.33)]), s)
    hull('col_roof', [(x, y, z) for x, y, z in ((-.59, .28, 1.315), (.59, .28, 1.315), (-.58, -1.38, 1.325), (.58, -1.38, 1.325), (-.50, .22, 1.395), (.50, .22, 1.395), (-.50, -1.34, 1.395), (.50, -1.34, 1.395), (0, -.55, 1.412))], s); hull('col_tail', [(x, y, z) for x in (-.70, .70) for y, z in ((-1.64, .24), (-1.64, .52), (-1.76, .54), (-1.80, .40), (-1.78, .24))], s)
    h = s.h; hood = [(x, y, z) for x in (-.70, .70) for y, z in ((.85, .84), (.85, .775), (1.70, .69), (1.735, .715), (1.70, .765))] + [(x, y, z) for x in (-.4, .4) for y, z in ((.85, .905), (1.66, .80))]; hull('col_hood', hood, s, h['hood'], 'hinge_hood')
    hull('col_hatch', [(x, y, z) for x in (-.56, .56) for y, z in ((-1.40, 1.345), (-1.44, 1.385), (-1.64, .88), (-1.60, .86), (-1.745, .56), (-1.70, .55), (-1.72, .86))], s, h['hatch'], 'hinge_hatch')
    for k, sx in (('l', -1), ('r', 1)): d = [(.655, .625, .30), (.765, .640, .30), (.655, .640, .86), (.745, .640, .86), (.665, -.515, .30), (.775, -.520, .30), (.650, -.515, .90), (.750, -.520, .90), (.55, .235, 1.300), (.585, .235, 1.300), (.55, -.470, 1.305), (.590, -.475, 1.305)]; hull('col_door_' + k, [(sx * p[0], p[1], p[2]) for p in d], s, h['door'] * V(sx, 1, 1), 'hinge_door_' + k)
def finish(s, screw): fasteners(s, screw); clips(s); mounts(s); collision(s)
