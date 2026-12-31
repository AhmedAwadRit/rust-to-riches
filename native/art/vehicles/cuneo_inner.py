"""What the skin of the Cuneo hides: trunk tub in the nose, wheel housings, floor with a tunnel for pipes, bulkheads in front of and behind the cabin, engine bay between two walls, frames of both lids.
Door shuts, door frames, locks and sills are the shared ones. Right side is drawn, left side mirrored, where a function says so."""
import common_inner as I
from common_inner import *
from cuneo_numbers import *
from cuneo_shape import body, DECK, HOOD, REAR, FRONT, RW, WS, H, zs, smooth_side, hood_outline, hatch_loop, crease, HOOD_BACK
W = np.linspace
WF, WL = .415, .443                                            # inner sides of the front and rear wheel housings: half width of trunk and engine bay
FL, TF = .165, .335                                            # cabin floor, trunk floor
FIRE = .790                                                    # front bulkhead
SEATS = .186                                                   # crossmember under the front feet of the seats
LOW = .385                                                     # lower edge of the bay's side walls: arms and driveshafts pass under it
GUT = [(.0005, .019), (.0005, .033), (.0040, .036), (.0130, .036), (.0150, .030), (.0250, .030), (.0280, .034)]
def fy(z): return np.interp(z, [.30, .60, .885], [-.385, -.452, -.462])                        # rear bulkhead at height z
def deep(ch, o, d): P, N = ch(o); return P - N * (A(d)[..., None] if np.ndim(d) else d)
def loop_ds(o, ds): return resample(np.vstack([o, o[:1]]), ds)[:-1]
def gutter_rows(ch, o, prof): return [deep(ch, offset2(o, i), d) for i, d in prof]
def bulb(ch, o, i=.0200, d=.0300):
    m = MB(); q = offset2(o, i); P, N = ch(q); P = P - N * d; T = unit(np.roll(P, -1, 0) - np.roll(P, 1, 0)); S_ = np.cross(N, T); a = np.arange(8) / 8 * 2 * np.pi; c, s = .0062 * np.cos(a), .0056 * np.sin(a) + .0052; G = P[:, None] + S_[:, None] * c[None, :, None] + N[:, None] * s[None, :, None]; grid(m, G, cu=True, cv=True, mat='rubber', ang=70); return fix_tube(m, P + N * .005)
def fix_tube(m, C):
    """Turns a closed tube so that it looks away from its middle line C."""
    q = m.p[0]; x = q['P'][q['F'][0]]; n = np.cross(x[1] - x[0], x[-1] - x[0]); c = C[np.argmin(((C - x.mean(0)) ** 2).sum(1))]
    return m if n @ (x.mean(0) - c) > 0 else m.flip()
def rim(ch, ab, d, i, h):
    """Frame on a gutter: z out of the car, i inward from the gap in direction d, h below the skin."""
    P, N = ch(np.array([[ab[0] + d[0] * i, ab[1] + d[1] * i]])); return xf(P[0] - N[0] * h, N[0], (1, 0, 0))
def latch_bed(m, M):
    plate(m, rpoly([(-.038, -.020, .006), (.038, -.020, .006), (.038, .020, .006), (-.038, .020, .006)], .1), .0025, [circle2((0, 0), .0115, 16)], M, .0007, 'steel_zinc', False); lathe(m, [(0, -.010), (.0112, -.010), (.0118, .0024)], 16, M, 'black_void'); m.p[-1:] = [face(m.p[-1], M[:3, 2])]; rbox(m, (.012, .002, .0045), (.032, .008, .0026), .001, 1, M, 'steel_zinc'); [hexhead(m, M @ xf((k, 0, .0025)), .010, .005, 'steel_zinc', True) for k in (-.029, .029)]
def fixdir(g, d):
    for q in g.p: face(q, d)
    return g
def fixin(g, c):
    """Turns a round shell to look at its own axis (x, y)."""
    for q in g.p:
        x = q['P'][q['F']]; n = np.cross(x[:, 1] - x[:, 0], x[:, -1] - x[:, 0]); w = x.mean(1) - A(c)
        if (n[:, :2] * w[:, :2]).sum() - (n[:, 2] * .2).sum() * 0 > 0: q['F'] = turned(q['F']); q['UV'] = turned(q['UV']); q['N'] = None if q['N'] is None else turned(q['N'])
    return g
def face_all(m, d):
    for q in m.p: face(q, d)
def tuck(G, d=.012, c=(0, None, None)):
    """Pulls points that would come through the skin back toward the middle of the car until they are d inside."""
    P = A(G).reshape(-1, 3).copy(); z = P[:, 2].copy(); C = np.column_stack([P[:, 0] * .60, np.sign(P[:, 1]) * np.minimum(np.abs(P[:, 1]), 1.50), np.minimum(z, .62 + 0 * z)]); lo, hi = np.zeros(len(P)), np.ones(len(P)); bad = body(P) > -d
    for _ in range(18): k = (lo + hi) / 2; ok = body(C + (P - C) * k[:, None]) < -d; lo = np.where(ok, k, lo); hi = np.where(ok, hi, k)
    P[bad] = (C + (P - C) * lo[:, None])[bad]; return P.reshape(np.shape(G))
def tuckz(G, d=.012):
    """Lowers points that would come through the top."""
    P = A(G).reshape(-1, 3).copy(); lo, hi = P[:, 2] - .09, P[:, 2].copy(); bad = body(P) > -d
    for _ in range(18): k = (lo + hi) / 2; ok = body(np.column_stack([P[:, :2], k])) < -d; lo = np.where(ok, k, lo); hi = np.where(ok, hi, k)
    P[bad, 2] = lo[bad]; return P.reshape(np.shape(G))
def split(m, sel):
    """Two meshes out of one: faces whose middle sel picks, and the rest."""
    a, b = MB(), MB()
    for q in m.p:
        k = sel(q['P'][q['F']].mean(1))
        for t, w in ((a, k), (b, ~k)):
            if w.any(): t.p.append(dict(q, F=q['F'][w], UV=q['UV'][w], N=None if q['N'] is None else q['N'][w]))
    return a, b
def under(m, d=.004, zmin=.40, ymax=9):
    """The same for a finished mesh."""
    for q in m.p:
        P = A(q['P']); k = (P[:, 2] > zmin) & (P[:, 1] < ymax)
        if k.any(): P = P.copy(); P[k] = tuck(P[k], d); q['P'] = P
    return m
def frame_panel(ch, o, hs, d=.0150, us=None, vs=None):
    m = MB(); O = offset2(loop_ds(o, .045), .017); panel(m, Rev(ch, d), O, [(h, edge(gap=0, r=.005, fold=.0085)) for h in hs], us=us, vs=vs, cell=.05, e=edge(gap=0, r=.005, fold=.007), mat=PB); return m
def under_lid(ch, ab, d): K = on(ch, ab, -d); return xf(K[:3, 3], -K[:3, 2], K[:3, 0])
def pin(m, M):
    rbox(m, (0, 0, .001), (.056, .036, .003), .001, 1, M, 'steel_zinc'); lathe(m, [(.0055, .002), (.0055, .017), (.0078, .019), (.0078, .022), (.0045, .027), (0, .028)], 12, M, 'steel_zinc')
def hinge_arm(m, ch, ab, sg):
    """The half of a lid hinge that is screwed to the lid."""
    K = under_lid(ch, ab, .0170); rbox(m, (0, sg * .012 * (1 if K[1, 1] > 0 else -1), .002), (.030, .056, .0035), .001, 1, K, PB); [hexhead(m, K @ xf((0, (sg * .012 + k) * (1 if K[1, 1] > 0 else -1), .0035)), .010, .005, PB, False) for k in (-.015, .015)]
def tub_xy(o):
    """The trunk box under the hood opening, point by point."""
    x, y = o[:, 0], o[:, 1]; t = np.clip((y - .855) / (1.880 - .855), 0, 1); return np.stack([x * lerp(.396 / .432, .392 / .402, t), lerp(.905, 1.690, t)], 1)
def trunk():
    m, u, r = MB(), MB(), MB(); o = loop_ds(ccw(hood_outline(.03)), .044); R = gutter_rows(HOOD, o, GUT); b = tub_xy(o); top = R[-1]; zt = top[:, 2]; fr = sstep((o[:, 1] - 1.60) / .22); D_ = zt - TF
    def at(dz, k): z = zt - dz; q = lerp(0 * zt + k, np.clip(dz / D_, 0, 1), fr); return np.column_stack([lerp(top[:, :2], b, q[:, None]), z])
    n2 = normals2(b); cor = [np.column_stack([b + n2 * i, 0 * zt + TF + h]) for i, h in ((.0045, .009), (.0130, .0020), (.0210, 0))]; k = [at(0 * zt + .028, .55), at(0 * zt + .062, .95), at(lerp(.062, D_ - .024, .5), 1.), at(D_ - .024, 1.)]
    sheet(m, rows(*R, *k, *cor), ('to', V(0, 1.3, .50)), 0, PB, 40, cv=True); sheet(u, rows(*[q - np.column_stack([n2 * .0018, 0 * zt]) for q in (k[1], k[3])], *[c - np.column_stack([n2 * .0012, 0 * zt + .0018]) for c in cor]), ('from', V(0, 1.3, .50)), 0, PU, 40, cv=True)
    f = b + n2 * .0210; beads = lambda ab: .0045 * sum((1 - sstep((np.abs(np.abs(ab[:, 0]) - c) - .008) / .008)) * sstep((ab[:, 1] - .945) / .02) * sstep((1.640 - ab[:, 1]) / .02) for c in (.07, .19, .31)); F = Func(lambda ab: np.stack([ab[:, 0], ab[:, 1], TF + beads(ab)], 1), 1); _, N = F(np.array([[.30, 1.0]])); F.sign = 1 if N[0][2] > 0 else -1
    panel(m, F, f, [], us=np.sort(np.r_[[s * (c + d) for s in (-1, 1) for c in (.07, .19, .31) for d in (-.016, -.008, .008, .016)]]), vs=np.r_[.945, .965, 1.15, 1.30, 1.45, 1.62, 1.64], cell=.09, clear=.25, e=BUTT, mat=PB); G = Func(lambda ab: np.stack([ab[:, 0], ab[:, 1], 0 * ab[:, 0] + TF], 1), F.sign); panel(u, Rev(G, .0018), f, [], cell=.20, clear=.25, e=BUTT, mat=PU)
    lathe(m, [(.011, -.004), (.011, .018), (.0075, .020), (.0075, .098), (0, .099)], 10, xf((0, SPARE_Y, TF)), 'steel_zinc')                                       # stud that holds the spare
    r.join(bulb(HOOD, o)); M = rim(HOOD, (0, 1.896), (0, -1), .021, .030); latch_bed(m, M)
    for s in (-1, 1): lathe(r, [(.0095, 0), (.0095, .010), (.0075, .016), (0, .017)], 10, rim(HOOD, (s * .33, 1.886), (0, -1), .030, .036), 'rubber')
    return m, u, r
SPARE_Y = 1.345
def arch_shell(yc, R, th, x0):
    """Shell over a wheel, seen from the wheel."""
    m = MB(); yy = yc + R * np.cos(th); zz = ARCH_Z + R * np.sin(th); xo = smooth_side(yy, np.maximum(zz, .24)) - .010; G = np.stack([np.column_stack([lerp(x0, xo, k), yy, zz]) for k in W(0, 1, 6)]); sheet(m, tuckz(G, .012), ('to', V(.62, yc, ARCH_Z)), 0, PU, 50); return m
def side_wall(yc, R, z0, th, x, d=1):
    """Inner wall of a housing, seen from the wheel: from z0 up to the shell."""
    m = MB(); t = th[(ARCH_Z + R * np.sin(th)) > z0 + .004]; yy, zz = yc + R * np.cos(t), ARCH_Z + R * np.sin(t); sheet(m, rows(np.column_stack([0 * t + x, yy, 0 * t + z0]), np.column_stack([0 * t + x, yy, lerp(z0, zz, .5)]), np.column_stack([0 * t + x, yy, zz])), V(d, 0, 0), 0, PU); return m
def housings():
    """Wheel housings of the right side, the box round the tank, the plates that close nose and tail from below."""
    m = MB(); th = W(-.14, math.pi + .24, 28); m.join(arch_shell(YF, RA, th, WF)); m.join(side_wall(YF, RA, TF - .004, th, WF)); th = W(-.20, math.pi + .16, 28); m.join(arch_shell(YR, RA_R, th, WL + .003)); m.join(side_wall(YR, RA_R, LOW, th, WL + .003))
    y1 = YR + RA_R + .004; z = W(.18, .60, 6); xo = lambda y, z: smooth_side(y, np.maximum(z, .24)) - .014
    sheet(m, np.stack([np.column_stack([lerp(WL, xo(y1, z), k), 0 * z + y1, z]) for k in (0, .5, 1)]), V(0, 1, 0), .0014, PU)                                              # in front of the housing
    y = W(y1, -.470, 6); sheet(m, np.stack([np.column_stack([lerp(WL, xo(y, .60), k), y, 0 * y + .602]) for k in (0, .5, 1)]), V(0, 0, -1), 0, PU); z = W(.20, .602, 5); sheet(m, np.stack([np.column_stack([xo(y, z_), y, 0 * y + z_]) for z_ in z]), V(-1, 0, 0), 0, PU); sheet(m, np.stack([np.column_stack([0 * y + WL + .003, y, 0 * y + z_]) for z_ in (LOW, .602)]), V(1, 0, 0), 0, PU)
    return m
def flank():
    """On the left there is no tank: a plate closes that box from below."""
    m = MB(); y = W(YR + RA_R + .004, -.470, 5); sheet(m, np.stack([np.column_stack([lerp(WL + .004, smooth_side(y, .24) - .012, k), y, 0 * y + lerp(.232, .196, k)]) for k in (0, .5, 1)]), V(0, 0, -1), .0014, PU); return m.mirrored()
def bellies():
    """Splash plate under the nose, open in the middle for the radiator; plates behind the rear wheels, heat shield over the silencer."""
    m = MB(); y0 = YF + RA * .985
    for s in (-1, 1): x = s * W(.400, .835, 8); yf = FRONT(x, .20) - .012; sheet(m, tuck(rows(*[np.column_stack([x, lerp(y0, yf, k), 0 * x + z]) for k, z in ((0, .262), (.35, .235), (.75, .196), (1, .182))]), .012), V(0, 0, -1), .0015, PU, 50); z = W(.262, .56, 5); y = W(y0, 1.90, 6); sheet(m, np.stack([np.column_stack([0 * y + s * .402, y, lerp(np.interp(y, [y0, 1.90], [.262, .184]), np.interp(y, [y0, 1.90], [.47, .40]), k)]) for k in (0, .5, 1)]), V(-s, 0, 0), .0014, PU)
    x = W(-.835, .835, 21); yf = FRONT(x, .20) - .012; sheet(m, tuck(rows(np.column_stack([x, yf - .006, 0 * x + .182]), np.column_stack([x, yf - .055, 0 * x + .180]), np.column_stack([x, yf - .060, 0 * x + .186])), .010), V(0, 0, -1), .0015, PU, 50)
    y1 = YR - RA_R * .985
    for s in (-1, 1): x = s * W(.446, .870, 8); yr = REAR(x, .26) + .014; sheet(m, tuck(rows(*[np.column_stack([x, lerp(y1, yr, k), 0 * x + z]) for k, z in ((0, .225), (.5, .222), (1, .236))]), .010), V(0, 0, -1), .0015, PU, 50); y = W(y1, -1.955, 5); sheet(m, np.stack([np.column_stack([0 * y + s * .447, y, 0 * y + z]) for z in (.224, .32, .400)]), V(-s, 0, 0), .0014, PU)
    x = W(-.446, .446, 9); yr = REAR(x, .40) + .016; sheet(m, rows(np.column_stack([x, 0 * x - 1.752, 0 * x + .404]), np.column_stack([x, 0 * x - 1.80, 0 * x + .414]), np.column_stack([x, 0 * x - 1.93, 0 * x + .414]), np.column_stack([x, yr, 0 * x + .400]), np.column_stack([x, yr + .010, 0 * x + .262])), V(0, .2, -1), .0014, 'alloy_dull', 50); return m
def tun(ax, y): return sstep((.150 - ax) / .055) * .106
def floor_z_(x, y):
    ax = np.abs(x); z = FL + .185 * sstep((y - .545) / .235); rib = lambda t, w=.010, e=.009: 1 - sstep((np.abs(t) - w) / e); z = z + .026 * (1 - sstep((np.abs(y - SEATS) - .043) / .018)) * sstep((ax - .155) / .02) * sstep((.690 - ax) / .03)
    for c in (.23, .33, .43, .53, .63): z = z + .0060 * rib(ax - c) * (sstep((y - .255) / .03) * sstep((.525 - y) / .03) + sstep((y + .355) / .03) * sstep((.110 - y) / .03))
    return np.maximum(z, FL + tun(ax, y))
def floor():
    m, t = MB(), MB(); Y = np.unique(np.round(np.r_[-.386, -.352, -.325, -.20, -.04, .080, .110, .125, .143, .186, .229, .247, .255, .285, .40, .495, .525, W(.55, FIRE + .002, 8)], 4)); X = np.r_[0, .060, .095, .109, .1225, .136, .150, .170, *[c + d for c in (.23, .33, .43, .53, .63) for d in (-.019, -.010, .010, .019)], .690, .722]; X = np.unique(np.round(np.r_[-X, X], 4)); xx, yy = np.meshgrid(X, Y, indexing='ij'); G = np.stack([xx, yy, floor_z_(xx, yy)], 2)
    sheet(m, G, V(0, 0, -1), 0, PU, 60); i = Y > .52; sheet(t, G[:, i] + V(0, 0, .0016), V(0, -.3, 1), 0, PB, 60); i = Y < -.19; sheet(t, G[:, i] + V(0, 0, .0016), V(0, 0, 1), 0, PB, 60); return m, t
def bulkhead():
    """Front bulkhead of the cabin, out to the skin on both sides, and the plate under the windshield."""
    m = MB(); x = W(-1, 1, 21); G = []
    for z in (.330, .45, .57, .655): h = float(smooth_side(FIRE, z)) - .012; G.append(np.column_stack([x * h, 0 * x + FIRE, 0 * x + z]))
    h = W(-.80, .80, 21); q = np.abs(h); yc = crease(np.minimum(q, .735)) - .010; zt = H(h, 0 * h + FIRE) - .020; sheet(m, tuckz(rows(*G, np.column_stack([h, 0 * h + FIRE, zt])), .014), V(0, -1, 0), .0014, PB)
    k_ = [np.column_stack([h, lerp(0 * h + FIRE, yc, k), 0 * h]) for k in (0, .33, .67, 1)]
    for a in k_: a[:, 2] = H(a[:, 0], a[:, 1]) - .020
    k_.append(np.column_stack([h, np.minimum(yc + .004, WS(h, .745) - .004), np.maximum(k_[-1][:, 2] + .012, 0)])); sheet(m, tuckz(rows(*k_), .014), V(0, 0, -1), 0, PB, 40)
    for s in (-1, 1): z = W(.165, .345, 4); sheet(m, np.stack([np.column_stack([lerp(0 * z + s * .705, s * (smooth_side(FIRE, np.maximum(z, .24)) - .012), k), 0 * z + FIRE - .002, z]) for k in (0, 1)]), V(0, -1, 0), .0014, PB)                       # beside the toe board
    return m
def rear_wall():
    """Bulkhead between seats and engine, shelf under the rear window, corners up into the fins."""
    m = MB(); zz = [.163, .230, .30, .37, .40, .43, .52, .55, .58, .67, .70, .73, .82, .872]; bead = {.40: .006, .55: .006, .70: .006}; k = np.r_[-1, W(-.86, .86, 15), 1]; bl = sstep((.84 - np.abs(k)) / .06); wide = lambda z: float(smooth_side(fy(z), max(z, .24))) - lerp(.092, .013, float(sstep((-fy(z) - .444) / .004))); R = lambda z, q=0: np.column_stack([k * wide(z), 0 * k + fy(z) - bead.get(z, 0) * bl + q, 0 * k + z])
    sheet(m, rows(*[R(z) for z in zz]), V(0, -1, 0), 0, PB, 34); sheet(m, rows(*[R(z, .0016) for z in (.163, .30, .58, .872)]), V(0, 1, 0), 0, PB)
    for s in (-1, 1):                                                                              # low down the wall stands inside the door opening: from its edge back to the post
        z = A([.163, .230, .30, .37, .43, .50, .56]); e = smooth_side(fy(z), np.maximum(z, .24)); sheet(m, np.stack([np.column_stack([s * (e - .0925), fy(z) + .001, z]), np.column_stack([s * (e - .0925), 0 * z - .4425, z]), np.column_stack([s * (e - .058), 0 * z - .4440, z])]), V(-s, .6, 0), .0014, PB, 40)
    for s in (-1, 1): z = W(.868, 1.055, 5); sheet(m, tuck(np.stack([np.column_stack([s * lerp(.452, smooth_side(-.462, z) - .012, q), 0 * z - .462, z]) for q in (0, .33, .67, 1)]), .010), V(0, 1, 0), .0014, PB)
    x = W(-.52, .52, 13); yb = RW(np.minimum(np.abs(x), .46), .905) + .010; sheet(m, rows(np.column_stack([x, 0 * x - .452, 0 * x + .860]), np.column_stack([x, 0 * x - .450, 0 * x + .8915]), np.column_stack([x, 0 * x - .462, 0 * x + .8945]), np.column_stack([x, yb, 0 * x + .8955]), np.column_stack([x, yb - .003, 0 * x + .906])), V(0, .3, 1), .0014, PB, 40); return m
def engine_bay():
    m, u, r = MB(), MB(), MB(); o = loop_ds(ccw(hatch_loop(.03)), .050); R = gutter_rows(DECK, o, GUT); top = R[-1]; x, y, z = top.T; side = np.abs(o[:, 0]) > LID_X - .030; back = o[:, 1] < -1.76; q = top.copy(); q[:, 2] -= .020; q[side, 0] = np.sign(x[side]) * WL
    sheet(m, rows(*R, lerp(top, q, .5), q), ('to', V(0, -1.15, 3.0)), 0, PB, 40, cv=True); r.join(bulb(DECK, o))
    # front edge back to the bulkhead
    h = W(-WL, WL, 9); yh = float(q[~side & ~back, 1].mean()); zh = float(q[~side & ~back, 2].mean()); sheet(m, rows(np.column_stack([h, 0 * h + yh, 0 * h + zh]), np.column_stack([h, 0 * h - .4615, 0 * h + zh])), V(0, 0, -1), .0014, PB)
    # side walls with pressed ribs, a flange along the lower edge
    yb = -1.772; zc = float(q[side & (np.abs(o[:, 1] + 1.1) < .1), 2].mean()); ribs = (-.62, -.80, -.98, -1.16, -1.34, -1.52); rf = lambda y, z: .0060 * sum((1 - sstep((np.abs(y - c) - .012) / .011)) * sstep((z - .43) / .03) * sstep((.80 - z) / .03) for c in ribs)
    Y = np.unique(np.round(np.r_[yb, -1.66, *[c + d for c in ribs for d in (-.023, -.012, .012, .023)], -.52, -.460], 4)); Z = [LOW, .43, .46, .60, .77, .80, zc]; yy, zz = np.meshgrid(Y, Z, indexing='ij'); g = MB(); fyb = lambda z: lerp(0, .0, z); yy = np.where(yy > -.47, fy(zz), yy); G = np.stack([0 * yy + WL - rf(yy, zz), yy, zz], 2); sheet(g, G, V(-1, 0, 0), 0, PB, 40); e = np.column_stack([0 * Y + WL, G[:, 0, 1], 0 * Y + LOW]); sheet(g, rows(e, e + V(.001, 0, -.004), e + V(.012, 0, -.006)), V(-.5, 0, -1), .0012, PB, 50); m.join(g); m.join(g.mirrored())
    # tail wall
    h = W(-WL, WL, 15); yq = float(q[back & ~side, 1].mean()); zq = float(q[back & ~side, 2].mean()); sheet(m, rows(np.column_stack([h, 0 * h + yq, 0 * h + zq]), np.column_stack([h, 0 * h - 1.774, 0 * h + zq - .030]), np.column_stack([h, 0 * h - 1.771, 0 * h + .62]), np.column_stack([h, 0 * h - 1.765, 0 * h + .60]), np.column_stack([h, 0 * h - 1.765, 0 * h + .53]), np.column_stack([h, 0 * h - 1.771, 0 * h + .51]), np.column_stack([h, 0 * h - 1.768, 0 * h + .43]), np.column_stack([h, 0 * h - 1.752, 0 * h + .404])), V(0, 1, 0), .0014, PB, 40)
    M = rim(DECK, (0, -1.800), (0, 1), .021, .030); latch_bed(m, M)
    for s in (-1, 1): lathe(r, [(.0095, 0), (.0095, .010), (.0075, .016), (0, .017)], 10, rim(DECK, (s * .36, -1.800), (0, 1), .032, .036), 'rubber')
    return m, u, r
def hood_frame():
    """Pressed frame under the trunk lid."""
    o = ccw(hood_outline(.03)); R_ = lambda *p: rpoly([(a, b, .026) for a, b in p], .06, arc=3); hs = []
    for s in (-1, 1): hs += [R_((s * .035, .925), (s * .36, .895), (s * .19, 1.23), (s * .035, 1.27)), R_((s * .392, .930), (s * .378, 1.36), (s * .240, 1.255)), R_((s * .035, 1.335), (s * .205, 1.300), (s * .345, 1.440), (s * .245, 1.56), (s * .035, 1.58)), R_((s * .035, 1.645), (s * .255, 1.625), (s * .355, 1.540), (s * .345, 1.830), (s * .035, 1.842))]
    m = frame_panel(HOOD, o, hs); pin(m, under_lid(HOOD, (0, 1.868), .0165)); [hinge_arm(m, HOOD, (s * .335, .885), 1) for s in (-1, 1)]; return m
def lid_frame():
    """Frame under the engine lid: a rim round the slats, two pockets behind them."""
    from cuneo_skin import lid_hole
    o = ccw(hatch_loop(.03)); R_ = lambda *p: rpoly([(a, b, .020) for a, b in p], .06, arc=3); hs = [offset2(ccw(lid_hole()), -.012)] + [R_((s * .035, -1.545), (s * .400, -1.545), (s * .400, -1.735), (s * .035, -1.735)) for s in (-1, 1)]; m = frame_panel(DECK, o, hs, .0150); pin(m, under_lid(DECK, (0, -1.778), .0165)); [hinge_arm(m, DECK, (s * .38, -.566), -1) for s in (-1, 1)]; return m
def lid_hinges():
    """The body's halves of both lids' hinges."""
    m = MB()
    for (hx, hy, hz), x, d in ((HINGE_HOOD, .335, -1), (HINGE_ENGINE, .38, 1)):
        for s in (-1, 1): c = V(s * x, hy, hz - .026); lathe(m, [(.0045, -.017), (.0065, -.017), (.0065, .017), (.0045, .017)], 10, xf(c, (1, 0, 0)), PB); lathe(m, [(0, -.0185), (.0045, -.018), (.0045, .018), (0, .0185)], 8, xf(c, (1, 0, 0)), 'steel_zinc'); rbox(m, c + V(0, d * .010, -.010), (.030, .022, .004), .001, 1, None, PB)
    return m
def door_lip(m, z0):
    """Lip of the door seal above the waist: from the tube out to the frame of the door. Between the two one saw the skin from behind."""
    L = DGAP(); n = normals2(L); k = L[:, 1] > z0; i = int(np.argmax(k & ~np.roll(k, 1))); L, n, k = (np.roll(a, -i, 0) for a in (L, n, k)); L, n = L[k], n[k]; xs = smooth_side(L[:, 0], L[:, 1]); at = lambda e, d: np.column_stack([xs - d, L + n * e])
    for t in (1, -1): sheet(m, rows(at(.0215, .067), at(.0205, .052), at(.0232, .0335)), V(-t * .3, 0, -t), 0, 'rubber', 60)
    return m
def behind_card(m, ys, zs, d=.0780):
    """The inner face of the door is made of long flat pieces and stood through the door card where the side is round. Under the card it stays `d` inside the skin."""
    w = np.array([(a, b, 1 - a - b) for a in W(0, 1, 6) for b in W(0, 1, 6) if a + b < 1.001])
    for q in m.p:
        P = A(q['P']).copy(); F = A(q['F'], int); T = F if F.shape[1] == 3 else np.vstack([F[:, [0, 1, 2]], F[:, [0, 2, 3]]])
        for _ in range(12):
            S = np.einsum('kj,tjc->tkc', w, P[T]); over = smooth_side(S[..., 1], S[..., 2]) - S[..., 0] - d; ok = (S[..., 1] > ys[0]) & (S[..., 1] < ys[1]) & (S[..., 2] > zs[0]) & (S[..., 2] < zs[1]) & (over < .03); g = np.where(ok, over, 0).max(1)
            if g.max() < 1e-4: break
            push = np.zeros(len(P)); [np.maximum.at(push, T[:, j], g) for j in range(3)]; P[:, 0] += push * .8
        q['P'] = P
    return m
def build():
    o = {}; o['jamb'], o['jseal'] = I.jamb(); door_lip(o['jseal'], DR.z(.93)); o['door'] = behind_card(I.door_inner(), (DR.y(-.480) + .010, DR.y(.605) - .010), (DR.z(.305) + .010, DR.z(.868) - .002)); o['latch_d'], o['latch_b'] = I.latch(); o['sill'] = I.sills(); o['hood'] = hood_frame(); o['lid'] = lid_frame(); o['trunk'], o['trunk_u'], o['trunk_s'] = trunk(); o['house'] = housings(); o['flank'] = flank(); o['belly'] = bellies(); o['floor'], o['pan'] = floor(); o['bulk'] = bulkhead(); o['rear'] = rear_wall(); o['bay'], o['bay_u'], o['bay_s'] = engine_bay(); o['hinges'] = lid_hinges(); return o
