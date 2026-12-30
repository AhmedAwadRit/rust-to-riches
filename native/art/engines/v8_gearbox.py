"""The V8's gearbox: bell housing and case in one, tail housing with the gear lever's turret, the gears between them, clutch cable and mount."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *

XE, XB = L.TAILX, -376.0                            # rear face and front wall of the case
A, B = (0.0, 0.0), L.COUNTER
RAILS = ((18.0, 63.0), (-18.0, 63.0))
CY, CZ = L.CABLE
own = lambda p: [f for f in L.F if f.part == p]


def outline(grow=0.0, n=36):
    return hull(*((c, r + grow) for c, r in L.CASE_C), n=n)


def lid(c, u, n, w, h, holes, th=6.0, r=9, mat=ALC):
    """A plate held by fixed bolts. c: middle of the face it lies on, u: along its width, n: out."""
    v = np.cross(n, u)
    pl = extrude(rect(-w, -h, w, h, r, 3), 'z', .05, th, 1.0, mat=mat).turn(u, v, n, c)
    return [pl] + [hx(13, 6, 8.6, ZINC).along(n, V(*c) + u * a + v * b + n * th) for a, b in holes]


def release(CZ):
    """Fork at the release bearing, its arm out through the window, the bracket for the cable."""
    out = []
    arm = np.concatenate([arc(47, 100, 20, 8), [(90, CZ - 2), (150, CZ + 9), (195, CZ + 11), (195, CZ + 4.7), (178, CZ + 4.7), (178, CZ - 4.7), (195, CZ - 4.7), (195, CZ - 11), (150, CZ - 9), (90, CZ - 24)], arc(47, -20, -100, 8), arc(37, -100, 100, 14)])
    out.append(extrude(ccw(arm), 'x', -350, -343, .8, mat=BLACK))
    out.append(extrude(ccw([(140, CZ - 12), (195, CZ - 11), (195, CZ - 4.7), (178, CZ - 4.7), (178, CZ + 4.7), (195, CZ + 4.7), (195, CZ + 11), (140, CZ + 12)]), 'x', -343.05, -333.2, .8, mat=BLACK))
    out.append(lathe([(0, -372), (7, -372), (7, -354), (9, -352), (0, -350.2)], (0, 84, CZ - 14), X, 12, ZINC))
    out.append(shade(sweep(np.array([(-338, 122, CZ - 9), (-338, 130, CZ - 8), (-338, 138, CZ - 5), (-338, 147, CZ - 1)]), 1, section=rect(-17, -17, 17, 17, 6, 3), mat='rubber', up=X), 40))
    br = ccw([(150, CZ - 17), (200, CZ - 14), (200, CZ - 6.4), (178, CZ - 6.4), (175.6, CZ), (178, CZ + 6.4), (200, CZ + 6.4), (200, CZ + 14), (150, CZ + 17)])
    out.append(extrude(br, 'x', -299.95, -292, .9, mat=ALC))
    return out


def gearbox():
    s = Sdf()
    s.add(rev([(164, -250), (164, -298), (150, -324), (114, -352), (88, -376), (60, -384)][::-1], (0, 0, 0), X, r=2), k=0)
    s.add(cyl((-250, 0, 0), (-267, 0, 0), 172, r=1.5), k=4)
    s.add(ext(outline(), 'x', XE - 4, XB + 14, r=2), k=16)
    s.add(ext(outline(8), 'x', XE - 4, XE + 12, r=2), k=5)
    for f in L.F:
        y, z = f.seat[1:]
        if f.part == 'gearbox':
            s.add(cyl(V(-250, y, z), V(-269, y, z), 15.5, 14, r=1.5), k=6)
            u = unit(V(0, y, z))
            s.add(tube([V(-264, y, z) - u * 12, V(-312, y, z) - u * 44], [10, 5]), k=6)
        if f.part == 'gearbox_cover':
            s.add(cyl(V(XE - 4, y, z), V(XE + 34, y, z), 10, 8.5, r=1.5), k=5)
    sy, sz = L.STARTER
    s.add(cyl((-250, sy, sz), (-292, sy, sz), 37, 35, r=3), k=6)
    for a in np.radians((14, 48, 90, 132, 166, 205, 240, 270, 300, 335)):
        u = V(0, np.cos(a), np.sin(a))
        s.add(placed(ext([(-264, 166), (-264, 140), (-385, 66), (-405, 78), (-372, 98), (-318, 160)], 'z', -3, 3, r=1.8), (0, 0, 0), X, u), k=5)
    for x in (-420, -462, -556, -598):
        s.add(ext(outline(4.4), 'x', x - 2.6, x + 2.6, r=1.7), k=4)
    s.add(ext(rect(-556, -43, -462, 43, 9), 'z', 66, 84, r=2), k=5)                  # top lid
    s.add(ext(rect(-556, -74, -462, -6, 9), 'y', -73, -50, r=2), k=5)               # side lid
    s.add(cyl((-430, 50, -44), (-430, 73, -44), 15, 13.5), cyl((-590, 0, -130), (-590, 0, -152), 16, 14.5), cyl((-590, 50, -30), (-590, 74, -30), 14, 12), k=5)
    # hollow
    s.cut(rev([(157, -240), (157, -296), (143, -320), (108, -346), (76, -366), (40, -370)][::-1], (0, 0, 0), X), k=2)
    s.cut(ext(outline(-6.4), 'x', XE - 20, -396, r=5), k=1)
    q1, q2 = (f.seat[1:] for f in own('starter'))
    s.add(ext(hull((q1, 15.5), ((sy, sz), 39), (q2, 15.5), n=26), 'x', -268, -250, r=1.5), k=3)      # what the starter is bolted to
    s.cut(cyl((-240, 0, 0), (-296, 0, 0), 155, r=1), k=1)                          # the flywheel comes past here
    s.cut(cyl((-240, sy, sz), (-287, sy, sz), 28.6, r=1), k=1)
    s.cut(box((-269, -109, -200), (-240, 109, -50), 2), k=1.5)                      # the oil pan reaches in here
    s.cut(box((-354, 88, CZ - 25), (-322, 180, CZ + 7), 5), k=1.5)                  # window of the release arm
    cuts = [[slab((-252, -300, -300), (-200, 300, 300), ALM)], [slab((XE - 40, -300, -300), (XE, 300, 300), ALM)], [slab((-566, -53, 82), (-452, 53, 100), ALM)], [slab((-566, -100, -84), (-452, -71, 4), ALM)],
            [extrude(hull((q1, 14.5), ((sy, sz), 36.5), (q2, 14.5), n=26), 'x', -255.2, -240, 0, mat=ALM)],
            [lathe([(0, 0), (42.2, 0), (42.2, 24), (24, 24), (24, 40), (0, 40)], (-398, *A), X, 32, 'g_alloy'), lathe([(0, 0), (26.2, 0), (26.2, 18), (0, 18)], (-398, *B), X, 24, 'g_alloy')],
            clears('gearbox', 'g_alloy', .9), taps('gearbox', {'starter': 14, 'gearbox_cover': 12})]
    add = lid((-509, 0, 82), X, Z, 47, 43, [(a, b) for a in (-38, 0, 38) for b in (-34, 34)])
    add.append(text('4-SPEED', 15, .8, ALC).turn(X, Y, Z, (-509, 0, 88)))
    add += lid((-509, -71, -40), X, -Y, 47, 34, [(a, b) for a in (-38, 38) for b in (-25, 25)] + [(0, -25), (0, 25)])
    add += [hx(22, 9, 14, ZINC).along(Y, (-430, 72.6, -44)), hx(22, 10, 15, ZINC).along(-Z, (-590, 0, -151.6))]
    add.append(join(hx(22, 8, 0, 'brass'), lathe([(8, 8), (8, 20), (6.4, 22), (0, 22)], segs=12, mat='plastic_black')).along(Y, (-590, 73.6, -30)))
    add.append(lathe([(3, -3), (3, 7), (6.6, 8), (6.6, 14), (5.4, 16), (0, 16)], (-596, 0, 78), Z, 12, ZINC))
    add.append(lathe([(17.4, 336), (17.4, 378), (44, 378), (44, 371), (26, 367), (21.6, 364), (21.6, 336)], (0, 0, 0), -X, 28, ZINC, closed=True))         # guide of the release bearing
    add.append(lathe([(22, 336.6), (35, 336.6), (38, 340), (38, 351), (36, 353), (22, 353)], (0, 0, 0), -X, 32, 'spring_steel', closed=True))
    add += release(CZ)
    p = machine('gearbox', s, ALC, cuts, h=2.5, tris=9400, add=add, rough=2.4)
    store.save('gearbox', p, (-252, 0, 0))


def tail():
    s = Sdf()
    s.add(ext(outline(8), 'x', XE - 12.6, XE + 4, r=1.5), k=0)
    s.add(ext(outline(-2), 'x', XE - 34, XE, r=6), k=5)
    s.add(tube([(XE - 20, 0, -30), (-690, 0, -10), (-730, 0, 0)], [66, 54, 43]), k=14)
    s.add(cyl((-700, 0, 0), (-829, 0, 0), 41, 38, r=2), k=10)
    s.add(cyl((-812, 0, 0), (-832, 0, 0), 43, r=2), k=4)
    s.add(ext(rect(-714, -38, -628, 38, 12), 'z', 20, 77, r=5), k=10)
    s.add(cyl((-680, 0, 60), (-680, 0, 86), 30, 27, r=1.5), k=6)
    s.add(ext(rect(-728, -56, -672, 56, 8), 'z', -84, -66, r=2), k=5)
    for y in (-44, 0, 44):
        s.add(ext([(-722, -70), (-678, -70), (-664, -20), (-736, -20)], 'y', y - 3.5, y + 3.5, r=1.8), k=6)
    s.add(cyl((-700, 40, -84), (-700, 40, -58), 15, 13), cyl((-700, -40, -84), (-700, -40, -58), 15, 13), k=5)
    for x in (-756, -786):
        s.add(cyl((x - 2.6, 0, 0), (x + 2.6, 0, 0), 45, r=1.6), k=4)
    s.add(cyl((-770, 26, -10), (-770, 58, -16), 14, 12.5), k=6)
    for f in own('gearbox_cover'):
        s.add(cyl(V(XE + 2, *f.seat[1:]), V(XE - 13, *f.seat[1:]), 11, 10.4, r=1.2), k=4)
    # hollow
    s.cut(ext(outline(-9), 'x', XE - 26, XE + 30, r=5), k=1)
    s.cut(tube([(XE - 10, 0, -26), (-690, 0, -4), (-740, 0, 0)], [54, 42, 31]), k=4)
    s.cut(cyl((-700, 0, 0), (-822, 0, 0), 30, r=1), k=2)
    s.cut(cyl((-810, 0, 0), (-840, 0, 0), 26, r=1), k=.5)
    s.cut(ext(rect(-702, -30, -600, 30, 6), 'z', 24, 71.6, r=3), k=2)
    cuts = [[slab((XE - .05, -200, -200), (-560, 200, 200), ALM)], [slab((-740, -70, -110), (-660, 70, -82), ALM)], [slab((-720, -40, 84), (-640, 40, 110), ALM)], clears('gearbox_cover', 'g_alloy', .9), taps('gearbox_cover', {'engine_mount_3': 10})]
    add = [extrude(outline(2), 'x', XE - .4, XE + .4, 0, holes=[outline(-6.3)], mat='gasket_paper')]
    # turret: plate, rubber boot and the stump the car's gear lever screws on to
    add.append(extrude(round_poly([(-680 + 30 * np.cos(a), 30 * np.sin(a)) for a in np.radians((45, 135, 225, 315))], 7, 3), 'z', 84.05, 87.4, .6, mat=ZINC))
    add += [hx(8, 4, 5.4, ZINC).move((-680 + 22 * np.cos(a), 22 * np.sin(a), 87.4)) for a in np.radians((45, 135, 225, 315))]
    add.append(lathe([(16, 87), (16.6, 90), (13, 92), (14, 94.6), (10.6, 96.4), (11, 98.4), (8.4, 99.6)], (-680, 0, 0), Z, 20, 'rubber'))
    add.append(lathe([(8.2, 88), (8.2, 99.5), (7.4, 100.4), (0, 100.4)], (-680, 0, 0), Z, 14, 'steel_bare'))
    # seal and the flange the propeller shaft is bolted to
    add.append(ring([(26.2, 826), (37, 826), (37, 833), (35, 834.4), (26.2, 834)], (0, 0, 0), -X, 32, 'rubber'))
    add.append(lathe([(14.6, 822), (26, 822), (26, 842), (28, 845), (43, 846), (44, 847), (44, 858.8), (43, 860), (30, 860), (29, 856), (17, 855.6), (17, 851), (0, 851)], (0, 0, 0), -X, 36, 'steel_bare', mats=[None] * 7 + [MILL] * 5))
    add.append(join(hx(24, 8, 0, ZINC), lathe([(0, 10.6), (7, 10.6), (8, 9.6), (8, 7)][::-1], segs=12, mat='steel_thread')).along(-X, (-851, 0, 0)).move((8.8, 0, 0)))
    for a in np.radians((45, 135, 225, 315)):
        q = (-860.03, 36 * np.cos(a), 36 * np.sin(a))
        add.append(blind(q, -X, 4.6, 12)); add.append(blind((-845.9, *q[1:]), X, 4.6, 12))
    add.append(lathe([(0, 0), (10, 0), (11, 1), (11, 9), (7.4, 11), (7.4, 22), (6, 23), (0, 23)], (-770, 57.6, -16), unit((0, 32, -6)), 16, 'plastic_black'))   # speedometer drive
    p = machine('gearbox_cover', s, ALC, cuts, h=1.9, tris=4600, add=add)
    store.save('gearbox_cover', p, (XE, 0, 0))


def synchro_set():
    k = 1.25
    out = [lathe([(0, 247), (7, 247), (8.1, 248.4), (8.1, 266), (13.1, 268), (13.1, 377), (17.6, 378), (17.6, 402), (20, 403), (20, 423), (0, 423)], (0, 0, 0), -X, 20, MILL)]
    out.append(extrude(gear(10, 13.0, 15.2, .5, .4), 'x', -324, -286, .5, mat='steel_bare'))
    out.append(lathe([(0, 423), (17, 424), (17, 440), (20.4, 442), (20.4, 598), (18, 600), (18, 625), (17.4, 626), (17.4, 760), (14.2, 762), (14.2, 838), (13.4, 839), (0, 839)], (0, 0, 0), -X, 16, MILL))
    out.append(lathe([(0, 380), (14, 380), (18, 382), (18, 600), (14, 601), (14, 622), (0, 622)], (0, *B), -X, 16, MILL))
    pairs = [(-411, 28, 52, 17, 10, 18), (-470, 37, 43, 16, 13, 15), (-497, 45, 35, 16, 16, 12), (-554, 54, 26, 19, 19, 9), (-584, 49, 22, 15, 16, 7)]
    for i, (x, ra, rb, w, na, nb) in enumerate(pairs):
        th = np.arctan2(B[1], B[0])
        pa = (th / (2 * np.pi) * na) % 1
        pb = (((th + np.pi) / (2 * np.pi) * nb) % 1) + .5 + pa
        tw = .8 if i < 4 else 0
        out.append(cog(na, ra, w, x, A, 0, tw, 20.3 if i else 17.5))
        out.append(cog(nb, rb, w, x, B, pb, -tw * rb / nb * na / ra, 17.8))
    q = (30.5, -57.4)                                 # idler for reverse
    out.append(cog(6, 16, 15, -584, q, .3, 0, 7.9))
    out.append(lathe([(0, -604), (8, -604), (8, -568), (0, -568)], (0, *q), X, 10, MILL))
    for x, half, rail in ((-440.5, 9, 0), (-525.5, 12, 1)):
        c = V(x, *A)
        P = [(20.4, -9.6), (40.5, -9.6), (40.5, -4.2), (35.8, -3.8), (35.8, 3.8), (40.5, 4.2), (40.5, 9.6), (20.4, 9.6)]
        out.append(shade(lathe(P, c, X, 20, 'steel_bare', mats=[RAW] + [None] * 5 + [RAW]), 40))
        for sg in (1, -1):
            out.append(shade(lathe([(35, sg * 10.2), (35, sg * 12.6), (28, sg * 13), (26.6, sg * (half + 8))], c, X, 16, 'brass'), 40))
        ry, rz = RAILS[rail]
        a0 = np.degrees(np.arctan2(rz, ry))
        f = extrude(np.concatenate([arc(45.4, a0 - 88, a0 + 88, 9), arc(36.6, a0 + 88, a0 - 88, 9)]), 'x', -3, 3, 0, mat=ALC)
        u = np.array([np.cos(np.radians(a0)), np.sin(np.radians(a0))]); w2 = np.array([-u[1], u[0]])
        arm = extrude(ccw([u * 42 + w2 * 15, u * 60 + w2 * 6.4, u * 60 - w2 * 6.4, u * 42 - w2 * 15]), 'x', -3.4, 3.4, .7, mat=ALC)
        boss = lathe([(5.4, -12), (7.6, -12), (7.6, 12), (5.4, 12)], (x, ry, rz), X, 12, ALC)
        out += [f.move(c), arm.move(c), shade(boss)]
        x0 = x + 22
        out.append(lathe([(0, x0), (5.5, x0 - 1), (5.5, -688), (0, -689)][::-1], (0, ry, rz), X, 10, MILL))
        out.append(extrude(rect(-7, -7, 7, 7, 2), 'x', -686, -672, .8, holes=[], mat='steel_bare').move((0, ry * .8, rz)))
    for c, x, r, ri, w in ((A, -389, 42, 17.6, 9), (B, -389, 26, 14, 8), (A, -612, 40, 18, 9), (B, -612, 30, 14, 9)):
        d = r - ri
        pr = [(ri, w), (ri + d * .3, w), (ri + d * .36, w - 1.4), (ri + d * .64, w - 1.4), (ri + d * .7, w), (r, w), (r, -w), (ri, -w)][::-1]
        out.append(shade(lathe(pr, V(x, *c), X if x > -500 else -X, 16, 'steel_chrome', mats=[None] * 4 + ['steel_black'] + [None] * 2)))
    store.save('synchro_set', join(*[outward(shade(o)) if o.n is None else o for o in out]), (-500, 0, 0))


def clutch_cable():
    c = V(0, CY, CZ)
    out = [Fa.shank(8, 44, pitch=1.25).along(-X, c + (-362, 0, 0)), lathe([(0, 0), (4, 0)], c + (-362.4, 0, 0), -X, 8, ZINC)]
    out.append(sweep([c + (-319, 0, 0), c + (-306, 0, 0), c + (-296, 0, 0)], 1.4, 6, 'steel_bare'))
    out.append(Fa.shank(11.4, 24, pitch=1.25).along(-X, c + (-312, 0, 0)))
    out.append(lathe([(1.5, 0), (5.7, 0)], c + (-312.4, 0, 0), -X, 12, ZINC))
    out.append(lathe([(5.7, -291.9), (10.6, -291.9), (10.6, -290), (8, -289), (8, -279), (6, -276), (4.4, -276)], c, X, 14, ZINC))
    pts = spline([c + (-279, 0, 0), c + (-272, 2, 1), V(-263, CY + 14, CZ + 8), V(-263, CY + 32, CZ + 26), V(-276, 225, 82), V(-300, 231, 112), V(-326, 232, 136)], 5)
    out.append(shade(sweep(pts, 4.3, 8, 'plastic_black'), 60))
    e, d = pts[-1], unit(pts[-1] - pts[-2])
    out.append(lathe([(4.3, -10), (7, -9), (7, 6), (5, 8), (1.4, 8), (1.4, 24), (4, 24), (4, 30), (0, 30)], e, d, 12, ZINC, mats=[None] * 5 + ['steel_bare'] * 3))
    store.save('clutch_cable', join(*[shade(o) if o.n is None else o for o in out]), c + (-300, 0, 0))


def gearbox_mount():
    c = (-700, 0)
    pl = extrude(rect(-726, -54, -674, 54, 9, 3), 'z', -91.95, -82.05, 1.4, holes=[circle(f.seat[:2], 5.5, 12) for f in own('engine_mount_3')], mat=PAINT)
    rb = extrude(rect(-735, -23, -665, 23, 7, 3), 'z', -118, -91.9, 2, mat='rubber')
    rb2 = [extrude(rect(-737, -25, -663, 25, 8, 3), 'z', z - 2.4, z + 2.4, 1.6, mat='rubber', steps=1) for z in (-98, -106, -114)]
    bt = extrude(rect(-740, -26, -660, 26, 7, 3), 'z', -124, -118, .8, mat=ZINC)
    st = Fa.shank(12, 26, pitch=1.75).move((-700, 0, -123.6))
    store.save('engine_mount_3', join(shade(pl), rb, *rb2, bt, st), (-700, 0, -92))


if __name__ == '__main__':
    store.run({'gearbox': gearbox, 'gearbox_cover': tail, 'synchro_set': synchro_set, 'clutch_cable': clutch_cable, 'engine_mount_3': gearbox_mount})
