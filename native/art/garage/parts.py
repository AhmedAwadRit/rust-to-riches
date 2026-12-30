"""Hand tools and small repeated parts, added into bigger builders."""
from kit import *
CHR, STL, DRK = 'chrome', 'steel_bare', 'steel_dark'
def spanner(b, L, m, mat=CHR):
    """Combination spanner along +Z, ring end up, lying in XZ"""
    w = L * .055; r = L * .085; t = max(.004, L * .028); k = m @ R(90, 0, 0)
    b.poly([(-w * .8, -L / 2 + r), (w * .8, -L / 2 + r), (w * .62, 0), (w * .75, L / 2 - r), (-w * .75, L / 2 - r), (-w * .62, 0)], t * .8, (0, 0, 0), mat, bev=.0008, m=k)
    b.lathe([(r * .62, -t / 2), (r, -t / 2), (r, t / 2), (r * .62, t / 2), (r * .62, -t / 2)], (0, L / 2 - r * .4, 0), n=14, mat=mat, bev=.0006, m=k)
    j = r * .62; o = [(-r * .5, -r * .9), (r * .5, -r * .9), (r * 1.05, -r * .1), (r * .95, r * .75), (j, r * .95), (j, 0), (j * .3, -r * .35), (-j * .3, -r * .35), (-j, 0), (-j, r * .95), (-r * .95, r * .75), (-r * 1.05, -r * .1)]
    b.poly([(x, -y) for x, y in o][::-1], t, (0, -L / 2 + r * .55, 0), mat, bev=.0006, rot=(0, 0, -15), m=k)
def driver(b, L, m, c='#b5402f', r=.013):
    b.lathe([(0, 0), (r * .8, 0), (r, .012), (r * .82, .045), (r, .075), (r * .92, .095), (r * .45, .102), (0, .102)], (0, 0, 0), n=10, mat='plastic', col=c, bev=.001, m=m)
    for i in range(6): t = TAU * i / 6; b.box((.003, .003, .05), (r * .93 * math.cos(t), r * .93 * math.sin(t), .055), 'plastic', c, bev=.0006, m=m)
    b.cyl(.0032, L - .1, (0, 0, .102), n=8, mat=CHR, bev=0, base=True, m=m); b.box((.0065, .0018, .012), (0, 0, L - .003), STL, bev=.0004, m=m)
def hammer(b, L, m, ball=True):
    b.box((.026, .017, L), (0, 0, L / 2), 'wood_ply', '#d8b98a', bev=.006, seg=2, taper=(.72, .8), m=m); z = L - .012
    b.lathe([(0, -.05), (.014, -.05), (.0165, -.047), (.0165, -.034), (.011, -.026), (.0125, -.012), (.0125, .012), (.0095, .022), (.012, .03), (.0085, .041), (0, .045)] if ball else [(0, -.055), (.019, -.055), (.02, -.05), (.02, .05), (.019, .055), (0, .055)], (0, 0, z), (1, 0, 0), 14, 'steel_dark', None, .001, m=m)
def pliers(b, L, m, c='#a93a30', nose=.35):
    k = m @ R(90, 0, 0)
    for s_ in (-1, 1):
        kk = k @ S(s_, 1, 1); b.poly([(.002, .0), (.013, .004), (.012, .016), (.004, L * nose), (.0006, L * nose), (.0006, .01)], .009, (0, 0, 0), STL, bev=.0012, m=kk); b.tube([(.005, .004, 0), (.015, -.02, 0), (.022, -.06, 0), (.019, -L * (1 - nose), 0)], .0056, 'rubber' if c is None else 'plastic', c, n=7, m=kk)
    b.cyl(.011, .012, (0, .006, 0), n=14, mat=STL, bev=.001, m=k); b.cyl(.004, .0135, (0, .006, 0), n=8, mat=DRK, bev=0, m=k)
def adjustable(b, L, m):
    k = m @ R(90, 0, 0); b.poly([(-.011, -L * .5), (.011, -L * .5), (.0085, L * .2), (.026, L * .36), (.024, L * .5), (.012, L * .47), (.011, L * .33), (-.008, L * .33), (-.02, L * .40), (-.024, L * .32), (-.0085, L * .2)], .011, (0, 0, 0), CHR, bev=.0015, holes=[circle(.004, 8)] if 0 else (), m=k)
    b.poly([(-.010, L * .345), (.008, L * .345), (-.004, L * .46), (-.016, L * .47)], .009, (-.004, .004, 0), CHR, bev=.001, m=k); b.cyl(.005, .014, (-.002, L * .315, 0), (1, 0, 0), STL, n=8, bev=.0005, m=k)
def hacksaw(b, m):
    k = m @ R(90, 0, 0); b.tube(fillet([(-.15, 0, 0), (-.15, .075, 0), (.15, .075, 0), (.15, 0, 0)], .02), .005, CHR, n=8, m=k); b.box((.31, .012, .0009), (0, 0, 0), DRK, bev=0, m=k); b.poly([(.15, .012), (.175, .02), (.19, .005), (.185, -.07), (.165, -.085), (.15, -.07), (.158, -.02)], .02, (0, 0, 0), 'plastic', '#b5402f', bev=.004, m=k)
def gclamp(b, h, m):
    k = m @ R(90, 0, 0); q = h * .45; b.poly([(0, 0), (q, 0), (q, .016), (.018, .02), (.018, h - .02), (q, h - .016), (q, h), (0, h)], .014, (0, 0, 0), 'cast_iron', '#6d8f9a', bev=.002, m=k); b.cyl(.005, h * .9, (q - .008, h * .12, 0), (0, 1, 0), DRK, n=8, bev=0, m=k); b.cyl(.0028, .06, (q - .008, -h * .28, 0), (1, 0, 0), STL, n=6, bev=0, m=k); b.cyl(.009, .006, (q - .008, h * .58, 0), (0, 1, 0), STL, n=12, bev=.001, m=k)
def socket(b, r, h, at, m=None): b.lathe([(r * .55, 0), (r, 0), (r, h * .6), (r * .86, h * .66), (r * .86, h), (r * .5, h), (r * .5, h * .4), (0, h * .4)], at, n=12, mat=CHR, bev=.0006, m=m)
def ratchet(b, L, m):
    k = m @ R(90, 0, 0); b.cyl(.0065, L * .55, (0, L * .1, 0), (0, 1, 0), CHR, n=10, bev=0, m=k); b.cyl(.0095, L * .42, (0, -L * .27, 0), (0, 1, 0), STL, n=12, bev=.002, m=k); b.poly(rrect(.032, .042, .014), .018, (0, L * .42, 0), CHR, bev=.003, m=k); b.box((.0095, .0095, .012), (0, L * .43, .014), CHR, bev=.0008, m=k); b.cyl(.011, .002, (0, L * .42, -.010), n=14, mat=DRK, bev=0, m=k)
def castor(b, r, at, rot=0, m=None, swivel=True, brake=False):
    k = T(*at) @ R(0, 0, rot); k = m @ k if m is not None else k; w = r * .55
    b.box((min(.07, r * 1.7), min(.08, r * 1.9), .004), (0, 0, r * 2.5), 'steel_galv', bev=.001, m=k); b.cyl(.02, .014, (0, 0, r * 2.5 - .009), mat='steel_galv', n=14, bev=.001, m=k)
    for s_ in (-1, 1): b.poly([(-.016, r * .8), (.016, r * .8), (.022, r * 2.4), (-.022, r * 2.4)] if 0 else [(-r * .3, r * .8), (r * .3, r * .8), (r * .75, r * 2.38), (-r * .3, r * 2.38)], .003, (s_ * (w / 2 + .004), 0, 0), 'steel_galv', bev=.0008, rot=(90, 0, 90), m=k)
    b.lathe([(r * .3, -w / 2), (r * .8, -w / 2), (r, -w * .32), (r, w * .32), (r * .8, w / 2), (r * .3, w / 2)], (0, 0, r), (1, 0, 0), 18, 'rubber', '#8a8a88', .001, m=k); b.cyl(r * .3, w * 1.05, (0, 0, r), (1, 0, 0), STL, n=10, bev=.001, m=k); b.bolt((w / 2 + .006, 0, r), (1, 0, 0), .011, washer=False, m=k)
def gauge(b, at, d, axis, name='gauge_air', m=None, r=.03):
    """round dial; faces -Y or +Y via rot in m"""
    k = T(*at) @ R(0, 0, d); k = m @ k if m is not None else k; b.lathe([(0, 0), (r, 0), (r * 1.06, r * .1), (r * 1.06, r * .55), (r * .95, r * .6)], (0, 0, 0), (0, 1, 0), 20, 'steel_bare', bev=.001, m=k); b.pr(name, w=r * 1.86, at=(0, r * .42, 0), m=k)
def bottle(b, at, w, d, h, c, lab, cap='#2a2a2a', m=None, mat='plastic'):
    k = T(*at) if m is None else m @ T(*at); b.box((w, d, h * .78), (0, 0, 0), mat, c, bev=.012, seg=3, base=True, m=k); b.box((w * .8, d * .8, h * .12), (0, 0, h * .76), mat, c, bev=.014, seg=2, base=True, taper=(.5, .7), m=k); b.cyl(.017, h * .09, (-w * .1, 0, h * .87), mat='plastic', col=cap, n=14, bev=.002, base=True, m=k)
    if lab: b.pr(lab, w=w * .78, at=(0, d / 2 + .0008, h * .37), m=k)
def can(b, at, r, h, lab, c='#b9bcb8', m=None, lid=True, arc=.55, mat='steel_painted'):
    k = T(*at) if m is None else m @ T(*at); b.lathe([(0, 0), (r * .97, 0), (r, .003), (r * .985, .006), (r * .985, h - .008), (r, h - .005), (r, h), (r * .93, h), (r * .92, h - .006), (0, h - .006)], (0, 0, 0), n=20, mat=mat, col=c, bev=.0008, m=k)
    if lab: wrap(b, lab, r * .99, h * .82, h * .5, arc, k)
def wrap(b, name, r, h, zc, arc, m):
    """a label around a can, facing +Y"""
    a = atlas().get(name); x, y, pw, ph, W, H = a; n = 10; vs, fs, us = [], [], []; A = arc * PI
    for j in (0, 1):
        for i in range(n + 1): t = PI / 2 + A * (.5 - i / n) * -1; t = PI / 2 + A * (i / n - .5) * -1; vs.append((r * 1.004 * math.cos(t), r * 1.004 * math.sin(t), zc + h * (j - .5)))
    u0, u1, v0, v1 = x / W, (x + pw) / W, 1 - (y + ph) / H, 1 - y / H
    for i in range(n): fs.append([i + 1, i, n + 1 + i, n + 2 + i]); f = lambda q: u1 + (u0 - u1) * q / n; us += [(f(i + 1), v0), (f(i), v0), (f(i), v1), (f(i + 1), v1)]
    b.raw(vs, fs, us, 'print', None, None, 0, m)
def spray(b, at, c, lab, m=None, cap=True):
    k = T(*at) if m is None else m @ T(*at); b.lathe([(0, 0), (.031, 0), (.033, .003), (.0325, .008), (.0325, .15), (.034, .152), (.03, .166), (.013, .176), (.013, .18), (0, .18)], (0, 0, 0), n=18, mat='steel_painted', col='#d6d6cf', bev=.0008, m=k); wrap(b, lab, .0327, .125, .08, .8, k)
    if cap: b.lathe([(.031, .158), (.0325, .158), (.0325, .198), (.028, .203), (0, .203)], (0, 0, 0), n=18, mat='plastic', col=c, bev=.001, m=k)
    else: b.cyl(.006, .014, (0, 0, .187), mat='plastic', col='#eeeeea', n=8, m=k)
def jar(b, at, r, h, fill, m=None, c='#8d8a80', seed=0):
    """glass jar with small parts in it and a tin lid"""
    k = T(*at) if m is None else m @ T(*at); b.lathe([(0, .002), (r * .9, .002), (r, .008), (r, h * .74), (r * .86, h * .84), (r * .86, h * .88)], (0, 0, 0), n=16, mat='glass_jar', bev=0, m=k); b.lathe([(r * .9, h * .86), (r * .92, h * .86), (r * .92, h), (0, h + .001)], (0, 0, 0), n=16, mat='steel_painted', col=c, bev=.001, m=k)
    b.lathe([(0, .004), (r * .92, .005), (r * .92, h * fill), (r * .5, h * fill * 1.06), (0, h * fill * 1.02)], (0, 0, 0), n=12, mat='steel_rust' if seed % 3 == 1 else 'cast_iron', col=('#8d8578', '#b89a80', '#a09468')[seed % 3], bev=0, m=k); q = random.Random(seed)
    for i in range(12): a, rr = q.random() * TAU, q.random() * r * .75; b.bolt((rr * math.cos(a), rr * math.sin(a), h * fill * 1.02), (q.uniform(-1, 1), q.uniform(-1, 1), q.uniform(-.2, 1)), .009, 'steel_bare' if q.random() < .6 else 'steel_rust', washer=False, m=k)
def carton(b, w, d, h, at=(0, 0, 0), rot=0, lab=None, c='#ffffff', open_=False, m=None, tape=True, seed=0):
    k = T(*at) @ R(0, 0, rot); k = m @ k if m is not None else k; q = random.Random(seed + w * 100); t = .005
    if not open_:
        b.box((w, d, h), (0, 0, 0), 'cardboard', c, bev=.004, base=True, m=k)
        for s_ in (-1, 1): b.box((w - .004, d / 2 - .003, .003), (0, s_ * d / 4, h + .0016), 'cardboard', c, bev=.001, rot=(s_ * q.uniform(.2, 1.4), 0, 0), m=k)
        if tape: b.box((w + .004, .05, .0012), (0, 0, h + .0042), 'paper', '#b79a62', bev=0, m=k); [b.box((.0012, .05, .07), (s_ * (w / 2 + .0008), 0, h - .034), 'paper', '#b79a62', bev=0, m=k) for s_ in (-1, 1)]
    else:
        for s_ in (-1, 1):
            b.box((w, t, h), (0, s_ * (d - t) / 2, 0), 'cardboard', c, bev=.0015, base=True, m=k); b.box((t, d - t, h), (s_ * (w - t) / 2, 0, 0), 'cardboard', c, bev=.0015, base=True, m=k)
            a = q.uniform(25, 70); b.box((w - .01, d / 2, .004), (0, d / 4, 0), 'cardboard', c, bev=.001, m=k @ T(0, s_ * d / 2, h) @ R(0, 0, 0 if s_ > 0 else 180) @ R(a - 30, 0, 0)); a = q.uniform(20, 60); b.box((d / 2, d - .01, .004), (d / 4, 0, 0), 'cardboard', c, bev=.001, m=k @ T(s_ * w / 2, 0, h) @ R(0, 0, 0 if s_ > 0 else 180) @ R(0, a, 0))
        b.box((w - t, d - t, t), (0, 0, t / 2), 'cardboard', c, bev=0, m=k)
    if lab: b.pr(lab, w=min(w * .8, h * 1.3), at=(0, d / 2 + .0012, h * .5), m=k)
def rag(b, at, s=.18, c='#8d3f38', seed=1, m=None, rot=0, h=.03):
    q = random.Random(seed); p = [(q.uniform(0, 6), q.uniform(3, 9), q.uniform(0, 6), q.uniform(3, 9)) for _ in range(4)]; k = T(*at) @ R(0, 0, rot); k = m @ k if m is not None else k
    def fn(u, v):
        x, y = u - .5, v - .5; e = 1 - max(abs(x), abs(y)) * 2; z = sum(math.sin(a + x * f1 * 2) * math.sin(c_ + y * f2 * 2) for a, f1, c_, f2 in p) / 4; r = 1 - .28 * (math.sin(y * 9 + p[0][0]) * .5 + .5); return V((x * s * r, y * s * (1 - .2 * math.sin(x * 11 + p[1][0])), .004 + max(0, z + .62) * h * (.25 + min(1, e * 2.5))))
    b.sheet(fn, 14, 14, 'fabric', c, thick=.002, m=k)
def coil(b, R_, r, turns, at, mat='rope', col=None, axis=(0, 0, 1), n=7, seed=0, m=None, flat=.6, wob=.006):
    """rope or hose lying in a coil"""
    q = random.Random(seed); pts = []; N = 26
    for i in range(int(turns * N) + 1): t = i / N; a = TAU * t; rr = R_ - r * 1.7 * (t * 1.31 % 1.0 if flat else 0) * 2 + q.uniform(-wob, wob); pts.append((rr * math.cos(a), rr * math.sin(a), r + (int(t) % max(1, int(turns * flat) or 1)) * r * 1.75 + q.uniform(-wob, wob) * .3 + (t % 1) * r * .4))
    b.tube(pts, r, mat, col, n=n, m=(m if m is not None else M.Identity(4)) @ T(*at) @ aim(axis))
def tarp_drop(fn_top, W, D, nu, nv, z_floor=.01, seed=0, flare=.12, fold=.05, freq=9):
    """Cloth laid over a height function: hangs from the edge, folds on the way down."""
    q = random.Random(seed); ph = [q.uniform(0, 6.28) for _ in range(4)]
    def fn(u, v):
        x, y = (u - .5) * W, (v - .5) * D; z, ex, ey, over = fn_top(x, y); a = math.atan2(y - ey, x - ex) if over > 0 else 0.; per = x * 1.0 + y * 1.0
        if over > 0:
            f = min(1, over * 3); w = fold * f * math.sin(per * freq + ph[0]) + fold * .5 * f * math.sin(per * freq * 2.3 + ph[1]); d = over * flare + w + .02; zz = max(z_floor, z - over * (1 - flare * .3)); extra = max(0., over * (1 - flare * .3) - (z - z_floor)); d += extra * .9; return V((ex + math.cos(a) * d, ey + math.sin(a) * d, zz + (abs(math.sin(per * 14 + ph[2])) * .02 if zz <= z_floor else 0)))
        return V((x, y, z + .006 * math.sin(x * 13 + ph[2]) * math.sin(y * 11 + ph[3])))
    return fn
