"""Windshield with its chrome frame, vent windows, side glass, and the soft top of the Magpie: raised (cloth over three bows, a clear plastic window) and folded (a bundle under a snapped-on cover)."""
from common_trim import *
from common_skin import layers_for
CH = 'chrome'; CL = 'cloth_top'; CI = 'cloth_in'
W = np.linspace
# ---- windshield
def screen():
    """-> glass, rubber, chrome frame"""
    g = pane(SCREEN, screen_loop(.006), W(-.57, .57, 19), W(.87, 1.12, 9), .0055, -.003); Lp = screen_loop(); P, N = SCREEN(Lp, 0); s = MB(); sweep(s, P, [(-.0045, -.0075), (-.0045, .0075), (-.0005, .0085), (.0065, .0055), (.0065, -.0060)], N, True, mat=RU); s_in = 1
    f = MB(); up = Lp[:, 1] > .835; i = np.nonzero(up)[0]; k = np.nonzero(np.diff(i) > 1)[0]; i = np.roll(i, -(k[0] + 1)) if len(k) else i; n = normals2(ccw(Lp)); q = ccw(Lp)[i]; out = -n[i]; Q, M = SCREEN(q + out * .0135, 0)
    a, b = Q[0], Q[-1]; Q = np.vstack([[a + unit(a - Q[1]) * .055], [a + unit(a - Q[1]) * .028], Q, [b + unit(b - Q[-2]) * .028], [b + unit(b - Q[-2]) * .055]]); M = np.vstack([M[:1], M[:1], M, M[-1:], M[-1:]])
    pr = rpoly([(-.0100, -.0115, .003), (.0085, -.0130, .004), (.0125, -.002, .005), (.0095, .0105, .005), (-.0050, .0120, .004), (-.0100, .0060, .003)], .1, arc=3); sweep(f, Q, pr, M, mat=CH); m = f
    # chrome bead at the foot, feet of the posts
    j = np.nonzero(~up)[0]; k = np.nonzero(np.diff(j) > 1)[0]; j = np.roll(j, -(k[0] + 1)) if len(k) else j; q = ccw(Lp)[j]; B_, N_ = SCREEN(q - normals2(ccw(Lp))[j] * .009, .003); sweep(m, B_, rpoly([(-.006, -.006), (-.006, .003, .002), (0, .0055, .002), (.006, .002, .002), (.006, -.006)], .1, arc=2), N_, mat=RU)
    for sg in (-1, 1):
        x = float(XS(.80)) + .010; y = float(WS(x, .80)); z = float(T(x, y)); M_ = on(NOSE, (sg * x, float(nose_b(y - .004))), 0, V(1, 0, 0)); plate(m, rpoly([(-.016, -.034, .012), (.016, -.034, .012), (.016, .034, .012), (-.016, .034, .012)], .1), .007, (), M_, .003, CH)
        for v in (-.022, .022): lathe(m, [(.0050, .006), (.0045, .0082), (.002, .0090), (0, .0085)], 10, M_ @ xf((0, v, 0)), CH)
    return g, s, m
# ---- glass in the doors: a plane that leans in as the posts do
TX = lambda z: .604 - .125 * (np.asarray(z, float) - .78) - .10 * np.maximum(np.asarray(z, float) - .78, 0) ** 2          # half width of glass and cloth above the belt
GX = Func(lambda ab: np.stack([TX(ab[:, 1]) - .006, ab[:, 0], ab[:, 1]], 1), 1)
_, _n = GX(np.array([[0, .9]])); GX.sign = 1 if _n[0][0] > 0 else -1
VY = .232                              # bar between vent window and glass
post = lambda z, d=0: A0[0] + A_DIR[0] / A_DIR[1] * (z - A0[1]) - .030 - d
ZG = 1.106                             # upper edge of the door glass, under the cloth
zslot = lambda y: float(crest(y)) - .004
def side_glass():
    """-> glass that winds down, vent glass with its chrome frame, rubber at the slot"""
    o = rpoly([(YE + .012, zslot(YE) - .012), (YE + .012, ZG - .020, .035), (YE + .045, ZG, .03), (min(VY - .010, post(ZG)), ZG, .004), (VY - .010, ZG - .001, .004), (VY - .010, zslot(VY) - .012)], .04)
    g = pane(GX, o, W(YE + .04, VY - .03, 12), W(.80, 1.08, 6), .004, -.002)
    top = A0[1] + (VY - .030 - A0[0]) * A_DIR[1] / A_DIR[0]; top = min(top, ZG); tri = rpoly([(VY, zslot(VY) + .004, .006), (post(.785), zslot(post(.79)) + .004, .006), (post(top), top, .006), (VY, top, .006)], .03); tri = ccw(tri)
    v = pane(GX, offset2(tri, .003), None, None, .004, -.002); f = MB(); on_chart(f, GX, tri, rpoly([(-.0055, -.008, .002), (.0045, -.008, .002), (.0045, .006, .002), (-.0055, .006, .002)], .1, arc=2), 0, True, mat=CH)
    P, N = GX(np.array([[VY + .030, zslot(VY) + .040]])); rbox(f, P[0] - V(.014, 0, 0), (.012, .034, .010), .003, 2, None, CH); lathe(f, [(.006, 0), (.006, .014), (0, .015)], 10, xf(P[0] - V(.004, .010, 0), (-1, 0, 0)), CH)
    y = W(YE + .010, YD - .012, 24); s = MB(); G = np.stack([0 * y + TX(.78) + .004, y, np.array([zslot(q) for q in y]) + .001], 1); sweep(s, G, rpoly([(-.004, -.012), (-.004, .002, .001), (.001, .0035, .001), (.005, -.001, .001), (.005, -.012)], .1, arc=2), V(0, 0, 1), mat=RU); return g, v, f, s
# ---- the raised top
_rt = Spline([(.42, 1.1700), (.30, 1.1735), (.12, 1.1880), (-.06, 1.1985), (-.26, 1.2030), (-.46, 1.1960), (-.64, 1.1760), (-.78, 1.1500), (-1.0, 1.090)])
BOWS = .035, -.300, -.650               # the cloth lies on these and hangs a little between them
def _sag(y): b = A([.285, *BOWS]); i = np.clip(np.searchsorted(-b, -np.asarray(y, float)) - 1, 0, len(b) - 2); u = np.clip((b[i] - y) / (b[i] - b[i + 1]), 0, 1); return .0065 * np.sin(np.pi * u) ** 1.4
RT = lambda x, y: _rt(y) - _sag(y) - (.050 * (np.abs(x) / .5) ** 2 + .020 * (np.abs(x) / .5) ** 4) * (1 - .72 * sstep((y + .02) / .26))          # flat over the windshield, rounder behind it
RB = lambda x, z: -1.022 + .905 * (z - .81) - .06 * (z - .81) ** 2 + .070 * (np.abs(x) / .5) ** 2.4          # y of the slope with the rear window
def cloth(P):
    x, y, z = np.abs(P[:, 0]), P[:, 1], P[:, 2]; f = rmax(x - TX(z) - .004 - .012 * np.sin(np.pi * np.clip((-.55 - y) / .4, 0, 1)) * 0, (z - RT(x, y)) * .98, lerp(.030, .085, sstep((.24 - y) / .26))); return rmax(f, (RB(x, z) - y) * .74, .110)
TOP = dome(cloth, .335, .26, -.640, .10, .800, .26)
def top_inv(P): P = A(P, float); a = lambda v, lo, hi, z: np.where(v > hi, hi + .26 * np.arctan2(v - hi, z - .80), np.where(v < lo, lo - .26 * np.arctan2(lo - v, z - .80), v)); return TOP.inv(P, np.stack([a(P[:, 0], -.335, .335, P[:, 2]), a(P[:, 1], -.640, .10, P[:, 2])], 1))
def on_cloth(P):
    """The place on the cloth nearest to a guess."""
    P = A(P, float).copy()
    for _ in range(12): f = cloth(P); h = 1e-4; g = np.stack([(cloth(P + h * e) - cloth(P - h * e)) / (2 * h) for e in np.eye(3)], 1); P -= g * (f / np.maximum((g * g).sum(1), .2))[:, None] * .9
    return P
def hem_line(n=15):
    """Lower edge of the cloth behind the door, right side, on the deck round the cockpit: from the rear end of the door glass to the middle."""
    y = W(YE - .010, -.80, 7); a = np.stack([0 * y + .600, y, T(.60, y) + .010], 1); x = W(.56, 0, n); b = np.stack([x, 0 * x - .96, T(x, 0 * x - .98) + .012], 1); P = np.vstack([a, b])
    for _ in range(8): P = on_cloth(P); P[:, 2] = T(P[:, 0], P[:, 1]) + .010
    P = on_cloth(P); P[0, 1] = YE - .010; P[-1, 0] = 0; return resample(P, .035)
def window(ds=.03): return rpoly([(-.315, .845, .05), (.315, .845, .05), (.300, 1.072, .055), (-.300, 1.072, .055)], ds)          # rear window, (x, z)
def raised():
    """-> cloth with everything sewn to it, clear window, frame inside"""
    m = MB(); hem = hem_line(); z = 1.112; ys = W(.255, YE - .010, 16); rail_ = on_cloth(np.stack([TX(z) + 0 * ys, ys, 0 * ys + z], 1)); rail_[:, 1] = ys
    x = W(float(rail_[0, 0]), -float(rail_[0, 0]), 19); yh = WS(x, 1.150) + .010; hd = np.stack([x, yh, RT(x, yh)], 1); hd = on_cloth(hd); zc = np.linspace(rail_[-1, 2], hem[0, 2], 9)[1:-1]; bk = np.stack([TX(zc) + .004, 0 * zc + YE - .010, zc], 1); f = V(-1, 1, 1)
    hd[0], hd[-1] = rail_[0], rail_[0] * f; half = np.vstack([rail_, bk, hem]); o3 = np.vstack([half, (half * f)[::-1][1:], hd[1:-1][::-1]]); o = top_inv(o3); w = window(); w3 = np.stack([w[:, 0], RB(w[:, 0], w[:, 1]), w[:, 1]], 1); w2 = top_inv(on_cloth(w3))
    e = edge(gap=0, r=.0016, fold=.0008, seg=1); u = np.r_[W(0, .34, 9), W(.37, .70, 11)]; panel(m, TOP, o, [(w2, e)], us=np.r_[-u[:0:-1], u], vs=np.r_[W(-1.02, -.66, 13), W(-.62, .10, 21), .125, .15, .18, .21, .24, .27, .30], e=e, cell=.05, mat=CL, back=.0026, backmat=CI)
    # seams bound with tape, hem, frame of the window
    tape = lambda P, w=.0085, h=.0022, closed=False: sweep(m, P, [(-w, -.001), (-w, h * .6), (-w * .5, h), (w * .5, h), (w, h * .6), (w, -.001)], TOP.nrm(P), closed, mat=CL)
    for sg in (-1, 1):
        s1 = on_cloth(np.stack([0 * W(0, 1, 22) + .405 - .05 * W(0, 1, 22), W(.27, -.74, 22), RT(.40, W(.27, -.74, 22))], 1)); zz = W(1.10, .85, 10); s2 = on_cloth(np.stack([.352 + .03 * W(0, 1, 10), RB(.36, zz), zz], 1)); h_ = hem[np.argmin(np.abs(hem[:, 0] - .388))][None]; s = on_cloth(smooth_path(np.vstack([s1, s2, h_]), n=36)); tape(s * [sg, 1, 1], .0070)
        b_ = np.vstack([rail_, bk[:0]]); tape(b_ * [sg, 1, 1], .0100, .0030); tape(np.vstack([rail_[-1:], bk, hem[:1]]) * [sg, 1, 1], .0100, .0030)
        for q in hem[2::3]: lathe(m, [(.0062, .001), (.0056, .0036), (.0025, .0046), (0, .0042)], 10, xf(on_cloth(q[None] + V(0, 0, .010))[0] * [sg, 1, 1], TOP.nrm(on_cloth(q[None] + V(0, 0, .010)))[0] * [sg, 1, 1]), CH)
    h2 = np.vstack([hem, (hem * f)[::-1][1:]]); tape(h2 + V(0, 0, .002), .0095, .0030); P = on_cloth(w3); tape(P, .0095, .0026, True); tape(hd, .0110, .0034)
    # clear window: slightly rippled plastic
    g = MB(); wi = offset2(w2, .004) if inside(w2, (w2[:1] + normals2(w2)[:1] * .004))[0] else offset2(w2, -.004); c = TOP.shifted(-.0016); panel(g, c, wi, us=W(-.28, .28, 15), vs=W(-.95, -.78, 9), cell=.04, e=edge(gap=0, r=.0004, fold=.0006, seg=1), mat='plastic_clear', back=.0012)
    # inside: three bows, side rails with their joints, header with two latches
    k = MB(); steel = 'steel_black'
    for i, yb in enumerate(BOWS): x_ = W(-.555, .555, 25); P = np.stack([x_, 0 * x_ + yb, RT(x_, yb + 0 * x_) - .004], 1); P = on_cloth(P); P[:, 1] = yb; N = TOP.nrm(P); P = P - N * .0125; q = P[np.abs(P[:, 0]) < TX(1.10) - .02]; tube(k, q, .0080 if i < 2 else .0095, 8, steel, caps=True)
    for sg in (-1, 1):
        y = W(.225, YE + .030, 12); r = np.stack([TX(1.095) - .020 + 0 * y, y, 0 * y + 1.100], 1); r = r * [sg, 1, 1]; sweep(k, r, rpoly([(-.006, -.010, .002), (.006, -.010, .002), (.006, .010, .002), (-.006, .010, .002)], .1, arc=2), V(0, 0, 1), mat=steel)
        d = smooth_path(A([(TX(1.095) - .020, YE + .030, 1.100), (TX(1.0) - .024, YE - .010, 1.020), (TX(.9) - .030, YE - .050, .910), (.548, YE - .075, .800), (.540, YE - .080, .720)]) * [sg, 1, 1], n=14); sweep(k, d, rpoly([(-.004, -.012, .002), (.004, -.012, .002), (.004, .012, .002), (-.004, .012, .002)], .1, arc=2), V(sg, 0, 0), mat=steel)
        d = smooth_path(A([(TX(1.095) - .028, -.330, 1.094), (.545, -.45, .99), (.535, YE - .030, .860), (.533, YE - .080, .740)]) * [sg, 1, 1], n=12); sweep(k, d, rpoly([(-.004, -.010, .002), (.004, -.010, .002), (.004, .010, .002), (-.004, .010, .002)], .1, arc=2), V(sg, 0, 0), mat=steel)
        for p in ((TX(1.095) - .020, .02, 1.100), (TX(1.095) - .020, -.33, 1.100), (.533, YE - .080, .735)): lathe(k, [(.0105, -.010), (.0105, .010), (.008, .012), (0, .012)], 12, xf(A(p) * [sg, 1, 1], (-sg, 0, 0)), 'steel_zinc')
        # latch: a hook with a lever over the frame of the windshield
        x_ = .40; y0 = float(WS(x_, 1.140)); rbox(k, (sg * x_, y0 - .038, 1.138), (.030, .046, .012), .003, 2, None, CH); rbox(k, (sg * x_, y0 - .045, 1.127), (.014, .058, .007), .002, 1, None, CH)
    x_ = W(-.53, .53, 17); y_ = WS(x_, 1.142) - .018; hz = 1.1525 + .010 * (1 - (x_ / .53) ** 2); sweep(k, np.stack([x_, y_, hz], 1), rpoly([(-.018, -.007, .003), (.016, -.007, .003), (.016, .006, .003), (-.018, .008, .003)], .1, arc=2), V(0, 0, 1), mat=CI); return m, g, k
# ---- the folded top
def folded():
    """A long soft bundle round the rear edge of the cockpit under a snapped cover, a little higher in the middle, with the ends of the frame showing at the hinges."""
    m = MB(); n = 45; t = W(-1, 1, n); xb = .515; P = rpoly([(xb + .010, -.600), (xb + .008, -.700), (xb - .035, -.905, .150), (0, -.915), (-xb + .035, -.905, .150), (-xb - .008, -.700), (-xb - .010, -.600)], .03, closed=False, arc=12); P = resample(P, n=n); s = arclen(P); s = s / s[-1] * 2 - 1; z = T(P[:, 0], P[:, 1]) + .004; R = []; up = V(0, 0, 1); pp = np.column_stack([P, z]); Tn, Sd, U = frames(pp, up)
    h = .098 * (1 - .55 * np.abs(s) ** 3) + .004 * np.cos(s * 9 * np.pi) * (1 - np.abs(s)); a, b = .098, .118          # height; reach forward and back
    if (Sd[n // 2] @ V(0, 1, 0)) < 0: Sd = -Sd
    end = np.sqrt(np.clip(1 - np.clip(1 - (1 - np.abs(s)) / .13, 0, 1) ** 2, 0, 1)); wide = lerp(.30, 1, end); fold = .0035
    for q in W(0, 1, 15):
        th = math.pi * q; c, d = math.cos(th), math.sin(th); w = np.where(c > 0, a, b) * (1 - .30 * np.abs(s) ** 4) * wide; u = np.sign(c) * abs(c) ** .72 * w; v = h * abs(d) ** .80; v = v + fold * np.sin(q * 5 * np.pi + s * 2.0) * abs(d); zb = T(np.abs(pp[:, 0] + Sd[:, 0] * u), pp[:, 1] + Sd[:, 1] * u) + .003; zb = np.where(c > .3, np.minimum(zb, z), zb)
        R.append(np.stack([pp[:, 0] + Sd[:, 0] * u, pp[:, 1] + Sd[:, 1] * u, lerp(z - .002, 0, 0) * 0 + zb * (1 - abs(d) ** .5) + (z + v * lerp(.12, 1, end)) * abs(d) ** .5], 1))
    G = np.stack(R, 1); grid(m, G, mat=CL, ang=60); q = m.p[-1]; fixf(q, unit(G[n // 2, 7] - V(0, -.91, .70)))
    for i in (0, -1): cap(m, G[i], unit(pp[i] - pp[i + (1 if i == 0 else -1)]), CL)
    # welt along the ridge, hem and snaps on the deck side
    ridge = G[:, 7] + up * .001; sweep(m, ridge, circle2((0, 0), .0042, 7), up, mat=CL); back_ = G[:, -1]; sweep(m, back_ + V(0, 0, .0015), [(-.010, -.001), (-.010, .003), (0, .0042), (.010, .003), (.010, -.001)], up, mat=CL)
    for i in range(3, n - 3, 4): lathe(m, [(.0062, .002), (.0056, .0050), (.0025, .0060), (0, .0056)], 10, xf(back_[i] + V(0, 0, .002)), CH)
    return m
