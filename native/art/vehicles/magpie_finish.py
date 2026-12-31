"""Last stage of the Magpie: the shared fasteners, clips and places, and simple collision shapes for a car without a roof."""
from common_finish import *
from common_finish import hull, box
import magpie_inner as MI
def collision(s):
    """Open tub, open engine bay, open trunk. Each piece is convex, in the places of this car."""
    w = lambda y, z: float(smooth_side(y, z)); h = s.h; hl = lambda n, p, *a: hull(n, p, s, *a, here=True); T_ = lambda P, sx: A(P, float) * V(sx, 1, 1); top = lambda x, y: float(T(x, y)) - .004; both = lambda P: [(sg * x, y, z) for sg in (-1, 1) for x, y, z in P]
    hl('col_floor', box(-.60, .60, -.64, .60, .150, .200)); hl('col_floor_rear', box(-.54, .54, -1.74, -.64, .26, .355)); hl('col_bulkhead', box(-.60, .60, .592, .626, .20, .79)); hl('col_dash', both([(.545, .398, .790), (.545, .398, .625), (.545, .58, .625), (.545, .56, .775), (.20, .58, .832), (.20, .41, .800)]))
    hl('col_front', both([(.62, 1.66, .28), (.62, 1.66, .67), (.62, 1.80, .66), (.60, 1.84, .32), (.30, 1.88, .60), (.30, 1.89, .32)])); hl('col_tail', both([(.62, -1.64, .30), (.62, -1.64, .74), (.60, -1.80, .72), (.60, -1.80, .32), (.30, -1.84, .70), (.30, -1.84, .34)]))
    hl('col_seat_wall', box(-.60, .60, -.872, -.836, .35, .80)); hl('col_ledge', box(-.60, .60, -.836, -.706, .35, .555)); hl('col_shelf', both([(.54, y, top(.54, y)) for y in (-.83, -1.05)] + [(.54, y, .735) for y in (-.83, -1.05)] + [(0, y, top(0, y)) for y in (-.83, -1.05)]))
    e = [(float(XS(z)), float(WS(XS(z), z)), z) for z in (.80, ZT)]; hl('col_screen_top', both([(x, float(WS(x, ZT)) + dy, ZT + dz) for x in (.55, .30) for dy in (-.015, .015) for dz in (-.006, .024)]))
    for k, sx in (('l', -1), ('r', 1)):
        f = V(sx, 1, 1); hl('col_apillar_' + k, T_([(x + dx, y + dy, z) for x, y, z in e for dx in (-.014, .016) for dy in (-.030, .014)], sx)); hl('col_sill_' + k, T_(box(.605, .730, YE, YD, .160, .255), sx))
        hl('col_wing_' + k, T_([(x, y, z) for y in (.62, 1.14, 1.70) for x, z in ((float(HX(y)) + .010, .62), (w(y, .60) - .012, .62), (w(y, .66) - .010, float(crest(y)) - .075), (.60, top(.60, y)), (float(HX(y)) + .010, top(float(HX(y)) + .010, y)))], sx))
        hl('col_quarter_' + k, T_([(x, y, z) for y in (YE - .006, -1.10, -1.66) for x, z in ((.57, .33), (w(y, .45) - .012, .33), (w(y, .60) - .012, .62), (.60, top(.60, y)), (.565, top(.565, y)))], sx))
        P, _ = SIDE(A([(q, z) for q in (YD - .003, (YD + YE) / 2, YE + .003) for z in (SILL + .003, .42, .60, float(ZR(q)) + .05, float(SLOT(q)))]), .002); In = np.array([(float(MI.IN(q, z)) - .012, q, z) for q in (YD - .003, YE + .003) for z in (SILL + .003, .60, float(crest(q)) - .012)]); hl('col_door_' + k, np.vstack([P, In]) * f, h['door'] * f, 'hinge_door_' + k)
    P, _ = HOOD(A([(x * float(HX(y)) * .985, y) for x in (-1, -.5, 0, .5, 1) for y in (.765, 1.05, 1.40, 1.70)])); hl('col_hood', np.vstack([P, P - V(0, 0, .020)]), h['hood'], 'hinge_hood'); P, _ = LIDC(A([(x * (.470 if y > -1.4 else .440), y) for x in (-1, -.5, 0, .5, 1) for y in (-1.08, -1.38, -1.675)])); hl('col_trunk', np.vstack([P, P - V(0, 0, .020)]), h['hatch'], 'hinge_trunk')
def jacking(s):
    """The front stands go 22 mm further out than the shared place: there this narrow car came up 26.2 cm with the jack at its end, and the game wants 26.4 before a stand fits under. Now 26.8."""
    import bpy
    for k, sx in (('l', -1), ('r', 1)):
        n = 'mount_stand_f' + k; p = s.world[n][:3, 3].copy(); bpy.data.objects.remove(s.o.pop(n)); s.world.pop(n, None); s.empty(n, V(sx * .372, p[1], p[2]))
def spare(s):
    """The shared places put the spare wheel into a well."""
    import bpy, magpie_dash as K
    if 'mount_spare' in s.o: bpy.data.objects.remove(s.o.pop('mount_spare')); s.world.pop('mount_spare', None)
    s.empty('mount_spare', V(*K.SPARE[:3, 3]))
def finish(s, screw):
    def at(s_, fid, d, af, l, p, *a):
        """The inner bolts of the seats go where this car's inner runner is: the shared place lies inside the tunnel."""
        if fid in ('seat_l_2', 'seat_l_3', 'seat_r_1', 'seat_r_4'):
            import magpie_dash as K
            c = (abs(p[0]) + .205); p = V(math.copysign(c - K.RUN_IN, p[0]), p[1], p[2])
        return screw(s_, fid, d, af, l, p, *a)
    fasteners(s, at); clips(s); mounts(s); collision(s); spare(s); jacking(s)
