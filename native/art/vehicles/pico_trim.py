"""Everything bolted or glued to the outside: bumpers, lamps, grille, glass, seals, handles, mirrors, wipers, badges."""
from pico_shape import *
from pico_shape import _T, _shift
from pico_skin import hatch_window, tail_loop, zlevels, flap_loop
from kit import *

YL = 1.668                            # rear edge of the lamp opening on the side
PB, RU = 'plastic_black', 'rubber'
ZB, ZF = 1, -1

def bumper_path(front, ds=.03):
    """Half path, from the wheel opening to the middle, at its outermost line, z = 0."""
    sx = lambda y: .772 + _T(y) + .0165
    if front: f = lambda P: rmax(np.abs(P[:, 0]) - sx(P[:, 1]), P[:, 1] - FRONT(P[:, 0], .5) - .078, .085); y0, c = 1.506, V(.50, 1.60); sg = 1
    else: f = lambda P: rmax(np.abs(P[:, 0]) - sx(P[:, 1]), REAR(P[:, 0], .5) - .056 - P[:, 1], .085); y0, c = -1.507, V(.50, -1.50); sg = -1
    def rays(ab):
        w = ab[:, 0]; L = abs(c[1] - y0); s = np.maximum(w - L, 0); a = np.minimum(s / .25, math.pi / 2); y = np.where(w < L, y0 + sg * w, c[1]); return np.stack([c[0] - np.maximum(s - .25 * math.pi / 2, 0), y, 0 * w], 1), np.stack([np.cos(a), sg * np.sin(a), 0 * a], 1)
    L = abs(c[1] - y0) + .25 * math.pi / 2 + c[0]; P = Chart(f, rays, 2).raw(np.stack([np.linspace(0, L, 160), np.zeros(160)], 1)); s = arclen(P)
    # close spacing round the corner, wide across the flat
    k = np.interp(np.linspace(0, 1, 26), [0, .12, .62, 1], [0, .085 / s[-1] * 1.3, .42 / s[-1], 1]); return np.stack([np.interp(k * s[-1], s, P[:, i]) for i in range(3)], 1)
def full(P): return np.vstack([P * [-1, 1, 1], P[::-1][1:]])
def bumper(front):
    m = MB(); P = bumper_path(front); F = full(P); F = F if front else F[::-1]                    # keeps the outside on the same hand
    top, bot = (.5135, .236) if front else (.530, .262)
    o = rpoly([(-.052, top - .004), (-.050, top, .003), (-.006, top, .010), (.0, top - .020), (.0, .432, .003), (-.0065, .429, .001), (-.0065, .419, .001), (.001, .416, .003), (.004, .37), (.0015, .30, .02), (-.013, bot + .008, .012), (-.050, bot, .004), (-.054, bot + .006)], .06, closed=False, arc=4)
    prof = np.stack([-o[:, 0], o[:, 1]], 1)                                                        # side axis points inward for this winding
    sweep(m, F, np.vstack([prof]), V(0, 0, 1), cprof=False, mat=PB, caps=False, ang=40)
    if (np.cross(m.p[0]['P'][m.p[0]['F'][0][1]] - m.p[0]['P'][m.p[0]['F'][0][0]], m.p[0]['P'][m.p[0]['F'][0][2]] - m.p[0]['P'][m.p[0]['F'][0][0]]) @ V(0, 0, 1)) < 0: m.flip()
    # closed ends at the wheel openings
    T, Sd, U = frames(F, V(0, 0, 1))
    for i, sg in ((0, -1), (-1, 1)):
        r = F[i] + Sd[i] * prof[:, :1] + U[i] * prof[:, 1:]; n = T[i] * sg; x = np.stack([(r - F[i]) @ Sd[i], r[:, 2]], 1); v, t = fill2(x)
        t = t if (np.cross(*(np.diff(F[i] + Sd[i] * v[t[0]][:, :1] + U[i] * v[t[0]][:, 1:], axis=0))) @ n) > 0 else t[:, ::-1]; m.add(F[i] + Sd[i] * v[:, :1] + U[i] * v[:, 1:], t, v[t], None, PB)
    return m, F
def bump_chart(front):
    """Flat-ish chart on the bumper face near the middle, (x, z)."""
    yf = (lambda x: FRONT(x, .5) + .078) if front else (lambda x: REAR(x, .5) - .056)
    return Func(lambda ab: np.stack([ab[:, 0], yf(ab[:, 0]) , ab[:, 1]], 1), -1 if front else 1)

def flutes(P, N, u, amp, pitch, ax):
    """Bends normals like molded prism ribs in a lens."""
    return unit(N + ax * (amp * np.sin(u / pitch * 2 * np.pi))[:, None])
def lens(mb, ch, loop, us, vs, mat, off, amp=.35, pitch=.011, ax=V(1, 0, 0), along=0, thick=.004):
    k = len(mb.p); panel(mb, ch.shifted(off), loop, us=us, vs=vs, e=edge(gap=.0006, r=.0012, fold=thick), mat=mat)
    for q in mb.p[k:k+2]:
        if q['F'].shape[1] in (3, 4) and len(q['F']): u = q['UV'][..., along]; q['N'] = unit(q['N'] + A(ax) * (amp * np.sin(u / pitch * 2 * np.pi))[..., None])
    return mb
def bulb(mb, M, r=.009, l=.02, mat='bulb_glass'):
    lathe(mb, [(r * .8, 0), (r, l * .35), (r * .98, l * .7), (r * .7, l * .95), (0, l * 1.05)], 10, M, mat); lathe(mb, [(r * .95, -.012), (r * .95, 0), (r * .8, .001)], 10, M, 'steel_zinc')

def lamps_front():
    """Right side. name -> MB"""
    o = {}; zt, zb = .6985, .5485; wi = float(w_face(.388, .62)[0, 0]); wm = float(w_face(.586, .62)[0, 0]); head = rpoly([(wm + .004, zb, .010), (wi, zb, .010), (wi, zt, .010), (wm + .004, zt, .010)], .03); ind = rpoly([(YL + .003, zb, .008), (wm - .001, zb, .008), (wm - .001, zt, .008), (YL + .003, zt, .008)], .02)
    m = MB(); lens(m, SIDE, head, np.linspace(wm + .012, wi - .008, 40), np.linspace(zb + .012, zt - .012, 5), 'lens_clear', -.003, amp=.22, pitch=(wi - wm) / 18, ax=V(1, .25, 0)); o['glass_head_r'] = m
    m = MB(); lens(m, SIDE, ind, np.linspace(YL + .012, wm - .009, 14), np.linspace(zb + .008, zt - .008, 27), 'lens_amber', -.003, amp=.28, pitch=.0105, ax=V(0, 0, 1), along=1); o['light_indicator_fr'] = m
    # reflector: a square-shouldered bowl, 60 mm deep
    P, _ = FACE(np.array([[.487, .6235]])); c = P[0] - V(0, .075, 0); n = 36; t = np.arange(n) / n * 2 * np.pi; hx, hz = .093, .0705; G = []
    for d in np.linspace(0, 1, 9):
        k = lerp(6., 2., 1 - d); r = .016 + (1 - .016 / .09) * .09 * d ** .55; e = 2 / k; x = np.sign(np.cos(t)) * np.abs(np.cos(t)) ** e * min(r / .09, 1) * hx; z = np.sign(np.sin(t)) * np.abs(np.sin(t)) ** e * min(r / .09, 1) * hz
        G.append(np.stack([c[0] + x, np.full(n, c[1] + .056 * d) - .040 * np.maximum(x, 0) ** 2 / hx ** 2 * d, c[2] + z], 1))
    m = MB(); G = np.stack(G, 1); grid(m, G, cu=True, mat='reflector', flip=False)
    e = 2 / 14; lx, lz = .0995, .0735; ox = c[0] + np.sign(np.cos(t)) * np.abs(np.cos(t)) ** e * lx; oz = c[2] + .0 + np.sign(np.sin(t)) * np.abs(np.sin(t)) ** e * lz; oy = np.array([float(FACE(np.array([[a, b]]))[0][0, 1]) for a, b in zip(ox, oz)]) - .007
    f = m.p[0]; x = f['P'][f['F'][0]]; 
    if np.cross(x[1] - x[0], x[2] - x[0])[1] < 0: m.flip()
    bz = MB(); grid(bz, np.stack([G[:, -1], np.stack([ox, oy, oz], 1)]), cv=True, mat='reflector'); fixf(bz.p[0], V(0, 1, 0)); m.join(bz)            # rim out to the lens, so nothing shows past the bowl
    B = xf(c + V(0, .004, 0), V(0, 1, 0)); lathe(m, [(.016, 0), (.016, .004), (.006, .006)], 16, B, 'steel_zinc'); bulb(m, B, .006, .034); lathe(m, [(.0075, .030), (.0075, .041), (0, .043)], 10, B, 'steel_zinc'); o['light_head_r'] = m
    # black housing: walls behind the lenses and the divider
    m = MB(); lp = rpoly([(YL + .001, zb - .001, .008), (wi + .003, zb - .001, .008), (wi + .003, zt + .001, .008), (YL + .001, zt + .001, .008)], .022); P0, N0 = SIDE(lp, -.004); P1 = P0 * 1; P1[:, 0] = np.minimum(P0[:, 0], .66) - .012 * (P0[:, 0] > .6); P1[:, 1] = np.minimum(P0[:, 1] - .03, 1.70); P1[:, 1] = np.maximum(P1[:, 1], 1.655)
    fl = MB(); grid(fl, np.stack([P0, P1]), cv=True, mat='plastic_black'); m.join(fl); m.join(copy(fl).flip()); a = V(.386, 1.700, .5475); b = V(.70, 1.660, .6995)
    grid(m, np.stack([[V(.385, 1.702, zb), V(.385, 1.702, zt)], [V(.60, 1.700, zb), V(.60, 1.700, zt)], [V(.69, 1.658, zb), V(.69, 1.658, zt)]]), mat='plastic_black', flip=False); fixf(m.p[-1], V(0, 1, 0))
    dv = np.array([[wm + .0015, z] for z in np.linspace(zb, zt, 5)]); D0, _ = SIDE(dv, -.001); D1 = D0 * 1; D1[:, 1] = 1.70
    for s in (-1, 1): grid(m, np.stack([D0 + V(s * .0022, 0, 0), D1 + V(s * .0022, 0, 0)]), mat='plastic_black'); fixf(m.p[-1], V(s, 0, 0))
    grid(m, np.stack([D0 + V(-.0022, 0, 0), D0 + V(.0022, 0, 0)]), mat='plastic_black'); fixf(m.p[-1], V(0, 1, 0))
    Pi, Ni = SIDE(np.array([[lerp(YL, wm, .55), .62]])); bulb(m, xf(Pi[0] - Ni[0] * .040, Ni[0]), .009, .02, 'bulb_glass'); o['lamp_front_r'] = m
    return o
def copy(m): o = MB(); o.p = [dict(q) for q in m.p]; return o
def fixf(q, d):
    """Turns a flat patch to face direction d."""
    x = q['P'][q['F'][len(q['F']) // 2]]; n = np.cross(x[1] - x[0], x[2] - x[0])
    if n @ d < 0: q['F'] = q['F'][:, ::-1]; q['UV'] = q['UV'][:, ::-1]; q['N'] = None if q['N'] is None else q['N'][:, ::-1]
def lamps_rear():
    o = {}; wo = -1.5905; zz = [.5605, .604, .655, .744, .7995]; g = .0007
    wi = lambda z: float(w_tail(.6025, z)[0, 0])
    for k, (nm, mat, ax, p) in enumerate((('light_brake_r', 'lens_red', V(0, 0, 1), .0075), ('light_reverse_r', 'lens_clear', V(0, 0, 1), .0075), ('light_tail_r', 'lens_red', V(0, 0, 1), .0075), ('light_indicator_rr', 'lens_amber', V(0, 0, 1), .0075))):
        a, b = zz[k] + g, zz[k+1] - g; rb, rt = (.012, .001) if k == 0 else ((.001, .012) if k == 3 else (.001, .001)); m = MB(); L = rpoly([(wo, a, rb), (wo, b, rt), (wi(b), b, rt), (wi(a), a, rb)], .018)
        lens(m, SIDE, L, np.linspace(wo - .008, wi(.6) + .008, 15), np.linspace(a + .004, b - .004, int((b - a) / .0028)), mat, .0015, amp=.30, pitch=p, ax=ax, along=1, thick=.007); o[nm] = m
    m = MB(); L = tail_loop(g=.0005); P0, N0 = SIDE(L, -.002); P1 = P0 * 1; P1[:, 1] = np.maximum(P0[:, 1] + .045, -1.60); P1[:, 0] = np.minimum(P0[:, 0], .675); f = MB(); grid(f, np.stack([P0, P1]), cv=True, mat='plastic_black'); m.join(f); m.join(copy(f).flip())
    bk = MB(); grid(bk, np.stack([[V(.60, -1.605, .56), V(.60, -1.605, .80)], [V(.68, -1.592, .56), V(.68, -1.592, .80)]]), mat='reflector'); fixf(bk.p[0], V(0, -1, 0)); m.join(bk)
    for z in zz[1:-1]:
        w = np.linspace(wo - .003, wi(z) + .003, 9); A0_, _ = SIDE(np.stack([w, w * 0 + z], 1), -.0035); A1 = A0_ * 1; A1[:, 1] = -1.60; A1[:, 0] = np.minimum(A1[:, 0], .68)
        for s in (-1, 1): q = MB(); grid(q, np.stack([A0_ + V(0, 0, s * .001), A1 + V(0, 0, s * .001)]), mat='reflector'); fixf(q.p[0], V(0, 0, s)); m.join(q)
    for z in (.582, .63, .70, .772): bulb(m, xf(V(.655, -1.603, z), V(0, -1, 0)), .008, .017)
    o['lamp_rear_r'] = m; return o
def grille():
    m = MB(); zt, zb = .6985, .5485; X = .381; out = rpoly([(-X, zb, .012), (X, zb, .012), (X, zt, .012), (-X, zt, .012)], .04); inn = rpoly([(-X + .016, zb + .014, .010), (X - .016, zb + .014, .010), (X - .016, zt - .013, .010), (-X + .016, zt - .013, .010)], .04)
    panel(m, FACE.shifted(-.001), out, [(inn, edge(gap=0, r=.003, fold=.030))], us=np.linspace(-.37, .37, 15), vs=[zb + .005, zb + .010], e=edge(gap=.0008, r=.003, fold=.016), mat=PB); x = np.linspace(-X + .013, X - .013, 21)
    for z in (.5865, .6095, .6325, .6555):
        P, N = FACE(np.stack([x, x * 0 + z], 1), -.006); sweep(m, P, rpoly([(.0035, 0, .002), (.0050, -.022, .002), (-.0015, -.022, .001), (-.0035, 0, .002)], .1), N, mat=PB, caps=False)
    for q in (-.19, .19): P, N = FACE(np.stack([np.full(5, q), np.linspace(zb + .012, zt - .012, 5)], 1), -.018); sweep(m, P, rpoly([(-.002, .004, .001), (-.002, -.014), (.002, -.014), (.002, .004, .001)], .1), N, mat=PB, caps=False)
    return m
def badge(M, s=1.0):
    """A hexagonal shield with an F in it."""
    m = MB(); h = lambda r: rpoly([(r * math.sin(a) * .92, r * math.cos(a), r * .12) for a in np.arange(6) * math.pi / 3], 1, arc=3)
    plate(m, h(.034 * s), .005 * s, [h(.0285 * s)], M, .0012 * s, 'chrome', False); T = M.copy(); T[:3, 3] = M[:3, 3] + M[:3, 2] * .0002; plate(m, h(.0290 * s), .003 * s, (), T, .0002, 'enamel_orange', False)
    T = M.copy(); T[:3, 3] = M[:3, 3] + M[:3, 2] * .003 * s; f = A([(-.0095, -.0165), (-.0040, -.0165), (-.0040, -.0025), (.0070, -.0025), (.0060, .0030), (-.0040, .0030), (-.0040, .0110), (.0115, .0110), (.0105, .0165), (-.0095, .0165)]) * s
    f[:, 0] += f[:, 1] * .12; plate(m, f, .0018 * s, (), T, .0004 * s, 'chrome', False); return m
def letters(txt, M, h, mat='chrome', t=.0016, sp=.12):
    """Block letters as small plates; only the few the car needs."""
    s = .19; L = {'P': [[(0,0),(s,0),(s,.36),(.62,.36),(.72,.46),(.72,.90),(.62,1),(0,1)], [(s,.52),(.50,.52),(.53,.55),(.53,.81),(.50,.84),(s,.84)]], 'i': [[(0,0),(s,0),(s,1),(0,1)]], 'c': [[(.1,0),(.62,0),(.72,.1),(.72,.30),(.53,.30),(.53,.17),(s,.17),(s,.83),(.53,.83),(.53,.70),(.72,.70),(.72,.90),(.62,1),(.1,1),(0,.9),(0,.1)]],
         'o': [[(.1,0),(.62,0),(.72,.1),(.72,.9),(.62,1),(.1,1),(0,.9),(0,.1)], [(s,.17),(.53,.17),(.53,.83),(s,.83)]], 'F': [[(0,0),(s,0),(s,.42),(.60,.42),(.60,.58),(s,.58),(s,.84),(.72,.84),(.72,1),(0,1)]], 'a': [[(0,0),(s,0),(s,.30),(.53,.30),(.53,0),(.72,0),(.72,.9),(.62,1),(.1,1),(0,.9)], [(s,.46),(.53,.46),(.53,.84),(s,.84)]],
         'z': [[(0,0),(.72,0),(.72,.17),(.24,.17),(.72,.80),(.72,1),(0,1),(0,.83),(.48,.83),(0,.2)]], 'r': [[(0,0),(s,0),(s,.36),(.34,.36),(.53,0),(.74,0),(.54,.38),(.62,.38),(.72,.48),(.72,.90),(.62,1),(0,1)], [(s,.52),(.50,.52),(.53,.55),(.53,.81),(.50,.84),(s,.84)]],
         '1': [[(.1,0),(.1+s,0),(.1+s,1),(.14,1),(-.02,.84),(-.02,.70),(.1,.78)]], '.': [[(0,0),(s,0),(s,.19),(0,.19)]], 'S': [[(0,0),(.62,0),(.72,.1),(.72,.49),(.62,.58),(s,.58),(s,.83),(.72,.83),(.72,1),(.1,1),(0,.9),(0,.52),(.1,.42),(.53,.42),(.53,.17),(0,.17)]]}
    m = MB(); x = 0
    for c in txt:
        if c == ' ': x += .4; continue
        g = L[c]; T = M.copy(); sh = lambda p: np.stack([(A(p)[:, 0] + x + A(p)[:, 1] * .16) * h, A(p)[:, 1] * h], 1); plate(m, sh(g[0]), t, [sh(q) for q in g[1:]], T, h * .012, mat, False); x += max(p[0] for p in g[0]) + sp
    return m, x * h

def screen_loop(g=0, ds=.03):
    """Windshield opening in (x, z), g inside the line where the body skin ends."""
    x = lambda z: .66 - (z - .9) * .355 - .02 * sstep((z - 1.30) / .06) - g; zz = np.linspace(.96, 1.27, 7); tp = [(q, 1.3500 + .0135 * (1 - (q / .485) ** 2) - g) for q in np.linspace(.40, -.40, 9)]
    r = [(float(x(.917)), .9165 + g, .030)] + [(float(x(z)), z) for z in zz] + [(float(x(1.35)) - .004, 1.3495 - g, .045)]; l = [(-p[0],) + tuple(p[1:]) for p in r[::-1]]; return rpoly(r + tp + l, ds)
SEALP = lambda w, h: A([(-w, -.004), (-w, h * .35), (-w * .72, h * .88), (-w * .3, h), (w * .3, h * .86), (w * .8, h * .45), (w, h * .1), (w, -.004)])
def pane(ch, loop, us, vs, t=.004, off=0, mat='glass_clear'):
    m = MB(); panel(m, ch.shifted(off), loop, us=us, vs=vs, e=edge(gap=0, r=.0008, fold=t - .0008, seg=1), mat=mat, back=t); return m
def glasses():
    """name -> MB (glass), and seals"""
    g = {}; s = {}
    g['glass_windshield'] = pane(SCREEN, screen_loop(.010), np.linspace(-.6, .6, 19), np.linspace(.94, 1.33, 9), .0055, -.0035)
    m = MB(); P, N = SCREEN(screen_loop(.009), .001); sweep(m, P, SEALP(.0125, .0075), N, True, mat=RU); s['seal_windshield'] = m
    hw = hatch_window(); g['glass_hatch'] = pane(HATCH, offset2(ccw(hw), -.006 + .012), np.linspace(-.48, .48, 14), np.linspace(.95, 1.25, 8), .004, -.004); m = MB(); on_chart(m, HATCH, ccw(hw), SEALP(.0105, .006), .0005, True); s['seal_hatch_glass'] = m
    from pico_shape import quarter_window, door_window
    qw = ccw(quarter_window()); g['glass_quarter_r'] = pane(SIDE, offset2(qw, .005), np.linspace(-1.25, -.64, 12), np.linspace(.95, 1.26, 6), .004, -.004); m = MB(); on_chart(m, SIDE, qw, SEALP(.0100, .0055), .0005, True, ); s['seal_quarter_r'] = m
    dw = ccw(door_window()); g['glass_door_r'] = pane(SIDE, offset2(dw, -.006), np.linspace(-.46, .56, 16), np.linspace(.93, 1.26, 6), .004, -.013)
    m = MB(); q = offset2(dw, .002); on_chart(m, SIDE, q, rpoly([(-.006, -.018), (-.006, .0015, .002), (.003, .001, .002), (.006, -.007, .001), (.006, -.018)], .1, arc=2), 0, True); s['seal_door_glass_r'] = m
    k = dw[np.abs(dw[:, 1] - np.where(dw[:, 0] > -9, .905 + (dw[:, 0] - .6) * -.008, 0)) < .012]; y = np.linspace(k[:, 0].max() + .005, k[:, 0].min() - .008, 12); z = np.interp(y, *zip(*sorted(map(tuple, k)))); m = MB(); on_chart(m, SIDE, np.stack([y, z - .001], 1), rpoly([(-.011, -.002), (-.011, .004, .002), (.004, .0065, .003), (.010, -.004, .001), (.008, -.012)], .1, arc=2)); s['seal_waist_r'] = m
    return g, s
def drip():
    m = MB(); r = rail(.028); on_chart(m, SIDE, r, rpoly([(.0075, -.003), (.0075, .0075, .002), (.0045, .0085, .001), (.003, .0035, .001), (-.0045, .003, .001), (-.0075, -.003)], .1, arc=2), 0, mat='paint_body'); return m
def rub(y0, y1):
    """Black molding with a groove along the lower side."""
    m = MB(); y = np.linspace(y0, y1, max(3, int(abs(y1 - y0) / .06))); z = lambda y: .478 - .010 * y; on_chart(m, SIDE, np.stack([y, z(y)], 1), rpoly([(.026, -.002), (.026, .006, .003), (.021, .0105, .003), (.004, .0105, .001), (.003, .0085, .001), (-.003, .0085, .001), (-.004, .0105, .001), (-.021, .0105, .003), (-.026, .006, .003), (-.026, -.002)], .1, arc=2), mat=PB, ang=50, bulge=.003); return m
def vent():
    m = MB(); L = rpoly([(-1.312, 1.045, .010), (-1.262, 1.185, .010), (-1.300, 1.190, .010), (-1.352, 1.050, .010)], .03); H_ = []
    for t in (.17, .39, .61, .83): c = V(-1.332, 1.0475) + V(.050, .1405) * t; d = unit(V(.050, .14)); H_.append(rpoly([(c[0] + .014 + d[0] * .008, c[1] - .003 + .008, .004), (c[0] - .014 + d[0] * .008, c[1] - .003 + .010, .004), (c[0] - .014 - d[0] * .008, c[1] - .003 - .006, .004), (c[0] + .014 - d[0] * .008, c[1] - .003 - .008, .004)], .02))
    panel(m, SIDE.shifted(.0025), L, [(h, edge(gap=0, r=.0012, fold=.010, seg=1)) for h in H_], cell=.05, e=edge(gap=0, r=.002, fold=.003), mat=PB); b = MB(); panel(b, SIDE.shifted(-.006), offset2(ccw(L), .004), cell=.03, e=BUTT, mat='black_void'); m.join(b); return m
def handle():
    """Pull flap in a black dish with a lock beside it. Right door."""
    m = MB(); ab = (-.430, .803); M = on(SIDE, ab, 0, V(0, 1, 0)); d = rpoly([(-.070, -.029, .010), (.072, -.029, .010), (.072, .029, .010), (-.070, .029, .010)], .03); hole = rpoly([(-.062, -.021, .008), (.036, -.021, .008), (.036, .021, .008), (-.062, .021, .008)], .03); plate(m, d, .0055, [hole], M, .0018, PB, False)
    T = M.copy(); T[:3, 3] -= M[:3, 2] * .016; plate(m, offset2(ccw(hole), -.001), .001, (), T, .0002, PB, False); lathe(m, [(.0125, .004), (.0125, .0075), (.0110, .0085), (.0095, .0080), (0, .0080)], 18, M @ xf(V(.054, 0, 0)), 'chrome'); rbox(m, (.054, 0, .0082), (.0016, .009, .0012), .0003, 1, M, 'black_void')
    f = MB(); rbox(f, (-.013, .003, .0015), (.094, .031, .006), .0024, 2, M, PB, taper=lambda P: P + np.stack([0 * P[:, 0], 0 * P[:, 0], .003 * (1 - (P[:, 0] / .047) ** 2)], 1)); rbox(f, (-.013, -.0145, -.0015), (.094, .004, .010), .0015, 1, M, PB); return m, f
def mirror():
    """Right mirror on its sail plate. -> body, glass, pivot point"""
    from pico_shape import door_window
    m = MB(); dw = ccw(door_window()); z0 = .9085; p = _shift(A0, .025 + .030); q = p + A_DIR * ((z0 - p[1]) / A_DIR[1]); a = V(q[0] + .003, z0); b = a + A_DIR * .150; c = V(b[0] + .004, z0 + .001)
    panel(m, SIDE.shifted(.0035), rpoly([(*a, .006), (*b, .012), (*c, .008)], .03), cell=.03, e=edge(gap=0, r=.0025, fold=.014), mat=PB); C, N = SIDE(np.array([[(a[0] * .42 + c[0] * .58), z0 + .040]]), .004); C = C[0]
    # arm and shell: a soft box, tapering outward, open toward the back
    n = 28; t = np.arange(n) / n * 2 * np.pi; ex = lambda k: (np.sign(np.cos(t)) * np.abs(np.cos(t)) ** (2 / k), np.sign(np.sin(t)) * np.abs(np.sin(t)) ** (2 / k)); cx, cz = ex(4.2); O = C + V(.108, -.010, .030); R = []
    for y, k, dx in ((-.028, 1.0, 0), (-.026, 1.03, 0), (-.018, 1.035, 0), (.006, 1.0, 0), (.026, .90, -.003), (.040, .72, -.008), (.048, .45, -.014), (.050, .0, -.018)): R.append(np.stack([O[0] + dx + cx * .084 * k - .006 * cz * k, O[1] + y + 0 * t - .10 * (cx * .084 * k) * .22, O[2] + cz * .051 * k + .004 * cx], 1))
    grid(m, np.stack(R, 1), cu=True, mat=PB, ang=60); g = m.p[-1]
    x = g['P'][g['F'][len(g['F']) // 2]]; nn = np.cross(x[1] - x[0], x[2] - x[0])
    if nn @ (x.mean(0) - O) < 0: tmp = MB(); tmp.p = m.p[-2:] if m.p[-1]['F'].shape[1] == 3 else m.p[-1:]; tmp.flip()
    R0 = R[0]; Ri = (R0 - R0.mean(0)) * .955 + R0.mean(0); Rj = Ri + V(0, .010, 0); r = MB(); grid(r, np.stack([R0, Ri, Rj], 1), cu=True, mat=PB); fx = r.p[0]; x = fx['P'][fx['F'][0]]
    if np.cross(x[1] - x[0], x[2] - x[0])[1] > 0: r.flip()
    m.join(r); gl = MB(); cap(gl, (R0 - R0.mean(0)) * .952 + R0.mean(0) + V(0, .006, 0), unit(V(.10 * .22, -1, 0)), 'mirror', .0016)
    A_ = [C + V(-.004, .002, -.004), C + V(.020, .006, .000), C + V(.045, .008, .010)]; sweep(m, smooth_path(A_, n=5), rpoly([(-.020, -.020, .010), (.020, -.020, .010), (.020, .020, .010), (-.020, .020, .010)], .1, arc=3), V(0, 0, 1), mat=PB); return m, gl, C
def cowl():
    """Black air intake between hood and windshield, with slots."""
    m = MB(); x = np.linspace(-.700, .700, 29); yb = HOOD_BACK(x) - .0045; yf = WS(x, .9135) - .002; o = [(np.stack([x, yf], 1), edge(gap=0, r=.002, fold=.006)), (np.stack([x[::-1], yb[::-1]], 1), edge(gap=0, r=.003, fold=.022))]; H_ = []
    for c in np.r_[np.arange(-.555, -.20, .044), np.arange(.20, .57, .044)]:
        a = (HOOD_BACK(c) - .0045 + WS(c, .9135)) / 2; H_.append(rpoly([(c - .017, a - .010, .003), (c + .017, a - .010, .003), (c + .017, a + .012, .003), (c - .017, a + .012, .003)], .1, arc=2))
    panel(m, HOOD.shifted(-.004), [(A([*map(tuple, o[0][0]), ]), o[0][1]), (o[1][0], o[1][1])], [(h, edge(gap=0, r=.001, fold=.006, seg=1)) for h in H_], us=x[1:-1], cell=.03, mat=PB)
    q = np.stack([[HOOD(np.array([[a, lerp(HOOD_BACK(a) - .006, WS(a, .9135), k)]]), -.017)[0][0] for k in (0, 1)] for a in np.linspace(-.60, .60, 15)]); grid(m, q, mat='black_void'); fixf(m.p[-1], V(0, 0, 1))
    for x_ in (-.27, .27):                                                      # washer jets
        J = on(HOOD, (x_, (HOOD_BACK(x_) - .0045 + WS(x_, .9135)) / 2 - .016), -.004, V(1, 0, 0)); rbox(m, (0, 0, .0030), (.020, .013, .0065), .0025, 2, J, PB); rbox(m, (0, .0060, .0040), (.006, .003, .0025), .0008, 1, J, 'black_void')
    return m
def wiper(pivot, tip, blade, M_=None, ch=SCREEN, left=1):
    """Arm from the pivot to the middle of the blade; blade ends given in chart coordinates."""
    m = MB(); Pb, Nb = ch(np.linspace(blade[0], blade[1], 13), .0095); P0, N0 = ch(np.array([pivot]), 0); mid = Pb[6]; Nm = Nb[6]; base = P0[0] + N0[0] * .002
    lathe(m, [(.0135, -.02), (.0135, .004), (.0105, .012), (.0105, .017), (.0085, .020), (0, .021)], 14, xf(base, N0[0]), 'steel_black'); p = [base + N0[0] * .013, base + N0[0] * .020 + (mid - base) * .10, base + (mid - base) * .32 + N0[0] * .022, base + (mid - base) * .70 + N0[0] * .020, mid + Nm * .012]
    p = smooth_path(p, n=11); k = np.interp(np.linspace(0, 1, 11), [0, .25, .35, 1], [1.25, 1.2, .72, .55]); sweep(m, p, rpoly([(-.0065, -.0028, .001), (.0065, -.0028, .001), (.0065, .0030, .002), (-.0065, .0030, .002)], .1, arc=2), N0[0], mat='steel_black', scale=k)
    sweep(m, Pb, rpoly([(-.0040, .000, .001), (.0040, .000, .001), (.0032, .0050, .001), (-.0032, .0050, .001)], .1, arc=2), Nb, mat='steel_black'); sweep(m, Pb - Nb * .0045, [(-.0028, .0045), (-.0028, .0015), (-.0007, 0), (-.0005, -.0045), (.0005, -.0045), (.0007, 0), (.0028, .0015), (.0028, .0045)], Nb, mat=RU)
    q = Pb[[2, 4, 6, 8, 10]] + Nb[[2, 4, 6, 8, 10]] * A([.004, .009, .012, .009, .004])[:, None]; sweep(m, q, rpoly([(-.0045, -.0015), (.0045, -.0015), (.0045, .0015, .001), (-.0045, .0015, .001)], .1), Nb[[2, 4, 6, 8, 10]], mat='steel_black'); return m, base, N0[0]
def plate_no(front):
    m = MB(); M = xf(V(0, float(FRONT(0, .5)) + .078 + .004, .356), V(0, 1, 0), V(-1, 0, 0)) if front else xf(V(0, float(REAR(0, .665)) - .003, .655), TAIL(np.array([[0, .655]]))[1][0], V(1, 0, 0)); o = rpoly([(-.260, -.055, .008), (.260, -.055, .008), (.260, .055, .008), (-.260, .055, .008)], .3, arc=3)
    plate(m, o, .0016, (), M, .0004, 'plate', True)
    for q in m.p[:1]: q['UV'] = q['UV'] / V(.52, .11) + .5
    f = MB(); plate(f, rpoly([(-.268, -.063, .012), (.268, -.063, .012), (.268, .063, .012), (-.268, .063, .012)], .3, arc=3), .006, [rpoly([(-.2595, -.0545, .008), (.2595, -.0545, .008), (.2595, .0545, .008), (-.2595, .0545, .008)], .3, arc=3)], M @ xf(V(0, 0, -.0035)), .001, PB, False)
    for x in (-.19, .19): lathe(m, [(.0055, .0016), (.0055, .0032), (.004, .0040), (0, .0040)], 10, M @ xf(V(x, .0, 0)), 'steel_zinc')
    return m, f, M
def aerial():
    m = MB(); P, N = ROOFC(np.array([[-.36, .20]])); p, n = P[0], N[0]; d = unit(V(-.02, -.62, .78)); lathe(m, [(.015, -.001), (.015, .004), (.011, .010), (.0085, .022), (.0065, .030), (0, .031)], 14, xf(p, unit(n * .7 + d * .3)), RU); tube(m, [p + d * .02, p + d * .20, p + d * .46], [.0022, .0017, .0011], 6, 'steel_bare'); lathe(m, [(0, 0), (.0026, .001), (.0026, .005), (0, .006)], 8, xf(p + d * .457, d), 'steel_bare'); return m
