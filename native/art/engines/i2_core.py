"""The twin's castings and pressed steel: block, head, gaskets, cover, oil pan, main caps. RTR_ENGINE=i2 blender -b --python i2_core.py -- [part ...]

Same heights, bores and wall thicknesses as the four (parts_core.py), half the length. The water pump sits on the intake side, the bell housing is open there for the starter.
"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
from parts_core import rail_inner, crankcase

IRON, E = 'cast_iron_painted', L.FACE
own = lambda p: [f for f in L.F if f.part == p]
fst = lambda i: next(f for f in L.F if f.id == i)
WET = [(x + a * 28.6, b * 36.8) for x in L.CYL for a in (1, -1) for b in (1, -1)]                   # water passages between block and head
DOWEL = [(88, -22), (-88, -22)]
RFL = 134.0


def plug_line(c, s):
    return L.PLUG_TIP + (L.PLUGX[c], 0, 0) + L.PLUG_D * s


def block():
    s = Sdf()
    s.add(box((-102, -52, 40), (102, 52, 184), 4), k=0)
    for x in L.CYL:
        s.add(cyl((x, 0, 30), (x, 0, 183), 57, 56, r=2), k=5)
    for f in own('cylinder_head'):
        s.add(cyl(V(*f.seat[:2], 118), V(*f.seat[:2], 184), 11, 13), k=6)
    s.add(ext(rect(-102, -65, 102, 65, 7), 'z', 171, 189, r=1.5), k=5)
    s.add(ext(crankcase(79, -56, 80), 'x', -102, 102, r=2), k=9)
    s.add(ext(rect(-102, -95, 102, 95, 5), 'z', -56, -41, r=1.5), k=5)
    for x in (0,):                                      # rib over the middle bearing, lower where the starter lies
        s.add(ext([(60, 95), (40, 95), (40, -50), (90, -50), (86, -10), (72, 38)], 'x', x - 3.4, x + 3.4, r=1.6), k=3.5)
        s.add(ext([(-55, 95), (-40, 95), (-40, -50), (-90, -50), (-86, -26), (-78, 4), (-58, 22)], 'x', x - 3.4, x + 3.4, r=1.6), k=3.5)
    for y in (1, -1):                                   # long web between deck and crankcase
        s.add(ext([(y * 50, 172), (y * 60, 172), (y * 62.5, 80), (y * 50, 60)], 'x', -2.6, 2.6, r=1.5), k=3)
    # flange for the bell housing, open where the starter sits
    fl = Sdf().add(ext([(RFL * np.cos(a), RFL * np.sin(a)) for a in np.radians(np.linspace(-24, 206, 60))] + [(-116, -62), (-60, -58), (118, -56)], 'x', -102, -86, r=2), k=0)
    fl.cut(ext([(-59, 210), (-61, 30), (-84, 2), (-88, -25), (-210, -25), (-210, 210)], 'x', -120, -70, r=6), k=3)
    s.add(fl, k=6)
    for y, z in L.GBX:
        s.add(cyl((-102, y, z), (-68, y, z), 13, 11, r=2), k=5)
        s.add(tube([(-80, y, z), (-44, y * .55, z * .58 + (12 if z < 0 else 0) if y < 0 or z > 0 else z)], [9, 7]), k=6)       # below the oil filter it runs level
    # water pump housing at the belt end
    py, pz = L.PUMP
    s.add(cyl((56, py, pz), (102, py, pz), 41, 45, r=5), k=10)
    s.add(box((50, -92, pz - 26), (96, -30, pz + 26), 8), k=8)
    for f in own('water_pump'):
        s.add(cyl(V(72, *f.seat[1:]), V(102, *f.seat[1:]), 9.5, 11, r=1.5), k=6)

    # tensioner, cover, oil filter with its gallery, mounts, dipstick
    t1, t2 = (f.seat for f in own('belt_tensioner'))
    s.add(cyl(V(70, *t1[1:]), V(102, *t1[1:]), 15, 13.5), k=8)
    s.add(cyl(V(75, *t2[1:]), V(102, *t2[1:]), 11, 10.5), k=6)
    c3 = L.COVER_PTS[2]
    s.add(cyl(V(80, *c3[1:]), V(102, *c3[1:]), 7, 8), tube([(89, c3[1] - 3, c3[2]), (89, 56, c3[2] + 2)], 7), k=5)
    fx, fz = L.FILTER
    s.add(cyl((fx, 58, fz), (fx, 93, fz), 31, 27.5, r=2), k=6)
    s.add(tube([(fx + 10, 74, fz + 28), (0, 71, 34), (74, 70, 30)], [8, 7.5, 7.5]), k=5)          # oil gallery to the belt end
    for i in (1, 2):
        for f in own(f'engine_mount_{i}'):
            if f.kind == 'bolt':
                s.add(cyl(f.seat - f.d * 40, f.seat - f.d * 6, 16, 14, r=1.5), k=6)
    s.add(cyl(L.DIP0 - (0, 0, 24), L.DIP0 + (0, 0, 4), 10.5, 8.5), k=6)
    for x in (38, -38):                                 # rings around the core plugs
        for y in ((1, -1) if x < 0 else (1,)):
            s.add(cyl((x, y * 30, 100), (x, y * 60, 100), 23, 21.5, r=1.5), k=4)
    s.add(ext(rect(-60, 130, -8, 150, 4), 'y', 50, 60.2, r=1.2), k=2.5)                            # pad for the engine number
    # ---- hollow
    for a, b in ((-73, -10), (10, 73)):
        s.cut(ext([(y, min(z, 61)) for y, z in crankcase(72, -80, 72)], 'x', a, b, r=6), k=3)
    for x in L.MAIN:
        s.add(cyl((x - 10.5, 0, 2), (x + 10.5, 0, 2), 37, r=2), k=5)
    s.cut(cyl((62, py, pz), (110, py, pz), 32, 34, r=3), k=1)
    s.cut(tube([(72, py + 10, pz + 8), (70, -40, pz + 14)], 12), k=2)
    M = MILL
    cuts = [[slab((-200, -200, L.DECK), (200, 200, 260), M)], [slab((-200, -200, -140), (200, 200, L.RAIL), M)], [slab((E, -200, -200), (200, 200, 300), M)], [slab((-200, -200, -200), (-E, 200, 300), M)]]
    cuts += [[lathe([(0, 50), (37.2, 50), (37.2, 60.2), (36, 62.5), (36, L.DECK - .8), (37, L.DECK), (37, 230), (0, 230)], (x, 0, 0), Z, 40, 'g_steel') for x in L.CYL]]
    cuts += [[lathe([(0, -300), (26, -300), (26, 300), (0, 300)], (0, 0, 0), X, 32, 'g_iron')]]
    cuts += [[slab((-14, -45.5, -90), (14, 45.5, 0), M), slab((69, -45.5, -90), (120, 45.5, 0), M), slab((-120, -45.5, -90), (-69, 45.5, 0), M)]]
    wet = []
    for x in L.CYL:
        for sx in (1, -1):
            for sy in (1, -1):
                a = np.radians(np.linspace(38, 66, 5))
                o = np.concatenate([np.stack([48.5 * np.cos(a), 48.5 * np.sin(a)], 1), np.stack([42.5 * np.cos(a[::-1]), 42.5 * np.sin(a[::-1])], 1)])
                wet.append(extrude(ccw(o * [sx, sy] + [x, 0]), 'z', L.DECK - 26, L.DECK + 20, 0, mat='g_iron'))
    cuts += [wet[:4], wet[4:]]
    cuts += [[drill((-88, 22, L.DECK), Z, 3, 40, 0, mat='g_iron', segs=8)] + [drill((*q, L.DECK), Z, 5.05, 9, 0, mat='g_iron', tip=False, segs=12) for q in DOWEL]]
    cuts += [[lathe([(0, 0), (29.4, 0), (29.4, 40), (0, 40)], (fx, 88, fz), Y, 28, 'g_iron')] + [slab((min(q[0] for q in p_) - 22, s_ * 92 if s_ > 0 else -160, L.MZ - 24), (max(q[0] for q in p_) + 22, 160 if s_ > 0 else -92, L.MZ + 24), M)
             for s_, p_ in ((1, [f.seat for f in own('engine_mount_1')][:2]), (-1, [f.seat for f in own('engine_mount_2')][:2]))]]
    cuts += [[lathe([(14.5, 0), (20.5, 0), (20.5, 8), (14.5, 8)], (fx, 82, fz), Y, 20, 'g_iron', closed=True)]]
    cuts += [[lathe([(0, -9), (16.2, -9), (16.2, 40), (0, 40)], (x, y * 59, 100), (0, y, 0), 24, 'g_iron') for x, y in PLUGS]]
    cuts += [[lathe([(0, 0), (34.2, 0), (34.2, 40), (0, 40)], (90, py, pz), X, 36, 'g_iron')]]
    d = unit(L.DIP1 - L.DIP0)
    cuts += [[drill(L.DIP0 + d * 3, d, 4.4, 130, 0, mat='g_iron', segs=10)]]
    off = {'cylinder_head': 266 - L.DECK, 'oil_pan': 3, 'main_cap': 40, 'oil_pump': 12, 'rear_main': 8, 'belt_tensioner': lambda f: f.seat[0] - E, 'timing': 8, 'water': 10, 'engine_mount': 10, 'gearbox': 14}
    cuts += [taps('block', off)]
    add = [lathe([(0, -4), (12.2, -4), (14.4, -2.2), (15, 1.5), (16.3, 1.5), (16.3, -.6)][::-1], (x, y * 57, 100), (0, y, 0), 24, ZINC) for x, y in PLUGS]
    for x in L.MAIN:
        add.append(extrude(np.concatenate([arc(26, 0, 180, 15), arc(24.05, 180, 0, 15)]), 'x', x - 9.6, x + 9.6, .25, mat='steel_chrome'))
    add += [lathe([(0, -8), (5, -8), (5, 4), (4.2, 5), (0, 5)], (*q, L.DECK), Z, 14, GROUND) for q in DOWEL]
    add.append(lathe([(6.6, -6), (7.4, -6), (7.4, 10.5), (6.6, 11), (5, 11), (5, -6)], (fx, 88, fz), Y, 18, 'steel_thread', closed=True))
    add.append(sweep([L.DIP0 - d * 4, L.DIP0 + (L.DIP1 - L.DIP0) * .5, L.DIP1], 4.4, 12, ZINC, hollow=.8))
    add.append(lathe([(4.4, 0), (6.8, 1), (6.8, 5), (4.4, 7)], L.DIP1 - d * 9, d, 12, ZINC))
    add.append(sensor((-12, 77, 34), Y))
    add.append(text('554', 15, .7, IRON).turn(-X, Z, Y, (-20, 60.6, 134.5)))
    p = machine('block', s, IRON, cuts, h=1.5, tris=13000, add=add)
    store.save('block', p, (0, 0, 0))


PLUGS = [(38, 1), (-38, 1), (-38, -1)]              # core plugs: x, side


# ---- head ---------------------------------------------------------------------------------------------------------------------
IN = hull(((22.5, 212), 21), ((-22.5, 212), 21), ((-52, 212), 11), ((53, 212), 11), ((0, 241), 11))
EX = [hull(((s * 57.5, 212), 19), ((s * 83, 212), 11), ((s * 32, 206), 11)) for s in (1, -1)]


def head():
    s = Sdf()
    s.add(ext(rect(-102, -59.5, 102, 59.5, 6), 'z', 182, 304, r=2), k=0)
    s.add(ext(rect(-102, -66, 102, 66, 8), 'z', 182, 199, r=1.5), k=5)
    s.add(ext(rect(-102, -65, 102, 65, 9), 'z', 251, 304, r=1.5), k=6)
    s.add(ext(IN, 'y', -70, -44, r=1.5), k=5)
    for o in EX:
        s.add(ext(o, 'y', 44, 70, r=1.5), k=5)
    for c in range(2):                                  # thick metal round the plug wells
        s.add(tube([plug_line(c, 18), plug_line(c, 62)], [17, 18]), k=6)
    for x, ys in ((-84, (-1,)), (70, (-1,)), (0, (1,)), (62, (1,)), (-62, (1,))):
        for y in ys:
            s.add(ext([(y * 58, 255), (y * 58, 190), (y * 65, 194), (y * 65, 255)], 'x', x - 2.6, x + 2.6, r=1.4), k=3.5)
    fx, fz = L.FUELP
    s.add(ext(hull(((fx + 26, fz), 11), ((fx, fz), 16.5), ((fx - 26, fz), 11)), 'y', -71, -55, r=1.5), k=5)
    ty, tz = L.THERMO
    s.add(ext(hull(((ty + 36, tz), 12), ((ty, tz), 30), ((ty - 36, tz), 12)), 'x', -102, -80, r=1.5), k=5)
    for q in L.COVER_PTS[:2]:
        s.add(cyl(V(80, *q[1:]), V(102, *q[1:]), 7.5, 8), k=6)
    # the ears that carry the alternator and its strap
    ay, az = L.ALT_PIVOT
    s.add(ext(hull(((ay, az), 13), ((70, az + 2), 20), ((56, az - 2), 20)), 'x', 72, 98, r=2), k=5)
    s.add(tube([(85, 60, az - 26), (85, ay - 6, az - 4)], [5, 5]), k=5)
    ky, kz = L.STRAP_FIX
    s.add(cyl((72, ky, kz), (102, ky, kz), 11, 10.5, r=1.5), ext(hull(((ky, kz), 9), ((60, kz + 6), 12), ((60, kz - 8), 12)), 'x', 76, 96, r=1.5), k=5)
    # the oil side: tappet bores, cam towers and bolt bosses stand up out of the floor
    cav = Sdf().add(box((-90.5, -59.5, 262), (90.5, 59.5, 330), 5), k=0)
    for x in L.VX:
        cav.cut(cyl((x, 0, 240), (x, 0, 279), 18.6, 17.6, r=1.5), k=4)
    for x in L.CAMJ:
        w = 7.6 if abs(x) > 1 else 7.0
        cav.cut(ext([(-34, 240), (34, 240), (30, 330), (-30, 330)], 'x', x - w, x + w, r=1.6), k=3)
    for f in own('cylinder_head'):
        cav.cut(cyl(V(*f.seat[:2], 240), f.seat + (0, 0, 1), 14, 12.6, r=1), k=3)
    for f in own('valve_cover'):
        cav.cut(cyl(V(*f.seat[:2], 240), V(*f.seat[:2], 330), 9, 8.4, r=1), k=3)
    for c in range(2):
        cav.cut(tube([plug_line(c, 10), plug_line(c, 110)], 18.2), k=3)
    for dx in (26, -26):
        cav.cut(cyl((fx + dx, -48, fz), (fx + dx, -70, fz), 8.5, 9.5), k=3)
    for y in (34, -34):
        cav.cut(cyl((-80, y, 282), (-100, y, 282), 9, 10), k=3)
    s.cut(cav, k=2.2)
    for c in range(2):
        s.cut(tube([plug_line(c, L.PLUG_SEAT + 14), plug_line(c, 110)], [13.6, 16.5]), k=1.5)
    for i, x in enumerate(L.VX):
        e = 1 if L.EXH[i] else -1
        r = 13.6 if e > 0 else 15.2
        path = spline([(x, 0, 190), (x, 0, 204), (x, e * 9, 213), (x, e * 30, 215), (x, e * 80, 212)], 4)
        s.cut(tube(path, np.interp(np.arange(len(path)), [0, len(path) - 1], [r, r + .8])), k=1.2)
    s.cut(tube([(-110, ty, tz), (-72, ty, tz), (-62, ty - 10, tz - 14)], [21, 17, 12]), k=1.5)
    s.cut(box((fx - 9.5, -80, 274), (fx + 9.5, -43, 297), 3), k=1)
    mill = ALM
    cuts = [[slab((-200, -200, 100), (200, 200, L.HB), mill)], [slab((-200, -200, L.CAMZ), (200, 200, 400), mill)], [slab((E, -200, 0), (200, 200, 400), mill)], [slab((-200, -200, 0), (-E, 200, 400), mill)],
            [slab((-120, 66, 186), (120, 110, 233), mill), slab((-120, -120, 186), (120, -66, 253.5), mill), slab((-80, -120, 256), (0, -67, 300), mill)]]
    cuts += [[slab((97.4, ky - 13, kz - 13), (110, ky + 13, kz + 13), mill), slab((60, ay - 15, az - 15), (72.6, ay + 15, az + 15), mill)]]
    cuts += [[lathe([(0, -89), (13.05, -89), (13.05, 89), (0, 89)], (0, 0, L.CAMZ), X, 32, 'g_alloy')], [lathe([(0, 0), (19, 0), (19, 30), (0, 30)], (sx * 89, 0, L.CAMZ), (sx, 0, 0), 36, 'g_alloy') for sx in (1, -1)]]
    ch = []
    for c, x in enumerate(L.CYL):
        o = hull(((x + 17.5, 0), 18.8 if not L.EXH[2 * c] else 17.4), ((x - 17.5, 0), 18.8 if not L.EXH[2 * c + 1] else 17.4), ((L.PLUGX[c], 17), 11), n=22)
        ch.append(extrude(o, 'z', 170, 196, (0, 2.5), mat='g_alloy', steps=2))
    cuts += [ch]
    cuts += [[lathe([(0, 0), (r, 0), (r, 30), (0, 30)], (x, e * 58, L.PORTZ), (0, e, 0), 24, 'g_alloy') for x, e, r in ((x, 1 if L.EXH[i] else -1, 14.6 if L.EXH[i] else 16.2) for i, x in enumerate(L.VX))]]
    bore = lambda x: lathe([(0, 236), (14.05, 236), (14.05, 290), (0, 290)], (x, 0, 0), Z, 24, 'g_alloy')
    seat = lambda i: lathe([(0, 150), (15.9 if L.EXH[i] else 18.3, 150), (15.9 if L.EXH[i] else 18.3, 202.2), (0, 202.2)], (L.VX[i], 0, 0), Z, 28, 'g_alloy')
    cuts += [[bore(x) for x in L.VX[::2]], [bore(x) for x in L.VX[1::2]], [seat(0), seat(2)], [seat(1), seat(3)]]
    cuts += [[lathe([(0, 215), (3.7, 215), (3.7, 240), (0, 240)], (x, 0, 0), Z, 10, 'g_steel') for x in L.VX]]
    cuts += [[lathe([(0, -30), (7.05, -30), (7.05, 0), (13.6, 0), (13.6, 16), (0, 16)], plug_line(c, L.PLUG_SEAT), L.PLUG_D, 20, 'g_alloy') for c in range(2)]]
    cuts += [[lathe([(0, -8), (27.3, -8), (27.3, 20), (0, 20)], (-E, ty, tz), -X, 30, 'g_alloy'), lathe([(0, -7), (17, -7), (17, 20), (0, 20)], (E, 0, 225), X, 24, 'g_alloy')]]
    cuts += [[drill((*q, L.HB), -Z, 5.1, 7, 0, mat='g_alloy', tip=False, segs=12) for q in DOWEL] + [drill((x, y, L.HB), -Z, 4.6, 12, 0, mat='g_black', segs=10) for x, y in WET]]
    cuts += [clears('cylinder_head', 'g_alloy', .8), taps('cylinder_head', {'valve_cover': 11, 'cam_cap': 18, 'timing': 8, 'thermostat': 12, 'distributor': 9, 'fuel_pump': 11, 'intake': 13, 'exhaust': 13, 'alternator_strap': 12.6, 'alternator': 22})]
    add = [lathe([(0, -4), (12.6, -4), (14.8, -2.4), (15.4, .5), (17, .5), (17, -6.5), (0, -6.5)][::-1], (E, 0, 225), X, 26, ZINC)]
    for i, x in enumerate(L.VX):
        ro, ri, rm = (15.9, 13.3, 15.1) if L.EXH[i] else (18.3, 15.4, 17.6)
        add.append(lathe([(ri, 202.2), (ri, 197.9), (rm, 196.1), (rm + .2, 195.6), (ro, 195.6)], (x, 0, 0), Z, 28, GROUND))
        add.append(lathe([(3.55, 221), (3.55, 246), (5.6, 246), (6.4, 245), (6.4, 221)][::-1], (x, 0, 0), Z, 10, 'brass', closed=True))
    p = machine('cylinder_head', s, ALC, cuts, h=1.45, tris=13500, add=add)
    store.save('cylinder_head', p, (0, 0, 240))


def head_gasket():
    hs = [circle((x, 0), 37.0, 32) for x in L.CYL] + [circle(f.seat[:2], 5.8, 10) for f in own('cylinder_head')]
    hs += [circle(q, 2.6, 8) for q in WET] + [circle(q, 5.3, 12) for q in DOWEL] + [circle((-88, 22), 3.2, 10)]
    p = [extrude(rect(-97, -65, 97, 65, 7), 'z', L.DECK + .15, L.HB - .15, 0, holes=hs, mat='gasket_metal')]
    p += [ring([(36.8, L.DECK), (39.6, L.DECK), (39.6, L.HB), (36.8, L.HB)], (x, 0, 0), Z, 36, GROUND) for x in L.CYL]
    store.save('head_gasket', join(*p), (0, 0, L.DECK))


CAPX = -40.0


def valve_cover():
    s = Sdf()
    s.add(ext(rect(-95, -47, 95, 47, 17), 'z', 296, 346, r=8, draft=3, ref=303), k=0)
    s.add(ext(rect(-98, -65, 98, 65, 9), 'z', 296, 311.8, r=1.6), k=5)
    for sx in (1, -1):
        s.add(cyl((sx * 60, 0, 300), (sx * 98, 0, 300), 25, 24.5, r=2), k=5)
    for x in (-76, -20, 0, 20, 76):                     # webs from the dome down to the flange
        for y in (1, -1):
            s.add(ext([(y * 40, 305), (y * 62, 305), (y * 62, 313.5), (y * 43, 333), (y * 40, 333)], 'x', x - 2.1, x + 2.1, r=1.3), k=3)
    for y in (-26, -13, 0, 13, 26):                     # cooling fins along the top
        s.add(box((-4 if abs(y) < 20 else -78, y - 2.1, 338), (28 if abs(y) < 20 else 76, y + 2.1, 350.5), 1.6), k=2.5)
    s.add(ext(rect(36, -15, 76, 15, 4), 'z', 338, 348.4, r=1.2), k=2)
    s.add(cyl((CAPX, 0, 330), (CAPX, 0, 361), 27, 23.5, r=1.5), k=5)
    s.add(tube([(-66, -25, 330), (-66, -57, 330)], [10, 7.2]), k=4)
    s.cut(ext(rect(-91.6, -43.5, 91.6, 43.5, 14), 'z', 280, 342, r=6, draft=3, ref=303), k=1.5)
    for sx in (1, -1):
        s.cut(cyl((sx * 85, 0, 300), (sx * 110, 0, 300), 20.4, r=.2), k=.5)
    s.cut(cyl((CAPX, 0, 320), (CAPX, 0, 380), 17.5, r=.5), k=1)
    m = ALM
    cuts = [[slab((-200, -100, 250), (200, 100, 303), m)], [slab((CAPX - 40, -40, 358), (CAPX + 40, 40, 380), m)], [slab((-200, -100, 250), (-97.3, 100, 400), m), slab((97.3, -100, 250), (200, 100, 400), m)],
            [lathe([(0, 0), (17.6, 0), (17.6, 60), (0, 60)], (CAPX, 0, 335), Z, 28, 'g_alloy')], [lathe([(0, -20), (4.6, -20), (4.6, 30), (0, 30)], (-66, -56, 330), -Y, 12, 'g_black')], clears('valve_cover', 'g_alloy', .9)]
    add = [text('554', 15, .9, ALM).turn(-X, -Y, Z, (56, 0, 348.8)), nipple((-66, -54, 330), -Y, 5.6, 26, ZINC, bore=4.4)]
    store.save('valve_cover', machine('valve_cover', s, ALC, cuts, h=1.2, tris=5600, add=add), (0, 0, 311))
    w = lambda i, r, a: r - (1.6 * np.maximum(0, np.cos(a * 6)) if 3 <= i <= 6 else 0)
    c = V(CAPX, 0, 358)
    q = [lathe([(0, -10), (14, -10), (16.6, -9), (16.6, 0), (25, 0), (25.8, 1), (25.6, 11), (23.6, 13.4), (20, 14), (18.5, 12.4), (0, 12)], c, Z, 36, 'plastic_black', wave=w),
         sweep(np.c_[circle((0, 0), 18.6, 24), np.full(24, -.2)] + c, 1.5, 6, 'rubber', closed=True), extrude(rect(-14, -2.4, 14, 2.4, 2), 'z', 11.5, 13.2, .5, mat='plastic_yellow').move(c)]
    store.save('oil_cap', join(*q), c)


def valve_cover_gasket():
    hs = [ccw(rail_inner(.6, at=(40, -40), end=90.5))] + [circle(f.seat[:2], 3.5, 10) for f in own('valve_cover')]
    p = extrude(rect(-97.6, -64.6, 97.6, 64.6, 9), 'z', 300.02, 303, 0, holes=hs, mat='rubber')
    p = boolean(p, [lathe([(0, 0), (19.2, 0), (19.2, 20), (0, 20)], (sx * 84.7, 0, 300), (sx, 0, 0), 32, 'rubber') for sx in (1, -1)])
    arch = np.concatenate([arc(20.3, 0, 180, 17), arc(18.95, 180, 0, 17)]) + [0, 300]
    q = [extrude(arch, 'x', sx * 94 - 3.6, sx * 94 + 3.6, .3, mat='rubber') for sx in (1, -1)]
    store.save('valve_cover_gasket', join(shade(p), *q), (0, 0, 302))


# ---- below --------------------------------------------------------------------------------------------------------------------
def oil_pan():
    s = Sdf()
    s.add(ext(rect(-91, -78, 90, 78, 16), 'z', -140, -40, r=13, draft=-5, ref=-56), k=0)
    for y in (-42, -14, 14, 42):                        # pressed beads stiffen the bottom
        s.cut(tube([(-60, y, -143.4), (62, y, -143.4)], 6), k=2.5)
    for x in (-50, 52):
        for y in (1, -1):
            s.cut(tube([(x, y * 80.5, -78), (x, y * 75, -122)], 5.5), k=2.5)
    s.add(ext(rect(60, -78.6, 115.6, -48.4, 9.5), 'z', -80, -40, r=9, draft=-4, ref=-56), k=5)       # room for the pump's pickup pipe
    f = fst('drain_plug')
    s.add(cyl(f.seat - f.d * 16, f.seat, 17, 14, r=1.5), k=3)
    p = pressed(s, [((-200, -200, -55.2), (200, 200, 0))], PAINT, th=1.6, h=1.6, tris=2200)
    p = shade(boolean(p, [drill(f.seat, f.d, 7.1, 22, 0, 6, GROUND, tip=False)]), 40)
    o = round_poly([(-110, -58), (-100, -66), (-94, -95), (113, -95), (124, -84), (124, -46), (117, -38), (117, 58), (108, 66), (94, 95), (-94, 95), (-100, 66), (-110, 58)], 6, 4)
    inn = round_poly([(-89.8, -76.8), (114, -76.9), (114, -50), (88.8, -50), (88.8, 76.8), (-89.8, 76.8)], [12, 8, 8, 4, 12, 12], 4)
    bh = [circle(q, 3.4, 10) for q in L.PAN_PTS]
    fl = extrude(o, 'z', -55, -53, (.4, 0), holes=[inn] + bh, mat=PAINT)
    lip = extrude(offset_poly(ccw(o), -2.0), 'z', -60.5, -53, .4, holes=[o], mat=PAINT)
    ga = extrude(offset_poly(ccw(o), -.6), 'z', -53, -52, 0, holes=[offset_poly(ccw(inn), 1.5)] + bh, mat='gasket_paper')
    nut = ring([(7.05, -9), (12, -9), (12, -2.2), (7.05, -2.2)], f.seat, f.d, 16, ZINC)
    baf = extrude(rect(-74, -70, 74, 70, 8), 'z', -92, -90.6, .3, holes=[circle((28, -27), 35, 26), circle((-30, 30), 11, 14), circle((-30, -34), 11, 14), circle((30, 40), 9, 12)], mat=ZINC)
    a = np.radians(np.linspace(-124, -56, 13))         # dust plate in front of the flywheel, where the bell housing is open
    dp = extrude(np.concatenate([np.stack([122 * np.cos(a), 122 * np.sin(a)], 1), [(66, -57), (-66, -57)]]), 'x', -112.4, -111.2, .3, mat=PAINT)
    dr = [extrude(rect(-52, z - 3, 52, z + 3, 3), 'x', -111.2, -109.6, .8, mat=PAINT) for z in (-78, -98)]
    store.save('oil_pan', join(p, fl, lip, ga, nut, baf, dp, *dr), (0, 0, L.RAIL))
    dpq = [lathe([(0, -14), (5.8, -14), (7, -12.6), (7, -1)], f.seat, f.d, 14, 'steel_thread'), ring([(7.3, -1.5), (11.5, -1.5), (11.5, 0), (7.3, 0)], f.seat, f.d, 20, 'copper'), Fa.hexhead(19, 9, 12.4, ZINC).along(f.d, f.seat)]
    store.save('drain_plug', join(*dpq), f.seat)


def main_caps():
    for c, (x, a, b) in enumerate(((83, 71.5, 97.9), (0, -8.5, 8.5), (-83, -97.9, -71.5))):
        o = round_poly([(-45.3, 0), (-45.3, -35), (-40, -40), (-22, -40), (-15, -46), (15, -46), (22, -40), (40, -40), (45.3, -35), (45.3, 0)], [0, 3, 3, 4, 4, 4, 4, 3, 3, 0], 3)
        p = extrude(np.concatenate([o, arc(26, 0, -180, 21)]), 'x', a, b, 1.0, mat=RAW)
        p = shade(boolean(p, clears(f'main_cap_{c + 1}', MILL, .8)))
        sh = extrude(np.concatenate([arc(24.05, 180, 360, 15), arc(26, 360, 180, 15)]), 'x', max(a, x - 9.6), min(b, x + 9.6), 0, mat='steel_chrome')
        store.save(f'main_cap_{c + 1}', join(p, sh, text(str(c + 1), 9, .5, RAW).turn(Y, X, -Z, ((a + b) / 2, 0, -46.2))), (x, 0, 0))


if __name__ == '__main__':
    store.run({'block': block, 'cylinder_head': head, 'head_gasket': head_gasket, 'valve_cover': valve_cover, 'valve_cover_gasket': valve_cover_gasket, 'oil_pan': oil_pan, 'main_caps': main_caps})
