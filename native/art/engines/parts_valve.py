"""Camshaft, caps, tappets, valves, springs, timing drive with its cover, and the fan belt drive on the crank."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
import belts
from parts_rotating import arc, gear, coil

BASE, LIFT, HALF = 17.0, 7.0, 74.0     # cam base circle, lift, half the opening in cam degrees
SHIM = 0.2                             # valve clearance


def follower(psi):
    """Lift of a flat tappet and its slope, psi in degrees from the nose."""
    w = np.pi / 2 / np.radians(HALF)
    a = np.radians((np.asarray(psi, float) + 180) % 360 - 180)
    on = np.abs(a) < np.radians(HALF)
    return np.where(on, LIFT * np.cos(w * a) ** 2, 0), np.where(on, -LIFT * w * np.sin(2 * w * a), 0)


def lobe_angle(i):
    """Where the nose of lobe i points now: degrees from straight up, turning toward the front (the way the engine turns)."""
    c = i // 2
    lag = {0: 0, 2: 90, 3: 180, 1: 270}[c]          # firing order 1-3-4-2
    return (55 if L.EXH[i] else -55) - lag


def lift(i):
    return float(follower(180 - lobe_angle(i))[0])


def camshaft():
    out = []
    psi = np.concatenate([np.linspace(-180, -74, 7)[:-1], np.linspace(-74, 74, 19), np.linspace(74, 180, 7)[1:-1]])
    for i, x in enumerate(L.VX):
        a = np.radians(lobe_angle(i) + psi)
        h, dh = follower(psi)
        h = h + BASE        # the flat tappet touches where the support line of the cam does
        out.append(extrude(ccw(np.stack([h * np.sin(a) + dh * np.cos(a), L.CAMZ + h * np.cos(a) - dh * np.sin(a)], 1)), 'x', x - 7, x + 7, .5, mat='steel_bare'))
    a = np.radians(np.arange(20) * 18)
    out.append(extrude(np.stack([17 * np.cos(a) + 2.5, L.CAMZ + 17 * np.sin(a)], 1), 'x', L.FUELP[0] - 6, L.FUELP[0] + 6, .5, mat='steel_bare'))
    ex = [-88, -72, -8.5, 8.5]
    core = [(13, 169.2), (13, 154), (11.6, 153), (11.6, 8), (13, 7), (13, -7), (11.6, -8), (11.6, -153), (13, -154), (13, -176), (12, -177), (0, -177)]
    front = [(0, 186), (5.1, 186), (5.1, 198), (6, 199), (14, 199), (15, 198), (15, 169.6)]
    pr = (front + core)[::-1]
    sh = lathe(pr, (0, 0, L.CAMZ), X, 22, 'iron_raw', mats=['steel_bare' if (abs(p[1]) > 150 and p[0] > 6) or abs(p[1]) < 8 else None for p in pr])
    sh = boolean(sh, slab((-190, -1.6, L.CAMZ - 20), (-172.5, 1.6, L.CAMZ + 20), 'steel_bare'))
    out.append(shade(sh))
    out.append(extrude(rect(196, -2, 201.5, 2, .8), 'z', L.CAMZ + 9, L.CAMZ + 12, .3, mat='steel_bare'))
    out.append(shade(lathe([(15.02, 172.5), (16.2, 171.2), (18.95, 171.2), (18.95, 177.6), (17.6, 178.2), (16.8, 175), (15.6, 176)], (0, 0, L.CAMZ), X, 28, 'rubber', closed=True), 40))
    store.save('camshaft', join(*out), (0, 0, L.CAMZ))


def cam_caps():
    for c, x in enumerate(L.CAMJ):
        w = 7.5 if abs(x) > 1 else 6.9
        o = round_poly([(31, 0), (31, 18), (15.2, 18), (11, 22.5), (-11, 22.5), (-15.2, 18), (-31, 18), (-31, 0)], [0, 2.5, 3, 5, 5, 3, 2.5, 0], 2)
        o = np.concatenate([o, arc(13.05, 180, 0, 13)]) + [0, L.CAMZ]
        p = extrude(o, 'x', x - w, x + w, 1.0, mat='alloy_cast')
        p = shade(boolean(p, clears(f'cam_cap_{c + 1}', 'alloy_machined', None)))
        t = text(str(c + 1), 8, .5, 'alloy_cast').turn(-X, -Y, Z, (x, 0, L.CAMZ + 22.6))
        store.save(f'cam_cap_{c + 1}', join(p, t))


def valve_gear():
    for i, x in enumerate(L.VX):
        l = lift(i)
        T = L.CAMZ - BASE - SHIM - l
        tp = lathe([(0, -6.5), (12.2, -6.5), (12.4, -24), (13.98, -24), (13.98, -1.6), (13.2, -.9), (11.5, -.9), (11.4, 0), (0, 0)][::1], (x, 0, T), Z, 20, 'spring_steel', mats=[None] * 6 + ['steel_chrome'] * 3)
        store.save(f'tappet_{i + 1}', tp, (x, 0, T))
        R = 15.0 if L.EXH[i] else 17.5
        zb, tip = 194.6 - l, T - 6.6
        hot = 'iron_raw' if L.EXH[i] else 'steel_bare'
        v = lathe([(0, zb + .6), (R * .5, zb + .6), (R * .55, zb), (R - .6, zb), (R, zb + .8), (R, zb + 1.9), (R - 2.1, zb + 4), (R * .52, zb + 7), (4.4, zb + 14), (3.5, zb + 21), (3.5, tip - 6), (2.9, tip - 5.6), (2.9, tip - 3.4), (3.5, tip - 3), (3.2, tip), (0, tip)],
                  (x, 0, 0), Z, 18, 'steel_bare', mats=[hot] * 5 + ['steel_bare'] + [hot] * 3 + ['steel_chrome'] * 7)
        store.save(f'valve_{i + 1}', shade(v, 50), (x, 0, zb))
        top = tip - 4.5
        s = coil(9.8, 1.5, top - 3.2 - 236.8, 5.4, 10, 4, 'spring_steel').move((x, 0, 236.8))
        ret = lathe([(3.6, top + 2.2), (3.6, top - 5), (5.6, top - 5), (8, top - 3.2), (11.5, top - 3.2), (11.5, top - .8), (10.6, top), (6.6, top + .4), (6.4, top + 2.2)][::1], (x, 0, 0), Z, 14, 'spring_steel', closed=True,
                    mats=['steel_bare'] * 1 + [None] * 6 + ['steel_bare'] * 2)
        cup = lathe([(12.7, 236.05), (12.7, 236.8), (8.2, 236.8), (8.2, 236.05)], (x, 0, 0), Z, 12, 'steel_zinc')
        store.save(f'valve_spring_{i + 1}', join(s, ret, cup), (x, 0, 236))
    q = []
    for i, x in enumerate(L.VX):
        q.append(shade(lathe([(3.55, 254), (3.55, 246.4), (5.4, 246.2), (5.7, 240.5), (7.1, 240.5), (7.1, 247), (6.0, 249), (5.6, 253), (4.6, 254.2)], (x, 0, 0), Z, 9, 'plastic_red' if L.EXH[i] else 'rubber', closed=True), 50))
        q.append(lathe([(5.8 + .9 * np.cos(t), 251 + .9 * np.sin(t)) for t in np.radians((0, 120, 240))], (x, 0, 0), Z, 9, 'spring_steel', closed=True))
    store.save('valve_seals', join(*q))


TB = belts.timing(L.N_CRANK, L.N_CAM, L.PITCH, L.CAMZ, *L.TENS, L.R_ROLL)
N_BELT = int(round(belts.length(TB) / L.PITCH))
PEFF = belts.length(TB) / N_BELT


def phases():
    """Tooth phase of both sprockets so the belt sits in the grooves: belt teeth are at s = k * PEFF."""
    out = []
    s0 = 0
    for k, l, d in TB:
        if k == 'arc' and d[1] > 0:
            c, r, a0, da = d
            m = np.round((s0 + l / 2) / PEFF) * PEFF - s0        # belt tooth nearest the middle of the wrap
            a = a0 + da * m / l + np.pi                          # normal points inward, the contact is opposite
            out.append(a)
        s0 += l
    return out


def timing_belt():
    x0, x1 = L.BELTX
    V, F = [], []
    ofs = [(-2.75, belts.PLD), (-1.75, belts.PLD + belts.TOOTH), (1.75, belts.PLD + belts.TOOTH), (2.75, belts.PLD)]
    for k in range(N_BELT):
        for ds, h in ofs:
            p, n = belts.at(TB, k * PEFF + ds)
            q = p + n * h
            V += [(x0, *q), (x1, *q)]
        p, n = belts.at(TB, k * PEFF)
        q = p - n * belts.BACK
        V += [(x0, *q), (x1, *q)]
    M = N_BELT * 10
    for k in range(N_BELT):
        a = k * 10; b = (k + 1) % N_BELT * 10
        inn = [a + 2 * j for j in range(4)] + [b]
        for i, j in zip(inn[:-1], inn[1:]):
            F.append([i, i + 1, j + 1, j])
        F.append([a + 8, b + 8, b + 9, a + 9])
        # side faces: tooth as a quad, web as two
        for o, fl in ((0, False), (1, True)):
            t = [[a + 0 + o, a + 2 + o, a + 4 + o, a + 6 + o], [a + 0 + o, a + 6 + o, a + 8 + o], [a + 6 + o, b + o, b + 8 + o, a + 8 + o]]
            F += [(f[::-1] if fl else f) for f in t]
    p = polys(V, F, 'rubber')
    if np.sum(p.fn() * (p.v[p.t].mean(1) - p.v.mean(0)), 1).mean() < 0:
        pass
    # outside must face away from the pulleys
    k = p.v[p.t].mean(1)
    print('   belt teeth', N_BELT, 'pitch', round(PEFF, 4))
    store.save('timing_belt', orient(shade(p, 40)))


def orient(p):
    """Closed mesh with outward faces: signed volume must be positive."""
    a, b, c = (p.v[p.t[:, i]] for i in range(3))
    if np.einsum('ij,ij->i', a, np.cross(b, c)).sum() < 0:
        p.t = p.t[:, ::-1]
        p.n = None
        p = shade(p, 40)
    return p


def sprocket(n, phase, c, x0, x1, bore):
    r = n * L.PITCH / 2 / np.pi - belts.PLD
    pts = []
    for i in range(n):
        a = phase + 2 * np.pi * (i + .5) / n           # middle of a tooth
        h = L.PITCH / r
        for da, rr in ((-.36 * h, r - 3.45), (-.27 * h, r - .5), (-.19 * h, r), (.19 * h, r), (.27 * h, r - .5), (.36 * h, r - 3.45)):
            pts.append((c[0] + rr * np.cos(a + da), c[1] + rr * np.sin(a + da)))
    return np.array(pts)


def cam_pulley():
    ph = phases()[1]
    c = (0, L.CAMZ)
    rim = extrude(sprocket(L.N_CAM, ph, c, 0, 0, 0), 'x', 199.5, 219.5, 0, holes=[circle(c, 46, 32)], mat='iron_raw')
    win = []
    for k in range(5):
        a = np.radians(90 + 36 + k * 72)
        o = round_poly([(20 * np.cos(a - .42), 20 * np.sin(a - .42)), (39.5 * np.cos(a - .46), 39.5 * np.sin(a - .46)), (43 * np.cos(a), 43 * np.sin(a)), (39.5 * np.cos(a + .46), 39.5 * np.sin(a + .46)), (20 * np.cos(a + .42), 20 * np.sin(a + .42)), (18.8 * np.cos(a), 18.8 * np.sin(a))], [3.5, 5, 0, 5, 3.5, 0], 2)
        win.append(o + c)
    web = extrude(circle(c, 46.2, 32), 'x', 203, 208.5, .7, holes=win + [circle(c, 5.6, 12)], mat='iron_raw')
    hub = lathe([(5.4, 199.1), (15.5, 199.1), (16.5, 200), (16.5, 208), (15.6, 209), (5.4, 209)], (0, 0, L.CAMZ), X, 22, 'iron_machined', closed=True)
    mark = extrude(ccw([(-2.6, L.CAMZ + 51.5), (2.6, L.CAMZ + 51.5), (0, L.CAMZ + 46.8)]), 'x', 219.3, 220.2, .2, mat='plastic_yellow')
    store.save('cam_pulley', join(shade(rim), web, hub, mark), (209, 0, L.CAMZ))


def crank_sprocket():
    ph = phases()[0]
    rim = extrude(sprocket(L.N_CRANK, ph, (0, 0), 0, 0, 0), 'x', 199.6, 220.4, 0, holes=[circle((0, 0), 16.05, 20)], mat='iron_raw')
    fl = lathe([(20, 198.2), (30.5, 198.2), (31.5, 199.2), (31.5, 199.8), (20, 199.8)], (0, 0, 0), X, 28, 'steel_zinc', closed=True)
    m = extrude([(-2, 24), (2, 24), (0, 20.2)], 'x', 220.2, 220.8, 0, mat='plastic_yellow')
    store.save('crank_sprocket', join(shade(rim), fl, m), (210, 0, 0))


def belt_tensioner():
    ty, tz = L.TENS
    f2 = next(f for f in L.F if f.id == 'belt_tensioner_2').seat
    c = V(0, ty, tz)
    roll = lathe([(13.5, 200.5), (22.6, 200), (24, 201.2), (24, 217.8), (22.6, 219), (13.5, 218.5)], c, X, 36, 'plastic_black', closed=True, mats=['spring_steel', None, None, None, 'spring_steel', None])
    inner = lathe([(5.5, 186), (9.5, 186), (9.5, 199), (12.8, 200), (12.8, 219), (11.5, 221), (5.5, 221)], c, X, 20, 'steel_zinc', closed=True)
    slot = round_poly([(f2[1] - 7, f2[2] - 5), (f2[1] + 9, f2[2] - 4.2), (f2[1] + 9, f2[2] + 4.6), (f2[1] - 7, f2[2] + 5)], 4.6, 4)
    pl = extrude(hull(((ty, tz), 16.5), ((f2[1] + 1, f2[2]), 13.5), n=28), 'x', 182, 186, .7, holes=[slot, circle((ty, tz), 5.5, 14)], mat='steel_zinc')
    post = lathe([(0, 185), (3.4, 185), (3.4, 194), (2.6, 195), (0, 195)], V(0, ty + 9, tz - 24), X, 10, 'steel_zinc')
    sp = [(190, ty + 9 + 5.2 * np.cos(t), tz - 24 + 5.2 * np.sin(t)) for t in np.linspace(0, 4 * np.pi, 21)]
    sp = [V(p[0] - 2 + 3.4 * i / 20, *p[1:]) for i, p in enumerate(sp)] + [V(190.4, ty + 14, tz - 10), V(190.4, ty + 12, tz + 6), V(187, ty + 11, tz + 7)]
    sp = [V(187, ty + 30, tz - 30), V(187.5, ty + 18, tz - 27)] + sp
    store.save('belt_tensioner', join(roll, inner, pl, post, shade(sweep(sp, .9, 5, 'spring_steel'), 80)), c + (209, 0, 0))


def timing_cover(hole=0.0):
    """hole: radius of the opening over the tensioner's bolt."""
    ty, tz = L.TENS
    s = Sdf()
    s.add(ext(hull(((0, L.CAMZ), 65.5), ((0, 0), 35), n=40), 'x', 170, 226, r=5, draft=1.0, ref=180), k=0)
    s.add(ext(hull(((ty, tz), 32), ((ty + 6, tz - 42), 29.5), ((-10, tz), 30), n=30), 'x', 170, 224.5, r=5, draft=1.0, ref=180), k=9)
    # pressed ribs and a raised field on the front
    for r in (0, 1):
        s.add(tube([(225.4, -26 + 52 * r, 60), (225.4, -40 + 80 * r, L.CAMZ - 32)], 3.0), k=2)
    s.add(tube([(225.4, 0, 96), (225.4, 0, L.CAMZ - 86)], 3.0), k=2)
    s.add(torus((225.2, 0, L.CAMZ), X, 47, 2.8), k=2)
    s.cut(cyl((223.6, 0, L.CAMZ), (235, 0, L.CAMZ), 33, r=1.5), k=1.2)
    s.add(cyl((215, 0, 0), (227.4, 0, 0), 31, r=1.5), k=3)
    if hole:
        s.add(torus((224.3, ty, tz), X, hole + 2.6, 2.4), k=1.5)
    p = solid(s, 'plastic_black', 1.7, 5000, normals=False)
    p = boolean(p, [slab((100, -200, -100), (179.5, 200, 500), 'copper')])
    p = tidy(p, 2000 if hole else 1300)
    keep = p.t[p.m != G.MI['copper']]
    used = np.unique(keep); lut = np.zeros(len(p.v), int); lut[used] = np.arange(len(used))
    p = shell(Piece(p.v[used], lut[keep], 'plastic_black'), 2.2)
    p = boolean(p, [slab((170, -90, -80), (199, 90, 58), 'plastic_black')])
    p = boolean(p, [lathe([(0, 210), (25, 210), (25, 240), (0, 240)], (0, 0, 0), X, 28, 'plastic_black')])
    if hole:
        p = boolean(p, [lathe([(0, 210), (hole, 210), (hole, 240), (0, 240)], (0, ty, tz), X, 26, 'plastic_black')])
    p = shade(p, 40)
    tabs = []
    for i, f in enumerate(f for f in L.F if f.part == 'timing_cover'):
        y, z = f.seat[1:]
        x1 = f.seat[0]; x0 = x1 - 6.4 if x1 > 200 else 179.5
        a = np.array([y, z]); ctr = np.array([0, np.clip(z, 0, L.CAMZ)]) if i != 2 else np.array([ty + 6, tz - 46.0])
        d = unit(ctr - a)
        w = np.array([-d[1], d[0]]) * (getattr(L, 'TAB', 1) if i == 2 else 1)
        far = 10.5 if i < 2 else 14 if i == 2 else 20
        o = np.concatenate([[a + d * far + w * 9, a + d * far - w * 9], arc(7.4, np.degrees(np.arctan2(*(-w)[::-1])), np.degrees(np.arctan2(*(-w)[::-1])) - 180, 9, a)])
        tabs.append(extrude(dedupe_(o), 'x', x0, x1, .6, holes=[circle(a, 2.9, 10)], mat='plastic_black'))
    store.save('timing_cover', join(p, *tabs))


def dedupe_(o):
    return G.dedupe(ccw(o))


def crank_pulley():
    pr = [(16.1, 221), (24, 221), (25, 222), (25, 230), (27, 232), (50, 233), (54, 229), (64, 229), (65, 230), (65, 232.4), (58, 236), (58, 240), (65, 243.6), (65, 246), (64, 247), (56, 247), (53, 242), (50, 240.6), (27, 240.6), (25.5, 242), (24, 242), (20, 240), (7.4, 240), (7.4, 236), (16.1, 236)]
    m = [None] * len(pr)
    for i in (9, 10, 11, 12, 13): m[i] = 'steel_bare'
    p = lathe(pr, (0, 0, 0), X, 40, 'steel_painted', closed=True, mats=m)
    h = [lathe([(0, 200), (6, 200), (6, 260), (0, 260)], (0, 38 * np.cos(a), 38 * np.sin(a)), X, 14, 'steel_painted') for a in np.radians((90, 210, 330))]
    n = [slab((226, -1.1, 63), (232, 1.1, 70), 'steel_painted')]
    p = shade(boolean(p, h + n))
    store.save('crank_pulley', p, (238, 0, 0))


VB = belts.path([(0, 0, L.R_CPUL), (*L.ALT, L.R_APUL), (*L.PUMP, L.R_PPUL)])


def fan_belt():
    n = 72
    T = belts.length(VB)
    sec = [(-4.9, -3.0), (4.9, -3.0), (4.9, -1.6), (3.0, 5.2), (-3.0, 5.2), (-4.9, -1.6)]    # (x, toward the pulley)
    # more samples on the arcs than on the straights
    S_, s0 = [], 0
    for k, l, d in VB:
        m = max(3, int(np.ceil(abs(d[3]) / np.radians(11)))) if k == 'arc' else 1
        S_ += [s0 + l * j / m for j in range(m)]
        s0 += l
    V_, F = [], []
    for s in S_:
        p, nn = belts.at(VB, s)
        for a, b in sec:
            V_.append((L.VBX + a, *(p + nn * b)))
    N = len(S_)
    for i in range(N):
        k = (i + 1) % N
        for j in range(6):
            l = (j + 1) % 6
            F.append([i * 6 + j, i * 6 + l, k * 6 + l, k * 6 + j])
    store.save('fan_belt', orient(shade(polys(V_, F, 'rubber'), 40)))


if __name__ == '__main__':
    store.run({'camshaft': camshaft, 'cam_caps': cam_caps, 'valve_gear': valve_gear, 'timing_belt': timing_belt, 'cam_pulley': cam_pulley, 'crank_sprocket': crank_sprocket,
               'belt_tensioner': belt_tensioner, 'timing_cover': lambda: timing_cover(13), 'crank_pulley': crank_pulley, 'fan_belt': fan_belt})
