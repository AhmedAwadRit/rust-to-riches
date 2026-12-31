"""What is bolted to the outside of the Nonna: thin chrome bumpers, round lamps, script badge, chrome strips, glass and rubber."""
from common_trim import *
from nonna_shape import *
from nonna_shape import _shift
from nonna_skin import W, WN, XB, ZR
from kit import *
LOOK = {'plastic_ivory': dict(c=(.78, .68, .46), r=.42), 'band_white': dict(c=(.70, .68, .62), r=.75), 'vinyl': dict(ntex='grain_n', ns=.7, c=(.205, .092, .040), r=.50), 'plastic_trim': dict(ntex='grain_n', ns=.6, c=(.56, .47, .33), r=.58), 'headliner': dict(ntex='pile_n', ns=.35, c=(.60, .55, .44), r=.9), 'fabric_seat': dict(tex='fabric_seat', c=(.30, .20, .11), r=.85), 'plastic_dash_top': dict(ntex='grain_n', ns=.9, c=(.060, .030, .016), r=.72), 'face_gauges': dict(tex='face_gauges', c=(.70, .64, .50), r=.5), 'face_radio': dict(tex='face_radio', c=(.55, .50, .38), r=.4), 'enamel_cream': dict(c=(.78, .70, .52), r=.28), 'paint_wheel': dict(c=(.74, .70, .60), r=.32), 'steel_wheel': dict(c=(.62, .60, .53), m=.15, r=.38)}
CH = 'chrome'
MXX = V(-1, 1, 1)
def ring_path(front, z, off, w0):
    """Along a bumper: from the side round the corner to the other side, at height z, off the body by off."""
    y = YA if front else float(YB(z)); d = 1 if front else -1; c = y + d * (Q + float(S(y, z)) - .17); w = np.r_[np.linspace(w0, y, 6)[:-1], y + (c - y) * np.r_[np.linspace(0, .52, 13), np.linspace(.58, 1, 8)]]
    P, N = Chart(body, SIDE.rays)(np.stack([w, np.full(len(w), z)], 1)); n = unit(N * [1, 1, 0]); s = arclen(P) / arclen(P)[-1]; P = P + n * (.012 + (off - .012) * sstep(s / .22))[:, None]; P[:, 2] = z; P[-1, 0] = 0
    H_ = resample(P, n=34); H_[-1, 0] = 0; return np.vstack([H_, H_[::-1][1:] * MXX])
def bumpers(front):
    """A thin blade with a crown, and two horns."""
    m = MB(); z = .392 if front else .372; P = ring_path(front, z, .040, (YF + ARCH_R + .085) if front else (YR - ARCH_R - .075)); P[:, 2] += .010 * np.maximum(1 - np.abs(P[:, 0]) / .5, 0) ** .5 * 0
    c = V(0, .2 if front else -.2, z); T, Sd, U = frames(P, V(0, 0, 1)); sg = 1 if Sd[len(P) // 2] @ (P[len(P) // 2] - c) > 0 else -1; n = len(P); e = np.clip(np.minimum(np.arange(n), n - 1 - np.arange(n)) / 3.2, 0, 1); k = np.stack([np.ones(n), .42 + .58 * np.sin(e * math.pi / 2)], 1)
    q = rpoly([(-.010, .0300, .003), (.0010, .0320, .006), (.0100, .0150, .020), (.0100, -.0150, .020), (.0010, -.0320, .006), (-.010, -.0300, .003)], .1, arc=3); q = q * [sg, 1]; sweep(m, P, ccw(q), V(0, 0, 1), mat=CH, scale=k, ang=50)
    y = 1 if front else -1
    for x in (-.270, .270):                                                                    # horns
        i = np.argmin(np.abs(P[:, 0] - x)); p = P[i]; b = V(p[0], p[1] + y * .006, z)
        G = [];
        for t in W(0, 1, 8): a = (t - .5) * math.pi; r = math.cos(a) ** .55 * .0165 if 0 < t < 1 else 1e-5; h = math.sin(a) * .060; G.append([b + V(math.cos(u) * r, y * (max(math.sin(u), -.3) * r * 1.45 + .004 - .012 * (h / .06) ** 2), h + .004) for u in np.arange(10) / 10 * 2 * math.pi])
        g = MB(); grid(g, A(G).transpose(1, 0, 2), cu=True, mat=CH, ang=70); face(g.p[0], ('from', b)); m.join(g)
        rbox(m, b - V(0, y * .040, 0), (.024, .070, .018), .003, 1, None, 'steel_black')
    return m
def dome_lens(M, R, h, mat, amp, pitch, base=.004, n=40, vertical=True, k=9):
    """A round pressed glass with ribs in its back."""
    m = MB(); r = R * np.sin(W(0, 1, k) * math.pi / 2); r[0] = 1e-5; t = np.arange(n) / n * 2 * math.pi; x, z = np.cos(t)[:, None] * r, np.sin(t)[:, None] * r; H_ = base + h * (1 - (r / R) ** 2); P = np.stack([x, z, np.broadcast_to(H_, x.shape)], 2); N = unit(np.stack([x * 2 * h / R ** 2, z * 2 * h / R ** 2, np.ones_like(x)], 2))
    N[..., 0 if vertical else 1] += amp * np.sin((x if vertical else z) / pitch * 2 * math.pi); N = unit(N); grid(m, app(M, P.reshape(-1, 3)).reshape(P.shape), cu=True, mat=mat, N=(N.reshape(-1, 3) @ M[:3, :3].T).reshape(N.shape)); face(m.p[0], M[:3, 2]); return m
LX = xf(V(LAMP_AT[0], POD_Y + .001, LAMP_AT[1]), V(0, 1, 0), V(-1, 0, 0))
IND = (.292, .505)                    # front indicator (x, z)
def lamps_front():
    o = {}; R = LAMP_R; o['glass_head_r'] = dome_lens(LX, R - .0010, .017, 'lens_clear', .20, .0125, .006, 34)
    m = MB(); rr = np.r_[.012, .022, .036, .052, .066, .076, R - .001]; lathe(m, [(r, -.062 + .066 * (r / R) ** 2) for r in rr], 24, LX, 'reflector'); face(m.p[-1], ('to', app(LX, V(0, 0, .15)))); lathe(m, [(.0125, -.061), (.0125, -.056), (.006, -.054)], 14, LX, 'steel_zinc'); bulb(m, LX @ xf(V(0, 0, -.056)), .0065, .030); o['light_head_r'] = m
    m = MB(); lathe(m, [(R + .0150, -.006), (R + .0172, .004), (R + .0125, .0145), (R + .0055, .0165), (R + .0004, .0125), (R - .0005, -.010)], 36, LX, CH, ang=60); lathe(m, [(.0035, .0), (.0035, .003), (0, .0036)], 8, LX @ xf(V(0, -R - .0125, .0135)), 'steel_zinc')
    M = on(FACE, IND, 0, V(-1, 0, 0)); o['light_indicator_fr'] = dome_lens(M, .0240, .012, 'lens_amber', .25, .007, .007, 24, True, 6); lathe(m, [(.0330, -.004), (.0335, .003), (.0300, .0085), (.0262, .0095), (.0243, .0070), (.0240, .001)], 26, M, CH, ang=60); lathe(m, [(.0240, .002), (.010, .0005), (0, .0005)], 16, M, 'reflector'); bulb(m, M @ xf(V(0, 0, .001)), .006, .010); o['lamp_front_r'] = m; return o
def capsule(M, R, L, v0, v1, mat, ribs):
    """A slice of the long tail lens between the heights v0 and v1."""
    m = MB(); vs = W(v0, v1, max(4, int((v1 - v0) / .0055))); us = W(-1, 1, 11); G = []; NN = []
    for u in us:
        for v in vs:
            d = max(abs(v) - L, 0); hw = math.sqrt(max(R * R - d * d, 1e-9)); x = u * hw; r2 = (x * x + d * d) / R ** 2; G.append((x, v, .009 + .013 * (1 - r2) ** .62)); NN.append(unit(V(x / R * .9, math.copysign(d, v) / R * .9, .55 + .45 * (1 - r2))))
    G = A(G); NN = A(NN); NN[:, 1] += ribs * np.sin(G[:, 1] / .0062 * 2 * math.pi); NN = unit(NN); s_ = (11, len(vs), 3); grid(m, app(M, G).reshape(s_), mat=mat, N=(NN @ M[:3, :3].T).reshape(s_)); face(m.p[0], M[:3, 2]); return m
TAIL_M = lambda: on(SIDE, (float(w_tail(.560, .600)[0, 0]), .600), 0, V(0, 0, 1)) @ np.array([[0, 1, 0, 0], [-1, 0, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1.]])
def lamps_rear():
    """A long chrome capsule on the corner: amber, red, red, and a small clear end below."""
    o = {}; M = TAIL_M(); R, L = .0275, .058; b = [-L - R + .0004, -.0480, .0010, .0400, L + R - .0004]
    if (M[:3, 1])[2] < 0: M = M @ np.diag([-1, -1, 1, 1.])
    for (n, mat), a, c in zip((('light_reverse_r', 'lens_clear'), ('light_brake_r', 'lens_red'), ('light_tail_r', 'lens_red'), ('light_indicator_rr', 'lens_amber')), b, b[1:]): o[n] = capsule(M, R, L, a + .0005, c - .0005, mat, .22)
    m = MB(); t = np.arange(40) / 40 * 2 * math.pi; ring = lambda r: np.stack([np.cos(t) * r, np.sin(t) * r + np.sign(np.sin(t)) * L * (np.abs(np.sin(t)) > 1e-9)], 1); G = np.stack([np.column_stack([ring(r), np.full(40, h)]) for r, h in ((R + .0085, -.007), (R + .0090, .003), (R + .0065, .0105), (R + .0025, .0125), (R - .0002, .0100), (R - .0004, .002))], 1)
    grid(m, app(M, G.reshape(-1, 3)).reshape(G.shape), cu=True, mat=CH, ang=60); face(m.p[0], ('from', M[:3, 3] - M[:3, 2] * .02)); v, f = fill2(ring(R + .0002)); g = MB(); g.add(app(M, np.column_stack([v, np.full(len(v), .0015)])), f, v[f], None, 'reflector'); face(g.p[0], M[:3, 2]); m.join(g)
    for z in (-.066, -.024, .020, .062): bulb(m, M @ xf(V(0, z, .002)), .0060, .011)
    o['lamp_rear_r'] = m; return o
GR = (.196, .505, .0310)               # the air slot in the nose: half width, middle, half height
def grille():
    m = MB(); X, z, h = GR; out = lambda d: rpoly([(-X - d, z - h - d, h + d - .001), (X + d, z - h - d, h + d - .001), (X + d, z + h + d, h + d - .001), (-X - d, z + h + d, h + d - .001)], .03, arc=8)
    ab = ccw(out(0)); P, N = FACE(ab, 0); sweep(m, P, ccw(rpoly([(-.0065, -.002), (-.0065, .004, .002), (-.001, .0085, .003), (.0060, .004, .002), (.0065, -.002)], .1, arc=2)), N, True, mat=CH, ang=55); b = MB(); panel(b, FACE.shifted(.0012), out(-.002), cell=.06, e=BUTT, mat='black_void'); m.join(b); x = W(-X, X, 17)
    for q in (-.0145, 0, .0145): P, N = FACE(np.stack([x * (X - h + math.sqrt(h * h - q * q) - .001) / X, x * 0 + z + q], 1), .0015); sweep(m, P, ccw(rpoly([(-.0042, 0), (-.0036, .0040, .0015), (.0036, .0040, .0015), (.0042, 0)], .1, arc=2)), N, mat=CH, caps=False, ang=50)
    return m
def badge(M, s=1.0):
    """The shield of the make: a hexagon with an F in it."""
    m = MB(); h = lambda r: rpoly([(r * math.sin(a) * .92, r * math.cos(a), r * .12) for a in np.arange(6) * math.pi / 3], 1, arc=3)
    plate(m, h(.034 * s), .005 * s, [h(.0285 * s)], M, .0012 * s, CH, False); plate(m, h(.0290 * s), .003 * s, (), M @ xf(V(0, 0, .0002)), .0002, 'enamel_orange', False)
    f = A([(-.0095, -.0165), (-.0040, -.0165), (-.0040, -.0025), (.0070, -.0025), (.0060, .0030), (-.0040, .0030), (-.0040, .0110), (.0115, .0110), (.0105, .0165), (-.0095, .0165)]) * s; f[:, 0] += f[:, 1] * .12; plate(m, f, .0018 * s, (), M @ xf(V(0, 0, .003 * s)), .0004 * s, CH, False); return m
def script(ch, at, h, flip=1):
    """"Nonna" in handwriting, one chrome wire, lying on a chart. at: where the N starts, h: its height."""
    n_ = lambda x: [(x, .40), (x + .035, .20), (x + .045, .01), (x + .06, .22), (x + .14, .43), (x + .205, .36), (x + .215, .12), (x + .245, .01), (x + .30, .08)]
    big = [(-.10, .10), (-.05, .00), (.02, .10), (.10, .62), (.15, .98), (.20, .92), (.30, .45), (.40, .03), (.45, .10), (.53, .62), (.60, 1.00), (.70, 1.08)]
    o = [(.80 + .115 * math.cos(a) * -1, .215 + .205 * math.sin(a)) for a in W(-.5, 5.6, 13)]; o = [(.60, .20)] + o + [(.98, .40)]; a_ = [(1.90 - .115 * math.cos(a), .215 + .205 * math.sin(a)) for a in W(-1.2, 4.6, 11)]
    small = o + n_(1.05) + n_(1.40)[1:] + [(1.74, .22)] + a_[2:] + [(2.03, .42), (2.02, .15), (2.06, .01), (2.16, .10), (2.22, .22)]; m = MB()
    for q in (big, small[1:]): q = A(q); q[:, 0] += q[:, 1] * .22; p = smooth_path(np.column_stack([q * h, q[:, 0] * 0]), .055 * h)[:, :2]; p[:, 0] *= flip; P, N = ch(p + A(at), .0016); s = arclen(P) / arclen(P)[-1]; sweep(m, P, ring2(1, 6), N, mat=CH, scale=np.stack([.0021 * np.minimum(1, .45 + 6 * np.minimum(s, 1 - s)), .0016 + 0 * s], 1))
    return m
STRIP = ccw(rpoly([(-.0060, -.001), (-.0052, .0035, .002), (0, .0056, .004), (.0052, .0035, .002), (.0060, -.001)], .1, arc=2))
ZT = lambda w: zs(w) - .052 - .012 * sstep((np.abs(w) - .8) / .5)       # height of the strip along the side
def side_strips():
    """fender, door, rear side"""
    o = []
    for a, b in ((YD + .008, 1.262), (YE + .008, YD - .008), (-1.360, YE - .008)): m = MB(); w = W(a, b, max(6, int(abs(b - a) / .045))); s = np.minimum(np.arange(len(w)), len(w) - 1 - np.arange(len(w))); P, N = SIDE(np.stack([w, ZT(w)], 1), 0); sweep(m, P, STRIP, N, mat=CH, scale=np.where(s == 0, .55, 1.), ang=55); o.append(m)
    return o
def hood_trim():
    """The long chrome spear on the trunk lid, and its pull."""
    m = MB(); y = W(1.330, .790, 16); P, N = HOOD(np.stack([0 * y, y], 1), 0); sweep(m, P, STRIP, N, mat=CH, scale=np.stack([lerp(1.7, .45, W(0, 1, 16)), lerp(1.5, .8, W(0, 1, 16))], 1), ang=55); M = on(HOOD, (0, 1.345), 0, V(1, 0, 0)); g = MB(); rbox(g, (0, 0, .006), (.046, .026, .014), .006, 2, M, CH); m.join(g); return m
HANDLE = (-.350, .728)
def handle():
    """Chrome pull with a push button. -> base, grip"""
    m = MB(); M = on(SIDE, HANDLE, 0, V(0, 1, 0)); 
    for x in (0, .104): rbox(m, (x, 0, .003), (.026 if x == 0 else .020, .020, .008), .0035, 2, M, CH)
    lathe(m, [(.0088, .006), (.0088, .018), (.0076, .0205), (0, .0210)], 16, M @ xf(V(-.0, 0, 0)), CH); lathe(m, [(.0095, .007), (.0100, .010), (.0092, .012)], 16, M, CH)
    f = MB(); p = smooth_path([V(.012, 0, .013), V(.034, 0, .0250), V(.066, 0, .0265), V(.095, 0, .0190), V(.106, 0, .006)], n=11); sweep(f, app(M, p), rpoly([(-.0095, -.0030, .002), (.0095, -.0030, .002), (.0080, .0036, .003), (-.0080, .0036, .003)], .1, arc=2), M[:3, 2], mat=CH, ang=60, scale=np.stack([np.interp(W(0, 1, 11), [0, .3, .8, 1], [.95, 1, .85, .7]), np.ones(11)], 1)); return m, f
def mirror():
    """A small round mirror on a stalk, at the front of the door. -> body, glass, foot"""
    m = MB(); M = on(SIDE, (.392, .862), 0, V(0, 1, 0)); foot = M[:3, 3]; lathe(m, [(.015, -.002), (.0155, .003), (.011, .008), (.006, .0105), (0, .011)], 18, M, CH); c = foot + V(.090, .020, .085); tube(m, smooth_path([foot + M[:3, 2] * .006, foot + V(.034, .004, .022), foot + V(.068, .014, .056), c - V(0, -.006, .012)], n=9), .0042, 8, CH)
    D = xf(c, unit(V(-.16, -1, .03))); R = .0470; lathe(m, [(0, -.0260), (.018, -.0240), (.034, -.0165), (.0445, -.0050), (R + .0005, .0010), (R, .0040), (R - .003, .0050), (R - .004, .0030)], 28, D, CH, ang=60); g = MB(); t = np.arange(28) / 28 * 2 * math.pi; cap(g, app(D, np.stack([np.cos(t) * (R - .0032), np.sin(t) * (R - .0032), 0 * t + .0032], 1)), D[:3, 2], 'mirror', .0012); return m, g, foot
def vent_bar():
    """The upright between vent window and door glass, and the little catch."""
    m = MB(); z = W(.899, 1.212, 7); y = .205 - (z - .9) * .10; on_chart(m, SIDE, np.stack([y, z], 1), rpoly([(-.0065, -.014), (-.0065, -.002, .002), (.0065, -.002, .002), (.0065, -.014)], .1, arc=2), 0, mat=CH, ang=55); return m
def seals():
    """name -> glass, and name -> rubber"""
    g = {}; s = {}; bead = [(-.0022, .0060), (-.0018, .0088), (.0018, .0088), (.0022, .0060)]
    g['glass_windshield'] = pane(SCREEN, screen_loop(.008), W(-.54, .54, 19), W(.91, 1.24, 9), .0050, -.0035); P, N = SCREEN(screen_loop(.006), .001); m = MB(); sweep(m, P, SEALP(.0125, .0072), N, True, mat=RU); sweep(m, P, ccw(A(bead)), N, True, mat=CH, ang=50); s['seal_windshield'] = m
    r = ccw(rear_window(.028)); g['glass_rear'] = pane(BACK, offset2(r, -.005), W(-.39, .39, 13), W(.94, 1.21, 7), .004, -.004); m = MB(); P, N = BACK(r, .0005); sweep(m, P, SEALP(.0112, .0066), N, True, mat=RU); sweep(m, P, ccw(A(bead)), N, True, mat=CH, ang=50); s['seal_rear_glass'] = m
    q = ccw(quarter_window()); g['glass_quarter_r'] = pane(SIDE, offset2(q, -.005), W(-.80, -.50, 8), W(.93, 1.2, 6), .004, -.004); m = MB(); on_chart(m, SIDE, q, SEALP(.0098, .0055), .0005, True); s['seal_quarter_r'] = m
    dw = ccw(door_window()); g['glass_door_r'] = pane(SIDE, offset2(dw, -.006), W(-.38, .50, 15), W(.915, 1.21, 6), .004, -.012); m = MB(); on_chart(m, SIDE, offset2(dw, .002), rpoly([(-.006, -.018), (-.006, .0015, .002), (.003, .001, .002), (.006, -.007, .001), (.006, -.018)], .1, arc=2), 0, True); s['seal_door_glass_r'] = m
    y = W(dw[:, 0].max() - .022, dw[:, 0].min() + .004, 14); m = MB(); on_chart(m, SIDE, np.stack([y, 0 * y + .899], 1), rpoly([(-.009, -.002), (-.009, .004, .002), (.0035, .0065, .003), (.009, -.004, .001), (.007, -.012)], .1, arc=2), mat=CH, ang=55); z_ = 0 * y + .899          # with a rubber lip inside: it closes the slot between glass and door
    zi = DR.z(.8985) + .0018; at = lambda d, h: np.stack([smooth_side(y, h) - d, y, h], 1); sheet(m, rows(at(.0262, 0 * y + zi), at(.0255, z_), at(.0215, z_ + .005), at(.0172, z_ + .004), at(.0170, z_ - .008)), V(-1, 0, .5), 0, 'rubber', 50); s['seal_waist_r'] = m; return g, s
def gutter():
    """Drip rail over the doors and on round the brow over the rear window."""
    from nonna_skin import skins
    r = rail(.028); r = r[r[:, 1] > .880]; e3, _ = BACK(A([[XB, ZR]])); wt = SIDE.inv(e3, A([[-1.16, ZR]]))[0, 0]; k = W(0, 1, 9)[1:]; r = np.vstack([r, np.stack([lerp(r[-1, 0], wt, k), lerp(r[-1, 1], ZR, k)], 1)]); P, N = SIDE(r); x = W(XB, 0, 12)[1:]; P2, N2 = BACK(np.stack([x, 0 * x + ZR], 1)); P = np.vstack([P, P2]); N = np.vstack([N, N2])
    f = MXX; P = np.vstack([P, (P * f)[::-1][1:]]); N = np.vstack([N, (N * f)[::-1][1:]]); m = MB(); q = A([(.0070, -.003), (.0070, .0060), (.0050, .0078), (.0030, .0036), (-.0045, .003), (-.0070, -.003)]); d = np.cross(np.gradient(P, axis=0)[5], N[5]) @ V(0, 0, 1); q = q * [1 if d > 0 else 1, 1]; sweep(m, P, ccw(q), N, mat='paint_body')
    return m
def plates():
    """-> front plate, frame, matrix, rear plate, frame, matrix, lamp"""
    out = []; o = rpoly([(-.260, -.055, .008), (.260, -.055, .008), (.260, .055, .008), (-.260, .055, .008)], .3, arc=3); big = rpoly([(-.266, -.061, .012), (.266, -.061, .012), (.266, .061, .012), (-.266, .061, .012)], .3, arc=3); inn = rpoly([(-.2595, -.0545, .008), (.2595, -.0545, .008), (.2595, .0545, .008), (-.2595, .0545, .008)], .3, arc=3)
    nr = HATCH(A([[0, .522]]))[1][0]
    for M in (xf(V(0, float(FRONT(0, .3)) + .030, .300), V(0, 1, .02), V(-1, 0, 0)), xf(V(0, float(REAR(0, .522)) - .012, .522), nr, V(1, 0, 0))):
        m = MB(); plate(m, o, .0016, (), M, .0004, 'plate', True)
        for q in m.p[:1]: q['UV'] = q['UV'] / V(.52, .11) + .5
        for x in (-.19, .19): lathe(m, [(.0055, .0016), (.0055, .0032), (.004, .0040), (0, .0040)], 10, M @ xf(V(x, 0, 0)), 'steel_zinc')
        f = MB(); plate(f, big, .006, [inn], M @ xf(V(0, 0, -.0035)), .001, CH, False)
        for x in (-.15, .15): rbox(f, (x, 0, -.016), (.030, .040, .026), .003, 1, M, 'steel_black')
        out += [m, f, M]
    m = MB(); M = xf(V(0, float(REAR(0, .603)), .603), nr, V(1, 0, 0)); sweep(m, app(M, np.stack([W(-.062, .062, 9), 0 * W(0, 1, 9), .012 + 0 * W(0, 1, 9)], 1)), rpoly([(-.017, -.016), (-.017, .010, .008), (.012, .024, .010), (.017, .006, .006), (.017, -.016)], .1, arc=3), M[:3, 2], mat=CH, ang=60, scale=np.interp(W(0, 1, 9), [0, .12, .88, 1], [.72, 1, 1, .72])); rbox(m, (0, -.0165, .018), (.080, .004, .014), .001, 1, M, 'lens_clear'); out.append(m); return out
def lid_handle():
    """Turning handle with a lock at the foot of the engine lid."""
    m = MB(); M = on(HATCH, (0, .4335), 0, V(1, 0, 0)); lathe(m, [(.0170, -.002), (.0175, .004), (.0140, .0075), (.0090, .0085), (.0090, .016)], 20, M, CH); rbox(m, (0, 0, .0190), (.078, .0135, .0095), .0040, 2, M, CH); rbox(m, (0, 0, .0240), (.0014, .007, .0012), .0003, 1, M, 'black_void'); return m
def aerial():
    m = MB(); P, N = HOOD(A([[-.545, .640]])); p, n = P[0], N[0]; d = unit(V(-.05, -.30, .95)); lathe(m, [(.013, -.002), (.0135, .003), (.0095, .009), (.007, .020), (.0045, .024), (0, .025)], 14, xf(p, unit(n * .5 + d * .5)), CH); tube(m, [p + d * .018, p + d * .30, p + d * .62], [.0021, .0017, .0011], 6, 'steel_bare'); lathe(m, [(0, 0), (.0026, .001), (.0026, .005), (0, .006)], 8, xf(p + d * .617, d), 'steel_bare'); return m
WIPERS = dict(l=((-.285, .8800), ((-.455, .9150), (-.110, .9100))), r=((.085, .8780), ((-.075, .9120), (.275, .9120))))
PLATES = (.300, .522)
def jets():
    m = MB()
    for x in (-.17, .17): J = on(HOOD, (x, .682), 0, V(1, 0, 0)); lathe(m, [(.0065, -.001), (.0065, .003), (.004, .007), (0, .008)], 12, J, CH)
    return m
