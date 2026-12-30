"""Wiring, pipes, plywood linings and the small wall devices.   blender ... --python build_services.py"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *; from parts import *; from plan import *
ZN = '#b9bab4'; q = random.Random(21); yb, xl, xr, yf = YI, -XI, XI, -YI; CF = 4.57   # wall faces; inner face of the columns
def ply(b, p, d, n, L, z0, z1):
    """boards screwed over the rails: p start on the wall, d along, n into the room"""
    d, n = V(d), V(n); a = math.degrees(math.atan2(d.y, d.x)); x = 0; i = 0
    while x < L - .02:
        w = min(1.22, L - x); m = T(*(V(p) + d * (x + w / 2) + n * .009)) @ R(0, 0, a); c = ['#d2bd96', '#c4b08e', '#dac6a0', '#bca782'][(i + int(L * 7)) % 4]; b.box((w - .004, .018, z1 - z0), (0, 0, (z0 + z1) / 2), 'wood_ply', c, bev=.0018, m=m); s_ = -1 if (d.cross(n)).z > 0 else 1
        for zz in (z0 + .05, (z0 + z1) / 2, z1 - .06): [b.screw((sx * (w / 2 - .05), -s_ * .0095, zz), (0, -s_, 0), r=.005, m=m) for sx in (-1, 0, 1)]
        x += w; i += 1
def conduit(b, pts, r=.0125, clip=.9, n=None, col_=ZN, mat='steel_galv', bend=.07):
    pts = [V(p) for p in pts]; b.tube(fillet(pts, bend, 5), r, mat, col_, n=9)
    for a, c in zip(pts, pts[1:]):
        L = (c - a).length; d = (c - a).normalized(); k = int(L / clip)
        for i in range(k): p = a + d * (L * (i + .5) / k); b.lathe([(r, -.009), (r + .003, -.009), (r + .003, .009), (r, .009)], p, d, 10, 'steel_bare', bev=0)
        if L > 2.8: p = a + d * L * .37; b.lathe([(r, -.03), (r + .0035, -.028), (r + .0035, .028), (r, .03)], p, d, 10, 'steel_galv', ZN, bev=0)
def jbox(b, p, n=(0, 1, 0), r=.034): b.lathe([(0, 0), (r, 0), (r, .035), (r + .003, .036), (r + .003, .042), (0, .044)], p, n, 18, 'steel_galv', ZN, .0015); k = aim(V(n)); [b.screw(V(p) + (k @ V((s_ * r * .7, 0, .0435))) - (k @ V((0, 0, 0))), n, r=.0035) for s_ in (-1, 1)]
def outlet(b, p, rz=0, double=True, sw=False):
    m = T(*p) @ R(0, 0, rz); w = .146 if double else .086; b.box((w, .034, .086), (0, .017, 0), 'steel_galv', ZN, bev=.004, m=m); b.box((w, .006, .088), (0, .037, 0), 'plastic', '#dcd6c2', bev=.003, seg=2, m=m)
    for x in ((-.036, .036) if double else (0,)):
        [b.box((sx, .001, sz), (x + dx, .0405, dz), 'rubber', '#101010', bev=0, m=m) for dx, dz, sx, sz in ((-.009, -.006, .003, .012), (.009, -.006, .003, .012))]; b.cyl(.003, .001, (x, .0405, .012), (0, 1, 0), 'rubber', '#101010', n=8, bev=0, m=m)
    [b.screw((s_ * (w / 2 - .012), .0405, 0), r=.003, m=m) for s_ in (-1, 1)] if double else [b.screw((0, .0405, s_ * .034), r=.003, m=m) for s_ in (-1, 1)]
def services():
    reset(); root = empty('services'); b = B('linings', 41)
    ply(b, (-6.95, yb, 0), (1, 0, 0), (0, -1, 0), 3.80, 1.21, 2.43); ply(b, (xl, .95, 0), (0, 1, 0), (1, 0, 0), 2.44, 1.21, 2.43); ply(b, (1.62, yb, 0), (1, 0, 0), (0, -1, 0), 2.44, 1.21, 2.43); ply(b, (xr, -3.5, 0), (0, 1, 0), (-1, 0, 0), 2.44, 1.21, 2.43); ply(b, (7.0, yf, 0), (1, 0, 0), (0, 1, 0), .5, 1.21, 2.10)
    b.done(parent=root, rays=14, dist=.2)
    b = B('conduit', 42); Zt = 4.42; yt = -CF + .02; bx = 7.22; by = yf + .018
    # board: meter above, consumer unit below
    b.box((.26, .10, .34), (bx, by + .05, 1.48), 'steel_painted', '#8b918c', bev=.006, seg=2); b.box((.22, .006, .19), (bx, by + .103, 1.50), 'steel_painted', '#8b918c', bev=.003); b.box((.17, .012, .055), (bx, by + .104, 1.48), 'plastic', '#2b2c2c', bev=.002)
    for i in range(7): b.box((.012, .014, .024), (bx - .066 + i * .022, by + .114, 1.482 + (.006 if i != 4 else -.008)), 'plastic', '#e0dac8' if i else '#b5402f', bev=.002)
    b.pr('sign_volt', w=.07, at=(bx - .06, by + .1065, 1.375)); b.box((.17, .12, .2), (bx, by + .06, 1.86), 'steel_painted', '#6d7472', bev=.01, seg=2); b.lathe([(0, 0), (.062, 0), (.066, .006), (.066, .05), (.055, .066), (0, .07)], (bx, by + .11, 1.885), (0, 1, 0), 24, 'glass_jar', bev=0); b.pr('meter', w=.095, at=(bx, by + .135, 1.885))
    conduit(b, [(bx, by + .03, 1.96), (bx, by + .03, Zt - .03), (bx, by + .03, Zt)], .016); conduit(b, [(bx, by + .05, 1.65), (bx, by + .05, 1.76)], .016)
    for dz, off in ((0, 0), (.045, .02)): conduit(b, [(bx - .05 - off, by + .03, 1.64), (bx - .05 - off, by + .03, Zt + dz), (bx - .05 - off, yt, Zt + dz), (-7.36 if not off else -5.2, yt, Zt + dz)], bend=.09)
    for x in (5.72, -2.94): jbox(b, (x, yt + .012, Zt - .02)); conduit(b, [(x, yt + .02, Zt - .05), (x, yt + .02 if x < 0 else yt + .02, 4.0), (x, yt + .02 if x < 0 else yf + .022, 3.86), (x, yt + .02 if x < 0 else yf + .022, 1.62 if x < 0 else 1.40)], bend=.06)
    for x, y0, ys in ((-5.2, yt, (-1.9, 1.2)), (-.8, yt, (-.4,)), (3.0, yt, (.4,))):   # along the roof steel to the lamps
        ry = lambda y: steel_z(y) - .16; pts = [(x, yt, Zt + .02), (x, yt + .12, Zt + .12)] + [(x, y, ry(y)) for y in ([-3.6, -2.0] if ys[-1] < 0 else [-3.6, -.05] + ([ys[-1]] if ys[-1] > .1 else []))]; conduit(b, pts, bend=.05)
        jbox(b, (x, yt + .012, Zt + .01))
        for y in ys: b.tube([(x + .05, y, ry(y) - .02), (x + .08, y + .02, 4.5), (x + .02, y, 4.14)], .004, 'rubber', '#c9c5b8', n=5); jbox(b, (x + .02, y, ry(y) + .02), (0, 0, -1))
    # down the left wall to the bench
    lx = xl + .105; conduit(b, [(-7.36, yt, Zt), (-7.36, CF - .04, Zt), (-7.36, yb - .1, Zt), (-7.0, yb - .1, Zt), (-7.0, yb - .1, 2.55), (-7.0, yb - .032, 2.44), (-7.0, yb - .032, 2.36)], bend=.06); jbox(b, (-7.0, yb - .018, 2.33), (0, -1, 0))
    conduit(b, [(-6.96, yb - .032, 2.33), (-3.9, yb - .032, 2.33), (-3.9, yb - .032, 1.55)], bend=.05); jbox(b, (-5.2, yb - .018, 2.33), (0, -1, 0)); outlet(b, (-3.9, yb - .018, 1.50), 180); outlet(b, (-6.62, yb - .018, 1.30), 180); conduit(b, [(-6.62, yb - .032, 2.32), (-6.62, yb - .032, 1.35)], bend=.03)
    jbox(b, (-6.62, yb - .018, 2.33), (0, -1, 0)); outlet(b, (xl + .018, 3.28, 1.36), -90, False); conduit(b, [(-7.05, yb - .032, 2.33), (xl + .034, yb - .032, 2.33), (xl + .034, 3.28, 2.33), (xl + .034, 3.28, 1.42)], bend=.05)
    b.tube(fillet([(-5.2, yb - .05, 2.33), (-5.2, yb - .06, 2.40), (-5.16, yb - .03, 2.46)], .03), .005, 'rubber', n=6); b.done(parent=root, rays=12, dist=.15)
    p = B('pipes', 43); cu = '#c98f6a'; wx = xl + .03
    for i, y in enumerate((1.46, 1.64)): conduit(p, [(wx - .012 + 0, y, 2.0), (wx + .0, y, 2.24 + i * .05), (wx, 4.40, 2.24 + i * .05), (wx, 4.40 , .20 - i * .05), (wx, 4.4, .02)] if 0 else [(wx, y, 1.98), (wx, y, 2.12 + i * .05), (wx, 4.36 + i * .05, 2.12 + i * .05), (wx, 4.36 + i * .05, .0)], .0085, .8, None, cu, 'steel_bare', .035)
    p.cyl(.02, .05, (wx, 4.36, .55), mat='steel_bare', col='#c9a35a', n=12); p.torus(.024, .004, (wx + .045, 4.36, .55), (1, 0, 0), 'steel_painted', '#9a3c32', n=16, k=6); p.cyl(.006, .05, (wx + .025, 4.36, .55), (1, 0, 0), 'steel_bare', '#c9a35a', n=8)
    p.lathe([(.009, 0), (.03, 0), (.028, .006), (.009, .009)], (wx, 4.36, 0), n=16, mat='steel_painted', col='#dedace', bev=0) ; ab = '#4f6f86'   # compressed air, painted blue
    conduit(p, [(-7.05, 3.98, .66), (-7.05, 3.98, 1.02), (xl + .035, 3.98, 1.02), (xl + .035, 3.98, 1.92), (xl + .035, 3.12, 1.92), (xl + .035, 3.0, 1.92)], .0125, .7, None, ab, 'steel_painted', .05); p.box((.05, .05, .09), (xl + .045, 3.98, 1.40), 'alloy_cast', bev=.006); p.lathe([(0, -.10), (.022, -.09), (.026, 0), (.026, .02), (0, .02)], (xl + .045, 3.98, 1.34), n=14, mat='glass_jar', bev=0); gauge(p, (xl + .075, 3.98, 1.43), -90, None, 'gauge_small', r=.022)
    b2 = p; b2.done(parent=root, rays=12, dist=.15); out(root, 'services')
def light_switch():
    r = empty('light_switch'); b = B('switch'); b.box((.086, .034, .13), (0, .017, 0), 'steel_galv', ZN, bev=.004); b.box((.09, .006, .134), (0, .037, 0), 'plastic', '#dcd6c2', bev=.003, seg=2); b.box((.10, .0006, .10), (0, .0341, -.005), 'plastic', '#6a5c48', bev=0) if 0 else None; [b.screw((0, .0405, z), r=.003) for z in (-.055, .055)]; b.done(parent=r, dist=.06); l = B('rocker'); l.box((.026, .012, .046), (0, .002, 0), 'plastic', '#e6e0cc', bev=.003, seg=2); l.done((0, .040, 0), rot=(6, 0, 0), parent=r, name='hinge_switch'); col((.13, .08, .18), (0, .03, 0), r, base=False); out(r, 'light_switch')
def shutter_control():
    r = empty('shutter_control'); b = B('control'); b.box((.09, .06, .20), (0, .03, 0), 'steel_painted', '#c9a23a', bev=.008, seg=2); b.box((.094, .003, .203), (0, .045, 0), 'rubber', '#3a3a3a', bev=0)
    for z, c in ((.06, '#5d8a68'), (0, '#a33a2c'), (-.06, '#dcd6c2')): b.lathe([(0, 0), (.019, 0), (.019, .006), (.016, .009), (0, .009)], (0, .06, z), (0, 1, 0), 20, 'chrome', bev=.001); b.lathe([(0, .0), (.013, 0), (.013, .007 if z else .014), (0, .009 if z else .017)], (0, .068, z), (0, 1, 0), 18, 'plastic', c, bev=.0015)
    b.done(parent=r, dist=.06); col((.14, .11, .25), (0, .04, 0), r, base=False); out(r, 'shutter_control')
def wall_lamp():
    """outdoor gooseneck. Back at y = 0; the bulb sits at (0, .52, .02)"""
    r = empty('wall_lamp'); b = B('lamp'); C = '#33564a'; b.lathe([(0, 0), (.06, 0), (.06, .012), (.03, .03), (0, .03)], (0, 0, 0), (0, 1, 0), 22, 'steel_painted', C); b.tube(fillet([(0, .02, 0), (0, .18, .03), (0, .34, .24), (0, .52, .24), (0, .52, .10)], .12, 7), .013, 'steel_painted', C, n=10); b.lathe([(.02, .12), (.045, .11), (.055, .08), (.16, .03), (.21, -.01), (.214, -.01), (.165, .036), (.06, .088), (.048, .118), (.02, .13)][::-1], (0, .52, 0), n=32, mat='steel_painted', col=C, bev=0); b.lathe([(.02, .09), (.05, .075), (.155, .027), (.205, -.009)], (0, .52, 0), n=32, mat='steel_painted', col='#ece8da', bev=0); b.done(parent=r, dist=.2)
    l = B('light_bulb'); l.ball(.032, (0, .52, .035), 'lamp_sodium', n=14, sq=1.3); l.done(parent=r, name='light_wall_bulb', ao=False); out(r, 'wall_lamp')
total = 0
def out(o, n): global total; total += export(o, f'{OUT}/shell/{n}.glb'); save('shell_' + n)
for f in (services, light_switch, shutter_control, wall_lamp): reset(); f()
print('TOTAL', total)
