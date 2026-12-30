"""Things the player carries in the hand, for assets/engines/tools.glb: spray gun, washer lance, grinder, sander, polisher, filler knife, dent puller,
magnet, flashlight, clipboard, pen, multimeter, compression gauge, code reader.   blender -b --python tools_hand.py -- [name ...]

Working end at the origin, body along +X, upper side +Z (Y in the game). GRIPS says where the palm closes; export.py turns each entry into an
empty (`grip`, `grip_left`, `screen`). A grip's first axis runs along the handle away from the working end, its second is the upper side,
the way art/people/hand_poses.py closed the fingers. TINT colors one material of one tool.
"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
from tools import along_x, knurl, CH, BK, RB, OR, GR

WH, PR = 'ceramic', 'filter_paper'                       # white, and printing that keeps its color when a tint makes the white a display
LCD = (.50, .57, .45)
GRIPS, TINT = {}, {}

# The pinch of two fingers, in the space of the hand (+Y along the fingers, -Z out of the palm, thumb at -X): its axes, and what lies between the pads
PINCH = np.array([(-.92833, -.22702, -.29438), (-.28596, -.06993, .95569), (-.23755, .97138, 0)])
PAD = unit((.117, -.929, .348))                         # from the first finger to the thumb, and so to the player
SIDE = unit((.993, .110, -.041))                        # along the row of fingertips
DOWN = unit((.044, -.345, -.938))                       # past the fingertips
MAGNET_TILT = -45


def pinched(name, o, away, face):
    """Grip of a small thing between thumb and first finger. away, face: its +X and +Z, in the space of the hand."""
    M = np.stack([away, np.cross(face, away), face])
    g = PINCH @ M.T
    GRIPS[name] = {'grip': (o, g[0], g[1])}


def quads(rects, z, mat):
    """Printing: flat rectangles (x0, y0, x1, y1) on a face that looks to +Z."""
    v = [(x, y, z) for x0, y0, x1, y1 in rects for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]
    return polys(v, [([i * 4, i * 4 + 1, i * 4 + 2, i * 4 + 3], mat) for i in range(len(rects))], mat)


def page(s, size, x, y, z, mat, d=.05):
    """Lettering for things held like a page: up is -X, right is +Y."""
    return text(s, size, d, mat).turn(Y, -X, Z, (x, y, z))


def screw(p, d, r=3.0, mat='steel_black'):
    return lathe([(r, -1.5), (r, .6), (r * .55, 1.2), (r * .5, .2), (0, .2)], p, d, 8, mat)


# ---------- held by a pistol grip ----------

HD, HF = unit((.17, 0, -1)), unit((-1, 0, -.17))        # down the handle, and forward


def pistol(name, p0):
    """p0: where the handle's axis meets the barrel's. Palm 70 mm below it, first finger 43 mm above the palm and 32 mm ahead."""
    GRIPS[name] = {'grip': (p0 + HD * 70, HD, HF)}


def handle(p0, a, b):
    return placed(ext(rect(-15.5, -13, 15.5, 13, 12, 5), 'z', a, b, r=4), p0, -HF, z=HD)


def air_hose(p, d, r=6.2, n=5, mat=RB):
    """A piece of hose that leaves the picture."""
    return sweep(spline([p, p + d * 45, p + d * 110 + X * 14, p + d * 190 + X * 52, p + d * 250 + X * 100], n), r, 12, mat)


def spray_gun():
    p0 = V(97, 0, 0)
    pistol('tool_spray_gun', p0)
    s = Sdf().add(rev([(12.4, 17), (14, 20), (14, 34), (12.6, 46), (12.6, 98), (10.5, 108)], (0, 0, 0), X, r=1.2), k=0)
    s.add(handle(p0, 4, 122), k=9)
    s.add(cyl((34, 0, 6), (34, 0, 23), 9.5, r=1), k=4)
    s.add(cyl((66, 0, 14), (106, 0, 14), 8, r=1), k=5)
    s.add(cyl((62, -14, 4), (62, 14, 4), 6, r=1), k=2)
    s.add(placed(ext(round_poly([(0, -9), (14, -6), (17, 0), (14, 6), (0, 9)], 4, 3), 'y', -6, 6, r=2), V(108, 0, 3), X, z=Z), k=5)
    s.cut(cyl((34, 0, 18), (34, 0, 30), 6), k=.6)
    body = solid(s, CH, 1.1, 1330)
    cap = along_x([(0, 1.6), (1.5, 1.6), (1.7, 0), (2.7, 0), (3.1, 2.4), (6.5, 2.6), (10.4, 4), (12.2, 6), (12.2, 11)], 28, 'brass', mats=['steel_black', 'steel_bare', 'steel_bare', 'steel_bare'] + [None] * 4)
    horn = [extrude(round_poly([(5, sg * 5.6), (6, sg * 12), (-5.4, sg * 12), (-6.6, sg * 10), (-2, sg * 7.2)], [.8, .8, 1.4, 1, 1], 3), 'z', -3.8, 3.8, .45, mat='brass') for sg in (1, -1)]
    ring = join(along_x([(12, 10.4), (14.6, 10.6), (15.4, 11.4)], 36), knurl(12, 18.6, 15.6, 0, CH, 28, 3), along_x([(15.2, 19.2), (13, 19.8)], 36))
    t = Sdf()                                           # trigger: fork round the body, blade for the finger
    for sg in (1, -1):
        t.add(ext(hull(((62, 4), 5.4), ((65, -15), 3.6), n=16), 'y', *sorted((sg * 14.2, sg * 16.8)), r=.8), k=.5)
    t.add(box((62, -16.8, -21), (68, 16.8, -14), 2), k=2)
    t.add(ext(round_poly([(62, -14), (67, -14), (72.6, -34), (80, -54), (86, -66), (81.6, -68), (74, -54), (67, -35)], 2.2, 3), 'y', -6.4, 6.4, r=1.4), k=2.5)
    trig = solid(t, CH, .95, 480)
    piv = [lathe([(0, 0), (3.6, 0), (3.6, .8), (2.8, 1.6), (0, 1.6)][1:], (62, sg * 16.6, 4), Y * sg, 14, 'steel_black') for sg in (1, -1)]
    kn = join(along_x([(5.6, 106), (8, 107), (8, 110), (9, 110.6)], 20), knurl(112, 127, 9.6, 0, CH, 20, 5), along_x([(9, 127.8), (7, 129.4), (0, 129.4)], 26))
    kf = join(along_x([(5, 104), (6.6, 105.4)], 18, CH, (0, 0, 14)), knurl(106.6, 116, 7.0, 14, CH, 16, 4), along_x([(6.4, 116.8), (5, 117.8), (0, 117.8)], 22, CH, (0, 0, 14)))
    b = p0 + HD * 121
    inlet = join(lathe([(9, -2), (10, -1), (10, 8), (9, 9), (6.4, 9), (6.4, 13)], b, HD, 6, CH), lathe([(6.4, 11), (8.6, 12), (8.6, 17), (11, 18), (11, 34), (10, 36), (10, 41), (8, 43), (6.2, 43)], b, HD, 24, 'brass'),
                 air_hose(b + HD * 42, HD))
    hook = shade(sweep(spline([(56, 0, 13), (57, 0, 24), (62, 0, 33), (72, 0, 34), (77, 0, 28)], 4), 1, section=rect(-1.4, -3.4, 1.4, 3.4, .9, 2), mat=CH, up=X), 40)
    nut = lathe([(9.6, 21), (13.4, 21.6), (13.4, 29.4), (10, 30)], (34, 0, 0), Z, 6, 'steel_black')
    cup = lathe([(8, 29), (12.6, 31), (18, 39), (31, 58), (34.6, 64), (35.4, 69), (35.4, 120), (36.6, 121)], (34, 0, 0), Z, 40, WH)
    lid = lathe([(35, 119.6), (38, 119.6), (38.6, 120.4), (38.6, 129), (37.6, 130.4), (31, 131), (30, 129.6), (9, 129.6), (8, 130.4), (8, 134.6), (6.6, 135.6), (0, 135.6)], (34, 0, 0), Z, 28, BK, wave=lambda i, r, a: r - (.6 * np.maximum(0, np.cos(a * 14)) if 2 <= i <= 3 else 0))
    c, mk = V(34, 0, 0), []
    for i in range(9):                                  # scale on the player's side
        w = 8 if i % 2 == 0 else 4
        mk.append(extrude(rect(-10, -.35, -10 + w, .35), 'z', -.6, .14, 0, mat='steel_black').turn(Y, Z, X, c + (0, 0, 70 + i * 5.6)))
    mk += [text(n, 6, .3, 'steel_black').turn(Y, Z, X, c + (0, 7, 70 + i * 11.2)) for i, n in ((1, '100'), (3, '300'))]
    for q in mk:
        q.v[:, 0] += np.sqrt(35.3 ** 2 - q.v[:, 1] ** 2)
    store.save('tool_spray_gun', join(body, cap, *horn, ring, trig, *piv, kn, kf, inlet, hook, nut, cup, lid, *mk), (0, 0, 0))


def spray_wand():
    p0 = V(566, 0, 0)
    s = Sdf().add(ext(round_poly([(418, 13), (470, 17), (560, 18), (592, 13), (600, 2), (592, -10), (548, -15), (430, -14), (418, -10)], [4, 12, 14, 10, 8, 8, 6, 6, 4], 4), 'y', -14.5, 14.5, r=5), k=0)
    s.add(handle(p0, 2, 132), k=8)
    for sg in (1, -1):
        s.cut(ext(round_poly([(440, -7), (548, -7), (556, 8), (440, 9)], 4, 3), 'y', *sorted((sg * 13.4, sg * 30)), r=.4), k=.6)
    body = solid(s, BK, 1.5, 1250)
    side = [extrude(round_poly([(442, -5.4), (546.6, -5.4), (553, 6.4), (442, 7.4)], 3, 3), 'y', *sorted((sg * 12.6, sg * 14.2)), .5, mat=OR) for sg in (1, -1)]
    t = Sdf().add(ext(round_poly([(520, -10), (534, -10), (537.6, -30), (546, -56), (556, -78), (550, -80), (538, -62), (530, -40)], [2, 2, 8, 12, 2, 2, 12, 12], 3), 'y', -6.2, 6.2, r=2), k=0)
    trig = solid(t, OR, 1.1, 360)
    e = p0 + HD * 126
    guard = sweep(spline([(486, 0, -10), (488, 0, -38), (500, 0, -74), (524, 0, -108), e - (14, 0, -6), e - (2, 0, -2)], 4), 1, section=rect(-2.4, -6, 2.4, 6, 1.6, 2), mat=BK, up=X)
    lance = along_x([(6.6, 24), (6.6, 300)], 20, CH)
    p = [(6.6, 288), (10, 289), (11.6, 291), (11.6, 298)]
    for i in range(5):
        p += [(11.9, 300 + i * 21), (12.1, 316 + i * 21), (10.6, 317.2 + i * 21), (10.6, 319.4 + i * 21)]
    slv = along_x(p + [(12, 405), (12, 411), (9, 412)], 22, RB)
    nut = along_x([(9, 409), (13, 410), (13.8, 411), (13.8, 419), (13, 420)], 30, OR, wave=lambda i, r, a: r - (.8 * np.maximum(0, np.cos(a * 10)) if 1 <= i <= 3 else 0))
    tip = join(along_x([(0, 2.4), (1.0, 2.4), (1.4, 0), (4.6, 0), (5, .5), (5, 5)], 18, 'steel_bare', mats=['steel_black'] * 2 + [None] * 3), along_x([(5, 4), (8.4, 4.4), (9.2, 5.4), (9.2, 13), (8.4, 14), (5.4, 14)], 24, GR, wave=lambda i, r, a: r - (.7 * np.maximum(0, np.cos(a * 8)) if 1 <= i <= 4 else 0)),
               along_x([(5.4, 13), (5.4, 18)], 16, 'steel_bare'), along_x([(5.4, 17), (10, 17.4), (10.8, 18.2)], 28, CH), knurl(19, 30, 10.9, 0, CH, 20, 5), along_x([(10.6, 30.8), (9, 32), (9, 40), (6.6, 42)], 24, CH))
    b = p0 + HD * 131
    inl = join(lathe([(10, -2), (12, -1), (12, 9), (11, 10), (7.4, 10)], b, HD, 6, 'brass'), lathe([(7.4, 9), (9.4, 10), (9.4, 24), (8.6, 26), (6.4, 26)], b, HD, 20, CH), air_hose(b + HD * 25, HD, 6.4))
    sc = [screw((x, -14.4, z), -Y, 2.8) for x, z in ((452, 12), (574, 6), (582, -52))] + [screw((x, 14.4, z), Y, 2.8) for x, z in ((452, 12), (574, 6), (582, -52))]
    lab = text('140 BAR', 8.4, .25, WH)
    labs = [lab.turn(-X, Z, Y, (496, 14.2, 1)), lab.turn(X, Z, -Y, (496, -14.2, 1))]
    pistol('tool_spray_wand', p0)
    store.save('tool_spray_wand', join(body, *side, trig, guard, lance, slv, nut, tip, inl, *sc, *labs), (0, 0, 0))


# ---------- held with two hands: right one round the body, left one round a handle on top of the gear head ----------

def machine_body(zc, col, z_head, long=276):
    """Motor housing, rubber grip, switch, cable and the left handle. The right palm closes at x = 225 on a round of 30 mm."""
    s = Sdf().add(rev([(31, 49), (34, 54), (34.5, 80), (34, 112), (31, 136), (29.6, 160), (29.2, 176)], (0, 0, zc), X, r=1.5), k=0)
    s.add(box((56, -24, zc - 35.5), (128, 24, zc + 36), 7), k=8)
    b = solid(s, col, 1.6, 570)
    v, f = [], []                                       # air slots: a dark strip bent round the housing, a lip along each
    for sg in (1, -1):
        for i in range(6):
            x = 67 + i * 8.4; k = len(v)
            for t in np.linspace(-22, 22, 4):
                c_, s_ = sg * np.cos(np.radians(t)), np.sin(np.radians(t))
                v += [(x + dx, rr * c_, zc + rr * s_) for dx, rr in ((0, 36.7), (4.2, 36.7), (4.6, 37.9), (6.8, 35.3))]
            for j in range(3):
                for q, m in ((0, 'steel_black'), (1, col), (2, col)):
                    g = [k + j * 4 + q, k + j * 4 + 4 + q, k + j * 4 + 5 + q, k + j * 4 + 1 + q]
                    f.append((g if sg < 0 else g[::-1], m))
    vents = shade(polys(v, f, col), 40)
    if (vents.fn() * (vents.v[vents.t].mean(1) - np.array((0, 0, zc))) * (0, 1, 1)).sum() < 0:
        vents.t = vents.t[:, ::-1]; vents.n = None; vents = shade(vents, 40)
    p = [(29.2, 172), (30.4, 173.4), (30.4, 180)]
    for i in range(4):
        p += [(30.0, 186 + i * 20), (30.0, 200 + i * 20), (28.6, 203 + i * 20)]
    g = along_x(p + [(30.2, 266), (30.8, 268)], 24, RB, (0, 0, zc))
    tail = along_x([(30.8, 267), (31.4, 268.4), (31.4, long - 3), (29, long + 2), (19, long + 5), (12, long + 5.4)], 24, col, (0, 0, zc))
    q = [(12, long + 4), (9, long + 6)]
    for i in range(4):
        q += [(8.6 - i * .8, long + 8 + i * 9), (8.6 - i * .8, long + 13 + i * 9), (5.8 - i * .45, long + 15 + i * 9)]
    boot = along_x(q + [(3.6, long + 44)], 12, RB, (0, 0, zc))
    cab = sweep(spline([(long + 40, 0, zc), (long + 90, 0, zc - 6), (long + 150, 4, zc - 34), (long + 200, 12, zc - 90), (long + 220, 20, zc - 170)], 4), 3.7, 7, RB)
    sw = join(extrude(rect(116, zc - 9, 150, zc + 9, 4), 'y', -35.2, -30, .5, mat='steel_black'), extrude(rect(122, zc - 6, 140, zc + 6, 2.4), 'y', -38.4, -34, .9, mat='plastic_red', steps=2),
              *[extrude(rect(125 + i * 4, zc - 5, 126.4 + i * 4, zc + 5), 'y', -39, -38, .3, mat='plastic_red') for i in range(4)])
    # left handle, screwed into the top of the head and leaning a little away from the player
    a = unit((-.13, 0, 1)); h0 = V(1, 0, z_head)
    w = [(5, -8), (5, 1), (19, 1), (20.4, 2.4), (20.4, 6), (14.6, 10.6), (14, 16)]
    for i in range(5):
        w += [(15.7, 20 + i * 16), (15.7, 31.4 + i * 16), (14.2, 33.6 + i * 16)]
    w += [(16.2, 101), (17, 106), (16, 111), (11, 114), (0, 114.6)]
    hd = lathe(w, h0, a, 20, RB, mats=['steel_bare', CH] + [BK] * 3 + [None] * 60)
    left = h0 + a * (zc + 75 - z_head) / a[2]
    return join(b, vents, g, tail, boot, cab, sw, hd), dict(grip=(V(225, 0, zc), X, Z), grip_left=(left, -a, unit(np.cross(-Y, a))))


def bolts4(x, r, zc, mat='steel_black'):
    return [screw((x, sy * r, zc + sz * r), -X, 3.4, mat) for sy in (1, -1) for sz in (1, -1)]


def grinder():
    zc = 45
    m, GRIPS['tool_grinder'] = machine_body(zc, OR, 70)
    s = Sdf().add(rev([(17, 21), (26, 26), (29, 33), (29.5, 56), (26, 64), (17, 69)], (0, 0, 0), Z, r=2), k=0)
    s.add(cyl((0, 0, zc), (48, 0, zc), 25, 30, r=1), k=9)
    s.add(box((41, -31, zc - 31), (50, 31, zc + 31), 5), k=4)
    s.add(cyl((0, 0, 60), (0, 0, 72), 13, r=1.5), k=4)
    for i in range(4):
        for sg in (1, -1):
            s.cut(box((-16 + i * 9.5, sg * 27.5, 30), (-12.4 + i * 9.5, sg * 40, 58), 1.4), k=1)
    head = solid(s, 'alloy_cast', 1.35, 640)
    g = Sdf().add(cyl((0, 0, 7), (0, 0, 27), 65, r=1.5), k=0)
    g.cut(cyl((0, 0, 0), (0, 0, 25), 63.2, r=.5), k=.4)
    g.cut(box((-90, -90, 0), (-6, 90, 40), .5), k=.5)
    guard = solid(g, 'steel_black', 1.25, 340)
    fl = []                                             # flap disc: every flap lies on the next one
    n = 28
    for i in range(n):
        a = np.linspace(0, np.radians(25), 3) + i * 2 * np.pi / n
        v = [(r * np.cos(t), r * np.sin(t), z0 + k * 1.9) for k, t in enumerate(a) for r, z0 in ((31, 1.4), (57.5, 0), (57.5, 1.1), (31, 2.5))]
        f = [[j * 4 + b, j * 4 + (b + 1) % 4, j * 4 + 4 + (b + 1) % 4, j * 4 + 4 + b] for j in range(2) for b in range(4)] + [[3, 2, 1, 0], [8, 9, 10, 11]]
        q = polys(v, f, 'friction')
        if (q.fn()[:2] @ Z).sum() > 0:
            q.t = q.t[:, ::-1]
        fl.append(q)
    disc = lathe([(0, 1.6), (6, 1.6), (6, 3), (14, 3), (14, 6), (30, 6), (33, 4.6), (56.6, 4.8), (57.4, 5.4), (57.4, 7), (56, 7.6), (34, 7.8), (28, 10.4), (13, 10.4), (13, 14), (10, 14), (10, 24)], (0, 0, 0), Z, 30, 'steel_black',
                 mats=['steel_bare'] * 2 + ['steel_zinc'] * 2 + ['friction'] * 3 + ['plastic_brown'] * 5 + ['steel_bare'] * 4)
    lab = text('115', 13, .3, WH)
    labs = [lab.turn(X, Z, -Y, (92, -34.4, zc + 22)).rot(X, 0), lab.turn(-X, Z, Y, (92, 34.4, zc + 22))]
    TINT['tool_grinder'] = {'friction': (1.0, .72, .5)}
    store.save('tool_grinder', join(m, head, guard, *fl, disc, *bolts4(41.4, 25, zc)), (0, 0, 0))


def sander():
    zc = 74
    m, GRIPS['tool_sander'] = machine_body(zc, GR, 104)
    s = Sdf().add(rev([(50, 34), (52, 38), (50, 52), (44, 74), (36, 92), (24, 100), (14, 104)], (0, 0, 0), Z, r=2.5), k=0)
    s.add(cyl((0, 0, zc), (50, 0, zc), 27, 31, r=1), k=12)
    head = solid(s, BK, 1.6, 620)
    collar = lathe([(50, 38.6), (54.6, 39.4), (55.2, 40.4), (54.8, 47.4), (53.8, 48.6), (49, 49.4)], (0, 0, 0), Z, 40, GR)
    pad = lathe([(0, 0), (74, 0), (75, .4), (75, 1.4), (74, 1.8), (75.4, 4), (75, 10), (71, 13), (70, 16), (30, 17), (30, 30)], (0, 0, 0), Z, 40, RB, mats=['filter_paper'] * 4 + [None] * 3 + ['steel_black'] * 3)
    skirt = lathe([(67, 15), (68, 15.4), (66, 24), (60, 34), (53, 38), (51, 38)], (0, 0, 0), Z, 33, RB, wave=lambda i, r, a: r - (1.0 * np.maximum(0, np.cos(a * 11)) if 2 <= i <= 3 else 0))
    holes = [lathe([(5, -.05), (0, -.05)][::-1], (48 * np.cos(a), 48 * np.sin(a), 0), Z, 12, 'steel_black') for a in np.arange(8) * np.pi / 4]
    d = Sdf().add(cyl((44, 0, 27), (80, 0, 27), 12, r=1), k=0)          # dust cup behind the skirt
    d.add(box((78, -27, 8), (142, 27, 38), 8), k=3)
    for i in range(5):
        for sg in (1, -1):
            d.cut(box((88 + i * 9.4, sg * 25.6, 14), (92 + i * 9.4, sg * 40, 32), 1.4), k=.8)
    cup = solid(d, BK, 1.6, 400)
    band = extrude(rect(-27.6, 7.4, 27.6, 38.6, 8), 'x', 80, 84, .6, mat=GR)
    TINT['tool_sander'] = {'filter_paper': (1.0, .62, .42)}
    store.save('tool_sander', join(m, head, collar, pad, skirt, *holes, cup, band), (0, 0, 0))


def polisher():
    zc = 94
    m, GRIPS['tool_polisher'] = machine_body(zc, 'plastic_red', 120)
    s = Sdf().add(rev([(20, 66), (27, 72), (31, 80), (31, 106), (27, 114), (17, 119)], (0, 0, 0), Z, r=2.5), k=0)
    s.add(cyl((0, 0, zc), (50, 0, zc), 26, 31, r=1), k=10)
    s.add(box((41, -32, zc - 32), (51, 32, zc + 32), 6), k=4)
    s.add(cyl((0, 0, 108), (0, 0, 122), 14, r=1.5), k=4)
    head = solid(s, 'alloy_cast', 1.4, 640)
    w = lambda i, r, a: r + (1.3 * np.cos(a * 24) if i in (4, 5, 6) else 0)
    foam = lathe([(0, 5), (12, 4), (18, 0), (74, 0), (86, 4), (90, 14), (88, 26), (80, 31), (72, 31)], (0, 0, 0), Z, 48, 'plastic_yellow', wave=w)
    wf = []
    for k, r in enumerate((30, 46, 62)):                 # grooves in the face of the foam
        wf.append(lathe([(r, -.06), (r - 2.2, -.06)][::-1], (0, 0, 0), Z, 30, 'plastic_brown'))
    plate = lathe([(73, 30), (75, 31), (75, 37), (72, 41), (40, 47), (16, 49), (16, 56), (11, 57), (11, 68)], (0, 0, 0), Z, 40, BK, mats=[None] * 5 + ['steel_bare'] * 3)
    dial = lathe([(0, -7), (11, -7), (11.6, -6), (11.6, 6), (11, 7), (0, 7)], (150, 0, zc + 24), Y, 20, BK, wave=lambda i, r, a: r - (.7 * np.maximum(0, np.cos(a * 10)) if 1 <= i <= 4 else 0))
    TINT['tool_polisher'] = {'plastic_yellow': (1.0, .92, .8)}
    store.save('tool_polisher', join(m, head, foam, *wf, plate, dial, *bolts4(41.4, 26, zc)), (0, 0, 0))


# ---------- held between thumb and first finger ----------

def filler_knife():
    """Body shop spreader: a springy steel blade in a plastic spine, half used."""
    n = 9
    bl = extrude(rect(0, -60, 66, 60, 2), 'z', -.45, .45, .3, mat='steel_bare')
    sp = Sdf().add(ext(round_poly([(58, -2), (60, -4.2), (72, -5.4), (77, -3.6), (77, 3.6), (72, 5.4), (60, 4.2), (58, 2)], [1, 2, 4, 3, 3, 4, 2, 1], 3), 'y', -62, 62, r=2), k=0)
    for i in range(7):                                  # ribs for the thumb
        for sg in (1, -1):
            sp.cut(cyl((62 + 0, -13.5 + i * 4.5, sg * 7.4), (76, -13.5 + i * 4.5, sg * 7.4), 2.2, r=.4), k=.6)
    spine = solid(sp, 'plastic_yellow', 1.0, 1100)
    f = Sdf()                                           # filler: a ridge pushed up by the last stroke, dragged thin toward the edge
    for y in np.linspace(-36, 40, 16):
        f.add(sphere((25 + 3.5 * np.sin(y * .07), y, -.6), 5.6 + 1.8 * np.sin(y * .09 + 1) + .5 * np.sin(y * .31)), k=8)
    e = [(3.6 + 1.8 * np.sin(y * .19) + 1.1 * np.sin(y * .47 + 1), y) for y in np.linspace(-39, 43, 20)]
    f.add(ext(ccw(e + [(28, 40), (28, -36)]), 'z', -1, 1.0, r=.4), k=5)
    f.add(sphere((31, 12, 1.0), 7), k=8)
    f.clip(box((-1, -70, .3), (60, 70, 30), .2), k=.5)
    fill = solid(f, WH, 1.0, 900)
    TINT['tool_filler_knife'] = {WH: (.86, .50, .47)}
    a = np.radians(18)
    pinched('tool_filler_knife', V(68, 0, 0), -(DOWN * np.cos(a) + SIDE * np.sin(a)), PAD)
    store.save('tool_filler_knife', join(bl, spine, fill), (0, 0, 0))


def dent_puller():
    """Bridge puller: a glue tab on a threaded rod, a bridge with two rubber feet, a nut that lifts, a knob to hold it by."""
    tab = along_x([(0, 0), (12.6, 0), (13.4, .6), (13.4, 2.2), (12, 3), (6.4, 3.6), (4.8, 6), (4.8, 13), (5.8, 14), (5.8, 17), (0, 17)], 28, 'plastic_yellow', wave=lambda i, r, a: r)
    glue = along_x([(0, -1.8), (6, -1.6), (10.6, -1.0), (12.2, .1), (11, .5)], 22, 'filter_paint', wave=lambda i, r, a: r * (1 + .05 * np.sin(a * 3 + 1) + .03 * np.sin(a * 7)))
    rod = along_x([(3, 16), (3, 90)], 12, 'steel_thread')
    s = Sdf().add(ext(round_poly([(5, -62), (5, -47), (34, -44), (42, -36), (42, 36), (34, 44), (5, 47), (5, 62), (40, 60), (58, 44), (58, -44), (40, -60)], [2, 2, 8, 6, 6, 8, 2, 2, 14, 14, 14, 14], 4), 'z', -8, 8, r=2.4), k=0)
    s.cut(cyl((36, 0, 0), (66, 0, 0), 3.6, r=.3), k=.4)
    for sg in (1, -1):                                  # lightening pockets
        s.cut(ext(round_poly([(46, sg * 10), (53, sg * 10), (53, sg * 38), (46, sg * 34)], 2.4, 3), 'z', 5.4, 20, r=.4), k=.6)
        s.cut(ext(round_poly([(46, sg * 10), (53, sg * 10), (53, sg * 38), (46, sg * 34)], 2.4, 3), 'z', -20, -5.4, r=.4), k=.6)
    br = solid(s, 'plastic_red', 1.15, 1500)
    feet = [along_x([(0, .4), (9.6, .4), (10.4, 1.4), (10.4, 7), (9, 9), (0, 9)], 22, RB, (0, sg * 54.5, 0)) for sg in (1, -1)]
    nut = along_x([(3, 59), (11, 59), (12, 60), (12, 68), (11, 69), (7, 70), (7, 73), (3, 73)], 30, BK, wave=lambda i, r, a: r - (1.1 * np.maximum(0, np.cos(a * 6)) if 1 <= i <= 4 else 0))
    was = along_x([(3.2, 57.6), (9, 57.6), (9, 59.2), (3.2, 59.2)], 20, 'steel_zinc')
    kn = join(along_x([(0, 86), (5.4, 86), (6, 87)], 24, CH), knurl(88, 108, 6.1, 0, CH, 24, 9), along_x([(6, 109), (6.8, 110), (6.8, 112), (5.6, 113.4), (0, 113.4)], 24, CH))
    pinched('tool_dent_puller', V(98, 0, 0), -DOWN, PAD)
    store.save('tool_dent_puller', join(tab, glue, rod, br, *feet, nut, was, kn), (0, 0, 0))


def magnet():
    """A horseshoe off somebody's fridge: red paint, bare poles. Its flat side looks at the player."""
    s = Sdf().add(ext(hull(((25, 0), 17.5), ((3, -14.5), 3), ((3, 14.5), 3), n=40), 'z', -5.7, 5.7, r=1.8), k=0)
    s.cut(ext(hull(((25, 0), 7.2), ((-8, 0), 6.6), n=32), 'z', -20, 20, r=.3), k=1.4)
    s.clip(box((8, -40, -20), (60, 40, 20), .5), k=.5)
    red = solid(s, 'plastic_red', .8, 1300)
    pole = [extrude([(0, sg * 7.1), (0, sg * 17.0), (9, sg * 17.0), (9, sg * 7.1)], 'z', -5.2, 5.2, .6, mat='steel_bare', steps=2) for sg in (1, -1)]
    a = np.radians(MAGNET_TILT)
    pinched('tool_magnet', V(36, 0, 0), -(DOWN * np.cos(a) + SIDE * np.sin(a)), PAD)
    store.save('tool_magnet', join(red, *pole), (0, 0, 0))


# ---------- the rest ----------

def flashlight():
    cren = lambda i, r, a: r
    bez = along_x([(16.2, 3), (16.2, .4), (17, 0), (19.4, 0), (20.4, 1), (20.4, 8), (19.6, 9)], 36, 'steel_black')
    notch = [extrude(rect(-3, -1.6, 3, 1.6, .5), 'x', -.3, 1.6, .2, mat=CH).turn(X, V(0, np.cos(t), np.sin(t)), V(0, -np.sin(t), np.cos(t)), (0, 18.3 * np.cos(t), 18.3 * np.sin(t))) for t in np.arange(6) * np.pi / 3]
    refl = along_x([(5.0, 15.4), (9, 12.6), (13, 7.6), (16.3, 2.4)][::-1], 32, CH)
    led = along_x([(0, 13.4), (2.4, 13.6), (3.4, 14.6), (3.6, 15.6), (5.2, 15.5)], 18, WH)
    head = along_x([(19.6, 8.6), (20, 9.4), (20, 14), (18.6, 15), (18.6, 17), (20, 18), (20, 22), (18.6, 23), (18.6, 25), (20, 26), (20, 34), (18, 42), (17.2, 46)], 34, 'steel_black')
    ring = along_x([(17.2, 45.6), (18, 46), (18.2, 47), (18.2, 50), (17.2, 51)], 30, OR)
    body = join(along_x([(17.2, 50), (17.2, 60)], 30, 'steel_black'), knurl(61, 146, 17.4, 0, 'steel_black', 34, 23), along_x([(17.2, 147), (17.2, 152), (18.2, 153), (18.2, 164), (17, 166), (10, 166.4)], 30, 'steel_black'))
    tail = along_x([(10, 166), (9.4, 168.4), (6, 169.4), (0, 169.6)], 22, OR)
    sw = join(extrude(hull(((58, 0), 6), ((66, 0), 6), n=20), 'z', 16.2, 18.6, .6, mat='steel_black', steps=2), extrude(hull(((58.6, 0), 4.2), ((65.4, 0), 4.2), n=18), 'z', 18.2, 19.8, .8, mat=OR, steps=2))
    clip = shade(sweep(spline([(150, 17.4, 0), (143, 21.5, 0), (120, 21.6, 0), (98, 19.4, 0), (90, 21.4, 0)], 4), 1, section=rect(-.6, -3.6, .6, 3.6, .4, 1), mat=CH, up=Y), 40)
    GRIPS['tool_flashlight'] = {'grip': (V(108, 0, 0), X, Z)}
    TINT['tool_flashlight'] = {WH: (1.0, .90, .45)}
    store.save('tool_flashlight', join(bez, *notch, refl, led, head, ring, body, tail, sw, clip.rot(X, -90)), (0, 0, 0))


def held_flat(name, x, y, back):
    """In the left hand like a page: fingers behind it, thumb along its left edge. x: lower edge, y: 24 mm right of the left edge."""
    GRIPS[name] = {'grip': (V(x, y, back + 1.6), Y, -X)}


def clipboard():
    """Origin in the middle of the sheet. The near edge lies in the fork of the left thumb."""
    bd = extrude(rect(-160, -115, 160, 115, 9), 'z', -3.6, -.4, .7, mat='friction')
    sh = extrude(rect(-136, -104, 158, 106), 'z', -.4, 0, 0, mat=WH)
    pl = extrude([(-156, -.4), (-156, 1.2), (-150, 8), (-143, 10.6), (-137, 9.4), (-126, 1.4), (-124.6, .5), (-124, 1.4), (-126, 3), (-136, 11.4), (-143, 12.4), (-151, 9.8), (-157.4, 2), (-157.4, -.4)], 'y', -56, 56, .3, mat=CH)
    lv = extrude(round_poly([(-168, -30), (-168, 30), (-154, 42), (-148, 42), (-148, -42), (-154, -42)], [9, 9, 6, 2, 2, 6], 4), 'z', 9.6, 11, .4, mat=CH)
    pin = lathe([(0, -58), (2.4, -58), (3, -57.4), (3, 57.4), (2.4, 58), (0, 58)], (-147, 0, 5), Y, 12, 'steel_bare')
    g = 'steel_painted'
    ln = [(-98, -92, -97.2, 94)]
    rows = ['Body', 'Rust', 'Engine', 'Gearbox', 'Brakes', 'Steering', 'Tires', 'Electrics', 'Smell']
    x0, dx = -78, 18.6
    tx = [page('INSPECTION', 13, -110, -44, .03, g)]
    for i, r in enumerate(rows):
        x = x0 + i * dx
        ln += [(x + 5.4, -92, x + 5.8, 94)]
        for k in range(3):                              # good, worn, bad
            y = 48 + k * 17
            ln += [(x - 5, y, x - 4.5, y + 9), (x + 3.5, y, x + 4, y + 9), (x - 5, y, x + 4, y + .5), (x - 5, y + 8.5, x + 4, y + 9)]
        t = page(r, 9, x, 0, .03, g); tx.append(t.move((0, -92 - t.lo[1], 0)))
    for i in range(3):
        ln += [(98 + i * 15, -92, 98.4 + i * 15, 94)]
    t = page('Offer', 9, 141, 0, .03, g); tx.append(t.move((0, -92 - t.lo[1], 0)))
    ln += [(146, -60, 146.8, 20)]
    GRIPS['tool_clipboard'] = {'grip': (V(159, -20, -2.0), Y, -X), 'screen': (V(0, 0, .1), Y, -X)}
    TINT['tool_clipboard'] = {'friction': (1.0, .78, .58), WH: (.97, .97, .95)}
    store.save('tool_clipboard', join(bd, sh, pl, lv, pin, quads(ln, .06, g), *tx), (0, 0, 0))


def pen():
    p = join(along_x([(0, 0), (.45, .3), (.55, 1.2), (1.1, 3.4), (1.2, 5)], 12, 'brass'), along_x([(1.2, 4.6), (2.2, 5), (3.6, 13), (4.1, 14.4)], 20, CH))
    r = [(4.1, 14.2), (4.6, 15)]
    for i in range(8):
        r += [(4.7, 16.4 + i * 3.8), (4.7, 18.4 + i * 3.8), (4.2, 19.0 + i * 3.8), (4.2, 19.6 + i * 3.8)]
    g = along_x(r + [(4.6, 47.4), (4.7, 49)], 18, RB)
    b = along_x([(4.7, 49), (4.8, 50), (4.8, 88), (5.0, 88.6), (5.0, 91), (4.8, 91.6), (4.7, 126), (4.0, 128)], 20, WH, mats=[None, None, CH, CH, CH, None, None])
    k = along_x([(4.0, 127.4), (4.2, 128), (4.2, 130), (2.6, 130.8), (2.6, 137), (2.2, 138), (0, 138.2)], 16, CH)
    c = shade(sweep(spline([(125, 0, 4), (124, 0, 7.4), (116, 0, 8), (100, 0, 6.8), (90, 0, 5.6), (87, 0, 6.4)], 4), 1, section=rect(-.5, -1.9, .5, 1.9, .3, 1), mat=CH, up=Z), 40)
    GRIPS['tool_pen'] = {'grip': (V(33, 0, 0), X, Z)}
    TINT['tool_pen'] = {WH: (.10, .19, .42)}
    store.save('tool_pen', join(p, g, b, k, c), (0, 0, 0))


def jack(x, y, z, mat):
    return join(lathe([(6.6, -1), (6.6, 1.0), (6.0, 1.6), (4.4, 1.6), (4.4, -1)], (x, y, z), Z, 20, mat), lathe([(0, .4), (4.5, .4)][::-1], (x, y, z), Z, 16, 'steel_black'), lathe([(1.7, .5), (1.7, 1.2), (0, 1.2)], (x, y, z), Z, 10, 'brass'))


def multimeter():
    """Upper edge at the origin, face up, the jacks and the hand at the far end."""
    o = [(1, -37), (1, 37), (46, 40), (96, 36), (120, 36), (152, 39), (152, -39), (120, -36), (96, -36), (46, -40)]
    s = Sdf().add(ext(round_poly(ccw(o), [11, 11, 30, 30, 30, 12, 12, 30, 30, 30], 4), 'z', -31, 0, r=5), k=0)
    for sg in (1, -1):
        for i in range(6):
            s.cut(cyl((100 + i * 5, sg * 38.6, -24), (100 + i * 5, sg * 38.6, -7), 1.7, r=.5), k=.8)
    body = solid(s, 'plastic_yellow', 1.5, 1500)
    fc = extrude(rect(8.6, -30.4, 144.4, 30.4, 6.4), 'z', -3, -1.4, .5, mat=BK)      # built 2 mm low, lifted onto the holster at the end
    bez = extrude(rect(14, -27, 50, 27, 4), 'z', -1.6, .2, .5, mat='steel_black', holes=[rect(18, -23.4, 46, 23.4, 1.5)])
    lcd = extrude(rect(17.6, -23.8, 46.4, 23.8), 'z', -1.6, -.7, 0, mat=WH)
    seg = []                                            # the digits a dead display still shows
    for k in range(4):
        y0 = -19 + k * 9.8
        seg += [(x, y0 + .9, x + 1.1, y0 + 5.9) for x in (24.4, 31.4, 38.4)] + [(x, y, x + 5.4, y + 1.1) for x in (25.7, 32.7) for y in (y0 - .3, y0 + 6.0)]
    seg = quads(seg, -.66, 'gasket_paper')
    bt = [extrude(rect(55, y - 5, 60.6, y + 5, 2), 'z', -1.6, .6, .6, mat=m, steps=2) for y, m in ((-20, OR), (-6.7, RB), (6.7, RB), (20, RB))]
    c = V(91, 0, 0)
    dial = lathe([(20, -1.5), (20, .4), (19, 1.2), (15.6, 1.4), (15.2, 6.4), (14, 7.6), (0, 7.8)], c, Z, 36, BK, mats=[None] * 3 + [RB] * 3, wave=lambda i, r, a: r - (.7 * np.maximum(0, np.cos(a * 12)) if 3 <= i <= 5 else 0))
    bar = extrude(hull(((c[0] - 13, 0), 2.2), ((c[0] + 13, 0), 3.6), n=16), 'z', 7, 11.4, .9, mat=RB, steps=2)
    ptr = quads([(c[0] - 14, -.7, c[0] - 5, .7)], 11.45, PR)
    tk = []
    for i, a in enumerate(np.radians(np.arange(-130, 131, 26))):
        u = V(-np.cos(a), np.sin(a), 0)
        tk.append(extrude(rect(22, -.6, 25.4, .6), 'z', -1.5, -1.25, 0, mat=OR if i in (0, 9, 10) else PR).turn(u, np.cross(Z, u), Z, c))
    lb = [page(t, 5.4, x, y, -1.3, PR) for t, x, y in (('V', 66.5, 0), ('OFF', 114.6, 23.6), ('10A', 114.6, -23.6), ('COM', 121.4, 0))]
    jk = [jack(131, -20, -1.4, 'plastic_red'), jack(131, 0, -1.4, 'steel_black'), jack(131, 20, -1.4, 'plastic_red')]
    held_flat('tool_multimeter', 149, -39 + 25, -31)
    GRIPS['tool_multimeter']['screen'] = (V(32, 0, 1.4), Y, -X)
    TINT['tool_multimeter'] = {WH: LCD}
    store.save('tool_multimeter', join(body, join(fc, lcd, seg, bez, *bt, dial, bar, ptr, *tk, *lb, *jk).move((0, 0, 2))), (0, 0, 0))


def gauge_face(c, r):
    """Compression in bar, 0 to 20, the good stretch in green."""
    f = lathe([(r, 0), (0, 0)], c, Z, 40, WH)
    ang = lambda v: np.radians(225 - 270 * v / 20)       # as on a page: 0 lower left, clockwise
    out = [f]
    P = lambda v, q: (q * np.cos(ang(v)), q * np.sin(ang(v)))
    v_, fs = [], []
    for i, v in enumerate(np.linspace(9, 14, 13)):
        v_ += [(*P(v, r * .90), .05), (*P(v, r * .80), .05)]
        if i:
            fs.append(([2 * i - 2, 2 * i, 2 * i + 1, 2 * i - 1], GR))
    out.append(polys(v_, fs, GR).turn(X, Y, Z, c))
    for v in range(0, 21):
        a, b = P(v, r * .93), P(v, r * (.76 if v % 5 == 0 else .85))
        t = unit(np.subtract(a, b)); w = np.array((-t[1], t[0])) * (.55 if v % 5 == 0 else .3)
        q = [np.add(b, -w), np.add(a, -w), np.add(a, w), np.add(b, w)]
        out.append(polys([(*k, .1) for k in q], [([0, 3, 2, 1], 'steel_black')], 'steel_black').turn(X, Y, Z, c))
    for v in range(0, 21, 5):
        out.append(text(str(v), 6.4, .03, 'steel_black').move(c + (*P(v, r * .60), .1)))
    n = P(.15, 1); w = (-n[1], n[0])
    out.append(polys([(n[0] * -6 + w[0] * 1.1, n[1] * -6 + w[1] * 1.1, 1.6), (n[0] * -6 - w[0] * 1.1, n[1] * -6 - w[1] * 1.1, 1.6), (n[0] * r * .78, n[1] * r * .78, 1.6)], [([0, 1, 2], 'plastic_red')], 'plastic_red').turn(X, Y, Z, c))
    out.append(lathe([(3, 0), (3, 2), (2.2, 2.8), (0, 2.8)], c, Z, 14, 'steel_black'))
    for q in out[1:]:                                   # all of it looks up
        d = q.fn() @ Z
        bad = d < -.5
        if bad.any() and len(q) < 90:
            q.t[bad] = q.t[bad][:, ::-1]; q.n = None; shade(q)
    return out


def compression_gauge():
    """The adapter that screws into the plug hole is at the origin; hose, rubber handle, valve, dial. The hand holds it with the dial ahead of the thumb."""
    h = 66
    ad = join(along_x([(0, 0), (4.4, 0), (4.4, 1)], 16, 'steel_black'), along_x([(4.4, .4), (6.4, .4), (7, 1.4), (7, 13), (6, 14)], 20, 'steel_thread'), along_x([(6, 13.4), (9, 13.8), (9, 15.6), (9.2, 15.6)], 20, 'copper'), along_x([(9.3, 15.6), (9.9, 16.4), (9.9, 26), (9.2, 27), (5, 27)], 6, 'steel_zinc'), along_x([(6.6, 26), (7.6, 27), (7.6, 44), (6.6, 45), (5, 45)], 20, CH))
    hose = sweep(spline([(43, 0, 0), (80, 0, 0), (130, 0, 8), (185, 0, 44), (235, 0, h - 2), (278, 0, h)], 8), 5.4, 12, RB)
    c = (0, 0, h)
    p = [(5, 274), (12, 275), (14.6, 277), (14.6, 284)]
    for i in range(7):
        p += [(15.6, 287 + i * 11), (16, 290.6 + i * 11), (15.6, 294 + i * 11), (14.4, 295 + i * 11), (14.4, 296.6 + i * 11)]
    han = along_x(p + [(15.6, 366), (15.6, 372), (13, 374), (8, 374)], 24, RB, c)
    fer = along_x([(5.4, 262), (7.6, 263), (7.6, 276)], 18, CH, c)
    blk = along_x([(8, 372), (9.8, 373), (9.8, 389), (8, 390)], 6, 'brass', c)
    val = lathe([(4, 6), (5, 8), (5, 10), (3.4, 11), (3.4, 14), (6.2, 15), (6.2, 18), (5, 19), (0, 19)], (381, 0, h), Y, 16, CH)
    D = V(429, 0, h)
    boot = lathe([(0, -17), (33, -17), (38, -14), (40.4, -8), (40.4, 7), (38.6, 10), (35.4, 10.6), (35, 8)], D, Z, 44, RB, wave=lambda i, r, a: r - (1.2 * np.maximum(0, np.cos(a * 11)) ** 4 if 2 <= i <= 4 else 0))
    bz = lathe([(35.6, 7), (35.6, 9.4), (34.6, 10.4), (32.6, 10.2), (31.6, 5)], D, Z, 44, CH)
    face = [q.turn((-.866, -.5, 0), (.5, -.866, 0), Z).move(D + (0, 0, 5.2)) for q in gauge_face(V(0, 0, 0), 31.8)]  # upright for the hand that holds it
    GRIPS['tool_compression_gauge'] = {'grip': (V(327, 0, h), -X, V(0, -.894, .454))}
    TINT['tool_compression_gauge'] = {}
    store.save('tool_compression_gauge', join(ad, hose, han, fer, blk, val, boot, bz, *face), (0, 0, 0))


def obd_reader():
    """Code reader held like a page, its cable hanging over the top to the plug. The plug is at the origin and pushes toward -X."""
    o = [(0, -34), (0, 34), (12, 41), (66, 41), (92, 37), (140, 36), (146, 30), (146, -30), (140, -36), (92, -37), (66, -41), (12, -41)]
    s = Sdf().add(ext(round_poly(ccw(o), [6, 6, 8, 14, 20, 8, 8, 8, 8, 20, 14, 8], 4), 'z', -24, 0, r=5), k=0)
    for sg in (1, -1):
        for i in range(7):
            s.cut(cyl((84 + i * 6, sg * (39.6 - i * .16), -19), (84 + i * 6, sg * (39.6 - i * .16), -5), 1.9, r=.5), k=.8)
    body = solid(s, BK, 1.5, 1140)
    bump = []
    for x0, x1 in ((-1.6, 8.8), (134, 147.6)):           # rubber corners
        q = Sdf().add(ext(round_poly(ccw([(-1.8, -36), (-1.8, 36), (12, 43), (66, 43), (92, 39), (141, 38), (148, 31), (148, -31), (141, -38), (92, -39), (66, -43), (12, -43)]), [6, 6, 8, 14, 20, 8, 8, 8, 8, 20, 14, 8], 4), 'z', -26, 1.2, r=5), k=0)
        q.clip(box((x0 - 9, -60, -40), (x1, 60, 20), .8) if x0 < 0 else box((x0, -60, -40), (x1 + 9, 60, 20), .8), k=.6)
        bump.append(solid(q, OR, 1.6, 520))
    lcd = extrude(rect(12, -33, 70, 33, 4.6), 'z', -1, 1.5, .7, mat='steel_black', holes=[rect(17.4, -27.6, 62.6, 27.6, 1.6)], steps=2)
    scr = quads([(17, -28, 63, 28)], .25, WH)
    ok = [lathe([(8.6, -1), (8.6, 1.4), (7.4, 2.6), (0, 3)], (104, 0, 0), Z, 26, GR)]
    ok += [extrude(round_poly(p, 2.4, 3), 'z', -1, 1.8, .7, mat=RB, steps=2) for p in ([(84, 0), (92, 9), (92, -9)], [(124, 0), (116, -9), (116, 9)])]
    ok += [extrude(rect(99, y - 7, 109, y + 7, 3.4), 'z', -1, 1.8, .7, mat=m, steps=2) for y, m in ((-23, 'plastic_red'), (23, RB))]
    lb = [page('OK', 6, 104, 0, 3.0, PR), page('OBD', 8, 129, 0, .05, PR)]
    g = unit((.777, .545, -.301))                       # down, as the left hand holds it
    q0 = V(30, 104, -42)
    cab = sweep(spline([(2, 0, -12), (-20, 2, -12), (-40, 16, -14), (-46, 42, -19), (-30, 68, -27), (0, 88, -34), q0 - g * 4, q0 + g * 10], 6), 3.4, 10, RB)
    rel = join(along_x([(9, 3), (9, -2), (7.4, -3), (7.4, -6), (5.6, -7), (5.6, -10), (4.4, -11), (4.4, -15), (3.4, -16)][::-1], 16, RB, (0, 0, -12)))
    # plug: 16 pins in two rows, the housing wider on one side
    w = unit(np.cross(g, Z)); up = np.cross(w, g)
    pl = Sdf().add(ext(round_poly([(-22, -7.5), (22, -7.5), (19, 8), (-19, 8)], 3, 3), 'z', 22, 48, r=1), k=0)
    pl.add(ext(round_poly([(-24, -10), (24, -10), (23, 10), (-23, 10)], 4, 3), 'z', 6, 32, r=3), k=1)
    pl.add(cyl((0, 0, -4), (0, 0, 10), 7.4, r=1.5), k=4)
    pl.cut(ext(round_poly([(-19.6, -5.4), (19.6, -5.4), (17, 5.8), (-17, 5.8)], 2, 3), 'z', 38, 60, r=.3), k=.4)
    plug = solid(pl, BK, 1.2, 640)
    pins = [extrude(rect(-14.6 + i * 4.1, y - .8, -13.2 + i * 4.1, y + .8), 'z', 37, 46, .2, mat='brass') for i in range(8) for y in (-2.6, 2.8)]
    plug = join(plug, *pins).turn(w, up, g, q0) if np.linalg.det(np.stack([w, up, g])) > 0 else join(plug, *pins).turn(-w, up, g, q0)
    tip = q0 + g * 48
    M = np.stack([-g, np.cross(unit(Z - g * g[2]), -g), unit(Z - g * g[2])])                # rows: the tool's axes seen from the reader
    p = join(body, *bump, lcd, scr, *ok, *lb, cab, rel, plug).move(-tip).turn(*M.T)
    tr, tv = lambda q: M @ (np.asarray(q, float) - tip), lambda q: M @ np.asarray(q, float)
    GRIPS['tool_obd_reader'] = {'grip': (tr((144, -37 + 25, -26 + 1.6)), tv(Y), tv(-X)), 'screen': (tr((40, 0, .3)), tv(Y), tv(-X))}
    TINT['tool_obd_reader'] = {WH: LCD}
    store.save('tool_obd_reader', p, (0, 0, 0))


ALL = {f.__name__: f for f in (spray_gun, spray_wand, grinder, sander, polisher, filler_knife, dent_puller, magnet, flashlight, clipboard, pen, multimeter, compression_gauge, obd_reader)}


def main():
    """Grips and tints go to a side file, so that a tool can be built without the others."""
    import json
    store.run(ALL)
    f = os.path.join(store.CACHE, 'hand_tools.json')
    d = json.load(open(f)) if os.path.exists(f) else {'grips': {}, 'tint': {}}
    d['grips'].update({n: {k: [np.asarray(a, float).round(5).tolist() for a in v] for k, v in g.items()} for n, g in GRIPS.items()})
    d['tint'].update(TINT)
    json.dump(d, open(f, 'w'), indent=1)


if __name__ == '__main__':
    main()
