"""Hand tools for assets/engines/tools.glb: tool_<id> and socket_<mm>.

Every tool works at the origin. Tools that swing round a bolt (ratchet, bars, pliers, filter wrench) have +Z pointing out of the hole and the handle
along +X. Tools held in line with the bolt (screwdrivers, impact wrench) lie along +X with the tip at the origin; the game stands them up.
A socket's origin is where the top of the bolt head ends up inside it, so its rim hangs below the origin.
"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
from parts_rotating import arc, gear, coil

CH, BK, RB, OR, GR = 'steel_chrome', 'plastic_black', 'rubber', 'plastic_orange', 'plastic_green'


def along_x(prof, segs=24, mat=CH, c=(0, 0, 0), closed=False, mats=None, wave=None):
    return lathe(prof, c, X, segs, mat, closed, mats, wave, up=Z)


def drive(size, z0, z1, c=(0, 0)):
    """Square drive with its little spring ball."""
    s = extrude(rect(c[0] - size / 2, c[1] - size / 2, c[0] + size / 2, c[1] + size / 2, .5, 1), 'z', z0, z1, .8, mat=CH)
    ball = lathe([(0, 1.0), (.9, .6), (1.3, -.4)][::-1], (c[0] + size / 2 - .1, c[1], (z0 + z1) / 2 - .5), X, 8, 'steel_bare')
    return join(s, ball)


def knurl(x0, x1, r, z, mat=CH, n=30, rows=9):
    """Diamond knurl: raised points, turned."""
    prof = [(r - .6, x0 - .8)] + [(r, x0 + (x1 - x0) * i / (rows - 1)) for i in range(rows)] + [(r - .6, x1 + .8)]
    w = lambda i, rr, a: rr + (.32 * np.cos(a * n / 2 + (np.pi if i % 2 else 0)) if 0 < i <= rows else 0)
    return shade(lathe(prof, (0, 0, z), X, n, mat, wave=w, up=Z), 20)


def grip(x0, x1, z, r=11.0, mat=RB, accent=OR):
    """Two-part grip: soft black over a colored core that shows as rings, waisted in the middle, with a hanging hole's worth of end cap."""
    L_ = x1 - x0
    f = lambda t: r * (.86 + .14 * np.cos((t - .55) * 2.2 * np.pi) ** 2) if t < .92 else r * .98
    p = [(6.4, x0), (r * .82, x0 + .5), (r * .92, x0 + 2.5), (r * .92, x0 + 7), (r * .86, x0 + 7.6)]
    ts = np.linspace(.08, .9, 13)
    a = [(r * .86, x0 + 7.6)]
    for i, t in enumerate(ts):
        a.append((f(t), x0 + L_ * t))
        if 2 < i < 10:                                  # finger grooves
            a += [(f(t) - .9, x0 + L_ * t + 1.0), (f(t) - .9, x0 + L_ * t + 2.4), (f(t + .02), x0 + L_ * t + 3.4)]
    a += [(r * .9, x0 + L_ * .915)]
    e = [(r * .9, x0 + L_ * .915), (r * .99, x0 + L_ * .925), (r * 1.02, x1 - 4), (r * .86, x1 - .8), (r * .5, x1), (0, x1)]
    return join(along_x(p, 22, accent, (0, 0, z)), along_x(a, 22, mat, (0, 0, z)), along_x(e, 22, accent, (0, 0, z)))


def head(r, h, neck_r, x1, z0=0.0):
    """Pear-shaped ratchet head, softened all round."""
    s = Sdf()
    s.add(ext(hull(((0, 0), r), ((r + 9, 0), neck_r + 1.5), n=40), 'z', z0, z0 + h, r=3.2), k=0)
    s.add(cyl((r, 0, z0 + h / 2), (x1, 0, z0 + h / 2), neck_r, r=1), k=6)
    s.add(cyl((0, 0, z0 - 1.6), (0, 0, z0 + 2), r - 3.5, r=.8), k=.8)
    s.cut(cyl((0, 0, z0 + h - 1.1), (0, 0, z0 + h + 5), r - 2.6, r=.4), k=.4)
    return solid(s, CH, 1.0, 1900)


def lever(z, r=11):
    """Turning disc with the thumb lever for the direction."""
    d = lathe([(r, z), (r, z + 1.6), (r - .8, z + 2.2), (4, z + 2.4), (0, z + 2.4)], segs=28, mat='steel_bare')
    l = extrude(hull(((-3, 0), 4.6), ((-13, 0), 2.6), n=18), 'z', z + 2.2, z + 6.2, 1.1, mat=BK, steps=2)
    s = [lathe([(0, z + 2.8), (1.6, z + 2.7), (1.6, z + 2.2)][::-1], (r * .62 * np.cos(a), r * .62 * np.sin(a), 0), Z, 8, CH) for a in (-.9, .9)]
    return join(d, l, *s)


def ratchet():
    z = 11.0
    store.save('tool_ratchet', join(head(17, 21, 6.2, 74), drive(9.5, -11, .5), lever(19.8, 12), along_x([(6.2, 72), (6.9, 74), (6.9, 78), (6.2, 80), (6.2, 118)], 20, CH, (0, 0, 10.5)), knurl(84, 112, 6.7, 10.5), grip(118, 240, 10.5)), (0, 0, 0))


def breaker_bar():
    s = Sdf()                                           # fork and swivel block
    s.add(ext(hull(((0, 0), 12.5), ((26, 0), 8.4), n=30), 'z', 0, 25, r=3), k=0)
    s.add(cyl((22, 0, 13), (70, 0, 13), 8.6, 8.2, r=1), k=7)
    s.cut(box((-30, -6.6, 6.5), (13, 6.6, 40), 1.5), k=1)
    f = solid(s, 'steel_black', 1.1, 1500)
    b = Sdf()
    b.add(box((-10, -6.2, -1), (10.5, 6.2, 24), 3), k=0)
    b = solid(b, CH, 1.2, 420)
    pin = along_x([(0, -13.6), (3.2, -13.6), (3.8, -13), (3.8, 13), (3.2, 13.6), (0, 13.6)], 14, 'steel_bare').turn(Y, -X, Z, (0, 0, 14))
    bar = along_x([(8.2, 68), (8.2, 372), (7.2, 374)], 22, 'steel_black', (0, 0, 13))
    end = along_x([(8.4, 512), (9.4, 513), (9.4, 519), (7.6, 521), (0, 521)], 20, CH, (0, 0, 13))
    gr = [along_x([(8.2, 371), (11, 372), (11.4, 374), (11.4, 379), (10.6, 380)], 22, OR, (0, 0, 13))]
    p = [(10.6, 380)]
    for i in range(15):
        x = 384 + i * 8.3
        p += [(11.2, x), (11.2, x + 5.4), (10.1, x + 6.4), (10.1, x + 7.4)]
    gr.append(along_x(p + [(11.2, 509), (10.4, 512), (8.2, 512.4)], 20, RB, (0, 0, 13)))
    store.save('tool_breaker_bar', join(f, b, drive(12.7, -14, 0), pin, bar, *gr, end), (0, 0, 0))


def torque_wrench():
    z = 11.5
    h = head(18.5, 23, 7.6, 60)
    tube = along_x([(7.6, 58), (9.6, 60), (10.2, 61), (10.2, 288), (9.8, 289)], 26, CH, (0, 0, z))
    # scale: a flat with a window and lines, thimble with numbers of its own
    w = extrude(rect(196, -4.6, 276, 4.6, 1.5), 'z', z + 9.6, z + 10.7, .3, mat='steel_black')
    marks = [extrude(rect(200 + i * 6, -3.2, 200.7 + i * 6, 3.2 if i % 2 == 0 else 0), 'z', z + 10.6, z + 10.85, 0, mat='ceramic') for i in range(13)]
    th = join(along_x([(9.8, 286), (12.2, 287), (12.6, 288), (12.6, 296), (12, 297)], 28, 'steel_black', (0, 0, z)), knurl(299, 392, 12.6, z, CH, 36, 27), along_x([(12, 393), (12.6, 394), (12.6, 398), (11.4, 399.6), (9, 400)], 28, 'steel_black', (0, 0, z)))
    lock = join(along_x([(9, 399), (9, 402), (10.6, 403), (10.6, 414), (9.4, 416.4), (3, 417), (0, 417)], 24, OR, (0, 0, z), wave=lambda i, r, a: r - (.7 * np.maximum(0, np.cos(a * 8)) if 2 <= i <= 4 else 0)))
    ring = [along_x([(10.2, x), (10.8, x + .4), (10.8, x + 2.4), (10.2, x + 2.8)], 26, 'steel_black', (0, 0, z)) for x in (66, 188, 280)]
    plate = extrude(rect(84, -5, 172, 5, 1), 'z', z + 9.4, z + 10.5, .3, mat=GR)
    lab = text('10 - 110 Nm', 6.4, .15, 'ceramic').move((128, 0, z + 10.5))
    store.save('tool_torque_wrench', join(h, drive(12.7, -14, .5), lever(21.8, 13), tube, w, *marks, plate, lab, th, lock, *ring), (0, 0, 0))


def impact_wrench():
    s = Sdf()                                           # one-piece housing: hammer case, motor, pistol grip
    s.add(rev([(27, 72), (35, 76), (36, 100), (35, 150), (31, 160), (20, 164)], (0, 0, 0), X, r=2), k=0)
    s.add(placed(ext(round_poly([(-21, -15), (19, -15), (21, 15), (-21, 15)], 11, 5), 'z', 0, 132, r=5), V(128, 0, -8), unit((1, 0, .19)), z=unit((.19, 0, -1))), k=12)
    for sg in (1, -1):
        for i in range(5):
            s.cut(box((92 + i * 9, sg * 33.5, -9), (96 + i * 9, sg * 45, 13), 1.6), k=1)
    body = solid(s, OR, 1.7, 2600)
    nose = along_x([(9, 22), (12.6, 22), (13.8, 22.8), (14.4, 24.4), (14.8, 30), (15.6, 34), (17.6, 38), (21, 42.4), (25.2, 46.6), (29.2, 50.4), (32.4, 54.2), (34.4, 58), (35.3, 61.4), (35.5, 63), (36.6, 63.6), (36.6, 73.4), (35.6, 74.6), (26, 75)], 40, 'alloy_machined')
    anv = join(along_x([(0, 1), (8, 1), (9.6, 3), (9.6, 26)], 20, 'steel_black'), extrude(rect(-6.35, -6.35, 6.35, 6.35, .6, 1), 'x', -14, 2, .9, mat='steel_black'))
    sc = [lathe([(0, 1.6), (2.4, 1.6), (3.4, .8), (3.4, -2)][::-1], (72.6, 31 * np.cos(a), 31 * np.sin(a)), -X, 10, 'steel_bare') for a in np.radians((45, 135, 225, 315))]
    d, q = unit((.19, 0, -1)), unit((1, 0, .19))
    gb = []
    for i in range(9):                                  # rubber back of the grip
        c = V(128, 0, -8) + d * (24 + i * 10.4)
        gb.append(sweep([c + q * 14 + Y * 17.4, c + q * 21.5 + Y * 12, c + q * 24.4 + Y * 4, c + q * 24.4 - Y * 4, c + q * 21.5 - Y * 12, c + q * 14 - Y * 17.4], 1, section=rect(-1.4, -4.4, 1.4, 4.4, 1.2, 2), mat=RB, up=q))
    tr = Sdf().add(placed(ext(round_poly([(9, -5), (-7, -5), (-6, 9), (-9.6, 24), (-5, 28), (9, 26)], [1, 2, 8, 3, 3, 1], 4), 'z', -6.4, 6.4, r=2.4), V(110, 0, -34), q, z=Y), k=0)
    trig = solid(tr, BK, 1.2, 380)
    base = V(128, 0, -8) + d * 131
    inlet = join(lathe([(15, 0), (17.6, 1), (17.6, 6), (16, 7.6), (12, 8), (11, 9), (11, 15), (9.4, 16), (9.4, 20), (0, 20)], base, d, 24, 'steel_black'),
                 lathe([(0, 19), (6.6, 19), (6.6, 22), (5, 23.4), (5, 28), (6.6, 29.6), (6.6, 33), (5.6, 34.4), (3, 34.4), (3, 30)], base + Y * 0, d, 18, 'brass'))
    reg = join(lathe([(0, 0), (10, 0), (10, 6), (9, 7.4), (0, 7.4)][1:], (161, 0, 0), X, 22, BK, wave=lambda i, r, a: r - (.8 * np.maximum(0, np.cos(a * 9)) if i < 3 else 0)), extrude(rect(-6, -1.2, 6, 1.2), 'x', 168, 169.6, .3, mat='ceramic'))
    store.save('tool_impact_wrench', join(body, nose, anv, *sc, *gb, trig, inlet, reg), (0, 0, 0))


def screwdriver(kind):
    acc = OR if kind == 'slotted' else GR
    if kind == 'slotted':
        s = lathe([(3.0, -1), (3.0, 10), (3.25, 16), (3.25, 118)], (0, 0, 0), X, 20, CH, up=Z)
        s = join(s, lathe([(0, 0), (3.0, 0)], (-1, 0, 0), X, 20, CH, up=Z)); s = Piece(*_closed(s))
        s = boolean(s, [polys_wedge(1), polys_wedge(-1)])
        s = shade(s, 25)
    else:
        s = lathe([(0, 0), (.9, 0), (3.2, 5.4), (3.2, 118), (0, 118)], (0, 0, 0), X, 20, CH, up=Z)
        cut = []
        for k in range(4):
            a = np.radians(45 + 90 * k); u = V(0, np.cos(a), np.sin(a)); w = np.cross(X, u)
            wedge = extrude([(.45, .45), (6, .45), (6, 6), (.45, 6)], 'z', 0, 9, 0, mat=CH).turn(V(0, np.cos(a - np.pi / 4), np.sin(a - np.pi / 4)), V(0, np.cos(a + np.pi / 4), np.sin(a + np.pi / 4)), X, (-1, 0, 0))
            cut.append(wedge)
        for c in cut:
            s = boolean(s, c)
        s = shade(s, 30)
    n = 6
    flute = lambda i, r, a: r - (1.7 * np.clip(np.cos(a * n), 0, 1) ** 2 if 6 <= i <= 11 else 0)
    h = lathe([(3.3, 116), (6.6, 116), (7.4, 117), (7.4, 122), (8.6, 124), (8.6, 132), (10.6, 138), (13.6, 146), (15.2, 158), (15.0, 184), (13.4, 200), (14.2, 206), (14.2, 212), (13, 216.6), (9.6, 219.4), (0, 220)], (0, 0, 0), X, 36, RB, up=Z,
              mats=[acc] * 6 + [None] * 5 + [acc] * 4, wave=flute)
    ring = lathe([(7.0, 113.4), (3.3, 113.4), (3.3, 116.2), (7.0, 116.2)][::-1], (0, 0, 0), X, 24, CH, closed=True, up=Z)
    store.save('tool_screwdriver_' + kind, join(s, shade(h, 40), ring), (0, 0, 0))


def _closed(p):
    return p.v, p.t, p.m


def polys_wedge(sg):
    """Grinds one side of a flat blade."""
    q = extrude([(-3, .5), (0, .5), (13, 3.6), (13, 9), (-3, 9)], 'y', -9, 9, 0, mat=CH)
    return q if sg > 0 else q.turn(X, -Y, -Z)


def pliers():
    """Locking pliers. The bolt sits between the jaws; the handles close round +X."""
    def jaw(pts, z0, z1, r, k=3, extra=None):
        s = Sdf().add(ext(round_poly(pts, r, 3), 'z', z0, z1, r=1.8), k=0)
        if extra:
            extra(s)
        return s
    up = jaw([(-9, 3), (2, 3.6), (10, 3), (17, 7), (34, 9), (58, 13), (60, 24), (40, 25), (14, 20), (-7, 11)], -6, 6, [1, 2, 2, 5, 6, 3, 4, 8, 8, 3])
    lo = jaw([(-9, -3), (-7, -11), (12, -19), (34, -20), (50, -14), (52, -4), (40, 4), (26, 1), (17, -7), (10, -3), (2, -3.6)], -5, 5, [1, 3, 8, 8, 5, 4, 4, 5, 5, 2, 2])
    a = solid(up, 'steel_chrome', .9, 1000); b = solid(lo, 'steel_chrome', .9, 900)
    t = [extrude([(x, sg * 2.2), (x + 1.7, sg * 2.2), (x + .85, sg * 3.9)], 'z', -5.6 if sg > 0 else -4.8, 5.6 if sg > 0 else 4.8, 0, mat='steel_black') for x in np.arange(-8, 8, 1.9) for sg in (1, -1)]
    # fixed handle: folded channel with the screw in its end; moving handle: a second channel; toggle link and release lever between them
    def channel(path, w, h):
        sec = np.array([(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (w / 2 - 1.8, h / 2), (w / 2 - 1.8, -h / 2 + 1.8), (-w / 2 + 1.8, -h / 2 + 1.8), (-w / 2 + 1.8, h / 2), (-w / 2, h / 2)])
        return shade(sweep(spline(path, 5), 1, section=sec, mat='steel_chrome', up=Z), 40)
    f = channel([(50, 19, 0), (80, 24, 0), (120, 25, 0), (165, 21, 0), (186, 19, 0)], 13, 13)
    m = channel([(196, -21, 0), (160, -27, 0), (120, -26, 0), (80, -20, 0), (46, -10, 0)], 11.5, 12)
    link = extrude(hull(((78, -14), 4), ((132, 18), 3.6), n=14), 'z', -2.2, 2.2, .5, mat='steel_bare')
    rel = shade(sweep(spline([(118, -17, 0), (150, -13, 0), (182, -12.5, 0), (192, -15.5, 0)], 4), 1, section=rect(-1.2, -4, 1.2, 4, .8, 2), mat='steel_chrome', up=(0, 1, 0)), 50)
    piv = [lathe([(0, -7.8), (4.2, -7.8), (5.2, -7), (5.2, 7), (4.2, 7.8), (0, 7.8)], (x, y, 0), Z, 16, 'steel_bare') for x, y in ((36, -6), (46, 16))]
    piv += [lathe([(0, -6.8), (3, -6.8), (3.6, -6.2), (3.6, 6.2), (3, 6.8), (0, 6.8)], (x, y, 0), Z, 12, 'steel_bare') for x, y in ((78, -14), (118, -17))]
    scr = join(along_x([(3.2, 150), (3.2, 190), (0, 190)][:2], 10, 'steel_thread', (0, 19.4, 0)), knurl(190, 203, 7.2, 0, 'steel_chrome', 24, 5).move((0, 19.4, 0)), along_x([(6.6, 203.6), (5, 205), (0, 205)], 24, CH, (0, 19.4, 0)), along_x([(0, 189), (6.6, 189.2)], 24, CH, (0, 19.4, 0)))
    dip = [shade(sweep(spline([(86, 24.4, 0), (120, 25, 0), (165, 21, 0), (180, 19.6, 0)], 5), 1, section=round_poly([(-8, -7.6), (8, -7.6), (8, 5), (-8, 5)], 3, 3), mat=OR, up=Z), 45),
           shade(sweep(spline([(190, -22, 0), (160, -27, 0), (120, -26, 0), (92, -22, 0)], 5), 1, section=round_poly([(-7.2, -7.4), (7.2, -7.4), (7.2, 4), (-7.2, 4)], 3, 3), mat=OR, up=Z), 45)]
    store.save('tool_pliers', join(a, b, *t, f, m, link, rel, *piv, scr, *dip), (0, 0, 0))


def filter_wrench():
    """Steel band round the can (its end face at the origin), handle to the side."""
    r, z0, z1 = 39.2, -44, -22
    a = np.linspace(np.radians(16), np.radians(344), 40)
    band = sweep([(r * np.cos(t), r * np.sin(t), (z0 + z1) / 2) for t in a], 1, section=rect(-.6, -11, .6, 11), mat='steel_bare', up=(1, 0, 0))
    lin = sweep([((r - 1.0) * np.cos(t), (r - 1.0) * np.sin(t), (z0 + z1) / 2) for t in a], 1, section=rect(-.45, -8, .45, 8), mat=RB, up=(1, 0, 0))
    zc = (z0 + z1) / 2
    e0, e1 = V(r * np.cos(a[0]), r * np.sin(a[0]), zc), V(r * np.cos(a[-1]), r * np.sin(a[-1]), zc)
    lug = [sweep([e0, e0 + (9, -1, 0), e0 + (17, -4, 0)], 1, section=rect(-.8, -11, .8, 11), mat='steel_bare', up=Y), sweep([e1, e1 + (9, 1, 0), e1 + (20, 3.5, 0)], 1, section=rect(-.8, -11, .8, 11), mat='steel_bare', up=Y)]
    pins = [lathe([(0, z0 - 2), (3.2, z0 - 2), (3.8, z0 - 1.2), (3.8, z1 + 1.2), (3.2, z1 + 2), (0, z1 + 2)], (x, y, 0), Z, 14, 'steel_chrome') for x, y in ((e0[0] + 17, e0[1] - 5), (e1[0] + 20, e1[1] + 4.6))]
    s = Sdf().add(ext(round_poly([(50, -12), (64, -13), (84, -6), (84, 6), (62, 11), (50, 10)], [5, 6, 3, 3, 6, 5], 3), 'z', z0 + 3, z1 - 3, r=2.5), k=0)
    s.add(cyl((78, 0, zc), (104, 0, zc), 6.4), k=6)
    y = solid(s, 'steel_chrome', 1.2, 700)
    store.save('tool_filter_wrench', join(shade(band, 40), shade(lin, 40), *lug, *pins, y, along_x([(6.4, 102), (6.4, 126)], 20, CH, (0, 0, zc)), grip(124, 220, zc, 10.6)), (0, 0, 0))


def tee(z):
    """Tap wrench handle: sliding bar through a chuck, longer on +X where you push."""
    bar = along_x([(0, -62), (3.6, -62), (4.4, -61), (4.4, 226), (3.6, 227), (0, 227)], 16, CH, (0, 0, z))
    kn = [knurl(150, 218, 5.0, z, CH, 20, 17), knurl(-56, -26, 5.0, z, CH, 20, 9)]
    s = Sdf().add(cyl((0, 0, z - 24), (0, 0, z + 13), 9.5, 11.5, r=2), k=0)
    s.add(cyl((-15, 0, z), (15, 0, z), 9, r=2), k=4)
    b = solid(s, 'steel_black', 1.1, 900)
    ch = shade(lathe([(6.4, z - 44), (8.4, z - 43), (9.6, z - 38), (9.6, z - 26), (8.6, z - 24)], segs=24, mat=CH, wave=lambda i, r, a: r - (.5 * np.maximum(0, np.cos(a * 12)) if 2 <= i <= 3 else 0)), 25)
    bt = lathe([(6.4, z - 44), (4.2, z - 44), (4.2, z - 30)][::-1], segs=16, mat='steel_black')
    return join(bar, *kn, b, ch, bt, lathe([(6.6, z + 12.4), (6.6, z + 15), (5.4, z + 16), (0, z + 16)], segs=18, mat=OR))


def extractor():
    n = 26                                             # left-hand spiral cone, five flutes
    V_, F = [], []
    for i in range(n):
        t = i / (n - 1); rr = 2.4 + 2.6 * t; a0 = t * 2 * np.pi * 1.1
        for k in range(10):
            a = a0 + k * np.pi / 5
            q = rr * (1.0 if k % 2 == 0 else .74)
            V_.append((q * np.cos(a), q * np.sin(a), t * 34))
    for i in range(n - 1):
        for k in range(10):
            l = (k + 1) % 10
            F.append([i * 10 + k, i * 10 + l, i * 10 + 10 + l, i * 10 + 10 + k])
    F.append(list(range(10))[::-1])
    bit = shade(polys(V_, F, 'steel_black'), 28)
    sh = lathe([(5, 33.6), (5.2, 36), (5.2, 60)], segs=14, mat='steel_black')
    sq = extrude(rect(-3.6, -3.6, 3.6, 3.6, .4, 1), 'z', 50, 66, .4, mat='steel_black')
    store.save('tool_extractor', join(bit, sh, sq, tee(92)), (0, 0, 0))
    store.save('tool_extractor_set', tee(44), (0, 0, 0))


TILT = unit((.616, 0, -.788))                          # spray tools: the can hangs away from the work, the way a hand holds it


def on_can(p, c, r):
    """Lettering bent onto a can of radius r: reads along the can, on the side toward the camera."""
    x = -TILT
    a = p.v[:, 1] / r
    p.v = np.stack([p.v[:, 0], (r + p.v[:, 2]) * np.sin(a), (r + p.v[:, 2]) * np.cos(a) - r], 1)
    p.n = None
    p = shade(p, 30)
    return p.turn(x, np.cross(-Y, x), -Y, c - Y * r)


def penetrating_oil():
    """Spray can with a straw. The straw's end is at the origin."""
    c = V(62, 0, 14)
    can = lathe([(0, 121), (16, 120.4), (20.6, 122.6), (23.2, 125), (24.8, 125), (25.3, 124), (25, 122.4), (24.5, 121.6), (24.5, 88), (24.5, 40), (24.5, 4.4), (25, 3.4), (25.4, 2), (25, .4), (24, 0),
                 (22, -3.4), (18, -7.4), (13.8, -9.6), (13.4, -11.6), (14.2, -12.6), (13.4, -13.6), (10, -13.4), (9, -11.6), (0, -11.6)][::-1], c, TILT, 36, OR,
                mats=(['steel_zinc'] * 7 + [None, 'ceramic', None] + ['steel_zinc'] * 13)[::-1])
    seam = [sweep([c + r * V(TILT[2] * np.cos(t), 0, -TILT[0] * np.cos(t)) + r * Y * np.sin(t) + TILT * h for t in np.linspace(0, 2 * np.pi, 36, endpoint=False)], .35, 5, BK, closed=True) for r, h in ((24.5, 88), (24.5, 40))]
    b = Sdf()                                           # push button with a finger rest
    b.add(rev([(8, -14), (8, -20), (6.8, -29), (0, -30)], (0, 0, 0), Z, r=1.4), k=0)
    b.cut(cyl((9, -12, -33), (9, 12, -33), 8.4), k=1.5)
    u = unit(np.cross(Y, TILT))
    q = solid(b, BK, .7, 420).turn(-u, np.cross(TILT, -u), TILT, c)
    e = c + TILT * -22.5 + unit(V(-1, 0, -.35)) * 6
    st = sweep([(0, 0, 0), e * .5 + (0, 0, 1.2), e + V(3, 0, .9)], 1.15, 8, 'plastic_red', hollow=.4)
    ins = lathe([(0, -1), (2.6, -1), (2.6, 2), (1.2, 2.4)], e, unit(-e), 12, 'plastic_red')
    t = [on_can(text('LETS GO', 11, .4, OR).move((0, 1, 0)), c + TILT * 64, 24.3), on_can(text('penetrating oil', 5.2, .4, BK).move((0, -9, 0)), c + TILT * 64, 24.3),
         on_can(text('10 min', 8, .4, 'ceramic').move((0, -3, 0)), c + TILT * 105, 24.3)]
    store.save('tool_penetrating_oil', join(can, *seam, q, st, ins, *t), (0, 0, 0))


def torch():
    """Propane torch: brass burner with its air holes, valve with a knob, green cylinder."""
    br = lathe([(5.6, 26), (5.6, 1), (6.4, 0), (8.4, .4), (8.8, 1.6), (8.8, 27), (8.2, 29), (6.8, 31), (6.8, 47), (7.6, 48), (7.6, 53), (5.4, 55), (5.4, 60)], (0, 0, 0), X, 26, 'brass', up=Z, mats=['steel_black'] * 2 + ['steel_bare'] * 4 + [None] * 6)
    inn = lathe([(0, 25), (5.7, 25)], (0, 0, 0), X, 20, 'steel_black', up=Z)
    holes = [lathe([(2.3, .03), (0, .03)], V(39, 6.8 * np.cos(a), 6.8 * np.sin(a)), V(0, np.cos(a), np.sin(a)), 10, 'steel_black') for a in np.radians((0, 60, 120, 180, 240, 300))]
    pipe = sweep(spline([(56, 0, 0), (78, 0, 0), (98, 0, -1), (112, 0, -9), (120, 0, -21), (128, 0, -31)], 5), 4.6, 14, 'brass')
    c = V(122, 0, -23.5)
    s = Sdf().add(rev([(9, -6), (10, -4), (10, 12), (13, 15), (13, 24), (0, 25)], (0, 0, 0), Z, r=1.2), k=0)
    s.add(cyl((0, 0, 4), (-19, 0, 4), 6.4, r=1), k=2.5)
    u = unit(np.cross(Y, TILT))
    body = solid(s, 'brass', .8, 700).turn(u, np.cross(TILT, u), TILT, c)
    k0 = c + TILT * 4 - u * 18
    knob = lathe([(0, 13), (8, 13), (10.6, 11.6), (11.2, 9), (11.2, 4), (10, 2), (5, 1.4), (5, -1)][::-1], k0, -u, 30, BK, wave=lambda i, r, a: r - (1.0 * np.maximum(0, np.cos(a * 7)) if 2 <= i <= 6 else 0))
    cc = c + TILT * 22
    can = lathe([(0, 158), (20, 157), (29, 160), (33, 158.6), (35.4, 155), (36, 150), (36, 118), (36, 62), (36, 36), (35, 29), (31.4, 21), (25, 13.6), (17, 8), (14.4, 5), (14.4, 0), (0, 0)][::-1], cc, TILT, 40, GR, mats=[None] * 7 + ['ceramic'] + [None] * 7)
    t = [on_can(text('PROPANE', 15, .8, 'steel_black').move((0, -5.5, 0)), cc + TILT * 90, 35.4)]
    store.save('tool_torch', join(shade(br), inn, *holes, pipe, body, knob, can, *t), (0, 0, 0))


def socket(n):
    r = max(n / 2 / np.cos(np.pi / 6) + 1.9, 8.0)
    lo, hi = -.55 * n, 27.0 - .1 * n if n < 14 else 25
    db = 8.4 if n >= 9 else 8.2
    rb = max(8.4, min(r, 11.0))
    a = np.arange(24) * 2 * np.pi / 24
    hexr = np.where(np.arange(24) % 4 == 0, n / 2 / np.cos(np.pi / 6), 0)
    ang = (a + np.pi / 6) % (np.pi / 3) - np.pi / 6
    hx = (n / 2 + .12) / np.cos(ang)
    ring = lambda rr, z: np.stack([rr * np.cos(a), rr * np.sin(a), np.full(24, z)], 1)
    sq = 4.85 / np.maximum(np.abs(np.cos(a)), np.abs(np.sin(a)))
    h2 = hi
    outer = [(r - .7, lo), (r, lo + .7), (r, max(6, lo + 14)), (rb, max(6, lo + 14) + 3), (rb, h2 - 7), (rb - .7, h2 - 6.4), (rb - .7, h2 - 4.6), (rb, h2 - 4), (rb, h2 - .8), (rb - .8, h2)]
    rows = [ring(hx + .5, lo)] + [ring(np.full(24, q), z) for q, z in outer] + [ring(sq + .3, h2), ring(sq, h2 - .5), ring(sq, 6.5), ring(np.full(24, 0.01), 6.5)]
    # inside: hex wall up to a stop, then closed
    rows = [ring(np.full(24, .01), 5.5), ring(hx, 5.5), ring(hx, lo + .6)] + rows
    v = np.concatenate(rows); F = []
    for i in range(len(rows) - 1):
        for j in range(24):
            k = (j + 1) % 24
            F.append([i * 24 + j, i * 24 + k, (i + 1) * 24 + k, (i + 1) * 24 + j])
    p = polys(v, F, CH)
    if (p.fn()[-24 * 14:] * (p.v[p.t].mean(1)[-24 * 14:] * [1, 1, 0])).sum() < 0:
        p.t = p.t[:, ::-1]
    p = shade(p, 30)
    z = (max(6, lo + 14) + 3 + h2 - 7) / 2
    if r > 9:
        t = text(str(n), 5.2, .12, 'steel_black').turn(Y, Z, X, (r - .02, 0, (lo + max(6, lo + 14)) / 2))
        p = join(p, t)
    band = lathe([(rb + .02, h2 - 6.5), (rb - .5, h2 - 6.2), (rb - .5, h2 - 4.8), (rb + .02, h2 - 4.5)], segs=24, mat='plastic_orange')
    store.save(f'socket_{n}', join(p, band), (0, 0, 0))


def sockets():
    for n in (8, 9, 10, 12, 13, 14, 17, 19, 21, 22):
        socket(n)


if __name__ == '__main__':
    store.run({'ratchet': ratchet, 'breaker_bar': breaker_bar, 'torque_wrench': torque_wrench, 'impact_wrench': impact_wrench, 'slotted': lambda: screwdriver('slotted'),
               'phillips': lambda: screwdriver('phillips'), 'pliers': pliers, 'filter_wrench': filter_wrench, 'extractor': extractor, 'penetrating_oil': penetrating_oil, 'torch': torch, 'sockets': sockets})
