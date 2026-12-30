"""Chassis pieces of a car with the engine and gearbox at the back axle: semi-trailing arms, halfshafts at any angle, dampers, rails, crossmembers, silencer, tank in the nose.
Everything takes its places as arguments; the car's own stages file says where things go. Right side, meters. Struts, arms, rack and tie rods of the front come from common_fwd."""
from common_wheels import *
from common_fwd import strut, bush, arm_front, bellows, rack, tie_rod, clamp, hanger, pressed
from car import *
from kit import *
BK = 'steel_black'
def out_of(m, c, w=(1, 1, 1)):
    """Turns every patch of a small closed body away from its middle c."""
    for q in m.p:
        x = q['P'][q['F']]; n = np.cross(x[:, 1] - x[:, 0], x[:, -1] - x[:, 0])
        if (n * (x.mean(1) - A(c)) * A(w)).sum() < 0: q['F'] = turned(q['F']); q['UV'] = turned(q['UV']); q['N'] = None if q['N'] is None else turned(q['N'])
    return m
def box_sweep(m, P, w, h, r=.006, up=(0, 0, 1), mat=BK, scale=None, caps=True):
    """Boxed steel section along a path: w wide, h high."""
    return sweep(m, P, rpoly([(-w / 2, -h / 2, r), (w / 2, -h / 2, r), (w / 2, h / 2, r), (-w / 2, h / 2, r)], .1, arc=2), V(*up), mat=mat, scale=scale, caps=caps, ang=50)
def semi_arm(po, pi, hub, spring, shock):
    """Semi-trailing arm: two boxed legs from the body pivots po (outer) and pi (inner) to the bearing housing at hub, a web between them, spring seat and damper ear."""
    m = MB(); h = V(hub[0] - .066, hub[1], hub[2]); a = smooth_path([po + V(0, -.012, 0), lerp(po, h, .5) + V(.004, 0, .006), h + V(.004, .040, .004)], n=9); b = smooth_path([pi + V(.004, -.014, 0), lerp(pi, h, .5) + V(.010, .008, .008), h + V(-.016, .030, .002)], n=11)
    box_sweep(m, a, .042, .056, .010, scale=W_(.85, 1.1, 9)); box_sweep(m, b, .040, .052, .010, scale=W_(.85, 1.1, 11))
    # web between the legs
    k = 7; G = np.stack([lerp(a[np.linspace(1, 7, k).astype(int)], b[np.linspace(2, 9, k).astype(int)], t) + V(0, 0, .012 * math.sin(t * math.pi)) for t in (.06, .35, .65, .94)], 1); sheet(m, G, V(0, 0, 1), .004, BK)
    lathe(m, [(0, -.052), (.040, -.052), (.0445, -.046), (.0445, .006), (.0400, .012), (0, .012)], 24, wm(h), 'cast_iron')
    for p in (po, pi): bush(m, xf(p, unit(po - pi)), .021, .052)
    c = V(spring[0], spring[1], spring[2]); lathe(m, [(0, -.010), (.050, -.010), (.0585, -.006), (.0600, .004), (.0570, .0045), (.0500, -.002), (.030, -.002), (.026, .008), (0, .009)], 26, xf(c), BK); box_sweep(m, [c + V(.0, 0, -.014), lerp(c, h, .55) + V(0, 0, -.010), h + V(-.01, .02, 0)], .050, .020, .004)
    q = V(*shock); box_sweep(m, [h + V(-.008, -.030, .0), lerp(h, q, .6), q + V(-.018, .006, 0)], .030, .036, .006); rbox(m, q + V(-.018, 0, 0), (.007, .036, .044), .003, 1, None, BK); lathe(m, [(.0055, -.02), (.0055, .024), (0, .025)], 10, xf(q, (1, 0, 0)), 'steel_zinc'); return m
W_ = np.linspace
def halfshaft(p0, p1, r=(.045, .044)):
    """Driveshaft from the gearbox flange p0 to the wheel p1, joints at both ends. Joint bodies lie across the car, the shaft goes straight between them."""
    m = MB(); X0, X1 = xf(p0, (1, 0, 0)), xf(p1, (-1, 0, 0)); lathe(m, [(0, 0), (r[0], 0), (r[0], .007), (.038, .009), (.038, .034), (.034, .040), (0, .040)], 24, X0, 'steel_bare'); lathe(m, [(0, 0), (.026, 0), (.030, .004), (r[1], .010), (r[1], .036), (.036, .043), (0, .043)], 24, X1, 'steel_bare')
    for i in range(6): a = i * math.pi / 3; hexhead(m, X0 @ xf((.0415 * math.cos(a) * .94, .0415 * math.sin(a) * .94, .007)), .008, .005, 'steel_zinc', False)
    a, b = p0 + V(.040, 0, 0), p1 - V(.043, 0, 0); d = unit(b - a); L = np.linalg.norm(b - a); M, N_ = xf(a, d), xf(b, -d); s = min(.082, L * .27); lathe(m, bellows(.037, .0150, s, 5), 20, M, 'rubber'); lathe(m, bellows(.036, .0150, s, 5), 20, N_, 'rubber'); lathe(m, [(.0125, s - .012), (.0125, L - s + .012)], 14, M, 'steel_bare')
    for Q_, x, rr in ((M, .006, .0385), (M, s - .006, .0168), (N_, .006, .0375), (N_, s - .006, .0168)): solid(m, [(rr - .001, -.004), (rr + .001, -.004), (rr + .001, .004), (rr - .001, .004)], 18, Q_ @ xf((0, 0, x)), 'steel_zinc')
    return m
def damper(lo, hi, r=.0200, top_pin=True):
    """Telescopic damper with an eye below and a stud (or an eye) above."""
    m = MB(); d = hi - lo; L = np.linalg.norm(d); M = xf(lo, d); k = L * .50; bush(m, xf(lo, (1, 0, 0)), .013, .030); lathe(m, [(0, .012), (r * .85, .012), (r, .017), (r, k), (r + .0040, k + .001), (r + .0040, L - .045), (r + .001, L - .040), (.010, L - .039)], 18, M, BK); lathe(m, [(.0055, L - .040), (.0055, L + (.026 if top_pin else -.012)), (0, L + (.027 if top_pin else -.011))], 8, M, 'chrome')
    if top_pin: lathe(m, [(.008, L - .024), (.0180, L - .022), (.0195, L - .012), (.0160, L - .003), (0, L - .003)], 14, M, 'rubber')
    else: bush(m, xf(hi, (1, 0, 0)), .013, .030)
    return m
def rail_(path, w=.056, h=.052, t=.002, mat='paint_under', flange=.014, scale=None):
    """Open channel under the floor with welding flanges, seen from outside and below."""
    m = MB(); q = [(-w / 2 - flange, h), (-w / 2, h), (-w / 2, .010, .008), (-w / 2 + .008, 0, .006), (w / 2 - .008, 0, .006), (w / 2, .010, .008), (w / 2, h), (w / 2 + flange, h)]; pr = rpoly(q, .1, closed=False, arc=2); P = smooth_path(path, .06); g = MB(); sweep(g, P, pr[::-1], V(0, 0, 1), cprof=False, caps=False, mat=mat, ang=40, scale=scale)
    for f in g.p: face(f, V(0, 0, -1))
    m.join(g); m.join(g_back(g, t, mat)); return m
def g_back(g, t, mat):
    b = MB(); b.p = [dict(q, mat=mat) for q in g.p]
    for q in b.p: n = corner_normals(q['P'], q['F'], 180); z = np.zeros_like(q['P']); np.add.at(z, q['F'].ravel(), n.reshape(-1, 3)); q['P'] = q['P'] - unit(z) * t; q['N'] = None
    return b.flip()
def silencer(c, L, rx, rz, axis=1, mat='exhaust_steel'):
    """Drum with rolled seams along y (axis 1) or x (axis 0), c its middle, L its length."""
    m = MB(); t = np.arange(28) / 28 * 2 * np.pi; e = .85; s = lambda k: (np.sign(np.cos(t)) * np.abs(np.cos(t)) ** e * k * rx, np.sign(np.sin(t)) * np.abs(np.sin(t)) ** e * k * rz); h = L / 2; ys = [(h, .20), (h - .004, .62), (h - .013, .95), (h - .020, 1.03), (h - .026, 1.03), (h - .032, .98), (-h + .032, .98), (-h + .026, 1.03), (-h + .020, 1.03), (-h + .013, .95), (-h + .004, .62), (-h, .20)]
    G = np.stack([np.stack([s(k)[0], 0 * t + y, s(k)[1]], 1) for y, k in ys], 1); G = G if axis == 1 else G[..., [1, 0, 2]]; g = MB(); grid(g, G + A(c), cu=True, mat=mat, ang=34); return m.join(out_of(g, c, (axis != 0, axis != 1, 1)))
def flange2(m, M, r, d=.036, t=.009, mat='exhaust_steel'):
    """Two-bolt flange with its middle at M, plate toward +z."""
    plate(m, rpoly([(-d - .013, -.012, .012), (0, -r - .013, .02), (d + .013, -.012, .012), (d + .013, .012, .012), (0, r + .013, .02), (-d - .013, .012, .012)], .1), t, [circle2((0, 0), r, 16), circle2((-d, 0), .0045, 8), circle2((d, 0), .0045, 8)], M, .001, mat); return m
def pipe_end(m, P, r, mat='exhaust_steel'):
    """Hollow, sooty mouth at the end of a tail pipe."""
    T, _, _ = frames(P); q = MB(); tube(q, P[-4:], r - .0017, 14, 'soot', caps=False); q.flip(); m.join(q); g = MB(); lathe(g, [(r, 0), (r - .0017, 0)], 14, xf(P[-1], T[-1]), mat); face(g.p[0], T[-1]); m.join(g); lathe(g := MB(), [(r - .0016, 0), (0, 0)], 14, xf(P[-4], T[-4]), 'soot'); face(g.p[0], T[-1]); m.join(g); return m
def tank_box(c, hx, hy, hz, mat='tank_steel'):
    """Fuel tank of two pressed halves with a seam all round and ribs, c its middle."""
    m = MB(); t = np.arange(40) / 40 * 2 * np.pi; k = 7; cx = np.sign(np.cos(t)) * np.abs(np.cos(t)) ** (2 / k); cy = np.sign(np.sin(t)) * np.abs(np.sin(t)) ** (2 / k); L = [(-1, 0), (-1, .80), (-.95, .93), (-.80, .985), (-.05, 1.0), (-.035, 1.055), (.0, 1.055), (.02, 1.0), (.80, .985), (.95, .93), (1, .80), (1, 0)]
    lim = lambda s, h: 1 - (1 - min(s, 1)) * min(.08 / h, .8) if s > .5 else s; f = lambda s, h: (s if s <= .5 else (1 - (1 - s) * .10 / h if s < 1 else 1 + (s - 1) * .12 / h)); G = np.stack([np.stack([c[0] + cx * hx * f(s, hx), c[1] + cy * hy * f(s, hy), 0 * t + c[2] + z * hz], 1) for z, s in L], 1); grid(m, G, cu=True, mat=mat, ang=40); return out_of(m, c)
