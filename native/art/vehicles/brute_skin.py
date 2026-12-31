"""Outside sheet metal of the Brute, cut out of the surface in brute_shape. Works like hauler_skin.py; the tail is made like the nose, with the trunk lid in place of the hood."""
from common_skin import puv, orient_flip, layers_for
from hauler_skin import across, ribbed, W, e, under, LIPE
from hauler_kin import *
from car import *
from kit import *
LV = lambda hi=None, lo=.40: zlevels(lo, hi, (LOW + .018, LOW + .045), .925, RIBS)
C0, ZL, ZE = COWL, .505, .505                                   # lower edge of the nose frame and of the fender in front of the bumper
PC = .810                                                       # the seam between fender and cowl in the hood chart
YC = float(glass_foot(A([PC]))[0])                              # there the plane of the windshield meets it
PF = W(PC, .7365, 9)                                            # foot of the pillar in the hood chart, from the seam to the rubber
NF = W(YC, A0[0], 7), W(float(zj(YC)), A0[1], 7)                # its outer edge, in the side chart
NS, NT = W(YD, YC, 6), W(YC, C0, 3)                             # the seam: beside the pillar, beside the cowl
PE = .240
LAP = {**BUTT, 'gap': -.0010}                                   # welded seam with a hair of overlap
ZA, YW = .335, -2.098                                           # lower edge behind the rear wheel, and where the apron takes over
SLOTS = [rpoly([(sg * .100, 1.640, .012), (sg * .240, 1.640, .012), (sg * .226, 1.960, .012), (sg * .100, 1.960, .012)], .03, arc=3) for sg in (1, -1)]          # two air slots in the raised middle of the hood
def bow(g): k = np.interp(g[:, 1], [1.0, 2.0], [BROW + .025, BROW - .025]) / BROW; a = np.abs(g[:, 0]); return np.stack([np.sign(g[:, 0]) * np.where(a < BROW, a * k, lerp(BROW * k, HX, (a - BROW) / (HX - BROW))), g[:, 1]], 1)
def foot(P, N, n=7):
    """Lets the pillar run on in the plane of the windshield, over the shoulder and down to the seam of the fender. Rows from below."""
    a = P[1]; T = HOOD.raw(np.stack([PF, glass_foot(PF)], 1)); R = np.stack([lerp(T, a, k) for k in W(0, 1, n)[:-1]]).reshape(-1, 3); e = 1e-4; D = np.eye(3) * e
    for _ in range(12): g = np.stack([body(R + d) - body(R - d) for d in D], 1) / (2 * e); R = R - g * (body(R) / np.maximum((g ** 2).sum(1), .2))[:, None]
    R = R.reshape(n - 1, -1, 3); q = np.stack(NF, 1)[:-1]; R[:, 0] = SIDE.raw(q); M = SIDE.nrm(R.reshape(-1, 3)).reshape(R.shape); return np.concatenate([R[:1] + V(-.003, .004, -.014), R, P[1:]]), np.concatenate([M[:1], M, N[1:]])
def tile(m):
    """Painted cowl beside the windshield, in front of the pillar. Every edge has the same points as its neighbor."""
    q = HOOD.inv(SIDE.raw(np.stack([NT, zj(NT)], 1)), np.stack([0 * NT + PC, NT], 1)); p = np.r_[HX, .712, PF[::-1][:-1]]; ft = np.stack([p, glass_foot(p)], 1); q[0] = [PC, YC]
    panel(m, HOOD, [(q, BUTT), (across(q[-1], [HX, C0]), BUTT), (np.array([[HX, C0], [HX, .88], ft[0]]), under), (np.vstack([ft, q[:1]]), BUTT)], us=W(.714, .798, 6), vs=W(.84, .93, 4), e=e)
    for y0, y1, z0, z1 in ((.920, .990, .772, .832), (.800, .842, .884, .922)):          # sheet behind the two places where three seams meet, so no light comes through
        g = np.stack(np.meshgrid(W(y0, y1, 5), W(z0, z1, 5), indexing='ij'), 2); P, N = SIDE(g.reshape(-1, 2), -.0008); P, N = P.reshape(5, 5, 3), N.reshape(5, 5, 3); grid(m, P, mat='paint_body', N=N, flip=orient_flip(P, N), uv=g)
def hood():
    m = MB(); b = BROW; us = np.r_[-.692, -.680, -.664, -.645, W(-.62, -.40, 6), -b - .040, -b - .027, -b - .013, -b, W(-b + .028, b - .028, 9), b, b + .013, b + .027, b + .040, W(.40, .62, 6), .645, .664, .680, .692]
    panel(m, HOOD, hood_outline(), [(h, edge(gap=0, r=.004, fold=.012)) for h in SLOTS], us=us, vs=np.r_[W(.92, 1.86, 16), 1.91, 1.95, 1.99, 2.03, 2.07, 2.10, 2.125, 2.145, 2.165, 2.185, 2.205, 2.225, 2.245, 2.27, 2.29], e=edge(gap=.0023, r=.0035, fold=.016, hem=.014), back=.0012, warp=bow); return m
def to_tip(ch, J, jq, a, b):
    """The seam's last centimeter, on to the corner of the lid: a in the lid's chart, b in the side's. It has to belong to the seam: as the beginning of the open edge it would be folded on both sheets and leave a notch."""
    q0 = ch.inv(J[-1:], np.array([[a[0] + .010, a[1]]])); t = A([.25, .5, .75])[:, None]; X = ch.raw(q0 + (a - q0) * t); return np.vstack([J, X, ch.raw(a[None])]), np.vstack([jq, SIDE.inv(X, jq[-1] + (b - jq[-1]) * t), b])
def meet(q, o):
    """The last point of q and the first of the open edge o are one and the same."""
    if np.linalg.norm(q[-1] - o[0]) < 2e-4: q[-1] = o[0]
    return q
def strip(m, J, end, ch, us, vs, ei):
    """Top of a side: between the seam J in its rounding and an inner line, closed by `end` lines. All in the lid chart ch."""
    q = ch.inv(J, np.stack([0 * J[:, 0] + .795, J[:, 1]], 1)); assert np.abs(ch.raw(q) - J).max() < 1e-4; o = end(q); panel(m, ch, [(meet(q, o[0][0]), BUTT)] + o, us=us, vs=vs, e=ei)
def corner(m, E, ch, sg, c0, us, vs):
    """Strip between lid and side with the tab under the corner of the lid. sg: 1 front, -1 rear."""
    y1 = float(E.drop(E.hx, E.tip)[0]); X = E.side(E.tip); J, jq = to_tip(ch, *E.seam(), A([E.hx, sg * y1]), A([float(E.wf(X[0], X[2])[0, 0]), X[2]])); q = lambda g: np.asarray(g) * [1, sg]
    def end(k): return [(q(np.stack([0 * E.edge(c0, y1) + E.hx, E.edge(c0, y1)[::-1]], 1)), e), (across(q([E.hx, c0]), k[0]), BUTT)]
    strip(m, J, end, ch, us, vs, e); return J, jq
def face_line(E, xe, zl, n=12):
    """Edge of the side sheet on the end face: from the lid's corner out to x = xe and down to zl, in the side chart."""
    hs = [E.side(z) for z in (E.tip, E.tip - .006, E.tip - .012, E.zf)]; w = lambda x, z: float(E.wf(x, z)[0, 0]); zz = W(E.zf, zl, n)[1:]
    return np.vstack([[[w(p[0], p[2]), p[2]] for p in hs], [[w(x, E.zf), E.zf] for x in W(hs[-1][0], xe, 4)[1:]], [[w(xe, z), z] for z in zz]])
def fender():
    m = MB(); a = arch(YF, .300, LOW + .006, 36); E = FRONTLID; J, jq = corner(m, E, HOOD, 1, C0, W(.716, .796, 6), np.r_[W(C0 + .02, 2.03, 26), 2.07, 2.10, 2.13, 2.16, 2.19, 2.22, 2.25]); n_ = face_line(E, NX, ZL); yl = 2.105
    back = np.r_[NS, NT[1:-1]]; top = np.stack([back, zj(back)], 1)
    o = [(np.vstack([top, jq[:1]]), BUTT), (jq, BUTT), (n_, e), (np.stack([W(n_[-1, 0], yl, 9), 0 * W(0, 1, 9) + ZE], 1), under), (np.array([[yl, ZE], [yl, .42], [yl, .300]]), under), (np.array([[yl, .300], [a[0, 0], .300]]), under), (a, LIPE), (np.array([a[-1], [.98, LOW + .006], [YD, LOW + .006]]), under), (ribbed([[YD, z] for z in (LOW + .006, SILL, .42, .53, .70, .77, float(zj(YD)))], False), e)]
    i0, i1 = lines_of(o, 6); panel(m, SIDE, o, [(ind_loop(), edge(gap=0, r=.002, fold=.014))], us=np.r_[W(YD + .03, 2.09, 32), W(2.12, 2.42, 13)], vs=LV(), layers=[(i0, i1, LIP)], e=e); return m
def side(flap=False):
    """From the door to the tail in one pressing: sill, door frame, quarter window, hip, rear corner. The A pillar comes along."""
    m = MB(); E = REARLID; ld = float(-LID_FRONT(TX)); J, jq = corner(m, E, LIDC, -1, ld, W(.704, .766, 5), np.sort(-np.r_[W(ld + .03, 2.04, 9), 2.08, 2.105, 2.135, 2.165, 2.195, 2.225, 2.255])); n_ = face_line(E, XG, .470)
    d = door_loop(); r = rail(); dp = ribbed(door_part(d, float(zj(YD))), False); cs = c_seam(); a = arch(YR, LOW + .006, ZA, 36); dp[0] = [YD, float(zj(YD))]; up = np.stack(NF, 1)[::-1][1:]; yb = NS[::-1]
    o = [(dp, e), (np.array([[YD, SILL], [YD, LOW + .006]]), under), (np.stack([W(YD, a[0, 0], 16), 0 * W(0, 1, 16) + LOW + .006], 1), under), (a, LIPE), (np.array([a[-1], [-1.95, ZA], [YW, ZA]]), under), (np.array([[YW, ZA], [YW, .40], [YW, .470]]), under), (np.stack([W(YW, n_[-1, 0], 10), 0 * W(0, 1, 10) + .470], 1), under), (n_[3:][::-1], BUTT), (n_[:4][::-1], e), (jq[::-1], BUTT), (cs, BUTT), (r[::-1], under), (np.vstack([r[:1], up]), BUTT), (np.stack([yb, zj(yb)], 1), BUTT)]
    holes = [(quarter_window(), edge(gap=0, r=.002, fold=.014))] + ([(flap_loop(), edge(gap=.0015, r=.0015, fold=.018))] if flap else []); i0, i1 = lines_of(o, 3)
    panel(m, SIDE, o, holes, us=np.r_[W(n_[:, 0].min() + .02, -2.12, 14), W(-2.09, .92, 76)], vs=LV(1.240), layers=[(i0, i1, LIP)] + layers_for(o, 9, [.007, .014, .022, .031]), e=e)
    P, N = foot(*pillar(PE, .955, 1.2325, 1.185)); grid(m, P[:, ::-1], mat='paint_body', N=N[:, ::-1], uv=puv(P, 3.0)); tile(m); return m, P, r, cs
def door(): m = MB(); d = ribbed(door_loop()); panel(m, SIDE, d, [(door_window(), edge(gap=0, r=.002, fold=.014))], us=W(YE + .03, YD - .03, 32), vs=LV(1.240), e=edge(gap=.0023, r=.0028, fold=.012, hem=.011)); return m
def roof(P, r, cs):
    m = MB(); inv = lambda P: ROOFC.inv(P, np.stack([P[:, 0], np.clip(P[:, 1], -.99, .44)], 1)); C, _ = SIDE(r[r[:, 0] < PE + .001]); C = np.vstack([P[-1, :1], C[1:]]); fr = P[-1]; fl = V(-1, 1, 1)
    xg = W(fr[-1, 0], -fr[-1, 0], 26); zg = fr[-1, 2] + .0145 * (1 - (xg / fr[-1, 0]) ** 2); yg = ws_pt(xg, zg); x0 = C[-1, 0]; seam = lambda x: Y_RAIL + .014 * (1 - (x / x0) ** 2)
    x = W(x0, -x0, 22)[1:-1]; back = np.stack([x, seam(x)], 1); c = inv(C); half = [(inv(yg), under), (inv(fr[::-1] * fl), BUTT), (c * [-1, 1], under), (np.vstack([c[-1:] * [-1, 1], back[::-1], c[-1:]]), BUTT), (c[::-1], under), (inv(fr), BUTT)]
    panel(m, ROOFC, half, us=np.r_[-.64, -.61, -.58, -.55, W(-.51, .51, 17), .55, .58, .61, .64], vs=np.r_[W(-.77, .28, 18), .31, .34, .37, .40, .43], e=e); return m, back, C
def frame(cs, back):
    """Rear window with its frame, and the strip in front of the trunk lid from side to side."""
    m = MB(); Cs, _ = SIDE(cs); s = back_ab(Cs); k = LIDC.inv(Cs[:1], np.array([[.76, cs[0, 0]]]))[0]; pi = np.r_[TX, TX - .002, W(TX - .02, .02 - TX, 32), .002 - TX, -TX]; po = W(k[0], TX, 9); line = lambda p: back_ab(LIDC(np.stack([p, np.where(np.abs(p) > TX, LID_FRONT(TX), LID_FRONT(p))], 1))[0])
    a, b, c = line(po), line(pi), line(-po[::-1]); a[0], c[-1] = s[0], s[0] * [-1, 1]; Bk, _ = ROOFC(back); bt = back_ab(Bk); o = [(c[::-1], LAP), (b[::-1], e), (a[::-1], LAP), (s, BUTT), (np.vstack([s[-1:], bt, s[-1:] * [-1, 1]]), BUTT), ((s * [-1, 1])[::-1], BUTT)]
    panel(m, BACK, o, [(back_window(), edge(gap=0, r=.002, fold=.012))], us=np.r_[-A([.99, .96, .925, .89, .855, .82]), W(-.78, .78, 25), .82, .855, .89, .925, .96, .99], vs=np.r_[-.050, -.036, -.022, -.010, 0, .012, .024, .036, .050, W(.09, .57, 9), .60, .62, .64, .66], e=e, cell=.04, layers=layers_for(o, 3, [.007, .014, .022, .031]) + layers_for(o, 5, [.007, .014, .022, .031]), warp=lambda g: g * np.stack([np.interp(g[:, 1], s[:, 1], s[:, 0]), 1 + 0 * g[:, 0]], 1)); return m
def trunk():
    m = MB(); us = np.r_[-.682, -.670, -.654, -.635, W(-.60, .60, 23), .635, .654, .670, .682]; panel(m, LIDC, lid_loop(), us=us, vs=-np.r_[2.31, 2.29, 2.27, 2.25, 2.23, 2.21, 2.19, 2.17, 2.15, 2.13, 2.105, 2.07, 2.03, W(1.98, 1.63, 8)], e=edge(gap=.0023, r=.0035, fold=.016, hem=.014), back=.0012); return m
def corner_w(a, b, n, z):
    """n places from a to b, closer together where the skin turns the corner: wide steps there give the reflection teeth."""
    w = np.linspace(a, b, 900); P, N = SIDE(np.stack([w, 0 * w + z], 1)); N = np.asarray(N); s = np.linalg.norm(np.diff(P, axis=0), axis=1) / .9 + np.linalg.norm(np.diff(N, axis=0), axis=1) / 1.1; s = np.r_[0, np.cumsum(s)]; r = np.interp(np.linspace(0, s[-1], n), s, w); r[0], r[-1] = a, b; return r
def nose():
    """Frame round the dark opening, and the apron under the bumper, which goes round to the fenders."""
    m = MB(); X, z0, z1 = MASK; x = W(NX, -NX, 30); n = 9; L = np.vstack([np.stack([0 * W(0, 1, n) + NX, W(ZL, ZF, n)], 1)[:-1], np.stack([x, 0 * x + ZF], 1), np.stack([0 * W(0, 1, n) - NX, W(ZF, ZL, n)], 1)[1:], np.stack([-x[1:-1], 0 * x[1:-1] + ZL], 1)])
    panel(m, FACE, L, [(rpoly([(X, z0, .012), (X, z1, .012), (-X, z1, .012), (-X, z0, .012)], .04), edge(gap=0, r=.004, fold=.060))], us=np.r_[-.743, W(-.71, .71, 25), .743], vs=[ZL + .006, ZL + .013, z0 - .004, z1 + .006, z1 + .014, z1 + .022], e=e)
    h = MB(); w1 = YA + Q + float(S(YA, .53)) - .17; w = corner_w(2.108, w1, 38, .39); zz = A([.470, .440, .415, .395, .375, .350, .325, .302]); G = np.stack([np.stack([w, 0 * w + z], 1) for z in zz], 1); P, N = SIDE(G.reshape(-1, 2)); P, N = P.reshape(len(w), len(zz), 3), N.reshape(len(w), len(zz), 3); P[-1, :, 0] = 0
    lip = np.stack([P[:, -1], P[:, -1] - N[:, -1] * .012 - V(0, 0, .004)], 1); grid(h, P, mat='paint_body', N=N, flip=orient_flip(P, N), uv=G * 1.0); sheet(h, np.swapaxes(lip, 0, 1), ('from', V(0, 2.0, .6)), 0, 'paint_body', 60); m.join(h); m.join(h.mirrored()); return m
def apron():
    """Under the rear bumper, from side to side."""
    h = MB(); w1 = float(YB(.45)) - Q - float(S(YB(.45), .45)) + .17; w = corner_w(YW - .003, w1, 38, .42); zz = A([.480, .455, .435, .415, .395, .370, .350, ZA + .002]); P, N = SIDE(np.stack([np.stack([w, 0 * w + z], 1) for z in zz], 1).reshape(-1, 2)); P, N = P.reshape(len(w), len(zz), 3), N.reshape(len(w), len(zz), 3); P[-1, :, 0] = 0
    lip = np.stack([P[:, -1], P[:, -1] - N[:, -1] * .012 - V(0, 0, .004)], 1); grid(h, P, mat='paint_body', N=N, flip=orient_flip(P, N), uv=np.stack([np.stack([w, 0 * w + z], 1) for z in zz], 1)); sheet(h, np.swapaxes(lip, 0, 1), ('from', V(0, -2.0, .6)), 0, 'paint_body', 60); return h.join(h.mirrored())
def tail():
    """Tail panel between the rear corners, with the holes for the lamps, down to behind the bumper."""
    m = MB(); x = np.r_[-XG + .002, W(-XG, XG, 26)[1:-1], XG - .002]; zz = W(ZTAIL, .470, 12); o = [(np.array([(-XG, .470), *[(q, .470) for q in x], (XG, .470)]), under), (np.stack([0 * zz + XG, zz[::-1]], 1), BUTT), (np.array([(XG, ZTAIL), *[(q, ZTAIL) for q in x[::-1]], (-XG, ZTAIL)]), e), (np.stack([0 * zz - XG, zz], 1), BUTT)]; l = ccw(tail_loop())
    panel(m, TAIL, o, [(l, edge(gap=0, r=.003, fold=.030)), (l[::-1] * [-1, 1], edge(gap=0, r=.003, fold=.030))], us=np.r_[W(-.71, .71, 22)], vs=np.r_[W(.49, .62, 5), .66, .70, .75, .80, .825, .836], e=e); return m.join(apron())
def skins():
    o = {}; o['hood'] = hood(); o['fender'] = fender(); o['side_r'], P, r, cs = side(True); o['side_l'] = side()[0]; o['door'] = door(); o['roof'], back, _ = roof(P, r, cs); o['back'] = frame(cs, back); o['trunk'] = trunk(); o['nose'] = nose(); o['tail'] = tail()
    m = MB(); panel(m, SIDE, flap_loop(), e=edge(gap=.0015, r=.0015, fold=.006, hem=.006), back=.002); o['flap'] = m; return o
