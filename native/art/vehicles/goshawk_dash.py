"""Cabin of the Goshawk, 1967: two low seats in dark red leather, a black pad with two brows like those on the hood, seven round gauges on a plate of brushed alloy, a wooden wheel, a carpeted platform with straps behind the seats. Everything is drawn in the car's own places; what follows the body closely comes from common_cabin."""
import common_cabin as K
from common_cabin import *
from car import *
from kit import *
import common_trunk as TK
import goshawk_numbers as NU
W = np.linspace; CH, CD, AL, LE, PI, BK, TOP, LOW_, WOOD, HL = 'chrome', 'chrome_dull', 'alu_brushed', 'vinyl', 'piping', 'steel_black', 'plastic_dash_top', 'plastic_dash', 'wood_rim', 'headliner'
FL = FIT['floor']; FIRE = FIT['fire']; X_, Y_, Z_ = V(1, 0, 0), V(0, 1, 0), V(0, 0, 1); F_ = V(-1, 1, 1)
tunz = lambda y: FL + float(TUN(0, float(RM.back(np.array([[0, y, .3]]))[0, 1])))          # top of the steel tunnel
# ---- the board: x across the car, y up, z toward the seats
YB, ZB = .088, .788; BM = xf((0, YB, ZB), unit(V(0, -1, .12)), (1, 0, 0)); LO, UP = -.052, .046; XA, XP = -.592, .206          # ends of the alloy plate
RB, RS = .0500, .0262; BIG = (-.0725, .0120), (.0725, .0120); SMALL = [(x - DX, .0080) for x in (-.136, -.068, 0, .068, .136)]          # speed, revs; temperature, oil, fuel, amperes, clock. From the middle of the driver's side
SHEET = .28, .17; ON = [(.060, .1125), (.180, .1125)] + [(.030 + .055 * i, .029) for i in range(5)]          # the picture, and where the seven faces are in it
def brow(x):
    """Two arches over the two big dials, melted together where they meet."""
    x = np.asarray(x, float); a, b = (np.clip(1 - ((x - DX - c) / .112) ** 2, 0, None) ** 1.3 for c in (-.0725, .0725)); return .031 * (a ** 4 + b ** 4) ** .25
dw = lambda z: smooth_side(.12, np.clip(z, .40, .87)) - .0905; DW0 = float(dw(.80)); kz = lambda z: dw(z) / DW0
def loft(m, sec, X, mat, d, ang=40):
    """Rows of (y, z) across the car; both may depend on x. The board gets narrower where the body does."""
    R = []
    for y, z in sec: zz = z(X) if callable(z) else np.full(len(X), z); x = X * kz(zz); R.append(np.stack([x, y(x) if callable(y) else np.full(len(X), y), zz], 1))
    sheet(m, rows(*R), d, 0, mat, ang); return R
b_ = lambda o, k=1: (lambda x: o + k * brow(x))
PAD = [(lambda x: WS(x, .848) - .006, .8480), (lambda x: WS(x, .8545) - .012, .8545), (lambda x: WS(x, .857) - .030, .8570), (.225, b_(.8600, .30)), (.160, b_(.8620, .72)), (.110, b_(.8630)), (.082, b_(.8615)), (.066, b_(.8570)), (.0585, b_(.8495)), (.0600, b_(.8415)), (.0720, b_(.8370)), (.1050, b_(.8355))]
ROLL = [(.1000, .7400), (.0700, .7390), (.0565, .7325), (.0500, .7205), (.0525, .7085), (.0640, .7005), (.0860, .6980)]
LOWER = [(.0880, .6990), (.0905, .6900), (.1100, .6190), (.1170, .6060), (.1330, .5985), (.1800, .5950), (.3500, .5900)]
slope = lambda z: float(np.interp(z, [.6190, .6900], [.1100, .0905])); NS = unit(V(0, -.0710, .0195))          # the lower fascia
def dash():
    m = MB(); X = np.r_[-DW0, W(-DW0 + .012, XA - .002, 2), W(-.565, -.100, 27), W(-.07, DW0 - .012, 12), DW0]; loft(m, PAD, X, TOP, V(0, -.3, 1), 45); loft(m, ROLL, X, LE, V(0, -1, 0), 50); loft(m, LOWER, X, LOW_, V(0, -1, -.3), 45); g = lambda v, x: float(v(np.array([x]))[0]) if callable(v) else v
    for s in (-1, 1):          # the two ends, seen with a door open
        x = s * DW0; o = [(g(y, x), g(z, x)) for y, z in PAD] + [(.0940, .835), (.0880, .742)] + ROLL + LOWER; v, t = fill2(ccw(A(o))); q = MB().add(np.column_stack([s * dw(v[:, 1]), v]), t, v[t], None, TOP); face(q.p[0], V(s, 0, 0)); m.join(q)
    # brushed plate for the driver, leather in front of the passenger
    x = W(XA, XP, 60); o = np.vstack([np.stack([x, 0 * x + LO], 1), np.stack([x, UP + brow(x) - .002], 1)[::-1]]); hs = [circle2((u + DX, v), r + .001, 40 if r > .04 else 26) for (u, v), r in zip((*BIG, *SMALL), (RB, RB, *[RS] * 5))]; plate(m, ccw(o), .0040, hs, BM @ xf((0, 0, -.0040)), .0008, AL, True)
    x = W(XP + .003, DW0 * .985, 8); plate(m, ccw(np.vstack([np.stack([x, 0 * x + LO], 1), np.stack([x, 0 * x + UP - .002], 1)[::-1]])), .0060, (), BM @ xf((0, 0, -.0040)), .0020, LE, False); y = W(LO + .004, UP - .004, 5); sweep(m, app(BM, np.stack([0 * y + XP + .0015, y, 0 * y], 1)), [(-.0025, -.001), (.0025, -.001), (.0025, .0022), (-.0025, .0022)], BM[:3, 2], mat=CH)
    x = W(XA + .004, DW0 * .975, 27); sweep(m, app(BM, np.stack([x, 0 * x + LO + .0045, 0 * x + .0006], 1)), rpoly([(-.0035, -.001), (.0035, -.001), (.0035, .0012, .001), (0, .0028, .003), (-.0035, .0012, .001)], .1, arc=2), BM[:3, 2], mat=CH)
    # switches: six short levers in bright nuts under the small gauges, two pulls beside the big ones
    for i in range(6):
        Q = BM @ xf(((i - 2.5) * .0480, -.0375, 0)); lathe(m, [(.0075, 0), (.0075, .0026), (.0058, .0040), (.0040, .0044)], 6, Q, CH, ang=20); T = Q @ xf((0, 0, .003), (0, -.42 if i not in (1, 4) else .42, 1)); lathe(m, [(.0020, 0), (.0024, .008), (.0036, .0155), (.0030, .0185), (0, .0195)], 12, T, CH)
    for v in (.018, -.022): Q = BM @ xf((-.548, v, 0)); lathe(m, [(.0098, 0), (.0098, .0022), (.0070, .0036), (.0040, .0038), (.0040, .0120)], 18, Q, CH); lathe(m, [(.0070, .0115), (.0105, .0135), (.0108, .0215), (.0085, .0240), (0, .0243)], 18, Q, TOP); rbox(m, (0, 0, .0244), (.0070, .0014, .0006), .0002, 1, Q, 'marking_white')
    # passenger: a rail to hold on to, and the name
    H_ = [(.250, -.026, 0), (.250, -.026, .020), (.268, -.026, .030), (.400, -.026, .033), (.532, -.026, .030), (.550, -.026, .020), (.550, -.026, 0)]; tube(m, app(BM, smooth_path(A(H_), n=25)), .0055, 9, CH); [lathe(m, [(.0110, 0), (.0110, .0040), (.0080, .0058), (.0055, .0060)], 16, BM @ xf((u, -.026, 0)), CH) for u in (.250, .550)]; m.join(own('trim').letters_('GOSHAWK', BM @ xf((.400, .018, .0021)), .0200, 2.0, .0022))
    # two round vents at the ends of the roll and two in the middle of it
    for x in (-DW0 + .055, DW0 - .055): Q = xf((x, .0520, .7180), unit(V(-.25 * np.sign(x), -1, .06)), X_); vent(m, Q, .0250)
    for s in (-1, 1): Q = xf((s * .066, .0500, .7190), unit(V(0, -1, .05)), X_); vent(m, Q, .0210)
    return m
def vent(m, M, r):
    """A ball with slats in a bright ring."""
    lathe(m, [(r + .004, -.004), (r + .004, .0030), (r + .0022, .0052), (r, .0046), (r - .0008, .0)], 28, M, CH, ang=50); lathe(m, [(r - .0006, .0008), (r * .75, .0045), (r * .4, .0066), (0, .0072)], 24, M, 'plastic_dash_dark'); [rbox(m, (0, v, .0062 - 5 * v * v / r), (2 * math.sqrt(max(r * r * .82 - v * v, 1e-6)), .0018, .0040), .0005, 1, M, 'black_void') for v in W(-.62, .62, 4) * r]
def glovebox():
    """Lid in the lower fascia; it opens downward. -> lid, hinge"""
    m = MB(); X = W(.196, .560, 9); q = lambda z, o: np.stack([X, 0 * X + slope(z), 0 * X + z], 1) + NS * o; sheet(m, rows(q(.6270, -.007), q(.6270, .0022), q(.6290, .0040), q(.6550, .0044), q(.6810, .0040), q(.6830, .0022), q(.6830, -.007)), NS, 0, LE, 40)
    for i, d in ((0, -1), (-1, 1)): e = A([q(z, o)[i] for z, o in ((.627, -.007), (.627, .0022), (.629, .0040), (.681, .0040), (.683, .0022), (.683, -.007))]); v, t = fill2(ccw(e[:, 1:])); g = MB().add(np.column_stack([np.full(len(v), X[i]), v]), t, v[t], None, LE); face(g.p[0], V(d, 0, 0)); m.join(g)
    M = xf(V(.378, slope(.671), .671) + NS * .0040, NS, X_); lathe(m, [(.0105, 0), (.0105, .0030), (.0085, .0048), (.0070, .0044), (0, .0044)], 20, M, CH); rbox(m, (0, 0, .0046), (.0016, .0080, .0006), .0002, 1, M, 'black_void'); return m, V(.378, slope(.627), .6265)
# ---- instruments
CLM = BM @ xf((DX, 0, 0)); CL = CLM[:3, 3].copy()
NEEDLES = ('needle_speed', 0, (*BIG[0], .0012), 126), ('needle_rpm', 0, (*BIG[1], .0012), 126), ('needle_temp', 1, (*SMALL[0], .0012), 60), ('needle_fuel', 1, (*SMALL[2], .0012), 60)
def needle(l, w=.0026, tail=.012, cap=.0060):
    m = MB(); plate(m, A([(-w * .7, -tail), (w * .7, -tail), (w * .42, l * .62), (.0003, l), (-.0003, l), (-w * .42, l * .62)]), .0008, (), None, .0002, 'needle_red', False); lathe(m, [(cap, 0), (cap * .96, .0026), (cap * .72, .0034), (0, .0036)], 16, None, 'plastic_black'); return m
def cluster():
    m = MB(); g = MB(); L_ = {}
    for (x, y), r, (u, v) in zip((*BIG, *SMALL), (RB, RB, *[RS] * 5), ON):
        M = CLM @ xf((x, y, -.0030)); n = 44 if r > .04 else 28; k = len(m.p); plate(m, circle2((0, 0), r, n), .0004, (), M, .0001, 'face_gauges', False)
        for q in m.p[k:]: q['UV'] = (q['UV'] + V(u, v)) / V(*SHEET)
        lathe(m, [(r + .0050, .0030), (r + .0050, .0062), (r + .0034, .0092), (r + .0012, .0100), (r - .0008, .0088), (r - .0010, .0004)], n, M, CH, ang=50); lathe(g, [(r - .0008, .0080), (r * .6, .0090), (0, .0096)], n, M, 'glass_gauges')
    for i, k in enumerate(('oil', 'battery', 'temp', 'brake', 'high_beam', 'indicator')):
        p = ((-1) ** (i + 1) * .0078, .0380 - (i // 2) * .0230); M = CLM @ xf((*p, 0)); lathe(m, [(.0062, 0), (.0060, .0020), (.0049, .0030), (.0043, .0018)], 14, M, CH); x = MB(); lathe(x, [(.0044, .0012), (.0039, .0030), (.0022, .0042), (0, .0046)], 12, M, 'lamp_' + ('red' if i < 4 else 'blue' if k == 'high_beam' else 'green')); L_[k] = (x, app(CLM, [(*p, 0)])[0])
    return m, L_, g
# ---- console
CP = [(.0860, .6970), (.0640, .6920), (.0560, .6800), (.0290, .5200), (.0200, .4980), (.0020, .4840), (-.0300, .4770), (-.3000, .4600), (-.5950, .4440), (-.6300, .4400), (-.6410, .4300)]          # its line from the board to the seat backs (y, z)
CD_ = unit(V(0, -.0270, -.1600)); CN = unit(V(0, -.1600, .0270)); on_con = lambda t: xf(V(0, .0560, .6800) + CD_ * t, CN, X_); CW = .104          # frame on its upright part, t down from the board
RT, HT_ = .0460, .1130; RADIO = tuple(on_con(RT)[:3, 3])
def console():
    m = MB(); Q = A(CP); w = np.interp(Q[:, 0], [-.63, .02, .08], [.094, CW, CW + .004]); top = [np.column_stack([w * k, Q[:, 0], Q[:, 1] - d]) for k, d in ((-1, .008), (-.965, .0018), (-.90, 0), (-.45, 0), (0, 0), (.45, 0), (.90, 0), (.965, .0018), (1, .008))]
    for i in range(3): top[i] = top[i] * V(1, 1, 1)
    sheet(m, np.stack(top), V(0, -.4, 1), 0, LE, 50); low = A([min(tunz(y) + .012, z - .015) if y < .06 else z - .17 for y, z in Q])
    for s in (-1, 1): a = np.column_stack([s * w, Q[:, 0], Q[:, 1] - .008]); b = np.column_stack([s * (w + .006), Q[:, 0], np.minimum(low, a[:, 2] - .01)]); c = np.column_stack([s * (w + .034), np.minimum(Q[:, 0], .10), b[:, 2] - .11]); sheet(m, rows(a, lerp(a, b, .5), b), V(s, 0, 0), 0, LE, 50); sheet(m, rows(b, c), V(s, 0, .3), 0, CA, 50); tube(m, np.column_stack([s * (w - .001), Q[:, 0] - .001, Q[:, 1] - .0045]), .0026, 5, PI)
    # heater: two bright slides over a dark plate
    M = on_con(HT_); plate(m, rpoly([(-.080, -.0190, .004), (.080, -.0190, .004), (.080, .0190, .004), (-.080, .0190, .004)], .1), .0030, (), M @ xf((0, 0, -.0010)), .0008, 'plastic_dash_dark', False)
    for v, u in ((.0080, -.036), (-.0080, .020)): rbox(m, (0, v, .0021), (.126, .0028, .0006), .0002, 1, M, 'black_void'); lathe(m, [(.0022, .001), (.0022, .009), (.0052, .0115), (.0056, .0160), (.0035, .0190), (0, .0195)], 12, M @ xf((u, v, 0)), CH); [rbox(m, (x, v - .0062, .0021), (.009, .0013, .0003), .0001, 1, M, 'lamp_red' if s_ > 0 else 'lamp_blue') for x, s_ in ((-.070, -1), (.070, 1))]
    # ashtray behind the lever, box with a lid between the seats
    z = lambda y: float(np.interp(-y, -Q[:, 0], Q[:, 1])); T = xf(V(0, -.235, z(-.235) + .0002), unit(V(0, -.06, 1)), X_); plate(m, rpoly([(-.046, -.030, .008), (.046, -.030, .008), (.046, .030, .008), (-.046, .030, .008)], .1), .0050, (), T, .0016, AL, False); rbox(m, (0, -.022, .0066), (.028, .006, .004), .0016, 1, T, CH)
    M = xf(V(0, -.485, z(-.485) + .012), unit(V(0, -.06, 1)), X_); m.join(soft(M, rpoly([(-.084, -.115, .03), (.084, -.115, .03), (.084, .115, .03), (-.084, .115, .03)], .035), lambda ab: .018 + .006 * np.cos(ab[:, 0] * 14), .016, None, None, lambda c: np.full(len(c), LE), bulge=.004, r=.012, pipe=0, side=LE)); return m
def radio():
    """Two knobs and a glass scale: no cassettes yet."""
    m = MB(); M = on_con(RT); rbox(m, (0, 0, -.046), (.176, .050, .094), .003, 1, M, BK); plate(m, rpoly([(-.092, -.0270, .004), (.092, -.0270, .004), (.092, .0270, .004), (-.092, .0270, .004)], .1), .0050, (), M @ xf((0, 0, -.001)), .0014, CH, False); plate(m, rpoly([(-.056, -.0215, .002), (.056, -.0215, .002), (.056, .0215, .002), (-.056, .0215, .002)], .2), .0010, (), M @ xf((0, 0, .0038)), .0003, 'face_radio', False); uvfit_(m, .112, .043)
    for s in (-1, 1): lathe(m, [(.0135, .003), (.0132, .0070), (.0110, .0080), (.0110, .0170), (.0095, .0185), (0, .0187)], 20, M @ xf((s * .0745, 0, 0)), CH); lathe(m, [(.0085, .0188), (0, .0190)], 16, M @ xf((s * .0745, 0, 0)), 'plastic_black')
    return m
# ---- steering
R_W = .1880
def wheel():
    """Wooden rim with rivets, three alloy spokes with a long slot each, black button with the shield."""
    m = MB(); M = WM_; t = np.arange(64) / 64 * 2 * np.pi; k = len(m.p); sweep(m, app(M, np.stack([R_W * np.cos(t), R_W * np.sin(t), 0 * t], 1)), [(.0104 * math.cos(a), .0122 * math.sin(a)) for a in np.arange(10) / 10 * 2 * np.pi], M[:3, 2], True, mat=WOOD, ang=60)
    for q in m.p[k:]: q['UV'] = q['UV'] / V(.6, .15)
    for d in (.06, math.pi - .06, -math.pi / 2):
        c, s = math.cos(d), math.sin(d); E = np.array([[c, -s, 0, 0], [s, c, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1.]]); o = [(.030, -.0230), (.090, -.0165), (.150, -.0150), (R_W, -.0230), (R_W, .0230), (.150, .0150), (.090, .0165), (.030, .0230)]; slot = rpoly([(.070, -.0050, .0045), (.152, -.0062, .0055), (.152, .0062, .0055), (.070, .0050, .0045)], .012); q = MB(); plate(q, rpoly([(*p, .004) for p in o], .012), .0030, [slot], None, .0008, CD, True)
        for p in q.p: P = p['P']; p['P'] = P + np.column_stack([0 * P[:, 0], 0 * P[:, 0], -.036 * (1 - np.clip((P[:, 0] - .030) / (R_W - .030), 0, 1) ** 1.25)]); p['N'] = None
        m.join(q.moved(M @ E))
    for a in (np.arange(18) + .5) / 18 * 2 * np.pi: lathe(m, [(.0024, 0), (.0020, .0010), (0, .0013)], 8, M @ xf((R_W * math.cos(a), R_W * math.sin(a), .0117)), CH)
    lathe(m, [(.024, -.110), (.026, -.052), (.040, -.044), (.0430, -.034), (.0425, -.028), (.0390, -.0255)], 32, M, LOW_, ang=34); lathe(m, [(.0390, -.0265), (.0385, -.0190), (.0355, -.0160), (.0330, -.0170)], 32, M, CH); lathe(m, [(.0330, -.0180), (.0290, -.0135), (.0180, -.0105), (0, -.0098)], 28, M, 'enamel_black'); m.join(own('trim').badge(M @ xf((0, 0, -.0100)), .54)); return m
def column():
    try: from common_rwd import STEER
    except KeyError: STEER = V(-.254, 1.05, .30)          # until the chassis of the six is there
    m = MB(); M = WM_; lathe(m, [(.0230, -.095), (.0310, -.100), (.0335, -.112), (.0335, -.235), (.0300, -.242)], 22, M, LOW_); lathe(m, [(.0305, -.0995), (.0312, -.0985), (.0312, -.0945), (.0250, -.0940)], 24, M, CH); rbox(m, (.0, -.024, -.170), (.050, .040, .110), .010, 2, M, LOW_); lathe(m, [(.021, -.240), (.021, -.44), (0, -.44)][::-1], 14, M, BK); a = WC - WA * .44; tube(m, [WC - WA * .43, a, V(*STEER)], .0080, 8, 'steel_bare'); st = {}
    for s, nm in ((-1, 'stalk_l'), (1, 'stalk_r')): q = MB(); P = smooth_path([(s * .028, .004, -.120), (s * .085, .010, -.110), (s * .152, .018, -.094)], n=8); tube(q, app(M, P), [.0030, .0030, .0032, .0034], 8, CH); T = unit(P[-1] - P[-2]); T_ = xf(app(M, [P[-1]])[0], M[:3, :3] @ T); lathe(q, [(.0036, -.003), (.0064, .003), (.0078, .012), (.0066, .021), (.0035, .025), (0, .0255)], 14, T_, 'plastic_black'); st[nm] = (q, app(M, [P[0]])[0])
    k = xf(app(M, [(.026, -.030, -.175)])[0], unit(M[:3, :3] @ V(1, -.25, .55)), WA); lathe(m, [(.0170, -.03), (.0170, .010), (.0155, .013), (.0125, .013)], 20, k, CH); b = MB(); lathe(b, [(.0125, .011), (.0125, .0145), (.0110, .0160), (0, .0160)], 20, k, 'steel_zinc'); rbox(b, (0, 0, .0163), (.0018, .0090, .0010), .0003, 1, k, 'black_void'); return m, st, b, k @ xf((0, 0, -.0020))
GY = -.1050; GZ = float(np.interp(-GY, [-a for a, _ in CP], [b for _, b in CP]))          # foot of the gear lever
def levers():
    """Bright lever with a wooden ball in a leather boot; handbrake between the console and the driver."""
    g = MB(); p = V(0, GY, GZ); q = smooth_path([p, p + V(0, .006, .060), p + V(0, -.010, .135)], n=8); tube(g, q, W(.0066, .0052, 8), 10, CH); N_ = xf(q[-1], unit(q[-1] - q[-2])); lathe(g, [(.0085, -.004), (.0085, .002), (.0070, .004)], 16, N_, CH); t = W(-1.05, 1.32, 10); lathe(g, [(.0225 * math.cos(a), .0215 + .0215 * math.sin(a)) for a in t] + [(.0052, .0424)], 22, N_, WOOD, ang=70); lathe(g, [(.0110, .0407), (.0105, .0424), (0, .0432)], 18, N_, 'face_knob'); u = g.p[-1]; L_ = app(np.linalg.inv(N_), u['P'])[u['F']]; u['UV'] = L_[..., :2] / .022 + .5
    n = 24; th = np.arange(n) / n * 2 * np.pi; R = []
    for h, r in ((.0010, .0440), (.010, .0400), (.018, .0330), (.025, .0300), (.033, .0225), (.040, .0205), (.048, .0140), (.056, .0110), (.062, .0072)): w_ = 1 + .06 * np.cos(5 * th) * (h > .005) * (h < .05); R.append(np.column_stack([r * np.cos(th) * w_, GY + r * 1.1 * np.sin(th) * w_ + h * .08, 0 * th + GZ + h]))
    b = MB(); grid(b, np.stack(R), cv=True, mat=LE, ang=60); face(b.p[0], ('from', V(0, GY, GZ - .02))); g.join(b); bz = MB(); lathe(bz, [(.0520, -.004), (.0525, .0020), (.0500, .0044), (.0460, .0040), (.0440, .0010)], 36, xf(V(0, GY, GZ), unit(V(0, -.06, 1))), CH, ang=50)
    h = MB(); hp = V(-.1330, -.225, .372); P = smooth_path([hp, hp + V(0, -.050, .014), hp + V(0, -.110, .042)], n=6); sweep(h, P, [(-.005, -.009), (.005, -.009), (.005, .009), (-.005, .009)], X_, mat=CD); H_ = xf(P[-1], unit(P[-1] - P[-2]), (1, 0, 0)); lathe(h, [(.0085, -.004), (.0112, .003), (.0118, .050), (.0126, .092), (.0100, .100), (.0055, .101)], 16, H_, LE, ang=60); lathe(h, [(.0048, .100), (.0048, .111), (0, .1125)], 10, H_, CH); b2 = MB(); rbox(b2, hp + V(0, -.010, -.050), (.022, .100, .100), .004, 1, None, BK); return g, p, bz, h, hp, b2
# ---- seats
SEAT = V(.366, -.4150, .3020); BOLT_X, BOLT_Y = .190, .205
def pad(m, M, o, h, thick, us, vs, mt):
    m.join(soft(M, o, h, thick, us, vs, mt, pipe=0)); r = .022; o = ccw(A(o)); i = offset2(o, r * .9); tube(m, app(M, np.column_stack([i - normals2(i) * r * .9 * .72, h(i) - r * .20])), .0033, 6, PI, closed=True)
def seat():
    """A low bucket: seven flutes, rolls at the sides, a back that narrows to the shoulders. Built round x = 0, right seat."""
    m = MB(); C = V(0, SEAT[1], SEAT[2]); M = xf(C, unit(V(0, -.15, 1)), (1, 0, 0)); w, n = .126, 7; e = W(-w, w, n + 1); us = np.unique(np.round(np.r_[np.concatenate([[q - .007, q, q + .007] for q in e]), (e[1:] + e[:-1]) / 2, -.178, -.154, .154, .178], 4)); fa = lambda c, v1=9: np.where((np.abs(c[:, 0]) < w) & (c[:, 1] < v1), 'fabric_seat', LE)
    roll = lambda x: .034 * sstep((np.abs(x) - w) / .036) * (1 - .35 * sstep((np.abs(x) - .176) / .03)); h = lambda ab: .060 + pleats(ab[:, 0], w, n, .0085) + roll(ab[:, 0]) - .026 * sstep((ab[:, 1] - .14) / .11) + .008 * np.cos(ab[:, 1] * 7)
    pad(m, M, rpoly([(-.200, -.235, .05), (.200, -.235, .05), (.206, .240, .07), (-.206, .240, .07)], .035), h, .040, us, np.r_[-.19, -.12, -.05, .02, .08, .13, .16, .19, .215], fa)
    B = xf(C + V(0, -.214, .046), unit(V(0, .945, .327)), (1, 0, 0)); B[:3, :3] = B[:3, :3] if B[2, 1] > 0 else B[:3, :3] @ np.diag([-1, -1, 1.]); HT = .520
    hb = lambda ab: .046 + pleats(ab[:, 0], w, n, .0085) * (1 - sstep((ab[:, 1] - .372) / .02)) + roll(ab[:, 0]) * (1 - .85 * sstep((ab[:, 1] - .29) / .13)) + .014 * np.exp(-((ab[:, 1] - .15) / .10) ** 2) + .012 * sstep((ab[:, 1] - .384) / .03) - .007 * (1 - sstep((np.abs(ab[:, 1] - .384) - .003) / .008)) * (np.abs(ab[:, 0]) < w)
    pad(m, B, rpoly([(-.198, 0, .05), (.198, 0, .05), (.208, .24, .2), (.160, HT, .10), (-.160, HT, .10), (-.208, .24, .2)], .035), hb, .038, us, np.r_[.05, .10, .15, .20, .26, .32, .355, .372, .380, .388, .40, .43, .47], lambda c: fa(c, .384))
    for s in (-1, 1):
        lathe(m, [(.0250, -.004), (.0250, .004), (.0195, .008), (0, .009)], 20, xf(C + V(s * .206, -.205, .022), (s, 0, 0)), CH); f = FL + .014; x = s * BOLT_X; rbox(m, (x, C[1], f + .010), (.036, .470, .012), .002, 1, None, BK); rbox(m, (x - s * .012, C[1] + .030, f + .026), (.020, .380, .022), .002, 1, None, 'steel_zinc'); rbox(m, (x - s * .012, C[1] + .022, f + .048), (.026, .356, .022), .003, 1, None, BK); [rbox(m, (x - s * .014, C[1] + y, f + .068), (.018, .050, .034), .002, 1, None, BK) for y in (-.125, .15)]          # the runners end before the rear bolts, so that a spanner can swing in under the seat
    tube(m, [C + V(-.178, .205, -.050), C + V(-.178, .262, -.052), C + V(.178, .262, -.052), C + V(.178, .205, -.050)], .0048, 8, CH, ds=.03); Q = B @ xf((0, .235, -.0400), (0, 0, -1), (1, 0, 0)); plate(m, rpoly([(-.150, -.110, .03), (.150, -.110, .03), (.140, .090, .03), (-.140, .090, .03)], .05), .006, (), Q, .002, LE, False); return m          # pocket at the back
# ---- behind the seats
XQ = float(RM.x(.506)) - .004; wall = lambda z: TK.SEAT(z) + .0120
def ledge():
    """Carpeted platform for the bags, its wall up to the shelf, two leather straps with buckles."""
    m = MB(); x = W(-XQ, XQ, 15); R = [(-.7440, .3300), (-.7520, .3750), (-.7550, .4120), (-.7600, .4260), (-.7740, .4330), (-.90, .4350), (-1.00, .4350), (float(wall(.4400)), .4370)]; sheet(m, rows(*[np.stack([x, 0 * x + y, 0 * x + z], 1) for y, z in R]), V(0, .4, 1), 0, CA, 50); sheet(m, rows(*[np.stack([x, 0 * x + float(wall(z)), 0 * x + z], 1) for z in W(.4360, .8560, 6)]), Y_, 0, CA, 60)
    e = K.carpet().p[0]['P']; e = e[np.abs(e[:, 1] - .775) < 1e-6]; e = e[np.unique(np.round(e[:, 0], 5), return_index=True)[1]]; tube(m, RM.p(e) + V(0, -.0035, .0030), .0100, 8, CA)          # binding where the carpet of the tunnel meets the one of the bulkhead
    for sg in (-1, 1): sheet(m, rows(*[np.stack([sg * W(XQ - .001, .690, 5), 0 * W(0, 1, 5) + float(wall(z)), 0 * W(0, 1, 5) + z], 1) for z in (.7440, .80, .8560)]), Y_, 0, CA, 60)          # above the boxes the wall is wider
    pr = [(-.0165, -.0002), (.0165, -.0002), (.0160, .0030), (-.0160, .0030)]
    for s in (-1, 1):
        q = s * .270; P = smooth_path([(q, -.7568, .3900), (q, -.7600, .4270), (q, -.7760, .4350), (q, -.90, .4372), (q, float(wall(.45)) + .02, .4390), (q, float(wall(.46)) + .003, .4600), (q, float(wall(.60)) + .002, .60), (q, float(wall(.70)) + .002, .70)], n=30); sweep(m, P, pr, X_, mat='strap')
        T = xf(V(q, -.86, .4400), Z_, X_); o = rpoly([(-.024, -.019, .006), (.024, -.019, .006), (.024, .019, .006), (-.024, .019, .006)], .1, arc=3); plate(m, o, .0036, [offset2(ccw(o), -.0050)], T, .0010, CH, True); rbox(m, (0, .002, .0040), (.003, .036, .0030), .001, 1, T, CH)
        for p, n in ((V(q, -.7568, .3960), Y_), (V(q, float(wall(.690)) + .004, .690), Y_)): lathe(m, [(.0070, 0), (.0062, .0020), (0, .0032)], 12, xf(p, n), CH)
    return m
XB, ZB_ = min(XQ, float(RM.x(.500))) - .0080, .7520          # inner face and top of the box over the wheel housing, which stands higher here than in the shared lining
def quarter():
    """Leather box over the rear wheel housing, from the door post to the wall behind the seats, piped along its upper edge. Right side."""
    m = MB(); xo = lambda y: float(smooth_side(y, ZB_)) - .0600; yf, r = -.7180, .055; yb = float(wall(ZB_)) - .004
    t = W(0, np.pi / 2, 8); p = np.vstack([[(xo(yf), yf), (.64, yf)], np.stack([XB + r - r * np.sin(t), yf - r + r * np.cos(t)], 1), [(XB, y) for y in W(yf - r, yb, 8)[1:]]])          # seen from above
    n = -normals2(p, False); c = p.mean(0); n = n if ((V(.62, -.95) - p[8]) @ n[8]) > 0 else -n; R = [np.column_stack([p + n * d, np.full(len(p), z)]) for d, z in ((0, .186), (0, .330), (0, .520), (0, ZB_ - .030), (.0022, ZB_ - .016), (.0085, ZB_ - .0062), (.0165, ZB_ - .0014), (.0260, ZB_))]; sheet(m, rows(*R), ('from', V(.62, -.95, .5)), 0, LE, 50)
    e = p + n * .0260; e[-1, 1] = yb; yy = W(yb, e[0, 1], 7); o = np.vstack([e, [(xo(y), y) for y in yy]]); o = ccw(o[np.r_[True, np.linalg.norm(np.diff(o, axis=0), axis=1) > 1e-4]]); v, f = fill2(o); g = MB().add(np.column_stack([v, np.full(len(v), ZB_)]), f, v[f], None, LE); face(g.p[0], Z_); m.join(g)
    q = p + n * .0085; tube(m, np.column_stack([q, np.full(len(q), ZB_ - .0052)]), .0032, 6, PI)
    M = xf(V(XB, -.900, .640), (-1, 0, 0), (0, 1, 0)); o = rpoly([(-.042, -.016, .006), (.042, -.016, .006), (.042, .016, .006), (-.042, .016, .006)], .1, arc=3); plate(m, o, .0040, (), M, .0012, CH, True); rbox(m, (0, .0065, .0052), (.030, .0040, .0030), .001, 1, M, CH); return m          # ash tray
# ---- trunk
MAT_ = float(RM.z(.426)) + .0080; SPARE = np.array([[0, 0, -1, NU.WELL[0]], [0, 1, 0, NU.WELL[1]], [1, 0, 0, MAT_ + NU.TIRE_W / 2 + .001], [0, 0, 0, 1.]])
def clamp():
    """Rod through the middle of the spare wheel, a pressed bar across it and a wing nut."""
    from common_wheels import FACE_X
    m = MB(); x, y = NU.WELL; z = SPARE[2, 3] + FACE_X + .003; lathe(m, [(.0055, MAT_ - .002), (.0055, z + .034), (.0045, z + .036), (0, z + .036)], 12, xf((x, y, 0)), 'steel_zinc'); rbox(m, (0, 0, .004), (.170, .036, .006), .0025, 2, xf((x, y, z), Z_, (.8, .6, 0)), BK); lathe(m, [(.017, .007), (.017, .009), (.0100, .011), (.0095, .022), (.0070, .024), (.0055, .024)], 18, xf((x, y, z)), 'steel_zinc')
    for s in (-1, 1): rbox(m, (s * .0175, 0, .0215), (.020, .0035, .015), .0016, 2, xf((x, y, z), Z_, (.3, 1, 0)), 'steel_zinc')
    return m
# ---- doors
def card():
    """Door card: padded roll on top, a piped field, a bright strip, an arm rest that is also the pull, bright winder."""
    m = MB(); ch = Func(lambda ab: np.stack([smooth_side(ab[:, 0], ab[:, 1]) - .0830, ab[:, 0], ab[:, 1]], 1), 1); _, N = ch(np.array([[0, .6]])); ch.sign = 1 if N[0][0] < 0 else -1; o = rpoly([(.2100, .3120, .03), (.2100, .7880, .02), (-.6500, .7980, .02), (-.6500, .3120, .035)], .05); panel(m, ch, o, us=W(-.62, .18, 15), vs=np.r_[.36, .42, .48, .54, .60, .65, .70, .74, .77], e=edge(gap=0, r=.004, fold=.006), mat=LE)
    f = ccw(rpoly([(-.600, .370, .05), (.165, .370, .05), (.165, .600, .05), (-.600, .620, .05)], .04)); q = MB(); panel(q, ch.shifted(.0014), f, us=W(-.56, .13, 13), vs=W(.40, .58, 6), e=edge(gap=0, r=.001, fold=.001, seg=1), mat='fabric_seat'); m.join(q); P, N = ch(f, .0016); tube(m, P, .0032, 6, PI, closed=True)
    y = W(.198, -.638, 14); sweep(m, ch(np.stack([y, .668 + .008 * (.2 - y)], 1), .0004)[0], [(-.0064, 0), (.0064, 0), (.0053, .0036), (-.0053, .0036)], V(-1, 0, 0), mat=CH)
    y = W(.200, -.640, 16); z = .776 + .010 * (.2 - y) / .84; P = ch(np.stack([y, z], 1))[0] + V(-.0050, 0, 0); n = len(y); k = np.minimum(np.arange(n), n - 1 - np.arange(n)); sweep(m, P, circle2((0, 0), .0145, 10), Z_, mat=TOP, ang=60, scale=np.where(k == 0, .75, 1.0))
    # arm rest: starts flat behind and rises to a grip in front
    y = W(-.500, .060, 13); zc = .545 + .040 * sstep((y + .12) / .16); P = ch(np.stack([y, zc], 1))[0]; w_ = .056 * sstep((y + .515) / .05 + .25) * (1 - .55 * sstep((y + .02) / .08)); S = [np.column_stack([P[:, 0] - a * w_, y, zc + b]) for a, b in ((-.05, -.034), (.55, -.031), (.92, -.021), (1.0, -.005), (.97, .009), (.86, .016), (.45, .018), (-.05, .018))]; sheet(m, rows(*S), V(-1, 0, .3), 0, LE, 50)
    for i in (0, -1): e = A([r[i] for r in S]); v, t = fill2(ccw(e[:, [0, 2]])); g = MB().add(np.column_stack([v[:, 0], np.full(len(v), y[i]), v[:, 1]]), t, v[t], None, LE); face(g.p[0], V(0, -1 if i == 0 else 1, 0)); m.join(g)
    P, _ = ch(np.array([[.020, .720]])); H_ = xf(P[0], (-1, 0, 0), (0, 1, 0)); lathe(m, [(.0240, 0), (.0235, .0030), (.0170, .0060), (.0110, .0066)], 26, H_, CH); lv = MB(); lathe(lv, [(.0105, .0050), (.0100, .0150), (.0060, .0175), (0, .0180)], 18, H_, CH); rbox(lv, (-.044, -.003, .0150), (.090, .0125, .0060), .0026, 2, H_, CH, taper=lambda Q_: Q_ + np.stack([0 * Q_[:, 0], 0 * Q_[:, 0], .006 * (Q_[:, 0] / .045) ** 2], 1))
    P, _ = ch(np.array([[.105, .470]])); W_ = xf(P[0], (-1, 0, 0), (0, -.35, -1)); wd = MB(); lathe(wd, [(.0230, .0010), (.0225, .0040), (.0130, .0090), (.0110, .0250), (.0080, .0275), (0, .0280)], 20, W_, CH); rbox(wd, (.048, 0, .0220), (.104, .0120, .0055), .0024, 2, W_, CH); lathe(wd, [(.0050, .0240), (.0085, .0280), (.0105, .0390), (.0090, .0460), (0, .0470)], 16, W_ @ xf((.090, 0, 0)), 'plastic_black')
    y_ = -.610; P = V(float(smooth_side(y_, .82)) - .034, y_, .815); kn = MB(); lathe(kn, [(.0030, -.022), (.0030, .006), (.0055, .009), (.0062, .016), (.0045, .021), (0, .022)], 12, xf(P), CH); return m, lv, H_, wd, W_, kn, P
def lining():
    """The shared one; the frame of the mirror and the handle over the door are bright here."""
    m, v, r, g, l = K.lining()
    for q in r.p: q['mat'] = {'plastic_dash_dark': CD}.get(q['mat'], q['mat'])
    hang(v); return m, v, r, g, l
def hang(v, air=.005):
    """Lays each visor along the headliner. This roof is lower and rounder than the one they are made for: as they came, their front outer corners were inside it."""
    from goshawk_shape import ROOF
    def under(x, y, d=.0365):          # lower side of the headliner: that far from the roof, measured square to it
        e = .002; z = np.asarray(ROOF(x, y), float); return z - d * np.sqrt(1 + ((ROOF(x + e, y) - ROOF(x - e, y)) / (2 * e)) ** 2 + ((ROOF(x, y + e) - ROOF(x, y - e)) / (2 * e)) ** 2)
    flat = lambda P, z: np.linalg.lstsq(np.column_stack([np.ones(len(P)), P[:, 0], P[:, 1]]), z, rcond=None)[0]
    for sg in (-1, 1):
        mine = [q for q in v.p if q['P'][:, 0].mean() * sg > 0]; B = np.vstack([q['P'] for q in mine if q['mat'] == 'headliner']); k = flat(B, under(B[:, 0], B[:, 1])) - flat(B, B[:, 2])
        lay = lambda P: P + np.outer(k[0] + k[1] * P[:, 0] + k[2] * P[:, 1], Z_); N = lay(B); drop = air - float((under(N[:, 0], N[:, 1]) - N[:, 2]).min())
        for q in mine: q['P'] = lay(q['P']) - V(0, 0, drop); q['N'] = None
def rear_cover(m):
    """Cover of the quarter with its window in it, and the bent strip that leads from it to headliner and rear window. The shared one ends where the Pico ends. Right side."""
    Z = K.DR.z; C = Rev(SIDE, .064); yr = TK.BACK_IN(); zt = lambda v: RAIL_ROOF(v) - .050; v = W(-.90, -1.40, 501); ve = float(v[np.argmin(np.abs(yr(np.array([float(zt(q)) for q in v])) - v))]); ze = float(zt(ve)); z6 = Z(.60); yj = lambda z: np.interp(z, [Z(.62), Z(.90), Z(1.29)], [YE - .004 + .0145, YE + .0145, YE + .038 + .0105])
    zz, hz, vt = W(z6, Z(1.275), 12), W(ze, z6, 15), W(YE + .030, ve, 13); o = np.vstack([np.stack([yj(zz), zz], 1), [(q, float(zt(q))) for q in vt], np.stack([yr(hz), hz], 1)[1:], np.stack([W(float(yr(z6)), YE + .010, 14)[1:-1], np.full(12, z6)], 1)])
    panel(m, C, o, [(offset2(ccw(quarter_window(.035)), .004), edge(gap=0, r=.005, fold=.050))], us=W(-1.42, YE - .030, 17), vs=np.r_[.60, .66, .72, .78, .83, .88, .93, .98, 1.03, 1.07], e=edge(gap=0, r=.004, fold=.012), mat='plastic_trim')
    bw = ccw(back_window(.05)); cs, _ = SIDE(c_seam(.05)[2:]); s = back_ab(cs); s = s[s[:, 1] > .01]; s = s[np.argsort(s[:, 1])]; t = W(bw[:, 1].max() + .060, bw[:, 1].min() - .030, 13); B_ = Rev(BACK, .024)(np.stack([np.interp(t, s[:, 1], s[:, 0]) - .062, t], 1))[0]
    y1 = B_[0, 1] - .004; q = W(YE + .030, y1, 8); H_ = Rev(ROOFC, .030)(np.stack([0 * q + RF.x(.548) - .004, q], 1))[0]          # edge of the headliner, then edge of the window frame
    O1 = C(np.stack([vt, [float(zt(k)) + .004 for k in vt]], 1), .003)[0]; h = W(ze, .880, 13); O2 = C(np.stack([yr(h) - .003, h], 1), .003)[0]; I_ = np.vstack([H_, B_[1:]]); O_ = np.vstack([O1, O2[1:]])
    f = lambda P: np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]         # both edges by the way along the car, so that the threads of the cloth run straight across
    g = W(0, 1, 26); R = lambda P: np.stack([np.interp(g, f(P) / f(P)[-1], P[:, j]) for j in range(3)], 1); O_, I_ = R(O_), R(I_); c = V(0, -.95, .80); up = lambda P, d: P + unit(c - P) * d
    sheet(m, rows(up(O_, -.006), O_, up(lerp(O_, I_, .3), .004), up(lerp(O_, I_, .7), .004), I_, up(I_, -.006)), ('to', c), 0, 'plastic_trim', 60)
def post(m):
    """Edge of the post behind the door, from the flange of the door opening back to the cover, below the waist to the panel beside the rear seat. Right side."""
    L = K.DGAP(); n = normals2(L); k = (L[:, 0] < -.50) & (L[:, 1] > .280) & (n[:, 0] > -.2); L, n = L[k], n[k]; i = np.argsort(L[:, 1]); L, n = L[i], n[i]; y, z = L.T; xs = smooth_side(y, z); at = lambda e, d: np.column_stack([xs - d, L + n * e]); low = z < .66
    P = [at(.0166, .0772), None, at(-.0010, .0615)]; q = L - n * (.001 + .019 * sstep((z - 1.05) / .05))[:, None]; P[2] = np.column_stack([np.minimum(smooth_side(q[:, 0], q[:, 1]) - .0615, np.interp(q[:, 1], [1.066, 1.071, 1.104, 1.125, 1.152], [.60, .548, .514, .497, .480])), q]); P[1] = lerp(P[0], P[2], .4) + V(-.001, 0, 0); sheet(m, rows(*P), V(-1, .3, 0), 0, 'plastic_trim', 60)
    q = P[2][low]; r = q.copy(); r[:, 1] = -.7205; r[:, 0] = smooth_side(r[:, 1], r[:, 2]) - .0622; sheet(m, rows(q, r), V(-1, .3, 0), 0, 'plastic_trim', 60)
def pillars():
    """A pillar, edge above the door, kick panel, and one cover from the door to the rear window. Right side."""
    m = MB(); K.pillar_a(m); K.kick(m); K.header(m); rear_cover(m); post(m); return m
def build():
    o = {}; o['carpet'] = K.carpet(); o['mats'] = K.mats(); o['dash'] = dash(); o['glove'] = glovebox(); o['con'] = console(); o['radio'] = radio(); o['cl'] = cluster(); o['nl'] = needle(.0420); o['ns'] = needle(.0205, .0020, .0055, .0040); o['wheel'] = wheel(); o['col'] = column(); o['ped'] = K.pedals(); o['lev'] = levers(); o['seat'] = seat(); o['belt'] = K.belts(); o['lin'] = lining(); o['pil'] = pillars(); o['quarter'] = quarter(); o['sill'] = K.sill_trim(); o['card'] = card(); o['heat'] = K.heater_core(); o['key'] = K.key(o['col'][3]); o['ledge'] = ledge(); o['shelf'] = TK.shelf(); o['frame'] = TK.window_frame(); o['board'] = K.trunk(); return o
