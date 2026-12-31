"""Bumpers, lamps, grille and chrome of the Magpie."""
import common_trim as T_, kit
from common_trim import *
CH = 'chrome'; W = np.linspace; f_ = V(-1, 1, 1)
kit.UVSCALE.update(cloth_top=.045, cloth_in=.060)                               # meters per repeat: coated cloth has a finer grain than the dash
LOOK = {'cloth_top': dict(ntex='grain_n', ns=.55, c=(.020, .019, .018), r=.90), 'cloth_in': dict(ntex='pile_n', ns=.4, c=(.055, .050, .044), r=.95), 'plastic_clear': dict(c=(.62, .60, .50), r=.12, a=.20),
        'enamel_black': dict(c=(.010, .011, .014), r=.18), 'enamel_white': dict(c=(.78, .77, .72), r=.20), 'vinyl': dict(ntex='grain_n', ns=.6, c=(.150, .062, .027), r=.50), 'fabric_seat': dict(ntex='grain_n', ns=.45, c=(.172, .072, .032), r=.48),
        'plastic_dash_top': dict(ntex='grain_n', ns=.8, c=(.017, .016, .016), r=.72), 'wood': dict(tex='wood', c=(.26, .11, .045), r=.28), 'piping': dict(c=(.62, .60, .54), r=.5)}
def dome_lens(M, R, h, mat, amp, pitch, base=.004, n=40, vertical=True, k=9):
    """A round pressed glass with ribs in its back."""
    m = MB(); r = R * np.sin(W(0, 1, k) * math.pi / 2); r[0] = 1e-5; t = np.arange(n) / n * 2 * math.pi; x, z = np.cos(t)[:, None] * r, np.sin(t)[:, None] * r; P = np.stack([x, z, np.broadcast_to(base + h * (1 - (r / R) ** 2), x.shape)], 2); N = np.stack([x * 2 * h / R ** 2, z * 2 * h / R ** 2, np.ones_like(x)], 2)
    N[..., 0 if vertical else 1] += amp * np.sin((x if vertical else z) / pitch * 2 * math.pi); N = unit(N); grid(m, app(M, P.reshape(-1, 3)).reshape(P.shape), cu=True, mat=mat, N=(N.reshape(-1, 3) @ M[:3, :3].T).reshape(N.shape)); face(m.p[0], M[:3, 2]); return m
# ---- bumpers
ZB_ = .4000, .4300                    # middle of the blades, front and rear
def blade(front):
    """A chrome blade with round ends, two overriders with rubber faces, and the irons that hold it."""
    m = MB(); z = ZB_[0 if front else 1]; y = 1 if front else -1; P = bumper_path(front); P = P[P[:, 1] * y > (1.565 if front else 1.545)]; P = full(resample(P, n=26)); P[:, 2] = z; n = len(P); i = np.arange(n); e = np.clip(np.minimum(i, n - 1 - i) / 2.2, 0, 1); k = np.stack([.55 + .45 * np.sin(e * math.pi / 2), .62 + .38 * np.sin(e * math.pi / 2)], 1)
    T, Sd, U = frames(P, V(0, 0, 1)); sg = 1 if (Sd[n // 2] @ V(0, y, 0)) > 0 else -1; q = rpoly([(-.011, .0340, .004), (-.003, .0385, .004), (.0090, .0200, .016), (.0125, .0, .03), (.0090, -.0200, .016), (-.003, -.0385, .004), (-.011, -.0340, .004), (-.004, 0, .03)], .1, arc=4) * [sg, 1]; sweep(m, P, ccw(q), V(0, 0, 1), mat=CH, scale=k, ang=50)
    for x in (-.235, .235):
        p = P[np.argmin(np.abs(P[:, 0] - x))]; b = V(p[0], p[1] + y * .004, z); G = []
        for t in W(0, 1, 13): a = (t - .5) * math.pi; r = math.cos(a) ** .50 * .0175 if 0 < t < 1 else 1e-5; h = math.sin(a) * .066; G.append([b + V(math.cos(u) * r, y * (max(math.sin(u), -.35) * r * 1.6 + .004 - .010 * (h / .066) ** 2), h + .006) for u in np.arange(16) / 16 * 2 * math.pi])
        g = MB(); grid(g, A(G).transpose(1, 0, 2), cu=True, mat=CH, ang=70); face(g.p[0], ('from', b)); m.join(g); rbox(m, b + V(0, y * .0305, .008), (.011, .008, .070), .0035, 2, None, RU); rbox(m, b - V(0, y * .052, 0), (.026, .090, .020), .003, 1, None, 'steel_black')
    return m
# ---- lamps
LM = lambda: on(FACE, (LX, LZ), 0, V(-1, 0, 0))
PK = (LX - .012, .4720)               # parking lamp and turn signal (x, z)
def lamps_front():
    o = {}; M = LM() @ xf(V(0, 0, -.006)); R = .0800; o['glass_head_r'] = dome_lens(M, R - .001, .018, 'lens_clear', .20, .0125, .007, 40)
    m = MB(); rr = np.r_[.012, .022, .036, .052, .066, .074, R - .001]; lathe(m, [(r, -.064 + .069 * (r / R) ** 2) for r in rr], 28, M, 'reflector'); face(m.p[-1], ('to', app(M, V(0, 0, .15)))); lathe(m, [(.0125, -.063), (.0125, -.058), (.006, -.056)], 14, M, 'steel_zinc'); bulb(m, M @ xf(V(0, 0, -.058)), .0065, .030); o['light_head_r'] = m
    m = MB(); lathe(m, [(LR - .0005, -.020), (LR - .0002, .003), (LR + .0040, .0085), (LR + .0025, .0140), (LR - .0030, .0175), (R + .0005, .0145), (R - .0006, .0070), (R - .0006, -.010)], 44, M, CH, ang=60); lathe(m, [(.0035, .0), (.0035, .003), (0, .0036)], 8, M @ xf(V(0, -R - .0050, .0150)), 'steel_zinc')
    N = on(FACE, PK, 0, V(-1, 0, 0)); o['light_indicator_fr'] = dome_lens(N, .0290, .013, 'lens_amber', .25, .007, .008, 28, True, 6); lathe(m, [(.0375, -.004), (.0380, .003), (.0350, .0085), (.0315, .0105), (.0293, .0080), (.0290, .001)], 30, N, CH, ang=60); lathe(m, [(.0290, .002), (.010, .0005), (0, .0005)], 18, N, 'reflector'); bulb(m, N @ xf(V(0, 0, .001)), .006, .011); o['lamp_front_r'] = m; return o
RL = .036, .073, 2.3                    # rear lamp: half width, half height, squareness
def rear_frame():
    """Middle of the right rear lamp: x across, y up, z out."""
    M = on(TAILC, (.536, .606), 0, V(1, 0, 0)); return M if M[2, 1] > 0 else M @ np.diag([-1, -1, 1, 1.])
def slice_(M, v0, v1, mat, ribs=.22):
    """A slice of the oval lens between two heights, bulging outward."""
    m = MB(); a, b, k = RL; a, b = a - .0006, b - .0006; vs = W(v0, v1, max(4, int((v1 - v0) / .0052))); us = W(-1, 1, 11); G = []; NN = []
    for u in us:
        for v in vs: hw = a * max(1 - abs(v / b) ** k, 1e-6) ** (1 / k); x = u * hw; r2 = min((x / a) ** 2 + (v / b) ** 2, 1); G.append((x, v, .008 + .016 * (1 - r2) ** .60)); NN.append(unit(V(x / a * .8, v / b * .6, .50 + .5 * (1 - r2))))
    G = A(G); NN = A(NN); NN[:, 1] += ribs * np.sin(G[:, 1] / .0062 * 2 * math.pi); NN = unit(NN); s_ = (11, len(vs), 3); grid(m, app(M, G).reshape(s_), mat=mat, N=(NN @ M[:3, :3].T).reshape(s_)); face(m.p[0], M[:3, 2]); return m
def lamps_rear():
    """An upright oval in a chrome rim: turn signal on top, brake, tail, a clear end for reversing."""
    o = {}; M = rear_frame(); a, b, k = RL; e = [-b + .001, -.0430, -.0020, .0360, b - .001]
    for (n, mat), p, q in zip((('light_reverse_r', 'lens_clear'), ('light_tail_r', 'lens_red'), ('light_brake_r', 'lens_red'), ('light_indicator_rr', 'lens_amber')), e, e[1:]): o[n] = slice_(M, p + .0005, q - .0005, mat)
    t = np.arange(48) / 48 * 2 * math.pi; ring = lambda g: np.stack([(a + g) * np.sign(np.cos(t)) * np.abs(np.cos(t)) ** (2 / k), (b + g) * np.sign(np.sin(t)) * np.abs(np.sin(t)) ** (2 / k)], 1); m = MB(); G = np.stack([np.column_stack([ring(g), np.full(48, h)]) for g, h in ((.0006, -.018), (.0008, .002), (.0062, .0045), (.0068, .0085), (.0040, .0125), (.0006, .0110), (-.0004, .0060), (-.0004, .000))], 1)
    grid(m, app(M, G.reshape(-1, 3)).reshape(G.shape), cu=True, mat=CH, ang=60); face(m.p[0], ('from', M[:3, 3] - M[:3, 2] * .02)); v, f = fill2(ring(.0008)); g = MB(); g.add(app(M, np.column_stack([v, np.full(len(v), -.002)])), f, v[f], None, 'reflector'); face(g.p[0], M[:3, 2]); m.join(g)
    for z in (-.057, -.022, .017, .052): bulb(m, M @ xf(V(0, z, -.001)), .0060, .012)
    o['lamp_rear_r'] = m; return o
def grille():
    """Mesh in the mouth, chrome round it, one broad bar across the middle with the badge of the make on it."""
    m = MB(); L = ccw(mouth(-.001)); P, N = FACE(L, 0); sweep(m, P, ccw(rpoly([(-.0070, -.010), (-.0070, .0045, .003), (-.0010, .0090, .004), (.0055, .0050, .003), (.0065, -.004)], .1, arc=3)), N, True, mat=CH, ang=55)
    back = lambda x, z, d: FACE(np.stack([np.broadcast_to(x, np.shape(z)) if np.ndim(z) else np.asarray(x), np.broadcast_to(z, np.shape(x)) if np.ndim(x) else np.asarray(z)], 1), -d)
    b = MB(); panel(b, FACE.shifted(-.034), mouth(-.010), cell=.05, e=BUTT, mat='black_void'); m.join(b); wall = MB(); q = mouth(.0015); P0, _ = FACE(q, -.002); P1, _ = FACE(q, -.034); grid(wall, np.stack([P0, P1]), cv=True, mat=PB); face(wall.p[0], ('to', V(0, 1.84, .53))); m.join(wall)
    X = .318 - .002; H_ = .0640; hz = lambda x: H_ * np.maximum(1 - (np.abs(x) / X) ** 2.7, 0) ** (1 / 2.7)
    for x in W(-.300, .300, 41):                                       # upright wires of the mesh
        h = float(hz(x)) - .001; z = .530 + .010 * (x / X) ** 2 + W(-h, h, 3); P, N = back(x, z, .026); sweep(m, P, [(-.0011, -.0011), (.0011, -.0011), (.0011, .0011), (-.0011, .0011)], N, mat='steel_zinc', caps=False)
    for q in W(-.052, .052, 8): w = X * (1 - (abs(q) / H_) ** 2.7) ** (1 / 2.7) - .002; x = W(-w, w, 13); P, N = back(x, .530 + .010 * (x / X) ** 2 + q, .0240); sweep(m, P, [(-.0011, -.0011), (.0011, -.0011), (.0011, .0011), (-.0011, .0011)], N, mat='steel_zinc', caps=False)
    x = W(-X + .003, X - .003, 23); P, N = back(x, .530 + .010 * (x / X) ** 2, .006); s = np.abs(x) / X; sweep(m, P, ccw(rpoly([(-.0105, -.006, .002), (-.0085, .0015, .004), (0, .0070, .010), (.0085, .0015, .004), (.0105, -.006, .002)], .1, arc=3)), N, mat=CH, ang=55, scale=np.stack([1.15 - .55 * s ** 2, np.ones(23)], 1)); return m
def badge(M, s=1.0):
    """Hobday: a round black shield with a chrome rim, an H whose bar is a wing."""
    m = MB(); lathe(m, [(.0275 * s, 0), (.0285 * s, .003 * s), (.0275 * s, .0058 * s), (.0245 * s, .0062 * s), (.0238 * s, .0040 * s)], 32, M, CH, ang=60); lathe(m, [(.0240 * s, .0036 * s), (.012 * s, .0048 * s), (0, .0050 * s)], 28, M, 'enamel_black'); face(m.p[-1], M[:3, 2])
    for sg in (-1, 1): plate(m, A([(sg * .0062, -.0135), (sg * .0108, -.0120), (sg * .0108, .0120), (sg * .0062, .0135)]) * s, .0022 * s, (), M @ xf(V(0, 0, .0036 * s)), .0005 * s, CH, False)
    plate(m, A([(-.0190, .0030), (-.0070, -.0030), (.0070, -.0030), (.0190, .0030), (.0100, .0032), (.0, .0014), (-.0100, .0032)]) * s, .0026 * s, (), M @ xf(V(0, 0, .0036 * s)), .0004 * s, 'enamel_white', False); return m
def bird(M, s=1.0, flip=1):
    """A sitting magpie, long tail, black with a white breast; looks along x."""
    m = MB(); o = A([(-.052, -.020), (-.018, -.0045), (-.004, -.0120), (.008, -.0125), (.017, -.0060), (.0205, .0030), (.0225, .0105), (.0310, .0125), (.0235, .0165), (.0185, .0205), (.0110, .0200), (.0055, .0130), (-.0060, .0070), (-.0180, .0020), (-.0500, -.0150)]) * s * [flip, 1]; o = o if flip > 0 else o[::-1]; plate(m, o, .0030 * s, (), M, .0006 * s, CH, False)
    plate(m, offset2(ccw(o), .0011 * s), .0034 * s, (), M, .0003 * s, 'enamel_black', False); w = A([(-.003, -.0085), (.0075, -.0092), (.0145, -.0045), (.0165, .0020), (.0080, .0030), (.0010, -.0020)]) * s * [flip, 1]; plate(m, w if flip > 0 else w[::-1], .0040 * s, (), M, .0003 * s, 'enamel_white', False)
    for a, b in ((.002, .004), (.007, .010)): tube(m, app(M, A([(a * flip, -.012, .0015), (b * flip, -.0195, .0015)]) * s), .0009 * s, 5, CH)
    return m
def script(ch, at, h, flip=1):
    """"Magpie" in handwriting, one chrome wire lying on a chart. at: where the M starts, h: its height."""
    arc_ = lambda x, a0, a1, n=9, rx=.125, ry=.205, y=.215: [(x + rx * math.cos(a), y + ry * math.sin(a)) for a in W(a0, a1, n)]
    M_ = [(-.12, .12), (-.06, .02), (.02, .16), (.12, .70), (.17, 1.0), (.21, .85), (.27, .34), (.32, .10), (.42, .52), (.55, .98), (.59, .80), (.61, .30), (.67, .02), (.76, .10)]
    a_ = [(.80, .20)] + arc_(.98, 1.0, 5.6) + [(1.10, .38), (1.11, .12), (1.16, .01), (1.25, .12)]
    g_ = arc_(1.44, 1.0, 5.7) + [(1.565, .38), (1.57, .0), (1.54, -.32), (1.43, -.42), (1.34, -.30), (1.46, -.10), (1.66, .10)]
    p_ = [(1.76, .40), (1.77, .0), (1.76, -.40), (1.775, .10), (1.84, .36), (1.95, .42), (2.03, .28), (1.99, .06), (1.88, .0), (1.80, .06)]; i_ = [(2.10, .14), (2.18, .42), (2.18, .12), (2.23, .0), (2.32, .10)]; e_ = [(2.40, .22), (2.52, .28), (2.55, .40), (2.46, .42), (2.38, .26), (2.42, .06), (2.54, .0), (2.70, .12), (2.86, .20)]; m = MB()
    for q in (M_ + a_, g_, p_ + i_ + e_):
        q = A(q); q[:, 0] += q[:, 1] * .24; p = smooth_path(np.column_stack([q * h, q[:, 0] * 0]), .050 * h)[:, :2]; p[:, 0] *= flip; P, N = ch(p + A(at), .0016); s = arclen(P) / arclen(P)[-1]; sweep(m, P, ring2(1, 6), N, mat=CH, scale=np.stack([.0020 * np.minimum(1, .45 + 6 * np.minimum(s, 1 - s)), .0016 + 0 * s], 1))
    P, N = ch(A([[at[0] + flip * (2.18 + .60 * .24) * h, at[1] + .62 * h]]), 0); lathe(m, [(.0026, 0), (.0024, .0022), (0, .0030)], 8, xf(P[0], N[0]), CH); return m
STRIP = ccw(rpoly([(-.0065, -.001), (-.0056, .0036, .002), (0, .0060, .004), (.0056, .0036, .002), (.0065, -.001)], .1, arc=2))
def bead(ch, ab, k=None): m = MB(); P, N = ch(ab, 0); n = len(ab); i = np.arange(n); e = np.minimum(i, n - 1 - i); sweep(m, P, STRIP, N, mat=CH, scale=np.where(e == 0, .50, np.where(e == 1, .85, 1.)) if k is None else k, ang=55); return m
ZS_ = lambda y: SILL + .030 + 0 * np.asarray(y, float)
def side_trim():
    """-> bright strip along the sill on fender, door and behind it; three gills behind the front wheel"""
    a = bead(SIDE, np.stack([W(YD + .008, .800, 9), ZS_(W(0, 1, 9))], 1)); b = bead(SIDE, np.stack([W(YE + .008, YD - .008, 22), ZS_(W(0, 1, 22))], 1)); c = bead(SIDE, np.stack([W(-.738, YE - .008, 6), ZS_(W(0, 1, 6))], 1))
    for i in range(3):
        y = .742 - i * .052; z0, z1 = .485 + .012 * i, .590 - .004 * i; ln = .020; q = np.stack([W(0, 1, 7) * ln + y - ln / 2 - .010, W(z0, z1, 7)], 1); g = rpoly([(y - ln / 2 - .021, z0, .009), (y - ln / 2 + .001, z0, .009), (y + ln / 2 + .001, z1, .009), (y + ln / 2 - .021, z1, .009)], .02, arc=4); v = MB(); panel(v, SIDE.shifted(.0008), ccw(g), cell=.02, e=BUTT, mat='black_void'); a.join(v)
        r = MB(); on_chart(r, SIDE, ccw(g), rpoly([(-.0028, -.002), (-.0028, .0030, .0015), (.0028, .0030, .0015), (.0028, -.002)], .1, arc=2), 0, True, mat=CH, ang=55); a.join(r); P, N = SIDE(q + [-.0020, 0], .0005); sweep(r := MB(), P, [(-.0035, 0), (.0045, .0060), (.0060, .0052), (.0010, 0)], N, mat='paint_body', caps=False); a.join(r)
    return a, b, c
HANDLE = (-.425, .6750)
def handle():
    """Chrome pull with a push button. -> base, grip"""
    m = MB(); M = on(SIDE, HANDLE, 0, V(0, 1, 0))
    for x in (0, .108): rbox(m, (x, 0, .003), (.028 if x == 0 else .021, .021, .009), .004, 2, M, CH)
    lathe(m, [(.0088, .006), (.0088, .019), (.0076, .0215), (0, .0220)], 16, M, CH); lathe(m, [(.0095, .007), (.0102, .010), (.0092, .013)], 16, M, CH); f = MB(); p = smooth_path([V(.012, 0, .014), V(.034, 0, .0265), V(.068, 0, .0285), V(.098, 0, .0205), V(.110, 0, .006)], n=11)
    sweep(f, app(M, p), rpoly([(-.0098, -.0030, .002), (.0098, -.0030, .002), (.0082, .0038, .003), (-.0082, .0038, .003)], .1, arc=2), M[:3, 2], mat=CH, ang=60, scale=np.stack([np.interp(W(0, 1, 11), [0, .3, .8, 1], [.95, 1, .85, .7]), np.ones(11)], 1)); return m, f
def mirror():
    """A round bullet mirror on a short stalk, on the rolled top of the door. -> body, glass, foot"""
    y = .405; M = on(SIDE, (y, float(ZR(y)) + RC * math.radians(56)), 0, V(0, 1, 0)); foot = M[:3, 3]; m = MB(); lathe(m, [(.0185, -.002), (.0190, .003), (.0135, .008), (.0080, .0110), (0, .0115)], 20, M, CH); c = foot + V(.070, -.004, .083); tube(m, smooth_path([foot + M[:3, 2] * .005, foot + V(.022, .002, .024), foot + V(.048, .004, .052), c + V(-.004, .010, -.016)], n=9), .0056, 9, CH)
    D = xf(c, unit(V(-.20, -1, .05))); R_ = .0520; lathe(m, [(0, -.0560), (.012, -.0530), (.026, -.0430), (.038, -.0280), (.0475, -.0100), (R_ + .0005, .0010), (R_, .0040), (R_ - .003, .0052), (R_ - .004, .0030)], 32, D, CH, ang=60); g = MB(); t = np.arange(32) / 32 * 2 * math.pi; cap(g, app(D, np.stack([np.cos(t) * (R_ - .0032), np.sin(t) * (R_ - .0032), 0 * t + .0032], 1)), D[:3, 2], 'mirror', .0012); return m, g, foot
def cowl():
    """Air intake in the scuttle: a black slot with bright slats, two washer jets."""
    m = MB(); y0, y1, X = .645, .705, .165; tob = lambda x, y: np.stack([x, nose_b(y)], 1); L = rpoly([(-X, float(nose_b(y1)), .016), (X, float(nose_b(y1)), .016), (X, float(nose_b(y0)), .016), (-X, float(nose_b(y0)), .016)], .03, arc=4); L = ccw(L); b = MB(); panel(b, NOSE.shifted(.0010), L, cell=.05, e=BUTT, mat='black_void'); m.join(b); on_chart(m, NOSE, L, rpoly([(-.0040, -.002), (-.0040, .0042, .002), (.0040, .0042, .002), (.0040, -.002)], .1, arc=2), 0, True, mat=CH, ang=55)
    for y in (.6565, .6685, .6805, .6925): x = W(-X + .004, X - .004, 13); P, N = NOSE(tob(x, y + 0 * x), .0008); sweep(m, P, rpoly([(-.0036, 0), (-.0030, .0034, .001), (.0036, .0022, .001), (.0036, 0)], .1), N, mat=CH, caps=False)
    for x in (-.245, .245): J = on(NOSE, (x, float(nose_b(.668))), 0, V(1, 0, 0)); lathe(m, [(.0070, -.001), (.0070, .003), (.0045, .008), (0, .009)], 12, J, CH)
    return m
def _wch(ab, off=0): ab = A(ab, float); return NOSE(np.stack([ab[:, 0], nose_b(ab[:, 1])], 1), off) if len(ab) == 1 else SCREEN(ab, off)          # pivots stand on the scuttle (x, y), blades lie on the glass (x, z)
WIPERS = dict(l=((-.335, .6480), ((-.500, .8760), (-.130, .8770))), r=((.130, .6620), ((-.055, .8790), (.315, .8780))))
def wipers(): return [bright(wiper(*WIPERS[k], ch=_wch)) for k in 'lr']
def bright(o):
    for q in o[0].p: q['mat'] = 'chrome_dull' if q['mat'] == 'steel_black' else q['mat']
    return o
LOOK['chrome_dull'] = dict(c=(.62, .62, .62), m=1, r=.32)
PLATES = .312, .5400                   # height of the number plates
def plates():
    """-> front plate, frame, matrix, rear plate, frame, matrix, lamp"""
    out = []; o = rpoly([(-.260, -.055, .008), (.260, -.055, .008), (.260, .055, .008), (-.260, .055, .008)], .3, arc=3); big = rpoly([(-.266, -.061, .012), (.266, -.061, .012), (.266, .061, .012), (-.266, .061, .012)], .3, arc=3); inn = rpoly([(-.2595, -.0545, .008), (.2595, -.0545, .008), (.2595, .0545, .008), (-.2595, .0545, .008)], .3, arc=3); nr = TAIL(A([[0, PLATES[1]]]))[1][0]
    for fr, M in ((1, xf(V(0, float(FRONT(0, .34)) + .038, PLATES[0]), V(0, 1, .02), V(-1, 0, 0))), (0, xf(V(0, float(REAR(0, PLATES[1])) - .013, PLATES[1]), nr, V(1, 0, 0)))):
        m = MB(); plate(m, o, .0016, (), M, .0004, 'plate', True)
        for q in m.p[:1]: q['UV'] = q['UV'] / V(.52, .11) + .5
        for x in (-.19, .19): lathe(m, [(.0055, .0016), (.0055, .0032), (.004, .0040), (0, .0040)], 10, M @ xf(V(x, 0, 0)), 'steel_zinc')
        f = MB(); plate(f, big, .006, [inn], M @ xf(V(0, 0, -.0035)), .001, CH, False)
        for x in (-.15, .15): rbox(f, (x, .020 if fr else 0, -.030 if fr else -.010), (.030, .040, .060 if fr else .022), .003, 1, M, 'steel_black')
        out += [m, f, M]
    m = MB(); z = PLATES[1] + .078; M = xf(V(0, float(REAR(0, z)), z), nr, V(1, 0, 0)); sweep(m, app(M, np.stack([W(-.062, .062, 9), 0 * W(0, 1, 9), .012 + 0 * W(0, 1, 9)], 1)), rpoly([(-.015, -.016), (-.015, .010, .008), (.011, .024, .010), (.015, .006, .006), (.015, -.016)], .1, arc=3), M[:3, 2], mat=CH, ang=60, scale=np.interp(W(0, 1, 9), [0, .12, .88, 1], [.72, 1, 1, .72])); rbox(m, (0, -.0145, .018), (.080, .004, .014), .001, 1, M, 'lens_clear'); out.append(m); return out
def aerial():
    m = MB(); M = on(NOSE, (-.600, float(nose_b(.780))), 0, V(1, 0, 0)); p, n = M[:3, 3], M[:3, 2]; d = unit(V(-.05, -.22, .95)); lathe(m, [(.0135, -.002), (.0140, .003), (.0100, .009), (.007, .020), (.0045, .024), (0, .025)], 14, xf(p, unit(n * .4 + d * .6)), CH); tube(m, [p + d * .018, p + d * .30, p + d * .64], [.0021, .0017, .0011], 6, 'steel_bare'); lathe(m, [(0, 0), (.0026, .001), (.0026, .005), (0, .006)], 8, xf(p + d * .637, d), 'steel_bare'); return m
def hood_trim():
    """Bright spear along the middle of the hood."""
    y = W(1.722, .790, 20); return bead(HOOD, np.stack([0 * y, y], 1), np.stack([lerp(1.7, .55, W(0, 1, 20)) * np.r_[.4, np.ones(19)], lerp(1.5, .8, W(0, 1, 20))], 1))
def lid_trim():
    """Handle with the lock at the rear edge of the trunk lid."""
    m = MB(); M = on(LIDC, (0, -1.645), 0, V(1, 0, 0)); plate(m, rpoly([(-.050, -.011, .008), (.050, -.011, .008), (.050, .011, .008), (-.050, .011, .008)], .1), .004, (), M, .0015, CH, False); rbox(m, (0, 0, .011), (.074, .012, .011), .005, 2, M, CH); lathe(m, [(.0085, .012), (.0085, .0175), (.007, .019), (0, .019)], 16, M, CH); rbox(m, (0, 0, .0193), (.0014, .009, .0008), .0003, 1, M, 'black_void'); return m
def filler():
    """Bright lid of the filler neck, with a finger grip."""
    m = MB(); M = on(SIDE, FUEL, 0, V(0, 1, 0)); lathe(m, [(.0365, .000), (.0372, .0040), (.0355, .0095), (.0300, .0130), (.0180, .0150), (0, .0155)], 32, M, CH, ang=60); rbox(m, (0, .0335, .0070), (.020, .010, .010), .003, 2, M, CH); return m
def badges(s, h):
    M = on(FACE, (0, .530), .0010, V(-1, 0, 0)); s.add('badge_front', badge(M, .98), None, None, M); m = script(TAIL, (.205, .6600), .043); m.join(MB()); s.add('badge_rear', m)
    M = on(SIDE, (.700, .6320), .0004, V(0, 1, 0)); s.add('badge_side_r', bird(M, .92)); s.add('badge_side_l', bird(M, .92).mirrored())
