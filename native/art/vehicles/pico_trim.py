"""The face of the Pico: lamps, grille, badge, vent."""
from common_trim import *
from car import *
from kit import *
YL = 1.668                            # rear edge of the lamp opening on the side
# bumper sections, (out, z[, radius]) from the upper inside round the face to the lower inside
_b = lambda top, bot: [(-.052, top - .004), (-.050, top, .003), (-.006, top, .010), (.0, top - .020), (.0, .432, .003), (-.0065, .429, .001), (-.0065, .419, .001), (.001, .416, .003), (.004, .37), (.0015, .30, .02), (-.013, bot + .008, .012), (-.050, bot, .004), (-.054, bot + .006)]
BUMPER_F, BUMPER_R = _b(.5135, .236), _b(.530, .262)
RUB = (.644, -.519), (-.541, -.835), (.835, .666)              # moldings along the side, front and rear end: door, rear side, fender
WIPERS = dict(l=((-.40, .9130), ((-.600, .940), (-.130, .934))), r=((.115, .9130), ((-.080, .950), (.390, .938))), rear=((.0, .905), ((-.075, .957), (.245, .957))))      # pivot and both ends of the blade, (x, z) on the glass
PLATES = .356, .655                   # height of the number plates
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
def vent():
    m = MB(); L = rpoly([(-1.312, 1.045, .010), (-1.262, 1.185, .010), (-1.300, 1.190, .010), (-1.352, 1.050, .010)], .03); H_ = []
    for t in (.17, .39, .61, .83): c = V(-1.332, 1.0475) + V(.050, .1405) * t; d = unit(V(.050, .14)); H_.append(rpoly([(c[0] + .014 + d[0] * .008, c[1] - .003 + .008, .004), (c[0] - .014 + d[0] * .008, c[1] - .003 + .010, .004), (c[0] - .014 - d[0] * .008, c[1] - .003 - .006, .004), (c[0] + .014 - d[0] * .008, c[1] - .003 - .008, .004)], .02))
    panel(m, SIDE.shifted(.0025), L, [(h, edge(gap=0, r=.0012, fold=.010, seg=1)) for h in H_], cell=.05, e=edge(gap=0, r=.002, fold=.003), mat=PB); b = MB(); panel(b, SIDE.shifted(-.006), offset2(ccw(L), .004), cell=.03, e=BUTT, mat='black_void'); m.join(b); return m
def badges(s, h):
    """Shield on the grille, name and shield on the hatch."""
    M = on(FACE, (0, .621), .003, V(-1, 0, 0)); s.add('badge_front', badge(M, .92), None, None, M)
    M = on(HATCH, (-.505, .835), .0005, V(1, 0, 0)); m, w = letters('Pico', M, .040); m2, _ = letters('1.1 S', on(HATCH, (.375, .835), .0005, V(1, 0, 0)), .028); m.join(m2); M3 = on(HATCH, (0, .845), .0005, V(1, 0, 0)); m.join(badge(M3, .72)); s.add('badge_rear', m, h['hatch'], 'hinge_hatch')
