"""Dashboard of the Pico: top, tray, glovebox. Instruments and center block are in common_dash."""
from common_dash import *
from car import *
from kit import *
def dash():
    """Main molding: top pad, open tray on the passenger side, lower part with center stack."""
    m = MB(); X = np.r_[-.668, -.660, np.linspace(-.62, .62, 27), .660, .668]; e = np.r_[.955, .99, np.ones(27), .99, .955]; yw = lambda x: WS(x, .895) - .012
    def loft(sec, xs, mat, d, ang=35, k=1): R = [np.stack([xs, np.full(len(xs), y) if not callable(y) else y(xs), np.full(len(xs), z)], 1) for y, z in sec]; sheet(m, rows(*R), d, 0, mat, ang)
    top = [(lambda x: yw(x), .878), (lambda x: yw(x) - .04, .880), (lambda x: .60 - .06 * (x / .66) ** 2, .876), *[((lambda x, a=a: .575 - .058 * (x / .66) ** 2 - a), .8748 - b) for a, b in ((0, 0), (.0002, .0022), (.0024, .0023), (.0026, .0002))], (lambda x: .515 - .05 * (x / .66) ** 2, .870), (lambda x: .478 - .05 * (x / .66) ** 2, .862), (lambda x: .462 - .05 * (x / .66) ** 2, .848), (lambda x: .460 - .05 * (x / .66) ** 2, .834), (lambda x: .466 - .05 * (x / .66) ** 2, .822), (lambda x: .480 - .05 * (x / .66) ** 2, .818)]
    BL, BR = DX - .178, DX + .178                         # the binnacle stands in the pad: leave it open there
    Xl, Xm, Xr = np.r_[X[X < BL], BL], np.r_[BL, X[(X > BL) & (X < BR)], BR], np.r_[BR, X[X > BR]]
    for q in (Xl, Xr): loft(top, q, DT, ('from', V(0, .62, .78)))
    loft(top[:7], Xm, DT, V(0, 0, 1)); XX = np.linspace(-.64, .64, 21); loft([(lambda x: yw(x) - .034, .8796), (lambda x: yw(x) - .033, .8925), (lambda x: yw(x) - .030, .9020), (lambda x: WS(x, .918) - .020, .9130), (lambda x: WS(x, .926) - .013, .9240)], XX, DT, V(0, -1, .4), 60); fy = lambda x: .480 - .05 * (x / .66) ** 2
    back = [(lambda x: fy(x), .818), (lambda x: fy(x) + .014, .816), (lambda x: fy(x) + .018, .806), (lambda x: fy(x) + .022, .770), (lambda x: fy(x) + .026, .728)]; loft(back, np.r_[-.668, Xl[1:]], DB, V(0, -1, 0)); loft(back, Xr, DB, V(0, -1, 0)); loft(back[2:], Xm, DB, V(0, -1, 0))
    # passenger tray, then the lower molding
    P = np.linspace(.135, .640, 12); loft([(lambda x: fy(x) + .026, .728), (lambda x: fy(x) - .010, .722), (lambda x: fy(x) - .030, .723), (lambda x: fy(x) - .036, .730), (lambda x: fy(x) - .042, .731), (lambda x: fy(x) - .047, .725), (lambda x: fy(x) - .046, .712), (lambda x: fy(x) - .036, .702)], P, DA, V(0, -.3, 1))
    low = [(lambda x: fy(x) - .036, .702), (lambda x: fy(x) - .020, .60), (lambda x: fy(x) - .010, .575), (lambda x: fy(x) + .012, .562), (lambda x: fy(x) + .10, .556), (lambda x: .74 + 0 * x, .60)]; loft(low, np.r_[.135, .20], DA, V(0, -1, -.6)); loft(low, np.r_[.565, .600, .640], DA, V(0, -1, -.6)); G2 = np.linspace(.20, .565, 8); loft([(lambda x: fy(x) - .036, .702), (lambda x: fy(x) - .034, .690), (lambda x: fy(x) + .06, .688)], G2, DA, V(0, 0, -1)); loft([(lambda x: fy(x) - .0195, .597), (lambda x: fy(x) - .010, .575), *low[3:]], G2, DA, V(0, -1, -.6)); loft([(lambda x: fy(x) + .10, .60), (lambda x: fy(x) - .0195, .597)], G2, DB, V(0, 0, 1)); loft([(lambda x: fy(x) + .06, .69), (lambda x: fy(x) + .10, .60)], G2, DB, V(0, -1, 0))
    for x_, d in ((.20, 1), (.565, -1)): f0 = float(fy(x_)); sheet(m, rows([(x_, f0 - .035, .701), (x_, f0 - .0205, .600)], [(x_, f0 + .08, .69), (x_, f0 + .10, .60)]), V(d, 0, 0), 0, DB)
    D = np.linspace(-.640, -.135, 12); loft([(lambda x: fy(x) + .026, .728), (lambda x: fy(x) - .004, .716), (lambda x: fy(x) - .010, .700), (lambda x: fy(x) + .010, .60), (lambda x: fy(x) + .020, .580), (lambda x: fy(x) + .10, .570), (lambda x: .74 + 0 * x, .62)], D, DA, V(0, -1, -.4))
    for s in (-1, 1): o = [(yw(.66), .878), (.46, .872), (.418, .848), (.420, .820), (.438, .728), (.395, .728), (.395, .705), (.415, .575), (.52, .556), (.74, .60)] if s > 0 else [(yw(.66), .878), (.46, .872), (.418, .848), (.420, .820), (.438, .728), (.428, .700), (.448, .580), (.53, .57), (.74, .62)]; plate(m, A([(p[0], p[1]) for p in o]), .003, (), np.array([[0, 0, s, s * .640], [1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 0, 1.]]) if s > 0 else np.array([[0, 0, -1., -.640], [1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 0, 1.]]), .0005, DA, True)
    # cover of the fuse panel under the driver's side, and the parting lines of the lower molding
    def on_low(x, z): f = lambda q: float(fy(q)) - .010 + .20 * (.70 - z); n = unit(np.cross([1, (f(x + .01) - f(x - .01)) / .02, 0], [0, -.20, 1])); n = n if n[1] < 0 else -n; return V(x, f(x), z), n
    p_, n_ = on_low(-.550, .651); Mf = xf(p_ + n_ * .0004, n_, (1, 0, 0)); plate(m, rpoly([(-.074, -.036, .008), (.074, -.036, .008), (.074, .036, .008), (-.074, .036, .008)], .1, arc=3), .0022, (), Mf, .0010, DA, False); sweep(m, app(Mf, [(*q, .0002) for q in rpoly([(-.0755, -.0375, .009), (.0755, -.0375, .009), (.0755, .0375, .009), (-.0755, .0375, .009)], .1, arc=3)]), [(-.0010, 0), (.0010, 0)], n_, True, mat='black_void')
    lathe(m, [(.0065, .0020), (.0060, .0034), (.0020, .0036), (0, .0030)], 12, Mf @ xf((.056, 0, 0)), DB)
    for x_ in (-.462, -.205): q = [on_low(x_, z_) for z_ in (.586, .62, .66, .698)]; sweep(m, A([a + b * .0005 for a, b in q]), [(-.0009, 0), (.0009, 0)], A([b for a, b in q]), mat='black_void')
    # demister slots, side and center vents
    for x0 in (-.30, .30): rbox(m, (x0, .690, .8805), (.34, .018, .004), .0015, 1, None, DB); [rbox(m, (x0 + u, .690, .883), (.003, .016, .002), .0005, 1, None, DA) for u in np.linspace(-.155, .155, 14)]
    for x_, w in ((-.585, .078), (.585, .078), (-.052, .088), (.052, .088)): vent(m, V(x_, float(fy(x_)) + .016, .775), w, .062)
    # center stack
    c = V(0, .448, 0); y0 = .448; rbox(m, (0, y0 + .040, .655), (.262, .100, .165), .010, 3, None, DA, taper=lambda P: P * V(1, 1, 1) + np.stack([0 * P[:, 0], .16 * (P[:, 2] + .08) * (P[:, 1] < 0), 0 * P[:, 0]], 1) * -.35); return m
def glovebox():
    """Lid of the glovebox, hinged along its lower edge, with an inner tray and a latch."""
    m = MB(); fy = lambda x: .480 - .05 * (x / .66) ** 2; x0, x1 = .2025, .5625; X = np.linspace(x0, x1, 9); z = lambda t: .604 + .094 * t; y = lambda x, t: fy(x) - .020 - .0155 * t; P = lambda t, o: np.stack([X, y(X, t) - o, 0 * X + z(t)], 1)
    sheet(m, rows(P(0, -.016), P(0, .001), P(.03, .0035), P(.97, .0035), P(1, .001), P(1, -.016)), V(0, -1, 0), 0, DA, 34); sheet(m, rows(P(.02, -.014), P(.98, -.014)), V(0, 1, 0), 0, DB)
    for x, d in ((x0, -1), (x1, 1)): yy = [(float(y(x, t)) - o, z(t)) for t, o in ((0, -.016), (0, .001), (.03, .0035), (.97, .0035), (1, .001), (1, -.016))]; plate(m, A(yy), .0012, (), np.array([[0, 0, d, x - d * .0012], [1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 0, 1.]]) if d > 0 else np.array([[0, 0, -1., x + .0012], [1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 0, 1.]]), .0003, DA, True)
    for x in (x0 + .006, x1 - .006): plate(m, A([(float(fy(x)) - .004, .606), (float(fy(x)) - .016, .690), (float(fy(x)) + .040, .650), (float(fy(x)) + .055, .608)]), .0025, (), np.array([[0, 0, 1, x], [1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 0, 1.]]), .0005, DB, True)
    sheet(m, rows(np.stack([X, fy(X) - .004, 0 * X + .6075], 1), np.stack([X, fy(X) + .055, 0 * X + .6095], 1)), V(0, 0, 1), .002, DB); xm = (x0 + x1) / 2; rbox(m, (xm, float(y(xm, .84)) - .0035, z(.84)), (.070, .008, .017), .003, 2, None, DB); return m, V(xm, float(fy(xm)) - .010, .6045)
