"""Along the railway and at the edges: water tower, workshops, storage, ice works, cannery, half-built estate, the house on the headland."""
from shops import *

def tower(K):
    p = plot('I1'); b = p['buildings'][0]; M, F = K.M, K.F; h = b['size'][2]; x, z = b['center']; R = 4.1; y0, y1 = 17.2, 24.2; r = K.r; import signs
    with K.at(x, p['floor'], z):
        TI = '#B9C6C2'; pr = [(.0001, y0 - 1.5), (1.2, y0 - 1.35), (2.6, y0 - .8), (R - .5, y0 - .25), (R, y0 + .1)]; y = y0 + .1
        while y < y1: pr += [(R, y + 1.68), (R + .025, y + 1.70), (R + .025, y + 1.76), (R, y + 1.78)]; y += 1.78
        M.mat('sheet', TI, decay=.40); M.mat('render', TI, decay=0); M.mat('plain', TI, decay=.0); M.mat('zinc', (.72, .78, .77), decay=.0); M.mat('sheet', TI, decay=.52); M.lathe(pr, 40); y = pr[-1][1]; M.lathe([(R + .15, y), (R + .15, y + .06), (R * .6, y + 1.2), (.5, y + 1.95), (.5, y + 2.3), (.0001, y + 2.45)], 40)
        for sg, ry in ((1, 0), (-1, 180)):  # the name, bent round the tank; the sun has taken half of it
            u0, v0, u1, v1, asp = signs.rect('tower'); half = 1.35; n = 22; hh = 3.3; A = np.linspace(-half, half, n + 1); c = y0 + 3.9; V, N_, U, T = [], [], [], []
            for k, a in enumerate(A):
                for j in (0, 1): V.append(((R + .045) * math.sin(a), c + (j - .5) * hh, (R + .045) * math.cos(a))); N_.append((math.sin(a), 0, math.cos(a))); U.append((u0 + (u1 - u0) * k / n, v0 + (v1 - v0) * j))
            for k in range(n): T += [(2 * k, 2 * k + 2, 2 * k + 3), (2 * k, 2 * k + 3, 2 * k + 1)]
            with K.S.at(0, 0, 0, ry): K.S.mat('plain'); K.S.add(V, T, N_, U)
        L_ = [(sx * 3.55, sz * 3.55) for sx, sz in ((1, 1), (1, -1), (-1, -1), (-1, 1))]; top = [(sx * 2.75, sz * 2.75) for sx, sz in ((1, 1), (1, -1), (-1, -1), (-1, 1))]; lv = [.3, 6.0, 11.4, y0 - .2]; at = lambda i, y: tuple(np.array([L_[i % 4][0], y, L_[i % 4][1]]) + (np.array([top[i % 4][0], y, top[i % 4][1]]) - np.array([L_[i % 4][0], y, L_[i % 4][1]])) * (y - .3) / (y0 - .5))
        for i in range(4):
            M.mat('steel', '#7E8B88', decay=.62); M.beam(at(i, .2), at(i, y0 - .1), .34, .34, .02); M.mat('concrete_old'); M.box(L_[i][0] - .7, -.4, L_[i][1] - .7, L_[i][0] + .7, .32, L_[i][1] + .7, .03); K.box(L_[i][0] - .5, 0, L_[i][1] - .5, L_[i][0] + .5, 4, L_[i][1] + .5, 'metal'); M.mat('steel', '#7E8B88', decay=.62)
            for a, c in zip(lv, lv[1:]): F_ = M; F_.beam(at(i, c - .1), at(i + 1, c - .1), .20, .20, .01); F_.beam(at(i, a + .1), at(i + 1, c - .2), .05, .05, 0); F_.beam(at(i + 1, a + .1), at(i, c - .2), .05, .05, 0)
        M.mat('steel', '#7E8B88', decay=.6); M.cyl(.32, 0, y0 - 1.3, 14); A = np.linspace(0, math.tau, 33); [M.tube([(4.85 * math.cos(a), y0 + yy, 4.85 * math.sin(a)) for a in A], .025, 5, caps=False) for yy in (.6, 1.15)]; M.lathe([(R, y0 + .02), (4.95, y0 + .02), (4.95, y0 - .10), (R - .1, y0 - .10)], 32); [M.tube([(4.85 * math.cos(a), y0, 4.85 * math.sin(a)), (4.85 * math.cos(a), y0 + 1.15, 4.85 * math.sin(a))], .022, 5) for a in A[:-1:2]]
        ladder(M, (3.2, .4, 3.9), (3.0, y0 + .2, 4.6), .4, (.8, .8, .8)); [M.tube([(3.0 + .45 * math.sin(a) * 1, y, 4.35 + .55 * -math.cos(a)) for a in np.linspace(1.8, 4.5, 7)], .012, 4) for y in ()]; M.mat('plain', (1, .25, .16), lit=1.02); M.lathe([(.0001, y1 + 4.3), (.14, y1 + 4.2), (.16, y1 + 4.0), (.1, y1 + 3.85)], 10)
        with K.at(-6.5, 0, 5): chain_fence(K, 13, 1.9, 3.2, decay=.5, barb=True)
        with K.at(-6.5, 0, -8): chain_fence(K, 13, 1.9, 3.2, decay=.5, barb=True)
        with K.at(-6.5, 0, 5, 90): chain_fence(K, 13, 1.9, 3.2, decay=.5, barb=True)
        with K.at(6.5, 0, 5, 90): chain_fence(K, 13, 1.9, 3.2, decay=.5, barb=True)
        [decal(K, 'rust_a', a, .04, c, 2, rx=-90, a=.5) for a, c in ((0, 0), (2, 1))]; BEDS.append((x - 6.2, z - 7.7, x + 6.2, z + 4.7, 'waste', p['floor']))

def workshop(K, i, nm, seed, tint, trim, bays, small, back, sg_w, low=('block', (.9, .89, .85), .1), lit=.1, drop=(.0, 1.0)):
    """Steel shed on a block plinth. bays: (u0, u1, height) roller doors; small: u of the walk-in door."""
    p = plot(i); b = p['buildings'][0]; w, d, h = dims(b); M, F = K.M, K.F; r = K.r; H = h - 1.4; rise = 1.4
    with seat(K, p, b):
        M.mat('concrete', (.84, .83, .8)); M.box(-w / 2 - .1, -.3, -d / 2 - .1, w / 2 + .1, .02, d / 2 + 1.2, .012); bo = [(u0, .02, u1, hh) for u0, u1, hh in bays]; so = [(small, .02, small + 1.0, 2.15)]; wn = [(u, 1.2, u + 1.6, 2.2) for u in back]
        for q, a, ops in (('front', w, bo + so + wn), ('back', w, []), ('left', d, [(d * .3, 1.3, d * .3 + 2, 2.3), (d * .7, 1.3, d * .7 + 2, 2.3)]), ('right', d, [(d * .3, 1.3, d * .3 + 2, 2.3)])):
            with K.face(q, w, d):
                gb = rise if q in ('left', 'right') else 0; sp = 1.2; skin(M, low); wall(M, a, sp, [(o[0], o[1], o[2], sp) for o in ops if o[1] < sp - .05], 'flat', base=-.1); [reveal(M, (o[0], o[1], o[2], min(o[3], sp)), .12, bottom=False) for o in ops if o[1] < sp - .05]; sheets(M.mat('sheet', tint, decay=.40), a, H, [(o[0], max(o[1], sp), o[2], o[3]) for o in ops], gb, pitch=.17, amp=.03, rib=True, base=sp, z=.05, joint=9); M.mat('plain', trim, decay=.35); [M.box(*v, .006) for o in ops for v in ((o[0] - .10, max(o[1], .0), .0, o[0], o[3] + .10, .10), (o[2], max(o[1], .0), .0, o[2] + .10, o[3] + .10, .10), (o[0], o[3], .0, o[2], o[3] + .10, .10))]; M.box(-.04, sp - .04, .0, a + .04, sp + .04, .10, .006)
                if q == 'front':
                    for k, o in enumerate(bo):
                        dr_ = drop[k % len(drop)]; shutterbox(K, o, trim if k % 2 else '#8C9294', dr_)
                        if dr_ < .9: inside(K, o, 5.0, H, lit, k + seed)
                    door(K, so[0], 'half', trim, '#C9CCC8', depth=.12, lit=lit); [window(K, o, 'metal', '#C9CCC8', .1, fill='blind', lit=lit) for o in wn]; hang_sign(K, nm, a / 2, H - .62 if H < 4.4 else H - .68, sg_w, .14, 0, '#E9E4D6'); lamps_over(K, a / 2 - sg_w / 2, a / 2 + sg_w / 2, H - .12, 3, .2)
                else: [window(K, o, 'metal', '#C9CCC8', .1, fill='', lit=lit, munt=(3, 2)) for o in ops]
                decal(K, 'damp', a / 2, .5, .012, a * .95, 1.3, a=.35); decal(K, 'runs', a / 2, H - .8, .085, a * .95, 1.3, a=.45)
        gable_roof(K, w, d, H, rise, oe=.3, og=.2, kind='sheet', tint='#9AA3A3', sheet=dict(pitch=.17, amp=.03, seg=3, rib=True), trim=trim, decay=.45, soffit=False, pipes=((-1, 1), (1, 1), (1, -1)))
        for q in ((-w / 2, 0, -d / 2, w / 2, H, -d / 2 + .2), (-w / 2, 0, -d / 2, -w / 2 + .2, H, d / 2), (w / 2 - .2, 0, -d / 2, w / 2, H, d / 2)): K.box(*q)
        e = sorted([(-w / 2 + o[0], -w / 2 + o[2]) for k, o in enumerate(bo) if drop[k % len(drop)] < .6]); x = -w / 2
        for a_, c_ in e: K.box(x, 0, d / 2 - .2, a_, H, d / 2); K.box(a_, 0, d / 2 - 5.2, c_, H, d / 2 - 5.0); K.box(a_ - .5, 0, d / 2 - 5.2, a_ - .3, H, d / 2 - .2); K.box(c_ + .3, 0, d / 2 - 5.2, c_ + .5, H, d / 2 - .2); x = c_
        K.box(x, 0, d / 2 - .2, w / 2, H, d / 2); K.occlude(-w / 2 + .3, 0, -d / 2 + .2, w / 2 - .3, H, d / 2 - 5.6)
        for u in back[:1]: F.mat('zinc', decay=.4); F.cyl(.14, H, h + 1.4, 12, -w / 2 + 2.2, -1.5); F.lathe([(.26, h + 1.35), (.02, h + 1.6)], 12, x=-w / 2 + 2.2, z=-1.5)
        K.lamp(0, H - .5, d / 2 + 1.0, 'sign', .2)
    return p, w, d
def inside(K, o, dep, H, lit, seed):
    """A workshop bay behind an open door: floor, walls, bench, a car lift's posts, shelves, tube lights."""
    M, F = K.M, K.F; r = random.Random(seed); a, c = o[0] - .3, o[2] + .3; t = o[3] + .5; M.mat('concrete', (.6, .6, .58), lit=lit); M.quad((a, .025, -.1), (c, .025, -.1), (c, .025, -dep), (a, .025, -dep)); M.mat('block', (.55, .55, .52), lit=lit); M.quad((a, 0, -dep), (c, 0, -dep), (c, t, -dep), (a, t, -dep)); M.quad((a, 0, -.12), (a, 0, -dep), (a, t, -dep), (a, t, -.12)); M.quad((c, 0, -dep), (c, 0, -.12), (c, t, -.12), (c, t, -dep)); M.mat('sheet', '#7A8080', lit=lit); M.quad((a, t, -dep), (c, t, -dep), (c, t, -.12), (a, t, -.12)); M.quad((c, o[3] - .02, -.21), (a, o[3] - .02, -.21), (a, t, -.21), (c, t, -.21))
    F.mat('wood_old', lit=lit); F.box(a + .1, .85, -dep + .05, c - .1, .92, -dep + .7, .008); [F.box(q, .02, -dep + .1, q + .08, .85, -dep + .65, .005) for q in (a + .15, (a + c) / 2, c - .25)]; F.mat('plain', '#A5342B', lit=lit); F.box(c - 1.2, .02, -dep + .8, c - .4, 1.15, -dep + 1.3, .015); F.mat('steel', lit=lit); [F.box(c - 1.18, .2 + .18 * k, -dep + 1.3, c - .42, .24 + .18 * k, -dep + 1.32, .002) for k in range(5)]; [tire_flat(F, a + .5, .11 + k * .17, -dep + 1.6) for k in range(4)]; drum(F, a + .5, -dep + 2.6, '#3E5A66'); M.mat('plain', (1, .97, .88), lit=1 + lit); [M.box((a + c) / 2 - .7, t - .1, q, (a + c) / 2 + .7, t - .06, q + .1, .003) for q in (-1.4, -3.4)]; K.lamp((a + c) / 2, t - .4, -2.4, 'shop', lit); [F.mat('plain', r.choice(['#C9A23A', '#3E5F7A', '#D9D4C6', '#2F6B4A']), lit=lit).box(a + .3 + k * .4, .92, -dep + .2, a + .5 + k * .4, .92 + r.uniform(.15, .35), -dep + .4, .01) for k in range(6)]
def panel_(M, w, h, tint, seed):
    """A car door or wing hung up like washing."""
    M.mat('sheet', tint, decay=.18); us = np.linspace(-w / 2, w / 2, 6); vs = np.linspace(0, -h, 5); G_ = np.array([[(u + .05 * v, v, .05 * math.cos(v * 3) + .03 * (1 - (2 * u / w) ** 2)) for u in us] for v in vs]); M.grid(G_); M.grid(G_ - [0, 0, .015], flip=True)
def pruitt(K):
    p, w, d = workshop(K, 'I2', 'pruitt', 91, '#A9B4A6', '#8C3B32', ((1.0, 5.4, 3.6), (6.4, 10.8, 3.6)), 12.0, (14.0, 16.6), 6.6, lit=.12, drop=(.12, 1.0)); M, F = K.M, K.F; b = p['buildings'][0]
    with seat(K, p, b):
        z = d / 2 + 5.2; C_ = ['#C24A36', '#3E6F9A', '#E8E1CF', '#6E8A5A', '#D9A93A', '#8C8F92', '#C24A36', '#27324A']
        for x in (1.0, 5.2, 9.4): M.mat('steel', '#5C6B70', decay=.5); M.cyl(.045, -.2, 2.35, 9, x, z); K.box(x - .05, 0, z - .05, x + .05, 2.3, z + .05, 'metal')
        F.mat('rope'); P_ = [(1.0, 2.3, z), (9.4, 2.3, z)]; F.tube(sag(P_[0], (5.2, 2.3, z), .10, 7), .007, 4); F.tube(sag((5.2, 2.3, z), P_[1], .10, 7), .007, 4)
        for i in range(8):
            with K.at(1.6 + i * 1.02, 2.12, z, K.r.uniform(-14, 14)): panel_(M, (.85, .62, .9, .7)[i % 4], (.95, .6, .8, 1.0)[i % 4], C_[i], i); F.mat('steel'); F.tube([(0, 0, 0), (0, .12, 0)], .004, 4)
        [tire_flat(F, 8.8, .09 + k * .17, d / 2 + .9) for k in range(4)]; wheel_bin(F, 9.5, d / 2 + .8, 180); [pallet(F, -8.6, k * .15, d / 2 + 1.0, 4 * k) for k in range(3)]; drum(F, -9.5, d / 2 + .8, '#A5342B')
    with K.at(0, p['floor'], 0):
        for x in (-118, -90):
            with K.at(x, 0, -152, 90): chain_fence(K, 40, 1.8, 3.1, decay=.5)
        BEDS.append((-117.6, -168, -115, -153, 'waste', p['floor'])); BEDS.append((-117, -155, -91, -152.4, 'waste', p['floor'])); [decal(K, 'oil_a', -106, .012, -188, 1.8, rx=-90, a=.8), decal(K, 'tires', -110.8, .012, -189, 1.7, rx=-90, a=.5), decal(K, 'crack_a', -98, .012, -189, 5, rx=-90, a=.8)]
def brandt(K):
    p, w, d = workshop(K, 'I3', 'brandt', 92, '#5E7A8C', '#E0B23E', ((1.2, 5.4, 3.3), (12.4, 16.6, 3.3)), 6.4, (8.2, 10.2), 5.4, lit=.08, drop=(.05, .85)); M, F = K.M, K.F; b = p['buildings'][0]
    with seat(K, p, b):  # the engine that never stops, on its stand
        with K.at(-1.2, .0, d / 2 + 3.6, 20):
            M.mat('plain', '#E0B23E', decay=.3); [M.box(*q, .01) for q in ((-.6, .05, -.45, .6, .13, -.37), (-.6, .05, .37, .6, .13, .45), (-.6, .13, -.45, -.52, .75, -.37), (-.6, .13, .37, -.52, .75, .45), (.52, .13, -.45, .6, .75, -.37), (.52, .13, .37, .6, .75, .45), (-.6, .70, -.45, .6, .77, -.37), (-.6, .70, .37, .6, .77, .45))]; [M.cyl(.06, 0, .05, 10, x, z) for x in (-.5, .5) for z in (-.4, .4)]; M.mat('steel', '#6B6F70', decay=.35); M.box(-.36, .62, -.2, .36, 1.05, .2, .03); M.mat('zinc', (.8, .8, .8)); M.box(-.35, 1.05, -.16, .35, 1.20, .16, .025); M.mat('plain', '#A5342B'); M.box(-.32, 1.20, -.1, .32, 1.28, .1, .03); M.mat('steel', '#4A3A30', decay=.8); M.tube([(-.3, 1.1, .2), (-.3, 1.1, .32), (.3, 1.05, .34), (.55, .9, .34), (.7, 1.6, .34), (.7, 2.3, .34)], .03, 8, bend=.08); F.mat('rubber'); [F.tube([(.42, y, -.1), (.46, y + .12, .1)], .05, 8) for y in (.75, 1.0)]; K.box(-.7, 0, -.5, .75, 1.3, .5, 'metal'); drum(F, -1.3, .1, '#A5342B')
        engine_block(F, 5.2, .15, d / 2 + 1.3, 0); pallet(F, 5.2, 0, d / 2 + 1.3); engine_block(F, 7.0, .15, d / 2 + 1.4, 90); pallet(F, 7.0, 0, d / 2 + 1.4, 5); crate(F, 8.2, 0, d / 2 + .7, 5); crate(F, 8.2, .3, d / 2 + .7, -5)
    with K.at(0, p['floor'], 0):
        with K.at(-58, 0, -152, 90): chain_fence(K, 40, 1.8, 3.1, decay=.5)
        BEDS.append((-85.6, -166, -58.4, -152.4, 'waste', p['floor'])); [decal(K, 'oil_b', -71, .012, -188.6, 2.0, rx=-90, a=.9), decal(K, 'oil_a', -76, .012, -189, 1.8, rx=-90, a=.8), decal(K, 'mud', -64, .012, -190, 5, rx=-90, a=.4)]
def reyes(K):
    p = plot('I5'); b = p['buildings'][0]; w, d, h = dims(b); M, F = K.M, K.F; H = h - .2; OR = '#C9662E'; s = ('paint', '#DDD8CA', .25)
    with seat(K, p, b):
        M.mat('concrete', (.84, .83, .8)); M.box(-w / 2 - .06, -.3, -d / 2 - .06, w / 2 + .06, .02, d / 2 + .06, .01); fr = [(1.2 + i * 4.6, .9, 4.6 + i * 4.6, 3.9) for i in range(3)] + [(16.2, .02, 17.3, 2.2), (18.2, 1.0, 22.4, 2.4)]
        for q, a, ops in (('front', w, fr), ('back', w, []), ('left', d, []), ('right', d, [(3, 1.2, 5, 2.4), (8, 1.2, 10, 2.4)])):
            with K.face(q, w, d):
                dress(K, s, ops, a, H, base=-.1); M.mat('plain', OR, decay=.25); M.box(-.02, H - 1.25, .0, a + .02, H - .15, .03, .006); decal(K, 'damp', a / 2, .5, .012, a * .95, 1.5, a=.35); decal(K, 'runs', a / 2, H - 1.6, .02, a * .9, 1.2, a=.4)
                if q == 'front': 
                    for k, o in enumerate(fr[:3]): shutterbox(K, o, '#B9BCB8', (1.0, .1, .7)[k]); (inside(K, o, 5, H, .15, 7 + k) if k else None); M.mat('concrete', (.9, .9, .87)); M.mat('rubber'); [M.box(u, .55, .0, u + .22, .9, .14, .02) for u in (o[0] + .1, o[2] - .32)]; M.mat('plain', '#D9A93A', decay=.3); M.box(o[0], .80, .0, o[2], .9, .05, .004)
                    door(K, fr[3], 'half', OR, '#D9D4C6', lit=.2); shop_window(K, fr[4], '#D9D4C6', 3, stall=False, lit=.2, dep=2.4); sign(K, 'reyes', 8, H - .7, .034, h=.85); lamps_over(K, 4, 12, H - .1, 3, .2)
                else: [window(K, o, 'metal', '#D9D4C6', fill='blind', lit=.2) for o in ops]
        flat_roof(K, w, d, h, .3, seed=9); K.box(-w / 2, 0, -d / 2, w / 2, h, d / 2); K.occlude(-w / 2 + .3, 0, -d / 2 + .3, w / 2 - .3, h - .4, d / 2 - 5.6)
        for x in (-6.3, -1.7, 2.9): van(K, x - .0, d / 2 + 6.5, 90, OR) if x > 0 else None
        van(K, -9.4, d / 2 + 5.4, 84, OR); [pallet(F, 9.5, k * .15, d / 2 + 1.2, 3 * k) for k in range(5)]; boxes(K, 5, 6.2, d / 2 + .3, 8.4, d / 2 + 1.1)
    with K.at(0, p['floor'], 0):
        with K.at(-20, 0, -152, 90): chain_fence(K, 40, 1.8, 3.1, decay=.5)
        BEDS.append((-53.6, -165, -20.4, -152.4, 'waste', p['floor'])); [decal(K, 'tires', x, .012, -186, 1.7, rx=-90, a=.5) for x in (-46, -41, -36)]
def van(K, x, z, ry, tint):
    """Delivery van of 1988, parked."""
    M, G = K.M, K.G
    with K.at(x, 0, z, ry):
        W = .92; P_ = [(-2.35, .42), (-2.38, 1.0), (-2.36, 2.18), (-2.2, 2.28), (1.0, 2.28), (1.2, 2.22), (1.72, 1.32), (2.3, 1.12), (2.42, .95), (2.44, .42)]; M.mat('plain', '#EDE8DC', decay=.1)
        for a, b in zip(P_, P_[1:]): M.quad((a[0], a[1], W), (b[0], b[1], W), (b[0], b[1], -W), (a[0], a[1], -W))
        bot = [(1.98, .42), (1.9, .68), (1.56, .80), (1.22, .68), (1.14, .42), (-1.2, .42), (-1.28, .68), (-1.62, .80), (-1.96, .68), (-2.04, .42)]; pts = P_ + bot
        for sg in (-1, 1): M.mat('plain', '#EDE8DC', decay=.1); q = [(u, v, sg * W) for u, v in pts]; M.poly(q if sg < 0 else q[::-1]); M.mat('plain', tint, decay=.1); M.box(-2.3, 1.05, sg * W - .006, 1.1, 1.42, sg * W + .006, .001); G.mat('plain', '#1A2226'); g = [(.72, 1.42, sg * (W + .004)), (1.56, 1.42, sg * (W + .004)), (1.18, 2.1, sg * (W + .004)), (.72, 2.1, sg * (W + .004))]; G.quad(*(g if sg > 0 else g[::-1])); M.mat('plain', '#12181B'); g = [(u, v, w_ - sg * .002) for u, v, w_ in g]; M.quad(*(g if sg > 0 else g[::-1])); sign(K, 'reyes', -1.0, 1.75, sg * (W + .006), h=.36, ry=0 if sg > 0 else 180)
        M.mat('plain', '#12181B'); M.quad((1.215, 2.18, W - .08), (1.225, 2.18, -W + .08), (1.72, 1.35, -W + .06), (1.71, 1.35, W - .06)) if False else M.quad((1.735, 1.33, W - .06), (1.735, 1.33, -W + .06), (1.225, 2.2, -W + .08), (1.225, 2.2, W - .08)); M.mat('plain', '#2C3134'); M.box(2.36, .42, -W, 2.52, .66, W, .03); M.box(-2.5, .42, -W, -2.36, .62, W, .03); M.box(2.40, .75, -.5, 2.45, .95, .5, .01); M.mat('plain', '#EFEBDC'); [M.box(2.38, .76, s_ * .7 - .14, 2.46, .96, s_ * .7 + .14, .02) for s_ in (-1, 1)]; M.mat('plain', '#9A2A22'); [M.box(-2.4, .85, s_ * .82 - .06, -2.36, 1.2, s_ * .82 + .06, .01) for s_ in (-1, 1)]; M.mat('plain', '#0E1011'); M.quad((-2.3, .44, -W + .03), (2.4, .44, -W + .03), (2.4, .44, W - .03), (-2.3, .44, W - .03))
        for x_ in (-1.62, 1.56):
            for s_ in (-1, 1):
                with M.at(x_, .32, s_ * (W - .12), rx=90): M.mat('rubber'); M.lathe([(.18, -.1), (.30, -.1), (.32, -.06), (.32, .06), (.30, .1), (.18, .1)], 18); M.mat('plain', '#B9BCBA', decay=.2); M.lathe([(.18, .07), (.08, .03), (.0001, .05)], 14); M.lathe([(.0001, -.05), (.08, -.03), (.18, -.07)], 14)
        K.box(-2.4, .3, -W, 2.45, 2.25, W, 'metal')
def storage(K):
    p = plot('I7'); f = p['floor']; M, F = K.M, K.F; r = K.r; n = 8; TINT = '#3E6A78'; row = 0
    for b in p['buildings']:
        w, d, h = dims(b); P_ = w / n
        with seat(K, p, b):
            M.mat('concrete', (.86, .85, .82)); M.box(-w / 2 - .1, -.3, -d / 2 - .1, w / 2 + .1, .02, d / 2 + .5, .01); ops = [(P_ * i + 1.2, .02, P_ * (i + 1) - 1.2, 2.3) for i in range(n)]
            with K.face('front', w, d):
                M.mat('block', (.95, .94, .90), decay=.1); wall(M, w, h, ops, 'flat', base=-.05); [reveal(M, o, .12, bottom=False) for o in ops]
                for i, o in enumerate(ops):
                    k = row * 8 + i + 1; shutterbox(K, o, TINT, .25 if k == 6 else 1.0, -.10); 
                    if k == 6: room(K, o, 3.2, z=-.25, lit=.12, floor=0, ceil=.1, side=.1, dark=.5, tint='#A7A99E'); boxes(K, 5, o[0] + .1, -1.6, o[2] - .2, -.6, .03)
                    if k <= 8: sign(K, f'unit{k}', o[2] + .42, 1.75, .008, h=.42)
                    decal(K, 'runs_b' if i % 2 else 'runs', (o[0] + o[2]) / 2, 2.35, .012, 5.8, .8, a=.45)
                M.mat('plain', TINT, decay=.3); M.box(-.1, h - .28, .0, w + .1, h + .02, .10, .01)
            for q, a in (('back', w), ('left', d), ('right', d)):
                with K.face(q, w, d): M.mat('block', (.9, .89, .85)); wall(M, a, h, [], 'flat', base=-.05); decal(K, 'damp', a / 2, .5, .012, min(a * .95, 12), 1.3, a=.35); decal(K, 'moss', a * .3, .35, .013, 4, .9, a=.6)
            M.mat('sheet', '#6F7778', decay=.48); sheet_slope(M, -w / 2 - .15, w / 2 + .15, h + .02, -d / 2 - .2, h + .22, d / 2 + .25, pitch=.17, amp=.03, seg=3, rib=True); K.box(-w / 2, 0, -d / 2, w / 2, h, d / 2); K.occlude(-w / 2 + .2, 0, -d / 2 + .2, w / 2 - .2, h - .1, d / 2 - .3); [porch_light(K, x, 2.45, d / 2 + .02, order=.25) for x in (-15, 3, 21)]
        row += 1
    with K.at(0, f, 0):
        for a_, L_, ry in (((54, -193.6), 24, 0), ((86.5, -193.6), 23.5, 0), ((54, -150.3), 56, 0), ((54, -150.3), 43.3, 90), ((110, -150.3), 43.3, 90)):
            with K.at(a_[0], 0, a_[1], ry): chain_fence(K, L_, 2.0, 3.1, decay=.4, barb=True)
        with K.at(74.4, 0, -193.2, 180): [M.mat('steel', '#7F8686', decay=.4).box(q - .06, -.3, -.06, q + .06, 3.9, .06, .008) for q in (-2.3, 2.3)]; M.mat('plain', '#E9E4D6', decay=.2); M.box(-2.75, 2.7, .06, 2.75, 3.85, .12, .01); sign(K, 'storage', 0, 3.27, .124, w=5.2)
        [decal(K, n_, x, .012, z, s_, rx=-90, ry=a, a=q) for n_, x, z, s_, a, q in (('crack_a', 66, -178, 6, 0, .8), ('crack_b', 96, -166, 6, 90, .8), ('oil_a', 88, -178, 1.5, 0, .7), ('tires', 82, -190.5, 1.7, 0, .5), ('oil_c', 72, -166, 1.5, 0, .7))]; BEDS.append((54.4, -156.8, 109.6, -150.8, 'waste', f)); street_lamp(K, 79.0, -191.5, 180, 7.5, 1.6, 0, order=.3)
def cottage(K):
    p = plot('I4'); b = p['buildings'][0]; w, d, h = dims(b); M, F = K.M, K.F; s = ('render', '#E6E2D4', .25); T_ = '#4E6E8C'; H = 2.7
    with seat(K, p, b):
        M.mat('stone'); M.box(-w / 2 - .06, -.4, -d / 2 - .06, w / 2 + .06, .2, d / 2 + .06, .02); fr = [(w / 2 - .5, .2, w / 2 + .5, 2.25), (.9, .95, 2.0, 2.15), (w - 2.0, .95, w - .9, 2.15)]
        for q, a, ops in (('front', w, fr), ('back', w, [(2.6, .95, 3.7, 2.1)]), ('left', d, [(3.4, 3.1, 4.3, 4.1)]), ('right', d, [(1.4, .95, 2.5, 2.1), (3.4, 3.1, 4.3, 4.1)])):
            with K.face(q, w, d): dress(K, s, ops, a, H, h - H if q in ('left', 'right') else 0, base=.15); [door(K, o, 'plank', T_, '#EDE9DE', lit=.4) if o[3] - o[1] > 2 else win(K, o, s, '#EDE9DE', 'casement', 'net', .3, box=None) for o in ops]; decal(K, 'damp', a / 2, .7, .012, a * .9, 1.4, a=.4)
        gable_roof(K, w, d, H, h - H, oe=.3, og=.15, kind='slate', tint=(.85, .88, .92), lap=.26, trim='#EDE9DE', pipes=((1, 1),)); chimney(K, w / 2 - .5, 0, H, h + .9, pots=1); K.box(-w / 2, 0, -d / 2, w / 2, H, d / 2); K.occlude(-w / 2 + .3, 0, -d / 2 + .3, w / 2 - .3, H, d / 2 - .3)
        for sg in (-1, 1): BEDS_ = None
        porch_light(K, .8, 2.1, d / 2 + .02, order=.35)
        with K.at(-2.0, 0, d / 2 + .8): bench(M, T_)
        line_post(K, (-3.4, -d / 2 - 2), (3.2, -d / 2 - 2.4), (('sheet', '#EDE9DE'), ('shirt', '#4E6E8C')) if False else ())
    with K.at(-65.4, p['floor'], -149.6, 180): picket(M, 16.8, .95, '#EDE9DE')
    BEDS.append((-79.4, -145.4, -78.3, -142, 'garden', p['floor'])); BEDS.append((-79.4, -139.6, -78.3, -137, 'garden', p['floor'])); BEDS.append((-70, -149, -65.5, -134, 'rough', p['floor']))
def bigshell(K, i, sgn, sign_face, tint, roof, seed, H, wins, lit_door=None, ch=None, doors_=(), saw=False, painted=0):
    """An old factory: brick piers, tall windows with holes in them, a painted name."""
    p = plot(i); b = p['buildings'][0]; w, d, h = dims(b); M, F = K.M, K.F; r = K.r; s = ('brick', tint, 0); name_ = painted  # width of a name painted on the front: no upper windows and low piers there
    with seat(K, p, b):
        M.mat('concrete', (.75, .74, .7)); M.box(-w / 2 - .1, -.4, -d / 2 - .1, w / 2 + .1, .3, d / 2 + .1, .015)
        for q, a in (('front', w), ('back', w), ('left', d), ('right', d)):
            nb = max(3, round(a / 4.0)); P_ = a / nb; ops = []; dr = [o for o in doors_ if q == 'front']
            if q in wins:
                for k in range(nb):
                    u = P_ * (k + .5)
                    if any(o[0] - 1.3 < u < o[2] + 1.3 for o in dr): continue
                    ops.append((u - 1.1, 1.8, u + 1.1, 4.4)); (ops.append((u - 1.1, 5.6, u + 1.1, H - 1.1)) if H > 7.5 and not (q == 'front' and name_ and abs(u - a / 2) < name_ / 2 + 1.1) else None)
            with K.face(q, w, d):
                rs = h - H if q in ('left', 'right') and not saw else 0; dress(K, s, ops + dr, a, H, rs, base=.2); M.mat('brick', np.array(tint) * .92); [M.box(P_ * k - .28 if 0 < k < nb else (0 if k == 0 else a - .5), .3, .0, P_ * k + .28 if 0 < k < nb else (.5 if k == 0 else a), 4.75 if q == 'front' and abs(P_ * k - a / 2) < painted / 2 + .3 else H - .4, .14, .01, 'xXYZ') for k in range(nb + 1) if not any(o[0] < P_ * k < o[2] for o in dr)]; M.mat('concrete', (.85, .84, .8)); M.box(-.05, H - .45, .0, a + .05, H - .25, .18, .015)
                for o in ops:
                    M.mat('concrete', (.82, .81, .77)); M.box(o[0] - .1, o[1] - .16, .0, o[2] + .1, o[1], .10, .012); M.box(o[0] - .1, o[3], .0, o[2] + .1, o[3] + .22, .03, .01); M.mat('plain', '#0F1211'); M.quad((o[0], o[1], -.5), (o[2], o[1], -.5), (o[2], o[3], -.5), (o[0], o[3], -.5)); M.mat('plain', '#1B1F1D'); [M.quad(*v) for v in (((o[0], o[1], -.1), (o[0], o[1], -.5), (o[0], o[3], -.5), (o[0], o[3], -.1)), ((o[2], o[1], -.5), (o[2], o[1], -.1), (o[2], o[3], -.1), (o[2], o[3], -.5)), ((o[0], o[3], -.5), (o[2], o[3], -.5), (o[2], o[3], -.1), (o[0], o[3], -.1)), ((o[0], o[1], -.1), (o[2], o[1], -.1), (o[2], o[1], -.5), (o[0], o[1], -.5)))]
                    nx, ny = 4, max(3, round((o[3] - o[1]) / .55)); M.mat('steel', '#6E7A72', decay=.75); [M.box(o[0] + (o[2] - o[0]) * k / nx - .018, o[1], -.12, o[0] + (o[2] - o[0]) * k / nx + .018, o[3], -.09, 0, 'xXzZ') for k in range(nx + 1)]; [M.box(o[0], o[1] + (o[3] - o[1]) * k / ny - .018, -.12, o[2], o[1] + (o[3] - o[1]) * k / ny + .018, -.09, 0, 'yYzZ') for k in range(ny + 1)]
                    for u_ in range(nx):
                        for v_ in range(ny):
                            t_ = r.random(); a0, a1, b0, b1 = o[0] + (o[2] - o[0]) * u_ / nx, o[0] + (o[2] - o[0]) * (u_ + 1) / nx, o[1] + (o[3] - o[1]) * v_ / ny, o[1] + (o[3] - o[1]) * (v_ + 1) / ny
                            if t_ < .58: K.G.mat('plain', '#6E7C78'); K.G.quad((a0, b0, -.105), (a1, b0, -.105), (a1, b1, -.105), (a0, b1, -.105))
                            elif t_ < .68: M.mat('wood_old', (.8, .78, .74)); M.quad((a0, b0, -.10), (a1, b0, -.10), (a1, b1, -.10), (a0, b1, -.10))
                            elif t_ < .76: K.G.mat('plain', '#6E7C78'); K.G.poly([(a0, b0, -.105), (a1, b0, -.105), (a0 + (a1 - a0) * r.uniform(.2, .8), b0 + (b1 - b0) * r.uniform(.4, .9), -.105)])
                    decal(K, 'runs_b', (o[0] + o[2]) / 2, o[1] - .8, .02, 2.4, 1.4, a=.6)
                for k, o in enumerate(dr):
                    if k == lit_door: door(K, o, 'half', '#6B3A34', '#C9C2B0', lit=.05); porch_light(K, o[2] + .3, 2.5, .04, order=.05)
                    else: shutterbox(K, o, '#6E6A60', 1.0)
                if q == sign_face: n_, sw, sy = sgn; sign(K, n_, a / 2, sy, .155 if n_ != 'icewall' else .155, w=min(sw, a - 1))
                for k in range(3): decal(K, 'runs', a * (k + .5) / 3, H - 1.4, .16, a / 3, 1.8, a=.45); decal(K, 'damp', a * (k + .5) / 3, 1.0, .02, a / 3, 2.2, a=.45)
        if saw:
            n = max(3, round(w / 7)); 
            for k in range(n):
                x0, x1 = -w / 2 + w * k / n, -w / 2 + w * (k + 1) / n; M.mat('sheet', '#7F8482', decay=.6); M.quad((x0, H - .1, d / 2), (x1, h - .2, d / 2), (x1, h - .2, -d / 2), (x0, H - .1, -d / 2)); M.mat('plain', '#1D2422'); M.quad((x1, H - .1, d / 2 - .1), (x1, H - .1, -d / 2 + .1), (x1, h - .2, -d / 2 + .1), (x1, h - .2, d / 2 - .1)); M.mat('brick', tint); [M.poly([(x0, H - .1, sg * (d / 2)), (x1, H - .1, sg * (d / 2)), (x1, h - .2, sg * (d / 2))][::sg]) for sg in (-1, 1)]; M.mat('steel', '#6E7A72', decay=.7); [M.box(x1 - .02, H, z, x1 + .03, h - .2, z + .05, 0, 'xXzZ') for z in np.arange(-d / 2 + .5, d / 2 - .3, 1.4)]
        elif h - H > .6: gable_roof(K, w, d, H, h - H, oe=.3, og=.1, kind='sheet', tint=roof, sheet=dict(pitch=.15, amp=.03, seg=3), trim='#5A5F5C', decay=.65, soffit=False, pipes=((-1, 1), (1, 1)))
        else: flat_roof(K, w, d, h, .4, seed=seed)
        if ch: M.mat('brick', np.array(tint) * .95); M.lathe([(1.1, 0), (1.0, h), (.72, h + ch), (.86, h + ch + .1), (.86, h + ch + .6), (.6, h + ch + .6)], 20, x=w / 2 - 4, z=-d / 2 - 1.6)
        K.box(-w / 2, 0, -d / 2, w / 2, H, d / 2); K.occlude(-w / 2 + .3, 0, -d / 2 + .3, w / 2 - .3, H - .2, d / 2 - .6)
    return p
def cannery(K):
    p = bigshell(K, 'F3', ('canneryw', 16.0, 8.5 if False else 5.0), 'none', (.98, .86, .78), '#7F8482', 95, 8.2, ('front', 'left', 'right', 'back'), 1, 9.0, ((15.0, .3, 19.0, 4.0), (24.4, .3, 25.5, 2.4)), saw=True, painted=15.6); b = p['buildings'][0]; w, d, h = dims(b)
    with seat(K, p, b):
        with K.face('front', w, d): sign(K, 'canneryw', w / 2, 6.35, .03, w=15.4)
        with K.face('left', w, d): pass
    with K.at(0, p['floor'], 0):
        with K.at(-200, 0, 39.3): chain_fence(K, 18, 1.8, 3.1, decay=.7)
        with K.at(-174, 0, 39.3): chain_fence(K, 18, 1.8, 3.1, decay=.7)
        BEDS.append((-199, 41, -186, 47, 'waste', p['floor'])); BEDS.append((-172, 41, -157, 47, 'waste', p['floor'])); van(K, -183, 45.5, 10, '#6E7C80'); boxes(K, 5, -170.5, 46.0, -168.5, 47.2); drum(K.F, -190, 46.8, '#7A3E34'); drum(K.F, -189.3, 46.6, '#7A3E34')
def iceworks(K):
    p = bigshell(K, 'I8', ('icewall', 14.0, 7.0), 'front', (1.02, .92, .86), '#7F8482', 96, 11.4, ('left', 'right'), None, None, ((3.0, .3, 7.0, 3.8),))
    with K.at(0, p['floor'], 0):
        with K.at(116, 0, -193.6): chain_fence(K, 44, 1.8, 3.1, decay=.7)
        BEDS.append((116.5, -193, 159.5, -187.6, 'waste', p['floor']))
def frames(K):
    """House frames of new timber: studs, joists, rafters, one with sheeting on."""
    p = plot('K1'); M, F = K.M, K.F; f = p['floor']; r = K.r
    for k, b in enumerate(p['buildings']):
        w, d, h = dims(b); x, z = b['center']; g = f; H = 5.0; NW = lambda: M.mat('wood_new', (r.uniform(.9, 1.1), r.uniform(.86, 1.0), r.uniform(.74, .9)))
        with K.at(x, g, z):
            M.mat('concrete', (.95, .94, .9)); M.box(-w / 2 - .1, -.8, -d / 2 - .1, w / 2 + .1, .15, d / 2 + .1, .01); K.box(-w / 2, -.5, -d / 2, w / 2, .15, d / 2); lev = (.15, 2.65) if k % 3 else (.15,)
            for y in lev:
                for x0, z0, x1, z1 in ((-w / 2, -d / 2, w / 2, -d / 2), (-w / 2, d / 2, w / 2, d / 2), (-w / 2, -d / 2, -w / 2, d / 2), (w / 2, -d / 2, w / 2, d / 2), (0, -d / 2, 0, d / 2)):
                    L_ = math.hypot(x1 - x0, z1 - z0); n = round(L_ / .6); NW(); M.beam((x0, y + .02, z0), (x1, y + .02, z1), .1, .05, 0); M.beam((x0, y + 2.45, z0), (x1, y + 2.45, z1), .1, .1, 0)
                    for i in range(n + 1): t = i / n; NW(); M.box(x0 + (x1 - x0) * t - .036, y + .04, z0 + (z1 - z0) * t - .036, x0 + (x1 - x0) * t + .036, y + 2.4, z0 + (z1 - z0) * t + .036, 0, 'xXzZ')  # under .07 it would vanish at 75 m and leave the roof in the air
                [(NW(), M.beam((-w / 2, y + 2.58, q), (w / 2, y + 2.58, q), .05, .16, 0)) for q in np.arange(-d / 2, d / 2 + .1, .6)]
            if len(lev) > 1:
                for q in np.arange(-w / 2, w / 2 + .1, .9): NW(); [M.beam((q, 5.25, sg * (d / 2 + .3)), (q, h + .2, 0), .05, .14, 0) for sg in (-1, 1)]
            if k == 1: M.mat('wood_new', (.75, .66, .52)); M.quad((-w / 2 - .06, .15, d / 2 + .06), (w / 2 + .06, .15, d / 2 + .06), (w / 2 + .06, 5.2, d / 2 + .06), (-w / 2 - .06, 5.2, d / 2 + .06)); M.quad((-w / 2 - .06, .15, -d / 2), (-w / 2 - .06, .15, d / 2), (-w / 2 - .06, 5.2, d / 2), (-w / 2 - .06, 5.2, -d / 2))
            for i in range(4): F.mat('wood_new', (1, .92, .8)); F.box(w / 2 + 1.0, .0 + i * .1, -2, w / 2 + 1.9, .09 + i * .1, 2, .004)
            bricks(F, -w / 2 - 2.0, 1.5, 30, r)
    with K.at(0, f, 0):
        with K.at(178.4, 0, 3.6, 90): board_fence(M, 24, 1.8, (.95, .9, .8), 'wood_new')
        BEDS.append((180, -82, 222, -78, 'rough', f)); BEDS.append((196, -60, 204, -20, 'waste', f))
def headland(K):
    p = plot('K2'); b = p['buildings'][0]; w, d, h = dims(b); M, F, G = K.M, K.F, K.G; f = p['floor']
    with seat(K, p, b):  # glass toward the town
        M.mat('stone', (.92, .9, .86)); M.box(-w / 2 - 2.0, -3.0, -d / 2 - 1, w / 2 + 2.0, .0, d / 2 + 3.0, .04); K.box(-w / 2 - 2, -3, -d / 2 - 1, w / 2 + 2, 0, d / 2 + 3); W_ = '#E4DED0'; M.mat('render', W_, decay=.2)
        for y in (3.0, 6.2): M.box(-w / 2 - .8, y, -d / 2 - .4, w / 2 + .8, y + .34, d / 2 + 1.4, .015)
        M.box(-w / 2, 0, -d / 2, w / 2, 6.2, -d / 2 + .3, .01, 'xXzZ'); M.box(w / 2 - .3, 0, -d / 2, w / 2, 6.2, d / 2, .01, 'xXzZ'); M.mat('stone', (.95, .93, .9)); M.box(-w / 2, 0, -d / 2, -w / 2 + 3.2, 6.2, d / 2, .02, 'xXzZ'); M.box(-w / 2 + 1, 6.4, -2, -w / 2 + 2.2, 8.0, -.8, .02)
        M.mat('wood_new', (.5, .36, .26), lit=.05); [M.quad((-w / 2 + 3.2, y, -2), (w / 2 - .3, y, -2), (w / 2 - .3, y + 2.9, -2), (-w / 2 + 3.2, y + 2.9, -2)) for y in (.05, 3.35)]; M.mat('floorboard', (.7, .6, .5), lit=.05); [M.quad((-w / 2 + 3.2, y, d / 2), (w / 2 - .3, y, d / 2), (w / 2 - .3, y, -2), (-w / 2 + 3.2, y, -2)) for y in (.03, 3.36)]
        for y in (.05, 3.35): G.mat('plain'); n = 7; X_ = np.linspace(-w / 2 + 3.2, w / 2 - .3, n + 1); [G.quad((a, y, d / 2 - .1), (c, y, d / 2 - .1), (c, y + 2.9, d / 2 - .1), (a, y + 2.9, d / 2 - .1)) for a, c in zip(X_, X_[1:])]; M.mat('plain', '#2C3134'); [M.box(q - .03, y, d / 2 - .15, q + .03, y + 2.9, d / 2 - .05, .004) for q in X_]
        with M.at(2.2, .30, 1.4, 25): wreck(M, 0, .02, 0, 0, '#9A2A2A', 1, 3)
        M.mat('plain', (1, .82, .55), lit=1.05); M.lathe([(.0001, 5.0), (.28, 5.02), (.18, 5.4)], 14, x=0, z=1); M.mat('fabric', '#8C8578', lit=.05); M.box(-2, 3.4, -.6, .6, 4.1, .4, .08); K.lamp(2, 5.6, 1.5, 'canopy', .05); K.lamp(2, 2.6, 1.5, 'canopy', .05)
        M.mat('steel', '#2C3134'); [M.tube([(-w / 2 - 1.9, y, d / 2 + 2.9), (w / 2 + 1.9, y, d / 2 + 2.9)], .02, 6) for y in (.5, 1.0)]; [M.tube([(x, 0, d / 2 + 2.9), (x, 1.0, d / 2 + 2.9)], .02, 6) for x in np.linspace(-w / 2 - 1.9, w / 2 + 1.9, 9)]; K.box(-w / 2, 0, -d / 2, w / 2, 6.4, d / 2); K.box(-w / 2 - 2, 0, d / 2 + 2.85, w / 2 + 2, 1, d / 2 + 2.95, 'metal')
def build(out):
    BEDS.clear()
    def do(n, fn, s, fine=60): K = Kit(s); fn(K); K.emit(out, n, fine)
    do('tower', tower, 90, 200); do('pruitt', pruitt, 91); do('brandt', brandt, 92); do('reyes', reyes, 93); do('storage', storage, 94); do('cannery', cannery, 95); do('iceworks', iceworks, 96); do('cottage', cottage, 97); do('frames', frames, 98, 120); do('headland', headland, 99, 120)
