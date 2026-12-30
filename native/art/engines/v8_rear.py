"""The rear end the V8 and the six share, where the V8 has it: seal behind the crank, flywheel, clutch, and the mount at the side of the block. The six moves them (kit.moved)."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *


def rear_seal():
    o = np.concatenate([arc(73, 10, 170, 17), [(-74, -8), (-74, -61.9), (74, -61.9), (74, -8)]])
    o = round_poly(o, [0] * 17 + [6, 0, 0, 6], 3)
    b = extrude(o, 'x', -259, -252.4, (.8, 0), holes=[circle((0, 0), 51, 40)], mat=ALC)
    rg = ring([(46.6, 0), (56, 0), (56, 9.6), (55, 10.4), (46.6, 10.4)], (-252.4, 0, 0), -X, 40, ALC, mats=[ALC] * 2 + [ALM] * 3)
    ft = extrude(rect(-74, -61.9, 74, -54.5, 1), 'x', -267, -252.4, .6, mat=ALC, side=ALC)
    ft = shade(boolean(ft, taps('rear_main_seal', {'oil_pan': 3.7}, extra=0)))
    bos = [lathe([(0, 0), (8.8, 0), (8.4, 1.0), (0, 1.0)], (-259, *f.seat[1:]), -X, 14, ALC, mats=[None, None, ALM]) for f in L.F if f.part == 'rear_main_seal']
    ribs = [extrude(ccw([(55 * np.cos(a) - 1.8 * np.sin(a), 55 * np.sin(a) + 1.8 * np.cos(a)), (71 * np.cos(a) - 1.4 * np.sin(a), 71 * np.sin(a) + 1.4 * np.cos(a)), (71 * np.cos(a) + 1.4 * np.sin(a), 71 * np.sin(a) - 1.4 * np.cos(a)), (55 * np.cos(a) + 1.8 * np.sin(a), 55 * np.sin(a) - 1.8 * np.cos(a))]),
                    'x', -262, -258.6, 0, mat=ALC) for a in np.radians((60, 120, 5, 175))]
    lip = shade(ring([(46.03, 5), (47.4, 3.4), (46.7, 2.5), (48.6, 2.5), (48.6, 9.2), (47.5, 9.6), (47.2, 7.4), (46.6, 6.4)], (-252.4, 0, 0), -X, 40, 'rubber'), 50)
    lip2 = shade(ring([(46.05, 10.2), (47.2, 9.6), (52, 9.8), (52, 11.4), (48, 11.6)], (-252.4, 0, 0), -X, 40, 'rubber'), 50)
    ga = extrude(offset_poly(ccw(o), .4), 'x', -252.45, -252.03, 0, holes=[circle((0, 0), 52, 20)], mat='gasket_paper')
    store.save('rear_main_seal', join(b, rg, ft, *bos, *ribs, lip2, ga), (-256, 0, 0))


def flywheel():
    pr = [(19.7, 0), (49, 0), (52, 8), (130, 8), (143.4, 10.6), (143.4, 23.2), (142.6, 24), (78, 24), (74, 14.4), (19.7, 14)]
    b = lathe(pr, (-264, 0, 0), -X, 56, RAW, closed=True, mats=[MILL, RAW, RAW, RAW, MILL, MILL, GROUND, MILL, MILL, MILL])
    h = [drill((-278, *f.seat[1:]), -X, 6.5, 30, 0, 20, MILL, tip=False, segs=8) for f in L.F if f.part == 'flywheel']
    h2 = [drill((-288, *f.seat[1:]), -X, 4.05, 40, 0, 10, BLACK, tip=False, segs=7) for f in L.F if f.part == 'clutch']
    h3 = [drill((-272, 118 * np.cos(a), 118 * np.sin(a)), X, 6, 6, 0, 10, MILL, tip=False, segs=8) for a in np.radians((14, 27, 40))]
    b = shade(boolean(boolean(b, h + h2), h3))
    pins = [lathe([(4, -1), (4, 5), (3, 6), (0, 6)], (-288, 127 * np.cos(a), 127 * np.sin(a)), -X, 10, GROUND) for a in np.radians((30, 150, 270))]
    rg = extrude(gear(90, 146.2, 150, .60, .30), 'x', -281, -270.6, 0, holes=[circle((0, 0), 143.4, 32)], mat=GROUND)
    store.save('flywheel', join(b, *pins, rg), (-276, 0, 0))


def clutch():
    k = L.R_CL / 101
    p = clutch_piece([np.array(f.seat[1:]) / k for f in L.F if f.part == 'clutch'])
    store.save('clutch', p.move((214, 0, 0)).scale(k).move((-288, 0, 0)), (-288, 0, 0))


def engine_mount():
    F = [f for f in L.F if f.part == 'engine_mount_1']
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
