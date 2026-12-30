"""Outside sheet metal of the Pico, cut out of the one surface in pico_shape."""
from common_skin import *
from car import *
from kit import *
def close(P, ends=(0, 1), d=.0022):
    """Puts a point right beside the ends of a line: where a gap meets a welded seam the corner stays shut."""
    a = [P[:1], P[:1] + unit(P[1] - P[0]) * d] if 0 in ends else [P[:1]]; b = [P[-1:] - unit(P[-1] - P[-2]) * d, P[-1:]] if 1 in ends else [P[-1:]]; return np.vstack(a + [P[1:-1]] + b)
def skins():
    """name -> MB for the right side and the middle."""
    out = {}; W = lambda lo, hi, n: np.linspace(lo, hi, n); d = door_loop(); dw = door_window(); qw = quarter_window()
    e = edge(); under = edge(gap=.001, r=.002, fold=.010)
    # hood
    ho = hood_outline(); m = MB(); us = np.r_[-.72, -.70, -.68, -.66, -.64, -.60, W(-.55, -.34, 6), -.316, -.300, -.285, W(-.24, .24, 7), .285, .300, .316, W(.34, .55, 6), .60, .64, .66, .68, .70, .72]
    panel(m, HOOD, ho, us=us, vs=np.r_[W(.86, 1.56, 17), 1.61, 1.65, 1.68, 1.71, 1.74], e=edge(fold=.014, hem=.012), back=.0011); out['hood'] = m
    # fender: shoulder seam, lamp edge, wheel opening, door gap
    yl = 1.668; m = MB(); a = arch(YF, .50, .175); w = W(YD, yl, 26); top = np.stack([w, zs(w)], 1)
    o = [(top, e), (np.array([[yl, zs(yl)], [yl, .545], [yl, .50]]), under), (np.array([[yl, .50], [a[0, 0] + .004, .50]]), under), (a, edge(gap=0, r=.0035, fold=.020, hem=.010)), (np.array([a[-1], [.76, .175], [YD, .175]]), under), (np.array([[YD, .175], [YD, .262], [YD, .40], [YD, .55], [YD, .68], [YD, zs(YD)]]), e)]
    ln = np.cumsum([0] + [len(q[0]) - (1 if i else 0) for i, q in enumerate(o)]); i0 = ln[3] + 1; i1 = i0 + len(a) - 3
    L = [(i0, i1, [.012, .0165, .022, .028, .034, .042, .054])]
    panel(m, SIDE, o, us=W(.68, 1.655, 24), vs=zlevels(.29, 1.3, True), layers=layers_for(o, 3, L[0][2]), e=e); out['fender'] = m
    # door skin
    m = MB(); panel(m, SIDE, d, [(dw, edge(gap=0, r=.002, fold=.014))], us=W(YE + .03, YD - .03, 27), vs=zlevels(.29, 1.3), e=edge(fold=.010, hem=.010)); out['door'] = m
    # body side
    m = MB(); r = rail(); dp = door_part(d); a = arch(YR, .175, .26); g3 = hatch3d(); gs = w_tail(g3[:, 0], g3[:, 2]); wb = gs[0, 0]
    ww = np.linspace(r[-1, 0], gs[-1, 0], 10); seam = np.stack([ww, np.interp(ww, [ww[-1], ww[0]], [gs[-1, 1], r[-1, 1]])], 1)
    lz = np.array([.48, .40, .33, .26]); low = w_tail(lz * 0 + .585, lz); wb0 = low[-1, 0]; w1 = np.linspace(wb0, a[-1, 0], 9)[1:]
    o = [(dp, e), (np.array([[YD, .262], [YD, .175]]), under), (np.stack([W(YD, a[0, 0], 14), np.full(14, .175)], 1), under), (a, edge(gap=0, r=.0035, fold=.020, hem=.010)), (np.stack([w1[::-1], np.full(8, .26)], 1), under), (low[::-1], under), (gs, e), (seam[::-1], BUTT), (r[::-1], under), (np.array([r[0], [.75, .884], [.797, .880], [.797, .83], [.797, float(zs(.797))]]), under), (np.array([[.797, float(zs(.797))], [.72, float(zs(.72))], dp[0]]), under)]
    holes = [(qw, edge(gap=0, r=.002, fold=.014)), (tail_loop(), edge(gap=0, r=.002, fold=.03))]
    if True: holes.append((flap_loop(), edge(gap=.0015, r=.0015, fold=.016)))
    lean = lambda g: g + np.stack([(YB(g[:, 1]) - YB(.60)) * sstep((-1.02 - g[:, 0]) / .30), 0 * g[:, 0]], 1); us = np.r_[W(-1.775, -1.40, 25), W(-1.375, -1.06, 10), W(-1.02, .78, 41)]
    panel(m, SIDE, o, holes, us=us, vs=zlevels(.29, 1.31, True), layers=layers_for(o, 3, L[0][2]), e=e, warp=lean); P, N = pillar(); grid(m, P[:, ::-1], mat='paint_body', N=N[:, ::-1], uv=puv(P, 3.0)); out['side_r'] = m
    # the left side has no fuel flap
    m = MB(); panel(m, SIDE, o, holes[:2], us=us, vs=zlevels(.29, 1.31, True), layers=layers_for(o, 3, L[0][2]), e=e, warp=lean); grid(m, P[:, ::-1], mat='paint_body', N=N[:, ::-1], uv=puv(P, 3.0)); out['side_l'] = m
    m = MB(); panel(m, SIDE, flap_loop(), e=edge(gap=.0015, r=.0015, fold=.006, hem=.006), back=.002); out['flap'] = m
    # roof
    m = MB(); inv = lambda P: ROOFC.inv(P, np.stack([P[:, 0], np.clip(P[:, 1], -1.45, .36)], 1)); C, _ = SIDE(r[r[:, 0] < PE + .001]); C = np.vstack([P[-1, :1], C[1:]]) ; hs, _ = SIDE(seam); top = close(hatch_top())
    fr = P[-1]; xg = np.linspace(fr[-1, 0], -fr[-1, 0], 26); zg = fr[-1, 2] + .0135 * (1 - (xg / fr[-1, 0]) ** 2); yg = ws_pt(xg, zg); fl = V(-1, 1, 1)
    half = [(inv(yg), under), (inv(fr[::-1] * fl), BUTT), (inv(C * fl), under), (inv(hs * fl), BUTT), (inv(top[::-1]), e), (inv(hs[::-1]), BUTT), (inv(C[::-1]), under), (inv(fr), BUTT)]
    panel(m, ROOFC, half, us=np.r_[-.6, -.57, -.54, -.51, W(-.47, .47, 17), .51, .54, .57, .6], vs=np.r_[-1.44, -1.41, W(-1.37, .17, 24), .20, .23, .26, .29], e=e); out['roof'] = m
    for q in m.p:                                                               # the outline is open between the two rear tips, and the triangulation bridges them
        w = np.ptp(q['P'][q['F']][:, :, 0], axis=1) > .30
        if w.any(): q['F'], q['UV'] = q['F'][~w], q['UV'][~w]; q['N'] = None if q['N'] is None else q['N'][~w]
    # hatch
    h = hatch_loop(); m = MB(); us = np.r_[W(-.56, .56, 25)]; panel(m, HATCH, h, [(hatch_window(), edge(gap=0, r=.002, fold=.012))], us=us, vs=np.r_[W(.56, .84, 8), .875, .895, .91, .925, W(.96, 1.16, 6), W(1.19, 1.42, 9)], e=edge(fold=.012, hem=.012), back=.0011); out['hatch'] = m
    # strip under the lamps, and the panel under the hatch
    m = MB(); xe, _ = SIDE(np.array([[yl, .53]])); xs = np.linspace(-1, 1, 41); g = np.array([[1.58 + Q + .40, z] for z in (.548, .50)])
    w = np.linspace(yl, 1.58 + Q + float(S(1.58, .53)) - .17, 22); G = np.stack([np.stack([w, np.full(22, z)], 1) for z in (.500, .515, .530, .545)], 1); Pf, Nf = SIDE(G.reshape(-1, 2)); Pf, Nf = Pf.reshape(22, 4, 3), Nf.reshape(22, 4, 3)
    Pf[-1, :, 0] = 0; Nf[-1] = unit(Nf[-1] * [0, 1, 1]); grid(m, Pf, mat='paint_body', N=Nf, flip=orient_flip(Pf, Nf)); f = MB(); f.p = m.p; m.join(f.mirrored()); out['nose'] = m
    m = MB(); w = np.linspace(-.585, .585, 16); panel(m, TAIL, [(-.585, .26), *[(x, .26) for x in w[1:-1]], (.585, .26), (.585, .40), (.585, HZ0), *[(x, HZ0) for x in w[1:-1][::-1]], (-.585, HZ0), (-.585, .40)], us=W(-.55, .55, 14), vs=W(.28, .52, 6), e=e); out['tail'] = m
    return out
