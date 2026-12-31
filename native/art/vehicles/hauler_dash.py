"""Inside of the Hauler: a wide dashboard with one dark band across it, three round dials, a split bench, long floor lever, rubber on the floor."""
from common_cabin import soft, pleats, uvfit_, key, card, copy_
import common_cabin as CC_
from pico_dash import needle
from hauler_inner import FLO, HALF, FIRE, ZSH, floor_z, floor_xy, L_
from hauler_kin import word, anvil
from car import *
from kit import *
DA, DB, FA, VI, CA, DT, DG, DV = 'plastic_dash', 'plastic_dash_dark', 'fabric_seat', 'vinyl', 'carpet', 'plastic_dash_top', 'plastic_gloss', 'plastic_vent'
BL, ZN = 'steel_black', 'steel_zinc'; X_, Y_, Z_ = V(1, 0, 0), V(0, 1, 0), V(0, 0, 1); HX_ = .848                   # half width of the dashboard
cv = lambda x: -.030 * (np.asarray(x, float) / HX_) ** 2       # the ends come toward the seat
bp = lambda x: .028 * (1 - sstep((np.abs(np.asarray(x, float) - DX) - .185) / .13))                                 # brow over the dials
yb = lambda x, z: .690 + cv(x) + (z - .990) * .112             # the dark band
def on_band(x, z, d=0):
    e = 1e-3; p = V(x, float(yb(x, z)), z); a = V(2 * e, float(yb(x + e, z) - yb(x - e, z)), 0); b = V(0, .112, 1); n = unit(np.cross(a, b)); n = n if n[1] < 0 else -n; return xf(p + n * d, n, (1, 0, 0))
def loft(m, sec, xs, mat, d, ang=35): sheet(m, rows(*[np.stack([xs, np.broadcast_to(y(xs) if callable(y) else y, xs.shape), 0 * xs + z], 1) for y, z in sec]), d, 0, mat, ang)
def mat_():
    """Ribbed rubber over the floor, felt up the bulkhead."""
    m = MB(); Y = np.unique(np.round(np.r_[-.350, L_(-.25, .78, 11), L_(.83, .93, 6), L_(.97, 1.125, 6)], 4)); xx, yy = floor_xy(Y, half=HALF - .004); G = np.stack([xx, yy, floor_z(xx, yy) + .009], 2); sheet(m, G, Z_, 0, 'rubber_mat', 60)
    for s in (-1, 1):                                          # pads under the heels
        c = s * .43; o = rpoly([(c - .15, .42, .03), (c + .15, .42, .03), (c + .15, .80, .03), (c - .15, .80, .03)], .06); F = Func(lambda ab: np.column_stack([ab, 0 * ab[:, 0] + FLO + .0195]), 1); panel(m, F, o, us=L_(c - .12, c + .12, 4), cell=.10, e=edge(gap=0, r=.002, fold=.004), mat='rubber_mat')
        for q in np.arange(c - .125, c + .13, .0227): sweep(m, [(q, .445, FLO + .0193), (q, .775, FLO + .0193)], [(-.0050, 0), (.0050, 0), (.0030, .0030), (-.0030, .0030)], Z_, mat='rubber_mat')
    x = L_(-.84, .84, 35); z0 = G[:, -1]; q = np.column_stack([np.interp(x, z0[:, 0], z0[:, 2])]); sheet(m, rows(np.stack([x, 0 * x + 1.123, q[:, 0] - .004], 1), np.stack([x, 0 * x + FIRE - .016, q[:, 0] + .020], 1), np.stack([x, 0 * x + FIRE - .014, 0 * x + 1.00], 1), np.stack([x, 0 * x + FIRE - .012, 0 * x + ZSH - .004], 1)), -Y_, 0, CA, 60); return m
def dash():
    m = MB(); X = np.unique(np.round(np.r_[L_(-HX_, HX_, 33), DX + A([-.315, -.29, -.265, -.25, -.235, -.21, -.185, .185, .21, .235, .25, .265, .29, .315])], 4)); yw = lambda x: WS(x, 1.195) - .016; k = lambda y, b=1: (lambda x: y + cv(x) - b * bp(x))
    loft(m, [(yw, 1.170), (lambda x: yw(x) - .035, 1.178), (k(.86, 0), 1.183), (k(.75, .3), 1.1825), (k(.690), 1.176), (k(.668), 1.166), (k(.660), 1.151), (k(.664), 1.137), (k(.678), 1.128), (k(.705, 0), 1.125)], X, DT, ('from', V(0, .82, 1.09)), 40)
    loft(m, [(lambda x: yb(x, 1.125), 1.125), (lambda x: yb(x, .990), .990)], X, DB, -Y_); loft(m, [(k(.690, 0), .990), (k(.668, 0), .987), (k(.655, 0), .979), (k(.649, 0), .966), (k(.651, 0), .950), (k(.662, 0), .938), (k(.685, 0), .931), (k(.80, 0), .931), (lambda x: .98 + 0 * x, .985)], X, DA, ('from', V(0, .80, .985)), 40)
    for z, d in ((1.1215, .001), (.9935, .001)): P = np.stack([X, yb(X, z), 0 * X + z], 1); sweep(m, P, [(-.0032, 0), (.0032, 0), (.0020, .0030), (-.0020, .0030)], V(0, -1, .11), mat='chrome')
    for s in (-1, 1): o = A([(float(yw(HX_)), 1.170), (.72, 1.182), (.660, 1.176), (.638, 1.166), (.630, 1.151), (.634, 1.137), (.648, 1.128), (.660, .990), (.638, .987), (.625, .979), (.619, .966), (.621, .950), (.632, .938), (.655, .931), (.77, .931), (.98, .985)]); plate(m, o, .003, (), np.array([[0, 0, s, s * (HX_ - .001)], [1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 0, 1.]]), .0004, DA, True)
    # slots for the windshield, vents, knobs, ashtray
    for x0 in (-.40, .40): rbox(m, (x0, .945, 1.1815), (.46, .022, .004), .0015, 1, None, DB); [rbox(m, (x0 + u, .945, 1.1835), (.003, .019, .002), .0005, 1, None, DT) for u in L_(-.215, .215, 17)]
    for x, r in ((-.762, .038), (.762, .038), (-.152, .031), (.152, .031)): vent(m, on_band(x, 1.058), r)
    for z in (1.090, 1.028): M = on_band(-.655, z); lathe(m, [(.0155, 0), (.0155, .0020), (.0130, .0035), (.0060, .0035), (.0060, .012), (.0125, .015), (.0135, .024), (.0115, .028), (0, .028)], 20, M, DB); lathe(m, [(.0165, 0), (.0165, .0016), (.0150, .0024)], 20, M, 'chrome')
    p = V(0, .6475, .961); rbox(m, p, (.150, .020, .030), .005, 2, None, DB); rbox(m, p + V(0, -.011, .004), (.070, .006, .007), .002, 1, None, 'chrome')
    F = on_band(0, 1.092, .001); plate(m, rpoly([(-.106, -.022, .005), (.106, -.022, .005), (.106, .022, .005), (-.106, .022, .005)], .2), .003, (), F, .0010, 'face_heater', False); uvfit_(m, .22, .046, (0, .001))
    for y, x in ((.012, -.030), (-.003, .042)): rbox(m, (x, y - .001, .0060), (.012, .0065, .012), .002, 1, F, DB)
    lathe(m, [(.0135, .003), (.0135, .009), (.0120, .016), (.0105, .0175), (0, .0175)], 20, F @ xf((.088, 0, .001)), DB); rbox(m, (.088, .006, .0190), (.0016, .009, .001), .0003, 1, F, 'marking_white')
    m.join(word('HAULER', on_band(.600, 1.106, .0085), .010, 'chrome', .0010, 1.3)); return m
def vent(m, M, r):
    """Round outlet that turns in its bright ring."""
    lathe(m, [(r + .0055, 0), (r + .0045, .0045), (r + .0010, .0062), (r - .0015, .0045), (r - .0015, -.004)], 32, M, 'chrome'); lathe(m, [(r - .0005, .0015), (0, .0015)], 24, M, 'black_void'); lathe(m, [(r - .0015, .001), (r - .0030, .0075), (r - .0060, .0075), (r - .0060, .001)], 28, M, DV)
    for v in L_(-.68, .68, 5): h = (r - .006) * math.sqrt(1 - v * v); sweep(m, app(M, [(-h, v * r, .0042), (h, v * r, .0042)]), [(-.0032, -.0006), (.0032, -.0006), (.0032, .0006), (-.0032, .0006)], M[:3, 1] * .8 + M[:3, 2] * .6, mat=DV)
    rbox(m, (0, 0, .0062), (.0050, r * 1.6, .0030), .001, 1, M, DV)
RADIO_M = on_band(0, 1.030, .001)
def radio():
    r = MB(); R = RADIO_M; plate(r, rpoly([(-.0925, -.0285, .003), (.0925, -.0285, .003), (.0925, .0285, .003), (-.0925, .0285, .003)], .2), .005, (), R, .0012, 'face_radio', False); uvfit_(r, .185, .057)
    for s in (-1, 1): lathe(r, [(.0140, .004), (.0140, .009), (.0110, .010), (.0110, .019), (.0095, .0205), (0, .0205)], 20, R @ xf((s * .076, .002, 0)), DB); lathe(r, [(.0150, .0045), (.0150, .0062), (.0140, .0070)], 20, R @ xf((s * .076, .002, 0)), 'chrome')
    for i in range(5): rbox(r, (-.036 + i * .018, -.0155, .007), (.0150, .0085, .006), .0015, 1, R, DB)
    rbox(r, (0, .006, .0052), (.102, .0125, .001), .0004, 1, R, 'black_void'); return r
GB = .240, .690                                                # glovebox, left and right edge
def glovebox():
    m = MB(); X = L_(*GB, 10); f = lambda z, o: np.stack([X, yb(X, z) - o, 0 * X + z], 1); a, b = .9985, 1.1165; sheet(m, rows(f(a, -.010), f(a, .004), f(a + .003, .0075), f(b - .003, .0075), f(b, .004), f(b, -.010)), -Y_, 0, DA, 34); sheet(m, rows(f(a + .004, .001), f(b - .004, .001)), Y_, 0, DB)
    for x, d in ((GB[0], -1), (GB[1], 1)): y = lambda z, o: float(yb(x, z)) - o; plate(m, A([(y(a, -.010), a), (y(a, .004), a), (y(a + .003, .0075), a + .003), (y(b - .003, .0075), b - .003), (y(b, .004), b), (y(b, -.010), b)]), .0012, (), np.array([[0, 0, d, x - d * .0012], [1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 0, 1.]]), .0003, DA, True); plate(m, A([(y(a, -.002), a + .004), (y(b, -.004), b - .010), (y(b, -.055), b - .045), (y(a, -.070), a + .006)]), .0025, (), np.array([[0, 0, 1, x - d * .008], [1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 0, 1.]]), .0005, DB, True)
    sheet(m, rows(np.stack([X, yb(X, a) + .002, 0 * X + a + .005], 1), np.stack([X, yb(X, a) + .070, 0 * X + a + .007], 1)), Z_, .002, DB); xm = .335; M = on_band(xm, 1.092, .0075); lathe(m, [(.0135, 0), (.0135, .004), (.0115, .009), (0, .010)], 20, M, 'chrome'); rbox(m, (0, 0, .0105), (.0020, .010, .001), .0003, 1, M, 'black_void'); return m, V(sum(GB) / 2, float(yb(sum(GB) / 2, a)) + .001, a + .001)
def hole():
    m = MB(); X = L_(GB[0] + .004, GB[1] - .004, 8); f = lambda z: np.stack([X, yb(X, z) - .0006, 0 * X + z], 1); sheet(m, rows(f(1.003), f(1.112)), -Y_, 0, 'black_void'); return m
CLM = on_band(DX, 1.0575, .0012); CL = CLM[:3, 3]
DIAL = dict(speed=(0, 0, .0440), fuel=(-.1220, 0, .0370), temp=(.1220, 0, .0370)); LAMP_AT = dict(oil=(-.0645, .0330), battery=(-.0645, 0), temp=(-.0645, -.0330), brake=(.0645, .0330), high_beam=(.0645, 0), indicator=(.0645, -.0330)); PANEL = .384, .1240
def cluster():
    m = MB(); a, b = PANEL[0] / 2, PANEL[1] / 2; pl = rpoly([(-a, -b, .016), (a, -b, .016), (a, b, .016), (-a, b, .016)], .04); plate(m, pl, .0016, (), CLM, .0002, 'face_gauges', False); uvfit_(m, PANEL[0], PANEL[1])
    o = offset2(ccw(pl), -.0055); sweep(m, app(CLM, np.column_stack([o, 0 * o[:, 0]])), rpoly([(-.0060, 0), (.0060, 0), (.0060, .010, .003), (-.0060, .014, .003)], .1, arc=3), CLM[:3, 2], True, mat=DG, ang=40); o = offset2(ccw(pl), -.0125); sweep(m, app(CLM, np.column_stack([o, 0 * o[:, 0]])), [(-.0018, 0), (.0018, 0), (.0010, .0060), (-.0010, .0060)], CLM[:3, 2], True, mat='chrome')
    for x, y, r in DIAL.values(): lathe(m, [(r + .0030, .0010), (r + .0028, .0052), (r + .0012, .0066), (r - .0006, .0050), (r - .0008, .0010)], 40, CLM @ xf((x, y, 0)), 'chrome', ang=50)
    L = {}
    for k, (x, y) in LAMP_AT.items(): q = MB(); rbox(q, (x, y, .0020), (.0165, .0100, .002), .0008, 1, CLM, 'lamp_' + ('red' if k in ('oil', 'battery', 'temp', 'brake') else 'blue' if k == 'high_beam' else 'green')); L[k] = (q, app(CLM, [(x, y, 0)])[0])
    c = MB(); panel(c, Flat(CLM @ xf((0, 0, .0095))), offset2(ccw(pl), .0008), cell=.12, e=edge(gap=0, r=.0008, fold=.001, seg=1), mat='glass_gauges'); return m, L, c
WC = V(*WHEEL_AT); WA = unit(V(*WHEEL_AXIS)); WM_ = xf(WC, WA, (1, 0, 0)); WR_ = .195
def wheel():
    """Thin rim, two wide spokes that hang down a little, a padded bar with the anvil."""
    m = MB(); M = WM_; t = np.arange(56) / 56 * 2 * np.pi; k = 1 + .05 * np.cos(t * 28); sweep(m, app(M, np.stack([WR_ * np.cos(t), WR_ * np.sin(t), 0 * t], 1)), [(.0112 * math.cos(a), .0125 * math.sin(a)) for a in np.arange(9) / 9 * 2 * np.pi], M[:3, 2], True, mat='plastic_steering', ang=60)
    for s in (-1, 1):
        P = smooth_path([(s * .045, -.012, -.030), (s * .095, -.022, -.024), (s * .145, -.040, -.012), (s * (WR_ - .004) * math.cos(.30), -(WR_ - .004) * math.sin(.30), -.001)], n=9); sweep(m, app(M, P), rpoly([(-.027, -.0050, .004), (.027, -.0050, .004), (.027, .0050, .004), (-.027, .0050, .004)], .1, arc=2), M[:3, 2], mat='plastic_steering', scale=np.stack([np.interp(L_(0, 1, 9), [0, .5, 1], [1.1, .80, .95]), L_(1.1, .8, 9)], 1))
        sweep(m, app(M, P[2:-1] + V(0, 0, .0052)), [(-.0075, 0), (.0075, 0), (.0065, .0012), (-.0065, .0012)], M[:3, 2], mat='alloy_dull')
    rbox(m, (0, -.014, -.022), (.196, .066, .034), .013, 3, M, 'plastic_steering', taper=lambda P: P + np.stack([0 * P[:, 0], -.10 * np.abs(P[:, 0]), .008 * (1 - (P[:, 0] / .098) ** 2) * (P[:, 2] > 0)], 1)); lathe(m, [(.026, -.105), (.028, -.050), (.036, -.036)], 20, M, DB); m.join(anvil(M @ xf((0, -.013, .0022)), .030)); return m
def column():
    m = MB(); M = WM_; rbox(m, (0, -.004, -.145), (.082, .086, .160), .018, 3, M, DA); rbox(m, (0, -.030, -.160), (.056, .044, .120), .010, 2, M, DA); lathe(m, [(.024, -.22), (.024, -.555), (0, -.555)][::-1], 14, M, BL)
    j = app(M, [(0, 0, -.60)])[0]; tube(m, app(M, [(0, 0, -.55), (0, 0, -.60)]), .0095, 8, 'steel_bare'); e = V(*FRAME['box']) + V(0, -.040, .020) + unit(V(-.05, -.42, .52)) * .095; tube(m, [j, e], .0095, 8, 'steel_bare'); lathe(m, [(0, -.018), (.017, -.018), (.017, .018), (0, .018)], 10, xf(j, e - j), 'cast_iron'); lathe(m, [(0, -.018), (.017, -.018), (.017, .018), (0, .018)], 10, xf(e, e - j), 'cast_iron')
    y = 0; q = app(M, [(0, 0, -t_) for t_ in L_(.3, .7, 200)]); i = int(np.argmin(np.abs(q[:, 2] - floor_z(q[:, 0], q[:, 1])))); n = unit(V(0, -.643, .766)); F_ = xf(q[i] + n * .010, n, (1, 0, 0)); plate(m, rpoly([(-.058, -.075, .015), (.058, -.075, .015), (.058, .075, .015), (-.058, .075, .015)], .1), .0025, (), F_, .0008, BL); lathe(m, [(.046, .002), (.046, .008), (.036, .016), (.030, .020), (.026, .034), (.024, .036)], 20, xf(q[i] + n * .010, WA, (1, 0, 0)), 'rubber'); [hexhead(m, F_ @ xf((u, v, .0025)), .010, .005, ZN, True) for u in (-.046, .046) for v in (-.062, .062)]
    st = {}
    for s, nm in ((-1, 'stalk_l'), (1, 'stalk_r')): q = MB(); P = smooth_path([(s * .038, .010, -.105), (s * .085, .016, -.098), (s * .150, .024, -.085)], n=8); tube(q, app(M, P), [.0042, .0044, .0050, .0055], 10, 'chrome'); T = P[-1] - P[-2]; K = xf(app(M, [P[-1]])[0], M[:3, :3] @ unit(T)); lathe(q, [(.0060, -.004), (.0080, .002), (.0080, .020), (.0060, .024), (0, .0245)], 14, K, DB); st[nm] = (q, app(M, [P[0]])[0])
    k = xf(app(M, [(.041, -.022, -.150)])[0], unit(M[:3, :3] @ V(1, 0, .55)), WA); lathe(m, [(.0185, -.03), (.0185, .012), (.0165, .015), (.0125, .015)], 20, k, DB); b = MB(); lathe(b, [(.0125, .013), (.0125, .0165), (.0110, .0180), (0, .0180)], 20, k, ZN); rbox(b, (0, 0, .0183), (.0018, .0090, .0010), .0003, 1, k, 'black_void'); return m, st, b, k
def pedals():
    """Clutch and brake hanging from one bracket, throttle beside the tunnel, parking brake far left."""
    o = {}; zt = 1.045
    for nm, x, w in (('pedal_clutch', -.520, .062), ('pedal_brake', -.395, .078)):
        m = MB(); top = V(x, 1.040, zt); pad = V(x, .880, .800); sweep(m, smooth_path([top, V(x, 1.020, .96), V(x, .965, .87), pad + V(0, .022, .012)], n=9), [(-.004, -.013), (.004, -.013), (.004, .013), (-.004, .013)], X_, mat=BL); M = xf(pad, unit(V(0, -.80, .60)), (1, 0, 0)); rbox(m, (0, 0, 0), (w, .056, .006), .002, 1, M, BL); rbox(m, (0, 0, .0058), (w + .005, .061, .010), .003, 2, M, 'rubber_pedal'); [rbox(m, (0, v, .0115), (w - .012, .0042, .0035), .001, 1, M, 'rubber_pedal') for v in L_(-.021, .021, 5)]; lathe(m, [(0, -.018), (.012, -.018), (.012, .018), (0, .018)], 14, xf(top, X_), BL); o[nm] = (m, top)
    x = -.262; m = MB(); top = V(x, 1.090, .950); tube(m, smooth_path([top, V(x, 1.060, .90), V(x - .004, 1.000, .850), V(x - .004, .962, .815)], n=8), .0050, 8, BL); M = xf(V(x - .004, .940, .775), unit(V(0, -.80, .60)), (1, 0, 0)); rbox(m, (0, 0, .003), (.054, .125, .009), .003, 2, M, 'rubber_pedal'); [rbox(m, (0, v, .0080), (.042, .0038, .0022), .0006, 1, M, 'rubber_pedal') for v in L_(-.050, .050, 10)]; o['pedal_throttle'] = (m, top)
    h = MB(); hp = V(-.745, 1.010, 1.000); sweep(h, smooth_path([hp, hp + V(0, -.020, -.07), hp + V(.004, -.075, -.135), hp + V(.010, -.115, -.150)], n=9), [(-.004, -.012), (.004, -.012), (.004, .012), (-.004, .012)], X_, mat=BL); M = xf(hp + V(.010, -.125, -.152), unit(V(0, -.75, .66)), (1, 0, 0)); rbox(h, (0, 0, .004), (.070, .038, .010), .003, 2, M, 'rubber_pedal'); lathe(h, [(0, -.014), (.012, -.014), (.012, .014), (0, .014)], 14, xf(hp, X_), BL)
    b = MB(); rbox(b, (-.458, 1.055, zt + .002), (.225, .100, .062), .005, 1, None, BL); rbox(b, (-.458, FIRE - .022, .985), (.150, .012, .170), .004, 1, None, BL); rbox(b, (-.755, 1.040, 1.000), (.020, .150, .110), .004, 1, None, BL); rbox(b, (x, 1.120, .955), (.040, .060, .040), .004, 1, None, BL); return o, b, h, hp
def lever():
    """Long bent lever out of the tunnel, with a boot and a bezel on the rubber."""
    p = V(LEVER[0], LEVER[1], LEVER[2] + .030); g = MB(); q = smooth_path([p, p + V(0, -.020, .060), p + V(0, -.120, .115), p + V(-.004, -.290, .190), p + V(-.006, -.335, .270), p + V(-.006, -.345, .330)], n=18); tube(g, q, .0068, 10, 'chrome'); K = xf(q[-1], q[-1] - q[-2]); lathe(g, [(.0085, -.016), (.013, -.008), (.0190, .006), (.0228, .020), (.0215, .034), (.0145, .043), (0, .0455)], 22, K, DB); lathe(g, [(.0142, .0434), (.0135, .0444), (0, .0460)], 18, K, 'face_knob'); u = g.p[-1]; L = app(np.linalg.inv(K), u['P'])[u['F']]; u['UV'] = L[..., :2] / .029 + .5
    zt = float(floor_z(0., p[1])) + .012; n = unit(V(0, -.18, 1)); c = V(0, p[1] - .004, zt); B_ = xf(c, n); d = q[3] - c; k = [(.066, 0, 0), (.060, .012, .02), (.047, .018, .08), (.050, .026, .16), (.036, .034, .28), (.038, .042, .38), (.024, .052, .52), (.025, .060, .62), (.013, .074, .85), (.0085, .082, 1)]; a = np.arange(22) / 22 * 2 * np.pi; G = np.stack([c + V(0, d[1], 0) * t * .55 + np.stack([r * np.cos(a), r * np.sin(a), 0 * a + z], 1) @ B_[:3, :3].T for r, z, t in k]); sheet(g, G, ('from', c + V(0, -.02, .03)), 0, 'rubber', 50, cv=True)
    bz = MB(); o = circle2((0, 0), .086, 30); plate(bz, o, .005, [circle2((0, 0), .062, 24)], xf(c - n * .003, n), .0020, BL, False); [hexhead(bz, xf(c - n * .003, n) @ xf((.074 * math.cos(t), .074 * math.sin(t), .005)), .009, .004, ZN, False) for t in (.8, 2.35, 3.93, 5.5)]; return g, p, bz
def bench(x0, x1, n):
    """One part of the split bench: cushion on a steel box, back leaning on the wall behind it."""
    m = MB(); xc, w = (x0 + x1) / 2, (x1 - x0) / 2; k = w - .075; s_ = L_(-k, k, n + 1); us = np.unique(np.round(np.r_[np.concatenate([[s - .011, s - .004, s + .004, s + .011] for s in s_]), (s_[1:] + s_[:-1]) / 2, -w + .03, w - .03], 4)); mt = lambda c: np.where(np.abs(c[:, 0]) < k, FA, VI); bol = lambda x: .014 * sstep((np.abs(x) - k) / .035)
    M = xf((xc, .105, .765), unit(V(0, -.055, 1)), (1, 0, 0)); h = lambda ab: .072 + pleats(ab[:, 0], k, n, .010) * (1 - sstep((ab[:, 1] - .165) / .012)) + bol(ab[:, 0]) - .036 * sstep((ab[:, 1] - .17) / .10) + .008 * np.cos(ab[:, 1] * 7) - .007 * (1 - sstep((np.abs(ab[:, 1] - .170) - .003) / .008)) * (np.abs(ab[:, 0]) < k); m.join(soft(M, rpoly([(-w, -.255, .03), (w, -.255, .03), (w, .262, .055), (-w, .262, .055)], .04), h, .052, us, np.r_[-.20, -.13, -.06, .01, .08, .135, .155, .164, .170, .176, .185, .205, .225], mt, r=.026))
    B = xf((xc, -.140, .792), unit(V(0, .98, .20)), (1, 0, 0)); B[:3, :3] = B[:3, :3] if B[2, 1] > 0 else B[:3, :3] @ np.diag([-1, -1, 1.]); ht = .520; hb = lambda ab: .050 + pleats(ab[:, 0], k, n, .010) * (1 - sstep((ab[:, 1] - .395) / .012)) + bol(ab[:, 0]) + .012 * np.exp(-((ab[:, 1] - .17) / .11) ** 2) - .007 * (1 - sstep((np.abs(ab[:, 1] - .400) - .003) / .008)) * (np.abs(ab[:, 0]) < k); m.join(soft(B, rpoly([(-w, 0, .03), (w, 0, .03), (w, ht, .050), (-w, ht, .050)], .04), hb, .042, us, np.r_[.05, .11, .17, .23, .29, .345, .385, .394, .400, .406, .415, .44, .475], mt, r=.026))
    b0, b1 = x0 + .030, x1 - .030; rbox(m, (xc, .095, .672), (b1 - b0, .430, .078), .006, 1, None, BL)                          # seat box and runners
    for x in (b0 + .055, b1 - .055): rbox(m, (x, .095, FLO + .013), (.044, .500, .018), .003, 1, None, BL)
    for x in (x0 + .012, x1 - .012): rbox(m, (x, -.150, .775), (.016, .085, .085), .006, 2, None, DB)
    tube(m, [V(xc - .16, .320, .665), V(xc - .16, .372, .672), V(xc + .16, .372, .672), V(xc + .16, .320, .665)], .0055, 8, BL, ds=.03); return m
SEATS = dict(l=(-.800, .128, 7), r=(.142, .800, 5))
def seat_bolts(k): x0, x1, _ = SEATS[k]; return [V(x, y, FLO + .022) for x in (x0 + .085, x1 - .085) for y in (.325, -.135)]
def belts():
    """Right side: guide on the corner post, reel on the floor behind the seat, tongue, buckle in the split of the bench."""
    m = MB(); wall = lambda y, z: float(smooth_side(YE, z)) - .0900 - (.022 if z > 1.2 else 0); pr = [(-.0235, -.0006), (.0235, -.0006), (.0235, .0006), (-.0235, .0006)]; y = -.245; top = V(wall(y, 1.50) - .006, y, 1.500); M = xf(top, unit(V(-1, 0, -.28)), Y_); plate(m, rpoly([(-.034, -.022, .010), (.034, -.022, .010), (.026, .030, .012), (-.026, .030, .012)], .1), .006, [rpoly([(-.026, -.014, .003), (.026, -.014, .003), (.026, -.007, .003), (-.026, -.007, .003)], .1)], M @ xf((0, 0, .004)), .0015, DB); hexhead(m, M @ xf((0, .012, .010)), .017, .006, 'chrome', False)
    P = [top + V(-.012, 0, -.012), V(wall(y, 1.2) - .012, y, 1.18), V(.878, y, .95), V(.850, y - .02, .720)]; sweep(m, smooth_path(P, n=12), pr, X_, mat='webbing'); rbox(m, (.838, y - .02, .675), (.050, .078, .100), .006, 2, None, DB); tg = V(.876, y, .985); T = xf(tg, (-1, 0, 0), Y_); plate(m, rpoly([(-.030, -.012, .005), (.030, -.012, .005), (.030, .016, .006), (-.030, .016, .006)], .1), .005, (), T, .0015, DB); plate(m, rpoly([(-.011, -.040, .003), (.011, -.040, .003), (.011, -.010), (-.011, -.010)], .1), .0025, [rpoly([(-.006, -.033, .001), (.006, -.033, .001), (.006, -.027, .001), (-.006, -.027, .001)], .1)], T @ xf((0, 0, .001)), .0005, 'chrome')
    sweep(m, smooth_path([tg + V(-.004, .004, -.012), V(.868, y + .02, .84), V(.838, y + .06, .660)], n=8), pr, X_, mat='webbing'); hexhead(m, xf((.838, y + .06, .650), (0, 0, 1)), .017, .008, 'chrome', True); return m
def buckles():
    m = MB()
    for x, c in ((.110, -.40), (.160, .47)): sweep(m, smooth_path([V(.135, -.150, .800), V((x + .135) / 2, -.110, .840), V(x, -.075, .872)], n=6), [(-.011, -.003), (.011, -.003), (.011, .003), (-.011, .003)], X_, mat=DB); K = xf(V(x, -.050, .892), unit(V(0, .75, .66)), Y_); rbox(m, (0, 0, 0), (.020, .046, .066), .005, 2, xf(V(x, -.050, .892), unit(V(0, .75, .66)), (1, 0, 0)), DB); rbox(m, (0, 0, .034), (.012, .028, .008), .002, 1, xf(V(x, -.050, .892), unit(V(0, .75, .66)), (1, 0, 0)), 'cable_red')
    return m
HP, HQ0, HQ1 = .640, -.262, .652                               # headliner: half width, rear and front edge in the roof chart
def lining():
    m = MB(); C = Rev(ROOFC, .028); q = L_(HQ0, HQ1, 15); x = L_(HP, -HP, 18)[1:-1]; o = np.vstack([np.stack([0 * q + HP, q], 1), np.stack([x, HQ1 + .026 * (1 - (x / HP) ** 2)], 1), np.stack([0 * q - HP, q[::-1]], 1), np.stack([-x, 0 * x + HQ0], 1)]); seam = lambda ab: -.005 * sum(1 - sstep((np.abs(ab[:, 1] - c) - .001) / .012) for c in (-.03, .21, .45)); L = Func(lambda ab: C(ab)[0] - C(ab)[1] * seam(ab)[:, None] * -1, 1); _, N = L(np.array([[0., .1]])); L.sign = 1 if N[0][2] < 0 else -1
    panel(m, L, o, us=L_(-.60, .60, 13), vs=np.r_[-.22, -.13, -.045, -.03, -.015, .08, .195, .21, .225, .33, .435, .45, .465, .56, .62], e=edge(gap=0, r=.006, fold=.010), mat='headliner')
    # from the headliner down to the windshield, the doors and the back wall
    e = lambda p, q: C(np.column_stack([np.broadcast_to(p, np.shape(q)), q]))[0]; xg = L_(-.66, .66, 21); zg = 1.6605 + .0150 * (1 - (xg / .69) ** 2); g, N = SCREEN(np.stack([xg, zg], 1), -.012); P = C(np.stack([np.clip(xg, -HP, HP), HQ1 + .026 * (1 - (np.clip(xg, -HP, HP) / HP) ** 2) - .013], 1))[0]; sheet(m, rows(g, g + V(0, -.012, -.004), lerp(g, P, .55) + V(0, -.004, -.010), P + V(0, 0, -.002)), V(0, -.5, -1), 0, 'headliner', 60)
    for s in (-1, 1): y = L_(PILLAR + .010, CB(.66, 1.650) + .014, 20); zt = A([float(RAIL_ROOF(min(v, .72))) - .0445 for v in y]); xb = smooth_side(y, zt) - .0765; P = e(HP - .013, np.clip(y, HQ0, HQ1)); P[:, 1] = y; sheet(m, rows(*[np.stack([s * a[:, 0], a[:, 1], a[:, 2]], 1) for a in (np.stack([xb, y, zt], 1), np.stack([xb - .010, y, zt + .001], 1), np.stack([xb - .018, y, zt + .009], 1), P + V(0, 0, -.002))]), V(-s, 0, -.8), 0, 'headliner', 60)
    xk = L_(-.72, .72, 19); b = np.stack([xk, CB(xk, 1.650) + .026, 0 * xk + 1.650], 1); P = C(np.stack([np.clip(xk, -HP, HP), 0 * xk + HQ0 + .014], 1))[0]; sheet(m, rows(b, b + V(0, .010, .002), lerp(b, P, .55) + V(0, .008, -.004), P + V(0, 0, -.002)), V(0, .6, -1), 0, 'headliner', 60)
    for s in (-1, 1): z = 1.6605; a = V(s * .66, float(C(np.array([[s * .636, HQ1 - .02]]))[0][0, 1]), 1.668)
    v = MB()
    for s in (-1, 1): c = V(s * .345, .640, 1.655); M = xf(c, unit(V(0, -.40, -1)), (1, 0, 0)); v.join(soft(M, rpoly([(-.225, -.075, .02), (.225, -.075, .02), (.225, .065, .03), (-.225, .065, .03)], .05), lambda ab: .006 + 0 * ab[:, 0], .008, None, None, lambda c: np.full(len(c), 'headliner'), bulge=.002, r=.006, pipe=0, side='headliner')); tube(v, app(M, [(s * .22, .058, -.002), (s * .245, .060, -.012)]), .005, 8, DB); tube(v, app(M, [(-s * .23, .058, -.002), (-s * .200, .058, -.002)]), .005, 8, DB)
    P, N = SCREEN(np.array([[0, 1.575]]), -.011); r = MB(); a = P[0]; lathe(r, [(.017, 0), (.017, .004), (.012, .008), (0, .008)], 16, xf(a, -N[0]), DB); c = a + V(0, -.080, -.040); tube(r, [a - N[0] * .004, a + V(0, -.044, -.015), c + V(0, .010, .004)], .0055, 8, DB, ds=.012); d = unit(V(-.26, -1, -.07)); M = xf(c, d, (1, 0, 0)); o = rpoly([(-.125, -.030, .020), (.125, -.030, .020), (.125, .030, .020), (-.125, .030, .020)], .04); plate(r, o, .016, (), M @ xf((0, 0, -.014)), .005, DB); g = MB(); plate(g, offset2(ccw(o), .0045), .0006, (), M @ xf((0, 0, .002)), .0001, 'mirror', False)
    P, N = C(np.array([[0, .06]])); D = xf(P[0], N[0], (1, 0, 0)); rbox(r, (0, 0, .006), (.120, .062, .012), .004, 2, D, 'plastic_ivory'); l = MB(); rbox(l, (0, 0, .012), (.098, .044, .014), .006, 2, D, 'lens_milk'); return m, v, r, g, l
def pillars():
    """Covers inside: A pillar, corner behind the door. Right side."""
    m = MB(); n = 14; z = L_(1.196, 1.652, n); a, _ = SCREEN(np.stack([XS(z) - .02 * sstep((z - 1.62) / .06) - .017, z], 1), -.013); d = ccw(door_loop(.03)); nn = normals2(d); k = (d[:, 1] > 1.185) & (d[:, 0] > PILLAR - .03); q = d[k]; o = np.argsort(q[:, 1]); q = q[o] + nn[k][o] * .0160; zq = L_(q[0, 1], q[-1, 1], n); q = np.stack([np.interp(zq, q[:, 1], q[:, 0]), zq], 1); b = np.column_stack([smooth_side(q[:, 0], q[:, 1]) - .076, q]); mid = (a + b) / 2 + V(-.024, -.018, -.006)
    sheet(m, rows(a + V(.004, .002, 0), a + V(-.003, -.010, -.002), lerp(a, mid, .6) + V(-.006, -.006, 0), mid, lerp(b, mid, .5) + V(-.010, .001, 0), b + V(-.009, .001, 0), b + V(-.002, .002, 0)), V(-1, -1, -.2), 0, 'plastic_trim', 50)
    z = L_(1.165, 1.654, 12); s = smooth_side(YE, z); c0 = np.stack([s - .078, 0 * z + YE + .0150, z], 1); y1 = CB(s - .16, z) + .030; c3 = np.stack([s - .175, y1 - .001, z], 1); sheet(m, rows(np.stack([s - .067, 0 * z + YE + .0165, z], 1), c0, np.stack([s - .090, 0 * z + YE + .013, z], 1), np.stack([s - .098, 0 * z + YE + .002, z], 1), np.stack([s - .104, lerp(YE, y1, .55), z], 1), np.stack([s - .122, y1 + .045, z], 1), np.stack([s - .150, y1 + .014, z], 1), c3), V(-1, .4, 0), 0, 'plastic_trim', 50); i = 0; q = rows(np.stack([s[:1].repeat(5) - .100, L_(YE + .004, y1[0] + .02, 5), 0 * L_(0, 1, 5) + 1.166], 1), np.stack([s[:1].repeat(5) - .078, L_(YE + .004, y1[0] + .02, 5), 0 * L_(0, 1, 5) + 1.164], 1)); sheet(m, q, -Z_, 0, 'plastic_trim'); return m
def sill_trim():
    """Ribbed bright strip on the edge of the floor. Right side."""
    m = MB(); y = L_(YE + .035, .835, 12); o = np.ones_like(y); G = rows(*[np.stack([o * x, y, o * z], 1) for x, z in ((.8545, .596), (.8545, .6315), (.8520, .6345), (.846, .6348), (.843, .6335), (.838, .6335), (.835, .6350), (.829, .6350), (.826, .6335), (.820, .6335), (.817, .6345), (.810, .6320))]); sheet(m, G, V(1, 0, 1), 0, 'alloy_dull', 30); return m
def heater_core():
    m = MB(); c = V(.330, 1.060, .955); rbox(m, c, (.250, .150, .190), .014, 2, None, 'plastic_black'); rbox(m, c + V(0, -.004, .012), (.260, .130, .012), .003, 1, None, 'plastic_black'); rbox(m, c + V(-.110, -.020, -.030), (.120, .090, .090), .010, 2, None, 'plastic_black')
    for x, z in ((.300, 1.010), (.352, .985)): tube(m, [V(x, 1.10, z), V(x, FIRE + .034, z)], .0085, 9, 'alloy_dull')
    return m, c
def make():
    return dict(mat=mat_(), dash=dash(), hole=hole(), radio=radio(), glove=glovebox(), cl=cluster(), nl=needle(.036), ns=needle(.027, .0020, .006), wheel=wheel(), col=column(), ped=pedals(), lev=lever(), sl=bench(*SEATS['l']), sr=bench(*SEATS['r']), belt=belts(), buck=buckles(), lin=lining(), pil=pillars(), sill=sill_trim(), card=card(), heat=heater_core())
def split_speaker(m):
    """-> door card without its loudspeaker, loudspeaker, its middle. On the card the thinning would leave it with ten corners."""
    c = A([CC_.DR.y(.420), CC_.DR.z(.435)]); sp, cd = MB(), MB()
    for q in m.p: yz = q['P'][:, 1:]; (sp if np.abs(yz - yz.mean(0)).max() < .078 and np.abs(yz - c).max() < .078 else cd).p.append(q)
    assert len(sp.p) > 3; return cd, sp, np.vstack([q['P'] for q in sp.p]).mean(0)
def build(s, B):
    o = B.cached('cabin', make, 'common_cabin', 'common_inner', 'pico_dash', 'hauler_kin', 'hauler_inner', 'hauler_dash'); f = V(-1, 1, 1); L = lambda m: m.mirrored(); two = lambda k: MB().join(o[k]).join(L(o[k])); h = s.h; scr = lambda *a, **k: B.screw(s, *a, **k)
    s.add('carpet', o['mat']); s.add('dashboard', MB().join(o['dash']).join(o['hole'])); s.add('hinge_glovebox', *o['glove']); s.add('radio', o['radio'], RADIO_M[:3, 3]); m, lamps, gl = o['cl']; s.add('cluster', m, CL); s.add('glass_gauges', gl, CL, 'cluster')
    for k, (x, c) in lamps.items(): s.add('light_warn_' + k, x, c, 'cluster')
    for n, m, a in (('speed', o['nl'], 128), ('temp', o['ns'], 120), ('fuel', o['ns'], 120)): x, y, _ = DIAL[n]; R = np.eye(4); c, q = math.cos(math.radians(a)), math.sin(math.radians(a)); R[:2, :2] = [[c, -q], [q, c]]; M = CLM @ xf((x, y, .0026)) @ R; s.add('needle_' + n, m.moved(M), None, 'cluster', M @ np.array([[1, 0, 0, 0], [0, 0, 1, 0], [0, -1, 0, 0], [0, 0, 0, 1.]]))
    s.add('part_steering_wheel', o['wheel'], None, None, WM_); m, st, b, k = o['col']; s.add('steering_column', m, WC - WA * .14); [s.add(n, *q) for n, q in st.items()]; s.add('ignition_barrel', b, None, None, k); s.add('ignition_key', key(k), None, 'ignition_barrel', k); ped, br, hb, hp = o['ped']; s.add('pedal_box', br); [s.add(n, *q) for n, q in ped.items()]; s.add('handbrake', hb, hp); g, gp, bz = o['lev']; s.add('gear_lever', g, gp); s.add('console', bz)
    for k in 'lr': x0, x1, _ = SEATS[k]; s.add('part_seat_' + k, o['s' + k], ((x0 + x1) / 2, .10, FLO + .02)); [scr(f'seat_{k}_{i+1}', 17, 10, 26, p, Z_) for i, p in enumerate(seat_bolts(k))]
    s.add('belts', two('belt').join(o['buck'])); m, v, r, g, l = o['lin']; s.add('headliner', m); s.add('visors', v); s.add('cabin_fittings', r); s.add('mirror_glass_inside', g); s.add('light_dome', l, (0, .06, 1.71)); s.add('part_heater_core', *o['heat']); s.add('trim_pillars', two('pil')); s.add('trim_sills', two('sill')); m, lv, H_, wd, W_, kn, P = o['card']; cd, sp, sc = split_speaker(m)
    for S_, F_ in (('r', lambda m: m), ('l', L)): k = f if S_ == 'l' else V(1, 1, 1); dh = h['door'] * k; D = 'hinge_door_' + S_; s.add('door_card_' + S_, F_(cd), dh, D); s.add('speaker_' + S_, F_(sp), sc * k, D); s.add('door_pull_' + S_, F_(lv), H_[:3, 3] * k, D); s.add('winder_' + S_, F_(wd), W_[:3, 3] * k, D); s.add('lock_knob_' + S_, F_(kn), P * k, D)
