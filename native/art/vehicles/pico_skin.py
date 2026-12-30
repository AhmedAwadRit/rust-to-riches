"""Outside sheet metal of the Pico, cut out of the one surface in pico_shape."""
from pico_shape import *
from pico_shape import _T, _shift

def zlevels(lo, hi, sill=False):
    """Grid lines that follow the shoulder crease on their way up."""
    L = ([lambda w, z=z: np.full(np.shape(w), z) for z in (.188, .206, .226, .248)] if sill else []) + [lambda w, t=t: lerp(lo, zs(w) - .012, t) for t in np.linspace(0, 1, 11)]
    L += [lambda w, d=d: zs(w) + d for d in (-.004, 0, .004, .012)]
    return L + [lambda w, t=t: lerp(zs(w) + .012, .885 - .01 * w, t) for t in (.35, .7, 1)] + [lambda w, t=t: lerp(.885 - .01 * w, hi, t) for t in np.linspace(0, 1, 9)[1:]]
def hood_outline():
    """In the hood chart (p, q): back edge, then down the side and across the nose at the height of the gap."""
    def solve(fn, lo, hi, target):
        lo = np.full(len(target), lo); hi = np.full(len(target), hi)
        for _ in range(40):
            m = (lo + hi) / 2; z = HOOD.raw(fn(m))[:, 2]; up = z > target; lo = np.where(up, m, lo); hi = np.where(up, hi, m)
        return lo
    c = solve(lambda a: np.stack([.57 + a, 1.62 + a], 1), 0, .267, V(float(hood_line(1.75))))[0]; pc, qc = .57 + c, 1.62 + c
    qs = np.linspace(HOOD_BACK(.72), qc, 30); y = np.minimum(qs, 1.62 + .17 * np.sin(np.clip((qs - 1.62) / .17, 0, 1.57)))
    ps = solve(lambda m: np.stack([m, qs], 1), .5, .837, hood_line(y)); side = np.stack([ps, qs], 1)
    pf = np.linspace(pc, -pc, 36)[1:-1]; front = np.stack([pf, solve(lambda m: np.stack([pf, m], 1), 1.62, 1.885, np.full(len(pf), .7066))], 1)
    pb = np.linspace(-ps[0], ps[0], 30)[:-1]; back = np.stack([pb, HOOD_BACK(pb)], 1); return np.vstack([back, side, front, (side * [-1, 1])[::-1][:-1]])
def door_part(d):
    """The door gap from the shoulder seam at the front, over the top and down to the front lower corner, for the body side."""
    i = np.argmin(np.linalg.norm(d - [YD, float(zs(YD))], axis=1)); q = np.roll(d, -i, 0); up = q[1, 1] > q[0, 1]; q = q if up else np.vstack([q[:1], q[1:][::-1]])
    k = np.nonzero((np.abs(q[:, 1] - .262) < 1e-6))[0]; return np.vstack([q[:k[-1] + 1], [[YD, .262]]])
PE = .235                             # y where the pillar skin hands over to the roof panel
def pillar(ns=22, nt=8):
    """A pillar outside: from the drip rail over the corner to the windshield rubber. Ends where the roof panel starts."""
    r = rail(.01); r = r[r[:, 0] > PE]; r = resample(r, n=ns); C1, _ = SIDE(r); z = np.linspace(.885, 1.350, ns); x = .66 - (z - .9) * .355; x = x - .02 * sstep((z - 1.30) / .06)
    C2 = ws_pt(x, z); O = (C1 + C2) / 2 + V(-.06, -.07, -.05); G = []; t = np.linspace(0, 1, nt + 1)
    a, b = unit(C1 - O), unit(C2 - O); w = np.arccos((a * b).sum(1))[:, None]; D = np.stack([(np.sin((1 - k) * w) * a + np.sin(k * w) * b) / np.sin(w) for k in t], 1)
    lo = np.zeros(D.shape[:2]); hi = lo + .5
    for _ in range(34): m = (lo + hi) / 2; i = body((O[:, None] + D * m[..., None]).reshape(-1, 3)).reshape(m.shape) < 0; lo = np.where(i, m, lo); hi = np.where(i, hi, m)
    P = O[:, None] + D * lo[..., None]; N = SIDE.nrm(P.reshape(-1, 3)).reshape(P.shape); return P, N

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
    m = MB(); inv = lambda P: ROOFC.inv(P, np.stack([P[:, 0], np.clip(P[:, 1], -1.45, .36)], 1)); C, _ = SIDE(r[r[:, 0] < PE + .001]); C = np.vstack([P[-1, :1], C[1:]]) ; hs, _ = SIDE(seam); top = hatch_top()
    fr = P[-1]; xg = np.linspace(fr[-1, 0], -fr[-1, 0], 26); zg = fr[-1, 2] + .0135 * (1 - (xg / fr[-1, 0]) ** 2); yg = ws_pt(xg, zg); fl = V(-1, 1, 1)
    half = [(inv(yg), under), (inv(fr[::-1] * fl), BUTT), (inv(C * fl), under), (inv(hs * fl), BUTT), (inv(top), e), (inv(hs[::-1]), BUTT), (inv(C[::-1]), under), (inv(fr), BUTT)]
    panel(m, ROOFC, half, us=np.r_[-.6, -.57, -.54, -.51, W(-.47, .47, 17), .51, .54, .57, .6], vs=np.r_[-1.44, -1.41, W(-1.37, .17, 24), .20, .23, .26, .29], e=e); out['roof'] = m
    for q in m.p:                                                               # the outline is open between the two rear tips, and the triangulation bridges them
        w = np.ptp(q['P'][q['F']][:, :, 0], axis=1) > .30
        if w.any(): q['F'], q['UV'] = q['F'][~w], q['UV'][~w]; q['N'] = None if q['N'] is None else q['N'][~w]
    # hatch
    h = hatch_loop(); m = MB(); us = np.r_[W(-.56, .56, 25)]; panel(m, HATCH, h, [(hatch_window(), edge(gap=0, r=.002, fold=.012))], us=us, vs=np.r_[W(.56, .84, 8), .875, .895, .91, .925, W(.96, 1.16, 6), W(1.19, 1.42, 9)], e=edge(fold=.012, hem=.012), back=.0011); out['hatch'] = m
    # strip under the lamps, and the panel under the hatch
    m = MB(); xe, _ = SIDE(np.array([[yl, .53]])); xs = np.linspace(-1, 1, 41); g = np.array([[1.58 + Q + .40, z] for z in (.548, .50)])
    w = np.linspace(yl, 1.58 + Q + float(S(1.58, .53)) - .17, 22); G = np.stack([np.stack([w, np.full(22, z)], 1) for z in (.500, .515, .530, .545)], 1); Pf, Nf = SIDE(G.reshape(-1, 2)); Pf, Nf = Pf.reshape(22, 4, 3), Nf.reshape(22, 4, 3)
    grid(m, Pf, mat='paint_body', N=Nf, flip=orient_flip(Pf, Nf)); f = MB(); f.p = m.p; m.join(f.mirrored()); out['nose'] = m
    m = MB(); w = np.linspace(-.585, .585, 16); panel(m, TAIL, [(-.585, .26), *[(x, .26) for x in w[1:-1]], (.585, .26), (.585, .40), (.585, HZ0), *[(x, HZ0) for x in w[1:-1][::-1]], (-.585, HZ0), (-.585, .40)], us=W(-.55, .55, 14), vs=W(.28, .52, 6), e=e); out['tail'] = m
    return out
def puv(P, off): s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=2).mean(1))]); t = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=1), axis=2).mean(0))]); g = np.stack(np.meshgrid(s + off, t, indexing='ij'), 2); return g[:, ::-1]
def orient_flip(P, N): n = np.cross(P[1, 0] - P[0, 0], P[0, 1] - P[0, 0]); return bool(n @ N[0, 0] < 0)
def layers_for(o, k, ds):
    """Finds piece k of an outline in the finished loop. The loop may be reversed by panel(), so work out the final order here."""
    P = []; tag = []
    for i, (q, _) in enumerate(o):
        q = A(q); q = q[1:] if len(P) and np.linalg.norm(P[-1] - q[0]) < 1e-6 else q; P += list(q); tag += [i] * len(q)
    if np.linalg.norm(P[0] - P[-1]) < 1e-6: P.pop(); tag.pop()
    P = A(P); tag = A(tag)
    if area2(P) < 0: tag = tag[::-1]
    ix = np.nonzero(tag == k)[0]; return [(ix[0] + 1, ix[-1] - 1, ds)]
def tail_loop(ds=.025, g=0):
    a, b = w_tail(.602 + g, .56)[0, 0], w_tail(.602 + g, .80)[0, 0]; return rpoly([(-1.590 - g, .560 + g, .014 - g), (-1.590 - g, .800 - g, .014 - g), (b, .800 - g, .014 - g), (a, .560 + g, .014 - g)], ds)
def flap_loop(ds=.03): return rpoly([(-1.300, .690, .018), (-1.300, .800, .018), (-1.440, .800, .018), (-1.440, .690, .018)], ds)
def hatch_window(ds=.035): return rpoly([(.520, .925, .045), (.466, 1.262, .060), (-.466, 1.262, .060), (-.520, .925, .045)], ds)
def hatch3d():
    """Right side line of the hatch gap, from bottom to where the top corner starts, in space."""
    h = hatch_loop(); r = h[h[:, 0] > 0]; r = r[np.argsort(r[:, 1])]; r = r[(r[:, 1] > HZ0 + .04) & (r[:, 1] < 1.29)]; r = np.vstack([[.585, HZ0], r]); return HATCH(r)[0]
def hatch_top():
    """The hatch gap over the top, right to left."""
    h = hatch_loop(); i = np.nonzero(h[:, 1] >= hatch3d_b())[0]; g = h[i]; k = np.argmax(np.linalg.norm(np.diff(np.vstack([g, g[:1]]), axis=0), axis=1)); g = np.roll(g, -(k + 1), 0); g = g if g[0, 0] > 0 else g[::-1]; return HATCH(g)[0]
def hatch3d_b(): h = hatch_loop(); r = h[(h[:, 0] > 0) & (h[:, 1] < 1.29)]; return r[:, 1].max() - 1e-9
