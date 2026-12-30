"""Crankshaft, pistons with rods, bearing caps, rear seal, flywheel and clutch."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *

GROUND, RAW = 'steel_bare', 'iron_raw'


def arc(r, a0, a1, n, c=(0, 0)):
    a = np.radians(np.linspace(a0, a1, n))
    return np.stack([c[0] + r * np.cos(a), c[1] + r * np.sin(a)], 1)


def crankshaft():
    # web: round the pin, over the main journal, with the counterweight as a wide foot. Both faces are flat, the rods run between them.
    b = np.degrees(np.arcsin((31 - 27.5) / 34))
    side = [(31.2, 6), (34, 2), (44, 0), (51.5, -5)]
    o = np.concatenate([arc(27.5, b, 180 - b, 15, (0, 34)), [(-x, z) for x, z in side], arc(54, 188, 352, 19), side[::-1]])
    web = extrude(round_poly(o, [0] * 15 + [6, 5, 5, 3] + [0] * 19 + [3, 5, 5, 6], 2), 'x', -7.5, 7.5, (2.2, 2.2), mat=RAW)
    out = []
    for c, x in enumerate(L.CYL):
        up = 1 if L.UPC[c] else -1
        for sx in (1, -1):
            q = web if up > 0 else web.rot(X, 180)
            out.append(q.move((x + sx * 19.5, 0, 0)))
        j = lathe([(22.5, -12), (20.6, -11.2), (20, -9.6), (20, 9.6), (20.6, 11.2), (22.5, 12)], (x, 0, up * L.THROW), X, 20, GROUND)
        j = shade(j, 50)
        out.append(j)
        out.append(lathe([(1.8, 20.05), (0, 20.05)], (x, 0, up * L.THROW), unit((0, .8, up)), 8, 'steel_black'))
    m = [(147, 178), (67, 93), (-13, 13), (-93, -67), (-178, -147)]
    for a, b in m:
        out.append(shade(lathe([(27, a - .3), (24.7, a + .8), (24, a + 2.4), (24, b - 2.4), (24.7, b - .8), (27, b + .3)] if abs(a + b) < 200 else
                               [(27, a - .3), (24.7, a + .8), (24, a + 2.4), (24, b)] if a > 0 else [(24, a), (24, b - 2.4), (24.7, b - .8), (27, b + .3)], (0, 0, 0), X, 24, GROUND), 50))
        out.append(lathe([(1.8, 24.05), (0, 24.05)], ((a + b) / 2, 0, 0), unit((0, .5, 1)), 8, 'steel_black'))
    # nose with key and threaded end, rear flange with pilot bore
    nose = lathe([(0, 188), (7.05, 190), (7.05, 233.8), (8, 235), (14.8, 235), (16, 233.8), (16, 178), (24, 178)][::1], (0, 0, 0), X, 26, GROUND, mats=['steel_black', 'steel_thread', GROUND, GROUND, GROUND, GROUND, GROUND])
    nose = Piece(nose.v, nose.t[:, ::-1], nose.m)
    out.append(shade(nose))
    out.append(extrude(rect(200, -2.5, 230, 2.5, 1.2), 'z', 13, 17.0, .3, mat=GROUND))
    fl = lathe([(0, 178), (35, 178), (36, 178.8), (36, 189.3), (35.3, 190), (11, 190), (10, 189), (10, 172), (0, 170)], (0, 0, 0), -X, 36, GROUND)
    fl = boolean(fl, [drill((-190, f.seat[1], f.seat[2]), -X, 5.05, 11, .6, 12, 'steel_black', tip=False, segs=12) for f in L.F if f.part == 'flywheel'])
    out.append(shade(fl))
    store.save('crankshaft', join(*out), (0, 0, 0))


def piston_top():
    """Piston, pin and rings of the 72 mm bore, pin in the origin. Other bores scale it."""
    prof = [(0, -22), (33.4, -22), (35.8, -20.6), (35.93, 0), (35.9, 9.6), (32.2, 9.6), (32.2, 13.4), (35.8, 13.4), (35.8, 16.8), (32.4, 16.8), (32.4, 18.7), (35.75, 18.7), (35.7, 22.4),
            (32.4, 22.4), (32.4, 24.1), (35.6, 24.1), (35.4, 31.2), (34.6, 32), (24.5, 32), (22.8, 30.8), (0, 30.8)]
    top = shade(lathe(prof[4:], segs=24, mat='alloy_machined'))
    b = lathe(prof[:5] + [(0, 9.6)], segs=24, mat='alloy_machined')
    s = Sdf().add(cyl((0, 0, -60), (0, 0, 14), 31.4, 30.4, r=5), k=0)
    for sx in (1, -1):
        s.cut(Sdf().add(cyl((sx * 13.5, 0, 0), (sx * 40, 0, 0), 14.5, r=1.5), box((sx * 13.5, -10, 0), (sx * 40, 10, 30), 2), k=4), k=2)
    cav = solid(s, 'alloy_cast', 1.3, 300)
    win = [ext_box(sx, 'alloy_cast') for sx in (1, -1)]
    b = boolean(b, cav)
    b = boolean(b, win)
    b = boolean(b, lathe([(0, -50), (9.05, -50), (9.05, 50), (0, 50)], (0, 0, 0), X, 18, 'alloy_machined'))
    b = tidy(b, 430, guard=(), angle=36)
    k = b.v[b.t][:, :, 2].min(1) < 9.55                 # the lid where the two meet is not needed
    b = join(Piece(b.v, b.t[k], b.m[k]) if b.n is None else Piece(b.v, b.t[k], b.m[k], b.n[k], None if b.uv is None else b.uv[k]), top)
    pin = lathe([(5.4, -27), (8.2, -27), (9, -26.2), (9, 26.2), (8.2, 27), (5.4, 27)], (0, 0, 0), X, 14, 'steel_chrome', closed=True)
    rings = []
    for z0, z1, a0, mt in ((22.55, 23.95, 80, 'spring_steel'), (16.95, 18.55, 200, 'spring_steel'), (9.8, 13.2, 320, 'steel_bare')):
        o = np.concatenate([arc(35.98, 3, 357, 17), arc(33.2, 357, 3, 13)])
        rings.append(extrude(o, 'z', z0, z1, 0, mat=mt).rot(Z, a0))
    return join(b, pin, *rings)


def piston_parts():
    # rod: eye, I-beam, upper half of the big end, bolts
    r = Sdf()
    r.add(cyl((-10.5, 0, 0), (10.5, 0, 0), 13.6, r=1.5), k=0)
    r.add(ext([(-8.5, -8), (8.5, -8), (12.5, -98), (-12.5, -98)], 'x', -7, 7, r=1.6), k=5)
    r.add(cyl((-11, 0, -118), (11, 0, -118), 27.5, r=1.5), k=8)
    for y in (26.5, -26.5):
        r.add(cyl((0, y, -124), (0, y, -103), 8, 7.6, r=1.4), k=3)
    for sx in (1, -1):
        r.cut(ext([(-4.6, -19), (4.6, -19), (7.8, -86), (-7.8, -86)], 'x', min(sx * 2.4, sx * 20), max(sx * 2.4, sx * 20), r=1.3), k=1)
    mill = 'iron_machined'
    rod = machine('rod', r, RAW, [[slab((-40, -60, -170), (40, 60, -118), mill)], [lathe([(0, -40), (22, -40), (22, 40), (0, 40)], (0, 0, -118), X, 28, mill)],
                                  [lathe([(0, -40), (9.1, -40), (9.1, 40), (0, 40)], (0, 0, 0), X, 18, mill)]], h=.95, tris=440)
    sh = extrude(np.concatenate([arc(22, 0, 180, 10), arc(20.05, 180, 0, 10)]) + [0, -118], 'x', -10.5, 10.5, 0, mat='steel_chrome')
    st = []
    import fasteners
    for y in (26.5, -26.5):
        st.append(fasteners.shank(8, 34, pitch=1.0, segs=9).move((0, y, -118 - 8)))
        st.append(lathe([(3.9, -.5), (3.9, 9)], (0, y, -127), Z, 9, 'steel_zinc'))
        st.append(extrude(circle((0, 0), 6.6, 8, 22.5), 'z', 0, 4, .6, mat='steel_black').move((0, y, -103.4)))
    return join(piston_top(), rod, sh, *st)


def ext_box(sx, mat):
    """Relief at the sides of the skirt so the counterweights pass."""
    o = round_poly([(-19, -40), (19, -40), (19, -9), (13, -3), (-13, -3), (-19, -9)], 4, 2)
    return extrude(o, 'x', 28.5 if sx > 0 else -50, 50 if sx > 0 else -28.5, 0, mat=mat)


def pistons():
    p = piston_parts()
    for c, x in enumerate(L.CYL):
        z = (L.THROW if L.UPC[c] else -L.THROW) + L.ROD
        q = p.move((x, 0, z))
        q = join(q, text(str(c + 1), 9, .35, 'steel_black').move((x + 27, 0, z + 31.9)))
        store.save(f'piston_{c + 1}', q, (x, 0, z))


def rod_caps():
    s = Sdf().add(cyl((-11, 0, 0), (11, 0, 0), 27.2, r=1.5), k=0)
    for y in (26.5, -26.5):
        s.add(cyl((0, y, -33), (0, y, 6), 8.4, 8, r=1.2), k=3)
    s.add(ext([(-9, -22), (9, -22), (6, -32), (-6, -32)], 'x', -4, 4, r=1.5), k=3)
    mill = 'iron_machined'
    seat = [f for f in L.F if f.part == 'rod_cap_1']
    z0 = L.THROW
    cuts = [[slab((-40, -60, 0), (40, 60, 40), mill)], [lathe([(0, -40), (22, -40), (22, 40), (0, 40)], (0, 0, 0), X, 28, mill)],
            [spotface((0, y, -30), -Z, 9.8, 12, mill) for y in (26.5, -26.5)], [drill((0, y, -30), -Z, 4.3, 60, .4, 10, mill, tip=False, segs=12) for y in (26.5, -26.5)]]
    p = machine('rod_cap', s, RAW, cuts, h=.95, tris=300)
    sh = extrude(np.concatenate([arc(20.05, 180, 360, 10), arc(22, 360, 180, 10)]), 'x', -10.5, 10.5, 0, mat='steel_chrome')
    p = join(p, sh)
    for c, x in enumerate(L.CYL):
        store.save(f'rod_cap_{c + 1}', p.move((x, 0, L.THROW if L.UPC[c] else -L.THROW)), (x, 0, L.THROW if L.UPC[c] else -L.THROW))


def main_caps():
    for c, x in enumerate(L.MAIN):
        a, b = (x - 8.5, x + 8.5) if abs(x) < 100 else (151.5, 177.9) if x > 0 else (-177.9, -151.5)
        o = round_poly([(-45.3, 0), (-45.3, -37), (-40, -42), (-22, -42), (-15, -46), (15, -46), (22, -42), (40, -42), (45.3, -37), (45.3, 0)], [0, 3, 3, 4, 4, 4, 4, 3, 3, 0], 2)
        o = np.concatenate([o, arc(26, 0, -180, 17)])
        p = extrude(o, 'x', a, b, 1.0, mat=RAW)
        p = boolean(p, [q for q in clears(f'main_cap_{c + 1}', 'iron_machined', .8)])
        p = shade(p)
        sh = extrude(np.concatenate([arc(24.05, 180, 360, 11), arc(26, 360, 180, 11)]), 'x', max(a, x - 9.6), min(b, x + 9.6), 0, mat='steel_chrome')
        t = text(str(c + 1), 9, .5, RAW).turn(Y, X, -Z, ((a + b) / 2, 0, -46.2))
        store.save(f'main_cap_{c + 1}', join(p, sh, t))


def rear_seal():
    o = np.concatenate([arc(59, 25, 155, 14), [(-62, 10), (-66, -20), (-66, -52), (66, -52), (66, -20), (62, 10)]])
    o = round_poly(o, [0] * 14 + [8, 8, 0, 0, 8, 8], 3)
    mill = 'alloy_machined'
    b = extrude(o, 'x', -184, -178, (.8, 0), holes=[circle((0, 0), 42.5, 36)], mat='alloy_cast', steps=1)
    ring = lathe([(42.4, 0), (49.5, 0), (49.5, 11), (48.6, 12), (43, 12), (42.4, 11.4)], (-178, 0, 0), -X, 36, 'alloy_cast', closed=True, mats=['alloy_cast'] * 3 + [mill] * 3)
    ribs = [extrude(ccw([(49 * np.cos(a) - 1.8 * np.sin(a), 49 * np.sin(a) + 1.8 * np.cos(a)), (60 * np.cos(a) - 1.4 * np.sin(a), 60 * np.sin(a) + 1.4 * np.cos(a)), (60 * np.cos(a) + 1.4 * np.sin(a), 60 * np.sin(a) - 1.4 * np.cos(a)), (49 * np.cos(a) + 1.8 * np.sin(a), 49 * np.sin(a) - 1.8 * np.cos(a))]),
                    'x', -187.5, -183, .5, mat='alloy_cast') for a in np.radians((60, 120, 195, 225, 315, 345))]
    foot = extrude(rect(-66, -52, 66, -45.5, 1), 'x', -190, -183, .6, mat='alloy_cast')
    bosses = [lathe([(0, 0), (8.6, 0), (8.2, 2.4), (0, 2.4)], (-184, f.seat[1], f.seat[2]), -X, 14, 'alloy_cast', mats=[None, None, mill]) for f in L.F if f.part == 'rear_main_seal']
    b = join(b, *ribs, foot, *bosses)
    for f in L.F:
        if f.part == 'rear_main_seal':
            b = join(b, lathe([(3.2, .02), (0, .02)], f.seat, -X, 10, 'steel_black'))
    lip = lathe([(36.02, 5), (37.2, 3.4), (39.5, 2.5), (42.4, 2.5), (42.4, 11.2), (40.5, 11.6), (39.8, 6), (38, 7.4), (36.6, 6.4)], (-178, 0, 0), -X, 36, 'rubber', closed=True)
    gar = lathe([(38.2, 7.2), (39.4, 7.2), (39.4, 8.4), (38.2, 8.4)], (-178, 0, 0), -X, 28, 'spring_steel', closed=True)
    ga = extrude(offset_poly(ccw(o), .4), 'x', -178.45, -177.6, 0, holes=[circle((0, 0), 43, 24)], mat='gasket_paper')
    store.save('rear_main_seal', join(b, ga, shade(lip, 50), gar), (-184, 0, 0))


def gear(n, r0, r1, w0=.62, w1=.34, c=(0, 0), phase=0.0, k=4):
    """Outline of a gear: n teeth between root r0 and tip r1, widths as a share of the pitch."""
    pts = []
    for i in range(n):
        a = 2 * np.pi * (i + phase) / n
        h = np.pi / n
        for da, r in ((-w0 * h, r0), (-w1 * h, r1), (w1 * h, r1), (w0 * h, r0)):
            pts.append((c[0] + r * np.cos(a + da), c[1] + r * np.sin(a + da)))
    return np.array(pts)


def flywheel():
    mill = 'iron_machined'
    pr = [(14, 0), (37, 0), (38.5, 1), (41, 8), (92, 8), (100.5, 9.5), (101, 12), (101, 23.2), (100.2, 24), (57, 24), (55.6, 22.8), (54, 15), (52, 14), (14, 14)]
    b = lathe(pr, (-190, 0, 0), -X, 40, RAW, closed=True, mats=[mill, mill, RAW, RAW, RAW, mill, mill, mill, 'steel_bare', mill, mill, mill, mill, mill])
    h = [drill((-204, f.seat[1], f.seat[2]), -X, 5.4, 30, .5, 20, mill, tip=False, segs=12) for f in L.F if f.part == 'flywheel']
    h2 = [drill((-214, f.seat[1], f.seat[2]), -X, 4.05, 30, .6, 10, 'steel_black', tip=False, segs=10) for f in L.F if f.part == 'clutch']
    h3 = [drill((-198, 84 * np.cos(a), 84 * np.sin(a)), X, 5, 6, .4, 10, mill, segs=12) for a in np.radians((14, 31, 48))]   # balancing
    b = shade(boolean(boolean(b, h + h2), h3))
    pins = [lathe([(0, -8), (3, -8), (3, 4.4), (2.2, 5.2), (0, 5.2)], (-214, 93 * np.cos(a), 93 * np.sin(a)), -X, 10, 'steel_bare') for a in np.radians((30, 150, 270))]
    ring = extrude(gear(92, 103.8, 108, .60, .30), 'x', -206, -195, 0, holes=[circle((0, 0), 100.6, 30)], mat='steel_bare')
    store.save('flywheel', join(b, *pins, ring), (-202, 0, 0))


def clutch_piece(bolts=None):
    """Cover, plate, fingers and disc against a flywheel face at x = -214. bolts: (y, z) of its bolt holes."""
    # pressed cover: flange, wall, inner ring; three windows show the pressure plate
    th = 2.4
    out = [(101, 0), (101, th), (86.6, th), (84.6, 5), (83.4, 19), (79.6, 24), (62, 26.5), (58, 26.5)]
    inn = [(58, 24.2), (61.6, 24.2), (78, 21.8), (81, 18), (82.2, 3.6), (85.2, 0)]
    c = lathe(out + inn, (-214, 0, 0), -X, 36, 'steel_painted', closed=True)
    win = []
    for a in np.radians((30, 90, 150, 210, 270, 330)):
        w = extrude(rect(-15, 0, 15, 14, 3, 2), 'z', 66, 95, 0, mat='steel_painted')
        u = V(0, np.cos(a), np.sin(a))
        win.append(w.turn(np.cross(-X, u), -X, u, (-214 - 6.5, 0, 0)))
    holes = [drill((-216.4, *q), -X, 4.5, 30, 0, 10, 'steel_painted', tip=False, segs=8) for q in bolts]
    c = shade(boolean(boolean(c, win), holes))
    plate = lathe([(58, 8.4), (79.6, 8.4), (78.6, 17), (66, 19.5), (59, 17)], (-214, 0, 0), -X, 30, RAW, closed=True, mats=['steel_bare'] + [RAW] * 4)
    fing = []
    n = 15
    for i in range(n):
        a = 2 * np.pi * i / n
        h0, h1 = np.pi / n * .93, np.pi / n * .66
        q = []
        for r, z, h in ((74, 22, h0), (50, 26.5, h0 * .97), (22, 32.5, h1)):
            for sg in (-1, 1):
                for dz in (0, 1.9):
                    q.append((r * np.cos(a + sg * h), r * np.sin(a + sg * h), z + dz))
        f = []
        for k in (0, 4):
            f += [[k + 0, k + 4, k + 6, k + 2], [k + 1, k + 3, k + 7, k + 5], [k + 0, k + 1, k + 5, k + 4], [k + 2, k + 6, k + 7, k + 3]]
        f += [[8, 9, 11, 10], [0, 2, 3, 1]]
        fing.append(polys(np.array(q), f, 'spring_steel'))
    dia = join(*fing).turn(Y, -Z, -X, (-214, 0, 0))
    wire = [lathe([(60.6 + 1.6 * np.cos(t), z + 1.6 * np.sin(t)) for t in np.radians((0, 90, 180, 270))], (-214, 0, 0), -X, 24, 'spring_steel', closed=True) for z in (28.6,)]
    riv = [lathe([(4.2, 0), (4.0, 1.6), (2.2, 2.8), (0, 2.8)], (-214 - 26.4, 68 * np.cos(a), 68 * np.sin(a)), -X, 8, 'steel_zinc') for a in np.radians(np.arange(9) * 40)]
    # friction disc
    g = []
    lin = lambda h0, h1: extrude(circle((0, 0), 80, 32), 'x', -214 - h1, -214 - h0, 0, holes=[circle((0, 0), 59, 32)], mat='friction')
    d1, d2 = lin(.15, 3.4), lin(5.0, 8.3)
    grooves = [slab((-216, -.9, 58), (-213, .9, 90), 'steel_black').rot(X, k * 30 + 15) for k in range(12)]
    d1 = shade(boolean(d1, grooves))
    rv = [lathe([(2.6, 0), (2.6, .05), (1.2, .05), (1.2, 1.0), (0, 1.0)][:2] + [(0, .05)], (-214.1, r * np.cos(a), r * np.sin(a)), X, 6, 'brass') for r in (64.5, 74.5) for a in np.radians(np.arange(12) * 30)]
    web = extrude(circle((0, 0), 62, 30), 'x', -219, -217.4, 0, holes=[circle((0, 0), 13, 14)] + [ccw(rect(-9, 25, 9, 37, 2)) @ np.array([[np.cos(a), np.sin(a)], [-np.sin(a), np.cos(a)]]) for a in np.radians(np.arange(4) * 90 + 45)], mat='steel_zinc')
    spr = [coil(4.3, 1.4, 17, 4, 6, 4, 'spring_steel').turn(V(1, 0, 0), V(0, np.cos(a), np.sin(a)), V(0, -np.sin(a), np.cos(a)), V(-221.2, 31 * np.cos(a), 31 * np.sin(a)) - 8.5 * V(0, -np.sin(a), np.cos(a))) for a in np.radians(np.arange(4) * 90 + 45)]
    hub = extrude(circle((0, 0), 15.5, 18), 'x', -230, -215.4, .6, holes=[gear(10, 10.4, 11.8, .5, .4)], mat='steel_bare')
    return join(c, plate, dia, *wire, *riv, d1, d2, *rv, web, *spr, hub)


def clutch():
    store.save('clutch', clutch_piece([f.seat[1:] for f in L.F if f.part == 'clutch']), (-214, 0, 0))


def coil(R, r, h, turns, segs=12, sides=6, mat='spring_steel', ground=True):
    """Compression spring standing on Z = 0 with closed ends."""
    n = int(turns * segs)
    t = np.linspace(0, turns, n + 1)
    z = np.interp(t, [0, 1, turns - 1, turns], [r, r * 2.6, h - r * 2.6, h - r])
    return shade(sweep(np.stack([R * np.cos(t * 2 * np.pi), R * np.sin(t * 2 * np.pi), z], 1), r, sides, mat), 80)


if __name__ == '__main__':
    store.run({'crankshaft': crankshaft, 'pistons': pistons, 'rod_caps': rod_caps, 'main_caps': main_caps, 'rear_main_seal': rear_seal, 'flywheel': flywheel, 'clutch': clutch})
