"""What only the Sprint GT has: a tail that stays where it is under the hatch, a low cabin."""
import __main__ as B
import bpy
from kit import *
import car as sh
from common_shape import on
own = sh.own; f_ = V(-1, 1, 1); L = lambda m: m.mirrored()
def drop(s, *names):
    for n in names: o = s.o.pop(n); s.world.pop(n); bpy.data.objects.remove(o)
def fresh(stage, s, opt):
    """A shared stage with pieces of this car in it: its store must also notice changes in this file."""
    c = B.cached; B.cached = lambda n, fn, *m: c(n, fn, *m, 'sprint_stages')
    try: stage(s, opt)
    finally: B.cached = c
def tuck(m, d, way=None):
    """Moves every point that lies less than d under the skin back in, along way (or straight away from the skin)."""
    e = 1e-4
    for q in m.p:
        P = q['P'].copy()
        for _ in range(60 if way is not None else 6):
            k = sh.body(P) + d; i = k > 0
            if not i.any(): break
            if way is not None: P[i] = P[i] + way * .002; continue
            Q = P[i]; g = np.stack([sh.body(Q + V(*(e * (j == a) for j in range(3)))) - sh.body(Q - V(*(e * (j == a) for j in range(3)))) for a in range(3)], 1) / (2 * e); P[i] = Q - g * (k[i] / np.maximum((g ** 2).sum(1), .2))[:, None]
        if not np.array_equal(P, q['P']): q['P'] = P; q['N'] = None
    return m
def trim(s, opt):
    """The number plate and the names sit on the body, not on the hatch."""
    B.trim(s, opt); T = own('trim'); o = {}; o['pr'], o['prf'], o['Mr'] = T.plate_no(False, T.PLATES[1]); drop(s, 'plate_r', 'plate_frame_r'); s.add('plate_r', o['pr'], None, None, o['Mr']); s.add('plate_frame_r', MB().join(o['prf'])); s.add('tail_garnish', T.garnish())
# ---- the tail inside ----
PB, PU, DEEP = 'paint_body', 'paint_under', .064                # DEEP: how far behind the skin the inner walls stand, the same as the covers in the cabin
def hatch_edge(e=.0205, d=.062):
    """Points e inside the hatch gap and d under the skin, all the way round, against the clock."""
    h = ccw(sh.hatch_loop(.045)); n = normals2(h); P, N = sh.HATCH(h + n * e); return P - N * d
def edge_side(y):
    """Inner edge of the hatch frame on the right side, by y."""
    E = hatch_edge(); E = E[(E[:, 0] > .44) & (E[:, 2] > .8475)]; E = E[np.argsort(E[:, 1])]; y = np.asarray(y, float); return np.stack([np.interp(y, E[:, 1], E[:, 0]), y, np.interp(y, E[:, 1], E[:, 2])], -1)
def wall(y, z, d=DEEP): y, z = np.broadcast_arrays(np.asarray(y, float), np.asarray(z, float)); return np.stack([sh.smooth_side(y, z) - d, y, z], -1)
arch_top = lambda y, o=.004: np.where(np.abs(y - sh.YR) < sh.RA_R + o, sh.ARCH_Z + np.sqrt(np.maximum((sh.RA_R + o) ** 2 - (y - sh.YR) ** 2, 0)), 0)
def rear_body():
    """Frame round the hatch with its seal, tail panel, side walls, latch striker."""
    m, s = MB(), MB(); h = ccw(sh.hatch_loop(.05)); n = normals2(h); r = []
    for e, d in ((-.0036, .0026), (-.0036, .011), (-.0045, .011), (-.0045, .022), (-.0015, .025), (.0135, .0265), (.0155, .029), (.0160, .044), (.0190, .046), (.0200, .046), (.0205, .062)): P, N = sh.HATCH(h + n * e); r.append(P - N * d)
    g = MB(); grid(g, np.stack(r), cv=True, mat=PB, ang=34); face(g.p[0], ('to', V(0, -1.25, 1.06))); m.join(g); P, N = sh.HATCH(h + n * .0200); sweep(s, P - N * .052, circle2((0, .004), .0072, 8), unit(N), True, mat='rubber')
    for x0 in (-sh.XI, sh.XI, .040 - sh.XT, sh.XT - .040):               # closes the nick that two folded edges leave where they meet
        x = x0 + np.linspace(-.007, .007, 4); g = MB(); grid(g, np.stack([(lambda P, N: P - N * d)(*sh.HATCH(np.stack([x, 0 * x + sh.HZ0 - e], 1))) for e, d in ((.0110, .0006), (.0064, .0006), (.0040, .0013), (.0030, .0036), (.0030, .0110))]), mat=PB, ang=70); face(g.p[0], V(0, -.6, .8)); m.join(g)
    # tail panel: from the frame down to the floor, with two beads and a plate for the latch
    E = hatch_edge(); E = E[(E[:, 1] < -1.795) & (np.abs(E[:, 0]) < .566)]; E = E[np.argsort(E[:, 0])]; X = np.r_[-.70, -.66, -.61, np.linspace(-.555, .555, 19), .61, .66, .70]; zt = np.interp(X, E[:, 0], E[:, 2]); yt = np.interp(X, E[:, 0], E[:, 1]); y_ = lambda z, o: sh.REAR(X, z) + o; rows_ = [np.stack([X, yt, zt], 1)]
    for z, o in ((.838, .046), (.800, .052), (.776, .052), (.768, .060), (.742, .060), (.734, .052), (.560, .053), (.552, .061), (.500, .061), (.492, .053), (.383, .056)): rows_.append(np.stack([X, y_(z, o), 0 * X + z], 1))
    g = MB(); sheet(g, rows(*rows_), V(0, 1, .2), 0, PB, 34); m.join(tuck(g, .014))
    for sg in (-1, 1):
        f = V(sg, 1, 1); y = np.r_[np.linspace(-1.806, -1.60, 7), np.linspace(-1.565, -.865, 21), -.80, -.76, -.716]; e = edge_side(y); zr = sh.RAIL_ROOF(y); a = wall(y, zr - .052); b = wall(y, zr - .075); i = y > -1.79
        g = MB(); sheet(g, rows(e * f, lerp(e, a, .5) * f + V(0, 0, .004), a * f, b * f), V(-sg * .4, 0, -1), 0, PB, 40); m.join(tuck(g, .014))                  # under the edge of the window, out to the wall
        i &= y < -1.13; y = y[i]; b = b[i]; low = np.maximum(arch_top(y), np.where(y < sh.YR, .386, .560)); w = [b] + [wall(y, np.maximum(low, z)) for z in (.80, .74, .68, .62, .56, .50, .44, .386)]; g = MB(); sheet(g, rows(*[q * f for q in w]), V(-sg, 0, 0), 0, PB, 50); m.join(tuck(g, .014))
        yy = np.linspace(sh.YR - sh.RA_R - .004, -1.775, 5); q = wall(yy, .392); g = MB(); sheet(g, rows(np.stack([0 * yy + sg * .600, yy, 0 * yy + .3925], 1), q * f), V(0, 0, 1), 0, PB); m.join(tuck(g, .012)); a = np.linspace(.17, math.pi - .17, 27); W_ = sh.RM.x(.500) - .0022; sheet(m, rows(*[np.stack([0 * a + x * sg, sh.YR + (sh.RA_R + r_) * np.cos(a), sh.ARCH_Z + (sh.RA_R + r_) * np.sin(a)], 1) for x, r_ in ((W_, -.012), (W_, .0052), (W_ + .0012, .0062), (W_ + .014, .0040))]), V(-sg, 0, .5), 0, PB, 40)                                       # floor out to the wall behind the wheel
    M = xf(hatch_edge(.010, .027)[np.argmin(np.abs(hatch_edge()[:, 0]) + 9 * (hatch_edge()[:, 1] > -1.7))] * V(0, 1, 1), V(0, .45, .9), (1, 0, 0)); rbox(m, (0, 0, .001), (.060, .024, .003), .001, 1, M, 'steel_zinc'); tube(m, app(M, [(-.012, 0, .002), (-.012, 0, .014), (-.006, 0, .019), (.006, 0, .019), (.012, 0, .014), (.012, 0, .002)]), .0033, 8, 'steel_zinc')
    valance(m); return m, s
def valance(m):
    """Lower edge of the tail, turned in and up to the floor. Its ends follow the corner."""
    x = np.linspace(-.66, .66, 17); R_ = lambda o: np.maximum(sh.REAR(x, .30) + o, -9); G = rows(np.stack([x, R_(.004), 0 * x + .262], 1), np.stack([x, R_(.030), 0 * x + .256], 1), np.stack([x, R_(.036), 0 * x + .300], 1), np.stack([x, 0 * x - 1.776, 0 * x + .386], 1)); g = MB(); sheet(g, G, V(0, .3, -1), 0, PU, 40); m.join(tuck(g, .006, V(0, 1, 0)))
def hatch_inner():
    """Pressed frame inside the hatch: round the window, over the lip and down to the latch."""
    m = MB(); o = ccw(sh.hatch_loop(.045)); c = Rev(sh.HATCH, .020); O = offset2(o, .016); w = ccw(sh.hatch_window(.045)); b0, b1 = O[:, 1].min(), w[:, 1].min(); us = np.linspace(-.60, .60, 25); vs = np.unique(np.r_[np.linspace(b0, b1, 12), np.linspace(b1, O[:, 1].max(), 22)])
    panel(m, c, O, [(offset2(w, -.001), edge(gap=0, r=.004, fold=.013))], us=us, vs=vs, cell=.05, e=edge(gap=0, r=.006, fold=.012), mat=PB)
    for x0, x1 in ((-.40, -.09), (.09, .40)):                    # long beads in the deck part
        for b in lerp(b0, b1, A([.42, .64])): q = np.linspace(x0, x1, 9); P, N = sh.HATCH(np.stack([q, 0 * q + b], 1)); sweep(m, P - N * .0205, [(-.011, 0), (-.007, .0045), (.007, .0045), (.011, 0)], -N, mat=PB)
    M = on(sh.HATCH, (0, sh.HZ0 + .034), -.021, V(1, 0, 0)); M = xf(M[:3, 3], -M[:3, 2], (1, 0, 0)); rbox(m, (0, .004, .006), (.062, .036, .012), .003, 1, M, 'steel_zinc'); rbox(m, (0, .010, .0115), (.012, .024, .003), .001, 1, M, 'black_void')
    for sg in (-1, 1): N = on(sh.HATCH, (sg * .345, float(O[:, 1].max()) - .022), -.021, V(1, 0, 0)); rbox(m, (0, 0, -.003), (.050, .030, .006), .0015, 1, N, PB); [hexhead(m, N @ xf((u, 0, -.006), (0, 0, -1)), .010, .005, PB, False) for u in (-.014, .014)]
    return m
def tower_foot(m):
    """The strut towers stand further out than in the Pico: fills the corner between the round tower and the wall it is let into. Right side."""
    from common_inner import WALL, TWR
    r = .080; ro = .016; zt = float(sh.zs(TWR[1])) - .0303; a = np.linspace(0, math.pi / 2, 5); x = WALL + .0003 + np.r_[0, 0, 0, ro - ro * np.cos(a), .030, .060]; z = np.r_[sh.UN.z(.47) - .004, zt - .13, zt - .07, zt - ro + ro * np.sin(a), zt, zt]; half = np.sqrt(np.maximum(r * r - np.maximum(TWR[0] - x, 0) ** 2, 0)) - .006
    for d in (-1, 1): sheet(m, rows(*[np.stack([x, TWR[1] + d * lerp(r + .006, half, k), z + (sh.zs(TWR[1] + d * r) - sh.zs(TWR[1])) * (z > zt - ro)], 1) for k in (0, 1)]), V(-1, 0, .6), 0, PB, 60)
    return m
def inner(s, opt):
    import common_inner as I
    old = {k: getattr(I, k) for k in ('rear_body', 'hatch_inner', 'floor', 'rear_arch', 'bay_front', 'bay_side')}; fl, ra, bf, bs = old['floor'], old['rear_arch'], old['bay_front'], old['bay_side']; I.rear_body, I.hatch_inner = rear_body, hatch_inner
    I.floor = lambda: tuple(tuck(m, .012, V(0, 1, 0)) for m in fl()); I.rear_arch = lambda: tuck(ra(), .008); I.bay_front = lambda: tuck(bf(), .005); I.bay_side = lambda: tower_foot(tuck(bs(), .005))
    try: fresh(B.inner, s, opt)
    finally: vars(I).update(old)
def cabin(s, opt):
    """The shared one, with four needles instead of three."""
    fresh(B.cabin, s, opt); K = own('dash'); drop(s, 'needle_speed', 'needle_temp', 'needle_fuel'); m, w = K.needle(.036), K.needle(.020, .0020, .005)
    for n, small, p, a in K.NEEDLES: M = K.CLM @ xf(p); c, q = math.cos(math.radians(a)), math.sin(math.radians(a)); R = np.eye(4); R[:2, :2] = [[c, -q], [q, c]]; M = M @ R; s.add(n, (w if small else m).moved(M), None, 'cluster', M @ np.array([[1, 0, 0, 0], [0, 0, 1, 0], [0, -1, 0, 0], [0, 0, 0, 1.]]))
STAGES = dict(trim=trim, inner=inner, cabin=cabin)
