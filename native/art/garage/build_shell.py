"""The building: slab, brick, cladding, frame, roof, windows, shutter, doors, office, services.   blender --background --python build_shell.py"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *; from plan import *
FRAME_C, GIRT_C, SHUT_C, CREAM = '#6f8f80', '#8a8f8c', '#5f7f90', '#cfc6ae'
total = 0
def out(o, n): global total; total += export(o, f'{OUT}/shell/{n}.glb')

# ---------------------------------------------------------------- floor
def floor():
    reset(); b = B('floor', 1); xs = [-XI - .035, FRAMES[1], FRAMES[2], FRAMES[3], XI + .035]; g = .005
    def slab(x0, x1, y0, y1, dy=0.):
        w, h = x1 - x0 - 2 * g, y1 - y0 - 2 * g; cx, cy = (x0 + x1) / 2, (y0 + y1) / 2; bm = bmesh.new(); vs = [bm.verts.new((cx + a * w / 2, cy + c * h / 2, z)) for z in (-.12, 0) for c in (-1, 1) for a in (-1, 1)]
        for f in ((4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5)): bm.faces.new([vs[i] for i in f])
        bm.normal_update(); top = [e for e in bm.edges if all(v.co.z > -.01 for v in e.verts)]; bv = bmesh.ops.bevel(bm, geom=top, offset=.006, segments=2, profile=.5, affect='EDGES')['faces']; bm.normal_update()
        vs = [v.co.copy() for v in bm.verts]; fs = [[v.index for v in f.verts] for f in bm.faces]; bm.verts.index_update(); fs = [[v.index for v in f.verts] for f in bm.faces]; b.raw(vs, fs, [(v.co.x, v.co.y) if abs(f.normal.z) > .3 else (v.co.x + v.co.y, v.co.z) for f in bm.faces for v in f.verts], 'concrete_floor', None); bm.free()
    ys = [GUTTER[1], 0.0, 4.85]
    for i in range(4):
        for y0, y1 in zip(ys, ys[1:]): slab(xs[i], xs[i + 1], y0, y1)
        slab(xs[i], xs[i + 1], -4.86, GUTTER[0])
    slab(FRAMES[3], XI + .035, *GUTTER)
    for c, w in SHUT: slab(c - w / 2 - .02, c + w / 2 + .02, -5.02, -4.86)
    slab(DOOR[0] - .47, DOOR[0] + .47, -5.02, -4.86)
    b.box((2 * XO - .3, 9.8, .02), (0, 0, -.022), 'rubber', '#2a2724', bev=0)   # the joints are filled with old bitumen
    o = b.done(uv2=lambda p: ((p.x + XO) / (2 * XO), (p.y + YO) / (2 * YO)), ao=False)
    c = B('floor_gutter', 2); x0, x1 = -XI, FRAMES[3]; ym = sum(GUTTER) / 2; w = GUTTER[1] - GUTTER[0]
    c.box((x1 - x0, .02, .1), ((x0 + x1) / 2, GUTTER[0] + .01, -.055), 'concrete_out', bev=0); c.box((x1 - x0, .02, .1), ((x0 + x1) / 2, GUTTER[1] - .01, -.055), 'concrete_out', bev=0); c.box((x1 - x0, w, .01), ((x0 + x1) / 2, ym, -.095), 'concrete_out', '#6a5f50', bev=0, grime=.6)
    for s_ in (-1, 1): c.box((x1 - x0, .022, .004), ((x0 + x1) / 2, ym + s_ * (w / 2 - .009), .0005), 'steel_rust', bev=.001)
    for q in range(3):  # wet silt lying in it
        c.sheet(lambda u, v, q=q: (x0 + 1.2 + q * 3.3 + u * 1.7, ym + (v - .5) * .13 * math.sin(max(.05, u) * PI * .98), -.088 + .006 * math.sin(u * PI)), 12, 2, 'oil')
    c.done(parent=o)
    gr = B('grate', 3); L = .5
    for y in (-.082, .082): gr.box((L - .006, .008, .024), (0, y, -.012), 'steel_rust', bev=.0015)
    for i in range(16): gr.box((.006, .16, .022), (-L / 2 + .02 + i * (L - .04) / 15, 0, -.012), 'steel_rust', bev=.001)
    for i in range(2): gr.box((L - .01, .006, .008), (0, -.027 + i * .054, -.018), 'steel_rust', bev=0)
    g0 = None; n = int((x1 - x0) / L)
    for i in range(n):
        at = (x0 + L * (i + .5) + .05, ym, .002)
        if i == 13: at = (at[0] + .02, at[1] + .01, .006)
        g0 = gr.done(at, parent=o, name='grate_00', ground=-.09) if g0 is None else link(g0, f'grate_{i:02d}', at, rot=(0, 0, 180 * (i % 2)), parent=o)
    n2 = B('floor_nosing', 4)
    for cx, w in [(c, w) for c, w in SHUT] + [(DOOR[0], DOOR[1])]: n2.poly([(0, 0), (.05, 0), (.05, .006), (.006, .006), (.006, .05), (0, .05)], w, (cx, -5.03, -.047), 'steel_rust', rot=(90, 0, 90), bev=.001)
    n2.done(parent=o)
    d = B('floor_drain', 5); d.lathe([(.085, -.03), (.085, .001), (.11, .001), (.112, -.004)][::-1], (0, 0, 0), mat='cast_iron', n=28)  # round gully with a loose lid
    ho = [[(math.cos(a) * r + math.cos(a + 1.57) * t, math.sin(a) * r + math.sin(a + 1.57) * t) for r, t in ((.025, -.004), (.066, -.004), (.066, .004), (.025, .004))] for a in [TAU * i / 12 for i in range(12)]]
    d.poly(circle(.083, 32), .008, (0, 0, -.004), 'cast_iron', holes=ho, bev=0); d.cyl(.08, .002, (0, 0, -.03), mat='oil'); d.done((*DRAIN, 0), parent=o)
    col((2 * XO, 10, .3), (0, 0, -.3), o); out(o, 'floor')

# ---------------------------------------------------------------- brick
def brickface(b, x0, y0, x1, y1, z0, z1, mat, u0=0., bevel=.006, holes=()):
    """A run of brick from p0 to p1; its face looks to the right of the walking direction."""
    d = V((x1 - x0, y1 - y0, 0)); L = d.length; d.normalize(); n = V((d.y, -d.x, 0)); nu = max(1, round(L / .33)); zs = [z0, z0 + .12, z0 + .35, z0 + .75, z1 - .03, z1] if z1 - z0 > .9 else [z0, z1]; vs, fs, us, ws = [], [], [], []
    for z in zs:
        for i in range(nu + 1): vs.append(V((x0, y0, z)) + d * L * i / nu)
    for j in range(len(zs) - 1):
        for i in range(nu):
            q = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]; fs.append([k * (nu + 1) + a for a, k in q]); us += [(u0 + L * a / nu, zs[k]) for a, k in q]; ws += [0.] * 4
    b.raw(vs, fs, us, mat, None, ws)
def brick():
    reset(); b = B('brick_inside', 11); e = B('brick_outside', 12); lo = -.05
    # inside, walking so that the face looks into the room (right hand side)
    runs = [(-XI, -YI, -XI, YI), (-XI, YI, XI, YI), (XI, YI, XI, -YI)]; u = 0.; wl = B('brick_left', 14)
    for r in runs: brickface(wl if r[0] == r[2] == -XI else b, *r, lo, BRICK, 'brick_inside', u); u += 3.1
    gaps = sorted([(c - w / 2, c + w / 2) for c, w in SHUT] + [(DOOR[0] - DOOR[1] / 2, DOOR[0] + DOOR[1] / 2)]); piers = []; x = -XI
    for a, c in gaps: piers.append((x, a)); x = c
    piers.append((x, XI)); top = B('brick_coping', 13)
    for a, c in piers:
        brickface(b, c, -YI, a, -YI, lo, BRICK, 'brick_inside', a); a2, c2 = (-XO if a == -XI else a), (XO if c == XI else c); brickface(e, a2, -YO, c2, -YO, -.2, BRICK, 'brick_outside', a2)
        for xx, sg in ((a, 1), (c, -1)):
            if abs(xx) > XI - .01: continue
            p, q = ((xx, -YI), (xx, -YO)) if sg > 0 else ((xx, -YO), (xx, -YI))
            brickface(b if 0 else e, p[0], p[1], q[0], q[1], lo, BRICK, 'brick_inside' if sg else 'brick_outside', .1)
        top.box((c2 - a2, YO - YI + .03, .045), ((a2 + c2) / 2, -(YO + YI) / 2, BRICK + .02), 'concrete_out', '#cfc9bd', bev=.008, seg=2)
    for r in ((-XO, YO, -XO, -YO), (XO, YO, -XO, YO), (XO, -YO, XO, YO)): brickface(wl if r[0] == r[2] == -XO else e, *r, -.2, BRICK, 'brick_outside', r[0])
    for s_ in (-1, 1): top.box((XO - XI + .03, 2 * YO, .045), (s_ * (XO + XI) / 2, 0, BRICK + .02), 'concrete_out', '#cfc9bd', bev=.008, seg=2)
    top.box((2 * XI, YO - YI + .03, .045), (0, (YO + YI) / 2, BRICK + .02), 'concrete_out', '#cfc9bd', bev=.008, seg=2)
    root = empty('brick'); wl.done(parent=root, dist=.5); b.done(parent=root, dist=.5, keep=[]); e.done(parent=root, ground=-.05, dist=.5); top.done(parent=root)
    H = EAVES + .5
    for s_ in (-1, 1): col((.215, 10, H), (s_ * (XO + XI) / 2, 0, 0), root, name='wall')
    col((2 * XO, .215, H), (0, 4.8925, 0), root, name='wall'); x = -XO
    for a, c in piers: col((c - a, .24, H), ((a + c) / 2, -4.88, 0), root, name='pier')
    for a, c in gaps: z = SHUT_H if c - a > 2 else DOOR[2]; col((c - a, .24, H - z), ((a + c) / 2, -4.88, z), root, name='lintel')
    for n, sz, at in (('l', (.1, 9.6, 2.2), (-XO + .1, 0, 1.2)), ('b', (2 * XO - .6, .1, 2.2), (0, 4.9, 1.2)), ('r', (.1, 4.8, 3.4), (XO - .1, -2.4, 1.8))):
        o = col(sz, at, root, base=False); o.name = 'occ_' + n
    out(root, 'brick')

# ---------------------------------------------------------------- cladding
PITCH, AMP = .0762, .009
def corr(t): return AMP * math.sin(TAU * t / PITCH)
def clad(b, p0, d, n, L0, L1, zlo, zhi, seed=0, tint=None, width=.838, seg=6, dz=.55, lap=True, mat='steel_sheet'):
    """Corrugated sheets from p0 along d, between L0 and L1, facing n. zlo/zhi are functions of the distance."""
    rnd = random.Random(seed); a = L0; k = 0
    while a < L1 - .01:
        c = min(L1, (math.floor(a / width + 1e-6) + 1) * width); a2 = a - (PITCH * .8 if a > L0 and lap else 0); nu = max(2, round((c - a2) / PITCH * seg)); zz = zhi((a + c) / 2) - zlo((a + c) / 2); nv = max(1, round(zz / dz)); off = .0016 * (k % 2) + rnd.random() * .0012; t = tint(rnd) if tint else (1, 1, 1)
        def fn(u, v): s_ = a2 + (c - a2) * u; return p0 + d * s_ + n * (corr(s_) + off) + V((0, 0, zlo(s_) + (zhi(s_) - zlo(s_)) * v))
        rot = d.cross(V((0, 0, 1))).dot(n) < 0
        def w(u, v, a2=a2, c=c): z = zlo(a2) + (zhi(a2) - zlo(a2)) * v; return min(1., (.42 if u < .02 or u > .98 else .03) + .62 * (math.exp(-max(0, z - 1.16) / .16)) + (.35 if v > .97 else 0) + sum(.13 for r_ in RAILS if abs(z - r_) < .2))
        b.sheet((lambda u, v: fn(1 - u, v)) if rot else fn, nu, nv, mat, t, wearf=w); a = c; k += 1
def tint(r): g = r.uniform(.86, 1.0); q = r.random(); return (g * .99, g, g) if q < .72 else ((g * .86, g * .90, g * .88) if q < .9 else (g * .97, g * .93, g * .86))
def openings(b, p0, d, n, L, ops, zlo, zhi, seed):
    """ops: (from, to, bottom, top)"""
    xs = sorted({0., L, *[o[0] for o in ops], *[o[1] for o in ops]})
    for i, (a, c) in enumerate(zip(xs, xs[1:])):
        o = [o for o in ops if o[0] < (a + c) / 2 < o[1]]
        if not o: clad(b, p0, d, n, a, c, zlo, zhi, seed + i, tint)
        else:
            if o[0][2] > zlo(a) + .05: clad(b, p0, d, n, a, c, zlo, lambda s_, z=o[0][2]: z, seed + i, tint)
            clad(b, p0, d, n, a, c, lambda s_, z=o[0][3]: z, zhi, seed + i, tint)
def cladding():
    reset(); b = B('cladding', 21); z0 = lambda s_: 1.16; ze = lambda s_: EAVES - .01; o_ = .03
    X, Y, Z = V((1, 0, 0)), V((0, 1, 0)), V((0, 0, 1))
    front = [(c - w / 2 + XO, c + w / 2 + XO, 0, SHUT_H) for c, w in SHUT] + [(DOOR[0] - DOOR[1] / 2 + XO, DOOR[0] + DOOR[1] / 2 + XO, 0, DOOR[2])]
    openings(b, V((-XO, -YO + o_, 0)), X, -Y, 2 * XO, front, z0, ze, 1)
    openings(b, V((-XO, YO - o_, 0)), X, Y, 2 * XO, [(c - w / 2 + XO, c + w / 2 + XO, *WIN_Z) for c, w in WIN_BACK], z0, ze, 20)
    gab = lambda s_: roof_z(s_ - YO) - .01
    bl = B('cladding_left', 24); openings(bl, V((-XO + o_, -YO, 0)), Y, -X, 2 * YO, [(c - w / 2 + YO, c + w / 2 + YO, *WIN_Z) for c, w in WIN_LEFT], z0, gab, 40)
    openings(b, V((XO - o_, -YO, 0)), Y, X, 2 * YO, [(WIN_OFF[0] - WIN_OFF[1] / 2 + YO, WIN_OFF[0] + WIN_OFF[1] / 2 + YO, WIN_OFF[2], WIN_OFF[3])], z0, gab, 60)
    root = empty('cladding'); bl.done(parent=root, dist=.3, rays=10); b.done(parent=root, dist=.3, rays=10)
    f = B('flashings', 22); G = '#c9ccca'
    def strip(p, q, w, t=.0015, rot=0): pass
    for x in (-XO, XO):
        for y in (-YO, YO): f.poly([(0, 0), (.1, 0), (.1, .002), (.002, .002), (.002, .1), (0, .1)], EAVES - 1.2, (x + (.006 if x > 0 else -.006), y + (.006 if y > 0 else -.006), 1.2), 'steel_galv', G, rot=(0, 0, {(-1, -1): 0, (1, -1): 90, (1, 1): 180, (-1, 1): 270}[(x > 0) * 2 - 1, (y > 0) * 2 - 1]), bev=0, center=False)
    for c, w, z in [(c, w, SHUT_H) for c, w in SHUT] + [(DOOR[0], DOOR[1], DOOR[2])]:   # heads and jambs of the openings, the sheet ends sit behind them
        f.box((w + .2, .07, .14), (c, -YO + .015, z + .055), 'steel_painted', '#5b666b', bev=.004); f.box((w, .2, .012), (c, -4.89, z - .002), 'steel_painted', '#5b666b', bev=.002)
        for s_ in (-1, 1): f.box((.09, .07, z - BRICK - .02), (c + s_ * (w / 2 + .045), -YO + .015, (z + BRICK) / 2 + .02), 'steel_painted', '#5b666b', bev=.004); f.box((.012, .2, z - BRICK), (c + s_ * w / 2, -4.89, (z + BRICK) / 2), 'steel_painted', '#5b666b', bev=.002)
    f.done(parent=root)
    s = B('screws', 23)   # roofing screws with their rubber caps, on the road side only
    for zz in (1.32, *RAILS):
        t = PITCH / 4 * 1 + PITCH * 3
        while t < 2 * XO:
            if not any(o[0] - .06 < t < o[1] + .06 and zz < o[3] + .08 for o in front): s.lathe([(.011, 0), (.009, .004), (.005, .005), (.005, .009), (0, .01)], (-XO + t, -YO + o_ - AMP - .001, zz), (0, -1, 0), 7, 'steel_rust', bev=0)
            t += PITCH * 4
    s.done(parent=root, ao=False); out(root, 'cladding')

# ---------------------------------------------------------------- steel
def frame():
    reset(); root = empty('frame'); b = B('frame', 31); C = FRAME_C; h, w, tf, tw = .203, .133, .0085, .006; prof = ibeam(h, w, tf, tw); yc = YI - .012 - h / 2; th = math.atan(SLOPE)
    ztop = steel_z(yc); L = math.hypot(yc, yc * SLOPE)
    for x in FRAMES:
        for s_ in (-1, 1):
            y = s_ * yc; b.poly(prof, ztop - .012, (x, y, .012), 'steel_frame', C, bev=.0025, center=False)
            b.box((.2, .3, .016), (x, y - s_ * .02, .008), 'steel_frame', C, bev=.002)
            for a in (-1, 1):
                for c in (-1, 1):
                    if not (abs(x) > XI - .2 and a * x > 0): b.bolt((x + a * .078, y - s_ * .02 + c * .125, .016), size=.02, mat='steel_rust', nut=True)
            # rafter
            m = T(x, y, ztop - h / 2 / math.cos(th)) @ R(math.degrees(th) * s_ if s_ > 0 else 0, 0, 0)
            d = V((0, -s_ * yc, yc * SLOPE)); k = T(x, y, ztop - h / 2 / math.cos(th)) @ M(((1, 0, 0, 0), (0, -s_ * math.sin(th) * -1 if 0 else s_ * math.sin(th), -s_ * math.cos(th), 0), (0, math.cos(th), math.sin(th), 0), (0, 0, 0, 1)))
            b.poly(prof, L, mat='steel_frame', col=C, bev=.0025, center=False, m=k)
            # haunch and stiffeners
            hz = ztop - h / math.cos(th); k2 = T(x, y - s_ * h / 2, 0) @ R(90, 0, 90 if s_ < 0 else -90)
            tri = [(0, hz - .42), (.62, hz + .62 * SLOPE + .01), (0, hz + .02)] ; b.poly(tri, tw * 1.3, mat='steel_frame', col=C, bev=.001, m=k2)
            fl = V((.62, hz + .62 * SLOPE - (hz - .42), 0)); b.box((fl.length, .0085, w * .95), (.31, (hz - .42 + hz + .62 * SLOPE) / 2 - .003, 0), 'steel_frame', C, bev=.002, rot=(0, 0, math.degrees(math.atan2(fl.y, fl.x))), m=k2)
            for zz in (hz - .42, hz): b.box((w - .01, h - .02, .008), (x, y, zz), 'steel_frame', C, bev=.001)
            for zz in (hz - .32, hz - .2, hz - .06): [b.bolt((x + a * .04, y - s_ * (h / 2 + .004), zz), (0, -s_, 0), .017, mat='steel_rust') for a in (-1, 1)] if 0 else None
        zr = steel_z(0) - .11   # ridge splice
        for s_ in (-1, 1): b.box((w + .02, .012, .36), (x, s_ * .0065, zr - .05), 'steel_frame', C, bev=.002); [b.bolt((x + a * .04, s_ * .0125, zr + q), (0, s_, 0), .017, 'steel_rust', nut=s_ < 0) for a in (-1, 1) for q in (.07, -.08, -.18)]
    b.done(parent=root, ground=0, rays=12)
    p = B('purlins', 32); chan = [(0, -.05), (.045, -.05), (.045, -.036), (.043, -.036), (.043, -.048), (.002, -.048), (.002, .048), (.043, .048), (.043, .036), (.045, .036), (.045, .05), (0, .05)]
    for s_ in (-1, 1):
        for i in range(5):
            y = s_ * (4.55 - i * 1.07); z = roof_z(y) - .07; nn = V((0, s_ * math.sin(th), math.cos(th))); ex = nn.cross(V((1, 0, 0))); mk = M(((0, 0, 1, 0), (ex.y, nn.y, 0, y), (ex.z, nn.z, 0, z), (0, 0, 0, 1))); p.poly(chan, 2 * XI, (0, 0, 0), 'steel_galv', '#b9b6ae', bev=0, grime=.1, m=mk)
            for x in FRAMES: p.box((.06, .05, .07), (x + .05, y - s_ * .005, z - .015), 'steel_frame', C, bev=.001); p.bolt((x + .05, y - s_ * .035, z), (0, -s_, 0), .014, 'steel_rust')
    for z in RAILS:   # wall rails, cut at windows and shutters
        for y0, ops, dirn in ((YO - .085, [(c - w / 2, c + w / 2) for c, w in WIN_BACK] if WIN_Z[0] < z < WIN_Z[1] else [], 'x'), (-YO + .085, [(c - w / 2 - .1, c + w / 2 + .1) for c, w in SHUT] + [(DOOR[0] - .5, DOOR[0] + .5)] if z < 3 else [], 'x')):
            x = -XI
            for a, c in sorted(ops) + [(XI, XI)]:
                if a - x > .1: p.poly(chan, a - x, ((a + x) / 2, y0, z), 'steel_galv', '#b9b6ae', rot=(90, 0, 90), bev=0)
                x = c
        for x0 in (-XO + .085, XO - .085):
            ops = [(c - w / 2, c + w / 2) for c, w in WIN_LEFT] if x0 < 0 and WIN_Z[0] < z < WIN_Z[1] else []; y = -YI
            for a, c in sorted(ops) + [(YI, YI)]:
                if a - y > .1: p.poly(chan, a - y, (x0, (a + y) / 2, z), 'steel_galv', '#b9b6ae', rot=(90, 0, 180), bev=0)
                y = c
    for y0 in (YI - .06, -YI + .06): p.poly(chan, 2 * XI, (0, y0, ztop - .02), 'steel_frame', C, rot=(90, 0, 90), bev=0)
    p.done(parent=root, rays=10)
    r = B('bracing', 33)   # rods with turnbuckles: end bays of the roof, and the left wall
    def rod(a, c):
        a, c = V(a), V(c); r.tube([a, c], .008, 'steel_rust', '#c9b9ac', n=6); m = a.lerp(c, .42); d = (c - a).normalized()
        for s_ in (-1, 1): r.tube([m + d.orthogonal() * .013 * s_ - d * .09, m + d.orthogonal() * .013 * s_ + d * .09], .005, 'steel_rust', n=6)
        for s_ in (-1, 1): r.lathe([(.016, 0), (.016, .03), (.009, .03)], m + d * .09 * s_, d * s_, 6, 'steel_rust', bev=0)
        for q in (a, c): r.box((.05, .05, .008), q, 'steel_frame', C, bev=.001)
    zz = lambda y: steel_z(y) - .16
    for x0, x1 in ((FRAMES[0], FRAMES[1]), (FRAMES[2], FRAMES[3])):
        for y0, y1 in ((-4.4, -.3), (.3, 4.4)): rod((x0 + .07, y0, zz(y0)), (x1 - .07, y1, zz(y1))); rod((x0 + .07, y1, zz(y1)), (x1 - .07, y0, zz(y0) - .02))
    r.done(parent=root, ao=False)
    for x in FRAMES[1:4]:
        for s_ in (-1, 1): col((.14, .21, 4.4), (x, s_ * yc, 0), root)
    out(root, 'frame')

# ---------------------------------------------------------------- roof
def roof():
    reset(); root = empty('roof'); b = B('roof_sheets', 41); k = B('skylights', 42); W = 2 * XO + .16; X0 = -W / 2; dz = SLOPE; L = YO + .12
    for s_ in (-1, 1):
        rows = [(0., 2.75), (2.6, L)]   # distance from the ridge
        for ri, (r0, r1) in enumerate(rows):
            a = 0.; q = 0
            while a < W - .01:
                c = min(W, a + .762); a2 = max(0, a - PITCH * .8); nu = round((c - a2) / PITCH * 6); xm = X0 + (a + c) / 2; rnd = random.Random(ri * 100 + q + (s_ > 0) * 1000); sky = ri == 0 and any(u < xm < v for u, v in SKY_X); t = tint(rnd)
                def fn(u, v): x = X0 + a2 + (c - a2) * u; d = r0 + (r1 - r0) * v; return V((x, s_ * d, roof_z(0) - d * dz + corr(x) + (.012 if ri == 0 else 0) * (d - r0) / (r1 - r0) + .0015 * (q % 2)))
                f2 = fn if s_ > 0 else (lambda u, v: fn(1 - u, v))
                f3 = lambda u, v: f2(1 - u, v) if 1 else 0
                (k if sky else b).sheet(f3 if s_ > 0 else f3, nu, 5, 'skylight' if sky else 'steel_sheet', None if sky else t, wearf=(lambda u, v: .0) if sky else (lambda u, v: (.5 if u < .02 or u > .98 else .1) + (.35 if v > .97 or v < .03 else 0)), uvs=None)
                a = c; q += 1
    r = B('ridge', 43)
    for s_ in (-1, 1): r.sheet(lambda u, v: V((X0 + W * (u if s_ < 0 else 1 - u), s_ * v * .2, roof_z(0) + .035 - v * .2 * SLOPE)), 13, 2, 'steel_sheet', '#c8c9c6', thick=.0015)
    for y in (-YO - .06, YO + .06): r.box((W, .02, .13), (0, y - (.02 if y > 0 else -.02), roof_z(YO) - .085), 'wood_painted', '#59635f', bev=.004)
    for x in (X0, -X0):
        for s_ in (-1, 1): m = T(x, 0, roof_z(0) - .06) @ R(-math.degrees(math.atan(SLOPE)) * s_, 0, 0); r.box((.025, YO + .1, .16), (0, s_ * (YO + .1) / 2, 0), 'wood_painted', '#59635f', bev=.004, m=m)
    r.done(parent=root, rays=8); b.done(parent=root, dist=.25, rays=8); k.done(parent=root, uv2=lambda p: (.5, .5), ao=False)
    # what is left of the insulation, foil side down, hung on wire between the purlins
    f = B('insulation', 44); rr = random.Random(4); cells = [(-5.2, 1, 1), (-5.2, 1, 2), (-5.2, -1, 1), (-5.2, -1, 3), (-2.3, 1, 3), (.7, -1, 2), (.7, 1, 1), (2.3, 1, 0), (2.3, 1, 1), (4.7, -1, 2), (6.55, -1, 1), (6.55, 1, 1), (6.55, 1, 2), (4.7, 1, 0)]
    for x, s_, i in cells:
        y0, y1 = 4.53 - i * 1.07, 4.53 - (i + 1) * 1.07; wx = {-5.2: 2.05, 6.55: .8}.get(x, .62); sag = rr.uniform(.03, .10); torn = rr.random() < .4; ph = rr.random() * 6
        def fn(u, v, y0=y0, y1=y1): y = y1 + (y0 - y1) * v; e = math.sin(v * PI); w2 = 1 - (.25 * (1 - v) if torn else 0); xx = x + (u - .5) * 2 * wx * w2; return V((xx, s_ * y, roof_z(y) - .105 - sag * e * (.6 + .4 * math.sin(xx * 5 + ph)) - .012 * math.sin(xx * 23 + v * 9) - (.16 * (1 - v) ** 3 * max(0, math.sin(u * PI * 2 + ph)) if torn else 0)))
        f.sheet((lambda u, v: fn(1 - u, v)) if s_ < 0 else fn, 22, 9, 'foil', '#ffffff', thick=-.045 if 0 else .0, wear_edge=.9)
        f.sheet(fn if s_ < 0 else (lambda u, v: fn(1 - u, v)), 22, 9, 'fabric', '#c9a94a', m=T(0, 0, .035))
        for v in (.25, .75): f.tube([fn(-.05, v) - V((0, 0, .004)), fn(.5, v) - V((0, 0, .012)), fn(1.05, v) - V((0, 0, .004))], .0015, 'steel_bare', n=4)
    f.done(parent=root, rays=8); out(root, 'roof')

# ---------------------------------------------------------------- windows
def window(name, w, h, nx, ny, depth=.05, col_='#d8d2c0', broken=(), vent=None, sill=True, mat='glass_window'):
    """Steel factory window, front (+Y) looks into the room, origin at the middle of the opening."""
    root = empty(name); b = B(name + '_frame'); t = .035
    for s_ in (-1, 1): b.box((t, depth, h), (s_ * (w - t) / 2, 0, 0), 'steel_painted', col_, bev=.003); b.box((w, depth, t), (0, 0, s_ * (h - t) / 2), 'steel_painted', col_, bev=.003)
    px, pz = (w - 2 * t) / nx, (h - 2 * t) / ny; x0, z0 = -w / 2 + t, -h / 2 + t
    tee = [(-.011, -.012), (.011, -.012), (.011, -.007), (.003, -.007), (.003, .016), (-.003, .016), (-.003, -.007), (-.011, -.007)]
    for i in range(1, nx): b.poly(tee, h - 2 * t, (x0 + i * px, 0, 0), 'steel_painted', col_, bev=.0008)
    for j in range(1, ny): b.poly(tee, w - 2 * t, (0, 0, z0 + j * pz), 'steel_painted', col_, rot=(0, 90, 0), bev=.0008)
    g = B(name + '_glass'); puck = [(0, 0), (.012, 0), (0, .009)]
    for i in range(nx):
        for j in range(ny):
            cx, cz = x0 + (i + .5) * px, z0 + (j + .5) * pz
            for (dx, dz, L, rot) in ((0, -pz / 2 + .004, px, (90, 0, 90)), (0, pz / 2 - .004, px, (90, 0, 90)), (-px / 2 + .004, 0, pz, (0, 0, 0)), (px / 2 - .004, 0, pz, (0, 0, 0))):  # putty, road side
                b.box((L if dz else .010, .008, L if not dz else .010), (cx + dx, -.012, cz + dz), 'paper', '#b9b09c', bev=.003, wear=.6)
            if (i, j) in broken:
                b.box((px - .008, .005, pz - .008), (cx, .004, cz), 'cardboard', bev=.001, rot=(0, 1.2, 0)); [b.box((.05, .003, .16), (cx + a * (px / 2 - .012), .010, cz + r_), 'paper', '#8d8676', bev=.0008, rot=(0, 75 + a * 9, 0)) for a, r_ in ((-1, .05), (1, -.06))]; b.box((.05, .003, .16), (cx, .010, cz + pz / 2 - .02), 'paper', '#8d8676', bev=.0008, rot=(0, 8, 0))
                g.poly([(-px / 2, -pz / 2), (-px * .1, -pz / 2), (-px * .28, -pz * .12), (-px / 2, pz * .2)], .003, (cx, -.004, cz), mat, rot=(90, 0, 0), bev=0); continue
            o = len(g.v); y = -.005 + g.r.uniform(-.0006, .0006); q = [(cx - px / 2, y, cz - pz / 2), (cx + px / 2, y, cz - pz / 2), (cx + px / 2, y + g.r.uniform(-.001, .001), cz + pz / 2), (cx - px / 2, y, cz + pz / 2)]
            u, v_ = g.r.random() * 4, g.r.random() * 4; g.raw(q, [[3, 2, 1, 0]], [(u, v_ + pz), (u + px, v_ + pz), (u + px, v_), (u, v_)], mat, None, [0, 1, 1, 0])
    if vent:   # a hopper with a stay
        i, j, n = vent; vx0, vx1, vz0, vz1 = x0 + i * px, x0 + (i + n) * px, z0 + j * pz, z0 + (j + 1) * pz
        for a, c, L, r_ in ((vx0 + .008, (vz0 + vz1) / 2, vz1 - vz0, 0), (vx1 - .008, (vz0 + vz1) / 2, vz1 - vz0, 0), ((vx0 + vx1) / 2, vz0 + .008, vx1 - vx0, 90), ((vx0 + vx1) / 2, vz1 - .008, vx1 - vx0, 90)): b.box((.024, .018, L), (a, .018, c), 'steel_painted', col_, bev=.002, rot=(0, r_, 0))
        b.box((.025, .012, .05), ((vx0 + vx1) / 2, .03, vz1 - .012), 'steel_bare', bev=.002); b.tube(fillet([((vx0 + vx1) / 2, .036, vz1 - .02), ((vx0 + vx1) / 2, .06, vz1 - .03), ((vx0 + vx1) / 2, .06, vz1 - .10)], .01), .004, 'steel_bare', n=6)
    if sill: b.box((w + .1, .13, .028), (0, .06, -h / 2 - .014), 'wood_painted', '#b7b09a', bev=.006, seg=2); b.box((w + .08, .11, .03), (0, -.075, -h / 2 - .02), 'steel_galv', bev=.003, rot=(-8, 0, 0))
    for s_ in (-1, 1): b.box((.075, .1, h + .09), (s_ * (w / 2 + .037), .035, .01), 'wood_painted', '#9a9684', bev=.004)
    b.box((w + .15, .1, .075), (0, .035, h / 2 + .037), 'wood_painted', '#9a9684', bev=.004); b.done(parent=root, rays=10)
    lv = {}; o = g.done(parent=root, ao=False, uv2=None); me = o.data; uvm = me.uv_layers['mask'].data   # 0..1 over each pane
    for p in me.polygons:
        n = len(p.loop_indices)
        for q, l in enumerate(p.loop_indices): uvm[l].uv = ((0, 1), (1, 1), (1, 0), (0, 0))[q % 4] if n == 4 else (.8, .8)
    return root
def windows():
    reset(); H = WIN_Z[1] - WIN_Z[0]; a = window('window_high', 1.7, H, 5, 3, vent=(1, 2, 3)); out(a, 'window_high'); save('window_high')
    reset(); a = window('window_high_broken', 1.7, H, 5, 3, broken=((3, 1), (0, 0)), vent=(1, 2, 3)); out(a, 'window_high_broken')
    reset(); a = window('window_office', WIN_OFF[1], WIN_OFF[3] - WIN_OFF[2], 3, 2, vent=(0, 1, 3), mat='glass_clear'); out(a, 'window_office')

# ---------------------------------------------------------------- roller shutter; origin at floor level, middle of the opening, front (+Y) looks into the room
def shutter():
    reset(); root = empty('shutter'); W = SHUT[0][1]; P = .0762; n = 43; sl = B('slat', 51); C = SHUT_C
    fr = [(-.004 - .0115 * math.sin(PI * i / 7) ** .8, -.030 + .060 * i / 7) for i in range(8)]; prof = [(-.0078, -.046), (-.0094, -.046), (-.0105, -.034), *fr[1:-1], (-.0085, .030), (-.0036, .034), (-.0036, .041)]; back = [(x + .0016, z) for x, z in prof[::-1]]
    sl.poly(prof + back, W + .05, (0, 0, 0), 'steel_shutter', C, rot=(90, 0, 90), bev=0)
    for f_i in range(len(sl.f)): pass
    s0 = sl.done((0, 0, .103), parent=root, name='slat_00', ground=None, dist=.05)
    for i in range(1, n): link(s0, f'slat_{i:02d}', (0, 0, .103 + i * P), parent=root)
    bb = B('bottom_bar', 52); bb.box((W + .05, .05, .06), (0, 0, .035), 'steel_painted', '#4c565b', bev=.004); bb.box((W + .02, .035, .012), (0, 0, .006), 'rubber', '#3a3a3a', bev=.004)
    for x in (-.55, .55): bb.box((.12, .006, .05), (x, .028, .05), 'steel_painted', '#4c565b', bev=.002); bb.tube(fillet([(x - .05, .03, .05), (x - .05, .06, .05), (x + .05, .06, .05), (x + .05, .03, .05)], .015), .006, 'steel_bare', n=6)
    bb.box((.05, .02, .03), (1.3, .035, .045), 'steel_dark', bev=.003); bb.done((0, 0, 0), parent=root, name='shutter_bottom_bar')
    b = B('shutter_fixed', 53); gd = [(0, 0), (.075, 0), (.075, .003), (.003, .003), (.003, .052), (.075, .052), (.075, .055), (0, .055)]
    for s_ in (-1, 1):
        k = T(s_ * (W / 2 + .055), -.027, 0) @ (M.Identity(4) if s_ < 0 else S(-1, 1, 1)); b.poly(gd, SHUT_H + .1, (0, 0, 0), 'steel_painted', '#717c80', bev=.0008, center=False, m=k)
        for z in (.3, 1.2, 2.1, 3.0): b.box((.05, .006, .06), (s_ * (W / 2 + .075), -.024, z), 'steel_painted', '#717c80', bev=.001); b.bolt((s_ * (W / 2 + .083), -.02, z), (0, 1, 0), .012, 'steel_rust')
        b.box((.012, .40, .42), (s_ * (W / 2 + .06), .17, SHUT_H + .20), 'steel_painted', '#717c80', bev=.003)   # cheek plates
        for q in ((.05, .06), (.3, .06), (.05, .34), (.3, .34)): b.bolt((s_ * (W / 2 + .066), q[0], SHUT_H + q[1]), (s_, 0, 0), .014, 'steel_rust')
    n_ = 12; box = [(-.02, SHUT_H + .40), (.30, SHUT_H + .40), (.365, SHUT_H + .34), (.365, SHUT_H + .06), (.33, SHUT_H + .015), (.06, SHUT_H + .015)]
    for (a, c) in zip(box, box[1:]):   # sheet metal box in two lengths
        d = V((c[0] - a[0], c[1] - a[1], 0)); L = d.length
        for x0, x1 in ((-W / 2 - .05, .2), (.19, W / 2 + .05)): b.box((x1 - x0, L, .0025), ((x0 + x1) / 2, (a[0] + c[0]) / 2, (a[1] + c[1]) / 2 + (.0015 if x0 > 0 else 0)), 'steel_painted', '#7f8a8c', bev=.0008, rot=(math.degrees(math.atan2(d.y, d.x)), 0, 0))
    for x in (-1.35, -.6, .15, .25, .9, 1.4): b.screw((x, .368, SHUT_H + .30)); b.screw((x, .368, SHUT_H + .10))
    m = T(W / 2 + .07, .17, SHUT_H + .2)     # motor on the right end with gearbox, brake release and its hand chain
    b.box((.13, .2, .2), (.075, 0, 0), 'cast_iron', '#8fa0a0', bev=.012, seg=2, m=m); b.lathe([(0, 0), (.075, 0), (.08, .02), (.08, .2), (.07, .24), (0, .245)], (.075, .1, -.02), (0, 1, 0), 24, 'cast_iron', '#8fa0a0', .006, m=m)
    for i in range(16): t = TAU * i / 16; b.box((.006, .15, .012), (.075 + .083 * math.cos(t), .21, -.02 + .083 * math.sin(t)), 'cast_iron', '#8fa0a0', bev=.001, rot=(0, -math.degrees(t) + 90, 0), m=m)
    b.box((.08, .06, .05), (.075, .16, .085), 'plastic', '#3a3d3f', bev=.005, m=m); b.lathe([(.02, -.012), (.055, -.012), (.062, -.004), (.05, 0), (.062, .004), (.055, .012), (.02, .012)], (.165, 0, 0), (1, 0, 0), 20, 'steel_dark', bev=.001, m=m)
    b.done(parent=root, rays=12)
    ch = B('hoist_chain', 54); lk = B('l'); lk.torus(.0085, .0022, n=8, k=5, mat='steel_bare', m=S(1, 1.45, 1)); cx, cy, z1 = W / 2 + .235, .17, SHUT_H + .2
    for s_ in (-1, 1):
        for i in range(98): z = z1 - i * .0205; ch.add(lk, T(cx, cy + s_ * (.052 - .004 * math.sin(i * .02)), z) @ R(90, 0, 90 * (i % 2)))
    for i in range(9): t = PI * (i + .5) / 9; ch.add(lk, T(cx, cy + .05 * math.cos(t), z1 - 98 * .0205 - .04 * math.sin(t)) @ R(90 - math.degrees(math.sin(t)) * 0, 0, 90 * (i % 2)))
    ch.done(parent=root, name='hoist_chain', ao=False); out(root, 'shutter'); save('shutter')

# ---------------------------------------------------------------- doors
def handle(b, x, y, z, s_=1, ry=1):
    b.poly(rrect(.045, .19, .012), .006, (x, y, z), 'steel_bare', rot=(90, 0, 0), bev=.002); b.tube(fillet([(x, y, z + .03), (x, y + ry * .05, z + .03), (x + s_ * .115, y + ry * .055, z + .028)], .015), .0085, 'steel_bare', n=10)
    b.lathe([(.017, 0), (.017, .008), (.011, .012)], (x, y, z + .03), (0, ry, 0), 14, 'steel_bare', bev=.001); b.cyl(.008, .012, (x, y + ry * .003, z - .05), (0, ry, 0), 'chrome', n=12); b.box((.0022, .004, .008), (x, y + ry * .0085, z - .05), 'steel_dark', bev=0)
def door_out():
    """Personnel door. Origin on the floor in the middle of the opening; front (+Y) looks into the room; hinge on its right as seen from inside."""
    reset(); W, H = DOOR[1], DOOR[2]; root = empty('door_personnel'); f = B('door_frame', 61); C = '#77857c'
    for s_ in (-1, 1): f.poly([(0, -.06), (.055, -.06), (.055, .035), (.036, .035), (.036, .06), (0, .06)], H, (s_ * W / 2, 0, 0), 'steel_painted', C, center=False, bev=.002, m=None if s_ < 0 else T(0, 0, 0) @ T(W, 0, 0) @ S(-1, 1, 1) @ T(0, 0, 0) @ T(W / 2 - W / 2, 0, 0) if 0 else None) if s_ < 0 else f.poly([(0, -.06), (0, .06), (-.036, .06), (-.036, .035), (-.055, .035), (-.055, -.06)], H, (W / 2, 0, 0), 'steel_painted', C, center=False, bev=.002)
    f.box((W, .12, .05), (0, 0, H - .025), 'steel_painted', C, bev=.003); f.box((W - .07, .1, .02), (0, 0, .01), 'alloy_cast', bev=.004); f.box((.012, .02, .09), (-W / 2 + .042, .045, 1.02), 'steel_bare', bev=.001)
    f.done(parent=root, ground=0); lw, lh, t = W - .08, H - .06, .044; h = empty('hinge_door_personnel', (W / 2 - .038, .055, 0), parent=root); d = B('door_leaf', 62); x0 = -lw; D = '#7d9a8a'
    d.box((lw, t, lh), (-lw / 2, -t / 2, .018 + lh / 2), 'steel_painted', D, bev=.003, wear=1)
    for z0, z1 in ((.22, .92),):  # pressed panels
        for y in (0, -t): s_ = 1 if y == 0 else -1; [d.box((lw - .24, .004, .016), (-lw / 2, y + s_ * .001, z), 'steel_painted', D, bev=.002) for z in (z0, z1)]; [d.box((.016, .004, z1 - z0), (x, y + s_ * .001, (z0 + z1) / 2), 'steel_painted', D, bev=.002) for x in (-lw + .12, -.12)]
    for y in (.003, -t - .003): [d.box((.44 if a else .03, .012, .03 if a else .66), (-lw / 2 + (0 if a else b_ * .205), y, 1.48 + (b_ * .315 if a else 0)), 'steel_painted', D, bev=.003) for a in (0, 1) for b_ in (-1, 1)]
    d.box((.38, .006, .6), (-lw / 2, .002, 1.48), 'glass_window', bev=0); d.box((.38, .006, .6), (-lw / 2, -t - .002, 1.48), 'glass_window', bev=0)
    for i in range(-2, 3): d.tube([(-lw / 2 + i * .07, -t / 2 - .032, 1.17), (-lw / 2 + i * .07, -t / 2 - .032, 1.79)], .005, 'steel_rust', n=6)
    d.box((lw - .06, .003, .18), (-lw / 2, .002, .13), 'steel_bare', bev=.001); [d.screw((-lw / 2 + a * .36, .0035, .13 + c * .07)) for a in (-1, 0, 1) for c in (-1, 1)]; handle(d, -lw + .06, .003, 1.02, 1, 1); handle(d, -lw + .06, -t - .003, 1.02, 1, -1)
    d.box((.06, .05, .11), (-lw + .07, .022, 1.28), 'steel_painted', '#8f8f88', bev=.006); d.cyl(.016, .012, (-lw + .085, .05, 1.28), (0, 1, 0), 'steel_bare', n=14)   # night latch
    for z in (.25, 1.05, 1.85): d.cyl(.009, .1, (0, .004, z), mat='steel_bare', n=10); d.box((.03, .003, .09), (-.016, .001, z), 'steel_bare', bev=.0008)
    d.box((.23, .055, .06), (-.2, .03, lh - .07), 'alloy_cast', '#b9b2a0', bev=.008, seg=2); d.tube([(-.24, .05, lh - .035), (-.05, .17, lh - .03)], .008, 'steel_bare', n=8); d.tube([(-.05, .17, lh - .03), (.02, .03, lh - .02)], .008, 'steel_bare', n=8)   # closer
    d.pr('sign_pull', w=.12, at=(-lw + .16, .0035, 1.14)); d.pr('sign_hours', w=.2, at=(-lw / 2 + .02, .008, 1.55), rot=(0, 1.5, 180) if 0 else (0, 1.5, 0))
    o = d.done(parent=h); col((lw, t, lh), (-lw / 2, -t / 2, .018), h, name='door_personnel'); out(root, 'door_personnel'); save('door_personnel')

# ---------------------------------------------------------------- office
def office():
    reset(); root = empty('office'); b = B('office_walls', 71); X0, Y0, Z = OFF_X, OFF_Y, OFF_Z; t = .09; G, I = '#7f9b8c', '#cdc4aa'; sill = 1.02; top = 2.1; dx0, dx1 = OFF_X + .92, OFF_X + 1.76
    wood = lambda size, at, c=I, **k: b.box(size, at, 'wood_painted', c, bev=k.pop('bev', .004), **k)
    def panel(x0, y0, x1, y1, posts, solid=()):
        d = V((x1 - x0, y1 - y0, 0)); L = d.length; d.normalize(); a = math.degrees(math.atan2(d.y, d.x)); m = T(x0, y0, 0) @ R(0, 0, a)
        wood((L, t, .09), (L / 2, 0, .045), G, m=m); wood((L, t + .012, .055), (L / 2, 0, sill), I, m=m, bev=.007, seg=2); wood((L, t, .075), (L / 2, 0, top + .035), I, m=m); wood((L, t, .09), (L / 2, 0, Z - .045), I, m=m)
        wood((L, .012, sill - .1), (L / 2, t / 2 - .02, .09 + (sill - .1) / 2), G, m=m); wood((L, .012, sill - .1), (L / 2, -t / 2 + .02, .09 + (sill - .1) / 2), G, m=m); wood((L, .012, Z - top - .1), (L / 2, 0, (Z + top) / 2), I, m=m)
        for p in posts: wood((.07, t, Z), (p, 0, Z / 2), I if 0 else G if 0 else I, m=m)
        for p, q in zip(posts, posts[1:]):
            if (p, q) in solid: continue
            w = q - p - .07; c = (p + q) / 2; g.raw([(c - w / 2, 0, sill + .027), (c + w / 2, 0, sill + .027), (c + w / 2, 0, top), (c - w / 2, 0, top)], [[0, 1, 2, 3]], [(p, 0), (p + w, 0), (p + w, 1), (p, 1)], 'glass_clear', None, None, 0, m)
            for s_ in (-1, 1):  # glazing beads
                for sz, at in (((w, .012, .014), (c, s_ * .012, sill + .034)), ((w, .012, .014), (c, s_ * .012, top - .007)), ((.014, .012, top - sill), (c - w / 2 + .007, s_ * .012, (top + sill) / 2)), ((.014, .012, top - sill), (c + w / 2 - .007, s_ * .012, (top + sill) / 2))): wood(sz, at, I, m=m, bev=.003)
            for s_ in (-1, 1): wood((.05, .01, sill - .12), (c, s_ * (t / 2 - .01), .09 + (sill - .12) / 2), G, m=m, bev=.002)
    g = B('office_glass', 72)
    panel(X0 + t / 2, YI, X0 + t / 2, Y0, [.035, .86, 1.70, 2.54, YI - Y0 - .035]); panel(X0 + .09, Y0 + t / 2, dx0, Y0 + t / 2, [0.0, dx0 - X0 - .125]); panel(dx1, Y0 + t / 2, XI, Y0 + t / 2, [.035, .78, XI - dx1 - .035])
    wood((dx1 - dx0 + .02, t, Z - 2.06), ((dx0 + dx1) / 2, Y0 + t / 2, (Z + 2.06) / 2), I)
    for s_ in (-1, 1): wood((.018, .12, 2.05), ((dx0 + dx1) / 2 + s_ * (dx1 - dx0) / 2, Y0 + t / 2, 1.025), G)
    # inside lining of the two outer walls, skirting, window reveal
    y1 = YI - .03; x1 = XI - .03; wc, ww, wz0, wz1 = WIN_OFF
    def lin(x0, y0, x1_, y1_, z0, z1): d = V((x1_ - x0, y1_ - y0, 0)); L = d.length; d.normalize(); nu, nv = max(1, round(L / .4)), max(1, round((z1 - z0) / .4)); b.sheet(lambda u, v: V((x0, y0, 0)) + d * L * u + V((0, 0, z0 + (z1 - z0) * v)), nu, nv, 'plaster', '#d6cfb8')
    lin(X0 + t, y1, x1, y1, 0, Z); lin(x1, y1, x1, wc + ww / 2, 0, Z); lin(x1, wc - ww / 2, x1, Y0 + t, 0, Z); lin(x1, wc + ww / 2, x1, wc - ww / 2, 0, wz0); lin(x1, wc + ww / 2, x1, wc - ww / 2, wz1, Z)
    wood((x1 - X0 - t, .018, .11), ((X0 + t + x1) / 2, y1 - .009, .055), G); wood((.018, y1 - Y0 - t, .11), (x1 - .009, (y1 + Y0 + t) / 2, .055), G)
    b.box((.1, .23, Z), (FRAMES[3], YI - .13, Z / 2), 'plaster', '#d6cfb8', bev=.006)     # the frame column, boxed in
    b.box((x1 - X0 - t, y1 - Y0 - t, .006), ((X0 + t + x1) / 2, (y1 + Y0 + t) / 2, .003), 'vinyl_floor', bev=0); b.box((dx1 - dx0, .11, .012), ((dx0 + dx1) / 2, Y0 + t / 2, .006), 'alloy_cast', bev=.004)
    b.box((XI - X0 - t, YI - Y0 - t, .012), ((X0 + t + XI) / 2, (YI + Y0 + t) / 2, Z - .006), 'ceiling_tile', bev=0)
    for i in range(7): y = Y0 + .1 + i * .53; b.box((XI - X0, .05, .145), ((XI + X0) / 2, y, Z + .0725), 'wood_ply', '#cbb89a', bev=.003)   # joists, bare on top
    for i in range(3): b.box((1.085, YI - Y0 - .0, .018), (X0 + .545 + i * 1.095, (YI + Y0) / 2, Z + .155), 'wood_ply', ['#c9b592', '#b9a888', '#c4b08e'][i], bev=.002)
    b.box((.03, YI - Y0, .16), (X0 - .015, (YI + Y0) / 2, Z + .078), 'wood_painted', G, bev=.003); b.box((XI - X0 + .03, .03, .16), ((XI + X0) / 2 - .015, Y0 - .015, Z + .078), 'wood_painted', G, bev=.003)
    o = b.done(parent=root, ground=0, rays=14); gl = g.done(parent=root, ao=False); uvm = gl.data.uv_layers['mask'].data; [setattr(uvm[l], 'uv', ((0, 1), (1, 1), (1, 0), (0, 0))[q % 4]) for p in gl.data.polygons for q, l in enumerate(p.loop_indices)]
    # the door, hinge on the left as seen from the shop
    W = dx1 - dx0 - .03; h = empty('hinge_door_office', (dx1 - .012, Y0 + .002, 0), parent=root); d = B('office_door_leaf', 73); H = 2.03; c = -W / 2; dd = '#a88f66'; tk = .038; y = tk / 2
    for sz, at in (((.095, tk, H), (-.0475, y, H / 2 + .012)), ((.095, tk, H), (-W + .0475, y, H / 2 + .012)), ((W - .19, tk, .1), (c, y, H - .038)), ((W - .19, tk, .16), (c, y, .092)), ((W - .19, tk, .12), (c, y, .96))): d.box(sz, at, 'wood_painted', dd, bev=.004)
    d.box((W - .18, .012, .74), (c, y, .53), 'wood_painted', dd, bev=.002); w2, z0, z1 = W - .19, 1.02, H - .088
    d.raw([(c - w2 / 2, y, z0), (c + w2 / 2, y, z0), (c + w2 / 2, y, z1), (c - w2 / 2, y, z1)], [[0, 1, 2, 3]], [(0, 0), (w2, 0), (w2, 1), (0, 1)], 'glass_clear', None)
    for s_ in (-1, 1): [d.box(sz, at, 'wood_painted', dd, bev=.003) for sz, at in (((w2, .01, .014), (c, y + s_ * .012, z0 + .007)), ((w2, .01, .014), (c, y + s_ * .012, z1 - .007)), ((.014, .01, z1 - z0), (c - w2 / 2 + .007, y + s_ * .012, (z0 + z1) / 2)), ((.014, .01, z1 - z0), (c + w2 / 2 - .007, y + s_ * .012, (z0 + z1) / 2)))]
    handle(d, -W + .05, tk + .002, 1.0, 1, 1); handle(d, -W + .05, -.002, 1.0, 1, -1); d.pr('sign_office', w=.34, at=(c, y - .0035, 1.62), rot=(0, 0, 180))
    for z in (.22, 1.85): d.cyl(.007, .09, (.002, -.002, z), mat='steel_bare', n=10)
    d.done(parent=h); col((W, tk, H), (c, y, .01), h, name='door_office')
    for x0, x1_ in ((X0, dx0), (dx1, XI)): col((x1_ - x0, t, Z), ((x0 + x1_) / 2, Y0 + t / 2, 0), root, name='office')
    col((t, YI - Y0, Z), (X0 + t / 2, (YI + Y0) / 2, 0), root, name='office'); col((XI - X0, YI - Y0, .16), ((XI + X0) / 2, (YI + Y0) / 2, Z), root, name='office'); col((dx1 - dx0, t, Z - 2.05), ((dx0 + dx1) / 2, Y0 + t / 2, 2.05), root, name='office'); out(root, 'office')

only = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
for fn in (floor, brick, cladding, frame, roof, windows, shutter, door_out, office):
    if not only or fn.__name__ in only: fn(); save('shell_' + fn.__name__)
print('TOTAL', total)
