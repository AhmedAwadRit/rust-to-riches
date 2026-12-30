"""Last stage of the Quarry: what holds without a thread, empties that say where things go, simple collision shapes."""
from kit import *
from car import *
from hauler_finish import hull, box
from quarry_inner import FIRE, FLO, WALL, SUP
from quarry_bay import ZS
from quarry_dash import HC
def clips(s):
    """Spring clips, plugs and the end of the locking strip. Origin at the seat, local +z is the way it pulls off."""
    def put(fid, p, n, x, fn): M = xf(p, n, x); m = MB(); fn(m, M); s.add('bolt_' + fid, m, None, None, M)
    def clip(m, M): rbox(m, (0, 0, .0016), (.013, .030, .0032), .001, 1, M, 'steel_zinc'); rbox(m, (0, .0125, .0050), (.013, .005, .0045), .001, 1, M, 'steel_zinc'); rbox(m, (0, -.0135, .0032), (.017, .005, .0064), .001, 1, M, 'steel_zinc')
    def plug(m, M): rbox(m, (-.010, 0, .006), (.018, .021, .015), .002, 1, M, 'plastic_ivory'); rbox(m, (.010, 0, .006), (.018, .024, .018), .002, 1, M, 'plastic_black'); rbox(m, (.004, 0, .0158), (.016, .006, .0025), .0006, 1, M, 'plastic_black')
    q, n = app(s.fuse, [(-.5512, .905, .770), (.4488, .905, .770)]); put('fuse_box_1', q, n - q, (0, 1, 0), clip); put('heater_core_1', HC + V(-.060, -.0612, .010), (0, -1, 0), (1, 0, 0), clip)
    put('loom_1', V(.320, FIRE + .0215, 1.095), (0, 1, .1), (1, 0, 0), plug); put('loom_2', V(-WALL + .0215, 1.045, 1.084), (1, 0, .1), (0, 1, 0), plug)
    P, N = SCREEN(screen_loop(.009), .0085); k = int(np.argmin(np.abs(P[:, 0] - .36) + 9 * (P[:, 2] - P[:, 2].min()))); put('seal_windshield_1', P[k], N[k], P[k + 1] - P[k - 1], lambda m, M: rbox(m, (0, 0, .0006), (.034, .0075, .0022), .0008, 1, M, 'chrome'))
def mounts(s):
    """The car stands and hangs on its frame, so jack, lift and stands all go there."""
    s.empty('mount_driver_eye', EYE); s.empty('mount_passenger_eye', V(*EYE) * [-1, 1, 1]); r = FRAME['x']; R = FRAME['rail'][::-1]; low = lambda y: float(np.interp(y, [a[0] for a in R], [a[1] - a[2] / 2 for a in R]))
    for k, sx in (('l', -1), ('r', 1)):
        for n, f, b in (('jack', .640, -.560), ('lift', .500, -.440), ('stand', 1.660, -1.660)): s.empty(f'mount_{n}_f{k}', V(sx * r, f, low(f))); s.empty(f'mount_{n}_r{k}', V(sx * r, b, low(b)))
    s.empty('mount_plate_f', None, None, s.world['plate_f']); s.empty('mount_plate_r', None, None, s.world['plate_r']); s.empty('mount_dipstick_view', V(.10, 2.00, 1.62)); s.empty('mount_hood_stay', V(-.610, SUP + .0625, ZS + .012))
def collision(s):
    """Open cabin, open engine bay, open load space. Each piece is convex; names of lids belong to their hinges."""
    h = s.h; H = lambda n, p, *a: hull('col_' + n, p, s, *a); two = lambda P: [(x * i, y, z) for x, y, z in P for i in (-1, 1)]
    def around(n): P = np.vstack([np.array([v.co[:] for v in s.o[n].data.vertices])]) + s.world[n][:3, 3]; a, b = P.min(0), P.max(0); return box(a[0], b[0], a[1], b[1], a[2], b[2])
    H('floor', box(-.72, .72, -1.77, .55, .665, .7385)); H('toe', two([(.72, y, z) for y, z in ((.55, .665), (.55, .7385), (.83, .965), (.83, .900))])); H('bulkhead', box(-.76, .76, .800, .845, .92, 1.145)); H('frame', box(-.45, .45, -1.79, 1.75, .50, .645))
    H('dash', two([(.733, y, z) for y, z in ((.42, 1.205), (.40, 1.165), (.40, .955), (.575, .945), (.735, 1.0), (.735, 1.212))])); H('front', two([(.72, y, z) for y, z in ((1.60, .60), (1.60, 1.102), (1.765, 1.102), (1.785, .96), (1.775, .72), (1.70, .60))])); H('bumper_front', around('bumper_front')); H('bumper_rear', around('bumper_rear'))
    H('roof', two([(.735, .47, 1.788), (.735, -1.50, 1.772), (.60, .42, 1.840), (.60, -1.45, 1.836), (.30, -.50, 1.872)])); H('bench', [(x, y, z) for x in (-.525, .525) for y, z in ((-.625, .75), (-.625, .92), (-1.12, .75), (-1.12, .92))]); H('bench_back', [(x, y, z) for x in (-.525, .525) for y, z in ((-1.06, .90), (-1.15, .88), (-1.17, 1.37), (-1.255, 1.36))])
    H('tail_low', two([(.760, y, z) for y in (-1.80, -1.75) for z in (.65, .70)])); H('tail_top', two([(x, y, z) for x, y, z in ((.66, -1.655, 1.735), (.66, -1.60, 1.735), (.62, -1.63, 1.80), (.62, -1.54, 1.80))]))
    for k, sx in (('l', -1), ('r', 1)):
        T = lambda P: [(sx * p[0], p[1], p[2]) for p in P]
        H('wing_' + k, T([(.56, .84, .80), (.56, .84, 1.13), (.83, .84, .86), (.765, .84, 1.215), (.56, 1.69, .82), (.56, 1.69, 1.10), (.815, 1.66, .86), (.745, 1.69, 1.165)])); H('sill_' + k, T(box(.66, .815, -.78, .79, .55, .592))); H('step_' + k, T(box(.66, .735, -.40, .62, .59, .738))); H('cowlside_' + k, T(box(.715, .825, .645, .84, .56, 1.225)))
        H('apillar_' + k, T([(.70, .72, 1.23), (.79, .64, 1.23), (.79, .76, 1.23), (.70, .77, 1.23), (.64, .49, 1.785), (.725, .40, 1.785), (.725, .53, 1.785), (.63, .54, 1.785)])); H('bpillar_' + k, T([(x, y, z) for z, a, b in ((.60, .745, .815), (1.23, .735, .815), (1.78, .645, .728)) for x in (a, b) for y in (-.365, -.495)]))
        H('side_low_' + k, T([(x, y, z) for y in (-.49, -1.75) for x, z in ((.775, .735), (.832, .735), (.765, 1.255), (.815, 1.255))])); H('side_top_' + k, T([(x, y, z) for y in (-.49, -1.60) for x, z in ((.780, 1.255), (.815, 1.255), (.690, 1.78), (.728, 1.78))])); H('corner_' + k, T([(.60, -1.80, .68), (.80, -1.77, .68), (.60, -1.74, .68), (.60, -1.80, 1.205), (.80, -1.77, 1.205), (.60, -1.74, 1.205), (.53, -1.655, 1.745), (.70, -1.63, 1.745), (.53, -1.59, 1.745)])); H('well_' + k, T([(x, y, z) for x in (.545, .79) for y, z in ((-1.55, .735), (-.91, .735), (-1.42, .845), (-1.04, .845))]))
    H('hood', two([(.70, .80, 1.17), (.70, .80, 1.215), (.70, 1.78, 1.120), (.70, 1.74, 1.165), (.35, .80, 1.248), (.35, 1.74, 1.206), (.50, 1.80, 1.140)]), h['hood'], 'hinge_hood'); H('tailgate', two([(.592, -1.806, .695), (.592, -1.755, .695), (.592, -1.800, 1.205), (.592, -1.750, 1.205), (.510, -1.648, 1.732), (.510, -1.600, 1.732)]), h['hatch'], 'hinge_tailgate')
    for k, sx in (('l', -1), ('r', 1)): d = [(x, y, z) for z, a, b, y0, y1 in ((.595, .740, .815, -.355, .635), (1.235, .735, .820, -.355, .635), (1.765, .655, .728, -.350, .415)) for x in (a, b) for y in (y0, y1)]; H('door_' + k, [(sx * p[0], p[1], p[2]) for p in d], h['door'] * V(sx, 1, 1), 'hinge_door_' + k)
def build(s, B): clips(s); mounts(s); collision(s)
