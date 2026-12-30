"""The inside of the Pico. Left-hand drive: the driver sits at x = -0.34."""
from pico_shape import *
from pico_inner import floor_z, smooth_side, door_depth, WELL
from pico_skin import hatch_window
from kit import *
DX = -.340
DA, DB, FA, VI, CA = 'plastic_dash', 'plastic_dash_dark', 'fabric_seat', 'vinyl', 'carpet'
sgnp = lambda v, k: np.sign(v) * np.abs(v) ** k

# ---------------------------------------------------------------- floor
def carpet():
    m = MB(); X = np.r_[-.60, -.56, np.linspace(-.50, -.16, 7), -.13, -.115, -.10, -.085, -.07, -.045, 0]; X = np.r_[X, -X[:-1][::-1]]; Y = np.r_[np.linspace(-.655, -.50, 9), np.linspace(-.44, -.07, 6), -.045, -.03, -.015, 0, .02, .04, .055, .07, .085, np.linspace(.14, .56, 8), np.linspace(.60, .775, 9)]
    xx, yy = np.meshgrid(X, Y, indexing='ij'); f = lambda x, y: np.maximum.reduce([.197 + .115 * sstep((y - .60) / .20), .197 + .160 * sstep((-.555 - y) / .085), .197 + .118 * (1 - sstep((np.abs(x) - .070) / .060))]) + .040 * (1 - sstep((np.abs(y - .02) - .035) / .018)) * sstep((np.abs(x) - .12) / .02)
    z = f(xx, yy) + .010 + .0015 * np.sin(xx * 23 + yy * 11) * np.sin(yy * 17); edge_ = sstep((np.abs(xx) - .575) / .03); z = z + edge_ * .020; sheet(m, np.stack([xx * 1.025, yy, z], 2), V(0, 0, 1), 0, CA, 70)
    # up the bulkhead, behind the pedals
    G = rows(*[np.stack([X * .81, 0 * X + y, 0 * X + z_], 1) for y, z_ in ((.775, .322), (.786, .42), (.786, .56), (.784, .72), (.780, .835))]); G[0, :, 2] = z[:, -1]; sheet(m, G, V(0, -1, 0), 0, CA, 60)
    for s in (-1, 1): sheet(m, rows(*[np.stack([s * (0 * Q_ + x), Q_, 0 * Q_ + z_], 1) for x, z_ in ((.622, .232), (.628, .40), (.640, .62)) for Q_ in [np.linspace(.66, .785, 5)]]), V(-s, 0, 0), 0, CA, 60); sheet(m, np.stack([np.stack([s * np.linspace(.47, .640, 5), 0 * np.zeros(5) + .782, 0 * np.zeros(5) + z_], 1) for z_ in (.25, .45, .70, .84)]), V(0, -1, 0), 0, CA)
    return m
def mats():
    m = MB()
    for s in (-1, 1):
        o = rpoly([(.160, .120, .03), (.540, .120, .03), (.555, .50, .04), (.150, .52, .04)], .05); hs = 0; F = Func(lambda ab, s=s: np.stack([s * ab[:, 0], ab[:, 1], .2105 + .115 * sstep((ab[:, 1] - .60) / .20) + .0035 + .0022 * (np.sin(ab[:, 0] * 2 * np.pi / .026) > .2) * (inside(offset2(ccw(A(o)), .030), ab))], 1), 1); _, N = F(np.array([[.3, .3]])); F.sign = 1 if N[0][2] > 0 else -1
        x = np.arange(.185, .53, .0065); panel(m, Func(lambda ab, s=s: np.stack([s * ab[:, 0], ab[:, 1], .2125 + .0040 + 0 * ab[:, 0]], 1), 1 if s > 0 else -1), o, us=np.linspace(.18, .53, 6), cell=.08, e=edge(gap=0, r=.002, fold=.002), mat='rubber_mat')
        for q in np.arange(.185, .530, .020): sweep(m, [(s * q, .155, .2162), (s * q, .480, .2162)], [(-.0045, 0), (.0045, 0), (.0028, .0026), (-.0028, .0026)], V(0, 0, 1), mat='rubber_mat')
    return m
# ---------------------------------------------------------------- dashboard
def dash():
    """Main molding: top pad, open tray on the passenger side, lower part with center stack."""
    m = MB(); X = np.r_[-.668, -.660, np.linspace(-.62, .62, 27), .660, .668]; e = np.r_[.955, .99, np.ones(27), .99, .955]; yw = lambda x: WS(x, .895) - .035
    def loft(sec, xs, mat, d, ang=35, k=1): R = [np.stack([xs, np.full(len(xs), y) if not callable(y) else y(xs), np.full(len(xs), z)], 1) for y, z in sec]; sheet(m, rows(*R), d, 0, mat, ang)
    top = [(lambda x: yw(x), .878), (lambda x: yw(x) - .04, .880), (lambda x: .60 - .06 * (x / .66) ** 2, .876), (lambda x: .515 - .05 * (x / .66) ** 2, .870), (lambda x: .478 - .05 * (x / .66) ** 2, .862), (lambda x: .462 - .05 * (x / .66) ** 2, .848), (lambda x: .460 - .05 * (x / .66) ** 2, .834), (lambda x: .466 - .05 * (x / .66) ** 2, .822), (lambda x: .480 - .05 * (x / .66) ** 2, .818)]
    loft(top, X, DA, ('from', V(0, .62, .78))); fy = lambda x: .480 - .05 * (x / .66) ** 2
    back = [(lambda x: fy(x), .818), (lambda x: fy(x) + .014, .816), (lambda x: fy(x) + .018, .806), (lambda x: fy(x) + .022, .770), (lambda x: fy(x) + .026, .728)]; loft(back, X, DB, V(0, -1, 0))
    # passenger tray, then the lower molding
    P = np.linspace(.135, .640, 12); loft([(lambda x: fy(x) + .026, .728), (lambda x: fy(x) - .010, .722), (lambda x: fy(x) - .030, .723), (lambda x: fy(x) - .036, .730), (lambda x: fy(x) - .042, .731), (lambda x: fy(x) - .047, .725), (lambda x: fy(x) - .046, .712), (lambda x: fy(x) - .036, .702)], P, DA, V(0, -.3, 1))
    low = [(lambda x: fy(x) - .036, .702), (lambda x: fy(x) - .020, .60), (lambda x: fy(x) - .010, .575), (lambda x: fy(x) + .012, .562), (lambda x: fy(x) + .10, .556), (lambda x: .74 + 0 * x, .60)]; loft(low, np.r_[.135, .20], DA, V(0, -1, -.6)); loft(low, np.r_[.565, .600, .640], DA, V(0, -1, -.6)); G2 = np.linspace(.20, .565, 8); loft([(lambda x: fy(x) - .036, .702), (lambda x: fy(x) - .034, .690), (lambda x: fy(x) + .06, .688)], G2, DA, V(0, 0, -1)); loft([(lambda x: fy(x) - .0195, .597), (lambda x: fy(x) - .010, .575), *low[3:]], G2, DA, V(0, -1, -.6)); loft([(lambda x: fy(x) + .10, .60), (lambda x: fy(x) - .0195, .597)], G2, DB, V(0, 0, 1)); loft([(lambda x: fy(x) + .06, .69), (lambda x: fy(x) + .10, .60)], G2, DB, V(0, -1, 0))
    for x_, d in ((.20, 1), (.565, -1)): f0 = float(fy(x_)); sheet(m, rows([(x_, f0 - .035, .701), (x_, f0 - .0205, .600)], [(x_, f0 + .08, .69), (x_, f0 + .10, .60)]), V(d, 0, 0), 0, DB)
    D = np.linspace(-.640, -.135, 12); loft([(lambda x: fy(x) + .026, .728), (lambda x: fy(x) - .004, .716), (lambda x: fy(x) - .010, .700), (lambda x: fy(x) + .010, .60), (lambda x: fy(x) + .020, .580), (lambda x: fy(x) + .10, .570), (lambda x: .74 + 0 * x, .62)], D, DA, V(0, -1, -.4))
    for s in (-1, 1): o = [(yw(.66), .878), (.46, .872), (.418, .848), (.420, .820), (.438, .728), (.395, .728), (.395, .705), (.415, .575), (.52, .556), (.74, .60)] if s > 0 else [(yw(.66), .878), (.46, .872), (.418, .848), (.420, .820), (.438, .728), (.428, .700), (.448, .580), (.53, .57), (.74, .62)]; plate(m, A([(p[0], p[1]) for p in o]), .003, (), np.array([[0, 0, s, s * .640], [1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 0, 1.]]) if s > 0 else np.array([[0, 0, -1., -.640], [1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 0, 1.]]), .0005, DA, True)
    # demister slots, side and center vents
    for x0 in (-.30, .30): rbox(m, (x0, .690, .8805), (.34, .018, .004), .0015, 1, None, DB); [rbox(m, (x0 + u, .690, .883), (.003, .016, .002), .0005, 1, None, DA) for u in np.linspace(-.155, .155, 14)]
    for x_, w in ((-.585, .078), (.585, .078), (-.052, .088), (.052, .088)): vent(m, V(x_, float(fy(x_)) + .016, .775), w, .062)
    # center stack
    c = V(0, .448, 0); y0 = .448; rbox(m, (0, y0 + .040, .655), (.262, .100, .165), .010, 3, None, DA, taper=lambda P: P * V(1, 1, 1) + np.stack([0 * P[:, 0], .16 * (P[:, 2] + .08) * (P[:, 1] < 0), 0 * P[:, 0]], 1) * -.35); return m
def vent(m, c, w, h):
    """Air outlet with five blades and a thumb wheel."""
    M = xf(c, (0, -1, .06), (1, 0, 0)); o = rpoly([(-w/2, -h/2, .008), (w/2, -h/2, .008), (w/2, h/2, .008), (-w/2, h/2, .008)], .1, arc=3); i = offset2(ccw(o), .006); plate(m, o, .010, [i], M, .0025, DB, False); T = M.copy(); T[:3, 3] -= M[:3, 2] * .020; plate(m, i, .001, (), T, .0001, 'black_void', False)
    q = MB(); grid(q, rows(app(M, np.column_stack([i, 0 * i[:, 0] + .008])), app(M, np.column_stack([i, 0 * i[:, 0] - .020]))), cv=True, mat=DB); face(q.p[0], ('to', app(M, [[0, 0, 0]])[0])); m.join(q)
    for y in np.linspace(-h/2 + .013, h/2 - .013, 5): sweep(m, app(M, [(-w/2 + .006, y, .002), (w/2 - .006, y, .002)]), [(-.0050, -.0005), (.0050, -.0005), (.0050, .0010), (-.0050, .0010)], M[:3, 1] * .94 + M[:3, 2] * .34, mat=DB)
    rbox(m, (0, 0, .0045), (.010, .016, .010), .002, 1, M, DB); rbox(m, (w/2 - .0125, 0, .006), (.004, .020, .009), .0015, 1, M, DB)
def stack():
    """Heater panel, radio, ashtray, switches: the front of the center block."""
    m = MB(); r = MB(); F = xf((0, .4345, .700), unit(V(0, -1, .056)), (1, 0, 0)); plate(m, rpoly([(-.110, -.022, .005), (.110, -.022, .005), (.110, .024, .005), (-.110, .024, .005)], .2), .004, (), F @ xf((0, 0, -.001)), .0012, 'face_heater', False); uvfit_(m, .22, .046, (0, .001))
    for k, (y, x) in enumerate(((.012, -.030), (-.003, .042))): rbox(m, (x, y - .0010, .0045), (.150 if 0 else .012, .0065, .012), .002, 1, F, DB); rbox(m, (-.002, y - .001, .0030), (.118, .0022, .0006), .0001, 1, F, 'black_void')
    lathe(m, [(.0135, .003), (.0135, .009), (.0120, .016), (.0105, .0175), (0, .0175)], 20, F @ xf((.088, 0, 0)), DB); rbox(m, (.088, .006, .0178), (.0016, .009, .001), .0003, 1, F, 'paint_white')
    R = xf((0, .4385, .640), unit(V(0, -1, .056)), (1, 0, 0)); rbox(r, (0, 0, -.020), (.182, .056, .050), .002, 1, R, 'plastic_black'); plate(r, rpoly([(-.0925, -.0285, .003), (.0925, -.0285, .003), (.0925, .0285, .003), (-.0925, .0285, .003)], .2), .005, (), R @ xf((0, 0, .003)), .0012, 'face_radio', False); uvfit_(r, .185, .057)
    for s in (-1, 1): lathe(r, [(.0140, .006), (.0140, .010), (.0110, .011), (.0110, .020), (.0095, .0215), (0, .0215)], 20, R @ xf((s * .076, .002, .002)), DB); lathe(r, [(.0145, .0075), (.0145, .0085)], 20, R @ xf((s * .076, .002, .002)), 'chrome')
    for i in range(5): rbox(r, (-.036 + i * .018, -.0155, .009), (.0150, .0085, .006), .0015, 1, R, DB)
    rbox(r, (0, .006, .0082), (.102, .0125, .001), .0004, 1, R, 'black_void'); A_ = xf((0, .4435, .594), unit(V(0, -1, .056)), (1, 0, 0)); rbox(m, (0, 0, .002), (.150, .030, .010), .003, 2, A_, DB); rbox(m, (0, .008, .009), (.060, .006, .006), .002, 1, A_, DB)
    for i, x in enumerate((-.103, .103)): S_ = xf((x, .4405, .640), unit(V(0, -1, .056)), (1, 0, 0)); [rbox(m, (0, y, .003), (.020, .018, .010), .002, 2, S_, DB) for y in (-.020, .0, .020)]
    return m, r
def uvfit_(m, w, h, o=(0, 0)):
    q = [x for x in m.p if x['mat'].startswith('face')][0]; q['UV'] = (q['UV'] - A(o)) / V(w, h) + .5
CL = V(DX, .505, .8420)                                # middle of the instrument panel
CLM = xf(CL, unit(V(0, -1, .32)), (1, 0, 0))
def cluster():
    """Instrument panel under a hood, clear cover, warning lamps, needles apart."""
    m = MB(); n = 25; t = np.linspace(0, 1, n); o = rpoly([(-.182, .800), (-.176, .905, .030), (.176, .905, .030), (.182, .800)], .02, closed=False, arc=6); a = resample(o, n=n); R = []
    for y, k, dz, cr in ((.620, .90, -.022, 0), (.52, .97, -.004, 0), (.440, 1.0, .006, 0), (.420, 1.0, .006, 0), (.412, .992, .003, 0), (.414, .975, -.002, 0), (.425, .965, -.005, 0), (.505, .945, -.012, 0)): z = .80 + (a[:, 1] - .80) * k + dz * (a[:, 1] - .80) / .105 + .010 * (1 - (a[:, 0] / .18) ** 2) * (a[:, 1] - .80) / .105; R.append(np.stack([DX + a[:, 0] * k, np.full(n, y), z], 1))
    g = MB(); grid(g, rows(*R[:5]), mat=DA, ang=40); face(g.p[0], ('from', V(DX, .5, .80))); m.join(g); g = MB(); grid(g, rows(*R[4:]), mat=DB, ang=40); face(g.p[0], ('to', V(DX, .46, .83))); m.join(g)
    pl = rpoly([(-.165, -.052, .010), (.165, -.052, .010), (.163, .046, .014), (-.163, .046, .014)], .05); plate(m, pl, .002, (), CLM @ xf((0, 0, -.004)), .0002, 'face_gauges', False); uvfit_(m, .33, .098, (0, -.003))
    for x, r in ((-.082, .0425), (.062, .0425)): lathe(m, [(r + .003, -.003), (r + .003, .004), (r + .001, .006), (r - .001, .004), (r - .001, -.003)], 36, CLM @ xf((x, -.002, 0)), DB, ang=50)
    b = MB(); rbox(b, (DX, .455, .796), (.352, .100, .016), .006, 2, None, DA); m.join(b); w = MB()
    names = ['oil', 'battery', 'temp', 'brake', 'high_beam', 'indicator']; L = {}
    for i, k in enumerate(names): x = MB(); rbox(x, (-.0375 + i * .0150, -.0385, .0005), (.0120, .0085, .002), .0006, 1, CLM, 'lamp_' + ('red' if k in ('oil', 'battery', 'temp', 'brake') else 'blue' if k == 'high_beam' else 'green')); L[k] = (x, app(CLM, [(-.0375 + i * .0150, -.0385, 0)])[0])
    c = MB(); pc = offset2(ccw(pl), .001); q = panel(c, Flat(CLM @ xf((0, 0, .016))), pc, cell=.09, e=edge(gap=0, r=.0008, fold=.001, seg=1), mat='glass_gauges'); return m, L, c
def needle(l, w=.0024, tail=.010):
    """Points along local +y, turns round local z."""
    m = MB(); plate(m, A([(-w * .5, -tail), (w * .5, -tail), (w * .42, l * .7), (.0004, l), (-.0004, l), (-w * .42, l * .7)]), .0010, (), None, .0002, 'needle_red', False); lathe(m, [(.0052, 0), (.0050, .0030), (.0042, .0038), (0, .0038)], 14, None, DB); return m
# ---------------------------------------------------------------- steering
WC = V(DX, .262, .792); WA = unit(V(0, -.905, .425))   # wheel center; axis toward the driver
WM_ = xf(WC, WA, (1, 0, 0))
def wheel():
    m = MB(); M = WM_; R = .180; t = np.arange(56) / 56 * 2 * np.pi; prof = [(.0118 * math.cos(a), .0135 * math.sin(a)) for a in np.arange(9) / 9 * 2 * np.pi]; sweep(m, app(M, np.stack([R * np.cos(t), R * np.sin(t), 0 * t], 1)), prof, M[:3, 2], True, mat='wheel_rim', ang=60)
    for k in range(12): a = -np.pi/2 + (k - 5.5) * .055 if False else 0
    for s in (-1, 1):                                   # two flat spokes, slightly dropped
        P = smooth_path([(s * .050, -.012, -.028), (s * .095, -.016, -.022), (s * .140, -.012, -.010), (s * (R - .004), -.004, -.001)], n=9); sweep(m, app(M, P), rpoly([(-.030, -.0055, .004), (.030, -.0055, .004), (.030, .0055, .004), (-.030, .0055, .004)], .1, arc=2), M[:3, 2], mat='wheel_rim', scale=np.stack([np.interp(np.linspace(0, 1, 9), [0, .5, 1], [1.10, .82, .92]), np.linspace(1.1, .8, 9)], 1))
    rbox(m, (0, -.012, -.024), (.142, .104, .034), .012, 3, M, 'wheel_rim', taper=lambda P: P + np.stack([0 * P[:, 0], 0 * P[:, 0], .010 * (1 - (P[:, 0] / .071) ** 2) * (P[:, 2] > 0)], 1)); rbox(m, (0, -.012, -.0055), (.112, .074, .012), .005, 2, M, DB); lathe(m, [(.024, -.110), (.026, -.050), (.032, -.038)], 18, M, DB)
    from pico_trim import badge
    m.join(badge(M @ xf((0, -.012, .0005)), .52)); return m
def column():
    m = MB(); M = WM_; rbox(m, (0, -.012, -.140), (.088, .098, .150), .016, 3, M, DA); rbox(m, (0, -.036, -.165), (.062, .040, .130), .010, 2, M, DA); lathe(m, [(.021, -.21), (.021, -.47), (0, -.47)][::-1], 14, M, 'steel_black'); tube(m, app(M, [(0, 0, -.46), (0, 0, -.62)]), .009, 10, 'steel_bare')
    a = M[:3, 3] - WA * .60; tube(m, [a, V(-.14, .905, .42)], .008, 8, 'steel_bare'); st = {}
    for s, nm in ((-1, 'stalk_l'), (1, 'stalk_r')): q = MB(); P = smooth_path([(s * .040, .006, -.098), (s * .085, .010, -.092), (s * .150, .016, -.080)], n=8); tube(q, app(M, P), [.0042, .0044, .0050, .0058], 10, DB); T = P[-1] - P[-2]; lathe(q, [(.0062, -.004), (.0086, .002), (.0086, .022), (.0065, .026), (0, .0265)], 14, xf(app(M, [P[-1]])[0], M[:3, :3] @ unit(T)), DB); rbox(q, (.0086, 0, .012), (.001, .0025, .012), .0003, 1, xf(app(M, [P[-1]])[0], M[:3, :3] @ unit(T)), 'paint_white'); st[nm] = (q, app(M, [P[0]])[0])
    k = xf(app(M, [(.045, -.030, -.150)])[0], unit(M[:3, :3] @ V(1, 0, .55)), WA); lathe(m, [(.0185, -.03), (.0185, .012), (.0165, .015), (.0125, .015)], 20, k, DB); b = MB(); lathe(b, [(.0125, .013), (.0125, .0165), (.0110, .0180), (0, .0180)], 20, k, 'steel_zinc'); rbox(b, (0, 0, .0183), (.0018, .0090, .0010), .0003, 1, k, 'black_void'); return m, st, b, k
def key(k):
    m = MB(); o = rpoly([(-.012, .006, .003), (-.0125, .026, .006), (.0125, .026, .006), (.012, .006, .003)], .1); T = k @ np.array([[0, 0, 1, -.0022], [1, 0, 0, 0], [0, 1, 0, .018], [0, 0, 0, 1.]]); plate(m, o, .0044, [circle2((0, .021), .0035, 10)], T, .001, 'plastic_black'); rbox(m, (0, 0, .020), (.0022, .0085, .012), .0004, 1, k, 'steel_zinc'); P = app(k, [(0, .003, .042), (0, .006, .030), (0, .016, .012), (0, .022, -.012), (0, .020, -.030)]); return m
def pedals():
    o = {}
    for nm, x, w, py, pz, ay in (('pedal_clutch', -.440, .052, .628, .345, .705), ('pedal_brake', -.345, .058, .628, .345, .705)):
        m = MB(); top = V(x, ay, .560); pad = V(x, py - .012, pz); sweep(m, smooth_path([top, V(x, .695, .47), V(x, .668, .40), pad + V(0, .016, .004)], n=9), [(-.0035, -.011), (.0035, -.011), (.0035, .011), (-.0035, .011)], V(1, 0, 0), mat='steel_black'); M = xf(pad, unit(V(0, -.80, .60)), (1, 0, 0)); rbox(m, (0, 0, .000), (w, .046, .006), .002, 1, M, 'steel_black'); rbox(m, (0, 0, .0055), (w + .004, .050, .009), .003, 2, M, 'rubber_pedal'); [rbox(m, (0, v, .0105), (w - .010, .0038, .003), .0008, 1, M, 'rubber_pedal') for v in np.linspace(-.017, .017, 5)]
        lathe(m, [(0, -.018), (.011, -.018), (.011, .018), (0, .018)], 14, xf(top, (1, 0, 0)), 'steel_black'); o[nm] = (m, top)
    m = MB(); x = -.245; top = V(x, .735, .540); tube(m, smooth_path([top, V(x, .725, .46), V(x + .004, .706, .385), V(x + .004, .692, .345)], n=8), .0045, 8, 'steel_black'); M = xf(V(x + .004, .680, .318), unit(V(0, -.82, .57)), (1, 0, 0)); rbox(m, (0, 0, .003), (.044, .100, .008), .003, 2, M, 'rubber_pedal'); [rbox(m, (0, v, .0075), (.034, .0035, .002), .0006, 1, M, 'rubber_pedal') for v in np.linspace(-.040, .040, 9)]; o['pedal_throttle'] = (m, top)
    b = MB(); rbox(b, (-.392, .742, .565), (.170, .060, .070), .004, 1, None, 'steel_black'); return o, b
def levers():
    g = MB(); p = V(0, .250, .325); q = smooth_path([p, p + V(0, .004, .10), p + V(0, -.018, .19)], n=8); tube(g, q, .0055, 10, 'steel_black'); K = xf(q[-1], q[-1] - q[-2]); lathe(g, [(.008, -.030), (.013, -.018), (.0165, .0), (.0195, .014), (.0205, .024), (.0185, .034), (.0120, .0405), (0, .042)], 20, K, DB); lathe(g, [(.0125, .0408), (.0118, .0416), (0, .0424)], 18, K, 'face_knob'); u = g.p[-1]; L = app(np.linalg.inv(K), u['P'])[u['F']]; u['UV'] = L[..., :2] / .025 + .5
    lathe(g, [(.0, .075), (.0098, .072), (.018, .064), (.0165, .058), (.027, .050), (.0245, .043), (.038, .034), (.0350, .026), (.050, .014)][::-1], 20, xf(p + V(0, 0, -.012)), 'rubber'); bz = MB(); rbox(bz, (0, .250, .3305), (.128, .165, .012), .005, 2, None, DA)
    h = MB(); hp = V(0, -.085, .345); P = smooth_path([hp, hp + V(0, -.06, .016), hp + V(0, -.115, .040)], n=7); sweep(h, P, [(-.008, -.011), (.008, -.011), (.008, .011), (-.008, .011)], V(0, .2, 1), mat='steel_black'); d = unit(P[-1] - P[-2]); H_ = xf(P[-1], d, (1, 0, 0)); lathe(h, [(.0125, -.004), (.0145, .004), (.0135, .020), (.0148, .045), (.0140, .080), (.0155, .108), (.0125, .114), (.0065, .115)], 18, H_, DB); lathe(h, [(.0055, .112), (.0055, .124), (.0045, .1255), (0, .1255)], 12, H_, 'chrome'); b2 = MB(); rbox(b2, (0, -.105, .331), (.074, .150, .018), .007, 2, None, DA); return g, p, bz, h, hp, b2
