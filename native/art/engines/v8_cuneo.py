"""What the V8 of the Cuneo has of its own: finned covers, an open air cleaner, a gearbox with the final drive in it. RTR_ENGINE=v8_cuneo blender -b --python v8_cuneo.py -- [part ...]"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
import v8_gearbox as G8
from v8_core import FL, tob
from v8_outside import CC

XE, XB, B = L.TAILX, -376.0, L.COUNTER
D, W = V(*L.FINAL), L.FLANGE
own = lambda p: [f for f in L.F if f.part == p]
outline = G8.outline


# ---- covers ---------------------------------------------------------------------------------------------------------------------
def valve_cover():
    """Cast, with ribs along the top. Drawn twice, like the plain one."""
    s = Sdf()
    s.add(ext(rect(-224, -76, 224, 64, 15), 'z', 330, 407.4, r=9, draft=2.2, ref=336), k=0)
    s.add(ext(rect(-236.6, -87, 236.6, 75, 9), 'z', 330, 339, r=1.6), k=5)
    vs = [f for f in FL if f.part == 'valve_cover_l']
    for f in vs:
        s.add(cyl(V(*f.seat[:2], 330), V(*f.seat[:2], 339.4), 11, 10, r=1), k=4)
    for v in (-58, -45, -32, 32, 45):
        s.add(ext([(-206, 399), (206, 399), (202, 413.6), (-202, 413.6)], 'y', v - 2.4, v + 2.4, r=1.2), k=3)
    for v in (-19, -6, 7, 20):                          # the middle ribs make room for the name and the filler
        s.add(ext([(-206, 399), (-112, 399), (-114, 413.6), (-202, 413.6)], 'y', v - 2.4, v + 2.4, r=1.2), k=3)
        s.add(ext([(158, 399), (206, 399), (202, 413.6), (160, 413.6)], 'y', v - 2.4, v + 2.4, r=1.2), k=3)
    s.add(ext(rect(-102, -25, 78, 26, 5), 'z', 399, 410, r=1.4), k=2)
    s.add(cyl((L.CAPX, L.CAPV, 385), (L.CAPX, L.CAPV, 414.4), 31, 27, r=1.5), k=5)
    for x in (-190, -130, -70, 0, 70, 130, 190):        # short ribs down both flanks
        if min(abs(x - f.seat[0]) for f in vs if f.seat[1] > 0) > 14:
            s.add(ext([(58, 335), (72, 335), (72, 341), (62, 394), (56, 394)], 'x', x - 2.2, x + 2.2, r=1.2), k=3)
    s.cut(ext(rect(-221, -73, 221, 61, 13), 'z', 300, 404.2, r=5, draft=2.2, ref=336), k=1.5)
    s.cut(cyl((L.CAPX, L.CAPV, 380), (L.CAPX, L.CAPV, 430), 19, r=.4), k=1)
    cuts = [[slab((-300, -200, 250), (300, 200, 334), ALM)], [slab((-150, -70, 412.8), (90, 60, 430), ALM), slab((90, -70, 412.8), (215, -29.4, 430), ALM), slab((90, 29.4 + L.CAPV + 5, 412.8), (215, 60, 430), ALM), slab((157, -29, 412.8), (215, 38, 430), ALM),
             slab((-215, -70, 412.8), (-149, 60, 430), ALM)], [slab((L.CAPX - 34, L.CAPV - 34, 414), (L.CAPX + 34, L.CAPV + 34, 440), ALM)], clears('valve_cover_l', 'g_alloy', .9, F=FL)]
    add = [text('FAZZARI', 25, 1.3, ALM).turn(-X, -Y, Z, (-12, -3, 409.8)), text('OTTO  V', 9, .9, ALM).turn(-X, -Y, Z, (-12, 17, 409.8))]
    p = machine('valve_cover_l', s, ALC, cuts, h=1.7, tris=6500, add=add)
    store.save('valve_cover_l', tob(p), L.world((0, 0, 336)))


# ---- air cleaner -----------------------------------------------------------------------------------------------------------------
HALF_ = 55.0                                        # half the distance of the two round ends


def loop(r, m=17):
    """An outline r wide: a circle round the carburetor when small, two half circles with straight sides when large."""
    h = HALF_ * np.clip((r - 66) / 30, 0, 1)
    a, b = np.linspace(-np.pi / 2, np.pi / 2, m), np.linspace(np.pi / 2, 3 * np.pi / 2, m)
    return np.concatenate([np.stack([h + r * np.cos(a), r * np.sin(a)], 1), np.stack([-h + r * np.cos(b), r * np.sin(b)], 1)])


def oval(prof, mats, m=17):
    """A closed profile (width, height) led round that outline."""
    pts = np.concatenate([np.c_[loop(r, m), np.full(2 * m, z)] for r, z in prof]) + CC * [1, 1, 0]
    n, k = 2 * m, len(prof)
    out = []
    for j in range(k):
        q = [[j * n + i, j * n + (i + 1) % n, (j + 1) % k * n + (i + 1) % n, (j + 1) % k * n + i] for i in range(n)]
        out.append(polys(pts, q, mats[j] if isinstance(mats, (list, tuple)) else mats))
    p = join(*out)
    return outward(shade(p, 38))


def air_cleaner():
    a, b = L.AIR, L.AIR + 62
    base = oval([(60, a - 2.6), (60, a + 2), (70, a + 2), (76, a + 4), (106, a + 4), (110, a + 5), (112, a + 10), (113.4, a + 11), (115, a + 10), (113.4, a + 4), (111, a + 2.4), (106.4, a + 2.4), (76.4, a + 2.4), (70.4, a + .6), (61.4, a + .6), (61.4, a - 2.6)], BLACK)
    rub = ring([(57, a - .4), (66.5, a - .4), (66.5, a + .5), (57, a + .5)], CC, Z, 32, 'rubber')
    store.save('air_box', join(base, rub), CC + (0, 0, a))
    # open all round: you see the paper between two plates
    m = 60
    t = np.arange(4 * m)
    q = loop(108, 2 * m)
    c = np.sign(q[:, :1]) * [[HALF_, 0]]
    d = q - np.where(np.abs(q[:, :1]) > HALF_, c, q * [1, 0])
    d /= np.linalg.norm(d, axis=1, keepdims=True)
    zz = extrude(ccw(q - d * np.where(t % 2 == 0, 2.5, 13)[:, None]) + CC[:2], 'z', a + 10, a + 63, 0, holes=[ccw(loop(82, 14)) + CC[:2]], mat='filter_paper')
    rg = [oval([(79, z0), (107, z0), (109, z0 + 1.6), (109, z1 - 1.6), (107, z1), (79, z1), (77.6, z1 - 1.4), (77.6, z0 + 1.4)], 'rubber') for z0, z1 in ((a + 4.6, a + 13), (a + 58, a + 66.4))]
    mesh_ = [oval([(108.8, z), (109.7, z + .9), (108.8, z + 1.8), (107.9, z + .9)], ZINC, m=13) for z in (a + 21, a + 29.5, a + 38, a + 46.5)]
    store.save('air_filter', join(zz, *rg, *mesh_), CC + (0, 0, a + 36))
    # a cast lid with ribs, as low as the engine lid wants it
    lid = oval([(4, b + 9.6), (4, b + 11.4), (16, b + 11.4), (18, b + 9.4), (30, b + 9), (98, b + 9), (109, b + 6.6), (114, b + 1), (114.6, b - 4), (112.4, b - 4.6), (111, b - .4), (106, b + 4.6), (98, b + 5.2), (30, b + 5.2), (18, b + 5.4)], ALC)
    ribs = []
    for y in np.arange(-84, 85, 12):
        l = HALF_ + np.sqrt(max(0, 100 ** 2 - y * y)) - 6
        if abs(y) < 30:                                 # a gap for the wing nut and the name
            ribs += [extrude([(sg * 96, b + 8), (sg * l, b + 8), (sg * (l - 3), b + 14), (sg * 98, b + 14)] if sg > 0 else [(-l, b + 8), (-96, b + 8), (-98, b + 14), (-(l - 3), b + 14)], 'y', y - 1.9, y + 1.9, .7, mat=ALC).move(CC * [1, 1, 0]) for sg in (1, -1)]
        else:
            ribs.append(extrude([(-l, b + 8), (l, b + 8), (l - 3, b + 14), (-(l - 3), b + 14)], 'y', y - 1.9, y + 1.9, .7, mat=ALC).move(CC * [1, 1, 0]))
    tops = [extrude(rect(-2, -1.1, 2, 1.1), 'z', 0, .1, 0, mat=ALM)][:0]
    nm = [text('CUNEO', 19, 1.6, ALM).turn(-X, -Y, Z, CC * [1, 1, 0] + (sg * 60, 0, b + 8.9)) for sg in ()]
    side = text('CUNEO', 17, 1.5, ALM).turn(Y, -X, Z, CC * [1, 1, 0] + (-56, 0, b + 8.8))              # to be read from behind the car
    store.save('air_box_lid', join(lid, *ribs, side, *tops, *nm), CC + (0, 0, b + 8))


# ---- gearbox ---------------------------------------------------------------------------------------------------------------------
def dress_gearbox():
    CZ = L.CABLE[1]
    s = Sdf()
    s.add(rev([(164, -250), (164, -298), (150, -324), (114, -352), (88, -376), (60, -384)][::-1], (0, 0, 0), X, r=2), k=0)
    s.add(cyl((-250, 0, 0), (-267, 0, 0), 172, r=1.5), k=4)
    s.add(ext(outline(), 'x', XE - 4, XB + 14, r=2), k=16)
    s.add(ext(outline(8), 'x', XE - 4, XE + 12, r=2), k=5)
    s.add(cyl(D - (0, 106, 0), D + (0, 106, 0), 98, 98, r=16), k=16)                                   # the drum of the final drive
    for sg in (1, -1):
        s.add(cyl(D + (0, sg * 80, 0), D + (0, sg * 114, 0), 66, 58, r=3), k=7)
        s.add(cyl(D + (0, sg * 100, 0), D + (0, sg * 124.6, 0), 43, 41, r=1.5), k=4)
        for a in np.radians(np.arange(9) * 40 + 10):
            u = V(np.cos(a), 0, np.sin(a))
            s.add(placed(ext([(118, 38), (113, 56), (107, 76), (92, 100), (20, 101), (20, 84), (70, 50)], 'z', -3, 3, r=1.7), D, V(0, sg, 0), u), k=5)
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
    for x in (-578, -600):
        s.add(ext(outline(4.4), 'x', x - 2.6, x + 2.6, r=1.7), k=4)
    s.add(ext(rect(-556, -43, -462, 43, 9), 'z', 66, 84, r=2), k=5)                  # top lid
    s.add(cyl((-470, 46, -118), (-470, 66, -134), 16, 14.5), cyl((-590, 0, -130), (-590, 0, -152), 16, 14.5), cyl((-596, 50, -30), (-596, 74, -30), 14, 12), k=5)
    s.cut(rev([(157, -240), (157, -296), (143, -320), (108, -346), (76, -366), (40, -370)][::-1], (0, 0, 0), X), k=2)
    s.cut(ext(outline(-6.4), 'x', XE - 20, -396, r=5), k=1)
    q1, q2 = (f.seat[1:] for f in own('starter'))
    s.add(ext(hull((q1, 15.5), ((sy, sz), 39), (q2, 15.5), n=26), 'x', -268, -250, r=1.5), k=3)
    s.cut(cyl((-240, 0, 0), (-296, 0, 0), 155, r=1), k=1)
    s.cut(cyl((-240, sy, sz), (-287, sy, sz), 28.6, r=1), k=1)
    s.cut(box((-269, -109, -200), (-240, 109, -50), 2), k=1.5)
    s.cut(box((-354, 88, CZ - 25), (-322, 180, CZ + 7), 5), k=1.5)
    cuts = [[slab((-252, -300, -300), (-200, 300, 300), ALM)], [slab((XE - 40, -300, -300), (XE, 300, 300), ALM)], [slab((-566, -53, 82), (-452, 53, 100), ALM)],
            [extrude(hull((q1, 14.5), ((sy, sz), 36.5), (q2, 14.5), n=26), 'x', -255.2, -240, 0, mat=ALM)],
            [lathe([(0, 0), (42.2, 0), (42.2, 24), (24, 24), (24, 40), (0, 40)], (-398, 0, 0), X, 32, 'g_alloy'), lathe([(0, 0), (26.2, 0), (26.2, 18), (0, 18)], (-398, *B), X, 24, 'g_alloy')],
            clears('gearbox', 'g_alloy', .9), taps('gearbox', {'starter': 14, 'gearbox_cover': 12})]
    add = G8.lid((-509, 0, 82), X, Z, 47, 43, [(a, b) for a in (-38, 0, 38) for b in (-34, 34)])
    add.append(text('CUNEO', 15, .8, ALC).turn(Y, -X, Z, (-509, 0, 88)))
    add += [hx(22, 9, 14, ZINC).along(unit((0, 20, -16)), (-470, 65.6, -133.7)), hx(22, 10, 15, ZINC).along(-Z, (-590, 0, -151.6))]
    add.append(join(hx(22, 8, 0, 'brass'), lathe([(8, 8), (8, 20), (6.4, 22), (0, 22)], segs=12, mat='plastic_black')).along(Y, (-596, 73.6, -30)))
    add.append(lathe([(3, -3), (3, 7), (6.6, 8), (6.6, 14), (5.4, 16), (0, 16)], (-600, 0, 78), Z, 12, ZINC))
    for sg in (1, -1):
        q, d = D + (0, sg * 124.6, 0), V(0, sg, 0)
        add.append(ring([(28, -4), (39, -4), (39, .8), (37.5, 1.6), (28, 1)], q, d, 32, 'rubber'))
        add.append(shade(lathe([(15, -10), (27.6, -10), (27.6, -3), (29, -1.6), (48.6, -1.6), (50, -.2), (50, 4.4), (49, 5.4), (24, 5.4), (22.6, 1.2), (10.4, 1), (9.6, 4), (8, 5), (0, 5.2)], q, d, 40, GROUND), 40))
        add += [blind(q + V(41 * np.cos(a), sg * 5.42, 41 * np.sin(a)), d, 4.1, 10) for a in np.radians(np.arange(6) * 60 + 30)]
        add += [hx(13, 7, 9, ZINC, segs=12).along(d, D + V(75 * np.cos(a), sg * 105.6, 75 * np.sin(a))) for a in np.radians(np.arange(9) * 40 + 30)]
    add.append(lathe([(17.4, 336), (17.4, 378), (44, 378), (44, 371), (26, 367), (21.6, 364), (21.6, 336)], (0, 0, 0), -X, 28, ZINC, closed=True))
    add.append(lathe([(22, 336.6), (35, 336.6), (38, 340), (38, 351), (36, 353), (22, 353)], (0, 0, 0), -X, 32, 'spring_steel', closed=True))
    add += G8.release(CZ)
    store.save('gearbox', machine('gearbox', s, ALC, cuts, h=2.5, tris=13000, add=add, rough=2.4), (-252, 0, 0))


def dress_tail():
    """Closed at the end; the shift rod comes in from behind."""
    T = L.TAILE
    s = Sdf()
    s.add(ext(outline(8), 'x', XE - 12.6, XE + 4, r=1.5), k=0)
    s.add(ext(outline(-2), 'x', XE - 40, XE, r=6), k=5)
    s.add(ext(outline(-10), 'x', -649, XE - 20, r=9), k=10)
    s.add(ext(hull(((0, 0), 60), ((0, -26), 56), n=36), 'x', T, -630, r=14, draft=4, ref=-650), k=8)     # the end stays above the mount
    s.add(ext(rect(-690, -38, -628, 38, 12), 'z', 20, 77, r=6), k=10)
    s.add(ext(rect(-728, -56, -672, 56, 8), 'z', -84, -66, r=2), k=5)
    for y in (-44, 0, 44):
        s.add(ext([(-726, -72), (-674, -72), (-660, -20), (-732, -20)], 'y', y - 3.5, y + 3.5, r=1.8), k=6)
    s.add(cyl((-700, 40, -84), (-700, 40, -58), 15, 13), cyl((-700, -40, -84), (-700, -40, -58), 15, 13), k=5)
    s.add(cyl((T + 16, 0, 0), (T - 6, 0, 0), 40, 37, r=3), cyl((-630, *B), (-653.6, *B), 32, 29, r=3), k=5)
    for a in np.radians((20, 70, 110, 160)):
        u = V(0, np.cos(a), np.sin(a))
        s.add(tube([V(T - 1, 0, 0) + u * 26, V(T + 8, 0, 0) + u * 50, V(XE - 24, 0, 0) + u * 62], 3.6), k=4)
    s.add(cyl((T + 10, 0, 58), (T - 14, 0, 58), 15, 13.6, r=1.5), k=5)
    for f in own('gearbox_cover'):
        s.add(cyl(V(XE + 2, *f.seat[1:]), V(XE - 13, *f.seat[1:]), 11, 10.4, r=1.2), k=4)
    s.cut(ext(outline(-17), 'x', -641, XE + 30, r=5), k=1)
    s.cut(ext(hull(((0, 0), 50), ((0, -22), 45), n=30), 'x', T + 9, XE + 30, r=5), k=1)
    s.cut(ext(rect(-676, -30, -600, 30, 6), 'z', 24, 71.6, r=3), k=2)
    s.cut(box((-780, -90, -170), (-657, 90, -82.4), 2), k=1.5)
    cuts = [[slab((XE - .05, -200, -200), (-560, 200, 200), ALM)], [slab((-740, -70, -110), (-660, 70, -82), ALM)], clears('gearbox_cover', 'g_alloy', .9), taps('gearbox_cover', {'engine_mount_3': 10})]
    q = V(T - 14, 0, 58)
    add = [extrude(outline(2), 'x', XE - .4, XE + .4, 0, holes=[outline(-6.3)], mat='gasket_paper'), ring([(7.2, -2), (12, -2), (12, 2.6), (11, 3.2), (7.2, 3.2)], q, -X, 20, 'rubber'),
           lathe([(7, -14), (7, 20), (6, 21), (0, 21)], q, -X, 16, GROUND), extrude(rect(-9, -9, 9, 9, 3), 'x', T - 33, T - 21, 1, mat=RAW).move((0, 0, 58)), Fa.hexhead(13, 7, 9, ZINC).along(Z, (T - 27, 0, 67))]
    store.save('gearbox_cover', machine('gearbox_cover', s, ALC, cuts, h=1.9, tris=5200, add=add), (XE, 0, 0))


def gears():
    """The V8's gears with a shorter end: no propeller shaft here."""
    save, got = store.save, {}
    store.save = lambda n, p, o=None, **k: got.update({n: p})
    try:
        G8.synchro_set()
    finally:
        store.save = save
    p = got['synchro_set']
    far = p.v[:, 0] < -640
    p.v[far, 0] = -640 + (p.v[far, 0] + 640) * (76 / 199)
    store.save('synchro_set', p, (-500, 0, 0))


if __name__ == '__main__':
    store.run({'valve_cover_l': valve_cover, 'air_cleaner': air_cleaner, 'gearbox': dress_gearbox, 'gearbox_cover': dress_tail, 'synchro_set': gears})
