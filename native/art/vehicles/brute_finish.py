"""Last stage of the Brute: what holds without a thread, empties that say where things go, simple collision shapes."""
from kit import *
from car import *
from hauler_finish import hull, box
from brute_inner import FIRE, FLO, WALL, SUP, SEAT, XI
from brute_bay import STAY
from brute_dash import HC
SPARE = V(-.275, -1.862, .612); TILT = unit(V(0, -.150, .989))   # the spare wheel leans against the step over the axle
def clips(s):
    """Spring clips, plugs and the end of the locking strip. Origin at the seat, local +z is the way it pulls off."""
    def put(fid, p, n, x, fn): M = xf(p, n, x); m = MB(); fn(m, M); s.add('bolt_' + fid, m, None, None, M)
    def clip(m, M): rbox(m, (0, 0, .0016), (.013, .030, .0032), .001, 1, M, 'steel_zinc'); rbox(m, (0, .0125, .0050), (.013, .005, .0045), .001, 1, M, 'steel_zinc'); rbox(m, (0, -.0135, .0032), (.017, .005, .0064), .001, 1, M, 'steel_zinc')
    def plug(m, M): rbox(m, (-.010, 0, .006), (.018, .021, .015), .002, 1, M, 'plastic_ivory'); rbox(m, (.010, 0, .006), (.018, .024, .018), .002, 1, M, 'plastic_black'); rbox(m, (.004, 0, .0158), (.016, .006, .0025), .0006, 1, M, 'plastic_black')
    q, n = app(s.fuse, [(-.5512, .905, .770), (.4488, .905, .770)]); put('fuse_box_1', q, n - q, (0, 1, 0), clip); put('heater_core_1', HC + V(-.060, -.0612, .010), (0, -1, 0), (1, 0, 0), clip)
    put('loom_1', V(.180, FIRE + .0215, .856), (0, 1, .1), (1, 0, 0), plug); put('loom_2', V(-WALL + .0215, 1.060, .822), (1, 0, .1), (0, 1, 0), plug)
    P, N = SCREEN(screen_loop(.009), .0085); k = int(np.argmin(np.abs(P[:, 0] - .42) + 9 * (P[:, 2] - P[:, 2].min()))); put('seal_windshield_1', P[k], N[k], P[k + 1] - P[k - 1], lambda m, M: rbox(m, (0, 0, .0006), (.034, .0075, .0022), .0008, 1, M, 'chrome'))
def mounts(s):
    """The car stands and hangs on its frame, so jack, lift and stands all go there."""
    s.empty('mount_driver_eye', EYE); s.empty('mount_passenger_eye', V(*EYE) * [-1, 1, 1]); r = FRAME['x']; R = FRAME['rail'][::-1]; low = lambda y: float(np.interp(y, [a[0] for a in R], [a[1] - a[2] / 2 for a in R]))
    for k, sx in (('l', -1), ('r', 1)):
        for n, f, b in (('jack', .560, -.400), ('lift', .480, -.330), ('stand', 1.720, -1.780)): s.empty(f'mount_{n}_f{k}', V(sx * r, f, low(f))); s.empty(f'mount_{n}_r{k}', V(sx * r, b, low(b)))
    for k in 'fr': s.empty('mount_plate_' + k, None, None, s.world['plate_' + k])
    s.empty('mount_dipstick_view', V(-.10, 2.00, 1.32)); s.empty('mount_hood_stay', V(-.590, STAY[0] - .010, STAY[1] + .010))
def collision(s):
    """Open cabin, open engine bay, open trunk. Each piece is convex; names of lids belong to their hinges."""
    h = s.h; H = lambda n, p, *a: hull('col_' + n, p, s, *a); two = lambda P: [(x * i, y, z) for x, y, z in P for i in (-1, 1)]; w = lambda y, z: float(smooth_side(y, z))
    def around(n): P = np.vstack([np.array([v.co[:] for v in s.o[n].data.vertices])]) + s.world[n][:3, 3]; a, b = P.min(0), P.max(0); return box(a[0], b[0], a[1], b[1], a[2], b[2])
    H('floor', box(-.72, .72, -.64, .56, .240, .286)); H('toe', two([(.72, y, z) for y, z in ((.56, .240), (.56, .286), (.84, .530), (.84, .465))])); H('bulkhead', box(-.76, .76, .840, .885, .46, .905)); H('floor_axle', two([(XI, y, z) for y, z in ((-.65, .30), (-.65, .470), (-1.08, .594), (-1.56, .594), (-1.62, .54), (-1.56, .50), (-1.0, .42))])); H('floor_trunk', box(-.80, .80, -2.235, -1.60, .455, .495))
    H('frame', box(-.46, .46, -.48, .66, .165, .262)); H('frame_front', box(-.46, .46, .95, 2.17, .335, .450)); H('frame_rear', box(-.46, .46, -2.15, -1.62, .370, .468))
    H('dash', two([(.748, y, z) for y, z in ((.560, .925), (.548, .90), (.546, .725), (.660, .706), (.790, .755), (.805, .932))])); H('front', two([(.80, y, z) for y, z in ((1.835, .42), (1.835, .782), (2.262, .782), (2.285, .60), (2.250, .42))])); H('bumper_front', around('bumper_front')); H('bumper_rear', around('bumper_rear'))
    H('roof', two([(.655, .32, 1.200), (.655, -.80, 1.208), (.58, .355, 1.236), (.58, -.88, 1.250), (.30, -.25, 1.322), (.30, .355, 1.262), (.30, -.92, 1.282)])); H('bench', two([(.588, y, z) for y, z in ((-.625, .475), (-.625, .625), (-1.07, .50), (-1.07, .640))])); H('bench_back', two([(.60, y, z) for y, z in ((-1.02, .640), (-1.09, .600), (-1.145, .890), (-1.220, .865))]))
    H('shelf', two([(.80, -1.205, .860), (.80, -1.205, .888), (.72, -1.435, .930), (.72, -1.435, .968)])); H('seat_wall', two([(.80, -1.062, .600), (.80, -1.095, .585), (.80, -1.215, .870), (.80, -1.245, .860)])); H('tail', two([(.72, -2.205, .455), (.70, -2.262, .455), (.72, -2.205, .842), (.70, -2.285, .842)]))
    for k, sx in (('l', -1), ('r', 1)):
        T = lambda P: [(sx * p[0], p[1], p[2]) for p in P]
        H('wing_' + k, T([(WALL, .87, .68), (WALL, .87, .872), (.93, .87, .72), (.84, .87, .925), (WALL, 2.10, .66), (WALL, 2.10, .800), (.885, 2.10, .66), (.80, 2.10, .865)])); H('sill_' + k, T(box(.70, .940, -.62, .90, .216, .312))); H('cowlside_' + k, T(box(.735, .900, .800, .872, .26, .93)))
        H('apillar_' + k, T([(.735, .79, .925), (.820, .74, .925), (.820, .85, .925), (.740, .86, .925), (.610, .33, 1.205), (.690, .30, 1.205), (.690, .40, 1.205), (.615, .43, 1.205)])); H('bpillar_' + k, T([(x, y, z) for z, d in ((.31, .09), (.90, .09), (1.19, .075)) for y in (-.525, -.590) for x in (w(y, z) - d, w(y, z) - .006)]))
        H('cpillar_' + k, T([(w(y, z) - d, y, z) for y, z in ((-1.020, .925), (-1.440, .915), (-.800, 1.195), (-.985, 1.180)) for d in (.012, .080)])); H('side_top_' + k, T([(x, y, z) for y in (-.60, -2.12) for z in (.745, .885) for x in (w(y, z) - .085, w(y, z) - .008)])); H('side_front_' + k, T([(x, y, z) for y in (-.60, -.880) for z in (.312, .745) for x in (w(y, z) - .085, w(y, z) - .008)]))
        H('side_rear_' + k, T([(x, y, z) for y in (-1.800, -2.12) for z in (.345, .745) for x in (w(y, z) - .085, w(y, z) - .010)])); H('well_' + k, T([(x, y, z) for x in (XI, .87) for y, z in ((-.915, .46), (-1.765, .50), (-1.03, .670), (-1.65, .670), (-1.20, .770), (-1.48, .770))]))
    H('hood', two([(.690, .835, .905), (.690, .835, .936), (.690, 2.18, .825), (.690, 2.18, .866), (.30, .885, .962), (.30, 2.18, .886), (.52, 2.285, .800)]), h['hood'], 'hinge_hood'); L, _ = LIDC(lid_loop()[::4]); H('trunk', np.vstack([L, L - V(0, 0, .022), LIDC(np.stack([np.repeat([-.6, 0, .6], 2), np.tile([float(LID_FRONT(0)), -2.05], 3)], 1))[0]]), h['hatch'], 'hinge_trunk')
    for k, sx in (('l', -1), ('r', 1)): d = [(w(y, z) - q, y, z) for y, z in ((.805, .325), (-.525, .325), (.805, .80), (-.525, .80), (.745, .915), (-.525, .915), (.330, 1.180), (-.525, 1.205)) for q in (.085 if z < 1 else .045, .004)]; H('door_' + k, [(sx * p[0], p[1], p[2]) for p in d], h['door'] * V(sx, 1, 1), 'hinge_door_' + k)
def build(s, B): clips(s); mounts(s); collision(s)
