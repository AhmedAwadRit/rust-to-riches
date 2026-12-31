"""Outside sheet metal of the Hauler, cut out of the two surfaces in hauler_shape."""
from common_skin import puv, orient_flip
from hauler_kin import *
from car import *
from kit import *
W = lambda lo, hi, n: np.linspace(lo, hi, n)
e = edge(gap=.0023, r=.0028, fold=.014); under = edge(gap=.001, r=.002, fold=.010); LIPE = edge(gap=0, r=.004, fold=.024, hem=.012)
LV = lambda hi=None, low=(.433, .450): zlevels(.500, hi, low, 1.197, RIBS)
def to_tip(ch, J, jq, a, b):
    """The seam's last centimeter, on to the corner of the lid: a in the lid's chart, b in the side's. It has to belong to the seam: as the beginning of the open edge it would be folded on both sheets and leave a notch."""
    q0 = ch.inv(J[-1:], np.array([[a[0] + .010, a[1]]])); t = A([.25, .5, .75])[:, None]; X = ch.raw(q0 + (a - q0) * t); return np.vstack([J, X, ch.raw(a[None])]), np.vstack([jq, SIDE.inv(X, jq[-1] + (b - jq[-1]) * t), b])
def meet(q, o):
    """The last point of q and the first of the open edge o are one and the same."""
    if np.linalg.norm(q[-1] - o[0]) < 2e-4: q[-1] = o[0]
    return q
def strip(m, J, end, ch, us, vs, ei):
    """Top of a side: between the seam J in its rounding and an inner line, closed by `end` lines. All in the lid chart ch."""
    g = np.stack([np.minimum(np.abs(J[:, 0]), .95), J[:, 1]], 1); q = ch.inv(J, g); o = end(q); panel(m, ch, [(meet(q, o[0][0]), BUTT)] + o, us=us, vs=vs, e=ei)
def across(a, b, n=9): return np.stack([W(a[0], b[0], n), W(a[1], b[1], n)], 1)          # over the rounding of a shoulder one needs points in between
RL = sorted(c + d for c in RIBS for d in (-.0158, -.0085, .0085, .0158))
def ribbed(o, closed=True):
    """Points on a gap where the ribs cross it: without them the ribs flatten out before the edge."""
    o = A(o); n = len(o); out = []
    for i in range(n):
        a, b, c = o[i - 1], o[i], o[(i + 1) % n]; inner = closed or 0 < i < n - 1
        if not (inner and max(abs(a[0] - b[0]), abs(c[0] - b[0])) < 1e-5 and min(abs(b[1] - z) for z in RL) < .007): out.append(b)
        if closed or i < n - 1: lo, hi = sorted((b[1], c[1])); z = [z for z in RL if lo < z < hi]; out += [b + (c - b) * (q - b[1]) / (c[1] - b[1]) for q in (z if c[1] > b[1] else z[::-1])]
    return A(out)
def pillar_foot(P, N, xk):
    """Lets the foot of a pillar stand on the seam of the fender (columns outside xk) and dive into the cowl (the others)."""
    y = P[0, :, 1]; k = (P[0, :, 0] > xk)[:, None]; P = P.copy(); P[0] = np.where(k, SIDE.raw(np.stack([y, zj(y)], 1)), P[0])
    return np.concatenate([P[:1] + np.where(k, V(-.006, 0, -.02), V(0, .005, -.012)), P]), np.concatenate([N[:1], N])
def cowl_tile(m, xc, c, guess, us, vs):
    """Painted cowl beside the windshield, in front of the pillar: from the line xc of the hood chart out to the seam of the fender, from the glass to y = c."""
    iv = lambda y: HOOD.inv(SIDE.raw(np.stack([y, zj(y)], 1)), np.stack([0 * y + guess, y], 1)); pe = float(iv(A([c]))[0, 0]); q = iv(W(float(glass_foot(A([pe]), .0008)[0]), c, 5)); p = W(xc, pe, 9)[:-1]; ft = np.stack([p, glass_foot(p, .0008)], 1)
    panel(m, HOOD, [(q, edge(gap=-.0008, r=.0015, fold=.010)), (across(q[-1], [xc, c]), under), (np.array([[xc, c], ft[0]]), under), (np.vstack([ft, q[:1]]), BUTT)], us=us, vs=vs, e=e)
def hood():
    m = MB(); b = BROW; us = np.r_[-.838, -.826, -.812, -.795, W(-.775, -.50, 7), -b - .044, -b - .030, -b - .016, -b - .002, W(-b + .03, b - .03, 10), b + .002, b + .016, b + .030, b + .044, W(.50, .775, 7), .795, .812, .826, .838]
    panel(m, HOOD, hood_outline(), us=us, vs=np.r_[W(1.18, 2.28, 18), 2.32, 2.35, 2.375, 2.395, 2.41, 2.422, 2.434, 2.445, 2.46, 2.475, 2.50, 2.525], e=edge(gap=.0023, r=.0035, fold=.016, hem=.014), back=.0012); return m
def fender():
    m = MB(); J, jq = fender_top(); a = arch(YF, .52, LOW + .006); zl = .700; wl = float(w_face(HX, zl)[0, 0]); zz = W(ZF, zl, 12)[1:-1]; hs = [hood_side(z) for z in (TIP, 1.082, 1.074, ZF)]; nose_ = np.vstack([[[float(w_face(p[0], p[2])[0, 0]), p[2]] for p in hs], [[float(w_face(x, ZF)[0, 0]), ZF] for x in W(hs[-1][0], HX, 4)[1:]], [[float(w_face(HX, z)[0, 0]), z] for z in zz], [[wl, zl]]])      # a tab goes on under the corner of the hood
    y1 = float(drop(HOOD, HX, TIP, 2.33, 2.595)[0]); J, jq = to_tip(HOOD, J, jq, A([HX, y1]), nose_[0])
    yl = 2.262; back = np.linspace(YD, 1.128, 5)[:-1]; top = np.stack([back, zj(back)], 1)
    o = [(top, under), (jq, BUTT), (nose_, e), (np.stack([W(wl, yl, 12), 0 * W(0, 1, 12) + zl], 1), under), (np.array([[yl, zl], [yl, .60], [yl, .52]]), under), (np.array([[yl, .52], [a[0, 0], .52]]), under), (a, LIPE), (np.array([a[-1], [1.18, LOW + .006], [YD, LOW + .006]]), under), (ribbed([[YD, z] for z in (LOW + .006, SILL, .60, .75, .85, .97, 1.04, float(zj(YD)))], False), e)]
    i0, i1 = lines_of(o, 6); panel(m, SIDE, o, [(ind_loop(), edge(gap=0, r=.002, fold=.014))], us=np.r_[W(YD + .03, 2.30, 34), W(2.335, 2.56, 12)], vs=LV(), layers=[(i0, i1, LIP)], e=e)
    def end(q): y1 = float(drop(HOOD, HX, TIP, 2.33, 2.595)[0]); return [(np.stack([0 * hood_edge(1.128, y1) + HX, hood_edge(1.128, y1)[::-1]], 1), e), (across([HX, 1.128], q[0]), under)]
    y1 = float(drop(HOOD, HX, TIP, 2.33, 2.595)[0])
    strip(m, J, end, HOOD, [.865, .885, .905, .925], np.r_[W(1.15, 2.28, 24), 2.33, 2.37, 2.41, 2.45, 2.48, 2.51], e); return m
PE = .690
def side():
    """Cab: sill, door frame, rear corner. The A pillar comes along."""
    m = MB(); d = door_loop(); r = rail(); dp = ribbed(door_part(d, float(zj(YD))), False); zb = np.r_[W(LOW + .006, 1.16, 14), W(1.19, 1.655, 12)]; gb = w_back(XB(zb), zb); ww = W(r[-1, 0], gb[-1, 0], 8); seam = np.stack([ww, np.interp(ww, [ww[-1], ww[0]], [gb[-1, 1], r[-1, 1]])], 1)
    c, w0 = 1.128, 1.047; low = np.stack([W(YD, gb[0, 0], 26), 0 * W(0, 1, 26) + LOW + .006], 1); dp[0] = [YD, float(zj(YD))]; zv = W(1.131, float(zj(w0)), 3); up = np.stack([0 * zv + w0, zv], 1)
    o = [(dp, e), (np.array([[YD, SILL], [YD, LOW + .006]]), under), (low, under), (gb, BUTT), (seam[::-1], BUTT), (r[::-1], under), (np.vstack([r[:1], up]), BUTT), (np.array([up[-1], dp[0]]), under)]
    panel(m, SIDE, o, us=np.r_[W(-.70, -.22, 26), W(-.18, .99, 29)], vs=LV(1.650), e=e); P, N = pillar_foot(*pillar(PE, 1.180, 1.676, 1.62), .935); grid(m, P[:, ::-1], mat='paint_body', N=N[:, ::-1], uv=puv(P, 3.0))
    # cowl beside the windshield, seen from above: the pillar stands on it
    cowl_tile(m, .864, c, .905, [.874, .884, .894], W(1.095, 1.118, 3)); return m, P, r, seam, gb
def door(): m = MB(); d = ribbed(door_loop()); panel(m, SIDE, d, [(door_window(), edge(gap=0, r=.002, fold=.014))], us=W(YE + .03, YD - .03, 27), vs=LV(1.650), e=edge(gap=.0023, r=.0028, fold=.012, hem=.011)); return m
def roof(P, r, seam):
    m = MB(); inv = lambda X: ROOFC.inv(X, np.stack([X[:, 0], np.clip(X[:, 1], -.42, .82)], 1)); C, _ = SIDE(r[r[:, 0] < PE + .001]); C = np.vstack([P[-1, :1], C[1:]]); hs, _ = SIDE(seam); x = W(hs[-1, 0], -hs[-1, 0], 22); bk, _ = CABB(np.stack([x, ZT(x)], 1)); bk[0], bk[-1] = hs[-1], hs[-1] * V(-1, 1, 1)
    fr = P[-1]; xg = W(fr[-1, 0], -fr[-1, 0], 26); zg = fr[-1, 2] + .0150 * (1 - (xg / fr[-1, 0]) ** 2); yg = ws_pt(xg, zg); fl = V(-1, 1, 1)
    o = [(inv(yg), under), (inv(fr[::-1] * fl), BUTT), (inv(C * fl), under), (inv(hs * fl), BUTT), (inv(bk[::-1]), BUTT), (inv(hs[::-1]), BUTT), (inv(C[::-1]), under), (inv(fr), BUTT)]
    panel(m, ROOFC, o, us=np.r_[-.80, -.77, -.74, -.71, W(-.67, .67, 19), .71, .74, .77, .80], vs=np.r_[-.40, -.37, -.34, -.30, W(-.24, .60, 18), .64, .68, .72, .76], e=e); return m, x, bk
def back(x, bk):
    """Back of the cab, with two pressed fields under the window."""
    m = MB(); z = np.r_[W(.505, 1.16, 12), W(1.19, 1.655, 12)]; s = np.stack([XB(z), z], 1); fl = V(-1, 1); wn = ccw(back_window())
    press = lambda ab: -.007 * (1 - sstep((np.abs(np.abs(ab[:, 0]) - .40) - .285) / .022)) * (1 - sstep((np.abs(ab[:, 1] - .885) - .185) / .022)); C = Func(lambda ab: CABB(ab, 0)[0] - V(0, 1, 0) * press(ab)[:, None], 1); _, N = C(np.array([[0., .8]])); C.sign = 1 if N[0][1] < 0 else -1
    o = [(s, BUTT), (np.stack([x, ZT(x)], 1), BUTT), (s[::-1] * fl, BUTT), (np.stack([W(-XB(.505), XB(.505), 20), 0 * W(0, 1, 20) + .505], 1), under)]; zg = np.r_[.53, .58, .63, .662, .674, .686, .698, W(.75, 1.02, 5), 1.071, 1.083, 1.096, 1.108, 1.15, 1.18, 1.20, 1.22, W(1.27, 1.57, 6), 1.61, 1.64, 1.665]
    panel(m, C, o, [(wn, edge(gap=0, r=.002, fold=.014))], us=np.unique(np.round(np.r_[[s_ * v for s_ in (-1, 1) for v in (.093, .105, .118, .68, .69, .706, .74, .80)], W(-.62, .62, 15)], 4)), vs=zg, e=e); return m
class Flip(Chart):
    """The same lid looked at from its other end, so that drop() can walk down the rear edge."""
    def __init__(s, b): s.b = b
    def raw(s, ab): return s.b.raw(A(ab, float) * [1, -1])
def bed_side(flap=False):
    m = MB(); z0 = .465; a = arch(YR, .470, .470, n=26); w1 = float(w_tail(GX + .003, BT - .0065)[0, 0]); w = np.r_[W(BF, -2.40, 30), W(-2.43, w1, 14)]; jq = np.stack([w, 0 * w + BT - .0065], 1); J = BSIDE.raw(jq); zz = W(BT - .0065, z0 + .06, 16); tl = np.array([[float(w_tail(GX + .003, z)[0, 0]), z] for z in zz])
    o = [(jq, BUTT), (tl, e), (np.stack([W(tl[-1, 0], a[-1, 0], 16), np.r_[W(z0 + .06, z0 + .005, 4), np.full(12, z0 + .005)]], 1), under), (a[::-1], LIPE), (np.stack([W(a[0, 0], BF, 10), 0 * W(0, 1, 10) + z0 + .005], 1), under), (ribbed([[BF, z] for z in W(z0 + .005, BT - .0065, 10)], False), edge(gap=0, r=.004, fold=.030))]
    holes = [(tail_loop(), edge(gap=0, r=.002, fold=.016))] + ([(flap_loop(), edge(gap=.0015, r=.0015, fold=.018))] if flap else []); i0, i1 = lines_of(o, 3)
    panel(m, BSIDE, o, holes, us=np.r_[W(-2.76, -2.44, 22), W(-2.41, BF - .03, 36)], vs=zlevels(.510, None, (), 1.197, RIBS, 8), layers=[(i0, i1, LIP)], e=e)
    pin = [rpoly([(.838, y - .032, .006), (.892, y - .032, .006), (.892, y + .032, .006), (.838, y + .032, .006)], .03, arc=3) for y in (-.560, -1.50, -2.40)]
    def end(q): y1 = float(-drop(Flip(BTOP), GX + .003, J[-1, 2], 2.47, 2.62)[0]); return [(np.vstack([q[-1:], np.stack([np.full(26, GX + .003), W(y1, BF, 26)], 1)]), edge(gap=0, r=.004, fold=.020)), (across([GX + .003, BF], q[0]), edge(gap=0, r=.004, fold=.02))]
    g = np.stack([np.minimum(np.abs(J[:, 0]), .955), J[:, 1]], 1); q = BTOP.inv(J, g); panel(m, BTOP, [(q, BUTT)] + end(q), [(h, edge(gap=0, r=.0025, fold=.030)) for h in pin], us=[.812, .826, .905, .925, .945], vs=np.r_[-2.60, -2.575, -2.55, -2.52, -2.49, W(-2.46, BF - .03, 26)], e=e); return m
def flap(): m = MB(); panel(m, BSIDE, flap_loop(), e=edge(gap=.0015, r=.0015, fold=.006, hem=.006), back=.002); return m
FLD = .640, .800, 1.075                                         # pressed field of the tailgate: half width, lower and upper edge
def gate():
    """Tailgate outside: a pressed field with a rolled frame for the name."""
    m = MB(); X, a, b = FLD; f = lambda ab: .009 * (1 - sstep((np.abs(ab[:, 0]) - X) / .020)) * (1 - sstep((np.abs(ab[:, 1] - (a + b) / 2) - (b - a) / 2) / .020)); C = Func(lambda ab: BTAIL(ab)[0] + V(0, 1, 0) * f(ab)[:, None], 1); _, N = C(np.array([[0., .9]])); C.sign = 1 if N[0][1] < 0 else -1
    panel(m, C, gate_loop(), [(rpoly([(-.075, 1.094, .008), (.075, 1.094, .008), (.075, 1.128, .008), (-.075, 1.128, .008)], .03), edge(gap=0, r=.002, fold=.016))], us=np.r_[-.76, -.71, -X - .021, -X - .010, -X + .001, W(-.58, .58, 15), X - .001, X + .010, X + .021, .71, .76], vs=[.745, .765, a - .021, a - .010, a + .001, *W(a + .04, b - .04, 5), b - .001, b + .010, b + .021], e=edge(gap=.0025, r=.004, fold=.020, hem=.012)); return m
def nose():
    """The frame round the dark opening in the nose, and the sill under the tailgate."""
    m = MB(); X, z0, z1 = MASK; x = W(HX, -HX, 34); L = np.vstack([np.stack([0 * W(0, 1, 9) + HX, W(.700, ZF, 9)], 1)[:-1], np.stack([x, 0 * x + ZF], 1), np.stack([0 * W(0, 1, 9) - HX, W(ZF, .700, 9)], 1)[1:], np.stack([-x[1:-1], 0 * x[1:-1] + .700], 1)])
    panel(m, FACE, L, [(rpoly([(X, z0, .012), (X, z1, .012), (-X, z1, .012), (-X, z0, .012)], .04), edge(gap=0, r=.004, fold=.055))], us=np.r_[-.834, W(-.80, .80, 27), .834], vs=[.712, .726, .742, .754, 1.048, 1.053, 1.059], e=e); t = MB(); x = W(-GX, GX, 18)
    panel(t, BTAIL, [(-GX, .600), *[(v, .600) for v in x[1:-1]], (GX, .600), (GX, HZ0), *[(v, HZ0) for v in x[1:-1][::-1]], (-GX, HZ0)], us=W(-.75, .75, 16), vs=W(.62, .71, 4), e=e); return m, t
def skins():
    o = {}; o['hood'] = hood(); o['fender'] = fender(); o['side'], P, r, seam, gb = side(); o['door'] = door(); o['roof'], x, bk = roof(P, r, seam); o['back'] = back(x, bk); o['bed_r'] = bed_side(True); o['bed_l'] = bed_side(); o['flap'] = flap(); o['gate'] = gate(); o['nose'], o['tail'] = nose(); return o
