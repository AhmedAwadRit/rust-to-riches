"""The other seller places: lock-ups, trader pitches, Top Farm."""
from front import *

def updoor(M, x0, x1, y0, y1, tint, ang=0, decay=.35, seed=1):
    """Steel up-and-over door in the current wall frame; ang 0 is shut, 88 is fully up."""
    w, h = x1 - x0, y1 - y0; k = max(6, round(w / .16)); a = math.radians(ang); py = y0 + h - .05
    with M.at(0, py, -.10 - (1.35 * math.sin(a)), rx=-ang): 
        M.mat('sheet', tint, decay=decay); xs = np.linspace(x0, x1, k * 4 + 1); zz = np.array([0, .018, .018, 0] * k + [0]); y_ = lambda v: v - h + .05
        M.grid(np.array([[(x, y_(v), z) for x, z in zip(xs, zz)] for v in (.08, h * .5, h - .08)]), smooth=False); M.grid(np.array([[(x, y_(v), z - .02) for x, z in zip(xs, zz)] for v in (.08, h - .08)]), flip=True, smooth=False)
        M.mat('plain', tint, decay=decay); [M.box(*q, .004) for q in ((x0, y_(0), -.03, x1, y_(.08), .03), (x0, y_(h - .08), -.03, x1, y_(h - .02), .03), (x0, y_(0), -.03, x0 + .06, y_(h - .02), .03), (x1 - .06, y_(0), -.03, x1, y_(h - .02), .03))]; M.mat('steel', '#B9BDBE', decay=.3); M.tube([((x0 + x1) / 2 - .07, y_(.75), .03), ((x0 + x1) / 2 - .07, y_(.75), .07), ((x0 + x1) / 2 + .07, y_(.75), .07), ((x0 + x1) / 2 + .07, y_(.75), .03)], .009, 6)
def lockups(K):
    p = plot('H1'); b = p['buildings'][0]; w, d, h = b['size']; M, F = K.M, K.F; r = K.r; n = 8; P_ = w / n; t = .12
    TINT = ['#4E6F86', '#7A3B32', '#C8BFA6', '#5B6B4E', '#8C8F8E', '#3E5A66', '#B08A3E', '#6B5A6A']; OPEN = {0: 86, 2: 84, 4: 88, 6: 70}
    with seat(K, p, b):
        H = 2.42; M.mat('concrete', (.86, .86, .84)); [M.box(-w / 2 + P_ * i + .005, -.3, -d / 2, -w / 2 + P_ * (i + 1) - .005, .02, d / 2 + .25, .012) for i in range(n)]; K.box(-w / 2, -.3, -d / 2, w / 2, .02, d / 2 + .25)
        ops = [(P_ * i + .32, .02, P_ * (i + 1) - .32, 2.14) for i in range(n)]
        with K.face('front', w, d):
            M.mat('block', (.80, .79, .76)); wall(M, w, H + .22, ops, 'flat', base=.02); [reveal(M, o, .14, bottom=False) for o in ops]; M.mat('concrete', (.9, .9, .87)); M.box(-.03, H + .22, -.2, w + .03, H + .31, .05, .012); [M.box(o[0] - .12, o[3], -.02, o[2] + .12, o[3] + .16, .014, .006) for o in ops]
            for i, o in enumerate(ops):
                updoor(M, o[0] + .02, o[2] - .02, o[1], o[3], TINT[i], OPEN.get(i, 0), .30 + .3 * r.random()); sign(K, f'unit{i + 1}', o[0] - .02 + (o[2] - o[0]) / 2, 2.44, .02, h=.30); decal(K, ('runs', 'runs_b')[i % 2], (o[0] + o[2]) / 2, 2.05, .017, 3.1, .9, a=.6, flip=i % 3 == 0)
                if i in OPEN: porch_light(K, o[2] + .16, 2.0, .01, order=.05 + .1 * i)
            sign(K, 'lockups', w - 1.5, H - .02, .06, w=.01) if False else None
        with K.face('back', w, d): M.mat('block', (.74, .75, .70)); wall(M, w, H, [], 'flat', base=-.2); [decal(K, 'moss', 2 + 4 * i, .45, .01, 4.0, 1.1, a=.8, flip=i % 2) for i in range(6)]
        for q in ('left', 'right'):
            with K.face(q, w, d): M.mat('block', (.78, .77, .74)); wall(M, d, H + .2, [], 'flat', base=-.2); decal(K, 'damp', d / 2, .7, .01, 5.2, 1.6, a=.35); decal(K, 'runs_b', d / 2, 1.9, .012, 5.2, 1.3, a=.7)
        # corrugated roof falling to the back
        M.mat('zinc', (.50, .51, .50), decay=.54)
        with M.at(-w / 2 - .1, H + .02, -d / 2 - .25): sheet_slope(M, 0, w + .2, .33 - .13, d + .22, .33 - .13, 0, seg=3) if False else None
        slope_z = [(-d / 2 - .25, H - .02), (d / 2 - .12, H + .24)]; L_ = math.hypot(slope_z[1][0] - slope_z[0][0], slope_z[1][1] - slope_z[0][1]); sheet_slope(M, -w / 2 - .1, w / 2 + .1, slope_z[0][1], slope_z[0][0], slope_z[1][1], slope_z[1][0], seg=3); gutter(K, -w / 2 - .1, w / 2 + .1, H - .06, -d / 2 - .30); [downpipe(K, x, H - .1, -d / 2 - .30, -d / 2 - .03) for x in (-w / 2 + .3, 0, w / 2 - .3)]
        # insides
        for i in range(n):
            x0, x1 = -w / 2 + P_ * i + .06, -w / 2 + P_ * (i + 1) - .06; z0, z1 = -d / 2 + .1, d / 2 - .14; K.box(x0 - .06, 0, -d / 2, x0 + .04, H, d / 2, 'concrete')
            if i in OPEN:
                M.mat('block', (.74, .73, .70)); M.quad((x0, 0, z1), (x0, 0, z0), (x0, H, z0), (x0, H, z1)); M.quad((x1, 0, z0), (x1, 0, z1), (x1, H, z1), (x1, H, z0)); M.quad((x0, 0, z0), (x1, 0, z0), (x1, H, z0), (x0, H, z0)); M.mat('wood_old', (.5, .5, .48)); M.quad((x0, H - .04, z0), (x1, H - .04, z0), (x1, H + .16, z1), (x0, H + .16, z1)); [M.box(x0, H - .14 + (z - z0) * .036, z - .035, x1, H - .02 + (z - z0) * .036, z + .035, 0, 'yYzZ') for z in np.arange(z0 + .5, z1, 1.0)]
                M.mat('block', (.74, .73, .70)); M.quad((x1, 0, z1), (x1 - .26, 0, z1), (x1 - .26, H, z1), (x1, H, z1)); M.quad((x0 + .26, 0, z1), (x0, 0, z1), (x0, H, z1), (x0 + .26, H, z1)); garage_things(K, i, x0, x1, z0, z1); M.mat('plain', '#E8E6DC', lit=1.05 + .1 * i); M.box((x0 + x1) / 2 - .6, H - .10, -.8, (x0 + x1) / 2 + .6, H - .06, -.72, .005); K.lamp((x0 + x1) / 2, H - .35, -.6, 'porch', .05 + .1 * i)
            else: K.box(x0, 0, d / 2 - .14, x1, H, d / 2 - .02, 'metal')
        K.box(w / 2 - .1, 0, -d / 2, w / 2, H, d / 2); K.box(-w / 2, 0, -d / 2, w / 2, H, -d / 2 + .1); K.box(-w / 2, H, -d / 2, w / 2, H + .2, d / 2); [K.box(-w / 2 + P_ * i - .3, 0, d / 2 - .14, -w / 2 + P_ * i + .3, H, d / 2) for i in range(1, n)]; K.occlude(-w / 2 + .1, 0, -d / 2 + .02, w / 2 - .1, H - .1, -d / 2 + .1)
    with K.at(0, p['floor'], 0):
        for a_, c_ in (((-35.6, -100.9), (-28.2, -100.9)), ((-0.6, -100.9), (7.6, -100.9))):
            with K.at(a_[0], 0, a_[1]): chain_fence(K, c_[0] - a_[0], 1.7, 2.5, decay=.45)
        for x, z0, z1 in ((-35.6, -121.5, -100.9), (7.6, -121.5, -100.9)):
            with K.at(x, 0, z1, 90): chain_fence(K, z1 - z0, 1.7, 2.7, decay=.45)
        with K.at(-29.6, 0, -101.6, 0): M.mat('siding', '#36506A', decay=.35); [M.box(q - .05, -.2, -.05, q + .05, 2.5, .05, .008) for q in (-1.15, 1.15)]; M.box(-1.36, 1.9, -.03, 1.36, 2.46, .03, .008); sign(K, 'lockups', 0, 2.18, .034, w=2.66); sign(K, 'lockups', 0, 2.18, -.034, w=2.66, ry=180)
        [decal(K, nm, x, .012, z, s, rx=-90, ry=a, a=q) for nm, x, z, s, a, q in (('oil_a', -25.2, -106.4, 1.5, 0, .8), ('oil_b', -18.6, -107.4, 1.3, 40, .75), ('oil_c', -12.2, -106.2, 1.2, 10, .8), ('oil_a', -6.2, -107.8, 1.4, 90, .7), ('oil_b', -9.4, -106.8, .9, 0, .5), ('crack_a', -20, -104, 4, 0, .8), ('crack_b', -3, -103.5, 4.4, 90, .8), ('crack_a', -30, -110, 5, 200, .8), ('mud', 4, -111, 4, 0, .5))]
        for i, x in enumerate((-22.0, -15.6, -9.2, -2.8)): decal(K, 'tires', x + .1, .012, -105.0, 1.7, 7, rx=-90, a=.5)
        tire_flat(F, 1.2, .09, -112.4); tire_flat(F, 1.25, .26, -112.35); tire_flat(F, 1.9, .09, -112.9); drum(F, 2.6, -112.2, '#7A3E34'); drum(F, 3.2, -112.6, '#4C5B60'); pallet(F, 4.6, 0, -112.6, 12); engine_block(F, 4.6, .15, -112.6, 20); bin_round(F, -27.6, -112.8); wheel_bin(F, -29.0, -113.0, 0); crate(F, -21.9, 0, -112.7, 12); bench_seat(K, -16.4, -111.9, 170); street_lamp(K, 5.4, -114.6, -30, 6.5, 1.3, 0, order=.2)
def engine_block(M, x, y, z, ry):
    with M.at(x, y, z, ry): M.mat('rust', (1, 1, 1)); M.box(-.28, .0, -.14, .28, .36, .14, .02); M.box(-.30, .30, -.11, .30, .42, .11, .015); M.box(-.26, -.0, -.10, .26, .02, .10, .01); M.mat('steel', (.5, .5, .5), decay=.6); [M.cyl(.042, .42, .44, 12, -.2 + i * .135, 0) for i in range(4)]; M.lathe([(.0001, 0), (.09, 0), (.09, .03), (.0001, .03)], 14) if False else None
def bench_seat(K, x, z, ry): armchair(K, x, .0, z, ry, '#4A3B36', 1.25)
def garage_things(K, i, x0, x1, z0, z1):
    """What each young seller keeps: bench, shelves, spares."""
    F = K.F; r = K.r; y = .02; F.mat('wood_old', (.95, .9, .8)); F.box(x0 + .02, .86, z0 + .02, x1 - .02, .92, z0 + .62, .006); [F.box(q, y, z0 + .5, q + .07, .86, z0 + .58, .004) for q in (x0 + .05, x1 - .14)]; F.box(x0 + .02, .3, z0 + .04, x1 - .02, .33, z0 + .5, .004); boxes(K, 3, x0 + .1, z0 + .05, x1 - .1, z0 + .48, .33, (.3, .4)); F.mat('plain', r.choice(['#A5342B', '#3E5F7A', '#3E3F40'])); F.box(x0 + .3, .92, z0 + .12, x0 + .95, 1.28, z0 + .42, .012); F.mat('plain', '#C9CCC8'); [F.box(x0 + .32, .95 + k * .08, z0 + .42, x0 + .93, 1.01 + k * .08, z0 + .43, .003) for k in range(4)]
    F.mat('wood_new', (.9, .8, .66)); F.box(x0 + .2, 1.35, z0 + .005, x1 - .2, 2.0, z0 + .02, .002); F.mat('steel', (.7, .7, .7)); [F.box(x0 + .35 + k * .17, 1.62 - .02 * (k % 4), z0 + .02, x0 + .37 + k * .17, 1.88, z0 + .032, .002) for k in range(12)]
    [tire_flat(F, x1 - .38, y + .09 + k * .17, z0 + 1.1) for k in range((3, 4, 2, 4)[i // 2])]; engine_block(F, x0 + .5, y + .12, z0 + 1.35, 80) if i in (0, 4) else drum(F, x0 + .4, z0 + 1.3, ('#6B7A3E', '#3E5A66')[i // 4], y=y); F.mat('wood_old'); [F.box(x0 + .3 + q, y, z0 + 1.0, x0 + .4 + q, y + .12, z0 + 1.7, .004) for q in (0, .3)] if i in (0, 4) else None
    if i == 2: F.mat('fabric', '#8A3A36'); F.box(x0 + .02, 1.5, z0 + 2.0, x0 + .04, 2.2, z0 + 3.2, .001)
    if i == 6: bike(F, x1 - .3, .6, 90, '#D9A93A')
    F.mat('plain', '#A5342B'); F.lathe([(.07, y), (.07, y + .42), (.05, y + .47), (.02, y + .5)], 10, x=x1 - .2, z=z1 - .5); F.mat('plain', '#D9D4C6'); [F.lathe([(.085, y), (.09, y + .2), (.0001, y + .2)], 10, x=x0 + .2 + k * .2, z=z1 - .6) for k in range(2)]; boxes(K, 3, x0 + .05, -.9, x0 + .6, 1.2, y, (.3, .45))

def cabin(K, nm, tint, trim, stripe, seed, lit=.2):
    """Site cabin on blocks, front to +z."""
    M, F = K.M, K.F; w, d, H = 4.0, 2.4, 2.32; fl = .24; r = K.r; M.mat('block', (.8, .8, .78)); [M.box(x - .2, -.05, z - .1, x + .2, fl - .06, z + .1, .006) for x in (-1.7, 0, 1.7) for z in (-.95, .95)]; M.mat('steel', '#3E4244', decay=.6); M.box(-w / 2, fl - .08, -d / 2, w / 2, fl + .06, d / 2, .006)
    fr = [(2.72, fl + .03, 3.58, fl + 2.02), (.45, fl + .9, 2.2, fl + 1.9)]; H1 = fl + H
    for q, a, ops in (('front', w, fr), ('back', w, []), ('left', d, [(.7, fl + 1.0, 1.7, fl + 1.8)]), ('right', d, [])):
        with K.face(q, w, d):
            sheets(M.mat('sheet', tint, decay={1: .13, 2: .21, 3: .17, 4: .28, 5: .40}.get(seed, .16) + .15 * (q != 'front')), a, H1, ops, pitch=.14, amp=.02, rib=True, base=fl, joint=9); M.mat('plain', trim, decay=.35); [reveal(M, o, .07) for o in ops]; [M.box(u - .03, fl, 0, u + .03, H1, .04, .004) for u in (0, a)]; M.box(0, H1 - .12, 0, a, H1 + .04, .05, .006)
            if q == 'front': door(K, ops[0], 'half', stripe, trim, depth=.05, lit=lit); shop_window(K, ops[1], trim, 2, lit=lit, depth=.06, dep=1.9, stall=False); blind(K, ops[1], -.13, drop=.3 + .15 * (seed % 4), lit=lit); decal(K, 'rust_c', .3, H1 - .55, .045, .4, a=.8); decal(K, 'runs', 2.0, H1 - .5, .044, 3.9, .7, a=.4)
            elif q == 'left': window(K, ops[0], 'metal', trim, .06, fill='blind', lit=lit)
            else: decal(K, 'rust_b', a * .7, H1 - .5, .03, .5, a=.9); decal(K, 'runs_b', a / 2, H1 - .6, .029, a, 1.0, a=.7)
    M.mat('felt', (.58, .575, .56)); M.box(-w / 2 - .04, H1 + .02, -d / 2 - .04, w / 2 + .04, H1 + .07, d / 2 + .04, .01, 'Y'); M.mat('steel', '#3E4244', decay=.4); [M.beam((x, H1, d / 2 - .05), (x, H1 + .72, d / 2 - .05), .05, .05, .004) for x in (-1.6, 1.6)]; [M.beam((x, H1 + .05, d / 2 - .8), (x, H1 + .6, d / 2 - .07), .04, .04, .004) for x in (-1.6, 1.6)]; M.box(-1.78, H1 + .08, d / 2 - .03, 1.78, H1 + .74, d / 2 + .03, .008); sign(K, nm, 0, H1 + .41, d / 2 + .034, w=3.5)
    with K.at(-(w / 2 - 3.15) * -1 if False else 3.15 - w / 2, fl + .0, d / 2): M.mat('siding', '#8A8F8A', decay=.5); [M.box(-.75 + i * .15, -.05, 0, -.606 + i * .15, 0, .8, .004) for i in range(10)]; M.box(-.75, -.05 - .09, .8, .75, -.09, 1.1, .005); K.box(-.75, -.3, 0, .75, 0, .8, 'wood'); K.box(-.75, -.3, .8, .75, -.09, 1.1, 'wood'); M.mat('wood_old'); [M.box(q - .03, -.24, .02, q + .03, -.05, .78, .003) for q in (-.7, .7)]
    porch_light(K, 3.72 - w / 2 + .16 - .1, fl + 1.8, d / 2 + .02, order=lit); K.box(-w / 2, 0, -d / 2, w / 2, H1, d / 2, 'metal'); gas_bottle(F, w / 2 + .22, -.7, r.choice(['#C46A3A', '#5E7A84'])); F.mat('plain', '#2C2F30'); F.tube([(-w / 2 + .4, H1, -.7), (-w / 2 + .4, H1 + .7, -.7)], .045, 8); aerial(F, w / 2 - .4, H1 + .05, -.8, 1.3, 40)
def pitches(K):
    p = plot('I6'); f = p['floor']; M, F = K.M, K.F; r = K.r; D_ = [('stanton', '#C9C2B0', '#EDE6D3', '#A5342B', '#A5342B'), ('costigan', '#6E8A7C', '#F0EBDC', '#1F5A4A', '#1F5A4A'), ('marchetti', '#D8D3C6', '#25364A', '#25364A', '#25364A'), ('abramian', '#B9A071', '#23262A', '#23262A', '#D9A93A')]
    for i, b in enumerate(p['buildings']):
        with seat(K, p, b): cabin(K, *D_[i][:4], i + 1, .1 + .2 * i)
    with K.at(0, f, 0):
        X = [-15.6, 0, 16, 32, 47.6]
        for i in range(4):
            a, c = X[i], X[i + 1]; cx = p['buildings'][i]['center'][0]; pad(K, cx - 1.9, -189.2, cx + 5.6, -182.6, tint=((1, 1, 1), (.95, .95, .93), (.98, .95, .9), (.92, .92, .92))[i], size=2.5); [decal(K, nm, cx + dx, .045, dz, s, rx=-90, a=q) for nm, dx, dz, s, q in ((('oil_a', 'oil_b', 'oil_c', 'oil_a')[i], .2, -185.2, 1.1, .7), ('tires', 1.8, -186.5, 1.7, .5))]
            if i < 3: 
                with K.at(c, 0, -193.6, -90): chain_fence(K, 21.0, 1.2, 2.7, decay=.4)
            z = -193.4  # bunting on two poles at the road side, tires painted white
            for x in (a + .7, c - .7): M.mat('plain', '#D9D4C6', decay=.4); M.cyl(.035, -.1, 4.2, 8, x, z); K.box(x - .05, 0, z - .05, x + .05, 3, z + .05, 'metal')
            pennants(K, (a + .7, 4.1, z), (c - .7, 4.1, z), D_[i][4], ('#EDE6D3', '#F0C24A', '#D9D4C6', '#A5342B')[i]); pennants(K, (a + .7, 4.1, z), (cx - 1.8, 3.2, -177.3), D_[i][4], '#EDE6D3')
            for k in range(3): x = a + 1.2 + k * .62; tire_half(M, x, -193.2) 
        with K.at(16, 0, -193.7, 180) if False else K.at(-13.2, 0, -193.5, 180): [M.mat('wood_old').box(q - .07, -.2, -.07, q + .07, 3.4, .07, .008) for q in (-1.3, 1.3)]; M.mat('siding', '#EDE6D3', decay=.3); M.box(-1.66, 2.3, .07, 1.66, 3.36, .11, .008); sign(K, 'pitches', 0, 2.83, .114, w=3.24); K.box(-1.4, 0, -.1, 1.4, 3.3, .1, 'wood')
        # each trader's own corner
        [tire_flat(F, -12.6 + (k // 4) * .66, .09 + (k % 4) * .17, -176.4) for k in range(8)]; drum(F, -4.6, -175.2, '#7A3E34'); wheel_bin(F, -5.0, -176.6, 0)
        with K.at(11.8, 0, -176.2, 180): bench(M, '#6E8A7C')
        for q in (5.4, 10.6): F.mat('plain', '#A2674C'); F.lathe([(.16, 0), (.22, .32), (.24, .36), (.2, .36), (.19, .3), (.0001, .3)], 14, x=q, z=-178.0); [pot_leaf(F, q + r.uniform(-.14, .14), .30, -178 + r.uniform(-.14, .14), r, r.choice(['#C2453B', '#E8E1D5', '#D9A83F']), .3) for _ in range(22)]
        crate(F, 27.2, 0, -175.6, 10); crate(F, 27.25, .3, -175.6, -8); ladder(F, (27.0, .02, -174.6), (27.0, 2.5, -175.3)); engine_block(F, 28.4, .15, -175.4, 15); pallet(F, 28.4, 0, -175.4, 15); armchair(K, 43.4, .02, -177.6, 185, '#A8823E'); umbrella(K, 44.4, -177.3); boxes(K, 6, 42.6, -175.8, 45.2, -174.6)
        for x, order in ((0, .2), (32, .35)): street_lamp(K, x, -178.4, 180, 7.0, 1.8, 0, order=order)
        with K.at(-15.6, 0, -172.6): chain_fence(K, 63.2, 1.8, 3.2, decay=.5, barb=True)
        for x in (-15.6, 47.6):
            with K.at(x, 0, -172.6, 90): chain_fence(K, 20.8, 1.6, 2.7, decay=.45)
        BEDS.append((-15, -174.6, 47, -172.8, 'waste', f))
def umbrella(K, x, z):
    F = K.F; F.mat('zinc'); F.cyl(.02, 0, 2.2, 7, x, z); A = np.linspace(0, math.tau, 9)
    for i in range(8): F.mat('fabric', '#D9A93A' if i % 2 else '#EDE6D3', decay=.1); a, b = A[i], A[i + 1]; q = [(x, 2.25, z), (x + 1.15 * math.cos(a), 1.85, z + 1.15 * math.sin(a)), (x + 1.15 * math.cos(b), 1.85, z + 1.15 * math.sin(b))]; F.poly(q); F.poly(q[::-1])
    F.mat('concrete_old'); F.cyl(.22, 0, .1, 12, x, z)
def tire_half(M, x, z): 
    M.mat('plain', (.78, .77, .72), decay=.3); A = np.linspace(0, math.pi, 13); R, t = .30, .085; [M.tube([(x + R * .82 * math.cos(a), R * .82 * math.sin(a) - .02, z) for a in A], .075, 8)]
def pennants(K, a, b, c1, c2, drop=.45, step=.34):
    F = K.F; a, b = np.array(a, float), np.array(b, float); P_ = np.array(sag(a, b, drop, 15)); F.mat('rope'); F.tube(list(P_), .004, 4); L = np.linalg.norm(b - a); n = int(L / step); r = K.r; d = unit((b - a) * [1, 0, 1]); s = np.array([-d[2], 0, d[0]])
    for i in range(n): t = (i + .3) / n * 14; j = int(t); p = P_[j] + (P_[j + 1] - P_[j]) * (t - j); q = p + d * .2; k = r.uniform(-.12, .12); tip = (p + q) / 2 + (0, -.27, 0) + s * k; F.mat('fabric', c1 if i % 2 else c2, decay=.1); F.poly([tuple(p), tuple(tip), tuple(q)]); F.poly([tuple(q), tuple(tip), tuple(p)])

def barn(K, p, b, tint, trim, roof_t, seed, hay=True):
    """Barn with two sliding doors in the sea-facing gable, pushed open. Cars stand inside, so nothing below 3.2 m over them."""
    w, d, h = b['size']; M, F = K.M, K.F; r = K.r; H = 4.4; rise = h - H; t = .14; s = ('board', tint, .5)
    with seat(K, p, b):
        D_ = [(1.35, .03, 4.65, 3.35), (7.35, .03, 10.65, 3.35)]; lo = (5.25, 5.3, 6.75, 6.7); M.mat('stone', (.9, .89, .86)); [M.box(*q, .02, 'xXzZY') for q in ((-w / 2 - .06, -.4, -d / 2 - .06, -w / 2 + .3, .55, d / 2 + .06), (w / 2 - .3, -.4, -d / 2 - .06, w / 2 + .06, .55, d / 2 + .06), (-w / 2, -.4, -d / 2 - .06, w / 2, .55, -d / 2 + .3), (-w / 2, -.4, d / 2 - .3, -w / 2 + 1.3, .55, d / 2 + .06), (-1.3, -.4, d / 2 - .3, 1.3, .55, d / 2 + .06), (w / 2 - 1.3, -.4, d / 2 - .3, w / 2, .55, d / 2 + .06))]
        M.mat('soil', (.50, .43, .34)); i0 = len(M.V); [M.quad((-w / 2 + .2, .012, a), (w / 2 - .2, .012, a), (w / 2 - .2, .012, b_), (-w / 2 + .2, .012, b_), uv=(0, -a)) for a, b_ in zip(np.linspace(d / 2, -d / 2 + .2, 9), np.linspace(d / 2, -d / 2 + .2, 9)[1:])]; i1 = len(M.V)  # trodden earth and straw dust
        with K.face('front', w, d):
            skin(M, s, .6); wall(M, w, H, D_ + [lo], 'board', rise, base=.55 if False else .03); [reveal(M, o, t) for o in D_ + [lo]]; M.mat('siding', trim, decay=.45); [M.box(*q, .006) for o in D_ + [lo] for q in ((o[0] - .14, o[1], .0, o[0], o[3] + .14, .035), (o[2], o[1], .0, o[2] + .14, o[3] + .14, .035), (o[0], o[3], .0, o[2], o[3] + .14, .035))]
            M.mat('steel', '#3E4244', decay=.7); M.box(.1, 3.62, .06, w - .1, 3.70, .12, .004); [M.box(q, 3.55, .0, q + .06, 3.72, .08, .003) for q in np.arange(.3, w, 1.4)]
            for o, dx in zip(D_, (-1, 1)):  # leaves slid aside on their rail
                x0 = o[0] - 1.25 if dx < 0 else o[2] - 2.05; 
                for k in range(22): M.mat('board' if False else 'siding', np.array(srgb(tint)) * r.uniform(.86, 1.04), decay=.62); q = x0 + k * .15; M.box(q + .003, .06, .075, q + .147, 3.5, .10, .003, 'xXyYzZ')
                M.mat('siding', trim, decay=.5); [M.box(x0, y, .10, x0 + 3.3, y + .16, .125, .004) for y in (.1, 1.7, 3.3)]; [M.box(q, .1, .10, q + .16, 3.46, .125, .004) for q in (x0, x0 + 3.14)]; M.beam((x0 + .15, .22, .115), (x0 + 3.15, 1.74, .115), .02, .15, .003, up=(0, 0, 1)) ; M.beam((x0 + .15, 3.34, .115), (x0 + 3.15, 1.82, .115), .02, .15, .003, up=(0, 0, 1)); F.mat('steel', '#2E3133', decay=.6); [F.box(q, 3.42, .1, q + .06, 3.72, .13, .003) for q in (x0 + .5, x0 + 2.7)]
            M.mat('plain', '#14130F'); M.quad((lo[0], lo[1], -.2), (lo[2], lo[1], -.2), (lo[2], lo[3], -.2), (lo[0], lo[3], -.2)); M.mat('siding', trim, decay=.5); M.beam((6, 7.35, 0), (6, 7.35, 1.1), .10, .14, .006, up=(0, 1, 0)); F.mat('rope'); F.tube([(6, 7.28, 1.0), (6, 5.2, 1.0)], .012, 5); decal(K, 'runs_b', 6, 3.0, .03, 11.8, 2.6, a=.45)
            [porch_light(K, q, 3.95, .03, order=.1 * i + .1, kind='sodium') for i, q in enumerate((3.0, 9.0))]
        with K.face('back', w, d): skin(M, s, .4); wall(M, w, H, [], 'board', rise, base=.03)
        for q in ('left', 'right'):
            ops = [(3.0, 1.6, 4.0, 2.4), (7.5, 1.6, 8.5, 2.4), (12.0, 1.6, 13.0, 2.4)]
            with K.face(q, w, d): skin(M, s, .5); wall(M, d, H, ops, 'board', base=.03); [reveal(M, o, t) for o in ops]; M.mat('siding', trim, decay=.4); [M.box(o[0] - .1, o[1] - .1, 0, o[2] + .1, o[1], .05, .005) for o in ops]; [window(K, o, 'metal', trim, .1, fill='', rm=False, munt=(2, 2)) for o in ops]
        i2, j2 = len(M.V), len(F.V)
        # inside: boards, posts, tie beams, hay loft at the back
        M.mat('wood_old', (.76, .66, .52)); a, c = w / 2 - t, d / 2 - t; wy = [(-c, c)]
        M.quad((-a, 0, -c), (a, 0, -c), (a, H, -c), (-a, H, -c)); M.poly([(-a, H, -c), (a, H, -c), (0, H + rise, -c)])
        for sg in (1, -1):
            cut = sorted((d / 2 - o[2], d / 2 - o[0]) if True else o for o in ((3.0, 0, 4.0), (7.5, 0, 8.5), (12.0, 0, 13.0))); z = -c; segs = []
            for q0, q1 in cut: 
                q0, q1 = (q0, q1) if sg > 0 else (q0, q1); segs += [(z, q0, 1.6, 2.4)]; z = q1
            segs += [(z, c, 1.6, 2.4), (-c, c, 0, 1.6), (-c, c, 2.4, H)]
            for z0_, z1_, y0, y1 in segs: P_ = [(sg * a, y0, z0_), (sg * a, y0, z1_), (sg * a, y1, z1_), (sg * a, y1, z0_)]; M.quad(*(P_ if sg > 0 else P_[::-1]))
        with K.face('back', w, d - 2 * t) if False else M.at(w / 2, 0, d / 2 - t, 180): wall(M, w, H, [(w - o[2], o[1], w - o[0], o[3]) for o in D_], 'flat', rise, base=0)
        M.mat('wood_old', (.66, .62, .55)); [M.box(sx * (a - .1) - .1, 0, z - .1, sx * (a - .1) + .1, H, z + .1, .01, 'xXzZ') for sx in (-1, 1) for z in np.linspace(-c + .2, c - .2, 5)]; [M.box(-.11, 0, z - .11, .11, H + .2, z + .11, .012, 'xXzZ') for z in np.linspace(-c + .2, c - .2, 5)]; [M.box(-a, H - .15, z - .09, a, H + .08, z + .09, .008) for z in np.linspace(-c + .2, c - .2, 5)]
        for z in np.linspace(-c + .2, c - .2, 9): [M.beam((sg * a, H, z), (0, H + rise - .12, z), .07, .16, 0) for sg in (-1, 1)]
        M.mat('wood_old', (.7, .66, .58)); M.box(-a, 3.35, -c, a, 3.45, -c + 4.2, .004) if hay else None
        for i in range(18 if hay else 0): x, z, y = -4.9 + (i % 6) * 1.12 + (.0 if i < 12 else .4), -c + .5 + (i // 6 % 2) * .95, 3.45 + (.38 if i >= 12 else 0); bale(F, x, y, z, r.uniform(-6, 6))
        for x, z, ry in ((-5.0, -4.6, 5), (-5.0, -5.5, -4), (5.1, -6.6, 88), (5.1, -5.4, 92)): bale(F, x, .02, z, ry)
        F.mat('wood_old'); [F.beam((-5.62, .1 + 0, z), (-5.78, 2.1, z + .1), .03, .03, .003) for z in (2.2, 2.5)]; drum(F, 5.3, 4.9, '#6B7A3E'); drum(F, 5.35, 4.2, '#4C5B60'); ladder(F, (.35, .02, -c + 5.0), (.35, 3.6, -c + 4.15)); wheel(F, -5.55, .75, 4.6); K.M.mat('plain', (1, .9, .7), lit=1.15); [K.M.lathe([(.0001, 3.98), (.04, 4.0), (.05, 4.05), (.03, 4.14)], 8, x=x, z=1.0) for x in (-3, 3)]; [K.lamp(x, 3.8, 1.0, 'sodium', .15) for x in (-3, 3)]
        dusk(M, i0, d, .06, .40, b=i1); dusk(M, i2, d, .06, .40); dusk(F, j2, d, .06, .40)
        # roof: sheets laid over old boards
        with K.at(ry=90): gable_roof(K, d, w, H, rise, oe=.45, og=.4, kind='zinc', tint=roof_t, sheet=dict(pitch=.076, amp=.018, seg=3), trim=trim, decay=.62, gut=True, soffit=False, pipes=((-1, 1), (1, -1)))
        M.mat('wood_old', (.62, .55, .45)); k = rise / (w / 2); i3 = len(M.V)
        for sg in (1, -1): q = [(sg * a, H - .02 + 0, -c), (sg * a, H - .02, c), (0, H + rise - .04, c), (0, H + rise - .04, -c)]; M.quad(*(q if sg > 0 else q[::-1]))
        dusk(M, i3, d, .08, .46)
        for q in ((-w / 2, 0, -d / 2, -w / 2 + .2, H, d / 2), (w / 2 - .2, 0, -d / 2, w / 2, H, d / 2), (-w / 2, 0, -d / 2, w / 2, H, -d / 2 + .2), (-w / 2, 0, d / 2 - .2, -w / 2 + 1.35, H, d / 2), (-1.35, 0, d / 2 - .2, 1.35, H, d / 2), (w / 2 - 1.35, 0, d / 2 - .2, w / 2, H, d / 2)): K.box(*q, 'wood')
        K.occlude(-w / 2, 0, -d / 2, -w / 2 + .1, H, d / 2); K.occlude(w / 2 - .1, 0, -d / 2, w / 2, H, d / 2); K.occlude(-w / 2, 0, -d / 2, w / 2, H, -d / 2 + .1)
def bale(M, x, y, z, ry):
    with M.at(x, y, z, ry): t = M.r.uniform(.9, 1.1); M.mat('fabric', (.70 * t, .58 * t, .33 * t)); M.box(-.5, 0, -.23, .5, .36, .23, .04); M.mat('rope', (.8, .5, .3)); [M.box(q - .006, -.002, -.235, q + .006, .365, .235, 0) for q in (-.2, .2)]
def wheel(M, x, y, z, R=.72):
    with M.at(x, y, z, 90, 0, 0): M.mat('wood_old', (.9, .85, .78)); A = np.linspace(0, math.tau, 25); M.tube([(R * math.cos(a), R * math.sin(a), 0) for a in A], .035, 6, caps=False); [M.tube([(0, 0, 0), (R * math.cos(a), R * math.sin(a), 0)], .018, 5) for a in A[:-1:2]]; M.tube([(0, 0, -.08), (0, 0, .08)], .08, 10)
def farm(K):
    p = plot('J1'); f = p['floor']; M, F = K.M, K.F; r = K.r; barn(K, p, bld(p, 'barn A'), '#7D3B30', '#D9D3C2', (.68, .66, .63), 31); barn(K, p, bld(p, 'barn B'), '#8B8679', '#6B6A60', (.72, .72, .70), 32)
    b = bld(p, 'goat shed')
    with seat(K, p, b):
        w, d, h = b['size']; s = ('board', '#8F8571', .6); D_ = [(1.0, .02, 3.4, 1.9), (4.6, .02, 7.0, 1.9)]
        with K.face('front', w, d): skin(M, s); wall(M, w, 2.6, D_, 'board'); [reveal(M, o, .1) for o in D_]
        for q, a in (('back', w), ('left', d), ('right', d)):
            with K.face(q, w, d): skin(M, s); wall(M, a, 2.2 if q == 'back' else 2.2, [], 'board', 0)
        for sg in (-1, 1): M.poly([(sg * w / 2, 2.2, d / 2), (sg * w / 2, 2.2, -d / 2), (sg * w / 2, 2.6, d / 2)] if sg > 0 else [(sg * w / 2, 2.2, -d / 2), (sg * w / 2, 2.2, d / 2), (sg * w / 2, 2.6, d / 2)])
        i0, j0 = len(M.V), len(F.V); M.mat('soil', (.50, .43, .34)); M.quad((-w / 2, .01, d / 2), (w / 2, .01, d / 2), (w / 2, .01, -d / 2), (-w / 2, .01, -d / 2)); M.mat('wood_old', (.4, .38, .35)); M.quad((-w / 2 + .1, 0, -d / 2 + .1), (w / 2 - .1, 0, -d / 2 + .1), (w / 2 - .1, 2.2, -d / 2 + .1), (-w / 2 + .1, 2.2, -d / 2 + .1)); [M.quad(*(q if sg > 0 else q[::-1])) for sg in (-1, 1) for q in ([(sg * (w / 2 - .1), 0, -d / 2), (sg * (w / 2 - .1), 0, d / 2), (sg * (w / 2 - .1), 2.3, d / 2), (sg * (w / 2 - .1), 2.2, -d / 2)],)]; M.mat('zinc', (.7, .68, .65), decay=.6); sheet_slope(M, -w / 2 - .3, w / 2 + .3, 2.18, -d / 2 - .3, 2.72, d / 2 + .5, seg=4); M.mat('wood_old', (.4, .38, .35)); M.quad((-w / 2, 2.14, -d / 2), (w / 2, 2.14, -d / 2), (w / 2, 2.62, d / 2), (-w / 2, 2.62, d / 2)); [bale(F, -3 + i * 1.1, .02, -1.8, 3) for i in range(3)]
        dusk(M, i0, d, .1, .45); dusk(F, j0, d, .1, .45)
        for q in ((-w / 2, 0, -d / 2, w / 2, 2.2, -d / 2 + .1), (-w / 2, 0, -d / 2, -w / 2 + .1, 2.2, d / 2), (w / 2 - .1, 0, -d / 2, w / 2, 2.2, d / 2)): K.box(*q, 'wood')
    with K.at(0, f, 0):
        rail = lambda a_, c_: rail_fence(K, a_, c_)
        rail((66.5, -218.6), (97.0, -218.6)); rail((103.0, -218.6), (131.5, -218.6)); rail((131.5, -218.6), (131.5, -249)); rail((66.5, -249), (66.5, -218.6)); rail((118, -219.2), (118, -226.4)) if False else None
        for x in (97.0, 103.0): M.mat('wood_dark'); M.box(x - .12, -.3, -218.72, x + .12, 1.7, -218.48, .015); K.box(x - .12, 0, -218.72, x + .12, 1.7, -218.48, 'wood')
        with K.at(97.1, 0, -218.3, 80): M.mat('zinc', (.75, .75, .75), decay=.4); [M.tube([(0, y, 0), (2.9, y, 0)], .018, 6) for y in (.25, .45, .65, .88, 1.12)]; [M.tube([(q, .25, 0), (q, 1.12, 0)], .018, 6) for q in (0, 2.9)]; M.tube([(0, .25, 0), (2.9, 1.12, 0)], .014, 6); K.box(0, .2, -.03, 2.9, 1.15, .03, 'metal')
        with K.at(105.2, 0, -218.0): [M.mat('wood_old').box(q - .06, -.3, -.06, q + .06, 2.0, .06, .008) for q in (-1.2, 1.2)]; M.mat('siding', '#7B6A4E', decay=.4); M.box(-1.45, 1.2, .06, 1.45, 1.95, .10, .008); sign(K, 'topfarm', 0, 1.575, .104, w=2.8)
        silo(K, 100.5, -246.5); [bale(F, 74.0 + (i % 4) * 1.05, .02 + (i // 4 % 2) * .37, -227.4 - (i // 8) * .5, r.uniform(-4, 4)) for i in range(12)]; trough(K, 124.5, -227.8); trailer(K, 95.5, -232.5, 100); drum(F, 91.2, -229.6, '#6B7A3E'); drum(F, 109.2, -229.6, '#7A3E34'); tire_flat(F, 110.0, .09, -229.4); tire_flat(F, 110.05, .26, -229.4); [decal(K, 'mud', x, .013, z, s, rx=-90, ry=a, a=.8) for x, z, s, a in ((81, -227.5, 4, 0), (87, -226.5, 4, 180), (113, -227.5, 4, 20), (119, -226.8, 4, 180), (100, -222, 5, 90))]; BEDS.append((67, -248, 77.5, -230, 'rough', f)); BEDS.append((122.4, -248, 131, -231, 'rough', f))
def rail_fence(K, a, c, h=1.2):
    M = K.M; a, c = np.array(a, float), np.array(c, float); d = unit(c - a); L = np.linalg.norm(c - a); ry = math.degrees(math.atan2(-d[1], d[0])); n = max(1, round(L / 2.4)); r = K.r
    with K.at(a[0], 0, a[1], ry):
        for i in range(n + 1): x = L * i / n; M.mat('wood_old', (r.uniform(.8, 1),) * 3); M.box(x - .06, -.3, -.06, x + .06, h + r.uniform(0, .08), .06, .012)
        for i in range(n):
            for y in (.35, .75, 1.1): t = r.uniform(.8, 1.05); M.mat('wood_old', (t, t, t)); M.beam((L * i / n - .05, y + r.uniform(-.03, .03), .075), (L * (i + 1) / n + .05, y + r.uniform(-.03, .03), .075), .035, .10, .004)
        K.box(0, 0, -.06, L, h, .1, 'wood')
def silo(K, x, z):
    M = K.M; M.mat('zinc', (.80, .81, .80), decay=.16); pr = []; y = .1
    while y < 8.8: pr += [(2.0, y), (2.03, y + .14), (2.0, y + .28)]; y += .30
    M.lathe(pr, 26, x=x, z=z); M.lathe([(2.05, 8.9), (1.4, 9.5), (.5, 9.95), (.2, 10.0), (.2, 10.2), (.0001, 10.2)], 26, x=x, z=z); M.mat('concrete_old'); M.lathe([(2.3, -.3), (2.3, .12), (2.0, .12)], 26, x=x, z=z); K.box(x - 1.8, 0, z - 1.8, x + 1.8, 9, z + 1.8, 'metal'); ladder(K.F, (x, .3, z + 2.12), (x, 8.8, z + 2.12), .4, (.7, .7, .7))
def trough(K, x, z): M = K.M; M.mat('zinc', decay=.5); M.box(x - 1, .12, z - .3, x + 1, .5, z + .3, .03, 'xXyzZ'); M.quad((x + .97, .46, z - .27), (x - .97, .46, z - .27), (x - .97, .2, z - .27), (x + .97, .2, z - .27)); M.mat('plain', '#26302C'); M.quad((x - .97, .42, z + .27), (x + .97, .42, z + .27), (x + .97, .42, z - .27), (x - .97, .42, z - .27)); M.mat('steel', decay=.6); [M.box(x + q - .04, 0, z - .28, x + q + .04, .12, z + .28, .005) for q in (-.8, .8)]; K.box(x - 1, 0, z - .3, x + 1, .5, z + .3, 'metal')
def trailer(K, x, z, ry):
    M = K.M
    with K.at(x, 0, z, ry):
        M.mat('wood_old', (.9, .86, .8)); [M.box(-1.8, .72, -.9 + i * .2, 1.8, .76, -.9 + i * .2 + .19, .004) for i in range(9)]; [M.box(-1.8, .78 + k * .17, s * .9 - .015, 1.8, .92 + k * .17, s * .9 + .015, .004) for s in (-1, 1) for k in range(3)]; [M.box(-1.8, .78 + k * .17, -.9, -1.77, .92 + k * .17, .9, .004) for k in range(3)]; M.mat('steel', '#7A3E34', decay=.7); [M.box(-1.8, .60, s * .5 - .04, 1.9, .72, s * .5 + .04, .005) for s in (-1, 1)]; [M.beam((1.9, .66, s * .5), (3.1, .55, 0), .07, .09, .005) for s in (-1, 1)]; M.tube([(3.0, .55, 0), (3.0, 0, 0)], .03, 7)
        for s in (-1, 1):
            with M.at(-.3, .36, s * 1.05, rx=90): M.mat('rubber'); M.lathe([(.2, -.09), (.32, -.1), (.36, -.06), (.36, .06), (.32, .1), (.2, .09)], 18); M.mat('plain', '#C9A23A', decay=.6); M.lathe([(.2, .08), (.1, .03), (.0001, .05)], 12); M.lathe([(.0001, -.05), (.1, -.03), (.2, -.08)], 12)
        K.box(-1.8, .3, -.95, 1.9, 1.3, .95, 'wood')
def build(out):
    BEDS.clear()
    for n, f, s in (('lockups', lockups, 41), ('pitches', pitches, 42), ('farm', farm, 43)): K = Kit(s); f(K); K.emit(out, n, 60)
