"""Where sellers live: Caulkers Row, the lock-ups, the trader pitches and Top Farm. Each place differs by who lives there."""
from plan import *
from kit import *

def plot(i): return next(p for p in P['plots'] if p['id'] == i)
def bld(p, name): return next(b for b in p['buildings'] if b['name'] == name)
def seat(K, p, b): return K.at(b['center'][0], p['floor'], b['center'][1], b['rotation'] + 180)

SKIN = {}
def skin(M, s, decay=None, part='main'):
    k, tint, d = s; M.mat({'siding': 'siding', 'board': 'siding', 'brick': 'brick', 'paint': 'brick_paint', 'render': 'render', 'shingle': 'shingle', 'block': 'block'}[k], tint, decay=d if decay is None else decay); return 'siding' if k == 'siding' else 'board' if k == 'board' else 'flat'
def dress(K, s, ops, W, H, rise=0, trim=IVORY, base=0.0, sea=0.0, peak=.5, corner=True, upper=None, split=None):
    """A wall in its skin with corner boards. upper: another skin above the height `split`."""
    M = K.M; k = skin(M, s, min(1, s[2] + sea)); 
    if upper is None: wall(M, W, H, ops, k, rise, peak, base=base)
    else:
        wall(M, W, split, [o for o in ops if o[1] < split], k, base=base); k2 = skin(M, upper, min(1, upper[2] + sea)); wall(M, W, H, [o for o in ops if o[3] > split], k2, rise, peak, base=split); M.mat('siding', trim, decay=.15 + sea); M.box(-.02, split - .07, 0, W + .02, split + .05, .045, .006)
    wood = lambda q: q[0] in ('siding', 'shingle', 'board')
    for o in ops: w_ = wood(upper if upper and o[1] > split else s); M.mat('siding', trim, decay=.1) if w_ else skin(M, s); reveal(M, o, .10)
    if corner and (wood(s) or upper and wood(upper)):
        M.mat('siding', trim, decay=.12 + sea); y0 = base if wood(s) else split
        for u in (0, W): M.box(u - .025 if u == 0 else u - .09, y0, -.0, u + .09 if u == 0 else u + .025, H, .032, .004, 'xXYZy')
def win(K, o, s, trim=IVORY, style='sash', fill='auto', lit=None, box=None, shutters=None):
    wood = s[0] in ('siding', 'shingle', 'board'); casing(K.M, o, tint=trim) if wood else stone_sill(K.M, o); window(K, o, style, trim, fill=fill, lit=lit)
    if shutters:
        w = (o[2] - o[0]) * .45; M = K.M
        for a in (o[0] - (.12 if wood else .02) - w, o[2] + (.12 if wood else .02)):
            M.mat('siding', shutters, decay=.25); M.box(a, o[1], .005, a + w, o[3], .035, .004); K.F.mat('siding', np.array(srgb(shutters)) * .85, decay=.25); y = o[1] + .1
            while y < o[3] - .1: K.F.quad((a + .05, y, .036), (a + w - .05, y, .036), (a + w - .05, y + .03, .05), (a + .05, y + .03, .05)); K.F.quad((a + .05, y + .03, .05), (a + w - .05, y + .03, .05), (a + w - .05, y + .034, .036), (a + .05, y + .034, .036)); y += .045
    if box:
        M = K.F; M.mat('siding', box, decay=.2); M.box(o[0], o[1] - .24, .05, o[2], o[1] - .05, .25, .01); r = K.r
        for i in range(int((o[2] - o[0]) * 9)): pot_leaf(M, r.uniform(o[0] + .05, o[2] - .05), o[1] - .07, r.uniform(.09, .21), r, flower=r.choice(['#C2453B', '#D9A83F', '#E8E1D5', '#B5547A']))
def pot_leaf(M, x, y, z, r, flower=None, h=.16):
    a = r.uniform(0, 6.28); d = np.array([math.cos(a), 0, math.sin(a)]); p = np.array([-d[2], 0, d[0]]) * .028; b = np.array([x, y, z]); t = b + d * r.uniform(.03, .1) + (0, h * r.uniform(.6, 1.3), 0); M.mat('fabric', (.24, .34, .16)); M.quad(b - p * .4, b + p * .4, t + p, t - p); M.quad(b + p * .4, b - p * .4, t - p, t + p)
    if flower: M.mat('plain', flower); M.quad(t + (-.022, .0, .022), t + (.022, .0, .022), t + (.022, .012, -.022), t + (-.022, .012, -.022))
def baluster_rail(M, a, b, h=.86, tint=IVORY, decay=.2, step=.13):
    a, b = np.array(a, float), np.array(b, float); L = np.linalg.norm(b - a); M.mat('siding', tint, decay=decay); up = np.array([0, 1., 0]); M.beam(a + up * h, b + up * h, .075, .045, .008); M.beam(a + up * .10, b + up * .10, .05, .05, .006); n = max(1, int(L / step))
    for i in range(n): p = a + (b - a) * (i + .5) / n; M.box(p[0] - .013, p[1] + .12, p[2] - .013, p[0] + .013, p[1] + h - .02, p[2] + .013, 0, 'xXzZ')
def post(M, x, z, y0, y1, w=.11, tint=IVORY, decay=.2, cap=True):
    M.mat('siding', tint, decay=decay); M.box(x - w / 2, y0, z - w / 2, x + w / 2, y1, z + w / 2, .012, 'xXzZ')
    if cap: M.box(x - w * .75, y0, z - w * .75, x + w * .75, y0 + .10, z + w * .75, .008); M.box(x - w * .75, y1 - .10, z - w * .75, x + w * .75, y1, z + w * .75, .008)
def porch_light(K, x, y, z=.02, order=.15, kind='porch'):
    F = K.F; F.mat('plain', '#2E3133', decay=.3); F.box(x - .05, y - .05, z, x + .05, y + .09, z + .02, .004); F.tube([(x, y + .05, z + .02), (x, y + .08, z + .10), (x, y + .02, z + .12)], .008, 5); F.lathe([(.055, y - .0), (.065, y + .02), (.012, y + .05)], 10, x=x, z=z + .12); K.M.mat('plain', (1, .93, .78), lit=1 + order); K.M.lathe([(.0001, y - .10), (.03, y - .085), (.042, y - .05), (.034, y - .0)], 8, x=x, z=z + .12); K.lamp(x, y - .05, z + .28, kind, order)
def shed_roof(K, x0, x1, y0, z0, y1, kind='shingle', tint='#55585A', trim=IVORY, lap=.28, gut=True, z1=0.0, pipe=None):
    """Lean-to: from the eaves (y0, z0) up to the wall (y1, z1)."""
    M = K.M; M.mat(kind, tint, decay=.1); up = .04; slope(M, x0, x1, y0 + up, z0 + .03, y1 + up, z1, kind, lap); M.mat('siding', trim, decay=.18); M.quad((x1, y0 - .06, z0), (x0, y0 - .06, z0), (x0, y1 - .06, z1), (x1, y1 - .06, z1)); M.box(x0, y0 - .12, z0 - .015, x1, y0 + up - .01, z0 + .01, .004)
    for x in (x0, x1): M.beam((x, y0 - .03, z0), (x, y1 - .03, z1), .026, .14, .004)
    if gut: gutter(K, x0, x1, y0 + .005, z0 + .07)
    if pipe is not None: downpipe(K, pipe, y0 - .04, z0 + .07, z0 + .07, 0)
    flashing(M, x0, x1, y1 + up, z1 + .012)
def pad(K, x0, z0, x1, z1, y=.025, tint=(1.02, 1.0, .96), size=2.6, kind='concrete', decay=0.0, col=True):
    """Concrete drive in slabs."""
    M = K.M; nx, nz = max(1, round((x1 - x0) / size)), max(1, round((z1 - z0) / size)); r = K.r
    for i in range(nx):
        for j in range(nz): t = r.uniform(.92, 1.05); M.mat(kind, np.array(tint) * t, decay=decay); a, b = x0 + (x1 - x0) * i / nx, x0 + (x1 - x0) * (i + 1) / nx; c, d = z0 + (z1 - z0) * j / nz, z0 + (z1 - z0) * (j + 1) / nz; M.box(a + .006, -.12, c + .006, b - .006, y + r.uniform(-.004, .004), d - .006, .012, 'xXYzZ', uv=(r.random() * 3, r.random() * 3))
    if col: K.box(x0, -.2, z0, x1, y, z1)
def flags(K, a, b, w=.9, y=.03, kind='paving', tint=(.9, .9, .88)):
    """Path of flagstones from a to b (x, z)."""
    M = K.M; a, b = np.array(a, float), np.array(b, float); L = np.linalg.norm(b - a); d = (b - a) / L; ry = math.degrees(math.atan2(d[0], d[1])); n = max(1, round(L / .62)); r = K.r
    with K.at(a[0], 0, a[1], ry):
        for i in range(n): t = r.uniform(.85, 1.05); M.mat(kind, np.array(tint) * t); z0, z1 = L * i / n, L * (i + 1) / n; q = r.uniform(-.03, .03); M.box(-w / 2 + q, -.05, z0 + .012, w / 2 + q, y + r.uniform(-.008, .004), z1 - .012, .012, 'xXYzZ', uv=(r.random(), r.random()))
        K.box(-w / 2, -.1, 0, w / 2, y, L)
def mailbox(K, x, z, ry=0, tint='#8F9A9C'):
    F = K.F
    with F.at(x, 0, z, ry): F.mat('wood_old'); F.box(-.045, -.2, -.045, .045, 1.02, .045, .006); F.beam((0, .80, -.02), (0, 1.0, .20), .04, .04, .004); F.mat('zinc', tint, decay=.35); P_ = [(-.085, 1.03), (.085, 1.03), (.085, 1.14)] + [(.085 * math.cos(a), 1.14 + .085 * math.sin(a)) for a in np.linspace(.3, math.pi - .3, 6)] + [(-.085, 1.14)]; F.extrude(P_, -.16, .30, .006); F.mat('plain', '#A83A30'); F.box(.088, 1.12, .02, .096, 1.30, .05, .002); F.box(.088, 1.24, .02, .096, 1.30, .11, .002)
def oil_tank(K, x, z, ry=0, tint='#6B7A6C'):
    with K.at(x, 0, z, ry):
        M = K.M; M.mat('concrete_old'); M.box(-.75, -.1, -.42, .75, .12, .42, .015); M.mat('block', (.8, .8, .78)); M.box(-.55, .12, -.3, -.33, .5, .3, .006); M.box(.33, .12, -.3, .55, .5, .3, .006); M.mat('plain', tint, decay=.5); P_ = [(-.3, .5), (.3, .5)] + [(.33, .56), (.33, 1.28), (.30, 1.36), (.2, 1.4), (-.2, 1.4), (-.3, 1.36), (-.33, 1.28), (-.33, .56)]
        with M.at(ry=90): M.extrude(P_, -.75, .75, .03)
        K.F.mat('steel', (.5, .45, .42), decay=.8); K.F.tube([(.6, 1.4, 0), (.6, 1.6, 0), (.6, 1.6, .15)], .022, 6, bend=.05); K.F.tube([(-.6, .52, .28), (-.6, .3, .36), (-.9, .22, .36)], .008, 5); K.box(-.75, 0, -.34, .75, 1.4, .34, 'metal')
def line_post(K, a, b, clothes=(), h=2.05, sagd=.12):
    """Washing line between two T posts (x, z)."""
    F = K.F; a, b = np.array(a, float), np.array(b, float); d = unit(b - a); ry = math.degrees(math.atan2(-d[1], d[0])); L = np.linalg.norm(b - a); r = K.r
    with K.at(a[0], 0, a[1], ry):
        for x in (0, L): F.mat('zinc', (.8, .8, .8), decay=.45); F.cyl(.025, -.2, h, 7, x, 0); F.tube([(x, h - .02, -.45), (x, h - .02, .45)], .02, 6)
        for z in (-.36, .36): F.mat('rope'); F.tube(sag((0, h, z), (L, h, z), sagd, 9), .004, 4)
        x = .5
        for i, (w, hh, c) in enumerate(clothes):
            if x + w > L - .4: break
            t = (x + w / 2) / L; cloth(K.C, x + w / 2, h - sagd * 4 * t * (1 - t), -.36 if i % 3 else .36, w, hh, c, blow=-.16 - .1 * r.random(), seed=i + int(L * 9)); x += w + r.uniform(.05, .3)
def boxes(K, n, x0, z0, x1, z1, y=0.0, s=(.3, .55)):
    """Cardboard boxes, some on others, one open."""
    M = K.F; r = K.r; put = []
    for i in range(n):
        for _ in range(12):
            w, d, h = r.uniform(*s), r.uniform(*s) * .8, r.uniform(.22, .42); x, z = r.uniform(x0 + w / 2, x1 - w / 2), r.uniform(z0 + d / 2, z1 - d / 2)
            if all((x - q[0]) ** 2 + (z - q[1]) ** 2 > (.5 * (max(w, d) + q[3])) ** 2 for q in put): put.append((x, z, h, max(w, d))); yy = y; break
        else:
            if not put: continue
            q = r.choice(put); x, z, yy = q[0], q[1], y + q[2]; w, d, h = w * .7, d * .7, h * .8; put.remove(q)
        t = r.uniform(.85, 1.1)
        with M.at(x, yy, z, r.uniform(-25, 25)):
            M.mat('card', (t, t * .98, t * .94)); M.box(-w / 2, 0, -d / 2, w / 2, h, d / 2, .006); M.mat('plain', '#B99A62'); M.box(-w / 2 - .001, h - .001, -.03, w / 2 + .001, h + .002, .03, 0)
            if r.random() < .3: M.mat('card', (t, t, t)); M.quad((-w / 2, h, d / 2), (w / 2, h, d / 2), (w / 2, h + .1, d / 2 + .16), (-w / 2, h + .1, d / 2 + .16)); M.quad((w / 2, h, d / 2), (-w / 2, h, d / 2), (-w / 2, h + .1, d / 2 + .16), (w / 2, h + .1, d / 2 + .16))
def armchair(K, x, y, z, ry, tint='#7A5B45', w=.85):
    M = K.F
    with M.at(x, y, z, ry): M.mat('fabric', tint); M.box(-w / 2, .08, -.4, w / 2, .28, .4, .03); M.box(-w / 2 + .15, .28, -.25, w / 2 - .15, .44, .42, .05); M.box(-w / 2, .1, -.42, -w / 2 + .17, .62, .38, .05); M.box(w / 2 - .17, .1, -.42, w / 2, .62, .38, .05); M.box(-w / 2, .1, -.45, w / 2, .92, -.22, .06); M.mat('wood_dark'); [M.box(sx * (w / 2 - .08) - .025, 0, sz * .34 - .025, sx * (w / 2 - .08) + .025, .09, sz * .34 + .025, .004) for sx in (-1, 1) for sz in (-1, 1)]
def tv(M, x, y, z, ry): 
    with M.at(x, y, z, ry): M.mat('wood_dark'); M.box(-.36, 0, -.22, .36, .48, .2, .012); M.mat('plain', '#161A1B'); M.box(-.32, .05, .2, .14, .43, .208, .01); M.mat('plain', '#8C8878'); M.box(.17, .05, .2, .33, .43, .206, .004)
def bike(M, x, z, ry, tint='#8A3A36', lean=9):
    with M.at(x, 0, z, ry, 0, lean):
        for wx in (-.52, .52):
            with M.at(wx, .34, 0, rx=90): M.mat('rubber'); R = .33; M.lathe([(R - .02, -.018), (R, 0), (R - .02, .018), (R - .035, 0), (R - .02, -.018)], 20); M.mat('steel', (.8, .8, .8)); M.cyl(.03, -.04, .04, 8)
            M.mat('steel', (.8, .8, .8)); [M.tube([(wx, .34, 0), (wx + .3 * math.cos(a), .34 + .3 * math.sin(a), 0)], .0025, 3) for a in np.linspace(0, 5.6, 9)]
        M.mat('plain', tint, decay=.35); A, B, C, D, E_ = (-.52, .34, 0), (-.08, .32, 0), (-.2, .82, 0), (.36, .84, 0), (.52, .34, 0)
        for a, b, r in ((A, B, .012), (A, C, .010), (B, C, .015), (C, D, .014), (B, D, .016), (D, E_, .013)): M.tube([a, b], r, 6)
        M.mat('plain', '#22201F'); M.box(-.34, .90, -.06, -.1, .94, .06, .015); M.tube([(-.2, .82, 0), (-.21, .92, 0)], .012, 6); M.mat('steel'); M.tube([(.36, .84, 0), (.34, .98, 0)], .012, 6); M.tube([(.24, 1.0, -.26), (.36, .99, -.12), (.36, .99, .12), (.24, 1.0, .26)], .011, 6, bend=.05)
def ladder(M, a, b, w=.36, tint=(1, 1, 1)):
    a, b = np.array(a, float), np.array(b, float); M.mat('wood_old', tint); s = np.array([w / 2, 0, 0]); [M.beam(a + s * k, b + s * k, .03, .065, .004) for k in (-1, 1)]; n = int(np.linalg.norm(b - a) / .28); [M.tube([a + (b - a) * (i + .5) / n - s, a + (b - a) * (i + .5) / n + s], .014, 5, caps=False) for i in range(n)]
def logs(M, x0, x1, z, h=.9, d=.35, seed=2):
    r = random.Random(seed); y = .08
    while y < h:
        x = x0 + r.uniform(0, .06)
        while x < x1 - .05: q = r.uniform(.05, .085); M.mat('bark', (.9, .88, .85)); M.tube([(x + q, y, z), (x + q, y + r.uniform(-.01, .01), z + d)], q, 7, caps=False); M.mat('wood_new', (.95, .88, .75)); M.poly([(x + q + q * math.cos(a), y + q * math.sin(a), z + d + .001) for a in np.linspace(0, 6.283, 8)[:-1]]); x += q * 2 + .008
        y += .135
def hedge_core(K, x0, z0, x1, z1, h=1.05, w=.55):
    """Dark woody inside of a clipped hedge; plants.py puts the leaves on. Lines are collected in HEDGES (world coordinates)."""
    a = K.M.x @ np.array([x0, 0, z0, 1]); b = K.M.x @ np.array([x1, 0, z1, 1]); HEDGES.append((a[:3].tolist(), b[:3].tolist(), h, w)); L = math.hypot(x1 - x0, z1 - z0); ry = math.degrees(math.atan2(-(z1 - z0), x1 - x0))
    with K.at(x0, 0, z0, ry): K.M.mat('fabric', (.075, .095, .045)); K.M.box(.03, .10, -w / 2 + .07, L - .03, h - .07, w / 2 - .07, .06, 'xXYzZ'); K.box(0, 0, -w / 2, L, h, w / 2, 'grass')
HEDGES, BEDS, SIGNS = [], [], []

# ---------- old house with a porch, and its garage
def old_house(K, p, b, s, trim, door_c, roof, seed, porch='full', upper=None, sheds=True, lit=.35, dish_=False, chim='brick', chim_t=(1, 1, 1)):
    w, d, hh = b['size']; H = 5.35; rise = hh - H - .02; fl = .48; r = K.r; M = K.M; F1 = fl; F2 = fl + 2.72; sp = F2 - .25; K.lit = lit
    with seat(K, p, b):
        # footing
        M.mat('stone', (.9, .9, .88)); M.box(-w / 2 + .02, -.5, -d / 2 + .02, w / 2 - .02, fl - .02, d / 2 - .02, .01, 'xXzZ')
        front = [(4 - .5, F1, 4 + .5, F1 + 2.12), (1.05, F1 + .75, 2.35, F1 + 2.1), (5.65, F1 + .75, 6.95, F1 + 2.1), (1.2, F2 + .65, 2.2, F2 + 1.95), (5.8, F2 + .65, 6.8, F2 + 1.95), (3.65, H + .75, 4.35, H + 1.55)]
        side = [(1.3, F1 + .8, 2.25, F1 + 2.1), (4.7, F1 + .8, 5.65, F1 + 2.1), (1.3, F2 + .65, 2.25, F2 + 1.9), (6.4, F2 + .65, 7.35, F2 + 1.9)]
        back = [(5.6, F1, 6.5, F1 + 2.08), (1.2, F1 + .95, 2.7, F1 + 2.1), (3.9, F1 + 1.1, 4.7, F1 + 2.1), (1.4, F2 + .65, 2.4, F2 + 1.95), (5.5, F2 + .9, 6.2, F2 + 1.9)]
        k = dict(trim=trim, base=fl - .06, upper=upper, split=sp if upper else None); su = upper or s
        with K.face('front', w, d):
            dress(K, s, front, w, H, rise, **k); door(K, front[0], 'half' if seed % 2 else 'panel', door_c, trim); casing(M, front[0], tint=trim, sill=False) if s[0] != 'brick' else stone_sill(M, front[0], over=.0)
            for o in front[1:3]: win(K, o, s, trim, lit=lit)
            for o in front[3:5]: win(K, o, su, trim, 'sash6' if seed % 2 else 'sash', lit=lit + .35)
            win(K, front[5], su, trim, 'casement', fill='net', lit=0); porch_light(K, 4 + .78, F1 + 1.95, order=lit * .5)
        with K.face('back', w, d):
            dress(K, s, back, w, H, rise, sea=.12, **k); door(K, back[0], 'half', door_c, trim, decay=.3); casing(M, back[0], tint=trim, sill=False, decay=.25) if s[0] != 'brick' else None
            for o in back[1:]: win(K, o, s if o[1] < sp else su, trim, 'casement' if o[0] in (1.2, 3.9) else 'sash', lit=lit * r.uniform(.5, 1.6), fill='auto' if o[0] != 3.9 else 'net')
            with K.at(6.05, fl - .02, 0): steps(K, 1.3, 3, landing=.75, rise=.15); K.F.mat('steel', (.6, .6, .6), decay=.7); [K.F.tube([(q, -.4, 1.35), (q, .5, 1.3), (q, .88, .7), (q, .88, .05)], .017, 6, bend=.05) for q in (-.6, .6)]
            porch_light(K, 5.35, F1 + 1.9, order=.6)
            K.F.mat('zinc', (.7, .7, .7), decay=.3); K.F.box(3.0, .7, 0, 3.32, 1.15, .13, .01); K.F.tube([(3.16, 1.15, .06), (3.16, 4.9, .06), (3.16, 5.05, .25)], .014, 6)  # meter and its pipe
            if dish_: dish(K.F, 1.0, 4.7, .02, 25)
        for side_, sg in (('right', 1), ('left', -1)):
            with K.face(side_, w, d):
                dress(K, s, side, d, H, **k)
                for o in side: win(K, o, s if o[1] < sp else su, trim, lit=lit * r.uniform(.5, 1.8))
                K.F.mat('zinc', (.6, .6, .6), decay=.3); K.F.box(7.7, 1.6, 0, 7.95, 1.9, .10, .008); K.F.cyl(.03, 1.9, 2.6, 7, 7.82, .06)
        with K.at(ry=90): gable_roof(K, d, w, H, rise, kind=roof[0], tint=roof[1], lap=roof[2], trim=trim, pipes=((-1, 1), (1, -1)), og=.34, oe=.38)
        chimney(K, 1.35, -1.2, H, H + rise + .75, mat=chim, tint=chim_t, pots=2); aerial(K.F, 1.55, H + rise + .7, -1.2, 1.7, 35); K.F.mat('steel'); K.F.tube([(1.55, H + rise + .75, -1.2), (1.7, H + 1.9, -.9), (w / 2 + .02, H - .3, -.4), (w / 2 + .02, 1.5, -.4)], .005, 4)
        K.box(-w / 2, -.5, -d / 2, w / 2, H, d / 2, 'wood'); K.occlude(-w / 2 + .3, 0, -d / 2 + .3, w / 2 - .3, H - .1, d / 2 - .3)
        # porch
        pd = 1.9; z0 = d / 2; x0, x1 = (-w / 2, w / 2) if porch == 'full' else (-1.6, w / 2); M.mat('wood_old', (.78, .80, .78)); n = round((x1 - x0) / .11)
        for i in range(n): a = x0 + (x1 - x0) * i / n; t = r.uniform(.9, 1.08); M.mat('siding', np.array(srgb('#7C837E')) * t, decay=.45); M.box(a + .002, fl - .05, z0, a + (x1 - x0) / n - .002, fl - .01, z0 + pd + .04, .003, 'xXYZ')
        M.mat('siding', trim, decay=.3); M.box(x0, fl - .24, z0 + pd - .02, x1, fl - .05, z0 + pd + .012, .004); [M.box(q, fl - .24, z0, q + .03, fl - .05, z0 + pd, .004) for q in (x0, x1 - .03)]
        q = x0 + .1  # lattice under the porch
        while q < x1 - .1: M.beam((q, .02, z0 + pd - .03), (min(q + .3, x1), fl - .22, z0 + pd - .03), .012, .03, 0); M.beam((q + .3 if q + .3 < x1 else x1, .02, z0 + pd - .045), (q, fl - .22, z0 + pd - .045), .012, .03, 0); q += .15
        M.mat('plain', '#1B1C1B'); M.quad((x0, 0, z0 + pd - .07), (x1, 0, z0 + pd - .07), (x1, fl - .2, z0 + pd - .07), (x0, fl - .2, z0 + pd - .07))
        ph = fl + 2.28; ps = [x0 + .09, -.85, .85, x1 - .09] if porch == 'full' else [-.85, .85, x1 - .09]; zp = z0 + pd - .10
        for x in ps: post(M, x, zp, fl - .02, ph, .115, trim)
        M.mat('siding', trim, decay=.2); M.box(x0, ph, zp - .06, x1, ph + .19, zp + .06, .008); [M.box(q - .05, ph, z0, q + .05, ph + .19, zp, .006) for q in (x0 + .06, x1 - .06)]
        for a, c in zip(ps, ps[1:]):
            if (a, c) != (-.85, .85): baluster_rail(M, (a + .05, fl, zp), (c - .05, fl, zp), tint=trim)
        for q in (x0 + .07, x1 - .07): baluster_rail(M, (q, fl, z0 + .03), (q, fl, zp - .05), tint=trim)
        for q in (ps[0], ps[1], ps[2], ps[-1]):  # brackets
            for sgn in (-1, 1):
                if x0 < q + sgn * .3 < x1: M.beam((q, ph - .28, zp), (q + sgn * .26, ph, zp), .045, .05, .006)
        shed_roof(K, x0 - .15, x1 + .15, ph + .14, z0 + pd + .18, ph + .80, roof[0], roof[1], trim, roof[2], pipe=x1 - .1); M.mat('siding', '#C9D2CE', decay=.1); M.quad((x1, ph + .19, z0), (x0, ph + .19, z0), (x0, ph + .19, z0 + pd), (x1, ph + .19, z0 + pd)) if False else None
        with K.at(0, fl - .01, z0 + pd - .7): steps(K, 1.5, 3, landing=.72, rise=.155, tint=(.92, .91, .88))
        for q in (-.72, .72): M.mat('siding', trim, decay=.3); M.beam((q, fl + .86, zp + .05), (q, .80, z0 + pd + .62), .06, .05, .008); M.box(q - .045, -.1, z0 + pd + .58, q + .045, .92, z0 + pd + .67, .01)
        K.box(x0, -.2, z0, x1, fl - .01, z0 + pd, 'wood')
        for a, c in ((x0, -.85), (.85, x1)): K.box(a, fl, zp - .04, c, fl + .9, zp + .04, 'wood')
        K.box(x0, fl, z0, x0 + .1, fl + .9, zp, 'wood'); K.box(x1 - .1, fl, z0, x1, fl + .9, zp, 'wood')
    K.lit = 0
def shed_garage(K, p, b, s, trim, roof, door_c, seed, opened=(105, 78), stuff=True):
    w, d, h = b['size']; H = 2.25; rise = h - H; M = K.M; r = K.r; t = .09
    with seat(K, p, b):
        ow = 2.5; o = (w / 2 - ow / 2, 0, w / 2 + ow / 2, 2.12); M.mat('concrete_old'); M.box(-w / 2 - .05, -.3, -d / 2 - .05, w / 2 + .05, .03, d / 2 + .05, .01)
        with K.face('front', w, d): dress(K, s, [o], w, H, rise, trim=trim, base=.03); reveal(M, o, t); casing(M, o, tint=trim, sill=False)
        sw = (2.2, 1.0, 3.2, 1.7)
        with K.face('back', w, d): dress(K, s, [], w, H, rise, trim=trim, base=.03, sea=.15)
        for q in ('left', 'right'):
            with K.face(q, w, d): dress(K, s, [sw], d, H, trim=trim, base=.03); casing(M, sw, tint=trim); window(K, sw, 'metal', trim, rm=False, fill='')
        # inside
        i0, j0 = len(M.V), len(K.F.V); M.mat('wood_old', (.62, .60, .56)); a, c = w / 2 - t, d / 2 - t; M.quad((-a, 0, -c), (a, 0, -c), (a, H, -c), (-a, H, -c)); 
        for sg in (1, -1):
            q = [(-a * sg, 0, c * sg), (-a * sg, 0, -c * sg), (-a * sg, H, -c * sg), (-a * sg, H, c * sg)]; y0, y1, z0, z1 = sw[1], sw[3], d / 2 - sw[0], d / 2 - sw[2]; zz = lambda v: -v if sg < 0 else v
            for (u0, u1, v0, v1) in ((-c, c, 0, y0), (-c, c, y1, H), (-c, min(z0, z1) if sg < 0 else -max(z0, z1), y0, y1), (max(z0, z1) if sg < 0 else -min(z0, z1), c, y0, y1)):
                P_ = [(sg * a, v0, u0), (sg * a, v0, u1), (sg * a, v1, u1), (sg * a, v1, u0)]; M.quad(*(P_ if sg > 0 else P_[::-1]))
        with M.at(w / 2, 0, c, 180): wall(M, w, H, [o], 'flat', base=0)
        [M.box(sx * a - .045 * (sx + 1) + (0 if sx > 0 else 0), 0, z - .045, sx * a - .045 * (sx + 1) + .09, H, z + .045, 0, 'xXzZ') for sx in (-1, 1) for z in np.arange(-c + .4, c, .9)]
        for q in np.arange(-2.4, 2.5, 1.2): M.box(-a, H - .05, q - .03, a, H + .05, q + .03, 0, 'YZzy')
        dusk(M, i0, d, .1, .55)
        with K.at(ry=90): gable_roof(K, d, w, H, rise, oe=.22, og=.2, kind=roof[0], tint=roof[1], lap=roof[2], trim=trim, gut=False, thick=.08)
        # two plank leaves on strap hinges
        for sx, ang in ((-1, opened[0]), (1, opened[1])):
            with K.at(sx * (ow / 2 - .01), .04, d / 2 - .02, -sx * ang):
                for i in range(8): x = sx * -(i + .5) * (ow / 2 - .01) / 8; M.mat('siding', np.array(srgb(door_c)) * r.uniform(.92, 1.06), decay=.45); e = (ow / 2 - .01) / 16 - .002; M.box(x - e, .02, -.02, x + e, 2.05, .012, .003, 'xXyYzZ')
                M.mat('siding', door_c, decay=.4); [M.box(min(0, -sx * (ow / 2 - .03)), y, -.055, max(0, -sx * (ow / 2 - .03)), y + .12, -.02, .004) for y in (.25, 1.65)]; M.beam((-sx * .06, .33, -.038), (-sx * (ow / 2 - .1), 1.7, -.038), .034, .11, .003, up=(0, 0, 1)) ; K.F.mat('steel', (.4, .38, .36), decay=.8); [K.F.box(min(0, -sx * .6), y + .04, .012, max(0, -sx * .6), y + .08, .02, .002) for y in (.25, 1.65)]
        for x0, x1, z0, z1 in ((-w / 2, -w / 2 + .12, -d / 2, d / 2), (w / 2 - .12, w / 2, -d / 2, d / 2), (-w / 2, w / 2, -d / 2, -d / 2 + .12), (-w / 2, -ow / 2, d / 2 - .12, d / 2), (ow / 2, w / 2, d / 2 - .12, d / 2)): K.box(x0, 0, z0, x1, H, z1, 'wood')
        K.box(-w / 2, H, -d / 2, w / 2, H + .1, d / 2, 'wood'); K.box(-w / 2, -.3, -d / 2, w / 2, .03, d / 2)
        if stuff:  # shelves and what thirty years left on them
            F = K.F; F.mat('wood_old')
            for y in (.05, .75, 1.4): F.box(-a, y, -c, a, y + .03, -c + .5, .003); boxes(K, 4 if y < 1 else 3, -a + .05, -c + .05, a - .05, -c + .48, y + .03, (.25, .45))
            F.mat('wood_old'); [F.box(x - .02, 0, -c + .46, x + .02, 1.9, -c + .5, .003) for x in (-a + .03, 0, a - .03)]
            drum(F, -a + .4, -1.4); boxes(K, 5, a - .75, -2.2, a - .05, .6, .03); bike(F, -a + .22, .2, 90, r.choice(['#8A3A36', '#3E5F7A', '#5E6B4A']), 8); ladder(F, (a - .25, .1, 1.2), (a - .1, 2.0, -.6)) if seed % 2 else F.join(Mesh()); K.F.mat('plain', '#8F8C80'); [F.lathe([(.085, .03), (.09, .05), (.09, .20), (.08, .21), (.0001, .21)], 12, x=-a + .15 + i * .2, z=1.9) for i in range(3)]
            K.M.mat('plain', (1, .93, .78), lit=1.3); K.M.lathe([(.0001, H - .28), (.03, H - .26), (.03, H - .2), (.012, H - .17)], 8); F.mat('plain', '#1E1E1E'); F.tube([(0, H - .17, 0), (0, H, 0)], .004, 4); K.lamp(0, H - .35, 0, 'porch', .3)

# ---------- bungalow
def bungalow(K, p, b, s, trim, door_c, roof, seed, base=None, carport=False, lit=.5, shutters=None, hood='gable', wbox=None, style='picture'):
    w, d, hh = b['size']; H = 2.95; fl = .32; rise = hh - H; M = K.M; r = K.r; K.lit = lit
    with seat(K, p, b):
        M.mat('block', (.72, .72, .70)); M.box(-w / 2 + .03, -.4, -d / 2 + .03, w / 2 - .03, fl, d / 2 - .03, .008, 'xXzZ')
        front = [(5.5 - .5, fl, 5.5 + .5, fl + 2.1), (1.2, fl + .65, 3.7, fl + 2.1), (7.4, fl + .95, 8.6, fl + 2.1), (9.2, fl + .95, 10.2, fl + 2.1)]; side = [(1.4, fl + .95, 2.6, fl + 2.1), (5.0, fl + .95, 6.0, fl + 2.1)]; back = [(3.2, fl, 4.1, fl + 2.08), (1.0, fl + 1.0, 2.4, fl + 2.1), (5.6, fl + 1.25, 6.4, fl + 2.1), (8.0, fl + .95, 9.4, fl + 2.1)]
        k = dict(trim=trim, base=fl - .06) if base is None else dict(trim=trim, base=fl - .06, upper=s, split=fl + .62); s0 = base or s
        def openings(ops): return ops
        with K.face('front', w, d):
            if base: # low brick skirt, siding above: openings cut both
                kk = skin(M, base); wall(M, w, fl + .62, [front[0]], kk, base=fl - .06); [skin(M, base) and reveal(M, front[0], .1)]; k2 = skin(M, s); wall(M, w, H, front, k2, base=fl + .62); [reveal(M, o, .10) for o in front[1:]]; M.mat('concrete', (.95, .94, .9)); [M.box(a, fl + .58, 0, c, fl + .63, .05, .006) for a, c in ((0, 5.0), (6.0, w))]
            else: dress(K, s, front, w, H, trim=trim, base=fl - .06)
            door(K, front[0], 'half', door_c, trim, lit=lit); casing(M, front[0], tint=trim, sill=False)
            win(K, front[1], s, trim, style, 'drapes' if r.random() < .6 else 'net+drapes', lit=lit, box=wbox); [win(K, o, s, trim, 'casement' if style == 'picture' else 'sash', lit=lit * 1.5, shutters=shutters, box=wbox) for o in front[2:]]
            porch_light(K, 5.5 + .8, fl + 1.95, order=lit * .3)
            with K.at(5.5, fl - .01, 0): steps(K, 1.7, 2, landing=1.25, rise=.16, tint=(.9, .5, .42) if seed % 2 else (.93, .92, .89))
            zf = 1.5
            if hood == 'gable':
                for sg in (-1, 1): post(M, 5.5 + sg * .95, zf - .12, -.1, fl + 2.32, .10, trim); K.box(5.5 + sg * .95 - .06, 0, zf - .18, 5.5 + sg * .95 + .06, 2.4, zf - .06, 'wood')
                M.mat('siding', trim, decay=.15); M.box(4.45, fl + 2.32, zf - .18, 6.55, fl + 2.46, zf - .06, .006); [M.box(q - .05, fl + 2.32, 0, q + .05, fl + 2.46, zf - .1, .006) for q in (4.5, 6.5)]; y0, y1 = fl + 2.42, fl + 3.0
                for sg in (-1, 1):
                    M.mat(roof[0], roof[1], decay=.1)
                    with M.at(5.5, 0, 0, 90 * sg): slope(M, -zf - .15 if sg > 0 else -.3, .3 if sg > 0 else zf + .15, y0 + .02, 1.2, y1 + .04, 0, roof[0], roof[2])
                    q0, q1 = (5.5 - 1.2, 5.5) if sg < 0 else (5.5, 5.5 + 1.2); a = [(q0, y0 - .01 if sg < 0 else y1 + .01, zf + .14), (q1, y1 + .01 if sg < 0 else y0 - .01, zf + .14), (q1, y1 + .01 if sg < 0 else y0 - .01, -.3), (q0, y0 - .01 if sg < 0 else y1 + .01, -.3)]; M.quad(*a); M.mat('siding', trim, decay=.2); M.quad(*[(x, y - .06, z) for x, y, z in a[::-1]]); M.beam((5.5 + sg * 1.2, y0 - .02, zf + .15), (5.5, y1 - .0, zf + .15), .03, .12, .005)
                M.mat('siding', trim, decay=.15); M.poly([(4.45, fl + 2.46, zf - .1), (6.55, fl + 2.46, zf - .1), (5.5, y1 - .02, zf - .1)])
            else:
                M.mat('siding', trim, decay=.2); M.box(4.5, fl + 2.34, 0, 6.5, fl + 2.44, 1.1, .01); M.mat('felt'); M.quad((4.5, fl + 2.445, 1.1), (6.5, fl + 2.445, 1.1), (6.5, fl + 2.445, 0), (4.5, fl + 2.445, 0)); M.mat('steel', (.35, .36, .36), decay=.3); [M.tube([(q, fl + 1.75, .02), (q, fl + 2.34, .8)], .015, 6) for q in (4.65, 6.35)]
        with K.face('back', w, d):
            dress(K, s, back, w, H, trim=trim, base=fl - .06, sea=0); door(K, back[0], 'half', door_c, trim); casing(M, back[0], tint=trim, sill=False); [win(K, o, s, trim, 'casement', lit=lit) for o in back[1:]]
            with K.at(3.65, fl - .02, 0): steps(K, 1.2, 2, landing=.8, rise=.15)
        for q in ('left', 'right'):
            with K.face(q, w, d): dress(K, s, side, d, H, rise, trim=trim, base=fl - .06); [win(K, o, s, trim, 'casement', lit=lit * 1.3) for o in side]; K.F.mat('siding', trim); K.F.box(d / 2 - .22, H + .6, 0, d / 2 + .22, H + 1.05, .03, .004); K.F.mat('plain', '#2A2C2B'); [K.F.box(d / 2 - .18, H + .64 + i * .062, .03, d / 2 + .18, H + .68 + i * .062, .04, .002) for i in range(6)]
        gable_roof(K, w, d, H, rise, kind=roof[0], tint=roof[1], lap=roof[2], trim=trim, pipes=((-1, 1), (1, -1)), oe=.5, og=.35)
        chimney(K, -3.2, -.9, H + .8, H + rise + .7, w=.5, d=.42); aerial(K.F, -3.2, H + rise + .65, -.9, 1.4, 60)
        K.box(-w / 2, -.4, -d / 2, w / 2, H + .4, d / 2, 'wood'); K.occlude(-w / 2 + .3, 0, -d / 2 + .3, w / 2 - .3, H - .1, d / 2 - .3)
        if carport:
            x0, x1 = w / 2, w / 2 + 3.4; [post(M, x1 - .15, z, -.1, 2.35, .10, trim, .3, False) for z in (-3.4, 0, 3.4)]; [K.box(x1 - .21, 0, z - .06, x1 - .09, 2.35, z + .06, 'wood') for z in (-3.4, 0, 3.4)]; M.mat('wood_old', (.8, .8, .78)); M.box(x1 - .22, 2.35, -3.8, x1 - .08, 2.52, 3.8, .006); [M.box(x0, 2.52, z - .025, x1 + .1, 2.64, z + .025, 0) for z in np.arange(-3.6, 3.7, .8)]; M.mat('zinc', (.75, .76, .76), decay=.45)
            with M.at(x0 - .02, 2.80, 0, 90): sheet_slope(M, -3.9, 3.9, -.13, 3.65, .06, 0, seg=4)
            with K.at(x0, 0, 0): pad(K, .1, -3.9, 3.4, 3.9, tint=(.92, .91, .88)); band(K, 1.6, -1.6)
    K.lit = 0
def band(K, x, z):
    """A band's things under the carport: drums, two amplifiers, a sofa, a carpet."""
    F = K.F; F.mat('fabric', '#7A3F38'); F.box(x - 1.2, .026, z - 1.2, x + 1.2, .036, z + 1.1, 0)
    def drum_(r, h, y, dx, dz, rx=0, t='#A33B32'):
        with F.at(x + dx, y, z + dz, 0, rx): F.mat('plain', t); F.cyl(r, 0, h, 18); F.mat('plain', '#E8E4DA'); F.disc(r * .97, 18, h + .003); F.mat('steel', (.8, .8, .8)); F.lathe([(r, h - .015), (r + .012, h - .01), (r + .012, h + .006), (r - .01, h + .008)], 18); F.lathe([(r - .01, -.008), (r + .012, -.006), (r + .012, .012), (r, .015)], 18)
    drum_(.28, .42, .34, 0, .28, 90); drum_(.17, .14, .62, -.45, -.1); drum_(.15, .2, .72, -.14, .25, 12); drum_(.16, .22, .72, .2, .25, 12); drum_(.2, .38, .2, .48, -.1); F.mat('steel', '#C9A84E')
    for dx, dz, y in ((-.62, .3, 1.05), (.65, .32, 1.15)): F.lathe([(.0001, y + .02), (.04, y + .012), (.22, y - .01)], 18, x=x + dx, z=z + dz); F.lathe([(.22, y - .012), (.04, y + .008), (.0001, y + .016)], 18, x=x + dx, z=z + dz); F.mat('steel', (.7, .7, .7)); F.cyl(.01, .03, y, 6, x + dx, z + dz); F.mat('steel', '#C9A84E')
    for dx, h, w in ((-1.35, .95, .62), (-1.35, .0, 0), (1.35, .6, .55)):
        if h: F.mat('plain', '#1D1D1E'); F.box(x + dx - w / 2 + .1, .03, z - 1.0, x + dx + w / 2 - .1, h, z - .62, .015); F.mat('fabric', '#4A4A46'); F.box(x + dx - w / 2 + .14, .1, z - .625, x + dx + w / 2 - .14, h - .2, z - .612, .004); F.mat('steel', (.75, .75, .72)); F.box(x + dx - w / 2 + .14, h - .16, z - .625, x + dx + w / 2 - .14, h - .06, z - .614, .003)
    armchair(K, x, .03, z + 3.4, 180, '#6C7A5B', 1.7)

# ---------- duplex
def duplex(K, p, b, A, B, roof, seed, lit=.4, base=None, bay=False):
    """A, B: (skin, trim, door color) of the left and right half seen from the street."""
    w, d, hh = b['size']; H = 5.25; rise = hh - H; fl = .36; F2 = fl + 2.68; M = K.M; r = K.r; h2 = w / 2
    with seat(K, p, b):
        M.mat('block', (.7, .7, .68)); M.box(-w / 2 + .03, -.4, -d / 2 + .03, w / 2 - .03, fl, d / 2 - .03, .008, 'xXzZ')
        for i, (s, trim, dc) in enumerate((A, B)):
            K.lit = lit + .25 * i; ox = 0 if i == 0 else h2; mir = (lambda o: o) if i == 0 else (lambda o: (h2 - o[2], o[1], h2 - o[0], o[3]))
            front = [mir(o) for o in ((3.0, fl, 4.0, fl + 2.1), (.9, fl + .7, 2.3, fl + 2.1), (4.75, fl + .85, 5.95, fl + 2.1), (1.05, F2 + .7, 2.15, F2 + 2.0), (3.05, F2 + .9, 3.95, F2 + 2.0), (4.8, F2 + .7, 5.9, F2 + 2.0))]
            back = [mir(o) for o in ((3.4, fl, 4.3, fl + 2.08), (1.1, fl + .95, 2.5, fl + 2.1), (4.9, fl + .95, 5.9, fl + 2.1), (1.2, F2 + .7, 2.3, F2 + 2.0), (4.7, F2 + .8, 5.6, F2 + 2.0))]
            with K.face('front', w, d), K.at(ox, 0, 0):
                dress(K, s, front, h2, H, trim=trim, base=fl - .06, upper=base and s, split=None, corner=True) if not base else None
                if base:
                    kk = skin(M, base if i == 0 else ('paint', '#C9BFA9', .3)); wall(M, h2, F2 - .3, front[:3], kk, base=fl - .06); [reveal(M, o, .1) for o in front[:3]]; k2 = skin(M, s); wall(M, h2, H, front[3:], k2, base=F2 - .3); [reveal(M, o, .1) for o in front[3:]]; M.mat('siding', trim, decay=.2); M.box(0, F2 - .38, 0, h2, F2 - .27, .05, .006)
                o = front[0]; door(K, o, ('half', 'panel')[(seed + i) % 2], dc, trim); (casing(M, o, tint=trim, sill=False) if not base else stone_sill(M, o, over=0)); s1 = base or s
                [win(K, q, s1, trim, 'sash', lit=K.lit) for q in front[1:3]]; [win(K, q, s, trim, 'sash', lit=K.lit + .2) for q in front[3:]]; m = (o[0] + o[2]) / 2
                with K.at(m, fl - .01, 0): steps(K, 1.5, 2, landing=1.0, rise=.17)
                M.mat('siding', trim, decay=.22); y = fl + 2.42; M.box(m - .85, y, 0, m + .85, y + .07, .85, .008); [M.beam((m + q, y - .5, .03), (m + q, y, .62), .05, .06, .006) for q in (-.72, .72)]; M.mat('zinc' if i else roof[0], (.6, .61, .62) if i else roof[1]); M.quad((m - .9, y + .07, .9), (m + .9, y + .07, .9), (m + .9, y + .36, 0), (m - .9, y + .36, 0)); [M.poly(q) for q in ([(m - .9, y + .07, 0), (m - .9, y + .07, .9), (m - .9, y + .36, 0)], [(m + .9, y + .07, .9), (m + .9, y + .07, 0), (m + .9, y + .36, 0)])]; porch_light(K, m + (.78 if i == 0 else -.78), fl + 1.9, order=.1 + .25 * i)
            with K.face('back', w, d), K.at(h2 - ox, 0, 0):
                bk = [(h2 - q[2], q[1], h2 - q[0], q[3]) for q in back]; dress(K, s, bk, h2, H, trim=trim, base=fl - .06, sea=.12); door(K, bk[0], 'half', dc, trim, decay=.3); casing(M, bk[0], tint=trim, sill=False); [win(K, q, s, trim, 'casement' if q[1] < F2 else 'sash', lit=K.lit * 1.2) for q in bk[1:]]
                with K.at((bk[0][0] + bk[0][2]) / 2, fl - .02, 0): steps(K, 1.2, 2, landing=.8, rise=.16)
            with K.face('left' if i == 0 else 'right', w, d): so = [(1.4, fl + .85, 2.4, fl + 2.1), (6.2, fl + 1.2, 6.9, fl + 2.1), (2.0, F2 + .7, 3.0, F2 + 2.0)]; so = so if i == 0 else [(d - q[2], q[1], d - q[0], q[3]) for q in so]; dress(K, s, so, d, H, rise, trim=trim, base=fl - .06); [win(K, q, s, trim, lit=K.lit) for q in so]
        gable_roof(K, w, d, H, rise, kind=roof[0], tint=roof[1], lap=roof[2], pipes=((-1, 1), (1, 1), (-1, -1), (1, -1)), oe=.4, og=.3)
        chimney(K, 0, .2, H + rise - .8, H + rise + .95, w=1.1, d=.5, pots=4); aerial(K.F, -.3, H + rise + .9, .2, 1.8, 30); aerial(K.F, .4, H + rise + .9, .2, 1.3, 75)
        for zf in (1, -1): downpipe(K, 0, H - .1, zf * (d / 2 + .475), zf * (d / 2 + .055))
        K.box(-w / 2, -.4, -d / 2, w / 2, H + .3, d / 2, 'wood'); K.occlude(-w / 2 + .3, 0, -d / 2 + .3, w / 2 - .3, H - .1, d / 2 - .3)
    K.lit = 0

# ---------- gardens. Local frame of a plot: x along the street (as in the world), z toward the street is `st` * z.
def yard(K, i): p = plot(i); return K.at(0, p['floor'], 0)
def garden_shed(K, x, z, ry, tint='#6B7A6C', w=2.2, d=1.7):
    M = K.M; H = 1.95
    with K.at(x, 0, z, ry):
        M.mat('concrete_old'); M.box(-w / 2 - .1, -.2, -d / 2 - .1, w / 2 + .1, .06, d / 2 + .1, .01); s = ('board', tint, .35)
        for q, a, b in (('front', w, d), ('back', w, d), ('left', d, w), ('right', d, w)):
            with K.face(q, w if q in ('front', 'back') else d, d if q in ('front', 'back') else w):
                o = [(.25, .06, 1.05, 1.85)] if q == 'front' else []; k = skin(M, s); wall(M, a, H, o, 'board', .45 if q in ('left', 'right') else 0, base=.06)
                if o: reveal(M, o[0], .04); M.mat('siding', '#4E5A50', decay=.4); [M.box(.26 + j * .131, .08, -.05, .26 + j * .131 + .127, 1.84, -.02, .003) for j in range(6)]; M.box(.27, .4, -.02, 1.03, .5, 0, .003); M.box(.27, 1.4, -.02, 1.03, 1.5, 0, .003)
        gable_roof(K, w, d, H, .45, oe=.15, og=.12, kind='felt', tint=(.8, .8, .8), lap=1.2, gut=False, thick=.05); K.box(-w / 2, 0, -d / 2, w / 2, 2.2, d / 2, 'wood')
WASH = [[(.55, .7, '#D9D6CC'), (.5, .6, '#7C94A8'), (.35, .8, '#3E4A5C'), (.35, .8, '#46505A'), (1.4, 1.5, '#E4DFD0'), (.5, .65, '#A5564A')], [(1.3, 1.5, '#C9D4D6'), (1.3, 1.5, '#D9CFB8'), (.45, .55, '#D7B65A'), (.3, .35, '#E8E4DA'), (.3, .35, '#E8E4DA')], [(.6, .9, '#5B6B4E'), (.6, .9, '#5B6B4E'), (.5, .7, '#C9A9A0'), (.55, .7, '#E3E0D8'), (.9, .6, '#7A4B5A')]]
def build(out):
    HEDGES.clear(); BEDS.clear(); G = ('shingle', '#5B5F62', .30); BR = ('shingle', '#6E5F55', .30); GR = ('shingle', '#5C675F', .30); SL = ('slate', (.95, .97, 1), .26); W = IVORY
    def do(i, fn, seed):
        K = Kit(seed); K.numbers = [('no' + q['address'].split()[-1], *q['door']) for q in P['sellers'].values() if q['plot'] == i]; fn(K); K.emit(out, 'house_' + i.lower())
    # ---- the sea side of the street: old houses, somebody is clearing out
    def S1(K):
        p = plot('S1'); s = ('siding', '#D8CBA0', .30); old_house(K, p, bld(p, 'house'), s, W, '#3F5F52', G, 3); shed_garage(K, p, bld(p, 'garage'), s, W, G, '#4F6B5E', 3)
        with yard(K, 'S1'):
            pad(K, 28.4, -89.6, 31.6, -81.0); pad(K, 24.8, -89.6, 28.2, -82.0, tint=(.95, .93, .88)); flags(K, (20, -89.55), (20, -85.0)); boxes(K, 6, 16.4, -84.2, 18.6, -82.75, .47); armchair(K, 22.6, .47, -83.3, 200, '#8A6A4E'); tv(K.F, 23.4, .47, -83.2, 160); armchair(K, 27.5, .03, -80.2, 170, '#5E6E72')
            with K.at(12.2, 0, -89.45): picket(K.F, 7.0, .95, decay=.4, missing=.03)
            with K.at(20.8, 0, -89.45): picket(K.F, 3.8, .95, decay=.4)
            mailbox(K, 24.4, -89.2, 180); bin_round(K.F, 24.6, -78, 20); bin_round(K.F, 24.65, -77.3, 70); oil_tank(K, 15.2, -76, 90); line_post(K, (14, -70.5), (23, -70.5), WASH[0]); garden_shed(K, 31.5, -67, 180); K.F.join(Mesh())
            with K.at(12.3, 0, -61.3): board_fence(K.M, 23.5, 1.1, decay=.2); K.box(0, 0, -.1, 23.5, 1.1, .05, 'wood')
            BEDS.append((14.5, -88.9, 19.0, -86.6, 'garden', 6.2)); BEDS.append((13, -69, 30, -62, 'rough', 6.2))
    def S2(K):
        p = plot('S2'); s = ('siding', '#8399A2', .22); old_house(K, p, bld(p, 'house'), s, W, '#7A3B32', BR, 4, porch='half', dish_=True); shed_garage(K, p, bld(p, 'garage'), s, W, BR, '#8C9BA0', 4, (95, 100))
        with yard(K, 'S2'):
            pad(K, 60.4, -89.6, 63.6, -81.0); pad(K, 56.8, -89.6, 60.2, -82.0, tint=(.95, .94, .9)); flags(K, (52, -89.55), (52, -85.0))
            hedge_core(K, 44.4, -89.2, 51.2, -89.2, .95); hedge_core(K, 52.8, -89.2, 56.4, -89.2, .95); mailbox(K, 56.6, -88.4, 180); ladder(K.F, (47.6, .05, -75.5), (47.95, 3.6, -75.5)) if False else None
            with K.at(65.6, 0, -76.5): boat_on_trailer(K)
            line_post(K, (46, -70), (54, -69), WASH[1]); wheel_bin(K.F, 56.6, -80, 90); oil_tank(K, 56.9, -76, 90, '#7A8288'); garden_shed(K, 47, -65.5, 180, '#7A6A58'); K.F.mat('wood_old'); logs(K.F, 49.5, 51.5, -73.3, 1.0)
            with K.at(44.2, 0, -61.3): board_fence(K.M, 23.6, 1.1, tint=(.9, .92, .92)); K.box(0, 0, -.1, 23.6, 1.1, .05, 'wood')
            BEDS.append((45, -69, 66, -62, 'rough', 6.2))
    def S4(K):
        p = plot('S4'); s = ('brick', (.86, .82, .80), 0); old_house(K, p, bld(p, 'house'), s, W, '#2F4A63', SL, 5, upper=('siding', '#C8C2AC', .2)); shed_garage(K, p, bld(p, 'garage'), ('siding', '#C8C2AC', .3), W, SL, '#3F5A73', 5, (100, 60))
        with yard(K, 'S4'):
            pad(K, 115.4, -89.6, 118.6, -81.0); pad(K, 111.8, -89.6, 115.2, -82.0); flags(K, (107, -89.55), (107, -85.0), kind='brick', tint=(.8, .78, .76))
            with K.at(99.3, 0, -89.4): picket(K.F, 7.0, .85)
            with K.at(107.8, 0, -89.4): picket(K.F, 3.8, .85)
            BEDS.append((99.8, -89.0, 106.0, -85.0, 'garden', 6.0)); BEDS.append((108.0, -89.0, 111.4, -85.0, 'garden', 6.0)); mailbox(K, 111.5, -89.0, 180, '#5E7A6C'); line_post(K, (101, -70), (109.5, -70), WASH[2]); garden_shed(K, 119, -66.5, 180, '#51685A'); bin_round(K.F, 111.7, -79, 0)
            for i in range(5): x = 104.6 + i * 1.15; K.F.mat('plain', '#A2674C') if x > 0 else None; pot_plant(K.F, x if abs(x - 107) > .9 else x + 1.4, .47, -84.1, 1.5)
            with K.at(99.2, 0, -61.3): board_fence(K.M, 23.6, 1.1, tint=(.95, .9, .85)); K.box(0, 0, -.1, 23.6, 1.1, .05, 'wood')
    def S5(K):
        p = plot('S5'); s = ('shingle', '#A59F94', .0); old_house(K, p, bld(p, 'house'), s, '#5C6F68', '#8A5A33', G, 6); shed_garage(K, p, bld(p, 'garage'), ('board', '#8B857A', .55), '#5C6F68', ('zinc', (.7, .7, .7), .3), '#6E6558', 6, (110, 92))
        with yard(K, 'S5'):
            pad(K, 140.4, -89.6, 143.6, -81.0, tint=(.94, .93, .9)); pad(K, 136.8, -89.6, 140.2, -82.0, tint=(.92, .9, .86)); flags(K, (132, -89.55), (132, -85.0), kind='stone'); logs(K.F, 128.3, 130.6, -83.1 + .0, 1.0) if False else None
            with K.F.at(0, .47, 0): logs(K.F, 128.2, 130.8, -83.0, 1.0)
            K.F.mat('wood_old'); [K.F.tube([(134.2 + i * .12, .5, -82.9), (134.6 + i * .1, 2.6, -82.65)], .02, 6) for i in range(3)]; net_pile(K, 134.9, .47, -83.6); mailbox(K, 136.6, -89.1, 180); oil_tank(K, 127.0, -76, 90, '#5A6A70'); line_post(K, (126, -70), (134, -70.5), WASH[0][2:]); garden_shed(K, 145.4, -67, 180, '#7E776A', 2.6, 2.0)
            for i, (x, z, a) in enumerate(((146.0, -80, 10), (146.0, -78.6, 95), (146.1, -80, 40))): crate(K.F, x, .0 if i < 2 else .3, z, a, .7, .45, .3)
            with K.at(124.2, 0, -89.4): board_fence(K.M, 7.0, .7, tint=(.9, .9, .88))
            with K.at(124.2, 0, -61.3): board_fence(K.M, 23.6, 1.1, tint=(.85, .86, .86)); K.box(0, 0, -.1, 23.6, 1.1, .05, 'wood')
            BEDS.append((125, -88.8, 131, -85.2, 'rough', 6.0))
    def S3(K):
        p = plot('S3'); duplex(K, p, bld(p, 'house'), (('siding', '#B7AE8E', .28), W, '#5A6B4A'), (('siding', '#A9775F', .30), '#E6DFCF', '#2E3A45'), BR, 7)
        with yard(K, 'S3'):
            pad(K, 70.8, -89.6, 78.1, -82.6); pad(K, 88.8, -89.6, 96.2, -82.6, tint=(.95, .92, .87)); flags(K, (80, -89.55), (80, -84.4)); flags(K, (87, -89.55), (87, -84.4)); boxes(K, 5, 80.9, -84.6, 82.4, -83.0, .03); boxes(K, 4, 85.0, -84.4, 86.2, -83.0, .03); armchair(K, 84.0, .03, -84.6, 185, '#7B8468', 1.6)
            hedge_core(K, 81.0, -89.2, 86.0, -89.2, .9); mailbox(K, 79.0, -89.1, 180); mailbox(K, 88.1, -89.1, 180, '#6F7F6A'); wheel_bin(K.F, 71.5, -81.8, 0); wheel_bin(K.F, 95.6, -81.8, 0, '#4B4F55'); line_post(K, (72, -70.5), (81, -70.5), WASH[1]); line_post(K, (86, -70.5), (94, -70.5), WASH[2]); oil_tank(K, 97, -78, 90)
            with K.at(83.5, 0, -73.3, -90): board_fence(K.M, 11.5, 1.6); K.box(0, 0, -.1, 11.5, 1.6, .05, 'wood')
            with K.at(69.2, 0, -61.3): board_fence(K.M, 28.6, 1.1); K.box(0, 0, -.1, 28.6, 1.1, .05, 'wood')
            for_sale(K, 82.0, -88.6)
    # ---- the hill side: tidy bungalows
    def N1(K):
        p = plot('N1'); bungalow(K, p, bld(p, 'house'), ('render', '#DCD6C4', .12), W, '#2F5148', ('tile', (.72, .66, .64), .33), 11, wbox='#EDE8DA')
        with yard(K, 'N1'):
            pad(K, 23.7, -109.6, 31.2, -100.4, size=3.0); flags(K, (20, -108.2), (20, -100.45)); hedge_core(K, 12.4, -100.85, 19.2, -100.85); hedge_core(K, 20.8, -100.85, 23.3, -100.85); hedge_core(K, 12.5, -109.5, 12.5, -101.3); mailbox(K, 23.4, -101.5, 0); wheel_bin(K.F, 26.3, -111.5, 0); BEDS.append((14.6, -109.8, 17.4, -108.9, 'garden', 6.6)); garden_shed(K, 30, -121, 0); line_post(K, (14, -121), (22, -121), WASH[0][:3])
    def N2(K):
        p = plot('N2'); bungalow(K, p, bld(p, 'house'), ('siding', '#A8B8A4', .10), W, '#E3DFD2', G, 12, base=('brick', (.85, .8, .78), 0), shutters='#3E5548', hood='flat')
        with yard(K, 'N2'):
            pad(K, 45.7, -109.6, 53.2, -100.4, size=3.2, tint=(1, .97, .93)); flags(K, (42, -108.2), (42, -100.45), 1.1, kind='brick', tint=(.8, .77, .75)); hedge_core(K, 34.4, -100.85, 41.1, -100.85); hedge_core(K, 42.9, -100.85, 45.3, -100.85); mailbox(K, 45.4, -101.6, 0, '#4E6A5C'); wheel_bin(K.F, 48.4, -111.4, 0); BEDS.append((35.4, -109.8, 40.5, -108.8, 'garden', 6.6)); garden_shed(K, 52, -121, 0, '#8FA08C'); bird_bath(K, 37.5, -104.6)
    def N4(K):
        p = plot('N4'); bungalow(K, p, bld(p, 'house'), ('brick', (1.0, .9, .85), 0), W, '#7E2F2A', ('tile', (.60, .56, .56), .33), 13, wbox='#5E4A3C')
        with yard(K, 'N4'):
            pad(K, 97.7, -109.6, 105.2, -100.4, size=2.6); flags(K, (94, -108.2), (94, -100.45)); hedge_core(K, 86.4, -100.85, 93.2, -100.85, 1.1); hedge_core(K, 94.8, -100.85, 97.2, -100.85, 1.1); mailbox(K, 97.4, -101.6, 0); wheel_bin(K.F, 100.4, -111.4, 0, '#5A3E3A'); garden_shed(K, 104, -121, 0, '#7D6B55'); line_post(K, (88, -121), (96, -121), WASH[2]); BEDS.append((88.5, -109.8, 92, -108.9, 'garden', 6.4))
    def N5(K):
        p = plot('N5'); bungalow(K, p, bld(p, 'house'), ('siding', '#C4A67C', .22), '#EFE9DA', '#4A5C73', BR, 14, carport=True, hood='flat', style='sash')
        with yard(K, 'N5'):
            pad(K, 119.7, -109.6, 127.2, -100.4, size=2.4, tint=(.93, .91, .87)); flags(K, (116, -108.2), (116, -100.45)); mailbox(K, 119.4, -101.6, 0, '#A8A296'); wheel_bin(K.F, 109.2, -109, 90); bike(K.F, 112.4, -109.4, 0, '#3F6B5A', 8); garden_shed(K, 111, -121, 0, '#6F7F88')
            with K.at(108.3, 0, -100.8): picket(K.F, 7.0, .85, decay=.3, missing=.05)
            with K.at(116.8, 0, -100.8): picket(K.F, 2.5, .85, decay=.3)
    def N3(K):
        p = plot('N3'); duplex(K, p, bld(p, 'house'), (('render', '#D8CDB6', .2), W, '#36506A'), (('siding', '#8E9E94', .22), W, '#A0522F'), G, 9, base=('brick', (.95, .88, .84), 0))
        with yard(K, 'N3'):
            pad(K, 57.8, -109.3, 65.1, -100.4); pad(K, 75.8, -109.3, 83.1, -100.4, tint=(.94, .93, .9)); flags(K, (67, -107.8), (67, -100.45)); flags(K, (74, -107.8), (74, -100.45)); boxes(K, 6, 68.0, -109.2, 70.0, -107.7, .03); boxes(K, 4, 71.4, -109.2, 72.9, -107.8, .03); tv(K.F, 70.2, .03, -108.4, 15); armchair(K, 71.0, .03, -107.0, 10, '#6E5A6E'); hedge_core(K, 68, -100.85, 73, -100.85, .9); mailbox(K, 65.9, -101.5, 0); mailbox(K, 75.1, -101.5, 0, '#7C6A5A'); for_sale(K, 69.0, -102.4, 0); wheel_bin(K.F, 62.2, -110.3, 0); wheel_bin(K.F, 78.9, -110.3, 0, '#4B4F55'); line_post(K, (59, -121.5), (67, -121.5), WASH[1])
    for i, f in dict(S1=S1, S2=S2, S3=S3, S4=S4, S5=S5, N1=N1, N2=N2, N3=N3, N4=N4, N5=N5).items(): do(i, f, sum(map(ord, i)))
def for_sale(K, x, z, ry=180):
    with K.at(x, 0, z, ry): K.F.mat('siding', IVORY, decay=.2); K.F.box(-.05, -.3, -.05, .05, 1.9, .05, .008); K.F.box(-.05, 1.62, -.03, .85, 1.7, .03, .006); K.F.mat('plain', '#E9E5D8'); K.F.box(.12, .95, -.012, .82, 1.55, .012, .003); sign(K, 'for_sale', .47, 1.25, .014, h=.58); sign(K, 'for_sale', .47, 1.25, -.014, h=.58, ry=180)
def sign(K, name, x, y, z, h=None, w=None, ry=0, lit=0.0, tint=(1, 1, 1), rx=0):
    """A piece of the sign atlas, its middle at x, y, z in the current frame, facing +z. Size from height or width."""
    import signs; u0, v0, u1, v1, asp = signs.rect(name); hh = h or w / asp; ww = w or h * asp; S = K.S
    with S.at(x, y, z, ry, rx): S.mat('plain', tint, lit=lit); S.add([(-ww / 2, -hh / 2, 0), (ww / 2, -hh / 2, 0), (ww / 2, hh / 2, 0), (-ww / 2, hh / 2, 0)], [[0, 1, 2], [0, 2, 3]], (0, 0, 1), [(u0, v0), (u1, v0), (u1, v1), (u0, v1)])
def bird_bath(K, x, z): K.F.mat('concrete', (.9, .9, .87)); K.F.lathe([(.2, 0), (.2, .05), (.09, .1), (.07, .55), (.12, .62), (.3, .7), (.32, .76), (.28, .75), (.1, .7), (.0001, .69)], 16, x=x, z=z)
def net_pile(K, x, y, z):
    F = K.F; r = K.r; F.mat('fabric', '#3F6B62')
    for i in range(4): F.lathe([(.0001, y + .1 + i * .06), (.22 - i * .03, y + .09 + i * .06), (.34 - i * .05, y + .03 + i * .05), (.36 - i * .05, y + i * .05)], 9, x=x + r.uniform(-.1, .1), z=z + r.uniform(-.1, .1))
    F.mat('plain', '#D2742F'); [F.lathe([(.0001, y + .2), (.05, y + .22), (.07, y + .28), (.05, y + .34), (.0001, y + .36)], 8, x=x + r.uniform(-.3, .3), z=z + r.uniform(-.3, .3)) for _ in range(5)]
def hull(M, L=4.4, B=1.6, D=.75, tint='#E4E1D6', stripe='#2F5A78', inner='#B9C2BE'):
    """Small open boat along x, keel at y = 0."""
    n, m = 15, 9; O, I = [], []
    for i in range(n):
        t = i / (n - 1); b = B / 2 * (1 - max(0, (t - .45) / .55) ** 2.2) * (.86 + .14 * min(1, t * 4)); sh = D + .28 * max(0, (t - .3) / .7) ** 2; kl = .38 * max(0, (t - .72) / .28) ** 2; row, rin = [], []
        for j in range(m): a = j / (m - 1); y = kl + (sh - kl) * a ** 1.35; w = b * (math.sin(a * math.pi / 2) ** .62) if a > 0 else 0; row.append((-L / 2 + L * t, y, w)); rin.append((-L / 2 + .04 + (L - .1) * t, kl + .07 + (sh - kl - .06) * a ** 1.35, max(0, w - .03)))
        O.append(row); I.append(rin)
    O, I = np.array(O), np.array(I)
    for sg in (1, -1):
        for G, fl, c in ((O, False, tint), (I, True, inner)):
            Q = G * np.array([1, 1, sg]); M.mat('plain', c, decay=.18); M.grid(Q[:, ::(1 if (sg > 0) != fl else -1)].transpose(1, 0, 2)); k = M.N[-1]; o = unit(np.stack([Q[..., 0] * 0, -np.ones(Q.shape[:2]) * .4, Q[..., 2] * 0 + sg], 2)).transpose(1, 0, 2).reshape(-1, 3) * (-1 if fl else 1)
            if sg and (k * o[:len(k)]).sum() < 0: M.N[-1] = -k; M.T[-1] = M.T[-1][:, ::-1]
        M.mat('plain', stripe, decay=.1); g = O[:, -1] * [1, 1, sg]; M.tube(list(g), .028, 6)
    M.mat('plain', tint, decay=.2); t = O[0]; M.poly([tuple(q) for q in (t * [1, 1, 1])[::-1]] + [tuple(q) for q in (t * [1, 1, -1])[1:]]) ; M.poly(([tuple(q) for q in (t * [1, 1, 1])[::-1]] + [tuple(q) for q in (t * [1, 1, -1])[1:]])[::-1])
    M.mat('wood_old', (.95, .9, .82)); [M.box(-L / 2 + L * q - .13, D * .55, -B * .43, -L / 2 + L * q + .13, D * .55 + .03, B * .43, .005) for q in (.12, .42, .66)]
def boat_on_trailer(K, ry=90):
    M = K.M
    with K.at(0, 0, 0, ry):
        M.mat('zinc', (.75, .76, .77), decay=.35); [M.beam((-2.0, .48, s * .5), (1.2, .48, s * .5), .06, .08, .006) for s in (-1, 1)]; [M.beam((1.2, .48, s * .5), (2.9, .46, 0), .06, .08, .006) for s in (-1, 1)]; [M.beam((x, .52, -.55), (x, .52, .55), .05, .06, .005) for x in (-1.8, -.4, .9)]; M.tube([(2.9, .46, 0), (3.1, .46, 0)], .035, 8); M.mat('steel'); M.tube([(2.6, .0, .18), (2.6, .8, .18)], .022, 7); M.beam((-.5, .36, -.85), (-.5, .36, .85), .05, .05, .005)
        for s in (-1, 1):
            with M.at(-.5, .29, s * .82, rx=90): M.mat('rubber'); M.lathe([(.17, -.07), (.26, -.075), (.285, -.05), (.285, .05), (.26, .075), (.17, .07)], 18); M.mat('zinc', (.8, .8, .8), decay=.3); M.lathe([(.17, .055), (.12, .02), (.0001, .03)], 14); M.lathe([(.0001, -.03), (.12, -.02), (.17, -.055)], 14)
            M.mat('plain', '#5B6063', decay=.4); A = np.linspace(.2, math.pi - .2, 7); M.grid(np.array([[(-.5 + .36 * math.cos(a), .29 + .36 * math.sin(a), z) for a in A[::-1]] for z in (s * .82 + .11, s * .82 - .11)])); M.grid(np.array([[(-.5 + .36 * math.cos(a), .29 + .355 * math.sin(a), z) for a in A] for z in (s * .82 + .11, s * .82 - .11)]))
        with M.at(-.1, .55, 0): hull(M, 4.3, 1.6, .7)
        K.box(-2.3, .3, -.85, 2.2, 1.5, .85, 'metal')
