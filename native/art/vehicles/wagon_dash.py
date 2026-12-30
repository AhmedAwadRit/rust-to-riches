"""Dashboard of the 240 Wagon: a plain square pad, everything straight ahead, nothing shiny."""
from common_dash import *
globals().update(Board(W=.744, STRIP=None, TURN=0, LIFT=.030).raised())
def load_area():
    """What a wagon has behind the back seat: a cassette with the rolled up cover, the load floor with rub strips, and the lining of both sides over the wheel housings. Own size. Returns cover, floor, right lining."""
    bk = lambda z: np.interp(z, RM.z(np.linspace(.3, .9, 9)), RM.y(-.995 - (np.linspace(.3, .9, 9) - .405) * .387)) - .006          # back of the bench
    xi = lambda y: lerp(WALL_R - .008, .618, sstep((-1.66 - y) / .28)); zf, zt, ze = .441, .728, -2.262; xs = lambda y, z: smooth_side(y, np.asarray(z, float) + 0 * y) - .060
    m = MB(); y = np.r_[np.linspace(float(bk(zf)) + .02, -1.60, 7), np.linspace(-1.66, -1.94, 8), np.linspace(-2.02, ze, 4)]; a = np.linspace(0, math.pi / 2, 5); r = .022; x = xi(y)
    G = [np.stack([x - .004, y, 0 * y + zf - .010], 1), np.stack([x, y, 0 * y + zf + .05], 1), np.stack([x, y, 0 * y + zt - r], 1)] + [np.stack([x + r - r * np.cos(t), y, 0 * y + zt - r + r * np.sin(t)], 1) for t in a[1:]] + [np.stack([xs(y, v), y, 0 * y + v], 1) for v in (zt + .004, .785, .842)]
    q = MB(); sheet(q, rows(*G), V(-1, 0, .8), 0, 'vinyl', 50); m.join(q)
    k = np.linspace(0, 1, 5); e = A([[g[-1] for g in G]])[0]; o = A([[g[-1, 0], g[-1, 2]] for g in G] + [[float(xs(A([ze]), zf)[0]), zf - .010]]); v, t = fill2(ccw(o)); q = MB().add(np.column_stack([v[:, 0], np.full(len(v), ze), v[:, 1]]), t, v[t], None, 'vinyl'); face(q.p[0], V(0, -1, 0)); m.join(q)          # end toward the hatch
    z = np.linspace(zf, .902, 9); yb = bk(z); q = MB(); sheet(q, np.stack([np.stack([lerp(RM.x(.484), xs(yb, z), j), yb, z], 1) for j in k]), V(0, -1, .3), 0, 'vinyl', 60); m.join(q)          # back of the seat's padded side
    y = np.linspace(YR2 - .004, float(bk(.902)), 4); q = MB(); sheet(q, np.stack([np.stack([lerp(RM.x(.484), xs(y, .902), j), y, 0 * y + .902], 1) for j in k]), V(0, 0, 1), 0, 'vinyl', 60); m.join(q)
    lathe(m, [(.018, 0), (.018, .003), (.014, .005), (.011, .003), (0, .003)], 16, xf((float(xi(A([-1.45]))[0]), -1.45, .60), (-1, 0, 0)), DB); M = xf((float(xi(A([-2.1]))[0]) - .0005, -2.10, .60), (-1, 0, 0), (0, 1, 0)); plate(m, rpoly([(-.10, -.07, .012), (.10, -.07, .012), (.10, .07, .012), (-.10, .07, .012)], .1), .004, (), M, .0015, 'vinyl'); rbox(m, (0, .052, .006), (.040, .010, .006), .002, 1, M, DB)          # lashing eye, lid of the tool box
    header(m, YR2 + .080, -2.150); over_window(m, YR2 + .100, -2.130, .075)
    h = ccw(hatch_loop(.05)); n = normals2(h); i = (h[:, 0] > .3) & (h[:, 1] > .60); p, n_ = HATCH(h[i] + n[i] * .0205); p = p - n_ * .058; p = p[np.argsort(p[:, 2])]; p = p[(np.r_[1, np.diff(p[:, 2])] > 1e-4)]; z = np.linspace(zt - .01, 1.352, 12); p = np.stack([np.interp(z, p[:, 2], p[:, j]) for j in range(3)], 1); y1 = back_in()(z) + .012; o = np.stack([smooth_side(y1, z) - .0625, y1, z], 1)
    q = MB(); sheet(q, rows(o, lerp(o, p, .5) + V(.004, -.004, 0), p), V(-1, 1, 0), 0, 'plastic_trim', 60); m.join(q)          # rear pillar, from the window molding to the frame of the hatch
    b = MB(); y = np.r_[float(bk(zf)) + .004, -1.45, -1.66, np.linspace(-1.72, -1.94, 5), ze - .055]; o = np.stack([xi(y) - .005, y], 1); plate(b, np.vstack([o, (o * V(-1, 1))[::-1]]), .008, (), xf((0, 0, zf - .011)), .003, CA)
    for x_ in np.linspace(-.42, .42, 7): rbox(b, (x_, (y[0] + y[-1]) / 2 - .01, zf - .002), (.014, y[0] - y[-1] - .13, .005), .002, 1, None, DB)
    c = MB(); yc = float(bk(.890)) - .046; w = float(xs(A([yc]), .885)[0]) - .006; rbox(c, (0, yc, .884), (2 * w - .05, .072, .070), .020, 3, None, 'vinyl'); [rbox(c, (sg * (w - .02), yc, .884), (.045, .078, .076), .018, 3, None, DB) for sg in (-1, 1)]; rbox(c, (0, yc - .037, .898), (2 * w - .16, .008, .006), .002, 1, None, 'black_void'); rbox(c, (0, yc - .044, .893), (2 * w - .18, .013, .026), .005, 2, None, DB); rbox(c, (0, yc - .050, .876), (.16, .006, .022), .0025, 2, None, 'vinyl')
    return c, b, m
def back_in():
    """Rear edge of the molding round the side window, y at height z: along the frame of the hatch."""
    P = HATCH(hatch_loop(.05))[0]; P = P[P[:, 0] > .3]; P = P[np.argsort(P[:, 2])]; return lambda z: np.interp(z, P[:, 2], P[:, 1]) + .054
