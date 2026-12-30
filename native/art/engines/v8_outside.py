"""What hangs on the V8: intake, carburetor, air cleaner, ignition, belt side, cooling, exhaust, starter, oil pump, mounts."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import copy
from kit import *
from v8_core import tob, rows, org, inb, FL, PORTS, plug_line, IN_PAD, EX_PAD

CC = V(*L.CARB, 0)
fst = lambda i: next(f for f in L.F if f.id == i)
own = lambda p: [f for f in L.F if f.part == p]
MILL = 'iron_machined'


# ---- breathing ---------------------------------------------------------------------------------------------------------------------
def intake_manifold():
    cx, cy = L.CARB
    s = Sdf()
    s.add(ext(rect(-246, -96, 246, 96, 8), 'z', 221, 237, r=4), k=0)
    for x in (244, -244):
        s.add(box((x - 7.5, -86, 214), (x + 7.5, 86, 232), 2.5), k=5)
    for sd in (1, -1):
        for o in IN_PAD:
            s.add(inb(ext(offset_poly(ccw(o), 1), 'y', -101, -84, r=2), sd), k=5)
        for i, xp in enumerate(L.PORTI):
            a, b = L.world((xp, -80, 279), sd), L.world((xp, -112, 281), sd)
            tx, ty = ((84, 34), (58, 46), (-26, 46), (-44, 34))[i]
            x2 = cx + sd * (tx - 20)
            s.add(tube(spline([a, b, (a[0] * .62 + x2 * .38, sd * 84, 279), (x2, sd * ty, 270), (x2 * .6 + cx * .4, sd * 14, 266)], 4), 19.5), k=8)
    for f in own('intake_manifold'):
        s.add(cyl(f.seat - (0, 0, 34), f.seat, 15.5, 13.5, r=1.5), k=6)
    s.add(ext(rect(cx - 74, -62, cx + 74, 62, 24), 'z', 236, 296, r=12), k=9)
    s.add(ext(rect(cx - 82, -75, cx + 82, 75, 11), 'z', 288, L.PAD + 2, r=1.8), k=7)
    for sx in (1, -1):
        for y in (-44, 0, 44):
            s.add(ext([(cx + sx * 60, 296), (cx + sx * 60, 232), (cx + sx * 104, 232), (cx + sx * 80, 292)], 'y', y - 2.6, y + 2.6, r=1.4), k=4)
    tx, _, tz = L.THERMO
    s.add(tube([(209, 108, 236), (211, 62, 258), (212, 0, 266), (209, -62, 258), (201, -108, 236)], [16, 17, 18, 17, 16]), k=8)
    s.add(cyl((tx, 0, 240), (tx, 0, tz + 2), 35, 32, r=1.5), k=6)
    s.add(ext(hull(((tx, 37), 12.5), ((tx, 0), 32), ((tx, -37), 12.5)), 'z', tz - 13, tz + 2, r=1.5), k=5)
    dx, dy = L.DIST
    s.add(cyl((dx, dy, 222), (dx, dy, 238), 34, 31, r=1.5), k=5)
    s.add(cyl((dx + 41, dy, 215), (dx + 41, dy, 238), 13, 11.5, r=1.5), k=6)
    for f in own('ignition_coil'):
        s.add(cyl(f.seat * (1, 1, 0) + (0, 0, 228), f.seat - (0, 0, 1), 11.5, 9.5, r=1.2), k=6)
    # hollow
    s.cut(ext(rect(cx - 62, -52, cx + 62, 52, 18), 'z', 246, 288, r=8), k=1)
    for sd in (1, -1):
        for i, xp in enumerate(L.PORTI):
            a, b = L.world((xp, -70, 279), sd), L.world((xp, -112, 281), sd)
            t = ((84, 34), (58, 46), (-26, 46), (-44, 34))[i]
            x2 = cx + sd * (t[0] - 20)
            s.cut(tube(spline([a, b, (a[0] * .62 + x2 * .38, sd * 84, 279), (x2, sd * t[1], 270)], 4), 14.5), k=1)
    s.cut(cyl((tx, 0, 262), (tx, 0, tz + 20), 21, r=1), k=1)
    s.cut(ext(rect(-226, -78, 226, 78, 8), 'z', 212, 226, r=3), k=1)
    cuts = [[tob(slab((-300, L.VIN - .7, 200), (300, 60, 360), ALM), sd)] for sd in (1, -1)]
    cuts += [[slab((-300, -200, 180), (300, 200, 215), ALM)], [slab((cx - 90, -90, L.PAD), (cx + 90, 90, 330), ALM)], [slab((tx - 50, -60, tz), (tx + 50, 60, 330), ALM)],
             [slab((dx - 40, dy - 40, 236), (dx + 60, dy + 40, 262), ALM)], [slab((-184, -78, 274), (-150, -2, 300), ALM)]]
    cuts += [[lathe([(0, 0), (20.4, 0), (20.4, 60), (0, 60)], (cx + a * 27, b * 24, 270), Z, 24, 'g_alloy') for a in (1, -1) for b in (1, -1)]]
    cuts += [[lathe([(0, 0), (27.3, 0), (27.3, 20), (0, 20)], (tx, 0, tz - 3.4), Z, 28, 'g_alloy'), drill((dx, dy, 236), Z, 21.6, 40, 1, 20, 'g_alloy', tip=False, segs=26)]]
    cuts += [[tob(extrude(rect(x - 13.4, 258, x + 13.4, 300, 6), 'y', -98, -70, 0, mat='g_alloy'), sd) for x in L.PORTI] for sd in (1, -1)]
    cuts += [clears('intake_manifold', 'g_alloy', 1.0), taps('intake_manifold', {'thermo': 11, 'dist': 8, 'ignition_coil': 2})]
    add = []
    for f in own('carburetor'):
        add.append(Fa.shank(8, 36, pitch=1.25).turn(X, -Y, -Z, f.seat * (1, 1, 0) + (0, 0, 294)))
    for sd in (1, -1):
        fs = [f for f in L.F if f.part == 'intake_manifold' and f.side == 1]
        for o in IN_PAD:
            hs = [rect(x - 14, 257, x + 14, 301, 5) for x in L.PORTI if o[:, 0].min() < x < o[:, 0].max() and o[:, 1].max() > 290] if o[:, 1].max() > 290 else []
            add.append(tob(extrude(offset_poly(ccw(o), -.4), 'y', L.VIN - .67, L.VIN - .03, 0, holes=hs, mat='gasket_paper'), sd))
    for x in (244, -244):
        sl = extrude(rect(x - 6.5, -87, x + 6.5, 87, 2), 'z', 212.04, 215.02, .5, mat='rubber')
        add.append(sl if x > 0 else boolean(sl, [drill((dx, dy, 236), Z, 22.4, 40, 0, 20, 'rubber', tip=False, segs=26)]))
    add.append(text('1 5 4 2 6 3 7 8', 13, .9, ALC).turn(Y, -X, Z, (150, 0, 237)))
    # for the car: hot water to the heater, vacuum to the brake servo
    add.append(shade(sweep(np.array([(206, -86, 240), (206, -95, 288), (206, -100, 310), (204.4, -100, 319), (200, -100, 326), (194, -100, 329.4), (188, -100, 330)]), 7, 10, ZINC), 60))
    add.append(nipple((194, -100, 330), -X, 7, 14, bore=5.4))
    add += [hx(17, 7, 0, 'brass').along(-X, (-53.6, 22, 280)), nipple((-60, 22, 280), -X, 4.6, 32, 'brass')]
    p = machine('intake_manifold', s, ALC, cuts, h=1.9, tris=8000, add=add, rough=2.6)
    store.save('intake_manifold', p, (0, 0, 250))


def Prim_(s):
    return S.Prim(s.f, s.lo, s.hi)


def carburetor():
    s = Sdf()
    s.add(ext(rect(-76, -71, 76, 71, 12), 'z', 306, 316, r=1.5), k=0)
    for a, b in ((66, 62), (-66, 62), (-66, -62), (66, -62)):
        s.add(cyl((a, b, 307), (a, b, 320.6), 12, 10.5, r=1.2), k=3)
    s.add(ext(rect(-60, -50, 60, 50, 9), 'z', 312, 364, r=2), k=4)
    for sx in (1, -1):
        s.add(ext(rect(min(sx * 50, sx * 88), -47, max(sx * 50, sx * 88), 47, 6), 'z', 320, 361, r=3, draft=-1), k=3)
        s.add(ext(rect(-34, 326, 34, 352, 6), 'x', min(sx * 84, sx * 90.6), max(sx * 84, sx * 90.6), r=1.6), k=2)
        s.add(cyl((sx * 70, 30 * sx, 356), (sx * 70, 30 * sx, 367), 8, 7, r=1), k=2.5)              # float adjuster
    s.add(ext(rect(-62, -54, 62, 54, 14), 'z', 362, 371, r=1.5), k=1.5)
    s.add(cyl((0, 0, 368), (0, 0, 401), 63, 62.4, r=1), k=5)
    s.add(cyl((0, 0, 393), (0, 0, 402.6), 65.5, r=1), k=2)
    for sy in (1, -1):
        s.add(cyl((-30, sy * 40, 311), (-30, sy * 58, 311), 7.5, 7), cyl((30, sy * 40, 311), (30, sy * 58, 311), 7.5, 7), k=3)
    s.add(cyl((-24, -40, 342), (-24, -64, 342), 25, 24, r=1.5), k=5)                              # diaphragm of the rear barrels
    s.add(cyl((34, -40, 330), (34, -57, 330), 15, 14, r=1.5), k=4)
    q = L.VAC_A - CC
    s.add(cyl((q[0], 40, q[2]), (q[0], 60, q[2]), 9, 8), k=4)
    s.add(ext(rect(-20, 322, 22, 350, 4), 'y', 46, 53.5, r=1.4), k=2)
    s.cut(cyl((0, 0, 374), (0, 0, 420), 57.5, 58.5, r=2), k=1)
    for a in (1, -1):
        for b in (1, -1):
            s.cut(rev([(20.5, 290), (20.5, 322), (16, 340), (16.4, 346), (24, 372), (26, 380)], (a * 27, b * 24, 0), Z), k=1.2)
    s2 = Sdf().add(placed(Prim_(s), CC, X, Y), k=0)
    cuts = [[slab((-120, -120, 280), (160, 120, 306), ALM)], [slab((-120, -120, L.AIR), (160, 120, 440), ALM)], clears('carburetor', 'g_alloy', .8)]
    out = [machine('carburetor', s2, ALC, cuts, h=1.25, tris=6200)]
    hs = [circle((CC[0] + a * 27, b * 24), 21, 18) for a in (1, -1) for b in (1, -1)] + [circle(f.seat[:2], 4.7, 8) for f in own('carburetor')]
    out.append(extrude(rect(-77, -72, 77, 72, 12) + CC[:2], 'z', 302.05, 306, .4, holes=hs, mat='plastic_brown'))
    st = ZINC
    ang = lambda d: (V(0, np.cos(np.radians(d)), np.sin(np.radians(d))), V(0, -np.sin(np.radians(d)), np.cos(np.radians(d))))
    for a in (1, -1):
        for b in (1, -1):
            c = CC + (a * 27, b * 24, 0)
            out.append(ring([(7, 352), (10, 353), (9.6, 366), (8, 367), (6.6, 360)], c, Z, 14, ALM))
            out.append(sweep([c + (0, b * 8, 362), c + (0, b * 24, 366)], 3.4, 7, ALM))
            pl = extrude(circle((0, 0), 20.2, 20), 'z', -.6, .6, .2, mat='brass')
            t = np.radians(9 if a > 0 else 3)
            out.append(pl.turn(V(np.cos(t), 0, -np.sin(t)), Y, V(np.sin(t), 0, np.cos(t)), c + (0, 0, 311)))
    # choke over the front pair, held open; its shaft and the rod
    t = np.radians(68)
    out.append(extrude(rect(-25, -50, 25, 50, 12), 'z', -.7, .7, .2, mat='brass').turn(V(np.cos(t), 0, np.sin(t)), Y, V(-np.sin(t), 0, np.cos(t)), CC + (27, 0, 388)))
    out.append(lathe([(0, -68), (3, -68), (3, 74), (0, 74)], CC + (27, 0, 388), Y, 9, GROUND))
    out += [screw(CC + (27 - .9, y, 388.2), V(-np.sin(t), 0, np.cos(t)), 2.6, 1.4, st) for y in (-20, 20)]
    out.append(extrude(rect(-2.4, -57.4, 2.4, 57.4), 'z', 378, 392, .8, mat=ALM).move(CC))         # divider with the stud of the air cleaner
    out.append(lathe([(6, 378), (6, 398), (3, 400)], CC, Z, 12, ALM))
    out.append(Fa.shank(6, 88, pitch=1, segs=9).move(CC + (0, 0, L.AIR + 83)))
    # throttle shafts with their levers on the left
    for x in (30, -30):
        out.append(lathe([(0, -62), (3.8, -62), (3.8, 74 if x > 0 else 68), (0, 74 if x > 0 else 68)], CC + (x, 0, 311), Y, 10, GROUND))
    qd = extrude(round_poly([(-8, -6.4), (13, -6.8), (26, 4), (22, 24), (2, 32), (-11, 14)], 5, 3), 'z', 0, 2.4, .4, holes=[circle((14, 14), 4, 10)], mat=st)
    out.append(qd.turn(X, Z, -Y, CC + (30, 72, 311)))
    out.append(join(lathe([(0, 0), (4.6, 0), (5, 3), (5, 5), (3, 8), (0, 9)], segs=12, mat='brass')).along(Y, CC + (46, 71.5, 332)))
    out.append(Fa.nut(6, 10, 5, 1, st).along(Y, CC + (30, 72.2, 311)))
    lv = extrude(hull(((0, 0), 7), ((4, 20), 4.6)), 'z', 0, 2, .3, mat=st)
    out.append(lv.turn(X, Z, -Y, CC + (-30, 67, 311)))
    out.append(sweep([CC + (-26, 66, 331), CC + (-26, 70, 331), CC + (-10, 71, 330), CC + (20, 71, 328), CC + (32, 69, 326)], 1.6, 6, st))
    out.append(coil(6, .9, 34, 9, 10, 4, 'spring_steel').along(unit((-.95, 0, -.3)), CC + (24, 77, 327)))
    ch = extrude(hull(((0, 0), 7), ((-18, -4), 4.6)), 'z', 0, 2, .3, mat=st)
    out.append(ch.turn(X, Z, -Y, CC + (27, 73, 388)))
    out.append(sweep([CC + (9, 71, 384), CC + (9, 77, 383), CC + (12, 77, 350), CC + (22, 76, 336)], 1.4, 6, st))
    # bowl screws, sight plugs, transfer tube, diaphragm lid
    for sx in (1, -1):
        for y in (-34, 34):
            for z in (330, 349):
                out.append(hx(8, 4.4, 5.6, st).along(X * sx, CC + (sx * 90.4, y, z)))
        out.append(hx(10, 5, 0, 'brass').along(X * sx, CC + (sx * 90.4, 0, 333)))
        out.append(join(hx(13, 5, 7.6, 'brass'), screw((0, 0, 4), Z, 3.4, 2, 'brass')).move(CC + (sx * 70, 30 * sx, 366.8)))
        out += [screw(CC + (sx * x, y, 371), Z, 3, 2.4, st) for x, y in ((54, 46), (54, -46), (8, 49), (8, -49))]
    out.append(sweep(spline([CC + (92, -16, 326), CC + (99, -28, 322), CC + (90, -58, 322), CC + (40, -72, 322), CC + (-40, -72, 322), CC + (-90, -58, 322), CC + (-99, -28, 322), CC + (-92, -16, 326)], 3), 3.6, 8, 'brass'))
    out.append(lathe([(24.6, 63.4), (24.6, 66), (20, 69), (10, 71), (0, 71)], CC + (-24, 0, 342), -Y, 24, st))
    out += [screw(CC + (-24 + 20.5 * np.cos(a), -67.4, 342 + 20.5 * np.sin(a)), -Y, 2.7, 1.8, st) for a in np.radians((45, 135, 225, 315))]
    out.append(lathe([(14, 56), (14, 59), (8, 61), (0, 61)], CC + (34, 0, 330), -Y, 18, ALC))
    # connections
    out.append(join(hx(17, 7, 0, 'brass'), nipple((0, 0, 4), Z, 4, 22, 'brass')).along(X, L.FUEL_B - (8.4, 0, 0)))
    out.append(nipple(L.VAC_A - (0, 28, 0), Y, 3.7, 46))
    store.save('carburetor', join(*out), CC + (0, 0, 306))


def disc_lid(prof, c, segs=52, mat=PAINT):
    return outward(shade(lathe(prof, c, Z, segs, mat, closed=True), 40))


def air_cleaner():
    a = L.AIR
    base = disc_lid([(60, a - 2.6), (60, a + 2), (70, a + 2), (76, a + 4), (150, a + 4), (163, a + 8), (170, a + 18), (171, a + 60), (173.6, a + 62), (174.4, a + 61), (172.4, a + 59), (171.4, a + 17.4), (164, a + 6.6), (150.4, a + 2.6), (76.4, a + 2.6), (70.4, a + .6), (61.4, a + .6), (61.4, a - 2.6)], CC)
    ang = np.radians(-40)
    u, w = V(np.cos(ang), np.sin(ang), 0), V(-np.sin(ang), np.cos(ang), 0)
    ov = np.array([(17 * np.sin(t), 40 * np.cos(t)) for t in np.linspace(0, 2 * np.pi, 28, endpoint=False)])
    pts = [CC + u * 158 + (0, 0, a + 34), CC + u * 190 + (0, 0, a + 34), CC + u * 226 + (0, 0, a + 32), CC + u * 252 + (0, 0, a + 27)]
    sn = join(sweep(pts, 1, section=ov, mat=PAINT, caps=False, up=Z), sweep(pts, 1, section=ov * .94, mat=PAINT, caps=False, up=Z))
    k = len(sn.t) // 2
    sn.t[k:] = sn.t[k:, ::-1]; sn.n = None; sn = shade(sn, 50)
    e, d = pts[-1], unit(pts[-1] - pts[-2]); U = unit(np.cross(d, w) * -1)
    lip = shade(sweep([e + U * 17 * np.sin(t) + np.cross(U, d) * 40 * np.cos(t) for t in np.linspace(0, 2 * np.pi, 26, endpoint=False)], 1.8, 5, PAINT, closed=True), 60)
    base = shade(boolean(base, outward(extrude(ov * .94, 'z', 0, 40, 0, mat=PAINT).turn(Z, np.cross(u, Z), u, CC + u * 146 + (0, 0, a + 34)))), 40)
    rub = ring([(57, a - .4), (66.5, a - .4), (66.5, a + .5), (57, a + .5)], CC, Z, 32, 'rubber')
    store.save('air_box', join(base, sn, lip, rub), CC + (0, 0, a))
    b = a + 62
    lid = disc_lid([(176.4, b - 2), (177.4, b - 1), (177, b + 3), (172, b + 9), (158, b + 11), (152, b + 14), (112, b + 14.6), (106, b + 11), (40, b + 11.4), (30, b + 9.6), (4, b + 9.6), (4, b + 11.4), (29.6, b + 11.4), (39, b + 13), (105.6, b + 12.6), (111, b + 16.2), (152.6, b + 15.6), (158.6, b + 12.6), (172.6, b + 10.6), (178.6, b + 3.4), (179, b - 1.4), (177.6, b - 2.6)], CC)
    ribs = [sweep(np.c_[circle((0, 0), r, 34), np.full(34, z)] + CC, 1.8, 4, PAINT, closed=True) for r, z in ((62, b + 12.2), (82, b + 12.2))]
    store.save('air_box_lid', join(lid, *ribs), CC + (0, 0, b + 8))
    store.save('air_filter', paper(118, 156, a + 6, a + 68), CC + (0, 0, a + 36))


def paper(r0, r1, z0, z1, n=48):
    """Round filter: folded paper with a soft ring above and below."""
    t = np.arange(2 * n) * np.pi / n
    r = np.where(np.arange(2 * n) % 2 == 0, r1 - 4, r1 - 17)
    zz = extrude(np.stack([r * np.cos(t), r * np.sin(t)], 1) + CC[:2], 'z', z0 + 7, z1 - 7, 0, holes=[circle(CC[:2], r0 + 5, 36)], mat='filter_paper')
    rg = [ring([(r0 + 1, a), (r1 - 1.6, a), (r1, a + 1.6), (r1, b - 1.6), (r1 - 1.6, b), (r0 + 1, b), (r0, b - 1.4), (r0, a + 1.4)], CC, Z, 34, 'plastic_yellow') for a, b in ((z0, z0 + 8), (z1 - 8, z1))]
    return join(zz, *rg)


def fuel_side():
    fx, fz = L.FUELP
    c = V(fx, 0, fz)
    o = hull(((fx + 31, fz), 11.5), ((fx, fz), 19), ((fx - 31, fz), 11.5), n=20)
    hs = [circle((fx + s * 31, fz), 4.5, 10) for s in (1, -1)]
    s = Sdf()
    s.add(ext(o, 'y', -121.9, -113, r=1.4), k=0)
    s.add(cyl(c + (0, -116, 0), c + (0, -146, 0), 18, 25, r=2), k=5)
    s.add(cyl(c + (0, -143, 0), c + (0, -151, 0), 30, r=1.2), k=3)
    A6 = np.radians(np.arange(6) * 60 + 30)
    for a in A6:
        s.add(cyl(c + (27 * np.cos(a), -139, 27 * np.sin(a)), c + (27 * np.cos(a), -151, 27 * np.sin(a)), 5, r=1), k=2)
    s.add(cyl(L.FUEL_A - (40, 0, 0), L.FUEL_A - (6, 0, 0), 8), k=4)
    s.add(cyl(c + (-10, -166, -10), c + (-34, -166, -10), 8), k=4)
    s.add(cyl(c + (0, -150, 0), c + (0, -176, 0), 29, 27, r=4), k=2)
    out = [machine('fuel_pump', s, ALC, [clears('fuel_pump', 'g_alloy', None)], h=1.3, tris=1500), extrude(o, 'y', -113, -112.05, 0, holes=hs, mat='gasket_paper')]
    out += [screw(c + (27 * np.cos(a), -151, 27 * np.sin(a)), -Y, 3.1, 2.4) for a in A6]
    out.append(shade(sweep(spline([c + (0, -124, 0), c + (0, -100, 0), c + (0, -86, 3), c + (0, -76, 5)], 3), 1, section=rect(-4, -5, 4, 5, 1, 1), mat=GROUND, up=Z)))
    out.append(nipple(L.FUEL_A - (6, 0, 0), X, 4, 26))
    out.append(nipple(c + (-34, -166, -10), -X, 4, 22))
    store.save('fuel_pump', join(*out), c + (0, -116, 0))
    a, b = L.FUEL_A, L.FUEL_B
    p = [a, a + (18, 0, 0), V(240, -165, 28), V(265, -158, 88), V(268, -150, 180), V(262, -112, 288), V(222, -58, 344), V(166, -35, 352), b + (18, 0, 0), b]
    store.save('fuel_line', hose(p, 6.3, 4, 10, 2.3), (200, -100, 200))
    a, b = L.VAC_A, L.VAC_B
    p = [a, a + (0, 18, 0), V(-50, 130, 322), V(-112, 140, 314), V(-176, 141, 300), V(-214, 135, 287), b + (0, 18, 0), b]
    store.save('vacuum_hose', hose(p, 6.2, 4, 10, 2.5), (-130, 120, 300))


# ---- ignition ------------------------------------------------------------------------------------------------------------------------
DX, DY = L.DIST
SOCK, ZS, ZC = (30, 10, -10, -30), 334.0, 362.0


def distributor():
    c = V(DX, DY, 0)
    s = Sdf()
    s.add(cyl(c + (0, 0, 204), c + (0, 0, 240), 20.8, r=1), k=0)
    s.add(cyl(c + (0, 0, 236.2), c + (0, 0, 250), 28, r=1.5), k=3)
    s.add(rev([(17, 244), (24, 262), (36.5, 272), (37, 297)], c, Z, r=1), k=4)
    s.add(box(c + (-13, 26, 270), c + (13, 44, 294), 3), k=4)
    s.cut(cyl(c + (0, 0, 276), c + (0, 0, 310), 32, r=1), k=.5)
    b = machine('distributor', s, ALC, [[slab(c + (-60, -60, 296), c + (60, 60, 330), ALM)], [ring([(19.2, 216), (34, 216), (34, 219.6), (19.2, 219.6)], c, Z, 24, 'g_alloy')]], h=1.4, tris=1500)
    out = [b, ring([(19.5 + 1.7 * np.cos(t), 217.8 + 1.7 * np.sin(t)) for t in np.radians((0, 90, 180, 270))], c, Z, 24, 'rubber')]
    f = fst('distributor_1').seat
    cl = extrude(hull((c[:2], 31), (f[:2], 11), n=26), 'z', 236.05, 243.9, .3, holes=[hull(((f[0] - 5, f[1]), 4.6), ((f[0] + 5, f[1]), 4.6), n=12), circle(c[:2], 28.4, 26)], mat=BLACK)
    out.append(cl)
    out.append(lathe([(8, 131), (8, 206)], c, Z, 14, ALC))
    out.append(lathe([(0, 104), (6, 104), (6, 113), (6, 132), (8, 132)], c, Z, 12, GROUND))
    out.append(helical(13, 18.4, 17, 0, (0, 0), twist=-1.6, bore=6, mat='brass').turn(Z, X, Y, c + (0, 0, 122)))
    out.append(lathe([(33, 288), (33, 290), (0, 290)], c, Z, 26, ZINC))                          # plate with the points under the cap
    out.append(lathe([(0, 290), (9, 290), (9, 312), (0, 312)], c, Z, 12, 'plastic_brown'))
    PB = 'plastic_brown'
    out.append(lathe([(33, 296.2), (38.6, 296.2), (38.6, 304), (37.4, 306), (37, 316)], c, Z, 32, PB))
    out.append(extrude(rect(-41, -31, 41, 31, 11, 4) + c[:2], 'z', 315, 346, 2.4, mat=PB))
    out.append(extrude(rect(-13, -20, 13, 16, 7, 3) + c[:2], 'z', 345, 373, 2, mat=PB))
    tw = [(9.6, 0), (8.6, 18), (6.6, 27.4), (3.4, 28), (3.2, 18), (0, 18)]
    for sy in (1, -1):
        out += [lathe(tw, c + (x, sy * 30, ZS), sy * Y, 12, PB, mats=[None] * 4 + ['brass']) for x in SOCK]
    out.append(lathe(tw, c + (0, -19, ZC), -Y, 12, PB, mats=[None] * 4 + ['brass']))
    for sx in (1, -1):
        q = c + (sx * 39.4, 0, 0)
        out.append(sweep([q + (-sx * 2, 0, 282), q + (sx * 1, 0, 292), q + (sx * .4, 0, 304), q + (sx * 3, 0, 314), q + (sx * 2.6, 0, 324), q + (-sx * .8, 0, 326)], 1, section=rect(-.5, -5, .5, 5), mat='spring_steel', up=X))
    v = V(DX, DY + 42, 282)
    out.append(lathe([(0, 0), (12, 0), (20, 3), (23, 7), (23, 10), (21, 11), (19, 18), (10, 21), (0, 21)], v, Y, 26, ZINC))
    out.append(nipple(L.VAC_B - (0, 6, 0), Y, 3.7, 24))
    out.append(sweep(spline([c + (20, -30, 280), c + (28, -42, 274), c + (38, -49, 264), c + (44, -54, 254)], 3), 1.8, 6, 'plastic_black'))
    store.save('distributor', join(*out), c + (0, 0, 236))


def ignition_coil():
    q = L.COIL
    out = [lathe([(0, -48), (25, -48), (26.5, -46), (26.5, 28), (27.4, 30), (27.4, 35), (26, 36.5)], q, -Y, 28, BLACK)]
    out.append(lathe([(26, 36), (25, 40), (14, 44), (11, 48), (10.4, 57), (8, 59), (7.6, 68), (3.4, 68), (3.2, 56), (0, 56)], q, -Y, 24, 'plastic_black', mats=[None] * 7 + ['brass'] * 2))
    for x in (16, -16):
        out.append(join(Fa.shank(5, 9, pitch=.8, segs=8, mat='brass').turn(X, -Y, -Z), Fa.nut(6, 10, 4, 1, 'brass')).along(-Y, q + (x, -42, 0)))
    s0 = own('ignition_coil')
    band = ring([(26.6, -16), (28.4, -16), (28.4, 16), (26.6, 16)], q, -Y, 30, ZINC)
    out.append(band)
    ft = extrude(round_poly([(-178.4, -5), (-152, -5), (-152, -75), (-178.4, -75)], 5, 3), 'z', 274.05, 276, .3, holes=[circle(f.seat[:2], 3.5, 10) for f in s0], mat=ZINC)
    lug = extrude(ccw([(-160.2, 274.05), (-157.2, 274.05), (-157.2, 322), (-160.2, 322)]), 'y', -56, -24, .3, mat=ZINC)
    out += [ft, lug, text('12 V', 10, .3, 'plastic_yellow').turn(X, unit(V(0, .3, .95)) * 0 + V(0, 1, 0), Z, q + (0, 24, 26.4))]
    store.save('ignition_coil', join(*out), q)


def ignition_leads():
    bt, cb = boot(54), boot(34, 9.6, 7.6, 14)
    lane = [379, 370, 361, 352]
    for name, sd in (('ignition_leads_l', 1), ('ignition_leads', -1)):
        out = []
        xr = -232 if sd > 0 else -258                    # behind the end of that head
        dp = L.way(L.PLUG_L, sd)
        for k in range(4):                                # from the front to the rear
            px = (L.PLUGX if sd > 0 else [-x for x in L.PLUGX[::-1]])
            # in the bank's frame the front plug of the right bank has the lowest x
            bx = px[k] if sd > 0 else -px[k]
            b0 = L.world(plug_line(bx, L.PLUG_SEAT + 31), sd)
            wx = b0[0]
            out.append(bt.along(dp, b0))
            e = b0 + dp * 52
            sk = V(DX + SOCK[k], DY + sd * 44, ZS)
            out.append(cb.along(Y * sd, sk))
            o = sk + Y * sd * 32
            ln = lambda x, w=lane[k], v=86: L.world(((x - L.OFF * sd) * sd, v, w), sd)
            j = (k % 2) * 8
            pts = [e, e + dp * 12, L.world(((wx - 10 - L.OFF * sd) * sd, 101, 333), sd), ln(wx - 34, lane[k] - 6, 90), ln(wx - 62)]
            for x in np.arange(wx - 130, -190, -76):
                pts.append(ln(x))
            pts += [ln(-206), L.world(((xr - j * .6 - 0 - L.OFF * sd) * sd, 74 - k, lane[k] - 8), sd), V(xr - j, sd * 232, 262 + k * 7), V(xr - j, sd * 168, 306 + k * 7), V((xr + sk[0]) / 2, o[1] + sd * 26, ZS), o + Y * sd * 9, o - Y * sd * 2]
            out.append(shade(sweep(spline(pts, 2), 3.5, 6, 'plastic_black'), 60))
        for x in ((-104, 24) if sd > 0 else (-120, 8)):
            o = round_poly([(80, 345), (92, 345), (92, 386), (80, 386)], 4, 2)
            out.append(tob(extrude(o, 'x', (x - L.OFF * sd) * sd - 3, (x - L.OFF * sd) * sd + 3, .7, mat='plastic_black'), sd))
        if sd < 0:
            a, b = V(DX, DY - 33, ZC), L.COIL - (0, 58, 0)
            out += [cb.along(-Y, a), cb.along(-Y, b)]
            p = [a - (0, 30, 0), a - (0, 42, 0), V(-216, -62, 362), V(-186, -100, 350), V(-152, -136, 322), V(-134, -143, 309), b - (0, 38, 0), b - (0, 30, 0)]
            out.append(shade(sweep(spline(p, 4), 3.5, 7, 'plastic_black'), 60))
        store.save(name, join(*out), (0, sd * 250, 240))


def small_parts():
    save_at('spark_plug_1', plug_piece(light=True), L.FRAME['spark_plug_1'])
    c = V(L.FILTER[0], 122, L.FILTER[1])
    store.save('oil_filter', filter_piece(c), c)
    d = unit(L.DIP1 - L.DIP0)
    store.save('dipstick', dipstick(d, L.DIP1 + d * .5, 452, w=1.7), L.DIP1)


# ---- belt side -------------------------------------------------------------------------------------------------------------------------
def crank_pulley():
    o = (0, 0, 0)
    hub = lathe([(17.1, 292), (27, 292), (28, 293), (28, 320), (66, 324), (66, 344), (28, 341), (28, 350), (17.1, 350)], o, X, 32, MILL, closed=True, mats=[MILL, None, GROUND] + [RAW] * 3 + [None] * 3)
    rb = lathe([(66, 325), (69.4, 325), (69.4, 343), (66, 343)], o, X, 36, 'rubber', closed=True)
    dm = lathe([(69.3, 318), (84.6, 318), (86, 319.4), (86, 349), (84.6, 350.4), (69.3, 350.4)], o, X, 52, RAW, closed=True, mats=[MILL, MILL, MILL, MILL, MILL, RAW])
    g = groove(L.R_CPUL, L.VBX)
    pu = lathe(g + [(62, 400), (62, 379), (52, 357), (22, 353.4), (22, 350.05), (54, 350.05), (65, 374)], o, X, 42, PAINT, closed=True, mats=[None, None, GROUND, None, GROUND] + [None] * 10)
    hb = [hx(13, 6, 8.6, ZINC).along(X, (353.6, 38 * np.cos(a), 38 * np.sin(a))) for a in np.radians((45, 135, 225, 315))]
    mk = [slab((330, -.7, 85.6), (346, .7, 86.15), 'plastic_yellow').rot(X, a) for a in (0, -8, -16)]
    kw = extrude(rect(-2.9, 16.6, 2.9, 20.4), 'x', 291.9, 292.0, 0, mat=BLACK)
    store.save('crank_pulley', join(hub, rb, dm, pu, *hb, *mk, kw), (321, 0, 0))


def belt_and_fan():
    store.save('fan_belt', v_belt([(0, 0, L.R_CPUL), (*L.ALT, L.R_APUL), (*L.PUMP, L.R_PPUL)], L.VBX), (L.VBX, 60, 130))
    f = fan(L.PUMP, 416.0, 205, 6, 26, [q.seat[1:] for q in own('cooling_fan')])
    sp = extrude(circle(L.PUMP, 35, 28), 'x', 396.05, 416, .8, holes=[circle(L.PUMP, 13, 14)] + [circle(q.seat[1:], 4.6, 8) for q in own('cooling_fan')], mat=ALM)
    store.save('cooling_fan', join(f, sp), (410, *L.PUMP))


def water_pump():
    py, pz = L.PUMP
    c = V(0, py, pz)
    s = Sdf()
    s.add(cyl(c + (302, 0, 0), c + (334, 0, 0), 54, 47, r=4), k=0)
    for f in own('water_pump'):
        s.add(cyl(V(250, *f.seat[1:]), V(292.8, *f.seat[1:]), 13.2, 12.6, r=1.5), k=4)
    for sy in (1, -1):
        s.add(ext(hull(((sy * 108, 164), 11), ((sy * 108, 116), 11)), 'x', 250, 282, r=3), k=6)
        s.add(tube([(268, sy * 108, 140), (292, sy * 98, 142), (312, sy * 66, 150), (320, sy * 26, 156)], [21, 23, 23, 22]), k=8)
    s.add(cyl(c + (330, 0, 0), c + (374, 0, 0), 27, 22, r=2), k=7)
    for a in np.radians((30, 90, 150, 210, 270, 330)):
        u = V(0, np.cos(a), np.sin(a))
        s.add(tube([c + u * 20 + (356, 0, 0), c + u * 44 + (333, 0, 0)], 3.4), k=4)
    k = L.STRAP_FIX
    s.add(tube([(322, 30, 188), (324, 46, 200)], [13, 12]), cyl((308, *k), (337, *k), 12.5, 11.5, r=1.2), k=6)
    nk = [V(320, 20, 138), V(322, 60, 105), V(328, 90, 84), V(330, 118, 64)]
    nd = unit(nk[-1] - nk[-2])
    s.add(tube(nk, [24, 24, 22.5, 21]), k=7)
    s.add(tube([nk[-1] - nd * 7, nk[-1] - nd * 1], 22.6), k=2)
    s.add(cyl((318, -20, 196), (330, -34, 226), 14, 11, r=1.5), k=6)                                 # bypass
    s.add(cyl((303, -98, 143), (308, -120, 140), 12.5, 10.5, r=1.5), k=5)                          # back from the heater
    s.cut(tube([nk[1], nk[2], nk[3] + nd * 30], 16.6), k=1)
    s.cut(tube([(240, -108, 140), (272, -108, 140), (296, -96, 142)], 12.5), tube([(240, 108, 140), (272, 108, 140), (296, 96, 142)], 12.5), k=1)
    cuts = [[slab((230, -160, 80), (252.6, 160, 220), MILL)], [slab((336, k[0] - 16, k[1] - 15), (350, k[0] + 16, k[1] + 16), MILL)], [lathe([(0, 0), (34, 0), (34, 30), (0, 30)], nk[-1] - nd * .4, nd, 22, MILL)],
            [slab((373, py - 40, pz - 40), (390, py + 40, pz + 40), MILL)], clears('water_pump', 'g_iron', 1.0), taps('water_pump', {'alternator_strap': 4}, skip=[f.id for f in own('cooling_fan')])]
    add = []
    for sy in (1, -1):
        o = hull(((sy * 108, 164), 12.4), ((sy * 108, 116), 12.4), n=18)
        add.append(extrude(o, 'x', 252.05, 252.6, 0, holes=[circle((sy * 108, 140), 10.6, 14)] + [circle((sy * 108, z), 5.6, 8) for z in (164, 116)], mat='gasket_paper'))
    add.append(lathe([(50, 299.6), (51.4, 300), (51.4, 302.4), (0, 302.4)], c, X, 30, ZINC))         # back plate
    add.append(lathe([(0, -299.6), (50, -299.6)], c, -X, 30, ZINC))
    add += [screw(c + (299.6, 44 * np.cos(a), 44 * np.sin(a)), -X, 3.4, 1.8) for a in np.radians(np.arange(6) * 60 + 30)]
    add.append(lathe([(9, 373), (9, 384), (33, 386), (34, 387), (34, 395.4), (33, 396), (13, 396), (12.4, 399.5), (0, 400)], c, X, 32, GROUND))
    fh = [f.seat[1:] for f in own('cooling_fan')]
    add += [blind((396.06, *q), X, 4, 10) for q in fh]
    g = groove(L.R_PPUL, L.VBX)
    add.append(lathe(g + [(53, 400), (50, 397), (46, 392), (34, 391.4), (34, 389), (47, 389.4), (55, 375)], c, X, 44, PAINT, closed=True, mats=[None, None, GROUND, None, GROUND] + [None] * 10))
    add.append(nipple((308, -119, 140), -Y, 7, 21, bore=5.4))
    p = machine('water_pump', s, IRON_, cuts, h=1.7, tris=4600, add=add)
    store.save('water_pump', p, c + (292, 0, 0))


IRON_ = 'cast_iron_painted'


def alternator_():
    c = V(L.VBX, *L.ALT)
    ay, az = L.ALT
    py, pz = L.ALT_PIVOT
    up = L.ALT_EAR

    def e_front(s):
        s.add(cyl(c + (-40, 0, 0), c + (-31, 0, 0), 22, 20, r=2), k=5)
        s.add(ext(hull((up, 11.5), ((ay - 34, az + 22), 18)), 'x', 316, 336, r=1), k=2)
        s.add(cyl((322, py, pz), (351, py, pz), 13, r=1.5), k=4)
        s.add(ext(hull(((py, pz), 12), ((ay + 6, az - 40), 22)), 'x', 326, 346, r=2), k=6)

    def e_rear(s):
        s.add(cyl((247, py, pz), (292, py, pz), 13, r=1.5), k=4)
        s.add(ext(hull(((py, pz), 11), ((ay + 6, az - 40), 20)), 'x', 266, 284, r=2), k=6)
        s.add(cyl(c + (-136, 0, 0), c + (-122, 0, 0), 21, 23, r=3), k=5)
    pin = drill((350.2, py, pz), X, 5.5, 130, 0, 20, 'g_alloy', tip=False)
    fr = [[slab((349.95, py - 20, pz - 20), (360, py + 20, pz + 20), ALM), slab((335.6, up[0] - 16, up[1] - 14), (350, up[0] + 14, up[1] + 16), ALM)], [pin], taps('alternator', {'alternator_strap': 4})]
    rr = [[slab((240, py - 20, pz - 20), (248.1, py + 20, pz + 20), ALM)], [pin]]
    p = alternator(c, 56, e_front, e_rear, fr, rr, pul=L.R_APUL)
    store.save('alternator', p, c + (-80, 0, 0))
    k = L.STRAP_FIX
    st = bent_strap(spline([k, (80, 243), (104, 278), (128, 300), (140, 308.5)], 4), 9.4, 336.05, 339.95, slot=((112, 286.5), (133, 303.6), 4.5), holes=[(k, 4.6)])
    store.save('alternator_strap', st, (338, 96, 262))


def thermostat():
    tx, _, tz = L.THERMO
    c = V(tx, 0, tz)
    s = Sdf()
    s.add(ext(hull(((tx, 37), 12), ((tx, 0), 32), ((tx, -37), 12)), 'z', tz - 2, tz + 11.2, r=1.5), k=0)
    pts = spline([c + (0, 0, 6), c + (4, 0, 24), c + (24, 0, 37), c + (50, 0, 41), c + (82, 0, 43)], 4)
    d = unit(pts[-1] - pts[-2])
    s.add(tube(pts, np.interp(np.arange(len(pts)), [0, 5, 10, len(pts) - 1], [28, 26, 21, 19])), k=5)
    s.add(tube([pts[-1] - d * 8, pts[-1] - d * 2], 20.6), k=2)
    s.cut(tube([pts[0] - (0, 0, 20), pts[0]], 22), k=1)
    s.cut(tube(np.concatenate([pts[3:], [pts[-1] + d * 30]]), 14.6), k=1)
    s.add(cyl(c + (-6, 0, 24), c + (-24, 0, 36), 11, 10, r=1), k=4)
    cut = [[slab((tx - 60, -60, tz - 10), (tx + 40, 60, tz + .7), ALM)], [lathe([(0, 0), (30, 0), (30, 25), (0, 25)], pts[-1] - d * .5, d, 18, ALM)], clears('thermostat_housing', 'g_alloy', .9)]
    ga = extrude(offset_poly(hull(((tx, 37), 12), ((tx, 0), 32), ((tx, -37), 12)), -.4), 'z', tz + .05, tz + .7, 0, holes=[circle((tx, 0), 27, 24)], mat='gasket_paper')
    sd = unit(V(-18, 0, 12))
    sn = join(hx(19, 8, 0, 'brass'), lathe([(7, 8), (7, 18), (6, 20), (2.4, 20), (2.4, 25), (0, 25)], segs=12, mat='plastic_black')).along(sd, c + (-23.6, 0, 35.7))
    store.save('thermostat_housing', machine('thermostat_housing', s, ALC, cut, h=1.4, tris=1700, add=[ga, sn]), c)
    store.save('thermostat', thermostat_piece(V(0, 0, 0)).turn(-Z, Y, X, c + (0, 0, 3.8)), c)


# ---- exhaust ----------------------------------------------------------------------------------------------------------------------------
LOG, LR = V(0, 122, 250), 24.0
DN = V(0, L.H, -L.H)                                  # straight down in the world, seen from a bank


def exhaust_manifold():
    s = Sdf()
    for i, o in enumerate(EX_PAD):
        s.add(ext(o, 'y', 74, 90.4, r=1.6), k=0 if i == 0 else 3)
    for f in PORTS('exhaust_manifold_l'):
        s.add(cyl(f.seat - Y * 14, f.seat + Y * .5, 12.2, 11.6, r=1.2), k=3)
    for x in L.PORTE:
        q = x * .93
        s.add(tube(spline([(x, 76, 270), (x * .985, 96, 268), (q, 114, 258), (q * .88, 121, 251)], 4), [23] * 8 + [23.5] * 5), k=7)
    s.add(tube([LOG + (-172, 0, 0), LOG + (172, 0, 0)], LR), k=9)
    e = LOG + DN * 98
    s.add(tube([LOG, LOG + DN * 40, LOG + DN * 84], [30, 27, 26.5]), k=14)
    s.add(placed(ext(hull(((0, 0), 31), ((40, 0), 12.5), ((-40, 0), 12.5)), 'z', -14, 0, r=1.8), e, X, z=DN), k=5)
    for x in (84, -84):
        s.add(cyl((x, 140, 256), (x, 158, 256), 11, 9, r=1.2), k=5)
    for x in (112, -112):
        s.add(ext([(80, 296), (80, 262), (108, 256), (104, 272)], 'x', x - 3.4, x + 3.4, r=1.8), k=5)
    for x in L.PORTE:
        s.cut(tube(spline([(x, 60, 270), (x * .985, 96, 268), (x * .93, 114, 258)], 4), 16.5), k=1)
    s.cut(tube([LOG + DN * 60, LOG + DN * 130], 21), k=1)
    I = 'cast_iron'
    cuts = [[slab((-300, 40, 180), (300, L.VEX + .7, 330), MILL)], [slab((-60, -60, 0), (60, 60, 40), MILL).turn(X, np.cross(DN, X), DN, e - DN * .4)], [slab((x - 13, 157.2, 243), (x + 13, 175, 269), MILL) for x in (84, -84)],
            [lathe([(0, 0), (17, 0), (17, 14), (0, 14)], (x, 88, L.PWE), -Y, 22, 'g_iron') for x in L.PORTE], clears('exhaust_manifold_l', 'g_iron', 1.0, F=FL),
            [drill((x, 157.2, 256), Y, 3.04, 14, 0, mat='g_black', segs=8) for x in (84, -84)], [drill(e + X * x, DN, 5.5, 24, 0, 10, 'g_iron', tip=False) for x in (40, -40)]]
    # plugs come out between the pipes
    cuts += [[lathe([(0, 0), (15.6, 0), (15.6, 60), (0, 60)], plug_line(x, 74), L.PLUG_L, 20, I) for x in L.PLUGX]]
    add = []
    for o in EX_PAD:
        xs = [x for x in L.PORTE if o[:, 0].min() < x < o[:, 0].max()]
        fs = [f for f in PORTS('exhaust_manifold_l') if o[:, 0].min() < f.seat[0] < o[:, 0].max()]
        add.append(extrude(offset_poly(ccw(o), .4), 'y', L.VEX + .03, L.VEX + .7, 0, holes=[circle((x, L.PWE), 17.4, 18) for x in xs] + [circle((f.seat[0], f.seat[2]), 4.7, 8) for f in fs], mat='gasket_metal'))
    p = machine('exhaust_manifold', s, I, cuts, h=1.9, tris=6200, add=add)
    store.save('exhaust_manifold_l', tob(p), L.world((0, 90, 262)))


def heat_shield():
    prof = spline(np.array([(102.5, 293.2), (116, 297), (134, 293.5), (149.5, 282), (156.6, 271), (158.1, 263), (158.1, 249), (156.6, 238), (150, 224)], float), 2)
    xs = np.linspace(-150, 150, 38)
    seg = np.r_[0, np.cumsum(np.linalg.norm(np.diff(prof, axis=0), axis=1))]
    tn = np.gradient(prof, axis=0); tn /= np.linalg.norm(tn, axis=1, keepdims=True)
    nn = np.stack([-tn[:, 1], tn[:, 0]], 1)
    nn = nn if nn[4, 0] > 0 else -nn
    pts = []
    for i, (y, z) in enumerate(prof):
        for x in xs:
            h = sum(2.8 * np.exp(-((x - q) / 6.5) ** 2) for q in (-116, -42, 0, 42, 116)) * np.clip((seg[i] - 10) / 10, 0, 1) * np.clip((seg[-1] - 10 - seg[i]) / 10, 0, 1)
            h -= 4.0 * np.clip((abs(x) - 138) / 12, 0, 1) ** 1.6
            for sx in (84, -84):
                g = np.hypot(x - sx, z - 256)
                h *= np.clip((g - 9) / 9, 0, 1) if g < 18 and y > 140 else 1
            pts.append((x, y + nn[i, 0] * h, z + nn[i, 1] * h))
    n = len(xs)
    F_ = [[i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j] for i in range(len(prof) - 1) for j in range(n - 1)]
    p = polys(np.array(pts), F_, ALM)
    if (p.fn() @ V(0, 1, .4)).mean() < 0:
        p.t = p.t[:, ::-1]
    p = shell(p, .9)
    p = boolean(p, [lathe([(0, -20), (3.6, -20), (3.6, 20), (0, 20)], (x, 157, 256), Y, 12, ALM) for x in (84, -84)])
    p = boolean(p, [extrude(hull(((0, 238), 37), ((0, 200), 37), n=26), 'y', 120, 190, 0, mat=ALM)])          # the pipe comes down through here
    store.save('heat_shield', tob(shade(p, 45), -1), L.world((0, 157, 256), -1))


# ---- below --------------------------------------------------------------------------------------------------------------------------------
def starter():
    F = []
    for f in own('starter'):
        g = copy.copy(f); g.seat = f.seat + (74, 0, 0); F.append(g)
    y, z = L.STARTER
    p = starter_piece(y, z, F, (0, -y, -z), roll=88)
    store.save('starter', p.move((-74, 0, 0)), (-244, y, z))


def oil_pump():
    x0, y0 = L.DIST
    s = Sdf()
    s.add(ext(round_poly([(x0 - 13, 13), (x0 - 13, -42), (x0 + 13, -42), (x0 + 13, 13)], [2, 9, 9, 2], 3), 'z', -64, -50.6, r=1.5), k=0)
    s.add(ext(rect(x0 - 11, 6, x0 + 11, 30, 3), 'z', -68, -54, r=1.5), k=2)
    s.add(cyl((x0, y0, -70), (x0, y0, -56), 5.8, r=.8), k=2)
    b = hull(((x0, y0), 21), ((x0 + 30, y0), 21), n=28)
    s.add(ext(b, 'z', -92, -65, r=2), k=4)
    s.add(cyl((x0 + 24, y0 + 10, -79), (x0 + 62, y0 + 14, -79), 12, 11, r=1.5), k=5)
    s.add(cyl((x0 + 20, y0 - 16, -78), (x0 + 20, y0 - 34, -78), 9.5, r=1.2), k=4)
    p = machine('oil_pump', s, RAW, [[slab((x0 - 60, -90, -50.05), (x0 + 60, 90, -30), MILL)], [slab((x0 - 60, -20, -110), (x0 + 60, 90, -91), MILL)], clears('oil_pump', 'g_iron', .9)], h=1.4, tris=2300)
    lid = extrude(offset_poly(ccw(b), -.6), 'z', -96, -91.02, .7, mat=RAW)
    hb = [hx(10, 5, 6.4, ZINC).along(-Z, (x0 + a, y0 + c, -96)) for a, c in ((-13, 11), (-13, -11), (43, 11), (43, -11), (15, 0))]
    sh = lathe([(0, -52), (4.8, -52), (4.8, 92), (4.2, 93), (2.6, 93), (2.6, 101), (0, 101)], (x0, y0, 0), Z, 10, GROUND)
    pts = spline([(x0 + 54, y0 + 13, -79), (x0 + 76, y0 + 17, -80), (-110, 62, -90), (-20, 62, -92), (36, 56, -95), (66, 28, -108), (76, 10, -136), (78, 8, -168)], 4)
    pipe = sweep(pts, 8, 10, ZINC)
    q = V(78, 8, -172)
    cup = lathe([(0, 6), (14, 6), (34, -8), (36, -10), (36, -17), (34.4, -17), (34.4, -10), (0, -9)][:6], q, Z, 26, ZINC)
    gz = lathe([(35.6, 0), (0, .3)], q + (0, 0, -15), -Z, 24, 'brass')
    gr = []
    for k in (-22, -11, 0, 11, 22):
        g = np.sqrt(35.2 ** 2 - k * k); gr.append(extrude(rect(-g, k - .6, g, k + .6), 'z', -17, -15.6, 0, mat=ZINC).move(q))
    store.save('oil_pump', join(p, lid, *hb, sh, pipe, shade(cup), gz, *gr), (x0, y0, -64))


def engine_mount():
    F = own('engine_mount_1')
    t = V(0, -190, 0)
    s = Sdf()
    s.add(ext(hull(*(((q.seat[0], q.seat[2]), 14.5) for q in F)), 'y', -118.4, -106, r=1.8), k=0)
    s.add(ext([(-40, -108), (40, -108), (32, -150), (34, -190), (22, -212), (-22, -212), (-34, -190), (-32, -150)], 'z', 8, 18, r=2.6), k=6)
    for x in (27, -27):
        s.add(ext([(-112, 16), (-112, -26), (-128, -22), (-176, 8), (-180, 16)], 'x', x - 4, x + 4, r=2), k=6)
    s.cut(ext(hull(((0, -136), 9), ((0, -146), 9)), 'z', -10, 40, r=1), k=2)
    p = machine('engine_mount', s, RAW, [[slab((-80, -108.05, -80), (80, -60, 80), MILL)], clears('engine_mount_1', 'g_iron', .9)], h=1.6, tris=1500)
    rb = lathe([(12, 8.2), (27, 8), (28.4, 5), (26, -2), (26, -14), (30, -20), (30, -23), (10, -23.4)][::-1], t, Z, 28, 'rubber')
    pl = extrude(round_poly([(-36, -222), (36, -222), (36, -158), (-36, -158)], 9, 3), 'z', -28, -23, .8, mat=ZINC)
    st = [Fa.shank(10, 26, pitch=1.5).move((x, y, -28)) for x, y in ((0, -190),)]
    tp = join(Fa.nut(10, 17, 8, 1.5).move(t + (0, 0, 18)), Fa.shank(10, 16, pitch=1.5).turn(X, -Y, -Z, t + (0, 0, 16)))
    store.save('engine_mount_1', join(p, rb, pl, *st, tp), (0, -112, 0))


if __name__ == '__main__':
    store.run({'intake_manifold': intake_manifold, 'carburetor': carburetor, 'air_cleaner': air_cleaner, 'fuel_side': fuel_side, 'distributor': distributor, 'ignition_coil': ignition_coil, 'ignition_leads': ignition_leads,
               'small_parts': small_parts, 'crank_pulley': crank_pulley, 'belt_and_fan': belt_and_fan, 'water_pump': water_pump, 'alternator': alternator_, 'thermostat': thermostat, 'exhaust_manifold': exhaust_manifold,
               'heat_shield': heat_shield, 'starter': starter, 'oil_pump': oil_pump, 'engine_mount': engine_mount})
