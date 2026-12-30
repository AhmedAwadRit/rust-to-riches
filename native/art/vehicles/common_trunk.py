"""A trunk with a lid of its own, for a car with LID = 'trunk' in its numbers: frame of the lid, gutter with seal, walls, shelf under the fixed rear window and the frame inside it.
The shape file gives LIDC and lid_loop (the lid), LID_FRONT, BACK, back_ab and back_window (rear window with its frame), c_seam (where side and rear window frame meet)."""
from car import *
from kit import *
PB, PU = 'paint_body', 'paint_under'
def rear_glass(g, s):
    bw = ccw(back_window()); g['glass_rear'] = Pane(BACK, offset2(bw, .006), np.linspace(-.6, .6, 15), np.linspace(.09, .60, 9), .004, -.004); m = MB(); on_chart(m, BACK, bw, A([(-.0105, -.004), (-.0105, .0021), (-.00756, .00528), (-.00315, .006), (.00315, .00516), (.0084, .0027), (.0105, .0006), (.0105, -.004)]), .0005, True, mat='rubber'); s['seal_rear_glass'] = m
def Pane(ch, loop, us, vs, t, off): m = MB(); panel(m, ch.shifted(off), loop, us=us, vs=vs, e=edge(gap=0, r=.0008, fold=t - .0008, seg=1), mat='glass_clear', back=t); return m
def inset(L, a):
    """For every point of a closed outline the matching point a further in, without loops at the corners."""
    if a <= 0: return offset2(L, a)
    n = normals2(L); n = n if inside(L, L[:1] + n[:1] * 1e-3)[0] else -n; q = L + n * a; ok = inside(L, q) & (dist_poly(L, q) > a - .0015); c = q[ok]; k = np.argmin(np.linalg.norm(q[:, None] - c[None], axis=2), axis=1); return np.where(ok[:, None], q, c[k])
def lid_z(xy):
    """Height of the closed lid above a place in the car."""
    lo = np.full(len(xy), .78); hi = np.full(len(xy), 1.06)
    for _ in range(30): m = (lo + hi) / 2; i = body(np.column_stack([xy, m])) < 0; lo = np.where(i, m, lo); hi = np.where(i, hi, m)
    return lo
def gutter():
    """Rows of points round the opening, from the edge of the skin inward: down into the gutter, up to the flange that carries the seal. -> rows, middle of the seal, outline from above"""
    L = lid_loop(); P, N = LIDC(L); L2 = resample(np.vstack([L, L[:1]]), n=400)[:-1]; P2, _ = LIDC(L2); s = arclen(np.vstack([P2, P2[:1]])); n = int(s[-1] / .036); t = np.arange(n) / n * s[-1]; L = np.stack([np.interp(t, s, np.r_[L2[:, i], L2[0, i]]) for i in (0, 1)], 1)
    P, N = LIDC(L); d = normals2(L); d = d if inside(L, L[:1] + d[:1] * 1e-3)[0] else -d; Q, _ = LIDC(L + d * 1e-3); T = unit(P - Q); R0 = P + T * .0045 - N * .0125; pl = P[:, :2]; zt = lid_z(inset(pl, .046)) - .029; zt = np.minimum(zt, lid_z(inset(pl, .060)) - .024); k = V(1, 2, 3, 2, 1) / 9; zt = np.convolve(np.r_[zt[-2:], zt, zt[:2]], k, 'valid')
    zb = np.minimum(R0[:, 2] - .010, zt - .016); row = lambda a, z: np.column_stack([inset(pl, a), z])
    v = inset(pl, .036) - R0[:, :2]; R1 = np.column_stack([R0[:, :2] + v * np.clip(.007 / np.maximum(np.linalg.norm(v, axis=1), .012), 0, .6)[:, None], zb])
    return [R0, R1, row(.036, zb - .002), row(.0395, zb + .003), row(.0415, zt - .002), row(.0445, zt), row(.0505, zt), row(.0525, zt - .003), row(.0535, zt - .030)], row(.0475, zt), P
RW_ = RA_R + .012
def _arch(y): return np.where(np.abs(y - YR) < RW_, ARCH_Z + np.sqrt(np.maximum(RW_ ** 2 - (y - YR) ** 2, 0)) - .010, RM.z(.352))
SEAT = lambda z: RM.y(-1.030 - (np.asarray(z) - .405) * .387)          # sheet metal behind the backrest
SHELF = .858                                                            # sheet metal under the shelf
def trunk_body():
    """-> painted: gutter, walls, bulkhead behind the seat, plate under the shelf, latch loop; seal"""
    from common_inner import valance
    m = MB(); s = MB(); R, C_, P = gutter(); n = len(P); sheet(m, rows(*R), V(0, 0, 1), 0, PB, 40, cv=True); sweep(s, C_ + V(0, 0, .004), circle2((0, 0), .0070, 8), V(0, 0, 1), True, mat='rubber')
    E = R[-1]; back = (np.abs(E[:, 0]) > np.abs(E[:, 0]).max() - .035) | (E[:, 1] < E[:, 1].mean() - .15)          # inner edge of the opening without its front
    i = np.nonzero(back)[0]; j = np.nonzero(np.diff(i) > 1)[0]; i = np.roll(i, -(j[0] + 1)) if len(j) else i; top = E[i]; top = top if top[0, 0] > 0 else top[::-1]
    yf = float(SEAT(SHELF)); x0, x1 = top[0, 0], top[-1, 0]; f = np.linspace(yf, top[0, 1] + .03, 14); g = lambda x: np.stack([0 * f + x, f, 0 * f + SHELF - .001], 1); top = np.vstack([g(x0), top, g(x1)[::-1]])
    xb = RM.x(.625); y = top[:, 1]; yl = REAR(top[:, 0], .6) + .050; y0 = float(REAR(0, .4)) + .052; sx = np.sign(top[:, 0]); c = np.clip((y - yl) / .10, 0, 1); bot = np.column_stack([np.clip(top[:, 0] * xb / abs(x0), -xb, xb), np.maximum(y - .012 * (1 - c), yl), 0 * y]); side = np.abs(top[:, 0]) > abs(x0) - .02; bot[:, 2] = np.where(side, _arch(y), RM.z(.352))
    bead = lambda t: .006 * (1 - sstep((abs(t - .5) - .16) / .08)); mid = [top] + [np.column_stack([lerp(top[:, :2], bot[:, :2], min(t * 1.6, 1)) - np.column_stack([sx, 0 * sx]) * bead(t) * side[:, None], lerp(top[:, 2], bot[:, 2], t)]) for t in (.12, .25, .36, .50, .64, .76, .90, 1)]
    sheet(m, rows(*mid), ('to', V(0, -1.65, .60)), 0, PB, 40)
    # bulkhead behind the seat, narrow between the wheel housings, with a pressed cross
    w = RM.x(.500) + .002; F = Func(lambda ab: np.stack([ab[:, 0], SEAT(ab[:, 1]) - .007 * np.maximum.reduce([(1 - sstep((np.abs(np.abs(ab[:, 0]) * .30 / .42 - np.abs(ab[:, 1] - .62) * k_) - .016) / .012)) * (np.abs(ab[:, 0]) < .43) * (np.abs(ab[:, 1] - .62) < .17) for k_ in (.8,)]), ab[:, 1]], 1), 1); _, N = F(np.array([[0, .6]])); F.sign = 1 if N[0][1] < 0 else -1
    za = float(_arch(np.array([SEAT(.66)]))[0]); xo = abs(x0) - .004; o = rpoly([(-w, RM.z(.352)), (w, RM.z(.352)), (w, za - .03), (xo, za - .01), (xo, SHELF), (-xo, SHELF), (-xo, za - .01), (-w, za - .03)], .06); panel(m, F, o, us=np.linspace(-.48, .48, 27), vs=np.linspace(.40, .84, 14), cell=.05, e=BUTT, mat=PB)
    # plate under the shelf, from the seat to the front edge of the opening, seen from below
    fr = E[~back]; fr = fr[np.argsort(fr[:, 0])]; x = np.linspace(-abs(x0), abs(x0), 25); yr = np.interp(x, fr[:, 0], fr[:, 1]); zr = np.interp(x, fr[:, 0], fr[:, 2]); q = [np.stack([x, lerp(yf, yr, t), lerp(SHELF + 0 * x, zr, sstep((t - .72) / .28))], 1) for t in (0, .25, .5, .72, .80, .88, .94, 1)]; sheet(m, rows(*q), V(0, 0, -1), 0, PB, 50)
    for sg in (-1, 1): rbox(m, (sg * .565, HINGE_HATCH[1] + .012, HINGE_HATCH[2] - .012), (.006, .075, .070), .001, 1, None, PB); lathe(m, [(.0085, -.012), (.0085, .012), (0, .013)], 12, xf((sg * .565, *HINGE_HATCH[1:]), (sg, 0, 0)), 'steel_zinc')
    k = int(np.argmin(E[:, 1] + 9 * np.abs(E[:, 0]))); c = C_[k]; M = xf((0, c[1] + .012, c[2] + .001), (0, 0, 1)); rbox(m, (0, -.004, .0005), (.060, .024, .003), .001, 1, M, 'steel_zinc'); tube(m, app(M, [(-.013, 0, 0), (-.013, 0, .016), (-.007, 0, .021), (.007, 0, .021), (.013, 0, .016), (.013, 0, 0)]), .0032, 8, 'steel_zinc')
    valance(m); x = RM.x(np.linspace(-.62, .62, 13)); sheet(m, rows(*[np.stack([x, 0 * x + y_, 0 * x + RM.z(.354)], 1) for y_ in (y0 + .02, float(RM.y(-1.655)))]), V(0, 0, 1), 0, PB); return m, s
def lid_inner():
    """Pressed frame under the lid with two long cut-outs, lock at the rear edge, and the two arms it swings on."""
    m = MB(); o = ccw(lid_loop()); c = Rev(LIDC, .014); O = offset2(o, .017); O = resample(np.vstack([O, O[:1]]), .045)[:-1]; yf = float(LID_FRONT(0)); yb = o[:, 1].min() + .1857; rr = lambda *p: rpoly([(a, b, .035) for a, b in p], .05); hs = []
    for sg in (-1, 1): hs += [rr((sg * .050, yf - .10), (sg * .50, yf - .09), (sg * .24, (yf + yb) / 2 - .01), (sg * .050, (yf + yb) / 2 + .06)), rr((sg * .050, yb + .05), (sg * .54, yb + .05), (sg * .57, yf - .16), (sg * .50, yf - .16), (sg * .26, (yf + yb) / 2 - .07), (sg * .050, (yf + yb) / 2 - .02))]
    panel(m, c, O, [(h, edge(gap=0, r=.005, fold=.008)) for h in hs], cell=.05, e=edge(gap=0, r=.005, fold=.006), mat=PB)
    R, C_, _ = gutter(); k = int(np.argmin(C_[:, 1] + 9 * np.abs(C_[:, 0]))); y, z = C_[k, 1] + .012, C_[k, 2]; rbox(m, (0, y + .004, z + .0135), (.072, .042, .010), .002, 1, None, 'steel_zinc'); rbox(m, (0, y - .002, z + .0083), (.034, .020, .002), .0005, 1, None, 'black_void')          # flat: the lid is only 26 mm above the gutter here
    a = MB(); hy, hz = HINGE_HATCH[1:]
    for sg in (-1, 1):
        x = sg * .552; g = lambda y_: float(lid_z(np.array([[x, y_]]))[0]) - .024; p = [(x, hy, hz), (x, hy - .012, hz - .045), (x, hy - .050, hz - .078), (x, hy - .110, hz - .060), (x, yf - .085, g(yf - .085) - .022), (x, yf - .120, g(yf - .12)), (x, yf - .26, g(yf - .26))]; sweep(a, smooth_path(p, n=24), rpoly([(-.012, -.004, .002), (.012, -.004, .002), (.012, .004, .002), (-.012, .004, .002)], .1, arc=2), None, mat='steel_black')
        for q in (-.15, -.22): M = on(LIDC, (x, yf + q), -.024, V(1, 0, 0)); hexhead(a, xf(M[:3, 3], -M[:3, 2], (1, 0, 0)), .010, .005, 'steel_zinc', True)
    return m, a
def shelf():
    """Carpeted shelf between seat and rear window, with two speakers."""
    bw, _ = BACK(np.array([[0, back_window()[:, 1].min()]])); ye, ze = bw[0, 1] - .002, bw[0, 2] - .024; ys, z0 = float(RM.y(-1.150)), RM.z(.862); d = V(0, ye - ys, ze - z0); L = np.linalg.norm(d); M = xf((0, ys, z0), unit(np.cross(V(1, 0, 0), -d)), (1, 0, 0)); M = M if M[2, 2] > 0 else xf((0, ys, z0), -M[:3, 2], (1, 0, 0)); sg = 1 if (M[:3, 1] @ d) > 0 else -1
    m = MB(); xw = lambda y_: float(smooth_side(y_, .87)) - .070; xe = xw(ye) - .05; x = np.linspace(-xe, xe, 25)
    yr = BACK(np.stack([x, 0 * x + back_window()[:, 1].min()], 1))[0][:, 1] + .016; q = np.clip((np.abs(x) - xe + .05) / .05, 0, 1); v = L * (yr - ys) / (ye - ys) - .05 * (1 - np.sqrt(1 - q ** 2))          # the rear edge stays inside the bent window
    plate(m, np.vstack([[(-xw(ys), 0), (xw(ys), 0)], np.stack([x, v], 1)[::-1]]) * [1, sg], .010, (), M, .003, 'carpet'); x = np.linspace(-xw(ys) + .01, xw(ys) - .01, 9); sheet(m, rows(*[np.stack([x, 0 * x + ys + dy, 0 * x + z0 + dz], 1) for dy, dz in ((.001, .007), (-.004, .000), (-.028, -.075))]), V(0, 1, .2), 0, 'carpet')
    for s in (-1, 1): Q = M @ xf((s * .36, sg * L * .52, .010)); rbox(m, (0, 0, .003), (.20, .14, .007), .003, 1, Q, 'plastic_dash_dark'); [rbox(m, (0, -.054 + i * .018, .0072), (.180, .008, .003), .001, 1, Q, 'plastic_dash_dark') for i in range(7)]
    return m
def frame_corner():
    """Upper corner of that lining, y."""
    b = back_window(.05)[:, 1].max() + .060; s = back_ab(SIDE(c_seam(.05)[2:])[0]); s = s[s[:, 1] > .01]; s = s[np.argsort(s[:, 1])]; return float(Rev(BACK, .0225)(np.array([[np.interp(b, s[:, 1], s[:, 0]) - .058, b]]))[0][0, 1])
def window_frame():
    """Lining round the rear window, from the glass to headliner, pillar covers and shelf."""
    bw = ccw(back_window(.05)); cs, _ = SIDE(c_seam(.05)[2:]); s = back_ab(cs); s = s[s[:, 1] > .01]; s = s[np.argsort(s[:, 1])]; x = lambda t: np.interp(t, s[:, 1], s[:, 0]) - .058; a, b = bw[:, 1].min() - .030, bw[:, 1].max() + .060; t = np.linspace(a, b, 12); o = np.vstack([np.stack([x(t), t], 1), np.stack([-x(t), t], 1)[::-1]]); m = MB(); xs = np.linspace(-x(a), x(a), 14)[1:-1]; xt = np.linspace(x(b), -x(b), 14)[1:-1]
    o = np.vstack([np.stack([xs, 0 * xs + a], 1), np.stack([x(t), t], 1), np.stack([xt, 0 * xt + b], 1), np.stack([-x(t), t], 1)[::-1]]); panel(m, Rev(BACK, .024), o, [(offset2(bw, .007), edge(gap=0, r=.004, fold=.013))], cell=.06, e=edge(gap=0, r=.004, fold=.010), mat='plastic_trim')
    if DOORS == 4:          # strip in the corner between this lining and the pillar cover, right and left
        q = MB(); p = Rev(BACK, .0225)(np.stack([x(t) - .006, t], 1))[0]; z = np.linspace(RM.z(.905) + .012, p[:, 2].max() - .004, 11); p = np.stack([np.interp(z, p[:, 2], p[:, j]) for j in range(3)], 1); r = Rev(SIDE, .0625)(np.stack([BACK_IN()(z) + .010, z], 1))[0]; r = np.stack([np.interp(z, r[:, 2], r[:, j]) for j in range(3)], 1)
        sheet(q, rows(r, lerp(r, p, .5) + V(.003, -.003, 0), p), V(-1, 1, 0), 0, 'plastic_trim', 60); m.join(q); m.join(q.mirrored())
    return m
BACK_IN = lambda: (lambda c: (lambda z: np.interp(z, c[:, 1], c[:, 0]) + .030))((lambda c: c[np.argsort(c[:, 1])])(c_seam(.03)))          # rear edge of the pillar cover, y at height z
