"""Everything that hangs off the outside: oil pump, water pump, alternator, starter, intake and exhaust side, ignition."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
from parts_rotating import arc, gear, coil
from parts_core import plug_line
import fasteners as Fa

ALC, ALM = 'alloy_cast', 'alloy_machined'
D = getattr(L, 'PLUG_D', Y)   # the V8 borrows shapes from here and has plugs in two directions
W = np.cross(X, D)            # across the plug direction


def fst(i):
    return next(f for f in L.F if f.id == i)


def screw(p, d, r=3.2, h=2, mat='steel_zinc', cross=False):
    """Small fixed screw head with its slot."""
    s = lathe([(0, -4), (r, -4), (r, h * .5), (r * .7, h), (0, h)], segs=10, mat=mat)
    s = boolean(s, slab((-r - 1, -.45, h * .35), (r + 1, .45, h + 2), 'steel_black'))
    return shade(s).along(d, p)


def nipple(p, d, r=4, ln=18, mat='steel_zinc', bore=2.2):
    return shade(lathe([(r, -4), (r, ln - 5), (r + .9, ln - 4), (r - .3, ln), (bore, ln), (bore, 0)], p, d, 12, mat, closed=False))


# ---- oil pump ------------------------------------------------------------------------------------------------------
PICKUP = [(120, 62, -68), (0, 62, -68), (-40, 60, -70), (-62, 46, -92), (-75, 26, -108)]


def oil_pump(way=PICKUP):
    """way: where its pickup pipe runs, the last point is over the strainer."""
    s = Sdf()
    q = V(way[-1][0], way[-1][1] - 2, 0)
    s.add(cyl((174, 0, 0), (195.5, 0, 0), 46, 44, r=2), k=0)
    s.add(ext([(-70, -56), (70, -56), (68, -28), (44, 4), (-44, 4), (-68, -28)], 'x', 174, 190, r=2), k=6)
    for f in L.F:
        if f.part == 'oil_pump':
            s.add(cyl(V(174, *f.seat[1:]), V(191, *f.seat[1:]), 10.5, 9.5, r=1.5), k=4)
        if f.into == 'oil_pump' and f.part == 'timing_cover':
            s.add(cyl(V(174, *f.seat[1:]), V(202, *f.seat[1:]), 9, 7.5, r=1), k=5)
        if f.into == 'oil_pump' and f.part == 'oil_pan':
            s.add(cyl(V(188, f.seat[1], -56), V(188, f.seat[1], -34), 9, 7), k=5)
    s.add(cyl((174, 0, 0), (199, 0, 0), 27, 26, r=1.5), k=4)
    s.add(tube([(184, 26, -20), (184, 56, -46)], [11, 11]), k=6)
    s.add(tube([(186, -30, -40), (186, 6, -40), (186, 30, -30)], [9, 9, 8]), k=6)     # relief valve housing
    s.add(cyl((189.5, -56, -40), (189.5, -24, -40), 11, r=1.5), k=4)
    s.add(box((176, 44, -56), (203, 86, -43), 2.5), k=4)               # foot over the pan's bulge, the pickup is bolted up into it
    s.cut(cyl((160, 0, 0), (181, 0, 0), 38, r=1), k=1)
    cuts = [[slab((150, -90, -90), (178, 90, 90), ALM)], [slab((150, -90, -90), (230, 90, L.RAIL), ALM)], [slab((197.6, -30, -30), (230, 30, 30), ALM)],
            [lathe([(0, 100), (22, 100), (22, 230), (0, 230)], (0, 0, 0), X, 28, 'g_alloy')], [lathe([(0, 178), (37.4, 178), (37.4, 181), (0, 181)], (0, 0, 0), X, 32, 'g_alloy')],
            clears('oil_pump', 'g_alloy', .7), taps('oil_pump', {'timing': 6.4, 'oil_pan': 3}), [drill((184.5, 63, L.RAIL), -Z, 6.4, 16, 0, tip=False)],
            [slab((199, 44, 8), (230, 62, 32), ALM), slab((199, -62, 8), (230, -44, 32), ALM)]]
    add = [shade(lathe([(16.05, 190), (17.4, 188.5), (22, 188.5), (22, 196.4), (18.6, 197), (17.6, 192.4), (16.6, 192.6)], (0, 0, 0), X, 28, 'rubber', closed=True), 50)]
    # back: cover plate with countersunk screws, inner rotor behind it
    add.append(extrude(circle((0, 0), 37, 32), 'x', 178.3, 180.8, .3, holes=[circle((0, 0), 19, 22)], mat='steel_bare'))
    add.append(extrude(circle((0, 0), 21.5, 26), 'x', 180.6, 186, .3, holes=[ccw(np.concatenate([arc(16.6, -60, 60, 9), arc(16.6, 120, 240, 9)]))], mat='spring_steel'))
    for a in np.radians(np.arange(5) * 72 + 20):
        add.append(screw(V(178.35, 31 * np.cos(a), 31 * np.sin(a)), -X, 3.4, .05))
    add.append(Fa.hexhead(17, 9, 10, 'steel_zinc').along(-Y, (189.5, -56, -40)))
    # pickup: along the side of the pan, then down to the strainer
    pts = spline([(184.5, 63, -44), (184.5, 63, -58), (176, 63, -67)] + list(way), 4)
    add.append(sweep(pts, 6.0, 10, 'steel_zinc'))
    add.append(lathe([(5.8, 0), (8.6, 0), (8.6, 3), (5.8, 3)], (184.5, 63, L.RAIL - 3.4), Z, 14, 'steel_zinc', closed=True))
    cup = lathe([(0, 2), (12, 2), (26, -7), (28, -9), (28, -14.5), (26.6, -14.5), (26.6, -9)][::-1], q - (0, 0, 108), Z, 24, 'steel_zinc')
    grid = []
    for k in (-14, -7, 0, 7, 14):
        g = np.sqrt(26.6 ** 2 - k * k); grid.append(extrude(rect(-g, k - .5, g, k + .5), 'z', -122.4, -121.2, 0, mat='steel_zinc').move(q))
    gz = lathe([(26.8, 0), (0, .3)], q - (0, 0, 121.4), -Z, 24, 'brass')
    add += [shade(cup), gz] + grid
    p = machine('oil_pump', s, ALC, cuts, h=1.3, tris=2500, add=add)
    store.save('oil_pump', p, (190, 0, 0))


# ---- water pump ----------------------------------------------------------------------------------------------------
def water_pump(way=((198, 12, -2), (200, 40, 2), (200, 82, 9))):
    """way: the inlet pipe, from the shaft (x along the crank, y and z from the shaft)."""
    py, pz = L.PUMP
    way = [c_ * V(1, 1, 1) for c_ in np.array(way, float)]
    c = V(0, py, pz)
    s = Sdf()
    o = ears((py, pz), 43, [f.seat[1:] for f in L.F if f.part == 'water_pump'], 10.5, n=6)
    s.add(ext(o, 'x', 174, 187.2, r=1.4), k=0)
    s.add(cyl(c + (180, 0, 0), c + (204, 0, 0), 30, 21, r=3), k=6)
    s.add(cyl(c + (190, 0, 0), c + (222, 0, 0), 18.5, 17.5, r=1.5), k=4)
    for a in np.radians((20, 100, 170, 240, 310)):
        u = V(0, np.cos(a), np.sin(a))
        s.add(tube([c + u * 15 + (207, 0, 0), c + u * 40 + (186, 0, 0)], 3), k=4)
    q = c + way[-1]; pd = unit(way[-1] - way[-2])
    s.add(tube([c + w for w in way], [17] * (len(way) - 1) + [16]), k=7)
    s.add(tube([q - pd * 10.2, q - pd * 4.1], 17.6), k=2)
    s.cut(tube([c + way[0] + (0, 4, 1)] + [c + w for w in way[1:-1]] + [q - pd * 12.2], 12.6), k=1)
    s.cut(cyl(c + (150, 0, 0), c + (182, 0, 0), 31, r=2), k=1)
    cuts = [[slab((150, 0, 0), (178, 260, 260), ALM)], [lathe([(0, 0), (24, 0), (24, 25), (0, 25)], q - pd * 1.5, pd, 18, ALM)], [lathe([(0, -30), (13.2, -30), (13.2, 5), (0, 5)], q, pd, 20, 'g_alloy')], [slab((221, 60, 70), (240, 130, 140), ALM)], clears('water_pump', 'g_alloy', .9)]
    add = []
    imp = []
    for k in range(7):
        a0 = k * 2 * np.pi / 7
        r = np.linspace(11, 29.5, 5); a = a0 - (r - 11) / 26
        o1 = np.stack([r * np.cos(a), r * np.sin(a)], 1)
        th = np.stack([-np.sin(a), np.cos(a)], 1) * 1.3
        imp.append(extrude(ccw(np.concatenate([o1 + th, (o1 - th)[::-1]])) + [py, pz], 'x', 156, 173, 0, mat='iron_raw'))
    add += imp
    add.append(lathe([(0, 156), (8, 156), (11, 160), (12, 170), (30, 172.6), (30, 175), (0, 175)], c, X, 24, 'iron_raw'))
    # pressed pulley on its hub, V groove, bearing nose
    add.append(lathe([(0, 236.5), (6, 236.5), (8, 235), (8, 224), (15, 224), (15, 221)][::-1], c, X, 18, 'steel_bare'))
    add.append(lathe([(8, 228), (24, 228), (28, 230), (30, 236.6), (38, 237.4), (38.5, 235.6), (46.5, 231.6), (47.4, 232.2), (47.4, 233.2), (40.2, 236.8), (40.2, 239.4), (47.4, 243), (47.4, 244), (46.5, 244.6), (38.5, 240.8), (38, 239.4), (29.5, 239), (26.4, 231.4), (23.6, 229.8), (8, 229.8)],
                     c, X, 36, 'steel_painted', closed=True, mats=[None] * 8 + ['steel_bare'] * 3 + [None] * 9))
    for a in np.radians((45, 165, 285)):
        add.append(Fa.hexhead(8, 4, 5, 'steel_zinc').along(X, c + (229.6, 15.5 * np.cos(a), 15.5 * np.sin(a))))
    add.append(extrude(offset_poly(ccw(o), .3), 'x', 177.6, 178.45, 0, holes=[circle((py, pz), 32, 24)], mat='gasket_paper'))
    p = machine('water_pump', s, ALC, cuts, h=1.4, tris=2100, add=add)
    store.save('water_pump', p, c + (200, 0, 0))


# ---- alternator ----------------------------------------------------------------------------------------------------
def alternator():
    ay, az = L.ALT
    c = V(0, ay, az)
    py, pz = L.ALT_PIVOT
    up = fst('alternator_strap_1').seat

    def bracket(x0, x1, xi0, xi1, face, n, name, extra):
        s = Sdf()
        s.add(cyl(c + (x0, 0, 0), c + (x1, 0, 0), 57.5, r=5), k=0)
        extra(s)
        s.cut(cyl(c + (xi0, 0, 0), c + (xi1, 0, 0), 52, r=3), k=1)
        for k in range(n):
            a = 2 * np.pi * (k + .5) / n
            u = V(0, np.cos(a), np.sin(a)); w = V(0, -np.sin(a), np.cos(a))
            g = 0.62 * np.pi / n
            sl = [(26 * np.cos(-g * .7), 26 * np.sin(-g * .7)), (46 * np.cos(-g), 46 * np.sin(-g)), (46 * np.cos(g), 46 * np.sin(g)), (26 * np.cos(g * .7), 26 * np.sin(g * .7))]
            s.cut(placed(ext(round_poly(sl, 2.5, 2), 'z', -12, 12, r=.5), c + (face, 0, 0), u, z=X), k=1)
            s.cut(placed(box((44, -6.2, -7), (70, 6.2, 7), 2), c + ((x0 + x1) / 2 + (4 if face == x0 else -4), 0, 0), u, z=X), k=1)
        return s

    def e_front(s):
        s.add(cyl(c + (190, 0, 0), c + (207, 0, 0), 22, 20, r=2), k=5)
        s.add(ext(hull(((up[1], up[2]), 11), ((ay - 8, az + 48), 18)), 'x', 172, 190.4, r=2), k=5)
        s.add(cyl((113, py, pz), (163.5, py, pz), 13.5, r=1.5), k=4)
        s.add(ext(hull(((py, pz), 12), ((ay - 36, az - 22), 20)), 'x', 146, 163.5, r=2), k=5)
        s.add(ext(hull(((ay - 33, az - 19), 13), ((ay - 24, az - 14), 18)), 'x', 150, 178, r=2), k=6)

    def e_rear(s):
        s.add(ext(hull(((py + 2, pz + 2), 10), ((ay - 38, az - 24), 17)), 'x', 113, 128, r=2), k=5)
        s.add(cyl(c + (84, 0, 0), c + (100, 0, 0), 21, 23, r=3), k=5)
    A = bracket(166, 205, 150, 199, 205, 10, 'front', e_front)
    B = bracket(94, 132, 100, 145, 94, 10, 'rear', e_rear)
    mk = [slab((112, py - 20, pz - 20), (112.6, py + 20, pz + 20), ALM), slab((163.4, py - 14, pz - 14), (165, py + 14, pz + 14), ALM)]
    pin = [drill((170, py, pz), X, 5.4, 70, 0, tip=False)]
    sect = lambda r, a0, a1, n: arc(r, a0, a1, n, (py, pz))
    step = extrude(np.concatenate([sect(L.STRAP_R + 18, 49, 84, 9), sect(L.STRAP_R - 8.8, 84, 49, 9)]), 'x', 190.3, 197.5, 0, mat=ALM)      # the strap lies in this step
    a = machine('front bracket', A, ALC, [[step], [slab((190.3, up[1] - 14, up[2] - 9), (198, up[1] + 14, up[2] + 14), ALM)], pin, taps('alternator', {'alternator_strap': 4.6}), [lathe([(0, 163.4), (17, 163.4), (17, 186), (0, 186)], (0, py, pz), X, 22, ALM)], [lathe([(0, 190), (13, 190), (13, 230), (0, 230)], c, X, 20, 'g_alloy')]], h=1.5, tris=2100)
    b = machine('rear bracket', B, ALC, [pin], h=1.5, tris=1500)
    lam = lathe([(53, 130), (56.6, 130), (57, 131), (57, 135), (56.4, 135.5), (56.4, 140), (57, 140.5), (57, 157), (56.4, 157.5), (56.4, 162), (57, 162.5), (57, 167), (56.6, 168), (53, 168)], c, X, 36, 'steel_black', full=True)
    cu = [lathe([(43, x0), (50.5, x0), (51.5, x0 + 5), (50.5, x1), (43, x1)], c, X, 30, 'copper', closed=True) for x0, x1 in ((112, 130), (168, 186))]
    bolts = [t for k in (30, 120, 210, 300) for t in (Fa.hexhead(8, 5, 0, 'steel_zinc').along(-X, c + (94.2, 50 * np.cos(np.radians(k)), 50 * np.sin(np.radians(k)))), lathe([(0, 90), (2.4, 90), (2.4, 172), (0, 172)], c + (0, 50 * np.cos(np.radians(k)), 50 * np.sin(np.radians(k))), X, 6, 'steel_zinc'))]
    # rotor hint, fan, pulley, nut
    rot = lathe([(0, 126), (40, 126), (41, 128), (41, 170), (40, 172), (0, 172)], c, X, 24, 'spring_steel')
    fan = extrude(circle((ay, az), 32, 28), 'x', 208.5, 210, 0, mat='steel_zinc')
    bl = []
    for k in range(11):
        t = 2 * np.pi * k / 11
        r = np.array([30.0, 53.5]); P = []
        for rr, da, w0, w1 in ((29, 0, .26, .26), (53.5, -.10, .22, .22)):
            for aa, xx in ((t + da - w0, 208.5), (t + da + w1, 208.5), (t + da + w1 + .01, 221)):
                P.append((xx, ay + rr * np.cos(aa), az + rr * np.sin(aa)))
        P = np.array(P); th = P.copy(); th[:, 0] += 1.3; th[2, 1:] += (P[1, 1:] - P[0, 1:]) * .08; th[5, 1:] += (P[4, 1:] - P[3, 1:]) * .08
        Q = np.concatenate([P, th])
        F = [[0, 1, 4, 3], [1, 2, 5, 4], [9, 10, 7, 6], [10, 11, 8, 7], [0, 3, 9, 6], [2, 8, 11, 5], [3, 4, 10, 9], [4, 5, 11, 10], [0, 6, 7, 1], [1, 7, 8, 2]]
        bl.append(shade(polys(Q, F, 'steel_zinc')))
    pul = lathe([(9, 211), (20, 211), (20, 224), (22, 229), (35.4, 231.5), (36.4, 232.5), (36.4, 233.4), (29.4, 236.8), (29.4, 239.4), (36.4, 242.8), (36.4, 244), (35.4, 245), (22, 245), (20, 243.6), (9, 243.6)], c, X, 32, 'steel_zinc', closed=True, full=True, mats=[None] * 6 + ['steel_bare'] * 3 + [None] * 6)
    nut = join(Fa.hexhead(22, 11, 0, 'steel_zinc', hole=7).along(X, c + (243.4, 0, 0)), lathe([(7, 243), (7, 257), (6.2, 258), (0, 258)], c, X, 14, 'steel_thread', mats=[None, None, 'steel_bare']))
    # back end: regulator, terminals, bearing cap
    reg = extrude(rect(-24, -13, 24, 13, 3), 'x', 80, 95, 1.2, mat='plastic_black').rot(X, 55).move(c + (0, 26, 22))
    ter = [join(lathe([(0, 0), (6.4, 0), (6.4, 5), (3, 5), (3, 16), (0, 16)], c + (94, yy, zz), -X, 12, 'plastic_red' if i == 0 else 'plastic_black', mats=[None] * 3 + ['brass'] * 2), Fa.nut(6, 10, 5, 1, 'brass').along(-X, c + (89, yy, zz))) for i, (yy, zz) in enumerate(((30, -24), (10, -38)))]
    lbl = extrude(rect(-17, -10, 17, 10, 1.5), 'z', 0, .5, .15, mat='steel_chrome').turn(X, V(0, -np.sin(np.radians(60)), np.cos(np.radians(60))), V(0, np.cos(np.radians(60)), np.sin(np.radians(60))), c + (149, 57 * np.cos(np.radians(60)), 57 * np.sin(np.radians(60))))
    store.save('alternator', join(a, b, lam, *cu, *bolts, rot, fan, *bl, pul, nut, reg, *ter, lbl), c + (150, 0, 0))


def alternator_strap():
    p = np.array(L.ALT_PIVOT); R, W_, a0, a1 = L.STRAP_R, 8.4, 63.0, np.degrees(L.STRAP_A[1])
    A = lambda r, a, b, n: arc(r, a, b, n, p)

    def cap(a, sg):
        u = V(np.cos(np.radians(a)), np.sin(np.radians(a))); w = V(-u[1], u[0]) * sg
        return [p + (R + sg * W_ * np.cos(t)) * u + W_ * np.sin(t) * w for t in np.linspace(.3, np.pi - .3, 6)]
    o = np.concatenate([A(R + W_, a0, a1, 10), cap(a1, 1), A(R - W_, a1, a0, 10), cap(a0, -1)])
    sl = np.concatenate([A(R + 4.4, a0 + .5, 75.5, 7), A(R - 4.4, 75.5, a0 + .5, 7)])
    b2 = fst('alternator_strap_2').seat[1:]
    store.save('alternator_strap', extrude(G.dedupe(o), 'x', 191, 195, .7, holes=[sl, circle(b2, 4.5, 12)], mat='steel_zinc'))


# ---- cooling at the head ----------------------------------------------------------------------------------------------
def thermostat(way=((-20, 4, 2), (-26, 24, 8), (-28, 46, 15), (-28, 92, 26)), r=17.4):
    """way: its pipe, from the middle of the seat. r: outside of the pipe."""
    ty, tz = L.THERMO
    c = V(-L.FACE, ty, tz)
    s = Sdf()
    s.add(ext(hull(((ty + 36, tz), 12), ((ty, tz), 32), ((ty - 36, tz), 12)), 'x', -189.5, -174, r=1.5), k=0)
    s.add(cyl(c, c - (30, 0, 0), 28, 25, r=8), k=5)
    pts = spline([c + w for w in way], 4)
    s.add(tube(pts, r), k=7)
    d = unit(pts[-1] - pts[-2])
    s.add(tube([pts[-1] - d * 9, pts[-1] - d * 3], r + 1.6), k=2)
    s.add(cyl(c + (-18, -5, -6), c + (-33, -9, -9), 11.5, 10.5), k=5)
    s.cut(cyl(c + (10, 0, 0), c + (-22, 0, 0), 22.5, r=5), k=1)
    s.cut(tube(np.concatenate([pts, [pts[-1] + d * 20]]), r - 3.8), k=1)
    cut = [[slab((-178, -60, 180), (-160, 90, 270), ALM)], [slab((-8, -30, 0), (30, 30, 40), ALM).turn(*S.frame(d)[:2], d, pts[-1] - d * .5)], clears('thermostat_housing', 'g_alloy', .8)]
    cut[1] = [lathe([(0, 0), (30, 0), (30, 25), (0, 25)], pts[-1] - d * .5, d, 16, ALM)]
    add = [extrude(offset_poly(hull(((ty + 36, tz), 12), ((ty, tz), 32), ((ty - 36, tz), 12)), .4), 'x', -178.6, -178.0, 0, holes=[circle((ty, tz), 27.2, 24)], mat='gasket_paper')]
    sd = unit(V(-15, -4, -3))
    add.append(join(Fa.hexhead(19, 8, 0, 'brass'), lathe([(7, 8), (7, 18), (6, 20), (2.4, 20), (2.4, 25), (0, 25)], segs=12, mat='plastic_black')).along(sd, c + (-32.6, -9, -9)))
    p = machine('thermostat_housing', s, ALC, cut, h=1.4, tris=1500, add=add)
    store.save('thermostat_housing', p, c)
    store.save('thermostat', thermostat_piece(c), c)


def thermostat_piece(c):
    """The thermostat itself: flange, bridge, wax capsule, spring. The warm side looks along +X."""
    q = [lathe([(18, 0), (26.4, 0), (26.8, .4), (26.8, 1.2), (26.4, 1.6), (18, 1.6), (17, 1.0)], c + (1.4 + 4, 0, 0), -X, 30, 'brass', closed=True)]
    q.append(lathe([(23.4, -.8), (27.1, -.8), (27.1, 2.4), (23.4, 2.4)], c + (1.4 + 4, 0, 0), -X, 30, 'rubber', closed=True))
    q.append(lathe([(0, -3), (12, -3), (17.6, .6), (17.6, 1.4), (12, -1.2), (6, -1.2), (6, 3), (0, 3)], c + (5.4, 0, 0), -X, 24, 'brass'))
    q.append(lathe([(0, 32), (6.4, 32), (7.4, 31), (7.4, 14), (9, 13), (9, 10), (7.4, 9), (7.4, 3), (0, 3)][::-1], c + (5.4, 0, 0), X, 16, 'brass'))
    q.append(coil(11, .9, 20, 4, 8, 3, 'spring_steel').turn(Y, Z, X, c + (8, 0, 0)) if LIGHT else coil(11, .9, 20, 5, 10, 4, 'spring_steel').turn(Y, Z, X, c + (8, 0, 0)))
    for sg in (1, -1):
        q.append(sweep([c + (5, sg * 18, 0), c + (18, sg * 16.5, 0), c + (29, sg * 10, 0), c + (29.4, sg * 5, 0)], 1, section=rect(-.6, -4, .6, 4), mat='brass', up=(0, 1, 0)))
        q.append(sweep([c + (4, sg * 18, 0), c + (-6, sg * 13, 0), c + (-9, sg * 4, 0), c + (-9, 0, 0)], 1, section=rect(-.6, -3.4, .6, 3.4), mat='brass', up=(0, 1, 0)))
    return join(*q)


# ---- ignition -------------------------------------------------------------------------------------------------------
TOWER = [(-247, -22), (-247, 0), (-247, 22), (-266, -11.5), (-266, 11.5)]     # (x, across): four leads, the last one is the coil


def tower(i, h):
    x, o = TOWER[i]
    return V(x, 0, L.CAMZ) + W * o + D * h


def distributor():
    c = V(0, 0, L.CAMZ)
    s = Sdf()
    s.add(cyl(c + (-176, 0, 0), c + (-233, 0, 0), 25, 33, r=2), k=0)
    s.add(ext(hull(((34, 282), 10.5), ((0, 300), 26), ((-34, 282), 10.5)), 'x', -186.4, -174, r=1.5), k=4)
    s.add(cyl(c + (-224, 0, 0), c + (-234, 0, 0), 36.5, r=1.5), k=3)
    s.add(box((-226, -50, 288), (-204, -20, 312), 3), k=5)
    s.add(cyl(c + (-208, 10, -20), c + (-208, 16, -36), 8, 7), k=4)
    cuts = [[slab((-178, -60, 250), (-150, 60, 350), ALM)], [slab((-260, -60, 250), (-232, 60, 350), ALM)], [lathe([(0, 10), (31, 10), (31, 40), (0, 40)], c + (-206, 0, 0), -X, 28, 'g_alloy')]]
    # slots let it turn for timing
    for f in L.F:
        if f.part == 'distributor':
            cuts.append([extrude(hull(((f.seat[1] - .9, f.seat[2] - 2.6), 4.5), ((f.seat[1] + .9, f.seat[2] + 2.6), 4.5), n=12), 'x', -200, -170, 0, mat='g_alloy')])
            cuts.append([spotface(f.seat, f.d, 11.5, 20)])
    b = machine('distributor', s, ALC, cuts, h=1.4, tris=1500)
    out = [b]
    out.append(lathe([(14, 169.6), (18.2, 169.6), (18.9, 170.4), (18.9, 178), (14, 178)], c, -X, 28, ALM, closed=True))
    out.append(lathe([(18.2 + 1.3 * np.cos(t), 174 + 1.3 * np.sin(t)) for t in np.radians((0, 90, 180, 270))], c, -X, 28, 'rubber', closed=True))
    out.append(lathe([(0, 176), (9, 176), (9, 190), (0, 190)][::1], c + (-1.4, 0, 0), -X, 16, 'steel_bare'))
    out.append(extrude(rect(-177.6, -1.4, -173, 1.4, .4), 'z', 291, 309, .4, mat='steel_bare'))
    # breaker plate and points, seen when the cap is off; condenser and low tension lead
    out.append(lathe([(30.8, 226), (30.8, 228), (0, 228)], c, -X, 28, 'steel_zinc'))
    cap = lathe([(31, 232), (37.6, 232), (37.6, 240), (36.4, 242), (35.4, 268), (32, 274), (20, 276), (0, 276)], c, -X, 32, 'plastic_brown', full=True)
    out.append(cap)
    for i in range(len(TOWER)):
        out.append(lathe([(9.4, 16), (8.8, 36), (7.6, 38), (7.2, 52), (6.4, 53), (3.4, 53), (3.2, 40), (0, 40)], tower(i, 0), D, 14, 'plastic_brown', mats=[None] * 6 + ['brass']))
    for sg in (1, -1):      # cap clips
        q = c + W * sg * 38.6
        out.append(sweep([q + (-222, 0, 0) - W * sg * 1, q + (-228, 0, 0) + W * sg * 1.6, q + (-238, 0, 0) + W * sg * .2, q + (-247, 0, 0) + W * sg * 1.8, q + (-252, 0, 0) - W * sg * 1.4], 1, section=rect(-.5, -5, .5, 5), mat='spring_steel', up=W))
    v = V(-216, -46, 300)
    out.append(lathe([(0, 0), (12, 0), (20, 4), (22.5, 9), (22.5, 12.5), (20.5, 13.5), (18.5, 22), (10, 26), (0, 26)], v, -Y, 26, 'steel_zinc'))
    out.append(nipple(v + (0, -24, 0), -Y, 3.7, 24))
    out.append(shade(lathe([(7.6, 0), (7.6, 24), (6.5, 25.5), (0, 25.5)], V(-222, 21, 265), X, 14, 'steel_zinc')))      # high enough for the thermostat housing to pass below
    out.append(lathe([(7.6, 0), (0, 0)], V(-222, 21, 265), -X, 14, 'plastic_black'))
    out.append(sweep(spline([(-208, 14, 268), (-211, 9, 260), (-222, -2, 259), (-238, -12, 264), (-252, -16, 274)], 2), 1.8, 6, 'plastic_black'))
    out.append(lathe([(0, -3), (3.6, -3), (3.6, 12), (0, 12)], V(-252, -16, 274), unit((-14, -4, 10)), 8, 'plastic_red'))
    store.save('distributor', join(*out), c + (-178, 0, 0))


def plug_piece(light=False):
    """A spark plug on its seat, +Z out of the head. light: fewer steps and two ribs, for engines with many."""
    n, m = (12, 10) if light else (18, 16)
    rib = [(6.6, 21), (6.2, 26.4), (5.3, 28.6), (5.9, 31), (4.9, 34), (4.5, 48), (3.4, 49.5)] if light else \
        [(6.6, 21), (6.4, 26), (5.6, 27.6), (5.9, 29), (5.3, 30.6), (5.6, 32), (5.0, 33.6), (5.3, 35), (4.7, 37), (4.5, 48), (3.4, 49.5)]
    hx = extrude(circle((0, 0), 21 / 2 / np.cos(np.pi / 6), 6), 'z', 6, 18, (.5, 1.4), mat='steel_chrome')
    b = [Fa.shank(14, 19, pitch=1.25, segs=m), hx,
         lathe([(7, -.2), (10.2, -.2), (10.2, 1.8), (7, 1.8)], segs=n, mat='steel_zinc') if light else lathe([(7, -.2), (10.2, -.2), (10.4, .8), (10.2, 1.8), (7, 1.8)], segs=n, mat='steel_zinc', closed=True),
         lathe([(7.2, 1.6), (10.2, 2.4), (10.2, 6.2)], segs=n, mat='steel_chrome'), lathe([(10.4, 17.8), (8.6, 20.6), (6.6, 21.6)], segs=n, mat='steel_chrome'),
         lathe(rib, segs=m, mat='ceramic'),
         lathe([(3.4, 49.3), (3.4, 53), (2.5, 54.4), (3.2, 56.4), (0, 58.4)] if light else [(3.4, 49.3), (3.4, 53), (2.6, 54), (3.2, 55.4), (3.2, 57.4), (2.4, 58.4), (0, 58.4)], segs=8 if light else 12, mat='steel_chrome'),
         lathe([(0, -21.8), (1.3, -21.8), (1.3, -20.4), (3, -19.2), (3.6, -16.8)], segs=8 if light else 10, mat='ceramic', mats=['steel_bare'] * 2 + [None] * 2),
         sweep([(0, 5.6, -18.8), (0, 5.8, -21.2), (0, 4.6, -23.2), (0, 0, -23.6), (0, -.8, -23.6)], 1, section=rect(-.7, -1.4, .7, 1.4), mat='spring_steel', up=(0, 1, 0))]
    return join(*b)


def spark_plugs():
    d0, p = L.PLUG_SEAT, plug_piece()
    for c in range(4):
        store.save(f'spark_plug_{c + 1}', p.turn(X, np.cross(D, X), D, plug_line(c, d0)), plug_line(c, d0))


def ignition_leads():
    out = []
    boot = lathe([(4.6, 12), (4.6, 0), (9, 0), (9.3, 1), (9.3, 5), (8.6, 6.4), (8.2, 34), (6.2, 38), (5.4, 52), (3.4, 54)], segs=12, mat='rubber')
    cb = lathe([(7.5, 14), (7.5, 0), (9.6, 0), (9.6, 4), (8.6, 5.6), (8.4, 17), (5.6, 21), (4.8, 31), (3.4, 32)], segs=12, mat='rubber')
    lanes = [(83, 326), (91, 322), (87, 334), (95, 330)]
    order = [3, 2, 1, 0]                      # tower for cylinder 1..4
    for c in range(4):
        t = [0, 2, 1, 3][c]
        b0 = plug_line(c, L.PLUG_SEAT + 31)
        out.append(boot.turn(X, np.cross(D, X), D, b0))
        x = L.PLUGX[c]
        e = b0 + D * 50
        y, z = lanes[c]
        k = tower(t, 40)
        out.append(cb.turn(X, np.cross(D, X), D, k))
        top = k + D * 28
        pts = [e, e + D * 12, e + D * 21 + (-7, 0, 1), V(x - 26, y + 2, z + 2), V(x - 48 - 3 * c, y, z)]
        if c < 3:
            xs = np.arange(x - 90, -150, -60)
            pts += [V(q, y + 1.2 * np.sin(q * .07 + c), z + 1.2 * np.cos(q * .05 + 2 * c)) for q in xs]
        pts += [V(-176, y, z + 4), V((-205 + top[0]) / 2 + 4, max(y - 3, top[1] + 6), z + 26), top + D * 20 + (6, 2, 0), top + D * 9, top]
        out.append(shade(sweep(spline(pts, 4), 3.5, 7, 'plastic_black'), 60))
    # coil lead leaves to the rear
    k = tower(4, 40); top = k + D * 28
    out.append(cb.turn(X, np.cross(D, X), D, k))
    pts = [top, top + D * 10, top + D * 24 + (-2, -3, 0), top + (-6, -26, 34), top + (-10, -78, 22), top + (-12, -112, -14), top + (-12, -120, -34)]
    out.append(shade(sweep(spline(pts, 4), 3.5, 7, 'plastic_black'), 60))
    out.append(cb.along(V(0, .1, 1), top + (-12, -121.5, -64)))
    for x in (-10, -140):      # combs keep them apart
        out.append(extrude(round_poly([(78, 317), (100, 313), (102, 335), (82, 341)], 3, 3), 'x', x - 3, x + 3, .7, mat='plastic_black'))
    store.save('ignition_leads', join(*out))


# ---- service parts -----------------------------------------------------------------------------------------------------
def filter_piece(c):
    """Oil filter screwed on along +Y, its rubber ring at c."""
    w = lambda i, r, a: r - ({10: .8, 11: 1.9, 12: 1.2}.get(i, 0) * np.maximum(0, np.cos(a * 12)))
    can = lathe([(31, 3), (36, 3), (38, 4.4), (38.4, 6), (37.4, 8), (37.2, 33), (37.2, 38), (37.2, 40), (37.2, 57), (37.2, 58), (37.0, 66), (36.0, 76), (31, 82), (20, 84.5), (0, 85)], c, Y, 48, 'filter_paint', wave=w,
                mats=['steel_zinc'] * 4 + [None, 'steel_painted', None, 'steel_painted'] + [None] * 6)
    base = lathe([(0, 12), (8.8, 12), (8.8, 4), (12, 3.4), (26, 3.4), (26, 2.6), (31, 3)], c, Y, 28, 'steel_zinc', mats=['steel_black', 'steel_thread'] + [None] * 4)
    base = Piece(base.v, base.t, base.m)
    gk = lathe([(26.4, 3), (26.4, .2), (27.2, -.4), (30.4, -.4), (31.2, .2), (31.2, 3)][::-1], c, Y, 32, 'rubber')
    gk = Piece(gk.v, gk.t[:, ::-1], gk.m)
    holes = [lathe([(0, 0), (2.8, 0)], c + (18 * np.cos(a), 3.35, 18 * np.sin(a)), -Y, 8, 'steel_black') for a in np.radians(np.arange(6) * 60)]
    return join(shade(can), flip_out(base, -Y), flip_out(gk, -Y), *holes)


def oil_filter():
    c = V(L.FILTER[0], 90, L.FILTER[1])
    store.save('oil_filter', filter_piece(c), c)


def flip_out(p, d):
    """A disc-like open piece must face d."""
    p = Piece(p.v, p.t, p.m)
    if (p.fn() @ np.asarray(d, float)).mean() < 0:
        p.t = p.t[:, ::-1]
    return shade(p)


def dipstick():
    d = unit(L.DIP1 - L.DIP0)
    e = L.DIP1 + d * .5
    bl = extrude(rect(-2.2, -.7, 2.2, .7), 'z', -324, -270, .2, mat='steel_bare')
    rod = lathe([(0, -272), (1.5, -272), (1.5, 6)], segs=6, mat='steel_bare')
    marks = [slab((-2.4, -.75, z), (2.4, .75, z + 1.4), 'steel_black') for z in (-316, -296)]
    cap = lathe([(2, -12), (3.4, -12), (3.4, 0), (6.6, 0), (7, 1), (7, 7), (6, 9), (3.6, 12), (0, 13)], segs=14, mat='plastic_yellow')
    a = np.linspace(-np.pi / 2 + .25, 1.5 * np.pi - .25, 15)
    ring = sweep(np.stack([11 * np.cos(a), np.zeros(15), 24 + 12 * np.sin(a)], 1), 2.4, 7, 'plastic_yellow')
    store.save('dipstick', join(bl, rod, *marks, cap, shade(ring, 60)).along(d, e, up=Y), e)


def fuel_pump(line=None, tail=None):
    """line: a steel pipe that the fuel comes through, from the pump's mouth (away from its middle); without it a hose nipple. tail: the way of a hose from that pipe to the car's."""
    fx, fz = L.FUELP
    c = V(fx, 0, fz)
    o = hull(((fx + 26, fz), 10.5), ((fx, fz), 18), ((fx - 26, fz), 10.5), n=20)
    hs = lambda: [circle((fx + s * 26, fz), 4.5, 10) for s in (1, -1)]
    out = [extrude(o, 'y', -72, -67.05, .3, holes=hs() + [rect(fx - 7, fz - 7, fx + 7, fz + 12, 2)], mat='plastic_brown')]
    s = Sdf()
    s.add(ext(o, 'y', -78.6, -68, r=1.4), k=0)
    s.add(cyl(c + (0, -72, 0), c + (0, -97, 0), 17, 23, r=2), k=5)
    s.add(cyl(c + (0, -94, 0), c + (0, -101, 0), 30, r=1.2), k=3)
    for a in np.radians(np.arange(6) * 60 + 30):
        s.add(cyl(c + (27 * np.cos(a), -90, 27 * np.sin(a)), c + (27 * np.cos(a), -101, 27 * np.sin(a)), 5, r=1), k=2)
    out.append(machine('fuel_pump', s, ALC, [[slab((fx - 60, -72, 240), (fx + 60, -60, 330), ALM)], clears('fuel_pump', 'g_alloy', None)], h=1.2, tris=1000))
    out.append(lathe([(30, 101), (30.4, 102), (30.4, 104.5), (28, 105), (25, 108), (24, 118), (20, 122.5), (8, 124), (0, 124)], c, -Y, 28, 'steel_zinc'))
    out += [screw(c + (27 * np.cos(a), -104.6, 27 * np.sin(a)), -Y, 3.1, 2.2) for a in np.radians(np.arange(6) * 60 + 30)]
    out.append(shade(lathe([(0, 0), (4.5, 0), (4.5, 2.4), (0, 2.4)], c + (0, -124, 0), -Y, 10, 'brass')))
    arm = sweep(spline([c + (0, -84, 2), c + (0, -62, 2), c + (0, -40, 4), c + (0, -24, 6), c + (0, -15.9, 8.5)], 3), 1, section=rect(-3.4, -4, 3.4, 4, 1, 1), mat='steel_bare', up=Z)
    out.append(shade(arm))
    # inlet, outlet and the hose to the carburetor
    p1, p2 = c + (0, -112, 0) + (-22, 0, -8), c + (0, -112, 0) + (10, 0, 21)
    if line is None:
        out.append(nipple(p1, unit((-1, 0, -.35)), 3.8, 22))
    else:
        ln = [c + w for w in np.array(line, float)]
        out.append(shade(sweep(spline(ln, 4), 4, 8, 'steel_zinc'), 60))
        out += [lathe([(4, -9), (4.9, -8), (4, -7)], ln[-1], unit(ln[-1] - ln[-2]), 8, 'steel_zinc'), Fa.hexhead(14, 9, 0, 'brass').along(unit(ln[1] - ln[0]), ln[0])]
    if tail is not None:
        tl = [c + w for w in np.array(tail, float)]
        out.append(shade(sweep(spline(tl, 4), 6.2, 9, 'rubber', hollow=2.2), 60))
        out += [lathe([(6.3, -3.5), (6.9, -3.5), (6.9, 3.5), (6.3, 3.5)], a + unit(b - a) * 7, unit(b - a), 14, 'steel_zinc', closed=True) for a, b in ((tl[0], tl[1]), (tl[-1], tl[-2]))]
    out.append(nipple(p2, unit((.45, 0, 1)), 3.8, 14))
    d2 = unit((.45, 0, 1)); q = FUEL_IN
    pts = spline([p2 + d2 * 4, p2 + d2 * 14, p2 + d2 * 24 + (4, -8, -2), (q + p2) / 2 + (-6, -38, 17), q + (-3, -34, 2), q + (0, -18, 0), q + (0, -3, 0)], 5)
    out.append(shade(sweep(pts, 6.2, 9, 'rubber', hollow=2.2), 60))
    for p_, d_ in ((p2 + d2 * 9, d2), (q + (0, -8, 0), Y)):
        out.append(lathe([(6.3, -3.5), (6.9, -3.5), (6.9, 3.5), (6.3, 3.5)], p_, d_, 14, 'steel_zinc', closed=True))
    store.save('fuel_pump', join(*out), c + (0, -72, 0))


FUEL_IN = V(-30, -193, 330)       # carburetor inlet, pointing to the rear


# ---- intake side -----------------------------------------------------------------------------------------------------
def intake_manifold():
    cx, cy = L.CARB
    s = Sdf()
    s.add(ext(rect(cx - 50, cy - 24, cx + 50, cy + 28, 14), 'z', 214, 256, r=9), k=0)
    for sg in (1, -1):
        o = hull(((sg * 57.5, 212), 21), ((sg * 102.5, 212), 21), ((sg * 28, 212), 11), ((sg * 133, 212), 11), ((sg * 80, 241), 11))
        s.add(ext(o, 'y', -78.5, -62, r=1.5), k=4)
        for xx in (57.5, 102.5):
            s.add(tube(spline([(sg * xx, -70, 212), (sg * xx, -94, 215), (sg * (xx * .72 + 8), -124, 223), (sg * 36, -148, 233), (sg * 10, -152, 235)], 4), 18.6), k=8)
        s.add(ext([(-80, 226), (-80, 214), (-130, 222), (-130, 236)], 'x', sg * 80 - 2.2, sg * 80 + 2.2, r=1.4), k=4)
    s.add(ext(rect(cx - 38, cy - 38, cx + 38, cy + 38, 10), 'z', 250, 266, r=1.5), k=5)
    s.add(cyl((0, cy, 220), (0, cy, 206), 16, 14), k=4)
    q = L.VAC_A
    s.add(cyl((q[0], -124, 224), (q[0], q[1] + 4, q[2]), 10, 8), k=5)
    s.cut(ext(rect(cx - 44, cy - 18, cx + 44, cy + 22, 12), 'z', 220, 249, r=7), k=1)
    for sg in (1, -1):
        for xx in (57.5, 102.5):
            s.cut(tube(spline([(sg * xx, -50, 212), (sg * xx, -94, 215), (sg * (xx * .72 + 8), -124, 223), (sg * 36, -148, 233), (sg * 10, -152, 235)], 4), 15), k=1)
    s.cut(cyl((cx, cy, 236), (cx, cy, 290), 19, r=.5), k=1)
    cuts = [[slab((-200, -67.05, 150), (200, -40, 300), ALM)], [slab((-60, -200, 262), (60, -100, 300), ALM)], [lathe([(0, 0), (19.4, 0), (19.4, 20), (0, 20)], (cx, cy, 250), Z, 24, 'g_alloy')],
            [lathe([(0, 0), (15.6, 0), (15.6, 14), (0, 14)], (x, -72, 212), Y, 20, 'g_alloy') for x in (57.5, 102.5, -57.5, -102.5)], clears('intake_manifold', 'g_alloy', .9)]
    add = []
    for f in L.F:
        if f.part == 'carburetor':
            add.append(Fa.shank(8, 30, pitch=1.25).turn(X, -Y, -Z, V(*f.seat[:2], 260)))
    add.append(nipple(V(q[0], q[1] + 4, q[2]), -Y, 3.7, 24))
    add.append(lathe([(8, 0), (8, 3), (6, 4), (3.7, 4)], V(q[0], q[1] + 5, q[2]), -Y, 6, 'brass'))
    for sg in (1, -1):
        o = offset_poly(hull(((sg * 57.5, 212), 21), ((sg * 102.5, 212), 21), ((sg * 28, 212), 11), ((sg * 133, 212), 11), ((sg * 80, 241), 11)), .5)
        add.append(extrude(o, 'y', -67.02, -66.05, 0, holes=[circle((sg * x, 212), 16.4, 16) for x in (57.5, 102.5)] + [circle((f.seat[0], f.seat[2]), 4.6, 8) for f in L.F if f.part == 'intake_manifold' and f.seat[0] * sg > 0], mat='gasket_paper'))
    p = machine('intake_manifold', s, ALC, cuts, h=1.6, tris=3900, add=add)
    store.save('intake_manifold', p)


def carburetor():
    cx, cy = L.CARB
    c = V(cx, cy, 0)
    s = Sdf()
    s.add(ext(rect(-37, -37, 37, 37, 9), 'z', 268, 277.8, r=1.5), k=0)          # throttle flange
    s.add(cyl((0, 0, 270), (0, 0, 330), 25, 26, r=1.5), k=4)
    s.add(ext(rect(-23, -52, 27, 0, 7), 'z', 291, 327, r=3, draft=-1.5), k=4)      # float bowl to the rear
    s.add(ext(rect(-20, 10, 14, 34, 5), 'z', 294, 322, r=2.5), k=4)
    s.add(ext(rect(-27, -56, 31, 37, 8), 'z', 326.5, 332.5, r=1.2), k=2)           # cover flange
    s.add(ext(rect(-28, -57, 32, 38, 8), 'z', 333, 338, r=1.2), k=1.2)
    s.add(cyl((0, 0, 334), (0, 0, 351), 31, 31.5, r=1.5), k=4)
    for a in np.radians((90, 210, 330)):
        s.add(tube([(20 * np.cos(a), 20 * np.sin(a), 345), (40 * np.cos(a), 40 * np.sin(a), 345)], [8, 7.4]), k=4)
    s.add(cyl((20, 0, 283), (36, 0, 283), 8, 7), cyl((-20, 0, 283), (-34, 0, 283), 8, 7), k=3)     # throttle shaft bosses
    s.add(cyl((20, 0, 343), (35, 0, 343), 5.5), cyl((-20, 0, 343), (-35, 0, 343), 5.5), k=3)
    s.add(cyl((22, -26, 308), (38, -26, 308), 14, 13.5, r=1.5), k=4)               # accelerator pump
    s.add(cyl((0, 20, 284), (6, 36, 286), 6.5, 6), k=4)                             # idle screw boss
    s.add(cyl(FUEL_IN - c - (0, -20, 0), FUEL_IN - c - (0, -3, 0), 8.5), k=4)
    s.add(ext(rect(-10, -54, 14, -50, 2), 'z', 299, 319, r=1.2), k=1.5)
    s.cut(cyl((0, 0, 332), (0, 0, 370), 27.5, 28.5, r=1), k=1)
    s.cut(rev([(17, 250), (17, 292), (12.5, 304), (13, 310), (22, 330), (27, 340)], (0, 0, 0), Z), k=1)
    s2 = placed(Prim_(s), c, X, Y)
    S2 = Sdf().add(s2, k=0)
    cuts = [[slab((-60, -260, 240), (60, -60, 268), ALM)], [slab((-60, -260, 350), (60, -60, 380), ALM)], clears('carburetor', 'g_alloy', None),
            [lathe([(0, 0), (16.6, 0), (16.6, 30), (0, 30)], c + (0, 0, 290), -Z, 22, 'g_alloy')]]
    out = [machine('carburetor', S2, ALC, cuts, h=1.05, tris=3600)]
    ins = extrude(rect(-37.5, -37.5, 37.5, 37.5, 9) + [cx, cy], 'z', 262.05, 268, .4, holes=[circle((cx, cy), 18, 20)] + [circle(f.seat[:2], 4.6, 8) for f in L.F if f.part == 'carburetor'], mat='plastic_brown')
    out.append(ins)
    st = 'steel_zinc'
    # choke and throttle plates with their shafts, booster venturi
    ch = extrude(circle((0, 0), 27, 26), 'z', -.6, .6, .2, mat='brass').turn(X, *(lambda a: (V(0, np.cos(a), np.sin(a)), V(0, -np.sin(a), np.cos(a))))(np.radians(74)), c + (0, 0, 343))
    out.append(ch)
    out.append(lathe([(0, -42), (3, -42), (3, 43), (0, 43)], c + (0, 1.5, 343), X, 10, 'steel_bare'))
    out += [screw(c + (dx, 2.8, 343.6), unit((0, -.96, .28)) * -1, 2.4, 1.4, 'steel_zinc') for dx in (-9, 9)]
    out.append(extrude(circle((0, 0), 16.4, 22), 'z', -.6, .6, .2, mat='brass').turn(X, *(lambda a: (V(0, np.cos(a), np.sin(a)), V(0, -np.sin(a), np.cos(a))))(np.radians(8)), c + (0, 0, 283)))
    out.append(lathe([(0, -44), (3.6, -44), (3.6, 50), (0, 50)], c + (0, 0, 283), X, 10, 'steel_bare'))
    out.append(lathe([(6, 306), (8.4, 307), (8, 322), (6.4, 323), (5.4, 318)], c, Z, 16, ALM, closed=True))
    out.append(sweep([c + (7, 0, 316), c + (24, 0, 318)], 3.2, 8, ALM))
    # throttle quadrant with cable groove, return spring, choke lever, linkage
    qd = extrude(round_poly([(-6, -9), (14, -9), (24, 3), (22, 19), (4, 26), (-9, 12)], 5, 3), 'z', 0, 2.2, .4, mat=st)
    qd2 = extrude(np.concatenate([arc(25, 10, 95, 10), arc(18, 95, 10, 10)]), 'z', -2.5, 4.7, .6, mat=st)
    out.append(join(qd, qd2).turn(Y, Z, X, c + (41, 0, 283)))
    out.append(Fa.nut(6, 10, 5, 1, st).along(X, c + (44, 0, 283)))
    out.append(coil(9.2, .9, 9, 4, 12, 4, 'spring_steel').turn(Y, Z, X, c + (31, 0, 283)))
    lv = extrude(hull(((0, 0), 6), ((20, -10), 4.6)), 'z', 0, 2, .3, holes=[circle((20, -10), 1.8, 8)], mat=st)
    out.append(lv.turn(Y, Z, X, c + (38.5, 1.5, 343)))
    out.append(sweep([c + (42.5, 21.5, 333), c + (45, 21.5, 333), c + (46, 20, 326), c + (46, 14, 300), c + (45, 12, 296), c + (42, 12, 296)], 1.2, 6, 'steel_zinc'))
    lv2 = extrude(hull(((0, 0), 6), ((-24, 6), 4.6)), 'z', 0, 2, .3, holes=[circle((-24, 6), 1.8, 8)], mat=st)
    out.append(lv2.turn(Y, Z, X, c + (-41, 1.5, 343)))
    # accelerator pump cover, screws all round, idle mixture screw with its spring, fuel inlet
    out.append(lathe([(13.4, 38), (13.4, 41), (9, 42), (7, 45), (0, 45)], c + (0, -26, 308), X, 20, ALC))
    out += [screw(c + (41, -26 + 10.6 * np.cos(a), 308 + 10.6 * np.sin(a)), X, 2.6, 2) for a in np.radians((45, 135, 225, 315))]
    out += [screw(c + (x, y, 338), Z, 3, 2.4) for x, y in ((-22, -50), (26, -50), (-22, 31), (26, 31), (-24, -8), (28, -8))]
    d = unit((.35, .93, .12)); o = c + (6, 36, 286)
    out.append(coil(3.6, .7, 9, 5, 9, 4, 'spring_steel').along(d, o))
    out.append(join(lathe([(0, -4), (2, -4), (2, 9), (4.4, 9), (4.4, 14), (3.6, 15), (0, 15)], segs=12, mat='brass')).along(d, o))
    out.append(join(Fa.hexhead(14, 6, 0, 'brass'), lathe([(4, 5), (4, 22), (4.7, 23), (3.4, 27), (2, 27), (2, 12)], segs=12, mat='brass')).along(-Y, FUEL_IN + (0, 3, 0)))
    for a in np.radians((90, 210, 330)):
        out.append(Fa.shank(6, 18, pitch=1, segs=9).turn(X, -Y, -Z, c + (40 * np.cos(a), 40 * np.sin(a), 347)))
    out.append(text('32', 9, .7, ALC).turn(-X, Z, Y, c + (-3, 34.3, 308)))
    store.save('carburetor', join(*out), c + (0, 0, 268))


def Prim_(s):
    return S.Prim(s.f, s.lo, s.hi)


def air_cleaner():
    cx, cy = L.CARB
    c = V(cx, cy, 0)
    P_ = 'steel_painted'
    base = lathe([(31.5, 351), (31.5, 353), (52, 353), (55, 354.6), (98, 354.6), (108, 358), (113.6, 366), (114.6, 392), (117, 394.5), (117.6, 393.6), (115.8, 391.4), (114.8, 365.6), (108.8, 357), (98.6, 353.2), (56, 353.2), (53, 351.4)], c, Z, 48, P_, closed=True)
    # snorkel: oval duct out of the side
    ang = np.radians(-14)
    u = V(np.cos(ang), np.sin(ang), 0); w = V(-np.sin(ang), np.cos(ang), 0)
    ov = np.array([(12.5 * np.sin(t), 24 * np.cos(t)) for t in np.linspace(0, 2 * np.pi, 36, endpoint=False)])
    pts = [c + u * 106 + (0, 0, 377), c + u * 124 + (0, 0, 377), c + u * 158 + (0, 0, 377), c + u * 196 + w * -6 + (0, 0, 374), c + u * 214 + w * -11 + (0, 0, 372)]
    sn = join(sweep(pts, 1, section=ov, mat=P_, caps=False, up=Z), sweep(pts, 1, section=ov * .92, mat=P_, caps=False, up=Z))
    k = len(sn.t) // 2
    sn.t[k:] = sn.t[k:, ::-1]; sn.n = None; sn = shade(sn, 50)
    e, d = pts[-1], unit(pts[-1] - pts[-2])
    U = unit(np.cross(d, w) * -1)
    lip = sweep([e + U * 12.4 * np.sin(t) + np.cross(U, d) * 24 * np.cos(t) for t in np.linspace(0, 2 * np.pi, 36, endpoint=False)], 1.7, 8, P_, closed=True)
    cut = polys_box(ov * .92, c + u * 96 + (0, 0, 377), Z, np.cross(u, Z), u, 30, P_)
    base = shade(boolean(base, cut))
    pads = [lathe([(3.4, 353), (10, 353), (10, 355.4), (9, 356), (3.4, 356)], c + (40 * np.cos(a), 40 * np.sin(a), 0), Z, 14, 'steel_zinc', closed=True) for a in np.radians((90, 210, 330))]
    rub = lathe([(28.6, 350.2), (33.5, 350.2), (33.5, 351.6), (31.4, 352), (31.4, 354), (34, 354.4), (34, 356), (28.8, 356)], c, Z, 28, 'rubber', closed=True)
    br = [extrude(rect(-34, -5, 34, 5, 2), 'z', 356.4, 358, .3, mat='steel_zinc').move(c), Fa.shank(6, 62, pitch=1, segs=9).move(c + (0, 0, 420)),
          Fa.nut(6, 10, 5, 1).move(c + (0, 0, 358))]
    br[0] = extrude(rect(-34, -5, 34, 5, 2), 'z', 356.4, 358, .3, mat='steel_zinc').move(c)
    lugs = []
    for f in L.F:
        if f.kind == 'clip':
            a = np.arctan2(f.d[1], f.d[0])
            lugs.append(extrude(rect(-8, -1, 8, 2.2, .6), 'z', 378, 382, .3, mat=P_).turn(V(np.sin(a), -np.cos(a), 0), f.d, Z, c + f.d * 114.6))
    store.save('air_box', join(base, sn, shade(lip, 60), *pads, rub, *br, *lugs), c + (0, 0, 354))
    # lid: raised rim, pressed rings, dished centre
    prof = [(118.6, 391), (119.4, 392), (119.2, 398), (116, 403.4), (104, 405.5), (100, 408.4), (72, 409), (68, 412.4), (30, 413), (24, 412), (8, 412), (3.6, 412.4), (3.6, 413.8), (9, 413.8), (24.4, 413.6), (30, 414.6), (69, 414), (73, 410.6), (100.6, 410), (105, 407), (117, 404.6), (120.6, 398.4), (120.8, 391.6), (119.8, 390.2)]
    prof = prof[:12] + [(3.6, 413.9)] + prof[13:]
    lid = shade(lathe(prof[::1], c, Z, 48, P_, closed=True), 40)
    store.save('air_box_lid', join(outward(lid)), c + (0, 0, 402))
    # filter: folded paper between two soft rings, wire mesh inside
    n = 56
    a = np.arange(2 * n) * np.pi / n
    r = np.where(np.arange(2 * n) % 2 == 0, 99.5, 88)
    zz = extrude(np.stack([r * np.cos(a), r * np.sin(a)], 1) + [cx, cy], 'z', 361, 402, 0, holes=[circle((cx, cy), 66, 2 * 28)], mat='filter_paper')
    rg = [lathe([(62, z0), (102.4, z0), (104, z0 + 1.6), (104, z1 - 1.6), (102.4, z1), (62, z1), (60.6, z1 - 1.6), (60.6, z0 + 1.6)] if z0 > 390 else [(62, z0), (96.5, z0), (103.4, z0 + 4), (104, z0 + 6), (102.4, z1), (62, z1), (60.6, z1 - 1.6), (60.6, z0 + 1.6)], c, Z, 40, 'plastic_yellow', closed=True) for z0, z1 in ((355.4, 363.4), (400, 408))]
    store.save('air_filter', join(zz, *rg), c + (0, 0, 382))


def outward(p):
    a, b, c = (p.v[p.t[:, i]] for i in range(3))
    if np.einsum('ij,ij->i', a, np.cross(b, c)).sum() < 0:
        p.t = p.t[:, ::-1]; p.n = None
        p = shade(p, 40)
    return p


def polys_box(sec, o, x, y, z, ln, mat):
    return outward(extrude(sec, 'z', 0, ln, 0, mat=mat).turn(x, y, z, o))


def vacuum_hose():
    a, b = L.VAC_A, L.VAC_B
    pts = spline([a, a - (0, 12, 0), a + (-1, -24, 2), a + (-14, -38, 12), V(-142, -184, 262), V(-190, -158, 288), b + (0, -46, -2), b + (0, -24, 0), b - (0, 12, 0), b], 5)
    store.save('vacuum_hose', shade(sweep(pts, 6.4, 10, 'rubber', hollow=2.5), 60))


# ---- exhaust side ------------------------------------------------------------------------------------------------------
def exhaust_manifold():
    s = Sdf()
    outer = [[(137.5, 68, 212), (136, 90, 211), (122, 106, 206), (84, 116, 192), (38, 119, 166), (10, 118, 138)], [(22.5, 68, 212), (22, 92, 209), (18, 110, 194), (9, 118, 166), (4, 118, 138)]]
    for sg in (1, -1):
        s.add(ext(hull(((sg * 137.5, 212), 19), ((sg * 163, 212), 11), ((sg * 112, 206), 11)), 'y', 62, 78.5, r=1.5), k=0 if sg > 0 else 0)
    s.add(ext(hull(((22.5, 212), 19), ((-22.5, 212), 19), ((48, 206), 11), ((-48, 206), 11), ((0, 235), 10.5)), 'y', 62, 78.5, r=1.5), k=0)
    for sg in (1, -1):
        for p in outer:
            s.add(tube(spline(np.array(p) * [sg, 1, 1], 4), 18.4), k=7)
    s.add(tube([(0, 118, 146), (0, 118, 106)], [27, 23]), k=8)
    s.add(ext(hull(((0, 118), 30), ((36, 118), 12), ((-36, 118), 12)), 'z', 92, 104, r=1.8), k=4)
    for f in L.F:
        if f.part == 'heat_shield':
            q = f.seat
            s.add(cyl(q - (0, 34, 0), q - (0, -3, 0), 9.5, 7.5), k=5)
    s.add(tube([(112, 82, 206), (60, 106, 186)], [5, 5]), k=5)
    s.add(tube([(-112, 82, 206), (-60, 106, 186)], [5, 5]), k=5)
    for sg in (1, -1):
        for p in outer:
            p = [(p[0][0], 50, 212)] + p[1:]
            s.cut(tube(spline(np.array(p) * [sg, 1, 1], 4), 14.4), k=1)
    s.cut(tube([(0, 118, 150), (0, 118, 80)], [21, 19]), k=1)
    mill, I = 'iron_machined', 'cast_iron'
    cuts = [[slab((-200, 40, 150), (200, 67.05, 260), mill)], [slab((-80, 60, 60), (80, 180, 94), mill)], [slab((q.seat[0] - 14, 149.2, q.seat[2] - 14), (q.seat[0] + 14, 170, q.seat[2] + 14), mill) for q in L.F if q.part == 'heat_shield'],
            [lathe([(0, 0), (14.8, 0), (14.8, 12), (0, 12)], (x, 74, 212), -Y, 20, 'g_iron') for x in (137.5, 22.5, -22.5, -137.5)], clears('exhaust_manifold', 'g_iron', .9), taps('exhaust_manifold', {'heat_shield': .8}),
            [drill((x, 118, 94), -Z, 5.4, 20, 0, mat='g_iron', tip=False) for x in (36, -36)], [lathe([(0, 0), (20, 0), (20, 14), (0, 14)], (0, 118, 100), -Z, 24, 'g_iron')]]
    add = []
    for sg in (1, 0, -1):
        o = hull(((sg * 137.5, 212), 19), ((sg * 163, 212), 11), ((sg * 112, 206), 11)) if sg else hull(((22.5, 212), 19), ((-22.5, 212), 19), ((48, 206), 11), ((-48, 206), 11), ((0, 235), 10.5))
        xs = [sg * 137.5] if sg else [22.5, -22.5]
        add.append(extrude(offset_poly(o, .4), 'y', 66.05, 67.02, 0, holes=[circle((x, 212), 15.4, 16) for x in xs] + [circle((f.seat[0], f.seat[2]), 4.7, 8) for f in L.F if f.part == 'exhaust_manifold' and ((f.seat[0] * sg > 100) if sg else abs(f.seat[0]) < 100)], mat='gasket_metal'))
    p = machine('exhaust_manifold', s, I, cuts, h=1.7, tris=4600, add=add)
    store.save('exhaust_manifold', p)


def heat_shield():
    prof = np.array([(88, 249), (108, 252), (128, 249), (143, 239), (149.4, 222), (150.6, 200), (151.4, 176), (150.6, 152), (145, 134)], float)
    prof = spline(prof, 2)
    xs = np.linspace(-156, 156, 40)
    seg = np.r_[0, np.cumsum(np.linalg.norm(np.diff(prof, axis=0), axis=1))]
    tn = np.gradient(prof, axis=0); tn /= np.linalg.norm(tn, axis=1, keepdims=True)
    nn = np.stack([-tn[:, 1], tn[:, 0]], 1)
    if nn[4, 0] < 0:
        nn = -nn
    pts = []
    seats = [f.seat for f in L.F if f.part == 'heat_shield']
    for i, (y, z) in enumerate(prof):
        for x in xs:
            h = 0
            for c in (-122, -41, 41, 122):          # pressed beads between the fixings
                h += 2.6 * np.exp(-((x - c) / 6.5) ** 2) * np.clip((seg[i] - 14) / 10, 0, 1) * np.clip((seg[-1] - 14 - seg[i]) / 10, 0, 1)
            h -= 5.0 * np.clip((abs(x) - 142) / 14, 0, 1) ** 1.6
            for q in seats:
                g = np.hypot(x - q[0], z - q[2])
                h *= np.clip((g - 9) / 9, 0, 1) if g < 18 and y > 140 else 1
            pts.append((x, y + nn[i, 0] * h, z + nn[i, 1] * h))
    V_ = np.array(pts)
    n = len(xs)
    F = [[i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j] for i in range(len(prof) - 1) for j in range(n - 1)]
    p = polys(V_, F, ALM)
    if (p.fn() @ V(0, 1, .4)).mean() < 0:
        p.t = p.t[:, ::-1]
    p = shell(p, .9)
    p = boolean(p, [extrude(round_poly([(131, 120), (131, 160), (143, 173), (190, 173), (190, 120)], [0, 9, 9, 0, 0], 4), 'y', 100, 200, 0, mat=ALM)])
    p = boolean(p, [lathe([(0, -20), (3.6, -20), (3.6, 20), (0, 20)], q, Y, 12, ALM) for q in seats])
    ws = [lathe([(3.4, -.3), (8.6, -.3), (8.6, .0), (3.4, .0)], q - (0, .0, 0), Y, 16, 'steel_zinc', closed=True) for q in seats]
    store.save('heat_shield', join(shade(p, 45), *ws))


# ---- starter -----------------------------------------------------------------------------------------------------------
def starter_piece(sy, sz, F, toward, roll=0.0):
    """Starter motor at (y, z), flange face at x = -178. F: its two bolts, toward: where the ring gear is, roll: degrees the solenoid is turned round the motor."""
    ca, sa = np.cos(np.radians(roll)), np.sin(np.radians(roll))
    rv = lambda x, y, z: V(x, y * ca - z * sa, y * sa + z * ca)
    c = V(0, sy, sz)
    f1, f2 = (f.seat for f in F)
    s = Sdf()
    s.add(ext(hull(((f1[1], f1[2]), 12.5), ((sy, sz), 34), ((f2[1], f2[2]), 12.5)), 'x', -181, -164, r=1.5), k=0)
    s.add(cyl(c + (-176, 0, 0), c + (-138, 0, 0), 36, 34, r=3), k=4)
    so = c + rv(0, -21, 47)
    s.add(cyl(so + (-164, 0, 0), so + (-134, 0, 0), 21, r=2), k=8)
    s.add(cyl(c + (-176, 0, 0), c + (-203, 0, 0), 25.5, 21, r=2), k=2)
    s.cut(cyl(c + (-210, 0, 0), c + (-150, 0, 0), 17.5, r=1), k=1)
    s.cut(placed(box((0, -14, -40), (60, 14, 40), 3), c + (-215, 0, 0), unit(toward), z=X), k=1)     # open toward the ring gear
    b = machine('starter nose', s, ALC, [[], [slab((-140, -200, 0), (-120, 0, 160), ALM) if not roll else slab(so + (-140, -26, -26), so + (-120, 26, 26), ALM)], clears('starter', 'g_alloy', .8, F=F)], h=1.4, tris=1700)
    out = [b]
    out.append(lathe([(34, 138), (34.4, 137), (34.4, 66), (33.8, 65), (0, 65)], c, -X, 34, 'steel_painted'))
    out.append(lathe([(34.8, 66), (34.8, 52), (32, 46), (26, 44), (12, 44), (11, 41), (0, 41)], c, -X, 34, ALC))
    out.append(lathe([(0, 176), (6.5, 176), (6.5, 204), (0, 204)], c, -X, 12, 'steel_bare'))
    out.append(extrude(gear(10, 10.5, 15.2, .62, .3, c[1:]), 'x', -192, -179, (0, 0), holes=[circle(c[1:], 6.4, 12)], mat='steel_bare'))
    out.append(lathe([(6.4, 160), (15.5, 160), (15.5, 178.6), (6.4, 178.6)], c, -X, 20, 'spring_steel', closed=True))
    # solenoid with its three terminals, field strap, through bolts, end cap screws
    out.append(lathe([(20.4, 134), (21, 133), (21, 86), (20.2, 85), (18, 84.4), (18, 76), (16.6, 74.6), (0, 74.6)], so, -X, 26, 'steel_zinc', mats=[None] * 4 + ['plastic_black'] * 3))
    for a, r_ in ((90, 10.5), (-90, 10.5)):
        q = so + rv(-74.6, r_ * np.cos(np.radians(a)), r_ * np.sin(np.radians(a)))
        out.append(join(lathe([(0, 0), (4, 0), (4, 15), (3.4, 15.8), (0, 15.8)], segs=10, mat='copper'), Fa.nut(8, 13, 6, 1.25, 'copper').move((0, 0, 1.4)), lathe([(7, 0), (7, 1.4), (4, 1.4)], segs=12, mat='steel_zinc')).along(X, q))
    out.append(extrude(rect(-3.2, -.4, 3.2, .4), 'z', 0, 11, 0, mat='brass').along(X, so + rv(-74.6, -12, 0)))
    q = so + rv(-70, 0, -10.5)
    out.append(sweep([q, q + rv(6, 0, -3), q + rv(6, 4, -12), q + rv(2, 7, -20), q + rv(0, 8, -26)], 1, section=rect(-.9, -5, .9, 5), mat='copper', up=(1, 0, 0)))
    for a in (25, 205):
        r = V(0, np.cos(np.radians(a)), np.sin(np.radians(a))) * 27
        out.append(Fa.hexhead(8, 5, 5.4, 'steel_zinc').along(X, c + r + (-45, 0, 0)))
    out.append(extrude(rect(-19, -11, 19, 11, 1.5), 'z', 0, .5, .15, mat='steel_chrome').turn(X, unit(V(0, .3, .95)), unit(V(0, -.95, .3)), c + V(-104, 0, 0) + unit(V(0, -.95, .3)) * 34.3))
    return join(*out)


def starter():
    F = [f for f in L.F if f.part == 'starter']
    store.save('starter', starter_piece(*L.STARTER, F, (0, .834, -.551)), V(-170, *L.STARTER))


def engine_mount_1():
    seats = [f.seat for f in L.F if f.part == 'engine_mount_1']
    t = V(134, -158, 26)
    s = Sdf()
    s.add(ext(hull(*(((q[0], q[2]), 14) for q in seats)), 'y', -100.4, -86, r=1.8), k=0)
    s.add(ext([(-96, 14), (-96, -34), (-112, -26), (-150, 2), (-182, 8), (-182, 18), (-134, 18), (-112, 14)], 'x', 129, 139, r=2.4), k=6)
    s.add(ext([(98, -96), (170, -96), (160, -128), (158, -178), (110, -178), (108, -128)], 'z', 8, 18, r=2.6), k=6)
    s.add(cyl(t - (0, 0, 20), t - (0, 0, 7), 25, r=2), k=5)
    s.cut(ext(hull(((134, -120), 7), ((134, -128), 7)), 'z', -10, 40, r=1), k=2)
    p = machine('engine_mount_1', s, 'iron_raw', [[slab((60, -92, -60), (200, -60, 60), 'iron_machined')], [slab((90, -190, 19), (180, -130, 60), 'iron_machined')], clears('engine_mount_1', 'g_iron', .9)], h=1.5, tris=1100)
    rb = lathe([(27, 19), (28, 20), (27.4, 25), (22.4, 31), (22.4, 34), (26, 38), (26, 41), (10, 42), (0, 42)], (134, -158, 0), Z, 28, 'rubber')
    cp = lathe([(26.6, 40), (28.6, 40), (28.6, 45), (20, 46), (0, 46)], (134, -158, 0), Z, 28, 'steel_zinc')
    st = Fa.shank(10, 26, pitch=1.5).turn(X, -Y, -Z, (134, -158, 45))
    store.save('engine_mount_1', join(p, rb, cp, st), (134, -101, -5))


if __name__ == '__main__':
    store.run({'oil_pump': oil_pump, 'water_pump': water_pump, 'alternator': alternator, 'alternator_strap': alternator_strap, 'thermostat': thermostat, 'distributor': distributor,
               'spark_plugs': spark_plugs, 'ignition_leads': ignition_leads, 'oil_filter': oil_filter, 'dipstick': dipstick, 'fuel_pump': fuel_pump, 'intake_manifold': intake_manifold,
               'carburetor': carburetor, 'air_cleaner': air_cleaner, 'vacuum_hose': vacuum_hose, 'exhaust_manifold': exhaust_manifold, 'heat_shield': heat_shield, 'starter': starter,
               'engine_mount_1': engine_mount_1})
