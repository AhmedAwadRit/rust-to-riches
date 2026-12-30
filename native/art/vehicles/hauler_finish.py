"""Last stage of the Hauler: what holds without a thread, empties that say where things go, simple collision shapes."""
import bmesh
from kit import *
from car import *
from hauler_inner import FIRE, FLO, WALL
def clips(s):
    """Spring clips, plugs and the end of the locking strip. Origin at the seat, local +z is the way it pulls off."""
    def put(fid, p, n, x, fn): M = xf(p, n, x); m = MB(); fn(m, M); s.add('bolt_' + fid, m, None, None, M)
    def clip(m, M): rbox(m, (0, 0, .0016), (.013, .030, .0032), .001, 1, M, 'steel_zinc'); rbox(m, (0, .0125, .0050), (.013, .005, .0045), .001, 1, M, 'steel_zinc'); rbox(m, (0, -.0135, .0032), (.017, .005, .0064), .001, 1, M, 'steel_zinc')
    def plug(m, M): rbox(m, (-.010, 0, .006), (.018, .021, .015), .002, 1, M, 'plastic_ivory'); rbox(m, (.010, 0, .006), (.018, .024, .018), .002, 1, M, 'plastic_black'); rbox(m, (.004, 0, .0158), (.016, .006, .0025), .0006, 1, M, 'plastic_black')
    q, n = app(s.fuse, [(-.5512, .905, .770), (.4488, .905, .770)]); put('fuse_box_1', q, n - q, (0, 1, 0), clip); put('heater_core_1', V(.330, .9838, .955), (0, -1, 0), (1, 0, 0), clip)
    put('loom_1', V(.250, FIRE + .0215, 1.064), (0, 1, .1), (1, 0, 0), plug); put('loom_2', V(-WALL + .0215, 2.045, 1.012), (1, 0, .1), (0, 1, 0), plug)
    P, N = SCREEN(screen_loop(.009), .0085); k = int(np.argmin(np.abs(P[:, 0] - .42) + 9 * (P[:, 2] - P[:, 2].min()))); put('seal_windshield_1', P[k], N[k], P[k + 1] - P[k - 1], lambda m, M: rbox(m, (0, 0, .0006), (.034, .0075, .0022), .0008, 1, M, 'chrome'))
def mounts(s):
    """The car stands and hangs on its frame, so jack, lift and stands all go there."""
    s.empty('mount_driver_eye', EYE); s.empty('mount_passenger_eye', V(*EYE) * [-1, 1, 1]); r = FRAME['x']; low = lambda y: (lambda m, h: float(np.interp(-y, [-a[0] for a in FRAME['rail']], [a[1] - a[2] / 2 for a in FRAME['rail']])))(0, 0)
    for k, sx in (('l', -1), ('r', 1)):
        for n, f, b in (('jack', 1.18, -.62), ('lift', 1.05, -.55), ('stand', 2.10, -1.95)): s.empty(f'mount_{n}_f{k}', V(sx * r, f, low(f))); s.empty(f'mount_{n}_r{k}', V(sx * r, b, low(b)))
    for k in 'fr': s.empty('mount_plate_' + k, None, None, s.world['plate_' + k])
    s.empty('mount_dipstick_view', V(-.15, 2.72, 1.55)); s.empty('mount_hood_stay', V(-.700, 2.335, 1.056))
def hull(name, pts, s, at=(0, 0, 0), parent=None):
    bm = bmesh.new(); [bm.verts.new(p) for p in A(pts, float)]; r = bmesh.ops.convex_hull(bm, input=bm.verts); bmesh.ops.delete(bm, geom=list({*r['geom_interior'], *r['geom_unused']}), context='VERTS'); bm.normal_update(); bmesh.ops.triangulate(bm, faces=bm.faces); bm.verts.index_update()
    P = A([v.co[:] for v in bm.verts]); F = A([[v.index for v in f.verts] for f in bm.faces]); bm.free(); m = MB(); m.add(P, F, P[F][:, :, :2], None, 'collision'); o = s.add(name, m, at, parent); o.display_type = 'WIRE'; o.hide_render = True; return o
def box(x0, x1, y0, y1, z0, z1): return [(x, y, z) for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)]
def collision(s):
    """Open cab, open engine bay, open bed. Each piece is convex; names of lids belong to their hinges."""
    h = s.h; H = lambda n, p, *a: hull('col_' + n, p, s, *a)
    H('floor', box(-.80, .80, -.38, .86, .56, .632)); H('toe', [(x, y, z) for x in (-.80, .80) for y, z in ((.86, .56), (.86, .63), (1.16, .86), (1.16, .80))]); H('bulkhead', box(-.84, .84, 1.12, 1.165, .80, 1.09)); H('frame', box(-.46, .46, -2.50, 2.40, .42, .56))
    H('dash', [(x, y, z) for x in (-.845, .845) for y, z in ((.66, 1.17), (.65, .94), (.98, .985), (1.09, 1.17), (.68, 1.125))]); H('front', [(x, y, z) for x in (-.82, .82) for y, z in ((2.19, .50), (2.19, 1.055), (2.44, 1.055), (2.51, .95), (2.51, .76), (2.40, .50))]); H('bumper_front', box(-.96, .96, 2.45, 2.645, .475, .675)); H('bumper_rear', box(-.98, .98, -2.68, -2.56, .495, .73))
    H('backwall', [(x, y, z) for x, y0, y1, z in ((.84, -.42, -.375, .56), (.84, -.42, -.375, 1.19), (.70, -.355, -.32, 1.68)) for y in (y0, y1) for x in (x, -x)]); H('roof', [(x * i, y, z) for x, y, z in ((.74, .70, 1.665), (.74, -.33, 1.665), (.62, .62, 1.735), (.62, -.30, 1.735)) for i in (-1, 1)] + [(0, .2, 1.757)])
    H('bed', box(-.80, .80, -2.53, -.50, .690, .745)); H('bed_front', box(-.96, .96, -.50, -.455, .56, 1.145))
    for k, sx in (('l', -1), ('r', 1)):
        T = lambda P: [(sx * p[0], p[1], p[2]) for p in P]
        H('wing_' + k, T([(.66, 1.16, .72), (.66, 1.16, 1.075), (.965, 1.16, .80), (.90, 1.16, 1.135), (.66, 2.32, .78), (.66, 2.32, 1.055), (.955, 2.32, .80), (.885, 2.32, 1.10)])); H('sill_' + k, T(box(.80, .955, -.40, 1.10, .425, .63))); H('apillar_' + k, T([(.84, 1.02, 1.18), (.93, 1.00, 1.18), (.93, 1.10, 1.18), (.84, 1.10, 1.18), (.715, .70, 1.665), (.79, .70, 1.665), (.79, .77, 1.665), (.70, .77, 1.665)])); H('cowlside_' + k, T(box(.84, .955, .98, 1.16, .62, 1.18)))
        H('bpillar_' + k, T([(.83, -.16, .62), (.965, -.16, .62), (.83, -.40, .62), (.965, -.40, .62), (.83, -.16, 1.18), (.955, -.16, 1.18), (.83, -.40, 1.18), (.955, -.40, 1.18)])); H('corner_' + k, T([(.80, -.17, 1.18), (.94, -.17, 1.18), (.80, -.40, 1.18), (.92, -.39, 1.18), (.69, -.19, 1.67), (.81, -.19, 1.67), (.69, -.33, 1.67), (.80, -.33, 1.67)]))
        H('bed_side_' + k, T(box(.80, .985, -2.55, -.455, .745, 1.149))); H('well_' + k, T(box(.58, .82, -1.95, -1.05, .74, .93)))
    H('hood', [(x * i, y, z) for x, y, z in ((.88, 1.16, 1.10), (.88, 1.16, 1.14), (.86, 2.46, 1.045), (.86, 2.46, 1.075), (.40, 1.16, 1.195), (.40, 2.40, 1.140), (.60, 2.505, 1.065)) for i in (-1, 1)], h['hood'], 'hinge_hood'); H('tailgate', [(x, y, z) for x in (-.785, .785) for y in (-2.578, -2.515) for z in (.735, 1.144)], h['hatch'], 'hinge_tailgate')
    for k, sx in (('l', -1), ('r', 1)): d = [(.835, .965, .47), (.965, .965, .47), (.835, -.14, .47), (.965, -.14, .47), (.835, .965, 1.17), (.955, .965, 1.17), (.835, -.14, 1.17), (.955, -.14, 1.17), (.775, .70, 1.63), (.815, .70, 1.63), (.775, -.13, 1.63), (.815, -.13, 1.63)]; H('door_' + k, [(sx * p[0], p[1], p[2]) for p in d], h['door'] * V(sx, 1, 1), 'hinge_door_' + k)
def build(s, B): clips(s); mounts(s); collision(s)
