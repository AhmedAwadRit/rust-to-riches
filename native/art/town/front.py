"""What you see from the garage door: Rico's lot, the bait shop, the vacant lot, the Steps, the quay and its boats."""
from houses import *
from coast import bollard, tire
import signs

def decal(K, name, x, y, z, w=None, h=None, ry=0, rx=0, a=.8, tint=(1, 1, 1), flip=False):
    """A mark from the decal sheet; faces +z of the current frame (rx=-90 lays it on the ground)."""
    import decals_sheet as DS; u0, v0, u1, v1, asp, m = DS.rect(name); w = w or (h * asp if h else m); h = h or w / asp; D = K.D
    if flip: u0, u1 = u1, u0
    with D.at(x, y, z, ry, rx): D.mat('plain', tint, lit=a); D.add([(-w / 2, -h / 2, 0), (w / 2, -h / 2, 0), (w / 2, h / 2, 0), (-w / 2, h / 2, 0)], [[0, 1, 2], [0, 2, 3]], (0, 0, 1), [(u0, v0), (u1, v0), (u1, v1), (u0, v1)])
def street_lamp(K, x, z, ry=0, h=8.0, arm=1.6, y=-.15, wood=False, order=.3, on=True):
    """Steel post with an outreach arm toward local +z and a cobra head."""
    M = K.M
    with K.at(x, y, z, ry):
        if not wood: M.mat('zinc', (.66, .68, .68), decay=.35); M.lathe([(.16, 0), (.16, .02), (.11, .03), (.105, .55), (.085, .6), (.07, 3.0), (.055, h - .4)], 12); M.box(-.05, .25, .09, .05, .50, .115, .006); M.tube([(0, h - .6, 0), (0, h - .1, .1), (0, h + .12, .7), (0, h + .15, arm)], .035, 8, bend=.25); M.mat('concrete_old'); M.lathe([(.26, -.2), (.26, .02), (.2, .03), (.0001, .03)], 14); K.box(-.1, 0, -.1, .1, 4, .1, 'metal')
        else: M.mat('zinc', (.6, .62, .62), decay=.4); M.tube([(0, h - .7, .13), (0, h - .1, .45), (0, h + .1, arm * .7), (0, h + .12, arm)], .028, 7, bend=.2)
        M.mat('zinc', (.62, .64, .64), decay=.25); M.extrude([(-.13, h + .05), (.13, h + .05), (.11, h + .16), (.05, h + .20), (-.05, h + .20), (-.11, h + .16)], arm - .12, arm + .52, .02); K.M.mat('plain', (1, .72, .42), lit=1 + order if on else 0); M.lathe([(.0001, h - .055), (.08, h - .04), (.115, h + .0), (.12, h + .05)], 12, x=0, z=arm + .26)
        if on: K.lamp(0, h - .1, arm + .26, 'street', order)
def bulb_string(K, a, b, drop=.5, step=.9, colors=('#FFE9C0',), order=.05):
    """Festoon: cable with bulbs."""
    F = K.F; P_ = sag(a, b, drop, 13); F.mat('rubber'); F.tube(P_, .006, 4); L = math.dist(a, b); n = int(L / step); P_ = np.array(P_); r = K.r
    for i in range(1, n): t = i / n * (len(P_) - 1); j = int(t); p = P_[j] + (P_[min(j + 1, len(P_) - 1)] - P_[j]) * (t - j); F.mat('plain', '#26282A'); F.cyl(.016, p[1] - .06, p[1], 6, p[0], p[2]); K.M.mat('plain', colors[i % len(colors)], lit=1 + order + r.random() * .02 if r.random() > .07 else 0); K.M.lathe([(.0001, p[1] - .145), (.022, p[1] - .13), (.030, p[1] - .10), (.016, p[1] - .06)], 7, x=p[0], z=p[2])
def flag(K, x, z, tint, h=3.45, y=-.15, seed=1):
    """Feather flag on a leaning pole, 3.4 m at most (sight line)."""
    F = K.F; r = np.random.default_rng(seed)
    with K.at(x, y, z, 0):
        F.mat('zinc', (.8, .8, .8)); P_ = [(0, 0, 0), (0, h * .7, 0), (.10, h * .93, 0), (.42, h - .03, -.05)]; F.tube(P_, .013, 6, bend=.3); F.mat('concrete_old'); F.cyl(.16, 0, .12, 12); ys, xs = np.linspace(.75, h - .22, 12), np.linspace(0, 1, 7); ph = r.uniform(0, 6)
        G_ = np.array([[(.02 + q * (.62 - .1 * abs(v - 2) / 2) + (.10 if v > h * .8 else 0) * (1 - q), v - .05 * q * q, -.10 * q + .07 * q * math.sin(q * 5 + v * 1.7 + ph)) for q in xs] for v in ys]); F.mat('fabric', tint); F.grid(G_); F.grid(G_, flip=True); F.mat('fabric', '#F2C230'); F.grid(G_[4:7] + [0, 0, .004]); F.grid(G_[4:7] - [0, 0, .004], flip=True)
def shop_window(K, o, tint='#E6E2D6', nx=2, stall=True, lit=.1, depth=.10, rm=True, dep=2.6, tone=None):
    if stall: K.M.mat('siding', tint, decay=.25); K.M.box(o[0] - .05, o[1] - .09, -.08, o[2] + .05, o[1], .07, .008)
    window(K, o, 'metal', tint, depth, fill='', rm=False, munt=(nx, 1)); 
    if rm: room(K, o, dep, lit=lit, floor=-o[1] + .02, ceil=.3, side=.3, dark=.62, tint=tone)

def sign_back(K, w, h, z=0.0, posts=(), seed=5):
    """The side of a sign nobody paid for: raw plywood sheets with open joints, gone gray, battens, screw heads, a rust run below each. Local +z looks out of the back, bottom edge at y = 0."""
    M, r = K.M, np.random.default_rng(seed); n = max(1, round(w / 1.22)); s_ = w / n
    for i in range(n): t = r.uniform(.84, 1.02); M.mat('wood_new', (.70 * t, .69 * t, .68 * t), decay=.34); M.box(-w / 2 + i * s_ + .003, .004, z, -w / 2 + (i + 1) * s_ - .003, h - .004, z + .014, .002, 'xXyYZ')
    M.mat('wood_old', (.86, .82, .76), decay=.2); [M.box(-w / 2 + .02, y - .035, z + .014, w / 2 - .02, y + .035, z + .052, .005) for y in (.09, h / 2, h - .09)]
    for x in [-w / 2 + .055, w / 2 - .055] + [-w / 2 + i * s_ for i in range(1, n)]: [M.box(x - .032, a, z + .014, x + .032, c, z + .046, .005) for a, c in ((.128, h / 2 - .038), (h / 2 + .038, h - .128))]
    K.F.mat('steel', (.55, .52, .5), decay=.7); [K.F.box(x - .007, y - .007, z + .051, x + .007, y + .007, z + .056, .002) for x in np.arange(-w / 2 + .16, w / 2 - .1, .42) for y in (.09, h / 2, h - .09)]
    decal(K, 'runs_b', 0, h * .55, z + .0165, w * .98, h * .9, a=.55)

def valdane(K):
    p = plot('A2'); f = p['floor']; PUR, YEL = '#4B2A66', '#F2C230'; b = p['buildings'][0]; w, d, h = b['size']; M, F = K.M, K.F; r = K.r
    with K.at(b['center'][0], f, b['center'][1], 180):  # local +z looks at the road
        fl = .30; s = ('board', '#D9D3C4', .28); M.mat('block', (.65, .65, .63)); M.box(-w / 2 + .1, -.2, -d / 2 + .1, w / 2 - .1, fl - .05, d / 2 - .1, .01, 'xXzZ'); M.mat('steel', '#4A4E50', decay=.5); M.box(-w / 2, fl - .06, -d / 2, w / 2, fl + .05, d / 2, .006)
        fr = [(3.55, fl + .02, 4.5, fl + 2.12), (.5, fl + .85, 3.0, fl + 2.25), (5.1, fl + .85, 7.5, fl + 2.25)]; bk = [(1.0, fl + 1.1, 2.0, fl + 2.1), (5.4, fl + 1.3, 6.1, fl + 2.0)]; sd = [(1.2, fl + .95, 2.7, fl + 2.15), (4.0, fl + .95, 5.0, fl + 2.15)]; H = 2.95
        for q, a, c, ops in (('front', w, d, fr), ('back', w, d, bk), ('left', d, w, sd), ('right', d, w, sd)):
            with K.face(q, w, d):
                sheets(M.mat('sheet', '#D6D0C2', decay=.17 if q == 'front' else .22 if q == 'back' else .22), a, H, ops, pitch=.18, amp=.022, rib=True, base=fl, joint=9); M.mat('plain', '#CFC9BA', decay=.4); [reveal(M, o, .08) for o in ops]
                M.mat('sheet', PUR, decay=.12 + .16 * (q == 'back')); M.box(-.03, H - .28, 0, a + .03, H + .12, .07, .006); M.mat('plain', '#C9C3B2', decay=.35); [M.box(u - .03, fl, 0, u + .03, H - .28, .035, .004) for u in (0, a)]
                if q == 'front':
                    door(K, ops[0], 'glass', '#D6D0C2', '#C9C3B2', depth=.08, lit=.12); [shop_window(K, o, lit=.10 + .03 * i) or blind(K, o, -.18, drop=.35 if i else .8) for i, o in enumerate(ops[1:])]
                else: [window(K, o, 'metal', '#C9C3B2', .08, fill='blind', lit=.3) for o in ops]
        M.mat('felt', (.56, .555, .54)); M.box(-w / 2 - .02, H + .02, -d / 2 - .02, w / 2 + .02, H + .06, d / 2 + .02, .01, 'Y'); K.F.mat('zinc', (.75, .76, .76), decay=.3); F.box(1.3, H + .06, -1.4, 2.3, H + .72, -.6, .015); F.mat('plain', '#2C2F30'); [F.box(1.36, H + .16 + i * .07, -.6, 2.24, H + .19 + i * .07, -.592, .001) for i in range(7)]
        with K.at(-1.55 + 1.55 + (.0), fl, d / 2): pass
        with K.at(.025, fl - .01, d / 2):  # wooden deck and steps
            M.mat('siding', '#8A8F8A', decay=.5); [M.box(-1.4 + i * .14, -.05, 0, -1.4 + i * .14 + .134, 0, 1.3, .004) for i in range(20)]; M.mat('siding', '#C9C3B2', decay=.35); M.box(-1.4, -.26, 1.27, 1.4, -.05, 1.31, .005); K.box(-1.4, -.3, 0, 1.4, 0, 1.3, 'wood'); M.box(-.7, -.17, 1.31, .7, -.13, 1.62, .005); K.box(-.7, -.3, 1.3, .7, -.14, 1.62, 'wood')
            for a_, c_ in (((-1.36, 0, 1.24), (-.72, 0, 1.24)), ((.72, 0, 1.24), (1.36, 0, 1.24)), ((-1.36, 0, .05), (-1.36, 0, 1.24)), ((1.36, 0, .05), (1.36, 0, 1.24))): baluster_rail(M, a_, c_, .9, '#E6E1D3', .3, .2)
            [post(M, q, 1.24, -.3, .95, .08, '#E6E1D3', .3, False) for q in (-1.36, -.72, .72, 1.36)]; pot_plant(F, 1.05, .01, .95, 2.0); F.mat('plain', '#3B3B3A'); F.lathe([(.13, .01), (.15, .5), (.16, .52), (.12, .52), (.10, .3)], 12, x=-1.1, z=.4)
        # roof sign: cut letters on a frame, 0.6 m high, seen from the garage and the overlook
        M.mat('steel', '#3C4042', decay=.45); [M.beam((x, H + .06, d / 2 - .41), (x, H + 1.64, d / 2 - .41), .06, .06, .006) for x in (-3.5, -1.2, 1.2, 3.5)]; [M.beam((x, H + .06, d / 2 - 1.6), (x, H + 1.35, d / 2 - .43), .045, .045, .005) for x in (-3.5, -1.2, 1.2, 3.5)]; [M.box(x - .09, H + .055, d / 2 - 1.68, x + .09, H + .072, d / 2 - 1.5, .003) for x in (-3.5, -1.2, 1.2, 3.5)]; M.beam((-3.5, H + .5, d / 2 - 1.19), (3.5, H + .5, d / 2 - 1.19), .035, .035, .004)
        M.mat('plain', '#2E1A40', decay=.15); M.box(-3.84, H + .16, d / 2 - .32, 3.84, H + 1.68, d / 2 - .16, .012); sign(K, 'valdane', 0, H + .92, d / 2 - .152, h=1.45, lit=1.02)
        with K.at(0, H + .17, d / 2 - .32, 180): sign_back(K, 7.62, 1.50)
        F.mat('steel', '#2A2C2E'); [(F.tube([(x, H + 1.68, d / 2 - .2), (x, H + 1.86, d / 2 + .1), (x, H + 1.82, d / 2 + .3)], .012, 5, bend=.08), F.lathe([(.02, H + 1.84), (.09, H + 1.76), (.10, H + 1.74)], 10, x=x, z=d / 2 + .32)) for x in (-2.6, 0, 2.6)]
        with K.face('left', w, d): sign(K, 'valdane_banner', 3.0, H - .62, .03, w=4.2) if False else None
        with K.face('front', w, d): sign(K, 'open', 4.03, fl + 1.62, -.10, w=.34); decal(K, 'runs', 4.0, H - 1.25, .05, 7.8, 1.9, a=.45)
        with K.face('back', w, d): decal(K, 'runs_b', 4.0, H - 1.3, .05, 7.8, 2.1, a=.9); decal(K, 'rust_c', 2.4, H - .9, .052, .5, a=.9); decal(K, 'rust_b', 6.2, H - .9, .052, .5, a=.8)
        K.box(-w / 2, -.3, -d / 2, w / 2, H + .1, d / 2, 'metal'); K.occlude(-w / 2 + .2, 0, -d / 2 + .2, w / 2 - .2, H - .1, d / 2 - .2)
        gas_bottle(F, -w / 2 - .25, -1.6); gas_bottle(F, -w / 2 - .25, -1.2); K.F.mat('plain', '#8B8F90', decay=.3); F.box(w / 2 + .05, 0, -2.2, w / 2 + .5, .75, -1.4, .02); porch_light(K, .85, fl + 2.05, d / 2 + .02, order=.05)
    # the lot: low posts, light strings between slim poles (none above 3.5 m west of x = -5), flags, a price board
    with K.at(0, f, 0):
        P_ = [(-23.4, 24.2), (-14.2, 24.2), (-5.4, 24.2), (3.6, 24.2), (12.4, 24.2)]; Q_ = [(-23.4, 32.2), (-14.2, 32.2), (-5.4, 32.2), (3.6, 32.2)]
        for x, z in P_ + Q_: M.mat('plain', '#D9D4C6', decay=.35); M.lathe([(.05, 0), (.04, .05), (.032, 3.42), (.045, 3.44), (.0001, 3.48)], 8, x=x, z=z); M.mat('concrete_old'); M.lathe([(.18, -.05), (.18, .06), (.05, .09)], 12, x=x, z=z); K.box(x - .05, 0, z - .05, x + .05, 2.5, z + .05, 'metal')
        for a_, c_ in list(zip(P_, P_[1:])) + list(zip(Q_, Q_[1:])) + [(P_[0], Q_[0]), (P_[3], Q_[3])]: bulb_string(K, (a_[0], 3.38, a_[1]), (c_[0], 3.38, c_[1]), .42, .85, ('#FFE3B0', '#FFE3B0', '#FFE3B0', '#F2C230'))
        [flag(K, x, 23.75, PUR if i % 2 else '#5B357C', 3.42, 0, i) for i, x in enumerate((-19.0, -9.6, -.8, 8.2))]
        # chain between low posts along the sidewalk, with a gap to drive in
        xs = [x for x in np.arange(-23.6, 12.6, 2.4)]; gap = lambda a: 4.6 < a < 10.2
        for i, x in enumerate(xs):
            if gap(x): continue
            M.mat('plain', '#EDE6D3' if i % 2 else PUR, decay=.35); M.lathe([(.055, -.1), (.055, .62), (.045, .66), (.0001, .67)], 8, x=x, z=23.35)
            if i + 1 < len(xs) and not gap(xs[i + 1]): F.mat('steel', (.6, .6, .6), decay=.4); F.tube(sag((x, .58, 23.35), (xs[i + 1], .58, 23.35), .14, 7), .012, 5); K.box(x, 0, 23.32, xs[i + 1], .66, 23.38, 'metal')
        with K.at(10.9, 0, 24.2, 180): M.mat('siding', PUR, decay=.3); [M.box(q - .05, -.1, -.05, q + .05, 2.6, .05, .01) for q in (-1.0, 1.0)]; M.mat('plain', '#2E1A40'); M.box(-1.12, 1.05, -.03, 1.12, 2.58, .05, .008); sign(K, 'valdane_pole', 0, 1.815, .054, w=2.14); K.box(-1.1, 0, -.05, 1.1, 2.6, .05, 'wood')
        with K.at(10.9, 1.07, 24.23, 0): sign_back(K, 2.2, 1.49, seed=8)
        M.mat('wood_old', (.9, .86, .8), decay=.2); [(M.beam((10.9 + q, -.08, 25.35), (10.9 + q, 1.72, 24.30), .055, .055, .006), M.box(10.9 + q - .045, -.2, 25.30, 10.9 + q + .045, .12, 25.39, .006), K.box(10.9 + q - .04, 0, 24.7, 10.9 + q + .04, .9, 25.4, 'wood')) for q in (-.8, .8)]
        # yard: rail along the quay, wash corner, tires, a wreck's worth of parts
        for x0, x1 in ((-24.4, -8), (-8, 8), (8, 25.4)): 
            M.mat('plain', '#7B8486', decay=.65); n = round((x1 - x0) / 2.05); [M.cyl(.028, -.05, .98, 7, x0 + (x1 - x0) * i / n, 46.1) for i in range(n + 1)]; [M.tube([(x0, y, 46.1), (x1, y, 46.1)], .022 if y > .8 else .015, 7) for y in (.96, .55)]; K.box(x0, 0, 46.05, x1, 1.0, 46.15, 'metal')
        for x in (-24.4, ): M.mat('plain', '#7B8486', decay=.65); [M.cyl(.028, -.05, .98, 7, x, z) for z in np.arange(25.5, 46.2, 2.05)]; [M.tube([(x, y, 25.5), (x, y, 46.1)], .022 if y > .8 else .015, 7) for y in (.96, .55)]; K.box(x - .05, 0, 25.5, x + .05, 1.0, 46.1, 'metal')
        for i, (x, z, n) in enumerate(((21.4, 41.0, 4), (22.1, 41.2, 5), (21.7, 41.8, 3), (22.5, 42.0, 2))): [tire_flat(F, x + r.uniform(-.03, .03), .09 + k * .17, z + r.uniform(-.03, .03)) for k in range(n)]
        F.mat('plain', '#8A8F90', decay=.4); [drum(F, *q, tint=c) for q, c in (((22.6, 38.6), '#4C5B60'), ((23.2, 38.9), '#7A3E34'))]; pallet(F, 20.4, 0, 44.2, 8); pallet(F, 20.4, .145, 44.2, 14); boxes(K, 3, 20.0, 43.8, 20.8, 44.6, .29); crate(F, 23.0, 0, 44.3, 20); wheel_bin(F, 21.0, 37.2, 100, '#33363A')
        hose(K, 11.2, 37.6); decal(K, 'oil_a', -13.8, .012, 28.4, 1.3, rx=-90, a=.7); decal(K, 'oil_b', -3.8, .012, 27.2, 1.2, rx=-90, a=.6); decal(K, 'oil_c', -18.6, .012, 26.6, .9, rx=-90, a=.7); decal(K, 'oil_a', 1.4, .012, 28.9, 1.0, rx=-90, a=.6, ry=90); decal(K, 'tires', 7.2, .012, 26.5, 2.0, 7.0, rx=-90, a=.7); decal(K, 'tires', 6.0, .013, 31.0, 2.0, 6.5, rx=-90, ry=30, a=.6); [decal(K, n, x, .011, z, s, rx=-90, ry=q, a=.65) for n, x, z, s, q in (('crack_a', -8, 35, 4, 0), ('crack_b', 4, 38, 4.5, 90), ('crack_a', -18, 40, 5, 180), ('crack_b', 14.5, 27.5, 3.5, 40), ('mud', 18, 42, 4, 0), ('crack_a', -12, 24.8, 3, 200))]
        for i in range(5):  # numbered bay marks in white paint
            x = -19 + 5 * i; M.mat('plain', (.72, .71, .66)); [M.box(x + q - .05, -.01, 25.0, x + q + .05, .006, 30.0, 0, 'Y') for q in (-1.35, 1.35)]
    for x, z in ((-22, 46.55), (-12, 46.55), (-2, 46.55), (8, 46.55), (18, 46.55)):
        with K.M.at(x, -.144, z): bollard(K.M); K.box(x - .2, -.15, z - .2, x + .2, .33, z + .2, 'metal')
def tire_flat(M, x, y, z, R=.30):
    M.mat('rubber', (.95, .95, .95)); M.lathe([(R * .62, -.075), (R * .84, -.085), (R * .97, -.06), (R, -.03), (R, .03), (R * .97, .06), (R * .84, .085), (R * .62, .075), (R * .60, 0), (R * .62, -.075)], 18, x=x, z=z) if y == 0 else None
    with M.at(x, y, z): M.lathe([(R * .62, -.075), (R * .84, -.085), (R * .97, -.06), (R, -.03), (R, .03), (R * .97, .06), (R * .84, .085), (R * .62, .075), (R * .60, 0), (R * .62, -.075)], 18)
def hose(K, x, z):
    F = K.F; F.mat('plain', '#3F6B4A'); r = K.r; P_ = [(x + (.55 + .012 * i) * math.cos(i * .5), .02 + .0009 * i, z + (.55 + .012 * i) * math.sin(i * .5) * .8) for i in range(44)] + [(x - 1.4, .02, z - .6), (x - 2.0, .02, z + .3)]; F.tube(P_, .011, 5); F.mat('plain', '#6E8CA0'); F.lathe([(.12, 0), (.15, .28), (.155, .28), (.13, .02)], 12, x=x + .9, z=z)

def bait(K):
    p = plot('A4'); f = p['floor']; b = p['buildings'][0]; w, d, h = b['size']; M, F = K.M, K.F; r = K.r; TE, W_ = '#5E8F98', '#E9E4D6'; s = ('siding', TE, .42)
    with K.at(b['center'][0], f, b['center'][1], 180):
        H = 2.45; rise = h - H + .12; fl = .02; M.mat('concrete_old'); M.box(-w / 2 - .15, -.2, -d / 2 - .1, w / 2 + .15, .02, d / 2 + .9, .015)
        fr = [(2.55, .04, 3.45, 2.10), (.5, 1.02, 2.1, 1.98), (4.05, 1.0, 6.4, 2.02)]; sd = [(2.2, 1.05, 3.2, 1.95)]
        for q, a, ops in (('front', w, fr), ('back', w, [(2.6, .04, 3.45, 2.08), (4.6, 1.1, 5.6, 1.95)]), ('left', d, sd), ('right', d, sd)):
            with K.face(q, w, d):
                dress(K, s, ops, a, H, rise if q in ('left', 'right') else 0, trim=W_, sea=.15 if q == 'back' else 0)
                if q == 'front':
                    door(K, ops[0], 'half', '#C9A23A', W_, decay=.35, lit=.2); casing(M, ops[0], tint=W_, sill=False); casing(M, ops[1], tint=W_); shop_window(K, ops[1], W_, 2, stall=False, lit=.2, dep=1.8)
                    o = ops[2]; casing(M, o, tint=W_); reveal(M, o, .15); room(K, o, 2.4, lit=.12, floor=-.98, ceil=.3, side=.25, dark=.7, tint='#B7A98C', z=-.12)  # serving hatch, shutter propped up
                    M.mat('wood_new', (.8, .72, .6)); M.box(o[0] - .1, o[1] - .05, -.45, o[2] + .1, o[1], .42, .01); [M.beam((q_, o[1] - .45, .02), (q_, o[1] - .05, .36), .04, .05, .005) for q_ in (o[0] + .15, o[2] - .15)]
                    with K.at(0, o[3] + .03, .03): 
                        with M.at(o[0], 0, 0, rx=-68): M.mat('siding', '#C9A23A', decay=.35); [M.box(i * (o[2] - o[0]) / 14 + .002, -1.02, 0, (i + 1) * (o[2] - o[0]) / 14 - .002, 0, .025, .003) for i in range(14)]; [M.box(.02, y, -.03, o[2] - o[0] - .02, y + .09, 0, .003) for y in (-.92, -.2)]
                    F.mat('wood_old'); [F.beam((q_, o[1] + .02, .03), (q_, o[3] - .30, .92), .03, .03, .003) for q_ in (o[0] + .06, o[2] - .06)]
                    for i in range(5): F.mat('plain', r.choice(['#D9D4C6', '#6E8CA0', '#C4573F', '#D6B85A'])); x = o[0] + .3 + i * .42; F.lathe([(.05, o[1]), (.055, o[1] + .13), (.05, o[1] + .14), (.0001, o[1] + .14)], 10, x=x, z=-.15 + r.uniform(-.1, .1))
                    for i in range(7): F.mat('zinc', '#C9CCC8'); x = o[0] + .2 + i * .33; F.box(x, o[3] - .42, -.30, x + .08, o[3] - .2, -.28, .002)  # lures on a string
                    M.mat('plain', '#2A5B68', decay=.2); M.box(1.25, H - .20, .0, 5.75, H + .66, .06, .008); sign(K, 'bait', 3.5, H + .23, .064, w=4.4); [M.beam((q_, H - .1, .02), (q_, H + .6, -.35), .04, .04, .004) for q_ in (1.6, 5.4)]; sign(K, 'worms', 2.32, 1.42, .05, h=.62) if False else None; porch_light(K, 3.0, 2.28, .03, order=.02)
                elif q == 'back': door(K, ops[0], 'plank', '#8A8F88', W_, decay=.5); casing(M, ops[0], tint=W_, sill=False); win(K, ops[1], s, W_, 'casement', 'net', .3); decal(K, 'rust_c', 4.0, 1.9, .03, .5, a=.7)
                else: [win(K, o, s, W_, 'sash', 'net', .3) for o in ops]
        gable_roof(K, w, d, H, rise, oe=.42, og=.3, kind='zinc', tint=(.72, .73, .73), sheet=dict(pitch=.076, amp=.018, seg=4), trim=W_, decay=.42, pipes=((-1, 1), (1, -1)))
        K.box(-w / 2, -.2, -d / 2, w / 2, H, d / 2, 'wood'); K.occlude(-w / 2 + .3, 0, -d / 2 + .3, w / 2 - .3, H - .1, d / 2 - .3); chimney(K, 2.2, -1.4, H, h + .55, w=.4, d=.4) if False else None; F.mat('zinc', decay=.4); F.cyl(.06, H + .3, h + .6, 10, -2.4, -1.2); F.lathe([(.12, h + .58), (.02, h + .68)], 10, x=-2.4, z=-1.2)
        # ice box, bench, crates, drying nets, floats
        with K.at(-2.55, .02, d / 2 + .42): M.mat('plain', '#DDE3E2', decay=.22); M.box(-.68, .08, -.36, .68, 1.62, .36, .03); M.mat('plain', '#B9C2C4', decay=.2); [M.box(q_, .85, .36, q_ + .60, 1.42, .385, .012) for q_ in (-.63, .03)]; F.mat('steel'); [F.box(q_, 1.0, .385, q_ + .03, 1.2, .42, .004) for q_ in (-.09, .06)]; sign(K, 'ice', 0, 1.16 - .62, .364, w=1.1); M.mat('plain', '#2C2F30'); M.box(-.66, 0, -.34, .66, .09, .34, 0); K.box(-.68, 0, -.36, .68, 1.62, .36, 'metal'); sign(K, 'ice', 0, 1.53, .364, w=.42)
        for i, (x, z, a) in enumerate(((3.0, 3.35, 5), (3.0, 3.35, -4), (3.55, 3.4, 30))): crate(F, x, .02 + (.3 if i == 1 else 0), z, a, tint=(1.05, 1.0, .9) if i else (.6, .8, .9))
        with K.at(.9, .02, 3.5): bench(M, '#7A4B3A'); K.box(-.8, 0, -.3, .8, .46, .25, 'wood')
        sign(K, 'worms', 1.55, .42, 3.96, h=.72, rx=-12) if False else None
        with K.at(-1.35, .02, 3.95, 12): F.mat('wood_old'); [F.beam((q_, 0, .16 * k), (q_, .88, 0), .03, .03, .003) for q_ in (-.28, .28) for k in (-1, 1)]; 
        with K.at(-1.35, .02, 3.95, 12):
            with K.at(0, .47, .10): sign(K, 'worms', 0, 0, .0, h=.74, rx=-10)
            with F.at(0, .47, .095, rx=-10): F.mat('wood_old'); F.box(-.31, -.39, -.02, .31, .39, -.004, .004)
        F.mat('rope'); F.tube(sag((-w / 2 - .02, 2.1, -2.5), (-w / 2 - .02, 2.1, 2.5), .15, 7), .008, 5)
        for i in range(9): F.mat('plain', r.choice(['#D2742F', '#D9D4C6', '#C4573F', '#4E7F8C'])); z = -2.3 + i * .56; yy = 2.1 - .15 * 4 * (i + .5) / 9 * (1 - (i + .5) / 9); F.lathe([(.0001, yy - .36), (.06, yy - .33), (.09, yy - .24), (.09, yy - .16), (.05, yy - .06), (.0001, yy - .03)], 9, x=-w / 2 - .12, z=z)
        net_pile(K, 4.2, .02, -.5); net_pile(K, 4.35, .02, -1.4); drum(F, 4.1, 1.6, '#3E6A78'); [lobster_pot(F, 4.15 + r.uniform(-.05, .05), .02 + (i // 3) * .36, -2.9 + (i % 3) * .72, r.uniform(-6, 6)) for i in range(8)]
        gas_bottle(F, 2.9, -3.25); gas_bottle(F, 3.25, -3.25)
    with K.at(0, f, 0):
        x0, x1, z = 28.4, 39.8, 37.0; M.mat('plain', '#7B8486', decay=.65); [M.cyl(.028, -.05, .98, 7, x, z) for x in np.linspace(x0, x1, 6)]; [M.tube([(x0, y, z), (x1, y, z)], .02, 7) for y in (.96, .55)]; K.box(x0, 0, z - .05, x1, 1, z + .05, 'metal'); decal(K, 'mud', 33, .012, 26, 5, rx=-90, a=.4); decal(K, 'oil_c', 29.4, .012, 26.4, .8, rx=-90, a=.6)
        with K.at(38.6, 0, 26.2, 200): F.mat('zinc', decay=.4); F.lathe([(.30, 0), (.30, .5), (.29, .5), (.27, .02)], 16); F.mat('plain', '#355'[0:1] + '3B5B63'); F.disc(.28, 16, .42)
def lobster_pot(M, x, y, z, ry):
    with M.at(x, y, z, ry):
        M.mat('wood_old', (.9, .88, .82)); [M.box(-.42, .0 + i * .0, -.24 + i * .115, .42, .02, -.24 + i * .115 + .05, .003) for i in range(5)]; A = np.linspace(0, math.pi, 7)
        for a in A: M.box(-.42, .02 + .30 * math.sin(a), .24 * math.cos(a) - .015, .42, .035 + .30 * math.sin(a), .24 * math.cos(a) + .015, .002)
        for q in (-.4, 0, .4): M.tube([(q, .02 + .29 * math.sin(a), .23 * math.cos(a)) for a in A], .012, 5)
        M.mat('fabric', '#4F6B62'); M.poly([(-.40, .02 + .28 * math.sin(a), .22 * math.cos(a)) for a in A[::-1]]); M.poly([(.40, .02 + .28 * math.sin(a), .22 * math.cos(a)) for a in A]); 
def vacant(K):
    """Weeds, a foundation nobody finished, and a billboard."""
    p = plot('A3'); f = p['floor']; M, F = K.M, K.F; r = K.r
    with K.at(0, f, 0):
        with K.at(-31.2, 0, -7.0, 14):  # billboard, turned a little to the road, clear of the clock line
            M.mat('steel', '#4E5456', decay=.6); [M.box(q - .09, -.3, -.12, q + .09, 5.4, .12, .008) for q in (-2.3, 0, 2.3)]; [M.beam((q, .05, -2.0), (q, 3.8, -.12), .09, .09, .006) for q in (-2.3, 2.3)]; M.mat('wood_old', (.75, .75, .73)); [M.box(-3.4, y, -.02, 3.4, y + .1, .10, .004) for y in (2.2, 3.1, 4.0, 4.9)]
            M.mat('zinc', (.7, .71, .7), decay=.3); M.box(-3.42, 2.05, .10, 3.42, 5.27, .14, .004); M.mat('siding', '#5C6A5E', decay=.4); [M.box(*q, .006) for q in ((-3.52, 1.95, .08, 3.52, 2.08, .22), (-3.52, 5.24, .08, 3.52, 5.37, .22), (-3.52, 2.08, .08, -3.40, 5.24, .22), (3.40, 2.08, .08, 3.52, 5.24, .22))]
            sign(K, 'billboard', 0, 3.66, .146, w=6.76); decal(K, 'torn', 2.95, 2.5, .150, .8, a=1.0); decal(K, 'runs', 0, 4.6, .149, 6.6, 1.3, a=.35); M.mat('wood_old'); M.box(-3.4, 1.62, .15, 3.4, 1.67, .75, .005); [M.beam((q, 1.95, .12), (q, 1.64, .7), .05, .05, .004) for q in (-3.0, 0, 3.0)]; F.mat('steel', '#2A2C2E'); [(F.tube([(x, 1.65, .7), (x, 1.7, 1.2), (x, 1.85, 1.35)], .014, 5, bend=.1), F.lathe([(.04, 1.86), (.12, 1.92), (.13, 1.98)], 10, x=x, z=1.38)) for x in (-2, 2)]; K.box(-2.4, 0, -.15, 2.4, 5, .15, 'metal')
        M.mat('concrete_old', (.95, .95, .93)); [M.box(*q, .03) for q in ((-33.5, -.2, -22.5, -20.5, .32, -22.1), (-33.5, -.2, -14.2, -26.0, .30, -13.8), (-33.5, -.2, -22.1, -33.1, .31, -14.2), (-20.9, -.2, -22.1, -20.5, .28, -17.0))]; [K.box(*q) for q in ((-33.5, -.2, -22.5, -20.5, .32, -22.1), (-33.5, -.2, -14.2, -26.0, .30, -13.8), (-33.5, -.2, -22.1, -33.1, .31, -14.2), (-20.9, -.2, -22.1, -20.5, .28, -17.0))]
        F.mat('steel', decay=1); [F.tube([(x, .2, -22.3), (x + r.uniform(-.05, .05), .75 + r.uniform(-.1, .2), -22.3 + r.uniform(-.05, .05))], .008, 5) for x in np.arange(-33, -21, .8)]
        tire_flat(F, -23.4, .09, -4.2); tire_flat(F, -23.0, .09, -4.8); pallet(F, -20.2, .0, -9.6, 35); drum(F, -34.6, -3.2, '#6B6F5C', .9); [M.box(*q, .02) for q in ((-28.9, -.05, -3.0, -28.4, .14, -2.4),)]; bricks(F, -27.2, -17.5, 60, r); BEDS.append((-35, -27, -16, 9.6, 'waste', f))
        # sagging fence along the road side, with a gap where everyone walks through
        for a_, c_ in (((-35.6, 10.3), (-28.5, 10.3)), ((-22.5, 10.3), (-15.2, 10.3))):
            L_ = c_[0] - a_[0]
            with K.at(a_[0], 0, a_[1]): chain_fence(K, L_, 1.25, 2.4, decay=.6)
        with K.at(-24.5, 0, 10.35): sign(K, 'noparking', 4.2, .85, .03, h=.5)
def bricks(M, x, z, n, r):
    for i in range(n): h = max(0, .45 - abs(r.gauss(0, .25))); a, q = r.uniform(0, 6.28), abs(r.gauss(0, .55)); M.mat('brick', (1, .95, .92)); y = max(.03, .38 - q * .42) * r.uniform(.3, 1); M_ = M; 
    for i in range(n):
        a, q = r.uniform(0, 6.28), abs(r.gauss(0, .6)); y = max(0, .30 - q * .35) * r.random()
        with M.at(x + q * math.cos(a), y, z + q * math.sin(a), r.uniform(0, 180), r.uniform(-15, 15), r.uniform(-15, 15)): t = r.uniform(.8, 1.1); M.mat('brick', (t, t * .96, t * .94)); M.box(-.105, 0, -.05, .105, .065, .05, .006)
def steps_place(K):
    """Bottom and top of the Steps, bus shelter, phone box, bins, street furniture along Harbor Road."""
    M, F = K.M, K.F; y = -.13
    with K.at(38.1, y, 10.45, 0): M.mat('plain', '#5C6466', decay=.4); M.cyl(.03, -.1, 2.5, 8); sign(K, 'steps', .0, 2.2, .036, w=.8); M.box(-.41, 1.98, .015, .41, 2.42, .03, .004); K.box(-.04, 0, -.04, .04, 2.4, .04, 'metal')
    # phone box and bus stop stand on the sea side, east of the bait shop
    with K.at(46.6, y, 23.0, 180): bus_shelter(K)
    with K.at(42.7, y, 22.9, 180): phone_box(K)
    with K.at(26.4, y, 22.6, 180): litter(K)
    with K.at(49.6, y, 22.7, 180): litter(K)
    for i, x in enumerate((58, 74, 92, 112, 134, 158)):
        with K.at(x, y, 22.5, 0): bench(K.M, ('#5A6B5C', '#6B5A4A')[i % 2]); K.box(-.8, 0, -.3, .8, .46, .25, 'wood')
def litter(K):
    M = K.M; M.mat('plain', '#3F5247', decay=.4); [M.box(.21 * math.cos(a) - .018, .06, .21 * math.sin(a) - .018, .21 * math.cos(a) + .018, .78, .21 * math.sin(a) + .018, .002) for a in np.linspace(0, 6.28, 17)[:-1]]; M.lathe([(.235, .76), (.235, .80), (.20, .80), (.20, .76)], 16); M.lathe([(.235, .06), (.235, .10), (.20, .10)], 16); M.mat('plain', '#1D1F1E'); M.disc(.2, 14, .62); M.cyl(.06, 0, .06, 10); K.F.mat('plain', '#D9D4C6'); K.F.box(-.1, .62, -.08, .06, .70, .05, .01); K.box(-.2, 0, -.2, .2, .8, .2, 'metal')
def phone_box(K):
    M = K.M; T_ = '#D9D4C6'; M.mat('concrete_old'); M.box(-.5, -.05, -.5, .5, .06, .5, .01); M.mat('plain', '#4A6B7E', decay=.35); [M.box(x - .035, .06, z - .035, x + .035, 2.15, z + .035, .006) for x in (-.42, .42) for z in (-.42, .42)]; M.box(-.5, 2.15, -.5, .5, 2.42, .5, .02); M.box(-.46, 2.42, -.46, .46, 2.47, .46, .015)
    for q in range(4):
        with K.at(0, 0, 0, q * 90): sign(K, 'telephone', 0, 2.285, .503, w=.8, lit=1.1)
    for q in (1, 2, 3):
        with K.at(0, 0, 0, q * 90): K.G.mat('plain'); K.G.quad((-.39, .32, .42), (.39, .32, .42), (.39, 2.1, .42), (-.39, 2.1, .42)); K.G.quad((.39, .32, .418), (-.39, .32, .418), (-.39, 2.1, .418), (.39, 2.1, .418)); M.mat('plain', '#4A6B7E', decay=.35); M.box(-.39, .22, .40, .39, .32, .44, .004); M.box(-.39, 1.15, .405, .39, 1.19, .435, .004)
    F = K.F; F.mat('plain', '#23272A'); F.box(-.2, 1.05, -.40, .2, 1.65, -.28, .015); F.mat('steel'); F.box(-.15, 1.12, -.28, .15, 1.6, -.272, .004); F.mat('plain', '#1A1C1D'); F.tube([(-.16, 1.52, -.25), (-.16, 1.30, -.25)], .022, 7); F.tube(sag((-.16, 1.28, -.26), (.08, 1.1, -.28), .3, 7), .007, 4); F.mat('plain', '#D9D0B4'); F.box(-.24, .86, -.4, .24, .89, -.16, .004); F.box(-.12, .89, -.36, .12, .93, -.18, .004); K.box(-.45, 0, -.45, .45, 2.4, -.35, 'metal'); K.box(-.45, 0, -.45, -.38, 2.4, .45, 'metal'); K.box(.38, 0, -.45, .45, 2.4, .45, 'metal'); K.lamp(0, 2.1, 0, 'porch', .1)
def bus_shelter(K):
    M = K.M; W_, D_ = 3.0, 1.25; M.mat('plain', '#5F7672', decay=.45); [M.box(x - .035, 0, z - .035, x + .035, 2.35, z + .035, .006) for x in (-W_ / 2, 0, W_ / 2) for z in (-D_ / 2,)]; [M.box(x - .035, 0, D_ / 2 - .035, x + .035, 2.35, D_ / 2 + .035, .006) for x in (-W_ / 2, W_ / 2)]; M.box(-W_ / 2 - .12, 2.35, -D_ / 2 - .1, W_ / 2 + .12, 2.47, D_ / 2 + .2, .015); M.mat('felt'); M.box(-W_ / 2 - .1, 2.465, -D_ / 2 - .08, W_ / 2 + .1, 2.48, D_ / 2 + .18, 0, 'Y')
    for a, c in ((-W_ / 2, 0), (0, W_ / 2)): K.G.mat('plain'); K.G.quad((a + .04, .5, -D_ / 2), (c - .04, .5, -D_ / 2), (c - .04, 2.25, -D_ / 2), (a + .04, 2.25, -D_ / 2)); K.G.quad((c - .04, .5, -D_ / 2 - .006), (a + .04, .5, -D_ / 2 - .006), (a + .04, 2.25, -D_ / 2 - .006), (c - .04, 2.25, -D_ / 2 - .006)); M.mat('plain', '#5F7672', decay=.45); [M.box(a, yy, -D_ / 2 - .02, c, yy + .05, -D_ / 2 + .02, .004) for yy in (.45, 2.25)]
    with K.at(-W_ / 2, 0, 0, 90): M.box(-D_ / 2, .3, -.02, D_ / 2, 2.2, .02, .006); sign(K, 'insure', 0, 1.3, .023, h=1.45); sign(K, 'insure', 0, 1.3, -.023, h=1.45, ry=180)
    M.mat('wood_old', (.85, .8, .72)); [M.box(-1.3, .44, -.52 + i * .11, 1.3, .47, -.43 + i * .11, .005) for i in range(3)]; M.mat('plain', '#5F7672', decay=.45); [M.box(q - .03, 0, -.5, q + .03, .44, -.24, .005) for q in (-1.0, 0, 1.0)]; sign(K, 'lostcat', .6, 1.45, -D_ / 2 + .03, h=.4)
    with K.at(2.0, 0, .55): M.mat('zinc', decay=.35); M.cyl(.03, 0, 2.75, 8); sign(K, 'bus', 0, 2.4, .034, h=.6); sign(K, 'bus', 0, 2.4, -.034, h=.6, ry=180); M.box(-.25, 2.1, -.03, .25, 2.7, .03, .004)
    K.box(-W_ / 2, 0, -D_ / 2 - .04, W_ / 2, 2.3, -D_ / 2 + .04, 'metal'); K.box(-W_ / 2 - .04, .2, -D_ / 2, -W_ / 2 + .04, 2.3, D_ / 2, 'metal'); K.box(-1.3, 0, -.55, 1.3, .47, -.2, 'wood'); K.lamp(0, 2.25, 0, 'porch', .2); M.mat('plain', (1, .95, .85), lit=1.2); M.box(-.5, 2.32, -.06, .5, 2.35, .06, .004)
def trawler(K, L=11.5, B=3.6, tint='#8C3B32', cabin='#E6E1D3', dead=False):
    """Fishing boat along x, bow to +x, waterline at y = 0."""
    M, F = K.M, K.F; n, m = 21, 9; D0, D1 = -.9, 1.0; rows = []
    for i in range(n):
        t = i / (n - 1); b = B / 2 * (1 - max(0, (t - .5) / .5) ** 2.4) * (.80 + .20 * min(1, t * 3)); sh = D1 + 1.15 * max(0, (t - .35) / .65) ** 1.9 + .25 * (1 - t) ** 3; kl = D0 + .9 * max(0, (t - .75) / .25) ** 2; rows.append([(-L / 2 + L * t + (sh * .16 * max(0, (t - .8) / .2) * a), kl + (sh - kl) * a, b * (a ** .45 if a > 0 else 0) * (1 + .10 * a * t)) for a in np.linspace(0, 1, m)])
    G_ = np.array(rows); dk = .5
    for sg in (1, -1):
        Q = G_ * [1, 1, sg]
        for j0, j1, c, dc in ((0, 5, '#5A2A24', .35), (4, 5, '#E6E1D3', .2), (4, m - 1, tint, .40 if not dead else .85)):
            q = Q[:, j0:j1 + 1]; M.mat('plain', c, decay=dc); M.grid(q.transpose(1, 0, 2)[:, ::(1 if sg > 0 else -1)]); N_ = M.N[-1]; o = np.array([0, -.2, sg]); 
            if (N_ @ o).mean() < 0: M.N[-1] = -N_; M.T[-1] = M.T[-1][:, ::-1]
        M.mat('wood_old', (.8, .72, .6)); M.tube(list(Q[:, -1]), .055, 7); M.tube(list(Q[:, -3] * [1, 1, 1.01]), .035, 6)
        inn = np.array([[(q[-1][0], q[-1][1], q[-1][2] - .09), (q[-1][0], dk + .4 * max(0, (i / (n - 1) - .6) / .4) ** 2, q[-1][2] - .10)] for i, q in enumerate(G_)]) * [1, 1, sg]; M.mat('plain', '#B9BDB4', decay=.4); M.grid(inn.transpose(1, 0, 2)[:, ::(1 if sg > 0 else -1)]); N_ = M.N[-1]; 
        if (N_[:, 2] * -sg).mean() < 0: M.N[-1] = -N_; M.T[-1] = M.T[-1][:, ::-1]
    d_ = np.array([[(q[-1][0], dk + .4 * max(0, (i / (n - 1) - .6) / .4) ** 2, s * max(0, q[-1][2] - .09)) for s in (1, -1)] for i, q in enumerate(G_)]); M.mat('siding', '#8C8E84', decay=.6); M.grid(d_.transpose(1, 0, 2)); 
    if M.N[-1][:, 1].mean() < 0: M.N[-1] = -M.N[-1]; M.T[-1] = M.T[-1][:, ::-1]
    t = G_[0]; M.mat('plain', tint, decay=.4); M.poly([tuple(q) for q in t[::-1]] + [tuple(q * [1, 1, -1]) for q in t[1:]])
    if (M.N[-1][0] @ np.array([-1, 0, 0])) < 0: M.N[-1] = -M.N[-1]; M.T[-1] = M.T[-1][:, ::-1]
    x0, x1, H = .2, 2.7, 2.75; s = ('board', cabin, .35 if not dead else .8)
    with K.at((x0 + x1) / 2, dk, 0):
        w, d = x1 - x0, 1.9
        for q, a in (('front', w), ('back', w), ('left', d), ('right', d)):
            with K.face(q, w, d):
                ops = [(a * .12, 1.25, a * .46, 1.85), (a * .54, 1.25, a * .88, 1.85)] if q != 'left' else [(a * .3, .1, a * .7, 1.8)]; M.mat('siding', cabin, decay=s[2]); wall(M, a, H - .5, ops, 'flat'); [reveal(M, o, .06) for o in ops]
                for o in ops:
                    if q == 'left': M.mat('siding', '#5E7A84', decay=.5); M.box(o[0], o[1], -.07, o[2], o[3], -.04, .004)
                    else: K.G.quad((o[0], o[1], -.05), (o[2], o[1], -.05), (o[2], o[3], -.05), (o[0], o[3], -.05)); M.mat('plain', '#1E2222'); M.quad((o[0], o[1], -.4), (o[2], o[1], -.4), (o[2], o[3], -.4), (o[0], o[3], -.4))
        M.mat('plain', '#8A8F88', decay=.4); M.box(-w / 2 - .2, H - .5, -d / 2 - .2, w / 2 + .3, H - .40, d / 2 + .2, .03); F.mat('plain', '#3A3F40'); F.cyl(.07, H - .4, H + .5, 10, -.8, .4)
    M.mat('wood_old', (.85, .7, .5)); M.tube([(-.3, dk, 0), (-.3, dk + 6.0, 0)], .08, 8); M.tube([(-.3, dk + 1.4, 0), (-3.6, dk + 3.4, .5)], .05, 7); M.mat('steel', (.4, .4, .4)); [F.tube([(-.3, dk + 5.8, 0), q], .008, 4) for q in ((L / 2 - .1, 1.95, 0), (-3.4, 1.1, 1.3), (-3.4, 1.1, -1.3), (-3.6, dk + 3.4, .5))]
    F.mat('plain', '#5B6062', decay=.6); F.tube([(-2.4, dk + .45, -.6), (-2.4, dk + .45, .6)], .22, 12); [F.box(-2.65, dk, q - .04, -2.15, dk + .7, q + .04, .01) for q in (-.65, .65)]
    [lobster_pot(F, -4.2 + (i % 3) * .55 - .2, dk + (i // 3) * .36, -.7 + (i % 2) * .8, 90) for i in range(5)] if not dead else None; F.mat('plain', '#D2742F'); [F.lathe([(.0001, 0), (.12, .05), (.14, .2), (.1, .34), (.0001, .38)], 10, x=2.9 + i * .3, z=.5 - i * .3) for i in range(3)] if not dead else None
    F.mat('rubber'); [tire(F, x, .75, z_, .27, .16, chain=False) for x in (-2.5, .5) for z_ in ((B / 2 + .06),)]
def boats(out, K0):
    """Two that still work, five that do not (WORLD_DESIGN)."""
    for i, (x, z, ry, L, t, dead, tilt) in enumerate(((-33, 27.6, 183, 11.5, '#2F5A6B', False, 0), (-47, 27.4, 1, 10.5, '#8C3B32', False, 0), (-86.4, 45, 92, 11.0, '#5C6B4E', True, 5), (-86.6, 60, 88, 9.5, '#6E6A5E', True, -7), (-80.0, 53, 95, 10, '#7A4A3A', True, 11))):
        K = Kit(50 + i); m = np.eye(4)
        with K.M.at(rx=0), K.at(x, SEA - (.0 if not dead else .35), z, ry):
            with K.M.at(rx=tilt), K.F.at(rx=tilt), K.G.at(rx=tilt): trawler(K, L, L * .31, t, dead=dead)
            for sx in (-L * .42, L * .42):
                if abs(z - 27.5) < 1: K.F.mat('rope'); side = 1 if ry > 90 else -1; K.F.tube(sag((sx, 1.3, side * 1.2), (sx * 1.25, 2.9, side * 3.6), .25, 7), .022, 5)
        K.emit(out, f'boat_{i}', 80)
    for i, (x, z, ry, t) in enumerate(((-28.0, 31.8, 80, '#E4E1D6'), (-60.5, 26.4, 5, '#C9A23A'), (20, 49.4, 176, '#6E8CA0'), (-21, 49.3, 3, '#D9D4C6'))):
        K = Kit(70 + i)
        with K.at(x, SEA - .16, z, ry): hull(K.M, 4.2, 1.6, .7, t, inner='#A9B2AE'); K.F.mat('rope'); s = 1 if math.cos(math.radians(ry)) < 0 else -1; K.F.tube(sag((1.9, .75, 0), (2.7, 2.9, s * 2.2), .35, 7), .012, 5); K.F.mat('wood_old'); [K.F.beam((-1.2, .5, q), (1.4, .52, q * .6), .05, .03, .004) for q in (-.25, .3)]
        K.emit(out, f'dinghy_{i}', 80)
def basin(K):
    """Quay round the harbor basin: bollards, nets, crates, drums, gulls' work."""
    M, F = K.M, K.F; r = K.r; y = -.14
    for x in (-84, -72, -60, -48, -36, -28.5):
        with K.at(x, y, 23.72): bollard(M) if False else None
        with M.at(x, y, 23.35): bollard(M); K.box(x - .2, y, 23.15, x + .2, y + .48, 23.55, 'metal')
    M.mat('plain', '#7B8486', decay=.65)
    for a, c in ((-89, -73.5), (-70.5, -61.5), (-58.5, -49.5), (-46.5, -37.5), (-34.5, -29.5)): n = round((c - a) / 2.1); [M.cyl(.028, y - .05, y + .98, 7, a + (c - a) * i / n, 23.05) for i in range(n + 1)]; [M.tube([(a, y + q, 23.05), (c, y + q, 23.05)], .02, 7) for q in (.96, .55)]; K.box(a, y, 23.0, c, y + 1.0, 23.1, 'metal')
def build(out):
    for n, f, s in (('valdane', valdane, 21), ('bait', bait, 22), ('vacant', vacant, 23), ('steps_place', steps_place, 24), ('basin', basin, 25)): K = Kit(s); f(K); K.emit(out, n, 75 if n != 'steps_place' else 60)
    boats(out, None); K = Kit(31)
    for x in (-26, 27): street_lamp(K, x, 22.75, 180, order=.12)
    K.emit(out, 'lamps_front', 80)
