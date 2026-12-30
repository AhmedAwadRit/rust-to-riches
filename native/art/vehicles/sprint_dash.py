"""Cabin of the Sprint GT: low pad, center block turned to the driver, two big dials, three-spoke wheel, covers that follow the sloping tail, shelf and lined trunk."""
from common_dash import *
from common_cabin import *
from car import *
from kit import *
import common_cabin as C_
globals().update(Board(W=.704, STRIP='plastic_vent', TURN=13, LIFT=-.030, CON=.132).raised())
ST = own('stages'); PT = 'plastic_trim'; dash_ = dash
def dash():
    """The kit's board; the pad is closed at both sides of the instruments."""
    m = dash_(); T_ = .854; fy = lambda x: .472 - .045 * (x / .704) ** 2
    for x, d in ((DX - .178, 1), (DX + .178, -1)): y = fy(x); w = float(WS(x, .865)) - .014; plate(m, A([(w, T_ - .005), (w - .045, T_ - .003), (y + .13, T_ - .001), (y + .040, T_ - .005), (y + .014, T_ - .011), (y + .001, T_ - .022), (y - .003, T_ - .036), (y + .001, T_ - .050), (y + .012, T_ - .058), (y + .022, T_ - .062), (w, T_ - .062)]), .001, (), np.array([[0, 0, d, x - d * .001], [1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 0, 1.]]), .0003, DT, True)
    return m
def un(m):
    """From this car back to the Pico: the shared stage bends these pieces once more."""
    for q in m.p: q['P'] = RM.back(q['P']); q['N'] = None
    return m
# ---- instruments ----
DIAL = .0405; BIG = (-.0475, -.001), (.0475, -.001); SMALL = (-.1235, .010), (.1235, .010)          # speed, revs; fuel, temperature
NEEDLES = ('needle_speed', 0, (*BIG[0], .003), 128), ('needle_rpm', 0, (*BIG[1], .003), 128), ('needle_fuel', 1, (*SMALL[0], .003), 60), ('needle_temp', 1, (*SMALL[1], .003), 60)
def cluster_():
    m = MB(); n = 25; o = rpoly([(-.183, .800), (-.180, .903, .026), (.180, .903, .026), (.183, .800)], .02, closed=False, arc=7); a = resample(o, n=n); R = []
    for y, k, dz in ((.640, .90, -.026), (.53, .97, -.005), (.436, 1.0, .005), (.416, 1.0, .005), (.408, .992, .002), (.410, .975, -.003), (.421, .965, -.006), (.505, .945, -.013)): z = .80 + (a[:, 1] - .80) * k + dz * (a[:, 1] - .80) / .10 + .012 * (1 - (a[:, 0] / .18) ** 2) * (a[:, 1] - .80) / .10; R.append(np.stack([DX + a[:, 0] * k, np.full(n, y), z], 1))
    g = MB(); grid(g, rows(*R[:5]), mat=DT, ang=40); face(g.p[0], ('from', V(DX, .5, .80))); m.join(g); g = MB(); grid(g, rows(*R[4:]), mat=DB, ang=40); face(g.p[0], ('to', V(DX, .46, .83))); m.join(g); from common_dash import CLM as K_
    pl = rpoly([(-.165, -.052, .010), (.165, -.052, .010), (.163, .046, .014), (-.163, .046, .014)], .05); plate(m, pl, .002, (), K_ @ xf((0, 0, -.004)), .0002, 'face_gauges', False); uvfit_(m, .33, .098, (0, -.003))
    for (x, y), r in ((BIG[0], DIAL), (BIG[1], DIAL), (SMALL[0], .0250), (SMALL[1], .0250)): lathe(m, [(r + .003, -.003), (r + .003, .005), (r + .0012, .007), (r - .001, .005), (r - .001, -.003)], 36 if r > .03 else 26, K_ @ xf((x, y, 0)), DB, ang=50)
    rbox(m, (DX, .455, .796), (.352, .100, .016), .006, 2, None, DA); L_ = {}
    for i, k in enumerate(('oil', 'battery', 'temp', 'brake', 'high_beam', 'indicator')): x = MB(); p = ((-.1235 if i < 3 else .1235) + (i % 3 - 1) * .0165, -.0345); rbox(x, (*p, .0005), (.0135, .0090, .002), .0006, 1, K_, 'lamp_' + ('red' if i < 4 else 'blue' if k == 'high_beam' else 'green')); L_[k] = (x, app(K_, [(*p, 0)])[0])
    c = MB(); panel(c, Flat(K_ @ xf((0, 0, .016))), offset2(ccw(pl), .001), cell=.09, e=edge(gap=0, r=.0008, fold=.001, seg=1), mat='glass_gauges'); return m, L_, c
def cluster():
    T = np.eye(4); T[2, 3] = -.030; d = V(0, 0, -.030); m, k, c = cluster_(); return m.moved(T), {n: (x.moved(T), p + d) for n, (x, p) in k.items()}, c.moved(T)
# ---- steering wheel ----
def wheel():
    """Three spokes, thick grip, round pad with the badge."""
    m = MB(); M = WM_; R_ = .178; t = np.arange(60) / 60 * 2 * np.pi; prof = [(.0132 * math.cos(a), .0148 * math.sin(a)) for a in np.arange(10) / 10 * 2 * np.pi]; sweep(m, app(M, np.stack([R_ * np.cos(t), R_ * np.sin(t), 0 * t], 1)), prof, M[:3, 2], True, mat='plastic_steering', ang=60); S_ = 'plastic_steering'
    for a in (12, 168, 270):
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a)); P = smooth_path([(c * q, s * q, z) for q, z in ((.045, -.030), (.085, -.030), (.128, -.018), (R_ - .004, -.003))], n=9); w = np.interp(np.linspace(0, 1, 9), [0, .45, 1], [1.35, .86, 1.10]); sweep(m, app(M, P), rpoly([(-.019, -.004, .003), (.019, -.004, .003), (.019, .004, .003), (-.019, .004, .003)], .1, arc=2), M[:3, 2], mat=S_, scale=np.stack([w, np.linspace(1.3, .9, 9)], 1))
        for q in (.092, .112): lathe(m, [(.0065, -.0205 + (q - .092) * .25), (.0065, -.0195 + (q - .092) * .25), (.0052, -.0188 + (q - .092) * .25), (0, -.0188 + (q - .092) * .25)], 14, M @ xf((c * q, s * q, 0)), 'black_void')
    for a in (12, 168): c, s = math.cos(math.radians(a)), math.sin(math.radians(a)); rbox(m, (c * (R_ - .016), s * (R_ - .016), .001), (.030, .034, .022), .008, 2, M @ xf((0, 0, 0)), S_)          # rests for the thumbs
    lathe(m, [(.024, -.110), (.026, -.050), (.050, -.042), (.058, -.034), (.0585, -.016), (.054, -.008), (.046, -.0045), (0, -.002)], 40, M, S_, ang=34); lathe(m, [(.0470, -.0058), (.0466, -.0030), (.0450, -.0030)], 40, M, 'black_void'); m.join(own('trim').badge(M @ xf((0, 0, -.0022)), .60)); return m
# ---- covers ----
YM = -1.140                                             # the covers of the cabin end here, behind them the trunk begins
wall, edge_side = ST.wall, ST.edge_side
def molding(m):
    """One cover from the door to the shelf with the quarter window in it."""
    Z = DR.z; C = Rev(SIDE, .0665); qw = ccw(quarter_window(.035)); yj = lambda z: np.interp(z, [Z(.62), Z(.90), Z(1.29)], [YE - .004 + .0145, YE + .0145, YE + .038 + .0105]); z6 = RM.z(.604) - .006; T = [(v, float(RAIL_ROOF(v)) - .052) for v in np.linspace(YE + .012, YM, 16)]; zz = np.linspace(z6, T[0][1] - .012, 12); hz = np.linspace(T[-1][1], z6, 9)
    o = np.vstack([np.stack([yj(zz), zz], 1), T, np.stack([0 * hz + YM, hz], 1)[1:], np.stack([np.linspace(YM, float(yj(z6)), 14)[1:-1], np.full(12, z6)], 1)]); panel(m, C, o, [(offset2(qw, .004), edge(gap=0, r=.005, fold=.052))], us=np.linspace(YM + .03, YE - .03, 13), vs=np.r_[np.linspace(z6 + .03, .86, 5), .90, .95, 1.0, 1.05, 1.1, 1.15], e=edge(gap=0, r=.004, fold=.012), mat=PT)
def rail_cover(m):
    """Over the quarter window: from the lining and the frame of the hatch out to the molding."""
    y = np.r_[np.linspace(YE + .022, -.690, 6), np.linspace(-.722, YM, 13)]; P, N = ROOFC(np.stack([0 * y + .488, y], 1)); a = P + N * -.037; e = edge_side(np.minimum(y, -.718)) + V(-.004, 0, -.0035); a = np.where((y > -.705)[:, None], a, e); P, N = SIDE(np.stack([y, sh_rail(y) - .054], 1)); b = P - N * .0690; sheet(m, rows(a + V(0, 0, .012), a, lerp(a, b, .5) + V(-.002, 0, -.007), b + V(-.003, 0, -.003), b + V(.012, 0, -.010)), V(-.5, 0, -1), 0, PT, 50)
sh_rail = lambda y: np.array([float(RAIL_ROOF(v)) for v in np.atleast_1d(y)])
def back_header(m):
    """Across the car behind the lining, down to the frame of the hatch. Both sides."""
    x = np.linspace(-.500, .500, 21); P, N = ROOFC(np.stack([x, 0 * x - .612], 1)); a = P - N * .040; E = ST.hatch_edge(); E = E[(E[:, 1] > -.7075)]; E = E[np.argsort(E[:, 0])]; b = np.stack([x, np.interp(x, E[:, 0], E[:, 1]), np.interp(x, E[:, 0], E[:, 2]) - .004], 1); sheet(m, rows(a + V(0, .002, .010), a, lerp(a, b, .55) + V(0, 0, -.004), b, b + V(0, -.004, .012)), V(0, .2, -1), 0, PT, 50)
def pillars(): m = MB(); C_.pillar_a(m); C_.header(m); molding(m); rail_cover(m); return m
def lining():
    m, v, r, g, l = C_.lining(); back_header(r); return m, v, r, g, l
def quarter():
    """Box over the wheel housing beside the back seat, side lining of the trunk. Right side."""
    m = MB(); X, Z = RM.x, RM.z; y = np.linspace(RM.y(-.545), RM.y(-.955), 10); S6 = lambda y: wall(y, Z(.604), .062)[:, 0]
    G = [np.stack([0 * y + X(x), y, 0 * y + Z(z)], 1) for x, z in ((.575, .245), (.520, .30), (.508, .36), (.506, .575), (.510, .592), (.522, .600))] + [np.stack([S6(y), y, 0 * y + Z(.604)], 1)]; sheet(m, rows(*G), V(-1, 0, .3), 0, 'vinyl', 40)
    o = [(X(x), Z(z)) for x, z in ((.575, .245), (.520, .30), (.508, .36), (.506, .575), (.510, .592), (.522, .600))] + [(float(S6(y[:1])[0]), Z(.604)), (float(S6(y[:1])[0]), Z(.245))]; plate(m, A(o), .002, (), np.array([[1, 0, 0, 0], [0, 0, -1, y[0] + .001], [0, 1, 0, 0], [0, 0, 0, 1.]]), .0004, 'vinyl', True)
    rbox(m, (X(.575), RM.y(-.77), Z(.612)), (.085, .26, .020), .008, 3, None, DB); lathe(m, [(.060, 0), (.060, .005), (.055, .008), (.050, .006), (.048, .0045)], 30, xf((X(.600), RM.y(-.905), Z(.604))), DB); lathe(m, [(.048, .0045), (0, .0045)], 30, xf((X(.600), RM.y(-.905), Z(.604))), 'black_void')
    y = np.linspace(RM.y(-.955), YM - .002, 4); sheet(m, rows(*[np.stack([0 * y + x, y, 0 * y + z], 1) for x, z in ((.499, Z(.36)), (.499, .652), (.512, .664))], np.stack([wall(y, .66, .064)[:, 0], y, 0 * y + .668], 1)), V(-1, 0, .3), 0, 'vinyl', 40); e = [(.499, Z(.36)), (.499, .652), (.512, .664), (float(wall(y[:1], .66, .064)[0, 0]), .668), (float(wall(y[:1], .66, .064)[0, 0]), Z(.36))]; plate(m, A(e), .002, (), np.array([[1, 0, 0, 0], [0, 0, -1, y[0] + .001], [0, 1, 0, 0], [0, 0, 0, 1.]]), .0004, 'vinyl', True)
    # trunk: carpet over the fuel pipe, from the ledge down to the wheel housing and the floor
    y = np.unique(np.r_[np.linspace(YM + .002, -1.560, 14), -1.570, np.linspace(-1.60, -1.772, 6)]); xl = .606 - .014 * sstep((y + 1.66) / -.10); e = edge_side(y); zt = np.minimum(e[:, 2] + .004, 1.); zb = np.where(y > YR - RA_R - .003, np.maximum(ST.arch_top(y, .003), .424), .424); xb = xl + 0 * y
    r = [np.stack([np.maximum(xl, e[:, 0] + .012) - .004, y, zt], 1)] + [np.stack([lerp(np.maximum(xl, e[:, 0] + .012), xb, t), y, lerp(zt - .006, zb, t)], 1) for t in (0, .25, .5, .75, 1)]; sheet(m, rows(*r), V(-1, 0, 0), 0, CA, 50)
    q = r[1:]; f = np.stack([p[-1] for p in q]); w = wall(f[:, 1], f[:, 2], .066); sheet(m, rows(f, w), V(0, 1, 0), 0, CA)                     # its front end, seen from the back seat
    for y_, z_ in ((-1.22, .76), (-1.50, .74), (-1.72, .74), (-1.72, .50)): lathe(m, [(.009, 0), (.008, .002), (0, .003)], 12, xf((float(np.interp(-y_, -y[::-1], xl[::-1])) - .0005, y_, z_), (-1, 0, 0)), DB)
    rbox(m, (.560, -1.487, .492), (.150, .094, .250), .016, 3, None, PT, taper=lambda P: P + np.stack([np.where(P[:, 0] < 0, .050 * sstep((P[:, 2] + .02) / .145), 0), 0 * P[:, 0], 0 * P[:, 0]], 1)); lathe(m, [(.008, 0), (.007, .002), (0, .003)], 12, xf((.4850, -1.487, .440), (-1, 0, 0)), DB)          # cover of the fuel pipe
    return un(m)
def shelf():
    """Under the rear window: hinged board with a molded edge and two grilles."""
    m = MB(); z = .8140; e = lambda y: float(wall(y, z + .008, .072)[0]); ys = [-1.142, -1.30, -1.45, -1.60, -1.70]; r = [(e(y), y) if y > -1.55 else (min(e(y), .588), y) for y in ys]; r = [(e(-1.142), -1.142, .015), (.600, -1.160, .010), (.590, -1.45, .02), (.585, -1.690, .03)]; o = rpoly(r + [(-p[0], *p[1:]) for p in r[::-1]], .06); plate(m, o, .013, (), xf((0, 0, z)), .004, CA)
    for s in (-1, 1):
        k = rpoly([(s * .30 - .105, -1.46, .03), (s * .30 + .105, -1.46, .03), (s * .30 + .095, -1.30, .03), (s * .30 - .095, -1.30, .03)], .05); plate(m, k, .004, (), xf((0, 0, z + .0128)), .002, DB); [rbox(m, (s * .30, -1.450 + i * .0175, z + .0178), (.170 - .0010 * i, .0075, .0035), .001, 1, None, DB) for i in range(9)]; rbox(m, (s * .578, -1.166, z + .004), (.040, .022, .022), .004, 2, None, DB)
    return un(m)
def trunk():
    b = MB(); q = .497; o = [(-q, -1.060, .02), (q, -1.060, .02), (q, YR - RA_R - .012, .015), (.598, YR - RA_R - .020, .015), (.588, -1.764, .03)]; o = rpoly([(q, -1.060, .02), (q, YR - RA_R - .014, .010), (.600, YR - RA_R - .020, .015), (.588, -1.764, .03), (-.588, -1.764, .03), (-.600, YR - RA_R - .020, .015), (-q, YR - RA_R - .014, .010), (-q, -1.060, .02)], .08); plate(b, o, .008, (), xf((0, 0, .4175)), .003, CA)
    rbox(b, (0, -1.735, .427), (.120, .028, .004), .0015, 1, None, DB); return un(b)
