"""Inside of the Brute: four round dials in deep tubes, a wheel with drilled spokes, two bucket seats in stitched vinyl, a console with a short lever, a bench behind for people without legs.
Radio, vents and stalks are the Hauler's: the same maker, the same shelf of parts."""
import hauler_dash as DASH_
import common_cabin as K
import common_trunk as T
from common_cabin import soft, pleats, uvfit_, key, copy_
from pico_dash import needle
from brute_inner import FLO, HALF, FIRE, ZSH, XI, RB, DI, YH, SEAT, PAN, side_ch, floor_z, floor_xy, L_
from hauler_bay import mv
from hauler_kin import word, anvil
from car import *
from kit import *
DA, DB, FA, VI, CA, DT, BL, ZN, AL = 'plastic_dash', 'plastic_dash_dark', 'fabric_seat', 'vinyl', 'carpet', 'plastic_dash_top', 'steel_black', 'steel_zinc', 'alloy_dull'; X_, Y_, Z_ = V(1, 0, 0), V(0, 1, 0), V(0, 0, 1)
HX_ = .752                                                     # half width of the dashboard
cv = lambda x: -.020 * (np.asarray(x, float) / HX_) ** 2; ZB = .764, .884; yb = lambda x, z: .600 + cv(x) + (z - .775) * .10       # the bright band: lower and upper edge, where it stands
def on_band(x, z, d=0):
    e = 1e-3; a = V(2 * e, float(yb(x + e, z) - yb(x - e, z)), 0); n = unit(np.cross(a, V(0, .100, 1))); n = n if n[1] < 0 else -n; return xf(V(x, float(yb(x, z)), z) + n * d, n, X_)
XC = .025                                                      # middle of radio and heater
CLM = xf(V(DX, .545, .868), unit(V(0, -1, .20)), X_); CL = CLM[:3, 3]; RADIO_M = on_band(XC, .8500, .001)
for k, v in dict(on_band=on_band, yb=yb, CLM=CLM, CL=CL, RADIO_M=RADIO_M).items(): setattr(DASH_, k, v)
WC, WA, WM_ = DASH_.WC, DASH_.WA, DASH_.WM_
def carpet():
    """Cut pile from the heel board up the bulkhead, over the tunnel; rubber mats under the feet."""
    m = MB(); Y = np.unique(np.round(np.r_[YH - .004, YH + .012, L_(-.58, .4, 13), .46, .52, L_(.545, .620, 5), L_(.66, .84, 5)], 4)); xx, yy = floor_xy(Y, half=HALF + .004); z = floor_z(xx, yy) ; e_ = 1e-3; n_ = unit(np.stack([-(floor_z(xx + e_, yy) - floor_z(xx - e_, yy)) / (2 * e_), -(floor_z(xx, yy + e_) - floor_z(xx, yy - e_)) / (2 * e_), np.ones_like(z)], 2)); G = np.stack([xx, yy, z], 2) + n_ * (.0105 + .0012 * np.sin(xx * 23 + yy * 11) * np.sin(yy * 17))[..., None]; dn = V(0, 0, .016); sheet(m, np.concatenate([G[:1] - dn, G, G[-1:] - dn]), Z_, 0, CA, 70)          # off the metal at right angles: on the flank of the tunnel straight up would be nothing
    x = L_(-HALF - .004, HALF + .004, 31); q = np.interp(x, G[:, -1, 0], G[:, -1, 2]); sheet(m, rows(np.stack([x, 0 * x + .838, q - .004], 1), np.stack([x, 0 * x + FIRE - .016, q + .020], 1), np.stack([x, 0 * x + FIRE - .014, 0 * x + .72], 1), np.stack([x, 0 * x + FIRE - .012, 0 * x + ZSH - .010], 1)), -Y_, 0, CA, 60)
    x = np.r_[-.835, -.78, G[:, 0, 0], .78, .835]; q = np.interp(x, G[:, 0, 0], G[:, 0, 2]); sheet(m, rows(np.stack([x, 0 * x + YH + .010, q - .002], 1), np.stack([x, 0 * x + YH + .004, np.maximum(q + .010, .40)], 1), np.stack([x, 0 * x - .650, np.maximum(q + .012, .478)], 1), np.stack([x, 0 * x - .800, 0 * x + .490], 1)), V(0, 1, .2), 0, CA, 60)
    y = np.unique(np.round(np.r_[L_(YH + .004, .52, 10), L_(.545, .620, 5), L_(.66, YD + .008, 5)], 4)); o = np.ones_like(y); xi = smooth_side(y, o * SILL) - .0775; zt = floor_z(o * HALF - .004, y)          # turned up at the side, over the painted step between sill and floor
    for s in (-1, 1): sheet(m, rows(*[np.stack([s * a, y, b], 1) for a, b in ((xi - .036, o * (FLO + .010)), (xi - .048, o * (FLO + .0125)), (o * HALF - .010, zt + .0130), (o * HALF - .024, zt + .0118))]), V(-s * .4, 0, 1), 0, CA, 60)
    for s in (-1, 1):
        for y0, y1, w in ((.180, .520, .165), (-.560, -.330, .165)):
            c = s * .440; o = rpoly([(c - w, y0, .03), (c + w, y0, .03), (c + w, y1, .03), (c - w, y1, .03)], .06); F = Func(lambda ab: np.column_stack([ab, 0 * ab[:, 0] + FLO + .0225]), 1); panel(m, F, o, us=L_(c - w + .03, c + w - .03, 4), cell=.12, e=edge(gap=0, r=.002, fold=.006), mat='rubber_mat')
            for q in np.arange(c - w + .025, c + w - .02, .0228): sweep(m, [(q, y0 + .025, FLO + .0223), (q, y1 - .025, FLO + .0223)], [(-.0050, 0), (.0050, 0), (.0030, .0030), (-.0030, .0030)], Z_, mat='rubber_mat')
    return m
# ---- dashboard
DIAL = dict(speed=(-.0625, 0, .0530), rpm=(.0625, 0, .0530), fuel=(-.1620, .0150, .0315), temp=(.1620, .0150, .0315)); LAMP_AT = dict(oil=(-.1860, -.0440), battery=(-.1620, -.0440), brake=(-.1380, -.0440), temp=(.1380, -.0440), high_beam=(.1620, -.0440), indicator=(.1860, -.0440)); PANEL = .410, .1320
def dash():
    m = MB(); X = L_(-HX_, HX_, 31); yw = lambda x: WS(x, .945) - .018; k = lambda y: (lambda x: y + cv(x)); LF = lambda sec, mat, d, a=40: DASH_.loft(m, sec, X, mat, d, a)
    TOP = [(yw, .929), (lambda x: yw(x) - .035, .9355), (k(.720), .9400), (k(.640), .9385), (k(.602), .9325), (k(.580), .9210), (k(.572), .9060), (k(.577), .8930), (k(.592), .8855), (k(.625), .8830)]; LOWER = [(k(.603), .7650), (k(.581), .7620), (k(.567), .7535), (k(.561), .7405), (k(.563), .7255), (k(.574), .7145), (k(.597), .7080), (k(.670), .7080), (k(.790), .7560)]
    LF(TOP, DT, ('from', V(0, .70, .86))); LF([(lambda x: yb(x, ZB[1]), ZB[1]), (lambda x: yb(x, ZB[0]), ZB[0])], 'dash_metal', -Y_); LF(LOWER, DA, ('from', V(0, .70, .762)))
    for z in (ZB[1] - .0040, ZB[0] + .0040): P = np.stack([X, yb(X, z), 0 * X + z], 1); sweep(m, P, [(-.0030, 0), (.0030, 0), (.0020, .0030), (-.0020, .0030)], V(0, -1, .10), mat='chrome')
    for s in (-1, 1): o = A([((y(np.array([HX_])) if callable(y) else np.array([y]))[0], z) for y, z in TOP + LOWER]); plate(m, o, .003, (), np.array([[0, 0, s, s * (HX_ - .001)], [1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 0, 1.]]), .0004, DA, True)
    for x0 in (-.36, .36): rbox(m, (x0, .752, .9390), (.44, .022, .004), .0015, 1, None, DB); [rbox(m, (x0 + u, .752, .9410), (.003, .019, .002), .0005, 1, None, DT) for u in L_(-.205, .205, 16)]
    for x, z, r in ((-.683, .8430, .032), (.694, .8280, .036), (-.1170, .8260, .024), (.1660, .8260, .024)): DASH_.vent(m, on_band(x, z), r)
    for x in (-.706, -.660): M = on_band(x, .7860); lathe(m, [(.0150, 0), (.0150, .0020), (.0125, .0035), (.0060, .0035), (.0060, .012), (.0120, .015), (.0130, .024), (.0110, .028), (0, .028)], 20, M, DB); lathe(m, [(.0160, 0), (.0160, .0016), (.0145, .0024)], 20, M, 'chrome')
    p = V(XC, .5575, .7360); rbox(m, p, (.140, .018, .026), .005, 2, None, DB); rbox(m, p + V(0, -.010, .004), (.066, .006, .007), .002, 1, None, 'chrome')
    F = on_band(XC, .7930, .001); plate(m, rpoly([(-.106, -.022, .005), (.106, -.022, .005), (.106, .022, .005), (-.106, .022, .005)], .2), .003, (), F, .0010, 'face_heater', False); uvfit_(m, .22, .046, (0, .001))
    for y, x in ((.012, -.030), (-.003, .042)): rbox(m, (x, y - .001, .0060), (.012, .0065, .012), .002, 1, F, DB)
    lathe(m, [(.0135, .003), (.0135, .009), (.0120, .016), (.0105, .0175), (0, .0175)], 20, F @ xf((.088, 0, .001)), DB); rbox(m, (.088, .006, .0190), (.0016, .009, .001), .0003, 1, F, 'marking_white')
    # the pod with the dials: a padded box with round ends that grows out of the top
    a, b = PANEL[0] / 2 + .014, PANEL[1] / 2 + .010; o = rpoly([(-a, -b, .052), (a, -b, .052), (a, b, .060), (-a, b, .060)], .02, arc=8); plate(m, o, .130, (), CLM @ xf((0, 0, -.1302)), .009, DT, False)
    m.join(word('BRUTE', on_band(.520, .8480, .0088), .013, 'chrome', .0012, 1.35)); return m
def cluster():
    """Dial faces at the bottom of four tubes with bright rims, one glass in each."""
    m = MB(); a, b = PANEL[0] / 2, PANEL[1] / 2; pl = rpoly([(-a, -b, .048), (a, -b, .048), (a, b, .054), (-a, b, .054)], .02, arc=8); plate(m, pl, .0016, (), CLM, .0002, 'face_gauges', False); uvfit_(m, *PANEL); g = MB()
    for x, y, r in DIAL.values():
        big = r > .04; h = .030 if big else .022; n = 44 if big else 30; M = CLM @ xf((x, y, 0)); lathe(m, [(r + .0070, .0012), (r + .0056, h - .006), (r + .0056, h - .001)], n, M, DT, ang=50); lathe(m, [(r + .0062, h - .0030), (r + .0060, h + .0010), (r + .0040, h + .0032), (r + .0014, h + .0022), (r + .0004, h - .0010)], n, M, 'chrome', ang=50); q = MB(); lathe(q, [(r + .0004, h - .0010), (r - .0004, .0016)], n, M, DB); m.join(q); pane = MB(); panel(pane, Flat(M @ xf((0, 0, .0100))), circle2((0, 0), r + .0002, n), cell=.12, e=edge(gap=0, r=.0006, fold=.0008, seg=1), mat='glass_gauges'); g.join(pane)
    L = {}
    for k, (x, y) in LAMP_AT.items(): q = MB(); rbox(q, (x, y, .0020), (.0165, .0100, .002), .0008, 1, CLM, 'lamp_' + ('red' if k in ('oil', 'battery', 'temp', 'brake') else 'blue' if k == 'high_beam' else 'green')); L[k] = (q, app(CLM, [(x, y, 0)])[0])
    return m, L, g
GB, GZ = (.226, .644), (.7760, .8720)                          # glovebox: left and right edge, lower and upper edge
def glovebox():
    m = MB(); X = L_(*GB, 9); f = lambda z, o: np.stack([X, yb(X, z) - o, 0 * X + z], 1); a, b = GZ; sheet(m, rows(f(a, -.010), f(a, .005), f(a + .003, .0080), f(b - .003, .0080), f(b, .005), f(b, -.010)), -Y_, 0, DA, 34); sheet(m, rows(f(a + .004, .001), f(b - .004, .001)), Y_, 0, DB)
    for x, d in ((GB[0], -1), (GB[1], 1)): y = lambda z, o: float(yb(x, z)) - o; fr = lambda t: np.array([[0, 0, d, x - d * t], [1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 0, 1.]]); plate(m, A([(y(a, -.010), a), (y(a, .005), a), (y(a + .003, .0080), a + .003), (y(b - .003, .0080), b - .003), (y(b, .005), b), (y(b, -.010), b)]), .0012, (), fr(.0012), .0003, DA, True); plate(m, A([(y(a, -.002), a + .004), (y(b, -.004), b - .010), (y(b, -.055), b - .036), (y(a, -.070), a + .006)]), .0025, (), fr(.008), .0005, DB, True)
    sheet(m, rows(np.stack([X, yb(X, a) + .002, 0 * X + a + .005], 1), np.stack([X, yb(X, a) + .070, 0 * X + a + .007], 1)), Z_, .002, DB); c = .300; M = on_band(c, .8480, .0080); lathe(m, [(.0135, 0), (.0135, .004), (.0115, .009), (0, .010)], 20, M, 'chrome'); rbox(m, (0, 0, .0105), (.0020, .010, .001), .0003, 1, M, 'black_void'); return m, V(sum(GB) / 2, float(yb(sum(GB) / 2, a)) + .001, a + .001)
def hole(): m = MB(); X = L_(GB[0] + .004, GB[1] - .004, 8); f = lambda z: np.stack([X, yb(X, z) - .0006, 0 * X + z], 1); sheet(m, rows(f(GZ[0] + .004), f(GZ[1] - .004)), -Y_, 0, 'black_void'); return m
# ---- wheel, column, pedals, lever
WR_ = .190
def wheel():
    """Thin rim, three flat metal spokes with holes in them, the anvil in the middle."""
    m = MB(); M = WM_; t = np.arange(56) / 56 * 2 * np.pi; sweep(m, app(M, np.stack([WR_ * np.cos(t), WR_ * np.sin(t), 0 * t], 1)), [(.0115 * math.cos(a), .0125 * math.sin(a)) for a in np.arange(9) / 9 * 2 * np.pi], M[:3, 2], True, mat='plastic_steering', ang=60)
    for a in (0, 180, 270):
        a = math.radians(a); r0, r1, z0 = .034, WR_ - .006, -.034; d = V(math.cos(a) * (r1 - r0), math.sin(a) * (r1 - r0), -z0); l = np.linalg.norm(d); e = d / l; s_ = V(-math.sin(a), math.cos(a), 0); S = np.eye(4); S[:3, 0], S[:3, 1], S[:3, 2] = e, s_, np.cross(e, s_); S[:3, 3] = V(math.cos(a) * r0, math.sin(a) * r0, z0)
        o = rpoly([(0, -.027, .002), (l * .45, -.0165, .10), (l + .004, -.0205, .002), (l + .004, .0205, .002), (l * .45, .0165, .10), (0, .027, .002)], .05); plate(m, o, .0032, [circle2((l * u, 0), r, 18) for u, r in ((.27, .0110), (.51, .0092), (.74, .0078))], M @ S @ xf((0, 0, -.0016)), .0006, AL)
    lathe(m, [(.052, -.040), (.053, -.030), (.049, -.024), (.044, -.022)], 32, M, DB); lathe(m, [(.0445, -.026), (.0445, -.017), (.0405, -.0115), (.030, -.0085), (0, -.0070)], 32, M, DB); lathe(m, [(.0475, -.0235), (.0470, -.0195), (.0452, -.0185), (.0445, -.0200)], 32, M, 'chrome'); [hexhead(m, M @ xf((.0495 * math.cos(q), .0495 * math.sin(q), -.0252)), .0055, .0025, ZN, False) for q in np.arange(6) / 6 * 2 * np.pi + .26]
    lathe(m, [(.026, -.105), (.028, -.055), (.040, -.038)], 20, M, DB); m.join(anvil(M @ xf((0, 0, -.0066)), .020)); return m
def column():
    m = MB(); M = WM_; rbox(m, (0, -.004, -.150), (.078, .082, .150), .020, 3, M, DB); lathe(m, [(.024, -.22), (.024, -.560), (0, -.560)][::-1], 14, M, BL); j = V(DX, FIRE + .036, WC[2] - (FIRE + .036 - WC[1]) * WA[2] / -WA[1]); e = V(*FRAME['box']) + unit(V(*FRAME['box_dir'])) * .095
    tube(m, [app(M, [(0, 0, -.55)])[0], j], .0095, 8, 'steel_bare'); tube(m, [j, e], .0095, 8, 'steel_bare'); [lathe(m, [(0, -.018), (.017, -.018), (.017, .018), (0, .018)], 10, xf(p, e - j), 'cast_iron') for p in (j, e)]
    q = FIRE - .0145; c = V(DX, q, WC[2] - (q - WC[1]) * WA[2] / -WA[1]); F_ = xf(c, -Y_, X_); plate(m, rpoly([(-.056, -.066, .015), (.056, -.066, .015), (.056, .066, .015), (-.056, .066, .015)], .1), .0025, (), F_, .0008, BL); lathe(m, [(.044, .002), (.044, .008), (.036, .014), (.030, .018), (.026, .034), (.024, .036)], 20, xf(c, WA, X_), 'rubber'); [hexhead(m, F_ @ xf((u, v, .0025)), .010, .005, ZN, True) for u in (-.044, .044) for v in (-.054, .054)]
    st = {}
    for s, nm in ((-1, 'stalk_l'), (1, 'stalk_r')): q = MB(); P = smooth_path([(s * .036, .010, -.112), (s * .085, .016, -.103), (s * .148, .024, -.088)], n=8); tube(q, app(M, P), [.0042, .0044, .0050, .0055], 10, 'chrome'); T_ = P[-1] - P[-2]; k = xf(app(M, [P[-1]])[0], M[:3, :3] @ unit(T_)); lathe(q, [(.0060, -.004), (.0080, .002), (.0080, .020), (.0060, .024), (0, .0245)], 14, k, DB); st[nm] = (q, app(M, [P[0]])[0])
    k = xf(app(M, [(.039, -.022, -.155)])[0], unit(M[:3, :3] @ V(1, 0, .55)), WA); lathe(m, [(.0185, -.03), (.0185, .012), (.0165, .015), (.0125, .015)], 20, k, DB); b = MB(); lathe(b, [(.0125, .013), (.0125, .0165), (.0110, .0180), (0, .0180)], 20, k, ZN); rbox(b, (0, 0, .0183), (.0018, .0090, .0010), .0003, 1, k, 'black_void'); return m, st, b, k
def pedals():
    """Clutch and brake hanging from one bracket, throttle beside the tunnel, parking brake on the left."""
    o = {}; zt = .712; yt = .765; pd = lambda m, M, w, h, n: (rbox(m, (0, 0, .0030), (w, h, .009), .003, 2, M, 'rubber_pedal'), [rbox(m, (0, v, .0080), (w - .012, .0040, .0028), .0008, 1, M, 'rubber_pedal') for v in L_(-h / 2 + .009, h / 2 - .009, n)])
    for nm, x, w in (('pedal_clutch', -.505, .062), ('pedal_brake', -.390, .078)): m = MB(); top = V(x, yt, zt); pad = V(x, .655, .448); sweep(m, smooth_path([top, V(x, yt - .004, .640), V(x, yt - .040, .530), pad + V(0, .020, .014)], n=9), [(-.004, -.013), (.004, -.013), (.004, .013), (-.004, .013)], X_, mat=BL); M = xf(pad, unit(V(0, -.80, .60)), X_); rbox(m, (0, 0, -.002), (w - .004, .052, .005), .002, 1, M, BL); pd(m, M, w + .004, .060, 5); lathe(m, [(0, -.018), (.012, -.018), (.012, .018), (0, .018)], 14, xf(top, X_), BL); o[nm] = (m, top)
    x = -.262; m = MB(); top = V(x, .815, .600); tube(m, smooth_path([top, V(x, .795, .560), V(x - .002, .745, .500), V(x - .002, .722, .470)], n=8), .0050, 8, BL); pd(m, xf(V(x - .002, .705, .432), unit(V(0, -.80, .60)), X_), .052, .120, 10); o['pedal_throttle'] = (m, top)
    h = MB(); hp = V(-.612, .770, .660); sweep(h, smooth_path([hp, hp + V(0, -.012, -.06), hp + V(0, -.050, -.120), hp + V(0, -.080, -.138)], n=9), [(-.004, -.012), (.004, -.012), (.004, .012), (-.004, .012)], X_, mat=BL); pd(h, xf(hp + V(0, -.088, -.142), unit(V(0, -.75, .66)), X_), .058, .038, 4); lathe(h, [(0, -.014), (.012, -.014), (.012, .014), (0, .014)], 14, xf(hp, X_), BL)
    b = MB(); rbox(b, (-.448, yt + .035, zt + .004), (.200, .130, .058), .005, 1, None, BL); rbox(b, (-.448, FIRE - .021, .655), (.150, .010, .150), .004, 1, None, BL); rbox(b, (-.632, .805, .665), (.014, .110, .090), .004, 1, None, BL); rbox(b, (x, FIRE - .032, .602), (.038, .040, .036), .004, 1, None, BL); return o, b, h, hp
YL = .505                                                      # where the lever comes out of the console
ZK = lambda y: np.interp(y, [-.36, -.06, .30, .60], [.560, .560, .574, .618])                # top of the console
def console():
    """Long box on the tunnel: bright frame round the lever, a tray, a padded lid behind to lean on."""
    m = MB(); y = np.r_[-.360, -.350, L_(-.30, .56, 9), .600]; o = np.ones_like(y); zf = np.where(y > -.33, 0, -.006); w = np.interp(y, [-.36, .6], [.088, .096]); zb = lambda x: floor_z(x, y) + .004; R = [np.stack([s * x, y, z], 1) for s in (-1, 1) for x, z in ([(w + .014, zb(w + .014)), (w + .004, ZK(y) - .016 + zf), (w, ZK(y) - .006 + zf), (w - .008, ZK(y) + zf)] if s < 0 else [(w - .008, ZK(y) + zf), (w, ZK(y) - .006 + zf), (w + .004, ZK(y) - .016 + zf), (w + .014, zb(w + .014))])]; sheet(m, rows(*R), ('from', V(0, .1, .47)), 0, DA, 40)
    for i, d in ((0, -1), (-1, 1)): e = A([r[i] for r in R]); v, t = fill2(e[:, [0, 2]]); q = MB().add(np.column_stack([v[:, 0], np.full(len(v), y[i]), v[:, 1]]), t, v[t], None, DA); face(q.p[0], V(0, d, 0)); m.join(q)
    n = unit(V(0, -(ZK(.55) - ZK(.45)) / .1, 1)); B_ = xf(V(0, YL - .02, float(ZK(YL - .02)) + .0004), n, X_); fr = rpoly([(-.070, -.110, .014), (.070, -.110, .014), (.070, .078, .014), (-.070, .078, .014)], .04); plate(m, fr, .0030, (), B_, .0012, 'dash_metal', False); sweep(m, app(B_, np.column_stack([fr, 0 * fr[:, 0] + .002])), [(-.0030, 0), (.0030, 0), (.0020, .0030), (-.0020, .0030)], n, True, mat='chrome')
    for u, v in ((-.058, -.098), (.058, -.098), (-.058, .066), (.058, .066)): lathe(m, [(.0048, .0028), (.0046, .0040), (.0028, .0050), (0, .0052)], 10, B_ @ xf((u, v, 0)), 'chrome')
    for q in ((0, .300, .110),): c = V(0, q[1], float(ZK(q[1])) + .001); rbox(m, c, (.128, .120, .006), .003, 1, None, DB); rbox(m, c + V(0, 0, .0022), (.108, .100, .0030), .001, 1, None, 'black_void')          # tray
    P = V(0, -.190, .562); m.join(soft(xf(P, Z_, X_), rpoly([(-.088, -.165, .030), (.088, -.165, .030), (.088, .165, .035), (-.088, .165, .035)], .035), lambda ab: .030 + pleats(ab[:, 0], .052, 3, .005) + .004 * np.cos(ab[:, 1] * 8), .004, L_(-.06, .06, 7), L_(-.13, .13, 5), lambda c: np.full(len(c), VI), r=.016)); lathe(m, [(.010, 0), (.010, .006), (.006, .010), (0, .010)], 14, xf(V(0, -.018, .578), Y_), 'chrome'); return m
def lever():
    """Short and stiff, with a white ball."""
    p = V(0, YL, float(ZK(YL)) + .002); g = MB(); q = smooth_path([p + V(0, 0, -.012), p + V(0, -.012, .050), p + V(0, -.052, .100), p + V(0, -.090, .135), p + V(0, -.102, .172)], n=14); tube(g, q, .0068, 10, 'chrome'); k = xf(q[-1], q[-1] - q[-2]); lathe(g, [(.0085, -.014), (.012, -.008), (.0185, .003), (.0235, .017), (.0225, .031), (.0150, .042), (0, .0455)], 24, k, 'letter_cream'); lathe(g, [(.0142, .0426), (.0135, .0440), (0, .0462)], 18, k, 'face_knob'); u = g.p[-1]; L = app(np.linalg.inv(k), u['P'])[u['F']]; u['UV'] = L[..., :2] / .029 + .5
    n = unit(V(0, -.14, 1)); c = p + V(0, -.004, .001); B_ = xf(c, n); d = q[5] - c; kk = [(1.0, 0, 0), (.92, .12, .02), (.73, .20, .08), (.78, .30, .16), (.56, .39, .28), (.60, .49, .38), (.37, .62, .52), (.40, .72, .62), (.21, .90, .85), (.15, 1.0, 1)]; a = np.arange(22) / 22 * 2 * np.pi; H_ = d @ n; G = np.stack([c + (d - n * H_) * t + n * H_ * z + np.stack([r * .054 * np.cos(a), r * .054 * np.sin(a), 0 * a], 1) @ B_[:3, :3].T for r, z, t in kk]); sheet(g, G, ('from', c + n * .02), 0, 'rubber', 50, cv=True); return g, p
# ---- seats
def bucket():
    """Left seat: deep cushion, back with round shoulders and a low head cushion in one, five stitched channels, chrome trim at the hinge."""
    xc, w, n = DX, .250, 5; m = MB(); k = w - .068; s_ = L_(-k, k, n + 1); us = np.unique(np.round(np.r_[np.concatenate([[s - .011, s - .004, s + .004, s + .011] for s in s_]), (s_[1:] + s_[:-1]) / 2, -w + .030, w - .030], 4)); bol = lambda x: .026 * sstep((np.abs(x) - k + .004) / .035); mt = lambda c: np.where(np.abs(c[:, 0]) < k, FA, VI)
    M = xf((xc, -.060, .400), unit(V(0, -.075, 1)), X_); h = lambda ab: .066 + pleats(ab[:, 0], k, n, .010) * (1 - sstep((ab[:, 1] - .165) / .012)) + bol(ab[:, 0]) - .034 * sstep((ab[:, 1] - .17) / .09) + .008 * np.cos(ab[:, 1] * 7); m.join(soft(M, rpoly([(-w, -.250, .03), (w, -.250, .03), (w * .96, .262, .075), (-w * .96, .262, .075)], .035), h, .055, us, np.r_[-.20, -.13, -.06, .01, .08, .135, .160, .172, .185, .205, .225], mt, r=.026))
    B = xf((xc, -.300, .425), unit(V(0, .97, .24)), X_); B[:3, :3] = B[:3, :3] if B[2, 1] > 0 else B[:3, :3] @ np.diag([-1, -1, 1.]); hb = lambda ab: .048 + pleats(ab[:, 0], k * (1 - .10 * np.clip(ab[:, 1] / .5, 0, 1)), n, .010) * (1 - sstep((ab[:, 1] - .420) / .012)) + bol(ab[:, 0]) * (1 - sstep((ab[:, 1] - .40) / .10)) + .012 * np.exp(-((ab[:, 1] - .17) / .11) ** 2)
    m.join(soft(B, rpoly([(-w, 0, .03), (w, 0, .03), (w * .98, .420, .10), (.135, .545, .06), (.122, .690, .055), (-.122, .690, .055), (-.135, .545, .06), (-w * .98, .420, .10)], .03), hb, .044, us, np.r_[.05, .11, .17, .23, .29, .345, .385, .410, .420, .432, .46, .50, .55, .60, .65], mt, r=.026))
    P = lambda x, y, z: app(B, [(x, y, z)])[0]; plate(m, rpoly([(-w + .035, .030, .02), (w - .035, .030, .02), (w - .045, .400, .07), (-w + .045, .400, .07)], .04), .006, (), B @ xf((0, 0, -.0495)), .002, DB); rbox(m, (xc, -.060, .322), (2 * w - .07, .420, .060), .006, 1, None, BL)
    for s in (-1, 1): x = xc + s * (w + .006); rbox(m, (xc + s * .165, -.060, FLO + .014), (.044, .480, .018), .003, 1, None, BL); plate(m, rpoly([(-.345, .345, .02), (-.215, .345, .02), (-.225, .420, .03), (-.300, .520, .02), (-.345, .505, .02)], .05), .010, (), np.array([[0, 0, 1, x - .005], [1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 0, 1.]]), .002, DB); lathe(m, [(.017, 0), (.017, .004), (.011, .007), (0, .007)], 18, xf((x + s * .005, -.290, .415), X_ * s), 'chrome')
    tube(m, [V(xc - .16, .150, .318), V(xc - .16, .215, .325), V(xc + .16, .215, .325), V(xc + .16, .150, .318)], .0055, 8, BL, ds=.03); return m
SEAT_BOLTS = [V(DX + x, y, FLO + .023) for x in (-.165, .165) for y in (.150, -.270)]
def bench():
    """Rear bench: a cushion between the wheel boxes and a back that is wider above them."""
    w, n = .588, 11; k = w - .070; s_ = L_(-k, k, n + 1); ch_ = np.concatenate([[s - .011, s - .004, s + .004, s + .011] for s in s_]); us = np.unique(np.round(np.r_[ch_, (s_[1:] + s_[:-1]) / 2, -w + .03, w - .03], 4)); mt = lambda c: np.where(np.abs(c[:, 0]) < k, FA, VI); bol = lambda x: .014 * sstep((np.abs(x) - k) / .035) * (1 - sstep((np.abs(x) - .600) / .05)); c, b = MB(), MB()
    M = xf((0, -.850, .565), unit(V(0, -.060, 1)), X_); h = lambda ab: .062 + pleats(ab[:, 0], k, n, .010) * (1 - sstep((ab[:, 1] - .130) / .012)) + bol(ab[:, 0]) - .034 * sstep((ab[:, 1] - .14) / .09) - .010 * np.exp(-(ab[:, 0] / .10) ** 2); c.join(soft(M, rpoly([(-w, -.225, .03), (w, -.225, .03), (w, .222, .055), (-w, .222, .055)], .04), h, .085, us, np.r_[-.17, -.10, -.03, .04, .10, .125, .137, .15, .17, .19], mt, r=.026))
    up = V(0, -.488, .873); B = xf(V(0, float(SEAT(.605)) + .0385, .6265), V(0, .873, .488), X_); B[:3, 1] = up; B[:3, 0] = -X_; B[:3, 2] = np.cross(-X_, up); q = .848; hb = lambda ab: .046 + pleats(ab[:, 0], k, n, .010) * (1 - sstep((ab[:, 1] - .225) / .012)) + bol(ab[:, 0]) - .012 * np.exp(-(ab[:, 0] / .10) ** 2); b.join(soft(B, rpoly([(-w, 0, .03), (w, 0, .03), (w, .135, .015), (q, .135, .02), (q - .020, .275, .050), (-q + .020, .275, .050), (-q, .135, .02), (-w, .135, .015)], .035), hb, .034, np.unique(np.r_[us, -.80, -.72, -.65, .65, .72, .80]), np.r_[.04, .09, .15, .20, .215, .225, .237, .25], mt, r=.024)); return c, b
def armrest():
    """Padded ledge over the wheel box beside the rear bench, vinyl board in front of it and above. Right side."""
    m = MB(); y = L_(-.905, -1.150, 7); o = np.ones_like(y); top = .735; sheet(m, rows(*[np.stack([o * x, y, o * z], 1) for x, z in ((.597, .455), (.594, .700), (.598, .720), (.610, .733), (.628, top), (.780, top), (.905, top + .004))]), V(-1, 0, .4), 0, VI, 40)
    e = A([(.597, .455), (.594, .700), (.598, .720), (.610, .733), (.628, top), (.780, top), (.905, top + .004), (.905, .30), (.700, .30), (.700, .455)]); plate(m, e, .004, (), np.array([[1, 0, 0, 0], [0, 0, 1, -.906], [0, 1, 0, 0], [0, 0, 0, 1.]]), .001, VI, True); rbox(m, (.700, -1.000, top + .004), (.120, .150, .010), .004, 1, None, DB); lathe(m, [(.024, 0), (.024, .008), (.020, .011), (0, .009)], 18, xf((.700, -1.000, top + .008)), 'chrome'); lathe(m, [(.019, .0100), (0, .0105)], 14, xf((.700, -1.000, top + .008)), 'black_void')
    C = side_ch(DI + .0065); o = rpoly([(YE - .036, .300, .02), (YE - .036, .905, .02), (-1.190, .905, .03), (-1.190, .728, .02), (-.900, .728, .02), (-.892, .300, .02)], .04); panel(m, C, o, us=L_(-1.16, -.60, 11), vs=L_(.34, .87, 9), e=edge(gap=0, r=.004, fold=.006), mat=VI)
    for z in (.790, .868): y = L_(YE - .046, -1.176, 13); sweep(m, C(np.stack([y, 0 * y + z], 1), .0005)[0], [(-.0035, 0), (.0035, 0), (.0022, .0026), (-.0022, .0026)], -X_, mat='chrome' if z > .8 else DB)
    p = C(np.array([[-.725, .640]]))[0][0]; W_ = xf(p, -X_, Z_); lathe(m, [(.052, 0), (.052, .005), (.048, .008), (.043, .0045)], 32, W_, DB); [lathe(m, [(r + .0022, .0035), (r + .0016, .0056), (r - .0016, .0056), (r - .0022, .0035)], 28, W_, DB) for r in (.036, .027, .018)]; lathe(m, [(.043, .0030), (0, .0030)], 22, W_, 'black_void'); return m
def belts():
    """Lap belts, as the law wanted them then. Right seat and right half of the bench."""
    m = MB(); pr = [(-.0235, -.0006), (.0235, -.0006), (.0235, .0006), (-.0235, .0006)]; pz = [(-.0006, -.0235), (.0006, -.0235), (.0006, .0235), (-.0006, .0235)]; X0 = -DX; top = lambda x, y: .400 + .066 + .026 * float(sstep((abs(x - X0) - .186) / .035)) + (y + .060) * .075 + .0085
    a = V(.690, -.300, FLO + .030); hexhead(m, xf(a + V(-.004, 0, -.012), Z_), .017, .008, 'chrome', True); sweep(m, smooth_path([a, V(.676, -.270, .400), V(.640, -.235, .478), V(.600, -.215, top(.600, -.215)), V(.520, -.190, top(.52, -.19) + .001), V(.430, -.165, top(.43, -.165) + .001)], n=14), pr if False else pz, Y_, mat='webbing'); c = V(.402, -.158, top(.402, -.158) + .006); rbox(m, c, (.062, .046, .016), .005, 2, None, 'chrome'); rbox(m, c + V(-.018, 0, .0085), (.020, .034, .003), .001, 1, None, DB)
    b = V(.108, -.310, .470); sweep(m, smooth_path([b, V(.120, -.290, .500), V(.180, -.255, top(.18, -.255)), V(.250, -.235, top(.25, -.235) + .001)], n=9), pz, Y_, mat='webbing'); rbox(m, V(.272, -.230, top(.272, -.23) + .004), (.040, .034, .005), .002, 1, None, 'chrome')
    q = lambda x, v, d=.0: V(x, -.850 + v, .565 + .062 + .060 * v + d); y0 = -.150; sweep(m, smooth_path([q(.560, y0 - .02, .004), q(.470, y0 + .01, .008), q(.330, y0 + .02, .009), q(.235, y0 + .015, .009)], n=9), pz, Y_, mat='webbing'); rbox(m, q(.205, y0 + .015, .013), (.062, .046, .016), .005, 2, None, 'chrome'); rbox(m, q(.187, y0 + .015, .0215), (.020, .034, .003), .001, 1, None, DB); return m
# ---- lining and covers
class Shelf_:                                                  # where the shelf starts, the shared one asks for it in the Pico's numbers
    x = staticmethod(lambda v: v); y = staticmethod(lambda v: -1.205); z = staticmethod(lambda v: .874)
def shelf():
    r = T.RM; T.RM = Shelf_
    try: return T.shelf()
    finally: T.RM = r
def lining():
    m, v, r, g, l = K.lining()
    for q in v.p: q['P'] = q['P'] - np.outer(.013 + .050 * np.maximum(np.abs(q['P'][:, 0]) - .10, 0), Z_)          # the roof falls off to the sides more than the Pico's: the visors lean with it
    P, _ = Rev(ROOFC, .030)(np.array([[0, RF.y(-.120)]])); return m, v, r, g, l, P[0]
def rear_cover(m):
    """Cover of the quarter with its window in it, and the bent strip that leads from it to headliner and rear window. The shared one ends where the Pico ends."""
    Z = K.DR.z; C = Rev(SIDE, .064); yr = T.BACK_IN(); zt = lambda v: RAIL_ROOF(v) - .050; v = L_(-.90, -1.30, 401); ve = float(v[np.argmin(np.abs(yr(np.array([float(zt(q)) for q in v])) - v))]); ze = float(zt(ve)); z6 = Z(.60); yj = lambda z: np.interp(z, [Z(.62), Z(.90), Z(1.29)], [YE - .004 + .0145, YE + .0145, YE + .038 + .0105])
    zz, hz, vt = L_(z6, Z(1.275), 12), L_(ze, z6, 13), L_(YE + .030, ve, 13); o = np.vstack([np.stack([yj(zz), zz], 1), [(q, float(zt(q))) for q in vt], np.stack([yr(hz), hz], 1)[1:], np.stack([L_(float(yr(z6)), YE + .010, 14)[1:-1], np.full(12, z6)], 1)])
    panel(m, C, o, [(offset2(ccw(quarter_window(.035)), .004), edge(gap=0, r=.005, fold=.050))], us=L_(-1.50, YE - .030, 18), vs=np.r_[.66, .72, .78, .84, .90, .96, 1.02, 1.08, 1.13, 1.17], e=edge(gap=0, r=.004, fold=.012), mat='plastic_trim')
    bw = ccw(back_window(.05)); cs, _ = SIDE(c_seam(.05)[2:]); s = back_ab(cs); s = s[s[:, 1] > .01]; s = s[np.argsort(s[:, 1])]; t = L_(bw[:, 1].max() + .060, bw[:, 1].min() - .030, 13); B_ = Rev(BACK, .024)(np.stack([np.interp(t, s[:, 1], s[:, 0]) - .062, t], 1))[0]
    y1 = min(RF.y(-1.392), float(Rev(BACK, .024)(np.array([[0, bw[:, 1].max() + .060]]))[0][0, 1]) - .012); q = L_(YE + .030, y1 + .006, 13); H_ = Rev(ROOFC, .030)(np.stack([0 * q + RF.x(.548) - .004, q], 1))[0]          # edge of the headliner, then edge of the window frame
    O1 = C(np.stack([vt, [float(zt(k)) - .008 for k in vt]], 1), .005)[0]; h = L_(ze, .872, 13); O2 = C(np.stack([yr(h) + .008, h], 1), .005)[0]; O_, I_ = np.vstack([O1, O2[1:]]), np.vstack([H_, B_[1:]]); c = V(0, -.75, .85); up = lambda P, d: P + unit(c - P) * d
    sheet(m, rows(up(O_, -.006), O_, up(lerp(O_, I_, .3), .004), up(lerp(O_, I_, .7), .004), I_, up(I_, -.006)), ('to', c), 0, 'headliner', 60)
    a = np.stack([up(O_, -.004)[0], O_[0], up(lerp(O_, I_, .3), .004)[0], up(lerp(O_, I_, .7), .004)[0], I_[0]]); b = a + unit(a - c) * np.array([.040, .040, .036, .028, .020])[:, None]; b[:, 1] = a[:, 1] + .010; sheet(m, rows(a, lerp(a, b, .5), b), V(0, 1, 0), 0, 'headliner', 60)          # its front end is folded outward, else one looks out between the strip and the corner of the door
def pillars():
    """A pillar, edge above the door, one cover from the door to the rear window with the quarter window in it. Right side."""
    m = MB(); K.pillar_a(m); K.header(m); z = L_(FLO + .012, .926, 9); xs = smooth_side(YD, z); C = lambda x, y: np.stack([0 * z + x, 0 * z + y, z], 1); sheet(m, rows(C(xs - .0765, YD - .0145), C(xs - .0820, YD - .0185), C(xs - .0870, YD - .0165), C(.752, .812), C(.734, .822), C(.714, .852)), V(-1, -.5, 0), 0, 'plastic_trim', 50)          # beside the feet
    rear_cover(m); return m
HC = V(.326, .762, .795)
def heater_core():
    m = MB(); c = HC; rbox(m, c, (.250, .120, .160), .014, 2, None, 'plastic_black'); rbox(m, c + V(0, -.004, .012), (.260, .100, .012), .003, 1, None, 'plastic_black'); rbox(m, c + V(-.115, -.010, -.030), (.110, .080, .080), .010, 2, None, 'plastic_black')
    for x, z in ((.300, .806), (.352, .780)): tube(m, [V(x, c[1] + .050, z), V(x, FIRE + .034, z)], .0085, 9, AL)
    return m, c
def make(): return dict(mat=carpet(), dash=dash(), hole=hole(), radio=DASH_.radio(), glove=glovebox(), cl=cluster(), nl=needle(.043), ns=needle(.0230, .0020, .006), wheel=wheel(), col=column(), ped=pedals(), con=console(), lev=lever(), seat=bucket(), bench=bench(), arm=armrest(), belt=belts(), lin=lining(), pil=pillars(), shelf=shelf(), frame=T.window_frame(), sill=K.sill_trim(), card=K.card(), heat=heater_core())
SPK = A([K.DR.y(.420), K.DR.z(.435)])                       # middle of the loudspeaker in the door card, y and z
def build(s, B):
    o = B.cached('cabin', make, 'common_cabin', 'common_inner', 'common_trunk', 'pico_dash', 'hauler_kin', 'hauler_inner', 'hauler_dash', 'brute_inner', 'brute_dash'); f = V(-1, 1, 1); L = lambda m: m.mirrored(); two = lambda k: MB().join(o[k]).join(L(o[k])); h = s.h; scr = lambda *a, **k: B.screw(s, *a, **k)
    s.add('carpet', o['mat']); s.add('dashboard', MB().join(o['dash']).join(o['hole'])); s.add('hinge_glovebox', *o['glove']); s.add('radio', o['radio'], RADIO_M[:3, 3]); m, lamps, gl = o['cl']; s.add('cluster', m, CL); s.add('glass_gauges', gl, CL, 'cluster')
    for k, (x, c) in lamps.items(): s.add('light_warn_' + k, x, c, 'cluster')
    for n, m, a in (('speed', o['nl'], 128), ('rpm', o['nl'], 128), ('temp', o['ns'], 120), ('fuel', o['ns'], 120)): x, y, _ = DIAL[n]; R = np.eye(4); c, q = math.cos(math.radians(a)), math.sin(math.radians(a)); R[:2, :2] = [[c, -q], [q, c]]; M = CLM @ xf((x, y, .0026)) @ R; s.add('needle_' + n, m.moved(M), None, 'cluster', M @ np.array([[1, 0, 0, 0], [0, 0, 1, 0], [0, -1, 0, 0], [0, 0, 0, 1.]]))
    s.add('part_steering_wheel', o['wheel'], None, None, WM_); m, st, b, k = o['col']; s.add('steering_column', m, WC - WA * .14); [s.add(n, *q) for n, q in st.items()]; s.add('ignition_barrel', b, None, None, k); s.add('ignition_key', key(k), None, 'ignition_barrel', k); ped, br, hb, hp = o['ped']; s.add('pedal_box', br); [s.add(n, *q) for n, q in ped.items()]; s.add('handbrake', hb, hp); s.add('gear_lever', *o['lev']); s.add('console', o['con'])
    for k, F_, g in (('l', lambda m: m, V(1, 1, 1)), ('r', L, f)): s.add('part_seat_' + k, F_(o['seat']), V(DX, -.10, FLO + .02) * g); [scr(f'seat_{k}_{i+1}', 17, 10, 26, p * g, Z_) for i, p in enumerate(SEAT_BOLTS)]
    s.add('part_bench_cushion', o['bench'][0], (0, -.85, .50)); s.add('part_bench_back', o['bench'][1], (0, -1.07, .62)); s.add('belts', two('belt')); m, v, r, g, l, dp = o['lin']; s.add('headliner', m); s.add('visors', v); s.add('cabin_fittings', r); s.add('mirror_glass_inside', g); s.add('light_dome', l, dp); s.add('part_heater_core', *o['heat']); s.add('trim_pillars', two('pil')); s.add('trim_quarter', two('arm')); s.add('trim_shelf', o['shelf']); s.add('trim_rear_window', o['frame']); s.add('trim_sills', two('sill')); m, lv, H_, wd, W_, kn, P = o['card']; c_ = [float(np.abs(q['P'][:, 1:] - q['P'][:, 1:].mean(0)).max()) for q in m.p]; sp = MB(); sp.p = [q for q, a in zip(m.p, c_) if a < .078 and np.abs(q['P'][:, 1:] - SPK).max() < .078]; cd = MB(); cd.p = [q for q in m.p if not any(q is k for k in sp.p)]; m = cd; assert len(sp.p) > 3; sc = np.vstack([q['P'] for q in sp.p]).mean(0)          # the loudspeaker by itself: on the card the thinning would leave it with ten corners
    for S_, F_ in (('r', lambda m: m), ('l', L)): k = f if S_ == 'l' else V(1, 1, 1); dh = h['door'] * k; D = 'hinge_door_' + S_; s.add('door_card_' + S_, F_(m), dh, D); s.add('speaker_' + S_, F_(sp), sc * k, D); s.add('door_pull_' + S_, F_(lv), H_[:3, 3] * k, D); s.add('winder_' + S_, F_(wd), W_[:3, 3] * k, D); s.add('lock_knob_' + S_, F_(kn), P * k, D)
