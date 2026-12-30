"""What turns and moves inside the straight six: crank, rods, pistons, camshaft with its belt, valves, flywheel, clutch, rear seal. The belt drive is the four's, the rear end the V8's."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
import parts_valve as P4
import v8_rear as P8

U = L.UP4
FRONT, BACK = (L.FRONT4, 0, 0), (L.BACK8, 0, 0)


def crankshaft():
    r, rp = L.R_MAIN, L.R_PIN
    out = []
    for k, x in enumerate(L.CYL):
        for j, (a, b) in enumerate(((x + 13, x + 31), (x - 31, x - 13))):
            w = crank_web(L.THROW, rp + 7.5, r + 8, 68, a, b, low=r + 11 if (k, j) in ((1, 0), (2, 1), (3, 0), (4, 1)) else None)
            out.append(w.rot(X, -np.degrees(L.PINA[k])))
        c = (0, *L.PINP[k][1:])
        out.append(shade(lathe([(rp + 3, x - 13.2), (rp + .7, x - 12.4), (rp, x - 11), (rp, x + 11), (rp + .7, x + 12.4), (rp + 3, x + 13.2)], c, X, 26, GROUND), 50))
        n = unit(L.PINP[k] * (0, 1, 1))
        out.append(blind(V(x, *c[1:]) + n * rp, n, 2.2))
    for x in L.MAIN[1:6]:
        out.append(shade(lathe([(r + 4, x - 15.3), (r + .8, x - 14), (r, x - 12), (r, x + 12), (r + .8, x + 14), (r + 4, x + 15.3)], (0, 0, 0), X, 30, GROUND), 50))
        out.append(blind((x, 0, r), Z, 2.2))
    n = L.R_NOSE
    out.append(shade(lathe([(r, 260.7), (r + 4, 260.7), (r + .8, 262), (r, 264), (r, 285), (n, 285), (n, 360.8), (n - 1.2, 362), (8, 362), (7.05, 361), (7.05, 298), (0, 296)], (0, 0, 0), X, 30, GROUND, mats=[None] * 9 + [BLACK] * 2), 40))
    out.append(extrude(rect(307, -2.5, 356, 2.5, 1.2), 'z', 13, n + 1, .3, mat=GROUND))
    out.append(shade(lathe([(r, 260.7), (r + 4, 260.7), (r + .8, 262), (r, 264), (r, 283.6), (r + 4.4, 285.2), (r + 6.2, 287), (r + 6.2, 289), (r + 3, 291), (r + 3, 292.7)], (0, 0, 0), -X, 30, GROUND)))
    out.append(shade(lathe([(18.4, 294), (18.4, 280), (0, 276)], (0, 0, 0), -X, 24, GROUND)))
    out.append(shade(boolean(ring([(18.4, 292.6), (45, 292.6), (46, 293.4), (46, 303), (45, 304), (19.6, 304), (18.4, 303)], (0, 0, 0), -X, 48, GROUND),
                             [drill((-304, *f.seat[1:]), -X, 6.05, 20, .8, 12, BLACK, tip=False, segs=14) for f in L.F if f.part == 'flywheel'])))
    out.append(lathe([(8.3, 286), (18.3, 286), (18.3, 301), (17.6, 302), (9, 302), (8.3, 301)], (0, 0, 0), -X, 20, 'brass', closed=True))      # the gearbox shaft's nose runs in it
    store.save('crankshaft', join(*out), (0, 0, 0))


def pistons():
    k = L.BORE / 72
    for c in (0, 1):
        m, o = L.FRAME[f'piston_{c + 1}']
        pin = m @ (L.rod(c)[0] - o)
        save_at(f'piston_{c + 1}', rod_and_piston(k, L.ROD, 22, L.R_PIN, L.BY, 9, lean=np.degrees(np.arctan2(pin[1], -pin[2]))), (m, o))
    save_at('rod_cap_1', rod_cap(22, L.R_PIN, L.BY, 9, seat=L.NUT), L.FRAME['rod_cap_1'])


def camshaft():
    c = (0, 0, L.CAMZ)
    J, core = 7.6, 11.6
    pr = [(0, 293), (5.1, 293), (5.1, 305), (6, 306), (14, 306), (15, 305), (15, 276.6), (13, 276.2), (13, 261), (core, 260)]
    for x in L.CAMJ[1:3]:
        pr += [(core, x + J + 1), (13, x + J), (13, x - J), (core, x - J - 1)]
    pr += [(core, -260), (13, -261), (13, -276), (12, -277), (0, -277)]
    bright = lambda p: (p[1] > 260 and p[0] > 6) or abs(abs(p[1]) - 92) < J + .1 or p[1] < -260.5
    sh = lathe(pr[::-1], c, X, 22, RAW, mats=[GROUND if bright(p) else None for p in pr[::-1]])
    out = [shade(sh), extrude(rect(303, -2, 308.5, 2, .8), 'z', L.CAMZ + 9, L.CAMZ + 12, .3, mat=GROUND)]
    for k in range(6):
        for x, n in zip((L.VE[k], L.VI[k]), L.NOSE[k]):
            out.append(lobe(n, L.BASE, L.LIFT, L.HALF_, x - 7, x + 7, (0, L.CAMZ)))
    out.append(shade(ring([(15.02, 279.5), (16.2, 278.2), (18.95, 278.2), (18.95, 284.6), (17.6, 285.2), (16.8, 282), (15.6, 283)], c, X, 26, 'rubber'), 40))
    store.save('camshaft', join(*out), c)


def valve_gear():
    for k in range(6):
        if f'tappet_{k + 1}' in L.TWIN:
            continue
        tp, va, sp = [], [], []
        for x, l, R, hot in zip((L.VE[k], L.VI[k]), L.lifted(k), (16.2, 18.6), (True, False)):
            T = L.CAMZ - L.BASE - L.SHIM - l
            tp.append(lathe([(0, -6.5), (12.2, -6.5), (12.4, -24), (13.98, -24), (13.98, -1.6), (13.2, -.9), (11.5, -.9), (11.4, 0), (0, 0)], (x, 0, T), Z, 18, 'spring_steel', mats=[None] * 6 + ['steel_chrome'] * 3))
            va.append(valve(R, U + 194.1 - l, T - 6.6, 3.5, hot).move((x, 0, 0)))
            sp.append(spring_set(U + 236.9, T - 11.2, 9.3, 1.5, 3.5).move((x, 0, 0)))
        store.save(f'tappet_{k + 1}', join(*tp), (L.CYL[k], 0, L.CAMZ - 30))
        store.save(f'valve_{k + 1}', join(*va), (L.CYL[k], 0, L.HB))
        store.save(f'valve_spring_{k + 1}', join(*sp), (L.CYL[k], 0, U + 236))
    q = []
    for x, m in [(x, 'plastic_red') for x in L.VE] + [(x, 'rubber') for x in L.VI]:
        q.append(shade(lathe([(7.1, 240.5), (7.1, 247), (5.8, 249.6), (6.6, 251), (5.6, 252.4), (3.55, 254.2)], (x, 0, U), Z, 8, m, mats=[None] * 2 + ['spring_steel'] * 2 + [None]), 50))
    store.save('valve_seals', join(*q), (0, 0, U + 246))


def crank_pulley():
    o, x = (0, 0, 0), 369.0
    hub = ring([(16.1, 327.7), (24, 327.7), (24.8, 328.7), (24.8, 345), (60, 347), (60, 366), (27, 364), (27, x), (7.4, x), (7.4, 362.4), (16.1, 362.4)], o, X, 32, MILL, mats=[MILL, None, GROUND] + [RAW] * 3 + [None] * 5)
    rb = ring([(60, 348), (63.4, 348), (63.4, 365), (60, 365)], o, X, 36, 'rubber')
    dm = ring([(63.3, 341), (77, 341), (78.4, 342.4), (78.4, 369), (77, 370.4), (63.3, 370.4)], o, X, 50, RAW, mats=[MILL] * 5 + [RAW])
    g = groove(L.R_CPUL, L.VBX)
    pu = ring(g + [(62, x + 50), (62, x + 29), (52, x + 7), (22, x + 3.4), (22, x + .05), (54, x + .05), (65, x + 24)], o, X, 42, PAINT, mats=[None, None, GROUND, None, GROUND] + [None] * 10)
    hb = [hx(13, 6, 8.6, ZINC).along(X, (x + 3.6, 38 * np.cos(a), 38 * np.sin(a))) for a in np.radians((45, 135, 225, 315))]
    mk = [slab((350, -.7, 78), (366, .7, 78.55), 'plastic_yellow').rot(X, a) for a in (0, -8, -16)]
    store.save('crank_pulley', join(hub, rb, dm, pu, *hb, *mk), (345, 0, 0))


if __name__ == '__main__':
    front = lambda f: lambda: moved(FRONT, f)
    back = lambda f: lambda: moved(BACK, f)
    store.run({'crankshaft': crankshaft, 'pistons': pistons, 'camshaft': camshaft, 'cam_caps': P4.cam_caps, 'valve_gear': valve_gear, 'timing_belt': P4.timing_belt, 'cam_pulley': front(P4.cam_pulley),
               'crank_sprocket': front(P4.crank_sprocket), 'belt_tensioner': front(P4.belt_tensioner), 'timing_cover': front(lambda: P4.timing_cover(13)), 'crank_pulley': crank_pulley,
               'rear_main_seal': back(P8.rear_seal), 'flywheel': back(P8.flywheel), 'clutch': back(P8.clutch)})
