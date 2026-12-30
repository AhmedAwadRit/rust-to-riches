"""Chassis of a car with the engine across and front-wheel drive: struts, arms, rack, driveshafts, twist beam, exhaust, tank, lines."""
from common_wheels import *
from car import *
from kit import *
def strut(top, bot):
    """Damper tube with lower seat, rod and top nut. top: under the body, bot: at the upright clamp."""
    m = MB(); d = unit(top - bot); L = np.linalg.norm(top - bot); M = xf(bot, d, (1, 0, 0)); b = 'steel_black'
    lathe(m, [(0, -.050), (.018, -.050), (.0225, -.046), (.0225, .195), (.0215, .199), (.0135, .201)], 20, M, b); lathe(m, [(.0055, .200), (.0055, L + .022)], 10, M, 'chrome')
    lathe(m, [(.0225, .1750), (.050, .1830), (.068, .1890), (.0695, .1955), (.0680, .1962), (.050, .1880), (.0228, .1810)], 28, M, b);
    lathe(m, [(.018, L - .105), (.021, L - .100), (.018, L - .090), (.023, L - .080), (.019, L - .068), (.024, L - .056), (.020, L - .044), (.026, L - .030), (.026, L - .018)], 16, M, 'rubber')
    lathe(m, [(.068, L - .030), (.0695, L - .024), (.066, L - .020), (.040, L - .012), (.030, L - .004), (.0, L - .004)], 28, M, b); lathe(m, [(0, L - .032), (.066, L - .031), (.068, L - .030)], 28, M, b)
    # clamp ears for two bolts
    for s in (-1, 1): plate(m, rpoly([(-.004, -.052, .008), (.036, -.052, .008), (.036, .030, .008), (-.004, .030, .008)], .1), .0045, [circle2((.022, -.032), .0055, 10), circle2((.022, .012), .0055, 10)], M @ np.array([[1, 0, 0, .016], [0, 0, -1, s * .0165 + .00225], [0, 1, 0, 0], [0, 0, 0, 1.]]), .0008, b)
    return m, M, L
def bush(m, M, r=.017, l=.034, mat='rubber'):
    """Rubber bushing in a steel eye, axis z, centered."""
    solid(m, [(r + .0035, -l * .42), (r + .0035, l * .42), (r, l * .42), (r, -l * .42)], 18, M, 'steel_black'); solid(m, [(.0085, -l * .46), (r * .7, -l * .5), (r, -l * .42), (r, l * .42), (r * .7, l * .5), (.0085, l * .46)], 18, M, mat); solid(m, [(.0055, -l * .52), (.0085, -l * .52), (.0085, l * .52), (.0055, l * .52)], 12, M, 'steel_zinc')
def arm_front(bj, p1, p2):
    """Pressed steel lower arm from the ball joint to two body pivots."""
    m = MB(); b = 'steel_black'; o = rpoly([(bj[0] + .012, bj[1] - .020, .012), (bj[0] + .012, bj[1] + .020, .012), (p1[0] + .05, p1[1] + .026, .06), (p1[0] + .012, p1[1] + .022, .010), (p1[0] + .012, p1[1] - .022, .010), (p1[0] + .054, bj[1] - .040, .03), (p2[0] + .012, p2[1] + .022, .010), (p2[0] + .012, p2[1] - .022, .010), (p2[0] + .06, p2[1] - .018, .05)], .03)
    z = lambda ab: p1[2] + (bj[2] + .016 - p1[2]) * np.clip((ab[:, 0] - p1[0]) / (bj[0] - p1[0]), 0, 1); ch = Func(lambda ab: np.stack([ab[:, 0], ab[:, 1], z(ab)], 1), 1); holes = [circle2((p1[0] + .102, bj[1] - .015), .015, 14)]
    panel(m, ch, o, holes, cell=.035, e=edge(gap=0, r=.004, fold=.018, hem=0), mat=b); q = MB(); panel(q, ch.shifted if False else Func(lambda ab: np.stack([ab[:, 0], ab[:, 1], z(ab) - .0025], 1), -1), offset2(ccw(A(o)), .003), [circle2((p1[0] + .102, bj[1] - .015), .016, 14)], cell=.05, e=BUTT, mat=b); m.join(q); L = ccw(A(o)); R0 = offset2(L, .003); g = MB(); P0, _ = ch(R0); grid(g, np.stack([P0 - V(0, 0, .022), P0 - V(0, 0, .0025)]), cv=True, mat=b); f = g.p[0]; x = f['P'][f['F']]; nn = np.cross(x[:, 1] - x[:, 0], x[:, 2] - x[:, 0]); c = A([*L.mean(0), 0])
    if (nn * (c - x.mean(1))).sum() < 0: g.flip()
    m.join(g)
    for p in (p1, p2): bush(m, xf(p, (0, 1, 0)), .0165, .040)
    lathe(m, [(0, -.020), (.016, -.020), (.0185, -.014), (.0185, .004), (.014, .010), (.0085, .012)], 18, xf(bj, (0, 0, 1)), 'cast_iron'); lathe(m, [(.0150, .006), (.0170, .012), (.0125, .018), (.0090, .022)], 14, xf(bj, (0, 0, 1)), 'rubber'); return m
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
RACK = V(0, .925, .335)
def rack(at=RACK, pin=-.13, up=(0, -.45, .9), feet=(-.215, .215)):
    """pin: x of the pinion, up: where its shaft points, feet: x of the two clamps."""
    m = MB(); y, z = at[1:]; d = pin + .13; X = lambda x: xf((x, y, z), (1, 0, 0)); lathe(m, [(0, 0), (.019, 0), (.021, .003), (.021, .117 + d), (.025, .122 + d), (.025, .197 + d), (.021, .202 + d), (.021, .597), (.019, .60), (0, .60)], 20, X(-.30), 'alloy_cast'); M = xf((pin, y + .004, z + .005), up); lathe(m, [(.027, 0), (.029, .012), (.029, .045), (.020, .050), (.020, .060), (.010, .062), (.010, .095), (0, .096)], 18, M, 'alloy_cast')
    for s, q in zip((-1, 1), feet): lathe(m, bellows(.023, .010, .12, 8), 18, xf((s * .295, y, z), (s, 0, 0)), 'rubber'); solid(m, [(.0225, -.003), (.0250, -.003), (.0250, .003), (.0225, .003)], 16, X(s * .30), 'steel_zinc'); solid(m, [(.027, -.018), (.033, -.018), (.033, .018), (.027, .018)], 18, X(q), 'rubber'); rbox(m, (q, y - .004, z - .024), (.034, .070, .012), .003, 1, None, 'steel_black')
    fixo(m, y, z) if False else None; return m
TIE = V(-.062, -.128, .010)                              # end of the tie rod, from the middle of the wheel
BRAKE_R = 'drum'
def shock_ends(): return UN.p(SHOCK_HI), UN.p(SHOCK_LO)
def tie_rod(end, a=None):
    m = MB(); a = UN.v(.405, RACK[1], RACK[2]) if a is None else a; d = unit(end - a); L = np.linalg.norm(end - a); M = xf(a, d); lathe(m, [(.0065, 0), (.0065, L - .070), (.0085, L - .069), (.0085, L - .030), (.0065, L - .028)], 12, M, 'steel_bare'); hexhead(m, M @ xf((0, 0, L - .078)), .019, .008, 'steel_zinc', False); E = xf(end, (0, 0, 1)); lathe(m, [(0, -.017), (.012, -.017), (.0155, -.012), (.0155, .006), (.011, .010)], 16, E, 'steel_black'); lathe(m, [(.013, .006), (.0145, .011), (.010, .017), (.007, .019)], 12, E, 'rubber'); lathe(m, [(.006, .018), (.006, .046), (0, .047)], 10, E, 'steel_bare'); tube(m, [end - d * .035, end - d * .008], [.0085, .0110], 10, 'steel_black'); return m
def subframe():
    m = MB(); b = 'steel_black'; pr = rpoly([(-.034, -.020, .008), (.034, -.020, .008), (.034, .020, .008), (-.034, .020, .008)], .1, arc=3); P = smooth_path([(-.450, .955, .352), (-.430, .955, .272), (-.37, .955, .222), (-.15, .955, .208), (.15, .955, .208), (.37, .955, .222), (.430, .955, .272), (.450, .955, .352)], n=25); sweep(m, P, pr, V(0, 1, 0), mat=b)
    for s in (-1, 1): sweep(m, smooth_path([(s * .385, .960, .216), (s * .395, 1.08, .208), (s * .397, 1.27, .212), (s * .415, 1.37, .262), (s * .455, 1.39, .355)], n=17), rpoly([(-.022, -.016, .006), (.022, -.016, .006), (.022, .016, .006), (-.022, .016, .006)], .1, arc=2), V(0, 0, 1), mat=b)
    return m
def antiroll():
    m = MB(); H_ = [(.500, 1.165, .196), (.470, 1.10, .200), (.430, 1.00, .235), (.395, .905, .262), (.340, .888, .266), (.0, .888, .266)]; P = np.vstack([A(H_), A(H_)[:-1][::-1] * [-1, 1, 1]]); tube(m, smooth_path(P, n=61), .0092, 8, 'steel_black')
    for s in (-1, 1): rbox(m, (s * .285, .888, .266), (.026, .034, .032), .006, 2, None, 'rubber'); sweep(m, smooth_path([(s * .285, .915, .245), (s * .285, .912, .280), (s * .285, .888, .288), (s * .285, .864, .280), (s * .285, .861, .245)], n=9), [(-.011, -.001), (.011, -.001), (.011, .001), (-.011, .001)], V(1, 0, 0), mat='steel_zinc'); lathe(m, [(.010, -.020), (.013, -.014), (.013, .014), (.010, .020)], 12, xf((s * .500, 1.165, .196), (.3, .9, 0)), 'rubber')
    return m
STEER = UN.v(-.14, .905, .42)                          # where the steering shaft from the cabin ends
PIV = V(.480, -.790, .285)
def pressed(o, z, holes=(), lip=.018, mat='steel_black'):
    """Pressed steel part seen from both sides: outline o in (x, y), height z(ab), the rim folded down."""
    m = MB(); P = lambda dz: (lambda ab: np.stack([ab[:, 0], ab[:, 1], z(ab) - dz], 1)); ch = Func(P(0), 1); panel(m, ch, o, [circle2(c, r, 14) for c, r in holes], cell=.035, e=edge(gap=0, r=.004, fold=lip, hem=0), mat=mat)
    q = MB(); L = ccw(A([p[:2] for p in o])); R0 = offset2(L, .003); panel(q, Func(P(.0025), -1), R0, [circle2(c, r + .001, 14) for c, r in holes], cell=.05, e=BUTT, mat=mat); m.join(q); g = MB(); P0, _ = ch(R0); grid(g, np.stack([P0 - V(0, 0, lip + .004), P0 - V(0, 0, .0025)]), cv=True, mat=mat); f = g.p[0]; x = f['P'][f['F']]; nn = np.cross(x[:, 1] - x[:, 0], x[:, 2] - x[:, 0]); c = V(*L.mean(0), 0)
    if (nn * (c - x.mean(1)) * V(1, 1, 0)).sum() < 0: g.flip()
    return m.join(g)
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
def tank(C=V(-.175, -.765, .262), hx=.265, hy=.115, fill=None):
    """Two pressed halves with a seam, held by straps. C: middle, hx and hy: half width and length, fill: path of the filler hose from the middle of the tank."""
    m = MB(); t = np.arange(40) / 40 * 2 * np.pi; k = 6; cx = np.sign(np.cos(t)) * np.abs(np.cos(t)) ** (2 / k); cy = np.sign(np.sin(t)) * np.abs(np.sin(t)) ** (2 / k); L = [(-.066, 0), (-.066, .80), (-.062, .92), (-.050, .985), (-.006, 1.0), (-.003, 1.05), (.000, 1.05), (.003, 1.0), (.058, .985), (.070, .92), (.074, .78), (.074, 0)]
    G = np.stack([np.stack([C[0] + cx * hx * (1 - (1 - s) * .6 if s > .5 else s), C[1] + cy * hy * (1 - (1 - s) if s > .5 else s), 0 * t + C[2] + z], 1) for z, s in L], 1); grid(m, G, cu=True, mat='tank_steel', ang=40)
    f = m.p[0]; x = f['P'][f['F']]; nn = np.cross(x[:, 1] - x[:, 0], x[:, 2] - x[:, 0])
    if (nn * (x.mean(1) - C)).sum() < 0: m.flip()
    for dx in (-.14, .13): P = [(C[0] + dx, C[1] + y, C[2] + z) for y, z in ((hy + .013, .070), (hy + .006, -.045), (hy - .007, -.0685), (0, -.0695), (.007 - hy, -.0685), (-.006 - hy, -.045), (-.013 - hy, .070))]; sweep(m, resample(A(P), .03), [(-.013, -.0008), (.013, -.0008), (.013, .0012), (-.013, .0012)], V(1, 0, 0) if False else None, mat='steel_zinc') if False else sweep(m, A(P), [(-.0010, -.013), (.0010, -.013), (.0010, .013), (-.0010, .013)], V(1, 0, 0), mat='steel_zinc')
    lathe(m, [(.030, 0), (.030, .006), (.012, .008), (.012, .016), (0, .017)], 18, xf(C + V(.02, 0, .072)), 'steel_zinc'); lathe(m, [(.009, 0), (.009, .008), (0, .009)], 10, xf(C + V(-.20, .05, -.065), (0, 0, -1)), 'steel_zinc'); tube(m, smooth_path([C + V(hx - .025, -.03, .04), *(fill or [V(.16, -.80, .33), V(.40, -.86, .40), V(.62, -1.05, .60), V(.665, -1.28, .735), V(.715, -1.355, .745)])], n=30), .021, 10, 'rubber'); return m
def lines():
    """Brake, fuel and handbrake runs under the floor."""
    m = MB(); z = .187
    def run(x, y0, y1, r, mat, n=2): tube(m, [V(x, y0, z), V(x, y1, z)], r, 6, mat)
    P = lambda *p: smooth_path([V(*q) for q in p], ds=.035)
    tube(m, P((-.30, .80, .42), (-.30, .775, .30), (-.300, .70, .215), (-.300, .60, z), (-.300, .0, z), (-.300, -.55, z), (-.290, -.615, .200), (-.27, -.665, .32)), .0024, 5, 'brake_line'); tube(m, P((-.29, .80, .42), (-.29, .772, .30), (-.291, .70, .213), (-.291, .60, z), (-.291, .0, z), (-.291, -.55, z), (-.275, -.610, .200), (-.24, -.660, .295), (-.05, -.92, .392), (.0, -.96, .375)), .0024, 5, 'brake_line')
    tube(m, P((-.27, .80, .40), (-.27, .772, .30), (-.274, .70, .213), (-.274, .60, z), (-.274, -.55, z), (-.250, -.610, .200), (-.21, -.660, .295), (-.18, -.70, .335)), .0040, 6, 'fuel_line'); tube(m, P((-.262, .80, .40), (-.262, .772, .30), (-.264, .70, .213), (-.264, .60, z), (-.264, -.55, z), (-.240, -.610, .200), (-.20, -.660, .295), (-.15, -.70, .335)), .0032, 6, 'fuel_line')
    for y in (.52, .20, -.12, -.44): rbox(m, (-.282, y, z + .001), (.056, .012, .012), .003, 1, None, 'plastic_black')
    for s in (-1, 1): tube(m, P((s * .02, -.30, .285), (s * .05, -.52, .256), (s * .075, -.60, .246), (s * .13, -.665, .285), (s * .22, -.74, .340), (s * .36, -.88, .330), (s * .46, -1.05, .300), (s * .585, -1.10, .262), (s * .612, -1.15, .262)), .0052, 7, 'rubber'); tube(m, P((s * .02, -.955, .312), (s * .30, -.955, .312), (s * .45, -1.0, .305), (s * .55, -1.10, .300), (s * .605, -1.15, .325)), .0024, 5, 'brake_line'); tube(m, P((s * .47, 1.05, .42), (s * .50, 1.06, .40), (s * .545, 1.075, .37), (s * .590, 1.10, .345), (s * .622, 1.115, .322)), .0056, 7, 'rubber')
    rbox(m, (0, -.955, .312), (.030, .020, .016), .003, 1, None, 'brass'); return m
