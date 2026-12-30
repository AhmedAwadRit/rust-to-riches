"""Dashboard pieces for any car: air vents, center block with heater panel and radio, instruments, needles; and a whole dashboard for bigger cars, see Board."""
from common_cabin import *
from car import *
from kit import *
def vent(m, c, w, h):
    """Air outlet with five blades and a thumb wheel."""
    M = xf(c, (0, -1, .06), (1, 0, 0)); o = rpoly([(-w/2, -h/2, .008), (w/2, -h/2, .008), (w/2, h/2, .008), (-w/2, h/2, .008)], .1, arc=3); i = offset2(ccw(o), .006); plate(m, o, .010, [i], M, .0025, DV, False); T = M.copy(); T[:3, 3] -= M[:3, 2] * .020; plate(m, i, .001, (), T, .0001, 'black_void', False)
    q = MB(); grid(q, rows(app(M, np.column_stack([i, 0 * i[:, 0] + .008])), app(M, np.column_stack([i, 0 * i[:, 0] - .020]))), cv=True, mat=DV); face(q.p[0], ('to', app(M, [[0, 0, 0]])[0])); m.join(q)
    for y in np.linspace(-h/2 + .013, h/2 - .013, 5): sweep(m, app(M, [(-w/2 + .006, y, .002), (w/2 - .006, y, .002)]), [(-.0050, -.0005), (.0050, -.0005), (.0050, .0010), (-.0050, .0010)], M[:3, 1] * .94 + M[:3, 2] * .34, mat=DV)
    rbox(m, (0, 0, .0045), (.010, .016, .010), .002, 1, M, DV); rbox(m, (w/2 - .0125, 0, .006), (.004, .020, .009), .0015, 1, M, DV)
RADIO = (0, .4385, .640)
def stack():
    """Heater panel, radio, ashtray, switches: the front of the center block."""
    m = MB(); r = MB(); F = xf((0, .4345, .700), unit(V(0, -1, .056)), (1, 0, 0)); plate(m, rpoly([(-.110, -.022, .005), (.110, -.022, .005), (.110, .024, .005), (-.110, .024, .005)], .2), .004, (), F @ xf((0, 0, -.001)), .0012, 'face_heater', False); uvfit_(m, .22, .046, (0, .001))
    for k, (y, x) in enumerate(((.012, -.030), (-.003, .042))): rbox(m, (x, y - .0010, .0045), (.150 if 0 else .012, .0065, .012), .002, 1, F, DB); rbox(m, (-.002, y - .001, .0030), (.118, .0022, .0006), .0001, 1, F, 'black_void')
    lathe(m, [(.0135, .003), (.0135, .009), (.0120, .016), (.0105, .0175), (0, .0175)], 20, F @ xf((.088, 0, 0)), DB); rbox(m, (.088, .006, .0178), (.0016, .009, .001), .0003, 1, F, 'marking_white')
    R = xf((0, .4385, .640), unit(V(0, -1, .056)), (1, 0, 0)); rbox(r, (0, 0, -.020), (.182, .056, .050), .002, 1, R, 'plastic_black'); plate(r, rpoly([(-.0925, -.0285, .003), (.0925, -.0285, .003), (.0925, .0285, .003), (-.0925, .0285, .003)], .2), .005, (), R @ xf((0, 0, .003)), .0012, 'face_radio', False); uvfit_(r, .185, .057)
    for s in (-1, 1): lathe(r, [(.0140, .006), (.0140, .010), (.0110, .011), (.0110, .020), (.0095, .0215), (0, .0215)], 20, R @ xf((s * .076, .002, .002)), DB); lathe(r, [(.0145, .0075), (.0145, .0085)], 20, R @ xf((s * .076, .002, .002)), 'chrome')
    for i in range(5): rbox(r, (-.036 + i * .018, -.0155, .009), (.0150, .0085, .006), .0015, 1, R, DB)
    rbox(r, (0, .006, .0082), (.102, .0125, .001), .0004, 1, R, 'black_void'); A_ = xf((0, .4435, .594), unit(V(0, -1, .056)), (1, 0, 0)); rbox(m, (0, 0, .002), (.150, .030, .010), .003, 2, A_, DB); rbox(m, (0, .008, .009), (.060, .006, .006), .002, 1, A_, DB)
    for i, x in enumerate((-.103, .103)): S_ = xf((x, .4405, .640), unit(V(0, -1, .056)), (1, 0, 0)); [rbox(m, (0, y, .003), (.020, .018, .010), .002, 2, S_, DB) for y in (-.020, .0, .020)]
    return m, r
CL = V(DX, .505, .8420)                                # middle of the instrument panel
CLM = xf(CL, unit(V(0, -1, .32)), (1, 0, 0))
def cluster():
    """Instrument panel under a hood, clear cover, warning lamps, needles apart."""
    m = MB(); n = 25; t = np.linspace(0, 1, n); o = rpoly([(-.182, .800), (-.176, .905, .030), (.176, .905, .030), (.182, .800)], .02, closed=False, arc=6); a = resample(o, n=n); R = []
    for y, k, dz, cr in ((.620, .90, -.022, 0), (.52, .97, -.004, 0), (.440, 1.0, .006, 0), (.420, 1.0, .006, 0), (.412, .992, .003, 0), (.414, .975, -.002, 0), (.425, .965, -.005, 0), (.505, .945, -.012, 0)): z = .80 + (a[:, 1] - .80) * k + dz * (a[:, 1] - .80) / .105 + .010 * (1 - (a[:, 0] / .18) ** 2) * (a[:, 1] - .80) / .105; R.append(np.stack([DX + a[:, 0] * k, np.full(n, y), z], 1))
    g = MB(); grid(g, rows(*R[:5]), mat=DG, ang=40); face(g.p[0], ('from', V(DX, .5, .80))); m.join(g); g = MB(); grid(g, rows(*R[4:]), mat=DB, ang=40); face(g.p[0], ('to', V(DX, .46, .83))); m.join(g)
    pl = rpoly([(-.165, -.052, .010), (.165, -.052, .010), (.163, .046, .014), (-.163, .046, .014)], .05); plate(m, pl, .002, (), CLM @ xf((0, 0, -.004)), .0002, 'face_gauges', False); uvfit_(m, .33, .098, (0, -.003))
    for x, r in ((-.082, .0425), (.062, .0425)): lathe(m, [(r + .003, -.003), (r + .003, .004), (r + .001, .006), (r - .001, .004), (r - .001, -.003)], 36, CLM @ xf((x, -.002, 0)), DB, ang=50)
    b = MB(); rbox(b, (DX, .455, .796), (.352, .100, .016), .006, 2, None, DA); m.join(b); w = MB()
    names = ['oil', 'battery', 'temp', 'brake', 'high_beam', 'indicator']; L = {}
    for i, k in enumerate(names): x = MB(); rbox(x, (-.0375 + i * .0150, -.0385, .0005), (.0120, .0085, .002), .0006, 1, CLM, 'lamp_' + ('red' if k in ('oil', 'battery', 'temp', 'brake') else 'blue' if k == 'high_beam' else 'green')); L[k] = (x, app(CLM, [(-.0375 + i * .0150, -.0385, 0)])[0])
    c = MB(); pc = offset2(ccw(pl), .001); q = panel(c, Flat(CLM @ xf((0, 0, .016))), pc, cell=.09, e=edge(gap=0, r=.0008, fold=.001, seg=1), mat='glass_gauges'); return m, L, c
def needle(l, w=.0024, tail=.010):
    """Points along local +y, turns round local z."""
    m = MB(); plate(m, A([(-w * .5, -tail), (w * .5, -tail), (w * .42, l * .7), (.0004, l), (-.0004, l), (-w * .42, l * .7)]), .0010, (), None, .0002, 'needle_red', False); lathe(m, [(.0052, 0), (.0050, .0030), (.0042, .0038), (0, .0038)], 14, None, DB); return m
class Board:
    """A wide dashboard: padded top, face with vents and a decor strip, glovebox, knee panel, center block turned to the driver.
    W half width; TOP height of the pad; STRIP material of the decor strip or None; TURN degrees the center block looks at the driver; CON half width of the center block; FY where the face stands; LIFT how much higher all of it sits, see raised()."""
    W, TOP, STRIP, TURN, CON, FY, LIFT = .716, .884, 'plastic_gloss', 7, .135, .472, 0
    def __init__(s, **k): vars(s).update(k); s.fy = lambda x: s.FY - .045 * (np.asarray(x) / s.W) ** 2; s.X = np.r_[-s.W, np.linspace(-s.W + .012, s.W - .012, 33), s.W]
    def loft(s, m, sec, xs, mat, d, ang=35): sheet(m, rows(*[np.stack([xs, y(xs) if callable(y) else np.full(len(xs), y), np.full(len(xs), z)], 1) for y, z in sec]), d, 0, mat, ang)
    def dash(s):
        m = MB(); T, W, fy = s.TOP, s.W, s.fy; L_ = s.LIFT; yw = lambda x: WS(x, .895 + L_) - .012; X = s.X; BL, BR = DX - .178, DX + .178; f = lambda o: (lambda x: fy(x) + o)
        top = [(yw, T - .004), (lambda x: yw(x) - .045, T - .002), (f(.13), T), (f(.075), T - .001), (f(.040), T - .004), (f(.014), T - .010), (f(.000), T - .021), (f(-.004), T - .036), (f(.000), T - .050), (f(.012), T - .058), (f(.022), T - .060)]
        cut = lambda a, b: np.r_[a, X[(X > a + .004) & (X < b - .004)], b]; L, M_, R = cut(-W, BL), cut(BL, BR), cut(BR, W)
        for q in (L, R): s.loft(m, top, q, DT, ('from', V(0, fy(0) + .12, T - .10)))
        s.loft(m, top[:4], M_, DT, V(0, 0, 1)); s.loft(m, [(lambda x: yw(x) - .038, T - .003), (lambda x: yw(x) - .036, T + .010), (lambda x: WS(x, .918 + L_) - .020, .9130), (lambda x: WS(x, .926 + L_) - .013, .9240)], np.linspace(-W + .04, W - .04, 21), DT, V(0, -1, .4), 60)
        zs_, zb = T - .118, T - .158          # decor strip between these
        face_ = [(f(.022), T - .060), (f(.020), T - .070), (f(.012), zs_ + .004), (f(.006), zs_)]
        for q in (L, R): s.loft(m, face_, q, DA, V(0, -1, 0)); s.loft(m, [(f(.006), zs_), (f(.0005), zs_ - .001), (f(-.0015), (zs_ + zb) / 2), (f(.0005), zb + .001), (f(.006), zb)], q, s.STRIP or DA, V(0, -1, 0), 30)
        s.loft(m, face_[1:] + [(f(.004), zb)], M_, DB, V(0, -1, 0)); G = (.205, W - .075)
        low = [(f(.006), zb), (f(.000), zb - .006), (f(.004), .640), (f(.012), .585), (f(.022), .566), (f(.045), .556), (f(.14), .556), (lambda x: .74 + 0 * x, .60)]; knee = [(f(.006), zb), (f(.000), zb - .006), (f(.014), .640), (f(.034), .590), (f(.050), .574), (f(.080), .566), (f(.16), .570), (lambda x: .74 + 0 * x, .62)]
        s.loft(m, knee, cut(-W, -.120), DA, V(0, -1, -.4)); s.loft(m, low, np.array([.120, .16, G[0]]), DA, V(0, -1, -.5)); s.loft(m, low, np.array([G[1], G[1] + .03, W]), DA, V(0, -1, -.5)); g = np.linspace(*G, 9); s.loft(m, low[:2] + [(f(.004), zb - .010), (f(.05), zb - .012)], g, DA, V(0, -1, -.6)); s.loft(m, [(f(.05), .588), (f(.010), .586), *low[4:]], g, DA, V(0, -1, -.6))
        for x_, d in ((G[0], 1), (G[1], -1)): q = float(fy(x_)); sheet(m, rows([(x_, q + .001, zb - .008), (x_, q + .010, .586)], [(x_, q + .11, zb - .01), (x_, q + .11, .588)]), V(d, 0, 0), 0, DB)
        for sg in (-1, 1): y = float(fy(W)); o = [(float(yw(W)), T - .004), (y + .07, T - .001), (y + .014, T - .010), (y - .004, T - .036), (y + .02, T - .062), (y + .006, zs_), (y, zb), (y + .008, .62), (y + .040, .570), (.74, .60)]; plate(m, A(o), .003, (), np.array([[0, 0, sg, sg * W], [1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 0, 1.]]), .0006, DA, True)
        for x0 in (-.34, .34): rbox(m, (x0, fy(0) + .215, T + .0005), (.36, .018, .004), .0015, 1, None, DB); [rbox(m, (x0 + u, fy(0) + .215, T + .003), (.003, .016, .002), .0005, 1, None, DA) for u in np.linspace(-.165, .165, 15)]
        for x_ in (-W + .062, W - .062): vent(m, V(x_, float(fy(x_)) + .013, T - .0935), .092, .050)
        T_ = s.turn(); q = MB(); C = s.CON; o = rpoly([(-C, .560, .012), (C, .560, .012), (C, .842, .018), (-C, .842, .018)], .05, arc=3); y0 = .4475; F = lambda P: P + np.stack([0 * P[:, 0], .056 * (P[:, 2] - .64), 0 * P[:, 0]], 1); a = [np.column_stack([o[:, 0] * k, 0 * o[:, 0] + y, .70 + (o[:, 1] - .70) * k]) for y, k in ((y0 + .13, 1), (y0 + .010, 1), (y0 + .003, .985), (y0, .955))]; b = MB(); grid(b, np.stack([F(p) for p in a], 1), cu=True, mat=DA, ang=40); face(b.p[0], ('from', V(0, y0 + .05, .70))); q.join(b); v, t = fill2(a[-1][:, [0, 2]]); P = F(np.column_stack([v[:, 0], 0 * v[:, 0] + y0, v[:, 1]])); b = MB().add(P, t, v[t], None, DA); face(b.p[0], V(0, -1, 0)); q.join(b)
        for x_ in (-.0605, .0605): vent(q, V(x_, y0 + .056 * .14 - .004, .782), .112, .060)
        m.join(q.moved(T_)); return m
    def turn(s): a = math.radians(-s.TURN); c, d = math.cos(a), math.sin(a); T = np.eye(4); T[:2, :2] = [[c, -d], [d, c]]; o = V(0, .52, 0); T[:3, 3] = o - T[:3, :3] @ o; return T
    def stack(s): m, r = stack(); T = s.turn(); return m.moved(T), r.moved(T)
    def glovebox(s):
        """Lid hinged along its lower edge, with an inner tray and a latch."""
        m = MB(); fy = s.fy; zb = s.TOP - .158; x0, x1 = .2075, s.W - .0775; X = np.linspace(x0, x1, 10); z0, z1 = .590, zb - .0135; z = lambda t: lerp(z0, z1, t); y = lambda x, t: fy(x) + lerp(.009, .001, t); P = lambda t, o: np.stack([X, y(X, t) - o, 0 * X + z(t)], 1)
        sheet(m, rows(P(0, -.016), P(0, .001), P(.03, .0035), P(.97, .0035), P(1, .001), P(1, -.016)), V(0, -1, 0), 0, DA, 34); sheet(m, rows(P(.02, -.014), P(.98, -.014)), V(0, 1, 0), 0, DB)
        for x, d in ((x0, -1), (x1, 1)): yy = [(float(y(x, t)) - o, z(t)) for t, o in ((0, -.016), (0, .001), (.03, .0035), (.97, .0035), (1, .001), (1, -.016))]; plate(m, A(yy), .0012, (), np.array([[0, 0, d, x - d * .0012], [1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 0, 1.]]) if d > 0 else np.array([[0, 0, -1., x + .0012], [1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 0, 1.]]), .0003, DA, True)
        for x in (x0 + .006, x1 - .006): q = float(fy(x)); plate(m, A([(q + .018, z0 + .002), (q + .012, z1 - .012), (q + .066, z1 - .05), (q + .085, z0 + .004)]), .0025, (), np.array([[0, 0, 1, x], [1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 0, 1.]]), .0005, DB, True)
        sheet(m, rows(np.stack([X, fy(X) + .018, 0 * X + z0 + .0035], 1), np.stack([X, fy(X) + .085, 0 * X + z0 + .0055], 1)), V(0, 0, 1), .002, DB); xm = (x0 + x1) / 2; rbox(m, (xm, float(y(xm, .84)) - .0035, z(.84)), (.080, .008, .016), .003, 2, None, 'chrome'); return m, V(xm, float(fy(xm)) + .018, z0 + .0005)
    def raised(s):
        """For a car with a higher window line: everything a dashboard file has to define, LIFT meters up. globals().update(Board(...).raised())"""
        d = V(0, 0, s.LIFT); T = np.eye(4); T[:3, 3] = d; up = lambda m: m.moved(T)
        def cl(): m, L, c = cluster(); return up(m), {k: (up(x), p + d) for k, (x, p) in L.items()}, up(c)
        def gb(): m, p = s.glovebox(); return up(m), p + d
        def st(): m, r = s.stack(); return up(m), up(r)
        return dict(dash=lambda: up(s.dash()), stack=st, glovebox=gb, cluster=cl, CL=CL + d, CLM=T @ CLM, RADIO=tuple(V(*RADIO) + d))
