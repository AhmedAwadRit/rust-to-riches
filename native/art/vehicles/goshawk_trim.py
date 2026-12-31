"""Outside fittings of the Goshawk: lamps deep in the fenders, a dark mouth with bright blades, thin chrome bumpers, bright window frames, almond rear lamps, the signs of the make."""
from common_trim import *
import kit
kit.UVSCALE.update(fabric_seat=kit.GRAIN, strap=kit.GRAIN)                     # both are leather here; meters per repeat of the grain
CH = 'chrome'; W = np.linspace; f_ = V(-1, 1, 1)
LOOK = {'enamel_black': dict(c=(.010, .011, .014), r=.18), 'enamel_white': dict(c=(.78, .77, .72), r=.20), 'chrome_dull': dict(c=(.62, .62, .62), m=1, r=.32), 'alu_brushed': dict(c=(.60, .60, .59), m=1, r=.42),
        'vinyl': dict(ntex='grain_n', ns=.6, c=(.098, .0175, .0130), r=.46), 'fabric_seat': dict(ntex='grain_n', ns=.45, c=(.112, .0200, .0148), r=.45), 'piping': dict(c=(.30, .075, .055), r=.5), 'plastic_trim': dict(ntex='grain_n', ns=.55, c=(.088, .0165, .0125), r=.56),
        'plastic_dash': dict(ntex='grain_n', ns=.6, c=(.016, .0155, .015), r=.62), 'plastic_dash_top': dict(ntex='grain_n', ns=.9, c=(.015, .0145, .014), r=.78), 'plastic_dash_dark': dict(ntex='grain_n', ns=.35, c=(.012, .0115, .011), r=.55), 'carpet': dict(ntex='pile_n', c=(.040, .012, .010), r=.95), 'headliner': dict(ntex='pile_n', ns=.4, c=(.42, .40, .35), r=.95),
        'strap': dict(ntex='grain_n', ns=.4, c=(.060, .024, .012), r=.5), 'needle_red': dict(c=(.62, .10, .02), r=.4),
        'wood_rim': dict(tex='wood', c=(.26, .11, .045), r=.24)}
def dome_lens(M, R, h, mat, amp, pitch, base=.004, n=40, vertical=True, k=9):
    """A round pressed glass with ribs in its back."""
    m = MB(); r = R * np.sin(W(0, 1, k) * math.pi / 2); r[0] = 1e-5; t = np.arange(n) / n * 2 * math.pi; x, z = np.cos(t)[:, None] * r, np.sin(t)[:, None] * r; P = np.stack([x, z, np.broadcast_to(base + h * (1 - (r / R) ** 2), x.shape)], 2); N = np.stack([x * 2 * h / R ** 2, z * 2 * h / R ** 2, np.ones_like(x)], 2)
    N[..., 0 if vertical else 1] += amp * np.sin((x if vertical else z) / pitch * 2 * math.pi); N = unit(N); grid(m, app(M, P.reshape(-1, 3)).reshape(P.shape), cu=True, mat=mat, N=(N.reshape(-1, 3) @ M[:3, :3].T).reshape(N.shape)); face(m.p[0], M[:3, 2]); return m
# ---- lamps
def lamps_front():
    o = {}; M = xf(V(LX, LY - .012, LZ), (0, 1, 0), (-1, 0, 0)); R = LAMP_R - .0045; o['glass_head_r'] = dome_lens(M, R - .001, .020, 'lens_clear', .20, .0125, .007, 40)
    m = MB(); rr = np.r_[.012, .022, .036, .052, .066, .076, R - .001]; lathe(m, [(r, -.064 + .069 * (r / R) ** 2) for r in rr], 28, M, 'reflector'); face(m.p[-1], ('to', app(M, V(0, 0, .15)))); lathe(m, [(.0125, -.063), (.0125, -.058), (.006, -.056)], 14, M, 'steel_zinc'); bulb(m, M @ xf(V(0, 0, -.058)), .0065, .030); o['light_head_r'] = m
    m = MB(); lathe(m, [(LR + .0045, -.006), (LR + .0035, .0020), (LR - .0025, .0085), (LR - .0065, .0115), (R + .0010, .0120), (R - .0006, .0070), (R - .0006, -.010)], 44, M, CH, ang=60); lathe(m, [(.0035, .0), (.0035, .003), (0, .0036)], 8, M @ xf(V(0, -R - .0065, .0105)), 'steel_zinc')
    (x, z) = LAMPS[1]; P, N = FACE(np.array([[x, z]])); D = unit(N[0] * V(.8, 1, .4)); T = xf(P[0] - D * .004, D, (-1, 0, 0)); o['light_indicator_fr'] = dome_lens(T, .0290, .012, 'lens_amber', .25, .007, .008, 28, True, 6); lathe(m, [(.0375, -.022), (.0375, .002), (.0350, .0085), (.0315, .0105), (.0293, .0080), (.0290, .001)], 30, T, CH, ang=60); lathe(m, [(.0290, .002), (.010, .0005), (0, .0005)], 18, T, 'reflector'); bulb(m, T @ xf(V(0, 0, .001)), .006, .011); o['lamp_front_r'] = m; return o
CELLS = (('light_reverse_r', 'lens_clear', .330, .4180), ('light_tail_r', 'lens_red', .4180, .5060), ('light_brake_r', 'lens_red', .5060, .5820), ('light_indicator_rr', 'lens_amber', .5820, .6600))
def lamps_rear():
    """An almond of four lenses in a bright rim: clear at the point, red, amber at the blunt end."""
    o = {}; q = ccw(tail_xz(.0010, .010)); qx = lambda a, b: np.array([p for p in clip_x(q, a, b)])
    for nm, mat, a, b in CELLS:
        L = qx(a + .0006, b - .0006); w = w_tail(L[:, 0], L[:, 1]); w = ccw(resample(np.vstack([w, w[:1]]), .008)[:-1]); m = MB(); lens(m, SIDE, w, W(w[:, 0].min() + .004, w[:, 0].max() - .004, 9), W(w[:, 1].min() + .004, w[:, 1].max() - .004, 17), mat, .0035, amp=.30, pitch=.0092, ax=V(0, 0, 1), along=1, thick=.008); o[nm] = m
    l = ccw(tail_loop()); m = MB(); on_chart(m, SIDE, l, [(-.0070, -.003), (-.0070, .0040), (-.0042, .0078), (-.0008, .0075), (.0010, .0040), (.0010, -.010)], 0, True, CH, ang=55)
    b = MB(); panel(b, SIDE.shifted(-.022), l, cell=.03, e=BUTT, mat='reflector'); m.join(b); g = MB(); P0, _ = SIDE(l, -.004); P1, _ = SIDE(l, -.022); grid(g, np.stack([P0, P1]), cv=True, mat='reflector'); face(g.p[0], ('to', SIDE(w_tail(.52, .67))[0][0])); m.join(g)
    for x in (.395, .464, .545, .612): P, N = TAIL(np.array([[x, .667]]), -.022); bulb(m, xf(P[0], N[0]), .007, .012)
    o['lamp_rear_r'] = m; return o
def clip_x(q, a, b):
    """The part of a closed outline between two values of x."""
    for s, c in ((1, a), (-1, b)):
        R = []; n = len(q)
        for i in range(n):
            p, r = q[i], q[(i + 1) % n]; u, v = s * (p[0] - c), s * (r[0] - c)
            if u >= 0: R.append(p)
            if u * v < 0: R.append(p + (r - p) * (u / (u - v)))
        q = R
    return q
# ---- mouth
def grille():
    """Dark mouth with four bright blades, a rim, and the wing of the make across the middle."""
    m = MB(); L = ccw(mouth(-.001)); P, N = FACE(L, 0); sweep(m, P, ccw(rpoly([(-.0065, -.010), (-.0065, .0045, .003), (-.0010, .0085, .004), (.0055, .0050, .003), (.0065, -.004)], .1, arc=3)), N, True, mat=CH, ang=55)
    b = MB(); panel(b, FACE.shifted(-.075), mouth(-.006), cell=.05, e=BUTT, mat='black_void'); m.join(b); g = MB(); q = mouth(.0010); P0, _ = FACE(q, -.002); P1, _ = FACE(q, -.075); grid(g, np.stack([P0, P1]), cv=True, mat=PB); face(g.p[0], ('to', V(0, 2.16, .46))); m.join(g); Q = mouth(.003)
    def across(z):
        """x where a blade at height z (above the arched middle line) meets the rim."""
        x = W(0, .362, 120); up, lo = (np.array([np.interp(v, *(lambda c: (c[:, 0], c[:, 1]))((lambda c: c[np.argsort(c[:, 0])])(Q[(Q[:, 1] > .4600 - .046 * (Q[:, 0] / .365) ** 2) == t]))) for v in x]) for t in (True, False)); h = MIDZ(x) + z * (1 - .35 * (x / .362) ** 2); k = (h < up - .001) & (h > lo + .001); return x[k].max() if k.any() else 0
    for z in (-.0230, .0010, .0250, .0480):
        X = across(z); x = W(-X, X, 25); h = MIDZ(x) + z * (1 - .35 * (x / .362) ** 2); P, N = FACE(np.stack([x, h], 1), -.020); sweep(m, P, rpoly([(-.0020, -.026), (-.0034, .000, .002), (0, .0042, .003), (.0034, .000, .002), (.0020, -.026)], .1, arc=2), N, mat='chrome_dull', caps=False, ang=50)
    P, N = FACE(A([[0, .4790]]), -.004); M = xf(P[0], V(0, 1, 0), V(-1, 0, 0)); m.join(wing(M, 1.0)); return m
MIDZ = lambda x: .4660 - .046 * (y_(x) / .365) ** 2
def wing(M, s=1.0, mat=CH):
    """A spread wing on both sides of a small round shield."""
    m = MB(); o = A([(.020, -.0085), (.060, -.0060), (.094, -.0105), (.118, -.0205), (.110, -.0075), (.086, .0050), (.056, .0098), (.020, .0085)]) * s
    for k in (1, -1): plate(m, ccw(o * [k, 1]), .0042 * s, (), M @ xf(V(0, 0, 0)), .0012 * s, mat, False); [plate(m, ccw(A([(a, -.0040), (a + .024, -.0060 - i * .0012), (a + .023, -.0040 - i * .0010), (a, -.0020)]) * [k, 1] * s), .0008 * s, (), M @ xf(V(0, 0, .0043 * s)), .0002, 'enamel_black', False) for i, a in enumerate((.030, .054, .078))]
    m.join(badge(M @ xf(V(0, 0, .001)), .84 * s)); return m
def badge(M, s=1.0):
    """Hobday: a round black shield with a chrome rim, an H whose bar is a wing."""
    m = MB(); lathe(m, [(.0275 * s, 0), (.0285 * s, .003 * s), (.0275 * s, .0058 * s), (.0245 * s, .0062 * s), (.0238 * s, .0040 * s)], 32, M, CH, ang=60); lathe(m, [(.0240 * s, .0036 * s), (.012 * s, .0048 * s), (0, .0050 * s)], 28, M, 'enamel_black'); face(m.p[-1], M[:3, 2])
    for sg in (-1, 1): plate(m, A([(sg * .0062, -.0135), (sg * .0108, -.0120), (sg * .0108, .0120), (sg * .0062, .0135)]) * s, .0022 * s, (), M @ xf(V(0, 0, .0036 * s)), .0005 * s, CH, False)
    plate(m, A([(-.0190, .0030), (-.0070, -.0030), (.0070, -.0030), (.0190, .0030), (.0100, .0032), (.0, .0014), (-.0100, .0032)]) * s, .0026 * s, (), M @ xf(V(0, 0, .0036 * s)), .0004 * s, 'enamel_white', False); return m
def hawk(M, s=1.0, flip=1):
    """A hawk that stoops: wings swept back, seen from the side. It looks along x."""
    m = MB(); o = A([(-.050, .0040), (-.032, .0030), (-.016, .0050), (-.030, .0200), (-.038, .0330), (-.016, .0230), (.004, .0095), (.018, .0085), (.0265, .0060), (.0330, .0005), (.0255, -.0010), (.0180, -.0045), (.004, -.0065), (-.012, -.0050), (-.028, -.0120), (-.024, -.0045), (-.048, -.0030)]) * s * [flip, 1]; plate(m, ccw(o), .0028 * s, (), M, .0007 * s, CH, False)
    w = A([(-.0290, .0265), (-.0130, .0190), (.0030, .0085), (-.0100, .0075), (-.0210, .0170)]) * s * [flip, 1]; plate(m, ccw(w), .0033 * s, (), M, .0003 * s, 'enamel_black', False); return m
# ---- bumpers
ZF_, ZR_ = .3480, .4440                 # middle of the blades, front and rear
SECT = [(-.012, .0290, .004), (-.003, .0330, .004), (.0090, .0180, .016), (.0125, .0, .03), (.0090, -.0180, .016), (-.003, -.0330, .004), (-.012, -.0290, .004), (-.004, 0, .03)]
def blade(P, y, e0=1, e1=1):
    """Chrome blade along a path at the height of its middle; e0, e1: its ends drawn in round."""
    m = MB(); n = len(P); i = np.arange(n, dtype=float); e = np.minimum(np.clip(i / 2.6, 0, 1) if e0 else 1, np.clip((n - 1 - i) / 2.6, 0, 1) if e1 else 1); k = np.stack([.45 + .55 * np.sin(e * math.pi / 2), .45 + .55 * np.sin(e * math.pi / 2)], 1); T, Sd, U = frames(P, V(0, 0, 1)); out = P[n // 2] - V(0, 1.2 * y, P[n // 2][2]); sg = 1 if Sd[n // 2] @ (out * V(1, 1, 0)) > 0 else -1
    sweep(m, P, ccw(rpoly(SECT, .1, arc=4) * [sg, 1]), V(0, 0, 1), mat=CH, scale=k, ang=50); return m
def bumper_f():
    """Two short blades that leave the middle to the number plate."""
    m = MB(); w1 = float(w_face(.300, ZF_)[0, 0]); w = W(YF + ARCH_R + .050, w1, 17); P, N = SIDE(np.stack([w, 0 * w + ZF_], 1), BUMP[0] - .012); lift = V(0, 0, 1) * (P[:, 2:] * 0 + 0); P = P * V(1, 1, 0) + V(0, 0, ZF_); m.join(blade(P, 1)); q = P[-4]; rbox(m, q - V(0, .045, 0), (.030, .080, .022), .003, 1, None, 'steel_black'); q = P[6]; rbox(m, q - V(.040, .020, 0), (.080, .030, .022), .003, 1, None, 'steel_black'); return m.join(m.mirrored())
def bumper_r():
    """One blade across the tail and round both corners, with two overriders."""
    m = MB(); w0 = float(w_tail(0, ZR_)[0, 0]); w = np.r_[W(YR - ARCH_R - .045, float(YB(ZR_)), 6)[:-1], W(float(YB(ZR_)), w0, 18)]; P, N = SIDE(np.stack([w, 0 * w + ZR_], 1), BUMP[1] - .012); P = P * V(1, 1, 0) + V(0, 0, ZR_); P[-1, 0] = 0; Q = np.vstack([P, (P[:-1] * f_)[::-1]]); m.join(blade(Q, -1))
    for x in (-.250, .250):
        p = Q[np.argmin(np.abs(Q[:, 0] - x))]; b = V(p[0], p[1] - .004, ZR_); G = []
        for t in W(0, 1, 13): a = (t - .5) * math.pi; r = math.cos(a) ** .50 * .0160 if 0 < t < 1 else 1e-5; h = math.sin(a) * .058; G.append([b + V(math.cos(u) * r, -(max(math.sin(u), -.35) * r * 1.6 + .004 - .010 * (h / .058) ** 2), h + .004) for u in np.arange(16) / 16 * 2 * math.pi])
        g = MB(); grid(g, A(G).transpose(1, 0, 2), cu=True, mat=CH, ang=70); face(g.p[0], ('from', b)); m.join(g); rbox(m, b - V(0, .0285, -.004), (.010, .008, .060), .0035, 2, None, RU); rbox(m, b + V(0, .050, 0), (.026, .090, .020), .003, 1, None, 'steel_black')
    return m
# ---- glass
FRAME = [(-.0115, -.002), (-.0115, .0030), (-.0072, .0058), (-.0018, .0064), (.0030, .0030), (.0040, -.004)]           # bright strip round fixed glass, seen in section
def window_flap(m, dw, z0):
    """Flap of the window rubber inside the frame of the door, above the waist: it covers the slit between glass and frame."""
    k = dw[:, 1] > z0; i = int(np.argmax(k & ~np.roll(k, 1))); R = [np.roll(offset2(dw, e), -i, 0)[:k.sum()] for e in (-.0130, -.0055, -.0005)]
    sheet(m, rows(*[SIDE(r, d)[0] for r, d in zip(R, (-.0125, -.0170, -.0175))]), V(-1, 0, 0), 0, 'rubber', 60)
def glass():
    g = {}; s = {}; m = MB(); g['windshield'] = pane(SCREEN, screen_loop(.010), W(-.60, .60, 19), W(.885, 1.13, 8), .0055, -.0035); P, N = SCREEN(screen_loop(.009), .001); sweep(m, P, SEALP(.0125, .0075), N, True, mat=RU); s['windshield'] = m
    bw = ccw(back_window()); g['rear'] = pane(BACK, offset2(bw, .006), W(-.52, .52, 13), W(.38, .79, 8), .004, -.004); m = MB(); on_chart(m, BACK, bw, SEALP(.0105, .0055), .0005, True); on_chart(m, BACK, offset2(bw, .0135), FRAME, 0, True, CH); s['rear'] = m
    qw = ccw(quarter_window()); g['quarter'] = pane(SIDE, offset2(qw, .005), W(-1.17, -.75, 9), W(.875, 1.06, 5), .004, -.004); m = MB(); on_chart(m, SIDE, qw, SEALP(.0085, .0050), .0005, True); on_chart(m, SIDE, offset2(qw, .0105), FRAME, 0, True, CH); s['quarter'] = m
    dw = ccw(door_window()); g['door'] = pane(SIDE, offset2(dw, -.006), W(-.61, .20, 13), W(.86, 1.08, 6), .004, -.013); m = MB(); on_chart(m, SIDE, offset2(dw, .002), rpoly([(-.006, -.018), (-.006, .0015, .002), (.003, .001, .002), (.006, -.007, .001), (.006, -.018)], .1, arc=2), 0, True); on_chart(m, SIDE, offset2(dw, .0110), FRAME, 0, True, CH)
    z0 = WAIST + .003; y0, y1 = dw[np.abs(dw[:, 1] - z0) < .006, 0].max(), YE + .054; y = W(y0 + .004, y1 - .004, 12); on_chart(m, SIDE, np.stack([y, 0 * y + z0 - .001], 1), rpoly([(-.011, -.002), (-.011, .004, .002), (.004, .0065, .003), (.010, -.004, .001), (.008, -.012)], .1, arc=2))
    zi = DR.z(.8985) + .0018; at = lambda d, h: np.stack([smooth_side(y, h) - d, y, h], 1); z = 0 * y + z0 - .001; sheet(m, rows(at(.0262, 0 * y + zi), at(.0255, z), at(.0215, z + .005), at(.0172, z + .004), at(.0170, z - .008)), V(-1, 0, .5), 0, 'rubber', 50); window_flap(m, dw, z0 + .012)          # inside: the slot between glass and door
    v = y0 - .165; top = dw[(np.abs(dw[:, 0] - v) < .04) & (dw[:, 1] > .95), 1].mean(); on_chart(m, SIDE, np.stack([W(v, v - .010, 6), W(z0, top + .004, 6)], 1), rpoly([(-.0070, -.014), (-.0070, -.002, .003), (.0070, -.002, .003), (.0070, -.014)], .1, arc=2), -.002, mat=CH); s['door'] = m; return g, s
def mirror():
    """A chrome bullet on a short stalk, on the door. -> body, glass, foot"""
    M = on(SIDE, (.080, .8060), 0, V(0, 1, 0)); foot = M[:3, 3]; m = MB(); lathe(m, [(.0200, -.002), (.0205, .003), (.0150, .008), (.0085, .0110), (0, .0115)], 20, M, CH); c = foot + V(.086, .010, .088); tube(m, smooth_path([foot + M[:3, 2] * .005, foot + V(.030, .004, .018), foot + V(.062, .012, .048), c + V(-.004, .014, -.018)], n=9), .0060, 9, CH)
    D = xf(c, unit(V(-.20, -1, .05))); R_ = .0560; lathe(m, [(0, -.0660), (.012, -.0620), (.026, -.0500), (.038, -.0330), (.0490, -.0120), (R_ + .0005, .0010), (R_, .0040), (R_ - .003, .0052), (R_ - .004, .0030)], 32, D, CH, ang=60); g = MB(); t = np.arange(32) / 32 * 2 * math.pi; cap(g, app(D, np.stack([np.cos(t) * (R_ - .0032), np.sin(t) * (R_ - .0032), 0 * t + .0032], 1)), D[:3, 2], 'mirror', .0012); return m, g, foot
def handle(at=(-.420, .7030)):
    """Bright pull with a push button, and the lock under it. -> what stays, what moves"""
    M = on(SIDE, at, 0, V(0, 1, 0)); m = MB(); [rbox(m, (x, 0, .0025), (.030, .024, .007), .003, 2, M, CH) for x in (-.060, .060)]; lathe(m, [(.0120, -.001), (.0120, .0030), (.0105, .0045), (.0090, .0040), (0, .0040)], 18, M @ xf(V(-.060, -.040, 0)), CH); rbox(m, (-.060, -.040, .0042), (.0016, .009, .0012), .0003, 1, M, 'black_void')
    f = MB(); sweep(f, app(M, smooth_path([(-.062, 0, .004), (-.054, 0, .018), (-.028, 0, .026), (.028, 0, .026), (.054, 0, .018), (.062, 0, .004)], n=17)), rpoly([(-.0095, -.0032, .003), (.0095, -.0032, .003), (.0095, .0032, .003), (-.0095, .0032, .003)], .1, arc=3), M[:3, 2], mat=CH); lathe(f, [(.0074, .018), (.0074, .0290), (.0060, .0308), (0, .0312)], 16, M @ xf(V(-.048, 0, 0)), CH); return m, f
def drip():
    m = MB(); r = rail(.028); r = np.vstack([r[:1] - unit(r[1:2] - r[:1]) * .018, r]); on_chart(m, SIDE, r, rpoly([(.0070, -.003), (.0070, .0070, .002), (.0042, .0080, .001), (.003, .0035, .001), (-.0045, .003, .001), (-.0070, -.003)], .1, arc=2), 0, mat=CH); return m
STRIP = ccw(rpoly([(-.0065, -.001), (-.0056, .0036, .002), (0, .0060, .004), (.0056, .0036, .002), (.0065, -.001)], .1, arc=2))
def bead(ch, ab): m = MB(); P, N = ch(ab, 0); n = len(ab); i = np.arange(n); e = np.minimum(i, n - 1 - i); sweep(m, P, STRIP, N, mat=CH, scale=np.where(e == 0, .50, np.where(e == 1, .85, 1.)), ang=55); return m
def side_trim():
    """Bright strip along the sill, dark slots with a bright leading edge behind the front wheel."""
    a = bead(SIDE, np.stack([W(YE - .060, 1.150, 36), 0 * W(0, 1, 36) + .2290], 1))
    from goshawk_skin import gills
    for g, _ in gills():
        g = ccw(g); b = MB(); panel(b, SIDE.shifted(-.016), offset2(g, .002), cell=.03, e=BUTT, mat='black_void'); a.join(b); y = g[:, 0]; lo, hi = g[np.argmin(g[:, 1])], g[np.argmax(g[:, 1])]; z = W(g[:, 1].min() + .006, g[:, 1].max() - .006, 9); fr = np.array([g[(np.abs(g[:, 1] - q) < .02), 0].max() for q in z]); k = np.polyfit(z, fr, 1); on_chart(a, SIDE, np.stack([np.polyval(k, z) - .0010, z], 1), rpoly([(-.0050, -.006), (-.0050, .0030, .0015), (.0012, .0042, .002), (.0030, .0010, .001), (.0030, -.002)], .1, arc=2), 0, mat=CH)
    return a
# ---- in front of the windshield
def glass_foot(p, d=0):
    """y where the hood surface meets the glass, for places p across the hood chart."""
    p = np.asarray(p, float); y = 0 * p + .36
    for _ in range(24): X = HOOD.raw(np.stack([p, y], 1)); y = WS(X[:, 0], X[:, 2]) + .0015
    return y - .0015 + d
def cowl():
    """Air intake between hood and windshield, with slots, and two washer jets."""
    X = .669; m = MB(); x = W(-X, X, 33); H_ = []; mid = lambda c: (HOOD_BACK(c) + float(glass_foot(A([c]))[0])) / 2 + .001
    for c in np.r_[np.arange(-.52, -.13, .040), np.arange(.13, .54, .040)]: a = mid(c); H_.append(rpoly([(c - .014, a - .0065, .003), (c + .014, a - .0065, .003), (c + .014, a + .0065, .003), (c - .014, a + .0065, .003)], .1, arc=2))
    panel(m, HOOD.shifted(-.004), [(np.stack([x, glass_foot(x, -.001)], 1), edge(gap=0, r=.002, fold=.006)), (np.stack([x[::-1], HOOD_BACK(x)[::-1] - .0045], 1), edge(gap=0, r=.003, fold=.022))], [(h, edge(gap=0, r=.001, fold=.006, seg=1)) for h in H_], us=x[1:-1], vs=[lambda w: glass_foot(w, .0030), lambda w: glass_foot(w, -.0010)], cell=.03, mat='paint_body')
    q = np.stack([[HOOD(np.array([[a, lerp(HOOD_BACK(a) - .006, float(glass_foot(A([a]), .004)[0]), k)]]), -.017)[0][0] for k in (0, 1)] for a in W(-.60, .60, 13)]); grid(m, q, mat='black_void'); fixf(m.p[-1], V(0, 0, 1))
    for x_ in (-.09, .09): J = on(HOOD, (x_, HOOD_BACK(x_) - .012), -.004, V(1, 0, 0)); lathe(m, [(.0070, -.001), (.0070, .003), (.0045, .008), (0, .009)], 12, J, CH)
    yh, zh = HINGE_HOOD[1:]
    for s in (-1, 1):          # barrels the hood turns in; their other leaf goes down through the gap, see hood_leaf
        x_ = s * HX_; lathe(m, [(0, -.0245), (.0048, -.0245), (.0058, -.0235), (.0058, -.0085), (.0050, -.0080), (.0058, -.0075), (.0058, .0075), (.0050, .0080), (.0058, .0085), (.0058, .0235), (.0048, .0245), (0, .0245)], 14, xf((x_, yh, zh), V(1, 0, 0)), CH, ang=50)
        J = on(HOOD, (x_, yh - .012), -.0030, V(1, 0, 0)); rbox(m, (0, 0, .0004), (.047, .020, .0032), .001, 1, J, CH); [lathe(m, [(.0036, .0018), (.0030, .0032), (0, .0036)], 10, J @ xf((k * .015, -.003, 0)), CH) for k in (-1, 1)]
    return m
HX_ = .565          # the two hinges of the hood, right and left of the middle
def behind_card(m, ys, zs, d=.0780):
    """The inner face of the door is made of long flat pieces and stood through the door card where the side is round. Under the card it stays `d` inside the skin."""
    w = np.array([(a, b, 1 - a - b) for a in W(0, 1, 6) for b in W(0, 1, 6) if a + b < 1.001])
    for q in m.p:
        P = A(q['P']).copy(); F = A(q['F'], int); T = F if F.shape[1] == 3 else np.vstack([F[:, [0, 1, 2]], F[:, [0, 2, 3]]])
        for _ in range(12):
            S = np.einsum('kj,tjc->tkc', w, P[T]); over = smooth_side(S[..., 1], S[..., 2]) - S[..., 0] - d; ok = (S[..., 1] > ys[0]) & (S[..., 1] < ys[1]) & (S[..., 2] > zs[0]) & (S[..., 2] < zs[1]) & (over < .03); g = np.where(ok, over, 0).max(1)
            if g.max() < 1e-4: break
            push = np.zeros(len(P)); [np.maximum.at(push, T[:, j], g) for j in range(3)]; P[:, 0] += push * .8
        q['P'] = P
    return m
def door_lip(m):
    """Lip of the door seal above the waist: from the tube out to the frame of the door. Between the two one saw the skin from behind."""
    from common_inner import DGAP
    L = DGAP(); n = normals2(L); k = L[:, 1] > DR.z(.93); i = int(np.argmax(k & ~np.roll(k, 1))); L, n, k = (np.roll(a, -i, 0) for a in (L, n, k)); L, n = L[k], n[k]; xs = smooth_side(L[:, 0], L[:, 1]); at = lambda e, d: np.column_stack([xs - d, L + n * e])
    for t in (1, -1): sheet(m, rows(at(.0215, .067), at(.0205, .052), at(.0232, .0335)), V(-t * .3, 0, -t), 0, 'rubber', 60)
    return m
def hood_leaf():
    """The moving leaves of the hinges, under the hood."""
    m = MB(); yh, zh = HINGE_HOOD[1:]; pr = [(-.0011, -.021), (.0011, -.021), (.0011, .021), (-.0011, .021)]
    for s in (-1, 1):
        x_ = s * HX_; g = float(HOOD_BACK(x_)) - .0022; u = lambda y: float(HOOD(np.array([[x_, y]]), -.0262)[0][0][2]); z0 = u(g + .012) - .0015; P = A([(x_, g, zh - .0085), (x_, g, z0 + .0060), (x_, g + .0018, z0 + .0018), (x_, g + .0060, z0), (x_, g + .040, u(g + .040)), (x_, g + .080, u(g + .080)), (x_, g + .115, u(g + .115))]); sweep(m, P, pr, V(1, 0, 0), mat='paint_body')
        for d in (.055, .095): J = on(HOOD, (x_, g + d), -.0270, V(1, 0, 0)); hexhead(m, xf(J[:3, 3], -J[:3, 2], J[:3, 0]), .010, .005, 'paint_body', True)
    return m
WIPERS = dict(l=((-.400, .8800), ((-.545, .8960), (-.130, .8860))), r=((.090, .8740), ((-.085, .8870), (.360, .8890))))
def bright(o):
    for q in o[0].p: q['mat'] = 'chrome_dull' if q['mat'] == 'steel_black' else q['mat']
    return o
def plates():
    """-> plate, frame and place, front and rear: between the front blades, and in the tail over the bumper"""
    R = []; nr = TAIL(A([[0, .565]]))[1][0]
    for fr, M in ((1, xf(V(0, float(FRONT(0, .345)) + .020, .3380), (0, 1, .02), (-1, 0, 0))), (0, xf(V(0, float(REAR(0, .5650)) - .013, .5650), nr, (1, 0, 0)))):
        m = MB(); sq = lambda w, h, r: rpoly([(-w, -h, r), (w, -h, r), (w, h, r), (-w, h, r)], .3, arc=3); plate(m, sq(.260, .055, .008), .0016, (), M, .0004, 'plate', True)
        for q in m.p[:1]: q['UV'] = q['UV'] / V(.52, .11) + .5
        [lathe(m, [(.0055, .0016), (.0055, .0032), (.004, .0040), (0, .0040)], 10, M @ xf(V(x, 0, 0)), 'steel_zinc') for x in (-.19, .19)]; f = MB(); plate(f, sq(.266, .061, .012), .006, [sq(.2595, .0545, .008)], M @ xf(V(0, 0, -.0035)), .001, CH, False); plate(f, sq(.250, .045, .008), .003, (), M @ xf(V(0, 0, -.0040)), .0005, PB, True)
        for x in (-.15, .15): rbox(f, (x, 0, -.012), (.030, .040, .020), .003, 1, M, 'steel_black')
        R.append((m, f, M))
    z = .565 + .072; f = R[1][1]; M = xf(V(0, float(REAR(0, z)), z), nr, V(1, 0, 0)); sweep(f, app(M, np.stack([W(-.062, .062, 9), 0 * W(0, 1, 9), .012 + 0 * W(0, 1, 9)], 1)), rpoly([(-.013, -.016), (-.013, .010, .008), (.010, .022, .010), (.013, .006, .006), (.013, -.016)], .1, arc=3), M[:3, 2], mat=CH, ang=60, scale=np.interp(W(0, 1, 9), [0, .12, .88, 1], [.72, 1, 1, .72])); rbox(f, (0, -.0135, .016), (.080, .004, .012), .001, 1, M, 'lens_clear'); return R
def hood_trim():
    """Two outlets at the back of the hood, six slats each, in a bright rim. They ride on the hood."""
    m = MB()
    for s in (-1, 1):
        o = ccw(rpoly([(s * .285, .560, .012), (s * .430, .560, .012), (s * .418, .790, .012), (s * .285, .790, .012)], .03, arc=3)); on_chart(m, HOOD, o, rpoly([(-.0035, -.002), (-.0035, .0036, .002), (.0035, .0036, .002), (.0035, -.002)], .1, arc=2), 0, True, CH, ang=55); b = MB(); panel(b, HOOD.shifted(.0008), o, cell=.06, e=BUTT, mat='black_void'); m.join(b)
        for i in range(6): y = .585 + .036 * i; x = s * W(.290, .4255 - (y - .56) * .052, 5); P, N = HOOD(np.stack([x, 0 * x + y], 1), .0010); g = MB(); sweep(g, P, [(-.0135, .0002), (-.0120, .0010), (.0110, .0075), (.0125, .0066), (.0060, .0010)] if s > 0 else [(.0135, .0002), (.0120, .0010), (-.0110, .0075), (-.0125, .0066), (-.0060, .0010)][::-1], N, mat='paint_body', caps=False, ang=50); m.join(g)
    return m
def lid_trim():
    """Handle with the lock at the rear edge of the trunk lid."""
    m = MB(); M = on(LIDC, (0, -1.945), 0, V(1, 0, 0)); plate(m, rpoly([(-.050, -.011, .008), (.050, -.011, .008), (.050, .011, .008), (-.050, .011, .008)], .1), .004, (), M, .0015, CH, False); rbox(m, (0, 0, .010), (.074, .012, .010), .005, 2, M, CH); lathe(m, [(.0085, .012), (.0085, .0165), (.007, .018), (0, .018)], 16, M, CH); rbox(m, (0, 0, .0183), (.0014, .009, .0008), .0003, 1, M, 'black_void'); return m
def aerial():
    m = MB(); M = on(SIDE, (-1.780, .8350), 0, V(1, 0, 0)); M = np.diag([-1., 1, 1, 1]) @ M; p, n = M[:3, 3], M[:3, 2]; d = unit(V(.02, -.24, .95)); lathe(m, [(.0135, -.002), (.0140, .003), (.0100, .009), (.007, .020), (.0045, .024), (0, .025)], 14, xf(p, unit(n * .6 + d * .4)), CH); tube(m, [p + d * .015, p + d * .30, p + d * .62], [.0021, .0017, .0011], 6, 'steel_bare'); lathe(m, [(0, 0), (.0026, .001), (.0026, .005), (0, .006)], 8, xf(p + d * .617, d), 'steel_bare'); return m
def signs():
    o = {}; P, N = FACE(A([[0, .640]])); o['front'] = badge(xf(P[0] - N[0] * .0010, N[0], (-1, 0, 0)), .98); o['rear'] = letters_('HOBDAY', on(TAIL, (0, .722), .0004, V(1, 0, 0)), .026, 2.4, .0024).join(letters_('GOSHAWK', on(TAIL, (.425, .5450), .0004, V(1, 0, 0)), .0200, 1.6, .0022))
    M = on(SIDE, (.780, .5750), .0004, V(0, 1, 0)); o['side_r'] = hawk(M, 1.05); o['side_l'] = hawk(M, 1.05).mirrored(); return o
G5 = {'H': [[(0, 0), (0, 6)], [(4, 0), (4, 6)], [(0, 3.1), (4, 3.1)]], 'O': [[(2, 0), (.5, .5), (0, 2), (0, 4), (.5, 5.5), (2, 6), (3.5, 5.5), (4, 4), (4, 2), (3.5, .5), (2, 0)]], 'B': [[(0, 0), (0, 6), (2.6, 6), (3.6, 5.4), (3.6, 3.8), (2.6, 3.2), (0, 3.2)], [(2.6, 3.2), (4, 2.5), (4, .7), (2.8, 0), (0, 0)]], 'D': [[(0, 0), (0, 6), (2.4, 6), (4, 4.6), (4, 1.4), (2.4, 0), (0, 0)]], 'A': [[(0, 0), (2, 6), (4, 0)], [(.75, 2.1), (3.25, 2.1)]], 'Y': [[(0, 6), (2, 3), (4, 6)], [(2, 3), (2, 0)]],
      'G': [[(4, 5), (3, 6), (1, 6), (0, 4.6), (0, 1.4), (1, 0), (3, 0), (4, 1), (4, 2.8), (2.3, 2.8)]], 'S': [[(4, 5.2), (3, 6), (1, 6), (0, 5), (.2, 3.7), (3.8, 2.4), (4, 1), (3, 0), (1, 0), (0, .8)]], 'W': [[(-.3, 6), (.9, 0), (2, 4.2), (3.1, 0), (4.3, 6)]], 'K': [[(0, 0), (0, 6)], [(4, 6), (0, 2.6)], [(1.4, 3.8), (4, 0)]]}
def letters_(txt, M, h, gap=1.6, w=None):
    """A word in plain bright strokes, centered on M."""
    m = MB(); k = h / 6; n = len(txt); adv = 4 + gap; w = w or h * .085
    for i, c in enumerate(txt):
        for q in G5[c]: P = A([(x + (i - (n - 1) / 2) * adv - 2, y - 3, 0) for x, y in q]) * k; sweep(m, app(M, P), [(-w, 0), (-w * .88, w * 1.3), (w * .88, w * 1.3), (w, 0)], M[:3, 2], closed=False, mat=CH, ang=50)
    return m
def everything():
    o = {}; o.update(lamps_front()); o.update(lamps_rear()); o['grille'] = grille(); o['front'], o['rear'] = bumper_f(), bumper_r(); o['g'], o['s'] = glass(); o['drip'] = drip(); o['handle'], o['flap'] = handle(); o['mirror'], o['mirror_glass'], o['mirror_at'] = mirror(); o['cowl'] = cowl(); o['w1'] = bright(wiper(*WIPERS['l'])); o['w2'] = bright(wiper(*WIPERS['r'])); o['plates'] = plates(); o['aerial'] = aerial(); o['signs'] = signs(); o['side'] = side_trim(); o['hood'] = hood_trim(); o['lid'] = lid_trim(); return o
