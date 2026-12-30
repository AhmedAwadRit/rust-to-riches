"""Outside sheet metal of the Nonna. The tub, the cabin and the two lids are cut out of the one surface in nonna_shape."""
from common_skin import layers_for, orient_flip, puv
from nonna_shape import *
from nonna_shape import _shift, _parts
from kit import *
W = lambda lo, hi, n: np.linspace(lo, hi, n)
WN = YA + Q * .42                     # side chart: seam between fender and nose, outside the lamp
XB = .450                             # seam between the cabin's side and its back
WC = -.765                            # side chart: where the crease of the deck runs out on the shoulder
ZR = 1.262                            # roof seam across the back, on the brow
ZN = .245                             # lower edge of nose and tail
PE = .200                             # y where the pillar skin hands over to the roof panel
def seam(w):
    """Height of the hidden seam between fender or side and the top of the tub. Lower beside the door gap, where the pillar foot begins."""
    w = np.asarray(w, float); z = zs(w) - .012 - .046 * (1 - sstep((w - YD) / .17)) * (w > 0); return z - (zs(w) - .012 - .728) * sstep((w - 1.02) / (WN - 1.02))
def dinv(ch, p0, r, q0, q1, zc, P):
    """Chart coordinates of points on a dome."""
    h = np.maximum(P[:, 2] - zc, .02); d = P[:, 1] - np.clip(P[:, 1], q0, q1); p = np.sign(P[:, 0]) * np.maximum(np.abs(P[:, 0]) - p0, 0)
    return ch.inv(P, np.stack([np.clip(P[:, 0], -p0, p0) + r * np.arctan2(p, h), np.clip(P[:, 1], q0, q1) + r * np.arctan2(d, h)], 1))
hinv = lambda P: dinv(HOOD, .42, .22, .55, 1.14, .50, P)
kinv = lambda P: dinv(DECK, .42, .22, -1.16, -.95, .50, P)
rinv = lambda P: ROOFC.inv(P, np.stack([P[:, 0], np.clip(P[:, 1], -1.04, .44)], 1))
MX = V(-1, 1, 1)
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
def door_front(d):
    """Splits the door gap at the shoulder seam: the part from there up to the pillar foot, and the rest over the top and down to the sill."""
    z0 = float(seam(YD)); i = np.argmin(np.linalg.norm(d - [YD, z0], axis=1)); q = np.roll(d, -i, 0); q = q if q[1, 1] > q[0, 1] else np.vstack([q[:1], q[1:][::-1]]); q[0] = YD, z0
    j = np.nonzero(np.abs(q[:, 0] - YD) < 1e-6)[0]; j = j[j < len(q) // 3][-1]; k = np.nonzero(np.abs(q[:, 1] - .250) < 1e-6)[0]; return q[:j + 1], np.vstack([q[j:k[-1] + 1]])
def pillar(ns=20, nt=8):
    """A pillar outside: from the drip rail over the corner to the windshield rubber."""
    r = rail(.01); r = resample(r[r[:, 0] > PE], n=ns); C1, _ = SIDE(r); z = W(.9160, 1.2360, ns); C2 = ws_pt(XS(z) - .016 * sstep((z - 1.195) / .042), z); O = (C1 + C2) / 2 + V(-.06, -.07, -.05); t = W(0, 1, nt + 1)
    a, b = unit(C1 - O), unit(C2 - O); w = np.arccos((a * b).sum(1))[:, None]; D = np.stack([(np.sin((1 - k) * w) * a + np.sin(k * w) * b) / np.sin(w) for k in t], 1); lo = np.zeros(D.shape[:2]); hi = lo + .5
    for _ in range(34): m = (lo + hi) / 2; i = body((O[:, None] + D * m[..., None]).reshape(-1, 3)).reshape(m.shape) < 0; lo = np.where(i, m, lo); hi = np.where(i, hi, m)
    P = O[:, None] + D * lo[..., None]; return P, SIDE.nrm(P.reshape(-1, 3)).reshape(P.shape)
def lid3d():
    """The engine lid's edge in space, from the right lower corner over the deck to the left lower corner."""
    h = hatch_loop(.025); h = h[h[:, 1] > HZ0 + 1e-6]; i = np.argmax(np.linalg.norm(np.diff(np.vstack([h, h[:1]]), axis=0), axis=1)); h = np.roll(h, -(i + 1), 0); h = h if h[0, 0] > 0 else h[::-1]; return HATCH(h)[0]
FLAP = (.690, .712)
flap_loop = lambda ds=.012: rpoly([(FLAP[0] - .046, FLAP[1] - .036, .016), (FLAP[0] + .046, FLAP[1] - .036, .016), (FLAP[0] + .046, FLAP[1] + .036, .016), (FLAP[0] - .046, FLAP[1] + .036, .016)], ds)
SLOTS = [(s * (.092 + .086 * i), b) for s in (-1, 1) for i in range(4) for b in (.700, .742, .784, .826)]            # middle of each louver in the engine lid (x, b)
def louvers(m):
    """Pressed louvers: the metal is slit and pushed out below the slit's upper edge."""
    H_, V_ = .0355, .0150
    for x, b in SLOTS:
        g = [];
        for v in (0, .55, 1):
            for u in (-1, -.68, .68, 1): k = (1 - abs(u) ** 3.2) * math.sin(min(v * 1.0, 1) * math.pi * .56) ; g.append((x + u * H_ * (1 - .05 * v), b + V_ * (.95 - 1.75 * v), .0098 * k * (1 if v < 1 else .97)))
        g = A(g); P, N = HATCH(g[:, :2]); P = P + N * (g[:, 2:3] + .0002); G = P.reshape(3, 4, 3).transpose(1, 0, 2); n = N.mean(0); sheet(m, G, n, 0, 'paint_body', 70); sheet(m, G - n * .0009, -n, 0, 'paint_body', 70)
RP = .130                             # radius of the round patch that carries a lamp pod
def pod_patch(m, sx):
    """The lamp pod: rings of quads round the lamp, spaced along the metal."""
    n = 36; t = np.arange(n + 1) / n * 2 * math.pi; r = np.r_[W(LAMP_R + .0065, POD - .013, 4), W(POD - .012, POD + .012, 26), W(POD + .013, RP, 12)]; G = []
    for a in t: q, _ = FACE(np.stack([sx * LAMP_AT[0] + r * math.cos(a), LAMP_AT[1] + r * math.sin(a)], 1)); G.append(resample(q, n=10))
    G = A(G); G[-1] = G[0]; N = FACE.nrm(G.reshape(-1, 3)).reshape(G.shape); rim = G[:, 0]; c = V(sx * LAMP_AT[0], 0, LAMP_AT[1]); inw = unit((c - rim) * [1, 0, 1]); a_ = W(0, math.pi / 2, 4)[1:]
    roll = np.stack([rim + inw * .003 * math.sin(x) - V(0, 1, 0) * .003 * (1 - math.cos(x)) for x in a_] + [rim + inw * .003 - V(0, .030, 0)], 1); rn = np.stack([V(0, 1, 0) * math.cos(x) + inw * math.sin(x) for x in a_] + [inw], 1)
    P = np.concatenate([roll[:, ::-1], G], 1); N = np.concatenate([rn[:, ::-1], N], 1); s_ = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P[0], axis=0), axis=1))]); uv = np.stack(np.meshgrid(t * .10, s_, indexing='ij'), 2) + V(4 + 2 * (sx > 0), 0); grid(m, P, mat='paint_body', N=N, uv=uv, flip=orient_flip(P[:, 4:], N[:, 4:]))
class Foot:
    """The narrow band of metal between the tub and the windshield: from the door gap round the foot of the pillar and along the rubber to the other side. Chart (way along, z)."""
    def __init__(s, T):
        s.s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(T[:, :2], axis=0), axis=1))]); s.T = T; n = Chart(cabin, None).nrm(T) * [1, 1, 0]; n = unit(n); i = s.s < .035; j = s.s > s.s[-1] - .035; n[i] = 1, 0, 0; n[j] = -1, 0, 0
        for _ in range(3): n[1:-1] = unit(n[:-2] + 2 * n[1:-1] + n[2:])
        s.n = n; g = lambda a, F: np.stack([np.interp(a, s.s, F[:, i]) for i in range(F.shape[1])], 1); s.ch = Chart(cabin, lambda ab: (np.column_stack([(g(ab[:, 0], T) - g(ab[:, 0], n) * .09)[:, :2], ab[:, 1]]), unit(g(ab[:, 0], n)))); s.top = lambda a: np.interp(a, s.s, T[:, 2])
        lo, hi = np.full(len(T), .740), T[:, 2] - .004
        for _ in range(30): m = (lo + hi) / 2; up = tub(s.ch(np.stack([s.s, m], 1))[0]) < 0; lo = np.where(up, m, lo); hi = np.where(up, hi, m)
        lo[[0, -1]] = float(seam(YD)); s.lo = lo; s.low = lambda a: np.interp(a, s.s, lo)
def lay(o, k, ds, skip=0): return [(a + skip, b - skip, d) for a, b, d in layers_for(o, k, ds)]
def arch_ix(o):
    """Which piece of the outline is the wheel opening."""
    return max(range(len(o)), key=lambda i: (o[i][1]['fold'] == .018) * len(o[i][0]))
def skins():
    out = {}; e = edge(); under = edge(gap=.001, r=.002, fold=.010); wrap = edge(gap=0, r=.0030, fold=.016, hem=.008); d = door_loop(.022); dw = door_window(); qw = quarter_window(); f0, dp = door_front(d); foot = dp[:1 + np.argmin(np.linalg.norm(dp - _shift(A0, .024), axis=1))]; dp = dp[len(foot) - 1:]; LAY = [.009, .015, .022, .030, .038, .047, .057, .069]; ROW = [.012, .024, .037, .052, .070]
    # ---- trunk lid
    m = MB(); ho = hood_outline(); panel(m, HOOD, ho, us=W(-.46, .46, 21), vs=np.r_[W(.62, 1.12, 13), W(1.15, 1.42, 10)], e=edge(fold=.012, hem=.012), back=.0011); out['hood'] = m
    # ---- fender: shoulder seam, nose seam, wheel opening, door gap
    m = MB(); a = arch(YF, ZN, .175); w = W(YD, WN, 30); top = np.stack([w, seam(w)], 1); zz = W(float(seam(WN)), ZN, 14); nose = np.stack([np.full(14, WN), zz], 1); lowf = np.stack([W(WN, a[0, 0], 7), np.full(7, ZN)], 1); lowr = np.stack([W(a[-1, 0], YD, 4), np.full(4, .175)], 1)
    o = [(top, BUTT), (nose, BUTT), (lowf, wrap), (a, edge(gap=0, r=.0035, fold=.018, hem=.010)), (lowr, under), (np.stack([np.full(18, YD), np.r_[.175, .250, W(.29, .72, 11), W(.735, float(seam(YD)), 5)]], 1), e)]; o = joined(o)
    lines = lambda lo, n: [lambda w, t=t: lerp(lo, seam(w), t) for t in W(0, 1, n)[1:-1]]
    for k, hs in (('fender_r', [(flap_loop(), edge(gap=.0015, r=.0015, fold=.014))]), ('fender_l', [])): m = MB(); panel(m, SIDE, o, hs, us=W(YD + .03, WN - .02, 24), vs=[lambda w, z=z: np.full(np.shape(w), z) for z in (.188, .206, .226)] + lines(.235, 16), layers=layers_for(o, arch_ix(o), LAY), e=e); out[k] = m
    m = MB(); panel(m, SIDE, flap_loop(), e=edge(gap=.0015, r=.0015, fold=.006, hem=.006), back=.002); out['flap'] = m
    # ---- nose, looked at from the front
    m = MB(); R, _ = SIDE(nose); R = R[:, [0, 2]]; xe = R[0, 0]; xt = W(xe, .28, 12); zt = lerp(.650, R[0, 1], sstep((xt - .285) / .075)); tr = np.stack([xt, zt], 1); mid = np.stack([W(.28, -.28, 15), np.full(15, .650)], 1); L_ = lambda q: q[::-1] * [-1, 1]
    lamp = lambda s: circle2((s * LAMP_AT[0], LAMP_AT[1]), RP, 36); bt = np.stack([W(-R[-1, 0], R[-1, 0], 26), np.full(26, ZN)], 1)
    o = [(bt, wrap), (R[::-1], BUTT), (tr, BUTT), (mid, BUTT), (L_(tr), BUTT), (L_(R[::-1]), BUTT)]; o = joined(o); panel(m, FACE, o, [(lamp(1), BUTT), (lamp(-1), BUTT)], us=np.r_[W(-.60, -.32, 13), W(-.28, .28, 13), W(.32, .60, 13)], vs=np.r_[W(.262, .46, 7), W(.48, .72, 12)], cell=.028); pod_patch(m, 1); pod_patch(m, -1); out['nose'] = m
    # ---- top of the tub in front: fender crowns, cowl, foot of the windshield
    P, N = pillar(); m = MB(); T3, _ = SIDE(top); F3, _ = SIDE(f0); fr = np.stack([tr[:, 0], tr[:, 1]], 1); G3, _ = FACE(fr); M3, _ = FACE(mid); xb = W(P[0, -1, 0], -P[0, -1, 0], 24); B3 = ws_pt(xb, .8930 + (P[0, -1, 2] - .8930) * (xb / xb[0]) ** 2)
    S4, _ = SIDE(foot); top_ = np.vstack([S4, P[0], B3[1:-1], P[0][::-1] * MX, S4[::-1] * MX]); ft = Foot(top_); K3, _ = ft.ch(np.stack([ft.s, ft.lo], 1)); z1 = ft.lo[0]; fz = np.r_[z1, W(z1, T3_ := S4[0, 2], 6)[1:]]
    o = [(hinv(M3)[::-1], BUTT), (hinv(G3)[::-1], BUTT), (hinv(T3)[::-1], BUTT), (hinv(K3), BUTT), (hinv(T3 * MX), BUTT), (hinv(G3 * MX), BUTT)]; o = joined(o); at = lambda P_: int(np.argmin([np.linalg.norm(q - hinv(P_[None]), axis=1).min() for q, _ in o]))
    panel(m, HOOD, o, [(ho, edge(fold=.020, hem=0))], us=np.r_[W(-.70, -.46, 11), W(-.42, .42, 17), W(.46, .70, 11)], vs=np.r_[W(.555, .72, 7), W(.76, 1.12, 10), W(1.15, 1.47, 13)], cell=.026, layers=lay(o, at(T3[9]), ROW, 4) + lay(o, at(T3[9] * MX), ROW, 4) + lay(o, at(K3[len(K3) // 2]), [.010, .022, .036], 6))
    n = ft.s[-1]; o = [(np.stack([ft.s, ft.lo], 1), BUTT), (np.stack([np.full(len(fz), n), fz], 1), e), (np.stack([ft.s, ft.top(ft.s)], 1)[::-1], under), (np.stack([np.zeros(len(fz)), fz], 1)[::-1], e)]; o = joined(o); panel(m, ft.ch, o, us=np.r_[W(.012, .16, 8), W(.19, n - .19, 24), W(n - .16, n - .012, 8)], vs=[lambda a, t=t: lerp(ft.low(a), ft.top(a), t) for t in (.18, .5, .82)], cell=.012); out['top'] = m
    # ---- door
    m = MB(); zl = [lambda w, t=t: lerp(.262, zs(w) - .040, t) for t in W(0, 1, 12)] + [lambda w, q=q: zs(w) + q for q in (-.026, -.013, 0, .013, .026, .040, .056, .074)] + [lambda w, t=t: lerp(zs(w) + .096, 1.275, t) for t in W(0, 1, 9)]
    panel(m, SIDE, d, [(dw, edge(gap=0, r=.002, fold=.014))], us=W(YE + .018, YD - .018, 25), vs=zl, e=edge(fold=.010, hem=.010)); out['door'] = m
    # ---- side: strip over the door, quarter, round the corner to the engine lid below and to the rear window above
    LD = lid3d(); wl = lambda P_: SIDE.inv(P_, np.stack([YB(P_[:, 2]) - Q - np.maximum(.45 - P_[:, 0], -.10), P_[:, 2]], 1))
    r = rail(); xb = W(0, 1, 9)[1:]; e3, _ = BACK(A([[XB, ZR]])); wt = SIDE.inv(e3, A([[-1.16, ZR]]))[0, 0]; rb = np.stack([lerp(r[-1, 0], wt, xb), lerp(r[-1, 1], ZR, xb)], 1)
    c3, _ = BACK(np.stack([np.full(10, XB), W(ZR, .862, 10)], 1)); cw = SIDE.inv(c3, np.stack([np.full(10, -1.16), c3[:, 2]], 1)); wk = cw[-1, 0]
    for _ in range(12): p3, _ = BACK(A([[XB, crease(A([wk]))[0]]])); wk = SIDE.inv(p3, A([[-1.16, p3[0, 2]]]))[0, 0]     # where the crease crosses the seam
    wc = W(wk, WC, 26); cr = np.stack([wc, np.maximum(crease(wc), seam(wc))], 1); cw = cw[cw[:, 1] > cr[0, 1] + .008]
    z0 = float(seam(-1.36)); lr = LD[(LD[:, 0] > 0)]; lr = lr[lr[:, 2] < z0 - .012]; lr = np.vstack([lr[lr[:, 2].argsort()]]); g = wl(lr); gb = g[0]; wz = g[-1, 0]; g = np.vstack([[[gb[0], ZN]], [[gb[0], .32]], g, [[wz, float(seam(wz))]]])
    ws_ = W(wz, WC, 34); sm = np.stack([ws_, seam(ws_)], 1); a = arch(YR, .175, ZN); lowr = np.stack([W(a[-1, 0], gb[0], 12), np.full(12, ZN)], 1)
    o = [(dp, e), (A([[YD, .250], [YD, .175]]), under), (np.stack([W(YD, a[0, 0], 13), np.full(13, .175)], 1), under), (a, edge(gap=0, r=.0035, fold=.018, hem=.010)), (lowr, wrap), (g, e), (sm, BUTT), (A([[WC, float(seam(WC))], [WC, float(cr[-1, 1]) + 1e-4]]), BUTT), (cr[::-1], BUTT), (np.vstack([cr[:1], cw[::-1]]), BUTT), (rb[::-1], under), (r[::-1], under), (np.vstack([r[:1], dp[:1]]), BUTT)]; o = joined(o)
    zl = [lambda w, z=z: np.full(np.shape(w), z) for z in (.188, .206, .226)] + [lambda w, t=t: lerp(.250, zs(w) - .040, t) for t in W(0, 1, 13)] + [lambda w, q=q: zs(w) + q for q in (-.026, -.013, 0, .013, .026, .040, .056, .074)] + [lambda w, t=t: lerp(zs(w) + .096, 1.268, t) for t in W(0, 1, 10)]
    m = MB(); panel(m, SIDE, o, [(qw, edge(gap=0, r=.002, fold=.014))], us=np.r_[W(gb[0] + .02, -1.18, 13), W(-1.15, -.50, 20), W(-.455, .50, 20)], vs=zl, layers=layers_for(o, arch_ix(o), LAY), e=e, cell=.034); grid(m, P[:, ::-1], mat='paint_body', N=N[:, ::-1], uv=puv(P, 3.0)); out['side'] = m
    # ---- the cabin's back
    m = MB(); C3 = SIDE(cr)[0]; q = c3[:, [0, 2]]; q = q[q[:, 1] > C3[0, 2] + .008]; xc = W(XB, -XB, 25); zc = []
    for x in xc:
        lo, hi = .80, .92
        for _ in range(30): mm = (lo + hi) / 2; pp, _ = BACK(A([[x, mm]])); lo, hi = (mm, hi) if tub(pp)[0] < 0 else (lo, mm)
        zc.append(lo)
    zc = A(zc); zc[0] = zc[-1] = C3[0, 2]; xc[0], xc[-1] = C3[0, 0], -C3[0, 0]; base = np.stack([xc, zc], 1); top_ = np.stack([W(-XB, XB, 21), np.full(21, ZR)], 1); o = [(base[::-1], BUTT), (np.vstack([base[:1], q[::-1]]), BUTT), (top_[::-1], BUTT), (np.vstack([q, base[:1]]) * [-1, 1], BUTT)]; o = joined(o)
    panel(m, BACK, o, [(rear_window(), edge(gap=0, r=.002, fold=.014))], us=W(-.44, .44, 23), vs=np.r_[W(.885, 1.205, 9), 1.224, 1.232, 1.240, 1.248], cell=.030); out['back'] = m
    # ---- rear deck around the engine lid
    m = MB(); up = LD[(LD[:, 2] >= z0 - .012) | (LD[:, 1] > -1.35)]; S3, _ = SIDE(sm); s0 = S3[:1]; D3, _ = BACK(base); X3, _ = SIDE(A([[WC, float(seam(WC))], [WC, float(cr[-1, 1])]]))
    o = [(kinv(np.vstack([s0, up, s0 * MX])), e), (kinv(S3 * MX), BUTT), (kinv(X3 * MX), BUTT), (kinv(C3[::-1] * MX), BUTT), (kinv(D3[::-1]), BUTT), (kinv(C3), BUTT), (kinv(X3)[::-1], BUTT), (kinv(S3)[::-1], BUTT)]; o = joined(o); at = lambda P_: int(np.argmin([np.linalg.norm(q - kinv(P_[None]), axis=1).min() for q, _ in o]))
    panel(m, DECK, o, us=np.r_[W(-.70, -.46, 11), W(-.42, .42, 19), W(.46, .70, 11)], vs=np.r_[W(-1.50, -1.18, 12), W(-1.15, -.76, 16)], cell=.026, layers=layers_for(o, at(S3[17]), ROW[:4]) + layers_for(o, at(S3[17] * MX), ROW[:4]) + layers_for(o, at(D3[12]), [.010, .022])); out['deck'] = m
    # ---- engine lid with its louvers, and the panel under it
    m = MB(); slot = lambda x, b: rpoly([(x - .030, b - .0085, .003), (x + .030, b - .0085, .003), (x + .030, b + .0045, .003), (x - .030, b + .0045, .003)], .07, arc=1)
    panel(m, HATCH, hatch_loop(.025), [(slot(x, b), edge(gap=0, r=.0008, fold=.003, seg=1)) for x, b in SLOTS], us=W(-.44, .44, 23), vs=np.r_[W(.43, .66, 7), .678, .721, .763, .805, .848, W(.88, 1.0, 5)], e=edge(fold=.012, hem=.012), he=edge(gap=0, r=.0008, fold=.003, seg=1), back=.0011); louvers(m); out['lid'] = m
    m = MB(); w = W(-LID_X, LID_X, 16); o = [(np.stack([w, np.full(16, ZN)], 1), wrap), (A([[LID_X, ZN], [LID_X, .32], [LID_X, HZ0]]), e), (np.stack([w[::-1], np.full(16, HZ0)], 1), e), (A([[-LID_X, HZ0], [-LID_X, .32], [-LID_X, ZN]]), e)]; panel(m, TAIL, o, us=W(-.42, .42, 13), vs=W(.265, .385, 5), e=e, back=.0011); out['tail'] = m
    # ---- roof
    m = MB(); C, _ = SIDE(np.vstack([r[r[:, 0] < PE + .001], rb])); fr = P[-1]; C = np.vstack([fr[:1], C[1:]]); xg = W(fr[-1, 0], -fr[-1, 0], 24); zg = fr[-1, 2] + .0140 * (1 - (xg / xg[0]) ** 2); yg = ws_pt(xg, zg); T3, _ = BACK(top_[::-1])
    o = [(rinv(yg), under), (rinv(fr[::-1] * MX), BUTT), (rinv(C * MX), under), (rinv(T3[::-1]), BUTT), (rinv(C[::-1]), under), (rinv(fr), BUTT)]; o = joined(o); panel(m, ROOFC, o, us=np.r_[-.56, -.53, -.50, W(-.46, .46, 17), .50, .53, .56], vs=np.r_[W(-1.03, -.80, 9), W(-.75, .15, 17), W(.18, .42, 9)], e=e, cell=.032); out['roof'] = m
    return out
