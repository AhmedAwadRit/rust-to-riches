"""What turns and moves inside the V8: crank, rods, pistons, camshaft with its chain, valves and rockers, flywheel, clutch, rear seal."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
from v8_core import tob, FL, rows, org, PH, at_push

LIFT, HALF_, BASE = 8.0, 77.0, 16.0
RATIO = 40 / 26
T2 = [0, 225, 135, 270]                             # how far the camshaft is past the spark of cylinder 1..4, in its own degrees
PSI = [(t - 126, t - 233.5) for t in T2]            # exhaust and intake: lifter seen from the nose of its lobe
UP = [tuple(float(follower(p, LIFT, HALF_)[0]) for p in q) for q in PSI]
CAMW = L.CAMZ * L.H                                 # the camshaft's place along the bores
SPR, TIP = (314.0, 361.0), 373.0


def crankshaft():
    webs = [(192, 210, 0), (126, 144, 0), (80, 98, 1), (14, 32, 1), (-32, -14, 2), (-98, -80, 2), (-144, -126, 3), (-210, -192, 3)]
    out = []
    for i, (a, b, k) in enumerate(webs):
        w = crank_web(L.THROW, L.R_PIN + 7.5, L.R_MAIN + 8, 68, a, b, low=L.R_MAIN + 11 if i in (3, 4) else None)
        out.append(w.rot(X, -np.degrees(L.PINA[k])))
    for k in range(4):
        x, c = L.PIN[k], (0, *L.PINP[k][1:])
        r = L.R_PIN
        out.append(shade(lathe([(r + 3, x - 24.2), (r + .7, x - 23), (r, x - 21), (r, x + 21), (r + .7, x + 23), (r + 3, x + 24.2)], c, X, 28, GROUND), 50))
        n = L.PINP[k] * (0, 1, 1); n = n / np.linalg.norm(n)
        for dx in (12, -12):
            out.append(blind(V(x + dx, *c[1:]) + n * r, n, 2.2))
    r = L.R_MAIN
    for a, b in ((98, 126), (-14, 14), (-126, -98)):
        out.append(shade(lathe([(r + 4, a - .3), (r + .8, a + 1), (r, a + 3), (r, b - 3), (r + .8, b - 1), (r + 4, b + .3)], (0, 0, 0), X, 32, GROUND), 50))
        out.append(blind((0 + (a + b) / 2, 0, r), Z, 2.2))
    n = L.R_NOSE
    out.append(shade(lathe([(r + 4, 209.7), (r + .8, 211), (r, 213), (r, 237), (r - 1, 238), (n + 6, 238), (n + 6, 253), (n, 254), (n, 344), (n - 1.4, 345.4), (7.4, 345.4), (7.2, 344), (7.2, 300), (0, 298)], (0, 0, 0), X, 32, GROUND,
                            mats=[None] * 11 + ['steel_black'] * 2), 40))
    out.append(extrude(rect(258, -2.6, 340, 2.6, 1.3), 'z', 13, n + 3, .3, mat=GROUND))
    out.append(shade(lathe([(r, 209.7), (r + 4, 209.7), (r + .8, 211), (r, 213), (r, 236), (r + 5, 237), (r + 7, 239), (r + 7, 243), (r + 3, 246), (r + 3, 252.7)], (0, 0, 0), -X, 32, GROUND)))
    out.append(shade(lathe([(18.4, 254), (18.4, 240), (0, 236)], (0, 0, 0), -X, 24, GROUND)))
    out.append(shade(boolean(ring([(18.4, 252.6), (45, 252.6), (46, 253.4), (46, 263), (45, 264), (19.6, 264), (18.4, 263)], (0, 0, 0), -X, 48, GROUND), [drill((-264, *f.seat[1:]), -X, 6.05, 20, .8, 12, BLACK, tip=False, segs=14) for f in L.F if f.part == 'flywheel'])))
    out.append(lathe([(8.3, 246), (18.3, 246), (18.3, 261), (17.6, 262), (9, 262), (8.3, 261)], (0, 0, 0), -X, 20, 'brass', closed=True))      # the gearbox shaft's nose runs in it
    store.save('crankshaft', join(*out), (0, 0, 0))


def pistons():
    k = L.BORE / 72
    for c in range(8):
        n = f'piston_{c + 1}'
        if n in L.TWIN:
            continue
        m, o = L.FRAME[n]
        pin = m @ (L.rod(c)[0] - o)
        a = np.degrees(np.arctan2(pin[1], -pin[2]))
        save_at(n, rod_and_piston(k, L.ROD, 22.6, L.R_PIN, 34, 10, lean=a), (m, o))
    save_at('rod_cap_1', rod_cap(22.6, L.R_PIN, 34, 10, seat=30), L.FRAME['rod_cap_1'])


# ---- camshaft and its drive ----------------------------------------------------------------------------------------------------
RC, RK = L.CHAIN / 2 / np.sin(np.pi / L.N_CRANK), L.CHAIN / 2 / np.sin(np.pi / L.N_CAM)
KNOB = V(0, *(np.array([0, L.CAMZ])))


def camshaft():
    c = (0, 0, L.CAMZ)
    out = [lathe([(12.6, -232), (12.6, 240)], c, X, 18, RAW)]
    for x in L.MAIN[:4]:
        a, b = (x - 9, x + 9) if x < 200 else (217, 252)
        out.append(lathe([(12, a), (24.4, a), (25.1, a + .7), (25.1, b - .7), (24.4, b), (12, b)], c, X, 30, GROUND))
    out.append(lathe([(0, -244), (24.4, -244), (25.1, -243.3), (25.1, -234.4), (24.4, -233.6), (12, -233.6)], c, X, 30, GROUND))
    nose = lathe([(0, 250), (23, 250), (23, 263.4), (22.4, 264), (0, 264)], c, X, 30, GROUND)
    out.append(shade(boolean(nose, [drill((264, *f.seat[1:]), X, 4.05, 9, .5, 10, BLACK, tip=False, segs=10) for f in L.F if f.part == 'cam_pulley'])))
    out.append(helical(13, 20.4, 15, -224, (0, L.CAMZ), twist=1.6, bore=12.6))
    for sd in (1, -1):
        for k in range(4):
            for x, p in zip((L.PE[k], L.PI[k]), PSI[k]):
                xw = sd * (x + L.OFF)
                out.append(lobe(sd * (45 - p), BASE, LIFT, HALF_, xw - 5, xw + 5, (0, L.CAMZ)))
    q = lathe([(12, 141), (19, 141), (19, 150), (12, 150)], (0, 3.5, L.CAMZ), X, 24, GROUND)                      # drives the fuel pump
    out.append(q)
    store.save('camshaft', join(*out), c)


def cam_plate():
    p = extrude(hull(((0, L.CAMZ), 29), ((34, L.CAMZ), 9.5), ((-34, L.CAMZ), 9.5), n=30), 'x', 252.05, 256.9, .6, holes=[circle((0, L.CAMZ), 23.4, 30), circle((34, L.CAMZ), 3.4, 10), circle((-34, L.CAMZ), 3.4, 10)], mat=GROUND)
    store.save('cam_plate', p, (254, 0, L.CAMZ))


def chain_drive():
    w = 13.0
    ch, P = chain((0, 0), RC, (0, L.CAMZ), RK, 58, L.CHX, w)
    store.save('timing_chain', ch, (L.CHX, 0, 60))
    T = belts.length(P)
    pos = [belts.at(P, T * i / 58)[0] for i in range(58)]
    a0 = np.arctan2(pos[1][1], pos[1][0])
    up = max(pos, key=lambda q: q[1]) - [0, L.CAMZ]
    # crank wheel with its hub and keyway
    s, _ = sprocket(L.N_CRANK, L.CHAIN, (0, 0), L.CHX - w / 2, L.CHX + w / 2, 17.1, phase=a0)
    hub = lathe([(17.08, 254.4), (24.5, 254.4), (25.5, 255.4), (25.5, 285), (24.5, 286), (17.08, 286)], (0, 0, 0), X, 28, MILL, closed=True)
    key = extrude(rect(-2.9, 16, 2.9, 20.3), 'x', 286.02, 286.1, 0, mat=BLACK)
    dot = blind((L.CHX + w / 2, 0, 28), X, 1.7, mat='brass')
    store.save('crank_sprocket', join(s, hub, key, dot), (L.CHX, 0, 0))
    bh = [circle(f.seat[1:], 4.4, 10) for f in L.F if f.part == 'cam_pulley']
    wins = [circle((42 * np.cos(a), L.CAMZ + 42 * np.sin(a)), 9.5, 16) for a in np.radians(np.arange(5) * 72 + 18)]
    s, _ = sprocket(L.N_CAM, L.CHAIN, (0, L.CAMZ), L.CHX - w / 2, L.CHX + w / 2, 27, phase=np.arctan2(up[1], up[0]))
    # the middle is one plate with the bolt holes, the two rows of teeth stand on its rim
    web = extrude(circle((0, L.CAMZ), 56, 44), 'x', 267, 275, .4, holes=[circle((0, L.CAMZ), 7, 14)] + bh + wins, mat=RAW)
    hb = extrude(circle((0, L.CAMZ), 28, 30), 'x', 264.05, 281, .7, holes=[circle((0, L.CAMZ), 7, 14)] + bh, mat=MILL)
    rim = ring([(53, L.CHX - w / 2 + .1), (56.4, L.CHX - w / 2 + .1), (56.4, L.CHX + w / 2 - .1), (53, L.CHX + w / 2 - .1)], (0, 0, L.CAMZ), X, 44, RAW)
    s = keep_only(s, np.linalg.norm(s.v[s.t].mean(1)[:, 1:] - [0, L.CAMZ], axis=1) > 55)
    dot = blind((L.CHX + w / 2, 0, L.CAMZ - 57.4), X, 1.7, mat='brass')
    store.save('cam_pulley', join(shade(s), web, hb, rim, dot), (L.CHX, 0, L.CAMZ))


# ---- valve gear, all in the bank's frame --------------------------------------------------------------------------------------------
def tappets():
    r, f0 = 11.6, CAMW + BASE
    for k in range(4):
        q = []
        for x, h in zip((L.PE[k], L.PI[k]), UP[k]):
            z = f0 + h
            q.append(shade(lathe([(0, z + .1), (r - .8, z), (r, z + .8), (r, z + 48), (7.8, z + 48), (7.4, z + 45), (0, z + 44)], (x, -86, 0), Z, 12, GROUND), 40))
        xs, h = sorted((L.PE[k], L.PI[k])), max(UP[k])
        z = f0 + h + 48.1
        q.append(extrude(rect(xs[0] - 7, -80.4, xs[1] + 7, -76.4), 'z', z, z + 1.8, .3, mat='spring_steel'))      # the link that keeps the pair from turning
        store.save(f'tappet_{k + 1}', tob(join(*q)), L.world((np.mean(xs), -86, f0 + 25)))


def pushrods():
    q = []
    ln = np.hypot(L.PUSH1[0] - L.PUSH0[0], L.PUSH1[1] - L.PUSH0[1])
    for k in range(4):
        for x, h in zip((L.PE[k], L.PI[k]), UP[k]):
            r = 4.0
            q.append(lathe([(0, -1), (2.8, .4), (3.5, 2.6), (2.7, 4.4), (r, 6), (r, ln - 6), (2.7, ln - 4.4), (3.5, ln - 2.6), (2.8, ln - .4), (0, ln + 1)], V(x, *L.PUSH0) + (0, 0, h), PH, 6, 'steel_bare'))
    store.save('pushrods_l', tob(join(*q)), L.world((0, -74, 260)))


def valves():
    for k in range(4):
        he, hi = (u * RATIO for u in UP[k])
        q = [valve(19.4, 241.2 - he, TIP - he, 4.3, True).move((L.VE[k], L.VV, 0)), valve(23.0, 241.2 - hi, TIP - hi, 4.3, False).move((L.VI[k], L.VV, 0))]
        store.save(f'valve_{k + 1}', tob(join(*q)), L.world(((L.VE[k] + L.VI[k]) / 2, L.VV, 290)))
        q = [spring_set(SPR[0] + 1, SPR[1] - h, 15.4, 2.3, 4.3).move((x, L.VV, 0)) for x, h in ((L.VE[k], he), (L.VI[k], hi))]
        store.save(f'valve_spring_{k + 1}', tob(join(*q)), L.world(((L.VE[k] + L.VI[k]) / 2, L.VV, SPR[0])))
    store.save('valve_seals_l', tob(join(*[stem_seal(320.4, 4.3).move((x, L.VV, 0)) for x in L.VE + L.VI])), L.world((0, L.VV, 320)))


def rockers():
    sv, sw = L.SHAFT
    out = [lathe([(5.4, -214), (8.6, -214), (9.4, -213.2), (9.4, 213.2), (8.6, 214), (5.4, 214)], (0, sv, sw), X, 20, GROUND, closed=True)]
    stand = np.concatenate([[(-12.5, L.HT + .05), (12.5, L.HT + .05), (13.6, sw - 6)], arc(13.6, 0, 30, 3, (0, sw)), [(9.6, 388.95), (-9.6, 388.95)], arc(13.6, 150, 180, 3, (0, sw)), [(-13.6, sw - 6)]])
    st = extrude(stand + [sv, 0], 'x', -9.4, 9.4, .9, mat=RAW, steps=1)
    for x in (56, -56, 168, -168):
        p = st.move((x, 0, 0))
        out.append(shade(boolean(p, [drill((x, sv, 388.95), Z, 4.4, 80, 0, 10, MILL, tip=False, segs=12)])))
    # one rocker, pointing at the valve; the pushrod's end may stand to one side
    def rocker(dx):
        w = 6.2
        e = np.array([(-9, 12), (-29, 12.4), (-33, 9), (-33, -1), (-29, -3.4), (-17, -4.4), (-9, -10), (0, -14), (9, -11), (24, -6), (38, -6.6), (43.6, -4.6), (45, 1), (42, 5.4), (16, 13), (6, 14.4)], float)
        a = e[[0, 1, 2, 3, 4, 5, 6]]
        left = extrude(np.concatenate([a, [(2, -12), (2, 12)]]), 'x', dx - 7.4, dx + 7.4, .8, mat=RAW)
        right = extrude(np.concatenate([[(-2, 12), (-2, -12)], e[8:]]), 'x', -w, w, .8, mat=RAW)
        lo, hi = min(-9.5, dx - 8.5), max(9.5, dx + 8.5)
        hub = lathe([(9.5, lo), (13.2, lo), (14, lo + .8), (14, hi - .8), (13.2, hi), (9.5, hi)], (0, 0, 0), X, 14, RAW, mats=[MILL, None, None, None, MILL])
        scr = join(lathe([(0, -2.2), (3, -1.2), (4, 1.4), (4, 21), (3.4, 21.8), (0, 21.8)], (dx, -26, -.6), Z, 8, 'steel_zinc'), hx(13, 6, 8.6).move((dx, -26, 11.4)))
        return shade(join(left, right, hub)), scr
    for k in range(4):
        for xv, xp, h in ((L.VE[k], L.PE[k], UP[k][0]), (L.VI[k], L.PI[k], UP[k][1])):
            p, sc = rocker(xp - xv)
            a = -np.degrees(np.arcsin(h * RATIO / 40))
            out.append(join(p, sc).rot(X, a).move((xv, sv, sw)))
    store.save('rocker_shaft_l', tob(join(*out)), L.world((0, sv, sw)))


# ---- rear end ------------------------------------------------------------------------------------------------------------------------
def rear_seal():
    o = np.concatenate([arc(73, 10, 170, 17), [(-74, -8), (-74, -61.9), (74, -61.9), (74, -8)]])
    o = round_poly(o, [0] * 17 + [6, 0, 0, 6], 3)
    b = extrude(o, 'x', -259, -252.4, (.8, 0), holes=[circle((0, 0), 51, 40)], mat=ALC)
    rg = ring([(46.6, 0), (56, 0), (56, 9.4), (55, 10.4), (47.4, 10.4), (46.6, 9.6)], (-252.4, 0, 0), -X, 40, ALC, mats=[ALC] * 3 + [ALM] * 3)
    ft = extrude(rect(-74, -61.9, 74, -54.5, 1), 'x', -267, -252.4, .6, mat=ALC, side=ALC)
    ft = shade(boolean(ft, taps('rear_main_seal', {'oil_pan': 3.7}, extra=0)))
    bos = [lathe([(0, 0), (8.8, 0), (8.4, 1.0), (0, 1.0)], (-259, *f.seat[1:]), -X, 14, ALC, mats=[None, None, ALM]) for f in L.F if f.part == 'rear_main_seal']
    ribs = [extrude(ccw([(55 * np.cos(a) - 1.8 * np.sin(a), 55 * np.sin(a) + 1.8 * np.cos(a)), (71 * np.cos(a) - 1.4 * np.sin(a), 71 * np.sin(a) + 1.4 * np.cos(a)), (71 * np.cos(a) + 1.4 * np.sin(a), 71 * np.sin(a) - 1.4 * np.cos(a)), (55 * np.cos(a) + 1.8 * np.sin(a), 55 * np.sin(a) - 1.8 * np.cos(a))]),
                    'x', -262, -258.6, .5, mat=ALC) for a in np.radians((60, 120, 5, 175))]
    lip = shade(ring([(46.03, 5), (47.4, 3.4), (46.7, 2.5), (48.6, 2.5), (48.6, 9.2), (47.5, 9.6), (47.2, 7.4), (46.6, 6.4)], (-252.4, 0, 0), -X, 40, 'rubber'), 50)
    lip2 = shade(ring([(46.05, 10.2), (47.2, 9.6), (52, 9.8), (52, 11.4), (48, 11.6)], (-252.4, 0, 0), -X, 40, 'rubber'), 50)
    ga = extrude(offset_poly(ccw(o), .4), 'x', -252.45, -252.03, 0, holes=[circle((0, 0), 52, 30)], mat='gasket_paper')
    store.save('rear_main_seal', join(b, rg, ft, *bos, *ribs, lip2, ga), (-256, 0, 0))


def flywheel():
    pr = [(19.7, 0), (48, 0), (49.5, 1), (52, 8), (130, 8), (143, 10), (143.6, 12), (143.6, 23.2), (142.6, 24), (78, 24), (76, 22.8), (74, 15), (71, 14), (19.7, 14)]
    b = lathe(pr, (-264, 0, 0), -X, 56, RAW, closed=True, mats=[MILL, MILL, RAW, RAW, RAW, MILL, MILL, MILL, GROUND, MILL, MILL, MILL, MILL, MILL])
    h = [drill((-278, *f.seat[1:]), -X, 6.5, 30, .6, 20, MILL, tip=False, segs=14) for f in L.F if f.part == 'flywheel']
    h2 = [drill((-288, *f.seat[1:]), -X, 4.05, 40, .7, 10, BLACK, tip=False, segs=10) for f in L.F if f.part == 'clutch']
    h3 = [drill((-272, 118 * np.cos(a), 118 * np.sin(a)), X, 6, 6, .4, 10, MILL, segs=12) for a in np.radians((14, 27, 40))]
    b = shade(boolean(boolean(b, h + h2), h3))
    pins = [lathe([(0, -8), (4, -8), (4, 5), (3, 6), (0, 6)], (-288, 127 * np.cos(a), 127 * np.sin(a)), -X, 10, GROUND) for a in np.radians((30, 150, 270))]
    rg = extrude(gear(120, 146.4, 150, .60, .30), 'x', -280, -269, 0, holes=[circle((0, 0), 143.4, 40)], mat=GROUND)
    store.save('flywheel', join(b, *pins, rg), (-276, 0, 0))


def clutch():
    k = L.R_CL / 101
    p = clutch_piece([np.array(f.seat[1:]) / k for f in L.F if f.part == 'clutch'])
    store.save('clutch', p.move((214, 0, 0)).scale(k).move((-288, 0, 0)), (-288, 0, 0))


if __name__ == '__main__':
    store.run({'crankshaft': crankshaft, 'pistons': pistons, 'camshaft': camshaft, 'cam_plate': cam_plate, 'chain_drive': chain_drive, 'tappets': tappets, 'pushrods': pushrods, 'valves': valves, 'rockers': rockers,
               'rear_main_seal': rear_seal, 'flywheel': flywheel, 'clutch': clutch})
