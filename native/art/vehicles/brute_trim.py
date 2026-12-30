"""Outside fittings of the Brute: a dark face with upright blades and one bright bar, round lamps, two chrome blades for bumpers, bright window frames, slim red lamps."""
from hauler_trim import *
from common_lamps import strip as bright
CH = 'chrome'
LOOK = dict(LOOK, dash_metal=dict(c=(.46, .455, .44), m=.85, r=.44), plastic_dash=dict(ntex='grain_n', ns=.55, c=(.034, .025, .020), r=.70), plastic_trim=dict(ntex='grain_n', ns=.5, c=(.052, .038, .030), r=.74), vinyl=dict(ntex='grain_n', ns=.6, c=(.040, .027, .021), r=.50))          # darker than its brothers, saddle brown only on the seats
MID = (MASK[1] + MASK[2]) / 2
WIPERS = dict(l=((-.42, .9535), ((-.660, .974), (-.130, .986))), r=((.10, .9590), ((-.090, .990), (.440, .980))))
def grille():
    """Dark wall in the opening with upright blades; a deep bright ring round each lamp and one bar from lamp to lamp, wider in the middle for the emblem."""
    m = MB(); lx, lz = LAMPS[0]; back = FACE.shifted(-.056); R = LAMP_R + .0125; hole = lambda s: circle2((s * lx, lz), LAMP_R + .004, 28)
    panel(m, back, rpoly([(-X_ - .004, Z0_ - .004), (X_ + .004, Z0_ - .004), (X_ + .004, Z1_ + .004), (-X_ - .004, Z1_ + .004)], .06), [(hole(s), edge(gap=0, r=.001, fold=.012, seg=1)) for s in (-1, 1)], us=W(.022 - X_, X_ - .022, 17), vs=[Z0_ + .04 + .04 * i for i in range(5)], e=BUTT, mat='plastic_black')
    for x in W(-.715, .715, 45):
        d = min(abs(x - lx), abs(x + lx)); cut = math.sqrt(max((R + .004) ** 2 - d * d, 0)); runs = [(Z0_ + .002, lz - cut), (lz + cut, Z1_ - .002)] if cut else [(Z0_ + .002, Z1_ - .002)]
        for a, b in runs:
            if b - a < .012: continue
            z = W(a, b, 4); P, N = FACE(np.stack([0 * z + x, z], 1), -.022); sweep(m, P, rpoly([(.0014, .004, .001), (.0026, -.032), (-.0026, -.032), (-.0014, .004, .001)], .1, arc=2), N, mat='plastic_black', caps=False)
    x = W(-lx + R - .004, lx - R + .004, 29); P, N = FACE(np.stack([x, 0 * x + MID], 1), -.012); wide = lambda q: .0125 + .0215 * (1 - sstep((np.abs(q) - .075) / .110)); prof = rpoly([(-1, -.020), (-1, .003, .003), (-.62, .0095, .003), (.62, .0095, .003), (1, .003, .003), (1, -.020)], .4, arc=3)
    g = MB(); G = np.stack([P + V(0, 0, 1) * (prof[j, 0] * wide(x))[:, None] + N * prof[j, 1] for j in range(len(prof))], 1); grid(g, G, mat=CH, ang=35); face(g.p[0], V(0, 1, 0)); m.join(g)
    for s in (-1, 1):                                                                                 # cone round the lamp, bright at its rim, dark inside
        P, _ = FACE(np.array([[s * lx, lz]]), -.004); M = xf(P[0], (0, 1, 0)); g = MB(); lathe(g, [(R + .006, -.050), (R + .006, .000), (R + .0035, .0040), (R - .0005, .0040), (R - .0035, .000), (R - .0060, -.022)], 40, M, CH, ang=40); m.join(g)
    L = rpoly([(X_, Z0_, .012), (X_, Z1_, .012), (-X_, Z1_, .012), (-X_, Z0_, .012)], .05); on_chart(m, FACE, ccw(L), [(-.0075, -.002), (-.0075, .0025), (-.004, .0050), (.0005, .0042), (.0022, .0010), (.0022, -.012)], 0, True, CH); return m
CELLS = (('light_tail_r', 'lens_red', .300, .700, .7105, .775), ('light_reverse_r', 'lens_clear', .300, .392, .640, .7045), ('light_brake_r', 'lens_red', .392, .600, .640, .7045), ('light_indicator_rr', 'lens_amber', .600, .700, .640, .7045))
def lamps_rear():
    """Two slim rows of lenses beside each other, in a bright frame with a bar between."""
    o = {}; g = .0012; rr = lambda x, z, x1, z1: .012 if (x in (.300, .700) and z in (.640, .775)) else .001
    for nm, mat, a, b, c, d in CELLS:
        a_, b_, c_, d_ = a + g, b - g, c + g, d - g; m = MB(); Q = rpoly([(a_, c_, rr(a, c, 0, 0)), (b_, c_, rr(b, c, 0, 0)), (b_, d_, rr(b, d, 0, 0)), (a_, d_, rr(a, d, 0, 0))], .02); lens(m, TAIL, Q, W(a_ + .005, b_ - .005, max(6, int((b - a) / .016))), W(c_ + .003, d_ - .003, 19), mat, .002, amp=.30, pitch=.0100, ax=V(0, 0, 1), along=1, thick=.008); o[nm] = m
    l = tail_loop(); m = tub(TAIL, l); on_chart(m, TAIL, ccw(l), [(-.0085, -.001), (-.0085, .0030), (-.005, .0062), (-.001, .0055), (.0012, .0020), (.0012, -.010)], 0, True, CH); x = W(.303, .697, 11); on_chart(m, TAIL, np.stack([x, 0 * x + .7075], 1), rpoly([(-.0032, -.004), (-.0032, .0040, .001), (.0032, .0040, .001), (.0032, -.004)], .1, arc=2), 0, mat=CH)
    for x, z in ((.40, .742), (.60, .742), (.346, .672), (.496, .672), (.650, .672)): P, N = TAIL(np.array([[x, z]]), -.040); bulb(m, xf(P[0], N[0]), .008, .017)
    o['lamp_rear_r'] = m; return o
def guard(m, x, y, z, sg):
    """Upright horn on a bumper."""
    f = V(0, sg, 0); T = xf(V(x, y, z), f, (1, 0, 0)); rbox(m, (0, 0, .004), (.036, .128, .034), .013, 3, T, CH); rbox(m, (0, 0, .0215), (.013, .096, .008), .003, 2, T, RU)
def bumpers():
    """Two thin chrome blades that go round the corners."""
    P = bumper_line(True, 2.060, .46, .085, .014); f, F = steel(P, [(-.062, .508), (-.046, .5165, .006), (-.012, .5150, .012), (.0022, .4860, .030), (.0010, .4560, .020), (-.0060, .4240, .020), (-.022, .4035, .012), (-.062, .3995)], True); f.join(shelf(P, 2.064, .5070))
    P = bumper_line(False, -2.020, .52, .085, .014); r, R = steel(P, [(-.062, .566), (-.046, .5745, .006), (-.012, .5730, .012), (.0022, .5440, .030), (.0010, .5140, .020), (-.0060, .4820, .020), (-.022, .4615, .012), (-.062, .4575)], False); r.join(shelf(P, -2.024, .5650))
    for s in (-1, 1): guard(f, s * .300, float(FRONT(.30, .46)) + BUMP[0] - .004, .4560, 1); guard(r, s * .420, float(REAR(.42, .52)) - BUMP[1] + .004, .5140, -1)
    return f, r
FRAME = [(-.0125, -.002), (-.0125, .0030), (-.0080, .0062), (-.0020, .0068), (.0030, .0030), (.0040, -.004)]           # bright strip round fixed glass, seen in section
def glass():
    g = {}; s = {}; m = MB(); L = screen_loop(.010); g['windshield'] = pane(SCREEN, L, W(-.74, .74, 21), W(.97, 1.215, 8), .0055, -.0035); P, N = SCREEN(screen_loop(.009), .001); sweep(m, P, SEALP(.0125, .0075), N, True, mat=RU); s['windshield'] = m
    bw = ccw(back_window()); g['rear'] = pane(BACK, offset2(bw, .006), W(-.58, .58, 15), W(.11, .55, 8), .004, -.004); m = MB(); on_chart(m, BACK, bw, SEALP(.0105, .0055), .0005, True); on_chart(m, BACK, offset2(bw, .0135), FRAME, 0, True, CH); s['rear'] = m
    qw = ccw(quarter_window()); g['quarter'] = pane(SIDE, offset2(qw, .006), W(-.95, -.60, 7), W(.95, 1.16, 5), .004, -.004); m = MB(); on_chart(m, SIDE, qw, SEALP(.0095, .0050), .0005, True); on_chart(m, SIDE, offset2(qw, .0120), FRAME, 0, True, CH); s['quarter'] = m
    dw = ccw(door_window()); g['door'] = pane(SIDE, offset2(dw, -.006), W(-.46, .62, 14), W(.93, 1.18, 6), .004, -.013); m = MB(); on_chart(m, SIDE, offset2(dw, .002), rpoly([(-.006, -.018), (-.006, .0015, .002), (.003, .001, .002), (.006, -.007, .001), (.006, -.018)], .1, arc=2), 0, True); on_chart(m, SIDE, offset2(dw, .0115), FRAME, 0, True, CH)
    z0 = .914; y0, y1 = dw[np.abs(dw[:, 1] - z0) < .006, 0].max(), YE + .056; y = W(y0 + .004, y1 - .004, 12); on_chart(m, SIDE, np.stack([y, 0 * y + z0 - .001], 1), rpoly([(-.011, -.002), (-.011, .004, .002), (.004, .0065, .003), (.010, -.004, .001), (.008, -.012)], .1, arc=2))
    v = y0 - .175; top = dw[(np.abs(dw[:, 0] - v) < .04) & (dw[:, 1] > 1.05), 1].mean(); on_chart(m, SIDE, np.stack([W(v, v - .012, 6), W(z0, top + .004, 6)], 1), rpoly([(-.0075, -.014), (-.0075, -.002, .003), (.0075, -.002, .003), (.0075, -.014)], .1, arc=2), -.002, mat=CH); s['door'] = m; return g, s
def mirror():
    """Small round mirror on a stalk. -> body, glass, pivot"""
    C = V(.990, .560, .985); b = unit(V(-.16, -1, .02)); m = MB(); T = xf(C, b, (1, 0, 0)); U = xf(C, -b, (1, 0, 0)); lathe(m, [(.0590, -.0030), (.0615, -.0065), (.0650, -.0050), (.0650, .0050), (.0585, .0260), (.0440, .0440), (.0220, .0550), (0, .0580)], 32, U, CH, ang=40); g = MB(); G = T.copy(); G[:3, 3] += b * .0020; plate(g, circle2((0, 0), .0588, 28), .001, (), G, .0004, 'mirror', False)
    F = on(SIDE, (.585, .868), 0, V(0, 1, 0)); n = F[:3, 2]; a = F[:3, 3]; lathe(m, [(.0230, -.001), (.0230, .003), (.0200, .006), (.0120, .009), (0, .0095)], 20, F, CH); tube(m, smooth_path([a + n * .004, a + n * .035 + V(.004, 0, 0), C + V(-.030, .034, -.060), C + V(-.006, .030, -.020)], n=11), .0072, 10, CH); return m, g, a
def handle(at=(-.415, .742)):
    """Bright bar with a push button, and the lock under it. -> what stays, what moves"""
    M = on(SIDE, at, 0, V(0, 1, 0)); m = MB(); [rbox(m, (x, 0, .0025), (.034, .026, .007), .003, 2, M, CH) for x in (-.064, .064)]; lathe(m, [(.0125, -.001), (.0125, .0030), (.0110, .0045), (.0095, .0040), (0, .0040)], 18, M @ xf(V(-.064, -.044, 0)), CH); rbox(m, (-.064, -.044, .0042), (.0016, .009, .0012), .0003, 1, M, 'black_void')
    f = MB(); sweep(f, app(M, smooth_path([(-.066, 0, .004), (-.058, 0, .018), (-.030, 0, .027), (.030, 0, .027), (.058, 0, .018), (.066, 0, .004)], n=17)), rpoly([(-.0105, -.0035, .003), (.0105, -.0035, .003), (.0105, .0035, .003), (-.0105, .0035, .003)], .1, arc=3), M[:3, 2], mat=CH); lathe(f, [(.0078, .018), (.0078, .0300), (.0062, .0318), (0, .0322)], 16, M @ xf(V(-.052, 0, 0)), CH); return m, f
def drip():
    """Drip rail with a bright cap."""
    m = MB(); r = rail(.028); r = np.vstack([r[:1] - unit(r[1:2] - r[:1]) * .018, r]); on_chart(m, SIDE, r, rpoly([(.0075, -.003), (.0075, .0075, .002), (.0045, .0085, .001), (.003, .0035, .001), (-.0045, .003, .001), (-.0075, -.003)], .1, arc=2), 0, mat=CH); d = unit(r[1] - r[0]); q = r[0] + d * .004; P, N = SIDE(np.array([q, q + d * .01])); M = xf(P[0] + N[0] * .0022, N[0], P[1] - P[0]); rbox(m, (0, 0, 0), (.015, .0185, .0135), .004, 2, M, CH); return m          # with a little shoe at its foot
def cowl():
    """Air intake between hood and windshield, with slots."""
    m = MB(); X = HX - .001; x = W(-X, X, 33); H_ = []; mid = lambda c: (HOOD_BACK(c) + float(glass_foot(A([c]))[0])) / 2 + .001
    for c in np.r_[np.arange(-.60, -.17, .043), np.arange(.17, .62, .043)]: a = mid(c); H_.append(rpoly([(c - .015, a - .0100, .003), (c + .015, a - .0100, .003), (c + .015, a + .0110, .003), (c - .015, a + .0110, .003)], .1, arc=2))
    panel(m, HOOD.shifted(-.004), [(np.stack([x, glass_foot(x, -.001)], 1), edge(gap=0, r=.002, fold=.006)), (np.stack([x[::-1], HOOD_BACK(x)[::-1] - .0045], 1), edge(gap=0, r=.003, fold=.022))], [(h, edge(gap=0, r=.001, fold=.006, seg=1)) for h in H_], us=x[1:-1], vs=[lambda w: glass_foot(w, .0030), lambda w: glass_foot(w, -.0010)], cell=.03, mat=PB)
    q = np.stack([[HOOD(np.array([[a, lerp(HOOD_BACK(a) - .006, float(glass_foot(A([a]), .004)[0]), k)]]), -.017)[0][0] for k in (0, 1)] for a in W(-.64, .64, 13)]); grid(m, q, mat='black_void'); fixf(m.p[-1], V(0, 0, 1))
    for x_ in (-.27, .27): J = on(HOOD, (x_, HOOD_BACK(x_) - .015), -.004, V(1, 0, 0)); rbox(m, (0, 0, .0030), (.020, .013, .0065), .0025, 2, J, PB); rbox(m, (0, -.0060, .0040), (.006, .003, .0025), .0008, 1, J, 'black_void')
    
    for s in (-1, 1):                                          # below the corners of the windshield: from the rubber down to the painted cowl
        p = W(.50, .790, 14); T = HOOD.raw(np.stack([p, glass_foot(p)], 1)); T[:, 0] = np.minimum(T[:, 0], smooth_side(T[:, 1], T[:, 2]) - .020); x = T[:, 0]; zb = np.maximum(.9635 - .034 * (x / .9) ** 2 - .030 * (x / .9) ** 6, .938) + .010; B_ = np.stack([x, WS(x, zb) - .010, zb], 1); A_ = T + V(0, -.0035, -.0025); G = rows(A_ + V(0, .010, -.010), A_, lerp(A_, B_, .5), B_) * V(s, 1, 1); sheet(m, G, V(0, 1, .6), 0, 'plastic_black', 40)
    return m
def plates():
    """-> plate, frame and place, front and rear: under the bumper in front, on the apron at the rear"""
    R = []
    for M in (xf(V(0, float(FRONT(0, .42)) + .012, .3360), (0, 1, .06), (-1, 0, 0)), xf(V(0, float(REAR(0, .44)) - .012, .3960), (0, -1, .06), (1, 0, 0))):
        m = MB(); sq = lambda w, h, r: rpoly([(-w, -h, r), (w, -h, r), (w, h, r), (-w, h, r)], .3, arc=3); plate(m, sq(.260, .055, .008), .0016, (), M, .0004, 'plate', True)
        for q in m.p[:1]: q['UV'] = q['UV'] / V(.52, .11) + .5
        f = MB(); plate(f, sq(.268, .063, .012), .006, [sq(.2595, .0545, .008)], M @ xf(V(0, 0, -.0035)), .001, PB, False); plate(f, sq(.250, .045, .008), .003, (), M @ xf(V(0, 0, -.0040)), .0005, PB, True); [lathe(m, [(.0055, .0016), (.0055, .0032), (.004, .0040), (0, .0040)], 10, M @ xf(V(x, 0, 0)), 'steel_zinc') for x in (-.19, .19)]; R.append((m, f, M))
    return R
def signs():
    y = float(FACE(np.array([[0, MID]]))[0][0, 1]); o = dict(front=anvil(xf(V(0, y - .004, MID), (0, 1, 0), (-1, 0, 0)), .056)); o['rear'] = word('STALLARD', on(TAIL, (0, .7075), .0004, V(1, 0, 0)), .046, CH, .0035, 1.28)
    M = on(SIDE, (.968, .742), .0004, V(0, 1, 0)); r = word('BRUTE', M, .034, CH, .003, 1.25); F = np.diag([-1., 1, 1, 1]); L = F @ M; L[:3, 0] *= -1; l = word('BRUTE', L, .034, CH, .003, 1.25); o['side_r'], o['side_l'] = r, l; return o
def everything():
    o = {}; o.update(lamps_front((.822, 2.205, .645))); o.update(lamps_rear()); o['grille'] = grille(); o['front'], o['rear'] = bumpers(); o['g'], o['s'] = glass(); o['drip'] = drip(); o['handle'], o['flap'] = handle(); o['mirror'], o['mirror_glass'], o['mirror_at'] = mirror(); o['cowl'] = cowl(); o['w1'] = wiper(*WIPERS['l']); o['w2'] = wiper(*WIPERS['r']); o['plates'] = plates(); o['aerial'] = whip((.722, 1.080)); o['signs'] = signs(); return o
