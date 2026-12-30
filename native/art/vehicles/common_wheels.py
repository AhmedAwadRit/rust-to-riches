"""Wheels, tires, brakes and hubs. Built around the wheel center, outboard = +x; the right side is modelled, the left is mirrored."""
from car import *
from kit import *
CF, CR = V(TRACK_F, YF, WZ), V(TRACK_R, YR, WZ)       # wheel centers, right
FACE_X = .035                                          # wheel mounting face, outboard of the wheel center
RIM = getattr(own('numbers'), 'RIM', 'steel'); PLAIN_CAP = RIM == 'steel' and not getattr(own('numbers'), 'CAP_BADGE', False)          # 'steel' pressed, 'cast' alloy; caps without or with the badge of the car
WX = np.array([[0, 0, 1, 0], [0, 1, 0, 0], [-1, 0, 0, 0], [0, 0, 0, 1.]])           # lathe axis z -> outboard x, for things built around the wheel center
def wm(c, x=0): M = WX.copy(); M[:3, 3] = A(c) + V(x, 0, 0); return M
def arc_pts(c, r, a0, a1, n): t = np.linspace(a0, a1, n); return np.stack([c[0] + r * np.cos(t), c[1] + r * np.sin(t)], 1)
def tire():
    m = MB(); R = .2735; n = 48; W2 = .0775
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
        k = 40; u = np.linspace(0, L, k + 1); rr = np.r_[.0290, [.036, .049, .060, .0665, .071, .076, .085, .095, .108, .1235, .131], .1385]; outer = [(np.stack([u, u * 0 + .0290], 1), BUTT), (np.stack([rr * 0 + L, rr], 1), BUTT), (np.stack([u[::-1], u * 0 + .1385], 1), BUTT), (np.stack([rr * 0, rr[::-1]], 1), BUTT)]
        holes = [([tuple(p) for p in np.stack([(i + .5) * L / 8 + .0150 * np.cos(t) * Rm / .108, .1085 + .0125 * np.sin(t)], 1)], edge(gap=0, r=.0016, fold=.0022 if s > 0 else 0, seg=2 if s > 0 else 0)) for i in range(8) for t in [np.arange(12) / 12 * 2 * np.pi]]
        g = MB(); panel(g, ch, outer, holes, us=u[1:-1] if s > 0 else u[2:-1:4], vs=[.036, .049, .060, .0665, .071, .076, .085, .095, .1235, .131] if s > 0 else [.045, .066, .076, .095, .131], cell=.012, mat=mat, clear=.2); m.join(g)
    # bolt seats
    for i in range(4): a = i * np.pi / 2 + np.pi / 4; lathe(m, [(.0135, .0004), (.0125, .0012), (.0085, .0000)], 14, wm((0, .049 * np.cos(a), .049 * np.sin(a)), .0405), mat, ang=20)
    # weight and valve
    rbox(m, (0, 0, 0), (.0045, .026, .010), .0015, 1, xf((.0625, .1700 * np.cos(.6), .1700 * np.sin(.6)), (1, 0, 0), (0, 0, 1)) @ xf((0, 0, .001), (0, 0, 1)) @ xf((0, 0, 0), (0, 1, 0)), 'steel_zinc')
    a = -1.15; tube(m, [(.036, .140 * np.cos(a), .140 * np.sin(a)), (.050, .137 * np.cos(a), .137 * np.sin(a)), (.068, .134 * np.cos(a), .134 * np.sin(a))], [.0052, .0042, .0034], 8, 'rubber'); return m
def rim_cast(n=getattr(own('numbers'), 'RIM_SLOTS', 11), mat='alloy_cast'):
    """Cast wheel: a dished face with n slanting slots. Same bolts and same places as rim(), which it borrows the barrel from."""
    m = MB(); o = [(.1375, .0165), (.1405, .0300), (.1560, .0390), (.1600, .0510), (.1660, .0585), (.1735, .0600), (.1738, .0628), (.1700, .0640), (.1595, .0590), (.1548, .0520), (.1520, .0365), (.1375, .0265), (.1375, -.004), (.1485, -.015), (.1502, -.050), (.1600, -.0590), (.1715, -.0637), (.1738, -.0610), (.1690, -.0575), (.1585, -.0520), (.1560, -.012), (.1405, -.002)]
    g = MB(); lathe(g, o, 44, wm((0, 0, 0)), mat, closed=True, ang=40); q = g.p[0]; f = q['P'][q['F']]; c = f.mean(1); nn = np.cross(f[:, 1] - f[:, 0], f[:, 2] - f[:, 0]); i = np.argmax(c[:, 0])
    if nn[i][0] < 0: g.flip()
    m.join(g); h = Spline([(.028, .0405), (.060, .0405), (.0655, .0425), (.0720, .0490), (.0800, .0520), (.0950, .0535), (.1100, .0520), (.1240, .0465), (.1330, .0395), (.1380, .0310)]); Rm = .10; L = 2 * np.pi * Rm; slant = .16
    for s, off in ((1, 0), (-1, -.0110)):
        fn = lambda ab, off=off: np.stack([h(ab[:, 1]) + off * sstep((ab[:, 1] - .064) / .010) - .0036 * (off < 0), ab[:, 1] * np.cos(ab[:, 0] / Rm), ab[:, 1] * np.sin(ab[:, 0] / Rm)], 1); ch = Func(fn, 1); _, N = ch(np.array([[.1, .05]])); ch.sign = s if N[0][0] > 0 else -s
        k = 44; u = np.linspace(0, L, k + 1); vs = [.036, .049, .060, .0655, .070, .075, .080, .0915, .103, .1145, .1255, .1290, .1335] if s > 0 else [.045, .066, .078, .131]; sm = np.r_[.0290, vs, .1380]; outer = [(np.stack([u, u * 0 + .0290], 1), BUTT), (np.stack([0 * sm + L, sm], 1), BUTT), (np.stack([u[::-1], u * 0 + .1380], 1), BUTT), (np.stack([0 * sm, sm[::-1]], 1), BUTT)]; hs = []
        for i in range(n):
            a = (i + .5) * L / n; w = lambda r: .0072 * r / .10 + .0006; P = [(a + (r - .103) * slant * 4 * .25 + sg * w(r) * Rm / r * 1.0, r) for r, sg in ((.0850, -1), (.0850, 1), (.1240, 1), (.1240, -1))]; hs.append((rpoly([(*p, .0040) for p in P], .02, arc=4), edge(gap=0, r=.0022, fold=.0095 if s > 0 else 0, seg=2 if s > 0 else 0)))
        g = MB(); panel(g, ch, outer, hs, us=u[1:-1] if s > 0 else u[2:-1:4], vs=vs, cell=.012, mat=mat, clear=.2); m.join(g)
    for i in range(4): a = i * np.pi / 2 + np.pi / 4; lathe(m, [(.0135, .0004), (.0125, .0012), (.0085, .0000)], 14, wm((0, .049 * np.cos(a), .049 * np.sin(a)), .0405), mat, ang=20)
    a = -1.15; tube(m, [(.040, .140 * np.cos(a), .140 * np.sin(a)), (.052, .137 * np.cos(a), .137 * np.sin(a)), (.070, .134 * np.cos(a), .134 * np.sin(a))], [.0052, .0042, .0034], 8, 'rubber'); return m
def cap_own():
    """Hub cap with the badge of the car."""
    m = MB(); lathe(m, [(.0305, .0405), (.0310, .0440), (.0285, .0500), (.0225, .0528), (.0212, .0522), (0, .0522)], 28, wm((0, 0, 0)), 'plastic_black', ang=30); fixout(m, V(1, 0, 0)); return m.join(own('trim').badge(xf((.0520, 0, 0), (1, 0, 0), (0, 1, 0)), .46))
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
def coil(M, r, z0, z1, turns, wire=.0062, mat='spring', n=None, r1=None, seg=16):
    m = MB(); n = n or int(turns * seg); t = np.linspace(0, 1, n + 1); a = t * turns * 2 * np.pi; e = np.clip(np.minimum(t, 1 - t) * turns / .9, 0, 1); f = np.interp(t, [0, .9 / turns, 1 - .9 / turns, 1], [0, .06, .94, 1]); rr = r if r1 is None else r + (r1 - r) * np.sin(t * np.pi)
    P = np.stack([rr * np.cos(a), rr * np.sin(a), z0 + (z1 - z0) * f], 1); return tube(m, app(M, P), wire, 6, mat)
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
def fixo(m, y, z):
    for q in m.p:
        f = q['P'][q['F']]; nn = np.cross(f[:, 1] - f[:, 0], f[:, 2] - f[:, 0]); c = f.mean(1) - V(0, y, z); c[:, 0] = 0
        if (nn * c).sum() < 0: q['F'] = q['F'][:, ::-1]; q['UV'] = q['UV'][:, ::-1]
def to_size(m, r0=.115, x0=.036):
    """Stretches wheel, cap and tire from the Pico's 155/70 R 13 to the size in the numbers file. The middle with its bolt circle stays as it is."""
    if (WR, RIM_R, TIRE_W) == (.2735, .1660, .155): return m
    fr = lambda r: np.interp(r, [0, r0, .166, .2735], [0, r0, RIM_R, WR]) + np.maximum(r - .2735, 0); fx = lambda x: np.sign(x) * (np.interp(np.abs(x), [0, x0, .0775], [0, x0, TIRE_W / 2]) + np.maximum(np.abs(x) - .0775, 0)); o = MB(); e = 1e-4
    for q in m.p:
        P = q['P']; r = np.hypot(P[:, 1], P[:, 2]) + 1e-12; k = fr(r) / r; N = q['N']
        if N is not None:
            c = P[q['F']]; rc = np.hypot(c[..., 1], c[..., 2]) + 1e-12; u = c[..., 1:] / rc[..., None]; nr = (N[..., 1:] * u).sum(-1); nt = N[..., 1:] - u * nr[..., None]; dr = (fr(rc + e) - fr(rc - e)) / (2 * e); dx = (fx(c[..., 0] + e) - fx(c[..., 0] - e)) / (2 * e)
            N = unit(np.concatenate([(N[..., 0] / dx)[..., None], u * (nr / dr)[..., None] + nt / (fr(rc) / rc)[..., None]], -1))
        o.p.append(dict(q, P=np.stack([fx(P[:, 0]), P[:, 1] * k, P[:, 2] * k], 1), N=N))
    return o
