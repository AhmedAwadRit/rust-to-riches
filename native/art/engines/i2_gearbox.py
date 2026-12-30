"""The twin's gearbox with the final drive in it: bell housing, a drum with the two drive flanges, the gear case in front, its nose. The gears are the four's at four fifths of their size."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
import parts_gearbox as G4

own = lambda p: [f for f in L.F if f.part == p]
B, D, XE = L.OUTPUT, V(*L.FINAL), L.XE
X0 = -98.0                                          # where the bell housing meets the block
GEARX, GEARK = -260.0, .8                           # the four's gears: made smaller, then moved


def outline(grow=0.0, n=34):
    return hull(*((c, r + grow) for c, r in L.CASE_C), n=n)


def gearbox():
    s = Sdf()
    # bell, neck, drum, case
    s.add(rev([(119, X0 + 3), (118.5, -135), (112, -158), (92, -184), (73, -204), (60, -232), (54, -300), (40, -302)][::-1], (0, 0, 0), X, r=1.5), k=0)
    s.add(cyl((X0 + 3, 0, 0), (-110.5, 0, 0), 125, r=1.5), k=4)
    s.add(ext(outline(), 'x', -652, -400, r=2), k=10)
    s.add(ext(outline(8), 'x', -652, -634, r=2), k=5)
    s.add(cyl(D + (0, -84, 0), D + (0, 84, 0), 79, 79, r=12), k=14)
    for sg in (1, -1):
        s.add(cyl(D + (0, sg * 60, 0), D + (0, sg * 89, 0), 54, 47, r=3), k=6)
        s.add(cyl(D + (0, sg * 80, 0), D + (0, sg * 95, 0), 37, 35.5, r=1.5), k=4)
    for f in L.F:
        y, z = f.seat[1:]
        if f.part == 'gearbox':
            s.add(cyl(V(X0 + 3, y, z), V(-113, y, z), 14, 12.5, r=1.5), k=6)
            u = unit(V(0, y, z))
            s.add(tube([f.seat + (6, 0, 0), f.seat - u * 22 - (30, 0, 0)], [9, 5]), k=6)
        if f.part == 'gearbox_cover':
            s.add(cyl(V(-652, y, z), V(-614, y, z), 9.5, 7.5, r=1.5), k=5)
        if f.part == 'starter':
            s.add(cyl(V(X0 + 3, y, z), V(-123, y, z), 14, 12, r=2), k=7)
        if f.part == 'engine_mount_3':
            s.add(cyl(f.seat + (0, 0, 52), f.seat + (0, 0, 8), 16, 14), k=8)
        if f.part == 'ignition_coil':
            s.add(cyl(f.seat - (0, 46, 6), f.seat - (0, 2.4, 0), 9, 8), k=6)
    # ribs: rays on the bell that run on along the neck, rays on the drum, rings and a spine on the case
    for a in np.radians((28, 62, 90, 118, 152, 214, 250, 290, 326)):
        u = V(0, np.cos(a), np.sin(a))
        s.add(placed(ext([(-110, 121), (-110, 100), (-196, 60), (-300, 44), (-300, 57), (-236, 63), (-206, 77), (-184, 96), (-160, 117)], 'z', -2.6, 2.6, r=1.6), (0, 0, 0), X, u), k=4)
    for a in np.radians((20, 55, 90, 125, 160, 200, 235, 270, 305, 340)):
        for sg in (1, -1):
            u = V(np.cos(a), 0, np.sin(a))
            s.add(placed(ext([(96, 30), (89, 46), (89, 58), (78, 84), (20, 84), (20, 70), (60, 40)], 'z', -2.5, 2.5, r=1.5), D, V(0, sg, 0), u), k=4)
    for x in (-486, -522, -560, -598):
        s.add(ext(outline(4), 'x', x - 2.4, x + 2.4, r=1.6), k=3.5)
    for y in (20, -20):
        s.add(box((-640, y - 2.4, 40), (-300, y + 2.4, 51.5 if y else 0), 1.6), k=3)
    # release shaft tower, cable bracket, breather, plugs
    s.add(cyl((-160, 42, 60), (-160, 42, 121), 14, 11.5, r=2), k=8)
    s.add(ext(round_poly([(24, 34), (52, 34), (68, 74), (94, 116), (94, 145), (68, 145), (62, 112), (38, 70)], 5, 3), 'x', -243, -235.5, r=1.6), k=6)
    s.add(cyl((-452, 0, 30), (-452, 0, 57), 11, 10), k=5)
    s.add(cyl((-540, -40, -58), (-540, -62, -60), 15, 13), cyl((-440, -38, -94), (-440, -54, -108), 14, 12.5), cyl((-590, 34, 24), (-590, 52, 36), 10, 9), k=6)
    # hollow
    s.cut(rev([(111.5, -70), (111.5, -138), (105, -152), (86, -174), (70, -180)][::-1], (0, 0, 0), X), k=2)
    s.cut(ext(hull(((0, 0), 42.6), (B, 44.4), (L.RODY, 10), n=34), 'x', -670, -462, r=4), k=1)
    s.cut(cyl((-70, *L.STARTER), (-132, *L.STARTER), 27, r=1), k=2)
    s.cut(box((-113.2, -69.5, -160), (-70, 69.5, -50.5), 1), k=1.5)                                # open below, the oil pan reaches in here
    s.cut(ext([(74, 200), (74, 130), (75.8, 125.7), (80, 123.9), (84.2, 125.7), (86, 130), (86, 200)], 'x', -260, -220, r=.6), k=1)
    st = own('starter')
    cuts = [[slab((X0, -300, -200), (0, 300, 200), ALM)], [slab((-760, -300, -200), (XE, 300, 200), ALM)], [slab((-654, -37, -160), (-580, 37, -102), ALM)],
            [extrude(hull(*((c, r) for c, r in zip([st[0].seat[1:], L.STARTER, st[1].seat[1:]], (14.5, 36.5, 14.5)))), 'x', X0 - 3.2, -70, 0, mat=ALM)], [lathe([(0, 0), (18, 0), (18, 90), (0, 90)], (-200, 0, 0), X, 28, 'g_alloy')],
            [slab((L.COIL[0] - 30, L.COIL[1] - 31, 86), (L.COIL[0] + 30, L.COIL[1] - 17, 112), ALM)],
            clears('gearbox', 'g_alloy', .9), taps('gearbox', {'starter': 14, 'gearbox_cover': 10, 'engine_mount_3': 8, 'ignition_coil': 2.4})]
    add = []
    for sg in (1, -1):                                  # drive flanges with their oil seals and the covers behind them
        q, d = D + (0, sg * 95, 0), V(0, sg, 0)
        add.append(ring([(25, -4), (33.5, -4), (33.5, .8), (32, 1.6), (25, 1)], q, d, 32, 'rubber'))
        add.append(shade(lathe([(14, -10), (24.6, -10), (24.6, -3), (26, -1.6), (43.6, -1.6), (45, -.2), (45, 4), (44, 5), (22, 5), (20.6, 1), (9.4, .8), (8.8, 3.6), (7.4, 4.6), (0, 4.8)], q, d, 40, GROUND), 40))
        for a in np.radians(np.arange(6) * 60 + 30):
            add.append(blind(q + V(36.5 * np.cos(a), sg * 5.02, 36.5 * np.sin(a)), d, 3.6, 10))
        for a in np.radians(np.arange(8) * 45 + 22.5):
            add.append(hx(13, 7, 9, ZINC, segs=12).along(d, D + V(63.5 * np.cos(a), sg * 83.8, 63.5 * np.sin(a))))
    # guide tube and release bearing, fork, its shaft with the arm down to it, lever
    M = (80, 0, 0)
    add.append(ring([(13, -262), (30, -262), (30, -257), (18, -254), (16.4, -233), (13, -233)], M, X, 28, ZINC))
    add.append(ring([(17, -254), (27, -254), (29, -251), (29, -250.6), (17, -250.6)], M, X, 32, 'spring_steel'))
    add.append(extrude(np.concatenate([arc(36, -10, 190, 14), arc(29.4, 190, -10, 14)]), 'x', -178, -174, .5, mat=BLACK))
    add.append(lathe([(0, 79), (6, 79), (7, 80), (7, 136), (0, 136)], (-160, 42, 0), Z, 14, GROUND))
    add.append(shade(sweep(spline([(-160, 42, 86), (-169, 42, 82), (-175, 41, 66), (-176.4, 37, 40), (-176, 30.5, 18)], 3), 1, section=rect(-3.4, -5, 3.4, 5, 1.6, 2), mat=BLACK, up=X), 40))
    lv = round_poly([(-170, 32), (-150, 32), (-146, 62), (-148, 92), (-156, 92), (-158, 66)], [9, 9, 4, 2, 2, 4], 3)
    add.append(extrude(lv, 'z', 122, 128, .8, mat=BLACK))
    add.append(extrude(round_poly([(70, 122), (90, 122), (90, 142), (84.6, 142), (84.6, 130), (80, 125.4), (75.4, 130), (75.4, 142), (70, 142)], [2, 2, 1.5, 1.5, 3, 4, 3, 1.5, 1.5], 2), 'x', -156, -148.1, .7, mat=BLACK))
    add.append(Fa.hexhead(13, 7, 9, ZINC, washer_seg=14).move((-160, 42, 128)))
    # breather, plugs, light switch for reverse, speedometer drive
    add.append(join(lathe([(3, -4), (3, 7), (6.6, 8), (6.6, 14), (5.4, 16), (0, 16)], segs=14, mat=ZINC)).move((-452, 0, 56.6)))
    add.append(Fa.hexhead(17, 9, 12, ZINC).along(-Y, (-540, -61.6, -60)))
    add.append(Fa.hexhead(19, 9, 12.5, ZINC).along(unit((0, -16, -14)), (-440, -53.6, -107.7)))
    add.append(join(Fa.hexhead(17, 7, 0, 'brass'), lathe([(7, 7), (7, 18), (5.6, 20), (0, 20)], segs=14, mat='plastic_black'), lathe([(2, 19), (2, 26), (0, 26)], segs=8, mat='brass')).along(unit((0, 18, 12)), (-590, 51.6, 35.7)))
    add.append(lathe([(0, 0), (8, 0), (9, 1), (9, 14), (6, 16), (6, 22), (4.6, 23), (0, 23)], (-352, -34, 41), unit((0, -.3, 1)), 16, 'plastic_black'))
    store.save('gearbox', machine('gearbox', s, ALC, cuts, h=1.9, tris=15000, add=add, rough=2.4), (X0, 0, 0))


def nose():
    s = Sdf()
    s.add(ext(outline(8), 'x', XE - 10.4, -636, r=1.5), k=0)
    s.add(ext(outline(-3), 'x', XE - 24, -640, r=8, draft=2, ref=XE - 24), k=5)
    s.cut(ext(outline(-9), 'x', XE - 18, -630, r=6, draft=2, ref=XE - 18), k=1)
    s.add(cyl((XE - 14, 0, 0), (XE - 29, 0, 0), 21, 19, r=2), cyl((XE - 14, *B), (XE - 29, *B), 22, 20, r=2), k=5)
    s.add(tube([(XE - 24, 0, 0), (XE - 24, *B)], 5), k=4)
    for a, c in ((35, (0, 0)), (90, (0, 0)), (145, (0, 0)), (215, B), (270, B), (320, B)):
        u = V(0, np.cos(np.radians(a)), np.sin(np.radians(a)))
        s.add(tube([V(XE - 24, *c) + u * 16, V(XE - 20, *c) + u * 38], 3), k=3)
    s.add(cyl((XE - 14, 26, -30), (XE - 32, 26, -30), 12, 11, r=1.5), k=4)                          # the shift rod goes in here
    for f in own('gearbox_cover'):
        s.add(cyl(V(-640, *f.seat[1:]), V(XE - 11, *f.seat[1:]), 10, 9.4, r=1.2), k=4)
    s.cut(cyl((-630, 0, 0), (XE - 16, 0, 0), 13, r=1), k=1)
    low = lambda: slab((XE - 60, -37, -160), (-600, 37, -102), ALM)                                 # level with the case, the saddle is below
    cuts = [[slab((XE + .05, -200, -200), (-560, 200, 200), ALM)], [low()], clears('gearbox_cover', 'g_alloy', .9)]
    ga = extrude(outline(8.3), 'x', XE - .4, XE + .4, 0, holes=[outline(-5)], mat='gasket_paper')              # its holes lie on its very edge, nobody sees them
    ga = boolean(ga, [low()])
    q = V(XE - 32, 26, -30)
    add = [ga, ring([(6.2, -2), (10, -2), (10, 2.4), (9, 3), (6.2, 3)], q, -X, 20, 'rubber'), lathe([(6, -30), (6, 14), (5, 15), (0, 15)], q, -X, 16, GROUND), text('4', 15, .8, ALC).turn(-Y, Z, -X, (XE - 22.8, -30, -26))]
    store.save('gearbox_cover', machine('gearbox_cover', s, ALC, cuts, h=1.4, tris=5200, add=add), (XE, 0, 0))


def gears():
    """The four's gear set, smaller, with a shaft from the clutch over the final drive to it."""
    save, got = store.save, {}
    store.save = lambda n, p, o=None, **k: got.update({n: p})
    k = 1 / GEARK
    G4.O2, G4.RAIL = (B[0] * k, B[1] * k), (L.RODY[0] * k, L.RODY[1] * k)
    try:
        G4.synchro_set()
    finally:
        store.save = save
    p = got['synchro_set']
    keep = p.v[p.t][:, :, 0].max(1) < -236              # without the four's clutch end
    p = Piece(p.v[p.t[keep]].reshape(-1, 3) * GEARK + (GEARX, 0, 0), np.arange(keep.sum() * 3).reshape(-1, 3), p.m[keep], None if p.n is None else p.n[keep])
    sh = [lathe([(0, 98.5), (6.7, 98.5), (7.8, 100), (7.8, 109), (10, 110.6), (10, 158), (11.6, 160), (11.6, 440), (10.4, 441), (0, 441)], (0, 0, 0), -X, 22, 'iron_machined'), extrude(gear(10, 9.8, 11.5, .5, .4), 'x', -153, -111, .4, mat=GROUND),
          lathe([(0, 422), (15, 422), (16.4, 423.4), (16.4, 474), (15, 475.4), (0, 475.4)], (0, 0, 0), -X, 22, RAW)]
    store.save('synchro_set', join(p, *[outward(shade(q)) if q.n is None else q for q in sh]), (-560, 0, 0))


def clutch_cable():
    c = V(0, *L.CABLE)
    out = [Fa.shank(8, 34, pitch=1.25).along(X, c + (-134, 0, 0)), lathe([(0, 0), (4, 0)], c + (-133.5, 0, 0), -X, 8, ZINC)]
    out.append(sweep([c + (-166, 0, 0), c + (-200, 0, 0), c + (-232, 0, 0)], 1.4, 6, GROUND))
    out.append(Fa.shank(11.4, 26, pitch=1.25).along(X, c + (-229, 0, 0)))
    out.append(lathe([(1.5, 0), (5.7, 0)], c + (-228.5, 0, 0), -X, 14, ZINC))
    out.append(lathe([(5.7, 243.2), (11, 243.2), (11, 245), (8, 246), (8, 258), (6, 261), (4.4, 261)], c, -X, 16, ZINC))
    out.append(lathe([(4.4, 258), (4.4, 288)], c, -X, 10, 'plastic_black'))
    out.append(lathe([(4.4, 286), (7, 287), (7, 298), (5.4, 300), (0, 300)], c, -X, 14, ZINC))      # the car's own piece of cable plugs in here
    store.save('clutch_cable', join(*[shade(o) if o.n is None else o for o in out]), c + (-243, 0, 0))


def nose_mount():
    x0, x1 = -654, -580
    s = [extrude(rect(x0, -37, x1, 37, 8), 'z', -110, -102.05, 1.2, holes=[circle(f.seat[:2], 5.6, 14) for f in own('engine_mount_3')], mat=PAINT)]
    cheek = np.array([(-37, -109), (-24, -109), (-24, -103), (-30, -99.8), (-33.5, -97.2), (-37, -97.2)], float)
    s += [extrude(ccw(cheek * [sg, 1]), 'x', -629, x1 - 8, .8, mat=PAINT) for sg in (1, -1)]
    store.save('engine_mount_3', join(*[shade(p) for p in s]), (-617, 0, -106))


if __name__ == '__main__':
    store.run({'gearbox': gearbox, 'gearbox_cover': nose, 'synchro_set': gears, 'clutch_cable': clutch_cable, 'engine_mount_3': nose_mount})
