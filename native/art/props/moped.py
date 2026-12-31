"""The old moped that came with the garage: Fazzari Ronzino, 49 cc. Real size, front along +Y (in the game -Z, like the cars), leaning on its side stand.
   bash tools/bl.sh --factory-startup --python art/props/moped.py [-- <folder for a trial instead of assets/props>]
Uses the small modeling kit of the garage. Two meshes: moped_near and moped_far. Its look is in assets/props/moped*.tres, the lettering in moped_print.py."""
import sys, os; sys.dont_write_bytecode = True
ME = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [ME, os.environ.get('MOPED_KIT') or ME + '/../garage']
from kit import *; import kit; from moped_print import REG, W as PW, H as PH
P, C, K, A, ST, SE, CV, WO, PR, GL = ('moped_' + n for n in ('paint', 'chrome', 'rubber', 'alloy', 'steel', 'seat', 'canvas', 'wood', 'print', 'glass'))
YELLOW, CREAM, GRAY, OLIVE = '#b98d35', '#cfc4a6', '#8b8a84', '#6d6b4c'          # sun-bleached; the front fender came from another one and never got more than primer
LEAN, STEER, RAKE, RW = 8.0, 17.0, 25.0, .270                                    # degrees, degrees, degrees, wheel radius with tire
AF, AR = V((0, .575, RW)), V((0, -.525, RW)); FAR = False
YZ = M(((0, 0, 1, 0), (1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1)))                 # outlines drawn in (y, z), pushed out along x
FORK = T(0, AF.y - .0317, AF.z - .0148) @ R(RAKE, 0, 0)                          # its z runs up the steering axis; the axle sits 35 mm ahead of it
seg = lambda n: max(5, int(n * .32)) if FAR else n
def unseen(b):
    """Takes out faces that nobody can see from anywhere: ends of bars inside other parts, the inside of closed boxes. Glass hides nothing."""
    glass = b.mats.index(GL) if GL in b.mats else -1; tree = BVHTree.FromPolygons(b.v, [f for f, m in zip(b.f, b.fm) if m != glass]); rnd = np.random.default_rng(5); D = rnd.standard_normal((70, 3)); D = [V(d / np.linalg.norm(d)) for d in D]; keep = []
    for f in b.f:
        p = [b.v[i] for i in f]; c = sum(p, V()) / len(p); n = V()
        for i in range(1, len(p) - 1): n += (p[i] - p[0]).cross(p[i + 1] - p[0])
        if n.length < 1e-12: keep.append(False); continue
        n.normalize(); keep.append(any(tree.ray_cast(q + n * .0004, d if d.dot(n) > 0 else -d, 2.5)[0] is None for q in [c] + [c.lerp(x, .8) for x in p] for d in D))
    k = 0; uv, we, co, gr = [], [], [], []
    for f, on in zip(b.f, keep):
        if on:
            for a, o in ((uv, b.uv), (we, b.wear), (co, b.col), (gr, b.gr)): a += o[k:k + len(f)]
        k += len(f)
    gone = sum(len(f) - 2 for f, on in zip(b.f, keep) if not on); b.fm = [m for m, on in zip(b.fm, keep) if on]; b.f = [f for f, on in zip(b.f, keep) if on]; b.uv, b.wear, b.col, b.gr = uv, we, co, gr
    used = sorted({i for f in b.f for i in f}); new = {o: i for i, o in enumerate(used)}; b.v = [b.v[i] for i in used]; b.f = [[new[i] for i in f] for f in b.f]; print(b.name, 'unseen triangles taken out:', gone)
class Bd(B):
    """The kit's builder with a budget: at 25,000 triangles for everything, small things get no chamfers."""
    def box(s, size, at=(0, 0, 0), mat=ST, col=None, bev=.003, seg=1, rot=None, **k): super().box(size, at, mat, col, 0 if FAR or min(size) < .0045 or max(size) < .034 else bev, 1 if FAR else seg, rot, **k)
    def lathe(s, prof, at=(0, 0, 0), axis=(0, 0, 1), n=24, mat=ST, col=None, bev=.002, **k): super().lathe(prof, at, axis, n, mat, col, bev if max(q[0] for q in prof) > .056 and not FAR else 0, **k)
    def bolt(s, at, axis=(0, 0, 1), size=.013, mat=ST, col=None, washer=True, nut=False, m=None):
        if FAR: return
        r = size * .577; w = size * .14; k = T(*at) @ aim(axis); k = m @ k if m is not None else k; g = s.r.random()
        for r1, z0, z1, n in ([(size * .95, -.001, w, 9)] if washer else []) + [(r, w * .5, size * .70, 6)] + ([(size * .32, size * .6, size * 1.1, 6)] if nut else []):
            q = circle(1, n, g); s.raw([(x * r1, y * r1, z) for z in (z0, z1) for x, y in q], [[i, (i + 1) % n, n + (i + 1) % n, n + i] for i in range(n)] + [list(range(n, 2 * n))], [(x * r1, y * r1) for _ in range(4 * n) for x, y in [q[_ // 4]]] + [(x * r1, y * r1) for x, y in q], mat, col, [.0, .0, .8, .8] * n + [.3] * n, 0., k)
def fk(*p): return (FORK @ R(0, 0, STEER)) @ V(p)
def mirror(pts): return [V((-x, y, z)) for x, y, z in pts]
def pic(b, k, w, m, flip=False):
    """A piece of the printed picture, w wide, looking along +z of m."""
    if FAR and k not in ('plate', 'tail'): return
    x, y, pw, ph = REG[k]; h = w * ph / pw; u = [(x / PW, 1 - (y + ph) / PH), ((x + pw) / PW, 1 - (y + ph) / PH), ((x + pw) / PW, 1 - y / PH), (x / PW, 1 - y / PH)]
    b.raw([(-w / 2, -h / 2, 0), (w / 2, -h / 2, 0), (w / 2, h / 2, 0), (-w / 2, h / 2, 0)], [[0, 1, 2, 3]], u, PR, None, None, .12, m)
def look(at, x, z):
    """Frame at a place whose x and z point along the two directions."""
    x, z = V(x).normalized(), V(z).normalized(); y = z.cross(x).normalized(); x = y.cross(z); return M(((x.x, y.x, z.x, at[0]), (x.y, y.y, z.y, at[1]), (x.z, y.z, z.z, at[2]), (0, 0, 0, 1)))
def wheel(b, c, front):
    t = [(.2170, -.0190), (.2250, -.0270), (.2390, -.0300), (.2550, -.0252), (.2640, -.0165), (.2690, -.0055), (.2662, -.0035)]; t = t + [(r, -z) for r, z in t[::-1]]
    b.lathe(t if not FAR else [(.215, -.02), (.240, -.03), (.266, -.012), (.266, .012), (.240, .03), (.215, .02)], c, (1, 0, 0), seg(38), K, None, 0)
    b.lathe([(.2190, .0195), (.2095, .0170), (.2010, .0055), (.2010, -.0055), (.2095, -.0170), (.2190, -.0195)], c, (1, 0, 0), seg(38), C, None, 0)
    for i in range(12 if FAR else 32):
        s = 1 if i % 2 else -1; n = 12 if FAR else 32; a = TAU * i / n; k = .85 if i % 4 < 2 else -.85; q = a + k
        b.tube([V(c) + V((s * .030, .043 * math.cos(q), .043 * math.sin(q))), V(c) + V((s * .003, .204 * math.cos(a), .204 * math.sin(a)))], .0013 if not FAR else .0022, C, n=3, caps=False)
        if not FAR: b.tube([V(c) + V((s * .0045, .190 * math.cos(a + k * .06), .190 * math.sin(a + k * .06))), V(c) + V((s * .003, .204 * math.cos(a), .204 * math.sin(a)))], .0026, C, n=3, caps=False)
    b.lathe([(0, -.046), (.017, -.046), (.018, -.037), (.050, -.036), (.050, -.026), (.022, -.021), (.022, .021), (.050, .026), (.050, .031), (.018, .033), (.017, .046), (0, .046)], c, (1, 0, 0), seg(18), A, None, 0, grime=.15)
    if FAR: return
    sx = 1 if front else -1; b.lathe([(.049, 0), (.047, .006), (.020, .010), (.014, .010), (.014, .016), (0, .016)], V(c) + V((sx * .036, 0, 0)), (sx, 0, 0), 18, A, None, 0, grime=.25)      # brake plate with its lever
    b.box((.004, .012, .062), V(c) + V((sx * .055, -.012, .026)), ST, None, .001, rot=(24, 0, 0))
def fender(b, c, a0, a1, r, w, col, deep, nu):
    """Rolled sheet round a wheel from a0 to a1 degrees (0 ahead, 90 up); deep: how far the sides come down."""
    def f(u, v):
        a = rad(a0 + (a1 - a0) * u); k = 2 * v - 1; q = abs(k); x = w * (min(1, q / .66) if q < .66 else 1) * (1 if k > 0 else -1); d = .010 * min(1, q / .66) ** 2.4 + (deep * (q - .66) / .34 if q > .66 else 0)
        return V((x, 0, 0)) + V(c) + V((0, math.cos(a), math.sin(a))) * (r - d)
    b.sheet(f, seg(nu), 3 if FAR else 6, P, col, 0 if FAR else .0012, wear_edge=.9, grime=.05)
    if not FAR: [b.tube([f(i / nu, e) for i in range(nu + 1)], .0024, P, col, n=3, caps=False, wear=.7) for e in (0, 1)]          # the edge is rolled over a wire
def coil(b, p, q, r, wire, turns, mat, col=None):
    p, q = V(p), V(q); m = T(*p) @ aim(q - p); L = (q - p).length; e = 6 if r < .01 else 8; n = int(turns * e); b.tube([m @ V((r * math.cos(TAU * turns * i / n), r * math.sin(TAU * turns * i / n), L * i / n)) for i in range(n + 1)], wire, mat, col, n=3, caps=False)
def grip_ends(s): return V((s * .310, -.128, .772)), V((s * .200, -.080, .784))
def front(b):
    """Everything that turns with the bars. Built standing upright on the steering axis."""
    with b.at(FORK, R(0, 0, STEER)):
        ax = V((0, .035, 0)); wheel(b, ax, True); fender(b, ax, 28, 172, .292, .043, GRAY, .024, 18)
        for s in (-1, 1):
            leg = [(s * .066, .035, -.012), (s * .066, .035, .165)]; b.lathe([(0, 0), (.0135, 0), (.0150, .012), (.0150, .150), (.0175, .154), (.0175, .176), (.012, .178)], leg[0], (0, 0, 1), seg(14), A, None, .001, grime=.1)
            b.lathe([(.0165, 0)] + [(.0165 + (.0045 if i % 2 else 0), .007 + .0110 * i) for i in range(7)] + [(.0165, .086)], (s * .066, .035, .164), (0, 0, 1), seg(12), K, None, 0) if not FAR else b.cyl(.018, .09, (s * .066, .035, .21), n=5, mat=K, bev=0)
            b.cyl(.0135, .350, (s * .066, .035, .250), n=seg(14), mat=P, col=YELLOW, bev=0, base=True)
            if FAR: continue
            b.tube([(s * .066, .035, .02), (s * .0445, .035 + .266 * math.cos(rad(152)), .266 * math.sin(rad(152)))], .0032, ST, n=5); b.bolt((s * .084, .035, 0), (s, 0, 0), .013, C, nut=True)
        for z, h in ((.352, .020), (.578, .014)): b.poly([(-.030, -.022), (.030, -.022), (.084, .020), (.078, .050), (-.078, .050), (-.084, .020)], h, (0, 0, z), P if z < .5 else A, YELLOW if z < .5 else None, .003)
        b.cyl(.013, .085, (0, 0, .575), n=seg(14), mat=C, bev=.001, base=True)
        bar = [(.310, -.128, .772), (.200, -.080, .784), (.105, -.012, .764), (.048, .012, .680), (0, .012, .670)]; b.tube(fillet(bar + mirror(bar[-2::-1]), .045, 2 if FAR else 4), .0110, C, n=seg(10))
        b.box((.062, .036, .030), (0, .010, .668), A, None, .005, 2); 
        for s in (-1, 1):
            e, i = grip_ends(s); d = (e - i).normalized(); g = i + d * .006
            b.lathe([(.0125, -.002), (.0185, 0)] + [(.0162 + (.0016 if k % 2 else 0), .007 + .0118 * k) for k in range(9)] + [(.0190, .110), (.0190, .116), (.008, .121), (0, .121)] if not FAR else [(.016, 0), (.017, .118), (0, .12)], g, d, seg(11), K, '#ffffff', .0006)
            if FAR: continue
            pv = i - d * .030 + V((0, .018, -.004)); b.cyl(.0165, .026, i - d * .030, d, A, n=12, bev=0); b.box((.018, .034, .014), pv, A, None, .003, rot=(0, 0, s * 20)); b.tube(fillet([pv + V((0, .014, -.002)), pv + d * .035 + V((0, .040, -.008)), pv + d * .085 + V((0, .036, -.012)), pv + d * .138 + V((0, .034, -.016))], .02, 2), .0056, A, n=6, r_end=.0042); b.ball(.0072, pv + d * .139 + V((0, .034, -.016)), A, n=6)
            b.bolt(pv + V((0, .012, .007)), (0, 0, 1), .008, ST)
        # head lamp between the legs, speedometer in the top yoke
        o = R(-RAKE, 0, 0).to_3x3(); d = o @ V((0, 1, -.03)); c = V((0, .118, .492))
        b.lathe([(0, -.092), (.022, -.090), (.046, -.078), (.063, -.055), (.071, -.026), (.074, .004), (.0755, .006)], c, d, seg(24), P, YELLOW, 0); b.lathe([(.0745, -.004), (.0800, -.002), (.0815, .006), (.0790, .013), (.0725, .0145), (.0705, .010), (.0705, .002)], c, d, seg(24), C, None, 0)
        b.lathe([(.0708, .006), (.052, -.016), (.030, -.030), (.010, -.036), (0, -.036)], c, d, seg(20), C, '#f4f2ea', 0) if not FAR else b.lathe([(.073, .010), (0, .016)], c, d, 8, C, '#e8e6da', 0)
        if not FAR:
            b.ball(.0085, c + d * -.020, C, '#fff6e0', n=8); nl = 24; q = T(*c) @ aim(d)
            def lens(u, v): r = .0712 * v; a = TAU * u; x = r * math.cos(a); y = r * math.sin(a); return q @ V((x, y, .0085 + .013 * (1 - v * v) + .0007 * math.cos(x * 520)))
            b.sheet(lambda u, v: lens(1 - u, v), nl, 5, GL, None)
        for s in (-1, 1):
            if FAR: break
            b.box((.004, .092, .040), (s * .0775, .072, .497), P, YELLOW, .0012, rot=(-RAKE * .4, 0, 0)); b.bolt((s * .0795, .108, .493), (s, 0, 0), .013, C)
        m = V((0, .040, .622)); z = V((0, -.28, 1)).normalized(); b.lathe([(.020, -.030), (.034, -.022), (.0375, .006), (.0385, .008), (.0370, .013), (.0335, .0135), (.0332, .010)], m, z, seg(20), C, None, 0); pic(b, 'dial', .0676, look(m + z * .0102, (1, 0, 0), z))
        if not FAR: b.box((.050, .022, .034), (0, .038, .594), A, None, .003)
        # one mirror, on the left
        p = V((-.176, -.066, .784)); top = V((-.285, -.052, .955)); b.tube(fillet([p, p + V((-.004, .004, .050)), top + V((.030, .004, -.052)), top], .04, 3), .0044, C, n=seg(7)); n = (o @ V((.10, -1, .03))).normalized(); c = top + V((0, 0, .046))
        b.lathe([(0, -.013), (.030, -.011), (.049, -.003), (.0525, .003), (.0510, .006), (.0480, .0055)], c, n, seg(20), C, None, 0); b.lathe([(.0485, .004), (0, .0046)], c, n, seg(20), C, '#ffffff', 0, m=None)
def engine(b):
    ax = V((0, math.cos(rad(14)), math.sin(rad(14)))); o = V((0, .035, .292)); q = [(-.150, .262), (-.128, .240), (-.040, .222), (.020, .226), (.052, .252), (.050, .330), (.020, .350), (-.060, .352), (-.138, .322)]
    b.poly(q, .098, (0, 0, 0), A, None, .007, seg=1 if FAR else 2, m=YZ, grime=.18); b.cyl(.0335, .110, o + ax * .068, ax, ST, '#8d8a86', n=seg(18), bev=0)
    if FAR: b.box((.088, .074, .088), o + ax * .070, ST, '#b5b2ac', 0, rot=(14, 0, 0)); b.box((.080, .040, .080), o + ax * .128, A, None, 0, rot=(14, 0, 0))
    else:
        for i in range(8): b.poly(rrect(.092 - .001 * i, .090 - .001 * i, .016, 1), .0034, o + ax * (.020 + .0118 * i), ST, '#a9a6a0', 0, m=None, rot=(14 - 90, 0, 0), grime=.10)
        b.poly(rrect(.086, .084, .016, 2), .010, o + ax * .1155, A, None, .0015, rot=(14 - 90, 0, 0)); [b.box((.0034, .032, .072 - abs(i) * .006), o + ax * (.134 - abs(i) * .001) + V((i * .0125, 0, 0)), A, None, .0008, rot=(14, 0, 0)) for i in range(-3, 4)]
        [b.bolt(o + ax * .120 + V((x * .034, 0, 0)) + V((0, -math.sin(rad(14)), math.cos(rad(14)))) * y * .034, ax, .011, ST) for x in (-1, 1) for y in (-1, 1)]
        s = o + ax * .122 + V((0, 0, .030)); n = V((0, .52, .85)).normalized(); b.lathe([(.007, 0), (.007, .010), (.0052, .012), (.0052, .030), (.0040, .034)], s, n, 8, A, '#ffffff', 0); b.lathe([(.009, 0), (.0095, .018), (.0078, .036), (0, .038)], s + n * .022, n, 9, K, None, 0)
        b.tube(fillet([s + n * .052, s + n * .075, V((.022, .150, .455)), V((.026, .060, .442)), V((.030, -.020, .430))], .035, 3), .0034, K, n=5); b.box((.034, .046, .038), (.030, -.040, .428), ST, '#77746e', .004)       # to the coil under the frame
        # carburetor and its little filter on the right
        b.tube(fillet([(.018, .060, .335), (.058, .052, .342), (.066, .010, .342)], .02, 3), .0105, A, n=9); b.cyl(.0150, .040, (.066, .004, .342), (0, 1, 0), A, n=14, bev=.001); b.cyl(.0145, .030, (.066, .004, .318), n=14, mat=A, bev=.003); b.cyl(.0105, .030, (.066, .004, .366), n=12, mat=A, bev=.001)
        b.lathe([(.013, 0), (.0215, .003)] + [(.0220 - .0022 * (i % 2), .006 + .0045 * i) for i in range(7)] + [(.0215, .036), (.015, .041), (0, .042)], (.066, -.016, .342), (0, -1, 0), 14, ST, '#6f6c66', 0, grime=.2)
        b.tube(fillet([(.074, .006, .312), (.090, -.040, .330), (.060, -.180, .400), (.050, -.300, .540), (.045, -.380, .585)], .05, 3), .0036, K, '#d8cfae', n=5)                                              # fuel hose, once clear
        # generator cover on the right
        b.lathe([(.058, 0), (.058, .016), (.050, .024), (.030, .027), (.018, .022), (0, .022)], (.048, .000, .285), (1, 0, 0), 22, A, None, .002, grime=.12); [b.bolt((.0655, .000 + .046 * math.cos(a), .285 + .046 * math.sin(a)), (1, 0, 0), .008, ST, washer=False) for a in (.6, 2.7, 4.8)]; pic(b, 'maker', .046, look((.0758, .000, .285), (0, 1, 0), (1, 0, 0)))
        b.bolt((.02, -.05, .222), (0, 0, -1), .015, ST); b.bolt((-.02, .034, .352), (0, .3, 1), .014, ST)
    # exhaust: down from the cylinder, back along the right side
    e = o + ax * .058 - V((0, 0, .044)); b.tube(fillet([e, e + V((.006, .014, -.046)), V((.066, .080, .172)), V((.082, -.020, .158)), V((.086, -.110, .158))], .045, 2 if FAR else 4), .0115, ST, '#8f7d6c', n=seg(10))
    d = V((0, -1, .055)).normalized(); s = V((.086, -.095, .158)); b.lathe([(.0125, 0), (.018, .006), (.0305, .034), (.0310, .040), (.0310, .335), (.0300, .345), (.016, .372), (.0095, .376), (.0095, .428), (.0080, .428), (.0078, .380)], s, d, seg(18), ST, '#a08d7c', 0)
    if not FAR: b.torus(.0312, .0022, s + d * .20, d, ST, n=16, k=4); b.box((.004, .024, .110), s + d * .20 + V((-.010, 0, .070)), ST, None, .001); b.lathe([(.024, 0), (.024, .006), (.014, .006)], e + V((0, 0, .010)), (0, -.1, -1), 14, ST, None, .001)
def drive(b):
    # belt cover on the left, cream, with the name
    def hull(r0, r1, n=9):
        (y0, z0), (y1, z1) = (-.028, .287), (-.525, .270); a = math.atan2(z1 - z0, y1 - y0); L = math.hypot(y1 - y0, z1 - z0); k = math.acos((r0 - r1) / L); pt = lambda y, z, r, t: (y + r * math.cos(t), z + r * math.sin(t))
        return [pt(y0, z0, r0, a + k + (TAU - 2 * k) * i / n) for i in range(n + 1)] + [pt(y1, z1, r1, a - k + 2 * k * i / n) for i in range(n + 1)]
    n = 4 if FAR else 8; b.poly(hull(.074, .060, n), .034, (0, 0, -.0765), P, CREAM, .005, seg=1 if FAR else 2, m=YZ)
    face = -.0935
    if not FAR:
        b.poly(hull(.060, .046, n), .003, (0, 0, face - .0012), P, CREAM, .001, m=YZ); [b.box((.003, .0055, .034), (face - .0024, -.052 + .012 * i, .287), K, '#a8a8a8', .0006, rot=(-24, 0, 0)) for i in range(5)]
        [b.bolt((face - .001, y, z), (-1, 0, 0), .009, ST, washer=False) for y, z in ((.032, .287), (-.030, .347), (-.250, .333), (-.250, .222), (-.572, .270))]
    pic(b, 'name', .300, look((face - .0032, -.292, .278), (0, -1, 0), (-1, 0, 0)))
    # pedals; the chain on the right only starts the engine and brakes
    cy, cz = -.105, .286; al = rad(12); b.cyl(.0085, .216, (0, cy, cz), (1, 0, 0), C, n=seg(9), bev=0)
    for s in (1, -1):
        d = V((0, math.cos(al), math.sin(al))) * s; p = V((s * .108, cy, cz)); q = p + d * .128 + V((s * .010, 0, 0)); b.tube([p - d * .012, p + d * .03, q - d * .02, q + d * .010], .0085, C, n=seg(8), prof=[(1.15, .55), (-1.15, .55), (-1.15, -.55), (1.15, -.55)])
        c = q + V((s * .052, 0, 0)); b.cyl(.0055, .098, c - V((s * .002, 0, 0)), (1, 0, 0), ST, n=seg(8), bev=0)
        for k in (-1, 1): b.box((.082, .022, .024), c + V((0, k * .025, 0)), K, None, .004, 1)
        if not FAR: [b.box((.003, .072, .016), c + V((e * .044, 0, 0)), ST, None, .0006) for e in (-1, 1)]; [b.box((.078, .003, .0265), c + V((0, k * .025 + j, 0)), K, '#c8c8c8', 0) for k in (-1, 1) for j in (-.0065, .0065)]
    X = .068; F_, B_ = (cy, cz, .046), (AR.y, AR.z, .038)
    if FAR: b.box((.004, .42, .05), (X, -.315, .278), ST, None, 0); return
    for (y, z, r), hole in ((F_, .012), (B_, .020)):
        t = int(TAU * r / .0127); b.poly([((r - .003 + (.0045 if i % 2 else -.0025)) * math.cos(TAU * i / (2 * t)), (r - .003 + (.0045 if i % 2 else -.0025)) * math.sin(TAU * i / (2 * t))) for i in range(2 * t)], .003, (X, y, z), ST, None, 0, m=None, rot=(0, 90, 0))
    path = [V((X, F_[0] + F_[2] * math.cos(t), F_[1] + F_[2] * math.sin(t))) for t in np.linspace(-PI / 2, PI / 2, 9)] + [V((X, F_[0] + (B_[0] - F_[0]) * u, F_[1] + F_[2] + (B_[1] + B_[2] - F_[1] - F_[2]) * u)) for u in np.linspace(.03, .97, 12)] + [V((X, B_[0] + B_[2] * math.cos(t), B_[1] + B_[2] * math.sin(t))) for t in np.linspace(PI / 2, 3 * PI / 2, 9)]
    path += [V((X, B_[0] + (F_[0] - B_[0]) * u, B_[1] - B_[2] + (F_[1] - F_[2] - B_[1] + B_[2]) * u - .014 * math.sin(PI * u))) for u in np.linspace(.03, .97, 12)]; Ls = [0.]
    for i in range(len(path)): Ls.append(Ls[-1] + (path[(i + 1) % len(path)] - path[i]).length)
    nk = int(Ls[-1] / .0127) // 2 * 2; at = lambda s: next((path[i].lerp(path[(i + 1) % len(path)], (s - Ls[i]) / max(1e-9, Ls[i + 1] - Ls[i])) for i in range(len(path)) if Ls[i] <= s <= Ls[i + 1]), path[0])
    for i in range(nk):
        p, q = at(Ls[-1] * i / nk), at(Ls[-1] * (i + 1) / nk % Ls[-1]); w = .0072 if i % 2 else .0048; h = .0085 if i % 2 else .0075; b.tube([p.lerp(q, -.04), p.lerp(q, 1.04)], .5, ST, '#a89a88', prof=[(h, w), (-h, w), (-h, -w), (h, -w)], caps=False, grime=.3)
    b.sheet(lambda u, v: V((X + .010 + .007 * math.sin(PI * min(1, v * 1.5)), -.060 - .500 * u, cz + .040 + .017 * min(1, u * 6) - .012 * u + .020 - .045 * v ** 1.3)), 9, 4, P, CREAM, .001, wear_edge=.9); [b.box((.022, .012, .003), (X + .001, y, .334 if y > -.3 else .326), ST, None, .0006) for y in (-.13, -.48)]
def frame(b):
    d = V((0, -math.sin(rad(RAKE)), math.cos(rad(RAKE)))); a0 = V((0, AF.y - .0317, AF.z - .0148)); at = lambda s: a0 + d * s
    b.lathe([(.014, .366), (.0245, .366), (.0265, .372), (.0265, .386), (.0225, .390), (.0225, .546), (.0265, .550), (.0265, .562), (.0245, .568), (.014, .568)], a0, d, seg(16), P, YELLOW, 0)
    main = [at(.470), V((0, .205, .430)), V((0, -.105, .396)), V((0, -.232, .500)), V((0, -.284, .705))]; b.tube(fillet(main, .115, 2 if FAR else 5), .0230, P, YELLOW, n=seg(14), wear=.05)
    if not FAR:
        b.tube(fillet([at(.392), V((0, .222, .375)), V((0, .165, .372))], .05, 3), .0110, P, YELLOW, n=8); b.poly([(at(.40).y - .010, at(.40).z), (at(.50).y - .012, at(.50).z), (.262, .505), (.250, .440), (.262, .420)][::-1], .0035, (0, 0, 0), P, YELLOW, .001, m=YZ)
        for y in (.040, -.075): b.box((.052, .034, .040), (0, y, .362), ST, '#8a857c', .003); b.bolt((.028, y, .362), (1, 0, 0), .013, ST, nut=True)
        b.lathe([(.0245, 0), (.0275, .002), (.0275, .022), (.0245, .024)], V((0, -.280, .688)), (0, -.25, .97), 14, A, None, .001); b.bolt((0, -.316, .700), (0, -1, 0), .012, C)
    # swing arms, spring legs, rack
    for s in (-1, 1):
        b.tube(fillet([(s * .030, -.120, .372), (s * .054, -.190, .345), (s * .0545, -.525, .272)], .05, 4), .0115, P, YELLOW, n=seg(10)); lo, hi = V((s * .104, -.522, .292)), V((s * .101, -.428, .688))
        b.cyl(.0065, .055, (s * .080, -.525, .270), (1, 0, 0), ST, n=seg(10), bev=0)
        if FAR: b.tube([lo, hi], .016, C, n=5); continue
        b.lathe([(0, -.022), (.012, -.022), (.012, 0), (.021, .004), (.021, .012), (.0105, .014), (.0105, .20)], lo, hi - lo, 10, ST, '#bdb8ae', .001); b.lathe([(.007, .150), (.007, .300), (.0215, .302), (.0225, .330), (.0225, (hi - lo).length), (.014, (hi - lo).length + .012), (0, (hi - lo).length + .012)], lo, hi - lo, 12, P, YELLOW, .001)
        u = (hi - lo).normalized(); coil(b, lo + u * .014, lo + u * .300, .0185, .0036, 8, C); b.bolt(lo + V((s * .012, 0, -.022)), (s, 0, 0), .015, C, nut=True); b.bolt(hi + V((s * .010, 0, 0)), (s, 0, 0), .013, C)
    rail = [(-.092, -.300, .704), (-.092, -.812, .716), (.092, -.812, .716), (.092, -.300, .704)]; b.tube(fillet(rail, .045, 2 if FAR else 4), .0062, C, n=seg(7))
    for y in (-.345, -.430, -.560, -.690): b.tube([(-.092, y, .704 + (y + .3) * -.0234), (.092, y, .704 + (y + .3) * -.0234)], .0050, C, n=seg(6), caps=False)
    [b.tube([(s * .092, -.735, .712), (s * .092, -.560, .300)], .0050, ST, n=seg(6)) for s in (-1, 1)]; b.tube([(-.092, -.312, .704), (0, -.284, .690), (.092, -.312, .704)], .006, ST, n=seg(8))
    # tank between seat post and rack
    def tank(u, v):
        k = 2 * u - 1; s = max(0., 1 - abs(k) ** 7) ** .30; a = -TAU * v; c, q = math.cos(a), math.sin(a); f = lambda t: math.copysign(abs(t) ** .62, t); return V((.071 * s * f(c), -.462 - .147 * k, .640 + .052 * s * f(q)))
    b.sheet(tank, 6 if FAR else 14, 8 if FAR else 18, P, YELLOW); 
    if not FAR:
        b.sheet(lambda u, v: tank(.06 + .88 * u, .5 + (-.012 + .024 * v)) + V((-.0012 - .0016 * math.sin(PI * v), 0, 0)), 12, 2, P, YELLOW, wearf=lambda u, v: .8 if .2 < v < .8 else .1); b.sheet(lambda u, v: tank(.06 + .88 * u, (-.012 + .024 * v)) + V((.0012 + .0016 * math.sin(PI * v), 0, 0)), 12, 2, P, YELLOW, wearf=lambda u, v: .8 if .2 < v < .8 else .1)     # welded seam along the middle
        b.lathe([(.020, 0), (.024, .002), (.024, .012), (.020, .016), (0, .017)], (0, -.352, .690), (0, .12, 1), 14, C, None, 0); pic(b, 'sticker', .058, look((-.0722, -.420, .652), (0, -1, .12), (-1, 0, 0)))
        [b.box((.030, .012, .003), (s * .078, y, .694), ST, None, .0006) for s in (-1, 1) for y in (-.36, -.57)]
def rear(b):
    wheel(b, AR, False); fender(b, AR, 24, 196, .294, .047, YELLOW, .040, 24)
    c = V((0, -.800, .452)); t = V((0, -1, .22)).normalized()                                                          # lamp, plate
    b.box((.066, .050, .056), c + V((0, .012, 0)), K, '#d0d0d0', .008, 1 if FAR else 2, rot=(-12, 0, 0)); 
    if not FAR: b.lathe([(.0285, 0), (.0285, .006), (.022, .013), (0, .015)], c - V((0, .014, .003)), t, 16, C, None, 0)
    pic(b, 'tail', .050, look(c + t * .0325 + V((0, 0, .002)), (1, 0, 0), t))
    p = V((0, -.842, .345)); n = V((0, -1, .20)).normalized(); b.box((.156, .0022, .112), p, ST, '#c8c4ba', .0006, rot=(-11.3, 0, 0)); pic(b, 'plate', .150, look(p + n * .0018, (1, 0, 0), n)); 
    if not FAR: b.box((.030, .045, .003), (0, -.822, .392), ST, None, .0006, rot=(-20, 0, 0)); b.box((.024, .004, .052), (0, -.828, .378), ST, None, .0006, rot=(-11, 0, 0)); [pic(b, 'amber', .030, look(V((s * .0482, -.700, .500)), (0, -s, 0), (s, 0, .12))) for s in (-1, 1)]
def saddle(b):
    c = V((0, -.262, .800)); L = .275
    def top(u, v):
        s = 2 * u - 1; w = .026 + .084 * (1 / (1 + math.exp(-(-s - .05) * 5.2))); a = (2 * v - 1) * 1.0; q = abs(a); x = w * math.sin(a * PI / 2) ** 1 * (1 + .04 * math.sin(q * PI)); dz = -.054 * (1 - math.cos(a * PI / 2)) ** 1.5; e = abs(s) ** 8
        return c + V((x * (1 - .35 * e), s * L / 2, .012 * math.cos(s * 2.0) + .016 * max(0, -s) ** 2 + dz * (1 - .1 * e) - .040 * e - .006 * math.exp(-((s + .35) / .3) ** 2) * math.cos(a * PI / 2)))
    b.sheet(lambda u, v: top(u, 1 - v), 6 if FAR else 16, 4 if FAR else 12, SE, '#4b3426', 0 if FAR else .006, wearf=lambda u, v: .75 * math.exp(-((u - .30) / .20) ** 2) * (1 - abs(2 * v - 1)) + (.8 if v < .03 or v > .97 else 0))
    b.tube([(0, -.282, .690), (0, -.300, .772)], .0120, C, n=seg(12)); b.box((.100, .150, .003), (0, -.300, .764), ST, '#6a665e', .001)
    if FAR: return
    b.tube([top(u, 0) for u in np.linspace(.02, .98, 15)] + [top(.99, v) for v in np.linspace(.1, .9, 7)] + [top(u, 1) for u in np.linspace(.98, .02, 15)], .0032, SE, '#8a7a5c', n=4)           # piping
    for s in (-1, 1): coil(b, (s * .055, -.352, .722), (s * .058, -.360, .766), .0165, .0036, 4, C); b.tube(fillet([(s * .012, -.302, .770), (s * .020, -.225, .772), (s * .010, -.150, .786)], .02, 3), .0042, ST, n=6)
    b.tube([(-.070, -.352, .720), (.070, -.352, .720)], .0050, ST, n=8); b.box((.026, .110, .010), (0, -.312, .720), ST, None, .002)
    b.sheet(lambda u, v: top(.20 + .22 * u + .02 * v, .56 - .26 * v + .015 * math.sin(u * 9)) + V((0, 0, .0016)), 5, 4, CV, '#8f918f', wearf=lambda u, v: .5 if min(u, v, 1 - u, 1 - v) < .01 else 0)          # tape over a tear
def load(b):
    """The crate on the rack with a tool roll and a flask, tied down with a cord."""
    o = T(.006, -.585, .7235) @ R(-1.3, 0, 3); q = random.Random(12); Wd, Ln, H = .250, .335, .150
    with b.at(o):
        cw = lambda: q.choice(('#f2e3c4', '#e2cfaa', '#fff0d2', '#d8c39c'))
        if FAR: b.box((Wd, Ln, H), (0, 0, H / 2), WO, '#f2e3c4', 0); b.tube([(-.15, .02, .150), (.13, .05, .155)], .042, CV, OLIVE, n=6); return
        for i in range(4): b.box((Wd / 4 - .008, Ln - .004, .007), ((i - 1.5) * Wd / 4, 0, .0035), WO, cw(), .0012, wear=.7)
        for i in range(3):
            z = .022 + .0475 * i; hz = .040
            for s in (-1, 1): b.box((.007, Ln, hz), (s * (Wd / 2 + .0035), 0, z + hz / 2 - .015), WO, cw(), .0012, wear=.8, rot=(0, 0, q.uniform(-.4, .4))); b.box((Wd, .007, hz), (0, s * (Ln / 2 - .0035), z + hz / 2 - .015), WO, cw(), .0012, wear=.8)
        for x in (-1, 1):
            for y in (-1, 1): b.box((.018, .018, H - .010), (x * (Wd / 2 - .009), y * (Ln / 2 - .016), .007), WO, cw(), .0015, base=True)
            for z in (.022, .069, .117): [b.cyl(.0024, .0012, (x * (Wd / 2 + .0074), y * (Ln / 2 - .016), z + .005), (x, 0, 0), ST, n=4, bev=0) for y in (-1, 1)]
        for s in (-1, 1): [pic(b, k, w, look((s * (Wd / 2 + .0076), 0, z), (0, s, 0), (s, 0, 0))) for k, w, z in (('crate', .170, .0745), ('crate2', .170, .027))]
        # tool roll across the crate: rolled canvas, spiral at the ends, two straps
        p, d = V((.010, .085, .128)), V((1, .10, .05)).normalized(); m = T(*p) @ aim(d); half = .140
        def roll(u, v): a = TAU * v; r = .040 + .0022 * math.sin(a * 3 + u * 7) + .0016 * math.sin(u * 41) - .006 * max(0., math.exp(-((u - .27) / .035) ** 2), math.exp(-((u - .73) / .035) ** 2)); return m @ V((r * math.cos(a), r * math.sin(a), (u - .5) * 2 * half))
        b.sheet(lambda u, v: roll(v, u), 16, 18, CV, OLIVE)
        for e in (-1, 1):
            b.sheet(lambda u, v, e=e: m @ V(((.0405 * v) * math.cos(TAU * u * e), -(.0405 * v) * math.sin(TAU * u * e), e * (half - .004 - .010 * (.5 + .5 * math.cos(v * 13 - TAU * u))))), 13, 4, CV, OLIVE, grime=.12)
            b.tube([m @ V((.0372 * math.cos(a), .0372 * math.sin(a), e * .23 * 2 * half)) for a in np.linspace(0, TAU, 15)[:-1]], .0052, SE, '#6b4a30', n=4, closed=True, prof=[(.45, 1.9), (-.45, 1.9), (-.45, -1.9), (.45, -1.9)]); b.box((.020, .004, .016), m @ V((0, .043, e * .23 * 2 * half)), C, None, .001, rot=(20, 0, 0))
        for k, (l, r) in enumerate(((.026, .0062), (.034, .0050))): b.tube([m @ V((.010 - .016 * k, .012 * k - .004, half - .02)), m @ V((.012 - .018 * k, .014 * k - .004, half + l))], r, C, n=6)       # wrench handles look out
        b.lathe([(0, .0), (.034, .0), (.036, .004), (.036, .150), (.030, .160), (.024, .164)], (-.060, -.085, .012), (0.05, -.04, 1), 16, P, '#5b7466', 0); b.lathe([(.027, 0), (.028, .003), (.026, .038), (.022, .042), (0, .042)], V((-.060, -.085, .012)) + V((.05, -.04, 1)).normalized() * .160, (.05, -.04, 1), 14, C, None, 0)   # flask
        rg = lambda u, v: V((.045 + (u - .5) * .130, -.085 + (v - .5) * .130, .085 + .030 * math.sin(u * 7 + v * 3) * math.sin(v * 8 + 1) + .025 * math.sin(PI * u) * math.sin(PI * v))); b.sheet(rg, 9, 9, CV, '#9c5a48', soft=1)                              # rag
        for y in (.030, -.120):                                                                                      # cord over everything and round the rails
            side = Wd / 2 + .011; hi = .156 if y > 0 else .164; pts = [(side - .030, y, -.022), (side, y, -.004), (side, y, H - .012), (.075, y + .006, hi + (.018 if y > 0 else .0)), (-.075, y - .002, hi + (.008 if y > 0 else .046) * (1 if y > 0 else .3)), (-side, y, H - .012), (-side, y, -.004), (-side + .030, y, -.022)]; b.tube(fillet(pts, .02, 2), .0034, CV, '#c9bd98', n=4)
def stand(b):
    s = math.tan(rad(LEAN)); p, q = V((-.052, -.085, .232)), V((-.205, -.118, .205 * s)); b.tube(fillet([p, p + V((-.022, -.004, -.020)), q], .03, 2), .0085, ST, '#8f8a80', n=seg(10)); b.box((.030, .046, .006), q + V((0, 0, .003)), ST, '#8f8a80', .001, rot=(0, LEAN, 0))
    if FAR: return
    b.box((.012, .040, .046), (-.052, -.082, .236), ST, None, .003); b.bolt((-.060, -.085, .236), (-1, 0, 0), .014, ST, nut=True); coil(b, (-.066, -.060, .252), (-.105, -.090, .165), .0060, .0014, 8, C)
def cables(b):
    if FAR: return
    r = .0031; a0 = fk(0, 0, .50)
    lv = lambda s: fk(*(grip_ends(s)[1] - (grip_ends(s)[0] - grip_ends(s)[1]).normalized() * .040 + V((0, .040, -.006))))
    b.tube(fillet([lv(1), lv(1) + V((-.030, .055, .010)), fk(.074, .110, .620), fk(.090, .062, .440), fk(.090, .050, .220), fk(.064, .020, .060)], .05, 3), r, K, n=4)                                                                                   # front brake
    b.tube(fillet([lv(-1), lv(-1) + V((.030, .060, .004)), fk(-.060, .060, .590), V((-.034, .330, .640)), V((-.031, .200, .440)), V((-.030, -.060, .420)), V((-.040, -.180, .440)), V((-.066, -.330, .380)), V((-.075, -.500, .310))], .06, 3), r, K, n=4)        # rear brake
    b.tube(fillet([fk(.190, -.074, .768), fk(.120, .050, .740), fk(.050, .060, .590), V((.033, .330, .630)), V((.031, .215, .455)), V((.050, .080, .420)), V((.066, .004, .380))], .05, 3), r, K, n=4)                                                        # throttle
    b.tube(fillet([fk(.012, .040, .590), fk(.026, .075, .550), fk(-.078, .060, .420), fk(-.084, .050, .200), fk(-.064, .040, .030)], .04, 3), r, K, n=4)                                                                                                  # speedometer
    b.tube(fillet([fk(0, .040, .480), V((.020, .330, .665)), V((.024, .205, .454)), V((.024, -.080, .420)), V((.026, -.235, .520)), V((.050, -.300, .640))], .05, 3), .0028, K, '#e8e8e8', n=3)                                                           # wiring
    for p in ((0, .205, .433), (0, .020, .410)): b.tube([V(p) + V((.0262 * math.cos(a), 0, .0262 * math.sin(a))) for a in np.linspace(0, TAU, 13)[:-1]], .0032, K, n=3, closed=True)
    h = fk(0, .088, .392); b.lathe([(0, -.020), (.020, -.018), (.030, -.004), (.031, .004), (.027, .008), (.020, .005), (0, .009)], h, (R(0, 0, STEER) @ V((0, 1, .10))), 16, C, None, 0)                                                              # horn
def build(name, far):
    global FAR; FAR = far; b = Bd(name, seed=7)
    with b.at(R(0, -LEAN, 0)):
        for f in (rear, frame, engine, drive, front, saddle, load, stand, cables): f(b)
    # both tires on the ground: turned bars lift or sink the front a little, so pitch the whole thing by that much
    z = lambda c: min((p.z for p in b.v if abs(p.y - c) < .10 and abs(p.x) < .12), default=0); lo = (z(AF.y), z(AR.y)); k = T(0, AR.y, 0) @ R(-math.degrees(math.atan2(lo[0] - lo[1], AF.y - AR.y)), 0, 0) @ T(0, -AR.y, 0); b.v = [k @ p for p in b.v]; dz = z(AR.y) + .002; b.v = [p - V((0, 0, dz)) for p in b.v]
    b.v = [V((p.x + .09, p.y, max(p.z, 0.))) for p in b.v]                                                                    # tires give a little, nothing is below the ground; the middle of the leaning whole is the origin
    unseen(b)
    print(name, 'front', round(lo[0], 4), 'rear', round(lo[1], 4), 'size', [round(max(p[i] for p in b.v) - min(p[i] for p in b.v), 3) for i in range(3)], 'y', round(min(p.y for p in b.v), 3), round(max(p.y for p in b.v), 3), 'x', round(min(p.x for p in b.v), 3), round(max(p.x for p in b.v), 3)); return b
SHOWN = {P: (.95, .95, .95), C: (.40, .41, .42), K: (.13, .13, .13), A: (.38, .37, .35), ST: (.26, .22, .20), SE: (.7, .7, .7), CV: (.8, .8, .8), WO: (.52, .41, .30), PR: (.80, .78, .70), GL: (.8, .8, .8)}
if __name__ == '__main__':
    out = sys.argv[sys.argv.index('--') + 1] if '--' in sys.argv else NAT + '/assets/props'; os.makedirs(out, exist_ok=True); reset(); kit.PREVIEW.update({P: (.9, .9, .9, .45, 0), C: (.8, .8, .78, .2, 1), K: (.05, .05, .05, .8, 0), A: (.6, .6, .58, .5, .7), ST: (.30, .26, .23, .6, .6), SE: (.8, .8, .8, .6, 0), CV: (.8, .8, .8, .95, 0), WO: (.6, .48, .33, .8, 0), PR: (.8, .75, .65, .5, 0), GL: (.8, .85, .8, .1, 0), 'moped_far': (1, 1, 1, .6, 0)})
    root = empty('moped'); near = build('moped_near', False); dens = {}
    for f, i in zip(near.f, near.fm): dens[near.mats[i]] = dens.get(near.mats[i], 0) + len(f) - 2
    print('triangles by material', dens); near.done(parent=root, ground=0, rays=16, dist=.20)
    far = build('moped_far', True); far.col = [tuple(c * k for c, k in zip(far.col[j], SHOWN[far.mats[i]])) for i, j in ((far.fm[n], q) for n, (s, f) in enumerate(zip(np.cumsum([0] + [len(f) for f in far.f]), far.f)) for q in range(s, s + len(f)))]; far.mats = ['moped_far']; far.fm = [0] * len(far.f); far.done(parent=root, ground=0, rays=10, dist=.20)
    export(root, out + '/moped.glb'); bpy.data.orphans_purge(); print('near', tris([bpy.data.objects['moped_near']]), 'far', tris([bpy.data.objects['moped_far']])); bpy.ops.wm.save_as_mainfile(filepath=(ME if '--' not in sys.argv else out) + '/moped.blend', compress=True)
