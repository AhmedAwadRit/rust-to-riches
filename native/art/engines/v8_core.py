"""The V8's castings and pressed steel: block, heads, gaskets, covers, oil pan, timing cover. RTR_ENGINE=v8 blender -b --python v8_core.py -- [part ...]

Everything that belongs to a bank is built in the bank's frame (x along the crank, v out to the exhaust as Y, w up the bores as Z) for the left side; the right side is the same mesh turned round.
"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *

OFF, IRON = L.OFF, 'cast_iron_painted'
RED = IRON
FL = L.local(1)                                     # the left bank's fasteners in the bank's frame
rows = lambda s=1: (X * s, L.way(Y, s), L.way(Z, s))
org = lambda s=1: V(s * OFF, 0, 0)
inb = lambda prim, s=1: placed(prim, org(s), X * s, z=L.way(Z, s))
tob = lambda p, s=1: p.turn(*rows(s), org(s))
PORTS = lambda q: [f for f in FL if f.part == q]


def plug_line(x, s):
    return L.PLUG_TIP + (x, 0, 0) + L.PLUG_L * s


SLING = lambda m: lathe([(0, 234.5), (39, 234.5), (39.2, 244), (35.2, 247.5), (35.2, 258), (0, 258)], (0, 0, 0), -X, 32, m)      # room for the oil slinger behind the last main bearing


def block():
    s = Sdf()
    k0 = 0
    for sd in (1, -1):
        s.add(inb(box((-236, -56, 56), (236 if sd > 0 else 212, 56, 226), 4), sd), k=k0); k0 = 6       # the banks
        for x in L.BX:
            s.add(inb(cyl((x, 0, 66), (x, 0, 226), 61.5, 60.5, r=2), sd), k=6)
        s.add(inb(ext(rect(-238, -67, 236, 74, 7), 'z', 212, 236, r=1.5), sd), k=5)                     # deck
        for x in (0, 112, -112):                                                                         # rings round the core plugs
            s.add(inb(cyl((x, 40, 142), (x, 62, 142), 25, 23, r=1.5), sd), k=4)
        for x in (56, -56, 168, -168):                                                                   # ribs from the deck down the bank
            s.add(inb(ext([(54, 226), (72, 220), (62, 90), (50, 80)], 'x', x - 3, x + 3, r=1.6), sd), k=4)
    s.add(ext([(94, -62), (94, 0), (62, 62), (0, 104), (-62, 62), (-94, 0), (-94, -62)], 'x', -248, 248, r=2), k=9)
    s.add(ext(rect(-248, -104, 248, 104, 6), 'z', -66, -47, r=1.5), k=5)
    for x in L.MAIN[1:4]:
        for y in (1, -1):
            s.add(ext([(y * 60, 50), (y * 60, -50), (y * 101, -50), (y * 98, -20), (y * 97, 30)], 'x', x - 4, x + 4, r=1.8), k=4)
    # valley: cam tunnel and lifter bosses
    s.add(cyl((-240, 0, L.CAMZ), (240, 0, L.CAMZ), 33, r=2), k=8)
    for sd in (1, -1):
        for x in L.PE + L.PI:
            s.add(inb(cyl((x, -86, 100), (x, -86, 150), 17.5, 16, r=1.5), sd), k=5)
        s.add(inb(ext(rect(-228, -100, 228, -60, 6), 'z', 100, 122, r=3), sd), k=8)
    # front and rear plates across both banks
    F_ = hull(((108, 164), 16), ((-108, 164), 16), ((108, 116), 16), ((-108, 116), 16), ((62, 199), 13), ((-62, 199), 13), ((96, -40), 9), ((-96, -40), 9), ((97, -57), 7), ((-97, -57), 7))
    s.add(ext(F_, 'x', 234, 256, r=2), k=5)
    s.add(ext(F_, 'x', -256, -234, r=2), k=5)
    # flange for the bell housing: it leaves the lower right corner to the starter
    R_ = 190
    fl = np.array([(R_ * np.cos(a), R_ * np.sin(a)) for a in np.radians(np.linspace(-51, 164, 56))] + [(-172, 34), (-98, 26), (-98, -62), (106, -62), (106, -140), (112, -148)])
    s.add(ext(fl, 'x', -256, -240, r=2), k=5)
    for y, z in L.GBX:
        s.add(cyl((-256, y, z), (-218, y, z), 15, 12.5, r=2), k=6)
        a = np.arctan2(z, y)
        s.add(tube([(-232, y * .97, z * .97), (-205, y * .70, z * .62)], [10, 7]), k=8)
    # pads
    fx, fz = L.FILTER
    s.add(cyl((fx, 80, fz), (fx, 125, fz), 44, 38.5, r=2), k=7)
    s.add(tube([(fx, 100, fz + 24), (fx + 34, 104, 48), (fx + 90, 118, 62)], [10, 9, 8]), k=7)              # oil gallery
    px, pz = L.FUELP
    s.add(ext(hull(((px + 31, pz), 13), ((px, pz), 19), ((px - 31, pz), 13)), 'y', -115, -80, r=1.5), k=6)
    for i in (1, 2):
        for f in L.F:
            if f.part == f'engine_mount_{i}':
                s.add(cyl(f.seat - f.d * 44, f.seat - f.d * 6, 18, 15.5, r=1.5), k=7)
    d = unit(L.DIP1 - L.DIP0)
    s.add(cyl(L.DIP0 - d * 34, L.DIP0 + d * 4, 12, 9.5), k=8)
    # ---- hollow
    q = [(86.5, -90), (88, 10), (80, 36), (36, 80), (-36, 80), (-80, 36), (-88, 10), (-86.5, -90)]
    for a, b in ((-212, -124), (-100, -12), (12, 100), (124, 212)):
        s.cut(ext(q, 'x', a, b, r=7), k=3)
    for x in L.MAIN[1:4]:
        s.add(cyl((x - 13, 0, 2), (x + 13, 0, 2), 44, r=2), k=5)
    M = 'iron_machined'
    big = lambda a, b: slab(a, b, M)
    cuts = [[tob(big((-300, -78, L.DECK), (300, 130, 330)), 1)], [tob(big((-300, -78, L.DECK), (300, 130, 330)), -1)], [big((-300, -260, -120), (300, 105.5, L.RAIL))],
            [big((L.FACE, -300, -200), (270, 300, 330))], [big((-270, -300, -200), (-L.FACE, 300, 330))], [big((-270, -75.5, -90), (270, 75.5, 0))]]
    for sd in (1, -1):
        cuts.append([tob(lathe([(0, 40), (51.6, 40), (51.6, 74), (50.5, 77), (50.5, L.DECK - .9), (51.4, L.DECK), (51.4, 270), (0, 270)], (x, 0, 0), Z, 30, 'g_steel'), sd) for x in L.BX])
    cuts += [[lathe([(0, -400), (33, -400), (33, 400), (0, 400)], (0, 0, 0), X, 36, 'g_iron')], [SLING('g_iron')], [lathe([(0, -400), (25.4, -400), (25.4, 400), (0, 400)], (0, 0, L.CAMZ), X, 30, 'g_iron')]]
    for sd in (1, -1):
        cuts.append([tob(lathe([(0, 84), (11.7, 84), (11.7, 200), (0, 200)], (x, -86, 0), Z, 14, 'g_steel'), sd) for x in L.PE + L.PI])
    cuts += [[drill((L.DIST[0], L.DIST[1], 154), Z, 22.2, 52, 0, 90, 'g_iron', tip=False, segs=22)], [drill((L.DIST[0], L.DIST[1], 106), Z, 6.4, 180, 0, 5, 'g_iron', tip=False, segs=10)]]
    wet = []
    for sd in (1, -1):
        for x in L.BX:
            wet += [tob(drill((x + sx * 30, sy * 55.5, L.DECK), Z, 4.6, 16, 0, mat='g_black', segs=6), sd) for sx, sy in ((1, 1), (-1, 1), (1, -1), (-1, -1))]
        wet += [tob(drill((sx * 226, -20, L.DECK), Z, 4.05, 8, 0, mat='g_iron', tip=False, segs=10), sd) for sx in ((1, -1) if sd > 0 else (-1,))]
    cuts += [wet]
    cuts += [[lathe([(0, 0), (43, 0), (43, 40), (0, 40)], (fx, 122, fz), Y, 32, 'g_iron'), slab((px - 60, -160, pz - 40), (px + 60, -112, pz + 20), M), slab((-70, -170, -60), (70, -108, 28), M), slab((-70, 108, -60), (70, 170, 28), M)]]
    cuts += [[lathe([(18, 0), (25, 0), (25, 8), (18, 8)], (fx, 116, fz), Y, 20, 'g_iron', closed=True), extrude(rect(px - 10, pz - 12, px + 10, pz + 13, 4), 'y', -130, -60, 0, mat='g_iron')]]
    cuts += [[tob(lathe([(0, -10), (18.2, -10), (18.2, 40), (0, 40)], (x, 62, 142), Y, 22, 'g_iron'), sd) for sd in (1, -1) for x in (0, 112, -112)]]
    cuts += [[drill(L.DIP0 + d * 3, d, 4.5, 200, 0, 20, 'g_iron', tip=False, segs=10)]]
    off = {'cylinder_head': 318 - L.DECK, 'main_cap': 48, 'oil_pan': 3.6, 'rear_main': 8, 'cam_plate': 5, 'timing': 4.5, 'water': 40, 'fuel_pump': 10, 'engine_mount': 10, 'gearbox': 16}
    t = taps('block', off)
    cuts += [t]
    add = []
    for sd in (1, -1):
        for x in (0, 112, -112):
            add.append(tob(lathe([(0, -4), (14, -4), (16.4, -2.2), (17, 1.5), (18.3, 1.5), (18.3, -.6)][::-1], (x, 57, 142), Y, 22, ZINC), sd))
        for x in ((226, -226) if sd > 0 else (-226,)):
            add.append(tob(lathe([(0, -7), (4, -7), (4, 5), (3.2, 6), (0, 6)], (x, -20, L.DECK), Z, 10, GROUND), sd))
    for x in L.MAIN:
        o = np.concatenate([arc(33, 0, 180, 13), arc(31.05, 180, 0, 13)])
        add.append(extrude(o, 'x', x - 11, x + 11, 0, mat='steel_chrome'))
    add.append(lathe([(8, -6), (8.8, -6), (8.8, 12.5), (8, 13), (6.4, 13), (6.4, -6)], (fx, 122, fz), Y, 18, 'steel_thread', closed=True))
    add.append(sweep([L.DIP0 - d * 6, L.DIP0 + (L.DIP1 - L.DIP0) * .5, L.DIP1], 4.4, 10, ZINC, hollow=.8))
    add.append(lathe([(4.4, 0), (6.8, 1), (6.8, 5), (4.4, 7)], L.DIP1 - d * 9, d, 10, ZINC))
    add.append(sensor((fx + 62, 106, 42), unit((.2, 1, -.1))))
    add.append(lathe([(24, -3), (25.6, -3), (25.6, .6), (0, 2.2)], (-L.FACE, 0, L.CAMZ), -X, 26, ZINC))        # plug behind the camshaft
    add.append(text('101 X 86', 11, .9, IRON).turn(X, Z, -Y, (80, -94.6, -30)))
    add.append(text('V8', 20, .9, IRON).turn(-X, Z, Y, (80, 94.6, -30)))
    p = machine('block', s, IRON, cuts, h=2.1, tris=13000, add=add, rough=2.6)
    store.save('block', p, (0, 0, 0))


# ---- heads -----------------------------------------------------------------------------------------------------------------
PEDX = (56, -56, 168, -168)
IN_PAD = [rect(74, 250, 150, 307, 9), rect(-150, 250, -74, 307, 9), rect(-234, 238, 234, 276, 8)]
EX_PAD = [hull(((s * 192, 270), 24), ((s * 216, 296), 11.5)) for s in (1, -1)] + [hull(((32, 270), 24), ((-32, 270), 24), ((0, 296), 11.5))] + [hull(((s * 112, 296), 11.5), ((s * 112, 268), 9)) for s in (1, -1)]
PH = np.array([0, L.PUSH1[0] - L.PUSH0[0], L.PUSH1[1] - L.PUSH0[1]]); PH = PH / np.linalg.norm(PH)
at_push = lambda x, w: V(x, L.PUSH0[0] + PH[1] / PH[2] * (w - L.PUSH0[1]), w)


def head():
    s = Sdf()
    s.add(ext(rect(-235, -80, 235, 63, 6), 'z', 224, 336, r=2), k=0)
    s.add(ext(rect(-235, -86, 235, 75, 8), 'z', 224, 245, r=1.5), k=5)
    s.add(ext(rect(-235, -86, 235, 74, 9), 'z', 312, 338, r=1.5), k=5)
    for o in IN_PAD:
        s.add(ext(o, 'y', -91, -66, r=1.5), k=5)
    for o in EX_PAD:
        s.add(ext(o, 'y', 50, 81, r=1.5), k=5)
    for x in L.PLUGX:
        s.add(tube([plug_line(x, 18), plug_line(x, 66)], [19, 20.5]), k=6)
    for sx in (1, -1):
        s.add(cyl((sx * 218, 10.6, 279), (sx * 239, 10.6, 279), 17, 15), k=6)
        s.add(ext([(58, 318), (58, 246), (73, 250), (73, 318)], 'x', sx * 230 - 3, sx * 230 + 3, r=1.6), k=4)
    for x in (72, -72):
        s.add(ext([(58, 318), (58, 246), (72, 250), (72, 318)], 'x', x - 2.6, x + 2.6, r=1.4), k=4)
    # the oil side
    cav = Sdf().add(box((-227, -74, 308), (227, 62, 350), 6), k=0)
    for f in FL:
        if f.part == 'cylinder_head_l':
            cav.cut(cyl(V(*f.seat[:2], 280), f.seat + (0, 0, 1), 15, 13.6, r=1), k=4)
        if f.part == 'valve_cover_l':
            cav.cut(cyl(V(*f.seat[:2], 280), V(*f.seat[:2], 350), 9, 8.4, r=1), k=3)
    for x in L.VE + L.VI:
        cav.cut(cyl((x, L.VV, 280), (x, L.VV, 314), 21, 19.6, r=1.2), k=4)
    for x in PEDX:
        cav.cut(ext(rect(x - 13, -50, x + 13, -22, 5), 'z', 280, 360, r=1), k=4)
    for x in L.PLUGX:
        cav.cut(tube([plug_line(x, 20), plug_line(x, 100)], 20), k=3)
    s.cut(cav, k=2.4)
    for x in L.PLUGX:
        s.cut(tube([plug_line(x, L.PLUG_SEAT + 16), plug_line(x, 130)], [14.4, 17]), k=1.5)
    for x in L.VE:
        pts = spline([(x, L.VV, 232), (x, L.VV, 251), (x, 18, 264), (x, 46, 270), (x, 100, 270)], 4)
        s.cut(tube(pts, 15.5), k=1.2)
    for x, xp in zip(L.VI, L.PORTI):
        pts = spline([(x, L.VV, 232), (x, L.VV, 252), (x * .97 + xp * .03, -14, 268), (xp * .8 + x * .2, -48, 277), (xp, -78, 279), (xp, -110, 279)], 4)
        s.cut(tube(pts, [19] * 5 + [15.5] * (len(pts) - 5)), k=1.2)
    M, C = 'iron_machined', IRON
    cuts = [[slab((-260, -120, 180), (260, 120, L.HB), M)], [slab((-260, -120, L.HT), (260, 120, 400), M)],
            [slab((-260, L.VEX, 246), (260, 120, 312), M), slab((-260, -140, 236), (260, L.VIN, 311), M)], [slab((sx * 236, -8, 262), (sx * 260, 30, 296), M) for sx in (1, -1)]]
    ch = [extrude(hull(((xe, L.VV), 21.5), ((xi, L.VV), 25.6), ((xp, 22), 12), ((xp + (xi - xe) * .05, -14), 10), n=16), 'z', 222, 245, (0, 3), mat='g_iron', steps=1) for xe, xi, xp in zip(L.VE, L.VI, L.PLUGX)]
    cuts += [ch]
    cuts += [[extrude(rect(x - 14, 257, x + 14, 301, 6), 'y', -120, -74, 0, mat='g_iron') for x in L.PORTI] + [lathe([(0, 0), (17, 0), (17, 30), (0, 30)], (x, 66, L.PWE), Y, 16, 'g_iron') for x in L.PORTE]]
    seat = lambda x, r: lathe([(0, 200), (r, 200), (r, 249.5), (0, 249.5)], (x, L.VV, 0), Z, 16, 'g_iron')
    cuts += [[seat(x, 20.6) for x in L.VE] + [seat(x, 25.0) for x in L.VI]]
    cuts += [[drill((x, L.VV, 325), Z, 4.5, 40, mat='g_black', segs=8) for x in L.VE + L.VI]]
    cuts += [[lathe([(0, -44), (7.05, -44), (7.05, 0), (14, 0), (14, 18), (0, 18)], plug_line(x, L.PLUG_SEAT), L.PLUG_L, 14, 'g_iron') for x in L.PLUGX]]
    cuts += [[drill(at_push(x, 320), PH, 6.6, 110, 0, 20, 'g_iron', tip=False, segs=8) for x in L.PE + L.PI]]
    cuts += [[drill((x + sx * 30, sy * 55.5, L.HB), -Z, 4.6, 14, 0, mat='g_black', segs=6) for x in L.BX for sx, sy in ((1, 1), (-1, 1), (1, -1), (-1, -1))] + [drill((sx * 226, -20, L.HB), -Z, 4.2, 8, 0, tip=False, segs=10, mat='g_iron') for sx in (1, -1)]]
    cuts += [[drill((x, L.VIN, 254), -Y, 10, 14, 0, mat='g_iron', segs=14) for x in (205, -205)], [drill((sx * 236, 10.6, 279), sx * X, 5.04, 23, .8, mat='g_black', segs=12) for sx in (1, -1)]]
    cuts += [clears('cylinder_head_l', 'g_iron', 1.0, F=FL)]
    cuts += [taps('cylinder_head_l', {'valve_cover': 8, 'rocker': 389 - L.HT, 'exhaust': 13, 'intake': 25}, F=FL)]
    add = []
    for x, ro, ri in [(x, 20.6, 17.0) for x in L.VE] + [(x, 25.0, 21.2) for x in L.VI]:
        add.append(lathe([(ri, 249.5), (ri, 245.6), (ro, 241.8)], (x, L.VV, 0), Z, 16, GROUND))
        add.append(lathe([(4.35, 316), (4.35, 322.8), (7, 322.8), (7, 300)][::-1], (x, L.VV, 0), Z, 8, M))
    for sx in (1, -1):
        add.append(lathe([(0, -3), (12, -3), (14.2, -1.4), (14.8, .7), (16, .7), (16, -2)][::-1], (sx * 234.5, -34, 272), sx * X, 20, ZINC))
    p = machine('cylinder_head', s, C, cuts, h=1.7, tris=12500, add=add)
    store.save('cylinder_head_l', tob(p), tob(slab((-1, -1, 280), (1, 1, 282))).v.mean(0))


def head_gasket():
    out = rect(-234, -66, 234, 73, 8)
    hs = [circle((x, 0), 51.6, 22) for x in L.BX] + [circle(f.seat[:2], 7, 6) for f in FL if f.part == 'cylinder_head_l']
    hs += [circle((x + sx * 30, sy * 55.5), 3.2, 5) for x in L.BX for sx, sy in ((1, 1), (-1, -1))] + [circle((sx * 226, -20), 5.4, 10) for sx in (1, -1)]
    p = extrude(out, 'z', L.DECK + .15, L.HB - .15, 0, holes=hs, mat='gasket_metal')
    c = np.abs(p.v[p.t].mean(1) - [0, 3.5, 0])
    p = [keep_only(p, (np.abs(p.fn()[:, 2]) > .5) | (c[:, 0] > 232) | (c[:, 1] > 66))]          # nobody sees the walls of holes this thin
    p += [lathe([(54.4, L.HB - .08), (51.3, L.HB - .08), (51.3, L.DECK + .08), (54.4, L.DECK + .08)][::-1], (x, 0, 0), Z, 22, GROUND) for x in L.BX]
    store.save('head_gasket_l', tob(join(*p)), L.world((0, 0, L.DECK)))


def rail_in(g=0.0):
    """Inside edge of the gasket under a valve cover, with room for its four bolts."""
    return rect(-226 + g, -73.5 + g, 226 - g, 61.5 - g, 8, 2)


def valve_cover():
    hs = [circle(f.seat[:2], 3.4, 10) for f in FL if f.part == 'valve_cover_l']
    s = Sdf()
    s.add(ext(rect(-222, -74, 222, 62, 15), 'z', 318, 392, r=8, draft=2.2, ref=336), k=0)
    s.add(ext(rect(-208, -72, 208, 49, 13), 'z', 370, 405, r=7, draft=4, ref=390), k=5)
    for v in (-34, -14, 26):
        s.add(tube([(-184, v, 403), (62 if v > 0 else 184, v, 403)], 5.2), k=3)
    s.add(cyl((L.CAPX, L.CAPV, 396), (L.CAPX, L.CAPV, 411), 29, 26, r=2), k=5)
    p = pressed(s, [((-300, -200, 200), (300, 200, 334)), ((L.CAPX - 60, L.CAPV - 60, 410), (L.CAPX + 60, L.CAPV + 60, 440))], PAINT, th=1.3, h=1.8, tris=1500)
    p = boolean(p, [lathe([(0, -20), (19, -20), (19, 30), (0, 30)], (L.CAPX, L.CAPV, 410), Z, 26, PAINT)])
    p = shade(p, 40)
    fl = extrude(rect(-236.6, -87, 236.6, 75, 9), 'z', 334, 335.7, .3, holes=[rect(-221, -73, 221, 61, 14)] + hs, mat=PAINT)
    lip = extrude(rect(-236.6, -87, 236.6, 75, 9), 'z', 331.3, 335.2, .3, holes=[rect(-235.3, -85.7, 235.3, 73.8, 8)], mat=PAINT)
    pads = [extrude(rect(-24, -5.5, 24, 5.5, 4, 2), 'z', 335.7, 339, 0, holes=[circle((0, 0), 3.4, 8)], mat=ZINC).move((f.seat[0], f.seat[1], 0)) for f in FL if f.part == 'valve_cover_l']
    neck = lathe([(19, 398), (20.2, 398), (20.2, 409.3), (27.4, 408.9), (27.4, 410.2), (26.8, 410.7), (20.2, 410.7), (20.2, 412.6), (21.6, 414), (19, 414)], (L.CAPX, L.CAPV, 0), Z, 22, ZINC, closed=True)      # its collar lies on the edge of the sheet
    q = join(p, fl, lip, *pads, neck)
    store.save('valve_cover_l', tob(q), L.world((0, 0, 336)))


def caps():
    """Filler cap for the left cover, breather for the right one."""
    c = V(0, 0, 0)
    w = lambda i, r, a: r - (1.8 * np.maximum(0, np.cos(a * 8)) if 4 <= i <= 6 else 0)
    a = [lathe([(0, -8), (17, -8), (18.8, -7), (18.8, 0), (26, 0), (27, 1), (26.6, 12), (23, 15.6), (18.4, 14.2), (0, 13.8)], c, Z, 32, 'steel_chrome', wave=w),
         sweep(np.c_[circle((0, 0), 21, 16), np.full(16, -.3)], 1.4, 4, 'rubber', closed=True), text('OIL', 9, .6, 'steel_black').move((0, -3.4, 13.8))]
    f = next(f for f in L.F if f.id == 'oil_cap')
    store.save('oil_cap', join(*a).turn(*rows(1), f.seat), f.seat)
    b = [lathe([(0, -8), (17, -8), (18.8, -7), (18.8, 0), (25, 0), (25.6, 1), (25.6, 4), (38, 7), (39, 8.4), (39, 30), (38, 32), (30, 34.4), (0, 35)], c, Z, 28, 'steel_chrome')]
    b.append(ring([(39.1, 10), (39.7, 10), (39.7, 28), (39.1, 28)], c, Z, 28, 'filter_paper'))
    b += [lathe([(39.7, z), (40.6, z + .8), (39.7, z + 1.6)], c, Z, 28, 'steel_chrome') for z in (12.4, 18.4, 24.4)]
    f = next(f for f in L.F if f.id == 'breather')
    store.save('breather', join(*b).turn(*rows(-1), f.seat), f.seat)


def valve_cover_gasket():
    hs = [ccw(rail_in())] + [circle(f.seat[:2], 3.3, 6) for f in FL if f.part == 'valve_cover_l']
    store.save('valve_cover_gasket_l', tob(extrude(rect(-235, -85, 235, 73.4, 8, 2), 'z', L.HT + .02, 334 - .02, 0, holes=hs, mat='plastic_brown')), L.world((0, 0, 332)))


# ---- below and in front ----------------------------------------------------------------------------------------------------
def cyl_piece(a, b, r):
    a, b = np.asarray(a, float), np.asarray(b, float)
    return lathe([(0, 0), (r, 0), (r, np.linalg.norm(b - a)), (0, np.linalg.norm(b - a))], a, unit(b - a), 12, PAINT)


def oil_pan():
    s = Sdf()
    s.add(ext(rect(-252, -83, 236, 83, 12), 'z', -112, -40, r=11, draft=-4, ref=-62), k=0)
    s.add(ext(rect(6, -84, 236, 84, 16), 'z', -205, -40, r=14, draft=-3, ref=-62), k=16)
    for y in (-50, -17, 17, 50):
        s.cut(tube([(40, y, -208.4), (196, y, -208.4)], 6.4), k=2.5)
    for y in (-40, 0, 40):
        s.cut(tube([(-226, y, -115), (-40, y, -115)], 6), k=2.5)
    for x in (70, 170):
        for y in (1, -1):
            s.cut(tube([(x, y * 83.5, -84), (x, y * 78, -176)], 5.5), k=2.5)
    f = next(f for f in L.F if f.id == 'drain_plug')
    s.add(cyl(f.seat - f.d * 34, f.seat, 20, 15, r=1.5), k=4)
    p = pressed(s, [((-400, -300, -65.4), (400, 300, 0))], PAINT, th=1.6, h=2.0, tris=1900)
    p = shade(boolean(p, [drill(f.seat, f.d, 7.1, 26, 0, 6, GROUND, tip=False)]), 40)
    o = np.array([(-268, -58), (-256, -68), (-248, -104), (252, -104), (252, 104), (-248, 104), (-256, 68), (-268, 58)], float)
    o = round_poly(o, [6, 6, 8, 5, 5, 8, 6, 6], 3)
    inn = rect(-251, -82, 235, 82, 12)
    bh = [circle(q, 4.4, 10) for q in L.PAN_PTS]
    fl = extrude(o, 'z', -65.6, -63.6, (.4, 0), holes=[inn] + bh, mat=PAINT)
    d = unit(L.DIP1 - L.DIP0)
    dip = lambda: [cyl_piece(L.DIP0 - d * 90, L.DIP0, 4.2)]                         # the dipstick comes past the rim
    fl = boolean(fl, dip())
    lip = extrude(offset_poly(ccw(o), -1.8), 'z', -70.5, -63.6, .4, holes=[o], mat=PAINT)
    ga = extrude(offset_poly(ccw(o), -.5), 'z', -63.6, -62.05, 0, holes=[offset_poly(ccw(inn), 1.5)] + bh, mat='plastic_brown')
    ga = boolean(ga, dip())
    nut = ring([(7.05, -9), (12, -9), (12, -1.6), (7.05, -1.6)], f.seat, f.d, 16, ZINC)
    baf = extrude(rect(20, -70, 224, 70, 8), 'z', -118, -116.6, .3, holes=[circle((78, 8), 43, 26), circle((150, 38), 14, 14), circle((150, -38), 14, 14), circle((200, 0), 14, 14)], mat=ZINC)
    store.save('oil_pan', join(p, fl, lip, ga, nut, baf), (0, 0, L.RAIL))
    dp = [lathe([(0, -14), (5.8, -14), (7, -12.6), (7, -1)], f.seat, f.d, 14, 'steel_thread'), ring([(7.3, -1.6), (12, -1.6), (12, 0), (7.3, 0)], f.seat, f.d, 18, 'copper'), hx(19, 9, 12.4, ZINC).along(f.d, f.seat)]
    store.save('drain_plug', join(*dp), f.seat)


def timing_cover():
    o = hull(*((q, 10) for q in L.COVER_PTS), ((60, -50), 8), ((-60, -50), 8), n=24)
    dome = hull(((0, L.CAMZ), 75), ((0, 0), 46), n=36)
    s = Sdf()
    s.add(ext(dome, 'x', 240, 293.4, r=9, draft=4, ref=256), k=0)
    s.add(cyl((284, 0, 0), (297, 0, 0), 43, 41, r=2), k=4)
    s.cut(rev([(30, 291.8), (34, 297), (34, 310)], (0, 0, L.CAMZ), X), k=2)                       # dished middle, deep enough inside for the bolts of the wheel
    for sy in (1, -1):                                  # room for the pump's legs
        s.cut(tube([(268, sy * 108, 140), (292, sy * 98, 142), (312, sy * 66, 150), (320, sy * 26, 156)], [26.5, 28.5, 28.5, 27.5]), k=4)
    for a in np.radians((60, 120, 180, 240, 300, 0)):
        u = V(0, np.cos(a), np.sin(a))
        s.cut(tube([V(294.8, 0, L.CAMZ) + u * 44, V(294.8, 0, L.CAMZ) + u * 58], 4.4), k=2)
    p = pressed(s, [((200, -200, -200), (254.4, 200, 300))], PAINT, th=1.4, h=1.6, tris=1500, angle=44)
    p = shade(boolean(p, [lathe([(0, 200), (30.4, 200), (30.4, 320), (0, 320)], (0, 0, 0), X, 30, PAINT)]), 44)
    hs = [circle(q, 3.4, 10) for q in L.COVER_PTS]
    fl = extrude(o, 'x', 254.4, 256.4, .4, holes=[offset_poly(ccw(dome), 1.2)] + hs, mat=PAINT)
    ga = extrude(offset_poly(ccw(o), .4), 'x', 252.05, 254.4, 0, holes=[offset_poly(ccw(dome), 2.5)] + hs, mat='gasket_paper')
    lip = shade(ring([(28.1, 290), (29.4, 288.4), (32, 288), (35, 288), (35, 297.6), (32, 298), (31, 292), (29.6, 292.6)], (0, 0, 0), X, 30, 'rubber'), 50)
    store.save('timing_cover', join(p, fl, ga, lip), (254, 0, 90))


def main_caps():
    A = L.MAIN
    def cap(x, a, b, foot=None, extra=(), n='1'):
        o = round_poly([(-75, 0), (-75, -40), (-70, -48), (-44, -48), (-36, -52), (36, -52), (44, -48), (70, -48), (75, -40), (75, 0)], [0, 5, 4, 6, 6, 6, 6, 4, 5, 0], 3)
        p = extrude(np.concatenate([o, arc(33, 0, -180, 21)]), 'x', a, b, 1.2, mat=RAW)
        q = [p]
        if foot:
            q.append(extrude(ccw(np.concatenate([[(-75, -20), (-75, -61.9), (75, -61.9), (75, -20)], arc(40, -30, -150, 12)])), 'x', *foot, .8, mat=RAW, bot=MILL, top=MILL))
        p = boolean(p, clears(f'main_cap_{n}', 'iron_machined', 1.0) + list(extra))
        q[0] = shade(p)
        q.append(extrude(np.concatenate([arc(31.05, 180, 360, 15), arc(33, 360, 180, 15)]), 'x', max(a, x - 11), min(b, x + 11), 0, mat='steel_chrome'))
        q.append(text(n, *((8, .3) if n == '5' else (12, .6)), RAW).turn(Y, X, -Z, (x, 24 if n == '5' else 0, -52.1)))      # the oil pump sits on number 5
        store.save(f'main_cap_{n}', join(*q), (x, 0, 0))
    cap(A[0], 213, 239, foot=(238.9, 251.9), n='1')
    cap(A[1], A[1] - 13, A[1] + 13, n='2')
    k = [SLING(MILL), drill((A[4], L.DIST[1], 0), Z, 6.4, 90, 0, 20, MILL, tip=False, segs=10), slab((A[4] - 14, -44, -60), (A[4] + 14, 14, -50), MILL)] + taps('main_cap_5', {'oil_pump': 14, 'rear_main_seal': 8.2})
    cap(A[4], -251.8, -213, extra=k, n='5')


if __name__ == '__main__':
    store.run({'block': block, 'cylinder_head': head, 'head_gasket': head_gasket, 'valve_cover': valve_cover, 'caps': caps, 'valve_cover_gasket': valve_cover_gasket, 'oil_pan': oil_pan, 'timing_cover': timing_cover,
               'main_caps': main_caps})
