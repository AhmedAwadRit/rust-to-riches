"""Parts that every engine of the shop is made of, by measure: rods, caps, rockers, pulleys, belts, chains, fans, hoses.

The four's own scripts lend the rest: arc, gear, coil, piston_top, clutch_piece (parts_rotating), nipple, screw, plug_piece, filter_piece, thermostat_piece (parts_outside),
helical (parts_gearbox), sensor (parts_core).
"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
import belts
import fasteners as Fa
from parts_rotating import arc, gear, coil, piston_top, clutch_piece, GROUND, RAW
from parts_outside import nipple, plug_piece, filter_piece, thermostat_piece, starter_piece, outward, flip_out
from parts_core import sensor
from parts_gearbox import helical

ALC, ALM, MILL, ZINC, BLACK, PAINT = 'alloy_cast', 'alloy_machined', 'iron_machined', 'steel_zinc', 'steel_black', 'steel_painted'
yz = lambda x, q: V(x, q[0], q[1])


def hx(af, h, flange=0, mat='steel_zinc', hole=0, segs=8, **k):
    """Head of a bolt that never comes off: the look of fasteners.hexhead at half its triangles."""
    if hole:
        return Fa.hexhead(af, h, flange, mat, hole, washer_seg=segs)
    R = af / 2 / np.cos(np.pi / 6)
    p = extrude(circle((0, 0), R, 6), 'z', 0, h, (0, h * .16), mat=mat)
    keep = p.v[p.t][:, :, 2].max(1) > .01
    p = Piece(p.v, p.t[keep], p.m[keep], None if p.n is None else p.n[keep])
    return join(p, lathe([(flange, 0), (flange, 1.1), (R * .9, 1.7)], segs=segs, mat=mat, wave=lambda i, r, a: r)) if flange else p


def screw(p, d, r=3.2, h=2, mat='steel_zinc', cross=False):
    """Small fixed screw: its slot is drawn on, not cut."""
    s = lathe([(r, -1), (r, h * .5), (r * .7, h), (0, h)], segs=8, mat=mat)
    q = polys(np.array([(-r * .92, -r * .13, h + .03), (r * .92, -r * .13, h + .03), (r * .92, r * .13, h + .03), (-r * .92, r * .13, h + .03)]), [[0, 1, 2, 3]], BLACK)
    return join(shade(s), shade(q)).along(d, p)


def save_at(name, p, frame):
    """Store a part that was built in a frame of its own (rows, origin)."""
    m, o = frame
    p = p.turn(*m, o)
    if p.uv is not None:                               # only threads keep the texture's place, the rest is laid out anew where it now stands
        p.uv = np.where((p.m == G.MI['steel_thread'])[:, None, None], p.uv, G.box_uv(p))
    store.save(name, p, o)


def moved(d, *builders, flip=False, **set_):
    """Build parts of another engine's script that stand d away from their place here. flip: and on the other side of the engine.
    set_: numbers of the table that engine has otherwise."""
    d, m = np.asarray(d, float), np.array([1, -1, 1]) if flip else np.ones(3)
    save, seats, old = store.save, [(f.seat, f.d) for f in L.F], {k: getattr(L, k, None) for k in set_}

    def put(name, p, origin=None, **k):
        own_ = None if p.uv is None else np.abs(p.uv - G.box_uv(p)).max((1, 2)) > 1e-3
        if flip:
            p = Piece(p.v * m, p.t[:, ::-1], p.m, None if p.n is None else p.n[:, ::-1] * m, None if p.uv is None else p.uv[:, ::-1])
        q = p.move(d)
        if p.uv is not None:                                # the texture stays with the place, except where a piece has a layout of its own
            q.uv = np.where(own_[:, None, None], p.uv, G.box_uv(q))
        return save(name, q, None if origin is None else np.asarray(origin, float) * m + d, **k)
    store.save = put
    try:
        for f in L.F:
            f.seat, f.d = (f.seat - d) * m, f.d * m
        for k, v in set_.items():
            setattr(L, k, v)
        for b in builders:
            b()
    finally:
        store.save = save
        for f, q in zip(L.F, seats):
            f.seat, f.d = q
        for k, v in old.items():
            setattr(L, k, v)


def ring(prof, c, d, segs, mat, **k):
    return lathe(prof, c, d, segs, mat, closed=True, **k)


def blind(p, d, r, segs=8, mat=BLACK):
    """A dark disc: a hole nobody looks into."""
    return lathe([(r, .03), (0, .03)], p, d, segs, mat)


def keep_only(p, sel):
    """The triangles of a piece that are picked, without loose points."""
    t = p.t[sel]
    u, i = np.unique(t, return_inverse=True)
    return Piece(p.v[u], i.reshape(-1, 3), p.m[sel])


def pressed(sdf, cut, mat, th=1.4, h=1.7, tris=2600, angle=40, drop=None):
    """Sheet steel pressed over a shape: skin of the Sdf, open where `cut` takes it off, given a thickness. drop: another test for faces to leave out."""
    p = solid(sdf, mat, h, tris * 3, normals=False)
    p = boolean(p, [slab(*c, 'copper') for c in cut])
    p = tidy(p, tris)
    p = keep_only(p, p.m != G.MI['copper'])
    if drop is not None:
        p = keep_only(p, ~drop(p))
    return shade(shell(p, th), angle)


# ---- crank train -------------------------------------------------------------------------------------------------------
def piston(k, segs=20):
    """Piston, pin and rings, 72 mm across at k = 1, pin in the origin. The rings are bands on the wall, no grooves: eight of these have to be cheap."""
    top = shade(lathe([(35.9, 9.4), (35.95, 13.1), (35.7, 16.8), (35.95, 18.6), (35.6, 22.4), (35.95, 24.0), (35.4, 31.2), (34.4, 32), (24.5, 32), (23.2, 30.4), (0, 30.4)], (0, 0, 0), Z, segs, ALM,
                      mats=['steel_bare', None, 'spring_steel', None, 'spring_steel'] + [None] * 5), 24)
    a = np.arange(segs) * 2 * np.pi / segs
    side = np.abs(np.cos(a)) > .72                    # skirt cut away where the pin's ends and the counterweights are
    lo = np.where(side, 1.0, -22.0)
    up = np.c_[35.9 * np.cos(a), 35.9 * np.sin(a), np.full(segs, 9.4)]
    dn = np.c_[np.where(side, 34.5, 35.7) * np.cos(a), np.where(side, 34.5, 35.7) * np.sin(a), lo]
    ui, di = up * (.88, .88, 1), dn * (.9, .9, 1)
    P = np.concatenate([up, dn, di, ui])
    F = []
    for i in range(segs):
        j = (i + 1) % segs
        F += [[segs + i, segs + j, j, i], [2 * segs + i, 2 * segs + j, segs + j, segs + i], [3 * segs + i, 3 * segs + j, 2 * segs + j, 2 * segs + i]]
    F.append(list(range(3 * segs, 4 * segs))[::-1])
    sk = shade(polys(P, F, ALC), 40)
    n = sk.fn()[:, 2] < -.9
    boss = [lathe([(0, 0), (13, 0), (13, 16), (0, 16)][1:3] + [(9, 16)], (sx * 13.4, 0, 0), X * sx, 9, ALC) for sx in (1, -1)]
    pin = lathe([(5.4, -29), (9, -29), (9, 29), (5.4, 29)], (0, 0, 0), X, 9, 'steel_chrome')
    return join(top, sk, *[shade(b) for b in boss], shade(pin)).scale(k)


def rod_and_piston(k, ln, w, r_pin, by, M, eye=13.6, h=1.6, tris=230, lean=0):
    """Piston scaled by k from the 72 mm one, rod of length ln with half its big end, bolts at +-by. Pin in the origin, +Z up the bore. lean: degrees of the rod about X."""
    big, sh = r_pin + 2.0, r_pin + 9.5
    r = Sdf()
    r.add(cyl((-10.5 * k, 0, 0), (10.5 * k, 0, 0), eye * k, r=2), k=0)
    r.add(ext([(-8.5 * k, -8 * k), (8.5 * k, -8 * k), (12 * k, -ln + 28), (-12 * k, -ln + 28)], 'x', -8.5, 8.5, r=2), k=6)
    r.add(cyl((-w / 2, 0, -ln), (w / 2, 0, -ln), sh, r=1.5), k=9)
    for y in (by, -by):
        r.add(cyl((0, y, -ln - 8), (0, y, -ln + 18), min(M + 1.5, w / 2 - .3), M + .8, r=1.6), k=4)
    for sx in (1, -1):
        r.cut(ext([(-4.8 * k, -20 * k), (4.8 * k, -20 * k), (7.4 * k, -ln + 40), (-7.4 * k, -ln + 40)], 'x', min(sx * 3, sx * 30), max(sx * 3, sx * 30), r=1.6), k=1.2)
    cuts = [[slab((-60, -90, -ln - 80), (60, 90, -ln), MILL)], [lathe([(0, -50), (big, -50), (big, 50), (0, 50)], (0, 0, -ln), X, 32, 'g_iron')], [lathe([(0, -50), (9.1 * k, -50), (9.1 * k, 50), (0, 50)], (0, 0, 0), X, 20, 'g_iron')]]
    cuts.append([slab((sx * w / 2, -90, -ln - 80), (sx * (w / 2 + 20), 90, -ln + 60), MILL) if sx > 0 else slab((-w / 2 - 20, -90, -ln - 80), (-w / 2, 90, -ln + 60), MILL) for sx in (1, -1)])
    p = machine('rod', r, RAW, cuts, h=h, tris=tris)
    shl = extrude(np.concatenate([arc(big, 0, 180, 7), arc(r_pin + .05, 180, 0, 7)]) + [0, -ln], 'x', -w / 2 + .8, w / 2 - .8, 0, mat='steel_chrome')
    st = []
    for y in (by, -by):
        st.append(Fa.shank(M, 44, pitch=1.0, segs=6).move((0, y, -ln + 2)))
        st.append(extrude(circle((0, 0), M * .82, 8, 22.5), 'z', 0, 5, 0, mat=BLACK).move((0, y, -ln + 17.6)))
    return join(piston(k), join(p, shl, *st).rot(X, lean))


def rod_cap(w, r_pin, by, M, h=1.3, tris=190, seat=33):
    """Lower half of the big end. Crank pin in the origin, +Z toward the piston; the nuts sit on z = -seat."""
    big, sh = r_pin + 2.0, r_pin + 9.0
    s = Sdf().add(cyl((-w / 2, 0, 0), (w / 2, 0, 0), sh, r=1.5), k=0)
    for y in (by, -by):
        s.add(cyl((0, y, -seat - 3), (0, y, 8), min(M + 2.4, w / 2 - .2), min(M + 1.8, w / 2 - .5), r=1.4), k=4)
    s.add(ext([(-12, -r_pin), (12, -r_pin), (8, -sh - 4.5), (-8, -sh - 4.5)], 'x', -4.6, 4.6, r=1.8), k=4)
    cuts = [[slab((-60, -90, 0), (60, 90, 60), MILL)], [lathe([(0, -50), (big, -50), (big, 50), (0, 50)], (0, 0, 0), X, 32, 'g_iron')], [spotface((0, y, -seat), -Z, M + 1.6, 14, MILL) for y in (by, -by)]]
    cuts.append([slab((w / 2, -90, -80), (w / 2 + 20, 90, 60), MILL), slab((-w / 2 - 20, -90, -80), (-w / 2, 90, 60), MILL)])
    p = machine('rod_cap', s, RAW, cuts, h=h, tris=tris)
    return join(p, extrude(np.concatenate([arc(r_pin + .05, 180, 360, 9), arc(big, 360, 180, 9)]), 'x', -w / 2 + .8, w / 2 - .8, 0, mat='steel_chrome'))


def crank_web(throw, rp, w, R, x0, x1, ch=2.4, low=None):
    """One web: round the pin at +Z, across the main journal, with its counterweight as a foot of radius R (low: no foot, this radius instead)."""
    b = np.degrees(np.arcsin((w - rp) / throw))
    n, m = (9, 13) if LIGHT else (15, 21)
    top = arc(rp, b, 180 - b, n, (0, throw))
    if low:
        o = np.concatenate([top, arc(low, 180, 360, n)])
        return extrude(o, 'x', x0, x1, (ch, ch), mat=RAW, steps=1 if LIGHT else 2)
    side = [(w + .2, 8), (w + 4, 3), (w + 13, 0), (R - 2.5, -R * .1)]
    o = np.concatenate([top, [(-x, z) for x, z in side], arc(R, 189, 351, m), side[::-1]])
    o = round_poly(o, [0] * n + [7, 6, 6, 4] + [0] * m + [4, 6, 6, 7], 1 if LIGHT else 2)
    return extrude(o, 'x', x0, x1, (ch, ch), mat=RAW, steps=1 if LIGHT else 2)


def follower(psi, lift, half):
    """Lift of a flat tappet and its slope, psi in degrees from the nose of the lobe."""
    w = np.pi / 2 / np.radians(half)
    a = np.radians((np.asarray(psi, float) + 180) % 360 - 180)
    on = np.abs(a) < np.radians(half)
    return np.where(on, lift * np.cos(w * a) ** 2, 0), np.where(on, -lift * w * np.sin(2 * w * a), 0)


def lobe(nose, base, lift, half, x0, x1, c=(0, 0)):
    """A cam lobe whose nose points `nose` degrees from straight up toward +Y."""
    e = 360 / 26
    psi = np.concatenate([np.linspace(-180, -half, 5)[:-1], np.linspace(-half, half, 13), np.linspace(half, 180, 5)[1:-1]])
    a = np.radians(nose + psi)
    h, dh = follower(psi, lift, half)
    h = h + base
    return extrude(ccw(np.stack([c[0] + h * np.sin(a) + dh * np.cos(a), c[1] + h * np.cos(a) - dh * np.sin(a)], 1)), 'x', x0, x1, 0, mat=GROUND)


# ---- valve gear -----------------------------------------------------------------------------------------------------------
def valve(R, zb, tip, stem, hot, segs=14):
    """Poppet valve standing on its head: face at zb, end of the stem at tip."""
    h = 'iron_raw' if hot else GROUND
    return join(shade(lathe([(0, zb), (R, zb), (R, zb + 2.2), (R - 2.8, zb + 5), (R * .5, zb + 9), (stem, zb + 22)], (0, 0, 0), Z, segs, GROUND, mats=[h, h, GROUND, h, h]), 50),
                shade(lathe([(stem, zb + 22), (stem, tip), (0, tip)], (0, 0, 0), Z, 8, 'steel_chrome'), 50))


def spring_set(z0, z1, R, r, stem, turns=4.0):
    """Spring between a seat at z0 and the cap at z1, with the cap and its keepers."""
    a = coil(R, r, z1 - 4 - z0, turns, 7, 3, 'spring_steel').move((0, 0, z0))
    cap = lathe([(R - r, z1 - 4), (R + r + 1.2, z1 - 4), (R + r + .8, z1), (stem + 5, z1 + .6), (stem + 4.6, z1 + 3), (stem + .1, z1 + 3)], (0, 0, 0), Z, 10, 'spring_steel', mats=[None] * 4 + [GROUND])
    return join(a, shade(cap), lathe([(stem + 3, z1 - 7), (stem + 3, z1 - 4)], (0, 0, 0), Z, 8, GROUND))


def stem_seal(z, stem, mat='rubber'):
    return shade(lathe([(stem + 4.4, z - 6), (stem + 4.4, z + 1.4), (stem + 2.6, z + 3.4), (stem + 2.4, z + 4.8), (stem + 3.6, z + 5.6), (stem + 2.4, z + 6.4), (stem + .05, z + 9)], (0, 0, 0), Z, 8, mat, mats=[None] * 3 + ['spring_steel'] * 2 + [None]), 50)


def cog(n, r, w, x, c, phase=0.0, twist=0.0, bore=9.0, mat=GROUND):
    """Gear wheel n teeth, pitch radius r, w wide around x, its sides flat down to the shaft. twist: how far the teeth lean, in teeth."""
    m = 2 * np.pi * r / n
    o0 = gear(n, r - m * .36, r + m * .27, .74, .32, (0, 0), phase)
    a = twist * 2 * np.pi / n
    o1 = o0 @ np.array([[np.cos(a), np.sin(a)], [-np.sin(a), np.cos(a)]])
    b = circle((0, 0), bore, 10)
    k, q = len(o0), len(b)
    P = np.concatenate([np.c_[np.full(k, x - w / 2), o0], np.c_[np.full(k, x + w / 2), o1], np.c_[np.full(q, x - w / 2), b], np.c_[np.full(q, x + w / 2), b]])
    F = [[i, (i + 1) % k, k + (i + 1) % k, k + i] for i in range(k)]
    for o, off, first, back in ((o0, 0, 2 * k, True), (o1, k, 2 * k + q, False)):
        idx = np.r_[off + np.arange(k), first + np.arange(q)[::-1]]
        F += [list(idx[t][::-1] if back else idx[t]) for t in G.fill([o, b[::-1]])]
    return shade(polys(P, F, mat), 30).move((0, *c))


def bends(p, tol=.35):
    """A path without the points a straight line replaces to within tol: hoses and cables pay for their bends only."""
    p = np.asarray(p, float)
    if len(p) < 3:
        return p
    a, b = p[0], p[-1]; d = b - a; l = np.linalg.norm(d)
    q = np.linalg.norm(np.cross(p - a, d / l), axis=1) if l > 1e-6 else np.linalg.norm(p - a, axis=1)
    i = int(q.argmax())
    return np.concatenate([bends(p[:i + 1], tol)[:-1], bends(p[i:], tol)]) if q[i] > tol else np.array([a, b])


# ---- belts, chains, pulleys -------------------------------------------------------------------------------------------------
def v_belt(circles, x, w=5.6, deep=3.6, up=4.8):
    """Closed V-belt over (y, z, pitch radius) pulleys, counterclockwise seen from the belt end."""
    P = belts.path(circles)
    sec = [(-w, -deep), (w, -deep), (w, -deep + 1.8), (w * .6, up), (-w * .6, up), (-w, -deep + 1.8)]
    S_, s0 = [], 0
    for k, l, d in P:
        m = max(4, int(np.ceil(abs(d[3]) / np.radians(8)))) if k == 'arc' else 1
        S_ += [s0 + l * j / m for j in range(m)]
        s0 += l
    V_, Q = [], []
    for s in S_:
        p, nn = belts.at(P, s)
        V_ += [(x + a, *(p + nn * b)) for a, b in sec]
    N = len(S_)
    for i in range(N):
        k = (i + 1) % N
        Q += [[i * 6 + j, i * 6 + (j + 1) % 6, k * 6 + (j + 1) % 6, k * 6 + j] for j in range(6)]
    return outward(shade(polys(V_, Q, 'rubber'), 40))


def sprocket(n, pitch, c, x0, x1, bore, r_rol=3.1, holes=(), mat=RAW, phase=0.0):
    """Chain wheel with n teeth, two rows if it is wide."""
    rp = pitch / 2 / np.sin(np.pi / n)
    pts = []
    for i in range(n):
        a = phase + 2 * np.pi * i / n                   # a roller lies here
        for da, r in ((-.40, rp + 2.6), (-.12, rp - r_rol), (.12, rp - r_rol), (.40, rp + 2.6)):
            t = a + da * 2 * np.pi / n
            pts.append((c[0] + r * np.cos(t), c[1] + r * np.sin(t)))
    o = np.array(pts)
    return extrude(o, 'x', x0, x1, 0, holes=[circle(c, bore, 18)] + list(holes), mat=mat, side=GROUND), rp        # the chain hides that the teeth run through


def chain(pa, ra, pb, rb, n, x, w, pitch=9.525):
    """Double roller chain round two wheels (pitch circles ra at pa, rb at pb). Links stand on the pitch line, plates outside and in the middle."""
    P = belts.path([(*pa, ra), (*pb, rb)])
    T = belts.length(P)
    pos = [belts.at(P, T * i / n) for i in range(n)]
    s0 = 0
    out = []
    xs = (x - w / 2, x - w / 6, x + w / 6, x + w / 2)
    for i in range(n):
        p, q = pos[i][0], pos[(i + 1) % n][0]
        d = q - p; l = np.hypot(*d); d = d / l; m = np.array([-d[1], d[0]])
        wide = i % 2 == 0
        o = []
        for c, a0 in ((p, 90), (q, -90)):
            for a in np.radians(np.linspace(a0, a0 + 180, 3)):
                o.append(c + (np.cos(a) * d + np.sin(a) * m) * 3.9)
        o = np.array(o)
        for u in ((xs[0], xs[3]) if wide else (xs[0] + 1.5, xs[3] - 1.5)):
            pl = extrude(o, 'x', u - .65, u + .65, 0, mat='spring_steel' if wide else BLACK)
            out.append(keep_only(pl, pl.fn()[:, 0] * np.sign(u - x) > -.5))                # nobody sees the side toward the rollers
        out.append(lathe([(1.9, xs[3] + .5), (0, xs[3] + 1.3)], (0, *p), X, 6, GROUND))
        for a, b in ((xs[0] + 2.3, x - 1.6), (x, xs[3] - 2.3)):
            out.append(lathe([(3.0, a), (3.0, b)], (0, *p), X, 5, GROUND))
    return join(*out), P


def groove(R, x, w=6.4, deep=9.5, lip=3.0):
    """Outline of a V groove for a pulley's rim: R is the pitch radius, x its middle. From the back to the front."""
    ro = R + 4.2
    return [(ro - 1, x - w - lip), (ro, x - w - lip + 1), (ro, x - w), (R - deep + 3.6, x - 2.2), (R - deep + 3.6, x + 2.2), (ro, x + w), (ro, x + w + lip - 1), (ro - 1, x + w + lip)]


def fan(c, x, R, n, hub, bolts, mat=PAINT):
    """Bent steel fan: a spider of two crossed plates with riveted blades. x: the back face of the spider."""
    out = []
    o = []
    for i in range(n):
        a = 2 * np.pi * i / n
        for da, r in ((-.21, hub * 1.95), (.21, hub * 1.95), (np.pi / n, hub * 1.02)):
            o.append((c[0] + r * np.cos(a + da), c[1] + r * np.sin(a + da)))
    out.append(extrude(round_poly(o, 5, 3), 'x', x, x + 3.2, 0, holes=[circle(c, 13, 14)] + [circle(b, 4.6, 8) for b in bolts], mat=mat))
    nr, nt = 6, 5
    for i in range(n):
        a = 2 * np.pi * i / n
        rs = np.linspace(hub * 1.25, R, nr)
        V_ = []
        for j, r in enumerate(rs):
            f = j / (nr - 1)
            half = np.interp(f, [0, .25, .8, 1], [15, 26, 40, 30])
            pitch_ = np.radians(np.interp(f, [0, .28, 1], [4, 26, 20]))
            for t in np.linspace(-1, 1, nt):
                y_, x_ = t * half * np.cos(pitch_), t * half * np.sin(pitch_) + (1 - t * t) * 3.0 * min(1, f * 3)
                u, w = np.array([np.cos(a), np.sin(a)]), np.array([-np.sin(a), np.cos(a)])
                q = u * r + w * y_
                V_.append((x + 4.6 + x_, c[0] + q[0], c[1] + q[1]))
        F_ = [[j * nt + k, j * nt + k + 1, (j + 1) * nt + k + 1, (j + 1) * nt + k] for j in range(nr - 1) for k in range(nt - 1)]
        b = polys(np.array(V_), F_, mat)
        if (b.fn() @ X).mean() < 0:
            b.t = b.t[:, ::-1]
        out.append(shell(b, 1.5))
        for r in (hub * 1.45, hub * 1.78):
            for s in (0,):
                u, w = np.array([np.cos(a), np.sin(a)]), np.array([-np.sin(a), np.cos(a)])
                q = np.array(c) + u * r + w * s
                out.append(lathe([(3.5, 0), (2.6, 1.9), (0, 2.5)], (x + 5.6, *q), X, 7, ZINC))
    return join(*out)


def bent_strap(pts, w, x0, x1, slot=None, holes=(), mat=ZINC):
    """Flat steel along a (y, z) line, round ends, slot: (from, to, radius)."""
    pts = np.asarray(pts, float)
    n = len(pts)
    d = np.gradient(pts, axis=0); d /= np.linalg.norm(d, axis=1, keepdims=True)
    m = np.stack([-d[:, 1], d[:, 0]], 1)
    cap = lambda c, d_, s: [c + w * (np.cos(t) * s * d_ + np.sin(t) * s * np.array([-d_[1], d_[0]])) for t in np.linspace(-np.pi / 2, np.pi / 2, 8)[1:-1]]
    o = np.concatenate([pts - m * w, cap(pts[-1], d[-1], 1), (pts + m * w)[::-1], cap(pts[0], d[0], -1)])
    hs = [circle(h, r, 12) for h, r in holes]
    if slot is not None:
        a, b, r = slot
        hs.append(hull((a, r), (b, r), n=14))
    return extrude(ccw(o), 'x', x0, x1, .7, holes=hs, mat=mat)


def hose(pts, r, n=5, sides=8, wall=2.4, mat='rubber'):
    return shade(sweep(bends(spline(pts, n), .5), r, sides, mat, hollow=wall), 60)


def dipstick(d, e, ln, w=2.2, up=Y):
    """Dipstick whose yellow grip sits on the tube's end e, blade ln below it along -d. up: across the ring of the grip."""
    bl = extrude(rect(-w, -.7, w, .7), 'z', -ln, -ln + 54, .2, mat='steel_bare')
    rod = lathe([(0, -ln + 52), (1.5, -ln + 52), (1.5, 6)], segs=6, mat='steel_bare')
    marks = [slab((-w - .1, -.75, z), (w + .1, .75, z + 1.4), 'steel_black') for z in (-ln + 8, -ln + 28)]
    cap = lathe([(2, -12), (3.4, -12), (3.4, 0), (6.6, 0), (7, 1), (7, 7), (6, 9), (3.6, 12), (0, 13)], segs=14, mat='plastic_yellow')
    a = np.linspace(-np.pi / 2 + .25, 1.5 * np.pi - .25, 15)
    rg = sweep(np.stack([11 * np.cos(a), np.zeros(15), 24 + 12 * np.sin(a)], 1), 2.4, 7, 'plastic_yellow')
    return join(bl, rod, *marks, cap, shade(rg, 60)).along(d, e, up=up)


def boot(ln=54, r=9.0, bore=4.6, deep=12):
    """Rubber boot of a lead, open end at z = 0."""
    return lathe([(bore, deep), (bore, 0), (r, 0), (r + .3, 5), (r - .4, 6.4), (r - .8, ln - 20), (6.2, ln - 16), (3.6, ln)], segs=12, mat='rubber')


def alternator(c, R, front, rear, cuts_f=(), cuts_r=(), vents=10, pul=32.0):
    """Alternator with its pulley groove at c, shaft along X, body of radius R behind it. front, rear: functions that add the ears to the two end shields."""
    q = R / 57.5

    def shield(x0, x1, xi0, xi1, face, extra):
        s = Sdf().add(cyl(c + (x0, 0, 0), c + (x1, 0, 0), R, r=5), k=0)
        extra(s)
        s.cut(cyl(c + (xi0, 0, 0), c + (xi1, 0, 0), R - 5.5, r=3), k=1)
        for k in range(vents):
            a = 2 * np.pi * (k + .5) / vents
            u = V(0, np.cos(a), np.sin(a))
            g = .62 * np.pi / vents
            sl = np.array([(26 * np.cos(-g * .7), 26 * np.sin(-g * .7)), (46 * np.cos(-g), 46 * np.sin(-g)), (46 * np.cos(g), 46 * np.sin(g)), (26 * np.cos(g * .7), 26 * np.sin(g * .7))]) * q
            s.cut(placed(ext(round_poly(sl, 2.5, 2), 'z', -12, 12, r=.5), c + (face, 0, 0), u, z=X), k=1)
            s.cut(placed(box((R - 13, -6.2, -7), (R + 12, 6.2, 7), 2), c + ((x0 + x1) / 2 + (4 if face == x0 else -4), 0, 0), u, z=X), k=1)
        return s
    A = shield(-66, -33, -90, -39, -33, front)
    B = shield(-128, -98, -122, -90, -128, rear)
    a = machine('front shield', A, ALC, [[lathe([(0, -48), (13, -48), (13, 0), (0, 0)], c, X, 20, 'g_alloy')]] + list(cuts_f), h=1.5, tris=2000)
    b = machine('rear shield', B, ALC, list(cuts_r), h=1.5, tris=1400)
    r = lambda x: x * q
    lam = lathe([(r(53), -100), (r(57), -99.6), (r(57), -95), (r(56.2), -92), (r(57), -89), (r(57), -74), (r(56.2), -71), (r(57), -68), (r(57), -64.4), (r(53), -64)], c, X, 36, BLACK, full=True)
    cu = [lathe([(r(43), x0), (r(51.5), x0 + 2), (r(51.5), x1 - 2), (r(43), x1)], c, X, 22, 'copper', closed=True) for x0, x1 in ((-118, -99), (-64, -46))]
    bolts = []
    for k in np.radians((30, 120, 210, 300)):
        p = c + (0, r(50) * np.cos(k), r(50) * np.sin(k))
        bolts += [hx(8, 5, 0, ZINC).along(-X, p + (-127.8, 0, 0)), lathe([(0, -130), (2.4, -130), (2.4, -60), (0, -60)], p, X, 6, ZINC)]
    rot = lathe([(0, -104), (r(40), -104), (r(41), -102), (r(41), -62), (r(40), -60), (0, -60)], c, X, 22, 'spring_steel')
    disc = extrude(circle(c[1:], r(32), 20), 'x', c[0] - 28.5, c[0] - 27, 0, mat=ZINC)
    bl = []
    for k in range(11):
        t = 2 * np.pi * k / 11
        P = []
        for rr, da, w0, w1 in ((r(29), 0, .26, .26), (r(52), -.10, .22, .22)):
            for aa, xx in ((t + da - w0, -28.5), (t + da + w1, -28.5), (t + da + w1 + .01, -16.5)):
                P.append((c[0] + xx, c[1] + rr * np.cos(aa), c[2] + rr * np.sin(aa)))
        P = np.array(P); th = P.copy(); th[:, 0] += 1.3; th[2, 1:] += (P[1, 1:] - P[0, 1:]) * .08; th[5, 1:] += (P[4, 1:] - P[3, 1:]) * .08
        F = [[0, 1, 4, 3], [1, 2, 5, 4], [9, 10, 7, 6], [10, 11, 8, 7], [0, 3, 9, 6], [2, 8, 11, 5], [3, 4, 10, 9], [4, 5, 11, 10], [0, 6, 7, 1], [1, 7, 8, 2]]
        bl.append(shade(polys(np.concatenate([P, th]), F, ZINC)))
    pu = lathe([(9, -26)] + [(20, -26), (20, -14)] + groove(pul, 0) + [(20, 12.4), (18, 9), (9, 9)], c, X, 32, ZINC, closed=True, full=True)
    nut = join(hx(22, 8, 0, ZINC).along(X, c + (8.8, 0, 0)), lathe([(7, 8), (7, 14), (6.2, 15), (0, 15)], c, X, 14, 'steel_thread', mats=[None, None, 'steel_bare']))
    reg = extrude(rect(-24, -13, 24, 13, 3), 'x', -137, -127, 1.2, mat='plastic_black').rot(X, 55).move(c * (1, 1, 1) + (0, 22, 18))
    ter = [join(lathe([(0, 0), (6.4, 0), (6.4, 2.6), (3, 2.6), (3, 8.6), (0, 8.6)], segs=12, mat='plastic_red' if i == 0 else 'plastic_black', mats=[None] * 3 + ['brass'] * 2), Fa.nut(6, 10, 4.4, 1, 'brass').move((0, 0, 2.6))).along(-X, c + (-128, yy, zz)) for i, (yy, zz) in enumerate(((28, -22), (8, -36)))]
    return join(a, b, lam, *cu, *bolts, rot, disc, *bl, pu, nut, reg, *ter)
