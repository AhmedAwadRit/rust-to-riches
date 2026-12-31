"""Last stage of the Goshawk: the shared fasteners, clips and places; seat bolts and collision shapes are this car's own (two doors, a roof, and a trunk with a lid)."""
from common_finish import *
from common_finish import hull, box
import common_inner as I
import common_trunk as TK
import goshawk_dash as D
def seats(s, screw):
    """Four bolts through the feet of each seat, beside the rail."""
    for k, sx in (('l', -1), ('r', 1)):
        for i, (u, v) in enumerate(((-1, -1), (1, -1), (1, 1), (-1, 1))): screw(s, f'seat_{k}_{i+1}', 13, 8, 22, V(sx * D.SEAT[0] + u * (D.BOLT_X + .008), D.SEAT[1] + (D.BOLT_Y if v > 0 else -.214), D.FL + .0300), V(0, 0, 1))
def collision(s):
    """Open cabin, open engine bay, open trunk. Each piece is convex, in the places of this car."""
    w = lambda y, z: float(smooth_side(y, z)); h = s.h; hl = lambda n, p, *a: hull(n, p, s, *a, here=True); T_ = lambda P, sx: A(P, float) * V(sx, 1, 1); both = lambda P: [(sg * x, y, z) for sg in (-1, 1) for x, y, z in P]; FL, FF = D.FL, D.FIRE
    hl('col_floor', box(-.66, .66, -.70, FF, .158, FL + .012)); hl('col_tunnel', both([(x, y, z) for y, t in ((-.66, .430), (-.03, .470), (.30, .474)) for x, z in ((.150, FL), (.105, t))])); hl('col_floor_rear', box(-.60, .60, -1.98, -1.05, .300, .400)); hl('col_heel', both([(.62, -.70, .190), (.62, -.76, .330), (.62, -1.08, .330), (.62, -1.08, .400), (.62, -.80, .400), (.62, -.70, .202)]))
    hl('col_bulkhead', box(-.66, .66, FF - .006, FF + .026, .20, .800)); hl('col_dash', both([(.64, .066, .845), (.64, .060, .705), (.64, .110, .605), (.64, .34, .600), (.60, .37, .840), (.60, .16, .862)]))
    hl('col_front', both([(.62, 2.05, .28), (.62, 2.05, .66), (.62, 2.15, .64), (.60, 2.15, .30), (.20, 2.25, .62), (.20, 2.25, .32)])); hl('col_tail', both([(.62, -1.94, .29), (.62, -1.94, .72), (.58, -1.985, .70), (.58, -1.975, .32), (.20, -2.03, .70), (.20, -2.02, .32)]))
    ys = lambda z: float(TK.SEAT(z)); hl('col_seat_wall', both([(.66, ys(.40), .40), (.66, ys(.40) - .06, .40), (.62, ys(.86), .86), (.62, ys(.86) - .06, .86)])); hl('col_shelf', box(-.60, .60, -1.430, ys(.86) + .01, .838, .872))
    hl('col_rear_window', [tuple(BACK(A([[sg * x, t]]))[0][0] - WN * d) for sg in (-1, 1) for x, t in ((.60, .325), (.46, .840)) for d in (0, .028)])
    hl('col_roof', both([(x, y, float(ROOF(x, y)) - d) for x, y in ((.47, -.10), (.25, -.09), (.47, -.90), (.25, -.91), (.30, -.50), (.47, -.50)) for d in (0, .040)]))
    for k, sx in (('l', -1), ('r', 1)):
        q = lambda y, z, d=.08: [(w(y, z) - .008, y, z), (w(y, z) - d, y, z)]; f = V(sx, 1, 1); top = lambda x, y: float(H(x, y) if y > -.4 else DECK(x, y)) - .006
        hl('col_wing_' + k, T_([(x, y, z) for y in (.42, 1.20, 1.98) for x, z in ((I.WALL + .010, .60), (w(y, .60) - .012, .60), (w(y, .72) - .012, .72), (.655, min(top(.655, y), float(zs(y)) + .02)), (I.WALL + .010, float(zs(y)) - .01))], sx)); hl('col_sill_' + k, T_(box(.640, .755, YE, YD, .180, SILL - .006), sx))
        a = A0 + V(-A_DIR[1], A_DIR[0]) * .010; hl('col_apillar_' + k, T_([(w(y, z) - d, y + e, z) for y, z in (a, a + A_DIR * .44) for d in (.006, .070) for e in (-.012, .034)], sx))
        cs = c_seam(.1); c0, c1 = cs[0], cs[-1]; hl('col_quarter_' + k, T_([p for y, z in ((YE - .008, .29), (YE - .008, WAIST - .02), (-1.98, .42), (-1.98, .78), (-1.45, .29), (-1.45, .82)) for p in q(y, z, .12)], sx)); hl('col_bpillar_' + k, T_(q(YE - .008, WAIST - .03) + q(YE - .075, WAIST - .03) + q(YE - .004, float(RAIL_ROOF(YE)) - .02) + q(YE - .055, float(RAIL_ROOF(YE)) - .02), sx)); hl('col_cpillar_' + k, T_(q(c0[0] + .02, c0[1] - .02) + q(c0[0] + .24, WAIST - .01) + q(c1[0], c1[1] - .02) + q(c1[0] - .06, c1[1] - .05), sx))
        P, _ = SIDE(door_loop(.12), .004); P = P[[i for i in range(len(P)) if i == 0 or np.linalg.norm(P[i] - P[i - 1]) > .03]][::2]; hl('col_door_' + k, np.vstack([P, P - V(.085, 0, 0)]) * f, h['door'] * f, 'hinge_door_' + k)
    P, _ = HOOD(hood_outline()[::6]); mid, _ = HOOD(A([(x, y) for x in (0, .30, -.30) for y in (.55, 1.0, 1.4, 1.8)])); hl('col_hood', np.vstack([P, P - V(0, 0, .022), mid]), h['hood'], 'hinge_hood'); P, _ = LIDC(lid_loop()[::5]); mid, _ = LIDC(A([(x, y) for x in (0, .35, -.35) for y in (-1.60, -1.85)])); hl('col_trunk', np.vstack([P, P - V(0, 0, .020), mid]), h['hatch'], 'hinge_trunk')
def spare(s):
    """The shared places put the spare wheel into a well; here it lies on the floor."""
    if 'mount_spare' in s.o: bpy.data.objects.remove(s.o.pop('mount_spare')); s.world.pop('mount_spare', None)
    s.empty('mount_spare', V(*D.SPARE[:3, 3]))
def finish(s, screw): fasteners(s, lambda s_, fid, *a, **k: None if fid.startswith('seat_') else screw(s_, fid, *a, **k)); seats(s, screw); clips(s); mounts(s); spare(s); collision(s)
