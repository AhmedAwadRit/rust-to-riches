"""Outside sheet metal of the Cuneo. Roof and pillars are one pressing, the fins are laid section by section, everything else is cut out of the one surface in cuneo_shape."""
from common_skin import layers_for, orient_flip
from cuneo_shape import *
from cuneo_shape import _down
from kit import *
W = lambda lo, hi, n: np.linspace(lo, hi, n)
MX = V(-1, 1, 1)
ZB, ZF, ZN = .160, .185, .235         # lower edges: sills, nose, tail
XN, XT = .715, .800                   # seams between the sides and nose or tail
YT = -2.000                           # where fins and deck hand over to the rolled edge of the tail
YG = YE + .0175                       # the door's upper gap hands over to the rear side here
SLOT = [(-.500, .690), (-.560, .372), (-.655, .372), (-.592, .690)]      # air intake behind the door: corners (y, z)
FLAP, FLAP_R = (-1.060, .862), .052
def slot_loop(g=0, ds=.03): return offset2(rpoly([(*SLOT[0], .016), (*SLOT[1], .020), (*SLOT[2], .016), (*SLOT[3], .020)], ds), g) if g else rpoly([(*SLOT[0], .016), (*SLOT[1], .020), (*SLOT[2], .016), (*SLOT[3], .020)], ds)
def gills(ds=.04):
    """Four slits in the sail panel, each shorter than the one before it."""
    out = []
    for i in range(4): y = -.505 - .066 * i; lo, hi = .835, .980 - .026 * i; out.append(rpoly([(y - .030, lo, .006), (y - .008, lo, .006), (y - .008 + (hi - lo) * .32, hi, .006), (y - .030 + (hi - lo) * .32, hi, .006)], ds, arc=2))
    return out
def flap_loop(g=0): return circle2(FLAP, FLAP_R - g, 26)
def arch_ix(o):
    """Which piece of the outline is the wheel opening."""
    return max(range(len(o)), key=lambda i: (o[i][1]['fold'] == .018) * len(o[i][0]))
def joined(o):
    """Makes the pieces of an outline ready for panel(): where a gap runs into a hidden seam, the corner is set so that both patches end exactly on the seam."""
    al = np.vstack([q for q, _ in o]); o = [(A(q, float), dict(s)) for q, s in o]; o = o if area2(al) > 0 else [(q[::-1], s) for q, s in o[::-1]]; n = len(o); w = lambda s: s['gap'] + s['r']; Q = [q.copy() for q, _ in o]
    for i in range(n):
        j = (i + 1) % n; a, b = o[i], o[j]; hid = [w(x[1]) == 0 for x in (a, b)]; P = a[0][-1]
        if hid[0] == hid[1]: Q[j] = Q[j][1:] if j else Q[j]; Q[i] = Q[i][:-1] if not j else Q[i]; continue
        d = w(b[1] if hid[0] else a[1]); A_, B_ = a[0][-2], b[0][1]; r = lambda v: V(-v[1], v[0]); n0, n1 = r(unit(P - A_)), r(unit(B_ - P)); nh, ne = (n0, n1) if hid[0] else (n1, n0); F = P + np.linalg.solve(np.stack([nh, ne]), V(0, d)); c = P.copy()
        for _ in range(12): c = c + F - (c + normals2(np.stack([A_, c, B_]))[1] * d)
        if hid[0]: Q[i] = Q[i][:-1]; Q[j] = np.vstack([[c], Q[j][1:]]) if len(Q[j]) else Q[j]
        else: Q[i] = np.vstack([Q[i][:-1], [c]]); Q[j] = Q[j][1:]
    return [(q, s) for q, (_, s) in zip(Q, o) if len(q)]
# ---- charts only the skin needs
XE_ = lambda y: S(y, EDGE(y)); _P0 = Spline([(float(y), float(XE_(y)) - .062) for y in np.linspace(-.60, .56, 30)]); _Z0 = lambda y: EDGE(y) - .078
CR, QR, RR = .060, -.420, .060
def _cage(ab):
    p, y = ab[:, 0], np.clip(ab[:, 1], QR, .60); p0 = _P0(y); a = np.clip((np.abs(p) - p0) / CR, 0, 1.75) * np.sign(p); b = -np.clip((QR - ab[:, 1]) / RR, 0, math.pi / 2)
    return np.stack([np.clip(p, -p0, p0), y, _Z0(y)], 1), unit(np.stack([np.sin(a), np.sin(b) * np.cos(a), np.cos(a) * np.cos(b)], 1))
CAGE = Chart(cabin, _cage)                                         # roof and pillars seen from above, folding down over the doors: (p, y)
def cinv(P):
    P = np.atleast_2d(P); y = np.maximum(P[:, 1], QR); p0 = _P0(y); d = np.maximum(np.abs(P[:, 0]) - p0, 0); h = np.maximum(P[:, 2] - _Z0(y), .004); return CAGE.inv(P, np.stack([np.sign(P[:, 0]) * (np.minimum(np.abs(P[:, 0]), p0) + CR * np.arctan2(d, h)), y - RR * np.arctan2(np.maximum(QR - P[:, 1], 0), h)], 1))
def dinv(ch, p0, r, q0, q1, zc, P, ry):
    h = np.maximum(P[:, 2] - zc, .02); d = P[:, 1] - np.clip(P[:, 1], q0, q1); p = np.sign(P[:, 0]) * np.maximum(np.abs(P[:, 0]) - p0, 0); return ch.inv(P, np.stack([np.clip(P[:, 0], -p0, p0) + r * np.arctan2(p, h), np.clip(P[:, 1], q0, q1) + ry * np.arctan2(d, h)], 1))
hinv = lambda P: dinv(HOOD, .62, .20, .30, 1.86, .40, P, .12)
kinv = lambda P: dinv(DECK, .60, .20, -2.10, -.40, .60, P, .10)
sinv = lambda P: SIDE.inv(P, np.stack([np.where(P[:, 1] < YB(P[:, 2]) - .03, YB(P[:, 2]) - Q - np.maximum(.72 - P[:, 0], -.10), np.where(P[:, 1] > YA + .03, YA + Q + np.maximum(.66 - P[:, 0], -.10), P[:, 1])), P[:, 2]], 1))
tinv = lambda P: TAILC.inv(P, np.stack([P[:, 0], np.where(P[:, 2] < .80, P[:, 2], .80 + .10 * np.arctan2(P[:, 2] - .80, -1.80 - P[:, 1]))], 1))
flat = lambda ch, P: ch.inv(P, P[:, [0, 2]])
def crease3(x):
    """Points of the crease between cabin and wedge, outside the windshield."""
    x = np.atleast_1d(A(x, float)); lo, hi = np.full(len(x), .20), np.full(len(x), .95)
    for _ in range(34): y = (lo + hi) / 2; P, _ = HOOD(hinv_guess(x, y)); i = cabin(P) < 0; lo = np.where(i, y, lo); hi = np.where(i, hi, y)
    return HOOD(hinv_guess(x, lo))[0]
def hinv_guess(x, y): return np.stack([.62 + .20 * np.maximum(np.abs(x) - .62, 0) / .30 * 1.0, y], 1) if False else np.stack([x, y], 1)
class Lines:
    """The hidden seams every panel needs, worked out once."""
    def __init__(s):
        # foot of the pillar: where the crease reaches the shoulder seam
        lo, hi = .70, .95
        for _ in range(30): p = (lo + hi) / 2; P = crease3([p]); w = sinv(P)[0]; lo, hi = (p, hi) if w[1] > TOPE(w[0]) - .018 else (lo, p)
        s.pk = lo; s.K = crease3([lo])[0]; s.wk, s.zk = sinv(s.K[None])[0]
        # nose: seam with the hood on the rolled edge, seam with the fender at x = XN
        x = W(XN, -XN, 31); s.N3 = HOOD(np.stack([x, np.full(31, 1.86 + .12 * math.pi / 4 * .92)], 1))[0]; n = s.N3[0]; s.wn, s.zn = sinv(n[None])[0]
        zz = np.r_[W(n[2], n[2] - .05, 5), W(n[2] - .08, ZF, 8)]; f = flat(FACE, n[None])[0]; xe = np.full(13, f[0]); s.F3 = FACE(np.stack([xe, zz], 1))[0]; s.F3[0] = n; s.wf = sinv(s.F3)
    def top(s, w):
        """Height of the seam on the front fender."""
        w = A(w, float); z = TOPE(np.minimum(w, 1.86)) - .018; z = z + (s.zk - (TOPE(s.wk) - .018)) * (1 - sstep((w - s.wk) / .16)); a = sstep((w - 1.74) / (s.wn - 1.74)); return lerp(z, s.zn, a)
def fin(L=None):
    """The right fin as a grid: sections across it, from the seam on the side over the top and down the inner face to the floor of the channel. The first section lies in the plane of the rear window."""
    ys = np.r_[RW(.5, .89), -.535, W(-.58, -1.40, 13), W(-1.47, -1.90, 7), -1.94, -1.965, -1.985, YT]; n = len(ys); q = _down(GAP, YT - .10, YE + .10, 90); q = q[q[:, 0].argsort()]; zq = lambda y: np.interp(y, q[:, 0], q[:, 1]); G = []; J = None
    for k, y0 in enumerate(ys):
        lean = np.clip(1 - (ys[0] - y0) / .20, 0, 1); yy = lambda z: y0 + (RW(.55, z) - RW(.55, .89)) * lean
        zo = zq(y0)
        for _ in range(6): zo = float(zq(yy(zo)))
        yo = float(yy(zo)); o = SIDE(A([[yo, zo]]))[0][0]; zd = float(DECK(A([[.495, y0]]))[0][0, 2]); e = V(.4995 if y0 > -1.80 else .4995, y0, zd); c = V((o[0] + .50) / 2 if y0 < -1 else .62, 0, .80)
        a0, a1 = math.atan2(o[0] - c[0], o[2] - c[2]), math.atan2(e[0] - c[0], e[2] - c[2]); t = W(a0, a1, 260); d = np.stack([np.sin(t), 0 * t, np.cos(t)], 1); bk = V(0, -.0035 * (lean > 0), 0); lo, hi = np.zeros(260), np.full(260, .5)
        for _ in range(30): m = (lo + hi) / 2; p = c + d * m[:, None]; p[:, 1] = yy(p[:, 2]); i = (cabin(p + bk) if y0 > -1.5 else body(p)) < 0; lo = np.where(i, m, lo); hi = np.where(i, hi, m)
        p = c + d * lo[:, None]; p[:, 1] = yy(p[:, 2]); p[0] = o; p[-1] = e; s = arclen(p); zi = float(ROOF(.55, y0)); Ed = V(float(XE_(yy(zi))) if False else float(S(yo, EDGE(yo))), yo, float(EDGE(yo))); In = V(float(XF(zi)), yy(zi), zi); se = s[np.argmin(np.linalg.norm(p - Ed, axis=1))]; si = s[np.argmin(np.linalg.norm(p - In, axis=1))]; g = si - se; r1 = min(.026, g * .36); r2 = min(.013, g * .26); en = s[-1]
        kn = np.r_[0, max(se - r1 * 1.7, se * .45), se - r1 * .8, se - r1 * .3, se + r1 * .25, se + r1 * .9, lerp(se + r1, si - r2, .36), lerp(se + r1, si - r2, .70), si - r2, si - r2 * .4, si + .0004, si + r2 * .4, si + r2, lerp(si + r2, en, .33), lerp(si + r2, en, .67), en]
        G.append(np.stack([np.interp(np.clip(kn, 0, en), s, p[:, j]) for j in range(3)], 1))
    G = A(G); f = Chart(lambda P: np.where(P[:, 1] > -1.5, cabin(P), body(P)), None); N = f.nrm(G[1:].reshape(-1, 3) + V(0, 0, 1e-4)).reshape(G[1:].shape); N = np.concatenate([N[:1], N], 0); return G, N
def tailw(g): a = sstep((-1.72 - g[:, 0]) / .23) if False else np.clip((-1.70 - g[:, 0]) / .24, 0, 1); return np.stack([g[:, 0] + a * (YB(g[:, 1]) - YB(.60)), g[:, 1]], 1)      # columns follow the tail where it runs in below
JC = 10                               # index of the inner edge in a section of the fin
def skins():
    out = {}; e = edge(); under = edge(gap=.001, r=.002, fold=.010); wrap = edge(gap=0, r=.0030, fold=.016, hem=.008); inn = edge(gap=0, r=.0020, fold=.016); archE = edge(gap=0, r=.0035, fold=.018, hem=.010); LAY = [.009, .015, .022, .030, .038, .047, .057, .069]; L = Lines(); d = door_loop(.022)
    # the door gap in three pieces: front up to the pillar foot, over the top, down behind
    i = np.argmin(np.linalg.norm(d - [YD, .45], axis=1)); d = np.roll(d, -i, 0); d = d if d[1, 1] > d[0, 1] else np.vstack([d[:1], d[1:][::-1]]); hor = np.nonzero((d[:, 0] < L.wk))[0][0]; gk = d[hor - 1] + (d[hor] - d[hor - 1]) * (L.wk - d[hor - 1, 0]) / (d[hor, 0] - d[hor - 1, 0]); back = np.nonzero((d[:, 0] < YG) & (np.arange(len(d)) > hor))[0][0]; gb = d[back - 1] + (d[back] - d[back - 1]) * (YG - d[back - 1, 0]) / (d[back, 0] - d[back - 1, 0])
    low = np.nonzero((np.abs(d[:, 1] - .215) < 1e-6) & (np.arange(len(d)) > back))[0]; d1 = np.vstack([d[:hor], gk[None]]); d2 = np.vstack([gk[None], d[hor:back], gb[None]]); d3 = np.vstack([gb[None], d[back:low[-1] + 1]])
    d1, d2, d3 = [q[np.r_[True, np.linalg.norm(np.diff(q, axis=0), axis=1) > 1e-5]] for q in (d1, d2, d3)]
    # ---- trunk lid and lamp lids
    ho, lo_ = hood_outline(), lamp_loop(); m = MB(); panel(m, HOOD, ho, us=W(-.40, .40, 17), vs=np.r_[W(.86, 1.40, 10), W(1.46, 1.87, 8)], e=edge(fold=.012, hem=.012), back=.0011); out['hood'] = m
    m = MB(); panel(m, HOOD, lo_, us=W(LAMP_AT[0] - .085, LAMP_AT[0] + .08, 6), vs=W(LAMP_AT[1] - .07, LAMP_AT[1] + .075, 5), e=edge(gap=.0015, fold=.016, hem=.006), back=.0011); out['lamp'] = m
    # ---- fender
    a = arch(YF, ZF, ZB); w = np.r_[W(L.wk, YA, 34), W(YA, L.wn, 12)[1:]]; top = np.stack([w, L.top(w)], 1); top[0] = L.wk, L.zk; top[-1] = L.wn, L.zn; nose = L.wf; lowf = np.stack([W(nose[-1, 0], a[0, 0], 10), np.r_[W(nose[-1, 1], ZF, 4), np.full(6, ZF)]], 1); lowr = np.stack([W(a[-1, 0], YD, 4), np.full(4, ZB)], 1)
    o = [(top, BUTT), (nose, BUTT), (lowf, wrap), (a, archE), (lowr, wrap), (np.vstack([[[YD, ZB], [YD, .215], [YD, .33]], d1]), e), (np.stack([np.full(3, L.wk), W(gk[1], L.zk, 3)], 1), BUTT)]; o = joined(o)
    zl = [lambda w, z=z: np.full(np.shape(w), z) for z in (.172, .200, .235)] + [lambda w, t=t: lerp(.255, L.top(w) - .012, t) for t in W(0, 1, 15)]
    m = MB(); panel(m, SIDE, o, us=np.r_[W(YD + .02, 1.83, 26), W(1.855, L.wf[:, 0].max() - .010, 9)], vs=zl, layers=layers_for(o, arch_ix(o), LAY[:3]), e=e, cell=.024); out['fender'] = m
    # ---- nose
    m = MB(); R = flat(FACE, L.F3); T_ = flat(FACE, L.N3); T_[0], T_[-1] = R[0], R[0] * [-1, 1]; bt = np.stack([W(-R[-1, 0], R[-1, 0], 26), np.full(26, ZF)], 1); o = joined([(bt, wrap), (R[::-1], BUTT), (T_, BUTT), (R * [-1, 1], BUTT)])
    panel(m, FACE, o, [(q, inn) for q in nose_holes()], us=np.r_[W(-.69, -.53, 7), W(-.49, .49, 19), W(.53, .69, 7)], vs=np.r_[.200, .215, W(.345, .465, 7)], cell=.028); out['nose'] = m
    # ---- top of the front: from the windshield over fender crowns and hood to the nose
    m = MB(); T3 = SIDE(top)[0]; T3[0] = L.K; T3[-1] = L.N3[0]; xb = screen_loop()[:, 0].max(); xs = xb - .006; xs = np.r_[xs, W(xs - .012, -xs + .012, 40), -xs]; yc = crease(xs) - .003 * sstep((xs[0] - np.abs(xs)) / .05); C3 = HOOD(hinv(np.stack([xs, yc, H(xs, yc)], 1)))[0]; pc = W(L.pk, hinv(C3[:1])[0, 0], 5); c5 = crease3(pc[1:]); c5 = np.vstack([L.K[None], c5]); c5[-1] = C3[0]
    o = [(hinv(T3)[::-1], BUTT), (hinv(c5), BUTT), (hinv(C3), under), (hinv(c5[::-1] * MX), BUTT), (hinv(T3 * MX), BUTT), (hinv(L.N3)[::-1], BUTT)]; o = joined(o); at = lambda P_: int(np.argmin([np.linalg.norm(q - hinv(P_[None]), axis=1).min() for q, _ in o])); ROW = [.012, .024, .037, .052, .070]
    panel(m, HOOD, o, [(ho, edge(fold=.020)), (lo_, edge(gap=.0015, fold=.020)), (lo_ * [-1, 1], edge(gap=.0015, fold=.020))], us=np.r_[W(-.86, -.46, 17), W(-.40, .40, 15), W(.46, .86, 17)], vs=np.r_[W(.44, .80, 11), W(.86, 1.58, 19), W(1.60, 1.95, 13)], cell=.028, layers=[q for P_ in (T3[16], T3[16] * MX) for q in layers_for(o, at(P_), ROW)]); out['top'] = m
    # ---- door
    dw = door_window(); m = MB(); zt = lambda w: np.interp(w, d2[::-1, 0], d2[::-1, 1]) if False else EDGE(np.minimum(w, .40)) - .05
    zl = [lambda w, t=t: lerp(.228, np.minimum(zs(w), BELT(np.maximum(w, .2)) + .012 + 9 * np.maximum(.2 - w, 0)) - .066, t) for t in W(0, 1, 11)] + [lambda w, q=q: zs(w) + q for q in (-.050, -.034, -.018, -.004, .010, .024, .040)] + [lambda w, t=t: lerp(zs(w) + .060, 1.02, t) for t in W(0, 1, 7)]
    et = edge(gap=.0008, r=.0022, fold=.010, hem=.010); ed_ = edge(fold=.010, hem=.010); panel(m, SIDE, [(d1, ed_), (d2, et), (np.vstack([gb[None], d[back:], d1[:1]]), ed_)], [(dw, inn)], us=W(YE + .016, YD - .014, 25), vs=zl, e=edge(fold=.010, hem=.010), cell=.034); out['door'] = m
    # ---- fin, then the side behind the door up to its first line
    G, N = fin(); wf = sinv(G[:, 0]); g0 = _down(GAP, YE - .12, YE + .12, 60); g0 = g0[g0[:, 0].argsort()]; wj = W(gb[0], wf[0, 0], 5); jn = np.stack([wj, np.interp(wj, g0[:, 0], g0[:, 1])], 1); jn[0], jn[-1] = gb, wf[0]
    a = arch(YR, ZB, ZN); M3 = G[-1, 0]; q0, q1 = V(XT, .775), tinv(M3[None])[0]; tl = np.vstack([np.stack([np.full(14, XT), W(ZN, .775, 14)], 1), (q0 + (q1 - q0) * W(0, 1, 7)[1:, None])]); TL = TAILC(tl)[0]; TL[-1] = M3; wt = sinv(TL); lowr = np.stack([W(a[-1, 0], wt[0, 0], 8), np.full(8, ZN)], 1); lowr[-1] = wt[0]; low = np.stack([W(YD, a[0, 0], 22), np.full(22, ZB)], 1)
    o = [(d3, e), (A([[YD, .215], [YD, ZB]]), under), (low, wrap), (a, archE), (lowr, wrap), (wt, BUTT), (wf[::-1], BUTT), (jn[::-1], BUTT)]; o = joined(o)
    zq = lambda w: np.where(w > wf[0, 0], np.interp(w, jn[::-1, 0], jn[::-1, 1]), np.interp(w, wf[::-1, 0], wf[::-1, 1])); zl = [lambda w, z=z: np.full(np.shape(w), z) for z in (.172, .200, .235)] + [lambda w, t=t: lerp(.262, zs(w) - .066, t) for t in W(0, 1, 13)] + [lambda w, q=q: zs(w) + q for q in (-.050, -.034, -.018, -.004)] + [lambda w, t=t: lerp(zs(w) + .010, zq(np.minimum(w, YE)) - .010, t) for t in W(0, 1, 7)]
    fl = [(flap_loop(), edge(gap=.0015, r=.0015, fold=.014))]
    for k, hs in (('side_r', fl), ('side_l', [])): m = MB(); panel(m, SIDE, o, hs + [(slot_loop(), edge(gap=0, r=.0040, fold=.030))] + [(q, edge(gap=0, r=.0016, fold=.012)) for q in gills()], us=np.r_[W(-2.022, -1.958, 10), W(-1.935, -.44, 44), W(-.38, .555, 14)], vs=zl, layers=layers_for(o, arch_ix(o), LAY), e=e, cell=.032, warp=tailw); out[k] = m
    m = MB(); panel(m, SIDE, flap_loop(), e=edge(gap=.0015, r=.0015, fold=.006, hem=.006), back=.002); out['flap'] = m
    m = MB(); P = G.copy(); P[0, JC + 1:, 1] += .004; P[:, -1, 2] -= .004; s_ = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P[8], axis=0), axis=1))]); l_ = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P[:, JC], axis=0), axis=1))]); grid(m, P, mat='paint_body', N=N, uv=np.stack(np.meshgrid(l_ + 6, s_, indexing='ij'), 2), flip=orient_flip(P[2:, 5:], N[2:, 5:])); out['fin'] = m
    # ---- roof and pillars
    m = MB(); sl = screen_loop(0, .024); r_ = sl[(sl[:, 0] > 0)]; r_ = r_[np.argsort(r_[:, 1])]; sc = sl; j = np.argmin(np.linalg.norm(sc - [xb, sc[np.argmax(sc[:, 0]), 1]], axis=1)); sc = np.roll(sc, -j, 0); sc = sc if sc[3, 1] > sc[0, 1] else np.vstack([sc[:1], sc[1:][::-1]]); kk = np.nonzero((sc[:, 0] < 0) & (sc[:, 0] < -xb + 1e-4))[0][0]; sc = sc[:kk + 1]; WSp = ws_pt(sc[:, 0], sc[:, 1])
    D2 = SIDE(d2)[0]; J3 = SIDE(jn)[0]; J3[-1] = G[0, 0]; fr = G[0, :JC + 1]; C = fr[-1]; xc = W(C[0], -C[0], 23); lo, hi = np.full(23, QR - RR * 1.5), np.full(23, QR)
    for _ in range(30): mm = (lo + hi) / 2; q, nn = CAGE(np.stack([xc, mm], 1)); i = -nn[:, 1] > nn[:, 2]; lo = np.where(i, mm, lo); hi = np.where(i, hi, mm)
    R3 = CAGE(np.stack([xc, (lo + hi) / 2], 1))[0]; R3[0], R3[-1] = C, C * MX; kf = np.vstack([SIDE(np.stack([np.full(3, L.wk), W(gk[1], L.zk, 3)], 1))[0][:2], c5[:-1], WSp[:1]])
    eu = edge(gap=.0010, r=.0025); o = [(cinv(kf), BUTT), (cinv(WSp), under), (cinv(kf[::-1] * MX), BUTT), (cinv(D2 * MX), eu), (cinv(J3 * MX), BUTT), (cinv(fr * MX), BUTT), (cinv(R3)[::-1], BUTT), (cinv(fr)[::-1], BUTT), (cinv(J3)[::-1], BUTT), (cinv(D2)[::-1], eu)]; o = joined(o)
    def bend(g): p0 = _P0(np.clip(g[:, 1], QR, .60)); u = g[:, 0]; return np.stack([np.where(np.abs(u) <= 1, u * p0, np.sign(u) * (p0 + (np.abs(u) - 1) * .1)), g[:, 1]], 1)
    x_ = np.r_[1.10, 1.22, 1.36, 1.52, 1.70, 1.92]; panel(m, CAGE, o, us=np.r_[-x_[::-1], -1.0, W(-.93, .93, 19), 1.0, x_], vs=np.r_[W(-.485, -.43, 6), W(-.40, .39, 28)], cell=.022, warp=bend, clear=.3); out['roof'] = m
    # ---- the cabin's back
    m = MB(); fi = G[0, JC:]; b0 = flat(BACK, R3); b1 = flat(BACK, fi); b0[0], b0[-1] = b1[0], b1[0] * [-1, 1]; bt = np.stack([W(b1[-1, 0], -b1[-1, 0], 21), np.full(21, b1[-1, 1])], 1); o = joined([(b0, BUTT), (b1 * [-1, 1], BUTT), (bt[::-1], BUTT), (b1[::-1], BUTT)])
    panel(m, BACK, o, [(rear_window(), inn)], us=W(-.48, .48, 21), vs=[.901, 1.052, 1.062], cell=.024); out['back'] = m
    # ---- floor of the channel, engine lid
    m = MB(); cr = G[:, -1]; k = kinv(cr); B3 = np.stack([bt[:, 0], np.full(21, cr[0, 1]), np.full(21, cr[0, 2])], 1); kb = np.stack([W(k[0, 0], -k[0, 0], 21), np.full(21, k[0, 1])], 1); ye = np.stack([W(k[-1, 0], -k[-1, 0], 21), np.full(21, k[-1, 1])], 1); hl = hatch_loop()
    o = joined([(k, BUTT), (ye, BUTT), ((k * [-1, 1])[::-1], BUTT), (kb[::-1], BUTT)]); panel(m, DECK, o, [(hl, edge(fold=.020))], us=np.r_[-.485, W(-.46, .46, 17), .485], vs=np.r_[W(-1.985, -1.82, 7), W(-1.78, -.54, 22)], cell=.022, clear=.25); out['deck'] = m
    m = MB(); panel(m, DECK, hl, [(lid_hole(), edge(gap=0, r=.0025, fold=.022))], us=np.r_[W(-.45, -.38, 4), W(-.34, .34, 11), W(.38, .45, 4)], vs=np.r_[W(-1.78, -1.50, 8), W(-1.44, -.62, 12), -.585, -.555], e=edge(fold=.012, hem=.012), back=.0011, cell=.026); out['lid'] = m
    # ---- tail
    m = MB(); tr = tinv(TL); rf = tinv(G[-1]); rd = tinv(DECK(ye)[0]); rf[0] = tr[-1]; rd[0], rd[-1] = rf[-1], rf[-1] * [-1, 1]; bt = np.stack([W(-tr[0, 0], tr[0, 0], 30), np.full(30, ZN)], 1); o = joined([(bt, wrap), (tr, BUTT), (rf, BUTT), (rd, BUTT), ((rf * [-1, 1])[::-1], BUTT), ((tr * [-1, 1])[::-1], BUTT)])
    panel(m, TAILC, o, [(q, inn) for q in tail_holes()], us=np.r_[W(-.884, -.82, 11), W(-.805, -.70, 6), W(-.66, .66, 23), W(.70, .805, 6), W(.82, .884, 11)], vs=np.r_[.248, W(.270, .580, 8), .775, .786, W(.796, .834, 14)], cell=.012, clear=.3); out['tail'] = m
    return out
def nose_holes(g=0):
    """Openings in the nose, in (x, z): air for the radiator, and a slim lamp on each side."""
    r = lambda pts: offset2(ccw(rpoly(pts, .03)), g) if g else rpoly(pts, .03); s = [(.520, .398, .008), (.664, .400, .008), (.650, .444, .008), (.520, .444, .008)]
    return [r([(-.470, .222, .014), (.470, .222, .014), (.452, .322, .014), (-.452, .322, .014)]), r(s), r([(-p[0],) + p[1:] for p in s[::-1]])]
def tail_holes(g=0):
    """The dark panel with the lamps, and the plate's recess under it, in the tail chart."""
    r = lambda pts: offset2(ccw(rpoly(pts, .035)), g) if g else rpoly(pts, .035); return [r([(-.755, .606, .016), (.755, .606, .016), (.742, .762, .016), (-.742, .762, .016)])]
def lid_hole(g=0, ds=.04):
    """Opening for the slats in the engine lid, in the deck chart."""
    q = rpoly([(.355, -1.470, .024), (.355, -.605, .024), (-.355, -.605, .024), (-.355, -1.470, .024)], ds); return offset2(ccw(q), g) if g else q
