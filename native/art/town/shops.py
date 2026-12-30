"""Shops and public places: Harbor Road, Market Street, the auction hall, the junkyard. Sizes from plan.json (world axes)."""
from works import *
from fronts import *
import signs as SG

def dims(b): w, d, h = b['size']; return (d, w, h) if b['rotation'] % 180 else (w, d, h)
def felt(M, a, c, y, seed):
    """Bitumen felt with silver paint gone in places: water stands in the middle and by the outlet, mended strips are darker."""
    import ground as GR
    nx, nz = max(3, round(2 * a / .8)) + 1, max(3, round(2 * c / .8)) + 1; X, Z = np.meshgrid(np.linspace(-a, a, nx), np.linspace(c, -c, nz)); M.grid(np.stack([X, np.full(X.shape, y), Z], 2)); q = np.stack([X.ravel() + seed * 13.7, Z.ravel()], 1); r = random.Random(seed * 31)
    k = .72 + .5 * GR.noise(q, 1.7, seed) * GR.noise(q, 5, seed + 3) ** .5; ox, oz = r.choice((-1, 1)) * a * .8, r.choice((-1, 1)) * c * .8; k *= 1 - .34 * np.exp(-((X.ravel() - ox) ** 2 + (Z.ravel() - oz) ** 2) / 5.5); 
    for _ in range(2): u = r.uniform(-a, a); k *= 1 - .22 * (np.abs(X.ravel() - u) < .5)
    M.C[-1][:, :3] = np.clip(M.C[-1][:, :3] * (k[:, None] * np.array([1.02, 1, .95])) ** .8, 0, 1)
def flat_roof(K, w, d, H, cap=.35, tint=(.62, .615, .60), capt=(.80, .79, .75), seed=1):
    """Felt roof behind a parapet: the walls go up to H, the felt lies `cap` lower."""
    M, F = K.M, K.F; y = H - cap; t = .24; M.mat('felt', tint); a, c = w / 2 - t, d / 2 - t; felt(M, a, c, y, seed)
    for q in (((-a, c), (a, c)), ((a, c), (a, -c)), ((a, -c), (-a, -c)), ((-a, -c), (-a, c))): (x0, z0), (x1, z1) = q; M.quad((x0, y, z0), (x0, H, z0), (x1, H, z1), (x1, y, z1)); 
    M.mat('concrete', capt, decay=.2); [M.box(*q, .012) for q in ((-w / 2 - .05, H - .01, d / 2 - t - .03, w / 2 + .05, H + .08, d / 2 + .06), (-w / 2 - .05, H - .01, -d / 2 - .06, w / 2 + .05, H + .08, -d / 2 + t + .03), (-w / 2 - .06, H - .01, -d / 2 + t + .03, -w / 2 + t + .03, H + .08, d / 2 - t - .03), (w / 2 - t - .03, H - .01, -d / 2 + t + .03, w / 2 + .06, H + .08, d / 2 - t - .03))]
    r = random.Random(seed); F.mat('zinc', (.7, .71, .71), decay=.4)
    for _ in range(2): x, z = r.uniform(-w * .3, w * .3), r.uniform(-d * .3, d * .3); F.cyl(.09, y, y + .7, 9, x, z); F.lathe([(.16, y + .68), (.02, y + .8)], 9, x=x, z=z)
def shutterbox(K, o, tint='#8C9294', drop=0.0, z=-.12, decay=.38):
    """Roller shutter in an opening, let down by `drop` 0..1 of its height; 1 is shut."""
    M = K.M; w = o[2] - o[0]; y0 = o[3] - (o[3] - o[1]) * drop; n = max(1, round((o[3] - y0) / .11)); pr = []
    M.mat('steel', '#5A5F60', decay=.4); [M.box(u, o[1], z - .05, u + .07, o[3], z + .05, .004, 'xXZ') for u in (o[0], o[2] - .07)]; M.mat('sheet', tint, decay=decay); M.box(o[0], o[3] - .32, z - .20, o[2], o[3], z + .06, .01, 'ZyY')
    if drop > .02:
        ys = np.linspace(y0, o[3], n * 3 + 1); zz = [z + (.022 if i % 3 == 1 else .016 if i % 3 == 2 else 0) for i in range(len(ys))]; M.grid(np.array([[(u, y, q) for u in (o[0] + .05, o[2] - .05)] for y, q in zip(ys, zz)]), smooth=False); M.mat('steel', '#5A5F60', decay=.4); M.box(o[0] + .05, y0 - .03, z - .02, o[2] - .05, y0 + .06, z + .04, .005)
def hang_sign(K, name, x, y, w, z=.10, lit=0, back=None, pad_=.12, frame=True):
    a = SG.L[name][0] / SG.L[name][1]; h = w / a
    if back: K.M.mat('plain', back, decay=.18); K.M.box(x - w / 2 - pad_, y - h / 2 - pad_ * .6, .0, x + w / 2 + pad_, y + h / 2 + pad_ * .6, z, .012)
    sign(K, name, x, y, z + .004, w=w, lit=lit)
def lamps_over(K, x0, x1, y, n, order=.2):
    """Swan-neck lamps over a sign."""
    for i in range(n): x = x0 + (x1 - x0) * (i + .5) / n; K.F.mat('plain', '#2C3134'); K.F.tube([(x, y, .02), (x, y + .30, .15), (x, y + .26, .62), (x, y + .12, .66)], .013, 6, bend=.12); K.F.lathe([(.02, y + .14), (.05, y + .10), (.14, y - .0)], 10, x=x, z=.66); K.M.mat('plain', (1, .84, .6), lit=1 + order); K.M.lathe([(.0001, y - .02), (.04, y + .0), (.045, y + .05)], 8, x=x, z=.66)
    K.lamp((x0 + x1) / 2, y + .1, 1.0, 'sign', order)
def awning(K, o, y, tint, tint2='#E9E4D6', out=1.15, fall=.55):
    F = K.M; n = max(4, round((o[2] - o[0]) / .28)); w = (o[2] - o[0]) / n
    for i in range(n):
        F.mat('fabric', tint if i % 2 else tint2, decay=.15); a, b = o[0] + i * w, o[0] + (i + 1) * w; q = [(a, y, .04), (a, y - fall, out), (b, y - fall, out), (b, y, .04)]; F.quad(*q); F.quad(*[(x, y_ - .006, z_) for x, y_, z_ in q[::-1]]); v = [(a, y - fall, out), (a, y - fall - .2, out + .01), (b, y - fall - .2, out + .01), (b, y - fall, out)]; F.quad(*v); F.quad(*v[::-1])
    K.F.mat('steel', (.6, .6, .6)); [K.F.tube([(q, y - fall - .01, out), (q, y - fall - .06, .05)], .011, 5) for q in (o[0] + .06, o[2] - .06)]

def shop_house(K, i, nm, s, paint, trim, ups, shop, dr, dstyle='glass', roof='flat', seed=1, sign_w=None, aw=None, lit=.2, upper=None, lamps=0, sidewin=True, sill=.5, tone=None, roof_t='#5A5C5E', night=.35):
    """Shop below, people above. ups: middles of the upper windows; shop: (u0, u1) of the shop windows; dr: (u0, u1) of the doors."""
    p = plot(i); b = p['buildings'][0]; w, d, h = dims(b); M, F = K.M, K.F; r = K.r
    with seat(K, p, b):
        H = h if roof == 'flat' else h * .80; rise = h - H; fy = 2.62; K.lit = night
        M.mat('concrete', (.8, .79, .76)); M.box(-w / 2 - .04, -1.0, -d / 2 - .04, w / 2 + .04, .02, d / 2 + .05, .01, 'xXzZY')
        up = [(u - .48, 4.0, u + .48, 5.45) for u in ups]; so = [(a, sill, c, 2.50) for a, c in shop]; do = [(a, .02, c, 2.30) for a, c in dr]; ops = so + do + up
        with K.face('front', w, d):
            dress(K, s, ops, w, H, 0, trim=trim, upper=upper, split=3.35 if upper else None); K.lit = lit
            M.mat('siding', paint, decay=.30)  # painted shopfront: pilasters, fascia, cornice
            ed = sorted([o for o in so + do]); x0, x1 = ed[0][0] - .32, ed[-1][2] + .32; cuts = [x0] + sum([[o[0], o[2]] for o in ed], []) + [x1]
            for a, c in zip(cuts[::2], cuts[1::2]): M.box(a, .0, .0, c, fy, .06, .008, 'xXYZ'); (M.box(a + .04, .12, .055, c - .04, fy - .14, .075, .006) if c - a > .2 else None)
            for o in so: M.box(o[0], .0, .0, o[2], o[1], .05, .008, 'YZ'); [M.box(o[0] + .08 + k * (o[2] - o[0] - .08) / n_, .08, .045, o[0] + (k + 1) * (o[2] - o[0] - .08) / n_, o[1] - .12, .065, .006) for n_ in (max(1, round((o[2] - o[0]) / .9)),) for k in range(n_)]
            for o in ed: M.box(o[0], o[3], .0, o[2], fy, .05, .006, 'yYZ')
            M.box(x0 - .02, fy, .0, x1 + .02, fy + .62, .11, .01); M.box(x0 - .10, fy + .62, .0, x1 + .10, fy + .74, .24, .015); M.box(x0 - .06, fy - .06, .0, x1 + .06, fy, .15, .01); sign(K, nm, (x0 + x1) / 2, fy + .31, .115, w=sign_w or min(SG.L[nm][0], x1 - x0 - .3)); 
            for o in so: M.mat('siding', paint, decay=.2); reveal(M, o, .12); shop_window(K, o, trim, max(1, round((o[2] - o[0]) / 1.5)), lit=.05 + .5 * r.random() * .3, dep=2.8, tone=tone)
            for k, o in enumerate(do): M.mat('siding', paint, decay=.2); reveal(M, o, .16); door(K, o, dstyle if k == 0 else 'half', paint if dstyle != 'glass' else trim, trim, depth=.16, lit=.15); M.mat('concrete', (.9, .9, .87)); M.box(o[0] - .1, -.4, .0, o[2] + .1, .02, .34, .012)
            if lamps: lamps_over(K, x0 + .3, x1 - .3, fy + .80, lamps)
            for o in up: win(K, o, s if not upper else upper, trim, 'sash', r.choice(['drapes', 'net', 'blind', 'auto']), night * r.uniform(.3, 1.6)); 
            if aw:
                for o in so: awning(K, (o[0] - .15, 0, o[2] + .15), fy - .02, aw)
            [decal(K, 'runs', u, 3.7, .035, 1.5, .9, a=.45) for u in ups]; M.mat('concrete', (.93, .92, .88)); M.box(-.04, H - .55, .0, w + .04, H - .40, .09, .012) if roof == 'flat' else None
        for q, a in (('back', w), ('left', d), ('right', d)):
            sw = [(a * .3 - .4, 4.05, a * .3 + .4, 5.3), (a * .72 - .4, 4.05, a * .72 + .4, 5.3)] if sidewin and (q == 'back' or a > 9) else []; bd = [(a * .5 - .5, .02, a * .5 + .5, 2.1)] if q == 'back' else []
            with K.face(q, w, d):
                dress(K, s, sw + bd, a, H, rise if q != 'back' else 0, trim=trim, base=-.8, sea=.1, upper=upper, split=3.35 if upper else None); [win(K, o, s if not upper else upper, trim, 'sash', lit=.4) for o in sw]; [door(K, o, 'flush', '#6A6F6B', trim, decay=.5) for o in bd]; decal(K, 'damp', a / 2, .6, .012, a * .95, 1.5, a=.35); decal(K, 'runs_b', a * .5, H - .7, .013, a * .95, 1.3, a=.5)
                if q != 'back': downpipe(K, .25, H - .5, .09, .02, -.2)
        if roof == 'flat': flat_roof(K, w, d, H, seed=seed)
        else: gable_roof(K, w, d, H, rise, oe=.3, og=.12, kind=roof, tint=roof_t, trim=trim, pipes=((1, 1),))
        K.box(-w / 2, -.5, -d / 2, w / 2, H, d / 2, 'concrete'); K.occlude(-w / 2 + .3, 0, -d / 2 + .3, w / 2 - .3, H - .2, d / 2 - .4); chimney(K, w / 2 - .5, -d * .15, H - .6, h + 1.2, pots=2); aerial(F, w * .15, H - .4 if roof == 'flat' else h, -d * .2, 1.9, 30); K.lit = 0
        yield_ = (w, d, H); return yield_

def diner(K):
    p = plot('D1'); b = p['buildings'][0]; w, d, h = dims(b); M, F = K.M, K.F; H = h - .55; R_ = '#A8322B'; ST = (.80, .81, .82)
    with seat(K, p, b):
        M.mat('concrete', (.85, .84, .8)); M.box(-w / 2 - .08, -.3, -d / 2 - .08, w / 2 + .08, .30, d / 2 + .08, .012)
        fr = [(1.45, .32, 2.55, 2.45)] + [(3.2 + i * 1.72, 1.12, 4.72 + i * 1.72, 2.42) for i in range(5)]; sd = [(.75 + i * 1.72, 1.12, 2.27 + i * 1.72, 2.42) for i in range(5)]
        for q, a, ops in (('front', w, fr), ('right', d, sd), ('left', d, sd[:3]), ('back', w, [(5, .32, 6, 2.35), (8, 1.5, 9, 2.2)])):
            with K.face(q, w, d):
                M.mat('plain', '#EDE8DA', decay=.15); wall(M, a, H, ops, 'flat', base=.30); [reveal(M, o, .10) for o in ops]
                if q == 'back': door(K, ops[0], 'flush', '#7C8486', '#C9CCC8', decay=.4); window(K, ops[1], 'metal', '#C9CCC8', fill='blind', lit=.1); decal(K, 'grime', 7, 1.2, .012, 3, a=.6); M.mat('zinc'); M.box(2, 1.9, .0, 2.7, 2.6, .5, .02); continue
                cut = sorted([(o[0], o[2]) for o in ops if o[1] < .6]); edges = [0] + [v for c in cut for v in c] + [a]; M.mat('zinc', ST, decay=.06)
                for x0, x1 in zip(edges[::2], edges[1::2]):  # fluted steel below, red bands, steel above
                    n = max(4, round((x1 - x0) / .10)); xs = np.linspace(x0, x1, n * 2 + 1); M.mat('zinc', ST, decay=.05); M.grid(np.array([[(x, y, .018 if k % 2 else .034) for k, x in enumerate(xs)] for y in (.32, .92)]), smooth=True); M.mat('plain', R_, decay=.12); M.box(x0, .92, .0, x1, 1.05, .042, .006); M.mat('zinc', ST); M.box(x0, 1.05, .0, x1, 1.10, .055, .006)
                M.mat('zinc', ST, decay=.05); M.box(-.03, 2.55, .0, a + .03, 2.62, .07, .008); M.mat('plain', R_, decay=.15); M.box(-.03, 2.62, .0, a + .03, 2.98, .05, .008); M.mat('zinc', ST, decay=.05); M.box(-.04, 2.98, .0, a + .04, 3.05, .08, .008); [M.box(-.04, 3.05 + k * .2, .0, a + .04, 3.05 + k * .2 + .17, .05 - .012 * k, .01) for k in range(3)]
                for k, o in enumerate(ops):
                    if o[1] < .6: door(K, o, 'glass', '#C9CCC8', '#C9CCC8', depth=.10, lit=.05); continue
                    M.mat('zinc', ST); [M.box(*v, .006) for v in ((o[0] - .06, o[1] - .05, .0, o[2] + .06, o[1], .07), (o[0] - .06, o[3], .0, o[2] + .06, o[3] + .05, .06), (o[0] - .06, o[1], .0, o[0], o[3], .05), (o[2], o[1], .0, o[2] + .06, o[3], .05))]; window(K, o, 'metal', '#C9CCC8', .10, fill='', rm=False, munt=(1, 1)); blind(K, o, drop=.18, lit=.05)
        # inside: one real room with booths, counter and lamps
        a, c = w / 2 - .14, d / 2 - .14; L_ = .06; M.mat('floorboard', (.5, .42, .38), lit=L_); y = .32; M.quad((-a, y, c), (a, y, c), (a, y, -1.6), (-a, y, -1.6)); M.mat('plaster', (.72, .66, .52), lit=L_); M.quad((-a, y, -1.6), (a, y, -1.6), (a, H, -1.6), (-a, H, -1.6)); M.mat('plain', (.85, .83, .76), lit=L_); M.quad((-a, H - .3, -1.6), (a, H - .3, -1.6), (a, H - .3, c), (-a, H - .3, c))
        for x in np.arange(-3.4, 5.4, 1.72):
            for sg in (-1, 1): F.mat('fabric', R_, lit=L_ * .6); F.box(x + sg * .62 - .11, y, c - 1.45, x + sg * .62 + .11, y + 1.0, c - .12, .03); F.box(x + sg * .42 - .15, y, c - 1.45, x + sg * .42 + .15, y + .46, c - .12, .03)
            F.mat('plain', '#E8E1CF', lit=L_ * .6); F.box(x - .3, y + .72, c - 1.35, x + .3, y + .76, c - .1, .008); F.mat('zinc'); F.cyl(.03, y, y + .72, 7, x, c - .7); M.mat('plain', (1, .82, .56), lit=1.05); M.lathe([(.0001, 2.02), (.08, 2.03), (.10, 2.10), (.04, 2.2)], 9, x=x, z=c - .8); F.mat('plain', '#2C3134'); F.cyl(.006, 2.2, H - .3, 4, x, c - .8)
        M.mat('zinc', ST, lit=L_ * .4); M.box(-3.6, y, -.55, 5.0, y + 1.02, .0, .02); M.mat('plain', '#B8443A', lit=L_ * .5); M.box(-3.7, y + 1.02, -.62, 5.1, y + 1.07, .08, .01)
        for x in np.arange(-3.2, 4.9, .8): F.mat('zinc'); F.cyl(.03, y, y + .68, 7, x, .42); F.mat('fabric', R_, lit=L_ * .5); F.lathe([(.0001, y + .78), (.17, y + .77), (.18, y + .70), (.15, y + .67), (.0001, y + .67)], 12, x=x, z=.42)
        F.mat('plain', '#C9CCC8', lit=L_ * .5); F.box(-1.6, y + 1.07, -1.5, -.6, y + 1.6, -1.1, .02); F.box(1.2, y, -1.58, 2.4, y + 1.9, -1.0, .02); [F.box(-3.5 + k * .5, 2.0, -1.58, -3.2 + k * .5, 2.0 + .3, -1.5, .01) for k in range(4)]; K.lamp(0, 2.6, 2.6, 'shop', .05); K.lamp(-3.2, 2.6, c + .8, 'porch', .05)
        flat_roof(K, w, d, h - .25, .25, seed=4); M.mat('zinc', ST); M.box(-w / 2 - .02, H - .02, -d / 2 - .02, w / 2 + .02, h - .24, d / 2 + .02, .01, 'xXzZ')
        for z_, ry in ((d / 2 - .9, 0),): M.mat('steel', '#4A4F51', decay=.4); [M.beam((x, h - .3, z_), (x, h + 1.45, z_), .07, .07, .004) for x in (-2.4, 0, 2.4)]; [M.beam((x, h - .2, z_ - 1.2), (x, h + 1.0, z_ - .04), .05, .05, .004) for x in (-2.4, 2.4)]; M.mat('plain', '#23383E', decay=.15); M.box(-3.5, h + .22, z_, 3.5, h + 1.5, z_ + .16, .02); sign(K, 'diner', 0, h + .86, z_ + .165, w=6.7, lit=.08); sign(K, 'diner', 0, h + .86, z_ - .005, w=6.7, ry=180); K.lamp(0, h + .9, z_ + 1.4, 'sign', .08)
        K.lamp(0, 0, 0, 'shop', .9) if False else None; F.mat('zinc', (.7, .7, .7), decay=.4); F.lathe([(.22, h - .3), (.22, h + .5), (.34, h + .52), (.34, h + .7), (.0001, h + .8)], 12, x=2.6, z=-3); K.box(-w / 2, -.2, -d / 2, w / 2, h, d / 2); K.occlude(-w / 2 + .5, 0, -d / 2 + .3, w / 2 - .5, H - .2, -1.8)
        with K.at(-4, .30, d / 2): steps(K, 1.8, 2, rise=.15, landing=.9); M.mat('zinc', ST); [M.tube([(s_ * .85, -.3, 1.3), (s_ * .85, .82, 1.3), (s_ * .85, .9, .1)], .02, 7, bend=.06) for s_ in (-1, 1)]
        with K.at(3.0, 0, d / 2 + 1.3): bench(M, R_)
        wheel_bin(F, -3, -d / 2 - .6, 0); wheel_bin(F, -2.3, -d / 2 - .65, 5); sign(K, 'open', -w / 2 + 2.0 + .75, 1.9, d / 2 + .02, w=.45, lit=.02) if False else None
        with K.at(.6, 0, d / 2 + 2.0, 8): F.mat('wood_old'); [F.beam((q, 0, .22 * k), (q, .95, 0), .03, .04, .003) for q in (-.3, .3) for k in (-1, 1)]; [F.box(-.33, .2, 0, .33, .9, .02, .003)] if False else None; F.mat('plain', '#23292B'); F.beam((0, .15, .20), (0, .92, .02), .6, .02, .003, up=(0, 0, 1))
def pump(K, x, z, no=0):
    M, F = K.M, K.F; M.mat('plain', '#E9E5D8', decay=.18); M.box(x - .36, .16, z - .24, x + .36, 1.62, z + .24, .02); M.mat('plain', '#1F6A78', decay=.12); M.box(x - .38, 1.62, z - .26, x + .38, 1.88, z + .26, .02); M.box(x - .37, .16, z - .25, x + .37, .5, z + .25, .015)
    for sg in (-1, 1): F.mat('plain', '#15191A'); F.box(x - .26, 1.18, z + sg * .245 - .006, x + .26, 1.50, z + sg * .245 + .006, .003); F.mat('plain', '#C9D6C0', lit=1.0); [F.box(x - .20, y, z + sg * .252 - .003, x + .10, y + .08, z + sg * .252 + .003, .001) for y in (1.24, 1.37)]; F.mat('rubber'); F.tube([(x + .37, 1.35, z + sg * .1), (x + .56, 1.1, z + sg * .12), (x + .58, .45, z + sg * .16), (x + .46, .35, z + sg * .2), (x + .42, .9, z + sg * .2)], .016, 6, bend=.12); F.mat('plain', '#A5342B' if sg > 0 else '#2F6B4A'); F.box(x + .37, .86, z + sg * .2 - .03, x + .44, 1.1, z + sg * .2 + .03, .008)
    K.box(x - .38, 0, z - .26, x + .38, 1.9, z + .26, 'metal')
    [sign(K, f'no{no}', x, 1.75, z + sg * .264, w=.21, ry=0 if sg > 0 else 180, lit=.05) for sg in (-1, 1)] if no else None
def gas(K):
    p = plot('B2'); M, F = K.M, K.F; r = K.r; f = p['floor']; TE = '#1F6A78'; IV = '#E9E5D8'; b = bld(p, 'canopy'); w, d, h = b['size']
    with seat(K, p, b):
        y = h - .78; M.mat('sheet', '#DDDAD0', decay=.12); M.quad((-w / 2 + .1, y, -d / 2 + .1), (w / 2 - .1, y, -d / 2 + .1), (w / 2 - .1, y, d / 2 - .1), (-w / 2 + .1, y, d / 2 - .1)); M.mat('felt', (.62, .615, .60)); felt(M, w / 2 - .1, d / 2 - .1, h - .1, 42)
        for q, a in (('front', w), ('back', w), ('left', d), ('right', d)):
            with K.face(q, w, d): M.mat('plain', IV, decay=.16); M.box(-.02, y - .02, -.10, a + .02, h, .0, .01); M.mat('plain', TE, decay=.12); M.box(-.03, y + .06, .0, a + .03, y + .26, .02, .004); M.mat('plain', '#D9782F'); M.box(-.03, y + .28, .0, a + .03, y + .33, .02, .004); (sign(K, 'tern', a / 2, h - .24, .012, h=.36, lit=.04) if q in ('front', 'back') else None); decal(K, 'runs', a * .4, h - .3, .024, a * .7, .5, a=.3)
        for x in (-4.4, 4.4):
            for z in (-1.6, 1.6): M.mat('plain', IV, decay=.25); M.box(x - .14, 0, z - .14, x + .14, y, z + .14, .015); M.mat('plain', TE, decay=.2); M.box(x - .16, .0, z - .16, x + .16, 1.1, z + .16, .015); K.box(x - .16, 0, z - .16, x + .16, 3, z + .16, 'metal')
            M.mat('concrete', (.95, .94, .9)); M.box(x - .62, -.1, -2.6, x + .62, .16, 2.6, .05); K.box(x - .62, -.1, -2.6, x + .62, .16, 2.6); M.mat('plain', '#D9A93A', decay=.3); [M.tube([(x - .45, .1, z), (x - .45, .75, z), (x + .45, .75, z), (x + .45, .1, z)], .04, 8, bend=.1) for z in (-2.45, 2.45)]
            with K.at(x, 0, 0, 90): pump(K, -.62, 0, 1 if x < 0 else 3); pump(K, .62, 0, 2 if x < 0 else 4)
            with K.at(x, 0, 0): oil_rack(K)
            F.mat('plain', '#2F6B8C'); F.box(x - .14, .16, -2.18, x + .14, .5, -1.98, .02); bin_round(F, x, 2.15)
        for x in (-4.6, 0, 4.6):
            for z in (-2.4, 2.4): M.mat('plain', (1, .97, .88), lit=1.04); M.box(x - .55, y - .03, z - .22, x + .55, y - .005, z + .22, .004)
        for x in (-4.4, 4.4): K.lamp(x, y - .2, 0, 'canopy', .04)
        [decal(K, n, x, .012, z, s, rx=-90, ry=a, a=q) for n, x, z, s, a, q in (('oil_a', -6, .5, 1.5, 0, .7), ('oil_b', -2.6, -1, 1.6, 40, .8), ('oil_c', 2.5, 1.2, 1.4, 0, .7), ('oil_a', 6.2, -.6, 1.7, 90, .7), ('tires', -2.5, 1.5, 1.7, 90, .3))]
    b = bld(p, 'kiosk'); w, d, h = b['size']
    with seat(K, p, b):
        fr = [(.5, .5, 3.7, 2.45), (3.95, .04, 4.95, 2.35), (5.2, .5, 8.5, 2.45)]; M.mat('concrete', (.9, .9, .87)); M.box(-w / 2 - .1, -.3, -d / 2 - .1, w / 2 + .1, .03, d / 2 + 1.2, .015); K.box(-w / 2 - .1, -.3, d / 2, w / 2 + .1, .03, d / 2 + 1.2)
        for q, a, ops in (('front', w, fr), ('back', w, [(3.5, .04, 4.5, 2.1)]), ('left', d, [(2.4, 1.0, 5.2, 2.4)]), ('right', d, [])):
            with K.face(q, w, d):
                M.mat('render', IV, decay=.22); wall(M, a, h - .4, ops, 'flat', base=0); [reveal(M, o, .12) for o in ops]; M.mat('plain', TE, decay=.16); M.box(-.02, .0, .0, a + .02, .28, .02, .004) if q != 'front' else None
                M.mat('plain', IV, decay=.15); M.box(-.35, h - .72, .0, a + .35, h - .02, .35, .01); M.mat('plain', TE, decay=.1); M.box(-.36, h - .70, .34, a + .36, h - .54, .36, .004); M.mat('plain', '#D9782F'); M.box(-.36, h - .52, .34, a + .36, h - .47, .36, .004)
                if q == 'front': shop_window(K, ops[0], '#C9CCC8', 3, lit=.03, dep=3); shop_window(K, ops[2], '#C9CCC8', 3, lit=.03, dep=3); door(K, ops[1], 'glass', '#C9CCC8', '#C9CCC8', depth=.12, lit=.03); sign(K, 'tern', a / 2, h - .26, .362, h=.38, lit=.03); [(F.mat('plain', r.choice(['#D9782F', '#EFE3B8', '#A5342B', '#2F6B8C'])), F.box(x, y, -.32, x + .16, y + r.uniform(.12, .24), -.24, .01)) for y in (.55, .95, 1.35) for x in np.arange(5.4, 8.2, .26)]; sign(K, 'insure', 1.2, 1.35, -.09, h=.8)
                elif q == 'left': shop_window(K, ops[0], '#C9CCC8', 2, lit=.03, dep=2, stall=False)
                elif q == 'back': door(K, ops[0], 'flush', '#6A6F6B', '#C9CCC8', decay=.5)
        flat_roof(K, w + .7, d + .7, h - .02, .1, seed=5); K.box(-w / 2, 0, -d / 2, w / 2, h, d / 2); K.occlude(-w / 2 + .3, 0, -d / 2 + .2, w / 2 - .3, h - .6, d / 2 - 3.2); K.lamp(0, 2.6, d / 2 + .6, 'shop', .03)
        gas_front(K, (w, d), None)
        with K.at(3.4, .03, d / 2 + .5): vending(K)
        with K.at(-3.6, .03, d / 2 + .55): ice_box(K)
        for i in range(3): F.mat('wood_old'); F.box(1.2, .06 + i * .4, d / 2 + .25, 2.3, .10 + i * .4, d / 2 + .7, .004) if False else None
    with K.at(0, f, 0):
        x, z = 94.2, 8.2; M.mat('steel', '#C9CCC8', decay=.3); [M.box(x + s * .75 - .07, -.3, z - .07, x + s * .75 + .07, 4.9, z + .07, .008) for s in (-1, 1)]; M.mat('plain', '#17333A', decay=.1); M.box(x - 1.0, 1.75, z - .12, x + 1.0, 4.95, z + .12, .02); sign(K, 'tern_board', x, 3.35, z + .124, h=3.0, lit=.03); sign(K, 'tern_board', x, 3.35, z - .124, h=3.0, ry=180, lit=.03); K.box(x - 1, 0, z - .12, x + 1, 5, z + .12, 'metal'); K.lamp(x, 3.4, z + 1.6, 'sign', .03)
        gas_yard(K)
        with K.at(134.6, 0, -4.5, -90): F.mat('plain', '#C9CCC8', decay=.3); F.box(-.22, 0, -.16, .22, 1.35, .16, .02); F.mat('plain', '#A5342B'); F.box(-.2, .95, .16, .2, 1.28, .175, .004); hose(K, .4, .1)
        with K.at(90, 0, -22): chain_fence(K, 48, 1.8, 3.0, decay=.4)
        BEDS.append((90.5, -21.6, 137.5, -19.8, 'waste', f)); BEDS.append((90.4, 7.4, 93, 10.4, 'rough', f))
def vending(K):
    M = K.M; M.mat('plain', '#A5342B', decay=.18); M.box(-.45, .04, -.38, .45, 1.85, .38, .02); M.mat('plain', '#EFE8D6', lit=.02 + 1); M.box(-.38, .75, .38, .22, 1.72, .392, .004); K.F.mat('plain', '#15191A'); K.F.box(.26, .9, .38, .40, 1.5, .395, .003); K.F.box(-.3, .22, .38, .2, .42, .395, .004); [(K.F.mat('plain', c), K.F.box(-.34 + i * .14, .82, .392, -.24 + i * .14, 1.02, .40, .002)) for i, c in enumerate(('#A5342B', '#2F6B8C', '#D9A93A', '#2F6B4A'))]; K.box(-.45, 0, -.38, .45, 1.85, .38, 'metal'); K.lamp(0, 1.3, .9, 'sign', .02)
def ice_box(K): M = K.M; M.mat('plain', '#DDE3E2', decay=.2); M.box(-.68, .06, -.36, .68, 1.6, .36, .03); M.mat('plain', '#B9C2C4', decay=.2); [M.box(q, .85, .36, q + .60, 1.42, .385, .012) for q in (-.63, .03)]; sign(K, 'ice', 0, .5, .366, w=1.05); K.box(-.68, 0, -.36, .68, 1.6, .36, 'metal')
def carwash(K):
    p = plot('B1'); b = p['buildings'][0]; w, d, h = dims(b); M, F = K.M, K.F; r = K.r; BL = '#2E6E8C'; f = p['floor']
    with seat(K, p, b):
        M.mat('concrete', (.84, .85, .84)); M.box(-w / 2 - .3, -.2, -d / 2 - .3, w / 2 + .3, .012, d / 2 + .6, .01); H = h - .75; P_ = w / 3
        for i in range(4):
            x = -w / 2 + P_ * i; M.mat('block', (.93, .94, .92), decay=.12); M.box(x - .12, 0, -d / 2, x + .12, H, d / 2, .01, 'xXzZ'); M.mat('plain', BL, decay=.3); M.box(x - .13, .0, -d / 2 - .01, x + .13, 1.05, d / 2 + .01, .006, 'xXzZ'); K.box(x - .13, 0, -d / 2, x + .13, H, d / 2); M.mat('plain', '#D9A93A', decay=.3); M.cyl(.09, -.1, .95, 12, x, d / 2 + .5); M.lathe([(.09, .95), (.07, 1.0), (.0001, 1.02)], 12, x=x, z=d / 2 + .5); K.box(x - .1, 0, d / 2 + .4, x + .1, 1, d / 2 + .6, 'metal'); decal(K, 'moss', x, .5, d / 2 + .012, .25, .9, a=.6)
        for i in range(3):
            x = -w / 2 + P_ * (i + .5); M.mat('steel', (.4, .4, .4), decay=.5); [M.box(x - .2, .0, z, x + .2, .018, z + .03, 0, 'Y') for z in np.arange(-1.6, 1.6, .06)]; M.mat('plain', '#0C0F10'); M.box(x - .2, .012, -1.6, x + .2, .014, 1.6, 0, 'Y'); M.mat('plain', (1, .98, .92), lit=1.06); [M.box(x - .9, H - .07, z - .06, x + .9, H - .02, z + .06, .004) for z in (-1.9, 1.7)]; K.lamp(x, H - .4, 0, 'shop', .06)
            xw = x + P_ / 2 - .13  # lance, hose and coin box on the right wall
            F.mat('plain', '#C9CCC8', decay=.2); F.box(xw - .18, 1.0, -.9, xw, 1.55, -.45, .015); F.mat('plain', '#A5342B'); F.box(xw - .185, 1.35, -.85, xw - .18, 1.5, -.5, .002); F.mat('rubber'); F.tube([(xw - .05, H - .3, .2), (xw - .3, H - .5, .5), (xw - .12, 1.0, 1.2), (xw - .2, .15, .9), (xw - .1, .9, .4)], .015, 6, bend=.25); F.mat('steel'); F.tube([(xw - .1, .9, .4), (xw - .08, 1.9, .3)], .012, 6); F.mat('steel', (.5, .5, .5)); F.tube([(x, H - .12, 0), (x + 1.2, H - .16, .1)], .02, 6); decal(K, 'mud', x, .016, .8, 4, rx=-90, a=.25)
        M.mat('sheet', '#D9DAD4', decay=.2); M.quad((-w / 2, H, -d / 2), (w / 2, H, -d / 2), (w / 2, H, d / 2), (-w / 2, H, d / 2)); flat_roof(K, w + .3, d + .3, h, .15, seed=6)
        for q, a in (('front', w + .3), ('back', w + .3), ('left', d + .3), ('right', d + .3)):
            with K.face(q, w + .3, d + .3): M.mat('plain', BL, decay=.2); M.box(-.0, H - .05, -.12, a, h, .0, .01); M.mat('plain', '#E9E5D8', decay=.15); M.box(-.02, H + .0, .0, a + .02, H + .10, .02, .004); (sign(K, 'carwash', a / 2, H + .43, .012, h=.62, lit=.06) if q == 'front' else None); decal(K, 'runs', a / 2, H + .4, .025, a * .8, .7, a=.35)
    with K.at(0, f, 0):
        for x in (50.0, 52.6):  # vacuum posts
            with K.at(x, 0, 5.0): M.mat('concrete'); M.box(-.4, -.1, -.4, .4, .12, .4, .02); M.mat('plain', '#D9A93A', decay=.25); M.lathe([(.26, .12), (.26, 1.1), (.20, 1.25), (.0001, 1.28)], 16); M.mat('plain', '#2C3134'); M.box(-.12, .8, .2, .12, 1.05, .29, .01); F.mat('rubber'); F.tube([(.2, 1.0, 0), (.5, 1.5, 0), (.75, .8, .1), (.5, .2, .2), (.3, .6, .25)], .028, 7, bend=.3); K.box(-.4, 0, -.4, .4, 1.25, .4, 'metal')
        drum(F, 76.2, -8.6, '#2E6E8C'); drum(F, 76.9, -8.4, '#2E6E8C'); drum(F, 76.5, -7.7, '#D9D4C6'); wheel_bin(F, 78.2, -9.5, 0)
        with K.at(46, 0, -22): board_fence(M, 38, 1.8, (.85, .85, .83)); K.box(0, 0, -.06, 38, 1.8, .06, 'wood')
        street_lamp(K, 80.5, 8.8, 180, 7.5, 1.6, 0, order=.3); BEDS.append((46.4, -21.6, 83.6, -19.5, 'waste', f)); BEDS.append((82.2, -19, 83.7, 9, 'rough', f)); [decal(K, n, x, .012, z, s, rx=-90, ry=a, a=q) for n, x, z, s, a, q in (('mud', 60, 0, 5, 0, .4), ('mud', 71, 1, 5, 90, .4), ('crack_a', 77, 3, 4, 0, .8), ('oil_b', 55, 3, 1.4, 0, .6))]

def customs(K):
    p = plot('B3'); b = p['buildings'][0]; w, d, h = dims(b); M, F = K.M, K.F; H = 7.1; s = ('render', '#D8CBA9', .30); T_ = '#EDE6D3'
    with seat(K, p, b):
        M.mat('stone', (1, 1, 1)); M.box(-w / 2 - .08, -.3, -d / 2 - .08, w / 2 + .08, .55, d / 2 + .08, .02); xs = [1.5, 3.75, 6.0, 8.25, 10.5]; fr = [(5.4, .56, 6.6, 3.1)] + [(x - .5, 1.35, x + .5, 3.05) for x in xs if x != 6.0] + [(x - .5, 4.3, x + .5, 5.95) for x in xs]
        for q, a, ops in (('front', w, fr), ('back', w, fr[1:]), ('left', d, [(x - .45, y, x + .45, y + 1.6) for x in (2.6, 7.4) for y in (1.35, 4.3)]), ('right', d, [(x - .45, y, x + .45, y + 1.6) for x in (2.6, 7.4) for y in (1.35, 4.3)])):
            with K.face(q, w, d):
                dress(K, s, ops, a, H, 0, base=.5, sea=.12 if q == 'front' else 0)
                for u in (0, a): M.mat('stone', (1.05, 1.03, .98)); [M.box(u - .02 if u == 0 else u - (.42 if k % 2 else .28), .55 + k * .33, -.0, u + (.42 if k % 2 else .28) if u == 0 else u + .02, .55 + k * .33 + .315, .03, .01, 'xXyYZ') for k in range(19)]
                M.mat('stone', (1.05, 1.03, .98)); M.box(-.05, 3.75, .0, a + .05, 3.92, .07, .012); M.box(-.1, H - .22, .0, a + .1, H, .22, .02); M.box(-.05, H - .36, .0, a + .05, H - .22, .10, .015)
                for k, o in enumerate(ops):
                    if q == 'front' and k == 0: door(K, o, 'panel', '#27424E', T_, lit=.3, depth=.16); M.mat('stone', (1.05, 1.03, .98)); [M.box(u, .55, .0, u + .28, 3.2, .14, .02) for u in (4.95, 6.77)]; M.box(4.7, 3.2, .0, 7.3, 3.45, .30, .02); M.extrude([(4.7, 3.45), (7.3, 3.45), (6.0, 3.95)], .0, .28, .01); continue
                    M.mat('stone', (1.05, 1.03, .98)); M.box(o[0] - .16, o[3], .0, o[2] + .16, o[3] + .2, .035, .01); M.box(o[0] - .1, o[1] - .12, .0, o[2] + .1, o[1], .09, .012); window(K, o, 'sash6', T_, .11, fill='drapes' if k % 3 else 'blind', lit=.62 if (q == 'front' and k == 7) else .0)
                decal(K, 'damp', a / 2, 1.0, .015, a * .95, 2.0, a=.3); [decal(K, 'runs', o[0] + .5, o[1] - .6, .012, 1.3, 1.0, a=.5) for o in ops if o[1] > 1]
        gable_roof(K, w, d, H, h - H, oe=.35, og=.15, kind='slate', tint=(.9, .92, .95), lap=.26, trim=T_, pipes=((-1, 1), (1, 1), (1, -1))); 
        for q in ('left', 'right'):
            with K.face(q, w, d): skin(M, s); M.poly([(0, H, 0), (d, H, 0), (d / 2, h, 0)])
        [chimney(K, sg * (w / 2 - .8), 0, H, h + 1.3, 1.1, .55, 3) for sg in (-1, 1)]; K.box(-w / 2, 0, -d / 2, w / 2, H, d / 2); K.occlude(-w / 2 + .3, 0, -d / 2 + .3, w / 2 - .3, H, d / 2 - .3)
        with K.at(0, .55, d / 2): steps(K, 2.2, 4, rise=.14, side=.15, landing=1.0)
        M.mat('steel', '#23292B', decay=.35); [M.tube([(s_ * 1.0, .55, d / 2 + .1), (s_ * 1.0, 1.45, d / 2 + .15), (s_ * 1.25, .95, d / 2 + 1.9), (s_ * 1.25, .0, d / 2 + 1.9)], .018, 6) for s_ in (-1, 1)]; porch_light(K, 0, 3.05, d / 2 + .02, order=.25)
    with K.at(0, p['floor'], 0):
        for a_, c_ in (((144.2, 10.7), (152.6, 10.7)), ((155.4, 10.7), (163.8, 10.7))): M.mat('stone', (.95, .94, .9)); M.box(a_[0], -.4, a_[1] - .16, c_[0], .5, a_[1] + .16, .02); K.box(a_[0], 0, a_[1] - .16, c_[0], 1.2, a_[1] + .16); M.mat('steel', '#23292B', decay=.35); [M.box(x - .008, .5, a_[1] - .008, x + .008, 1.25, a_[1] + .008, 0, 'xXzZ') for x in np.arange(a_[0] + .1, c_[0], .13)]; M.box(a_[0], 1.12, a_[1] - .015, c_[0], 1.15, a_[1] + .015, .002)
        flags(K, (154, 10.6), (154, 2.0), 1.3); BEDS.append((144.6, 0.6, 152.4, 1.8, 'garden', p['floor'])); BEDS.append((155.6, .6, 163.4, 1.8, 'garden', p['floor']))

def halyard(K):
    p = plot('C1'); b = p['buildings'][0]; w, d, h = dims(b); M, F = K.M, K.F; r = K.r; lo = ('paint', '#D8D3C4', .3); G_ = '#2E5A44'
    with seat(K, p, b):  # front looks east onto Market Street
        M.mat('concrete', (.85, .84, .8)); M.box(-w / 2 - .05, -.8, -d / 2 - .05, w / 2 + .05, .02, d / 2 + .05, .01); fr = [(.6, .6, 4.6, 2.75), (5.0, .03, 6.9, 2.6), (7.3, .6, 13.3, 2.75)]
        for q, a, ops in (('front', w, fr), ('left', d, [(1.2, .03, 5.2, 3.3), (7.4, 1.2, 9.2, 2.5), (10.6, 1.2, 12.4, 2.5)]), ('right', d, [(5, 1.6, 7, 2.5)]), ('back', w, [(6, .03, 7, 2.1)])):
            with K.face(q, w, d):
                k = skin(M, lo); wall(M, a, 3.5, ops, 'flat', base=-.6); [reveal(M, o, .12) for o in ops]; sheets(M.mat('sheet', G_, decay=.08 if q in ('front', 'left') else .22), a, h, (), pitch=.19, amp=.028, rib=True, base=3.5, z=.05, joint=9); M.mat('plain', '#D9D4C6', decay=.3); M.box(-.05, 3.42, .0, a + .05, 3.54, .11, .008); M.box(-.05, h - .1, .0, a + .05, h + .06, .12, .008); [M.box(u - .06, 3.5, .0, u + .06, h, .10, .006) for u in (0, a)]
                if q == 'front': shop_window(K, ops[0], '#D9D4C6', 3, lit=.1, dep=3); shop_window(K, ops[2], '#D9D4C6', 4, lit=.1, dep=3); [door(K, (a_, ops[1][1], a_ + .93, ops[1][3]), 'glass', G_, '#D9D4C6', depth=.12, lit=.1) for a_ in (ops[1][0], ops[1][2] - .93)]; hang_sign(K, 'halyard', a / 2, 4.5, 9.0, .16, .12, '#E9E4D6'); lamps_over(K, 2.5, a - 2.5, 5.12, 4, .12); [tire_flat(F, 8.0 + (i % 5) * 1.05, .75 + .0, -.5 + .0) for i in range(5)] if False else None; [(F.mat('plain', r.choice(['#C9A23A', '#A5342B', '#3E5F7A', '#D9D4C6'])), F.box(x, .62, -.6, x + .3, .62 + r.uniform(.2, .5), -.3, .01)) for x in np.arange(7.6, 13, .42)]
                elif q == 'left': shutterbox(K, ops[0], '#8C9A93', .72, decay=.16); room(K, ops[0], 3.0, z=-.3, lit=.1, floor=0, ceil=.1, side=0, dark=.5); [window(K, o, 'metal', '#D9D4C6', fill='blind', lit=.1) for o in ops[1:]]; hang_sign(K, 'halyard', a / 2 + .2, 4.5, 8.0, .13, 0, '#E9E4D6')
                elif q == 'right': window(K, ops[0], 'metal', '#D9D4C6', fill='blind', lit=.1); decal(K, 'ghost', 9, 2.2, .012, 3, a=.6)
                else: door(K, ops[0], 'flush', '#5A615E', '#D9D4C6', decay=.5)
                decal(K, 'damp', a / 2, .5, .013, a * .95, 1.5, a=.35); decal(K, 'runs', a / 2, 4.9, .12 if q not in ('front', 'left') else .085, a * .95, 1.0, a=.4)
        flat_roof(K, w, d, h, .3, seed=7); K.box(-w / 2, -.5, -d / 2, w / 2, h, d / 2); K.occlude(-w / 2 + .3, 0, -d / 2 + .3, w / 2 - .3, h - .3, d / 2 - 3.2)
        parts_front(K, w, d)
        with K.at(-.55, .02, d / 2): M.mat('concrete', (.9, .9, .87)); M.box(-1.2, -.9, 0, 1.2, .0, .75, .015); K.box(-1.2, -.6, 0, 1.2, 0, .7)
    with K.at(0, p['floor'], 0): [pallet(F, x, .0 + k * .15, z, a) for x, z, a, k in ((-73.5, 7.4, 3, 0), (-73.5, 7.4, -4, 1), (-73.5, 7.4, 2, 2), (-71.9, 7.6, 12, 0))]; drum(F, -78.4, 6.2, '#7A3E34'); drum(F, -77.7, 6.4, '#4C5B60'); wheel_bin(F, -76.4, 6.2, 0); [decal(K, 'oil_a', -82, .012, 8, 1.6, rx=-90, a=.7), decal(K, 'tires', -82, .012, 8, 1.7, rx=-90, a=.4)]; street_lamp(K, -94, 9.4, 180, 7.5, 1.6, 0, order=.25)
def brightwork(K):
    p = plot('D2'); b = p['buildings'][0]; w, d, h = dims(b); M, F = K.M, K.F; r = K.r; s = ('brick', (1.0, .95, .9), 0); N_ = '#27424E'; IV = '#E9E4D6'
    with seat(K, p, b):  # front looks west onto Market Street
        M.mat('concrete', (.85, .84, .8)); M.box(-w / 2 - .06, -1.0, -d / 2 - .06, w / 2 + .06, .02, d / 2 + .06, .01); fr = [(.8, .55, 5.4, 2.6), (5.8, .03, 7.2, 2.5), (7.6, .55, 12.2, 2.6), (12.9, .03, 15.3, 2.9)]
        for q, a, ops in (('front', w, fr), ('left', d, [(x, 3.2, x + 1.6, 4.5) for x in (1.5, 5.7, 9.9)]), ('right', d, [(x, 1.4, x + 1.6, 2.9) for x in (1.5, 5.7, 9.9)]), ('back', w, [(3, 1.4, 4.6, 2.9), (11, 1.4, 12.6, 2.9)])):
            with K.face(q, w, d):
                dress(K, s, ops, a, h, base=-.8); M.mat('brick', (.86, .8, .75)); [M.box(u - .22, -.8, .0, u + .22, h - .35, .09, .008, 'xXYZ') for u in np.linspace(.22, a - .22, max(2, round(a / 4.2) + 1)) if not any(o[0] - .2 < u < o[2] + .2 for o in ops)]; M.mat('concrete', (.93, .92, .88)); M.box(-.05, h - .35, .0, a + .05, h - .2, .13, .012)
                if q == 'front':
                    M.mat('siding', N_, decay=.25); M.box(.4, 2.7, .0, 12.6, 3.75, .10, .01); M.box(.3, 3.75, .0, 12.7, 3.87, .24, .015); sign(K, 'brightwork', 6.5, 3.22, .105, w=8.0); lamps_over(K, 2, 11, 3.95, 4, .14)
                    for o in (fr[0], fr[2]):
                        shop_window(K, o, IV, 3, lit=.12, dep=2.6); n = 14; cols = ['#A8322B', '#C46A3A', '#D9A93A', '#E8DDA8', '#7E9A62', '#3E6B58', '#4E8A98', '#2F5A78', '#27324A', '#6B5A6A', '#B79AA6', '#EDE6D3', '#9A9C98', '#3A3D40']
                        for i in range(n):
                            for j in range(3): x = o[0] + .25 + i * (o[2] - o[0] - .5) / n; F.mat('plain', np.array(srgb(cols[i])) * (1.1 - .22 * j), decay=0); F.box(x, 1.5 + j * .28, -.34, x + .26, 1.73 + j * .28, -.33, .001)
                        for i in range(9): x = o[0] + .35 + i * .46; F.mat('zinc'); F.cyl(.085, .58, .78, 10, x, -.42); F.mat('plain', cols[(i * 3) % 14]); F.cyl(.087, .61, .74, 10, x, -.42)
                    door(K, fr[1], 'glass', IV, IV, depth=.16, lit=.12); shutterbox(K, fr[3], '#6E8088', 1.0, decay=.14); porch_light(K, 14.1, 3.15, .02, order=.3)
                elif q == 'left': [window(K, o, 'metal', IV, fill='', lit=0, munt=(3, 2)) for o in ops]; decal(K, 'ghost', a * .5, 1.7, .012, 5, 2.2, a=.6)
                else: [window(K, o, 'metal', IV, fill='', lit=0, munt=(3, 3)) for o in ops]
                decal(K, 'damp', a / 2, .5, .013, a * .95, 1.8, a=.35); decal(K, 'runs_b', a / 2, h - 1.0, .013, a * .95, 1.3, a=.5); (downpipe(K, .5, h - .4, .11, .02, -.4) if q != 'front' else None)
        flat_roof(K, w, d, h, .35, seed=8); K.box(-w / 2, -.5, -d / 2, w / 2, h, d / 2); K.occlude(-w / 2 + .3, 0, -d / 2 + .3, w / 2 - .3, h - .4, d / 2 - 2.8); M.mat('concrete', (.9, .9, .87)); M.box(-w / 2 + 5.7, -.9, d / 2, -w / 2 + 7.3, .02, d / 2 + .5, .012); paint_front(K, w, d)
        [drum(F, -w / 2 + 14.4 + i * .0, -d / 2 - .6 - i * .7, c) for i, c in enumerate(('#2F5A78', '#A8322B'))]
def cinema(K):
    p = plot('C5'); b = p['buildings'][0]; w, d, h = dims(b); M, F = K.M, K.F; CR = '#D9CBA6'; s = ('render', CR, .34); R_ = '#8C2F33'
    with seat(K, p, b):
        M.mat('concrete', (.8, .79, .75)); M.box(-w / 2 - .05, -1.2, -d / 2 - .05, w / 2 + .05, .02, d / 2 + .05, .01); c = w / 2; fr = [(c - 3.4, .03, c + 3.4, 2.75)] + [(c - 2.4 + i * 1.7, 5.3, c - 1.6 + i * 1.7, 7.8) for i in range(4)] + [(2.2, .9, 3.6, 2.7), (w - 3.6, .9, w - 2.2, 2.7)]
        for q, a, ops in (('front', w, fr), ('left', d, []), ('right', d, [(12, .03, 13.4, 2.2)]), ('back', w, [])):
            with K.face(q, w, d):
                H = h if q == 'front' else h - 1.4; dress(K, s if q == 'front' else ('brick', (.95, .9, .86), 0), ops, a, H, base=-1.0)
                if q == 'front':
                    M.mat('render', '#C4B48C', decay=.3); [M.box(c + sg * x - .22, 3.9, .0, c + sg * x + .22, h + .35, .16, .02) for x in (3.4, 4.3) for sg in (-1, 1)]; M.box(-.05, .0, .0, a + .05, .6, .06, .012) if False else None; M.box(c - 5, h - .1, .0, c + 5, h + .5, .14, .02); M.box(c - 3, h + .5, .0, c + 3, h + .9, .12, .02); [M.box(-.03, y, .0, a + .03, y + .09, .05, .01) for y in (8.3, 8.6, 8.9)]
                    o = fr[0]; M.mat('floorboard', (.6, .3, .25)); M.quad((o[0], .03, 0), (o[2], .03, 0), (o[2], .03, -2.4), (o[0], .03, -2.4)); M.mat('plain', '#A8643C', lit=.1); M.quad((o[0], .03, -2.4), (o[2], .03, -2.4), (o[2], 2.75, -2.4), (o[0], 2.75, -2.4)); M.quad((o[0], 0, 0), (o[0], 0, -2.4), (o[0], 2.75, -2.4), (o[0], 2.75, 0)); M.quad((o[2], 0, -2.4), (o[2], 0, 0), (o[2], 2.75, 0), (o[2], 2.75, -2.4)); M.mat('plain', '#E9DDBB', lit=.1); M.quad((o[0], 2.75, -2.4), (o[2], 2.75, -2.4), (o[2], 2.75, 0), (o[0], 2.75, 0))
                    with K.at(0, 0, -2.38): [door(K, (c - 3.1 + i * 1.75, .03, c - 1.7 + i * 1.75, 2.35), 'double', R_, '#C9A23A', depth=-.06, lit=.15) for i in (0, 1, 2)] if False else None; [(M.mat('siding', R_), M.box(c - 3.0 + i * 1.02, .05, 0, c - 3.0 + i * 1.02 + .94, 2.3, .05, .01), K.G.mat('plain'), K.G.quad((c - 2.88 + i * 1.02, 1.0, .055), (c - 2.2 + i * 1.02, 1.0, .055), (c - 2.2 + i * 1.02, 2.1, .055), (c - 2.88 + i * 1.02, 2.1, .055)), M.mat('plain', '#D9A25C', lit=.1), M.box(c - 2.88 + i * 1.02, 1.0, .045, c - 2.2 + i * 1.02, 2.1, .052, 0, 'Z')) for i in range(6)]
                    M.mat('plain', '#8C2F33', decay=.15); M.box(c - 3.8, 3.0, .0, c + 3.8, 3.95, 1.6, .03); M.mat('plain', '#EFE7CF', lit=1.1); [M.box(c - 3.6 + i * .6, 2.96, .2, c - 3.3 + i * .6, 3.0, 1.4, .005) for i in range(12)]; sign(K, 'marquee', c, 3.47, 1.605, h=.86 if True else 0, w=None, lit=.1); 
                    for u, ry in ((c - 3.805, -90), (c + 3.805, 90)): sign(K, 'marquee', u, 3.47, .8, w=1.5 * 1.0, ry=ry, lit=.1) if False else None
                    M.mat('plain', R_, decay=.2); M.box(c - 5.9, 3.4, .12, c - 5.62, 10.7, 1.5, .02); [sign(K, 'cinema', c - 5.76 + sg * .145, 7.05, .81, h=7.0, ry=90 * sg, lit=.1) for sg in (-1, 1)]; M.mat('steel', '#3A3D40'); [M.box(c - 5.82, y, .0, c - 5.7, y + .1, .15, .004) for y in (4, 7, 10)]; K.lamp(c, 2.6, 1.0, 'shop', .1); K.lamp(c - 5.8, 6.5, 2.4, 'sign', .1)
                    for o in fr[1:5]: M.mat('render', '#C4B48C'); reveal(M, o, .2); window(K, o, 'metal', '#3A3D40', .16, fill='', lit=.1, munt=(2, 5))
                    for o in fr[5:]: M.mat('plain', '#C9A23A', decay=.2); M.box(o[0] - .08, o[1] - .08, .0, o[2] + .08, o[3] + .08, .04, .006); M.mat('plain', '#20262A'); M.box(o[0], o[1], .03, o[2], o[3], .045, .002); [sign(K, n_, x_, (o[1] + o[3]) / 2, .05, h=1.2) for n_, x_ in (('dance', (o[0] + o[2]) / 2),)]
                else: decal(K, 'runs_b', a / 2, H - 1.2, .013, a * .95, 2.2, a=.6); decal(K, 'damp', a / 2, .6, .013, a * .95, 2.4, a=.35); decal(K, 'tags', a * .6, 1.2, .015, 3, a=.7) if False else None; (door(K, ops[0], 'flush', '#5A3A36', '#6A6F6B', decay=.5) if ops else None)
        H = h - 1.4; M.mat('felt', (.62, .615, .60)); felt(M, w / 2, d / 2, H - .1, 41); M.mat('concrete'); [M.box(*q, .01) for q in ((-w / 2 - .05, H - .02, -d / 2 - .05, w / 2 + .05, H + .1, -d / 2 + .25), (-w / 2 - .05, H - .02, -d / 2, -w / 2 + .25, H + .1, d / 2), (w / 2 - .25, H - .02, -d / 2, w / 2 + .05, H + .1, d / 2))]; M.mat('render', CR, decay=.4); M.quad((w / 2, H - .1, d / 2 - .25), (-w / 2, H - .1, d / 2 - .25), (-w / 2, h, d / 2 - .25), (w / 2, h, d / 2 - .25)); M.box(-w / 2, h - .02, d / 2 - .25, w / 2, h + .06, d / 2 + .02, .01); K.box(-w / 2, -.8, -d / 2, w / 2, h - 1, d / 2); K.occlude(-w / 2 + .2, 0, -d / 2 + .3, w / 2 - .2, h - 1.8, d / 2 - 2.6)
def townhall(K):
    p = plot('E1'); b = p['buildings'][0]; w, d, h = dims(b); M, F = K.M, K.F; s = ('brick', (1.0, .9, .84), 0); T_ = '#EDE6D3'; H = 6.6
    with seat(K, p, b):
        ST = (1.08, 1.05, .99); M.mat('stone', (1, 1, 1)); M.box(-w / 2 - .1, -.3, -d / 2 - .1, w / 2 + .1, .7, d / 2 + .1, .02); xs = [1.8, 4.2, 6.6, 15.4, 17.8, 20.2]; fr = [(x - .6, 1.4, x + .6, 3.2) for x in xs] + [(x - .6, 4.2, x + .6, 5.9) for x in xs]; cl = [(20.0 - .0, .72, 21.1, 2.9)]
        for q, a, ops in (('front', w, fr), ('back', w, fr), ('left', d, [(x - .55, y, x + .55, y + 1.75) for x in (2.6, 6.5, 10.4) for y in (1.4, 4.2)]), ('right', d, [(5.9, .72, 7.1, 2.95)] + [(x - .55, y, x + .55, y + 1.75) for x in (2.6, 10.4) for y in (1.4, 4.2)])):
            with K.face(q, w, d):
                dress(K, s, ops, a, H, h - H if q in ('left', 'right') else 0, base=.6); M.mat('stone', ST); M.box(-.05, 3.62, .0, a + .05, 3.8, .08, .012); M.box(-.08, H - .3, .0, a + .08, H - .05, .16, .02); [M.box(u - (.0 if u == 0 else .3), .7, .0, u + (.3 if u == 0 else .0), H - .3, .05, .01) for u in (0, a)]
                for k, o in enumerate(ops):
                    if o[1] < 1: door(K, o, 'panel', '#2E4A3E', T_, lit=.3); M.mat('stone', ST); M.box(o[0] - .3, o[3], .0, o[2] + .3, o[3] + .3, .2, .02); sign(K, 'claims', (o[0] + o[2]) / 2 + 1.35, 2.0, .03, w=.9); porch_light(K, o[2] + .3, 2.7, .05, order=.3); continue
                    M.mat('stone', ST); M.box(o[0] - .15, o[3], .0, o[2] + .15, o[3] + .22, .04, .01); M.box(o[0] - .1, o[1] - .13, .0, o[2] + .1, o[1], .09, .012); window(K, o, 'sash6', T_, .11, fill='blind', lit=.3 if k % 4 == 1 else 0)
                decal(K, 'damp', a / 2, .9, .055, a * .9, 1.8, a=.25)
        gable_roof(K, w, d, H, h - H, oe=.4, og=.15, kind='slate', tint=(.86, .9, .94), lap=.26, trim=T_, pipes=((-1, 1), (1, 1), (1, -1), (-1, -1))); [chimney(K, sg * 7.6, -1.6, H + .6, h + 1.0, 1.0, .5, 3) for sg in (-1, 1)]; K.box(-w / 2, 0, -d / 2, w / 2, H, d / 2); K.occlude(-w / 2 + .3, 0, -d / 2 + .3, w / 2 - .3, H, d / 2 - .3)
        with K.at(-w / 2 + 0 * w, 0, 0): pass
        with K.at(w / 2, .7, 6.5 - 6.5): 
            with K.at(0, 0, 0, 90): steps(K, 2.0, 4, rise=.17)
    t = p['buildings'][1]; tw, td, th = dims(t)
    with seat(K, p, t):
        ST = (1.08, 1.05, .99); y1 = 14.2; M.mat('stone', (1, 1, 1)); M.box(-tw / 2 - .12, -.3, -td / 2 - .1, tw / 2 + .12, .7, td / 2 + .12, .02, 'xXzZY'); fo = {'front': [(1.35, .72, 2.85, 3.3), (1.55, 5.0, 2.65, 7.4)], 'back': [], 'left': [], 'right': []}
        for q in ('front', 'right', 'back', 'left'):
            with K.face(q, tw, td):
                dress(K, s, fo[q], tw, y1, base=.6 if q == 'front' else (H if False else .6)); M.mat('stone', ST); [M.box(u - (.02 if u == 0 else .45), .7 + k * .5, .0, u + (.45 if u == 0 else .02), .7 + k * .5 + .47, .045, .012) for u in (0, tw) for k in range(27)]; M.box(-.12, 12.9, .0, tw + .12, 13.1, .16, .02); M.box(-.2, y1 - .1, .0, tw + .2, y1 + .2, .26, .03)
                # clock face, hands come from town.gd
                M.mat('stone', ST); M.lathe if False else None
                with M.at(tw / 2, 14.2 + 1.3, .02, rx=90): M.mat('stone', ST); M.lathe([(1.22, -.02), (1.22, .12), (1.05, .14), (1.02, .06)], 36); M.mat('plain', '#EFE8D2', lit=1.12); M.lathe([(1.03, .065), (.0001, .066)], 36)
                for k in range(12):
                    a_ = math.radians(30 * k); 
                    with F.at(tw / 2, 15.5, .09, rz=-30 * k): F.mat('plain', '#23292B'); F.box(-.035 if k % 3 else -.055, .74, 0, .035 if k % 3 else .055, .95, .012, .002)
                M.mat('render', '#D9D2BE', decay=.3); 
                for o in fo[q]:
                    if o[1] < 1: door(K, o, 'double', '#2E4A3E', T_, depth=.2, lit=.3); M.mat('stone', ST); [M.box(u, .7, .0, u + .3, 3.4, .16, .02) for u in (o[0] - .32, o[2] + .02)]; M.box(o[0] - .5, 3.4, .0, o[2] + .5, 3.68, .3, .02); sign(K, 'townhall', tw / 2, 4.1, .06, w=3.6)
                    else: M.mat('stone', ST); M.box(o[0] - .1, o[1] - .15, .0, o[2] + .1, o[1], .1, .012); M.box(o[0] - .15, o[3], .0, o[2] + .15, o[3] + .25, .05, .01); window(K, o, 'metal', T_, .12, fill='', lit=.3, munt=(2, 4))
        M.mat('render', '#D9D2BE', decay=.3); M.box(-tw / 2 + .1, y1 + .2, -td / 2 + .1, tw / 2 - .1, 16.9, td / 2 - .1, .02, 'xXzZ'); M.mat('stone', ST); M.box(-tw / 2 - .1, 16.8, -td / 2 - .1, tw / 2 + .1, 17.05, td / 2 + .1, .03)
        M.mat('zinc', (.42, .60, .54), decay=.25); a_ = tw / 2 + .12; top = 20.4; [M.poly([(sx0 * a_, 17.05, sz0 * a_), (sx1 * a_, 17.05, sz1 * a_), (0, top, 0)]) for sx0, sz0, sx1, sz1 in ((-1, 1, 1, 1), (1, 1, 1, -1), (1, -1, -1, -1), (-1, -1, -1, 1))]; F.mat('steel', '#23292B'); F.tube([(0, top - .1, 0), (0, top + 1.3, 0)], .025, 6); F.box(-.35, top + .75, -.008, .45, top + .95, .008, .004); K.box(-tw / 2, 0, -td / 2, tw / 2, 16, td / 2)
        with K.at(0, .7, td / 2): steps(K, 2.6, 4, rise=.17, side=.2, landing=1.1)
        K.lamp(0, 4.4, td / 2 + 1.4, 'sign', .15); K.lamp(0, 15.5, td / 2 + 1.6, 'sign', .12)
    with K.at(0, p['floor'], 0):
        for x in (-78, -46.5): F.mat('zinc', (.85, .85, .85), decay=.1); F.cyl(.045, 0, 7.5, 9, x, -102.2, r1=.03); F.mat('fabric', '#2F5A78' if x < -60 else '#D9D4C6'); G_ = np.array([[(x + .05 + 1.5 * u, 7.2 - v * 1.0 - .12 * u * u, -102.2 + .14 * math.sin(u * 6 + v)) for u in np.linspace(0, 1, 8)] for v in (0, .5, 1)]); F.grid(G_); F.grid(G_, flip=True)
        flags(K, (-62, -100.6), (-62, -104.6), 2.0); [(M.at, None) for _ in ()]; 
        for x in (-70, -54):
            with K.at(x, 0, -101.9, 180 * 0): bench(M, '#2E4A3E')
        BEDS.append((-73, -105.8, -65, -104.7, 'garden', p['floor'])); BEDS.append((-59, -105.8, -51, -104.7, 'garden', p['floor'])); hedge_core(K, -81.6, -101.0, -64.6, -100.6 + .3, .9, .5) if False else None

def auction(K):
    p = plot('F1'); b = p['buildings'][0]; w, d, h = dims(b); M, F = K.M, K.F; r = K.r; f = p['floor']; H = 5.6; rise = h - H; BL = '#6E8791'
    with seat(K, p, b):
        M.mat('concrete', (.80, .80, .78)); M.box(-w / 2 - .1, -.3, -d / 2 - .1, w / 2 + .1, .015, d / 2 + .3, .01); N_ = 6; xs = np.linspace(-w / 2 + .2, w / 2 - .2, N_ + 1)
        with K.face('back', w, d): M.mat('block', (.85, .85, .82)); wall(M, w, 2.4, [], 'flat', base=-.1); sheets(M.mat('sheet', BL, decay=.5), w, H, (), pitch=.15, amp=.03, base=2.4, z=.04, joint=5); decal(K, 'damp', w / 2, .6, .012, w * .9, 1.8, a=.3)
        for q in ('left', 'right'):
            with K.face(q, d, w) if False else K.face(q, w, d):
                M.mat('block', (.85, .85, .82)); wall(M, d, 2.4, [], 'flat', base=-.1); sheets(M.mat('sheet', BL, decay=.55), d, H, (), rise, pitch=.15, amp=.03, base=2.4, z=.04, joint=5); decal(K, 'damp', d / 2, .6, .012, d * .9, 1.8, a=.3); sign(K, 'fishhall', d / 2, 4.15, .085, w=12.0) if q == 'right' else None; decal(K, 'runs', d / 2, 4.6, .08, d * .8, 1.2, a=.45)
        with K.face('front', w, d):  # open front: only a deep fascia with the name over the pillars
            sheets(M.mat('sheet', BL, decay=.42), w, H + .3, (), pitch=.15, amp=.03, base=3.9, z=.04, joint=5); M.mat('steel', '#4A5558', decay=.5); M.box(-.05, 3.72, -.12, w + .05, 3.92, .12, .01); M.mat('plain', '#1E3A4A', decay=.2); M.box(w / 2 - 6.7, 4.02, .0, w / 2 + 6.7, 5.62, .14, .015); sign(K, 'auction', w / 2, 4.82, .145, w=13.0); lamps_over(K, w / 2 - 6, w / 2 + 6, 5.7, 5, .1)
        # insides of the walls, lighter: whitewashed when fish was sold here
        a, c = w / 2 - .02, d / 2 - .02; M.mat('block', (.95, .95, .9)); M.quad((-a, 0, -c), (a, 0, -c), (a, 2.4, -c), (-a, 2.4, -c)); M.quad((-a, 0, c), (-a, 0, -c), (-a, 2.4, -c), (-a, 2.4, c)); M.quad((a, 0, -c), (a, 0, c), (a, 2.4, c), (a, 2.4, -c)); M.mat('sheet', '#8C979A', decay=.4); M.quad((-a, 2.4, -c), (a, 2.4, -c), (a, H, -c), (-a, H, -c)); M.quad((-a, 2.4, c), (-a, 2.4, -c), (-a, H, -c), (-a, H, c)); M.quad((a, 2.4, -c), (a, 2.4, c), (a, H, c), (a, H, -c)); [M.poly(q) for q in ([(-a, H, c), (-a, H, -c), (-a, h, 0)], [(a, H, -c), (a, H, c), (a, h, 0)])]; M.quad((a, 3.9, c - .1), (-a, 3.9, c - .1), (-a, H, c - .1), (a, H, c - .1))
        for x in xs:
            M.mat('steel', '#5C6B70', decay=.45)
            for z in (-d / 2 + .25, d / 2 - .25): M.box(x - .10, .0, z - .015, x + .10, H, z + .015, .0, 'xXzZ'); [M.box(x + s_ * .10 - .012, .0, z - .11, x + s_ * .10 + .012, H, z + .11, 0, 'xXzZ') for s_ in (-1, 1)]; M.box(x - .2, .0, z - .2, x + .2, .03, z + .2, .004); K.box(x - .12, 0, z - .12, x + .12, H, z + .12, 'metal')
            M.beam((x, H - .1, -d / 2 + .2), (x, H - .1, d / 2 - .2), .10, .14, 0); [M.beam((x, H - .05, s_ * (d / 2 - .2)), (x, h - .18, 0), .10, .16, 0) for s_ in (-1, 1)]; [M.beam((x, H - .05, z), (x, H + rise * (1 - abs(z) / (d / 2)) - .15, z), .05, .05, 0) for z in (-6, -3, 0, 3, 6)]; [M.beam((x, H - .05, s_ * (3 * k + 3)), (x, H + rise * (1 - abs(3 * k) / (d / 2)) - .2, s_ * 3 * k), .04, .04, 0) for s_ in (-1, 1) for k in (0, 1)]
        gable_roof(K, w, d, H, rise, oe=.5, og=.35, kind='sheet', tint='#7C8A8E', sheet=dict(pitch=.15, amp=.03, seg=3), trim='#4A5558', decay=.5, soffit=False, pipes=((-1, 1), (1, 1), (-1, -1), (1, -1))); k_ = rise / (d / 2); M.mat('sheet', '#7E8688', decay=.35); 
        for s_ in (1, -1): q = [(-w / 2, H + .0, s_ * d / 2), (w / 2, H + .0, s_ * d / 2), (w / 2, h, 0), (-w / 2, h, 0)]; M.quad(*(q[::-1] if s_ > 0 else q))
        for i in range(N_):
            x = (xs[i] + xs[i + 1]) / 2
            for z in (-4.5, 3.5): F.mat('plain', '#2E4038'); F.lathe([(.06, H - .45), (.10, H - .5), (.30, H - .72)], 14, x=x, z=z); F.cyl(.01, H - .45, H - .1, 4, x, z); M.mat('plain', (1, .93, .78), lit=1.1); M.lathe([(.0001, H - .74), (.10, H - .73), (.12, H - .66)], 10, x=x, z=z)
            if i % 2 == 0: K.lamp(x + 3, H - .9, 0, 'shop', .1)
        # stands along the back, the clerk's desk, a bar where tea is sold
        M.mat('wood_old', (.9, .85, .78)); [M.box(-15, .0, -7.9 + .9 * i, 4, .42 * (3 - i), -7.0 + .9 * i, .01, 'xXYZ') for i in range(3)]; [K.box(-15, 0, -7.9 + .9 * i, 4, .42 * (3 - i), -7.0 + .9 * i, 'wood') for i in range(3)]; M.mat('steel', '#5C6B70'); [M.tube([(-15, .0, -5.1), (-15, 1.0, -5.1), (4, 1.0, -5.1), (4, 0, -5.1)], .025, 7, bend=.08)]
        with K.at(8.6, .015, -6.6): M.mat('wood_new', (.7, .55, .4)); M.box(-2.2, 0, -.35, 2.2, 1.05, .35, .015); M.mat('plain', '#EFE8D6'); M.box(-2.3, 1.05, -.42, 2.3, 1.10, .45, .01); F.mat('zinc'); F.cyl(.16, 1.1, 1.55, 14, -1.4, 0); F.lathe([(.17, 1.55), (.05, 1.66), (.0001, 1.68)], 14, x=-1.4); [F.cyl(.04, 1.1, 1.2, 8, -.9 + i * .12, .1) for i in range(9)]; K.box(-2.3, 0, -.4, 2.3, 1.1, .4, 'wood')
        [M.box(x0, .0, z0, x1, .0 + 1.05, z1, .004) for x0, z0, x1, z1 in ()]; M.mat('steel', '#C9CCC8', decay=.4)
        for z in (2.6, 6.6): [M.cyl(.03, .0, 1.05, 8, x, z) for x in (-6, -3, 3, 6)]; [M.tube([(x0, y, z), (x1, y, z)], .022, 7) for x0, x1 in ((-6, -3), (3, 6)) for y in (.55, 1.0)]; [K.box(x0, 0, z - .05, x1, 1.05, z + .05, 'metal') for x0, x1 in ((-6, -3), (3, 6))]
        for q in ((-w / 2, 0, -d / 2, w / 2, H, -d / 2 + .2), (-w / 2, 0, -d / 2, -w / 2 + .2, H, d / 2), (w / 2 - .2, 0, -d / 2, w / 2, H, d / 2)): K.box(*q)
        K.occlude(-w / 2, 0, -d / 2, w / 2, H, -d / 2 + .1); K.occlude(-w / 2, 0, -d / 2, -w / 2 + .1, H, d / 2); K.occlude(w / 2 - .1, 0, -d / 2, w / 2, H, d / 2); [decal(K, n, x, .02, z, s, rx=-90, ry=a, a=q) for n, x, z, s, a, q in (('oil_a', 0, 4, 1.6, 0, .6), ('tires', 0, 6, 1.7, 0, .5), ('damp', -8, 2, 6, 0, .4), ('crack_a', 9, 1, 5, 40, .8))]
    with K.at(0, f, 0): auction_front(K)
    with K.at(0, f, 0):
        # the block: a low stand beside the lane, with a roof lamp
        with K.at(-126.8, 0, -19.5): M.mat('wood_dark'); M.box(-1.1, 0, -1.0, 1.1, .62, 1.0, .015); M.mat('siding', '#1E3A4A', decay=.25); M.box(-1.1, .62, .72, 1.1, 1.7, .80, .01); M.box(-1.1, .62, -.9, -1.02, 1.7, .8, .01); M.mat('wood_new', (.7, .55, .4)); M.box(-1.15, 1.7, .45, 1.15, 1.76, .92, .008); K.box(-1.1, 0, -1, 1.1, 1.75, 1, 'wood'); F.mat('plain', '#2C3134'); F.tube([(.6, 1.76, .6), (.6, 2.1, .55), (.6, 2.15, .4)], .01, 5); F.lathe([(.03, 2.13), (.06, 2.07)], 9, x=.6, z=.36); [M.box(1.1, .0 + .2 * i, -.6, 1.6 - .0, .0 + .2 * i + .04, .2, .004) for i in ()]
        M.mat('plain', '#E9E5D8', decay=.4)
        for i, x in enumerate((-147, -137, -127, -117)): [M.box(x + s_ * 1.9 - .05, .0, -11.0, x + s_ * 1.9 + .05, .012, -5.4, 0, 'Y') for s_ in (-1, 1)]; M.box(x - 1.9, 0, -11.05, x + 1.9, .012, -10.95, 0, 'Y')
        for x in (-134.4, -129.6): [M.box(x - .06, .0, z, x + .06, .012, z + 1.2, 0, 'Y') for z in np.arange(-22.5, 8, 2.4)]
        for x, z in ((-164.2, 10.2), (-100.8, 10.2), (-141.2, 10.2), (-122.8, 10.2)): M.mat('zinc', (.7, .71, .71), decay=.3); M.cyl(.05, -.2, 5.2, 9, x, z); K.box(x - .06, 0, z - .06, x + .06, 3, z + .06, 'metal')
        pennants(K, (-164.2, 5.0, 10.2), (-141.2, 5.0, 10.2), '#A8322B', '#EFE8D6', .8); pennants(K, (-122.8, 5.0, 10.2), (-100.8, 5.0, 10.2), '#A8322B', '#EFE8D6', .8); pennants(K, (-141.2, 5.0, 10.2), (-146, 5.4, -22.6), '#2F5A78', '#EFE8D6', 1.2); pennants(K, (-122.8, 5.0, 10.2), (-118, 5.4, -22.6), '#2F5A78', '#EFE8D6', 1.2)
        for a_, L_, ry in (((-165, -45), 65, 0), ((-165, 10.6), 55.6, 90), ((-100, 10.6), 55.6, 90)):
            with K.at(a_[0], 0, a_[1], ry): chain_fence(K, L_, 1.9, 3.1, decay=.45, barb=ry == 0)
        for a_, L_ in ((-165, 23.8), (-122.8, 22.8)):
            with K.at(a_, 0, 10.6): chain_fence(K, L_, 1.2, 2.9, decay=.4)
        for x in (-160, -104): street_lamp(K, x, -14, 90 if x < -130 else -90, 8.5, 2.2, 0, order=.12)
        with K.at(-107, 0, -21.5, 180): cabin(K, 'auction' if False else 'storage' if False else 'auction', '#C9C2B0', '#EDE6D3', '#1E3A4A', 3, .15)
        for i in range(16): F.mat('plain', '#D9702F'); x, z = -163.4 + (i % 2) * .0, -40 + i * .0; 
        BEDS.append((-164.6, -44.6, -151, -30, 'waste', f)); BEDS.append((-113, -44.6, -100.6, -26, 'waste', f)); [decal(K, n, x, .013, z, s, rx=-90, ry=a, a=q) for n, x, z, s, a, q in (('oil_a', -147, -8, 1.5, 0, .7), ('oil_b', -137.3, -7, 1.4, 0, .7), ('oil_c', -126.8, -8.4, 1.3, 0, .7), ('oil_a', -117, -7.6, 1.6, 80, .7), ('crack_a', -152, 2, 6, 0, .8), ('crack_b', -110, -2, 6, 90, .8), ('tires', -132, -14, 1.7, 0, .6), ('mud', -140, 4, 5, 0, .4))]

def wreck(M, x, y, z, ry, tint, flat=1.0, seed=1):
    """Car shell for the junkyard: no glass, no wheels, roof pressed down by `flat`."""
    r = random.Random(seed); s = [(-2.0, .32), (-2.08, .75), (-1.95, .92), (-1.05, 1.0), (-.45, .98 + .42 * flat), (.75, .98 + .42 * flat), (1.35, .98), (2.0, .88), (2.08, .6), (2.0, .3)]
    with M.at(x, y - .28, z, ry, 0, r.uniform(-1.5, 1.5)):
        M.mat('plain', tint, decay=0); M.mat('sheet', tint, decay=.62); W = .80; low = [(q[0], min(q[1], .99)) for q in s]
        for a, b in zip(s, s[1:]):
            t = lambda v: W - (.14 if v[1] > 1.02 else 0); dark = (a[1] < 1.02) != (b[1] < 1.02)
            if dark: continue
            M.quad((a[0], a[1], t(a)), (b[0], b[1], t(b)), (b[0], b[1], -t(b)), (a[0], a[1], -t(a)))
        for sg in (-1, 1):
            P_ = [(q[0], q[1], sg * W) for q in low]; bot = [(1.65, .3, sg * W), (1.55, .62, sg * W), (1.1, .62, sg * W), (1.0, .28, sg * W), (-1.0, .28, sg * W), (-1.1, .62, sg * W), (-1.55, .62, sg * W), (-1.65, .3, sg * W)]; pts = P_ + bot; M.poly(pts if sg < 0 else pts[::-1])
            for a, b in (((-1.05, 1.0), (-.45, .98 + .42 * flat)), ((.75, .98 + .42 * flat), (1.35, .98)), ((.12, 1.0), (.12, .98 + .42 * flat))): M.beam((a[0], a[1], sg * W * .98), (b[0], b[1], sg * (W - .14)), .05, .07, .004)
        M.mat('plain', '#14130F'); M.quad((-1.9, .5, .76), (1.9, .5, .76), (1.9, .5, -.76), (-1.9, .5, -.76)); M.quad((1.9, .29, .76), (-1.9, .29, .76), (-1.9, .29, -.76), (1.9, .29, -.76)); M.mat('fabric', '#3A3633'); [M.box(q, .5, z0, q + .5, .82, z0 + .5, .03) for q in (-.35, .4) for z0 in (-.62, .12)]; [M.box(q + .4, .8, z0, q + .55, 1.2, z0 + .5, .03) for q in (-.35, .4) for z0 in (-.62, .12)] if flat > .7 else None
def salvage(K):
    p = plot('F2'); b = p['buildings'][0]; f = p['floor']; M, F = K.M, K.F; r = K.r
    with K.at(b['center'][0], f, b['center'][1], 180): cabin(K, 'salvage' if False else 'stanton' if False else 'salvage', '#7E8F6A', '#EDE6D3', '#8C5A2E', 5, .2) if False else salvage_cabin(K, b)
    with K.at(0, f, 0):
        x0, x1, z0, z1 = p['x'][0] + .4, p['x'][1] - .4, p['z'][0] + .4, p['z'][1] - .6; T_ = ['#6E7C80', '#8C5A3E', '#7A8A6A', '#9A9C98', '#4E6A78', '#A89A72']
        def sheetwall(a, c):
            a, c = np.array(a, float), np.array(c, float); L = np.linalg.norm(c - a); d_ = (c - a) / L; ry = math.degrees(math.atan2(-d_[1], d_[0])); n = round(L / 1.9)
            with K.at(a[0], 0, a[1], ry):
                for i in range(n):
                    u0, u1 = L * i / n, L * (i + 1) / n + .06; hh = 2.3 + r.uniform(-.12, .16)
                    with K.at(u0, r.uniform(-.05, .05), .02 * (i % 2)): sheets(M.mat('sheet' if i % 3 else 'rust', r.choice(T_) if i % 3 else (1, 1, 1), decay=r.uniform(.2, .6)), u1 - u0, hh, (), pitch=.12, amp=.028, base=-.1, seg=4, joint=9)
                    with K.at(u1, 0, -.0, 180): sheets(M.mat('sheet', '#6A6F6E', decay=.7), u1 - u0, hh, (), pitch=.076, amp=.018, base=-.1, seg=3, joint=9)
                    M.mat('wood_old', (.7, .68, .64)); M.box(u0 - .05, -.3, -.12, u0 + .05, 2.2, -.03, .006)
                K.box(0, 0, -.1, L, 2.4, .06, 'metal')
        sheetwall((-128.4, z0), (x0, z0)); sheetwall((x1, z0), (-119.6, z0)); sheetwall((x0, z0), (x0, z1)); sheetwall((x1, z1), (x1, z0))
        for x in (-128.4, -119.6): M.mat('steel', '#5A5048', decay=.8); M.box(x - .12, -.3, z0 - .12, x + .12, 5.6, z0 + .12, .01); K.box(x - .12, 0, z0 - .12, x + .12, 5, z0 + .12, 'metal')
        M.box(-128.5, 4.0, z0 - .06, -119.5, 4.15, z0 + .06, .008); M.box(-128.5, 5.5, z0 - .06, -119.5, 5.65, z0 + .06, .008); M.mat('siding', '#E0C04A', decay=.45); M.box(-126.9, 4.12, z0 - .10, -121.1, 5.52, z0 - .02, .01); sign(K, 'salvage', -124, 4.82, z0 - .104, w=5.6, ry=180); F.mat('steel', '#5A5048', decay=.8); F.tube([(-121.8, 4.0, z0), (-121.8, 3.55, z0), (-121.65, 3.4, z0), (-121.8, 3.25, z0), (-121.95, 3.4, z0)], .025, 6)
        TW = ['#8C3B32', '#C9C2B0', '#3E5F7A', '#6B7A5E', '#D9D4C6', '#A98A3E', '#5E4A3A', '#4E6A62', '#B9BCBA', '#7A2E3A']; k = 0
        for gx, gz, n_, ry in ((-148.5, 47, 3, 90), (-148.5, 52.4, 3, 90), (-148.5, 57.8, 2, 90), (-148.6, 63.2, 3, 90), (-143.8, 72.5, 3, 0), (-138.8, 72.7, 2, 0), (-133.8, 72.4, 3, 0), (-128.6, 72.6, 1, 0), (-104.2, 72.4, 3, 0), (-99.6, 66, 2, 90), (-99.6, 60.5, 3, 90), (-99.6, 55, 1, 90)):
            y = 0.0
            for j in range(n_): fl = r.uniform(.25, 1.0) if j < n_ - 1 else r.uniform(.6, 1); wreck(M, gx + r.uniform(-.12, .12), y, gz + r.uniform(-.12, .12), ry + r.uniform(-5, 5) + 180 * (k % 2), TW[k % 10], fl, k); y += .72 + .42 * fl; k += 1
            q = (1.0, 2.1) if ry == 90 else (2.1, 1.0); K.box(gx - q[0], 0, gz - q[1], gx + q[0], y, gz + q[1], 'metal')
        wreck(M, -112.5, .26, 50.5, 65, '#D9A93A', 1, 50); K.box(-114, 0, 49, -111, 1.4, 52, 'metal'); wreck(M, -140.5, .26, 47.5, -20, '#4E6A78', 1, 51); K.box(-142.4, 0, 46.4, -138.6, 1.4, 48.6, 'metal')
        junk_front(K, z0)
        def heap(cx, cz, n_, what):
            for i in range(n_): a_ = r.uniform(0, 6.3); q = r.random() ** .6 * 1.5; what(cx + q * math.cos(a_), max(0, 1.3 * (1 - q / 1.6)) * r.uniform(.2, 1), cz + q * math.sin(a_), r)
            K.box(cx - 1.4, 0, cz - 1.4, cx + 1.4, .9, cz + 1.4, 'metal')
        heap(-134, 58, 46, lambda x, y, z, r: tire_tilt(F, x, y + .1, z, r)); heap(-117.5, 66, 40, lambda x, y, z, r: scrap(M, x, y + .1, z, r)); heap(-141.5, 63.5, 34, lambda x, y, z, r: scrap(M, x, y + .1, z, r)); [engine_block(F, -108 + (i % 4) * .75, .15 + (i // 4) * .5, 56.6, r.uniform(0, 30)) for i in range(7)]; pallet(F, -107, 0, 56.6, 0); pallet(F, -105.7, 0, 56.6, 4)
        # crane with a grab
        with K.at(-125.5, 0, 63.5, 28):
            M.mat('steel', '#3A3D40', decay=.6); [M.box(-1.6, .05, s_ * .95 - .25, 1.6, .75, s_ * .95 + .25, .12) for s_ in (-1, 1)]; M.box(-1.0, .45, -.8, 1.0, .85, .8, .02); M.mat('plain', '#D9A02F', decay=.5); M.cyl(.6, .85, 1.0, 18); M.box(-2.2, 1.0, -1.05, 1.1, 2.3, 1.05, .06); M.box(.1, 1.0, .1, 1.5, 2.75, 1.05, .04); K.G.mat('plain'); K.G.quad((1.505, 1.75, 1.0), (1.505, 1.75, .15), (1.505, 2.65, .15), (1.505, 2.65, 1.0)); M.mat('plain', '#14181A'); M.box(.2, 1.7, .15, 1.502, 2.68, 1.052, .01); T0, T1 = np.array([.8, 1.6, -.4]), np.array([7.6, 7.4, -.4]); M.mat('plain', '#D9A02F', decay=.45); q_ = .22
            for a_, b_ in ((-1, -1), (-1, 1), (1, -1), (1, 1)): M.beam(T0 + (0, a_ * q_, b_ * q_), T1 + (0, a_ * q_ * .6, b_ * q_ * .6), .05, .05, 0)
            for i in range(12): t0, t1 = i / 12, (i + 1) / 12; A_, B_ = T0 + (T1 - T0) * t0, T0 + (T1 - T0) * t1; [M.beam(A_ + (0, -q_, s_ * q_ * .9), B_ + (0, q_ * .8, s_ * q_ * .9), .03, .03, 0) for s_ in (-1, 1)]; M.beam(A_ + (0, q_, -q_), B_ + (0, q_ * .9, q_), .03, .03, 0)
            F.mat('steel', '#2C2F30'); F.tube([tuple(T1), (7.6, 3.7, -.4)], .014, 5); F.tube([(-1.6, 2.3, -.4), tuple(T1)], .014, 5); M.mat('steel', '#4A4540', decay=.7); M.cyl(.3, 3.35, 3.7, 12, 7.6, -.4)
            for i in range(5): a_ = i * 1.2566; M.tube([(7.6 + .2 * math.cos(a_), 3.4, -.4 + .2 * math.sin(a_)), (7.6 + .85 * math.cos(a_), 3.0, -.4 + .85 * math.sin(a_)), (7.6 + .7 * math.cos(a_), 2.35, -.4 + .7 * math.sin(a_)), (7.6 + .2 * math.cos(a_), 2.1, -.4 + .2 * math.sin(a_))], .06, 5, bend=.2)
            K.box(-2.2, 0, -1.3, 1.6, 2.7, 1.3, 'metal')
        street_lamp(K, -127.5, 45.5, 0, 7.5, 1.8, 0, order=.3); [decal(K, n, x, .012, z, s, rx=-90, ry=a, a=q) for n, x, z, s, a, q in (('oil_a', -122, 46, 2.4, 0, .9), ('oil_b', -118, 54, 2.6, 50, .9), ('oil_c', -130, 52, 2.2, 0, .9), ('mud', -124, 50, 6, 0, .8), ('mud', -110, 60, 6, 60, .8), ('oil_a', -136, 66, 2.6, 20, .9), ('tires', -124, 43, 1.7, 0, .8))]; BEDS.append((x0 + .2, z0 + .3, -145, 76, 'waste', f)); BEDS.append((-103, 66, x1 - .2, 77, 'waste', f)); BEDS.append((-145, 74.5, -103, 77, 'waste', f))
def salvage_cabin(K, b):
    cabin(K, 'open' if False else 'private' if False else 'costigan' if False else 'salvage', '#7E8F6A', '#EDE6D3', '#8C5A2E', 5, .2)
def tire_tilt(M, x, y, z, r):
    with M.at(x, y + .12, z, r.uniform(0, 360), r.uniform(-55, 55)): M.mat('rubber', (r.uniform(.8, 1.1),) * 3); M.lathe([(.17, -.075), (.27, -.085), (.30, -.05), (.30, .05), (.27, .085), (.17, .075), (.19, 0)], 14)
def scrap(M, x, y, z, r):
    with M.at(x, y, z, r.uniform(0, 360), r.uniform(-50, 50), r.uniform(-50, 50)):
        k = r.random(); M.mat('rust' if k < .5 else 'sheet', (1, 1, 1) if k < .5 else r.choice(['#8C3B32', '#C9C2B0', '#3E5F7A', '#6B7A5E', '#9A9C98']), decay=.65)
        if k < .35: M.tube([(-r.uniform(.4, .9), 0, 0), (0, .06, .05), (r.uniform(.4, .9), 0, 0)], r.uniform(.02, .05), 6)
        elif k < .8: a, c = r.uniform(.3, .6), r.uniform(.25, .5); M.grid(np.array([[(u * a, .10 * (1 - u * u) + .04 * v, v * c) for u in (-1, -.3, .4, 1)] for v in (-1, 0, 1)])); M.grid(np.array([[(u * a, .10 * (1 - u * u) + .04 * v - .012, v * c) for u in (-1, -.3, .4, 1)] for v in (-1, 0, 1)]), flip=True)
        else: M.box(-.3, -.1, -.2, .3, .12, .2, .02)

def build(out):
    BEDS.clear()
    def do(n, fn, s, fine=60): K = Kit(s); fn(K); K.emit(out, n, fine)
    do('diner', diner, 71, 45); do('gas', gas, 72); do('carwash', carwash, 73); do('customs', customs, 74); do('halyard', halyard, 75); do('brightwork', brightwork, 76, 40); do('cinema', cinema, 77); do('townhall', townhall, 78, 110); do('auction', auction, 79); do('salvage', salvage, 80, 80)
    def osei(K): shop_house(K, 'C2', 'osei', ('render', '#E3D3B0', .28), '#8C3B32', '#F0EBDC', (2.2, 5.0, 8.0, 10.8), ((.9, 3.6), (5.6, 9.2)), ((4.1, 5.1), (10.6, 11.6)), roof='tile', roof_t=(.95, .82, .74), aw='#A8432F', seed=2, tone='#D9B06A', lit=.02, night=.5)
    def achter(K): shop_house(K, 'C3', 'achterberg', ('brick', (1.0, .94, .9), 0), '#27424E', '#EDE6D3', (1.9, 5.5, 9.1), ((.8, 4.2), (6.6, 9.9)), ((4.9, 5.9),), seed=3, lamps=3, night=.4)
    def tid(K): shop_house(K, 'C4', 'tidings', ('paint', '#B9BCB2', .3), '#2C3134', '#D9D4C6', (1.8, 4.4, 8.6, 11.2), ((.8, 5.2), (7.2, 9.0)), ((5.8, 6.8), (9.6, 12.2)), 'half', seed=4, lamps=4, tone='#A7A99E', night=.2)
    def tran(K): shop_house(K, 'D3', 'tran', ('render', '#9FB0A8', .3), '#6B3A4A', '#F0EBDC', (2.0, 5.5, 9.0), ((.9, 4.4), (6.4, 10.0)), ((5.0, 5.9),), roof='slate', roof_t=(.9, .92, .95), seed=5, sidewin=True, night=.45)
    def laun(K): shop_house(K, 'D4', 'laundromat', ('brick', (1.05, .9, .82), 0), '#3E7A8C', '#EDE9DE', (1.6, 4.2, 6.8, 9.4, 11.8), ((.8, 5.4), (7.0, 10.4)), ((5.8, 6.7), (11.0, 12.0)), seed=6, lit=.03, tone='#C9D6D2', night=.6)
    def bilge(K): shop_house(K, 'D5', 'bilge', ('paint', '#5E4A3E', .34), '#23302E', '#C9A24A', (2.4, 6.0, 9.8, 13.6), ((1.0, 3.8), (6.2, 8.4), (10.6, 13.4)), ((4.4, 5.6), (14.0, 15.0)), 'panel', seed=7, lamps=4, sill=1.0, tone='#8C5A32', lit=.12, night=.3)
    for n, fn, s in (('osei', osei, 81), ('achterberg', achter, 82), ('tidings', tid, 83), ('tran', tran, 84), ('laundromat', laun, 85), ('bilge', bilge, 86)): do(n, fn, s, 45)
    def cones(K):
        p = plot('E2'); F = K.F; f = p['floor']
        with K.at(0, f, 0):
            for x, z in [(-110 + i * 3.4, -106) for i in range(7)] + [(-110 + i * 3.4, -120) for i in range(7)] + [(-104 + i * 4, -113) for i in range(3)]: F.mat('plain', '#C9562A', decay=.2); F.lathe([(.19, .03), (.15, .03), (.03, .62), (.0001, .63)], 12, x=x, z=z); F.mat('rubber'); F.box(x - .19, 0, z - .19, x + .19, .035, z + .19, .01); F.mat('plain', '#E9E5D8'); F.lathe([(.108, .27), (.082, .40)], 12, x=x, z=z)
            for a_, L_, ry in (((-114, -126), 27, 0), ((-114, -100.8), 25.2, 90), ((-87, -100.8), 25.2, 90)):
                with K.at(a_[0], 0, a_[1], ry): chain_fence(K, L_, 1.6, 3.0, decay=.45)
            BEDS.append((-113.6, -125.6, -88, -123.5, 'waste', f))
    do('cones', cones, 87, 80)
