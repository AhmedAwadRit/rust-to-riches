"""Wheels, brakes, suspension, steering, exhaust, tank and lines. Right side is modelled, left is mirrored."""
from pico_shape import *
from kit import *
CF, CR = V(TRACK_F, YF, WZ), V(TRACK_R, YR, WZ)       # wheel centers, right
FACE_X = .035                                          # wheel mounting face, outboard of the wheel center
WX = np.array([[0, 0, 1, 0], [0, 1, 0, 0], [-1, 0, 0, 0], [0, 0, 0, 1.]])           # lathe axis z -> outboard x, for things built around the wheel center
def wm(c, x=0): M = WX.copy(); M[:3, 3] = A(c) + V(x, 0, 0); return M
def arc_pts(c, r, a0, a1, n): t = np.linspace(a0, a1, n); return np.stack([c[0] + r * np.cos(t), c[1] + r * np.sin(t)], 1)

# ---------------------------------------------------------------- wheel, built around its center, outboard = +x
def tire():
    m = MB(); R = WR; n = 48; W2 = .0775
    # sidewalls: from the bead over the bulge to the shoulder
    sw = lambda s: [(.1660, s * .0560), (.1710, s * .0622), (.1815, s * .0674), (.1910, s * .0740), (.2080, s * .0777), (.2285, s * .0757), (.2430, s * .0700), (.2600, s * .0615)]
    p = A(sw(1)); u = arclen(p); k = u / u[-1]
    for s in (1, -1):
        q = A(sw(s)); q = q if s > 0 else q[::-1]; g = MB(); lathe(g, q[::-1], n, wm((0, 0, 0)), 'tire_sidewall', ang=45); x = g.p[0]; c = x['P'][x['F'][0]]
        if np.cross(c[1] - c[0], c[2] - c[0])[0] * s < 0: g.flip()
        r = np.hypot(x['P'][:, 1], x['P'][:, 2]); a = -np.arctan2(x['P'][:, 2], x['P'][:, 1]) / (2 * np.pi)
        for y in g.p:
            uu = a[y['F']]; uu = np.where(uu < uu[:, :1] - .5, uu + 1, np.where(uu > uu[:, :1] + .5, uu - 1, uu)); y['UV'] = np.stack([uu * 2 * s, (r[y['F']] - .166) / .094], 2)
        m.join(g)
    # middle ribs with four grooves round the tire
    crown = lambda x: R - .0045 * (np.abs(x) / .058) ** 2.4; gd = .0072; gx = [.0345, .0118]; prof = []
    def groove(c, w=.0032): return [(crown(c - w), c - w), (R - gd, c - w * .55), (R - gd, c + w * .55), (crown(c + w), c + w)]
    prof = [(R - gd, -.0345 + .0020), (crown(.0345 - .0034), -.0345 + .0034)] + groove(-.0118) + groove(.0118) + [(crown(.0345 - .0034), .0345 - .0034), (R - gd, .0345 - .0020)]
    lathe(m, prof, 56, wm((0, 0, 0)), 'tire_tread', ang=30)
    x = m.p[-1]; c = x['P'][x['F'][0]]
    # shoulder blocks, cut by slanted grooves
    N = 36; pit = 2 * np.pi / N; gw = .0050 / R
    for s in (1, -1):
        xs = A([.0325, .0345, .0350, .0455, .0560, .0618]); rs = A([R - gd, R - gd, crown(.036), crown(.0455), crown(.056) - .0003, .2605]); G = []
        for i in range(N):
            for da, deep in ((0, 1), (gw * .18, 0), (pit - gw * 1.0, 0), (pit - gw * .82, 1)):
                a = i * pit + da + (xs - .0345) * 2.4 * s; r = np.where((np.arange(6) >= 2) & (deep == 1), np.minimum(rs, R - gd * .82), rs); r = np.where(np.arange(6) == 5, .2605 - (.0012 if deep else 0), r); G.append(np.stack([s * xs, r * np.cos(a), r * np.sin(a)], 1))
        g = MB(); grid(g, A(G), cu=True, mat='tire_tread', ang=32); x = g.p[0]; k = 2 * 5 + 2; c = x['P'][x['F'][k]]
        if np.cross(c[1] - c[0], c[2] - c[0]) @ (c.mean(0) * V(0, 1, 1)) < 0: g.flip()
        m.join(g)
    for q in m.p:                                      # ribs face out as well
        if q['mat'] == 'tire_tread':
            c = q['P'][q['F']].mean(1); f = q['P'][q['F']]; nn = np.cross(f[:, 1] - f[:, 0], f[:, 2] - f[:, 0]); d = (nn * c * V(0, 1, 1)).sum(1)
            if np.sum(d) < 0: q['F'] = q['F'][:, ::-1]; q['UV'] = q['UV'][:, ::-1]
    return m
def tire_spare():
    """Narrow spare, simple; it lies in the well under the board."""
    m = MB(); p = [(.166, -.052), (.176, -.058), (.200, -.064), (.226, -.060), (.244, -.052), (.2505, -.045), (.2505, -.018), (.2460, -.016), (.2460, -.012), (.2505, -.010), (.2505, .010), (.2460, .012), (.2460, .016), (.2505, .018), (.2505, .045), (.244, .052), (.226, .060), (.200, .064), (.176, .058), (.166, .052)]; lathe(m, p, 36, wm((0, 0, 0)), 'tire_tread', ang=32); fixo(m, 0, 0); return m
def rim():
    """Pressed steel wheel, 13 x 4.5, eight holes, four bolts on 98 mm."""
    m = MB(); mat = 'steel_wheel'; n = 40
    o = [(.1385, .010), (.1405, .022), (.1565, .032), (.1590, .050), (.1660, .0575), (.1735, .0595), (.1738, .0625), (.1700, .0637), (.1595, .0580), (.1548, .0500), (.1525, .0345), (.1380, .0260), (.1380, -.004), (.1485, -.015), (.1502, -.050), (.1600, -.0590), (.1715, -.0637), (.1738, -.0610), (.1690, -.0575), (.1585, -.0520), (.1560, -.012), (.1405, -.002)]
    g = MB(); lathe(g, o, n, wm((0, 0, 0)), mat, closed=True, ang=40); q = g.p[0]; f = q['P'][q['F']]; c = f.mean(1); nn = np.cross(f[:, 1] - f[:, 0], f[:, 2] - f[:, 0]); i = np.argmax(c[:, 0])
    if nn[i][0] < 0: g.flip()
    m.join(g)
    # disc: unrolled annulus with holes
    h = Spline([(.028, .0405), (.036, .0405), (.060, .0405), (.0665, .0420), (.0760, .0505), (.0850, .0525), (.0950, .0500), (.1100, .0400), (.1240, .0315), (.1340, .0270), (.1385, .0215)]); Rm = .10; L = 2 * np.pi * Rm
    for s, off in ((1, 0), (-1, -.0032)):
        fn = lambda ab, off=off: np.stack([h(ab[:, 1]) + off, ab[:, 1] * np.cos(ab[:, 0] / Rm), ab[:, 1] * np.sin(ab[:, 0] / Rm)], 1); ch = Func(fn, 1); _, N = ch(np.array([[.1, .05]])); ch.sign = s if N[0][0] > 0 else -s
        k = 40; u = np.linspace(0, L, k + 1); outer = [(np.stack([u, u * 0 + .0290], 1), BUTT), (np.stack([u * 0 + L, np.linspace(.0290, .1385, k + 1)], 1)[::12], BUTT), (np.stack([u[::-1], u * 0 + .1385], 1), BUTT), (np.stack([u * 0, np.linspace(.1385, .0290, k + 1)], 1)[::12], BUTT)]
        holes = [([tuple(p) for p in np.stack([(i + .5) * L / 8 + .0150 * np.cos(t) * Rm / .108, .1085 + .0125 * np.sin(t)], 1)], edge(gap=0, r=.0016, fold=.0022 if s > 0 else 0, seg=2 if s > 0 else 0)) for i in range(8) for t in [np.arange(12) / 12 * 2 * np.pi]]
        g = MB(); panel(g, ch, outer, holes, us=u[1:-1] if s > 0 else u[2:-1:4], vs=[.036, .049, .060, .0665, .071, .076, .085, .095, .1235, .131] if s > 0 else [.045, .066, .076, .095, .131], cell=.012, mat=mat, clear=.2); m.join(g)
    # bolt seats
    for i in range(4): a = i * np.pi / 2 + np.pi / 4; lathe(m, [(.0135, .0004), (.0125, .0012), (.0085, .0000)], 14, wm((0, .049 * np.cos(a), .049 * np.sin(a)), .0405), mat, ang=20)
    # weight and valve
    rbox(m, (0, 0, 0), (.0045, .026, .010), .0015, 1, xf((.0625, .1700 * np.cos(.6), .1700 * np.sin(.6)), (1, 0, 0), (0, 0, 1)) @ xf((0, 0, .001), (0, 0, 1)) @ xf((0, 0, 0), (0, 1, 0)), 'steel_zinc')
    a = -1.15; tube(m, [(.036, .140 * np.cos(a), .140 * np.sin(a)), (.050, .137 * np.cos(a), .137 * np.sin(a)), (.068, .134 * np.cos(a), .134 * np.sin(a))], [.0052, .0042, .0034], 8, 'rubber'); return m
def wheelcap():
    m = MB(); lathe(m, [(.0305, .0405), (.0310, .0440), (.0285, .0500), (.0225, .0528), (.0212, .0522), (0, .0522)][::1], 28, wm((0, 0, 0)), 'plastic_black', ang=30); fixout(m, V(1, 0, 0)); f = MB(); p = A([(-.0095, -.0165), (-.0040, -.0165), (-.0040, -.0025), (.0070, -.0025), (.0060, .0030), (-.0040, .0030), (-.0040, .0110), (.0115, .0110), (.0105, .0165), (-.0095, .0165)]) * .8
    plate(m, p, .0012, (), xf((.0521, 0, 0), (1, 0, 0), (0, 1, 0)), .0003, 'steel_wheel', False); return m
def fixout(m, d):
    q = m.p[-1]; f = q['P'][q['F']]; nn = np.cross(f[:, 1] - f[:, 0], f[:, 2] - f[:, 0]); 
    if nn.sum(0) @ d < 0: q['F'] = q['F'][:, ::-1]; q['UV'] = q['UV'][:, ::-1]
def solid(m, prof, n, M, mat, ang=38):
    """Lathe of a closed ring profile, turned so faces point away from the profile's middle."""
    g = MB(); lathe(g, prof, n, M, mat, closed=True, ang=ang); q = g.p[0]; p = A(prof); c = p.mean(0); Mi = np.linalg.inv(M); L = app(Mi, q['P']); f = L[q['F']]; nn = np.cross(f[:, 1] - f[:, 0], f[:, 2] - f[:, 0]); fc = f.mean(1); r = np.hypot(fc[:, 0], fc[:, 1]); a = np.arctan2(fc[:, 1], fc[:, 0]); d = np.stack([np.cos(a) * (r - c[0]), np.sin(a) * (r - c[0]), fc[:, 2] - c[1]], 1)
    if (nn * d).sum() < 0: g.flip()
    m.join(g); return m

# ---------------------------------------------------------------- brakes and hubs
def disc():
    m = MB(); t = .0107; x0 = -.0055                  # friction ring, x relative to wheel center
    solid(m, [(.0700, x0 - .0002), (.1130, x0 - .0002), (.1135, x0 + .0004), (.1135, x0 + t - .0004), (.1130, x0 + t), (.0740, x0 + t), (.0715, x0 + t + .003), (.0700, FACE_X - .004), (.0680, FACE_X), (.0300, FACE_X), (.0300, FACE_X - .006), (.0630, FACE_X - .006), (.0640, FACE_X - .009), (.0650, x0 + .002)], 56, wm((0, 0, 0)), 'cast_iron', 30)
    for q in m.p:                                      # the swept faces are bright
        r = np.hypot(q['P'][:, 1], q['P'][:, 2])[q['F']]; k = (r.min(1) > .0735) & (r.max(1) < .1133)
        if k.any(): b = dict(q, F=q['F'][k], UV=q['UV'][k], mat='steel_disc'); q['F'] = q['F'][~k]; q['UV'] = q['UV'][~k]; m.p.append(b); break
    for a in (np.pi / 2, -np.pi / 2): pass
    return m
def caliper():
    """Single piston floating caliper behind the axle (toward the rear), relative to wheel center; disc plane x = 0."""
    m = MB(); mid = math.pi - .35; ci = 'cast_iron'; M = np.eye(4); c, s = math.cos(mid), math.sin(mid); M[:3, :3] = np.stack([V(1, 0, 0), V(0, c, s), V(0, -s, c)], 1)   # local: x across, y radial, z along the rim
    def seg(r0, r1, h, x0, x1, bev=.004):
        o = rpoly([(r0, -h, .010), (r1, -h * .92, .016), (r1 + .003, 0, .05), (r1, h * .92, .016), (r0, h, .010)], .02, arc=4); T = M @ np.array([[0, 0, 1, x0], [1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 0, 1.]]); plate(m, o, x1 - x0, (), T, bev, ci)
    seg(.080, .127, .050, -.049, -.022); seg(.084, .127, .046, .0175, .0275); seg(.1175, .1290, .042, -.030, .022, .003)
    B = M @ xf((-.046, .096, 0), (-1, 0, 0)); solid(m, [(.0, -.002), (.026, -.002), (.0265, .010), (.0245, .013), (.006, .0145), (0, .0145)][::1], 24, B, ci) if False else lathe(m, [(.0275, -.004), (.0268, .010), (.0240, .013), (.006, .0145), (0, .0145)], 24, B, ci)
    for z in (-.052, .052): tube(m, app(M, [(-.052, .093, z), (-.010, .093, z)]), .0075, 10, 'steel_zinc'); lathe(m, [(.0085, 0), (.0085, .010), (.0070, .012), (.0085, .014), (.0070, .016), (.0065, .018)], 10, M @ xf((-.026, .093, z), (1, 0, 0)), 'rubber')
    rbox(m, (-.034, .088, 0), (.010, .030, .134), .004, 2, M, ci)
    lathe(m, [(.0045, 0), (.0045, .006), (.003, .007), (.003, .013), (.0042, .014), (.0042, .017), (0, .0175)], 8, M @ xf((-.040, .124, .012), (0, 1, 0)), 'steel_zinc'); return m, M
def pads(M):
    m = MB()
    for s, x in ((1, .0052), (-1, -.0055)):
        o = rpoly([(.0765, -.040, .006), (.1105, -.037, .006), (.1125, 0, .1), (.1105, .037, .006), (.0765, .040, .006)], .02); T = M @ np.array([[0, 0, 1, 0], [1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 0, 1.]])
        a, b = (x, x + .0085) if s > 0 else (x - .0085, x); T1 = T.copy(); T1[:3, 3] += V(a, 0, 0); plate(m, o, b - a, (), T1, .0012, 'pad_lining'); T2 = T.copy(); T2[:3, 3] += V(b if s > 0 else a - .0045, 0, 0); plate(m, offset2(ccw(o), -.002), .0045, (), T2, .0008, 'steel_black')
    return m
def hub_front():
    """Upright with bearing and wheel flange, relative to wheel center."""
    m = MB(); ci = 'cast_iron'; solid(m, [(.0, FACE_X - .0165), (.060, FACE_X - .0165), (.0625, FACE_X - .015), (.0625, FACE_X - .0075), (.060, FACE_X - .0062), (.0, FACE_X - .0062)], 32, wm((0, 0, 0)), 'steel_bare') if False else lathe(m, [(.0, FACE_X - .017), (.060, FACE_X - .017), (.0625, FACE_X - .015), (.0625, FACE_X - .0075), (.060, FACE_X - .0062), (.0292, FACE_X - .0062), (.0288, FACE_X + .006), (.0275, FACE_X + .0072), (.021, FACE_X + .0072), (.020, FACE_X + .002), (0, FACE_X + .002)], 32, wm((0, 0, 0)), 'steel_bare')
    lathe(m, [(.0105, 0), (.0105, .017), (.009, .019), (0, .019)], 12, wm((0, 0, 0), FACE_X), 'steel_bare')
    lathe(m, [(.030, -.052), (.043, -.050), (.045, -.030), (.043, -.010), (.036, .004), (.036, FACE_X - .017)], 28, wm((0, 0, 0)), ci)
    # arms of the upright: up to the strut, down to the ball joint, back to the steering arm
    sweep(m, smooth_path([(-.030, 0, .030), (-.052, -.004, .065), (-.082, -.006, .092), (-.093, -.006, .135)], n=8), rpoly([(-.026, -.012, .006), (.026, -.012, .006), (.026, .012, .006), (-.026, .012, .006)], .1, arc=3), V(0, 1, 0), mat=ci, scale=np.linspace(1.15, .85, 8))
    sweep(m, smooth_path([(-.030, 0, -.028), (-.030, 0, -.060), (-.026, 0, -.092)], n=6), rpoly([(-.022, -.012, .006), (.022, -.012, .006), (.022, .012, .006), (-.022, .012, .006)], .1, arc=3), V(0, 1, 0), mat=ci, scale=np.linspace(1.1, .7, 6)); lathe(m, [(.015, -.012), (.017, -.008), (.017, .008), (.015, .012), (0, .012)], 16, xf((-.026, 0, -.098), (0, 0, 1)), ci); lathe(m, [(0, -.012), (.015, -.012)], 16, xf((-.026, 0, -.098), (0, 0, 1)), ci)
    sweep(m, smooth_path([(-.032, -.030, .010), (-.048, -.080, .018), (-.060, -.122, .024)], n=7), rpoly([(-.013, -.008, .004), (.013, -.008, .004), (.013, .008, .004), (-.013, .008, .004)], .1, arc=2), V(0, 0, 1), mat=ci, scale=np.linspace(1.3, .9, 7))
    # splash shield behind the disc
    sh = MB(); a0, a1 = math.pi + .55, math.pi * 3 - .95; t = np.linspace(a0, a1, 36); G = np.stack([np.stack([np.full(36, x), r * np.cos(t), r * np.sin(t)], 1) for r, x in ((.044, -.022), (.060, -.018), (.105, -.016), (.116, -.0145), (.1175, -.006))]); grid(sh, G, mat='steel_black'); b = copyp(sh); b.flip(); m.join(sh); m.join(b); return m
def copyp(m): o = MB(); o.p = [dict(q) for q in m.p]; return o
def strut(top, bot):
    """Damper tube with lower seat, rod and top nut. top: under the body, bot: at the upright clamp."""
    m = MB(); d = unit(top - bot); L = np.linalg.norm(top - bot); M = xf(bot, d, (1, 0, 0)); b = 'steel_black'
    lathe(m, [(0, -.050), (.018, -.050), (.0225, -.046), (.0225, .195), (.0215, .199), (.0135, .201)], 20, M, b); lathe(m, [(.0055, .200), (.0055, L + .022)], 10, M, 'chrome')
    lathe(m, [(.0225, .1750), (.050, .1830), (.068, .1890), (.0695, .1955), (.0680, .1962), (.050, .1880), (.0228, .1810)], 28, M, b); fixl(m, M)
    lathe(m, [(.018, L - .105), (.021, L - .100), (.018, L - .090), (.023, L - .080), (.019, L - .068), (.024, L - .056), (.020, L - .044), (.026, L - .030), (.026, L - .018)], 16, M, 'rubber')
    lathe(m, [(.068, L - .030), (.0695, L - .024), (.066, L - .020), (.040, L - .012), (.030, L - .004), (.0, L - .004)], 28, M, b); lathe(m, [(0, L - .032), (.066, L - .031), (.068, L - .030)], 28, M, b)
    # clamp ears for two bolts
    for s in (-1, 1): plate(m, rpoly([(-.004, -.052, .008), (.036, -.052, .008), (.036, .030, .008), (-.004, .030, .008)], .1), .0045, [circle2((.022, -.032), .0055, 10), circle2((.022, .012), .0055, 10)], M @ np.array([[1, 0, 0, .016], [0, 0, -1, s * .0165 + .00225], [0, 1, 0, 0], [0, 0, 0, 1.]]), .0008, b)
    return m, M, L
def fixl(m, M): pass
def coil(M, r, z0, z1, turns, wire=.0062, mat='spring', n=None, r1=None, seg=16):
    m = MB(); n = n or int(turns * seg); t = np.linspace(0, 1, n + 1); a = t * turns * 2 * np.pi; e = np.clip(np.minimum(t, 1 - t) * turns / .9, 0, 1); f = np.interp(t, [0, .9 / turns, 1 - .9 / turns, 1], [0, .06, .94, 1]); rr = r if r1 is None else r + (r1 - r) * np.sin(t * np.pi)
    P = np.stack([rr * np.cos(a), rr * np.sin(a), z0 + (z1 - z0) * f], 1); return tube(m, app(M, P), wire, 6, mat)
def bush(m, M, r=.017, l=.034, mat='rubber'):
    """Rubber bushing in a steel eye, axis z, centered."""
    solid(m, [(r + .0035, -l * .42), (r + .0035, l * .42), (r, l * .42), (r, -l * .42)], 18, M, 'steel_black'); solid(m, [(.0085, -l * .46), (r * .7, -l * .5), (r, -l * .42), (r, l * .42), (r * .7, l * .5), (.0085, l * .46)], 18, M, mat); solid(m, [(.0055, -l * .52), (.0085, -l * .52), (.0085, l * .52), (.0055, l * .52)], 12, M, 'steel_zinc')
def arm_front(bj, p1, p2):
    """Pressed steel lower arm from the ball joint to two body pivots."""
    m = MB(); b = 'steel_black'; o = rpoly([(bj[0] + .012, bj[1] - .020, .012), (bj[0] + .012, bj[1] + .020, .012), (p1[0] + .05, p1[1] + .026, .06), (p1[0] + .012, p1[1] + .022, .010), (p1[0] + .012, p1[1] - .022, .010), (.452, 1.140, .03), (p2[0] + .012, p2[1] + .022, .010), (p2[0] + .012, p2[1] - .022, .010), (p2[0] + .06, p2[1] - .018, .05)], .03)
    z = lambda ab: p1[2] + (bj[2] + .016 - p1[2]) * np.clip((ab[:, 0] - p1[0]) / (bj[0] - p1[0]), 0, 1); ch = Func(lambda ab: np.stack([ab[:, 0], ab[:, 1], z(ab)], 1), 1); holes = [circle2((.500, 1.165), .015, 14)]
    panel(m, ch, o, holes, cell=.035, e=edge(gap=0, r=.004, fold=.018, hem=0), mat=b); q = MB(); panel(q, ch.shifted if False else Func(lambda ab: np.stack([ab[:, 0], ab[:, 1], z(ab) - .0025], 1), -1), offset2(ccw(A(o)), .003), [circle2((.500, 1.165), .016, 14)], cell=.05, e=BUTT, mat=b); m.join(q); L = ccw(A(o)); R0 = offset2(L, .003); g = MB(); P0, _ = ch(R0); grid(g, np.stack([P0 - V(0, 0, .022), P0 - V(0, 0, .0025)]), cv=True, mat=b); f = g.p[0]; x = f['P'][f['F']]; nn = np.cross(x[:, 1] - x[:, 0], x[:, 2] - x[:, 0]); c = A([*L.mean(0), 0])
    if (nn * (c - x.mean(1))).sum() < 0: g.flip()
    m.join(g)
    for p in (p1, p2): bush(m, xf(p, (0, 1, 0)), .0165, .040)
    lathe(m, [(0, -.020), (.016, -.020), (.0185, -.014), (.0185, .004), (.014, .010), (.0085, .012)], 18, xf(bj, (0, 0, 1)), 'cast_iron'); lathe(m, [(.0150, .006), (.0170, .012), (.0125, .018), (.0090, .022)], 14, xf(bj, (0, 0, 1)), 'rubber'); return m
def drum():
    m = MB(); solid(m, [(.0280, FACE_X - .006), (.0280, FACE_X), (.0660, FACE_X), (.0690, FACE_X - .002), (.0860, FACE_X - .005), (.0935, FACE_X - .010), (.0950, FACE_X - .016), (.0950, FACE_X - .040), (.0985, FACE_X - .042), (.0985, FACE_X - .049), (.0905, FACE_X - .049), (.0905, FACE_X - .013), (.0660, FACE_X - .007)], 44, wm((0, 0, 0)), 'cast_iron', 32)
    return m
def shoes():
    """Shoes, springs, wheel cylinder and back plate: what you see with the drum off."""
    m = MB(); x = FACE_X - .046; lathe(m, [(.018, x - .004), (.050, x - .004), (.060, x), (.092, x), (.0960, x + .003), (.0965, x + .006)], 36, wm((0, 0, 0)), 'steel_black'); fixout(m, V(1, 0, 0)); b = MB(); lathe(b, [(.018, x - .0055), (.050, x - .0055), (.060, x - .0015), (.0935, x - .0015), (.0980, x + .002)], 36, wm((0, 0, 0)), 'steel_black'); fixout(b, V(-1, 0, 0)); m.join(b)
    for s in (0, math.pi):
        a = np.linspace(-1.05, 1.05, 14) + s
        for r0, r1, x0, x1, mt in ((.0835, .0885, x + .008, x + .034, 'pad_lining'), (.0815, .0835, x + .007, x + .035, 'steel_black'), (.052, .0815, x + .019, x + .0225, 'steel_black')):
            sec = [(r0, x0), (r1, x0), (r1, x1), (r0, x1)]; G = np.stack([np.stack([np.full(14, q[1]), q[0] * np.cos(a), q[0] * np.sin(a)], 1) for q in sec], 1); g = MB(); grid(g, G, cv=True, mat=mt); f = g.p[0]; y = f['P'][f['F']]; nn = np.cross(y[:, 1] - y[:, 0], y[:, 2] - y[:, 0]); rad = y.mean(1) * V(0, 1, 1); 
            if (nn * (y.mean(1) - G.reshape(14, 4, 3).mean(1)[np.clip((f['F'][:, 0] // 4), 0, 13)])).sum() < 0: g.flip()
            m.join(g); cap(m, G[0], unit(G[0].mean(0) - G[1].mean(0)), mt); cap(m, G[-1], unit(G[-1].mean(0) - G[-2].mean(0)), mt)
    rbox(m, (x + .018, 0, .066), (.022, .050, .020), .005, 2, None, 'cast_iron'); 
    for s in (-1, 1): lathe(m, [(.0075, 0), (.0085, .004), (.006, .010), (0, .010)], 10, xf((x + .018, s * .025, .066), (0, s, 0)), 'rubber')
    rbox(m, (x + .014, 0, -.066), (.016, .030, .018), .003, 1, None, 'steel_bare')
    for z, r in ((.050, .0042), (-.048, .0042)): P = xf((x + .028, -.052, z), (0, 1, 0)); m.join(coil(P, r, .012, .092, 9, .0009, 'steel_zinc', seg=7)); tube(m, [(x + .028, -.056, z), (x + .028, -.040, z)], .0009, 5, 'steel_zinc'); tube(m, [(x + .028, .056, z), (x + .028, .040, z)], .0009, 5, 'steel_zinc')
    return m
def hub_rear():
    m = MB(); lathe(m, [(0, -.070), (.026, -.070), (.030, -.066), (.030, -.030), (.022, -.026), (.022, FACE_X - .020), (.060, FACE_X - .017), (.0610, FACE_X - .016), (.0610, FACE_X - .0085), (.060, FACE_X - .0075), (.0276, FACE_X - .0070), (.0272, FACE_X + .006), (.0258, FACE_X + .0072), (.021, FACE_X + .0072), (.020, FACE_X + .002), (.0100, FACE_X + .002), (.0100, FACE_X + .017), (.0085, FACE_X + .019), (0, FACE_X + .019)], 28, wm((0, 0, 0)), 'steel_bare'); return m
def bellows(r0, r1, L, n): 
    p = [(r0 * .92, 0), (r0, .003)]
    for i in range(n): a = lerp(r0, r1, (i + .5) / n); z = .006 + (L - .012) * i / n; d = (L - .012) / n; p += [(a * 1.10, z + d * .35), (a * .80, z + d * .85)]
    return p + [(r1 * 1.02, L - .003), (r1 * .95, L)]
def driveshaft(x0, c):
    """From the gearbox side at x0 to the hub, right side."""
    m = MB(); y, z = c[1], c[2]; X = lambda x: xf((x, y, z), (1, 0, 0)); xo = c[0] - .052; lathe(m, [(0, 0), (.034, 0), (.037, .003), (.037, .034), (.034, .038)], 24, X(x0), 'steel_bare'); lathe(m, bellows(.036, .0145, .070, 4), 20, X(x0 + .036), 'rubber'); lathe(m, [(.0118, 0), (.0118, xo - .11 - x0 - .10)], 14, X(x0 + .10), 'steel_bare'); lathe(m, bellows(.040, .0145, .076, 5)[::-1], 20, xf((xo - .036, y, z), (-1, 0, 0)), 'rubber'); fixo(m, y, z)
    lathe(m, [(.038, 0), (.043, .004), (.044, .034), (.030, .042), (0, .042)], 24, X(xo - .038), 'steel_bare')
    for x, r in ((x0 + .040, .0385), (x0 + .101, .0160), (xo - .042, .0430), (xo - .108, .0160)): solid(m, [(r - .001, -.004), (r + .001, -.004), (r + .001, .004), (r - .001, .004)], 18, X(x), 'steel_zinc')
    return m
def fixo(m, y, z):
    for q in m.p:
        f = q['P'][q['F']]; nn = np.cross(f[:, 1] - f[:, 0], f[:, 2] - f[:, 0]); c = f.mean(1) - V(0, y, z); c[:, 0] = 0
        if (nn * c).sum() < 0: q['F'] = q['F'][:, ::-1]; q['UV'] = q['UV'][:, ::-1]
# ---------------------------------------------------------------- steering
RACK = V(0, .925, .335)
def rack():
    m = MB(); y, z = RACK[1:]; X = lambda x: xf((x, y, z), (1, 0, 0)); lathe(m, [(0, 0), (.019, 0), (.021, .003), (.021, .117), (.025, .122), (.025, .197), (.021, .202), (.021, .597), (.019, .60), (0, .60)], 20, X(-.30), 'alloy_cast'); M = xf((-.13, y + .004, z + .005), (0, -.45, .9)); lathe(m, [(.027, 0), (.029, .012), (.029, .045), (.020, .050), (.020, .060), (.010, .062), (.010, .095), (0, .096)], 18, M, 'alloy_cast')
    for s in (-1, 1): lathe(m, bellows(.023, .010, .12, 8), 18, xf((s * .295, y, z), (s, 0, 0)), 'rubber'); solid(m, [(.0225, -.003), (.0250, -.003), (.0250, .003), (.0225, .003)], 16, X(s * .30), 'steel_zinc'); solid(m, [(.027, -.018), (.033, -.018), (.033, .018), (.027, .018)], 18, X(s * .215), 'rubber'); rbox(m, (s * .215, y - .004, z - .024), (.034, .070, .012), .003, 1, None, 'steel_black')
    fixo(m, y, z) if False else None; return m
def tie_rod(end):
    m = MB(); a = V(.405, RACK[1], RACK[2]); d = unit(end - a); L = np.linalg.norm(end - a); M = xf(a, d); lathe(m, [(.0065, 0), (.0065, L - .070), (.0085, L - .069), (.0085, L - .030), (.0065, L - .028)], 12, M, 'steel_bare'); hexhead(m, M @ xf((0, 0, L - .078)), .019, .008, 'steel_zinc', False); E = xf(end, (0, 0, 1)); lathe(m, [(0, -.017), (.012, -.017), (.0155, -.012), (.0155, .006), (.011, .010)], 16, E, 'steel_black'); lathe(m, [(.013, .006), (.0145, .011), (.010, .017), (.007, .019)], 12, E, 'rubber'); lathe(m, [(.006, .018), (.006, .046), (0, .047)], 10, E, 'steel_bare'); tube(m, [end - d * .035, end - d * .008], [.0085, .0110], 10, 'steel_black'); return m
def subframe():
    m = MB(); b = 'steel_black'; pr = rpoly([(-.034, -.020, .008), (.034, -.020, .008), (.034, .020, .008), (-.034, .020, .008)], .1, arc=3); P = smooth_path([(-.450, .955, .352), (-.430, .955, .272), (-.37, .955, .222), (-.15, .955, .208), (.15, .955, .208), (.37, .955, .222), (.430, .955, .272), (.450, .955, .352)], n=25); sweep(m, P, pr, V(0, 1, 0), mat=b)
    for s in (-1, 1): sweep(m, smooth_path([(s * .385, .960, .216), (s * .395, 1.08, .208), (s * .397, 1.27, .212), (s * .415, 1.37, .262), (s * .455, 1.39, .355)], n=17), rpoly([(-.022, -.016, .006), (.022, -.016, .006), (.022, .016, .006), (-.022, .016, .006)], .1, arc=2), V(0, 0, 1), mat=b)
    return m
def antiroll():
    m = MB(); H_ = [(.500, 1.165, .196), (.470, 1.10, .200), (.430, 1.00, .235), (.395, .905, .262), (.340, .888, .266), (.0, .888, .266)]; P = np.vstack([A(H_), A(H_)[:-1][::-1] * [-1, 1, 1]]); tube(m, smooth_path(P, n=61), .0092, 8, 'steel_black')
    for s in (-1, 1): rbox(m, (s * .285, .888, .266), (.026, .034, .032), .006, 2, None, 'rubber'); sweep(m, smooth_path([(s * .285, .915, .245), (s * .285, .912, .280), (s * .285, .888, .288), (s * .285, .864, .280), (s * .285, .861, .245)], n=9), [(-.011, -.001), (.011, -.001), (.011, .001), (-.011, .001)], V(1, 0, 0), mat='steel_zinc'); lathe(m, [(.010, -.020), (.013, -.014), (.013, .014), (.010, .020)], 12, xf((s * .500, 1.165, .196), (.3, .9, 0)), 'rubber')
    return m
# ---------------------------------------------------------------- rear axle
PIV = V(.480, -.790, .285)
def beam():
    m = MB(); b = 'steel_black'; pr = [(-.034, -.034), (-.030, -.034), (-.004, .026), (.004, .026), (.030, -.034), (.034, -.034), (.007, .031), (-.007, .031)]
    P = np.linspace(V(-.47, -.955, .275), V(.47, -.955, .275), 11); g = MB(); sweep(g, P, pr, V(0, 0, 1), mat=b, ang=30); m.join(g)
    for s in (-1, 1):
        f = V(s, 1, 1); q = smooth_path([PIV * f, V(.478, -.90, .278) * f, V(.480, -1.02, .272) * f, V(.505, -1.12, .270) * f, V(.560, -1.18, .2735) * f], n=15); tube(m, q, np.interp(np.linspace(0, 1, 15), [0, .2, .8, 1], [.019, .025, .026, .022]), 14, b); bush(m, xf(PIV * f, (1, 0, 0)), .022, .050)
        rbox(m, (s * .588, -1.18, .2735), (.010, .100, .100), .004, 2, None, b)
        solid(m, [(0.012, -.003), (.062, -.003), (.066, .003), (.0665, .012), (.0645, .012), (.060, .001), (.012, .001)], 26, xf((s * .405, -1.100, .240)), b); rbox(m, (s * .452, -1.095, .246), (.070, .080, .012), .004, 1, None, b)
        lathe(m, [(.009, 0), (.009, .022)], 10, xf((s * .548, -1.225, .215), (-s, 0, 0)), 'steel_bare') ; rbox(m, (s * .530, -1.215, .235), (.012, .046, .070), .004, 1, None, b)
    return m
SHOCK_LO, SHOCK_HI = V(.560, -1.232, .215), V(.548, -1.205, .598)
def shock():
    m = MB(); d = SHOCK_HI - SHOCK_LO; L = np.linalg.norm(d); M = xf(SHOCK_LO, d); bush(m, xf(SHOCK_LO, (1, 0, 0)), .013, .030); lathe(m, [(0, .014), (.018, .014), (.0205, .018), (.0205, .175), (.0245, .176), (.0245, .325), (.022, .330), (.010, .331)], 18, M, 'steel_black'); lathe(m, [(.0055, .33), (.0055, L + .030), (0, L + .031)], 8, M, 'chrome')
    lathe(m, [(.008, L - .022), (.018, L - .020), (.020, L - .010), (.016, L - .002), (.0, L - .002)], 14, M, 'rubber'); return m
# ---------------------------------------------------------------- exhaust, tank, lines
SEATS = {}                                             # fastener id: (seat, direction out of the hole), filled while parts are built
def clamp(m, p, d, r):
    M = xf(p, d); solid(m, [(r, -.008), (r + .0022, -.008), (r + .0022, .008), (r, .008)], 20, M, 'steel_zinc')
    x = M[:3, 0]; 
    for s in (-1, 1): tube(m, [p + x * (r + .004) + M[:3, 1] * s * -.0, p + x * (r + .004)], .001, 4, 'steel_zinc') if False else None
    rbox(m, (r + .008, 0, 0), (.014, .018, .015), .002, 1, M, 'steel_zinc'); q = M @ xf((r + .009, .009, 0), (0, 1, 0)); return q[:3, 3], q[:3, 2]
def hanger(m, p, top):
    """Rubber ring between a hook on the pipe and one on the floor."""
    c = (A(p) + A(top)) / 2; h = abs(top[2] - p[2]) / 2; t = np.arange(16) / 16 * 2 * np.pi; tube(m, np.stack([c[0] + 0 * t, c[1] + .013 * np.cos(t), c[2] + (h + .003) * np.sin(t)], 1), .0045, 6, 'rubber', closed=True)
EX = [V(.10, 1.424, .436), V(.10, 1.424, .360), V(.10, 1.424, .270), V(.10, 1.408, .200), V(.10, 1.345, .166), V(.098, 1.20, .164), V(.085, 1.00, .164), V(.04, .84, .190), V(0, .72, .226), V(0, .55, .232)]
def exhaust():
    o = {}; m = MB(); pf = smooth_path(EX, n=40); tube(m, pf, .0185, 14, 'exhaust_steel', caps=False); plate(m, rpoly([(-.049, -.012, .012), (0, -.032, .02), (.049, -.012, .012), (.049, .012, .012), (0, .032, .02), (-.049, .012, .012)], .1), .009, [circle2((0, 0), .0175, 16), circle2((-.036, 0), .0045, 8), circle2((.036, 0), .0045, 8)], xf(EX[0] - V(0, 0, .009)), .001, 'exhaust_steel'); solid(m, [(.0180, -.02), (.0215, -.02), (.0215, .028), (.0180, .028)], 18, xf(EX[-1] + V(0, .0, 0), (0, 1, 0)), 'exhaust_steel'); o['part_exhaust_front'] = (m, EX[0])
    m = MB(); q = [V(0, .57, .232), V(0, .20, .232), V(0, .18, .232)]; tube(m, resample(A([V(0, .575, .232), V(0, .165, .232)]), n=4), .0170, 14, 'exhaust_steel', caps=False)
    # middle box
    s = lambda k: (np.sign(np.cos(t)) * np.abs(np.cos(t)) ** .8 * k * .062, np.sign(np.sin(t)) * np.abs(np.sin(t)) ** .8 * k * .040); t = np.arange(24) / 24 * 2 * np.pi; ys = [(.170, .28), (.165, .60), (.155, .94), (.148, 1.02), (.143, 1.02), (.138, .97), (-.112, .97), (-.117, 1.02), (-.122, 1.02), (-.129, .94), (-.139, .60), (-.144, .28)]
    G = np.stack([np.stack([s(k)[0], 0 * t + y, .236 + s(k)[1]], 1) for y, k in ys], 1); g = MB(); grid(g, G, cu=True, mat='exhaust_steel', ang=34); f = g.p[0]; x = f['P'][f['F']]; nn = np.cross(x[:, 1] - x[:, 0], x[:, 2] - x[:, 0])
    if (nn * (x.mean(1) - V(0, 0, .236)) * V(1, 0, 1)).sum() < 0: g.flip()
    m.join(g); mid = smooth_path([V(0, -.140, .234), V(0, -.42, .232), V(.045, -.56, .236), V(.18, -.68, .240), V(.255, -.78, .246), V(.272, -.90, .335), V(.280, -.985, .355), V(.292, -1.10, .335), V(.305, -1.165, .300)], n=46); tube(m, mid, .0170, 12, 'exhaust_steel', caps=False); o['part_exhaust_mid'] = (m, V(0, .55, .232)); SEATS['exhaust_mid_1'] = clamp(m, V(0, .560, .232), V(0, 1, 0), .0215); tube(m, [V(-.03, -.05, .274), V(-.035, -.05, .290), V(-.03, -.066, .292)], .004, 6, 'exhaust_steel'); hanger(m, (-.032, -.062, .286), (-.032, -.062, .312))
    m = MB(); t = np.arange(28) / 28 * 2 * np.pi; C = V(.330, 0, .262); ys = [(-1.205, .15), (-1.215, .60), (-1.226, .95), (-1.234, 1.025), (-1.240, 1.025), (-1.246, .975), (-1.545, .975), (-1.551, 1.025), (-1.557, 1.025), (-1.565, .95), (-1.576, .60), (-1.586, .15)]; s = lambda k: (np.sign(np.cos(t)) * np.abs(np.cos(t)) ** .8 * k * .098, np.sign(np.sin(t)) * np.abs(np.sin(t)) ** .8 * k * .058)
    G = np.stack([np.stack([C[0] + s(k)[0], 0 * t + y, C[2] + s(k)[1]], 1) for y, k in ys], 1); g = MB(); grid(g, G, cu=True, mat='exhaust_steel', ang=34); f = g.p[0]; x = f['P'][f['F']]; nn = np.cross(x[:, 1] - x[:, 0], x[:, 2] - x[:, 0])
    if (nn * (x.mean(1) - C) * V(1, 0, 1)).sum() < 0: g.flip()
    m.join(g); tube(m, smooth_path([V(.302, -1.140, .312), V(.312, -1.185, .285), V(.315, -1.225, .272)], n=7), .0200, 14, 'exhaust_steel', caps=False); SEATS['exhaust_rear_1'] = clamp(m, V(.3035, -1.150, .306), unit(V(.01, -.045, -.027)), .0205)
    tp = smooth_path([V(.365, -1.575, .250), V(.378, -1.66, .238), V(.385, -1.765, .222), V(.386, -1.800, .214)], n=12); tube(m, tp, .0175, 14, 'exhaust_steel', caps=False); q = MB(); tube(q, tp[-4:], .0158, 14, 'soot', caps=False); q.flip(); m.join(q); T, _, _ = frames(tp); a = xf(tp[-1], T[-1]); g = MB(); lathe(g, [(.0175, 0), (.0158, 0)], 14, a, 'exhaust_steel'); m.join(g); cap(m, tp[-4] + (A(basis(T[-4]))[:, :1].T * 0) + np.stack([np.cos(t) * .0158, 0 * t, np.sin(t) * .0158], 1), T[-1], 'soot')
    for p in ((.29, -1.30, .320), (.29, -1.50, .320)): tube(m, [V(*p) + V(0, 0, -.006), V(*p) + V(0, 0, .010), V(*p) + V(0, -.018, .012)], .004, 6, 'exhaust_steel'); hanger(m, (p[0], p[1] - .012, p[2] + .010), (p[0], p[1] - .012, p[2] + .042))
    o['part_exhaust_rear'] = (m, V(.302, -1.140, .312)); return o, tp[-1], T[-1], dict(SEATS)
def tank():
    """Two pressed halves with a seam, held by straps, under the rear seat."""
    m = MB(); t = np.arange(40) / 40 * 2 * np.pi; k = 6; cx = np.sign(np.cos(t)) * np.abs(np.cos(t)) ** (2 / k); cy = np.sign(np.sin(t)) * np.abs(np.sin(t)) ** (2 / k); C = V(-.175, -.765, .262); L = [(-.066, 0), (-.066, .80), (-.062, .92), (-.050, .985), (-.006, 1.0), (-.003, 1.05), (.000, 1.05), (.003, 1.0), (.058, .985), (.070, .92), (.074, .78), (.074, 0)]
    G = np.stack([np.stack([C[0] + cx * .265 * (1 - (1 - s) * .6 if s > .5 else s), C[1] + cy * .115 * (1 - (1 - s) if s > .5 else s), 0 * t + C[2] + z], 1) for z, s in L], 1); grid(m, G, cu=True, mat='tank_steel', ang=40)
    f = m.p[0]; x = f['P'][f['F']]; nn = np.cross(x[:, 1] - x[:, 0], x[:, 2] - x[:, 0])
    if (nn * (x.mean(1) - C)).sum() < 0: m.flip()
    for dx in (-.14, .13): P = [(C[0] + dx, C[1] + y, C[2] + z) for y, z in ((.128, .070), (.121, -.045), (.108, -.0685), (0, -.0695), (-.108, -.0685), (-.121, -.045), (-.128, .070))]; sweep(m, resample(A(P), .03), [(-.013, -.0008), (.013, -.0008), (.013, .0012), (-.013, .0012)], V(1, 0, 0) if False else None, mat='steel_zinc') if False else sweep(m, A(P), [(-.0010, -.013), (.0010, -.013), (.0010, .013), (-.0010, .013)], V(1, 0, 0), mat='steel_zinc')
    lathe(m, [(.030, 0), (.030, .006), (.012, .008), (.012, .016), (0, .017)], 18, xf(C + V(.02, 0, .072)), 'steel_zinc'); lathe(m, [(.009, 0), (.009, .008), (0, .009)], 10, xf(C + V(-.20, .05, -.065), (0, 0, -1)), 'steel_zinc'); tube(m, smooth_path([C + V(.24, -.03, .04), V(.16, -.80, .33), V(.40, -.86, .40), V(.62, -1.05, .60), V(.665, -1.28, .735), V(.715, -1.355, .745)], n=30), .021, 10, 'rubber'); return m
def lines():
    """Brake, fuel and handbrake runs under the floor."""
    m = MB(); z = .187
    def run(x, y0, y1, r, mat, n=2): tube(m, [V(x, y0, z), V(x, y1, z)], r, 6, mat)
    P = lambda *p: smooth_path([V(*q) for q in p], ds=.035)
    tube(m, P((-.30, .80, .42), (-.30, .775, .30), (-.300, .70, .215), (-.300, .60, z), (-.300, .0, z), (-.300, -.50, z), (-.285, -.60, .200), (-.27, -.64, .32)), .0024, 5, 'brake_line'); tube(m, P((-.29, .80, .42), (-.29, .772, .30), (-.291, .70, .213), (-.291, .60, z), (-.291, .0, z), (-.291, -.50, z), (-.24, -.62, .30), (-.05, -.92, .392), (.0, -.96, .375)), .0024, 5, 'brake_line')
    tube(m, P((-.27, .80, .40), (-.27, .772, .30), (-.274, .70, .213), (-.274, .60, z), (-.274, -.50, z), (-.21, -.62, .30), (-.18, -.66, .335)), .0040, 6, 'fuel_line'); tube(m, P((-.262, .80, .40), (-.262, .772, .30), (-.264, .70, .213), (-.264, .60, z), (-.264, -.50, z), (-.20, -.62, .30), (-.15, -.66, .335)), .0032, 6, 'fuel_line')
    for y in (.52, .20, -.12, -.44): rbox(m, (-.282, y, z + .001), (.056, .012, .012), .003, 1, None, 'plastic_black')
    for s in (-1, 1): tube(m, P((s * .02, -.30, .285), (s * .06, -.52, .262), (s * .22, -.72, .345), (s * .36, -.88, .330), (s * .46, -1.05, .300), (s * .585, -1.10, .262), (s * .612, -1.15, .262)), .0052, 7, 'rubber'); tube(m, P((s * .02, -.955, .312), (s * .30, -.955, .312), (s * .45, -1.0, .305), (s * .55, -1.10, .300), (s * .605, -1.15, .325)), .0024, 5, 'brake_line'); tube(m, P((s * .47, 1.05, .42), (s * .50, 1.06, .40), (s * .545, 1.075, .37), (s * .590, 1.10, .345), (s * .622, 1.115, .322)), .0056, 7, 'rubber')
    rbox(m, (0, -.955, .312), (.030, .020, .016), .003, 1, None, 'brass'); return m
