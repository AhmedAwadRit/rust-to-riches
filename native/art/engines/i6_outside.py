"""What hangs on the straight six: intake with its injectors, air cleaner, ignition, belt side, cooling, exhaust, starter, oil pump, mounts."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import copy
from kit import *
import v8_rear as P8
from i6_core import plug_line, IN_PAD, EX_PAD, RIN, REX, Z1

own = lambda p: [f for f in L.F if f.part == p]
fst = lambda i: next(f for f in L.F if f.id == i)
E = L.FACE
IRON_ = 'cast_iron_painted'
PY, PZ = L.PLEN


# ---- breathing ---------------------------------------------------------------------------------------------------------------------
RUN = list(zip(L.PORTI, np.linspace(126, -168, 6)))  # where a runner leaves the head, where it reaches the plenum


def runner(x, q):
    return spline([(x, -66, Z1), (x, -96, Z1 + 1), (x * .97 + q * .03, -128, Z1 + 4), (x * .5 + q * .5, -164, Z1 + 20), (q, -186, 316), (q, PY, 350)], 4)


def intake_manifold():
    s = Sdf()
    sec = rect(PY - 32, PZ - 33, PY + 32, PZ + 33, 23)
    s.add(ext(sec, 'x', -200, 150, r=9), k=0)
    s.add(ext(rect(PY - 42, PZ - 42, PY + 42, PZ + 42, 11), 'x', 137, 154, r=1.6), k=6)
    s.add(ext(rect(IN_PAD[:, 0].min() + 5, Z1 - 20, 249, Z1 + 14, 10), 'y', -80, -66, r=1.6), k=4)
    for x, q in RUN:
        s.add(tube(runner(x, q), 19), k=8)
        s.add(cyl((x, -66, Z1), (x, -80.5, Z1), 23, 22, r=1.5), k=5)
        s.add(cyl((x, L.RAILY, Z1 + 6), (x, L.RAILY, L.INJZ + 2), 12.5, 11.5, r=1.2), k=4)
    for f in own('intake_manifold'):
        s.add(cyl(V(f.seat[0], -66, f.seat[2]), V(f.seat[0], -84, f.seat[2]), 12.6, 11.8, r=1.2), k=4)
    s.add(tube([(L.PORTI[0], -134, Z1 + 5), (L.PORTI[5], -134, Z1 + 5)], 8), k=6)                  # ties the runners together
    for x, y, z in L.RAIL_FIX:
        s.add(cyl((x, y + 4, Z1 + 2), (x, y, z + 1), 10, 8.5, r=1.2), k=5)
    s.add(ext(hull(((212, -134), 15), ((250, -150), 13), ((278, -150), 12)), 'z', L.LEDGE - 13, L.LEDGE + 1, r=1.8), k=6)         # the air cleaner stands on this arm
    s.add(ext([(214, L.LEDGE - 8), (214, 246), (232, 250), (280, L.LEDGE - 8)], 'y', -153, -147, r=1.6), k=4)
    for x in (112, 64, 16, -32, -80, -128, -176):                                                    # fins across the plenum
        s.add(ext(offset_poly(ccw(sec), -3.2), 'x', x - 2.4, x + 2.4, r=1.6), k=2.5)
    s.add(ext(rect(-60, PY - 18, 44, PY + 18, 5), 'z', PZ + 26, PZ + 37.4, r=1.3), k=2.5)
    s.add(cyl((-192, -160, 380), (-203, -160, 380), 13, 11, r=1.5), k=4)
    q = L.VAC_A
    s.add(cyl((q[0], PY - 26, q[2]), (q[0], PY - 35, q[2]), 9.5, 8.5, r=1), k=3)
    s.cut(ext(offset_poly(ccw(sec), 6), 'x', -193, 144, r=8), k=1)
    for x, q in RUN:
        s.cut(tube(np.concatenate([[(x, -50, Z1)], runner(x, q)]), 14.6), k=1)
    s.cut(cyl((130, PY, PZ), (180, PY, PZ), 28.6, r=1), k=1)
    cuts = [[slab((-300, L.VIN - .7, 200), (300, -30, 330), ALM)], [slab((152, PY - 60, PZ - 60), (190, PY + 60, PZ + 60), ALM)], [slab((236, -170, L.LEDGE), (300, -130, L.LEDGE + 20), ALM)],
            [slab((x - 13, y - 11, z), (x + 13, y + 13, z + 9), ALM) for x, y, z in L.RAIL_FIX] + [slab((x - 13, L.RAILY - 13, L.INJZ), (x + 13, L.RAILY + 13, L.INJZ + 9), ALM) for x, _ in RUN],
            [lathe([(0, 0), (RIN, 0), (RIN, 14), (0, 14)], (x, -75, Z1), Y, 20, 'g_alloy') for x, _ in RUN] + [drill((x, L.RAILY, L.INJZ), Z, 7.6, 22, 0, 12, 'g_alloy', tip=False, segs=14) for x, _ in RUN]]
    cuts += [clears('intake_manifold', 'g_alloy', 1.0), taps('intake_manifold', {'carburetor': 12, 'air_box': 3, 'fuel_rail': 2})]
    add = [extrude(offset_poly(IN_PAD, 1), 'y', L.VIN - .67, L.VIN - .03, 0, holes=[circle((x, Z1), RIN + .5, 16) for x, _ in RUN] + [circle((f.seat[0], f.seat[2]), 4.7, 6) for f in own('intake_manifold')], mat='gasket_paper')]
    add.append(text('INJECTION', 13, .8, ALM).turn(X, Y, Z, (-8, PY - 5, PZ + 37.6)))
    add.append(nipple((-202, -160, 380), -X, 4.7, 18, ZINC, bore=3.6))
    add.append(hx(17, 10.6, 0, 'brass').move((112, PY + 6, PZ + 32.5)))
    add.append(nipple(V(q0 := L.VAC_A[0], PY - 34, L.VAC_A[2]), -Y, 3.7, 20))
    p = machine('intake_manifold', s, ALC, cuts, h=1.9, tris=9000, add=add, rough=2.6)
    store.save('intake_manifold', p, (0, -130, 300))


def throttle():
    """What the shop calls the carburetor: throttle, air meter and mixture box in one housing."""
    c = lambda x, y=0, z=0: V(x, PY + y, PZ + z)
    s = Sdf()
    s.add(ext(rect(PY - 41, PZ - 41, PY + 41, PZ + 41, 11), 'x', 152.3, 164, r=1.6), k=0)
    s.add(cyl(c(158), c(222), 38, 37, r=2), k=5)
    s.add(cyl(c(216), c(262), 34.6, 32.5, r=1), k=4)
    s.add(cyl(c(253), c(258), 33.5, r=1.6), k=1)
    for sy in (1, -1):
        s.add(cyl(c(200, sy * 30), c(200, sy * 44), 11, 9.5, r=1.2), k=4)
    for a in (45, 135, 225, 315):                       # webs behind the flange
        u = V(0, np.cos(np.radians(a)), np.sin(np.radians(a)))
        s.add(tube([c(160) + u * 50, c(206) + u * 36], [5, 4]), k=5)
    s.add(ext(rect(170, PY - 24, 230, PY + 24, 5), 'z', PZ + 24, PZ + 45, r=2), k=4)
    s.add(cyl(c(184, 14, -33), c(184, 24, -44), 8, 7), k=4)
    s.cut(cyl(c(140), c(280), 29.6, r=.2), k=.5)
    cuts = [[slab((100, PY - 60, PZ - 60), (152.35, PY + 60, PZ + 60), ALM)], [slab((160, PY - 40, PZ + 44), (240, PY + 40, PZ + 70), ALM)], clears('carburetor', 'g_alloy', .9)]
    out = [machine('carburetor', s, ALC, cuts, h=1.3, tris=3400)]
    st = ZINC
    # plate on its shaft, nearly shut
    t = np.radians(8)
    out.append(extrude(circle((0, 0), 29.2, 22), 'z', -.8, .8, 0, mat='brass').turn(V(np.sin(t), 0, np.cos(t)), Y, V(-np.cos(t), 0, np.sin(t)), c(200)))
    out.append(lathe([(0, -47), (4, -47), (4, 47), (0, 47)], c(200), Y, 10, GROUND))
    out += [screw(c(201.2, y, 0), X, 2.8, 1.4, st) for y in (-10, 10)]
    # quadrant for the cable at the outside, its return spring, the bracket that holds the sleeve
    qd = extrude(round_poly([(-7, 9), (-9, -20), (4, -23), (20, -13), (22, 2), (8, 11)], 5, 3), 'z', 0, 2.4, 0, holes=[circle((9, -8), 4, 8)], mat=st)
    grv = extrude(np.concatenate([arc(23, -120, 5, 10), arc(17, 5, -120, 10)]), 'z', -3, 5.2, .6, mat=st)
    out.append(join(qd, grv).turn(X, Z, -Y, c(200, -46.4)))
    out.append(Fa.nut(6, 10, 5, 1, st).along(-Y, c(200, -48.8)))
    out.append(coil(9.6, .9, 8, 4, 10, 3, 'spring_steel').turn(X, Z, -Y, c(200, -38.4)))
    br = extrude(round_poly([(-50, -34), (-30, -34), (-30, -14), (-50, -14)], 4, 2), 'x', 164.1, 166.4, .3, holes=[circle((-46.4, -20.6), 3.4, 8), circle((-36, -24), 2, 6)], mat=st)
    out.append(br.move(c(0)))
    out.append(hx(8, 4, 5, st).along(X, c(166.4, -35, -27)))
    # throttle switch at the inside, idle screw, mixture box with its plug on top
    out.append(lathe([(17, 43.6), (17, 46.6), (15.6, 48), (0, 48)], c(200), Y, 22, 'plastic_black'))
    out += [screw(c(200 + 14 * k, 47.4, 14 * j), Y, 2.6, 1.6, st) for k, j in ((1, .4), (-1, -.4))]
    d = unit(V(0, 10, -11)); o = c(184, 23.4, -43.4)
    out.append(coil(4, .8, 9, 5, 8, 3, 'spring_steel').along(d, o))
    out.append(lathe([(0, -4), (2.2, -4), (2.2, 9), (4.6, 9), (4.6, 14), (3.8, 15), (0, 15)], o, d, 10, 'brass'))
    b = [extrude(rect(172, PY - 22, 228, PY + 22, 5, 3), 'z', PZ + 44.05, PZ + 60, 2, mat='plastic_black', steps=1), extrude(rect(178, PY - 16, 222, PY + 16, 3, 2), 'z', PZ + 59.6, PZ + 61.6, .8, mat='plastic_black'),
         extrude(rect(181, PY - 11, 212, PY + 6, 1), 'z', PZ + 61.6, PZ + 61.9, 0, mat='steel_chrome'), extrude(rect(PY + 21, PZ + 46, PY + 37, PZ + 57, 2, 2), 'x', 186, 214, 1, mat='plastic_black')]
    b += [hx(7, 3.4, 4.4, st).move((x, PY + y, PZ + 59.9)) for x, y in ((175.5, -18.5), (175.5, 18.5), (224.5, -18.5), (224.5, 18.5))]
    out += b
    out.append(shade(sweep(bends(spline([c(200, 34, 51), c(198, 43, 52), c(184, 47, 54), c(160, 42, 55), c(134, 26, 53), c(120, 14, 56), c(114, 8, 56), c(112, 6, 53)], 4)), 3.6, 6, 'plastic_black'), 60))      # its wires go to the feeler in the plenum
    out.append(extrude(rect(-8, -6, 8, 6, 2, 2), 'z', 43.6, 55, 1.2, mat='plastic_black').move(c(112, 6, 0)))
    out.append(extrude(rect(PY - 42, PZ - 42, PY + 42, PZ + 42, 11), 'x', 152.02, 152.4, 0, holes=[circle((PY, PZ), 30, 24)] + [circle(f.seat[1:], 4.8, 6) for f in own('carburetor')], mat='gasket_paper'))
    out.append(text('70', 9, .6, ALC).turn(X, Z, -Y, c(212, -37.4 + 2.2, -20)))
    store.save('carburetor', join(*out), c(158))


def fuel_side():
    y, z = L.RAILY, L.RAILZ
    st = ZINC
    out = [lathe([(0, -262), (8.6, -262), (8.6, 226), (7.6, 227), (0, 227)], (0, y, z), X, 12, st)]
    for x, _ in RUN:
        out.append(lathe([(7.2, 301), (10, 301), (10.6, 302), (10.6, 316), (8, 320), (5, 326)], (x, y, 0), Z, 12, st))
        out.append(lathe([(7.2, -314), (7.2, -301)], (x, y, 0), -Z, 10, BLACK))
    out.append(hx(17, 8, 0, 'brass').along(X, (226.6, y, z)))
    # pressure regulator beside the rear end, supply and return next to each other
    rg = V(-250, y + 24, z)
    out.append(lathe([(0, -16), (13, -16), (14.4, -14), (14.4, -2), (17.4, -1.6), (17.4, 1.6), (14.4, 2), (14.4, 10), (11, 14), (5, 15), (5, 19), (0, 19)], rg, X, 20, st))
    out.append(sweep([V(-250, y, z), rg - (0, 4, 0)], 5, 8, st))
    out += [nipple((-258, y, z), -X, 4, 22), nipple(rg - (15, 0, 0), -X, 4, 15)]
    # feet, and the wires in their tube with a tap at every injector
    for x, yf, zf in L.RAIL_FIX:
        ft = [(yf - 9, zf + .05), (yf + 9.6, zf + .05), (y - 3, z - 8), (y - 5, z - 5), (yf + 7.6, zf + 2), (yf - 9, zf + 2)]
        q = extrude(ccw(ft), 'x', x - 8, x + 8, .3, mat=st)
        out.append(boolean(q, [drill((x, yf, zf + 2), Z, 3.4, 8, 0, 8, st, tip=False, segs=8)]))
    cy, cz = y - 9.5, z + 9
    out.append(shade(sweep(bends(spline([(230, cy + 4, cz - 1), (190, cy, cz), (60, cy, cz), (-60, cy, cz), (-220, cy, cz), (-252, cy - 6, cz - 8), (-276, cy - 10, cz - 26)], 3), .3), 4.6, 7, 'plastic_black'), 60))
    for x, _ in RUN:
        out.append(shade(sweep([(x + 14, cy, cz), (x + 11, cy - 6, cz - 5), (x + 4, cy - 8, cz - 15), (x, cy - 7, cz - 21)], 2.6, 5, 'plastic_black'), 60))
        out.append(extrude(rect(x - 8, y - 25, x + 8, y - 12.6, 2.4, 2), 'z', 306.5, 319.5, 1.2, mat='plastic_black'))
    store.save('fuel_rail', join(*[outward(shade(o)) if o.n is None and len(o) < 90 else o for o in out]), (0, y, z))
    # one injector, its seat on the runner in the origin
    q = [lathe([(0, -17), (3, -17), (4.4, -15), (4.4, -9), (6.6, -8), (6.6, -1.5), (9.4, -.5), (9.6, 1), (9.6, 7), (8.4, 8.4), (8.4, 11), (7, 12), (5.4, 12.4), (5.4, 27), (0, 27)], segs=12, mat=st, mats=['brass'] * 3 + [None] * 11)]
    q.append(lathe([(4.4, -5.8), (7.5, -5.4), (7.5, -3.2), (6.6, -2.8)], (0, 0, 0), Z, 12, 'rubber'))
    q.append(lathe([(5.4, 15.2), (7.1, 15.6), (7.1, 18), (5.4, 18.4)], (0, 0, 0), Z, 12, 'rubber'))
    q.append(extrude(rect(-7, -17.6, 7, -5, 2, 2), 'z', 6.5, 16.6, 1, mat='plastic_black'))
    q.append(extrude(rect(-5.4, -23.4, 5.4, -14, 1.6, 2), 'z', 11, 17.6, .8, mat='plastic_black'))
    m, o = L.FRAME['injector_1']
    save_at('injector_1', join(*[shade(outward(e)) for e in q]), (m, o))
    a, b = L.VAC_A, L.VAC_B
    p = [a, a - (0, 18, 0), V(5, -256, 334), V(8, -262, 250), V(11, -240, 156), V(13, -206, 88), b - (0, 18, 0), b]
    store.save('vacuum_hose', hose(p, 6.2, 4, 8, 2.5), (8, -240, 210))


CX, CY = L.CAN


def air_cleaner():
    c, R, z0, z1 = V(CX, CY, 0), L.R_CAN, L.CAN0, L.CAN1
    b = ring([(23, z0), (68, z0), (78, z0 + 4), (R, z0 + 12), (R, z1 - 5), (R + 2.4, z1 - 3), (R + 3, z1 - 4), (R + 1, z1 - 6), (R + 1, z0 + 11.6), (78.8, z0 + 3), (68.4, z0 - 1), (23, z0 - 1)], c, Z, 40, PAINT)
    b = outward(b)
    b = boolean(b, [lathe([(0, 0), (31.4, 0), (31.4, 70), (0, 70)], (240, PY, PZ), X, 26, PAINT)])
    out = [shade(b, 40)]
    x_in = CX - np.sqrt(R ** 2 - (PY - CY) ** 2)        # where the can's wall is on the middle line of the pipe
    st = extrude(circle((PY, PZ), 32.4, 26), 'x', 257, 310, 0, holes=[circle((PY, PZ), 31.2, 26)], mat=PAINT)
    st = boolean(st, [lathe([(0, 200), (R - 1, 200), (R - 1, 520), (0, 520)], c, Z, 48, PAINT)])
    out.append(shade(st, 40))
    out.append(shade(ring([(32.7, 230), (34.6, 230), (35, 231), (35, 249), (36.8, 251), (36.8, 255), (35, 257), (35, 261), (36.8, 263), (36.8, 266), (34.6, 267), (32.7, 267)], (0, PY, PZ), X, 26, 'rubber'), 50))
    out.append(ring([(35.05, 256.6), (35.9, 256.6), (35.9, 261.4), (35.05, 261.4)], (0, PY, PZ), X, 26, ZINC))
    # the way in: up through the bottom, from the front
    pts = spline([c + (0, 0, z0 + 3), c + (0, 0, z0 - 8), c + (8, -2, z0 - 32), c + (34, -5, z0 - 44), c + (66, -8, z0 - 46), c + (86, -9, z0 - 46)], 3)
    pts = np.concatenate([pts[:1], pts[2:-3:1], pts[-1:]])
    sn = join(sweep(pts, 24, 16, PAINT, caps=False), sweep(pts, 22.8, 16, PAINT, caps=False))
    k = len(sn.t) // 2
    sn.t[k:] = sn.t[k:, ::-1]; sn.n = None
    d = unit(pts[-1] - pts[-2])
    out += [shade(sn, 60), shade(ring([(22.8, -2), (25.4, -2), (26, -1), (26, 1), (25.4, 2), (22.8, 2)], pts[-1], d, 18, PAINT), 60), ring([(24, -z0 + 6), (30, -z0 + 1.2), (24, -z0 + 1.2)][::-1], c, -Z, 20, PAINT)]
    ft = extrude(round_poly([(236, -160), (236, -139), (292, -139), (296, -168), (290, -180)], [5, 5, 3, 3, 3], 3), 'z', L.LEDGE + .05, L.LEDGE + 3, .5, holes=[circle(f.seat[:2], 4.7, 10) for f in own('air_box') if f.kind == 'bolt'], mat=PAINT)
    out.append(ft)
    lg = []
    for f in own('air_box_lid'):
        a = np.arctan2(f.d[1], f.d[0])
        lg.append(extrude(rect(-8, -1, 8, 2.6, .6), 'z', z1 - 20, z1 - 16, .3, mat=PAINT).turn(V(np.sin(a), -np.cos(a), 0), f.d, Z, c + f.d * R))
    store.save('air_box', join(*out, *lg), c + (0, 0, z0))
    prof = [(R + 4.0, z1 - 6), (R + 4.6, z1 - 5), (R + 4.2, z1 + 1), (R, z1 + 5), (62, z1 + 7), (56, z1 + 10), (20, z1 + 10.6), (0, z1 + 9.6)]
    inn = [(0, z1 + 8.4), (20, z1 + 9.4), (55.4, z1 + 8.8), (61.6, z1 + 5.8), (R - .6, z1 + 3.8), (R + 3, z1 + .4), (R + 3.4, z1 - 5)]
    lid = outward(shade(lathe((prof + inn)[::-1], c, Z, 40, PAINT, closed=False), 40))
    lb = extrude(rect(-24, -11, 24, 11, 2), 'z', 0, .4, .1, mat='steel_chrome').turn(X, Y, Z, c + (0, 0, z1 + 10.6))
    store.save('air_box_lid', join(lid, lb, text('CHANGE FILTER', 4.2, .15, BLACK).turn(X, Y, Z, c + (0, -2, z1 + 11))), c + (0, 0, z1))
    # filter: folded paper round a wire mesh, a soft ring above and below
    n, r0, r1, a0, a1 = 40, 36, 74, z0 + 2, z1 + 5
    t = np.arange(2 * n) * np.pi / n
    r = np.where(np.arange(2 * n) % 2 == 0, r1 - 3, r1 - 16)
    zz = extrude(np.stack([r * np.cos(t), r * np.sin(t)], 1) + c[:2], 'z', a0 + 8, a1 - 8, 0, holes=[circle(c[:2], r0 + 5, 30)], mat='filter_paper')
    rg = [ring([(r0 + 1, a), (r1 - 2, a), (r1, a + 2), (r1, b - 2), (r1 - 2, b), (r0 + 1, b), (r0, b - 1.4), (r0, a + 1.4)], c, Z, 30, 'plastic_yellow') for a, b in ((a0, a0 + 9), (a1 - 9, a1))]
    store.save('air_filter', join(zz, *rg), c + (0, 0, (a0 + a1) / 2))


# ---- ignition ------------------------------------------------------------------------------------------------------------------------
T = L.DIST
TOP, RT = 101.0, 23.5                               # top of the cap, circle of its towers
ORDER = [1, 5, 3, 6, 2, 4]
TOWA = {c: np.radians(-30 + 60 * i) for i, c in enumerate(ORDER)}
dist = lambda x, y, z: V(x, y, z) @ T + L.DIST_O    # a point in the distributor's frame


def tower(c, h):
    a = TOWA[c] if c else 0
    r = RT if c else 0
    return dist(r * np.cos(a), r * np.sin(a), h)


def distributor():
    s = Sdf()
    s.add(cyl((0, 0, -17), (0, 0, 4), 20.8, r=1), k=0)
    s.add(cyl((0, 0, .2), (0, 0, 14), 28, r=1.5), k=3)
    s.add(rev([(17, 8), (24, 26), (36.5, 36), (37, 61)], (0, 0, 0), Z, r=1), k=4)
    s.add(box((26, -13, 34), (45, 13, 60), 3), k=4)
    s.cut(cyl((0, 0, 40), (0, 0, 80), 32, r=1), k=.5)
    b = machine('distributor', s, ALC, [[slab((-60, -60, 60), (60, 60, 90), ALM)], [ring([(19.2, -11), (34, -11), (34, -7.4), (19.2, -7.4)], (0, 0, 0), Z, 24, 'g_alloy')]], h=1.4, tris=1500)
    out = [b, ring([(19.5 + 1.7 * np.cos(t), -9.2 + 1.7 * np.sin(t)) for t in np.radians((0, 90, 180, 270))], (0, 0, 0), Z, 24, 'rubber')]
    out.append(extrude(hull(((0, 0), 31), ((38, 0), 11), n=26), 'z', .05, 7.9, .3, holes=[hull(((38, -4), 4.6), ((38, 4), 4.6), n=12), circle((0, 0), 28.4, 24)], mat=BLACK))
    out.append(lathe([(0, -37), (6, -37), (6, -20), (8, -19), (8, -15)], (0, 0, 0), Z, 12, GROUND))
    out.append(helical(11, 15.4, 13, 0, (0, 0), twist=-1.2, bore=6, mat='brass').turn(Z, X, Y, (0, 0, -26.5)))
    out.append(lathe([(33, 52), (33, 54), (0, 54)], (0, 0, 0), Z, 24, ZINC))
    PB = 'plastic_brown'
    out.append(lathe([(33, 60.2), (38.6, 60.2), (38.6, 68), (37.4, 70), (36, TOP - 6), (33, TOP), (0, TOP)], (0, 0, 0), Z, 32, PB, full=True))
    tw = [(9.8, 0), (8.8, 3), (8.4, 16), (6.6, 22), (3.4, 22.4), (0, 14)]
    for c in [0] + ORDER:
        a = TOWA[c] if c else 0
        q = V(RT * np.cos(a), RT * np.sin(a), TOP - 1) if c else V(0, 0, TOP - 1)
        out.append(lathe(tw, q + (0, 0, 0 if c else 5), Z, 12, PB, mats=[None] * 4 + ['brass']))
        if not c:
            out.append(lathe([(10.4, 0), (9.8, 5.4)], q, Z, 9, PB))
    for a in np.radians((60, 240)):
        u, w = V(np.cos(a), np.sin(a), 0), V(-np.sin(a), np.cos(a), 0)
        out.append(sweep([u * 37 + (0, 0, 46), u * 40 + (0, 0, 56), u * 39.4 + (0, 0, 68), u * 41 + (0, 0, 78), u * 40 + (0, 0, 88), u * 36.4 + (0, 0, 90)], 1, section=rect(-.5, -5, .5, 5), mat='spring_steel', up=u))
    out.append(lathe([(0, 0), (12, 0), (20, 3), (23, 7), (23, 10), (21, 11), (19, 18), (10, 21), (0, 21)], (42, 0, 46), X, 24, ZINC))
    p = join(*out).turn(*T, L.DIST_O)
    q = L.VAC_B + (0, 23, 0)
    pipe = shade(sweep(spline([dist(61, 0, 48), dist(68, 0, 49), q + (0, 5, 0), q - (0, 2, 0)], 3), 3.4, 8, ZINC), 60)
    ln = shade(sweep(spline([dist(-30, -20, 44), dist(-42, -24, 38), dist(-52, -22, 22), dist(-60, -10, 6)], 3), 1.9, 6, 'plastic_black'), 60)
    store.save('distributor', join(p, pipe, ln, nipple(q, -Y, 3.7, 41)), L.DIST_O)


def ignition_coil():
    q = L.COIL
    out = [lathe([(0, -48), (25, -48), (26.5, -46), (26.5, 28), (27.4, 30), (27.4, 35), (26, 36.5)], q, Z, 28, BLACK)]
    out.append(lathe([(26, 36), (25, 40), (14, 44), (11, 48), (10.4, 57), (8, 59), (7.6, 68), (3.4, 68), (3.2, 56), (0, 56)], q, Z, 24, 'plastic_black', mats=[None] * 7 + ['brass'] * 2))
    for x in (16, -16):
        out.append(join(Fa.shank(5, 9, pitch=.8, segs=8, mat='brass').turn(X, -Y, -Z), Fa.nut(6, 10, 4, 1, 'brass')).move(q + (x, 0, 42)))
    out.append(ring([(26.6, -14), (28.4, -14), (28.4, 18), (26.6, 18)], q, Z, 28, ZINC))
    s0 = own('ignition_coil')
    out.append(extrude(round_poly([(-258, 88), (-194, 88), (-194, 160), (-258, 160)], 6, 3), 'y', -102.9, -101.05, .3, holes=[circle((f.seat[0], f.seat[2]), 3.5, 10) for f in s0], mat=ZINC))
    out += [extrude(rect(q[0] + sx * 22 - 1.5, q[1] + 20, q[0] + sx * 22 + 1.5, -102.8), 'z', q[2] - 14, q[2] + 18, .3, mat=ZINC) for sx in (1, -1)]
    out.append(text('12 V', 10, .3, 'plastic_yellow').turn(X, Z, -Y, q + (0, -26.4, -4)))
    store.save('ignition_coil', join(*out), q)


def ignition_leads():
    D = L.PLUG_D
    bt, cb = boot(54), boot(32, 9.6, 8.6, 12)
    out = []
    # lane of each lead: y, z beside the cover, then x, y where it goes down between two runners
    LANE = {1: ((-76, 351), (-1, -87)), 2: ((-83.5, 351), (-8.2, -87)), 3: ((-88, 349), (-4.6, -94.4)), 4: ((-86, 349), (-93, -87)), 5: ((-88, 347), (-100.2, -87)), 6: ((-76, 351), (-96.6, -94.4))}
    UPZ = {1: 218, 2: 226, 3: 210, 4: 210, 5: 226, 6: 218}
    for c in range(1, 7):
        b0 = plug_line(c - 1, L.PLUG_SEAT + 31)
        x, sg = b0[0], -1 if c < 5 else 1                # toward the gap it goes down through
        out.append(bt.along(D, b0))
        e = b0 + D * 52
        (y, z), (gx, gy) = LANE[c]
        pts = [e, e + D * 9, V(x + sg * 9, e[1] - 5, z - 1), V(x + sg * 22, (y + e[1] - 5) / 2, z + .5)]
        n = abs(gx - x)
        if n > 70:
            pts += [V(q, y, z) for q in np.arange(x + sg * 44, gx - sg * 26, sg * 60)]
        pts += [V(gx - sg * min(12, n * .2), (y + gy) / 2, z - 5), V(gx, gy, 330), V(gx, gy, 290), V(gx, gy, 250)]
        w = UPZ[c]
        k = tower(c, TOP + 9)
        o = k + L.DIST_A * 30
        out.append(cb.along(L.DIST_A, k))
        pts += [V(gx * .9 + o[0] * .1, gy - 12, w + 6), V(gx * .5 + o[0] * .5, -140, w - 4), V(gx * .15 + o[0] * .85, (o[1] - 190) / 2, w - 14), o + L.DIST_A * 24 + (0, 0, 10), o + L.DIST_A * 10, o - L.DIST_A * 2]
        out.append(shade(sweep(bends(spline(pts, 4), .6), 3.5, 6, 'plastic_black'), 60))
    for x in (104, -166):
        out.append(extrude(round_poly([(-71, 345), (-90, 345), (-90, 357), (-71, 357)], 3, 2), 'x', x - 3, x + 3, .7, mat='plastic_black'))
    a, b = tower(0, TOP + 14), L.COIL + (0, 0, 58)
    out += [cb.along(L.DIST_A, a), cb.along(Z, b)]
    A = L.DIST_A
    p = [a + A * 28, a + A * 42, a + A * 58 + (-8, 0, 6), a + A * 58 + (-44, 14, 18), V(-168, -196, 218), V(-206, -154, 230), b + (4, -3, 45), b + (0, 0, 36), b + (0, 0, 28)]
    out.append(shade(sweep(bends(spline(p, 4)), 3.5, 6, 'plastic_black'), 60))
    store.save('ignition_leads', join(*out), (-40, -100, 330))


def small_parts():
    save_at('spark_plug_1', plug_piece(light=True), L.FRAME['spark_plug_1'])
    c = V(L.FILTER[0], 112, L.FILTER[1])
    store.save('oil_filter', filter_piece(c), c)
    d = unit(L.DIP1 - L.DIP0)
    store.save('dipstick', dipstick(d, L.DIP1 + d * .5, 474, w=1.7), L.DIP1)


# ---- belt side -------------------------------------------------------------------------------------------------------------------------
FX = L.VBX - 388                                    # the V8's belt runs this much further back


def belt_and_fan():
    store.save('fan_belt', v_belt([(0, 0, L.R_CPUL), (*L.ALT, L.R_APUL), (*L.PUMP, L.R_PPUL)], L.VBX), (L.VBX, 60, 130))
    f = fan(L.PUMP, 416.0 + FX, L.R_FAN, 6, 26, [q.seat[1:] for q in own('cooling_fan')])
    sp = extrude(circle(L.PUMP, 35, 28), 'x', 396.05 + FX, 416 + FX, 0, holes=[circle(L.PUMP, 13, 14)] + [circle(q.seat[1:], 4.6, 8) for q in own('cooling_fan')], mat=ALM)
    store.save('cooling_fan', join(f, sp), (410 + FX, *L.PUMP))


def water_pump():
    py, pz = L.PUMP
    c = V(0, py, pz)
    s = Sdf()
    s.add(cyl(c + (340, 0, 0), c + (367, 0, 0), 51, 45, r=4), k=0)
    for f in own('water_pump'):
        s.add(cyl(V(282, *f.seat[1:]), V(325.8, *f.seat[1:]), 13.2, 12.6, r=1.5), k=4)
    for sy in (1, -1):
        y = sy * L.LEGY
        s.add(ext(hull(((y, 140), 11), ((y, 96), 11)), 'x', 282, 314, r=3), k=6)
        s.add(tube([(298, y, 118), (330, sy * 113, 119), (350, sy * 99, 124), (358, sy * 72, 134), (359, sy * 26, 148)], [20, 19.5, 19, 18.5, 18.5]), k=8)
    s.add(cyl(c + (362, 0, 0), c + (393, 0, 0), 27, 22, r=2), k=7)
    for a in np.radians((30, 90, 150, 210, 270, 330)):
        u = V(0, np.cos(a), np.sin(a))
        s.add(tube([c + u * 20 + (375, 0, 0), c + u * 41 + (365, 0, 0)], 3.4), k=4)
    k = L.STRAP_FIX
    s.add(tube([(353, 32, 184), (350, 46, 194)], [13, 12]), cyl((340.4, *k), (356, *k), 12.5, 11.5, r=1.2), k=6)
    nk = [V(358, 20, 130), V(357, 54, 88), V(353, 84, 60), V(350, 101, 51), V(350, 120, 50)]
    nd = unit(nk[-1] - nk[-2])
    s.add(tube(nk[:4] + [V(350, 104, 50.6)], [23, 21, 19.4, 17.4, 16.4]), k=7)
    s.add(tube([nk[3], nk[4]], 16.2), tube([nk[-1] - nd * 7, nk[-1] - nd * 2], 17), k=2)
    s.cut(tube([nk[1], nk[2], nk[3], nk[4], nk[4] + nd * 30], 12.8), k=1)
    for sy in (1, -1):
        s.cut(tube([(270, sy * L.LEGY, 118), (320, sy * 113.5, 118.5), (340, sy * 107, 121)], 9), k=1)
    cuts = [[slab((230, -160, 60), (E + .6, 160, 220), MILL)], [slab((355, k[0] - 16, k[1] - 15), (370, k[0] + 16, k[1] + 16), MILL)], [lathe([(0, 0), (34, 0), (34, 30), (0, 30)], nk[-1] - nd * .4, nd, 22, MILL)],
            [slab((392, py - 40, pz - 40), (410, py + 40, pz + 40), MILL)], clears('water_pump', 'g_iron', 1.0), taps('water_pump', {'alternator_strap': 4}, skip=[f.id for f in own('cooling_fan')])]
    add = []
    for sy in (1, -1):
        y = sy * L.LEGY
        add.append(extrude(hull(((y, 140), 12.4), ((y, 96), 12.4), n=18), 'x', E + .05, E + .6, 0, holes=[circle((y, 118), 9.4, 14)] + [circle((y, z), 5.6, 8) for z in L.LEGZ], mat='gasket_paper'))
    add.append(lathe([(47, 338.6), (48.4, 339), (48.4, 341.4), (0, 341.4)], c, X, 28, ZINC))
    add.append(lathe([(0, -338.6), (47, -338.6)], c, -X, 28, ZINC))
    add += [screw(c + (338.6, 42 * np.cos(a), 42 * np.sin(a)), -X, 3.4, 1.6) for a in np.radians(np.arange(6) * 60 + 30)]
    add.append(lathe([(9, 392), (9, 403), (33, 405), (34, 406), (34, 414.4), (33, 415), (13, 415), (12.4, 418.5), (0, 419)], c, X, 32, GROUND))
    add += [blind((415.06, *f.seat[1:]), X, 4, 10) for f in own('cooling_fan')]
    g = groove(L.R_PPUL, L.VBX)
    add.append(ring(g + [(53, 419), (50, 416), (46, 411), (34, 410.4), (34, 408), (47, 408.4), (55, 394)], c, X, 44, PAINT, mats=[None, None, GROUND, None, GROUND] + [None] * 10))
    store.save('water_pump', machine('water_pump', s, IRON_, cuts, h=1.7, tris=4600, add=add), c + (325, 0, 0))


def alternator_():
    c = V(L.VBX, *L.ALT)
    ay, az = L.ALT
    py, pz = L.ALT_PIVOT
    up = L.ALT_EAR

    def e_front(s):
        s.add(cyl(c + (-40, 0, 0), c + (-31, 0, 0), 22, 20, r=2), k=5)
        s.add(ext(hull((up, 11.5), ((ay - 34, az + 22), 18)), 'x', 335, 355, r=1), k=2)
        s.add(cyl((341, py, pz), (370, py, pz), 13, r=1.5), k=4)
        s.add(ext(hull(((py, pz), 12), ((ay - 3, az - 40), 22)), 'x', 345, 365, r=2), k=6)

    def e_rear(s):
        s.add(cyl((266, py, pz), (311, py, pz), 13, r=1.5), k=4)
        s.add(ext(hull(((py, pz), 11), ((ay - 3, az - 40), 20)), 'x', 285, 303, r=2), k=6)
        s.add(cyl(c + (-136, 0, 0), c + (-122, 0, 0), 21, 23, r=3), k=5)
    pin = drill((369.2, py, pz), X, 5.5, 130, 0, 20, 'g_alloy', tip=False)
    fr = [[slab((368.95, py - 20, pz - 20), (380, py + 20, pz + 20), ALM), slab((354.6, up[0] - 16, up[1] - 14), (369, up[0] + 14, up[1] + 16), ALM)], [pin], taps('alternator', {'alternator_strap': 4})]
    rr = [[slab((255, py - 20, pz - 20), (267.1, py + 20, pz + 20), ALM)], [pin]]
    store.save('alternator', alternator(c, 56, e_front, e_rear, fr, rr, pul=L.R_APUL), c + (-80, 0, 0))
    k = L.STRAP_FIX
    st = bent_strap(spline([k, (71, 234), (92, 265), (116, 287), (128, 295.5)], 4), 9.4, 355.05, 358.95, slot=((100, 273.5), (121, 290.6), 4.5), holes=[(k, 4.6)])
    store.save('alternator_strap', st, (357, 86, 248))


def thermostat():
    ty, tz = L.THERMO
    c = V(E, ty, tz)
    o = hull(((ty, tz + 36), 12), ((ty, tz), 32), ((ty, tz - 36), 12))
    s = Sdf()
    s.add(ext(o, 'x', 283, E + 11.2, r=1.5), k=0)
    pts = spline([c + (6, 0, 0), c + (25, 0, 6), c + (44, -3, 27), c + (59, -6, 43), c + (73, -7, 48), L.TOP_HOSE], 4)
    d = unit(pts[-1] - pts[-2])
    s.add(tube(pts, np.interp(np.arange(len(pts)), [0, 4, 9, 13, len(pts) - 1], [27, 25, 19, 15, 14.4])), k=5)
    s.add(tube([pts[-1] - d * 7, pts[-1] - d * 2], 15.2), k=2)
    s.cut(tube([pts[0] - (20, 0, 0), pts[0]], 22), k=1)
    s.cut(tube(np.concatenate([pts[3:], [pts[-1] + d * 30]]), 11.4), k=1)
    s.add(cyl(c + (14, 4, 14), c + (18, 7, 31), 11, 10, r=1), k=4)
    cut = [[slab((270, ty - 60, tz - 60), (E + .7, ty + 60, tz + 60), ALM)], [lathe([(0, 0), (30, 0), (30, 25), (0, 25)], pts[-1] - d * .5, d, 18, ALM)], clears('thermostat_housing', 'g_alloy', .9)]
    ga = extrude(offset_poly(ccw(o), .4), 'x', E + .05, E + .7, 0, holes=[circle((ty, tz), 27, 24)], mat='gasket_paper')
    sd = unit(V(4, 3, 17))
    sn = join(hx(19, 8, 0, 'brass'), lathe([(7, 8), (7, 18), (6, 20), (2.4, 20), (2.4, 25), (0, 25)], segs=12, mat='plastic_black')).along(sd, c + (17.9, 6.9, 30.6))
    store.save('thermostat_housing', machine('thermostat_housing', s, ALC, cut, h=1.4, tris=1700, add=[ga, sn]), c)
    store.save('thermostat', thermostat_piece(V(0, 0, 0)).turn(-X, -Y, Z, c), c)


# ---- exhaust ----------------------------------------------------------------------------------------------------------------------------
LY, LZ = L.LOG[1:]
EXH = [(L.EXIT[0], LY, LZ), (L.EXIT[0], LY + 6, LZ - 40), (L.EXIT[0], 152, 110), (L.EXIT[0], 160, 66), tuple(L.EXIT)]


def branch(x):
    q = np.interp(x, [-212, 249], [-196, 214])
    return spline([(x, 70, Z1), (x * .9 + q * .1, 96, Z1 - 3), (x * .4 + q * .6, 118, Z1 - 22), (q, LY - 1, LZ + 8)], 4)


def exhaust_manifold():
    s = Sdf()
    s.add(ext(rect(EX_PAD[:, 0].min() + 2, Z1 - 20, EX_PAD[:, 0].max() - 2, Z1 + 14, 9), 'y', 66, 79, r=1.6), k=0)
    for x in L.PORTE:
        s.add(cyl((x, 66, Z1), (x, 81, Z1), 23.5, 22.5, r=1.5), k=5)
        s.add(tube(branch(x), 21), k=8)
    for f in own('exhaust_manifold'):
        s.add(cyl(V(f.seat[0], 66, f.seat[2]), V(f.seat[0], 82.5, f.seat[2]), 12.4, 11.8, r=1.2), k=4)
    s.add(tube([(214, LY, LZ), (60, LY, LZ), (-100, LY, LZ), (-198, LY, LZ)], [22.5, 24, 26, 22.5]), k=9)
    s.add(tube(EXH, [30, 29, 27, 26, 26]), k=14)
    s.add(placed(ext(hull(((0, 0), 31), ((40, 0), 12.5), ((-40, 0), 12.5)), 'z', -14, 0, r=1.8), L.EXIT, X, z=-Z), k=5)
    for f in own('heat_shield'):
        s.add(cyl(V(f.seat[0], 142, f.seat[2]), V(f.seat[0], 165, f.seat[2]), 11, 9, r=1.2), k=5)
    for x in L.PORTE:
        s.cut(tube(np.concatenate([[(x, 50, Z1)], branch(x)[:9]]), 14.6), k=1)
    s.cut(tube([EXH[2], EXH[3], EXH[4], (L.EXIT[0], 160, 0)], 21), k=1)
    I = 'cast_iron'
    ex, ey, ez = L.EXIT
    cuts = [[slab((-300, 40, 180), (300, L.VEX + .7, 330), MILL)], [slab((ex - 60, ey - 60, ez - 40), (ex + 60, ey + 60, ez + .4), MILL)], [slab((f.seat[0] - 13, 163.2, f.seat[2] - 13), (f.seat[0] + 13, 175, f.seat[2] + 13), MILL) for f in own('heat_shield')],
            [lathe([(0, 0), (REX + .2, 0), (REX + .2, 14), (0, 14)], (x, 80, Z1), -Y, 20, 'g_iron') for x in L.PORTE], clears('exhaust_manifold', 'g_iron', 1.0), taps('exhaust_manifold', {'heat_shield': .8}),
            [drill((ex + x, ey, ez), -Z, 5.5, 24, 0, 10, 'g_iron', tip=False) for x in (40, -40)]]
    add = [extrude(offset_poly(EX_PAD, 1), 'y', L.VEX + .03, L.VEX + .7, 0, holes=[circle((x, Z1), REX + .8, 16) for x in L.PORTE] + [circle((f.seat[0], f.seat[2]), 4.7, 6) for f in own('exhaust_manifold')], mat='gasket_metal')]
    p = machine('exhaust_manifold', s, I, cuts, h=1.9, tris=8000, add=add, rough=2.6)
    store.save('exhaust_manifold', p, (0, 90, 250))


def heat_shield():
    prof = spline(np.array([(99, 296), (115, 300), (133, 296), (148, 285), (157.5, 270), (162.6, 252), (164.1, 234), (164.1, 206), (162.6, 197), (157, 186)], float), 2)
    xs = np.linspace(-226, 236, 52)
    seats = own('heat_shield')
    seg = np.r_[0, np.cumsum(np.linalg.norm(np.diff(prof, axis=0), axis=1))]
    tn = np.gradient(prof, axis=0); tn /= np.linalg.norm(tn, axis=1, keepdims=True)
    nn = np.stack([-tn[:, 1], tn[:, 0]], 1)
    nn = nn if nn[8, 0] > 0 else -nn
    pts = []
    for i, (y, z) in enumerate(prof):
        for x in xs:
            h = sum(2.8 * np.exp(-((x - q) / 6.5) ** 2) for q in (-198, -134, -58, 50, 88, 152, 204)) * np.clip((seg[i] - 10) / 10, 0, 1) * np.clip((seg[-1] - 10 - seg[i]) / 10, 0, 1)
            h -= 4.0 * np.clip((abs(x - 5) - 219) / 12, 0, 1) ** 1.6
            for f in seats:
                g = np.hypot(x - f.seat[0], z - f.seat[2])
                h *= np.clip((g - 9) / 9, 0, 1) if g < 18 and y > 140 else 1
            pts.append((x, y + nn[i, 0] * h, z + nn[i, 1] * h))
    n = len(xs)
    F_ = [[i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j] for i in range(len(prof) - 1) for j in range(n - 1)]
    p = polys(np.array(pts), F_, ALM)
    if (p.fn() @ V(0, 1, .4)).mean() < 0:
        p.t = p.t[:, ::-1]
    p = shell(p, .9)
    p = boolean(p, [lathe([(0, -20), (3.6, -20), (3.6, 20), (0, 20)], f.seat - (0, 1, 0), Y, 12, ALM) for f in seats])
    x = L.EXIT[0]
    p = boolean(p, [extrude(hull(((x, 194), 38), ((x, 150), 38), n=26), 'y', 120, 190, 0, mat=ALM)])          # the pipe comes down through here
    store.save('heat_shield', shade(p, 45), (0, 164, 216))


# ---- below --------------------------------------------------------------------------------------------------------------------------------
def starter():
    F = []
    for f in own('starter'):
        g = copy.copy(f); g.seat = f.seat + (114, 0, 0); F.append(g)
    y, z = L.STARTER
    store.save('starter', starter_piece(y, z, F, (0, -y, -z), roll=88).move((-114, 0, 0)), (-284, y, z))


def oil_pump():
    s = Sdf()
    s.add(cyl((281, 0, 0), (302.5, 0, 0), 46, 44, r=2), k=0)
    s.add(ext([(-71, -66), (71, -66), (71, -40), (46, 2), (-46, 2), (-71, -40)], 'x', 281, 297, r=2), k=6)
    for f in L.F:
        y, z = f.seat[1:]
        if f.part == 'oil_pump':
            s.add(cyl(V(281, y, z), V(298, y, z), 10.5, 9.5, r=1.5), k=4)
        if f.into == 'oil_pump' and f.part == 'timing_cover':
            s.add(cyl(V(281, y, z), V(309, y, z), 9, 7.5, r=1), k=5)
        if f.into == 'oil_pump' and f.part == 'oil_pan':
            s.add(cyl(V(295, y, -66), V(295, y, -44), 9, 7), k=5)
    s.add(cyl((281, 0, 0), (306, 0, 0), 27, 26, r=1.5), k=4)
    s.add(box((284, -17, -70), (304, 17, -36), 5), k=5)                # the suction side stands over the pan's bulge
    s.add(tube([(292, 8, -46), (292, 30, -24)], [10, 9]), k=6)
    s.add(cyl((284, -20, -47), (304.6, -20, -47), 10.6, 10, r=1), k=4)
    s.cut(cyl((268, 0, 0), (288, 0, 0), 38, r=1), k=1)
    cuts = [[slab((250, -90, -90), (E, 90, 90), ALM)], [slab((250, -90, -90), (330, 90, L.RAIL), ALM)], [slab((304.6, -36, -60), (330, 30, 30), ALM)],
            [lathe([(0, 200), (22, 200), (22, 330), (0, 330)], (0, 0, 0), X, 28, 'g_alloy')], [lathe([(0, E), (37.4, E), (37.4, E + 3), (0, E + 3)], (0, 0, 0), X, 32, 'g_alloy')],
            clears('oil_pump', 'g_alloy', .7), taps('oil_pump', {'timing': 6.4, 'oil_pan': 3.6}), [drill((288.6, 0, L.RAIL), -Z, 7.8, 18, 0, 10, 'g_alloy', tip=False)],
            [slab((305.6, sy * 53 - 11, 8), (330, sy * 53 + 11, 32), ALM) for sy in (1, -1)]]
    add = [shade(ring([(16.05, 297), (17.4, 295.5), (22, 295.5), (22, 303.4), (18.6, 304), (17.6, 299.4), (16.6, 299.6)], (0, 0, 0), X, 26, 'rubber'), 50)]
    add.append(extrude(circle((0, 0), 37, 28), 'x', E + .3, E + 2.8, .3, holes=[circle((0, 0), 19, 20)], mat=GROUND))
    add.append(extrude(circle((0, 0), 21.5, 24), 'x', E + 2.6, 293, 0, holes=[ccw(np.concatenate([arc(16.6, -60, 60, 7), arc(16.6, 120, 240, 7)]))], mat='spring_steel'))
    add += [screw(V(E + .35, 31 * np.cos(a), 31 * np.sin(a)), -X, 3.4, .05) for a in np.radians(np.arange(5) * 72 + 20)]
    add.append(hx(17, 8, 10, ZINC).along(X, (304.6, -20, -47)))
    pts = spline([(288.6, 0, -52), (288.6, 0, -70), (284, 0, -84), (264, 0, -100), (244, 0, -122), (222, 0, -148), (198, 0, -164), (190, 0, -170)], 4)
    add.append(shade(sweep(pts, 7.6, 10, ZINC), 60))
    add.append(ring([(7.6, 0), (9, 0), (9, 3), (7.6, 3)], (288.6, 0, L.RAIL - 3.4), Z, 14, ZINC))
    q = V(184, 0, -174)
    add.append(shade(lathe([(0, 6), (14, 6), (34, -8), (36, -10), (36, -17)], q, Z, 24, ZINC)))
    add.append(lathe([(35.6, 0), (0, .3)], q + (0, 0, -15), -Z, 22, 'brass'))
    for k in (-22, -11, 0, 11, 22):
        g = np.sqrt(35.2 ** 2 - k * k); add.append(extrude(rect(-g, k - .6, g, k + .6), 'z', -17, -15.6, 0, mat=ZINC).move(q))
    store.save('oil_pump', machine('oil_pump', s, ALC, cuts, h=1.4, tris=2700, add=add), (297, 0, 0))


if __name__ == '__main__':
    store.run({'intake_manifold': intake_manifold, 'throttle': throttle, 'fuel_side': fuel_side, 'air_cleaner': air_cleaner, 'distributor': distributor, 'ignition_coil': ignition_coil, 'ignition_leads': ignition_leads,
               'small_parts': small_parts, 'belt_and_fan': belt_and_fan, 'water_pump': water_pump, 'alternator': alternator_, 'thermostat': thermostat, 'exhaust_manifold': exhaust_manifold, 'heat_shield': heat_shield,
               'starter': starter, 'oil_pump': oil_pump, 'engine_mount': lambda: moved((L.MX, -10, L.MZ), P8.engine_mount)})
