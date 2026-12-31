"""The cab and the load bay of the Loaf: an upright dash with an open shelf, narrow seats on steel boxes, rubber floor, bare metal behind."""
from common_cabin import *
from car import *
from kit import *
HB_ = 'hardboard'
W_D, ZT = .604, .972                                   # half width of the dash, height of its pad
fy = lambda x: .508 - .030 * (np.asarray(x) / W_D) ** 2          # its front edge
yw = lambda x: WS(x, 1.000) - .014
BL, BR = DX - .172, DX + .172                          # the instruments stand here
SIDEWAYS = lambda x, s=1: np.array([[0, 0, float(s), x], [1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 0, 1.]])          # plate drawn in (y, z), at x
def two_(m, a, b): m.join(a); m.join(b)
def loft(m, sec, xs, mat, d, ang=35): xs = A(xs, float); sheet(m, rows(*[np.stack([xs, y(xs) if callable(y) else np.full(len(xs), y), np.full(len(xs), z)], 1) for y, z in sec]), d, 0, mat, ang)
off = lambda o: (lambda x: fy(x) + o)
SHELF = ZT - .176                                      # floor of the open shelf
def dash():
    m = MB(); X = np.r_[-W_D, -W_D + .008, np.linspace(-.56, .56, 27), W_D - .008, W_D]; Xl, Xm, Xr = np.r_[X[X < BL], BL], np.r_[BL, X[(X > BL) & (X < BR)], BR], np.r_[BR, X[X > BR]]
    pad = [(yw, ZT), (lambda x: yw(x) - .05, ZT + .002), (off(.120), ZT + .001), (off(.050), ZT - .001), (off(.018), ZT - .006), (off(.004), ZT - .017), (off(0), ZT - .032), (off(.001), ZT - .046), (off(.007), ZT - .055), (off(.017), ZT - .058)]
    for q in (Xl, Xr): loft(m, pad, q, DT, ('from', V(0, .66, .88)))
    loft(m, [*pad[:4], (off(.040), ZT - .002)], Xm, DT, V(0, 0, 1)); lip_ = [(lambda x: yw(x) - .034, .0018), (lambda x: yw(x) - .033, .014), (lambda x: yw(x) - .030, .024), (lambda x: WS(x, ZT + .040) - .020, .035), (lambda x: WS(x, ZT + .048) - .013, .046)]; XX = np.linspace(-1, 1, 23)          # the lip along the glass runs on until it is behind the covers of the pillars
    sheet(m, rows(*[np.stack([XX * (float(XS(ZT + h)) - .006), y(XX * (float(XS(ZT + h)) - .006)), 0 * XX + ZT + h], 1) for y, h in lip_]), V(0, -1, .4), 0, DT, 60)
    # two long grooves in the pad
    for o in (.075, .150): P = np.stack([Xr, fy(Xr) + o, 0 * Xr + ZT + .0016], 1); sweep(m, P, [(-.0012, 0), (.0012, 0)], V(0, 0, 1), mat='black_void')
    # open shelf from the instruments to the right end: ceiling, back, floor, lip
    loft(m, [(off(.017), ZT - .058), (off(.130), ZT - .060), (off(.140), ZT - .070), (off(.142), SHELF + .012), (off(.132), SHELF), (off(.012), SHELF - .002)], Xr, DB, ('to', V(.2, .56, ZT - .11)), 40); lip = [(off(.012), SHELF - .002), (off(.006), SHELF + .010), (off(-.002), SHELF + .013), (off(-.011), SHELF + .011), (off(-.015), SHELF + .003), (off(-.014), SHELF - .008)]; loft(m, lip, Xr, DA, V(0, -.4, 1), 60)
    # rubber mat with ribs on the shelf
    for u in np.linspace(.030, .118, 8): loft(m, [(off(u - .004), SHELF + .0004), (off(u - .0025), SHELF + .0026), (off(u + .0025), SHELF + .0026), (off(u + .004), SHELF + .0004)], np.linspace(.150, .470, 6), 'rubber_mat', V(0, 0, 1), 30)
    # lower molding: passenger side round the glovebox, driver's side closed up to the pad
    f0, f1, f2 = off(-.014), off(-.002), off(.010); zg, zl = SHELF - .008, SHELF - .148; under = [(f1, zl), (f2, zl - .014), (off(.030), zl - .022), (off(.110), zl - .024), (.700, zl + .02)]
    a, b = .172, .566; loft(m, [(f0, zg), (off(-.0135), zg - .012)], np.linspace(a, b, 8), DA, V(0, -1, 0)); [loft(m, [(f0, zg), *under], q, DA, V(0, -1, -.6)) for q in ((BR, -.13), (.13, a), (b, .586, W_D))]; loft(m, [(off(-.003), zl + .008), *under], np.linspace(a, b, 8), DA, V(0, -1, -.6)); G = np.linspace(a, b, 6)
    loft(m, [(off(-.0135), zg - .012), (off(.090), zg - .014)], G, DB, V(0, 0, -1)); loft(m, [(off(.090), zg - .014), (off(.120), zl + .010)], G, DB, V(0, -1, 0)); loft(m, [(off(.120), zl + .010), (off(-.003), zl + .008)], G, DB, V(0, 0, 1))
    for x_, d in ((a, 1), (b, -1)): f = float(fy(x_)); sheet(m, rows([(x_, f - .0135, zg - .012), (x_, f - .003, zl + .008)], [(x_, f + .090, zg - .014), (x_, f + .120, zl + .010)]), V(d, 0, 0), 0, DB)
    Dl = np.r_[X[X < BL], np.linspace(BL, BR, 9)]; loft(m, [(off(.017), ZT - .058), (off(.016), ZT - .064), (off(.010), ZT - .070), (off(-.002), ZT - .110), (off(-.014), SHELF - .008), (off(-.004), zl + .03), (off(.006), zl + .006), (off(.020), zl - .004), (off(.100), zl - .008), (.700, zl + .03)], Dl, DA, V(0, -1, -.3))
    e = [(yw(W_D), ZT), (.52, ZT - .004), (float(fy(W_D)), ZT - .022), (float(fy(W_D)), ZT - .046), (float(fy(W_D)) + .016, ZT - .060), (float(fy(W_D)) - .014, SHELF - .004), (float(fy(W_D)) + .008, zl - .012), (float(fy(W_D)) + .11, zl - .024), (.70, zl + .02)]
    for s in (-1, 1): plate(m, A(e), .003, (), SIDEWAYS(s * W_D - .0015), .0005, DA, True)
    # box in the middle of the shelf with two vents, and one vent at each end
    for x_, w in ((0, .204), (.550, .108)): c = V(x_, float(fy(x_)) + .062, (ZT - .058 + SHELF) / 2); rbox(m, c, (w, .134, ZT - .056 - SHELF), .006, 2, None, DA)
    for x_, w in ((-.049, .086), (.049, .086), (.550, .092)): vent(m, V(x_, float(fy(x_)) - .0055, (ZT - .058 + SHELF) / 2 + .002), w, .078, .02)
    vent(m, V(-.546, float(fy(-.546)) - .0075, ZT - .117), .086, .072, .17)
    # demister slots, fuse cover, parting lines
    for x0 in (-.28, .28): rbox(m, (x0, .735, ZT + .0025), (.34, .018, .004), .0015, 1, None, DB); [rbox(m, (x0 + u, .735, ZT + .005), (.003, .016, .002), .0005, 1, None, DA) for u in np.linspace(-.155, .155, 14)]
    q = lambda x, z: V(x, float(fy(x)) + lerp(-.014, -.004, (SHELF - .008 - z) / (SHELF - .008 - zl - .03)), z); zc = lerp(SHELF - .008, zl + .03, .52); n = unit(V(0, -1, .09)); Mf = xf(q(-.545, zc) + n * .0010, n, (1, 0, 0)); o = rpoly([(-.040, -.034, .006), (.040, -.034, .006), (.040, .034, .006), (-.040, .034, .006)], .1, arc=3); plate(m, o, .0022, (), Mf, .0010, DA, False); sweep(m, app(Mf, np.column_stack([offset2(ccw(o), -.0015), 0 * o[:, 0] + .0002])), [(-.0010, 0), (.0010, 0)], n, True, mat='black_void'); lathe(m, [(.0065, .0020), (.0060, .0034), (.0020, .0036), (0, .0030)], 12, Mf @ xf((.026, 0, 0)), DB)
    for x_ in (-.478, -.158): sweep(m, A([q(x_, z_) - V(0, .0006, 0) for z_ in np.linspace(zl + .032, SHELF - .010, 4)]), [(-.0009, 0), (.0009, 0)], V(0, -1, .1), mat='black_void')
    # center block under the shelf
    rbox(m, (0, float(fy(0)) + .014, SHELF - .090), (.250, .110, .170), .008, 3, None, DA); return m
def vent(m, c, w, h, tilt=.06):
    """Square air outlet with upright vanes and a flat knob."""
    M = xf(c, unit(V(0, -1, tilt)), (1, 0, 0)); o = rpoly([(-w/2, -h/2, .005), (w/2, -h/2, .005), (w/2, h/2, .005), (-w/2, h/2, .005)], .1, arc=3); i = offset2(ccw(o), .006); plate(m, o, .010, [i], M, .0025, DV, False); T = M.copy(); T[:3, 3] -= M[:3, 2] * .016; plate(m, i, .001, (), T, .0001, 'black_void', False)
    q = MB(); grid(q, rows(app(M, np.column_stack([i, 0 * i[:, 0] + .008])), app(M, np.column_stack([i, 0 * i[:, 0] - .016]))), cv=True, mat=DV); face(q.p[0], ('to', app(M, [[0, 0, 0]])[0])); m.join(q)
    for x in np.linspace(-w/2 + .014, w/2 - .014, 6): sweep(m, app(M, [(x, -h/2 + .006, .001), (x, h/2 - .006, .001)]), [(-.0050, -.0006), (.0050, -.0006), (.0050, .0006), (-.0050, .0006)], unit(M[:3, 0] * .92 + M[:3, 2] * .38), mat=DV)
    sweep(m, app(M, [(-w/2 + .006, 0, .005), (w/2 - .006, 0, .005)]), [(-.0022, -.0022), (.0022, -.0022), (.0022, .0022), (-.0022, .0022)], M[:3, 2], mat=DV); rbox(m, (0, 0, .0075), (.016, .011, .008), .002, 1, M, DB)
def glovebox():
    """Lid under the shelf, hinged along its lower edge, with a tray behind it and a finger slot."""
    m = MB(); x0, x1 = .1745, .5635; z0, z1 = SHELF - .137, SHELF - .0225; X = np.linspace(x0, x1, 9); y = lambda x, t: fy(x) - .0035 - .0105 * t; P = lambda t, o: np.stack([X, y(X, t) - o, 0 * X + lerp(z0, z1, t)], 1); K = ((0, -.014), (0, .001), (.03, .0035), (.97, .0035), (1, .001), (1, -.014))
    sheet(m, rows(*[P(t, o) for t, o in K]), V(0, -1, 0), 0, DA, 34); sheet(m, rows(P(.02, -.012), P(.98, -.012)), V(0, 1, 0), 0, DB)
    for x, s in ((x0, -1), (x1, 1)): plate(m, A([(float(y(x, t)) - o, lerp(z0, z1, t)) for t, o in K]), .0012, (), SIDEWAYS(x - .0006), .0003, DA, True)
    for x in (x0 + .006, x1 - .006): f = float(fy(x)); plate(m, A([(f + .012, z0 + .002), (f + .000, z1 - .012), (f + .055, z1 - .055), (f + .070, z0 + .006)]), .0025, (), SIDEWAYS(x), .0005, DB, True)
    sheet(m, rows(np.stack([X, fy(X) + .010, 0 * X + z0 + .0035], 1), np.stack([X, fy(X) + .070, 0 * X + z0 + .0060], 1)), V(0, 0, 1), .002, DB); xm = (x0 + x1) / 2
    M = xf((xm, float(y(xm, .80)) - .0030, lerp(z0, z1, .80)), unit(V(0, -1, .09)), (1, 0, 0)); rbox(m, (0, 0, .001), (.092, .022, .008), .003, 2, M, DB); rbox(m, (0, -.001, .0048), (.074, .009, .0016), .0006, 1, M, 'black_void'); return m, V(xm, float(fy(xm)) + .001, z0 + .0005)
_F0 = float(fy(0)) - .041                              # front of the center block
RADIO = (0, _F0 - .009, SHELF - .110)
def stack():
    """Heater levers, radio, ashtray and switches on the center block."""
    m = MB(); r = MB(); n = unit(V(0, -1, .056)); F_ = xf((0, _F0 - .001, SHELF - .042), n, (1, 0, 0)); plate(m, rpoly([(-.110, -.022, .005), (.110, -.022, .005), (.110, .024, .005), (-.110, .024, .005)], .2), .004, (), F_ @ xf((0, 0, -.001)), .0012, 'face_heater', False); uvfit_(m, .22, .046, (0, .001))
    for y, x in ((.012, -.030), (-.003, .042)): rbox(m, (x, y - .001, .0045), (.012, .0065, .012), .002, 1, F_, DB); rbox(m, (-.002, y - .001, .0030), (.118, .0022, .0006), .0001, 1, F_, 'black_void')
    lathe(m, [(.0135, .003), (.0135, .009), (.0120, .016), (.0105, .0175), (0, .0175)], 20, F_ @ xf((.088, 0, 0)), DB); rbox(m, (.088, .006, .0178), (.0016, .009, .001), .0003, 1, F_, 'marking_white')
    R = xf(RADIO, n, (1, 0, 0)); rbox(r, (0, 0, -.020), (.182, .056, .050), .002, 1, R, 'plastic_black'); plate(r, rpoly([(-.0925, -.0285, .003), (.0925, -.0285, .003), (.0925, .0285, .003), (-.0925, .0285, .003)], .2), .005, (), R @ xf((0, 0, .003)), .0012, 'face_radio', False); uvfit_(r, .185, .057)
    for s in (-1, 1): lathe(r, [(.0140, .006), (.0140, .010), (.0110, .011), (.0110, .020), (.0095, .0215), (0, .0215)], 20, R @ xf((s * .076, .002, .002)), DB); lathe(r, [(.0145, .0075), (.0145, .0085)], 20, R @ xf((s * .076, .002, .002)), 'chrome')
    for i in range(5): rbox(r, (-.036 + i * .018, -.0155, .009), (.0150, .0085, .006), .0015, 1, R, DB)
    rbox(r, (0, .006, .0082), (.102, .0125, .001), .0004, 1, R, 'black_void'); A_ = xf((0, _F0 + .001, SHELF - .158), n, (1, 0, 0)); rbox(m, (0, 0, .002), (.200, .024, .010), .003, 2, A_, DB); rbox(m, (0, .006, .009), (.060, .005, .006), .002, 1, A_, DB)
    # row of switches between the instruments and the block: wipers, rear window, hazard
    for i, x in enumerate((-.232, -.204, -.176)): z = SHELF - .040; S_ = xf((x, float(fy(x)) - .013, z), unit(V(0, -1, .09)), (1, 0, 0)); rbox(m, (0, 0, .002), (.025, .032, .006), .002, 1, S_, DB); rbox(m, (0, .003, .006), (.018, .022, .006), .002, 2, S_ @ xf((0, 0, 0), (0, .15, 1)), 'cable_red' if i == 2 else DB); rbox(m, (0, .009, .0098), (.008, .0014, .0006), .0002, 1, S_, 'marking_white')
    return m, r
CL = V(DX, .537, .9660)                                # middle of the instrument panel
CLM = xf(CL, unit(V(0, -1, .44)), (1, 0, 0))
NEEDLES = ('needle_speed', 0, (0, -.002, .003), 128), ('needle_temp', 1, (-.105, .014, .003), 68), ('needle_fuel', 1, (-.105, -.026, .003), 68)
def cluster():
    """Instruments in a square-cornered box on the pad, with a clear cover, warning lamps and needles apart."""
    m = MB(); n = 25; t = np.linspace(0, 1, n); z0 = ZT - .058; h = .126; o = rpoly([(-.176, 0), (-.172, h, .016), (.172, h, .016), (.176, 0)], .02, closed=False, arc=6); a = resample(o, n=n); a[np.argmin(np.linalg.norm(a - [-.168, h - .004], axis=1))] = (-.1672, h - .0048); a[np.argmin(np.linalg.norm(a - [.168, h - .004], axis=1))] = (.1672, h - .0048); R = []
    for y, k, dz in ((.715, .93, -.030), (.620, .985, -.010), (.530, 1.0, .004), (.496, 1.0, .006), (.486, .992, .003), (.488, .978, -.003), (.498, .968, -.006), (.550, .95, -.010)): R.append(np.stack([DX + a[:, 0] * k, np.full(n, y), z0 + a[:, 1] * k + dz * a[:, 1] / h], 1))
    g = MB(); grid(g, rows(*R[:5]), mat=DT, ang=40); face(g.p[0], ('from', V(DX, .55, z0))); m.join(g); g = MB(); grid(g, rows(*R[4:]), mat=DB, ang=40); face(g.p[0], ('to', V(DX, .49, z0 + .04))); m.join(g)
    for u in np.linspace(-.12, .12, 7): sweep(m, A([(DX + u * k, y, z0 + h * k + dz + .0004) for y, k, dz in ((.705, .932, -.029), (.620, .985, -.010), (.530, 1.0, .004), (.508, 1.0, .0055))]), [(-.0045, 0), (.0045, 0), (.003, .0022), (-.003, .0022)], V(0, 0, 1), mat=DT)
    pl = rpoly([(-.162, -.050, .008), (.162, -.050, .008), (.160, .046, .010), (-.160, .046, .010)], .05); plate(m, pl, .002, (), CLM @ xf((0, 0, -.004)), .0002, 'face_gauges', False); uvfit_(m, .33, .098, (0, -.003)); r = .0425; lathe(m, [(r + .003, -.003), (r + .003, .004), (r + .001, .006), (r - .001, .004), (r - .001, -.003)], 36, CLM @ xf((0, -.002, 0)), DB, ang=50)
    b = MB(); rbox(b, (DX, .482, z0 - .003), (.350, .088, .018), .006, 2, None, DA); m.join(b); L = {}
    for i, k in enumerate(('oil', 'battery', 'temp', 'brake', 'high_beam', 'indicator')): x = MB(); p = (.0805 + .026 * (i % 3), .0205 - .036 * (i // 3)); rbox(x, (*p, .0005), (.0200, .0110, .002), .0006, 1, CLM, 'lamp_' + ('red' if i < 4 else 'blue' if k == 'high_beam' else 'green')); L[k] = (x, app(CLM, [(*p, 0)])[0])
    c = MB(); panel(c, Flat(CLM @ xf((0, 0, .016))), offset2(ccw(pl), .001), cell=.09, e=edge(gap=0, r=.0008, fold=.001, seg=1), mat='glass_gauges'); return m, L, c
def needle(l, w=.0024, tail=.010):
    m = MB(); plate(m, A([(-w * .5, -tail), (w * .5, -tail), (w * .42, l * .7), (.0004, l), (-.0004, l), (-w * .42, l * .7)]), .0010, (), None, .0002, 'needle_red', False); lathe(m, [(.0052, 0), (.0050, .0030), (.0042, .0038), (0, .0038)], 14, None, DB); return m
def carpet():
    """Rubber on the floor instead of carpet. Drawn as in the Pico; the stage bends it to the car."""
    import common_cabin as C; m = C.carpet()
    for q in m.p: q['mat'] = 'rubber_mat'
    return m
def pillars():
    """Covers of the A pillar and the edge over the door. The rest is bare metal: see bay()."""
    import common_cabin as C; m = MB(); C.pillar_a(m); C.kick(m); C.header(m); return m
def belts():
    """The shared strap at the post; the buckle stands on a stalk at the seat, because the seat is high."""
    import common_cabin as C; m = C.belts(); m.p = [q for q in m.p if q['P'][q['F']].reshape(-1, 3)[:, 0].mean() > .30]
    sweep(m, smooth_path([V(.093, -.250, .500), V(.086, -.232, .580), V(.082, -.206, .640)], n=7), [(-.011, -.003), (.011, -.003), (.011, .003), (-.011, .003)], V(1, 0, 0), mat=DB); Bk = xf(V(.080, -.192, .678), unit(V(-.06, .42, .90)), (0, 1, 0)); rbox(m, (0, 0, -.004), (.046, .020, .066), .005, 2, Bk, DB); rbox(m, (0, 0, .029), (.026, .012, .008), .002, 1, Bk, 'cable_red'); return m
SEAT = V(-DX, -.112, .485)                             # where the runners of a seat meet its box; the shared places are (.34, -.215, .270)
def seat():
    """Passenger seat, narrow and upright, one row of five pipes. Drawn round its own place x = -DX."""
    m = MB(); C = SEAT + V(0, 0, .115); M = xf(C, unit(V(0, -.09, 1)), (1, 0, 0)); w = .140; n = 4; sm = np.linspace(-w, w, n + 1); us = np.unique(np.round(np.r_[np.concatenate([[s - .010, s - .004, s + .004, s + .010] for s in sm]), (sm[1:] + sm[:-1]) / 2, -.186, -.168, .168, .186], 4)); bol = lambda x: .016 * sstep((np.abs(x) - w) / .030) * (1 - .6 * sstep((np.abs(x) - .175) / .025)); mt = lambda c: np.where(np.abs(c[:, 0]) < w, 'fabric_seat', 'vinyl')
    h = lambda ab: .070 + pleats(ab[:, 0], w, n, .008) + bol(ab[:, 0]) - .026 * sstep((ab[:, 1] - .13) / .12) + .010 * np.cos(ab[:, 1] * 6); vs = np.r_[-.19, -.14, -.09, -.03, .03, .09, .13, .16, .185, .21]; m.join(soft(M, rpoly([(-.208, -.235, .04), (.208, -.235, .04), (.208, .245, .05), (-.208, .245, .05)], .035), h, .045, us, vs, mt))
    B = xf(C + V(0, -.232, .035), unit(V(0, .955, .295)), (1, 0, 0)); ht = .56; hb = lambda ab: .050 + pleats(ab[:, 0], w, n, .008) * (1 - sstep((ab[:, 1] - .44) / .02)) + bol(ab[:, 0]) * (1 - .8 * sstep((ab[:, 1] - .36) / .12)) + .014 * np.exp(-((ab[:, 1] - .16) / .11) ** 2) - .006 * (1 - sstep((np.abs(ab[:, 1] - .455) - .003) / .008)) * (np.abs(ab[:, 0]) < w)
    B[:3, :3] = B[:3, :3] if (B[:3, 1] @ V(0, 0, 1)) > 0 else B[:3, :3] @ np.diag([-1, -1, 1.]); vs = np.r_[.045, .09, .15, .21, .27, .33, .39, .437, .447, .4525, .4575, .465, .478, .50, .52]; m.join(soft(B, rpoly([(-.204, .0, .04), (.204, .0, .04), (.206, .34, .2), (.186, ht, .055), (-.186, ht, .055), (-.206, .34, .2)], .035), hb, .036, us, vs, mt, side='vinyl'))
    H_ = B @ xf((0, ht + .098, -.005)); hh = lambda ab: .034 + .008 * np.cos(ab[:, 0] * 9) * np.cos(ab[:, 1] * 14); m.join(soft(H_, rpoly([(-.120, -.062, .03), (.120, -.062, .03), (.114, .064, .035), (-.114, .064, .035)], .035), hh, .038, np.linspace(-.085, .085, 6), np.linspace(-.035, .035, 3), lambda c: np.full(len(c), 'vinyl'), side='vinyl'))
    for s in (-1, 1): tube(m, app(B, [(s * .050, ht - .02, -.004), (s * .050, ht + .05, -.004)]), .0055, 8, 'chrome'); lathe(m, [(.012, -.002), (.012, .005), (.0065, .007)], 12, xf(app(B, [(s * .050, ht - .001, -.004)])[0], B[:3, 1]), DB)
    for s in (-1, 1): rbox(m, C + V(s * .213, -.215, .010), (.012, .080, .090), .004, 2, None, 'steel_black'); rbox(m, C + V(s * .180, .0, -.056), (.024, .42, .024), .003, 1, None, 'steel_black'); rbox(m, C + V(s * .180, -.02, -.108), (.036, .47, .014), .003, 1, None, 'steel_black'); rbox(m, C + V(s * .180, -.02, -.096), (.022, .43, .014), .002, 1, None, 'steel_zinc'); [rbox(m, C + V(s * .180, y, -.076), (.020, .05, .034), .003, 1, None, 'steel_black') for y in (-.17, .15)]
    lathe(m, [(.024, 0), (.024, .014), (.020, .018), (0, .018)], 18, xf(C + V(.219, -.205, .012), (1, 0, 0)), DB); tube(m, [C + V(-.176, .225, -.080), C + V(-.176, .272, -.076), C + V(.176, .272, -.076), C + V(.176, .225, -.080)], .005, 8, 'steel_black', ds=.03); return m
def seat_box():
    """Pressed steel box the passenger seat stands on, open toward the back, with a beaded front."""
    m = MB(); x0, x1, y0, y1, z0, z1 = -DX - .222, -DX + .222, SEAT[1] - .275, SEAT[1] + .245, .184, SEAT[2]; r = .014
    lp = lambda e, b=ccw(rpoly([(x0, y0, r), (x1, y0, r), (x1, y1, r), (x0, y1, r)], .06, arc=3)): offset2(b, -e); R = [np.column_stack([lp(e), np.full(len(lp(e)), z)]) for e, z in ((.020, z0 + .001), (.018, z0 + .003), (.004, z0 + .004), (.001, z0 + .010), (0, z1 - .012), (-.004, z1 - .003), (-.012, z1))]; sheet(m, rows(*R), ('from', V(-DX, SEAT[1], .30)), 0, 'steel_black', 40, cv=True); q = lp(-.012); v, t = fill2(q); g = MB().add(np.column_stack([v, np.full(len(v), z1)]), t, v[t], None, 'steel_black'); face(g.p[0], V(0, 0, 1)); m.join(g)
    for z in (.255, .315, .375): sweep(m, [(x0 + .05, y1 + .0005, z), (x1 - .05, y1 + .0005, z)], [(-.010, 0), (.010, 0), (.005, .006), (-.005, .006)], V(0, 1, 0), mat='steel_black', ang=30)
    for s, x in ((-1, x0), (1, x1)): o = rpoly([(y0 + .10, .26, .03), (y1 - .10, .26, .03), (y1 - .10, .41, .03), (y0 + .10, .41, .03)], .05); sweep(m, np.column_stack([np.full(len(o), x + s * .0005), o]), [(-.009, 0), (.009, 0), (.004, .005), (-.004, .005)], V(s, 0, 0), True, mat='steel_black', ang=30)
    for x in (x0 - .010, x1 + .010):
        for y in (y0 + .06, y1 - .06): hexhead(m, xf((x, y, z0 + .004), (0, 0, 1)), .012, .006, 'steel_zinc', True)
    return m
def levers():
    """Long gear lever that comes out of the floor in a rubber boot, handbrake beside the driver's seat."""
    g = MB(); p = V(0, .275, .325); q = smooth_path([p, p + V(0, .012, .10), p + V(0, -.004, .22), p + V(0, -.040, .325)], n=11); tube(g, q, .0065, 10, 'steel_black'); K = xf(q[-1], q[-1] - q[-2]); lathe(g, [(.009, -.030), (.014, -.018), (.0175, .0), (.0215, .014), (.0225, .026), (.0200, .036), (.0125, .0425), (0, .044)], 20, K, DB); lathe(g, [(.0125, .0428), (.0118, .0436), (0, .0444)], 18, K, 'face_knob'); u = g.p[-1]; L = app(np.linalg.inv(K), u['P'])[u['F']]; u['UV'] = L[..., :2] / .025 + .5
    lathe(g, [(.0, .118), (.0105, .115), (.0125, .106), (.024, .096), (.0215, .088), (.036, .076), (.0325, .067), (.048, .054), (.0440, .044), (.062, .030), (.0590, .020), (.074, .006), (.078, .001)][::-1], 24, xf(p + V(0, 0, -.014)), 'rubber'); bz = MB(); rbox(bz, (0, .275, .312), (.176, .180, .010), .004, 2, None, 'steel_black'); [hexhead(bz, xf((sx * .078, .275 + sy * .078, .317), (0, 0, 1)), .010, .005, 'steel_zinc', False) for sx in (-1, 1) for sy in (-1, 1)]
    h = MB(); hp = V(-.052, -.070, .345); P = smooth_path([hp, hp + V(0, -.05, .050), hp + V(0, -.100, .120)], n=7); sweep(h, P, [(-.007, -.012), (.007, -.012), (.007, .012), (-.007, .012)], V(0, .5, 1), mat='steel_black'); d = unit(P[-1] - P[-2]); H_ = xf(P[-1], d, (1, 0, 0)); lathe(h, [(.0125, -.004), (.0145, .004), (.0135, .020), (.0148, .045), (.0140, .080), (.0155, .108), (.0125, .114), (.0065, .115)], 18, H_, DB); lathe(h, [(.0055, .112), (.0055, .124), (.0045, .1255), (0, .1255)], 12, H_, 'chrome')
    b2 = MB()
    for s in (-1, 1): plate(b2, rpoly([(-.13, .300, .01), (-.02, .300, .01), (-.035, .375, .02), (-.095, .375, .02)], .05), .003, (), SIDEWAYS(-.052 + s * .013 - .0015), .0006, 'steel_black', True)
    return g, p, bz, h, hp, b2

# ---- load bay
ZF_ = .440                                             # top of the load floor
YB0 = YE - .0165                                       # where the bare side wall starts, behind the door
def arch_at(y): return ARCH_Z + np.sqrt(np.maximum((RA_R * 1.006) ** 2 - (np.asarray(y, float) - YR) ** 2, 0))
def load_floor():
    """Ribbed steel floor over the whole bay, cut out round the wheel housings, with a lid over the spare wheel. -> floor, lid, riser behind the seats"""
    m = MB(); xw = WALL_R - .002; Fw = wall(); xo = lambda y: float(Fw(np.array([[y, ZF_]]))[0][0, 0]) + .006; dy = math.sqrt((RA_R * 1.006) ** 2 - (ZF_ - ARCH_Z) ** 2); a, b, c, d = -.468, YR + dy + .009, YR - dy - .009, -1.748; w = np.linspace(c - .02, w_tail(np.array([.600]), np.array([ZF_]))[0, 0], 9); W_ = Fw(np.stack([w, 0 * w + ZF_], 1))[0]; W_ = [(p[0] + .005, max(p[1] - .004, d + .002)) for p in W_]
    half = [(xo(a), a), *[(xo(q), q) for q in np.linspace(a, b, 6)[1:-1]], (xo(b), b), (xw, b), (xw, c), (xo(c), c), *W_, (.580, d)]; o = rpoly(half + [(-x, *r) for x, *r in half[::-1]], .05); ribs = np.arange(-4, 5) * .112
    def h(ab): x, y = ab[:, 0], ab[:, 1]; k = sum(1 - sstep((np.abs(x - q) - .013) / .008) for q in ribs); return ZF_ - .006 * (1 - k * sstep((a - .035 - y) / .015) * sstep((y - d - .045) / .015))
    F_ = Func(lambda ab: np.stack([ab[:, 0], ab[:, 1], h(ab)], 1), 1); _, N = F_(np.array([[.04, -1.]])); F_.sign = 1 if N[0][2] > 0 else -1; us = np.sort(np.r_[[q + s for q in ribs for s in (-.021, -.013, .013, .021)], -.53, .53, -.57, .57]); vs = np.r_[-.485, -.503, -.518, np.linspace(-.62, -1.60, 9), -1.688, -1.703]
    L = rpoly([(-.4005, -1.095, .035), (.1705, -1.095, .035), (.1705, -1.665, .035), (-.4005, -1.665, .035)], .05); panel(m, F_, o, [(L, edge(gap=.002, r=.002, fold=.010))], us=us, vs=vs, cell=.12, e=edge(gap=0, r=.003, fold=.003), mat=PB); [tube(m, [(s * (xw - .004), YR + k * .2860, ZF_ + .002), (s * (xo(-1.) + .004), YR + k * .2860, ZF_ + .002)], .0080, 6, PB) for s in (-1, 1) for k in (-1, 1)]; l = MB(); panel(l, F_, L, us=us[(us > -.39) & (us < .16)], vs=vs[(vs > -1.65) & (vs < -1.11)], cell=.12, e=edge(gap=.002, r=.002, fold=.008), mat=PB)
    M = xf((-.117, -1.150, ZF_ - .0055)); rbox(l, (0, 0, .0010), (.076, .046, .0030), .001, 1, M, 'steel_zinc'); t = np.linspace(-.35, math.pi + .35, 15); tube(l, app(M, np.stack([.022 * np.cos(t), .004 - .017 * np.sin(t), 0 * t + .0050], 1)), .0026, 7, 'steel_bare')
    X = np.linspace(-xo(a) - .002, xo(a) + .002, 25); r = MB(); zz = np.array([.186, .240, .252, .262, .274, .318, .330, .340, .352, .396, .428]); dp = np.array([0, 0, .008, .008, 0, 0, .008, .008, 0, 0, 0]); k = sstep((np.abs(X) - .13) / .02) * sstep((.52 - np.abs(X)) / .02); sheet(r, np.stack([np.stack([X * min(1, (float(smooth_side(a, z)) - .014) / X[-1]), a + .001 + e * k, 0 * X + z], 1) for z, e in zip(zz, dp)]), V(0, 1, 0), 0, PB, 34); sheet(r, rows(np.stack([X, 0 * X + a + .001, 0 * X + .428], 1), np.stack([X, 0 * X + a - .003, 0 * X + ZF_ - .002], 1), np.stack([X, 0 * X + a - .014, 0 * X + ZF_ - .0055], 1)), V(0, 1, 1), 0, PB, 40)
    # rings to tie things down
    for sx in (-1, 1):
        for y in (-.545, -1.640): T = xf((sx * (.545 if y > -1 else .520), y, ZF_ - .0055)); rbox(m, (0, 0, .0015), (.046, .030, .003), .001, 1, T, 'steel_zinc'); tube(m, app(T, np.stack([.017 * np.cos(t), .004 + .021 * np.sin(t), 0 * t + .0062], 1)), .0032, 7, 'steel_zinc'); rbox(m, (0, .004, .006), (.026, .008, .008), .002, 1, T, 'steel_zinc')
    return m, l, r
HATS = ((-.520, .024), (-1.128, .024), (-1.420, .020)), ((.972, .018),)          # upright and level stiffeners, (place, half width)
def wall_depth(ab):
    """How far the bare wall stands inside the skin; the stiffeners stand 13 mm proud."""
    y, z = ab[:, 0], ab[:, 1]; hat = lambda t, w: 1 - sstep((np.abs(t) - w) / .010); u = np.maximum.reduce([hat(y - c, w) * sstep((z - .60) / .02) for c, w in HATS[0]] + [hat(z - c, w) * sstep((-.49 - y) / .02) * sstep((y + 1.58) / .02) for c, w in HATS[1]]); return .040 + .036 * (1 - sstep((YB0 - .006 - y) / .030)) + .013 * u
def wall(more=0):
    """The bare wall as a chart, `more` further in."""
    F_ = Func(lambda ab: (lambda p: p[0] - p[1] * (wall_depth(ab) + more)[:, None])(SIDE(ab)), 1); _, N = F_(np.array([[-.9, .80]])); F_.sign = 1 if N[0][0] < 0 else -1; return F_
def wall_lines():
    us = np.sort(np.r_[[c + s * (w + e) for c, w in HATS[0] for s in (-1, 1) for e in (0, .010)], YB0 - .012, YB0 - .024, YB0 - .036, -.62, -.72, -.82, -.92, -1.02, -1.20, -1.28, -1.35, -1.50, -1.56, -1.61, -1.65, -1.69, -1.73, -1.77]); z = float(zs(-1.0))
    return us, np.sort(np.r_[[c + s * (w + e) for c, w in HATS[1] for s in (-1, 1) for e in (0, .010)], .50, .58, .60, .62, .68, .76, z - .004, z + .003, z + .013, z + .026, z + .036, .90, 1.08, 1.20, 1.32, 1.44, 1.56, 1.66])
def closing(m, F_, rear):
    """Sheet from the frame of the door to the front edge of the wall, and from the wall's rear edge to the frame of the tailgate. Without them one looks out past both posts."""
    L = ccw(door_loop(.045)); n = normals2(L); k = L[:, 0] < YE + .030; q = L[k] + n[k] * .0172; x = smooth_side(L[k, 0], L[k, 1]) - .078; i = np.argsort(q[:, 1]); q, x = q[i], x[i]; z = np.linspace(.420, float(RAIL_ROOF(YB0)) - .020, 18)
    y = np.interp(z, q[:, 1], q[:, 0]); y[z > 1.60] = np.interp(1.60, q[:, 1], q[:, 0]); a = np.stack([np.interp(z, q[:, 1], x), y, z], 1); c, _ = F_(np.stack([0 * z + YB0, z], 1)); c[:, 2] = z; sheet(m, rows(a + V(.0005, .002, 0), lerp(a, c, .5) + V(-.003, 0, 0), c + V(.0005, -.002, 0)), V(-1, 0, 0), 0, PB, 60)
    h = ccw(hatch_loop(.05)); n = normals2(h); k = (h[:, 0] > .30) & (h[:, 1] < HT.z(1.24)); g = h[k] + n[k] * .0205; P, N = HATCH(g); e = P - N * .062; e = e[np.argsort(e[:, 2])]; z = np.linspace(.440, 1.735, 18); a = np.stack([np.interp(z, e[:, 2], e[:, 0]), np.interp(z, e[:, 2], e[:, 1]), z], 1)
    c, _ = F_(rear); c = c[np.argsort(c[:, 2])]; c = np.stack([np.interp(z, c[:, 2], c[:, 0]), np.interp(z, c[:, 2], c[:, 1]), z], 1); sheet(m, rows(a + V(-.001, .0005, 0), lerp(a, c, .5) + V(0, .003, 0), c + V(.003, .0005, 0)), V(-.4, 1, 0), 0, PB, 60)
def bay_wall():
    """Bare inner side wall from the door post to the tailgate, with the window in it. Right side; the sliding door's seam is added by slide_inside()."""
    m = MB(); F_ = wall(); top = lambda y: float(RAIL_ROOF(y)) - .020; zz = np.linspace(.430, 1.690, 16); rear = w_tail(0 * zz + .606, zz)
    f = np.stack([np.full(14, YB0), np.linspace(.430, top(YB0), 14)], 1); yt = np.linspace(YB0, rear[-1, 0], 16); o = np.vstack([f, np.stack([yt, np.minimum([top(max(v, -1.66)) for v in yt], 1.745)], 1)[1:-1], rear[::-1], (lambda q: np.stack([q, np.maximum(arch_at(q) + .001, .430)], 1))(np.r_[np.linspace(rear[0, 0], YR - .291, 5)[1:-1], np.linspace(YR - .284, YR + .284, 24), np.linspace(YR + .291, YB0, 8)[:-1]])])
    qw = ccw(quarter_window(.035)); us, vs = wall_lines(); panel(m, F_, o, [(offset2(qw, .012), edge(gap=0, r=.004, fold=.030))], us=us, vs=vs, cell=.09, clear=.3, e=BUTT, mat=PB); closing(m, F_, rear); return m, F_
def boards():
    """Hardboard sheets screwed into the lower fields of the wall, and a rubber edge round the window."""
    m = MB(); D = Func(lambda ab: np.stack([smooth_side(ab[:, 0], ab[:, 1]) - .0550, ab[:, 0], ab[:, 1]], 1), 1); D.sign = 1 if D(np.array([[-.9, .80]]))[1][0][0] < 0 else -1; low = lambda y: max(float(arch_at(y)) + .014, .470)
    for y0, y1 in ((-.560, -1.090), (-1.166, -1.388), (-1.454, -1.560)):
        yy = np.linspace(y0, y1, max(4, int((y0 - y1) / .035))); o = np.vstack([[(y, low(y)) for y in yy], [(y1, .932), (y0, .932)]]); panel(m, D, o, cell=.09, e=edge(gap=0, r=.0012, fold=.0140, seg=1), mat=HB_)
        for y in (y0 - .022, (y0 + y1) / 2, y1 + .022)[::1 if y0 - y1 > .15 else 2]:
            for z in (low(y) + .028, .908): P, Nn = D(np.array([[y, z]])); lathe(m, [(.0085, 0), (.0080, .0016), (.0045, .0024), (0, .0016)], 10, xf(P[0], Nn[0]), 'steel_zinc')
    return m
def slide_inside(F_):
    """Seal, lock lever and grab handle of the sliding door, seen from the bay. Right side only."""
    m = MB(); q = ccw(slide_loop(.05)); k = q[:, 1] > .452; j = np.argmax(np.linalg.norm(np.diff(np.vstack([q[k], q[k][:1]]), axis=0), axis=1)); q = np.roll(q[k], -(j + 1), 0); y = q[:, 0]; q = q[[i for i in range(len(q)) if q[i, 1] > float(arch_at(q[i, 0])) + .010]]; P, N = F_(q); sweep(m, P, circle2((0, .003), .0068, 7), N, mat='rubber')
    P, N = F_(np.array([[-.640, 1.000]])); H_ = xf(P[0] + V(.004, 0, 0), N[0], (0, 1, 0)); rbox(m, (0, 0, .004), (.110, .042, .012), .004, 2, H_, DB); rbox(m, (-.012, .0, .014), (.074, .016, .010), .004, 2, H_, 'chrome'); lathe(m, [(.012, .008), (.012, .018), (0, .019)], 14, H_ @ xf((.034, 0, 0)), DB)
    P, N = F_(np.array([[-.519, 1.20], [-.519, 1.40]])); a = [P[0], P[0] + N[0] * .034 + V(0, 0, .012), P[1] + N[1] * .034 - V(0, 0, .012), P[1]]; tube(m, smooth_path(a, n=15), .0085, 9, DB); [rbox(m, (0, 0, .002), (.026, .034, .008), .003, 1, xf(P[i], N[i], (0, 1, 0)), DB) for i in (0, 1)]; return m
def bay_edges():
    """Cloth strip between wall and headliner, post of the damper, right side."""
    m = MB(); y = np.linspace(YB0 + .010, -1.700, 24); z = np.array([min(float(RAIL_ROOF(max(v, -1.66))) - .020, 1.745) for v in y]); P0, N0 = SIDE(np.stack([y, z], 1)); P0 = P0 - N0 * np.interp(y, [YB0 - .04, YB0], [.041, .074])[:, None]; P1, _ = ROOFC(np.stack([0 * y + RF.x(.545), y], 1), -.034); mid = (P0 + P1) / 2 + V(-.004, 0, -.008); sheet(m, rows(P0 + V(-.001, 0, -.012), P0 + V(-.006, 0, -.002), mid, P1 + V(0, 0, -.002)), V(-1, 0, -.6), 0, 'headliner', 60)
    t = UN.v(.548, -1.206, .598); lathe(m, [(.054, -.004), (.056, -.110), (.062, -.150)][::-1], 22, xf(t), PB)
    # beads of sealer along both edges of the wheel housing
    a = math.asin((ZF_ - .004 - ARCH_Z) / RA_R); a = np.linspace(a, math.pi - a, 24); y = YR + RA_R * 1.004 * np.cos(a); z = ARCH_Z + RA_R * 1.004 * np.sin(a); tube(m, np.stack([0 * y + WALL_R - .0005, y, z], 1), .0042, 5, PB); y = YR + (RA_R * 1.006 + .0072) * np.cos(a); z = ARCH_Z + (RA_R * 1.006 + .0072) * np.sin(a); P, _ = wall()(np.stack([y, z], 1)); tube(m, P, .0060, 5, PB)
    # closes the slit between housing and skin
    a = np.linspace(-.12, math.pi - .05, 20); r_ = lambda R, d: (lambda y, z: (lambda p: p[0] - p[1] * d)(SIDE(np.stack([y, z], 1))))(YR + R * np.cos(a), ARCH_Z + R * np.sin(a)); sheet(m, rows(r_(RA_R - .0005, .016), r_(RA_R - .003, .0015)), ('to', V(.62, YR, ARCH_Z)), 0, 'paint_under')
    # closes the side between the raised floor and the wall, seen from below
    y = np.linspace(RM.y(-.50), YR + RA_R + .004, 6); x = RM.x(.632); c = lambda k, z: np.stack([0 * y + x + k, y, 0 * y + z], 1); sheet(m, rows(c(0, RM.z(.190)), c(0, .432)), V(-1, 0, 0), 0, 'paint_under'); sheet(m, rows(c(.001, RM.z(.190)), c(.001, .432)), V(1, 0, 0), 0, PB); return m
def fuel_cover():
    """Pressed cover over the filler pipe where it crosses the load bay."""
    m = MB(); C_ = V(-.175, -.765, .262); P = smooth_path([C_ + V(.240, -.03, .04), V(.16, -.80, .33), V(.40, -.86, .40), V(.62, -1.05, .60), V(.665, -1.28, .735), V(.715, -1.355, .745)], n=60); P = UN.p(P); k = P[:, 2] > ZF_ - .035; P = resample(P[k], n=16); tube(m, P, .0295, 10, PB, caps=False)
    for i in (4, 9): T = unit(P[i + 1] - P[i - 1]); tube(m, np.stack([P[i] - T * .009, P[i] + T * .009]), .0312, 12, 'steel_zinc')
    return m
def bulkhead():
    """Ladder of steel tube behind the driver, and a rail across the whole bay."""
    m = MB(); y = -.572; T = 'steel_black'; x0 = float(smooth_side(y, 1.0)) - .078; zt = 1.560; L = [(-.024, y, ZF_), (-.024, y, zt - .05), (-.060, y, zt), (-x0 + .105, y, zt), (-x0 + .060, y, zt - .05), (-x0 + .018, y, 1.02), (-x0 + .018, y, ZF_)]
    tube(m, rpoly([(p[0], p[1], p[2], .045 if 0 < i < len(L) - 1 else 0) for i, p in enumerate(L)], .2, closed=False, arc=7), .0125, 10, T)
    for z in (.70, .985, 1.27): tube(m, [(-.024, y, z), (-x0 + (.018 if z < 1.1 else .043), y, z)], .0085, 8, T)
    for x in (-.17, -.31, -.45): tube(m, [(x, y, .70), (x, y, 1.27)], .0060, 7, T)
    for x in (-.024, -x0 + .018): rbox(m, (x, y, ZF_ + .001), (.060, .050, .005), .001, 1, None, T); [hexhead(m, xf((x + u, y + u * .5, ZF_ + .0035), (0, 0, 1)), .010, .005, 'steel_zinc', True) for u in (-.019, .019)]
    return m
