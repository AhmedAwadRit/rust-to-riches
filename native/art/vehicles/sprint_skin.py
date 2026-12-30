"""Outside sheet metal of the Sprint GT, cut out of the one surface in sprint_shape."""
from common_skin import puv, orient_flip, layers_for
from car import *
from kit import *
PE = PILLAR - .005                    # y where the pillar skin hands over to the roof panel
W = lambda lo, hi, n: np.linspace(lo, hi, n)
def zlevels(sill=False):
    """Grid lines that follow the shoulder crease on their way up."""
    L = ([lambda w, z=z: np.full(np.shape(w), z) for z in (.186, .204, .222, .240)] if sill else []) + [lambda w, t=t: lerp(.286, zs(w) - .060, t) for t in np.linspace(0, 1, 9)]
    L += [lambda w, d=d: zs(w) + d for d in (-.044, -.028, -.014, -.004, 0, .004, .014, .030)]
    return L + [lambda w, t=t: lerp(zs(w) + .030, .905, t) for t in (.2, .4, .6, .8, 1)] + [lambda w, t=t: lerp(.905, 1.215, t) for t in np.linspace(0, 1, 7)[1:]]
def door_part(d):
    """The door gap from the shoulder seam at the front, over the top and down to the front lower corner, for the body side."""
    i = np.argmin(np.linalg.norm(d - [YD, float(zs(YD))], axis=1)); q = np.roll(d, -i, 0); up = q[1, 1] > q[0, 1]; q = q if up else np.vstack([q[:1], q[1:][::-1]])
    k = np.nonzero((np.abs(q[:, 1] - SILL) < 1e-6))[0]; return np.vstack([q[:k[-1] + 1], [[YD, SILL]]])
def pillar(ns=26, nt=12):
    """A pillar outside: from the drip rail over the corner to the windshield rubber. Ends where the roof panel starts."""
    z = np.r_[W(.870, ZH - RTOP, ns - 7), ZH - RTOP + RTOP * np.sin(W(0, np.pi / 2, 8)[1:])]; C2 = ws_pt(xs_top(z), z); along_ = lambda y, z: y * A_DIR[0] + z * A_DIR[1]
    # rows straight across the pillar: slanting ones make the highlight run in steps
    r = rail(.004); r = r[r[:, 0] > PE]; s = along_(r[:, 0], r[:, 1]); t = np.maximum.accumulate(along_(C2[:, 1], C2[:, 2])); k = W(0, 1, ns); t = t + (s[0] - t[0]) * (1 - sstep(k / .45)) + (s[-1] - t[-1]) * sstep((k - .6) / .4); t = np.interp(k, k, np.maximum.accumulate(t)) + k * 1e-6; r = np.stack([np.interp(t, s, r[:, 0]), np.interp(t, s, r[:, 1])], 1); r[0], r[-1] = rail(.004)[0], r[-1]; C1, _ = SIDE(r); O = (C1 + C2) / 2 + V(-.06, -.08, -.06); t = W(0, 1, nt + 1)
    a, b = unit(C1 - O), unit(C2 - O); w = np.arccos((a * b).sum(1))[:, None]; D = np.stack([(np.sin((1 - k) * w) * a + np.sin(k * w) * b) / np.sin(w) for k in t], 1)
    lo = np.zeros(D.shape[:2]); hi = lo + .5
    for _ in range(34): m = (lo + hi) / 2; i = body((O[:, None] + D * m[..., None]).reshape(-1, 3)).reshape(m.shape) < 0; lo = np.where(i, m, lo); hi = np.where(i, hi, m)
    P = O[:, None] + D * lo[..., None]; N = SIDE.nrm(P.reshape(-1, 3)).reshape(P.shape); return P, N
def near(q, d=.0015):
    """A line with one more point close to each end: where it meets a butted seam the gap would close slowly instead of at once."""
    q = A(q); a, b = unit(q[1] - q[0]), unit(q[-2] - q[-1]); return np.vstack([q[:1], q[0] + a * d, q[1:-1], q[-1] + b * d, q[-1:]])
def gap():
    """The right half of the hatch gap in the hatch chart, from the lower edge under the lip, round the corner and up to where the upper corner starts; and from there to the middle."""
    h = ccw(hatch_loop()); h = h[h[:, 0] > 1e-6]; i = np.argmin(np.abs(h[:, 1] - HZ0) * 100 + h[:, 0]); h = np.roll(h, -i, 0); h = h if h[1, 1] <= h[-1, 1] + 1e-9 and h[len(h) // 2, 1] > HZ0 else h[::-1]
    j = np.argmax(h[:, 1] >= h[:, 1].max() - .064); return h[:j + 1], h[j:]
def lines():
    """Everything where the corner of the tail, the frame of the hatch and the roof meet, right side."""
    r = rail(); lo, hi = gap(); bt = lo[-1]; Pt = HATCH(lo[-1:])[0][0]; k = np.nonzero(r[:, 0] > Pt[1] - .012)[0][-1]; Pr, _ = SIDE(r); q = HATCH.inv(Pr[k:], np.stack([np.full(len(r) - k, .70), b_of(r[k:, 0])], 1))
    G0 = HATCH(np.array([[XT - .040, HZ0]]))[0]; g0 = w_tail(G0[:, 0], G0[:, 2])[0]; end = np.stack([lerp(r[-1], g0, t) for t in W(0, 1, 12)]); Pe, _ = SIDE(end); qe = HATCH.inv(Pe, np.stack([W(.72, XT - .04, 12), np.full(12, HZ0 + .01)], 1))
    lo = np.vstack([[[XT - .040, HZ0]], lo[lo[:, 0] > XT - .039]]) if lo[0, 0] < XT - .04 else lo; hs = np.stack([lerp(q[0], bt, t) for t in W(0, 1, 9)])
    return dict(rail=r, k=k, q=q, end=end, qe=qe, lo=lo, hi=hi, hs=hs)
# Painted covers of the bumpers, (out, z[, radius]) from the upper inside round the face to the lower inside. Below them hangs black plastic, see sprint_trim.
COVER_F = [(-.082, .5060), (-.066, .5140, .003), (-.012, .5115, .014), (-.0005, .4760, .01), (.0, .400), (-.002, .350, .010), (-.022, .337, .004), (-.050, .337)]
COVER_R = [(-.066, .5060), (-.052, .5140, .003), (-.012, .5115, .014), (-.0005, .4760, .01), (.0, .400), (-.002, .335, .010), (-.022, .322, .004), (-.050, .322)]
def cover(front):
    from common_trim import bumper
    m, _ = bumper(front, COVER_F if front else COVER_R)
    for q in m.p: q['mat'] = 'paint_body'
    return m
def skins():
    """name -> MB for the right side and the middle."""
    out = {}; d = door_loop(); dw = door_window(); qw = quarter_window(); e = edge(); under = edge(gap=.001, r=.002, fold=.010); ZB = .520; L_ = lines()
    # hood
    ho = hood_outline(); m = MB(); xr = np.r_[.150, .200, .222, .232, .240, .250, .262, .275, .290]; us = np.r_[-xr[::-1], W(-.10, .10, 3), xr, W(.33, .56, 5), .60, .635, .660, .680, .695, .710]; us = np.unique(np.round(np.r_[us, -us], 6))
    panel(m, HOOD, ho, us=us, vs=np.r_[.775, .79, .805, .82, .84, .86, .89, W(.93, 1.56, 12), 1.60, 1.65, 1.70, 1.75, 1.79, 1.82, 1.85, 1.875, 1.89], e=edge(fold=.014, hem=.012), back=.0011, warp=lambda g: g + np.stack([np.sign(g[:, 0]) * np.where(np.abs(g[:, 0]) < .34, .060 * (np.minimum(g[:, 1], 1.8) - .8) * np.clip(np.abs(g[:, 0]) / .23, 0, 1) * np.clip((.40 - np.abs(g[:, 0])) / .11, 0, 1), 0), 0 * g[:, 1]], 1)); out['hood'] = m
    # fender: shoulder seam, seam to the nose panel, wheel opening, door gap
    wf = lambda z: float(w_face(XF, z)[0, 0]); zf_ = np.array([ZF - .0005, .62, .58, .55, ZB]); fr = np.array([[wf(z), z] for z in zf_]); m = MB(); a = arch(YF, ZB, LOW); w = np.r_[W(YD, 1.70, 26), W(1.72, fr[0, 0], 12)]; top = np.stack([w, hood_line(w)], 1); fr[0, 1] = top[-1, 1]
    o = [(top, e), (fr, e), (np.stack([W(fr[-1, 0], a[0, 0] + .004, 9), np.full(9, ZB)], 1), under), (a, edge(gap=0, r=.0035, fold=.020, hem=.010)), (np.array([a[-1], [.72, LOW], [YD, LOW]]), under), (np.array([[YD, LOW], [YD, SILL], [YD, .40], [YD, .55], [YD, .68], [YD, zs(YD)]]), e)]
    LAY = [.012, .022, .0285, .034, .040, .046, .053, .064]
    panel(m, SIDE, o, us=np.r_[W(.64, 1.70, 26), W(1.725, fr[0, 0] - .012, 11)], vs=zlevels(True), layers=layers_for(o, 3, LAY), e=e); out['fender'] = m
    # door skin
    m = MB(); panel(m, SIDE, d, [(dw, edge(gap=0, r=.002, fold=.014))], us=W(YE + .03, YD - .03, 26), vs=zlevels(), e=edge(fold=.010, hem=.010)); out['door'] = m
    # body side, round the corner of the tail
    m = MB(); r = L_['rail']; dp = door_part(d); a = arch(YR, LOW, .26); xg = W(XT - .040, XI, 8); Gp, _ = HATCH(np.stack([xg, 0 * xg + HZ0], 1)); gp = w_tail(Gp[:, 0], Gp[:, 2]); tz = W(gp[-1, 1], .24, 9); tl = w_tail(0 * tz + XI, tz); lo = W(tl[-1, 0], a[-1, 0], 14)
    pp = W(.600, .712, 9); ft = HOOD.raw(np.stack([pp, HOOD_BACK(pp)], 1))[:, 1:]; ft[-1, 1] = float(zs(ft[-1, 0])); hy = ft[-1, 0]
    o = [(dp, e), (np.array([[YD, SILL], [YD, LOW]]), under), (np.stack([W(YD, a[0, 0], 14), np.full(14, LOW)], 1), under), (a, edge(gap=0, r=.0035, fold=.020, hem=.010)), (np.stack([lo[::-1], np.interp(lo[::-1], [lo[0], lo[-1]], [.24, .26])], 1), under), (near(tl[::-1]), BUTT), (near(gp[::-1]), e), (near(L_['end'][::-1]), BUTT), (r[L_['k']:][::-1], BUTT), (r[:L_['k'] + 1][::-1], under), (np.vstack([r[:1], ft]), under), (np.array([ft[-1], [(hy + YD) / 2, float(zs((hy + YD) / 2))], dp[0]]), under)]
    holes = [(qw, edge(gap=0, r=.002, fold=.014)), (tail_loop(), edge(gap=0, r=.002, fold=.030))]; flap = (flap_loop(), edge(gap=.0015, r=.0015, fold=.016))
    us = np.r_[W(tl[:, 0].min() + .02, -1.80, 26), W(-1.775, -1.55, 10), W(-1.52, -1.02, 16), W(-.98, .56, 34), W(.585, .775, 11)]
    kw = dict(us=us, vs=zlevels(True), layers=layers_for(o, 3, LAY) + layers_for(o, 8, [.005, .012, .020, .030, .042]) + layers_for(o, 9, [.005, .010, .016]), e=e); P, N = pillar(); pl = lambda m: grid(m, P[:, ::-1], mat='paint_body', N=N[:, ::-1], uv=puv(P, 3.0))
    # frame of the hatch: from the rail over the edge to the gap
    sp = [(near(L_['lo']), e), (near(L_['hs'][::-1]), BUTT), (L_['q'], BUTT), (near(L_['qe']), BUTT)]
    def strip(m): panel(m, HATCH, sp, us=np.r_[W(.50, .60, 5), .615, .630, .645, .660, .675, .690, .705, .720], vs=np.r_[HZ0 + .02, HZ0 + .04, W(HZ0 + .06, HB1, 6), W(HB1 + .05, b_of(YH), 18)], e=e, cell=.05)
    for k, h in (('side_r', holes + [flap]), ('side_l', holes)): m = MB(); panel(m, SIDE, o, h, **kw); pl(m); strip(m); out[k] = m             # the left side has no fuel flap
    m = MB(); panel(m, SIDE, flap_loop(), e=edge(gap=.0015, r=.0015, fold=.006, hem=.006), back=.002); out['flap'] = m
    # roof
    m = MB(); inv = lambda P: ROOFC.inv(P, np.stack([P[:, 0], np.clip(P[:, 1], -.80, .22)], 1)); C, _ = SIDE(r[(r[:, 0] < PE + .001)][:-1]); kr = L_['k'] - int((r[:, 0] >= PE + .001).sum()); C = np.vstack([P[-1, :1], C[1:kr + 1]]); hs, _ = HATCH(L_['hs']); top, _ = HATCH(np.vstack([L_['hi'], L_['hi'][::-1][1 if L_['hi'][-1, 0] < 1e-4 else 0:] * [-1, 1]]))
    fr = P[-1]; xg = W(fr[-1, 0], -fr[-1, 0], 28); zg = fr[-1, 2] + .012 * (1 - (xg / fr[-1, 0]) ** 2); yg = ws_pt(xg, zg); fl = V(-1, 1, 1)
    half = [(inv(yg), under), (inv(fr[::-1] * fl), BUTT), (inv(C * fl), under), (near(inv(hs * fl)), BUTT), (near(inv(top[::-1])), e), (near(inv(hs[::-1])), BUTT), (inv(C[::-1]), under), (inv(fr), BUTT)]
    panel(m, ROOFC, half, us=np.r_[-.58, -.55, -.52, W(-.48, .48, 17), .52, .55, .58], vs=np.r_[-.74, -.70, -.67, -.645, -.630, -.618, -.605, -.58, W(-.54, .06, 11), .10, .13, .16, .19], e=e); out['roof'] = m
    # hatch: window, deck and lip in one piece
    h = hatch_loop(); m = MB(); us = np.r_[-.615, -.60, W(-.57, .57, 23), .60, .615]; panel(m, HATCH, h, [(hatch_window(), edge(gap=0, r=.002, fold=.012))], us=us, vs=np.r_[HZ0 + .012, HZ0 + .022, HZ0 + .034, HZ0 + .046, HZ0 + .06, HZ0 + .075, HZ0 + .09, W(HB1 - .02, b_of(-1.56), 8), W(b_of(-1.50), b_of(YH) - .03, 16)], e=edge(fold=.012, hem=.012), back=.0011); out['hatch'] = m
    # nose panel with lamps and grille cut out
    m = MB(); x = W(-XF, XF, 36); gz = ZF - .0005; sd = W(ZB, gz, 6); o = np.vstack([np.stack([x, 0 * x + ZB], 1), np.stack([0 * sd + XF, sd], 1)[1:-1], np.stack([x[::-1], 0 * x + gz], 1), np.stack([0 * sd - XF, sd[::-1]], 1)[1:-1]]); L = lamp_loop(); ho_ = edge(gap=0, r=.003, fold=.016)
    panel(m, FACE, o, [(L, ho_), (L * [-1, 1], ho_), (grille_loop(), edge(gap=0, r=.003, fold=.020))], us=np.r_[-.615, W(-.30, .30, 13), .615], vs=[.530, .540, .59, .634, .640, .644], cell=.04, e=e); m.join(cover(True)); out['nose'] = m
    # tail between the lamps
    m = MB(); w = W(-XI, XI, 12); Gp, _ = HATCH(np.stack([w, 0 * w + HZ0], 1)); s = W(.24, float(Gp[0, 2]), 9); panel(m, TAIL, [(np.stack([w, 0 * w + .24], 1), under), (near(np.stack([0 * s + XI, s], 1)), BUTT), (near(np.stack([w[::-1], Gp[::-1, 2]], 1)), e), (near(np.stack([0 * s - XI, s[::-1]], 1)), BUTT)], us=W(-.27, .27, 9), vs=np.r_[W(.27, .84, 9), .870], e=e); m.join(cover(False)); out['tail'] = m
    return out
