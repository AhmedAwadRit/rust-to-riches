"""Outside sheet metal of the Quarry, cut out of the surface in quarry_shape. The same way of working as hauler_skin.py, with one body from nose to tail."""
from common_skin import puv
from hauler_skin import strip, across, W, e, under, LIPE
from hauler_kin import *
from car import *
from kit import *
LV = lambda hi=None: zlevels(.625, hi, (LOW + .018, LOW + .040), 1.238, RIBS)
C0, W0 = YD + .158, YD + .077                                   # ends of the cowl beside the windshield
DR_ = 1.635, 1.862                                              # where to look for the hood's edge on the nose
def hood():
    """The middle stands a little higher than the sides."""
    m = MB(); b = BROW; us = np.r_[-.692, -.680, -.666, -.649, W(-.625, -.42, 5), -b - .042, -b - .028, -b - .014, -b, W(-b + .03, b - .03, 8), b, b + .014, b + .028, b + .042, W(.42, .625, 5), .649, .666, .680, .692]
    panel(m, HOOD, hood_outline(), us=us, vs=np.r_[W(.81, 1.58, 14), 1.605, 1.632, 1.654, 1.672, 1.688, 1.702, 1.714, 1.728, 1.742, 1.756, 1.776, 1.80, 1.82], e=edge(gap=.0023, r=.0035, fold=.016, hem=.014), back=.0012); return m
def fender():
    m = MB(); J, jq = fender_top(); a = arch(YF, .640, LOW + .006); zl = .790; wl = float(w_face(HX, zl)[0, 0]); zz = W(ZF, zl, 12)[1:-1]; hs = [hood_side(z) for z in (TIP, TIP - .004, TIP - .008, ZF)]; nose_ = np.vstack([[[float(w_face(p[0], p[2])[0, 0]), p[2]] for p in hs], [[float(w_face(x, ZF)[0, 0]), ZF] for x in W(hs[-1][0], HX, 4)[1:]], [[float(w_face(HX, z)[0, 0]), z] for z in zz], [[wl, zl]]])
    yl = 1.690; back = np.linspace(YD, C0, 5)[:-1]; top = np.stack([back, zj(back)], 1)
    o = [(top, under), (jq, BUTT), (nose_, e), (np.stack([W(wl, yl, 9), 0 * W(0, 1, 9) + zl], 1), under), (np.array([[yl, zl], [yl, .70], [yl, .640]]), under), (np.array([[yl, .640], [a[0, 0], .640]]), under), (a, LIPE), (np.array([a[-1], [.71, LOW + .006], [YD, LOW + .006]]), under), (np.array([[YD, z] for z in (LOW + .006, SILL, .70, .82, .92, 1.0, 1.08, float(zj(YD)))]), e)]
    i0, i1 = lines_of(o, 6); panel(m, SIDE, o, [(ind_loop(), edge(gap=0, r=.002, fold=.014))], us=np.r_[W(YD + .03, 1.60, 28), W(1.63, 1.86, 13)], vs=LV(), layers=[(i0, i1, LIP)], e=e); y1 = float(drop(HOOD, HX, TIP, *DR_)[0])
    def end(q): return [(np.stack([0 * hood_edge(C0, y1) + HX, hood_edge(C0, y1)[::-1]], 1), e), (across([HX, C0], q[0]), under)]
    g = np.stack(np.meshgrid(HX + A([.0046, .0085, .013, .019]), y1 + A([-.011, -.005, 0, .005, .011]), indexing='ij'), 2); P, N = HOOD(g.reshape(-1, 2), -.0005); grid(m, P.reshape(g.shape[:2] + (3,)), mat='paint_body', N=N.reshape(g.shape[:2] + (3,)), uv=g); face(m.p[-1], unit(N[0]))
    strip(m, J, end, HOOD, [.716, .734, .752, .772], np.r_[W(C0 + .02, 1.58, 18), 1.63, 1.66, 1.70, 1.73, 1.76, 1.79], e); return m
PE = .370
def side(flap=False):
    """From the door to the tail in one pressing: sill, door frame, side window, rear wheel, rear corner. The A pillar comes along."""
    m = MB(); d = door_loop(); r = rail(); dp = door_part(d, float(zj(YD))); zt = float(ZT(XB(1.77))); zb = np.r_[W(.665, 1.175, 14), W(1.20, zt, 13)]; gb = w_back(XB(zb), zb); ww = W(r[-1, 0], gb[-1, 0], 10); seam = np.stack([ww, np.interp(ww, [ww[-1], ww[0]], [gb[-1, 1], r[-1, 1]])], 1)
    a = arch(YR, LOW + .006, .665); dp[0] = [YD, float(zj(YD))]; zv = W(1.190, float(zj(W0)), 3); up = np.stack([0 * zv + W0, zv], 1)
    o = [(dp, e), (np.array([[YD, SILL], [YD, LOW + .006]]), under), (np.stack([W(YD, a[0, 0], 16), 0 * W(0, 1, 16) + LOW + .006], 1), under), (a, LIPE), (np.stack([W(a[-1, 0], gb[0, 0], 9), 0 * W(0, 1, 9) + .665], 1), under), (gb, BUTT), (seam[::-1], BUTT), (r[::-1], under), (np.vstack([r[:1], up]), BUTT), (np.array([up[-1], dp[0]]), under)]
    holes = [(quarter_window(), edge(gap=0, r=.002, fold=.014)), (tail_loop(), edge(gap=0, r=.002, fold=.016))] + ([(flap_loop(), edge(gap=.0015, r=.0015, fold=.018))] if flap else []); i0, i1 = lines_of(o, 3)
    panel(m, SIDE, o, holes, us=np.r_[W(-1.90, -1.65, 15), W(-1.60, .66, 58)], vs=LV(1.770), layers=[(i0, i1, LIP)], e=e); P, N = pillar(PE, 1.226, 1.790, 9.); grid(m, P[:, ::-1], mat='paint_body', N=N[:, ::-1], uv=puv(P, 3.0))
    # cowl beside the windshield, seen from above: the pillar stands on it
    w = W(W0, C0, 6); J = SIDE.raw(np.stack([w, zj(w)], 1)); D = SIDE.raw(up); xc = HX + .018; x = W(xc, D[0, 0] - .012, 6); y = np.full(6, .73)
    for _ in range(12): y = WS(x, H(x, y)) + .003
    foot = np.vstack([np.stack([x, y, H(x, y)], 1), D[:1]]); iv = lambda X: HOOD.inv(X, np.stack([np.minimum(X[:, 0] + .10 * np.maximum(X[:, 0] - .75, 0), .815), X[:, 1]], 1)); q = iv(J); ft = iv(foot[:-1]); k = iv(D)
    panel(m, HOOD, [(q, under), (across(q[-1], [xc, C0]), under), (np.array([[xc, C0], ft[0]]), under), (np.vstack([ft, k[:1]]), under), (k, BUTT)], us=[.735, .755, .775, .795], vs=W(.73, .79, 4), e=e); return m, P, r, seam, gb
def door(): m = MB(); d = door_loop(); panel(m, SIDE, d, [(door_window(), edge(gap=0, r=.002, fold=.014))], us=W(YE + .03, YD - .03, 26), vs=LV(1.770), e=edge(gap=.0023, r=.0028, fold=.012, hem=.011)); return m
def roof(P, r, seam):
    m = MB(); inv = lambda X: ROOFC.inv(X, np.stack([X[:, 0], np.clip(X[:, 1], -1.60, .52)], 1)); C, _ = SIDE(r[r[:, 0] < PE + .001]); C = np.vstack([P[-1, :1], C[1:]]); hs, _ = SIDE(seam); x = W(hs[-1, 0], -hs[-1, 0], 20); bk, _ = TAIL(np.stack([x, ZT(x)], 1)); bk[0], bk[-1] = hs[-1], hs[-1] * V(-1, 1, 1)
    fr = P[-1]; xg = W(fr[-1, 0], -fr[-1, 0], 22); zg = fr[-1, 2] + 0 * xg; yg = ws_pt(xg, zg); fl = V(-1, 1, 1)
    o = [(inv(yg), under), (inv(fr[::-1] * fl), BUTT), (inv(C * fl), under), (inv(hs * fl), BUTT), (inv(bk[::-1]), BUTT), (inv(hs[::-1]), BUTT), (inv(C[::-1]), under), (inv(fr), BUTT)]; rb = [c + d for c in ROOFRIB for d in (-.028, -.016, .016, .028)]; us = np.unique(np.round(np.r_[rb, [-c for c in rb], -.71, -.69, -.66, -.63, -.60, -.52, -.45, -.09, .09, .45, .52, .60, .63, .66, .69, .71, -.277, .277], 4))
    panel(m, ROOFC, o, us=us, vs=np.r_[-1.60, -1.57, -1.53, -1.49, -1.46, -1.43, -1.40, -1.37, -1.34, W(-1.24, .10, 13), .14, .17, .20, .23, .30, .36, .40, .44, .48], e=e); return m, x, bk
def ends(x, bk):
    """The frame round the rear door: one ring from side to side."""
    m = MB(); zt = float(ZT(XB(1.77))); z = np.r_[W(.665, 1.175, 12), W(1.20, zt, 13)]; s = np.stack([XB(z), z], 1); fl = V(-1, 1); top = np.stack([x, ZT(x)], 1); top[0], top[-1] = s[-1], s[-1] * fl
    o = [(s, BUTT), (top, BUTT), (s[::-1] * fl, BUTT), (np.stack([W(-XG, XG, 18), 0 * W(0, 1, 18) + .665], 1), under)]; panel(m, TAIL, o, [(ccw(gate_loop()), e)], us=np.r_[-.655, -.635, -.615, W(-.59, .59, 13), .615, .635, .655], vs=np.r_[.677, W(.70, 1.16, 9), 1.19, 1.205, 1.22, 1.25, W(1.32, 1.70, 6), 1.745, 1.76], e=e); return m
def gate():
    """Rear door: the two ribs of the sides go on across it."""
    m = MB(); f = lambda ab: -.0062 * sum(1 - sstep((np.abs(ab[:, 1] - c) - .0085) / .0075) for c in RIBS) * sstep((.545 - np.abs(ab[:, 0])) / .03); C = Func(lambda ab: TAIL(ab)[0] + V(0, 1, 0) * f(ab)[:, None], 1); _, N = C(np.array([[0., .8]])); C.sign = 1 if N[0][1] < 0 else -1
    r = sorted(c + d for c in RIBS for d in (-.016, -.0085, .0085, .016)); panel(m, C, gate_loop(), [(back_window(), edge(gap=0, r=.002, fold=.014))], us=np.r_[-.575, -.555, -.535, -.515, W(-.47, .47, 13), .515, .535, .555, .575], vs=[.71, .75, .80, .85, .90, *r, 1.04, 1.10, 1.16, 1.19, 1.205, 1.22, 1.245, *W(1.30, 1.66, 6), 1.705, 1.72], e=edge(gap=.0025, r=.0032, fold=.014, hem=.012)); return m
def flap(): m = MB(); panel(m, SIDE, flap_loop(), e=edge(gap=.0015, r=.0015, fold=.006, hem=.006), back=.002); return m
def nose():
    """The frame round the dark opening."""
    m = MB(); X, z0, z1 = MASK; zl = .790; x = W(HX, -HX, 28); n = 9; L = np.vstack([np.stack([0 * W(0, 1, n) + HX, W(zl, ZF, n)], 1)[:-1], np.stack([x, 0 * x + ZF], 1), np.stack([0 * W(0, 1, n) - HX, W(ZF, zl, n)], 1)[1:], np.stack([-x[1:-1], 0 * x[1:-1] + zl], 1)])
    panel(m, FACE, L, [(rpoly([(X, z0, .012), (X, z1, .012), (-X, z1, .012), (-X, z0, .012)], .04), edge(gap=0, r=.004, fold=.055))], us=np.r_[-.695, W(-.67, .67, 23), .695], vs=[.802, .816, .830, .842, 1.127, 1.131, 1.136], e=e); return m
def skins():
    o = {}; o['hood'] = hood(); o['fender'] = fender(); o['side_r'], P, r, seam, gb = side(True); o['side_l'] = side()[0]; o['door'] = door(); o['roof'], x, bk = roof(P, r, seam); o['ends'] = ends(x, bk); o['flap'] = flap(); o['gate'] = gate(); o['nose'] = nose(); return o
