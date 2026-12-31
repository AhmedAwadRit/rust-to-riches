"""What the skin of the Magpie hides: door shuts without a frame above them, doors with a slot for the glass, a drain gutter round hood and trunk lid, the trunk."""
from common_inner import *
import common_inner as I
W = np.linspace
def door_edge(ds=.030, g=0):
    """The door gap without its top: down the front, along the sill, up the rear. In the side chart, with the direction out of the door."""
    L = rpoly([(YD - g, float(SLOT(YD)))] + [(YD - g, z) for _, z in over(YD)[::-1]] + [(YD - g, SILL + g, .016), (YE + g, SILL + g, .012)] + [(YE + g, z) for _, z in over(YE)] + [(YE + g, float(SLOT(YE)))], ds, closed=False); n = normals2(L, False); n = n if (n[len(n) // 2] @ [0, -1]) > 0 else -n; return L, n
def jamb():
    """Body side of the door opening: rebate, step and seal flange down both posts and along the sill; tread plate, plugs, seal."""
    m = MB(); s = MB(); L, out = door_edge(); R = []
    for e, d in ((.0042, .010), (.0042, .024), (.0020, .0262), (-.0105, .0268), (-.0125, .0285), (-.0130, .058), (-.0150, .0605), (-.0170, .0610), (-.0172, .078)): P, N = SIDE(L + out * e); R.append(P - N * d)
    sheet(m, rows(*R), ('to', V(.62, -.02, .72)), 0, PB, 34); [cap(m, A([r[i] for r in R]) + V(0, 0, -.0005), V(0, 0, 1), PB) for i in (0, -1)]; P, N = SIDE(L + out * -.0172); sweep(s, P - N * .070, circle2((-.0065, 0), .0068, 8), N, False, mat='rubber')
    y_ = W(-.41, .37, 8); z = SILL; q = [jamb_at(v, z, .0305)[2, 3] for v in y_]; x = [jamb_at(v, z, .0435)[0, 3] for v in y_]; w = .0118
    sweep(s, np.stack([x, y_, A(q) + .0002], 1), [(-w, 0), (w, 0), (w, .0014), (w - .004, .0014), (w - .0052, .0026), (w - .0072, .0026), (w - .0084, .0014), (.0025, .0014), (.0013, .0026), (-.0013, .0026), (-.0025, .0014), (-w + .0084, .0014), (-w + .0072, .0026), (-w + .0052, .0026), (-w + .004, .0014), (-w, .0014)], V(0, 0, 1), ang=30)
    for y0, z0 in ((YD, .42), (YD, .56), (YE, .40), (YE, .49)): lathe(s, PLUG, 12, jamb_at(y0, z0, .0435), 'rubber', ang=30)
    return m, s
def under(y, z, d):
    """x of a place d inside the skin of the side, at any height: low down the side turns in."""
    y, z = np.broadcast_arrays(np.asarray(y, float), np.asarray(z, float)); P = np.stack([smooth_side(y, np.maximum(z, .3)), y, z], 1)
    for _ in range(12): P[:, 0] -= np.maximum(body(P) + d, 0)
    return P[:, 0]
IN = lambda y, z: lerp(smooth_side(y, np.minimum(z, .75)) - .080, .5790, sstep((np.asarray(z, float) - .55) / .17))          # inner face of the door
ZI = lambda y: crest(y) - .0150          # its upper edge
def door_inner():
    m = MB(); L, out = door_edge(); R = []
    for e, d in ((.0040, .0115), (.0085, .0145), (.0165, .0165), (.0195, .0195)): P, N = SIDE(L - out * e); R.append(P - N * d)
    P0, _ = SIDE(L); y = L[:, 0] - out[:, 0] * .0245; z = np.minimum(np.where(out[:, 1] < -.7, SILL + .0245, P0[:, 2] - out[:, 1] * .0245), ZI(y)); last = np.column_stack([IN(y, z), y, z]); R += [last + V(.004, 0, 0) + np.column_stack([0 * y, out * .004]), last]; sheet(m, rows(*R), ('from', V(.70, -.02, .62)), 0, PB, 34)
    F = Func(lambda ab: np.stack([IN(ab[:, 0], ab[:, 1]), ab[:, 0], ab[:, 1]], 1), 1); _, N = F(np.array([[0, .5]])); F.sign = -1 if N[0][0] > 0 else 1; yt = W(y[-1], y[0], 16)[1:-1]; o = np.vstack([np.stack([y, z], 1), np.stack([yt, ZI(yt)], 1)])
    hs = [rpoly([(.340, .33, .03), (.340, .52, .03), (.045, .52, .03), (.045, .33, .03)], .05), rpoly([(-.045, .33, .03), (-.030, .53, .03), (-.330, .53, .03), (-.330, .33, .03)], .05)]; panel(m, F, o, [(h, edge(gap=0, r=.003, fold=.008)) for h in hs], us=W(-.49, .45, 18), vs=np.r_[W(.29, .56, 6), .59, .62, .65, .68, .71], e=BUTT, mat=PB)
    yt = np.r_[y[-1], yt, y[0]]; zt = ZI(yt); xg = 0 * yt + .5830; sheet(m, rows(np.column_stack([IN(yt, zt), yt, zt]), np.column_stack([IN(yt, zt) + .0005, yt, zt + .004]), np.column_stack([xg, yt, zt + .005]), np.column_stack([xg + .001, yt, zt - .030])), V(0, 0, 1), 0, PB); return m
def ring(loop, ch, top=(.046, .029, .060, .024)):
    """Rows of points round a lid opening from the edge of the skin inward, down into a gutter and up to the flange with the seal. -> rows, middle of the seal"""
    import common_trunk as T
    P, _ = ch(loop); s = arclen(np.vstack([P, P[:1]])); n = int(s[-1] / .034); t = np.arange(n) / n * s[-1]; q = np.vstack([loop, loop[:1]]); L = np.stack([np.interp(t, s, q[:, i]) for i in (0, 1)], 1); P, N = ch(L); d = normals2(L); d = d if inside(L, L[:1] + d[:1] * 1e-3)[0] else -d; Q, _ = ch(L + d * 1e-3); Tn = unit(P - Q); R0 = P + Tn * .0045 - N * .0125; pl = P[:, :2]
    zl = lambda xy: np.minimum(ch(xy)[0][:, 2], 9); sm = lambda z: np.convolve(np.r_[z[-2:], z, z[:2]], V(1, 2, 3, 2, 1) / 9, 'valid'); zt = sm(np.minimum(zl(T.inset(pl, top[0])) - top[1], zl(T.inset(pl, top[2])) - top[3])); zb = np.minimum(R0[:, 2] - .010, zt - .014); row = lambda a, z: np.column_stack([T.inset(pl, a), z])
    v = T.inset(pl, .036) - R0[:, :2]; R1 = np.column_stack([R0[:, :2] + v * np.clip(.007 / np.maximum(np.linalg.norm(v, axis=1), .012), 0, .6)[:, None], zb]); return [R0, R1, row(.036, zb - .002), row(.0395, zb + .003), row(.0415, zt - .002), row(.0445, zt), row(.0505, zt), row(.0525, zt - .003), row(.0535, zt - .030)], row(.0475, zt)
def ring_sheet(m, s, loop, ch): R, C_ = ring(loop, ch); sheet(m, rows(*R), V(0, 0, 1), 0, PB, 40, cv=True); sweep(s, C_ + V(0, 0, .004), circle2((0, 0), .0070, 8), V(0, 0, 1), True, mat='rubber'); return R, C_
def bay_side():
    """Right wall of the engine bay up to the gutter of the hood, with the strut tower standing in it, and the housing of the front wheel."""
    m = MB(); yb, yf = UN.y(.800), UN.y(1.660); r, ro = .076, 0; tx, ty = TOWER[0], UN.y(1.165); zt = TOWER[1] + .010; Z = UN.z; w0 = WALL
    top = lambda y: HOOD(np.stack([HX(np.atleast_1d(y)), np.atleast_1d(np.asarray(y, float))], 1))[0][:, 2] - .066; up = W(yf, ty + r, 12); dn = W(ty - r, yb, 9); z0, z1 = Z(.36), .455
    F = Func(lambda ab: np.stack([0 * ab[:, 0] + w0, ab[:, 0], ab[:, 1]], 1), 1); _, N = F(np.array([[ty, .5]])); F.sign = -1 if N[0][0] > 0 else 1
    o = np.vstack([[(yb, z0)], [(q, z0) for q in W(yb, yf, 18)[1:-1]], [(yf, z0)], np.stack([up, top(up)], 1), [(ty + r, .60)], rpoly([(ty + r, .54), (ty + r, z1, .05), (ty - r, z1, .05), (ty - r, .54)], .03, closed=False), [(ty - r, .60)], np.stack([dn, top(dn)], 1)])
    bd = UN.y(np.array([.885, .985, 1.345, 1.445, 1.555])); b0, b1 = Z(.475), .645; bead = lambda ab: .006 * sum((1 - sstep((np.abs(ab[:, 0] - c) - .010) / .010)) * sstep((ab[:, 1] - b0) / .03) * sstep((b1 - ab[:, 1]) / .03) for c in bd); back = Func(F.fn, F.sign)
    F.fn = lambda ab: np.stack([w0 - bead(ab), ab[:, 0], ab[:, 1]], 1); us = np.sort(np.r_[[c + d for c in bd for d in (-.021, -.010, .010, .021)], UN.y(np.array([1.05, 1.28, 1.40, 1.50, 1.61]))]); vs = np.r_[Z(np.r_[.385, .43, .475, .505, .55]), .555, .590, .625, .650, .670]
    panel(m, F, o, us=us, vs=vs, e=BUTT, mat=PB); panel(m, Rev(back, .0015), o, us=us[::4], vs=vs[::2], e=BUTT, mat=PU); q = W(ty - r, ty + r, 5); sheet(m, rows(np.stack([0 * q + w0, q, 0 * q + zt - .012], 1), np.stack([0 * q + w0, q, top(q)], 1)), V(-1, 0, 0), .0015, PB)
    # tower: its inner half ends in the wall, its outer half on the wheel housing
    n = 36; a = np.arange(n) / n * 2 * np.pi; c, s = np.cos(a), np.sin(a); xin = tx + r * c < w0; ring = lambda rr, z: np.stack([tx + rr * c, ty + rr * s, np.zeros(n) + z], 1); house = lambda P: ARCH_Z + np.sqrt(np.maximum(RA ** 2 - (P[:, 1] - YF) ** 2, 0))
    b = ring(r + .006, 0); b[:, 2] = house(b); k = np.nonzero(xin)[0]; b[k, 0] = w0; b[k, 1] = ty + np.clip((r + .012) * s[k] * 1.05, -r - .004, r + .004); b[k, 2] = .540 - .085 * np.sqrt(np.clip(1 - (s[k] / .92) ** 2, 0, 1)); mid = ring(r, 0); mid[:, 2] = np.where(xin, .590, b[:, 2] + .010)
    sheet(m, rows(b, mid, ring(r - .002, lerp(mid[:, 2], zt - .012, .5)), ring(r - .004, zt - .012), ring(r - .008, zt - .004), ring(r - .016, zt), ring(.050, zt), ring(.044, zt - .004), ring(.036, zt - .004), ring(.034, zt - .010)), ('from', V(tx, ty, .60)), .0016, PB, 40, cv=True)
    aa = math.acos((w0 - tx) / (r + .001)); aa = W(aa, -aa, 22); notch = np.stack([tx + (r + .001) * np.cos(aa), ty + (r + .001) * np.sin(aa)], 1)
    # wheel housing, seen from below
    th = W(-.36, math.pi + .42, 34); u = th * RA; yy, zz = YF + RA * np.cos(th), ARCH_Z + RA * np.sin(th); xo = under(yy, zz, .011); C = Func(lambda ab: np.stack([ab[:, 1], YF + RA * np.cos(ab[:, 0] / RA), ARCH_Z + RA * np.sin(ab[:, 0] / RA)], 1), 1); _, N = C(np.array([[RA * 1.5, .6]])); C.sign = -1 if N[0][2] > 0 else 1
    tw = A([(RA * math.acos(np.clip((y - YF) / RA, -1, 1)), x) for x, y in notch]); tw = tw if tw[0, 0] < tw[-1, 0] else tw[::-1]; lo, hi = W(u[0], tw[0, 0], 9), W(tw[-1, 0], u[-1], 9)
    loop = np.vstack([np.stack([u, xo], 1), np.stack([hi[::-1], hi * 0 + w0], 1), tw[::-1][1:-1], np.stack([lo[::-1], lo * 0 + w0], 1)]); panel(m, C, loop, us=u[1:-1], vs=np.r_[.47, .52, .57, .62, .66], cell=.05, clear=.2, e=BUTT, mat=PU); return m
def bay_front():
    """The shared slam panel, a gutter with a seal all the way round the hood, and the wall that joins the two in front."""
    m = I.bay_front(); s = MB(); R, C_ = ring_sheet(m, s, hood_outline(), HOOD); E = R[-1]; k = np.nonzero(E[:, 1] > 1.600)[0]; j = np.nonzero(np.diff(k) > 1)[0]; k = np.roll(k, -(j[0] + 1)) if len(j) else k; T_ = E[k]; zf = FR.z(.688) - .002; low = np.column_stack([T_[:, 0], T_[:, 1] + .004, 0 * T_[:, 0] + zf]); sheet(m, rows(T_, lerp(T_, low, .5), low), V(0, -1, 0), 0, PB, 40)
    for q in s.p: m.p.append(q)
    # from the top of the wall to the gutter, both sides
    for sg in (-1, 1):
        i = np.nonzero((E[:, 0] * sg > .30) & (E[:, 1] < 1.66) & (E[:, 1] > .70))[0]; e = E[i][np.argsort(E[i][:, 1])]; w = np.column_stack([0 * e[:, 0] + sg * WALL, e[:, 1], np.minimum(HOOD(np.stack([HX(e[:, 1]), e[:, 1]], 1))[0][:, 2] - .067, e[:, 2])]); sheet(m, rows(e, w), V(-sg, 0, 0), .0012, PB, 60)
    return m
SEAT = lambda z: -.8420 - .02 * (np.asarray(z, float) - .40); SHELF = .742          # bulkhead behind the seats, sheet metal under the deck
ARM = .395                              # hinge arms of the trunk lid, half their distance
def tuck(P, d):
    """Points of an inner sheet, moved in until they lie d under the skin: the mesh of the skin cuts its curves short, and what lies close behind would come through."""
    P = A(P, float); q = P.reshape(-1, 3).copy()
    for _ in range(6):
        f = body(q); g = np.stack([(body(q + e) - f) / 1e-3 for e in np.eye(3) * 1e-3], 1); q -= unit(g) * np.maximum(f + d, 0)[:, None]
    return q.reshape(P.shape)
def floor():
    """The shared floor without a well for the spare wheel: behind this axle there is no room for one."""
    w = I.WELL; I.WELL = V(0, -9)
    try: m, t = I.floor()
    finally: I.WELL = w
    for g in (m, t): g.p[:] = [q for q in g.p if np.ptp(q['P'][:, 1]) > .01]
    y = W(-.615, YR + RA_R + .004, 5)          # between the heel board and the wheel housing the floor is high and the sill is low: the side of that step
    for s in (-1, 1): sheet(m, rows(*[np.stack([0 * y + s * x, y, 0 * y + z], 1) for x, z in ((.5830, .188), (.5850, .240), (.5850, .300), (.5830, .352))]), V(-s, 0, -.1), 0, PU, 40)
    return m, t
def beside_tunnel(m, y, mat, d, raw=False):
    """Closes the corner between the side of the tunnel and the wall at its front end: the walls are drawn in steps too coarse for a narrow tunnel. d: which way it faces, 1 forward."""
    yr = .775; xs = W(0, .22, 500); h = .197 + TUN(xs, yr) * np.ones(500); lo = .197 + .115 * float(sstep((yr - .60) / .20)); z = W(lo - .012, float(h[0]) - .003, 14); xi = np.interp(-z, -h, xs) - .004
    for s in (-1, 1):
        q = MB(); sheet(q, np.stack([np.stack([s * lerp(xi, np.maximum(xi + .012, .150), k), 0 * z + yr, z], 1) for k in (0, .5, 1)], 1), V(0, d, 0), .0008, mat)
        for a in q.p:
            if raw: a['P'] = a['P'] + V(0, y - yr, 0)
        if not raw:
            q = UN.warp(q)
            for a in q.p: a['P'] = a['P'] * V(1, 0, 1) + V(0, y, 0) + V(0, .0004 * d, 0)
        m.join(q)
def firewall():
    """The shared bulkhead; its corners reach out to the skin and must stay under the roll of the fender."""
    m = I.firewall()
    for q in m.p:
        k = np.abs(q['P'][:, 0]) > .60
        q['P'] = q['P'].copy()
        if k.any(): q['P'][k] = tuck(q['P'][k], .007)
        k = (q['P'][:, 2] < .46) & (q['P'][:, 1] < .606); q['P'][k, 1] = .606          # its foot stays in front of the carpet of the toe board
    beside_tunnel(m, .606, PB, 1); return m
def rear_arch():
    """Rear wheel housing, painted inside. Behind the wheel it closes along the lower edge of the tail, which rises here."""
    m = MB(); R_ = RA_R; yc = YR; W_ = float(WALL_R); th = W(-.26, math.pi + .07, 25); xo = lambda y_, z_: float(I.side_x(y_, max(z_, .19))) - .012
    G = A([[[lerp(W_, xo(yc + R_ * math.cos(t), ARCH_Z + R_ * math.sin(t)), k), yc + R_ * math.cos(t), ARCH_Z + R_ * math.sin(t)] for k in W(0, 1, 6)] for t in th]); sheet(m, G, ('to', V(.62, yc, ARCH_Z)), 0, PU, 50); q = G.copy(); q[..., 1:] = V(yc, ARCH_Z) + (G[..., 1:] - V(yc, ARCH_Z)) * 1.006; hi = np.nonzero(G[:, 0, 2] > float(RM.z(.352)) - .004)[0]; i, j = hi[0], hi[-1]
    for k, mt in ((slice(None, i + 1), PU), (slice(i, j + 1), PB), (slice(j, None), PU)): sheet(m, q[k], ('from', V(.62, yc, ARCH_Z)), 0, mt, 50)
    F = Func(lambda ab: np.stack([0 * ab[:, 0] + W_, ab[:, 0], ab[:, 1]], 1), 1); _, N = F(np.array([[yc, .5]])); F.sign = 1 if N[0][0] > 0 else -1; o = np.vstack([[(yc + R_ * math.cos(t), ARCH_Z + R_ * math.sin(t)) for t in W(.16, math.pi - .16, 22)], [(yc + R_ * math.cos(t), .338) for t in W(math.pi - .16, .16, 14)[1:-1]]]); panel(m, F, o, cell=.06, e=BUTT, mat=PU); panel(m, Rev(F, .0016), o, cell=.06, e=BUTT, mat=PB)
    # from the lower edge of the skin up to the trunk floor
    fl = float(RM.z(.352)); y0 = G[-1, 0, 1]; z0 = G[-1, 0, 2]; t = W(0, 1, 9); y1 = float(w_rear(ZE)) + .012; y = lerp(y0, y1, t); zl = np.maximum(lerp(z0, ZE, t) + .004, z0); x = smooth_side(y, zl) - .008; sheet(m, tuck(rows(*[np.stack([lerp(x, W_, k), y, lerp(zl, fl, sstep(k))], 1) for k in (0, .12, .35, .65, 1)]), .006), V(0, 0, -1), 0, PU, 50)
    M = xf(UN.v(.548, -1.206, .598)); lathe(m, [(.052, -.006), (.050, .032), (.042, .044), (.018, .046), (.014, .042), (0, .042)], 20, M, PB); lathe(m, [(0, .002), (.050, .002)], 20, M, PU); face(m.p[-1], V(0, 0, -1)); hexhead(m, M @ xf((0, 0, .042)), .013, .008, 'steel_zinc'); return m
def trunk_body():
    """-> painted: gutter, walls, bulkhead behind the seats, plate under the deck, latch loop; seal"""
    import common_trunk as T
    m = MB(); s = MB(); R, C_ = ring_sheet(m, s, lid_loop(), LIDC); E = R[-1]; back = (np.abs(E[:, 0]) > np.abs(E[:, 0]).max() - .035) | (E[:, 1] < E[:, 1].mean() - .15); i = np.nonzero(back)[0]; j = np.nonzero(np.diff(i) > 1)[0]; i = np.roll(i, -(j[0] + 1)) if len(j) else i; top = E[i]; top = top if top[0, 0] > 0 else top[::-1]
    yf = float(SEAT(SHELF)); x0, x1 = top[0, 0], top[-1, 0]; f = W(yf, top[0, 1] + .03, 10); g = lambda x: np.stack([0 * f + x, f, 0 * f + SHELF - .001], 1); top = np.vstack([g(x0), top, g(x1)[::-1]]); xb = float(WALL_R) + .055; y = top[:, 1]; yl = REAR(top[:, 0], .6) + .050; sx = np.sign(top[:, 0]); c = np.clip((y - yl) / .10, 0, 1); side = np.abs(top[:, 0]) > abs(x0) - .02
    zw = np.where(np.abs(y - YR) < RA_R + .012, ARCH_Z + np.sqrt(np.maximum((RA_R + .012) ** 2 - (y - YR) ** 2, 0)) - .010, RM.z(.352)); bot = np.column_stack([np.clip(top[:, 0] * xb / abs(x0), -xb, xb), np.maximum(y - .012 * (1 - c), REAR(np.clip(top[:, 0] * xb / abs(x0), -xb, xb), .36) + .046), np.where(side, zw, RM.z(.352))]); bead = lambda t: .006 * (1 - sstep((abs(t - .5) - .16) / .08))
    mid = [top] + [np.column_stack([lerp(top[:, :2], bot[:, :2], min(t * 1.6, 1)) - np.column_stack([sx, 0 * sx]) * bead(t) * side[:, None], lerp(top[:, 2], bot[:, 2], t)]) for t in (.12, .25, .36, .50, .64, .76, .90, 1)]; sheet(m, rows(*mid), ('to', V(0, -1.40, .60)), 0, PB, 40)
    # bulkhead behind the seats with three pressed beads
    w = float(WALL_R) + .002; F = Func(lambda ab: np.stack([ab[:, 0], SEAT(ab[:, 1]) - .006 * sum((1 - sstep((np.abs(ab[:, 1] - c) - .012) / .010)) for c in (.45, .54, .63)) * sstep((.36 - np.abs(ab[:, 0])) / .02), ab[:, 1]], 1), 1); _, N = F(np.array([[0, .6]])); F.sign = 1 if N[0][1] < 0 else -1; za = float(np.interp(yf, [YR + .10, YR + RA_R], [ARCH_Z + .33, ARCH_Z + .10])); xo = .545
    o = rpoly([(-w, RM.z(.352)), (w, RM.z(.352)), (w, .52), (xo, .55), (xo, SHELF), (-xo, SHELF), (-xo, .55), (-w, .52)], .06); panel(m, F, o, us=np.r_[-.42, -.37, -.36, -.34, -.33, W(-.28, .28, 9), .33, .34, .36, .37, .42], vs=np.r_[.39, *[c + d for c in (.45, .54, .63) for d in (-.023, -.012, .012, .023)], .69, .72], cell=.05, e=BUTT, mat=PB)
    fr = E[~back]; fr = fr[np.argsort(fr[:, 0])]; x = W(-abs(x0), abs(x0), 25); yr = np.interp(x, fr[:, 0], fr[:, 1]); zr = np.interp(x, fr[:, 0], fr[:, 2]); sheet(m, rows(*[np.stack([x, lerp(yf, yr, t), lerp(SHELF + 0 * x, zr, sstep((t - .60) / .40))], 1) for t in (0, .3, .6, .7, .8, .9, 1)]), V(0, 0, -1), 0, PB, 50)
    hy, hz = HINGE_HATCH[1:]
    for sg in (-1, 1): rbox(m, (sg * (ARM + .014), hy + .010, hz - .030), (.005, .060, .064), .001, 1, None, PB); lathe(m, [(.0080, -.012), (.0080, .012), (0, .013)], 12, xf((sg * (ARM + .003), hy, hz - .030), (sg, 0, 0)), 'steel_zinc')
    k = int(np.argmin(E[:, 1] + 9 * np.abs(E[:, 0]))); c = C_[k]; M = xf((0, c[1] + .012, c[2] + .001), (0, 0, 1)); rbox(m, (0, -.004, .0005), (.060, .024, .003), .001, 1, M, 'steel_zinc'); tube(m, app(M, [(-.013, 0, 0), (-.013, 0, .016), (-.007, 0, .021), (.007, 0, .021), (.013, 0, .016), (.013, 0, 0)]), .0032, 8, 'steel_zinc')
    # under the bumper: the lower edge of the tail, turned in and up to the floor
    x = W(-.630, .630, 19); y = REAR(x, ZE); fl = float(RM.z(.352)); sheet(m, rows(*[np.stack([x * k_, y + dy, 0 * x + z], 1) for k_, dy, z in ((1, .002, ZE + .002), (1, .022, ZE - .002), (1, .028, ZE + .004), (.98, .060, fl + .001), (.90, .130, fl + .001))]), V(0, .3, -1), 0, PU, 40); sheet(m, rows(*[np.stack([.98 * x, y + dy, 0 * x + fl + .004], 1) for dy in (.040, .090, .160)]), V(0, 0, 1), 0, PB); return m, s
def lid_inner():
    """Pressed frame under the lid with four cut-outs, the lock at its rear edge and the two bent arms it swings on."""
    m = MB(); o = ccw(lid_loop()); c = Rev(LIDC, .014); O = offset2(o, .017); O = resample(np.vstack([O, O[:1]]), .045)[:-1]; yf, yb = -1.115, -1.645; rr = lambda *p: rpoly([(a, b, .030) for a, b in p], .05); hs = []; ym = (yf + yb) / 2
    for sg in (-1, 1): hs += [rr((sg * .045, yf), (sg * .345, yf), (sg * .200, ym - .015), (sg * .045, ym + .045)), rr((sg * .045, yb), (sg * .365, yb), (sg * .405, yf - .04), (sg * .375, yf - .04), (sg * .225, ym - .060), (sg * .045, ym - .025))]
    panel(m, c, O, [(h, edge(gap=0, r=.005, fold=.008)) for h in hs], cell=.05, e=edge(gap=0, r=.005, fold=.006), mat=PB); _, C_ = ring(lid_loop(), LIDC); k = int(np.argmin(C_[:, 1] + 9 * np.abs(C_[:, 0]))); y, z = C_[k, 1] + .012, C_[k, 2]; rbox(m, (0, y + .002, z + .0200), (.072, .046, .018), .003, 1, None, 'steel_zinc'); rbox(m, (0, y - .002, z + .0105), (.034, .020, .002), .0005, 1, None, 'black_void')
    a = MB(); hy, hz = HINGE_HATCH[1:]; hz = hz - .030
    for sg in (-1, 1):
        x = sg * ARM; g = lambda y_: float(LIDC(np.array([[x, y_]]))[0][0, 2]) - .021; p = [(x, hy, hz), (x, hy - .014, hz - .040), (x, hy - .052, hz - .066), (x, hy - .100, hz - .050), (x, hy - .125, g(hy - .125) - .020), (x, hy - .150, g(hy - .150)), (x, hy - .290, g(hy - .290))]; sweep(a, smooth_path(p, n=24), rpoly([(-.011, -.004, .002), (.011, -.004, .002), (.011, .004, .002), (-.011, .004, .002)], .1, arc=2), None, mat='steel_black')
        for q in (-.175, -.255): M = on(LIDC, (x, hy + q), -.022, V(1, 0, 0)); hexhead(a, xf(M[:3, 3], -M[:3, 2], (1, 0, 0)), .010, .005, 'steel_zinc', True)
    return m, a
