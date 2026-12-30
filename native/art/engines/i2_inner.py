"""What turns and moves inside the twin: crank, rods, pistons, camshaft with its belt, valves, flywheel, clutch, rear seal. Nearly all of it is the four's; the belt side is turned to the other hand."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
import parts_rotating as R4
import parts_valve as P4

TENS4 = [-L.TENS[0], L.TENS[1]]
P4.TB = belts.timing(L.N_CRANK, L.N_CAM, L.PITCH, L.CAMZ, *TENS4, L.R_ROLL)                        # built with the roller on the four's side, then turned over
P4.N_BELT = int(round(belts.length(P4.TB) / L.PITCH))
P4.PEFF = belts.length(P4.TB) / P4.N_BELT
P4.lobe_angle = lambda i: L.NOSE[i]
FRONT, BACK = (L.FRONT4, 0, 0), (L.BACK4, 0, 0)


def crankshaft():
    r, rp = L.R_MAIN, L.R_PIN
    b = np.degrees(np.arcsin((31 - 27.5) / 34))
    side = [(31.2, 6), (34, 2), (44, 0), (51.5, -5)]
    o = np.concatenate([arc(27.5, b, 180 - b, 17, (0, 34)), [(-x, z) for x, z in side], arc(54, 188, 352, 23), side[::-1]])
    web = extrude(round_poly(o, [0] * 17 + [6, 5, 5, 3] + [0] * 23 + [3, 5, 5, 6], 2), 'x', -7.5, 7.5, (2.2, 2.2), mat=RAW)
    out = []
    for x in L.CYL:
        out += [web.move((x + sx * 19.5, 0, 0)) for sx in (1, -1)]
        out.append(shade(lathe([(22.5, -12), (20.6, -11.2), (rp, -9.6), (rp, 9.6), (20.6, 11.2), (22.5, 12)], (x, 0, L.THROW), X, 26, GROUND), 50))
        out.append(blind(V(x, 0, L.THROW) + unit((0, .8, 1)) * rp, unit((0, .8, 1)), 1.8))
    for a, b_ in ((67, E), (-13, 13), (-E, -67)):
        p = [(27, a - .3), (24.7, a + .8), (r, a + 2.4), (r, b_ - 2.4), (24.7, b_ - .8), (27, b_ + .3)]
        out.append(shade(lathe(p[:3] + [(r, b_)] if a > 0 and b_ == E else [(r, a)] + p[3:] if a == -E else p, (0, 0, 0), X, 32, GROUND), 50))
        out.append(blind(V((a + b_) / 2, 0, 0) + unit((0, .5, 1)) * r, unit((0, .5, 1)), 1.8))
    ns = lathe([(0, 108), (7.05, 110), (7.05, 153.8), (8, 155), (14.8, 155), (16, 153.8), (16, E), (r, E)], (0, 0, 0), X, 30, GROUND, mats=[BLACK, 'steel_thread'] + [GROUND] * 5)
    ns = Piece(ns.v, ns.t[:, ::-1], ns.m)
    out += [shade(ns), extrude(rect(120, -2.5, 150, 2.5, 1.2), 'z', 13, 17.0, .3, mat=GROUND)]
    fl = lathe([(0, 98), (35, 98), (36, 98.8), (36, 109.3), (35.3, 110), (11, 110), (10, 109), (10, 92), (0, 90)], (0, 0, 0), -X, 44, GROUND)
    out.append(shade(boolean(fl, [drill((-110, *f.seat[1:]), -X, 5.05, 11, .6, 12, BLACK, tip=False, segs=12) for f in L.F if f.part == 'flywheel'])))
    store.save('crankshaft', join(*out), (0, 0, 0))


E = L.FACE


def camshaft():
    c, J, core = (0, 0, L.CAMZ), 7.5, 11.6
    fx = L.FUELP[0]
    pr = [(0, 106), (5.1, 106), (5.1, 118), (6, 119), (14, 119), (15, 118), (15, 89.6), (13, 89.2), (13, 74), (core, 73), (core, J + 1), (13, J), (13, -J), (core, -J - 1), (core, -73), (13, -74), (13, -96), (12, -97), (0, -97)]
    bright = lambda p: (abs(p[1]) > 73.5 and p[0] > 6) or abs(p[1]) < J + .1
    sh = lathe(pr[::-1], c, X, 26, RAW, mats=[GROUND if bright(p) else None for p in pr[::-1]])
    sh = boolean(sh, slab((-110, -1.6, L.CAMZ - 20), (-92.5, 1.6, L.CAMZ + 20), GROUND))
    a = np.radians(np.arange(22) * 360 / 22)
    out = [shade(sh), extrude(np.stack([17 * np.cos(a) + 2.5, L.CAMZ + 17 * np.sin(a)], 1), 'x', fx - 6, fx + 6, .5, mat=GROUND), extrude(rect(116, -2, 121.5, 2, .8), 'z', L.CAMZ + 9, L.CAMZ + 12, .3, mat=GROUND)]
    out += [lobe(L.NOSE[i], L.BASE, L.LIFT, L.HALF_, x - 7, x + 7, (0, L.CAMZ)) for i, x in enumerate(L.VX)]
    out.append(shade(ring([(15.02, 92.5), (16.2, 91.2), (18.95, 91.2), (18.95, 97.6), (17.6, 98.2), (16.8, 95), (15.6, 96)], c, X, 30, 'rubber'), 40))
    store.save('camshaft', join(*out), c)


if __name__ == '__main__':
    front = lambda f: lambda: moved(FRONT, f, flip=True, BELTX=(200.0, 219.0), TENS=TENS4)
    back = lambda f: lambda: moved(BACK, f)
    store.run({'crankshaft': crankshaft, 'pistons': R4.pistons, 'rod_caps': R4.rod_caps, 'camshaft': camshaft, 'cam_caps': P4.cam_caps, 'valve_gear': P4.valve_gear, 'timing_belt': front(P4.timing_belt),
               'cam_pulley': front(P4.cam_pulley), 'crank_sprocket': front(P4.crank_sprocket), 'belt_tensioner': front(P4.belt_tensioner), 'timing_cover': front(lambda: P4.timing_cover(13)), 'crank_pulley': lambda: moved(FRONT, P4.crank_pulley),
               'rear_main_seal': back(R4.rear_seal), 'flywheel': back(R4.flywheel), 'clutch': back(R4.clutch)})
