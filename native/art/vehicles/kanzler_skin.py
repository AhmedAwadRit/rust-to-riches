"""Outside sheet metal of the Bremer Kanzler, cut out of the one surface in kanzler_shape."""
from common_skin import *
from car import *
from kit import *
W = np.linspace
def loop_of(m):
    """Drops triangles that bridge two tips of an open outline."""
    for q in m.p:
        w = np.ptp(q['P'][q['F']][:, :, 0], axis=1) > .30
        if w.any(): q['F'], q['UV'] = q['F'][~w], q['UV'][~w]; q['N'] = None if q['N'] is None else q['N'][~w]
    return m
YL = 2.270                            # rear edge of the lamp opening on the side
def lid_part():
    """The lid gap in the side chart, from the tail (x = XT) round the corner forward to the front corner of the lid. Close points at both ends: the gap starts right beside the welded seams."""
    w1 = float(w_tail(XT, float(zs(-2.46)))[0, 0]); w = np.r_[w1, w1 + .002, W(w1 + .03, -2.28, 17), W(-2.24, LID_FRONT(.846) - .03, 13), LID_FRONT(.846) - .002, LID_FRONT(.846)]; return np.stack([w, zs(w)], 1)
def skins():
    """name -> MB for the right side and the middle."""
    out = {}; e = edge(); under = edge(gap=.001, r=.002, fold=.010); arc_ = edge(gap=0, r=.0035, fold=.020, hem=.010); rows_ = [.012, .0165, .022, .028, .034, .042, .054]
    # hood
    m = MB(); us = np.r_[-.880, -.862, -.842, -.815, -.780, W(-.72, -.41, 7), W(-.364, -.278, 8), W(-.22, .22, 6), W(.278, .364, 8), W(.41, .72, 7), .780, .815, .842, .862, .880]
    panel(m, HOOD, hood_outline(), us=us, vs=np.r_[W(.86, 2.14, 24), 2.19, 2.235, 2.27, 2.30, 2.325, 2.345, 2.36, 2.373], e=edge(fold=.014, hem=.012), back=.0011, warp=lambda g: g + np.stack([np.sign(g[:, 0]) * -.100 * (g[:, 1] - 1.74) * (1 - sstep((np.abs(np.abs(g[:, 0]) - .30) - .08) / .12)), 0 * g[:, 0]], 1)); out['hood'] = m
    # fender: crease, lamp edge, wheel opening, door gap
    m = MB(); a = arch(YF, .50, .175); w = W(YD, YL, 28); top = np.stack([w, zs(w)], 1)
    o = [(top, e), (np.array([[YL, zs(YL)], [YL, .598], [YL, .50]]), under), (np.array([[YL, .50], [a[0, 0] + .004, .50]]), under), (a, arc_), (np.array([a[-1], [.85, .175], [YD, .175]]), under), (np.array([[YD, .175], [YD, .262], [YD, .40], [YD, .55], [YD, .70], [YD, zs(YD)]]), e)]
    panel(m, SIDE, o, us=W(.69, YL - .02, 34), vs=zlevels(.29, 1.33, True), layers=layers_for(o, 3, rows_), e=e); out['fender'] = m
    # doors
    for k, d, dw, us in (('door', door_loop(), door_window(), W(YE + .03, YD - .03, 25)), ('door_r', door_loop_r(), door_window_r(), W(YR2 + .03, YE - .03, 16))):
        m = MB(); panel(m, SIDE, d, [(dw, edge(gap=0, r=.002, fold=.014))], us=us, vs=zlevels(.29, 1.33), e=edge(fold=.010, hem=.010)); out[k] = m
    # body side: sill, frame of the doors, rear fender with the lamp, rear pillar
    r = rail(); d = opening(); dp = door_part(d); a = arch(YR, .175, .26); lid = lid_part(); cs = c_seam(); wt = lid[0, 0]; zf = np.r_[W(lid[-1, 1], FOOT - .002, 5), FOOT]
    lz = np.array([lid[0, 1], *(lid[0, 1] - A([.0025, .009, .021])), .80, .70, .60, .50, .40, .33, .26]); low = w_tail(lz * 0 + XT, lz); w1 = W(low[-1, 0], a[-1, 0], 26)[1:]
    o = [(dp, e), (np.array([[YD, .262], [YD, .175]]), under), (np.stack([W(YD, a[0, 0], 22), np.full(22, .175)], 1), under), (a, arc_), (np.stack([w1[::-1], np.full(len(w1), .26)], 1), under), (low[::-1], BUTT), (lid, e), (np.stack([0 * zf + LID_FRONT(.846), zf], 1), e), (cs, BUTT), (r[::-1], under), (np.array([r[0], [.738, .890], [.768, .886], [.797, .882], [.797, .85], [.797, float(zs(.797))]]), under), (np.array([[.797, float(zs(.797))], [.72, float(zs(.72))], dp[0]]), under)]
    qw = quarter_window(); holes = [(qw, edge(gap=0, r=.002, fold=.014)), (tail_loop(), edge(gap=0, r=.002, fold=.03)), (flap_loop(), edge(gap=.0015, r=.0015, fold=.016))]; us = np.r_[W(wt + .03, -2.53, 8), W(-2.49, -2.15, 18), W(-2.11, -1.20, 26), W(-1.16, .78, 40)]
    lean = lambda g: g + np.stack([(YB(g[:, 1]) - YB(.60)) * sstep((-2.01 - g[:, 0]) / .25), 0 * g[:, 0]], 1); L = layers_for(o, 3, rows_) + layers_for(o, 8, [.007, .014, .022, .031], (2, 0))          # rows along the wheel opening and along the seam of the rear pillar
    m = MB(); panel(m, SIDE, o, holes, us=us, vs=zlevels(.29, 1.315, True), layers=L, e=e, warp=lean); P, N = pillar(); grid(m, P[:, ::-1], mat='paint_body', N=N[:, ::-1], uv=puv(P, 3.0)); out['side_r'] = m
    m = MB(); panel(m, SIDE, o, holes[:2], us=us, vs=zlevels(.29, 1.315, True), layers=L, e=e, warp=lean); grid(m, P[:, ::-1], mat='paint_body', N=N[:, ::-1], uv=puv(P, 3.0)); out['side_l'] = m
    m = MB(); panel(m, SIDE, flap_loop(), e=edge(gap=.0015, r=.0015, fold=.006, hem=.006), back=.002); out['flap'] = m
    # roof
    m = MB(); inv = lambda P: ROOFC.inv(P, np.stack([P[:, 0], np.clip(P[:, 1], -1.37, .36)], 1)); C, _ = SIDE(r[r[:, 0] < PE + .001]); C = np.vstack([P[-1, :1], C[1:]]); fr = P[-1]; fl = V(-1, 1, 1)
    xg = W(fr[-1, 0], -fr[-1, 0], 26); zg = fr[-1, 2] + .0135 * (1 - (xg / fr[-1, 0]) ** 2); yg = ws_pt(xg, zg); x0 = C[-1, 0]; seam = lambda x: Y_RAIL + .014 * (1 - (x / x0) ** 2)
    x = W(x0, -x0, 22)[1:-1]; d = np.sign(x0) * A([.0035, .010, .025]); x = np.r_[x0 - d, x, d[::-1] - x0]; back = np.stack([x, seam(x)], 1); c = inv(C); half = [(inv(yg), under), (inv(fr[::-1] * fl), BUTT), (c * [-1, 1], under), (np.vstack([c[-1:] * [-1, 1], back[::-1], c[-1:]]), BUTT), (c[::-1], under), (inv(fr), BUTT)]
    panel(m, ROOFC, half, us=np.r_[-.71, -.68, -.65, -.62, W(-.58, .58, 18), .62, .65, .68, .71], vs=np.r_[W(-1.145, .17, 22), .20, .23, .26, .29], e=e); out['roof'] = m
    # rear window frame with the strip in front of the lid
    m = MB(); Cs, _ = SIDE(cs); s = back_ab(Cs); fl = lid_loop(); fl = fl[np.abs(fl[:, 1] - LID_FRONT(fl[:, 0])) < 1e-7]; fl = fl[np.argsort(-fl[:, 0])]; fz = LIDC.raw(fl)[:, 2]; pf = float(np.interp(FOOT, fz[:15], fl[:15, 0])); fl = np.vstack([[[pf, LID_FRONT(pf)], [pf - .002, LID_FRONT(pf - .002)]], fl[np.abs(fl[:, 0]) < pf - .004], [[.002 - pf, LID_FRONT(pf - .002)], [-pf, LID_FRONT(pf)]]]); front, _ = LIDC(fl); fb = back_ab(front); fb[0], fb[-1] = s[0], s[0] * [-1, 1]; Bk, _ = ROOFC(back); bt = back_ab(Bk)
    o = [(fb[::-1], e), (s, BUTT), (np.vstack([s[-1:], bt, s[-1:] * [-1, 1]]), BUTT), ((s * [-1, 1])[::-1], BUTT)]
    panel(m, BACK, o, [(back_window(), edge(gap=0, r=.002, fold=.012))], us=np.r_[-A([.99, .96, .925, .89, .855, .82]), W(-.78, .78, 25), .82, .855, .89, .925, .96, .99], vs=np.r_[-.03, -.015, 0, .012, .022, .032, .042, .054, .068, W(.10, .60, 9), .625, .645, .665, .69], e=e, cell=.04, layers=layers_for(o, 1, [.007, .014, .022, .031], (3, 0)) + layers_for(o, 3, [.007, .014, .022, .031], (0, 3)), warp=lambda g: g * np.stack([np.interp(g[:, 1], s[:, 1], s[:, 0]), 1 + 0 * g[:, 0]], 1)); out['back'] = m
    # trunk lid
    m = MB(); us = np.r_[-.840, -.820, -.795, -.765, W(-.71, .71, 27), .765, .795, .820, .840]; panel(m, LIDC, lid_loop(), us=us, vs=np.r_[W(-1.83, -2.24, 10), -2.28, -2.31, -2.34, -2.37, -2.395, -2.42, -2.442, -2.462], e=edge(fold=.014, hem=.012), back=.0011); out['trunk'] = m
    # strip under the lamps, and the middle of the tail
    m = MB(); w = W(YL, YA + Q + float(S(YA, .55)) - .17, 24); G = np.stack([np.stack([w, np.full(24, z)], 1) for z in (.500, .535, .570, .5975)], 1); Pf, Nf = SIDE(G.reshape(-1, 2)); Pf, Nf = Pf.reshape(24, 4, 3), Nf.reshape(24, 4, 3)
    Pf[-1, :, 0] = 0; Nf[-1] = unit(Nf[-1] * [0, 1, 1]); grid(m, Pf, mat='paint_body', N=Nf, flip=orient_flip(Pf, Nf)); g = MB(); g.p = m.p; m.join(g.mirrored()); out['nose'] = m
    m = MB(); x = np.r_[-XT + .002, W(-XT, XT, 12)[1:-1], XT - .002]; zl = lid[0, 1]; panel(m, TAIL, [(np.array([(-XT, .26), *[(q, .26) for q in x], (XT, .26)]), under), (np.stack([0 * lz + XT, lz[::-1]], 1), BUTT), (np.array([(XT, zl), *[(q, zl) for q in x[::-1]], (-XT, zl)]), e), (np.stack([0 * lz - XT, lz], 1), BUTT)], us=W(-.36, .36, 10), vs=W(.30, .84, 10), e=e); out['tail'] = m
    return out
