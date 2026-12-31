"""Outside sheet metal of the Goshawk, cut out of the one surface in goshawk_shape. The fenders run round the front corners and carry the lamps; the nose between them is one small panel with the beak and the mouth."""
from common_skin import puv, orient_flip, layers_for
from car import *
from kit import *
from goshawk_shape import *
PE = PILLAR - .005                    # y where the pillar skin hands over to the roof panel
W = lambda lo, hi, n: np.linspace(lo, hi, n)
def zlevels(sill=False):
    """Grid lines that follow the shoulder on their way up."""
    L = ([lambda w, z=z: np.full(np.shape(w), z) for z in (.186, .204, .224, .248)] if sill else []) + [lambda w, t=t: lerp(.292, zs(w) - .145, t) for t in W(0, 1, 8)]
    L += [lambda w, d=d: zs(w) + d for d in (-.126, -.119, -.111, -.103, -.092, -.076, -.058, -.036, -.020, -.008, .004, .016, .030, .046)]
    return L + [lambda w, t=t: lerp(zs(w) + .046, 1.155, t) for t in W(0, 1, 11)[1:]]
def door_part(d):
    """The door gap from the shoulder seam at the front, over the top and down to the front lower corner, for the body side."""
    i = np.argmin(np.linalg.norm(d - [YD, float(zs(YD))], axis=1)); q = np.roll(d, -i, 0); up = q[1, 1] > q[0, 1]; q = q if up else np.vstack([q[:1], q[1:][::-1]]); k = int(np.argmin(np.linalg.norm(q - [YD - .02, SILL], axis=1))); return q
def pillar(ns=28, nt=12):
    """A pillar outside: from the drip rail over the corner to the windshield rubber. Ends where the roof panel starts."""
    z = np.r_[W(ZW, ZH - RTOP, ns - 7), ZH - RTOP + RTOP * np.sin(W(0, np.pi / 2, 8)[1:])]; C2 = ws_pt(xs_top(z), z); al = lambda y, z: y * A_DIR[0] + z * A_DIR[1]
    r = rail(.004); r = r[r[:, 0] > PE]; s = al(r[:, 0], r[:, 1]); t = np.maximum.accumulate(al(C2[:, 1], C2[:, 2])); k = W(0, 1, ns); t = t + (s[0] - t[0]) * (1 - sstep(k / .45)) + (s[-1] - t[-1]) * sstep((k - .6) / .4); t = np.interp(k, k, np.maximum.accumulate(t)) + k * 1e-6; r = np.stack([np.interp(t, s, r[:, 0]), np.interp(t, s, r[:, 1])], 1); r[0] = rail(.004)[0]; C1, _ = SIDE(r); O = (C1 + C2) / 2 + V(-.06, -.08, -.06); t = W(0, 1, nt + 1)
    a, b = unit(C1 - O), unit(C2 - O); w = np.arccos((a * b).sum(1))[:, None]; D = np.stack([(np.sin((1 - k) * w) * a + np.sin(k * w) * b) / np.sin(w) for k in t], 1); lo = np.zeros(D.shape[:2]); hi = lo + .5
    for _ in range(34): m = (lo + hi) / 2; i = body((O[:, None] + D * m[..., None]).reshape(-1, 3)).reshape(m.shape) < 0; lo = np.where(i, m, lo); hi = np.where(i, hi, m)
    P = O[:, None] + D * lo[..., None]; N = SIDE.nrm(P.reshape(-1, 3)).reshape(P.shape); return P, N
def near(q, ds=(.0025, .009, .018)):
    """More points close to each end of a line: where it meets a butted seam the gap would close slowly instead of at once."""
    q = A(q); a, b = unit(q[1] - q[0]), unit(q[-2] - q[-1]); la, lb = np.linalg.norm(q[1] - q[0]), np.linalg.norm(q[-2] - q[-1]); return np.vstack([q[:1], *[q[:1] + a * d for d in ds if d < la * .8], q[1:-1], *[q[-1:] + b * d for d in ds[::-1] if d < lb * .8], q[-1:]])
def ends(a, b, n):
    """Heights from a down to b, close together at both ends. Both neighbors of a seam must share these points: each would put its own ones on a straight line in its own chart, and a hairline would open."""
    d = A([0, .0025, .009, .018]); return np.r_[a - d, W(a - .027, b + .027, n), b + d[::-1]]
def even(l, ch, r=.0025, gap=.002, **k):
    """A closed outline with a gap that has the same width everywhere on the metal. Where a chart meets the body at a slant, a millimeter in it is up to 2.6 mm of metal."""
    n = normals2(A(l)) * (1 if area2(A(l)) > 0 else -1); h = 5e-4; st = np.linalg.norm(ch.raw(l + n * h) - ch.raw(l), axis=1) / h; st = np.clip(st, 1, 3); st = (np.roll(st, 1) + st + np.roll(st, -1)) / 3
    return [(np.stack([l[i], l[(i + 1) % len(l)]]), edge(gap=(gap + r) / st[i] - r, r=r, **k)) for i in range(len(l))]
def wide(q, ch, n, ends_=(True, True), d=.0045):
    """An open piece of an outline, moved so far that panel()'s gap comes out d wide on the metal, not in the chart. n: direction of the panel in the chart. ends_: which ends lie on a welded seam; panel() measures there on the metal itself, so they stay, and so must the points beside them keep away."""
    q = A(q, float); n = A(n, float); k = np.ones(len(q), bool); P = ch.raw(q); s = np.full(len(q), d)
    for _ in range(12): s = np.clip(s * d / np.maximum(np.linalg.norm(ch.raw(q + n * s[:, None]) - P, axis=1), 1e-5), .0008, d)
    o = q - n * (d - s)[:, None]
    for e, i in zip(ends_, (0, -1)):
        if e: k &= np.linalg.norm(q - q[i], axis=1) > .018; o[i] = q[i]
    k[0] = k[-1] = True; return o[k]
def lining(ch, l, us, vs, warp):
    """The skin of a lid seen from below: coarse, because the frame covers most of it and it only has to keep the daylight out."""
    g = MB(); panel(g, ch.shifted(-.0040), offset2(l[::4], .0040 * (1 if area2(A(l)) > 0 else -1)), us=us, vs=vs, e=BUTT, warp=warp); return g.flip() or g
def nose_seam(n=8):
    """Seam between fender and nose panel, from the hood gap down, in space."""
    z = ends(ZF, ZB, n); return FACE(np.stack([0 * z + XF, z], 1))[0]
def tail_seam(zt): z = ends(zt, ZE, 8); return w_tail(0 * z + XT, z), z
def lid_part():
    """The lid gap in the side chart, from the tail (x = XT) round the corner and forward to the front corner of the lid."""
    l = lid_loop(); P = LIDC.raw(l); k = (P[:, 0] > XT - .02) & (l[:, 1] < LID_FRONT(l[:, 0]) - 1e-5); P = P[k]; l = l[k]; o = np.argsort(np.where(P[:, 1] < YLT, P[:, 0] - 9, P[:, 1] + 3)); P = P[o]
    end = lid_corner(); w = np.where(P[:, 1] > YB(P[:, 2]), P[:, 1], YB(P[:, 2]) - Q - np.maximum(S(YB(P[:, 2]), P[:, 2]) - .17 - P[:, 0], -.12)); q = SIDE.inv(P, np.stack([w, P[:, 2]], 1)); first = w_tail(XT, zl(YLT))[0]; q = q[q[:, 0] > first[0] + .012]; q = q[q[:, 0] < end[1] - .012]
    q = np.vstack([first, q, SIDE.inv(end[None], end[None, 1:])]); return near(resample(q, .032))
def follow(l, q0, dq):
    """Bends the last rows of a lid's grid along its edge, which runs in a curve: rows that the edge cuts at a slant show as steps in the highlight. q0: the edge in the middle, dq: over which length the rows bend."""
    k = (np.sign(q0) * l[:, 1]) > abs(q0) - .20; q = l[k]; q = q[np.argsort(q[:, 0])]; lim = np.abs(q[:, 0]).max(); s_ = np.sign(q0); x = q[np.abs(q[:, 0]) < lim - .02]
    return lambda g: g + np.stack([0 * g[:, 0], (np.interp(np.clip(g[:, 0], x[0, 0], x[-1, 0]), x[:, 0], x[:, 1]) - q0) * sstep((s_ * g[:, 1] - abs(q0) + dq) / dq)], 1)
def tunnel(m):
    """The painted tube that runs from the skin back to the lamp, right side."""
    q = circle2((LX, LZ), LR + .0030, 40); w = w_face(q[:, 0], q[:, 1]); P, _ = SIDE(w); y0 = np.maximum(P[:, 1] - .0050, LY - .008); G = np.stack([np.stack([q[:, 0], lerp(y0, LY - .014, t), q[:, 1]], 1) for t in (0, .5, 1)], 1); g = MB(); grid(g, G, cu=True, mat='paint_body', ang=50); face(g.p[0], ('to', V(LX, LY + .04, LZ))); m.join(g)
def skins():
    """name -> MB for the right side and the middle."""
    out = {}; e = edge(); under = edge(gap=.001, r=.002, fold=.010); arc_ = edge(gap=0, r=.0035, fold=.020, hem=.010); LAY = [.012, .020, .0285, .037, .046, .056, .066]; ho_ = edge(gap=0, r=.003, fold=.012)
    # hood: columns follow the ridge
    m = MB(); xr = np.r_[.040, .090, .125, .145, .160, .175, .190, .205, .225, .250, .290, .340, .390, .440, .485, .525, .560, .595, .625, .650, .672, .690, .705]; us = np.unique(np.r_[-xr, 0, xr])
    lean = lambda g: g + np.stack([np.sign(g[:, 0]) * -.062 * (np.clip(g[:, 1], .4, 2.1) - .9) * np.clip(np.abs(g[:, 0]) / .16, 0, 1) * (1 - sstep((np.abs(g[:, 0]) - .23) / .15)), 0 * g[:, 1]], 1)
    hl = hood_outline(); qe = float(np.interp(0, *(lambda c: (c[:, 0], c[:, 1]))((lambda c: c[np.argsort(c[:, 0])])(hl[hl[:, 1] > 2.0])))); fw_ = follow(hl, qe, .22); panel(m, HOOD, even(hl, HOOD, fold=.014, hem=.012), us=us, vs=np.r_[W(.41, .60, 7), W(.65, 1.80, 20), W(1.85, qe - .010, 11)], e=edge(fold=.014, hem=.012), warp=lambda g: fw_(lean(g))); m.join(lining(HOOD, hl, us[::3], np.r_[.45, W(.65, 1.80, 9), W(1.90, qe - .020, 5)], lambda g: fw_(lean(g)))); out['hood'] = m
    # fender: hood gap, seam with the nose, lower edge, wheel opening, door gap
    Ns = nose_seam(); fw = w_face(Ns[:, 0], Ns[:, 2]); a = arch(YF, ZB, LOW); hw = W(YD, YH - .05, 34); hx_ = W(.70, XF, 14)
    hf = w_face(hx_, 0 * hx_ + ZF); hf = hf[hf[:, 0] > YH - .02]; top = np.vstack([np.stack([hw, np.maximum(zs(hw), ZF)], 1), hf[:-1], fw[:1]]); m = MB(); lw = W(fw[-1, 0], a[0, 0] + .004, 14)
    o = [(wide(top, SIDE, (0, -1)), e), (near(fw), BUTT), (near(np.stack([lw, 0 * lw + ZB], 1)), under), (a, arc_), (np.array([a[-1], [.72, LOW], [YD, LOW]]), under), (np.array([[YD, LOW], [YD, SILL], [YD, .40], [YD, .55], *[[YD, zs(YD) + d] for d in LINE], [YD, zs(YD) - .05], [YD, zs(YD)]]), e)]
    lp = lamp_loop(); pk = ring_loop(LAMPS[1], .0360, 24)
    panel(m, SIDE, o, [(lp, edge(gap=0, r=.0035, fold=.010)), (pk, ho_)] + gills(), us=np.r_[W(YD + .03, 1.98, 38), W(2.01, fw[:, 0].min() - .015, 17)], vs=zlevels(True), layers=layers_for(o, 3, LAY), e=e); tunnel(m); out['fender'] = m
    # door
    d = door_loop(); m = MB(); panel(m, SIDE, d, [(door_window(), edge(gap=0, r=.002, fold=.014))], us=np.r_[YE + .012, W(YE + .035, YD - .035, 24), YD - .012], vs=zlevels(), e=edge(fold=.010, hem=.010)); out['door'] = m
    # body side with the frame of the door, the rear fender and the pillar behind it
    r = rail(); dp = door_part(d); a = arch(YR, LOW, ZE); lid = lid_part(); ts, tz = tail_seam(float(lid[0, 1])); cs = c_seam(); lo = W(ts[-1, 0], a[-1, 0], 20); hb = float(HOOD_BACK(.7))
    ft = np.array([r[0], [.315, .8370], [.331, .8280], [hb, .8200], [hb, .795], [hb, float(zs(hb))]])
    o = [(dp, e), (np.array([[YD, SILL + .04], [YD, LOW]]), under), (np.stack([W(YD, a[0, 0], 22), np.full(22, LOW)], 1), under), (a, arc_), (near(np.stack([lo[::-1], 0 * lo + ZE], 1)), under), (near(ts[::-1]), BUTT), (lid, e), (cs, BUTT), (r[::-1], under), (ft, under), (np.array([ft[-1], [(hb + YD) / 2, float(zs((hb + YD) / 2))], dp[0]]), under)]
    holes = [(quarter_window(), edge(gap=0, r=.002, fold=.014)), (tail_loop(), edge(gap=0, r=.002, fold=.024))]; flap = (flap_loop(), edge(gap=.0015, r=.0015, fold=.016)); us = np.r_[W(ts[:, 0].min() + .02, -1.92, 22), W(-1.89, -1.70, 9), W(-1.665, -.74, 26), W(-.70, .30, 28), .325]
    kw = dict(us=us, vs=zlevels(True), layers=layers_for(o, 3, LAY) + layers_for(o, 7, [.007, .014, .022, .031], (2, 0)), e=e, warp=lambda g: g + np.stack([(YB(g[:, 1]) - YB(.60)) * sstep((-1.62 - g[:, 0]) / .28), 0 * g[:, 0]], 1)); P, N = pillar()
    for k, h in (('side_r', holes + [flap]), ('side_l', holes)): m = MB(); panel(m, SIDE, o, h, **kw); grid(m, P[:, ::-1], mat='paint_body', N=N[:, ::-1], uv=puv(P, 3.0)); out[k] = m             # the left side has no filler flap
    m = MB(); panel(m, SIDE, flap_loop(), e=edge(gap=.0015, r=.0015, fold=.006, hem=.006), back=.002); out['flap'] = m
    # roof
    m = MB(); inv = lambda P: ROOFC.inv(P, np.stack([P[:, 0], np.clip(P[:, 1], -1.05, .06)], 1)); C, _ = SIDE(r[r[:, 0] < PE + .001]); C = np.vstack([P[-1, :1], C[1:]]); fr = P[-1]; fl = V(-1, 1, 1)
    xg = W(fr[-1, 0], -fr[-1, 0], 26); zg = fr[-1, 2] + .0200 * (1 - (xg / fr[-1, 0]) ** 2); yg = ws_pt(xg, zg); x0 = C[-1, 0]; seam = lambda x: Y_RAIL + .014 * (1 - (x / x0) ** 2)
    x = W(x0, -x0, 22)[1:-1]; dd = np.sign(x0) * A([.0035, .010, .025]); x = np.r_[x0 - dd, x, dd[::-1] - x0]; back = np.stack([x, seam(x)], 1); c = inv(C); half = [(inv(yg), under), (inv(fr[::-1] * fl), BUTT), (c * [-1, 1], under), (np.vstack([c[-1:] * [-1, 1], back[::-1], c[-1:]]), BUTT), (c[::-1], under), (inv(fr), BUTT)]
    panel(m, ROOFC, half, us=np.r_[-.56, -.53, -.50, -.47, W(-.43, .43, 15), .47, .50, .53, .56], vs=np.r_[W(-.89, -.17, 16), -.14, -.11, -.08, -.05], e=e); out['roof'] = m
    # frame of the rear window with the strip in front of the lid
    m = MB(); Cs, _ = SIDE(cs); s = back_ab(Cs); fl = lid_loop(); fl = fl[np.abs(fl[:, 1] - LID_FRONT(fl[:, 0])) < 1e-6]; fl = fl[np.argsort(-fl[:, 0])]; front, _ = LIDC(near(fl)); fb = back_ab(front); fb[0], fb[-1] = s[0], s[0] * [-1, 1]; Bk, _ = ROOFC(back); bt = back_ab(Bk)
    o = [(fb[::-1], e), (s, BUTT), (np.vstack([s[-1:], bt, s[-1:] * [-1, 1]]), BUTT), ((s * [-1, 1])[::-1], BUTT)]; t0, t1 = s[0, 1], s[-1, 1]
    panel(m, BACK, o, [(back_window(), edge(gap=0, r=.002, fold=.012))], us=np.r_[-A([.99, .96, .925, .89, .855, .82]), W(-.78, .78, 21), .82, .855, .89, .925, .96, .99], vs=np.r_[t0 + .010, t0 + .024, t0 + .038, W(t0 + .06, t1 - .05, 13), t1 - .03, t1 - .012], e=e, cell=.04, layers=layers_for(o, 1, [.007, .014, .022, .031], (3, 0)) + layers_for(o, 3, [.007, .014, .022, .031], (0, 3)), warp=lambda g: g * np.stack([np.interp(g[:, 1], s[:, 1], s[:, 0]), 1 + 0 * g[:, 0]], 1)); out['back'] = m
    # trunk lid
    m = MB(); us = np.r_[-.68, -.66, -.635, -.60, W(-.55, .55, 21), .60, .635, .66, .68]; ll = lid_loop(); c = ll[ll[:, 1] < -1.9]; c = c[np.argsort(c[:, 0])]; qe = float(np.interp(0, c[:, 0], c[:, 1])); panel(m, LIDC, even(ll, LIDC, fold=.014, hem=.012), us=us, vs=np.r_[W(-1.52, -1.66, 6), W(-1.69, -1.84, 8), W(-1.865, qe + .009, 13)], e=edge(fold=.014, hem=.012), warp=follow(ll, qe, .16)); m.join(lining(LIDC, ll, us[::3], np.r_[W(-1.54, -1.84, 5), W(-1.88, qe + .015, 6)], follow(ll, qe, .16))); out['trunk'] = m
    # nose between the fenders, with the beak and the mouth
    m = MB(); zz = Ns[:, 2]; xx = W(-XF, XF, 24); panel(m, FACE, [(near(np.stack([xx, 0 * xx + ZB], 1)), under), (near(np.stack([0 * zz + XF, zz[::-1]], 1)), BUTT), (wide(np.stack([xx[::-1], 0 * xx + ZF], 1), FACE, (0, -1)), e), (near(np.stack([0 * zz - XF, zz], 1)), BUTT)], [(mouth(), edge(gap=0, r=.004, fold=.024))], us=np.r_[W(-.40, -.16, 7), W(-.13, .13, 9), W(.16, .40, 7)], vs=[.29, .32, .35, .53, .55, .575, .60, .625, .65, .675, .695, .71], e=e, cell=.035); out['nose'] = m
    # tail between the corners
    m = MB(); x = W(-XT, XT, 14); zt = float(lid[0, 1]); xz = lambda x, z: np.stack([x, 0 * x + z], 1); panel(m, TAIL, [(near(xz(x, ZE)), under), (near(np.stack([0 * tz + XT, tz[::-1]], 1)), BUTT), (near(np.stack([x[::-1], lid_tail(x[::-1])], 1)), e), (near(np.stack([0 * tz - XT, tz], 1)), BUTT)], us=W(-.27, .27, 9), vs=np.r_[W(.33, .74, 9), .765, .785, .80], e=e); out['tail'] = m
    return out
def lid_tail(x):
    """Height of the lid's edge on the tail at x."""
    l = lid_loop(); P = LIDC.raw(l); k = P[:, 1] < YLT - .004; P = P[k]; o = np.argsort(P[:, 0]); return np.interp(x, P[o, 0], P[o, 2])
def gills():
    """Three slots behind the front wheel, slanted like feathers, each lower than the one before it."""
    R = []
    for i in range(3): y = 1.080 - .072 * i; lo, hi = .455 + .022 * i, .655 - .006 * i; k = -.30; R.append((rpoly([(y - .014, lo, .010), (y + .014, lo, .010), (y + .014 + k * (hi - lo), hi, .010), (y - .014 + k * (hi - lo), hi, .010)], .025, arc=3), edge(gap=0, r=.003, fold=.014)))
    return R
