"""Along the roads: poles and wires, lamps, signs, manholes, drains, guardrails, hydrants, meters, the railway, and the invisible edges of the world."""
from front import *
import ground as GR
from coast import outn
def H_(x, z):
    """Height of whatever one stands on at a point: road, sidewalk, plot or slope."""
    q = np.array([[x, z]], float); y, d, i = road_height(q)
    if d[0] <= 0: return float(y[0])
    r = ROADS[ORDER[int(i[0])]]; w = {'harbor_road': 2, 'market_street': 2.5, 'caulkers_row': 1.8}.get(r.id, 1.8 if r.id in ('railside', 'customs_hill') else 0); s, l = r.project(q)
    if d[0] <= w and not (r.id == 'railside' and l[0] < 0) and not (r.id == 'customs_hill' and l[0] > 0): return float(y[0]) + CURB + .02 * float(d[0])
    p = plot_of(q); 
    if p[0]: return float(plot(str(p[0]))['floor'])
    return float(free_height(q)[0])
def tilt(x, z, e=.25):
    y = lambda a, b: float(road_height(np.array([[a, b]], float))[0][0]); return math.degrees(-math.atan((y(x, z + e) - y(x, z - e)) / 2 / e)), math.degrees(math.atan((y(x + e, z) - y(x - e, z)) / 2 / e)), y(x, z)

# ---------- poles
def pole_mesh():
    """Tarred pole with two crossarms, insulators, climbing irons; wires leave along local x."""
    M = Mesh(5); M.mat('wood_dark', (.95, .92, .88)); M.lathe([(.165, -.4), (.16, .3), (.14, 4), (.115, 9.35), (.08, 9.45), (.0001, 9.47)], 10)
    for y, w in ((8.85, 1.25), (8.05, .95)):
        M.mat('wood_old', (.8, .78, .75)); M.box(.10, y - .06, -w, .19, y + .06, w, .008); M.mat('steel', (.45, .45, .45), decay=.6); [M.beam((.145, y - .03, s * w * .62), (.12, y - .55, 0), .03, .008, .001) for s in (-1, 1)]
        for z in (-w + .1, -w * .45, w * .45, w - .1): M.mat('steel', decay=.5); M.cyl(.010, y + .06, y + .14, 6, .145, z); M.mat('plain', '#5C7F77' if y > 8.5 else '#8C8F86'); M.lathe([(.032, y + .12), (.045, y + .15), (.03, y + .18), (.04, y + .21), (.022, y + .25), (.0001, y + .255)], 9, x=.145, z=z)
    M.mat('steel', decay=.8); [M.tube([(s * .13, y, 0), (s * .27, y, 0), (s * .27, y + .03, 0)], .008, 5) for k, y in enumerate(np.arange(2.6, 7.6, .42)) for s in ((1,) if k % 2 else (-1,))]; M.mat('zinc', decay=.4); M.box(-.05, 1.55, .13, .05, 1.8, .15, .003); M.mat('steel', (.6, .6, .6), decay=.5); M.lathe([(.15, 6.4), (.155, 6.42), (.155, 6.5), (.15, 6.52)], 12)
    return M
POLES = [('h', [(x, 12.35) for x in (-214, -176, -137, -97, -53.2, -16.5, 37.4, 77.5, 117.5, 143, 163)], 0), ('m', [(-67.6, z) for z in (2, -13.8, -45.8, -62, -88.6)], 90), ('c', [(x, -99.13) for x in (-103, -83.6, -41, -1.2, 33.4, 56.6, 85.6, 107.6, 129.2, 163)], 0), ('r', [(x, -205.4) for x in (-146, -108, -68, -28, 12, 52, 92, 130, 164)], 0)]
# poles that carry a lamp: every one on Harbor Road, two of three in the residential street, by the lot gates on Railside
LIT = dict(h=(-214, -176, -137, -97, -53.2, -16.5, 37.4, 77.5, 117.5, 143), m=(-13.8, -45.8, -88.6), c=(-83.6, -41, -1.2, 33.4, 85.6, 107.6, 163), r=(-108, -68, -28, 52, 92, 130, 164))
WIRES_AT = [(8.85 + .25, -1.15), (8.85 + .25, .56), (8.85 + .25, 1.15), (8.05 + .25, -.43), (8.05 + .25, .85), (6.45, 0.0)]
def poles(out):
    inst = []; K = Kit(61); W_ = Mesh(2); W_.mat('rubber', (.8, .8, .8)); lamps = Kit(62); r = random.Random(3); top = {}
    for line, pts, ry in POLES:
        P3 = [(x, H_(x, z), z) for x, z in pts]; top[line] = P3
        for i, (x, y, z) in enumerate(P3):
            a = ry; inst.append([x, y, z, a + r.uniform(-1.5, 1.5), 1.0, r.uniform(-1, 1), r.uniform(-1, 1)]); K.col.append([x, y + 2.5, z, .32, 5, .32, 0, 'wood'])
            if x in LIT[line] if line != 'm' else z in LIT[line]: street_lamp(lamps, x, z, {'h': 0, 'm': 90, 'c': 0, 'r': 0}[line], 7.6, 2.0, y, wood=True, order=min(.9, .15 + (x + 220) / 700))
            if line == 'h' and i in (2, 5, 8) or line in 'cr' and i in (3, 6) or line == 'm' and i == 2:  # transformer
                with K.at(x, y, z, a): M = K.M; M.mat('plain', '#7C868A', decay=.5); M.lathe([(.26, 6.75), (.27, 6.8), (.27, 7.55), (.28, 7.58), (.24, 7.66), (.0001, 7.7)], 16, x=-.02, z=.46); M.mat('steel', decay=.5); M.box(-.06, 7.0, .10, .06, 7.08, .22, .004); M.box(-.06, 7.4, .10, .06, 7.48, .22, .004); [M.box(-.29 + q * .06, 6.9, .30, -.27 + q * .06, 7.5, .62, .002) for q in (0, 9)]; M.mat('plain', '#8A5A44'); [M.lathe([(.03, 7.66), (.045, 7.72), (.03, 7.78), (.04, 7.84), (.015, 7.9)], 8, x=-.1 + q * .16, z=.46) for q in range(2)]; wire(W_, [(x, y + 7.9, z + .4), (x + .1, y + 8.4, z + .3), (x + .145, y + 8.9, z + .5)], .008) if ry == 0 else None
        for (a, b) in zip(P3, P3[1:]):
            d = unit(np.array([b[0] - a[0], 0, b[2] - a[2]])); s = np.array([-d[2], 0, d[0]]); L = math.dist(a, b)
            for k, (h, o) in enumerate(WIRES_AT):
                A, B = np.array(a) + (0, h, 0) + s * o + d * .145, np.array(b) + (0, h, 0) + s * o + d * .145; wire(W_, sag(A, B, L * (.016 if k < 5 else .022) + r.uniform(0, .15), 11), .0095 if k < 5 else .019)
    j = lambda a, b, ks=((8.3, 8.3), (6.45, 6.45)): [wire(W_, sag((a[0], a[1] + p, a[2]), (b[0], b[1] + q, b[2]), math.dist(a, b) * .02, 9), .011) for p, q in ks]
    j(top['h'][4], top['m'][0]); j(top['m'][-1], top['c'][1]); j(top['c'][-1], top['h'][-1]) if False else None
    # a wire to every building in use, a cut stub at the dead ones
    def drop(line, to, h=6.6): 
        a = min(top[line], key=lambda q: math.hypot(q[0] - to[0], q[2] - to[2])); A = (a[0], a[1] + h, a[2]); wire(W_, sag(A, to, math.dist(A, to) * .035, 9), .010); W_.lathe([(.0001, -.03), (.03, -.02), (.03, .03), (.0001, .04)], 7, x=to[0], z=to[2]) if False else None
    e = {'N': 3.2, 'S': 5.1}
    for p in P['plots']:
        for b in p['buildings'][:1]:
            x, z = b['center']; w, d = b['size'][:2]; f = p['floor']; i = p['id']
            if i in ('N1', 'N2', 'N4', 'N5'): drop('c', (x - w / 2 + .6, f + 2.9, z + d / 2 + .3))
            elif i == 'N3': [drop('c', (x + q, f + 5.0, z + d / 2 + .25)) for q in (-6, 6)]
            elif i in ('S1', 'S2', 'S4', 'S5'): drop('c', (x + 2.2, f + 6.3, z - d / 2 - .3))
            elif i == 'S3': [drop('c', (x + q, f + 5.0, z - d / 2 - .25)) for q in (-6, 6)]
            elif i == 'H1': drop('c', (x + 9, f + 2.7, z + d / 2))
            elif i in ('I2', 'I3', 'I5'): drop('r', (x - w / 2 + 1, f + b['size'][2] - .5, z - d / 2 - .1))
            elif i == 'I6': [drop('r', (q['center'][0] - 1.6, f + 3.1, q['center'][1] - .9)) for q in p['buildings']]
            elif i in ('D1', 'B1', 'B3', 'C1'): drop('h', (x + w / 2 - .5 if i != 'C1' else x + 5, f + b['size'][2] - .4, z + d / 2 + .05))
            elif i in ('C2', 'C3', 'C4', 'C5'): drop('m', (x + w / 2, f + b['size'][2] - .8, z))
            elif i == 'A2': drop('h', (x - 3.6, f + 3.1, z - 2.6))
            elif i == 'A4': drop('h', (x + 1.4, f + 3.2, z - 1.0))
            elif i == 'A1': drop('h', (-7.0, 4.9, -.1))
    out.append(('pole', pole_mesh(), 'town_solid', dict(bake='poles', inst=[[round(v, 3) for v in q] for q in inst], cell=80))); out.append(('wires', W_, 'town_wire', dict(shadow=0, lod_bias=8, vis_end=260))); K.emit(out, 'pole_things', 110); lamps.emit(out, 'pole_lamps', 110)

# ---------- things in the road
def manhole():
    M = Mesh(3); M.mat('steel', (.36, .35, .34), decay=.45); M.lathe([(.36, -.03), (.36, .003), (.315, .003), (.31, -.004)], 26); M.lathe([(.308, -.004), (.306, .001), (.0001, .001)], 26)
    for i in range(-4, 5):
        for j in range(-4, 5):
            if i * i + j * j < 17: M.box(i * .064 - .018, 0, j * .064 - .018, i * .064 + .018, .006, j * .064 + .018, .003, 'xXYzZ')
    M.mat('plain', '#0E0E0D'); M.box(-.02, .0, .235, .02, .0022, .255, 0, 'Y'); return M
def drain():
    M = Mesh(4); M.mat('steel', (.34, .33, .32), decay=.5); [M.box(*q, .004, 'xXYzZ') for q in ((-.26, -.05, -.19, .26, .004, -.155), (-.26, -.05, .155, .26, .004, .19), (-.26, -.05, -.155, -.225, .004, .155), (.225, -.05, -.155, .26, .004, .155))]; M.V[:] = [v + (0, .010, 0) for v in M.V]; [M.box(-.225 + i * .05, -.05, -.155, -.225 + i * .05 + .026, .010, .155, .003, 'xXY') for i in range(9)]; M.mat('plain', '#0B0C0B'); M.box(-.225, -.05, -.155, .225, .0035, .155, 0, 'Y'); return M
def hydrant():
    """Red paint over cast iron. It is gone where wrenches, dogs and salt get at it: caps, rims, the foot; rust runs down below the outlets."""
    M = Mesh(6); RED = '#B5452E'
    M.mat('sheet', RED, decay=.62); M.lathe([(.16, 0), (.16, .03), (.115, .04)], 18)
    ys = np.linspace(.04, .46, 13); M.mat('sheet', RED, decay=.10); M.lathe([(.11 - .005 * (y - .04) / .42, y) for y in ys], 48)
    V, C = M.V[-1], M.C[-1]; a = np.degrees(np.arctan2(V[:, 2], V[:, 0])); run = np.zeros(len(V))
    for c, w, L in ((90, 15, .30), (-90, 15, .22), (0, 17, .26), (180, 9, .10)): d = np.abs((a - c + 180) % 360 - 180); run = np.maximum(run, np.clip(1 - d / w, 0, 1) ** .7 * np.clip(1 - (.33 - V[:, 1]) / L, 0, 1) * (V[:, 1] < .34))
    run = np.maximum(run, .55 * np.clip((.12 - V[:, 1]) / .08, 0, 1)); C[:, :3] = C[:, :3] * (1 - run[:, None] * .75) + np.array([.36, .20, .12]) * run[:, None] * .75
    M.mat('sheet', RED, decay=.50); M.lathe([(.105, .455), (.13, .47), (.13, .51), (.115, .52)], 18)
    M.mat('sheet', RED, decay=.12); M.lathe([(.115, .52), (.112, .56), (.10, .62), (.075, .665), (.05, .69)], 18); M.mat('sheet', RED, decay=.66); M.lathe([(.05, .69), (.03, .70), (.03, .74), (.0001, .74)], 5)
    for ry, R, L in ((0, .052, .16), (90, .066, .17), (180, .052, .16)):
        with M.at(0, .36, 0, ry, 90): M.mat('sheet', RED, decay=.16); M.lathe([(R, .08), (R, L - .02)], 14); M.mat('sheet', RED, decay=.46); M.lathe([(R, L - .02), (R * 1.2, L - .015), (R * 1.2, L + .018), (R * .5, L + .024)], 14); M.mat('sheet', RED, decay=.7); M.lathe([(R * .5, L + .024), (R * .42, L + .05), (.0001, L + .05)], 5)
    M.mat('steel', decay=.6); [M.box(.138 * math.cos(a) - .012, .03, .138 * math.sin(a) - .012, .138 * math.cos(a) + .012, .05, .138 * math.sin(a) + .012, .002) for a in np.linspace(0, 6.28, 7)[:-1]]; return M
def meter():
    M = Mesh(7); M.mat('zinc', (.62, .64, .65), decay=.35); M.lathe([(.05, 0), (.05, .02), (.027, .03), (.025, 1.05), (.04, 1.07)], 9); M.mat('plain', '#5E6A6E', decay=.3); M.extrude([(-.085, 1.06), (.085, 1.06), (.095, 1.26), (.07, 1.36), (0, 1.40), (-.07, 1.36), (-.095, 1.26)], -.05, .05, .01); M.mat('plain', '#D9D4C6'); M.box(-.06, 1.22, .05, .06, 1.33, .053, .001); M.mat('plain', '#A5342B'); M.box(-.05, 1.24, .053, -.01, 1.29, .054, .0005); M.mat('steel'); M.box(-.02, 1.12, .05, .02, 1.15, .06, .002); return M
def surface_things(out):
    r = random.Random(9); mh, dr, hy, mt = [], [], [], []
    def on(lst, x, z, ry=0, up=0): a, b, y = tilt(x, z); lst.append([round(v, 3) for v in (x, y + up, z, ry, 1.0, *(a, b))]) if ry == 0 else lst.append([round(v, 3) for v in (x, y + up, z, ry, 1.0, -b if ry == 90 else a, a if ry == 90 else b)])
    [on(mh, x, z) for x, z in ((-52.2, 15.4), (-9.4, 18.6), (4.3, 15.2), (31.5, 18.9), (79, 15.3), (128, 18.7), (-101, 15.4), (-146, 18.8), (-61.2, -14), (-60.7, -48), (-61.4, -79), (-24, -94.2), (17.6, -95.8), (49, -94.1), (91, -95.9), (135, -94.3), (-90, -201.4), (-10, -198.8), (66, -201.2))]
    for rid, step in (('harbor_road', 27), ('caulkers_row', 31), ('market_street', 24), ('railside', 40)):
        R_ = ROADS[rid]; q = 16.0
        while q < R_.length - 8:
            for sg in (-1, 1):
                if rid == 'railside' and sg < 0: continue
                qq = q + (6 if sg > 0 else 0); p = R_.at(np.array([qq]), np.array([sg * (R_.half(np.array([qq]))[0] - .22)]))[0]; near = min(d for d in (np.abs(ROADS[o].project(p[None])[1][0]) - ROADS[o].width / 2 for o in ORDER if o != rid))
                if near > 5: on(dr, p[0], p[1], 90 if rid == 'market_street' else 0, -.003)
            q += step
    [hy.append([x, H_(x, z), z, a, 1]) for x, z, a in ((-19.6, 12.4, 0), (52.5, 12.4, 0), (140, 12.4, 0), (-109, 12.4, 0), (-56.6, -31.3, -90), (-67.6, -76, 90), (10.2, -90.82, 180), (99.6, -90.84, 180), (-42, -90.82, 180), (30, -195.30, 180))]
    [mt.append([-67.45, H_(-67.45, z), z, 90, 1]) for z in np.arange(-22, -86, -6.1) if abs(z + 45.8) > 1.2 and abs(z + 62) > 1.2]
    for nm, m, l in (('manhole', manhole(), mh), ('drain', drain(), dr), ('hydrant', hydrant(), hy), ('meter', meter(), mt)): out.append((nm, m, 'town_solid', dict(bake='bits', inst=[[round(float(v), 3) for v in q] for q in l], cell=40, vis_end=75, shadow=0)))
    K = Kit(1); [K.col.append([q[0], q[1] + .37, q[2], .26, .74, .26, 0, 'metal']) for q in hy]; [K.col.append([q[0], q[1] + .7, q[2], .1, 1.4, .1, 0, 'metal']) for q in mt]; return K

# ---------- guardrails
def guard(M, K, R_, q0, q1, lat, post=3.8, back=0):
    """W-beam on posts along a road, bent with it. lat: offset of its face, right positive."""
    n = max(2, int((q1 - q0) / 1.9)); q = np.linspace(q0, q1, n + 1); X = R_.at(q, np.full(n + 1, lat)); D = R_.dir(q); s = -np.sign(lat); Y = np.array([float(R_.surf(np.array([a]), np.array([np.sign(lat) * R_.half(np.array([a]))[0]]))[0]) for a in q]); ends = smooth(np.minimum(q - q0, q1 - q) / 3.0) if q1 - q0 > 8 else np.ones(n + 1); Y = Y - .55 * (1 - ends); N_ = np.stack([-D[:, 1], D[:, 0]], 1) * s  # toward the road
    pr = [(.035, .40), (.0, .44), (.0, .475), (.085, .52), (.085, .56), (.0, .61), (.085, .66), (.085, .70), (.0, .745), (.0, .78), (.035, .82)]; pr = [(a if 0 else .085 - a, b) for a, b in pr]; G_ = np.array([[(X[i][0] + N_[i][0] * o, Y[i] + h, X[i][1] + N_[i][1] * o) for i in range(n + 1)] for o, h in pr]); UV = np.array([[(q[i], h) for i in range(n + 1)] for o, h in pr]) / 1.5
    M.mat('zinc', (.72, .73, .73), decay=.42); fl = s > 0
    for f in (fl, not fl): M.grid(G_ + (0 if f == fl else np.stack([-np.broadcast_to(N_[None, :, 0], G_.shape[:2]), np.zeros(G_.shape[:2]), -np.broadcast_to(N_[None, :, 1], G_.shape[:2])], 2) * .004), UV, flip=f, smooth=True)
    a = M.N[-2]; c = np.concatenate([N_] * len(pr)); 
    if (a[:, 0] * c[:, 0] + a[:, 2] * c[:, 1]).mean() < 0: 
        for k in (-1, -2): M.N[k] = -M.N[k]; M.T[k] = M.T[k][:, ::-1]
    for i in range(0, n + 1, 2):
        if ends[i] < .5: continue
        ry = math.degrees(math.atan2(-D[i][1], D[i][0])); x, z = X[i] - N_[i] * .10
        with M.at(x, Y[i], z, ry): M.mat('wood_old', (.78, .76, .72)); M.box(-.08, -.5, -.09, .08, .84, .09, .01, 'xXYzZ'); M.mat('plain', '#C9A23A' if i % 4 == 0 else '#D9D4C6'); M.box(-.05, .845, -.03, .05, .90, .03, .003)
    for i in range(n): m = (X[i] + X[i + 1]) / 2; d = X[i + 1] - X[i]; K.col.append([round(float(m[0]), 3), round(float(Y[i] + Y[i + 1]) / 2 + .45, 3), round(float(m[1]), 3), round(float(np.linalg.norm(d)) + .05, 3), .9, .14, round(math.degrees(math.atan2(-d[1], d[0])), 2), 'metal'])
def rails(out):
    K = Kit(5); R_ = ROADS['ropewalk_bends']; M = K.M
    q = np.linspace(4, R_.length - 6, 200); D = R_.dir(q); turn = np.gradient(np.unwrap(np.arctan2(D[:, 1], D[:, 0])), q); bend = np.abs(turn) > 1 / 90
    i = 0
    while i < len(q):
        if not bend[i]: i += 1; continue
        k = i
        while k + 1 < len(q) and bend[k + 1] and np.sign(turn[k + 1]) == np.sign(turn[i]): k += 1
        side = -np.sign(turn[i]); a, b = max(3.0, q[i] - 9), min(R_.length - 9, q[k] + 9); guard(M, K, R_, a, b, side * (3.5 + .75)); i = k + 1
    C = ROADS['customs_hill']; guard(M, K, C, 9.0, 204.0, 3.5 + .7); K.emit(out, 'guardrails', 60)
def signpost(K, x, z, ry, name, h=2.3, size=.76, two=None, back='#7F8688'):
    """Sign on a steel post. ry: the way it looks."""
    y = H_(x, z)
    with K.at(x, y, z, ry):
        K.M.mat('zinc', (.72, .73, .73), decay=.35); K.M.box(-.03, -.3, -.03, .03, h + size / 2 + .05, .0, .004); a = signs.L[name][0] / signs.L[name][1]; sign(K, name, 0, h, .012, h=size); K.S.mat('plain', (.45, .46, .46)); sign(K, name, 0, h, .004, h=size, ry=180, tint=(.30, .31, .31)); K.box(-.04, 0, -.04, .04, h, .04, 'metal')
        if two: sign(K, two, 0, h - size / 2 - .22, .012, h=.36); sign(K, two, 0, h - size / 2 - .22, .004, h=.36, ry=180, tint=(.3, .31, .31))
def corner(K, x, z, a, b, ry):
    """Two street names on one post."""
    y = H_(x, z)
    with K.at(x, y, z): K.M.mat('zinc', (.7, .71, .71), decay=.35); K.M.cyl(.032, -.3, 3.05, 9); K.M.lathe([(.045, 3.05), (.045, 3.09), (.0001, 3.13)], 9); K.box(-.04, 0, -.04, .04, 3, .04, 'metal')
    for n, h, r in ((a, 2.92, ry), (b, 2.66, ry + 90)):
        with K.at(x, y + h, z, r): w = signs.L['street_' + n][0]; K.M.mat('plain', '#2B4C45'); K.M.box(-w / 2 * .98, -.105, -.006, w / 2 * .98, .105, .006, .001); sign(K, 'street_' + n, 0, 0, .009, h=.22); sign(K, 'street_' + n, 0, 0, -.009, h=.22, ry=180)
def road_signs(K):
    corner(K, -55.9, 12.5, 'harbor', 'market', 0); corner(K, -57.2, -99.4, 'caulkers', 'market', 0); corner(K, 165.6, -99.5, 'caulkers', 'customs', 0); corner(K, 165.4, 12.4, 'harbor', 'customs', 0); corner(K, 165.7, -195.3, 'railside', 'customs', 0); corner(K, -88.5, 22.9, 'harbor', 'slip', 0); corner(K, -194.6, 12.6, 'harbor', 'ropewalk', 0) if False else None
    signpost(K, -67.4, 9.6, 180, 'stop') if False else None
    signpost(K, -66.9, 11.9, 180, 'stop'); signpost(K, 165.3, 9.4, 180, 'stop'); signpost(K, 158.6, -195.2, -90, 'stop'); signpost(K, 163.6, -90.4, -90, 'stop')
    signpost(K, 44.8, 12.3, 90, 'speed'); signpost(K, -72.5, 22.6, -90, 'speed'); signpost(K, -8.0, -91.0, -90, 'speed'); signpost(K, 174.6, -30, 0, 'hill') ; signpost(K, 165.4, -178, 180, 'hill'); signpost(K, -91.4, 25.2, 0, 'rough'); signpost(K, -191.2, 23.8, 0, 'rough'); signpost(K, -194.8, 2, 0, 'curve', two=None); signpost(K, -144.5, -205.2, 90, 'curve')
    for x, z, ry in ((-203.4, -186, 90), (-203.5, -168, 80), (-145.2, -104, -100), (-145.0, -92, -90), (-195.2, -50, 100), (-196.0, -34, 90)): signpost(K, x, z, ry, 'chevron', 1.3, .62)
    signpost(K, 176.5, -192.6, -90, 'gravel', 1.7, .4); signpost(K, 53.0, 22.9, 180, 'tax', 1.5, .4); signpost(K, 86.0, 22.9, 180, 'noparking', 1.9, .55)

def railway(K):
    """One track behind Railside, used twice a week."""
    M, F = K.M, K.F; r = K.r; y = track_y(100.); st = np.unique(np.concatenate([np.arange(-221, 222, 13.), np.arange(88, 113, 1.0)]))
    for a, b in zip(st, st[1:]):
        ya, yb = track_y(a), track_y(b)
        for s in (-.7175, .7175): M.mat('steel', (.48, .44, .41), decay=.55); M.beam((a, ya - .06, -209 + s), (b, yb - .06, -209 + s), .068, .06, .006); M.beam((a, ya - .105, -209 + s), (b, yb - .105, -209 + s), .02, .04, 0); M.mat('steel', (.8, .8, .8)); M.quad((a, ya - .0285, -209 + s + .024), (b, yb - .0285, -209 + s + .024), (b, yb - .0285, -209 + s - .024), (a, ya - .0285, -209 + s - .024))
    xs = np.arange(-221, 222, 3.4); xs = xs[(xs < 96.5) | (xs > 103.5)]; off = np.array([2.75, 2.1, 1.45, 0, -1.45, -2.1, -2.75])
    for part in (xs[xs < 100], xs[xs > 100]):
        z_ = -209 + off[:, None] + (GR.noise(np.stack([np.tile(part, 7), np.repeat(off, len(part)) * 3], 1), 2.2, 9).reshape(7, -1) - .5) * .35 * (np.abs(off)[:, None] > 1.5); X_ = np.tile(part, (7, 1)); g_ = free_height(np.stack([X_.ravel(), z_.ravel()], 1)).reshape(7, -1); ty = np.array([track_y(v) for v in part]) - .14
        Y_ = np.where(np.abs(off)[:, None] > 2.5, g_ - .06, np.where(np.abs(off)[:, None] > 1.8, np.maximum((g_ + ty) / 2, g_ - .02), np.maximum(ty, g_ - .04))); M.mat('concrete_old', (.52, .50, .48)); M.grid(np.stack([X_, Y_, z_], 2), np.stack([X_, z_], 2) / 1.1)
    for x in (96.5, 103.8): signpost(K, x, -205.6 if x > 100 else -212.4, 180 if x > 100 else 0, 'noparking', 2.0, .5) if False else None
    M.mat('wood_dark', (.9, .88, .85)); [M.box(98, y - .10, z0, 102.2, y - .02, z1, .008) for z0, z1 in ((-210.6, -209.80), (-209.6, -208.4), (-208.2, -207.4))]
def sleeper(): M = Mesh(8); M.mat('wood_dark', (.95, .92, .88)); M.box(-.13, -.20, -1.3, .13, -.055, 1.3, .015, 'xXYzZ'); M.mat('steel', decay=.8); [M.box(-.10, -.055, s - .09, .10, -.04, s + .09, .003, 'xXYzZ') for s in (-.7175, .7175)]; return M
def border(K):
    """Where the world stops: nobody falls into the harbor and nobody walks off the map."""
    for e in P['sea']['edges']:
        if e['kind'] != 'quay': continue
        Q_ = [np.array(p, float) for p in e['points']]
        for a, b in zip(Q_, Q_[1:]): d = b - a; n = outn(a, b); m = (a + b) / 2 - n * .06; K.col.append([m[0], .6, m[1], float(np.linalg.norm(d)), 1.7, .12, math.degrees(math.atan2(-d[1], d[0])), 'metal'])
    for x, z, w, d in ((0, -252.5, 470, 1), (-226, -105, 1, 300), (226, -105, 1, 300), (112, 40, 140, 1), (182.5, 60, 1, 60), (-205, 60, 1, 50)): K.col.append([x, 12, z, w, 34, d, 0, 'rock'])
def hill_lamps(out):
    """Steel lamps where no pole line runs: up Customs Hill, at the bends and down Slip Lane."""
    K = Kit(63)
    for rid, qs in (('customs_hill', (34, 74, 118, 164)), ('ropewalk_bends', (22, 118, 214)), ('slip_lane', (18, 74))):
        R_ = ROADS[rid]
        for q in qs:
            sg = -1 if rid != 'slip_lane' else 1; lat = sg * (float(R_.half(np.array([q]))[0]) + 1.15); x, z = R_.at(np.array([q]), np.array([lat]))[0]; d = R_.dir(np.array([q]))[0]; n = np.array([-d[1], d[0]]) * -sg
            street_lamp(K, float(x), float(z), math.degrees(math.atan2(n[0], n[1])), 7.8, 1.5, H_(float(x), float(z)), order=.2 + .3 * q / 220)
    # the poles stand 54 m apart in front of the garage: one steel lamp on the sea side fills the dark there, and two more where the gas station and the bend leave gaps
    R_ = ROADS['harbor_road']; Q = np.arange(0, 480, .5); X = R_.at(Q, np.zeros(len(Q)))
    for x0 in (11.5, 57.5, 98.5):
        q = float(Q[np.argmin(np.abs(X[:, 0] - x0))]); lat = float(R_.half(np.array([q]))[0]) + 1.15; x, z = R_.at(np.array([q]), np.array([lat]))[0]; x1, z1 = R_.at(np.array([q]), np.array([-lat]))[0]
        if z1 > z: x, z = x1, z1
        street_lamp(K, float(x), float(z), 180, 7.4, 1.5, H_(float(x), float(z)), order=.3)
    K.emit(out, 'hill_lamps', 90)
def build(out):
    hill_lamps(out); K = surface_things(out); road_signs(K); railway(K); border(K); poles(out); rails(out); K.emit(out, 'street', 80); out.append(('sleeper', sleeper(), 'town_solid', dict(shadow=0, bake='track', inst=[[round(-220.6 + i * .68, 2), round(track_y(-220.6 + i * .68), 3), -209, .0, 1.0] for i in range(648) if not 97.5 < -220.6 + i * .68 < 102.5], cell=60, vis_end=90)))
