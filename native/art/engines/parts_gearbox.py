"""Gearbox with bell housing and differential, its end cover, the gear cluster inside, the clutch cable and the two mounts on it."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
from parts_rotating import arc, gear, coil
from parts_outside import fst, nipple, screw, outward
import fasteners as Fa

ALC, ALM = 'alloy_cast', 'alloy_machined'
XE = -456.0                       # end of the case, the cover sits here
O2 = L.OUTPUT
DY, DZ = L.DIFF
RAIL = (-4.0, -57.0)             # shift rail (y, z)


def outline(grow=0.0, n=30):
    return hull(*((c, r + grow) for c, r in L.CASE_C), n=n)


def gearbox():
    s = Sdf()
    s.add(ext(outline(), 'x', -462, -250, r=2, draft=-.35, ref=-300), k=0)
    s.add(ext(outline(9), 'x', -462, -444, r=2), k=5)
    s.add(rev([(119, -175), (118.5, -215), (112, -238), (92, -262), (74, -276), (40, -280)][::-1], (0, 0, 0), X, r=1.5), k=8)
    s.add(cyl((-175, 0, 0), (-190.5, 0, 0), 125, r=1.5), k=4)
    for f in L.F:
        if f.part == 'gearbox':
            s.add(cyl(V(-175, *f.seat[1:]), V(-193, *f.seat[1:]), 14, 12.5, r=1.5), k=6)
            u = unit(V(0, *f.seat[1:]))
            s.add(tube([f.seat + (6, 0, 0), f.seat - u * 22 - (30, 0, 0)], [9, 5]), k=6)
        if f.part == 'gearbox_cover':
            s.add(cyl(V(-462, *f.seat[1:]), V(-424, *f.seat[1:]), 9.5, 8, r=1.5), k=5)
        if f.part == 'starter':
            s.add(cyl(V(-175, *f.seat[1:]), V(-203, *f.seat[1:]), 14, 12, r=2), k=7)
        if f.part == 'engine_mount_2':
            s.add(cyl(f.seat - (0, 0, 40), f.seat - (0, 0, 5), 14, 12), k=7)
        if f.part == 'engine_mount_3':
            s.add(cyl(f.seat + (0, 0, 50), f.seat + (0, 0, 5), 15, 12), k=8)
    # ribs: rays on the bell, rings and a spine on the case
    for a in np.radians((25, 62, 90, 118, 152, 250, 285, 320, 350)):
        u, w = V(0, np.cos(a), np.sin(a)), V(0, -np.sin(a), np.cos(a))
        s.add(placed(ext([(-190, 121), (-190, 100), (-300, 50), (-320, 61), (-275, 84), (-240, 118)], 'z', -2.6, 2.6, r=1.6), (0, 0, 0), X, u), k=4)
    for x in (-300, -330, -372, -412):
        s.add(ext(outline(4.2), 'x', x - 2.4, x + 2.4, r=1.6), k=3.5)
    # differential: a drum behind and below, with its side flanges
    dc = V(0, DY, DZ)
    s.add(rev([(44, -306), (70, -298), (80, -284), (81, -240), (78, -214), (56, -200), (36, -197)], dc, X, r=2), k=12)
    s.add(cyl(dc + (-194, 0, 0), dc + (-215, 0, 0), 33, 38, r=2), cyl(dc + (-296, 0, 0), dc + (-316, 0, 0), 40, 33, r=2), k=6)
    for a in np.radians((100, 150, 200, 250)):
        u = V(0, np.cos(a), np.sin(a))
        s.add(placed(ext([(-206, 30), (-206, 60), (-225, 85), (-280, 87), (-300, 66), (-308, 30)], 'z', -2.5, 2.5, r=1.5), dc, X, u), k=4)
    # selector turret, release shaft tower, cable bracket, breather, plugs
    s.add(cyl((-300, 22, 30), (-300, 22, 92), 21, 18, r=2), k=6)
    s.add(cyl((-240, 42, 60), (-240, 42, 121), 14, 11.5, r=2), k=8)
    s.add(ext(round_poly([(28, 20), (58, 20), (70, 70), (92, 118), (92, 146), (66, 146), (62, 110), (40, 66)], 5, 3), 'x', -323, -315.5, r=1.6), k=6)
    s.add(cyl((-430, 40, 20), (-430, 66, 40), 11, 10), k=6)
    s.add(cyl((-360, -96, -60), (-360, -122, -62), 15, 13.5), cyl((-405, 20, 40), (-405, 46, 58), 10, 9), k=6)
    # inside
    s.cut(rev([(111.5, -150), (111.5, -218), (105, -232), (86, -254), (70, -260)][::-1], (0, 0, 0), X), k=2)
    s.cut(ext(hull(((0, 0), 53.5), (O2, 55.5), n=30), 'x', -480, -273, r=4), k=1)
    s.cut(cyl((-150, L.STARTER[0], L.STARTER[1]), (-212, L.STARTER[0], L.STARTER[1]), 27, r=1), k=2)
    s.cut(cyl(dc + (-250, 0, 0), dc + (-200, 0, 0), 24, r=1), k=1)
    s.cut(box((-193.2, -69.5, -160), (-150, 69.5, -50.5), 1), k=1.5)      # open below, the oil pan reaches in here
    s.cut(ext([(72.2, 200), (72.2, 134), (78, 126), (83.8, 134), (83.8, 200)], 'x', -340, -300, r=.6), k=1)
    cuts = [[slab((-178, -300, -200), (-100, 200, 200), ALM)], [slab((-500, -300, -200), (XE, 200, 200), ALM)], [slab((-428, -48, 64.9), (-312, 8, 100), ALM)], [slab((-440, -140, -160), (-310, -60, -97), ALM)],
            [extrude(hull(*((c, r) for c, r in zip([f.seat[1:] for f in L.F if f.part == 'starter'][:1] + [L.STARTER] + [f.seat[1:] for f in L.F if f.part == 'starter'][1:], (14.5, 36.5, 14.5)))), 'x', -181.2, -150, 0, mat=ALM)], [lathe([(0, 0), (18, 0), (18, 90), (0, 90)], (-280, 0, 0), X, 24, 'g_alloy')],
            [lathe([(0, 0), (26, 0), (26, 9), (0, 9)], (-279, *O2), X, 24, 'g_alloy')],
            clears('gearbox', 'g_alloy', .9), taps('gearbox', {'starter': 14, 'gearbox_cover': 10, 'engine_mount_2': 9, 'engine_mount_3': 9})]
    add = []
    # drive flanges with oil seals, one each side of the differential
    for sg, xf in ((1, -194), (-1, -316)):
        q = dc + (xf, 0, 0)
        add.append(lathe([(25, -4), (32.5, -4), (32.5, .8), (31, 1.6), (25, 1)], q, (sg, 0, 0), 26, 'rubber', closed=True))
        fl = [(14, -8), (24.6, -8), (24.6, 4), (37, 6), (38, 7), (38, 14), (37, 15), (17, 15), (16, 9), (0, 9)]
        if sg > 0:
            fl = [(14, -8), (24.6, -8), (24.6, 2), (33, 3.4), (34, 4.2), (34, 9.4), (33, 10.2), (17, 10.2), (16, 4), (0, 4)]
        add.append(lathe(fl, q, (sg, 0, 0), 28, 'steel_bare'))
        h = fl[5][1] + .85
        for a in np.radians(np.arange(6) * 60):
            r = fl[5][0] - 7.5
            add.append(lathe([(3.6, .02), (0, .02)], q + (sg * h, r * np.cos(a), r * np.sin(a)), (sg, 0, 0), 8, 'steel_black'))
    for a in np.radians(np.arange(8) * 45 + 10):      # fixed ring bolts of the differential cover
        q = dc + (-299, 58 * np.cos(a), 58 * np.sin(a))
        if q[1] < -98 or q[2] < -92:
            add.append(Fa.hexhead(13, 8, 9, 'steel_zinc', washer_seg=12).along(-X, q - (1.5, 0, 0)))
    # guide tube for the release bearing, bearing itself, fork
    add.append(lathe([(13, -262), (30, -262), (30, -257), (18, -254), (16.4, -233), (13, -233)], (0, 0, 0), X, 24, 'steel_zinc', closed=True))
    add.append(lathe([(17, -254), (27, -254), (29, -251), (29, -250.6), (17, -250.6)], (0, 0, 0), X, 28, 'spring_steel', closed=True))
    fk = extrude(np.concatenate([arc(36, -10, 190, 12), arc(29.4, 190, -10, 12)]), 'x', -258, -254, .5, mat='steel_black')
    add.append(fk)
    add.append(lathe([(0, 20), (7, 20), (7, 136), (0, 136)], (-240, 42, 0), Z, 12, 'steel_bare'))
    # release lever with an open fork for the cable
    lv = round_poly([(-250, 32), (-230, 32), (-226, 62), (-228, 90), (-236, 90), (-238, 66)], [9, 9, 4, 2, 2, 4], 3)
    add.append(extrude(lv, 'z', 124, 130, .8, mat='steel_black'))
    add.append(extrude(round_poly([(68, 124), (88, 124), (88, 144), (82.6, 144), (82.6, 132), (78, 127.4), (73.4, 132), (73.4, 144), (68, 144)], [2, 2, 1.5, 1.5, 3, 4, 3, 1.5, 1.5], 2), 'x', -236, -228.1, .7, mat='steel_black'))
    add.append(Fa.hexhead(13, 7, 9, 'steel_zinc', washer_seg=12).move((-240, 42, 130)))
    # gear lever shaft with rubber boot, breather, plugs, reversing light switch
    add.append(lathe([(18.4, 90), (18.4, 95), (15, 97), (16, 100), (12.5, 102), (13.5, 105), (10, 107), (7, 109), (6, 109)], (-300, 22, 0), Z, 20, 'rubber'))
    add.append(lathe([(6, 88), (6, 124), (5, 125), (0, 125)], (-300, 22, 0), Z, 12, 'steel_bare'))
    add.append(extrude(hull(((0, 0), 9), ((38, 0), 7), n=16), 'z', 114, 120, .8, holes=[circle((38, 0), 3.6, 10)], mat='steel_black').rot(Z, 160).move((-300, 22, 0)))
    add.append(Fa.hexhead(17, 9, 11, 'steel_zinc').along(unit((0, 26, 20)), (-430, 65.5, 39.6)))
    add.append(Fa.hexhead(19, 9, 12.5, 'steel_zinc').along(-Y, (-360, -121.5, -62)))
    dsw = unit((0, 26, 18))
    add.append(join(Fa.hexhead(17, 7, 0, 'brass'), lathe([(7, 7), (7, 18), (5.6, 20), (0, 20)], segs=12, mat='plastic_black'), lathe([(2, 19), (2, 26), (0, 26)], segs=8, mat='brass')).along(dsw, (-405, 45.6, 57.7)))
    add.append(join(lathe([(3, -4), (3, 7), (6.6, 8), (6.6, 14), (5.4, 16), (0, 16)], segs=12, mat='steel_zinc')).move((-425, -45, 63)))
    add.append(lathe([(0, 0), (8, 0), (9, 1), (9, 14), (6, 16), (6, 22), (4.6, 23), (0, 23)], dc + (-262, -20, 74), unit((0, -.3, 1)), 14, 'plastic_black'))    # speedometer drive
    p = machine('gearbox', s, ALC, cuts, h=2.0, tris=9800, add=add, rough=2.4)
    store.save('gearbox', p, (-178, 0, 0))


def gearbox_cover():
    s = Sdf()
    s.add(ext(outline(9), 'x', -466.4, -450, r=1.5), k=0)
    s.add(ext(outline(-3), 'x', -506, -455, r=9, draft=3, ref=-506), k=5)
    s.cut(ext(outline(-9), 'x', -500, -440, r=7, draft=3, ref=-500), k=1)
    s.add(cyl((-490, 0, 0), (-511, 0, 0), 23, 21, r=2), cyl((-490, *O2), (-511, *O2), 25, 23, r=2), k=5)
    s.add(tube([(-506, 0, 0), (-506, *O2)], 5), k=4)
    for a in (40, 95, 150):
        u = V(0, np.cos(np.radians(a)), np.sin(np.radians(a)))
        s.add(tube([V(-506, 0, 0) + u * 16, V(-502, 0, 0) + u * 48], 3), k=3)
    for a in (200, 250, 300):
        u = V(0, np.cos(np.radians(a)), np.sin(np.radians(a)))
        s.add(tube([V(-506, *O2) + u * 18, V(-502, *O2) + u * 50], 3), k=3)
    for f in L.F:
        if f.part == 'gearbox_cover':
            s.add(cyl(V(-450, *f.seat[1:]), V(-467, *f.seat[1:]), 10, 9.4, r=1.2), k=4)
    s.cut(cyl((-440, 0, 0), (-497, 0, 0), 15, r=1), k=1)
    cuts = [[slab((XE - .05, -200, -200), (-400, 100, 100), ALM)], clears('gearbox_cover', 'g_alloy', .9)]
    hs = [circle(f.seat[1:], 4.6, 8) for f in L.F if f.part == 'gearbox_cover']
    ga = extrude(outline(9.3), 'x', XE - .4, XE + .4, 0, holes=[outline(-6)] + hs, mat='gasket_paper')
    add = [text('4 + 1', 13, .8, ALC).turn(-Y, Z, -X, (-507.0 + 1.2, -34, 18)), ga]
    p = machine('gearbox_cover', s, ALC, cuts, h=1.6, tris=2600, add=add)
    store.save('gearbox_cover', p, (XE, 0, 0))


def helical(n, r, w, x, c, ph=0.0, mat='steel_bare', twist=.16, bore=9):
    """Gear with slanted teeth: outline at both faces, turned against each other."""
    o0, o1 = gear(n, r - 2.6, r + 2.2, .74, .30, (0, 0), ph), gear(n, r - 2.6, r + 2.2, .74, .30, (0, 0), ph)
    a = twist * 14 / r
    R = np.array([[np.cos(a), np.sin(a)], [-np.sin(a), np.cos(a)]])
    o1 = o1 @ R
    m = len(o0)
    b = circle((0, 0), max(bore, (r - 2.6) * .62), max(12, n // 2))
    k = len(b)
    V_ = [(x - w / 2, *p) for p in o0] + [(x + w / 2, *p) for p in o1] + [(x - w / 2, *p) for p in b] + [(x + w / 2, *p) for p in b]
    F = [[i, (i + 1) % m, m + (i + 1) % m, m + i] for i in range(m)]
    caps = G.fill([o0, b[::-1]])
    idx = np.r_[np.arange(m), 2 * m + np.arange(k)[::-1]]
    F += [list(idx[t][::-1]) for t in caps]
    caps = G.fill([o1, b[::-1]])
    idx = np.r_[m + np.arange(m), 2 * m + k + np.arange(k)[::-1]]
    F += [list(idx[t]) for t in caps]
    body = shade(polys(np.array(V_), F, mat), 30)
    rb = max(bore, (r - 2.6) * .62)
    web = lathe([(rb + .1, x - w / 2 + 2.4), (rb + .1, x + w / 2 - 2.4), (bore, x + w / 2 - 1), (bore, x - w / 2 + 1)], (0, 0, 0), X, max(12, n // 2), 'iron_raw', closed=True)
    return join(body, web).move((0, *c))


def synchro_set():
    A, B = (0.0, 0.0), O2
    out = []
    # input shaft: pilot, splines for the clutch disc, then the gears it carries
    out.append(lathe([(0, 178.5), (7.5, 178.5), (8.6, 180), (8.6, 189), (10, 190), (10, 234), (12.6, 236), (12.6, 270), (15, 271), (15, 283), (13, 284), (13, 446), (11, 447), (11, 462), (10, 463), (0, 463)], (0, 0, 0), -X, 20, 'steel_bare'))
    out.append(extrude(gear(10, 9.8, 11.5, .5, .4), 'x', -233, -191, .4, mat='steel_bare'))
    out.append(lathe([(0, 274), (13, 274), (16, 275), (16, 446), (12, 447), (12, 462), (0, 462)], (0, *B), -X, 20, 'steel_bare'))
    pairs = [(-292, 17, 51, 13, 12, 32), (-334, 25, 43, 13, 16, 27), (-360, 31, 37, 13, 20, 24), (-408, 36, 32, 13, 23, 20), (-436, 40, 28, 12, 25, 18)]
    for x, ra, rb, w, na, nb in pairs:
        out.append(helical(na, ra, w, x, A, 0, twist=.5, bore=12.8))
        th = np.arctan2(B[1], B[0])
        # mesh: a tooth of A points at B when A's phase says so, B gets a gap there
        pa = (th / (2 * np.pi) * na) % 1
        pb = (((th + np.pi) / (2 * np.pi) * nb) % 1) + .5 + pa * 1.0
        out.append(helical(nb, rb, w, x, B, pb, twist=-.5, bore=15.8))
    # synchronizers: hub, sliding sleeve with a fork groove, brass baulk rings with teeth
    for x, half in ((-313, 9), (-384, 12)):
        c = V(x, *B)
        out.append(lathe([(24, -8), (31.4, -8), (32.4, -7), (32.4, -3.4), (28.6, -3), (28.6, 3), (32.4, 3.4), (32.4, 7), (31.4, 8), (24, 8)], c, X, 30, 'steel_bare', closed=True))
        out.append(lathe([(16, -7), (24.2, -7), (24.2, 7), (16, 7)], c, X, 24, 'iron_raw', closed=True))
        for sg in (1, -1):
            o = gear(24, 25.2, 28.6, .6, .35)
            out.append(extrude(o, 'x', min(sg * 8.4, sg * 11), max(sg * 8.4, sg * 11), 0, holes=[circle((0, 0), 20, 18)], mat='brass').move(c))
            out.append(lathe([(20, sg * 11), (22.6, sg * 11), (21.4, sg * (half + 5.4)), (19, sg * (half + 5.4))], c, X, 24, 'brass', closed=True))
        a0 = np.degrees(np.arctan2(RAIL[1] - B[1], RAIL[0] - B[0]))
        f = extrude(np.concatenate([arc(36.5, a0 - 88, a0 + 88, 12), arc(29.2, a0 + 88, a0 - 88, 12)]), 'x', -2.4, 2.4, .5, mat=ALC)
        u = np.array([np.cos(np.radians(a0)), np.sin(np.radians(a0))]); w2 = np.array([-u[1], u[0]])
        arm = extrude(ccw([u * 34 + w2 * 13, u * 51 + w2 * 7, u * 51 - w2 * 7, u * 34 - w2 * 13]), 'x', -3, 3, .6, mat=ALC)
        boss = lathe([(5, -10), (8, -10), (8, 10), (5, 10)], c + (0, RAIL[0] - B[0], RAIL[1] - B[1]), X, 14, ALC, closed=True)
        out += [f.move(c), arm.move(c), boss]
    out.append(lathe([(0, 301), (5, 302), (5, 446), (0, 447)], (0, *RAIL), -X, 12, 'steel_bare'))
    # bearings at both ends
    for c, xs, ro in ((A, (-277, -451), (17.6, 26)), (B, (-276, -451), (25.6, 27))):
        for x, r in zip(xs, ro):
            ri = 15 if c == A else 16
            if x < -300: ri = 11.6
            out.append(lathe([(ri, -5), (ri + (r - ri) * .3, -5), (ri + (r - ri) * .34, -3.4), (ri + (r - ri) * .66, -3.4), (ri + (r - ri) * .7, -5), (r, -5), (r, 5), (ri + (r - ri) * .7, 5), (ri + (r - ri) * .66, 3.4), (ri + (r - ri) * .34, 3.4), (ri + (r - ri) * .3, 5), (ri, 5)], V(x, *c), X, 26, 'steel_chrome', closed=True))
            if r > 25 and x < -300:
                for a in np.arange(9) * 2 * np.pi / 9:
                    rm = (ri + r) / 2
                    out.append(sphere_(V(x, c[0] + rm * np.cos(a), c[1] + rm * np.sin(a)), 4.3))
    store.save('synchro_set', join(*[outward(shade(o)) if o.n is None else o for o in out]), (-366, 0, 0))


def sphere_(c, r):
    a = np.radians(np.linspace(-90, 90, 6))
    return shade(lathe([(max(0, r * np.cos(t)) if abs(np.cos(t)) > 1e-6 else 0, r * np.sin(t)) for t in a], c, X, 8, 'steel_chrome'), 80)


def clutch_cable():
    c = V(0, 78, 132)
    out = [Fa.shank(8, 34, pitch=1.25).along(X, c + (-212, 0, 0)), lathe([(0, 0), (4, 0)], c + (-211.5, 0, 0), -X, 8, 'steel_zinc')]
    out.append(sweep([c + (-244, 0, 0), c + (-280, 0, 0), c + (-312, 0, 0)], 1.4, 6, 'steel_bare'))
    out.append(Fa.shank(11.4, 26, pitch=1.25).along(X, c + (-309, 0, 0)))
    out.append(lathe([(1.5, 0), (5.7, 0)], c + (-308.5, 0, 0), -X, 12, 'steel_zinc'))
    out.append(lathe([(5.7, 323.2), (11, 323.2), (11, 325), (8, 326), (8, 338), (6, 341), (4.4, 341)], c, -X, 14, 'steel_zinc'))
    pts = spline([c + (-338, 0, 0), c + (-352, 0, 1), c + (-378, -6, 14), V(-398, 44, 184), V(-392, -30, 246), V(-372, -104, 286), V(-360, -158, 300)], 5)
    out.append(shade(sweep(pts, 4.3, 8, 'plastic_black'), 60))
    e, d = pts[-1], unit(pts[-1] - pts[-2])
    out.append(lathe([(4.3, -10), (7, -9), (7, 6), (5, 8), (1.4, 8), (1.4, 30), (4, 30), (4, 36), (0, 36)], e, d, 12, 'steel_zinc', mats=[None] * 5 + ['steel_bare'] * 3))
    store.save('clutch_cable', join(*[shade(o) if o.n is None else o for o in out]), c + (-323, 0, 0))


def engine_mount_2():
    t = V(-370, -20, 0)
    pl = extrude(rect(-405 - 17, -20 - 24, -335 + 17, -20 + 24, 9), 'z', 65, 74, 1.4, holes=[circle(f.seat[:2], 5.5, 12) for f in L.F if f.part == 'engine_mount_2'], mat='steel_painted')
    ribs = [extrude(ccw([(-42, 73), (2, 73), (2, 78), (-6, 86), (-34, 86), (-42, 78)]), 'x', x - 2, x + 2, .5, mat='steel_painted') for x in (-392 + 4, -352)]
    rb = lathe([(17, 74), (20, 76), (17.4, 81), (20.6, 86), (18, 91), (20.6, 96), (19, 99), (0, 99)], t, Z, 26, 'rubber')
    top = lathe([(0, 98.6), (21, 98.6), (22, 99.6), (22, 103), (21, 104), (0, 104)], t, Z, 26, 'steel_zinc')
    st = Fa.shank(10, 28, pitch=1.5).turn(X, -Y, -Z, t + (0, 0, 103))
    store.save('engine_mount_2', join(shade(pl), *ribs, rb, top, st), t + (0, 0, 74))


def engine_mount_3():
    x = -370.0
    pl = extrude(rect(-345 + 16, -92 - 17, -395 - 16, -92 + 17, 8), 'z', -106, -97, 1.4, holes=[circle(f.seat[:2], 5.5, 12) for f in L.F if f.part == 'engine_mount_3'], mat='steel_painted')
    ey = [extrude(round_poly([(-108, -98), (-76, -98), (-96, -140), (-140, -146), (-146, -118)], [0, 0, 10, 15, 10], 3), 'x', x + s * 15 - 2.5, x + s * 15 + 2.5, .7, mat='steel_painted') for s in (1, -1)]
    p1, p2 = V(x, -128, -128), V(x, -226, -112)
    s = Sdf()
    s.add(cyl(p1 - (11, 0, 0), p1 + (11, 0, 0), 15, r=1.5), cyl(p2 - (16, 0, 0), p2 + (16, 0, 0), 24, r=1.5), k=0)
    s.add(placed(ext([(0, -9), (0, 9), (100, 13), (100, -13)], 'z', -6, 6, r=1.6), p1, unit(p2 - p1), z=X), k=6)
    s.cut(placed(ext([(20, -3), (20, 3), (70, 6), (70, -6)], 'z', 2.4, 20, r=1.2), p1, unit(p2 - p1), z=X), k=1)
    s.cut(placed(ext([(20, -3), (20, 3), (70, 6), (70, -6)], 'z', -20, -2.4, r=1.2), p1, unit(p2 - p1), z=X), k=1)
    b = machine('engine_mount_3', s, 'iron_raw', [[lathe([(0, -40), (19, -40), (19, 40), (0, 40)], p2, X, 24, 'g_iron'), lathe([(0, -40), (10, -40), (10, 40), (0, 40)], p1, X, 20, 'g_iron')]], h=1.3, tris=800)
    rb = lathe([(8, -17), (12, -15), (19, -15), (19, 15), (12, 15), (8, 17)], p2, X, 24, 'rubber', closed=True)
    sl = lathe([(5.2, -20), (8, -20), (8, 20), (5.2, 20)], p2, X, 16, 'steel_zinc', closed=True)
    r2 = lathe([(5, -12.4), (10, -12.4), (10, 12.4), (5, 12.4)], p1, X, 18, 'rubber', closed=True)
    bt = join(Fa.hexhead(17, 10, 11, 'steel_zinc').along(X, p1 + (17.6, 0, 0)), lathe([(5, -30), (5, 18)], p1, X, 12, 'steel_zinc'), Fa.nut(10, 17, 9, 1.5).along(-X, p1 - (17.6, 0, 0)), lathe([(0, 0), (5, 0)], p1 - (30, 0, 0), -X, 12, 'steel_thread'))
    store.save('engine_mount_3', join(shade(pl), *ey, b, rb, sl, r2, bt), (x, -92, -106))


if __name__ == '__main__':
    store.run({'gearbox': gearbox, 'gearbox_cover': gearbox_cover, 'synchro_set': synchro_set, 'clutch_cable': clutch_cable, 'engine_mount_2': engine_mount_2, 'engine_mount_3': engine_mount_3})
