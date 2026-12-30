"""Block, cylinder head, head gasket, oil pan, valve cover: the big castings and the pressed steel under them."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *

RFL = 134.0   # bell flange radius


def crankcase(r, zb, half):
    """Outline of the crankcase across the engine: round over the crank, straight sides below."""
    a = np.radians(np.linspace(0, 180, 25))
    return np.concatenate([[[half, zb]], np.stack([half * np.cos(a), r * np.sin(a)], 1), [[-half, zb]]])


def block():
    s = Sdf()
    # Cylinder walls: the jacket follows the bores, head bolt columns stand in the valleys
    s.add(box((-182, -52, 40), (182, 52, 184), 4), k=0)
    for x in L.CYL:
        s.add(cyl((x, 0, 30), (x, 0, 183), 57, 56, r=2), k=5)
    for f in L.F:
        if f.part == 'cylinder_head':
            x, y, _ = f.seat
            s.add(cyl((x, y, 118), (x, y, 184), 11, 13), k=6)
    s.add(ext(rect(-182, -65, 182, 65, 7), 'z', 171, 189, r=1.5), k=5)
    # Crankcase with ribs over the main bearings
    s.add(ext(crankcase(79, -56, 80), 'x', -182, 182, r=2), k=9)
    s.add(ext(rect(-182, -95, 182, 95, 5), 'z', -56, -41, r=1.5), k=5)
    for x in (80, 0, -80):
        s.add(ext([(60, 95), (40, 95), (40, -50), (90, -50), (88, -10), (78, 38)], 'x', x - 3.4, x + 3.4, r=1.6), k=3.5)
        s.add(ext([(-55, 95), (-40, 95), (-40, -50), (-90, -50), (-88, -10), (-80, 16), (-58, 26)], 'x', x - 3.4, x + 3.4, r=1.6), k=3.5)      # lower: the starter lies here
    for x0, x1 in ((-150, -90), (-68, -12), (12, 68), (92, 138)):
        s.add(ext([(-83.5, 12), (-83.5, 5), (-60, 5), (-60, 12)], 'x', x0, x1, r=1.5), k=3)
        if x0 > -100:
            s.add(ext([(83.5, 12), (83.5, 5), (60, 5), (60, 12)], 'x', x0, x1, r=1.5), k=3)
    for x in (40, -40):     # long cast web between deck and crankcase
        for y in (1, -1):
            s.add(ext([(y * 50, 172), (y * 60, 172), (y * 62.5, 80), (y * 50, 60)], 'x', x - 2.6, x + 2.6, r=1.5), k=3)
    # Flange for the bell housing, open where the starter sits
    ring = [(RFL * np.cos(a), RFL * np.sin(a)) for a in np.radians(np.linspace(-24, 204, 60))] + [(-118, -56), (118, -56)]
    fl = Sdf().add(ext(ring, 'x', -182, -166, r=2), k=0)
    fl.cut(ext([(-59, 200), (-61, 30), (-76, 7), (-200, 7), (-200, 200)], 'x', -200, -150, r=6), k=3)
    s.add(fl, k=6)
    for y, z in L.GBX:
        s.add(cyl((-182, y, z), (-148, y, z), 13, 11, r=2), k=5)
        s.add(tube([(-160, y, z), (-120, y * .52, z * .55 + {130: -26, 118: 26}.get(y, 0))], [9, 7]), k=6)      # two of them make room for the oil filter
    # Water pump housing at the belt end
    py, pz = L.PUMP
    s.add(cyl((134, py, pz), (182, py, pz), 41, 45, r=5), k=10)
    s.add(box((128, 30, pz - 26), (176, 92, pz + 26), 8), k=8)
    for f in L.F:
        if f.part == 'water_pump':
            s.add(cyl(V(152, *f.seat[1:]), V(182, *f.seat[1:]), 9.5, 11, r=1.5), k=6)
    s.add(tube([(150, 70, 74), (150, 78, 40)], [9, 8]), k=6)
    # Bosses: alternator fork, adjuster, mounts, filter, dipstick, tensioner, cover
    ay, az = L.ALT_PIVOT
    for x0, x1 in ((100, 112), (164, 182)):
        s.add(ext(hull(((ay, az), 9.6), ((78, -28), 20), ((78, -40), 12)), 'x', x0, x1, r=1.6), k=4)      # slim: the alternator's body is close
    q = next(f for f in L.F if f.id == 'alternator_strap_2').seat
    s.add(cyl(V(158, *q[1:]), V(182, *q[1:]), 11, 12), k=6)
    s.add(cyl((L.FILTER[0], 60, L.FILTER[1]), (L.FILTER[0], 93, L.FILTER[1]), 38, 35, r=2), k=7)
    s.add(tube([(L.FILTER[0], 76, 38), (L.FILTER[0] + 40, 60, 86)], [9, 8]), k=6)        # oil gallery
    s.add(tube([(-160, 74, 34), (160, 74, 34)], 7.5), k=5)
    for f in L.F:
        if f.part == 'engine_mount_1':
            s.add(cyl(f.seat + (0, 30, 0), f.seat + (0, 6, 0), 17, 14.5), k=6)
    s.add(ext([(98, 14), (170, 14), (146, -40), (122, -40)], 'y', -96, -74, r=5), k=6)
    s.add(cyl(L.DIP0 - (0, 0, 22), L.DIP0 + (0, 0, 4), 12, 9), k=8)
    t1, t2 = (f.seat for f in L.F if f.part == 'belt_tensioner')
    s.add(cyl(V(150, *t1[1:]), V(182, *t1[1:]), 15, 13.5), k=8)
    s.add(cyl(V(155, *t2[1:]), V(182, *t2[1:]), 11, 10.5), k=6)
    c3 = L.COVER_PTS[2]
    s.add(cyl(V(160, *c3[1:]), V(182, *c3[1:]), 7, 8), tube([(169, c3[1] + 3, c3[2]), (169, -56, c3[2] + 2)], 7), k=5)
    for x in (80, 0, -80):  # rings around the core plugs
        for y in (1, -1):
            s.add(cyl((x, y * 30, 96), (x, y * 60, 96), 23, 21.5, r=1.5), k=4)
    s.add(ext(rect(-46, 122, 46, 146, 4), 'y', 50, 60.2, r=1.2), k=2.5)   # pad for the engine number
    # ---- hollow inside
    ins = Sdf()
    for a, b in ((-153, -90), (-70, -10), (10, 70), (90, 153)):
        ins.add(ext([(y, min(z, 61)) for y, z in crankcase(72, -80, 72)], 'x', a, b, r=6), k=0)
    s.cut(ins, k=3)
    for x in L.MAIN:        # heavier around the bearing
        w = 10.5
        s.add(cyl((x - w, 0, 2), (x + w, 0, 2), 37, r=2), k=5)
    s.cut(cyl((142, py, pz), (190, py, pz), 32, 34, r=3), k=1)
    s.cut(tube([(152, py - 10, pz + 8), (150, 40, pz + 14)], 12), k=2)
    mill, iron = 'iron_machined', 'cast_iron_painted'
    cuts = [[slab((-250, -200, L.DECK), (250, 200, 260), mill)], [slab((-250, -200, -120), (250, 200, L.RAIL), mill)],
            [slab((L.FACE, -200, -200), (260, 200, 300), mill)], [slab((-260, -200, -200), (-L.FACE, 200, 300), mill)]]
    cuts += [[lathe([(0, 50), (37.2, 50), (37.2, 60.2), (36, 62.5), (36, L.DECK - .8), (37, L.DECK), (37, 230), (0, 230)], (x, 0, 0), Z, 36, 'g_steel') for x in L.CYL]]
    cuts += [[lathe([(0, -400), (26, -400), (26, 400), (0, 400)], (0, 0, 0), X, 28, 'g_iron')]]
    cuts += [[slab((min(x - 14, x - 14), -45.5, -90), (x + 14, 45.5, 0), mill) if abs(x) < 100 else slab((x - np.sign(x) * 14, -45.5, -90), (np.sign(x) * 190, 45.5, 0), mill) for x in L.MAIN]]
    # water passages in the deck, dowels, oil feed
    wet = []
    for i, x in enumerate(L.CYL):
        for sx, sy in ((1, 1), (-1, 1), (1, -1), (-1, -1)):
            a = np.radians(np.linspace(38, 66, 4))
            o = np.concatenate([np.stack([48.5 * np.cos(a), 48.5 * np.sin(a)], 1), np.stack([42.5 * np.cos(a[::-1]), 42.5 * np.sin(a[::-1])], 1)])
            wet.append(extrude(ccw(o * [sx, sy] + [x, 0]), 'z', L.DECK - 26, L.DECK + 20, 0, mat='g_iron'))
    # neighbours overlap between bores: take every other cylinder at a time
    cuts += [wet[0:4] + wet[8:12], wet[4:8] + wet[12:16]]
    cuts += [[drill((-167, 20, L.DECK), Z, 3, 40, 0, mat='g_iron', segs=8), drill((167, -20, L.DECK), Z, 5.05, 9, 0, mat='g_iron', tip=False, segs=10), drill((-167, -20, L.DECK), Z, 5.05, 9, 0, mat='g_iron', tip=False, segs=10)]]
    # filter face, mount faces, core plugs, alternator ears
    fx, fz = L.FILTER
    cuts += [[lathe([(0, 0), (33.5, 0), (33.5, 40), (0, 40)], (fx, 88, fz), Y, 28, 'g_iron'), slab((90, -160, -70), (176, -92, 34), mill)]]
    cuts += [[lathe([(17, 0), (24, 0), (24, 8), (17, 8)], (fx, 82, fz), Y, 20, 'g_iron', closed=True)]]
    cuts += [[lathe([(0, -9), (16.2, -9), (16.2, 40), (0, 40)], (x, y * 59, 96), (0, y, 0), 20, 'g_iron') for x in (80, 0, -80) for y in (1, -1)]]
    cuts += [[lathe([(0, 0), (34.2, 0), (34.2, 40), (0, 40)], (170, py, pz), X, 32, 'g_iron')]]
    cuts += [[slab((112, ay - 17, az - 17), (164, ay + 24, az + 17), mill)], [drill((178, ay, az), X, 5.4, 90, 0, mat='g_iron', tip=False, segs=12)]]
    d = unit(L.DIP1 - L.DIP0)
    cuts += [[drill(L.DIP0 + d * 3, d, 4.4, 60, 0, mat='g_iron', segs=10)]]
    off = {'cylinder_head': 266 - L.DECK, 'oil_pan': 3, 'main_cap': 42, 'oil_pump': 12, 'rear_main': 8, 'belt_tensioner': lambda f: f.seat[0] - 178, 'timing': 8,
           'water': 10, 'alternator_strap': 17, 'engine_mount': 9, 'gearbox': 14}
    t = [c for c in taps('block', off)]
    cuts += [t]
    # ---- what is pressed or screwed in for good
    add = []
    for x in (80, 0, -80):
        for y in (1, -1):
            add.append(lathe([(0, -4), (12.2, -4), (14.4, -2.2), (15, 1.5), (16.3, 1.5), (16.3, -.6)][::-1], (x, y * 57, 96), (0, y, 0), 20, 'steel_zinc'))
    for x in L.MAIN:        # upper bearing shells
        a = np.radians(np.linspace(0, 180, 15))
        o = np.concatenate([np.stack([26 * np.cos(a), 26 * np.sin(a)], 1), np.stack([24.05 * np.cos(a[::-1]), 24.05 * np.sin(a[::-1])], 1)])
        add.append(extrude(o, 'x', x - 9.6, x + 9.6, .25, mat='steel_chrome'))
    for x in (167, -167):
        add.append(lathe([(0, -8), (5, -8), (5, 4), (4.2, 5), (0, 5)], (x, -20, L.DECK), Z, 12, 'steel_bare'))
    add.append(lathe([(8, -6), (8.8, -6), (8.8, 12.5), (8, 13), (6.4, 13), (6.4, -6)], (fx, 88, fz), Y, 18, 'steel_thread', closed=True))
    tb = [L.DIP0 - d * 4, L.DIP0 + (L.DIP1 - L.DIP0) * .5, L.DIP1]
    add.append(sweep(tb, 4.4, 10, 'steel_zinc', hollow=.8))
    add.append(lathe([(4.4, 0), (6.8, 1), (6.8, 5), (4.4, 7)], L.DIP1 - d * 9, d, 10, 'steel_zinc'))
    add.append(sensor((-62, 80, 34), Y))
    q = next(f for f in L.F if f.id == 'alternator_strap_2').seat
    add.append(lathe([(4.5, 177), (7.8, 177), (7.8, 190.4), (7.2, 191), (4.5, 191)], V(0, *q[1:]), X, 16, iron, closed=True, mats=[None, None, mill, mill, None]))      # the strap stands off on this
    add.append(text('1108', 17, .7, iron).turn(-X, Z, Y, (18, 60.6, 134)))
    add.append(text('R4', 11, .7, iron).turn(-X, Z, Y, (-30, 60.6, 134)))
    p = machine('block', s, iron, cuts, h=1.7, tris=9400, add=add)
    store.save('block', p, (0, 0, 0))


def sensor(p, d):
    """Oil pressure switch: brass hex, plastic top, blade terminal."""
    hexa = extrude(circle((0, 0), 12, 6), 'z', 2, 9, .8, mat='brass')
    return join(lathe([(0, -6), (6.5, -6), (6.5, 2)], segs=12, mat='brass'), hexa, lathe([(9, 9), (9, 17), (8, 18.5), (3, 18.5), (3, 21), (0, 21)], segs=14, mat='plastic_black'),
                extrude(rect(-3, -.5, 3, .5), 'z', 20, 29, .2, mat='brass')).along(d, p)


def rail_inner(grow=0.0, rib=0.0, at=(120, 40, -40, -120), end=170.5):
    """Inside edge of the cam box rail: straight, with a bump around each valve cover bolt."""
    pts = []
    for y in (1, -1):
        xs = at if y > 0 else at[::-1]
        for x in xs:
            for a in np.radians(np.linspace(0, 180, 7)):
                cx, r = np.cos(a) * (8.2 + grow), np.sin(a) * (8.2 + grow)
                yy = y * min(59.5 - grow, 57 - r + 0)
                pts.append((x + (cx if y > 0 else -cx), yy))
    e = end - grow
    hy = 59.5 - grow
    k = len(pts) // 2
    top, bot = pts[:k], pts[k:]
    o = [(e, hy - 6), (e - 1.8, hy - 1.8), (e - 6, hy)] + top + [(-e + 6, hy), (-e + 1.8, hy - 1.8), (-e, hy - 6), (-e, -hy + 6), (-e + 1.8, -hy + 1.8), (-e + 6, -hy)] + bot + [(e - 6, -hy), (e - 1.8, -hy + 1.8), (e, -hy + 6)]
    return ccw(o)


def plug_line(c, s):
    return L.PLUG_TIP + (L.PLUGX[c], 0, 0) + L.PLUG_D * s


def head():
    s = Sdf()
    s.add(ext(rect(-182, -59.5, 182, 59.5, 6), 'z', 182, 304, r=2), k=0)
    s.add(ext(rect(-182, -66, 182, 66, 8), 'z', 182, 199, r=1.5), k=5)
    s.add(ext(rect(-182, -65, 182, 65, 9), 'z', 251, 304, r=1.5, draft=0), k=6)
    # Ports: pads for the manifolds, bolt bosses merged into them
    IN, EX = [], []
    for sg in (1, -1):
        IN.append(hull(((sg * 57.5, 212), 21), ((sg * 102.5, 212), 21), ((sg * 28, 212), 11), ((sg * 133, 212), 11), ((sg * 80, 241), 11)))
        EX.append(hull(((sg * 137.5, 212), 19), ((sg * 163, 212), 11), ((sg * 112, 206), 11)))
    EX.append(hull(((22.5, 212), 19), ((-22.5, 212), 19), ((48, 206), 11), ((-48, 206), 11), ((0, 235), 11)))
    for o in IN:
        s.add(ext(o, 'y', -70, -44, r=1.5), k=5)
    for o in EX:
        s.add(ext(o, 'y', 44, 70, r=1.5), k=5)
    for c in range(4):      # thick metal round the plug wells
        s.add(tube([plug_line(c, 18), plug_line(c, 62)], [17, 18]), k=6)
    for x in (-150, -100, -57, 0, 57, 100, 150):
        s.add(ext([(-58, 255), (-58, 190), (-65, 194), (-65, 255)], 'x', x - 2.6, x + 2.6, r=1.4), k=3.5)
    for x in (-80, 0, 80):
        s.add(ext([(58, 255), (58, 190), (65, 194), (65, 255)], 'x', x - 2.6, x + 2.6, r=1.4), k=3.5)
    fx, fz = L.FUELP
    s.add(ext(hull(((fx + 26, fz), 11), ((fx, fz), 16.5), ((fx - 26, fz), 11)), 'y', -71, -55, r=1.5), k=5)
    ty, tz = L.THERMO
    s.add(ext(hull(((ty + 36, tz), 12), ((ty, tz), 30), ((ty - 36, tz), 12)), 'x', -182, -160, r=1.5), k=5)
    for q in L.COVER_PTS[:2]:
        s.add(cyl(V(160, *q[1:]), V(182, *q[1:]), 7.5, 8), k=6)
    # The oil side: tappet bores, cam towers and bolt bosses stand up out of the floor
    cav = Sdf().add(box((-170.5, -59.5, 262), (170.5, 59.5, 330), 5), k=0)
    for x in L.VX:
        cav.cut(cyl((x, 0, 240), (x, 0, 279), 18.6, 17.6, r=1.5), k=4)
    for x in L.CAMJ:
        w = 7.6 if abs(x) > 1 else 7.0
        cav.cut(ext([(-34, 240), (34, 240), (30, 330), (-30, 330)], 'x', x - w, x + w, r=1.6), k=3)
    for f in L.F:
        if f.part == 'cylinder_head':
            cav.cut(cyl(V(*f.seat[:2], 240), f.seat + (0, 0, 1), 14, 12.6, r=1), k=3)
        if f.part == 'valve_cover':
            cav.cut(cyl(V(*f.seat[:2], 240), V(*f.seat[:2], 330), 9, 8.4, r=1), k=3)
    for c in range(4):
        cav.cut(tube([plug_line(c, 10), plug_line(c, 110)], 18.2), k=3)
    for dx in (26, -26):
        cav.cut(cyl((fx + dx, -48, fz), (fx + dx, -70, fz), 8.5, 9.5), k=3)
    for y in (34, -34):
        for sx in (-1,):
            cav.cut(cyl((sx * 160, y, 282), (sx * 180, y, 282), 9, 10), k=3)
    s.cut(cav, k=2.2)
    # Combustion side
    for c, x in enumerate(L.CYL):
        s.cut(tube([plug_line(c, L.PLUG_SEAT + 14), plug_line(c, 110)], [13.6, 16.5]), k=1.5)
    for i, x in enumerate(L.VX):
        e = 1 if L.EXH[i] else -1
        r = 13.6 if e > 0 else 15.2
        path = spline([(x, 0, 190), (x, 0, 204), (x, e * 9, 213), (x, e * 30, 215), (x, e * 80, 212)], 4)
        s.cut(tube(path, np.interp(np.arange(len(path)), [0, len(path) - 1], [r, r + .8])), k=1.2)
    s.cut(tube([(-190, ty, tz), (-150, ty, tz), (-140, ty + 10, tz - 14)], [21, 17, 12]), k=1.5)
    s.cut(box((fx - 8, -80, 275), (fx + 8, -50, 295.5), 3), k=1)
    mill, iron, cast = 'alloy_machined', 'steel_bare', 'alloy_cast'
    cuts = [[slab((-250, -200, 100), (250, 200, L.HB), mill)], [slab((-250, -200, L.CAMZ), (250, 200, 400), mill)],
            [slab((L.FACE, -200, 0), (260, 200, 400), mill)], [slab((-260, -200, 0), (-L.FACE, 200, 400), mill)],
            [slab((-200, 66, 186), (200, 120, 252), mill), slab((-200, -120, 186), (200, -66, 253.5), mill), slab((-120, -120, 256), (-40, -67, 300), mill)]]
    cuts += [[lathe([(0, -169), (13.05, -169), (13.05, 169), (0, 169)], (0, 0, L.CAMZ), X, 28, 'g_alloy')],
             [lathe([(0, 0), (19, 0), (19, 30), (0, 30)], (sx * 169, 0, L.CAMZ), (sx, 0, 0), 32, 'g_alloy') for sx in (1, -1)]]
    ch = []
    for c, x in enumerate(L.CYL):
        o = hull(((x + 17.5, 0), 18.8 if not L.EXH[2 * c] else 17.4), ((x - 17.5, 0), 18.8 if not L.EXH[2 * c + 1] else 17.4), ((L.PLUGX[c], 17), 11), n=18)
        ch.append(extrude(o, 'z', 170, 196, (0, 2.5), mat='g_alloy', steps=2))
    cuts += [ch]
    cuts += [[lathe([(0, 0), (r, 0), (r, 30), (0, 30)], (x, e * 58, L.PORTZ), (0, e, 0), 20, 'g_alloy') for x, e, r in ((x, 1 if L.EXH[i] else -1, 14.6 if L.EXH[i] else 16.2) for i, x in enumerate(L.VX))]]
    bore = lambda x: lathe([(0, 236), (14.05, 236), (14.05, 290), (0, 290)], (x, 0, 0), Z, 24, 'g_alloy')
    cuts += [[bore(x) for x in L.VX[::2]], [bore(x) for x in L.VX[1::2]]]
    seat = lambda i: lathe([(0, 150), (15.9 if L.EXH[i] else 18.3, 150), (15.9 if L.EXH[i] else 18.3, 202.2), (0, 202.2)], (L.VX[i], 0, 0), Z, 24, 'g_alloy')
    cuts += [[seat(i) for i in range(0, 8, 2)], [seat(i) for i in range(1, 8, 2)]]
    cuts += [[lathe([(0, 215), (3.7, 215), (3.7, 240), (0, 240)], (x, 0, 0), Z, 8, 'g_steel') for x in L.VX]]
    # plug: flat seat, thread to the chamber
    cuts += [[lathe([(0, -30), (7.05, -30), (7.05, 0), (13.6, 0), (13.6, 16), (0, 16)], plug_line(c, L.PLUG_SEAT), L.PLUG_D, 18, 'g_alloy') for c in range(4)]]
    cuts += [[lathe([(0, -8), (27.3, -8), (27.3, 20), (0, 20)], (-L.FACE, ty, tz), -X, 28, 'g_alloy'), lathe([(0, -7), (17, -7), (17, 20), (0, 20)], (L.FACE, 0, 225), X, 22, 'g_alloy')]]
    cuts += [[drill((sx * 167, -20, L.HB), -Z, 5.1, 7, 0, tip=False, segs=10) for sx in (1, -1)]]
    wet = []
    for x in L.CYL[::1]:
        for sx, sy in ((1, 1), (-1, 1), (1, -1), (-1, -1)):
            a = np.radians(np.linspace(42, 62, 4))
            o = np.concatenate([np.stack([48 * np.cos(a), 48 * np.sin(a)], 1), np.stack([43 * np.cos(a[::-1]), 43 * np.sin(a[::-1])], 1)])
            wet.append(extrude(ccw(o * [sx, sy] + [x, 0]), 'z', 170, L.HB + 12, 0, mat='g_alloy'))
    cuts += [wet[0:4] + wet[8:12], wet[4:8] + wet[12:16]]
    cuts += [clears('cylinder_head', 'g_alloy', .8)]
    cuts += [taps('cylinder_head', {'valve_cover': 11, 'cam_cap': 18, 'timing': 8, 'thermostat': 12, 'distributor': 9, 'fuel_pump': 11, 'intake': 13, 'exhaust': 13})]
    add = [lathe([(0, -4), (12.6, -4), (14.8, -2.4), (15.4, .5), (17, .5), (17, -6.5), (0, -6.5)][::-1], (L.FACE, 0, 225), X, 22, 'steel_zinc')]
    for i, x in enumerate(L.VX):
        ro, ri, rm = (15.9, 13.3, 15.1) if L.EXH[i] else (18.3, 15.4, 17.6)
        add.append(lathe([(ri, 202.2), (ri, 197.9), (rm, 196.1), (rm + .2, 195.6), (ro, 195.6)], (x, 0, 0), Z, 26, 'steel_bare'))
        add.append(lathe([(3.55, 221), (3.55, 246), (5.6, 246), (6.4, 245), (6.4, 221)][::-1], (x, 0, 0), Z, 8, 'brass', closed=True))
    p = machine('cylinder_head', s, cast, cuts, h=1.6, tris=10400, add=add)
    store.save('cylinder_head', p)


def head_gasket():
    out = rect(-177, -65, 177, 65, 7)
    hs = [circle((x, 0), 37.0, 24) for x in L.CYL]
    hs += [circle(f.seat[:2], 5.8, 8) for f in L.F if f.part == 'cylinder_head']
    for x in L.CYL:
        for sx, sy in ((1, 1), (-1, 1), (1, -1), (-1, -1)):
            hs.append(circle((x + sx * 28.0, sy * 36.2), 2.4, 6))
    hs += [circle((sx * 167, -20), 5.3, 12) for sx in (1, -1)] + [circle((-167, 20), 3.2, 10)]
    p = [extrude(out, 'z', L.DECK + .15, L.HB - .15, 0, holes=hs, mat='gasket_metal')]
    for x in L.CYL:
        p.append(lathe([(36.8, L.DECK), (39.6, L.DECK), (39.6, L.HB), (36.8, L.HB)], (x, 0, 0), Z, 28, 'steel_bare', closed=True))
    store.save('head_gasket', join(*p))


def valve_cover():
    s = Sdf()
    s.add(ext(rect(-175, -47, 175, 47, 17), 'z', 296, 346, r=8, draft=3, ref=303), k=0)
    s.add(ext(rect(-178, -65, 178, 65, 9), 'z', 296, 311.8, r=1.6), k=5)
    for sx in (1, -1):
        s.add(cyl((sx * 140, 0, 300), (sx * 178, 0, 300), 25, 24.5, r=2), k=5)
    for x in (-152, -108, -80, -56, 0, 56, 80, 108, 152):     # webs from the dome down to the flange
        for y in (1, -1):
            s.add(ext([(y * 40, 305), (y * 62, 305), (y * 62, 313.5), (y * 43, 333), (y * 40, 333)], 'x', x - 2.1, x + 2.1, r=1.3), k=3)
    for y in (-26, -13, 0, 13, 26):                            # cooling fins along the top
        s.add(box((-152, y - 2.1, 338), (18, y + 2.1, 350.5), 1.6), k=2.5)
    s.add(ext(rect(28, -17, 74, 17, 4), 'z', 338, 348.4, r=1.2), k=2)
    s.add(cyl((100, 0, 330), (100, 0, 361), 27, 23.5, r=1.5), k=5)
    s.add(tube([(-120, 25, 330), (-120, 58, 330)], [10, 7.2]), k=4)
    ins = Sdf().add(ext(rect(-171.6, -43.5, 171.6, 43.5, 14), 'z', 280, 342, r=6, draft=3, ref=303), k=0)
    s.cut(ins, k=1.5)
    for sx in (1, -1):
        s.cut(cyl((sx * 165, 0, 300), (sx * 190, 0, 300), 20.4, r=.2), k=.5)
    s.cut(cyl((100, 0, 320), (100, 0, 380), 17.5, r=.5), k=1)
    s.cut(tube([(-120, 20, 330), (-120, 70, 330)], 4.6), k=.6)
    mill = 'alloy_machined'
    cuts = [[slab((-250, -100, 250), (250, 100, 303), mill)], [slab((60, -40, 358), (140, 40, 380), mill)], [slab((-250, -100, 250), (-177.3, 100, 400), mill), slab((177.3, -100, 250), (250, 100, 400), mill)], [lathe([(0, 0), (17.6, 0), (17.6, 60), (0, 60)], (100, 0, 335), Z, 24, 'g_alloy')], clears('valve_cover', 'g_alloy', .9)]
    add = [text('OHC', 13, .9, 'alloy_machined').turn(-X, -Y, Z, (51, 5.5, 348.8)), text('1108', 11, .9, 'alloy_machined').turn(-X, -Y, Z, (51, -8.5, 348.8))]
    p = machine('valve_cover', s, 'alloy_cast', cuts, h=1.35, tris=3700, add=add)
    store.save('valve_cover', p)
    # oil filler cap: hand grip lobes, rubber ring, bayonet tabs
    w = lambda i, r, a: r - (1.6 * np.maximum(0, np.cos(a * 6)) if 3 <= i <= 6 else 0)
    c = [lathe([(0, -10), (14, -10), (16.6, -9), (16.6, 0), (25, 0), (25.8, 1), (25.6, 11), (23.6, 13.4), (20, 14), (18.5, 12.4), (0, 12)][0:], (100, 0, 358), Z, 36, 'plastic_black', wave=w),
         sweep(np.c_[circle((0, 0), 18.6, 24), np.full(24, -.2)] + (100, 0, 358), 1.5, 6, 'rubber', closed=True)]
    c.append(extrude(rect(-14, -2.4, 14, 2.4, 2), 'z', 11.5, 13.2, .5, mat='plastic_yellow').move((100, 0, 358)))
    store.save('oil_cap', join(*c), (100, 0, 358))


def valve_cover_gasket():
    hs = [ccw(rail_inner(.6))] + [circle(f.seat[:2], 3.5, 10) for f in L.F if f.part == 'valve_cover']
    p = extrude(rect(-177.6, -64.6, 177.6, 64.6, 9), 'z', 300.02, 303, 0, holes=hs, mat='rubber')
    p = boolean(p, [lathe([(0, 0), (19.2, 0), (19.2, 20), (0, 20)], (sx * 164.7, 0, 300), (sx, 0, 0), 32, 'rubber') for sx in (1, -1)])
    a = np.radians(np.linspace(0, 180, 17))
    arch = np.concatenate([np.stack([20.3 * np.cos(a), 20.3 * np.sin(a)], 1), np.stack([18.95 * np.cos(a[::-1]), 18.95 * np.sin(a[::-1])], 1)])
    q = [extrude(arch + [0, 300], 'x', sx * 174 - 3.6, sx * 174 + 3.6, .3, mat='rubber') for sx in (1, -1)]
    store.save('valve_cover_gasket', join(shade(p), *q))


def oil_pan():
    s = Sdf()
    s.add(ext(rect(-172.4, -79, 173.4, 79, 12), 'z', -84, -40, r=11, draft=-4, ref=-56), k=0)
    s.add(ext(rect(-169.4, -77, 4, 77, 16), 'z', -140, -40, r=13, draft=-5, ref=-56), k=16)
    for y in (-42, -14, 14, 42):        # pressed beads stiffen the bottom
        s.cut(tube([(-138, y, -143.4), (-28, y, -143.4)], 6), k=2.5)
    for y in (-40, 0, 40):
        s.cut(tube([(50, y, -87), (140, y, -87)], 5.5), k=2.5)
    for x in (-130, -48):
        for y in (1, -1):
            s.cut(tube([(x, y * 80, -78), (x, y * 74, -122)], 5.5), k=2.5)
    s.add(ext(rect(140, 48.4, 195.6, 78.6, 9.5), 'z', -80, -40, r=9, draft=-4, ref=-56), k=4)      # room for the pump's pickup pipe
    f = next(f for f in L.F if f.id == 'drain_plug')
    s.add(cyl(f.seat - f.d * 16, f.seat, 17, 14, r=1.5), k=3)
    p = solid(s, 'steel_painted', 1.7, 5200, normals=False)
    p = boolean(p, [slab((-300, -200, -55.2), (300, 200, 0), 'copper')])
    p = tidy(p, 1500)
    p = Piece(p.v, p.t[p.m != G.MI['copper']], 'steel_painted')
    used = np.unique(p.t)
    lut = np.zeros(len(p.v), int); lut[used] = np.arange(len(used))
    p = Piece(p.v[used], lut[p.t], 'steel_painted')
    p = shell(p, 1.6)
    p = boolean(p, [drill(f.seat, f.d, 7.1, 22, 0, 6, 'steel_bare', tip=False)])
    p = shade(p, 40)
    outl = np.array([(-190, -58), (-180, -66), (-174, -95), (174, -95), (188, -66), (197, -58), (197, 38), (204, 46), (204, 84), (193, 95), (-174, 95), (-180, 66), (-190, 58)], float)
    outl = round_poly(outl, 6, 3)
    inn = round_poly([(-170.2, -76.8), (171.2, -76.8), (171.2, 50), (194, 50), (194, 76.9), (-170.2, 76.8)], [10, 10, 4, 8, 8, 10], 4)
    bh = [circle(q, 3.4, 10) for q in L.PAN_PTS]
    fl = extrude(outl, 'z', -55, -53, (.4, 0), holes=[inn] + bh, mat='steel_painted')
    lip = extrude(offset_poly(outl, -2.0), 'z', -60.5, -53, .4, holes=[outl], mat='steel_painted')
    ga = extrude(offset_poly(outl, -.6), 'z', -53, -52, 0, holes=[offset_poly(inn, 1.5)] + bh, mat='gasket_paper')
    nut = lathe([(7.05, -9), (12, -9), (12, -2.2), (7.05, -2.2)], f.seat, f.d, 16, 'steel_zinc', closed=True)
    baffle = extrude(rect(-150, -70, -12, 70, 8), 'z', -92, -90.6, .3, holes=[circle((-73, 27), 35, 22), circle((-34, -35), 9, 12), circle((-75, -38), 9, 12), circle((-135, 40), 8, 12), circle((-135, -40), 8, 12)], mat='steel_zinc')
    # dust plate in front of the flywheel, where the bell housing is open at the bottom
    a = np.radians(np.linspace(-124, -56, 13))
    dp = extrude(np.concatenate([np.stack([122 * np.cos(a), 122 * np.sin(a)], 1), [(66, -57), (-66, -57)]]), 'x', -192.4, -191.2, .3, mat='steel_painted')
    dr = [extrude(rect(-52, z - 3, 52, z + 3, 3), 'x', -191.2, -189.6, .8, mat='steel_painted') for z in (-78, -98)]
    store.save('oil_pan', join(p, fl, lip, ga, nut, baffle, dp, *dr))
    d = [lathe([(0, -14), (5.8, -14), (7, -12.6), (7, -1)], f.seat, f.d, 14, 'steel_thread'), lathe([(7.3, -1.5), (11.5, -1.5), (11.5, 0), (7.3, 0)], f.seat, f.d, 18, 'copper', closed=True)]
    import fasteners
    d.append(fasteners.hexhead(19, 9, 12.4, 'steel_zinc').along(f.d, f.seat))
    store.save('drain_plug', join(*d), f.seat)


if __name__ == '__main__':
    store.run({'block': block, 'cylinder_head': head, 'head_gasket': head_gasket, 'valve_cover': valve_cover, 'valve_cover_gasket': valve_cover_gasket, 'oil_pan': oil_pan})
