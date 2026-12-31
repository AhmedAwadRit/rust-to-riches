"""What all three Stallards share: grid lines for their panels, the pillar, the anvil badge, block letters, steel wheels, round lamps."""
from car import *
from kit import *
from common_shape import *
def zlevels(lo, hi, low=(), waist=None, rib=(), n=9, m=7):
    """Grid lines for the side chart: they follow the pressed ribs and the shoulder on their way up."""
    flat = lambda z: (lambda w, z=z: np.full(np.shape(w), z)); L = [flat(z) for z in low]; r = sorted(c + d for c in rib for d in (-.0158, -.0085, .0085, .0158))
    if rib: L += [flat(z) for z in np.linspace(lo, r[0] - .016, n)] + [flat(z) for z in r] + [lambda w, t=t: lerp(r[-1] + .004, zs(w) - .014, t) for t in (.25, .5, .75, 1)]
    else: L += [lambda w, t=t: lerp(lo, zs(w) - .014, t) for t in np.linspace(0, 1, n + 3)]
    L += [lambda w, d=d: zs(w) + d for d in (-.0045, 0, .0045, .014)]
    if hi is None: return L
    return L + [lambda w, t=t: lerp(zs(w) + .014, waist - .012, t) for t in (.5, 1)] + [flat(z) for z in np.linspace(waist - .012, hi, m)[1:]]
def door_part(d, z=None):
    """The door gap from the shoulder at the front, over the top and down to the front lower corner, for the body side."""
    z = float(zs(YD)) if z is None else z; i = np.argmin(np.linalg.norm(d - [YD, z], axis=1)); q = np.roll(d, -i, 0); up = q[1, 1] > q[0, 1]; q = q if up else np.vstack([q[:1], q[1:][::-1]]); k = np.nonzero(np.abs(q[:, 1] - SILL) < 1e-6)[0]; return np.vstack([q[:k[-1] + 1], [[YD, SILL]]])
def pillar(PE, z0, z1, zc, ns=22, nt=8, off=V(-.06, -.07, -.05), skirt=2.4):
    """A pillar outside, with a skirt that goes on below the hood line: from the drip rail over the corner to the windshield rubber. PE is y where the roof panel takes over, z0 and z1 the ends on the glass."""
    r = rail(.01); r = r[r[:, 0] > PE]; r = resample(r, n=ns); C1, _ = SIDE(r); z = np.linspace(z0, z1, ns); x = XS(z) - .02 * sstep((z - zc) / .06); C2 = ws_pt(x, z); O = (C1 + C2) / 2 + off; t = np.linspace(0, 1, nt + 1)
    a, b = unit(C1 - O), unit(C2 - O); w = np.arccos((a * b).sum(1))[:, None]; D = np.stack([(np.sin((1 - k) * w) * a + np.sin(k * w) * b) / np.sin(w) for k in t], 1); lo = np.zeros(D.shape[:2]); hi = lo + .5
    for _ in range(34): m = (lo + hi) / 2; i = body((O[:, None] + D * m[..., None]).reshape(-1, 3)).reshape(m.shape) < 0; lo = np.where(i, m, lo); hi = np.where(i, hi, m)
    P = O[:, None] + D * lo[..., None]; N = SIDE.nrm(P.reshape(-1, 3)).reshape(P.shape); return np.concatenate([P[:1] - (P[1:2] - P[:1]) * skirt, P]), np.concatenate([N[:1], N])
def lines_of(o, k):
    """First and last point of piece k in the finished outline (panel() may turn it round)."""
    P = []; tag = []
    for i, (q, _) in enumerate(o): q = A(q); q = q[1:] if len(P) and np.linalg.norm(P[-1] - q[0]) < 1e-6 else q; P += list(q); tag += [i] * len(q)
    if np.linalg.norm(P[0] - P[-1]) < 1e-6: P.pop(); tag.pop()
    P = A(P); tag = A(tag); tag = tag[::-1] if area2(P) < 0 else tag; ix = np.nonzero(tag == k)[0]; return ix[0] + 1, ix[-1] - 1
LIP = [.012, .019, .026, .033, .041, .050, .064]                # rows of quads round a wheel opening
# ---- signs
GLYPH = {'S': [[(0,0),(.56,0),(.68,.12),(.68,.47),(.56,.59),(.2,.59),(.2,.8),(.68,.8),(.68,1),(.12,1),(0,.88),(0,.53),(.12,.41),(.48,.41),(.48,.2),(0,.2)]], 'T': [[(.24,0),(.44,0),(.44,.8),(.68,.8),(.68,1),(0,1),(0,.8),(.24,.8)]], 'L': [[(0,0),(.64,0),(.64,.2),(.2,.2),(.2,1),(0,1)]],
    'A': [[(0,0),(.2,0),(.2,.3),(.48,.3),(.48,0),(.68,0),(.68,.88),(.56,1),(.12,1),(0,.88)], [(.2,.48),(.48,.48),(.48,.8),(.2,.8)]], 'R': [[(0,0),(.2,0),(.2,.36),(.3,.36),(.47,0),(.69,0),(.5,.37),(.56,.37),(.68,.49),(.68,.88),(.56,1),(0,1)], [(.2,.54),(.48,.54),(.48,.82),(.2,.82)]],
    'D': [[(0,0),(.54,0),(.68,.14),(.68,.86),(.54,1),(0,1)], [(.2,.2),(.44,.2),(.48,.24),(.48,.76),(.44,.8),(.2,.8)]], 'H': [[(0,0),(.2,0),(.2,.4),(.48,.4),(.48,0),(.68,0),(.68,1),(.48,1),(.48,.6),(.2,.6),(.2,1),(0,1)]], 'U': [[(.12,0),(.56,0),(.68,.12),(.68,1),(.48,1),(.48,.2),(.2,.2),(.2,1),(0,1),(0,.12)]],
    'E': [[(0,0),(.64,0),(.64,.2),(.2,.2),(.2,.41),(.56,.41),(.56,.59),(.2,.59),(.2,.8),(.64,.8),(.64,1),(0,1)]], 'Y': [[(.24,0),(.44,0),(.44,.38),(.68,.66),(.68,1),(.48,1),(.48,.72),(.34,.56),(.2,.72),(.2,1),(0,1),(0,.66),(.24,.38)]],
    'Q': [[(.12,0),(.46,0),(.58,-.1),(.72,.02),(.66,.1),(.68,.14),(.68,.88),(.56,1),(.12,1),(0,.88),(0,.12)], [(.2,.2),(.48,.2),(.48,.8),(.2,.8)]], 'B': [[(0,0),(.56,0),(.68,.12),(.68,.42),(.6,.5),(.68,.58),(.68,.88),(.56,1),(0,1)], [(.2,.2),(.48,.2),(.48,.4),(.2,.4)], [(.2,.6),(.48,.6),(.48,.8),(.2,.8)]]}
def word(txt, M, h, mat='chrome', t=.002, kx=1.0, gap=.17):
    """Block letters as small plates, centered on the origin of M, x to the reader's right."""
    m = MB(); W = [max(p[0] for p in GLYPH[c][0]) * kx + gap * kx for c in txt]; x = -(sum(W) - gap * kx) / 2
    for c, w in zip(txt, W): g = [(A(q, float) * [kx, 1] + [x, -.5]) * h for q in GLYPH[c]]; plate(m, g[0], t, g[1:], M, min(h * .012, t * .4), mat, False); x += w
    return m
ANVIL = A([(-.46,-.50),(.46,-.50),(.46,-.34),(.22,-.24),(.17,-.02),(.30,.10),(.56,.14),(.56,.44),(-.40,.44),(-.62,.36),(-1.0,.27),(-.62,.10),(-.30,.05),(-.17,-.03),(-.22,-.24),(-.46,-.34)]) + [.20, .03]
def anvil(M, h):
    """The maker's sign: an anvil in orange enamel with a bright rim. h is its height."""
    m = MB(); o = ccw(ANVIL * h); plate(m, offset2(o, -.040 * h), .045 * h, (), M, .010 * h, 'chrome', False); T = M.copy(); T[:3, 3] += M[:3, 2] * .040 * h; plate(m, o, max(.022 * h, .0024), (), T, .006 * h, 'enamel_orange', False); return m
# ---- lamps
def fixn(m, d):
    """Turns every patch of a flat piece to face d."""
    for q in m.p:
        x = q['P'][q['F'][len(q['F']) // 2]]
        if np.cross(x[1] - x[0], x[-1] - x[0]) @ A(d) < 0: q['F'] = turned(q['F']); q['UV'] = turned(q['UV']); q['N'] = None if q['N'] is None else turned(q['N'])
    return m
def round_lamp(c, r=.089, n=32):
    """Seven inch sealed lamp looking forward, c the middle of its glass. -> bowl with rim and bulb, glass"""
    from common_trim import bulb, lens
    M = xf(c, (0, 1, 0)); m = MB(); lathe(m, [(r * (.12 + .86 * k), -.062 + .055 * k ** 2) for k in np.linspace(0, 1, 7)], n, M, 'reflector'); m.flip(); lathe(m, [(r + .011, -.010), (r + .011, .003), (r + .008, .0075), (r + .002, .0075), (r - .003, .002), (r - .003, -.008)], n, M, 'chrome'); B = xf(c + V(0, -.058, 0), (0, 1, 0)); lathe(m, [(r * .13, 0), (r * .13, .003), (0, .004)], 12, B, 'steel_zinc'); bulb(m, B, .007, .030)
    g = MB(); C = Func(lambda ab: np.stack([c[0] + ab[:, 0], c[1] + .015 * (1 - (ab ** 2).sum(1) / r ** 2), c[2] + ab[:, 1]], 1), -1); a = np.linspace(-r, r, 25)[1:-1]; lens(g, C, circle2((0, 0), r - .002, n), a, a[::2], 'lens_clear', 0, amp=.16, pitch=r / 5.5, ax=V(1, 0, 0), thick=.005); return m, g
def tub(ch, loop, d=.045, k=.84, wall='plastic_black', back='reflector'):
    """Housing behind a lamp glass: walls seen from both sides and a bright floor."""
    P0, N = ch(loop, -.004); n = unit(N.mean(0)); c = P0.mean(0); P1 = c + (P0 - c) * k; P1 -= n * ((P1 - c) @ n)[:, None] * .6 + n * d; m = MB(); grid(m, np.stack([P0, P1]), cv=True, mat=wall); o = MB(); o.p = [dict(q) for q in m.p]; m.join(o.flip()); cap(m, P1, n, back); return m
# ---- steel bumpers
def shelf(P, y0, z, mat='plastic_black'):
    """Plate that closes a bumper on top, from its line P back to y0."""
    q = offset2(np.vstack([P * [-1, 1, 1], P[::-1][1:]])[:, :2], .012, False); q = q if abs(q[len(q) // 2, 1]) < abs(P[-1, 1]) else offset2(np.vstack([P * [-1, 1, 1], P[::-1][1:]])[:, :2], -.012, False); q[0, 1] = q[-1, 1] = y0; v, t = fill2(q); m = MB(); N = np.zeros(t.shape + (3,)); N[..., 2] = 1; X = np.column_stack([v, np.full(len(v), z)]); m.add(X, t, v[t], N, mat); m.add(X - V(0, 0, .002), t[:, ::-1], v[t[:, ::-1]], -N, mat); return m
def bumper_line(front, y0, z=.6, R=.075, dx=.012):
    """Half path from its end on the side to the middle: down the side, round the corner, across parallel to the body."""
    f = (lambda x: float(FRONT(x, z)) + BUMP[0]) if front else (lambda x: float(REAR(x, z)) - BUMP[1]); xs = float(WIDE(y0)) + dx
    q = rpoly([(xs, y0), (xs, f(xs), R)] + [(x, f(x)) for x in np.linspace(xs - .10, 0, 9)], .10, closed=False, arc=7); return np.column_stack([q, 0 * q[:, 0]])
def steel(P, prof, front, t=.0035, mat='chrome'):
    """Pressed sheet along a half path and its mirror. prof is (out, z) from the upper inside round the face to the lower inside."""
    F = np.vstack([P * [-1, 1, 1], P[::-1][1:]]); F = F if front else F[::-1]; m = MB(); o = rpoly(prof, .08, closed=False, arc=4) * [-1, 1]; i = offset2(o, t, False); i = i if np.linalg.norm(i - i.mean(0), axis=1).mean() < np.linalg.norm(o - o.mean(0), axis=1).mean() else offset2(o, -t, False)
    sweep(m, F, np.vstack([o, i[::-1]]), V(0, 0, 1), caps=False, mat=mat, ang=35); T, S_, U = frames(F, V(0, 0, 1))
    for k, sg in ((0, -1), (-1, 1)): e = MB(); grid(e, np.stack([F[k] + S_[k] * q[:, :1] + U[k] * q[:, 1:] for q in (o, i)]), mat=mat); m.join(fixn(e, T[k] * sg))
    return m, F
# ---- wheels
def wheel15(holes=8, hr_=.0158, hz=.1285):
    """Pressed steel wheel, 15 inches, wide, five bolts, round holes under the rim. Built around the wheel center, outboard = +x."""
    from common_wheels import wm, to_size, solid
    m = MB(); mat = 'steel_wheel'; n = 40; o = [(.1385, .010), (.1405, .022), (.1565, .032), (.1590, .050), (.1660, .0575), (.1735, .0595), (.1738, .0625), (.1700, .0637), (.1595, .0580), (.1548, .0500), (.1525, .0345), (.1380, .0260), (.1380, -.004), (.1485, -.015), (.1502, -.050), (.1600, -.0590), (.1715, -.0637), (.1738, -.0610), (.1690, -.0575), (.1585, -.0520), (.1560, -.012), (.1405, -.002)]
    g = MB(); lathe(g, o, n, wm((0, 0, 0)), mat, closed=True, ang=40); q = g.p[0]; c = q['P'][q['F']]; nn = np.cross(c[:, 1] - c[:, 0], c[:, 2] - c[:, 0]); g.flip() if nn[np.argmax(c.mean(1)[:, 0])][0] < 0 else None; m = to_size(m.join(g)); k = np.interp(.1385, [.115, .166], [.115, RIM_R])
    h = Spline([(.050, .0405), (.060, .0405), (.0865, .0405), (.0920, .0430), (.0985, .0530), (.1050, .0570), (.1120, .0545), (.1240, .0450), (.1380, .0340), (k, .0265)]); Rm = .115; L = 2 * np.pi * Rm
    for s, off in ((1, 0), (-1, -.0036)):
        fn = lambda ab, off=off: np.stack([h(ab[:, 1]) + off, ab[:, 1] * np.cos(ab[:, 0] / Rm), ab[:, 1] * np.sin(ab[:, 0] / Rm)], 1); ch = Func(fn, 1); _, N = ch(np.array([[.1, .07]])); ch.sign = s if N[0][0] > 0 else -s; kk = 40; u = np.linspace(0, L, kk + 1); a, b = .0500, k + .0005; v = np.linspace(a, b, 5)
        out = [(np.stack([u, 0 * u + a], 1), BUTT), (np.stack([0 * v + L, v], 1), BUTT), (np.stack([u[::-1], 0 * u + b], 1), BUTT), (np.stack([0 * v, v[::-1]], 1), BUTT)]; t = np.arange(14) / 14 * 2 * np.pi
        H_ = [([tuple(p) for p in np.stack([(i + .5) * L / holes + hr_ * np.cos(t) * Rm / hz, hz + hr_ * .82 * np.sin(t)], 1)], edge(gap=0, r=.0018, fold=.0024 if s > 0 else 0, seg=2 if s > 0 else 0)) for i in range(holes)]; g = MB(); panel(g, ch, out, H_, us=u[1:-1] if s > 0 else u[2:-1:4], vs=[.058, .074, .0865, .091, .095, .0985, .1035, .108, .1135, .1435] if s > 0 else [.075, .095, .113], cell=.014, mat=mat, clear=.2); m.join(g)
    for i in range(WHEEL_BOLTS): a = i * 2 * np.pi / WHEEL_BOLTS + np.pi / 2; lathe(m, [(.0165, .0004), (.0150, .0014), (.0105, .0002)], 14, wm((0, BOLT_R * np.cos(a), BOLT_R * np.sin(a)), .0405), mat, ang=20)
    a = -1.15; tube(m, [(.040, .160 * np.cos(a), .160 * np.sin(a)), (.056, .157 * np.cos(a), .157 * np.sin(a)), (.076, .154 * np.cos(a), .154 * np.sin(a))], [.0052, .0042, .0034], 8, 'rubber'); return m
def hubcap():
    """Bright cap over the bearing with the anvil pressed into it."""
    from common_wheels import wm
    m = MB(); lathe(m, [(.0505, .0400), (.0515, .0440), (.0480, .0600), (.0440, .0720), (.0400, .0755), (.0370, .0745), (.0350, .0725), (0, .0725)], 28, wm((0, 0, 0)), 'chrome', ang=30); q = m.p[-1]; x = q['P'][q['F']]; nn = np.cross(x[:, 1] - x[:, 0], x[:, 2] - x[:, 0]); m.flip() if nn.sum(0)[0] < 0 else None
    plate(m, ccw(ANVIL * .036), .0018, (), xf((.0724, 0, 0), (1, 0, 0), (0, 1, 0)), .0005, 'enamel_orange', False); return m
