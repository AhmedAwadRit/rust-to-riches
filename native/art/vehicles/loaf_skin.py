"""Outside sheet metal of the Loaf, cut out of the one surface in loaf_shape."""
from common_skin import puv, orient_flip, layers_for
from car import *
from kit import *
PE = PILLAR - .005                    # y where the pillar skin hands over to the roof panel
def zlevels(sill=False):
    """Grid lines that follow the shoulder ledge on their way up."""
    L = ([lambda w, z=z: np.full(np.shape(w), z) for z in (.178, .196, .216, .239)] if sill else []) + [lambda w, t=t: lerp(.284, zs(w) - .012, t) for t in np.linspace(0, 1, 10)]
    L += [lambda w, d=d: zs(w) + d for d in (-.004, .001, .008, .014, .020, .027, .034)]
    return L + [lambda w, t=t: lerp(zs(w) + .034, .985, t) for t in (.33, .67, 1)] + [lambda w, t=t: lerp(.985, 1.735, t) for t in np.linspace(0, 1, 12)[1:]]
def door_part(d):
    """The door gap from the shoulder seam at the front, over the top and down to the front lower corner, for the body side."""
    i = np.argmin(np.linalg.norm(d - [YD, float(zs(YD))], axis=1)); q = np.roll(d, -i, 0); up = q[1, 1] > q[0, 1]; q = q if up else np.vstack([q[:1], q[1:][::-1]])
    k = np.nonzero((np.abs(q[:, 1] - SILL) < 1e-6))[0]; return np.vstack([q[:k[-1] + 1], [[YD, SILL]]])
def pillar(ns=24, nt=8):
    """A pillar outside: from the drip rail over the corner to the windshield rubber. Ends where the roof panel starts."""
    r = rail(.01); r = r[r[:, 0] > PE]; r = resample(r, n=ns); C1, _ = SIDE(r); z = np.r_[np.linspace(.985, ZH - RTOP, ns - 7), ZH - RTOP + RTOP * np.sin(np.linspace(0, np.pi / 2, 8)[1:])]; C2 = ws_pt(xs_top(z), z); O = (C1 + C2) / 2 + V(-.07, -.06, -.05); G = []; t = np.linspace(0, 1, nt + 1)
    a, b = unit(C1 - O), unit(C2 - O); w = np.arccos((a * b).sum(1))[:, None]; D = np.stack([(np.sin((1 - k) * w) * a + np.sin(k * w) * b) / np.sin(w) for k in t], 1)
    lo = np.zeros(D.shape[:2]); hi = lo + .5
    for _ in range(34): m = (lo + hi) / 2; i = body((O[:, None] + D * m[..., None]).reshape(-1, 3)).reshape(m.shape) < 0; lo = np.where(i, m, lo); hi = np.where(i, hi, m)
    P = O[:, None] + D * lo[..., None]; N = SIDE.nrm(P.reshape(-1, 3)).reshape(P.shape); return P, N
def hatch3d():
    """Right side line of the hatch gap, from bottom to where the top corner starts, in space."""
    h = hatch_loop(); r = h[h[:, 0] > 0]; r = r[np.argsort(r[:, 1])]; r = r[(r[:, 1] > HZ0 + .04) & (r[:, 1] < HB - .065)]; r = np.vstack([[.575, HZ0], r]); return HATCH(r)[0], r[-1, 1]
def hatch_top(b):
    """The hatch gap over the top, right to left."""
    h = hatch_loop(); i = np.nonzero(h[:, 1] >= b - 1e-9)[0]; g = h[i]; k = np.argmax(np.linalg.norm(np.diff(np.vstack([g, g[:1]]), axis=0), axis=1)); g = np.roll(g, -(k + 1), 0); g = g if g[0, 0] > 0 else g[::-1]; return HATCH(g)[0]
def skins():
    """name -> MB for the right side and the middle."""
    out = {}; W = lambda lo, hi, n: np.linspace(lo, hi, n); d = door_loop(); dw = door_window(); qw = quarter_window()
    e = edge(); under = edge(gap=.001, r=.002, fold=.010); ZB = .462
    # hood: a deep lid with its own sides
    ho = hood_outline(); m = MB(); us = np.r_[-.76, -.735, -.71, -.685, -.66, -.635, -.61, -.585, -.56, W(-.52, -.35, 5), -.322, -.300, -.275, W(-.22, .22, 6), .275, .300, .322, W(.35, .52, 5), .56, .585, .61, .635, .66, .685, .71, .735, .76]
    panel(m, HOOD, ho, us=us, vs=np.r_[W(.90, 1.37, 13), 1.42, 1.46, 1.49, 1.515, 1.54, 1.565], e=edge(fold=.014, hem=.012), back=.0011); out['hood'] = m
    # fender: shoulder seam, seam to the nose panel, wheel opening, door gap
    wf = lambda z: float(w_face(XF, z)[0, 0]); zf_ = np.array([.7685, .72, .65, .58, .52, ZB]); fr = np.array([[wf(z), z] for z in zf_]); fr[0, 1] = float(zs(fr[0, 0])); m = MB(); a = arch(YF, ZB, LOW); w = np.r_[W(YD, 1.38, 18), W(1.40, fr[0, 0], 12)]; top = np.stack([w, zs(w)], 1)
    o = [(top, e), (fr, e), (np.stack([W(fr[-1, 0], a[0, 0] + .004, 8), np.full(8, ZB)], 1), under), (a, edge(gap=0, r=.0035, fold=.020, hem=.010)), (np.array([a[-1], [.73, LOW], [YD, LOW]]), under), (np.array([[YD, LOW], [YD, SILL], [YD, .40], [YD, .55], [YD, .70], [YD, zs(YD)]]), e)]
    LAY = [.011, .0155, .021, .027, .033, .041, .052]
    panel(m, SIDE, o, us=np.r_[W(.70, 1.36, 19), W(1.385, fr[0, 0] - .012, 12)], vs=zlevels(True), layers=layers_for(o, 3, LAY), e=e); out['fender'] = m
    # door skin
    m = MB(); panel(m, SIDE, d, [(dw, edge(gap=0, r=.002, fold=.014))], us=W(YE + .03, YD - .03, 24), vs=zlevels(), e=edge(fold=.010, hem=.010)); out['door'] = m
    # body side
    m = MB(); r = rail(); dp = door_part(d); a = arch(YR, LOW, .24); g3, btop = hatch3d(); gs = w_tail(g3[:, 0], g3[:, 2])
    ww = np.linspace(r[-1, 0], gs[-1, 0], 10); seam = np.stack([ww, np.interp(ww, [ww[-1], ww[0]], [gs[-1, 1], r[-1, 1]])], 1)
    lz = np.array([.42, .36, .30, .24]); low = w_tail(lz * 0 + .575, lz); w1 = np.linspace(low[-1, 0], a[-1, 0], 11)[1:]; pp = np.linspace(.585, .706, 9); ft = HOOD.raw(np.stack([pp, HOOD_BACK(pp)], 1))[:, 1:]; ft[-1, 1] = float(zs(ft[-1, 0])); hy = ft[-1, 0]            # foot of the pillar: along the rear edge of the hood
    o = [(dp, e), (np.array([[YD, SILL], [YD, LOW]]), under), (np.stack([W(YD, a[0, 0], 14), np.full(14, LOW)], 1), under), (a, edge(gap=0, r=.0035, fold=.020, hem=.010)), (np.stack([w1[::-1], np.full(10, .24)], 1), under), (low[::-1], under), (gs, e), (seam[::-1], BUTT), (r[::-1], under), (np.vstack([r[:1], ft]), under), (np.array([ft[-1], [.74, float(zs(.74))], dp[0]]), under)]
    sl = slide_loop(); qh = (qw, edge(gap=0, r=.002, fold=.014)); th = (tail_loop(), edge(gap=0, r=.002, fold=.03))
    lean = lambda g: g + np.stack([(YB(g[:, 1]) - YB(.60)) * sstep((-1.42 - g[:, 0]) / .20), 0 * g[:, 0]], 1); us = np.r_[W(-1.875, -1.57, 23), W(-1.54, -1.10, 12), W(-1.06, .80, 38)]
    kw = dict(us=us, vs=zlevels(True), layers=layers_for(o, 3, LAY), e=e, warp=lean); P, N = pillar(); pl = lambda m: grid(m, P[:, ::-1], mat='paint_body', N=N[:, ::-1], uv=puv(P, 3.0))
    panel(m, SIDE, o, [(sl, edge(fold=.030)), th, (flap_loop(), edge(gap=.0015, r=.0015, fold=.016)), (slot_loop(), edge(gap=0, r=.0025, fold=.016))], **kw); pl(m); out['side_r'] = m; m = MB(); panel(m, SIDE, o, [qh, th], **kw); pl(m); out['side_l'] = m             # the left side has no fuel flap and no sliding door
    m = MB(); panel(m, SIDE, sl, [qh], us=W(SY[1] + .03, SY[0] - .03, 17), vs=zlevels(), e=edge(fold=.012, hem=.012)); out['slide'] = m
    m = MB(); panel(m, SIDE, flap_loop(), e=edge(gap=.0015, r=.0015, fold=.006, hem=.006), back=.002); out['flap'] = m
    # roof
    m = MB(); inv = lambda P: ROOFC.inv(P, np.stack([P[:, 0], np.clip(P[:, 1], -1.72, .49)], 1)); C, _ = SIDE(r[r[:, 0] < PE + .001]); C = np.vstack([P[-1, :1], C[1:]]); hs, _ = SIDE(seam); top = hatch_top(btop)
    fr = P[-1]; xg = np.linspace(fr[-1, 0], -fr[-1, 0], 30); zg = fr[-1, 2] + .003 * (1 - (xg / fr[-1, 0]) ** 2); yg = ws_pt(xg, zg); fl = V(-1, 1, 1)
    half = [(inv(yg), under), (inv(fr[::-1] * fl), BUTT), (inv(C * fl), under), (inv(hs * fl), BUTT), (inv(top[::-1]), e), (inv(hs[::-1]), BUTT), (inv(C[::-1]), under), (inv(fr), BUTT)]
    bx = np.sort(np.r_[[c + q for c in BEADS for q in (-.030, -.0215, -.014, .014, .0215, .030)]]); us = np.r_[-.70, -.675, -.65, -.625, -.60, -.575, -.545, -.515, -.47, bx, .47, .515, .545, .575, .60, .625, .65, .675, .70]
    panel(m, ROOFC, half, us=us, vs=np.r_[-1.74, -1.71, -1.68, -1.64, -1.60, -1.57, -1.54, -1.505, -1.47, W(-1.38, .03, 15), .07, .10, .135, .17, .22, .27, .32, .36, .39], e=e); out['roof'] = m
    # hatch
    h = hatch_loop(); m = MB(); us = np.r_[-.545, W(-.50, -.43, 3), -.395, -.384, -.373, W(-.31, .31, 9), .373, .384, .395, W(.43, .50, 3), .545]; panel(m, HATCH, h, [(hatch_window(), edge(gap=0, r=.002, fold=.012))], us=us, vs=np.r_[.50, .53, .555, .566, .577, W(.61, .72, 4), .753, .764, .775, W(.81, .97, 5), .995, 1.02, W(1.08, 1.60, 10), W(1.63, 1.775, 7)], e=edge(fold=.012, hem=.012), back=.0011); out['hatch'] = m
    # nose panel with lamps and grille cut out
    m = MB(); x = W(-XF, XF, 34); gz = ZF - .0002; sd = W(ZB, gz, 7); o = np.vstack([np.stack([x, 0 * x + ZB], 1), np.stack([0 * sd + XF, sd], 1)[1:-1], np.stack([x[::-1], 0 * x + gz], 1), np.stack([0 * sd - XF, sd[::-1]], 1)[1:-1]]); L = lamp_loop(); ho_ = edge(gap=0, r=.004, fold=.016)
    panel(m, FACE, o, [(L, ho_), (L * [-1, 1], ho_), (grille_loop(), edge(gap=0, r=.005, fold=.020))], us=np.r_[-.60, -.588, W(-.35, .35, 15), .588, .60], vs=[.475, .49, .51, .54, .57, .60, .63, .643, .748, .755, .761], cell=.04, e=e); out['nose'] = m
    m = MB(); w = W(-.575, .575, 16); panel(m, TAIL, [(-.575, .24), *[(x, .24) for x in w[1:-1]], (.575, .24), (.575, .36), (.575, HZ0), *[(x, HZ0) for x in w[1:-1][::-1]], (-.575, HZ0), (-.575, .36)], us=W(-.54, .54, 14), vs=W(.26, .455, 5), e=e); out['tail'] = m
    return out
