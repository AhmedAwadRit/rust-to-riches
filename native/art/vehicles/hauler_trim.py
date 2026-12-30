"""Outside fittings of the Hauler: the dark face with two steel bars, round lamps, steel bumpers, glass, arm mirrors, signs."""
from common_trim import *
from hauler_kin import *
from car import *
from kit import *
LOOK = {'letter_cream': dict(c=(.80, .76, .64), r=.45), 'plastic_dash': dict(ntex='grain_n', ns=.55, c=(.120, .062, .034), r=.72), 'plastic_dash_top': dict(ntex='grain_n', ns=1.0, c=(.026, .017, .012), r=.86), 'plastic_dash_dark': dict(ntex='grain_n', ns=.35, c=(.0150, .0128, .0112), r=.55),
    'plastic_trim': dict(ntex='grain_n', ns=.5, c=(.160, .098, .062), r=.74), 'vinyl': dict(ntex='grain_n', ns=.6, c=(.130, .060, .030), r=.55), 'carpet': dict(ntex='pile_n', c=(.030, .024, .020), r=.95)}                      # saddle brown, as every Stallard is inside
W = lambda a, b, n: np.linspace(a, b, n)
X_, Z0_, Z1_ = MASK; BARS = Z0_ + .092, Z0_ + .184
WIPERS = dict(l=((-.46, 1.206), ((-.715, 1.245), (-.150, 1.232))), r=((.12, 1.206), ((-.105, 1.252), (.470, 1.240))))
def lamps_front(bulb_=(.905, 2.36, .904)):
    o = {}; (x, z), _ = LAMPS; y = float(FACE(np.array([[x, z]]))[0][0, 1]); o['light_head_r'], o['glass_head_r'] = round_lamp(V(x, y - .034, z), LAMP_R)
    L = ind_loop(g=-.0015); a, b = L[:, 0].min(), L[:, 0].max(); m = MB(); lens(m, SIDE, L, W(a + .006, b - .006, 13), W(L[:, 1].min() + .006, L[:, 1].max() - .006, 34), 'lens_amber', .0005, amp=.28, pitch=.0125, ax=V(0, 0, 1), along=1, thick=.006); o['light_indicator_fr'] = m
    m = tub(SIDE, ind_loop()); bulb(m, xf(V(*bulb_), unit(V(.7, .7, 0))), .009, .02); o['lamp_front_r'] = m; return o
def lamps_rear(ch=None, w=None, xi=.822, dz=0, bulbs=(.890, -2.505)):
    ch = ch or BSIDE; w = w or w_tail; o = {}; L = tail_loop(); wo = L[:, 0].max() - .0015; wi = lambda z: float(w(xi, z)[0, 0]) + .0015; zz = [z + dz for z in (.7935, .858, .926, .994, 1.0605)]; g = .0011
    for k, (nm, mat) in enumerate((('light_reverse_r', 'lens_clear'), ('light_indicator_rr', 'lens_amber'), ('light_tail_r', 'lens_red'), ('light_brake_r', 'lens_red'))):
        a, b = zz[k] + g, zz[k + 1] - g; rb, rt = (.010 if k == 0 else .001), (.010 if k == 3 else .001); m = MB(); Q = rpoly([(wo, a, rb), (wo, b, rt), (wi(b), b, rt), (wi(a), a, rb)], .02); lens(m, ch, Q, W(wi(.9) + .006, wo - .006, 13), W(a + .004, b - .004, int((b - a) / .0034)), mat, .003, amp=.30, pitch=.0100, ax=V(0, 0, 1), along=1, thick=.009); o[nm] = m
    m = tub(ch, tail_loop())
    for z in (.826, .892, .960, 1.028): bulb(m, xf(V(*bulbs, z + dz), unit(V(.7, -.7, 0))), .008, .017)
    o['lamp_rear_r'] = m; return o
def grille():
    """Dark wall in the opening, a square steel frame round each lamp and two bars between them."""
    m = MB(); (lx, lz), _ = LAMPS; h = .106; back = FACE.shifted(-.052); hole = lambda s: circle2((s * lx, lz), LAMP_R + .004, 28)
    panel(m, back, rpoly([(-X_ - .004, Z0_ - .004), (X_ + .004, Z0_ - .004), (X_ + .004, Z1_ + .004), (-X_ - .004, Z1_ + .004)], .06), [(hole(s), edge(gap=0, r=.001, fold=.012, seg=1)) for s in (-1, 1)], us=W(.022 - X_, X_ - .022, 17), vs=[Z0_ + .034 + .05 * i for i in range(5)], e=BUTT, mat='plastic_black'); x = W(-lx + h + .0015, lx - h - .0015, 13)
    for z in W(Z0_ + .017, Z1_ - .017, 13): P, N = FACE(np.stack([x, 0 * x + z], 1), -.030); sweep(m, P, rpoly([(.0022, .004, .001), (.0040, -.022), (-.0040, -.022), (-.0022, .004, .001)], .1, arc=2), N, mat='plastic_black', caps=False)
    for z in BARS: P, N = FACE(np.stack([x, 0 * x + z], 1), -.018); sweep(m, P, rpoly([(-.0195, -.018), (-.0195, .004, .003), (-.0135, .0105, .003), (-.006, .0105, .001), (-.004, .0075, .001), (.004, .0075, .001), (.006, .0105, .001), (.0135, .0105, .003), (.0195, .004, .003), (.0195, -.018)], .1, arc=3), N, mat='chrome', caps=False)
    for s in (-1, 1):
        P, N = FACE(np.array([[s * lx, lz]]), -.026); M = xf(P[0], unit(N[0] * V(.35, 1, 0)), (-1, 0, 0)); sq = lambda q, r: rpoly([(-q, -q, r), (q, -q, r), (q, q, r), (-q, q, r)], .3, arc=4); plate(m, sq(h, .016), .014, [circle2((0, 0), LAMP_R + .0092, 32)], M, .003, 'chrome', False); f = MB(); grid(f, np.stack([app(M, np.column_stack([sq(h, .016), np.full(len(sq(h, .016)), q)])) for q in (0, -.028)]), cv=True, mat='chrome')
        q = f.p[0]; x_ = q['P'][q['F'][0]]; m.join(f if np.cross(x_[1] - x_[0], x_[2] - x_[0]) @ (x_.mean(0) - M[:3, 3]) > 0 else f.flip())
    return m
def bumpers():
    P = bumper_line(True, 2.352); f, F = steel(P, [(-.062, .664), (-.045, .674, .006), (-.004, .674, .010), (.0025, .640, .004), (.0025, .606, .003), (-.007, .598, .003), (-.007, .552, .003), (.0025, .544, .003), (.000, .505, .012), (-.014, .480, .010), (-.056, .474)], True)
    k = np.abs(F[:, 0]) < .93; sweep(f, F[k], rpoly([(.008, .559), (.008, .591), (-.0035, .589, .003), (-.0035, .561, .003)], .1, arc=2), V(0, 0, 1), mat=RU)
    for s in (-1, 1):
        for z in (.525, .625): hexhead(f, xf(V(s * .46, float(FRONT(.46, .6)) + BUMP[0] + .002, z), (0, 1, 0)), .022, .010, 'chrome', True)
    f.join(shelf(P, 2.356, .664))
    P = bumper_line(False, -2.500); r, R = steel(P, [(-.064, .6535), (-.012, .656, .006), (.0, .642, .005), (.0, .615, .003), (-.004, .610, .001), (-.004, .520, .001), (.0, .515, .003), (-.002, .500, .006), (-.018, .492, .006), (-.10, .492)], False)
    r.join(shelf(P, -2.504, .6505))
    for x, w in ((0, .50), (-.62, .44), (.62, .44)):                                                 # tread plates
        y = float(REAR(x, .6)) - .050
        for i in range(5): rbox(r, (x, y - .034 + i * .017, .6565), (w, .0085, .006), .0022, 1, xf((0, 0, 0)), RU)
    y = float(REAR(0, .6)) - .052; lathe(r, [(.020, .650), (.020, .662), (.0115, .667), (.0115, .682), (.0195, .690), (.0250, .703), (.0245, .714), (.0180, .725), (.0085, .7295), (0, .7300)], 18, xf(V(0, y, 0)), 'chrome')
    return f, r
def glass():
    g = {}; s = {}; m = MB(); g['windshield'] = pane(SCREEN, screen_loop(.010), W(-.80, .80, 23), W(1.225, 1.665, 9), .0055, -.0035); P, N = SCREEN(screen_loop(.009), .001); sweep(m, P, SEALP(.0125, .0075), N, True, mat=RU); s['windshield'] = m
    bw = ccw(back_window()); g['rear'] = pane(CABB, offset2(bw, .006), W(-.60, .60, 13), W(1.27, 1.57, 6), .004, -.004); m = MB(); on_chart(m, CABB, bw, SEALP(.0115, .0065), .0005, True); s['rear'] = m
    dw = ccw(door_window()); g['door'] = pane(SIDE, offset2(dw, -.006), W(-.08, .90, 16), W(1.22, 1.60, 7), .004, -.013); m = MB(); on_chart(m, SIDE, offset2(dw, .002), rpoly([(-.006, -.018), (-.006, .0015, .002), (.003, .001, .002), (.006, -.007, .001), (.006, -.018)], .1, arc=2), 0, True)
    y0, y1 = dw[np.abs(dw[:, 1] - 1.20) < .006, 0].max(), YE + .052; y = W(y0 + .004, y1 - .004, 10); on_chart(m, SIDE, np.stack([y, lerp(1.196, 1.204, (y - y0) / (y1 - y0))], 1), rpoly([(-.011, -.002), (-.011, .004, .002), (.004, .0065, .003), (.010, -.004, .001), (.008, -.012)], .1, arc=2))
    v = y0 - .205; top = dw[(np.abs(dw[:, 0] - v) < .03) & (dw[:, 1] > 1.3), 1].mean(); on_chart(m, SIDE, np.stack([W(v, v - .020, 6), W(1.200, top + .004, 6)], 1), rpoly([(-.010, -.014), (-.010, -.002, .003), (.010, -.002, .003), (.010, -.014)], .1, arc=2), -.004); s['door'] = m; return g, s             # bar of the small swing window
def mirror(C=(1.150, .795, 1.335), feet=((.850, 1.030), (.690, 1.030))):
    """Tall mirror on two arms, bolted to the door. -> body, glass, pivot"""
    m = MB(); C = V(*C); T = xf(C, unit(V(-.15, -1, .02)), (1, 0, 0)); rbox(m, (0, 0, -.012), (.158, .262, .040), .015, 3, T, 'chrome'); g = MB(); o = rpoly([(-.071, -.123, .012), (.071, -.123, .012), (.071, .123, .012), (-.071, .123, .012)], .3, arc=4); plate(m, offset2(ccw(o), -.0035), .0095, (), T, .002, RU, False); G = T.copy(); G[:3, 3] += T[:3, 2] * .0092; plate(g, o, .001, (), G, .0004, 'mirror', False)
    foot = [on(SIDE, ab, 0, V(0, 1, 0)) for ab in feet]
    for F, e in zip(foot, (V(.0, .034, -.06), V(.0, .034, -.10))): rbox(m, (0, 0, .004), (.052, .040, .008), .0035, 2, F, 'chrome'); a = F[:3, 3] + F[:3, 2] * .006; tube(m, smooth_path([a, a + V(.045, 0, .012), C + V(-.055, 0, -.150) + e * .3, C + e], n=13), .0068, 8, 'chrome'); [lathe(m, [(.0050, .007), (.0050, .0105), (0, .0115)], 6, F @ xf(V(q, 0, 0)), 'steel_zinc') for q in (-.017, .017)]
    rbox(m, tuple(C + V(0, .036, -.080)), (.034, .016, .090), .004, 2, None, 'chrome'); return m, g, foot[0][:3, 3]
def drip():
    """Drip rail; its lower end reaches past the point where body side and pillar meet."""
    m = MB(); r = rail(.028); r = np.vstack([r[:1] - unit(r[1:2] - r[:1]) * .018, r]); on_chart(m, SIDE, r, rpoly([(.0075, -.003), (.0075, .0075, .002), (.0045, .0085, .001), (.003, .0035, .001), (-.0045, .003, .001), (-.0075, -.003)], .1, arc=2), 0, mat='paint_body'); return m
def cowl():
    """Air intake between hood and windshield, with slots; its ends run under the pillars."""
    m = MB(); zw = 1.2005; g = W(-.863, .863, 35); XE = .838; x = np.sort(np.r_[g, -XE - .001, -XE, XE, XE + .001]); yf = np.where(np.abs(x) <= XE, WS(HOOD.raw(np.stack([x, 0 * x + 1.05], 1))[:, 0], zw) - .002, glass_foot(x, -.001)); yb = np.where(np.abs(x) < HX, HOOD_BACK(x) - .0045, 1.1255); H_ = []
    for c in np.r_[np.arange(-.70, -.20, .046), np.arange(.20, .72, .046)]: a = (HOOD_BACK(c) + float(glass_foot(A([c]))[0])) / 2 + .001; H_.append(rpoly([(c - .017, a - .012, .003), (c + .017, a - .012, .003), (c + .017, a + .012, .003), (c - .017, a + .012, .003)], .1, arc=2))
    panel(m, HOOD.shifted(-.004), [(np.stack([x, yf], 1), edge(gap=0, r=.002, fold=.006)), (np.stack([x[::-1], yb[::-1]], 1), edge(gap=0, r=.003, fold=.022))], [(h, edge(gap=0, r=.001, fold=.006, seg=1)) for h in H_], us=g[1:-1], vs=[lambda w: glass_foot(w, .0030), lambda w: glass_foot(w, -.0010), lambda w: glass_foot(w, -.0040)], cell=.03, mat=PB)
    q = np.stack([[HOOD(np.array([[a, lerp(HOOD_BACK(a) - .006, float(glass_foot(A([a]), .004)[0]), k)]]), -.017)[0][0] for k in (0, 1)] for a in W(-.75, .75, 15)]); grid(m, q, mat='black_void'); fixf(m.p[-1], V(0, 0, 1))
    for x_ in (-.33, .33): J = on(HOOD, (x_, HOOD_BACK(x_) - .017), -.004, V(1, 0, 0)); rbox(m, (0, 0, .0030), (.020, .013, .0065), .0025, 2, J, PB); rbox(m, (0, -.0060, .0040), (.006, .003, .0025), .0008, 1, J, 'black_void')
    return m
def plates():
    """-> plate, frame and place, front and rear, both on the bumpers"""
    R = []
    for M in (xf(V(0, float(FRONT(0, .6)) + BUMP[0] + .008, .576), (0, 1, 0), (-1, 0, 0)), xf(V(0, float(REAR(0, .6)) - BUMP[1] - .004, .567), (0, -1, 0), (1, 0, 0))):
        m = MB(); sq = lambda w, h, r: rpoly([(-w, -h, r), (w, -h, r), (w, h, r), (-w, h, r)], .3, arc=3); plate(m, sq(.260, .055, .008), .0016, (), M, .0004, 'plate', True)
        for q in m.p[:1]: q['UV'] = q['UV'] / V(.52, .11) + .5
        f = MB(); plate(f, sq(.268, .063, .012), .006, [sq(.2595, .0545, .008)], M @ xf(V(0, 0, -.0035)), .001, PB, False); [lathe(m, [(.0055, .0016), (.0055, .0032), (.004, .0040), (0, .0040)], 10, M @ xf(V(x, 0, 0)), 'steel_zinc') for x in (-.19, .19)]; R.append((m, f, M))
    return R
def whip(at=(.898, 1.215)):
    m = MB(); M = on(HOOD, at, 0, V(1, 0, 0)); p, n = M[:3, 3], M[:3, 2]; d = unit(V(.02, -.16, 1)); lathe(m, [(.017, -.001), (.017, .003), (.012, .008), (.0085, .024), (.0060, .030), (0, .031)], 14, xf(p, unit(n * .5 + d)), 'chrome'); tube(m, [p + d * .02, p + d * .30, p + d * .74], [.0021, .0017, .0011], 6, 'steel_bare'); lathe(m, [(0, 0), (.0026, .001), (.0026, .005), (0, .006)], 8, xf(p + d * .738, d), 'steel_bare'); return m
def signs():
    y = float(FACE(np.array([[0, .904]]))[0][0, 1]); o = dict(front=anvil(xf(V(0, y - .008, .904), (0, 1, 0), (-1, 0, 0)), .112)); o['rear'] = word('STALLARD', on(BTAIL, (0, .9375), -.0088, V(1, 0, 0)), .132, 'letter_cream', .0065, 1.28)
    M = on(SIDE, (1.245, 1.022), .0004, V(0, 1, 0)); r = word('HAULER', M, .034, 'chrome', .003, 1.25); F = np.diag([-1., 1, 1, 1]); L = F @ M; L[:3, 0] *= -1; l = word('HAULER', L, .034, 'chrome', .003, 1.25); o['side_r'], o['side_l'] = r, l; return o
def everything():
    o = {}; o.update(lamps_front()); o.update(lamps_rear()); o['grille'] = grille(); o['front'], o['rear'] = bumpers(); o['g'], o['s'] = glass(); o['drip'] = drip(); o['handle'], o['flap'] = handle((-.430, .762)); [q.update(mat='chrome') for q in o['flap'].p]; o['mirror'], o['mirror_glass'], o['mirror_at'] = mirror(); o['cowl'] = cowl(); o['w1'] = wiper(*WIPERS['l']); o['w2'] = wiper(*WIPERS['r']); o['plates'] = plates(); o['aerial'] = whip(); o['signs'] = signs(); return o
