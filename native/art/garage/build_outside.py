"""The ground in front, the sign board, gutters and just enough coast to look at. The town team extends this.   blender ... --python build_outside.py"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *; from parts import *; from plan import *
F = lambda z: -z - YO     # garage.tscn z (road side +) to building y
total = 0
def out(o, n): global total; total += export(o, f'{OUT}/shell/{n}.glb'); save('shell_' + n)
HX = 46.
def strip(b, x0, x1, za, ha, zb, hb, mat, col_=None, nx=40, nz=6, noise=.0, seed=1, grime=0.):
    """ground between two z lines, uv in meters"""
    q = random.Random(seed); p = [q.uniform(0, 6) for _ in range(4)]
    def f(u, v): x = x0 + (x1 - x0) * u; z = zb + (za - zb) * v; h = hb + (ha - hb) * v + noise * math.sin(x * .7 + p[0]) * math.sin(z * .9 + p[1]) * min(1, v * 6, (1 - v) * 6); return V((x, F(z), h))
    b.sheet(f, nx, nz, mat, col_, grime=grime)
def ground():
    reset(); r = empty('ground'); b = B('ground', 81); q = random.Random(5); n = 12
    for i in range(6):          # apron in poured bays with open joints
        for j in range(3):
            x0, x1 = -7.8 + i * 2.6 + .006, -5.2 + i * 2.6 - .006; z0, z1 = .02 + j * 3.66, .02 + (j + 1) * 3.66 - .012; h0, h1 = -.25 * z0 / 11, -.25 * z1 / 11; g = q.uniform(.86, 1.); dh = q.uniform(-.004, .004)
            b.sheet(lambda u, v: V((x0 + (x1 - x0) * u, F(z1 + (z0 - z1) * v), h1 + (h0 - h1) * v + dh)), 8, 10, 'concrete_out', (g, g * .985, g * .96), thick=.05, wear_edge=.8, wearf=lambda u, v: .3 * math.exp(-((u * 2.6 + x0 + 5.2) % 4.4 - 2.2) ** 2 * 2))
    b.box((15.62, 11., .02), (0, F(5.51), -.17), 'concrete_out', '#4a453c', bev=0, rot=(1.302, 0, 0), grime=.5)
    strip(b, -HX, -7.8, -30, .0, 11, -.06, 'gravel', None, 30, 30, .05, 2); strip(b, 7.8, HX, -30, .0, 11, -.06, 'gravel', None, 30, 30, .05, 3); strip(b, -7.85, 7.85, -30, .0, -9.98, -.03, 'gravel', None, 12, 16, .03, 4)
    for z0, z1 in ((11., 13.), (21., 23.)):   # sidewalks: slabs 1.2 m, curb stones 0.9 m
        rise = -.25 if z0 < 15 else -.25
        for i in range(int(2 * HX / 1.2)):
            x = -HX + i * 1.2; low = z0 < 15 and -8.4 < x < 7.6; h = -.255 if low else -.12; g = q.uniform(.80, 1.); ln = 1.80; z = z0 + (0.05 + ln / 2 if z0 < 15 else .15 + ln / 2)
            for k in (0, 1): b.box((1.192, ln / 2 - .008, .06), (x + .6, F(z - ln / 4 + k * ln / 2), h - .03 + q.uniform(-.004, .004)), 'concrete_out', (g, g * .99, g * .97), bev=.006, rot=(q.uniform(-.3, .3), q.uniform(-.2, .2), 0))
        for i in range(int(2 * HX / .9)): x = -HX + i * .9; low = z0 < 15 and -8.6 < x < 7.7; h = -.225 if low else -.12; g = q.uniform(.75, .95); zc = 12.92 if z0 < 15 else 21.08; b.box((.892, .15, .30), (x + .45, F(zc), h - .15), 'concrete_out', (g, g, g * .98), bev=.014, seg=2)
    def road(u, v): x = -HX + 2 * HX * u; z = 21.0 + (13.0 - 21.0) * v; w = abs(z - 17) / 4; return V((x, F(z), -.25 - .07 * w * w + .008 * math.sin(x * .5) * math.sin(z * 1.3)))
    b.sheet(road, 70, 16, 'asphalt', None, wearf=lambda u, v: .55 * (math.exp(-((v * 8 - 1.3) ** 2) * 5) + math.exp(-((v * 8 - 3.0) ** 2) * 5) + math.exp(-((v * 8 - 5.0) ** 2) * 5) + math.exp(-((v * 8 - 6.7) ** 2) * 5)))
    for i in range(int(2 * HX / 6)): b.box((2.4, .11, .003), (-HX + 2 + i * 6, F(17), -.2475), 'steel_painted', '#b9b39c', bev=0, wear=1.)
    for z in (13.35, 20.65): b.box((2 * HX, .10, .003), (0, F(z), -.3085 + .012), 'steel_painted', '#a9a38c', bev=0) if 0 else None
    for x in (-19., 12.): b.box((.62, .42, .02), (x, F(13.3), -.302), 'cast_iron', bev=.004); [b.box((.03, .34, .012), (x - .24 + k * .08, F(13.3), -.293), 'cast_iron', bev=.002) for k in range(7)]; b.lathe([(0, 0), (.30, 0), (.31, -.01)], (x + 5, F(15.8), -.247), n=30, mat='cast_iron', bev=0)
    for x, z, w, d in ((-9, 15.5, 2.6, 1.1), (4.5, 18.6, 4.2, .9), (22, 16.1, 3.1, 1.4)): b.box((w, d, .008), (x, F(z), -.262 + .012), 'asphalt', '#6d6d70', bev=.003)   # repairs
    strip(b, -HX, HX, 23, -.13, 46.6, -.15, 'gravel', '#c9c6bd', 60, 24, .04, 7); b.done(parent=r, ao=False); c = lambda s_, a: col(s_, a, r, name='ground')
    col((2 * HX, 11, .3), (0, F(5.5), -.42), r, rot=(1.302, 0, 0), name='apron'); c((2 * HX, 36, .3), (0, F(29), -.56)); [c((HX - 7.8, 41, .3), (sx * (HX + 7.8) / 2, F(-9.5), -.33)) for sx in (-1, 1)]; c((15.6, 20, .3), (0, F(-20), -.32)); c((2 * HX, 2., .2), (0, F(22), -.32)); c((HX - 8.4, 2, .2), (-(HX + 8.4) / 2, F(12), -.32)); c((HX - 7.7, 2, .2), ((HX + 7.7) / 2, F(12), -.32)); out(r, 'ground')
def coast():
    reset(); r = empty('coast'); b = B('quay', 82); q = random.Random(8)
    for i in range(int(2 * HX / 2)):   # granite cope and sea wall
        x = -HX + i * 2; g = q.uniform(.68, .9); b.box((1.985, .60, .45), (x + 1, F(46.9), -.15), 'concrete_out', (g, g * .99, g * .95), bev=.025, seg=2, base=False); b.box((1.99, .4, 3.4), (x + 1, F(47.0), -2.0), 'concrete_out', (g * .6, g * .62, g * .55), bev=.02)
    for i in range(8): x = -40 + i * 11.4; b.lathe([(0, 0), (.20, 0), (.20, .05), (.12, .09), (.11, .30), (.19, .36), (.20, .44), (.15, .50), (0, .52)], (x, F(46.6), .07), n=20, mat='cast_iron', col='#3a3a38', bev=.006)
    for i in range(23): x = -HX + 1 + i * 4; b.box((.12, .12, 1.0), (x, F(45.4), -.15), 'steel_painted', '#a9ada6', bev=.006, base=True) if not 8 < i < 12 else None
    for z in (.35, .72): b.tube([(-HX + 1, F(45.4), z - .02), (-HX + 1 + 32, F(45.4), z - .02)], .024, 'steel_painted', '#a9ada6', n=8); b.tube([(3, F(45.4), z - .02), (HX - 1, F(45.4), z - .02)], .024, 'steel_painted', '#a9ada6', n=8)
    b.done(parent=r, ao=False); f = B('far', 83)   # far shore, breakwater with the harbor light, cranes: flat color, fog does the rest
    def ridge(x0, x1, y, h, seed, n=60):
        p = random.Random(seed); ph = [p.uniform(0, 6) for _ in range(5)]; f.sheet(lambda u, v: V((x0 + (x1 - x0) * u, y - 6 * v, -3 + v * h * max(.05, math.sin(PI * u) ** .5 * (.6 + .22 * math.sin(u * 9 + ph[0]) + .12 * math.sin(u * 23 + ph[1]) + .05 * math.sin(u * 61 + ph[2]))))), n, 2, 'far', None)
    ridge(-900, -120, F(820), 74, 1); ridge(160, 1100, F(900), 96, 2); ridge(-420, 380, F(1150), 60, 3)
    for i in range(60): x = -118 + i * 1.5; s_ = q.uniform(.9, 1.7); f.box((s_, s_ * 1.2, s_), (x, F(97.5 + q.uniform(-1.4, 1.4)), -3.1 + q.uniform(.6, 1.7)), 'concrete_out', '#6d6a62', bev=.1, rot=(q.uniform(-30, 30), q.uniform(-30, 30), q.uniform(0, 90)))
    f.lathe([(0, 0), (1.5, 0), (1.45, .5), (1.05, .7), (.85, 6.6), (1.25, 6.8), (1.25, 7.0), (0, 7.0)], (-42, F(98), -1.2), n=20, mat='steel_painted', col='#d2cdbf', bev=0); f.lathe([(.86, 2.6), (.97, 2.6), (.94, 4.4), (.84, 4.4)][1:3], (-42, F(98), -1.2), n=20, mat='steel_painted', col='#a5482c', bev=0); f.lathe([(0, 7), (.6, 7), (.6, 8.2), (.75, 8.25), (0, 8.9)], (-42, F(98), -1.2), n=14, mat='steel_painted', col='#3a4a44', bev=0)
    for x, z, s_ in ((150, 330, 1), (186, 340, 1.1)):   # cranes on the far quay
        y = F(z); c = '#8d938e'
        for dx in (-5, 5):
            for dy in (-6, 6): f.box((.9, .9, 26 * s_), (x + dx, y + dy, -2), 'far', c, bev=0, base=True)
        f.box((12, 14, 2), (x, y, 24 * s_), 'far', c, bev=0); f.box((1.4, 1.6, 40), (x, y + 2, 34 * s_), 'far', c, bev=0, rot=(-52, 0, 0)); f.box((1.2, 1.2, 14), (x, y - 5, 31 * s_), 'far', c, bev=0)
    f.done(parent=r, ao=False); s = B('sea', 84); s.sheet(lambda u, v: V(((u - .5) * 3200, F(47.2 + 1500 * (1 - v) ** 3), -3.0)), 24, 40, 'sea', None); s.done(parent=r, ao=False, name='sea'); out(r, 'coast')
def front():
    """sign board, gutters, downpipes, bollards, weeds on the outside of the building"""
    reset(); r = empty('front'); b = B('front', 85); y = -YO - .02; G = '#51685c'; q = random.Random(3)
    x0, x1, z0, z1 = -6.5, 4.9, 3.86, 4.62; W = x1 - x0; cx = (x0 + x1) / 2; zc = (z0 + z1) / 2   # empty panel for the logo: node sign_panel
    for i in range(6): b.box((.05, .06, .9), (x0 + .4 + i * (W - .8) / 5, y - .06, zc), 'steel_galv', '#b9b6ae', bev=.003)
    [b.box((W + .1, .07, .06), (cx, y - .12, z), 'wood_painted', '#c9c2ac', bev=.006) for z in (z0 - .02, z1 + .02)]; [b.box((.06, .07, z1 - z0 + .10), (x, y - .12, zc), 'wood_painted', '#c9c2ac', bev=.006) for x in (x0 - .02, x1 + .02)]; b.box((W + .16, .13, .015), (cx, y - .12, z1 + .06), 'steel_sheet', '#9aa0a0', bev=.002, rot=(5, 0, 0))
    p = B('sign_panel', 86)
    for i in range(5): w = W / 5; p.box((w - .003, .018, z1 - z0), (x0 + w * (i + .5), y - .105, zc), 'wood_painted', '#d8d0b8', bev=.0015, grime=.05); [p.screw((x0 + w * (i + .5) + s_ * (w / 2 - .05), y - .1145, zc + t * .3), (0, -1, 0), r=.006) for s_ in (-1, 1) for t in (-1, 1)]
    p.done(parent=r, name='sign_panel', dist=.2)
    for s_ in (-1, 1):   # half-round gutters and downpipes
        yy = s_ * (YO + .10); L = 2 * XO + .3; prof = [(.065 * math.cos(PI + PI * i / 8), .065 * math.sin(PI + PI * i / 8)) for i in range(9)]; prof += [(x * .93, z * .93 + .0) for x, z in prof[::-1]]; b.poly(prof, L, (0, yy, EAVES - .05), 'steel_galv', '#a9aba6', rot=(90, 0, 90), bev=0, wear=.2)
        for i in range(12): b.box((.02, .17, .004), (-XO + .2 + i * 1.38, yy, EAVES - .045), 'steel_galv', bev=0); b.poly([(.068 * math.cos(PI + PI * k / 8), .068 * math.sin(PI + PI * k / 8)) for k in range(9)] + [(.072 * math.cos(TAU - PI * k / 8), .072 * math.sin(TAU - PI * k / 8)) for k in range(9)], .02, (-XO + .2 + i * 1.38, yy, EAVES - .05), 'steel_galv', rot=(90, 0, 90), bev=0)
        for x in (-XO + .02, XO - .02): b.tube(fillet([(x, yy, EAVES - .10), (x, yy, EAVES - .22), (x, s_ * (YO + .05), EAVES - .38), (x, s_ * (YO + .05), .16), (x, s_ * (YO + .16), .07)], .06), .034, 'steel_galv', '#a9aba6', n=12); [b.box((.10, .03, .03), (x, s_ * (YO + .02), z), 'steel_galv', bev=.003) for z in (.6, 2.0, 3.4)]
    for i, x in enumerate((-7.35, -3.0, 1.4, 5.55)):   # steel pipe bollards beside the openings, hit more than once
        m = T(x, -YO - .42, -.012) @ R(q.uniform(-2.5, 2.5), q.uniform(-3, 3), 0); b.lathe([(0, 0), (.057, 0), (.057, .95), (.045, .985), (0, 1.0)], (0, 0, 0), n=20, mat='steel_painted', col='#c79a3a', bev=.004, wear=1., m=m); [b.lathe([(.0575, z), (.0575, z + .12)], (0, 0, 0), n=20, mat='steel_painted', col='#2b2c2c', bev=0, m=m) for z in (.35, .65)]; b.lathe([(.05, .0), (.13, .0), (.11, .02), (.057, .03)], (x, -YO - .42, -.012), n=16, mat='concrete_out', bev=0); col((.13, .13, 1.0), (x, -YO - .42, 0), r, name='bollard')
    b.done(parent=r, rays=12); w = B('weeds', 87)
    def tuft(x, z, s_, n):
        for _ in range(n):
            a, l, lean = q.uniform(0, TAU), s_ * q.uniform(.5, 1.), q.uniform(.15, .7); wd = .006 * (1 + s_); h0 = -.25 * max(0, z) / 11 - .01; bx, by = x + q.uniform(-.04, .04) * s_ * 4, F(z) + q.uniform(-.02, .02) * s_ * 3; c = q.choice(['#6d7a44', '#7f8450', '#8f8a58', '#5c6b3c', '#a09566'])
            w.sheet(lambda u, v: V((bx + math.cos(a) * lean * l * v * v + (u - .5) * wd * (1 - v * .93) * -math.sin(a), by + math.sin(a) * lean * l * v * v + (u - .5) * wd * (1 - v * .93) * math.cos(a), h0 + l * v * (1 - .3 * lean * v))), 1, 4, 'leaf', c)
    for _ in range(26): x = q.choice([-7.2, -3.0, 1.4, 5.5, 7.4]) + q.uniform(-.35, .35); tuft(x, .10 + q.uniform(-.03, .04), q.uniform(.10, .34), q.randint(7, 16))
    for _ in range(34): x = -7.8 + 2.6 * q.randint(0, 6) if q.random() < .55 else q.uniform(-7.5, 7.5); z = q.uniform(.4, 10.6) if (x + 7.8) % 2.6 < .01 else 3.68 * q.randint(1, 2); tuft(x, z, q.uniform(.05, .18), q.randint(5, 11))
    for _ in range(60): s_ = q.choice([-1, 1]); tuft(s_ * q.uniform(8.0, 15), q.uniform(-3, 10.4), q.uniform(.12, .45), q.randint(9, 18))
    w.done(parent=r, ao=False); 
    t = B('tenant', 88)
    for i, (c, wd) in enumerate(SHUT[1:]): pass
    out(r, 'front')
for f in (ground, coast, front): f()
print('TOTAL', total)
