"""The face and the outside fittings of the Loaf: lamps, grille, badges, vents, bumper sections, door handle and rail of the sliding door."""
from common_trim import *
from car import *
from kit import *
from loaf_letters import word, kasai
LOOK = {'hardboard': dict(c=(.125, .072, .038), r=.80)}
# bumper sections, (out, z[, radius]) from the upper inside round the face to the lower inside. A working van: thick, ribbed, no paint.
def _b(top, bot, g): return [(-.052, top - .004), (-.050, top, .003), (-.008, top, .012), (.0, top - .022), (.001, g + .013, .003), (-.0075, g + .009, .001), (-.0075, g - .009, .001), (.002, g - .013, .003), (.004, .325), (.0015, .275, .02), (-.013, bot + .008, .012), (-.050, bot, .004), (-.054, bot + .006)]
BUMPER_F, BUMPER_R = _b(.4760, .212, .386), _b(.4680, .225, .386)
_rz = lambda y: .500 + 0 * np.asarray(y, float)
RUB = (YD - .011, YE + .011, _rz), (SY[0] - .012, -.772, _rz), (.836, YD + .011, _rz)      # moldings along the side: door, sliding door, fender
WIPERS = dict(l=((-.37, 1.0135), ((-.560, 1.052), (-.070, 1.040))), r=((.130, 1.0135), ((-.045, 1.066), (.430, 1.052))), rear=((.0, 1.004), ((-.070, 1.066), (.270, 1.066))))
PLATES = .318, .6650                  # height of the number plates
def shell(P0, P1, mat):
    f = MB(); grid(f, np.stack([P0, P1]), cv=True, mat=mat); return MB().join(f).join(copy(f).flip())
def nose_y(x, z): return float(FACE(np.array([[x, z]]))[0][0, 1])
_bp = {}
def bump_chart(front=True):
    """The outer line of a bumper as a chart (x, z), upright."""
    if front not in _bp: _bp[front] = full(bumper_path(front))
    P = _bp[front]; o = np.argsort(P[:, 0]); x, y = P[o, 0], P[o, 1]; k = np.r_[True, np.diff(x) > 1e-5]; x, y = x[k], y[k]; return Func(lambda ab: np.stack([ab[:, 0], np.interp(ab[:, 0], x, y), ab[:, 1]], 1), -1 if front else 1)
def lamps_front():
    """Right side. name -> MB"""
    o = {}; (cx, cz) = LAMP_AT; hx, hz = LAMP_HX, LAMP_HZ
    m = MB(); lens(m, FACE, lamp_loop(.0055), np.linspace(cx - hx + .014, cx + hx - .014, 40), np.linspace(cz - hz + .014, cz + hz - .014, 6), 'lens_clear', .0045, amp=.20, pitch=.0125, ax=V(1, .25, 0), thick=.010); o['glass_head_r'] = m
    # reflector: a square-shouldered bowl, 50 mm deep, with its rim out to the lens
    c = V(cx, nose_y(cx, cz) - .056, cz); n = 36; t = np.arange(n) / n * 2 * np.pi; a_, b_ = hx - .010, hz - .010; G = []
    for d in np.linspace(0, 1, 9):
        k = lerp(6., 2., 1 - d); r = .016 + (1 - .016 / .09) * .09 * d ** .55; e = 2 / k; x = np.sign(np.cos(t)) * np.abs(np.cos(t)) ** e * min(r / .09, 1) * a_; z = np.sign(np.sin(t)) * np.abs(np.sin(t)) ** e * min(r / .09, 1) * b_
        G.append(np.stack([c[0] + x, c[1] + .044 * d - .026 * np.maximum(x, 0) ** 2 / a_ ** 2 * d, c[2] + z], 1))
    m = MB(); G = np.stack(G, 1); grid(m, G, cu=True, mat='reflector'); f = m.p[0]; x = f['P'][f['F'][0]]
    if np.cross(x[1] - x[0], x[2] - x[0])[1] < 0: m.flip()
    e = 2 / 6.5; ox = c[0] + np.sign(np.cos(t)) * np.abs(np.cos(t)) ** e * (hx - .003); oz = c[2] + np.sign(np.sin(t)) * np.abs(np.sin(t)) ** e * (hz - .003); oy = FACE(np.stack([ox, oz], 1))[0][:, 1] - .005; bz = MB(); grid(bz, np.stack([G[:, -1], np.stack([ox, oy, oz], 1)]), cv=True, mat='reflector'); fixf(bz.p[0], V(0, 1, 0)); m.join(bz)
    B = xf(c + V(0, .004, 0), V(0, 1, 0)); lathe(m, [(.016, 0), (.016, .004), (.006, .006)], 16, B, 'steel_zinc'); bulb(m, B, .006, .034); lathe(m, [(.0075, .030), (.0075, .041), (0, .043)], 10, B, 'steel_zinc'); o['light_head_r'] = m
    # turn signal in the upper band of the bumper: a lens in a black frame
    C = bump_chart(); L = lambda g: rpoly([(.352 + g, .4060 + g, .010), (.540 - g, .4060 + g, .010), (.540 - g, .4480 - g, .010), (.352 + g, .4480 - g, .010)], .02)
    m = MB(); lens(m, C, L(.0045), np.linspace(.362, .530, 34), np.linspace(.414, .440, 4), 'lens_amber', .0050, amp=.30, pitch=.0085, ax=V(1, .1, 0), thick=.006); o['light_indicator_fr'] = m
    # rubber frame round the head lamp, the box behind it, frame of the turn signal, repeater on the fender
    m = MB(); on_chart(m, FACE, ccw(lamp_loop(.0015, .022)), rpoly([(-.0075, -.004), (-.0075, .0045, .002), (-.0035, .0068, .002), (.0040, .0052, .002), (.0050, .0030), (.0050, -.012)], .1, arc=2), 0, True, mat='plastic_black', ang=50); q = lamp_loop(.0045); P0, _ = FACE(q, -.003); P1 = P0 * 1; P1[:, 1] = nose_y(cx, cz) - .059; m.join(shell(P0, P1, 'plastic_black'))
    on_chart(m, C, ccw(L(.0008)), rpoly([(-.0035, -.003), (-.0035, .0050, .0015), (.0030, .0062, .0015), (.0042, -.002)], .1, arc=2), 0, True, mat='plastic_black', ang=50); bk = MB(); grid(bk, np.stack([C(np.array([[x_, z_] for z_ in (.408, .446)]), .0006)[0] for x_ in np.linspace(.354, .538, 6)]), mat='reflector'); fixf(bk.p[0], V(0, 1, 0)); m.join(bk)
    M = on(SIDE, (1.310, .715), 0, V(0, 1, 0)); s_ = rpoly([(-.030, -.014, .008), (.030, -.014, .008), (.030, .014, .008), (-.030, .014, .008)], .02, arc=3); plate(m, s_, .0045, (), M, .0015, 'plastic_black', False); plate(m, offset2(ccw(s_), .0030), .0058, (), M @ xf((0, 0, .0035)), .0026, 'lens_amber', False); o['lamp_front_r'] = m
    return o
def lamps_rear():
    """A narrow upright lamp beside the tailgate: reverse, brake, tail, turn signal from below."""
    o = {}; wo = -1.6885; z0, z1 = TZ; zz = [z0 + .0005, z0 + .050, z0 + .112, z0 + .182, z1 - .0005]; g = .0007; wi = lambda z: float(w_tail(.5905, z)[0, 0]); yb = -1.708
    for k, (nm, mat) in enumerate((('light_reverse_r', 'lens_clear'), ('light_brake_r', 'lens_red'), ('light_tail_r', 'lens_red'), ('light_indicator_rr', 'lens_amber'))):
        a, b = zz[k] + g, zz[k+1] - g; rb, rt = (.012, .001) if k == 0 else ((.001, .012) if k == 3 else (.001, .001)); m = MB(); L = rpoly([(wo, a, rb), (wo, b, rt), (wi(b), b, rt), (wi(a), a, rb)], .018)
        lens(m, SIDE, L, np.linspace(wo - .008, wi(.7) + .008, 14), np.linspace(a + .004, b - .004, int((b - a) / .0030)), mat, .0030, amp=.30, pitch=.0075, ax=V(0, 0, 1), along=1, thick=.009); o[nm] = m
    m = MB(); L = tail_loop(g=.0005); P0, N0 = SIDE(L, -.002); P1 = P0 * 1; P1[:, 1] = np.maximum(P0[:, 1] + .040, yb + .005); P1[:, 0] = np.minimum(P0[:, 0], .640); m.join(shell(P0, P1, 'plastic_black'))
    bk = MB(); grid(bk, np.stack([[V(.585, yb, z0), V(.585, yb, z1)], [V(.648, yb + .010, z0), V(.648, yb + .010, z1)]]), mat='reflector'); fixf(bk.p[0], V(0, -1, 0)); m.join(bk)
    for z in zz[1:-1]:
        w = np.linspace(wo - .003, wi(z) + .003, 9); A0_, _ = SIDE(np.stack([w, w * 0 + z], 1), -.0035); A1 = A0_ * 1; A1[:, 1] = yb + .005; A1[:, 0] = np.minimum(A1[:, 0], .645)
        for s in (-1, 1): q = MB(); grid(q, np.stack([A0_ + V(0, 0, s * .001), A1 + V(0, 0, s * .001)]), mat='reflector'); fixf(q.p[0], V(0, 0, s)); m.join(q)
    for a, b in zip(zz, zz[1:]): bulb(m, xf(V(.622, yb + .002, (a + b) / 2), V(0, -1, 0)), .008, .017)
    o['lamp_rear_r'] = m; return o
def grille():
    """Black insert in the nose panel: a frame, four slats, two uprights, a void behind them."""
    m = MB(); X, z0, z1 = GR; C = FACE.shifted(-.004); F_ = grille_loop(.0025); I = offset2(ccw(F_), .010); panel(m, C, F_, [(I, edge(gap=0, r=.002, fold=.020))], us=np.linspace(-X + .02, X - .02, 9), vs=[z0 + .007, z1 - .007], cell=.03, e=edge(gap=0, r=.002, fold=.010), mat=PB); x = np.linspace(-X + .008, X - .008, 17)
    for z in np.linspace(z0 + .0225, z1 - .0215, 4): P, N = FACE(np.stack([x, x * 0 + z], 1), -.008); sweep(m, P, rpoly([(.0038, 0, .002), (.0056, -.022, .002), (-.0012, -.022, .001), (-.0038, 0, .002)], .1), N, mat=PB, caps=False)
    for q in (-.150, 0, .150): P, N = FACE(np.stack([np.full(4, q), np.linspace(z0 + .008, z1 - .008, 4)], 1), -.018); sweep(m, P, rpoly([(-.002, .004, .001), (-.002, -.014), (.002, -.014), (.002, .004, .001)], .1), N, mat=PB, caps=False)
    return m
badge = kasai
def louver(y, z0, z1, w, n):
    """Upright vent in a rear pillar: n blades in a frame, right side."""
    m = MB(); L = rpoly([(y - w, z0, .010), (y - w, z1, .010), (y + w, z1, .010), (y + w, z0, .010)], .03); h = (z1 - z0 - .016) / n; H_ = [rpoly([(y - w + .009, z0 + .008 + h * i + .003, .003), (y - w + .009, z0 + .008 + h * (i + 1) - .003, .003), (y + w - .009, z0 + .008 + h * (i + 1) - .003, .003), (y + w - .009, z0 + .008 + h * i + .003, .003)], .04, arc=2) for i in range(n)]
    panel(m, SIDE.shifted(.0030), L, [(q, edge(gap=0, r=.0012, fold=.010, seg=1)) for q in H_], cell=.05, e=edge(gap=0, r=.002, fold=.0035), mat=PB); b = MB(); panel(b, SIDE.shifted(-.004), offset2(ccw(L), .004), cell=.04, e=BUTT, mat='black_void'); m.join(b)
    for i in range(n): zc = z0 + .008 + h * (i + .5); P, N = SIDE(np.array([[q, zc] for q in np.linspace(y - w + .008, y + w - .008, 3)]), .0005); sweep(m, P, [(-.0065, -.004), (-.0050, -.0045), (.0062, .0018), (.0052, .0026)], N, mat=PB, caps=False)
    return m
def vent():
    """Louvers high in the rear pillar."""
    return louver(-1.505, 1.330, 1.590, .036, 9)
def badges(s, h):
    """Kasai on the grille; name, badge and the grab handle on the tailgate."""
    M = on(FACE, (0, .695), .0015, V(-1, 0, 0)); s.add('badge_front', badge(M, .92), None, None, M); H_ = lambda x, z: on(HATCH, (x, z), .0005, V(1, 0, 0)); m, w = word('Kasai', H_(-.505, .880), .034); m2, w2 = word('Loaf 1.1', H_(.292, .880), .034); m.join(m2)
    G = H_(0, .845); o = rpoly([(-.115, -.030, .014), (.115, -.030, .014), (.115, .030, .014), (-.115, .030, .014)], .04, arc=3); q = MB(); plate(q, o, .010, [rpoly([(-.098, -.022, .008), (.098, -.022, .008), (.098, .002, .008), (-.098, .002, .008)], .04, arc=3)], G, .003, PB, False); plate(q, rpoly([(-.100, -.024, .008), (.100, -.024, .008), (.100, .004, .008), (-.100, .004, .008)], .04), .0008, (), G, .0002, 'black_void', False)
    rbox(q, (0, .0065, .012), (.196, .012, .010), .004, 2, G, PB); lathe(q, [(.0115, .009), (.0115, .0125), (.0100, .0135), (.0085, .0130), (0, .0130)], 18, G @ xf((.079, .0165, -.001)), 'chrome'); rbox(q, (.079, .0165, .0122), (.0015, .008, .0010), .0003, 1, G, 'black_void'); m.join(q); m.join(badge(G @ xf((0, .0175, .0095)), .30)); s.add('badge_rear', m, h['hatch'], 'hinge_hatch')
def slide_fittings():
    """Handle of the sliding door (goes with it) and the steel rail in the side of the body."""
    m, f = handle((SY[0] - .092 - (YE + .530), .8055)); m.join(f); on_chart(m, SIDE, np.array([[SY[1] + .004, float(zs(SY[1])) + RAIL_Z], [SY[1] + .055, float(zs(SY[1])) + RAIL_Z]]), rpoly([(-.012, -.002), (-.012, .007, .003), (.012, .007, .003), (.012, -.002)], .1, arc=2), 0, mat=PB)
    r = MB(); y = np.linspace(-1.190, -1.636, 9); z = zs(y) + RAIL_Z; P, N = SIDE(np.stack([y, z], 1), -.0125); g = MB(); sweep(g, P, [(-.0115, .0), (-.0115, .010), (-.0100, .010), (-.0100, .0015), (.0100, .0015), (.0100, .010), (.0115, .010), (.0115, .0)], N, mat='steel_black', ang=20); r.join(g); sweep(r, P + N * -.002, [(-.0125, -.001), (.0125, -.001), (.0125, .001), (-.0125, .001)], N, mat='black_void'); return m, r
def rub(y0, y1, z=_rz):
    """Black molding with a groove along the lower side; z(y) is its line. Ends are rounded off."""
    m = MB(); y = np.linspace(y0, y1, max(4, int(abs(y1 - y0) / .06))); on_chart(m, SIDE, np.stack([y, z(y)], 1), rpoly([(.030, -.002), (.030, .006, .003), (.025, .0105, .003), (.0045, .0105, .001), (.0035, .0085, .001), (-.0035, .0085, .001), (-.0045, .0105, .001), (-.025, .0105, .003), (-.030, .006, .003), (-.030, -.002)], .1, arc=2), mat=PB, ang=50, bulge=.003); return m
