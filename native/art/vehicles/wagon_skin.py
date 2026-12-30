"""Outside sheet metal of the 240 Wagon, cut out of the one surface in wagon_shape."""
from common_skin import *
from car import *
from kit import *
def close(P, ends=(0, 1), d=.0022):
    """Puts a point right beside the ends of a line: where a gap meets a welded seam the corner stays shut."""
    a = [P[:1], P[:1] + unit(P[1] - P[0]) * d] if 0 in ends else [P[:1]]; b = [P[-1:] - unit(P[-1] - P[-2]) * d, P[-1:]] if 1 in ends else [P[-1:]]; return np.vstack(a + [P[1:-1]] + b)
YL = 2.140                            # rear edge of the lamp opening on the side
def skins():
    """name -> MB for the right side and the middle."""
    out = {}; W = lambda lo, hi, n: np.linspace(lo, hi, n); e = edge(); under = edge(gap=.001, r=.002, fold=.010); rows_ = [.010, .020, .0265, .032, .038, .046, .058]; arc_ = edge(gap=0, r=.0035, fold=.020, hem=.010)
    # hood
    m = MB(); us = np.r_[-.830, -.812, -.792, -.768, -.735, W(-.67, -.34, 6), -.24, -.20, -.18, -.16, -.12, W(-.06, .06, 3), .12, .16, .18, .20, .24, W(.34, .67, 6), .735, .768, .792, .812, .830]
    panel(m, HOOD, hood_outline(), us=us, vs=np.r_[W(.86, 2.02, 21), 2.08, 2.12, 2.15, 2.18, 2.202, 2.222, 2.24], e=edge(fold=.014, hem=.012), back=.0011); out['hood'] = m
    # fender
    m = MB(); a = arch(YF, .50, .175); w = W(YD, YL, 32); top = np.stack([w, zs(w)], 1)
    o = [(top, e), (np.array([[YL, zs(YL)], [YL, .616], [YL, .50]]), under), (np.array([[YL, .50], [a[0, 0] + .004, .50]]), under), (a, arc_), (np.array([a[-1], [.85, .175], [YD, .175]]), under), (np.array([[YD, .175], [YD, .262], [YD, .40], [YD, .55], [YD, .70], [YD, zs(YD)]]), e)]
    panel(m, SIDE, o, us=W(.69, YL - .02, 30), vs=zlevels(.29, 1.33, True), layers=layers_for(o, 3, rows_), e=e); out['fender'] = m
    # doors
    for k, d, dw, us in (('door', door_loop(), door_window(), W(YE + .03, YD - .03, 25)), ('door_r', door_loop_r(), door_window_r(), W(YR2 + .03, YE - .03, 16))):
        m = MB(); panel(m, SIDE, d, [(dw, edge(gap=0, r=.002, fold=.014))], us=us, vs=zlevels(.29, 1.33), e=edge(fold=.010, hem=.010)); out[k] = m
    # body side: sill, frame of the doors, rear fender with the lamp, rear pillar
    r = rail(); dp = door_part(opening()); a = arch(YR, .175, .28); g3 = hatch3d(); gs = w_tail(g3[:, 0], g3[:, 2]); ww = W(r[-1, 0], gs[-1, 0], 10); ww = np.r_[ww[np.abs(ww - gs[-1, 0]) > .023], gs[-1, 0] + np.sign(ww[0] - ww[-1]) * A([.018, .009, .0025]), ww[-1]]; seam = np.stack([ww, np.interp(ww, [ww[-1], ww[0]], [gs[-1, 1], r[-1, 1]])], 1)
    lz = np.array([.50, .42, .34, .28]); low = w_tail(lz * 0 + HX0, lz); w1 = W(low[-1, 0], a[-1, 0], 22)[1:]
    o = [(dp, e), (np.array([[YD, .262], [YD, .175]]), under), (np.stack([W(YD, a[0, 0], 22), np.full(22, .175)], 1), under), (a, arc_), (np.stack([w1[::-1], np.full(len(w1), .28)], 1), under), (low[::-1], under), (gs, e), (seam[::-1], BUTT), (r[::-1], under), (np.array([r[0], [.740, .912], [.770, .905], [.797, .899], [.797, .86], [.797, float(zs(.797))]]), under), (np.array([[.797, float(zs(.797))], [.72, float(zs(.72))], dp[0]]), under)]
    holes = [(quarter_window(), edge(gap=0, r=.002, fold=.014)), (tail_loop(), edge(gap=0, r=.002, fold=.03)), (flap_loop(), edge(gap=.0015, r=.0015, fold=.016))]
    lean = lambda g: g + np.stack([(YB(g[:, 1]) - YB(.60)) * sstep((-1.95 - g[:, 0]) / .20), 0 * g[:, 0]], 1); us = np.r_[W(-2.47, -2.12, 24), W(-2.09, -1.10, 24), W(-1.06, .78, 40)]
    P, N = pillar()
    for k, h in (('side_r', holes), ('side_l', holes[:2])): m = MB(); panel(m, SIDE, o, h, us=us, vs=zlevels(.30, 1.345, True), layers=layers_for(o, 3, rows_), e=e, warp=lean); grid(m, P[:, ::-1], mat='paint_body', N=N[:, ::-1], uv=puv(P, 3.0)); out[k] = m          # the left side has no fuel flap
    m = MB(); panel(m, SIDE, flap_loop(), e=edge(gap=.0015, r=.0015, fold=.006, hem=.006), back=.002); out['flap'] = m
    # roof
    m = MB(); inv = lambda P: ROOFC.inv(P, np.stack([P[:, 0], np.clip(P[:, 1], -2.23, .36)], 1)); C, _ = SIDE(r[r[:, 0] < PE + .001]); C = np.vstack([P[-1, :1], C[1:]]); hs, _ = SIDE(seam); top = close(hatch_top()); fl = V(-1, 1, 1)
    fr = P[-1]; xg = W(fr[-1, 0], -fr[-1, 0], 26); zg = fr[-1, 2] + .0135 * (1 - (xg / fr[-1, 0]) ** 2); yg = ws_pt(xg, zg)
    half = [(inv(yg), under), (inv(fr[::-1] * fl), BUTT), (inv(C * fl), under), (inv(hs * fl), BUTT), (inv(top[::-1]), e), (inv(hs[::-1]), BUTT), (inv(C[::-1]), under), (inv(fr), BUTT)]
    panel(m, ROOFC, half, us=np.r_[-.70, -.67, -.64, -.61, W(-.57, .57, 17), .61, .64, .67, .70], vs=np.r_[-2.23, -2.20, W(-2.16, .18, 34), .21, .24, .27, .30], e=e); out['roof'] = m
    for q in m.p:                                                               # the outline is open between the two rear tips, and the triangulation bridges them
        w = np.ptp(q['P'][q['F']][:, :, 0], axis=1) > .30
        if w.any(): q['F'], q['UV'] = q['F'][~w], q['UV'][~w]; q['N'] = None if q['N'] is None else q['N'][~w]
    # hatch
    m = MB(); panel(m, HATCH, hatch_loop(), [(hatch_window(), edge(gap=0, r=.002, fold=.012))], us=W(-.63, .63, 27), vs=np.r_[W(.585, .90, 9), .925, .940, .955, W(.985, 1.20, 6), W(1.225, 1.38, 7)], e=edge(fold=.012, hem=.012), back=.0011); out['hatch'] = m
    # strip under the lamps, and the panel under the hatch
    m = MB(); w = W(YL, YA + Q + float(S(YA, .55)) - .17, 26); G = np.stack([np.stack([w, np.full(26, z)], 1) for z in (.500, .540, .580, .6155)], 1); Pf, Nf = SIDE(G.reshape(-1, 2)); Pf, Nf = Pf.reshape(26, 4, 3), Nf.reshape(26, 4, 3)
    Pf[-1, :, 0] = 0; Nf[-1] = unit(Nf[-1] * [0, 1, 1]); grid(m, Pf, mat='paint_body', N=Nf, flip=orient_flip(Pf, Nf)); g = MB(); g.p = m.p; m.join(g.mirrored()); out['nose'] = m
    x0 = HX0; m = MB(); w = W(-x0, x0, 18)[1:-1]; panel(m, TAIL, [(-x0, .28), *[(x, .28) for x in w], (x0, .28), (x0, .42), (x0, HZ0), *[(x, HZ0) for x in w[::-1]], (-x0, HZ0), (-x0, .42)], us=W(-.62, .62, 14), vs=W(.30, .54, 6), e=e); out['tail'] = m
    return out
