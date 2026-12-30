"""The straight six's castings and pressed steel: block, head, gaskets, cover, oil pan, main caps. RTR_ENGINE=i6 blender -b --python i6_core.py -- [part ...]

The head is the four's, two cylinders longer and wider in the bore; the bottom end and the flange for the bell housing are the V8's.
"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
from parts_core import rail_inner

IRON = 'cast_iron_painted'
U, E = L.UP4, L.FACE                                # the four's head stands U lower; the head ends at +-E
own = lambda p: [f for f in L.F if f.part == p]
fst = lambda i: next(f for f in L.F if f.id == i)
WALL = [(100, -62), (100, -8), (76, 60), (58, 104), (-58, 104), (-76, 60), (-100, -8), (-100, -62)]     # crankcase across the engine
WET = [(x + a * 19, b * 51) for x in L.CYL for a in (1, -1) for b in (1, -1)]                       # water passages between block and head
DOWEL = [(277, -20), (-277, -20)]
SLING = lambda m: lathe([(0, 284.5), (37, 284.5), (37, 300), (0, 300)], (0, 0, 0), -X, 32, m)      # room for the oil slinger behind the last main bearing


def plug_line(c, s):
    return L.PLUG_TIP + (L.PLUGX[c], 0, 0) + L.PLUG_D * s


def block():
    s = Sdf()
    s.add(box((-288, -58, 50), (289, 58, 240), 4), k=0)
    for x in L.CYL:
        s.add(cyl((x, 0, 50), (x, 0, 239), 62, 61, r=2), k=5)
    for f in own('cylinder_head'):
        s.add(cyl(V(*f.seat[:2], 160), V(*f.seat[:2], 240), 12.5, 15), k=6)
    s.add(ext(rect(-289, -67, 289, 67, 7), 'z', 224, 246, r=1.5), k=5)
    s.add(ext(WALL, 'x', -288, 289, r=2), k=10)
    s.add(ext(rect(-296, -112, 289, 112, 6), 'z', -66, -47, r=1.5), k=5)
    for x in L.MAIN[1:6]:
        for y in (1, -1):
            s.add(ext([(y * 60, 60), (y * 60, -50), (y * 109, -50), (y * 104, -20), (y * 98, 26)], 'x', x - 4, x + 4, r=1.8), k=4)
    for x in (92, -92, 210, -210):                      # thin webs from the deck down to the crankcase
        for y in (1, -1):
            s.add(ext([(y * 50, 226), (y * 64, 226), (y * 67, 92), (y * 50, 80)], 'x', x - 3, x + 3, r=1.6), k=4)
    for x in PLUGS:
        for y in (1, -1):
            s.add(cyl((x, y * 36, 160), (x, y * 65, 160), 24.5, 22.5, r=1.5), k=4)
    # flange for the bell housing: it leaves the lower right corner to the starter
    fl = np.array([(190 * np.cos(a), 190 * np.sin(a)) for a in np.radians(np.linspace(-51, 164, 56))] + [(-172, 34), (-98, 26), (-98, -62), (106, -62), (106, -140), (112, -148)])
    s.add(ext(fl, 'x', -296, -280, r=2), k=5)
    for y, z in L.GBX:
        s.add(cyl((-296, y, z), (-258, y, z), 15, 12.5, r=2), k=6)
        q = V(-214, np.sign(y) * 56, z * .82) if z > 0 else V(-226, y * .62, z * .5)
        s.add(tube([V(-272, y * .97, z * .97), q], [10, 7]), k=8)
    for a in (22, 40, 90, 140, 158):
        u = V(0, np.cos(np.radians(a)), np.sin(np.radians(a)))
        s.add(tube([V(-280, 0, 0) + u * 186, V(-280, 0, 0) + u * 70], [4, 5]), k=4)
    # belt end: legs of the water pump, tensioner, one cover bolt
    for y in (1, -1):
        s.add(ext(hull(((y * L.LEGY, L.LEGZ[0]), 16), ((y * L.LEGY, L.LEGZ[1]), 16), ((y * 58, 128), 34)), 'x', 254, 289, r=2), k=6)
    s.add(cyl((262, -100, 120), (262, -133, 120), 13, 11.5, r=1.5), k=5)
    t1, t2 = (f.seat for f in own('belt_tensioner'))
    s.add(cyl(V(250, *t1[1:]), V(289, *t1[1:]), 15, 13.5), cyl(V(258, *t2[1:]), V(289, *t2[1:]), 11.5, 11), k=7)
    c3 = L.COVER_PTS[2]
    s.add(cyl(V(266, *c3[1:]), V(289, *c3[1:]), 7, 8), tube([(276, c3[1] + 3, c3[2]), (276, -56, c3[2] + 2)], 7), k=5)
    ay, az = L.ALT_PIVOT
    s.add(ext(hull(((ay, az), 13.5), ((96, 146), 17), ((60, 146), 26)), 'x', 246, 271, r=2), k=6)
    # sides: oil filter with its gallery, mounts, distributor, coil, dipstick
    fx, fz = L.FILTER
    s.add(cyl((fx, 70, fz), (fx, 116, fz), 44, 38.5, r=2), k=7)
    s.add(tube([(fx, 92, fz + 24), (fx - 34, 90, 46), (fx - 60, 87, 52), (-236, 86, 52)], [10, 9, 8, 8]), k=6)
    for i in (1, 2):
        for f in own(f'engine_mount_{i}'):
            s.add(cyl(f.seat - f.d * 50, f.seat - f.d * 6, 18, 15.5, r=1.5), k=7)
    A = L.DIST_A
    s.add(cyl(L.DIST_O - A * 58, L.DIST_O + A * 4, 31, 28, r=1.5), cyl(L.DIST_O + X * 38 - A * 40, L.DIST_O + X * 38 + A * 4, 13, 12, r=1.5), k=7)
    for f in own('ignition_coil'):
        s.add(cyl(V(f.seat[0], -50, f.seat[2]), f.seat + (0, 6, 0), 12, 10, r=1.2), k=6)
    d = unit(L.DIP1 - L.DIP0)
    s.add(cyl(L.DIP0 - d * 34, L.DIP0 + d * 4, 12, 9.5), k=8)
    s.add(ext(rect(-190, 132, -92, 158, 4), 'y', 50, 64.4, r=1.2), k=2.5)              # pad for the engine number
    # ---- hollow
    q = [(93.5, -90), (93.5, -10), (70, 52), (40, 80), (-40, 80), (-70, 52), (-93.5, -10), (-93.5, -90)]
    for a, b in zip([x + 12 for x in L.MAIN[1:6]] + [-263], [263] + [x - 12 for x in L.MAIN[1:6]]):
        s.cut(ext(q, 'x', a, b, r=7), k=3)
    for x in L.MAIN[1:6]:
        s.add(cyl((x - 13, 0, 2), (x + 13, 0, 2), 41, r=2), k=5)
    M = 'iron_machined'
    big = lambda a, b: slab(a, b, M)
    cuts = [[big((-330, -200, L.DECK), (330, 200, 300))], [big((-330, -260, -140), (330, 105.5, L.RAIL)), big((-279, 105, -140), (330, 260, L.RAIL))], [big((E, -300, -200), (330, 300, 330))], [big((-330, -300, -200), (-L.REAR, 300, 330))],
            [big((-330, -55.5, -90), (330, 55.5, 0))]]
    bore = lambda x: lathe([(0, 40), (43.6, 40), (43.6, 74), (42.5, 77), (42.5, L.DECK - .9), (43.4, L.DECK), (43.4, 280), (0, 280)], (x, 0, 0), Z, 28, 'g_steel')
    cuts += [[bore(x) for x in L.CYL], [lathe([(0, -400), (30, -400), (30, 400), (0, 400)], (0, 0, 0), X, 32, 'g_iron')], [SLING('g_iron')]]
    cuts += [[drill((x, y, L.DECK), Z, 4.4, 16, 0, mat='g_black', segs=5) for x, y in WET] + [drill((*q, L.DECK), Z, 4.05, 9, 0, mat='g_iron', tip=False, segs=10) for q in DOWEL] + [drill((-277, 22, L.DECK), Z, 3, 40, 0, mat='g_black', segs=7)]]
    cuts += [[lathe([(0, 0), (43, 0), (43, 40), (0, 40)], (fx, 112, fz), Y, 32, 'g_iron')] + [slab((L.MX - 74, y * L.MY, L.MZ - 64), (L.MX + 74, y * 190, L.MZ + 34), M) for y in (1, -1)]]
    cuts += [[lathe([(18, 0), (25, 0), (25, 8), (18, 8)], (fx, 106, fz), Y, 20, 'g_iron', closed=True)], [slab((267, 151, 150), (300, 200, 200), M)]]
    cuts += [[lathe([(0, -10), (18.2, -10), (18.2, 40), (0, 40)], (x, y * 63.6, 160), (0, y, 0), 22, 'g_iron') for x in PLUGS for y in (1, -1)]]
    T = L.DIST
    cuts += [[slab((-34, -60, 0), (64, 32, 60), M).turn(*T, L.DIST_O)], [drill(L.DIST_O, A, 21.2, 52, 0, 30, 'g_iron', tip=False, segs=22)]]
    cuts += [[drill(L.DIP0 + d * 3, d, 4.5, 200, 0, 20, 'g_iron', tip=False, segs=10)] + [drill((E, y * L.LEGY, 118), X, 9, 16, 0, mat='g_black', segs=12) for y in (1, -1)]]
    off = {'cylinder_head': 321 - L.DECK, 'main_cap': 48, 'oil_pan': 3.6, 'oil_pump': 12, 'rear_main': 8, 'belt_tensioner': lambda f: f.seat[0] - E, 'timing': 8, 'water': 40, 'alternator': 102, 'distributor': 8,
           'ignition_coil': 2, 'engine_mount': 10, 'gearbox': 16}
    cuts += [taps('block', off)]
    add = []
    for x in PLUGS:
        for y in (1, -1):
            add.append(lathe([(0, -4), (14, -4), (16.4, -2.2), (17, 1.5), (18.3, 1.5), (18.3, -.6)][::-1], (x, y * 60, 160), (0, y, 0), 18, ZINC))
    add += [lathe([(0, -8), (4, -8), (4, 5), (3.2, 6), (0, 6)], (*q, L.DECK), Z, 10, GROUND) for q in DOWEL]
    for x in L.MAIN:                                    # upper bearing shells
        add.append(extrude(np.concatenate([arc(30, 0, 180, 13), arc(28.05, 180, 0, 13)]), 'x', x - 10, x + 10, 0, mat='steel_chrome'))
    add.append(lathe([(8, -6), (8.8, -6), (8.8, 12.5), (8, 13), (6.4, 13), (6.4, -6)], (fx, 112, fz), Y, 18, 'steel_thread', closed=True))
    add.append(sweep([L.DIP0 - d * 6, L.DIP0 + (L.DIP1 - L.DIP0) * .5, L.DIP1], 4.4, 10, ZINC, hollow=.8))
    add.append(lathe([(4.4, 0), (6.8, 1), (6.8, 5), (4.4, 7)], L.DIP1 - d * 9, d, 10, ZINC))
    add.append(sensor((104, 97, 52), unit((0, 1, .15))))
    add.append(join(nipple((0, 0, 4), Z, 7.1, 24, ZINC, bore=5.4), hx(17, 5, 0, ZINC)).along(-X, (249, -L.LEGY - 16, 120)))      # back from the heater
    add.append(text('3200', 19, .8, IRON).turn(-X, Z, Y, (-116, 64.8, 137)))
    p = machine('block', s, IRON, cuts, h=2.1, tris=13000, add=add, rough=2.6)
    store.save('block', p, (0, 0, 0))


PLUGS = (150, 0, -150)                              # core plugs along each side


# ---- head ---------------------------------------------------------------------------------------------------------------------
BOLTY = lambda q: [(f.seat[0], f.seat[2]) for f in own(q)]
Z1 = L.PORTZ
IN_PAD, EX_PAD = rect(-285, Z1 - 24, 252, Z1 + 22, 12), rect(-252, Z1 - 24, 285, Z1 + 22, 12)
RIN, REX = 16.0, 14.6


def head():
    s = Sdf()
    s.add(ext(rect(-289, -59.5, 289, 59.5, 6), 'z', U + 182, U + 304, r=2), k=0)
    s.add(ext(rect(-289, -66, 289, 66, 8), 'z', U + 182, U + 199, r=1.5), k=5)
    s.add(ext(rect(-289, -65, 289, 65, 9), 'z', U + 251, U + 304, r=1.5), k=6)
    s.add(ext(IN_PAD, 'y', -73, -44, r=1.5), k=5)
    s.add(ext(EX_PAD, 'y', 44, 73, r=1.5), k=5)
    for q, y in ((INB_ := BOLTY('intake_manifold'), -1), (BOLTY('exhaust_manifold'), 1)):
        for x, z in q:
            s.add(cyl((x, y * 40, z), (x, y * 73, z), 13, 12, r=1.2), k=4)
    for c in range(6):
        s.add(tube([plug_line(c, 18), plug_line(c, 64)], [17.5, 18.5]), k=6)
    for x in (-268, -184, -92, 0, 92, 184, 268):
        for y in (1, -1):
            s.add(ext([(y * 58, U + 255), (y * 58, U + 190), (y * 65, U + 194), (y * 65, U + 255)], 'x', x - 2.8, x + 2.8, r=1.4), k=3.5)
    ty, tz = L.THERMO
    s.add(ext(hull(((ty, tz + 36), 12), ((ty, tz), 30), ((ty, tz - 36), 12)), 'x', 258, 289, r=1.5), k=5)
    s.add(ext(hull(((ty, tz), 28), ((-52, tz), 30)), 'x', 264, 289, r=2), k=6)
    for q in L.COVER_PTS[:2]:
        s.add(cyl(V(267, *q[1:]), V(289, *q[1:]), 7.5, 8), k=6)
    # the oil side: tappet bores, cam towers and bolt bosses stand up out of the floor
    cav = Sdf().add(box((-277.5, -59.5, U + 262), (277.5, 59.5, U + 330), 5), k=0)
    for x in L.VE + L.VI:
        cav.cut(cyl((x, 0, U + 240), (x, 0, U + 279), 18.6, 17.6, r=1.5), k=4)
    for x in L.CAMJ:
        w = 7.6 if abs(x) > 200 else 7.0
        cav.cut(ext([(-34, U + 240), (34, U + 240), (30, U + 330), (-30, U + 330)], 'x', x - w, x + w, r=1.6), k=3)
    for f in own('cylinder_head'):
        cav.cut(cyl(V(*f.seat[:2], U + 240), f.seat + (0, 0, 1), 14, 12.6, r=1), k=3)
    for f in own('valve_cover'):
        cav.cut(cyl(V(*f.seat[:2], U + 240), V(*f.seat[:2], U + 330), 9, 8.4, r=1), k=3)
    for c in range(6):
        cav.cut(tube([plug_line(c, 10), plug_line(c, 110)], 18.4), k=3)
    s.cut(cav, k=2.2)
    for c in range(6):
        s.cut(tube([plug_line(c, L.PLUG_SEAT + 14), plug_line(c, 120)], [13.6, 16.5]), k=1.5)
        x, xp = L.VE[c], L.PORTE[c]
        p = spline([(x, 0, U + 190), (x, 0, U + 204), (x, 9, U + 213), (x, 30, U + 215), (xp, 90, Z1)], 4)
        s.cut(tube(p, np.interp(np.arange(len(p)), [0, len(p) - 1], [14.4, REX - .4])), k=1.2)
        x, xp = L.VI[c], L.PORTI[c]
        p = spline([(x, 0, U + 190), (x, 0, U + 204), (x - 1, -9, U + 213), (xp, -30, U + 215), (xp, -90, Z1)], 4)
        s.cut(tube(p, [15.6] * len(p)), k=1.2)
    s.cut(tube([(300, ty, tz), (272, ty, tz), (264, ty + 26, tz - 6), (252, -46, tz - 18)], [21, 18, 14, 12]), k=1.5)
    mill, cast = ALM, ALC
    cuts = [[slab((-330, -200, 100), (330, 200, L.HB), mill)], [slab((-330, -200, L.CAMZ), (330, 200, 460), mill)], [slab((E, -200, 0), (330, 200, 460), mill)], [slab((-330, -200, 0), (-E, 200, 460), mill)],
            [slab((-320, L.VEX, 236), (320, 130, 312), mill), slab((-320, -130, 236), (257, L.VIN, 330), mill)]]
    cuts += [[lathe([(0, -276), (13.05, -276), (13.05, 276), (0, 276)], (0, 0, L.CAMZ), X, 28, 'g_alloy')], [lathe([(0, 0), (19, 0), (19, 30), (0, 30)], (sx * 276, 0, L.CAMZ), (sx, 0, 0), 32, 'g_alloy') for sx in (1, -1)]]
    ch = [extrude(hull(((L.VE[c], 0), 18.6), ((L.VI[c], 0), 21), ((L.PLUGX[c], -17), 11), n=18), 'z', U + 170, U + 196, (0, 2.5), mat='g_alloy', steps=2) for c in range(6)]
    cuts += [ch, [lathe([(0, 0), (r, 0), (r, 30), (0, 30)], (x, y * 60, Z1), (0, y, 0), 20, 'g_alloy') for xs, y, r in ((L.PORTE, 1, REX), (L.PORTI, -1, RIN)) for x in xs]]
    bore = lambda x: lathe([(0, U + 236), (14.05, U + 236), (14.05, U + 290), (0, U + 290)], (x, 0, 0), Z, 16, 'g_alloy')
    seat = lambda x, r: lathe([(0, U + 150), (r, U + 150), (r, U + 202.2), (0, U + 202.2)], (x, 0, 0), Z, 18, 'g_alloy')
    cuts += [[bore(x) for x in L.VE], [bore(x) for x in L.VI], [seat(x, 17.0) for x in L.VE], [seat(x, 19.4) for x in L.VI]]
    cuts += [[lathe([(0, U + 215), (3.7, U + 215), (3.7, U + 240), (0, U + 240)], (x, 0, 0), Z, 7, 'g_steel') for x in L.VE + L.VI]]
    cuts += [[lathe([(0, -30), (7.05, -30), (7.05, 0), (13.6, 0), (13.6, 16), (0, 16)], plug_line(c, L.PLUG_SEAT), L.PLUG_D, 14, 'g_alloy') for c in range(6)]]
    cuts += [[lathe([(0, -8), (27.3, -8), (27.3, 20), (0, 20)], (E, ty, tz), X, 28, 'g_alloy')]]
    cuts += [[drill((x, y, L.HB), -Z, 4.4, 14, 0, mat='g_black', segs=5) for x, y in WET] + [drill((*q, L.HB), -Z, 4.2, 8, 0, mat='g_alloy', tip=False, segs=10) for q in DOWEL]]
    cuts += [clears('cylinder_head', 'g_alloy', .8), taps('cylinder_head', {'valve_cover': 11, 'cam_cap': 18, 'timing': 8, 'thermostat': 11, 'intake': 13, 'exhaust': 13})]
    add = []
    for xs, ro, ri, rm in ((L.VE, 17.0, 14.3, 16.3), (L.VI, 19.4, 16.5, 18.7)):
        for x in xs:
            add.append(lathe([(ri, U + 202.2), (ri, U + 197.9), (rm, U + 195.7), (ro, U + 195.6)], (x, 0, 0), Z, 18, GROUND))
            add.append(lathe([(3.55, U + 230), (3.55, U + 246), (6.4, U + 246), (6.4, U + 236)][::-1], (x, 0, 0), Z, 7, 'brass'))
    add.append(lathe([(0, -4), (15, -4), (17.4, -2.4), (18.2, .5), (19.2, .5), (19.2, -6.5), (0, -6.5)][::-1], (-E, 0, L.CAMZ), -X, 24, ZINC))      # plug behind the camshaft
    # hot water for the heater leaves at the rear
    pl = extrude(hull(((-38, 316), 9), ((-38, 284), 9), ((-46, 300), 16), n=20), 'x', -292, -285.03, 1, mat=ALC)
    add += [pl, lathe([(0, 26), (13, 26), (12.4, 60), (11, 61), (0, 61)], (-291, 0, 300), -Y, 18, ALC), nipple((-291, -60, 300), -Y, 7.1, 30, ZINC, bore=5.4)]
    add += [hx(13, 6, 8.6, ZINC).along(-X, (-292, -38, z)) for z in (318, 282)]
    p = machine('cylinder_head', s, cast, cuts, h=1.7, tris=15000, add=add, rough=2.6)
    store.save('cylinder_head', p, (0, 0, U + 240))


def head_gasket():
    out = rect(-284, -65.5, 284, 65.5, 7)
    hs = [circle((x, 0), 44, 20) for x in L.CYL] + [circle(f.seat[:2], 5.8, 6) for f in own('cylinder_head')]
    hs += [circle(q, 3.2, 5) for q in WET if abs(q[0]) < 215 or q[0] * q[1] > 0] + [circle(q, 4.4, 8) for q in DOWEL]
    p = extrude(out, 'z', L.DECK + .15, L.HB - .15, 0, holes=hs, mat='gasket_metal')
    c = np.abs(p.v[p.t].mean(1))
    p = [keep_only(p, (np.abs(p.fn()[:, 2]) > .5) | (c[:, 0] > 282) | (c[:, 1] > 64))]                       # nobody sees the walls of holes this thin
    p += [lathe([(45.9, L.HB), (43.2, L.HB), (43.2, L.DECK), (45.9, L.DECK)][::-1], (x, 0, 0), Z, 20, GROUND) for x in L.CYL]
    store.save('head_gasket', join(*p), (0, 0, L.DECK))


CAPX = 180.0


def valve_cover():
    s = Sdf()
    z = lambda q: q + U
    s.add(ext(rect(-282, -47, 282, 47, 17), 'z', z(296), z(346), r=8, draft=3, ref=z(303)), k=0)
    s.add(ext(rect(-286, -65, 286, 65, 9), 'z', z(296), z(311.8), r=1.6), k=5)
    for sx in (1, -1):
        s.add(cyl((sx * 246, 0, z(300)), (sx * 286, 0, z(300)), 25, 24.5, r=2), k=5)
    for x in (-250, -180, -140, -100, -35, 0, 35, 100, 140, 180, 250):       # webs from the dome down to the flange
        for y in (1, -1):
            s.add(ext([(y * 40, z(305)), (y * 62, z(305)), (y * 62, z(313.5)), (y * 43, z(333)), (y * 40, z(333))], 'x', x - 2.3, x + 2.3, r=1.3), k=3)
    for y in (-30, -20, -10, 0, 10, 20, 30):                                  # fins along the top
        s.add(box((-262, y - 2.1, z(338)), (22 if abs(y) < 12 else 136, y + 2.1, z(351)), 1.6), k=2.2)
    s.add(ext(rect(32, -15.5, 136, 15.5, 4), 'z', z(338), z(348.4), r=1.2), k=2)
    s.add(cyl((CAPX, 0, z(330)), (CAPX, 0, z(361)), 27, 23.5, r=1.5), k=5)
    s.add(tube([(-236, -25, z(330)), (-236, -56, z(330))], [10, 7.6]), k=4)
    s.cut(ext(rect(-278.6, -43.5, 278.6, 43.5, 14), 'z', z(280), z(342), r=6, draft=3, ref=z(303)), k=1.5)
    for sx in (1, -1):
        s.cut(cyl((sx * 270, 0, z(300)), (sx * 300, 0, z(300)), 20.4, r=.2), k=.5)
    s.cut(cyl((CAPX, 0, z(320)), (CAPX, 0, z(380)), 17.5, r=.5), k=1)
    m = ALM
    cuts = [[slab((-330, -100, z(250)), (330, 100, z(303)), m)], [slab((CAPX - 40, -40, z(358)), (CAPX + 40, 40, z(380)), m)], [slab((-330, -100, z(250)), (-E + .7, 100, z(400)), m), slab((E - .7, -100, z(250)), (330, 100, z(400)), m)],
            [lathe([(0, 0), (17.6, 0), (17.6, 60), (0, 60)], (CAPX, 0, z(335)), Z, 24, 'g_alloy')], [lathe([(0, -20), (4.8, -20), (4.8, 30), (0, 30)], (-236, -56, z(330)), -Y, 10, 'g_black')], clears('valve_cover', 'g_alloy', .9)]
    add = [text('3200', 15, .9, ALM).turn(-X, -Y, Z, (84, 8, z(348.7))), text('SIX', 9, .9, ALM).turn(-X, -Y, Z, (84, -5, z(348.7)))]
    add.append(nipple((-236, -53, z(330)), -Y, 5.6, 26, ZINC, bore=4.4))
    p = machine('valve_cover', s, ALC, cuts, h=1.6, tris=7600, add=add)
    store.save('valve_cover', p, (0, 0, z(311)))
    w = lambda i, r, a: r - (1.6 * np.maximum(0, np.cos(a * 6)) if 3 <= i <= 6 else 0)
    c = [lathe([(0, -10), (14, -10), (16.6, -9), (16.6, 0), (25, 0), (25.8, 1), (25.6, 11), (23.6, 13.4), (20, 14), (18.5, 12.4), (0, 12)], (CAPX, 0, z(358)), Z, 30, 'plastic_black', wave=w),
         sweep(np.c_[circle((0, 0), 18.6, 20), np.full(20, -.2)] + (CAPX, 0, z(358)), 1.5, 5, 'rubber', closed=True), extrude(rect(-14, -2.4, 14, 2.4, 2), 'z', 11.5, 13.2, .5, mat='plastic_yellow').move((CAPX, 0, z(358)))]
    store.save('oil_cap', join(*c), (CAPX, 0, z(358)))


def valve_cover_gasket():
    xs = (210, 70, -70, -210)
    hs = [ccw(rail_inner(.6, at=xs, end=277.5))] + [circle(f.seat[:2], 3.5, 8) for f in own('valve_cover')]
    p = extrude(rect(-284.6, -64.6, 284.6, 64.6, 9), 'z', U + 300.02, U + 303, 0, holes=hs, mat='rubber')
    p = boolean(p, [lathe([(0, 0), (19.2, 0), (19.2, 20), (0, 20)], (sx * 271.7, 0, L.CAMZ), (sx, 0, 0), 28, 'rubber') for sx in (1, -1)])
    arch = np.concatenate([arc(20.3, 0, 180, 15), arc(19.05, 180, 0, 15)]) + [0, L.CAMZ]
    q = [extrude(arch, 'x', sx * 281 - 3.6, sx * 281 + 3.6, .3, mat='rubber') for sx in (1, -1)]
    store.save('valve_cover_gasket', join(shade(p), *q), (0, 0, U + 302))


# ---- below --------------------------------------------------------------------------------------------------------------------
def oil_pan():
    s = Sdf()
    s.add(ext(rect(-289, -86, 284, 86, 12), 'z', -112, -40, r=11, draft=-4, ref=-62), k=0)
    s.add(ext(rect(6, -87, 284, 87, 16), 'z', -205, -40, r=14, draft=-3, ref=-62), k=16)
    s.add(ext(rect(262, -18, 300, 18, 9), 'z', -96, -40, r=9, draft=-4, ref=-62), k=5)                      # room for the pickup pipe below the pump
    for y in (-51, -17, 17, 51):
        s.cut(tube([(44, y, -208.4), (244, y, -208.4)], 6.4), k=2.5)
    for y in (-42, 0, 42):
        s.cut(tube([(-262, y, -115), (-46, y, -115)], 6), k=2.5)
    for x in (70, 205):
        for y in (1, -1):
            s.cut(tube([(x, y * 86.5, -84), (x, y * 81, -176)], 5.5), k=2.5)
    f = fst('drain_plug')
    s.add(cyl(f.seat - f.d * 36, f.seat, 20, 15, r=1.5), k=4)
    p = pressed(s, [((-440, -300, -65.4), (440, 300, 0))], PAINT, th=1.6, h=2.1, tris=2300)
    p = shade(boolean(p, [drill(f.seat, f.d, 7.1, 26, 0, 6, GROUND, tip=False)]), 40)
    o = round_poly([(-308, -58), (-296, -68), (-288, -98), (-270, -112), (284, -112), (292, -68), (304, -56), (304, -28), (314, -19), (314, 19), (304, 28), (304, 56), (292, 68), (284, 112), (-270, 112), (-288, 98), (-296, 68), (-308, 58)],
                   [6, 6, 8, 8, 5, 6, 6, 5, 5, 5, 5, 6, 6, 5, 8, 8, 6, 6], 3)
    inn = round_poly([(-288, -85), (283, -85), (283, -17), (299, -17), (299, 17), (283, 17), (283, 85), (-288, 85)], [12, 12, 3, 8, 8, 3, 12, 12], 3)
    bh = [circle(q, 4.4, 10) for q in L.PAN_PTS]
    fl = extrude(o, 'z', -65.6, -63.6, (.4, 0), holes=[inn] + bh, mat=PAINT)
    lip = extrude(offset_poly(ccw(o), -1.8), 'z', -70.5, -63.6, .4, holes=[o], mat=PAINT)
    ga = extrude(offset_poly(ccw(o), -.5), 'z', -63.6, -62.05, 0, holes=[offset_poly(ccw(inn), 1.5)] + bh, mat='plastic_brown')
    nut = ring([(7.05, -9), (12, -9), (12, -1.6), (7.05, -1.6)], f.seat, f.d, 16, ZINC)
    baf = extrude(rect(16, -72, 140, 72, 8), 'z', -118, -116.6, .3, holes=[circle((110, 0), 15, 14), circle((76, 38), 13, 14), circle((76, -38), 13, 14), circle((40, 0), 11, 12)], mat=ZINC)
    store.save('oil_pan', join(p, fl, lip, ga, nut, baf), (0, 0, L.RAIL))
    dp = [lathe([(0, -14), (5.8, -14), (7, -12.6), (7, -1)], f.seat, f.d, 14, 'steel_thread'), ring([(7.3, -1.6), (12, -1.6), (12, 0), (7.3, 0)], f.seat, f.d, 18, 'copper'), hx(19, 9, 12.4, ZINC).along(f.d, f.seat)]
    store.save('drain_plug', join(*dp), f.seat)


def main_caps():
    A = L.MAIN

    def cap(n, a, b, extra=(), mark=None):
        x = A[n - 1]
        o = round_poly([(-55, 0), (-55, -40), (-51, -48), (-32, -48), (-26, -52), (26, -52), (32, -48), (51, -48), (55, -40), (55, 0)], [0, 4, 4, 5, 5, 5, 5, 4, 4, 0], 3)
        p = extrude(np.concatenate([o, arc(30, 0, -180, 19)]), 'x', a, b, 1.2, mat=RAW)
        q = [shade(boolean(p, clears(f'main_cap_{n}', MILL, 1.0) + list(extra)))]
        q.append(extrude(np.concatenate([arc(28.05, 180, 360, 13), arc(30, 360, 180, 13)]), 'x', max(a, x - 10), min(b, x + 10), 0, mat='steel_chrome'))
        q.append(text(mark, 12, .6, RAW).turn(Y, X, -Z, ((a + b) / 2, 0, -52.1)))
        store.save(f'main_cap_{n}', join(*q), (x, 0, 0))
    cap(1, 264.8, 284.8, mark='1')
    cap(2, A[1] - 13, A[1] + 13, mark='<')                 # the ones between are all alike: an arrow to the front
    cap(7, -L.REAR + .2, -264.8, extra=[SLING(MILL)] + taps('main_cap_7', {'rear_main_seal': 8.2}), mark='7')


if __name__ == '__main__':
    store.run({'block': block, 'cylinder_head': head, 'head_gasket': head_gasket, 'valve_cover': valve_cover, 'valve_cover_gasket': valve_cover_gasket, 'oil_pan': oil_pan, 'main_caps': main_caps})
