"""What hangs on the twin. Carburetor, fuel pump, distributor, pumps and starter are the four's in new places; manifolds, air cleaner, alternator, coil and mounts are its own."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import copy
from kit import *
import parts_outside as O4
from i2_core import plug_line, IN, EX

own = lambda p: [f for f in L.F if f.part == p]
fst = lambda i: next(f for f in L.F if f.id == i)
FRONT, BACK, MID = (L.FRONT4, 0, 0), (L.BACK4, 0, 0), (L.MID4, 0, 0)
E = L.FACE
O4.TOWER = [(-247, -13), (-247, 13), (-267, 0)]     # cylinder 1, cylinder 2, coil
UP4 = lambda i, h: O4.tower(i, h) + BACK            # a place on the cap where it stands here


# ---- breathing and fuel ---------------------------------------------------------------------------------------------------------------
def runners():
    cx, cy = L.CARB
    return [spline([(x, -70, 212), (x, -92, 214), (x * .5 + cx * .5 + s * 7, -120, 222), (cx + s * 9, -146, 234)], 4) for x, s in ((22.5, 1), (-22.5, -1))]


def intake_manifold():
    cx, cy = L.CARB
    s = Sdf()
    s.add(ext(rect(cx - 42, cy - 25, cx + 36, cy + 28, 14), 'z', 214, 256, r=9), k=0)
    s.add(ext(IN, 'y', -78.5, -62, r=1.5), k=4)
    for p in runners():
        s.add(tube(p, 18.6), k=9)
    s.add(ext(rect(cx - 38, cy - 38, cx + 38, cy + 38, 10), 'z', 250, 266, r=1.5), k=5)
    s.add(ext([(-76, 226), (-76, 200), (-108, 206), (-138, 222), (-138, 236)], 'x', 14, 18.6, r=1.4), k=4)        # web below the runners
    s.add(cyl((cx, cy, 220), (cx, cy, 206), 15, 13), k=4)
    q = L.VAC_A
    s.add(cyl((q[0], cy - 14, q[2]), (q[0], q[1] + 3, q[2]), 10, 8), k=5)
    s.cut(ext(rect(cx - 36, cy - 19, cx + 30, cy + 22, 12), 'z', 220, 249, r=7), k=1)
    for p in runners():
        s.cut(tube(np.concatenate([[(p[0][0], -50, 212)], p]), 15), k=1)
    s.cut(cyl((cx, cy, 236), (cx, cy, 290), 19, r=.5), k=1)
    cuts = [[slab((-200, -67.05, 150), (200, -40, 300), ALM)], [slab((-60, -200, 262), (100, -100, 300), ALM)], [lathe([(0, 0), (19.4, 0), (19.4, 20), (0, 20)], (cx, cy, 250), Z, 28, 'g_alloy')],
            [lathe([(0, 0), (15.6, 0), (15.6, 14), (0, 14)], (x, -72, 212), Y, 24, 'g_alloy') for x in (22.5, -22.5)], clears('intake_manifold', 'g_alloy', .9)]
    add = [Fa.shank(8, 30, pitch=1.25).turn(X, -Y, -Z, V(*f.seat[:2], 260)) for f in own('carburetor')]
    add += [nipple(V(q[0], q[1] + 4, q[2]), -Y, 3.7, 24), lathe([(8, 0), (8, 3), (6, 4), (3.7, 4)], V(q[0], q[1] + 4, q[2]), -Y, 6, 'brass')]
    add.append(extrude(offset_poly(ccw(IN), .5), 'y', -67.02, -66.05, 0, holes=[circle((x, 212), 16.4, 20) for x in (22.5, -22.5)] + [circle((f.seat[0], f.seat[2]), 4.6, 8) for f in own('intake_manifold')], mat='gasket_paper'))
    store.save('intake_manifold', machine('intake_manifold', s, ALC, cuts, h=1.35, tris=3800, add=add), (0, -110, 230))


FUEL_WAY = [(-4, -112, -23), (-4, -113, -44), (0, -121, -90), (4, -129, -134), (5, -130, -160), (3, -130, -173), (-3, -130, -177.6), (-16, -130, -178)]      # from the middle of the pump down past the starter
FUEL_TAIL = [(-7, -130, -177.9), (-26, -130, -177.7), (-50, -130, -178.6), (-74, -130, -183)]                                                                # and the hose from there to L.FUEL


def air_cleaner():
    c = V(*L.CARB, 0)
    R, P_ = L.R_AIR, PAINT
    a_ = R - 26                                         # where the pressed bottom starts to rise
    b = ring([(31.5, 351), (31.5, 353), (52, 353), (54.6, 354.6), (a_ + 10, 354.6), (R - 6, 358), (R - 1, 366), (R, 394), (R + 2.4, 396.5), (R + 3, 395.6), (R + 1.2, 393.4), (R + .2, 365.6), (R - 5.2, 357), (a_ + 10.6, 353.2), (55.6, 353.2), (53, 351.4)], c, Z, 56, P_)
    ang = np.radians(-28)
    u = V(np.cos(ang), np.sin(ang), 0); w = V(-np.sin(ang), np.cos(ang), 0)
    ov = np.array([(12.5 * np.sin(t), 21 * np.cos(t)) for t in np.linspace(0, 2 * np.pi, 36, endpoint=False)])
    pts = [c + u * (R - 8) + (0, 0, 378), c + u * (R + 10) + (0, 0, 378), c + u * (R + 34) + (0, 0, 377), c + u * (R + 62) - w * 3 + (0, 0, 373)]
    sn = join(sweep(pts, 1, section=ov, mat=P_, caps=False, up=Z), sweep(pts, 1, section=ov * .92, mat=P_, caps=False, up=Z))
    k = len(sn.t) // 2
    sn.t[k:] = sn.t[k:, ::-1]; sn.n = None; sn = shade(sn, 50)
    e, d = pts[-1], unit(pts[-1] - pts[-2])
    U = unit(np.cross(d, w) * -1)
    lip = sweep([e + U * 12.4 * np.sin(t) + np.cross(U, d) * 21 * np.cos(t) for t in np.linspace(0, 2 * np.pi, 36, endpoint=False)], 1.7, 8, P_, closed=True)
    b = shade(boolean(b, O4.polys_box(ov * .92, c + u * (R - 18) + (0, 0, 378), Z, np.cross(u, Z), u, 30, P_)), 40)
    out = [b, sn, shade(lip, 60)]
    out += [ring([(3.4, 353), (10, 353), (10, 355.4), (9, 356), (3.4, 356)], V(*f.seat[:2], 0), Z, 16, ZINC) for f in own('air_box')]
    out.append(ring([(28.6, 350.2), (33.5, 350.2), (33.5, 351.6), (31.4, 352), (31.4, 354), (34, 354.4), (34, 356), (28.8, 356)], c, Z, 32, 'rubber'))
    out += [extrude(rect(-34, -5, 34, 5, 2), 'z', 356.4, 358, .3, mat=ZINC).move(c), Fa.shank(6, 62, pitch=1, segs=10).move(c + (0, 0, 420)), Fa.nut(6, 10, 5, 1).move(c + (0, 0, 358))]
    store.save('air_box', join(*out), c + (0, 0, 354))
    r = lambda q: R + q
    lid = [(r(4), 393), (r(4.8), 394), (r(4.6), 399), (r(1.6), 404.4), (r(-9), 406.5), (r(-13), 409.4), (54, 410), (50, 412.4), (30, 413), (24, 412), (8, 412), (3.6, 412.4), (3.6, 413.9), (9, 413.8), (24.4, 413.6), (30, 414.6), (51, 414), (55, 411.6), (r(-12.4), 411), (r(-8), 408), (r(2.6), 405.6), (r(6), 399.4), (r(6.2), 393.6), (r(5.2), 392.2)]
    lb = extrude(rect(-19, -7, 19, 7, 1.5), 'z', 411.1, 411.5, .1, mat='steel_chrome').move(c + (0, 64, 0))
    store.save('air_box_lid', join(outward(shade(lathe(lid, c, Z, 56, P_, closed=True), 40)), lb, text('NO MATCHES', 4.2, .15, BLACK).move(c + (0, 63, 411.6))), c + (0, 0, 403))
    n, r1 = 44, R - 14
    t = np.arange(2 * n) * np.pi / n
    rr = np.where(np.arange(2 * n) % 2 == 0, r1 - 3.5, r1 - 14)
    zz = extrude(np.stack([rr * np.cos(t), rr * np.sin(t)], 1) + c[:2], 'z', 361, 403, 0, holes=[circle(c[:2], 57, 44)], mat='filter_paper')
    rg = [ring([(54, a), (r1 - 1.6, a), (r1, a + 1.6), (r1, b_ - 1.6), (r1 - 1.6, b_), (54, b_), (52.6, b_ - 1.6), (52.6, a + 1.6)], c, Z, 40, 'plastic_yellow') for a, b_ in ((359, 366), (400, 408.4))]
    store.save('air_filter', join(zz, *rg), c + (0, 0, 383))


def vacuum_hose():
    a, b = L.VAC_A, L.VAC_B
    p = [b, b - (0, 14, 0), b - (0, 28, 1), V(-134, -128, 286), V(-124, -160, 254), V(-92, -196, 232), V(-44, -219, 226), V(-6, -226, 230), a - (0, 30, 1), a - (0, 14, 0), a]
    store.save('vacuum_hose', hose(p, 6.4, 5, 10, 2.5), (-60, -200, 240))


# ---- spark -----------------------------------------------------------------------------------------------------------------------------
def ignition_leads():
    D = L.PLUG_D
    bt = lathe([(4.6, 12), (4.6, 0), (9, 0), (9.3, 1), (9.3, 5), (8.6, 6.4), (8.2, 34), (6.2, 38), (5.4, 52), (3.4, 54)], segs=14, mat='rubber')
    cb = lathe([(7.5, 14), (7.5, 0), (9.6, 0), (9.6, 4), (8.6, 5.6), (8.4, 17), (5.6, 21), (4.8, 31), (3.4, 32)], segs=14, mat='rubber')
    out = []
    for c, (y, z) in enumerate(((94, 330), (85, 322))):
        b0 = plug_line(c, L.PLUG_SEAT + 31)
        out.append(bt.along(D, b0))
        e, x = b0 + D * 50, L.PLUGX[c]
        k = UP4(1 - c, 40)                              # the farther tower for the farther cylinder
        out.append(cb.along(D, k))
        top = k + D * 28
        pts = [e, e + D * 12, e + D * 21 + (-7, 0, 1), V(x - 26, y + 2, z + 2), V(x - 46, y, z)] + ([V(-48, y + 1, z + 1)] if c == 0 else [])
        pts += [V(-98, y, z + 5), V((-125 + top[0]) / 2, max(y - 3, top[1] + 6), z + 27), top + D * 20 + (6, 2, 0), top + D * 9, top]
        out.append(shade(sweep(bends(spline(pts, 5), .2), 3.5, 8, 'plastic_black'), 60))
    k = UP4(2, 40); top = k + D * 28
    q = L.COIL + (0, 0, 58)
    out += [cb.along(D, k), cb.along(Z, q)]
    pts = [top, top + D * 10, top + D * 26 + (-3, 2, 0), V(-196, 98, 366), V(-184, 121, 336), V(-157, 126, 296), q + (0, 1, 50), q + (0, 0, 38), q + (0, 0, 28)]
    out.append(shade(sweep(bends(spline(pts, 5), .2), 3.5, 8, 'plastic_black'), 60))
    out.append(extrude(round_poly([(77, 314), (99, 317), (101, 338), (80, 334)], 3, 3), 'x', -63, -57, .7, mat='plastic_black'))           # comb
    store.save('ignition_leads', join(*out), (-40, 90, 320))


def ignition_coil():
    q = L.COIL
    out = [lathe([(0, -48), (25, -48), (26.5, -46), (26.5, 28), (27.4, 30), (27.4, 35), (26, 36.5)], q, Z, 36, BLACK)]
    out.append(lathe([(26, 36), (25, 40), (14, 44), (11, 48), (10.4, 57), (8, 59), (7.6, 68), (3.4, 68), (3.2, 56), (0, 56)], q, Z, 28, 'plastic_black', mats=[None] * 7 + ['brass'] * 2))
    for x in (16, -16):
        out.append(join(Fa.shank(5, 9, pitch=.8, segs=9, mat='brass').turn(X, -Y, -Z), Fa.nut(6, 10, 4, 1, 'brass')).move(q + (x, 0, 42)))
    out.append(ring([(26.6, -14), (28.4, -14), (28.4, 18), (26.6, 18)], q, Z, 36, ZINC))
    y = q[1] - 28.4
    out.append(extrude(round_poly([(q[0] - 28, 86), (q[0] + 28, 86), (q[0] + 28, 178), (q[0] - 28, 178)], 7, 4), 'y', y - 2.0, y, .3, holes=[circle((f.seat[0], f.seat[2]), 3.5, 12) for f in own('ignition_coil')], mat=ZINC))
    out.append(slab((q[0] - 9, y - .3, q[2] - 14), (q[0] + 9, y + 3, q[2] + 18), ZINC))
    out.append(text('12 V', 10, .3, 'plastic_yellow').turn(-X, Z, Y, q + (0, 26.4, -4)))
    store.save('ignition_coil', join(*out), q)


def plugs_filter_dipstick():
    save_at('spark_plug_1', plug_piece(), L.FRAME['spark_plug_1'])
    c = V(L.FILTER[0], 88, L.FILTER[1])
    f = filter_piece(V(0, 0, 0))
    f = Piece(f.v * [.78, .86, .78], f.t, f.m, f.n)
    store.save('oil_filter', f.move(c + (0, .4, 0)), c)
    d = unit(L.DIP1 - L.DIP0)
    store.save('dipstick', dipstick(d, L.DIP1 + d * .5, 420, up=X), L.DIP1)


# ---- belt side -------------------------------------------------------------------------------------------------------------------------
def fan_belt():
    store.save('fan_belt', v_belt([(0, 0, L.R_CPUL), (*L.ALT, L.R_APUL), (*L.PUMP, L.R_PPUL)], L.VBX), (L.VBX, 30, 130))


def alternator_():
    c = V(L.VBX, *L.ALT)
    ay, az = L.ALT
    py, pz = L.ALT_PIVOT
    up = L.ALT_EAR

    def e_front(s):
        s.add(cyl(c + (-40, 0, 0), c + (-31, 0, 0), 20, 18, r=2), k=5)
        s.add(ext(hull((up, 11), ((ay - 20, az + 26), 17)), 'x', 92, 106, r=1.5), k=4)
        s.add(cyl((98.4, py, pz), (121, py, pz), 13, r=1.5), k=4)
        s.add(ext(hull(((py, pz), 12), ((ay - 26, az - 26), 19)), 'x', 99, 113, r=2), k=6)

    def e_rear(s):
        s.add(cyl((50, py, pz), (71.6, py, pz), 13, r=1.5), k=4)
        s.add(ext(hull(((py, pz), 11), ((ay - 26, az - 26), 18)), 'x', 54, 68, r=2), k=6)
        s.add(cyl(c + (-136, 0, 0), c + (-122, 0, 0), 20, 21, r=3), k=5)
    pin = drill((120.2, py, pz), X, 5.5, 90, 0, 20, 'g_alloy', tip=False)
    fr = [[slab((119.95, py - 20, pz - 20), (130, py + 20, pz + 20), ALM), slab((80, py - 15, pz - 15), (98.5, py + 15, pz + 15), ALM), slab((105.6, up[0] - 14, up[1] - 13), (118, up[0] + 14, up[1] + 14), ALM)], [pin], taps('alternator', {'alternator_strap': 4.4})]
    rr = [[slab((71.5, py - 15, pz - 15), (90, py + 15, pz + 15), ALM)], [pin]]
    store.save('alternator', alternator(c, L.R_ALT, e_front, e_rear, fr, rr, pul=L.R_APUL), c + (-80, 0, 0))
    k = V(*L.STRAP_FIX, 0)[:2]
    u = np.array(L.ALT_EAR) - k; u /= np.linalg.norm(u)
    e = np.array(L.ALT_EAR)
    st = bent_strap(spline([k, k + u * 26 + [-3, 2], k + u * 52 + [-2, 1], e, e + u * 11], 4), 9, 106.05, 109.95, slot=(e - u * 17, e + u * 5, 4.4), holes=[(k, 4.6)])
    sp = ring([(4.5, 97.6), (8.6, 97.6), (8.6, 106), (4.5, 106)], V(0, *k), X, 16, ZINC)
    store.save('alternator_strap', join(st, sp), (108, *((k + e) / 2)))


# ---- exhaust ----------------------------------------------------------------------------------------------------------------------------
def pipes():
    return [spline([(s * 57.5, 68, 212), (s * 57, 90, 211), (s * 49, 110, 202), (s * 29, 125, 174), (s * 10, 130, 142), (s * 3, 130, 118)], 4) for s in (1, -1)]


def exhaust_manifold():
    s = Sdf()
    ex, ey, ez = L.EXIT
    for i, o in enumerate(EX):
        s.add(ext(o, 'y', 62, 78.5, r=1.5), k=0)
    for p in pipes():
        s.add(tube(p, 18.6), k=8)
    s.add(tube([(0, ey, 150), (0, ey, 100), (0, ey, ez + 6)], [26, 25, 24]), k=9)
    s.add(tube([(38, 84, 207), (-38, 84, 207)], 5.5), k=6)                                                # bridge that holds both flanges
    s.add(ext(hull(((ex, ey), 30), ((ex, ey + 36), 12), ((ex, ey - 36), 12)), 'z', ez - 2, ez + 11, r=1.8), k=4)
    for f in own('heat_shield'):
        s.add(cyl(f.seat - (0, 34 if f.seat[2] < 190 else 60, 0), f.seat + (0, 1, 0), 9.5, 7.5), k=5)
    for p in pipes():
        s.cut(tube(np.concatenate([[(p[0][0], 50, 212)], p]), 14.4), k=1)
    s.cut(tube([(0, ey, 150), (0, ey, 30)], [20, 20]), k=1)
    I = 'cast_iron'
    cuts = [[slab((-200, 40, 150), (200, 67.05, 260), MILL)], [slab((-80, 60, 0), (80, 200, ez + .4), MILL)], [slab((f.seat[0] - 12, f.seat[1] - .8, f.seat[2] - 12), (f.seat[0] + 12, 175, f.seat[2] + 12), MILL) for f in own('heat_shield')],
            [lathe([(0, 0), (14.8, 0), (14.8, 12), (0, 12)], (x, 74, 212), -Y, 24, 'g_iron') for x in (57.5, -57.5)], clears('exhaust_manifold', 'g_iron', .9), taps('exhaust_manifold', {'heat_shield': .8}),
            [drill((ex, ey + y, ez), -Z, 5.0, 24, 0, 12, 'g_iron', tip=False) for y in (36, -36)]]
    add = [extrude(offset_poly(ccw(o), .4), 'y', 66.05, 67.02, 0, holes=[circle((sg * 57.5, 212), 15.4, 20)] + [circle((f.seat[0], f.seat[2]), 4.7, 8) for f in own('exhaust_manifold') if f.seat[0] * sg > 0], mat='gasket_metal') for o, sg in zip(EX, (1, -1))]
    store.save('exhaust_manifold', machine('exhaust_manifold', s, I, cuts, h=1.45, tris=5600, add=add), (0, 100, 170))


def heat_shield():
    prof = spline(np.array([(93, 238.5), (112, 242), (132, 240), (147, 232), (154.4, 219), (156, 205), (156, 180), (157, 169), (160, 160)], float), 2)
    xs = np.linspace(-76, 28, 38)
    seats = [f.seat for f in own('heat_shield')]
    seg = np.r_[0, np.cumsum(np.linalg.norm(np.diff(prof, axis=0), axis=1))]
    tn = np.gradient(prof, axis=0); tn /= np.linalg.norm(tn, axis=1, keepdims=True)
    nn = np.stack([-tn[:, 1], tn[:, 0]], 1)
    nn = nn if nn[4, 0] > 0 else -nn
    pts = []
    for i, (y, z) in enumerate(prof):
        for x in xs:
            h = sum(2.6 * np.exp(-((x - q) / 6) ** 2) for q in (-36, -4)) * np.clip((seg[i] - 12) / 10, 0, 1) * np.clip((seg[-1] - 12 - seg[i]) / 10, 0, 1)
            h -= 4.0 * np.clip((abs(x + 24) - 40) / 12, 0, 1) ** 1.6
            for q in seats:
                g = np.hypot(x - q[0], z - q[2])
                h *= np.clip((g - 9) / 9, 0, 1) if g < 18 and y > 140 else 1
            pts.append((x, y + nn[i, 0] * h, z + nn[i, 1] * h))
    n = len(xs)
    p = polys(np.array(pts), [[i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j] for i in range(len(prof) - 1) for j in range(n - 1)], ALM)
    if (p.fn() @ V(0, 1, .4)).mean() < 0:
        p.t = p.t[:, ::-1]
    p = boolean(shell(p, .9), [lathe([(0, -20), (3.6, -20), (3.6, 20), (0, 20)], q - (0, 1, 0), Y, 14, ALM) for q in seats])
    store.save('heat_shield', shade(p, 45), (-17, 150, 200))


# ---- below --------------------------------------------------------------------------------------------------------------------------------
def starter():
    F = []
    for f in own('starter'):
        g = copy.copy(f); g.seat = f.seat - BACK; F.append(g)
    y, z = L.STARTER
    store.save('starter', starter_piece(y, z, F, (0, -y, -z), roll=16).move(BACK), (-90, y, z))


def mount(i):
    f1, f2, foot = own(f'engine_mount_{i}')
    s_ = 1 if i == 1 else -1
    q = L.FOOT * [1, s_, 1]
    xm = (f1.seat[0] + f2.seat[0]) / 2
    s = Sdf()
    a, b = f1.seat[0], f2.seat[0]
    y = lambda v: s_ * v
    s.add(ext(rect(a - 15, L.MZ - 14, b + 15, L.MZ + 14, 7), 'y', *sorted((y(91), y(102))), r=1.8), k=0)
    way = [V(xm, y(97), L.MZ - 3), V(xm + (2 if i == 1 else 0), y(122), L.MZ - 3), V((xm + q[0]) / 2 + (13 if i == 1 else 0), y(150), L.MZ - 4), q + (0, 0, 11)]
    way = spline(way, 4)
    for u, v in zip(way[:-1], way[1:]):                  # flat arm with a rib standing under it
        s.add(placed(box((-3, -16, -5), (np.linalg.norm(v - u) + 3, 16, 5), 2.5), u, unit(v - u), z=Z), k=3)
        s.add(placed(box((-3, -3.4, -13), (np.linalg.norm(v - u) + 3, 3.4, 13 if v[1] * s_ < 128 else 5), 2.5), u, unit(v - u), z=Z), k=3)
    s.add(cyl(q, q + (0, 0, 16), 22, 20.5, r=2), k=5)
    cuts = [[slab((-60, min(y(60), y(92.05)), -90), (140, max(y(60), y(92.05)), 60), MILL)], [slab((q[0] - 40, q[1] - 40, -70), (q[0] + 40, q[1] + 40, -29.9), MILL), slab(q + (-14, -14, 14), q + (14, 14, 40), MILL)],
            clears(f'engine_mount_{i}', 'g_iron', .9)]
    p = machine('engine_mount', s, RAW, cuts, h=1.45, tris=2000)
    st = [Fa.shank(10, 40, pitch=1.5).move(q + (0, 0, 27)), ring([(5.4, 14), (12, 14), (12, 16), (5.4, 16)], q, Z, 20, ZINC)]
    foot.seat = q + (0, 0, 16)
    store.save(f'engine_mount_{i}', join(p, *st), (xm, y(102), L.MZ))


for i_ in (1, 2):                                       # the nuts stand on a washer
    fst(f'engine_mount_{i_}_3').seat = L.FOOT * [1, 1 if i_ == 1 else -1, 1] + [0, 0, 16]

if __name__ == '__main__':
    mid = lambda f, **k: lambda: moved(MID, f, **k)
    c4 = dict(CARB=(0.0, -150.0), FUELP=(-80.0, 282.0))

    PW = [(198, 8, -10), (198, 20, -34), (204, 31, -54), (214, 39, -59), (220, 46, -58), (220, 55, -58)]
    TW = [(-20, 4, 2), (-27, 24, 6), (-27, 46, 10), (-20, 66, 20), (-11, 82, 38), (-7, 97, 52), (-3, 106, 55), (-2, 115, 55)]
    PK = [(172, 62, -68), (150, 56, -72), (126, 44, -86), (110, 30, -101), (104, 24, -108)]
    store.run({'intake_manifold': intake_manifold, 'carburetor': mid(O4.carburetor, **c4), 'fuel_pump': mid(lambda: O4.fuel_pump(FUEL_WAY, FUEL_TAIL), **c4), 'air_cleaner': air_cleaner, 'vacuum_hose': vacuum_hose,
               'distributor': lambda: moved(BACK, O4.distributor), 'ignition_leads': ignition_leads, 'ignition_coil': ignition_coil, 'small_parts': plugs_filter_dipstick, 'fan_belt': fan_belt,
               'water_pump': lambda: moved(FRONT, lambda: O4.water_pump(PW), flip=True, PUMP=(-L.PUMP[0], L.PUMP[1])), 'alternator': alternator_,
               'thermostat': lambda: moved(BACK, lambda: O4.thermostat(TW, 16), flip=True, THERMO=(-L.THERMO[0], L.THERMO[1]), FACE=178.0), 'exhaust_manifold': exhaust_manifold, 'heat_shield': heat_shield, 'starter': starter,
               'oil_pump': lambda: moved(FRONT, lambda: O4.oil_pump(PK), flip=True), 'engine_mount': lambda: (mount(1), mount(2))})
