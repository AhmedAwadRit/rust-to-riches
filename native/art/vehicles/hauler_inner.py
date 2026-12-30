"""What the skin of the Hauler hides: door shuts, front end, floor of the cab with its tunnel, sills, back wall, the bed inside and underneath, the inside of the tailgate."""
from common_inner import jamb, door_inner, latch, hood_inner, PB, PU
from car import *
from kit import *
L_ = np.linspace; X_, Y_, Z_ = V(1, 0, 0), V(0, 1, 0), V(0, 0, 1)
WALL, FIRE, SUP, ZSH = .640, FIT['fire'], 2.200, 1.092         # side wall of the engine bay, firewall, radiator support, top of the firewall
FLO, HALF = FIT['floor'], .850                                 # floor of the cab, its half width
rib = lambda t, w=.012, e=.008: 1 - sstep((np.abs(t) - w) / e)
def bead(z, c, w=.010, e=.008): return sum(rib(z - q, w, e) for q in c)
def tunnel(x, y):
    """Height of the gearbox tunnel above the ground."""
    top = np.interp(y, [-.40, .20, .55, .78, .92, 1.10, 1.20], [.648, .662, .684, .706, .738, .812, .822]); a = np.interp(y, [-.4, .5, 1.1], [.085, .105, .165]); b = a + np.interp(y, [-.4, 1.1], [.050, .085]); return FLO - .01 + (top - FLO + .01) * (1 - sstep((np.abs(x) - a) / (b - a)))
RIBF = .34, .46, .58, .70, .81                                 # ribs of the floor
def tun_w(y): a = np.interp(y, [-.4, .5, 1.1], [.085, .105, .165]); return a, a + np.interp(y, [-.4, 1.1], [.050, .085])
def floor_xy(Y, ribs=RIBF, w=(-.020, -.012, .012, .020), half=HALF):
    """Grid lines of the floor: beside the tunnel they follow its foot, further out they run straight along the ribs."""
    o = []
    for y in Y: a, b = tun_w(y); r = np.r_[a * .4, a * .8, a, lerp(a, b, L_(0, 1, 7)[1:]), b + .012, *[c + d for c in ribs for d in w], half]; o.append(np.r_[-r[::-1], 0, r])
    X = A(o).T; return X, np.broadcast_to(A(Y, float), X.shape)
def floor_z(x, y):
    """Floor of the cab with toe board, tunnel and ribs."""
    x, y = np.asarray(x, float), np.asarray(y, float); base = FLO + .84 * hinge(y - .865, .020); r = sum(rib(np.abs(x) - c) for c in RIBF) * sstep((y + .35) / .03) * sstep((.80 - y) / .03); t = tunnel(x, y); return rmaxs(base + .007 * r * (t < base), t)
def rmaxs(a, b, r=.012): h = np.clip(.5 + .5 * (a - b) / r, 0, 1); return b + (a - b) * h + r * h * (1 - h) * .5
def cab_floor():
    m = MB(); Y = np.unique(np.round(np.r_[-.408, -.36, -.335, -.30, L_(-.2, .7, 9), .77, .80, .83, L_(.85, .92, 5), L_(.96, 1.135, 6)], 4)); xx, yy = floor_xy(Y); G = np.stack([xx, yy, floor_z(xx, yy)], 2); X = np.r_[.05, .085, .105, .125, .145, .165, .19, .22, .25, .30, .34, .40, .46, .52, .58, .66, .74, .825]; sheet(m, G, -Z_, 0, PU, 50); sheet(m, G + V(0, 0, .0016), Z_, 0, PB, 50)
    for y in (.860, -.300):                                    # sills under the cab, on the rubber mounts
        for s in (-1, 1): P = A([(s * .30, y, FLO - .012), (s * .775, y, FLO - .012)]); sweep(m, P, rpoly([(-.050, .010), (-.032, -.004, .004), (.032, -.004, .004), (.050, .010)], .2, closed=False, arc=2), Z_, caps=False, mat=PU)
    # bulkhead: from the toe board up, with three beads
    x = np.unique(np.round(np.r_[-X, X, L_(-HALF, HALF, 15)], 4)); z0 = floor_z(x, 0 * x + 1.135); zt = ZSH - .008; R = [np.stack([x, 0 * x + 1.135, z0], 1), np.stack([x, 0 * x + FIRE - .006, z0 + .014], 1)]; k = np.r_[.10, .18, .22, .30, .34, .42, .46, .54, .58, .66, .70, .78, .84, 1]
    for t in k: z = lerp(z0 + .025, zt, t); d = .007 * sum(rib(t - c, .045, .035) for c in (.26, .50, .74)) * rib(np.abs(x) - .43, .20, .02); R.append(np.stack([x, FIRE + d, z], 1))
    G = np.stack(R); fw = MB(); sheet(fw, G, Y_, 0, PB, 40); sheet(fw, G - V(0, .0016, 0), -Y_, 0, PU, 40)
    # channel under the cowl grille, with the rubber lip the hood closes on
    x = L_(-.838, .838, 27); hb = HOOD_BACK(x) - .010; h = H(x, hb); zg = 1.190; a = np.stack([x, 0 * x + FIRE, 0 * x + zt], 1); b = np.stack([x, hb - .004, 0 * x + ZSH], 1); c = np.stack([x, hb - .004, h - .026], 1); d = np.stack([x, hb + .010, h - .025], 1); sheet(fw, rows(a, b, c, d), ('from', V(0, .8, 1.0)), 0, PB, 34)
    sheet(fw, rows(d + V(0, 0, .001), c + V(0, -.0015, .001), b + V(0, -.0015, 0), np.stack([x, WS(x, zg) - .034, 0 * x + ZSH - .004], 1), np.stack([x, WS(x, zg) - .018, 0 * x + zg - .002], 1)), ('to', V(0, 1.10, 1.4)), 0, PB, 34)
    for s in (-1, 1): P = A([[(s * .832, .985, ZSH - .003), (s * .832, FIRE + .004, ZSH - .003)], [(s * .912, .985, ZSH - .003), (s * .912, FIRE + .004, ZSH - .003)]]); sheet(fw, P, Z_, .0015, PB)
    q = MB(); sweep(q, d + V(0, -.002, .002), rpoly([(-.008, -.001), (.008, -.001), (.008, .005, .002), (0, .014, .004), (-.008, .005, .002)], .1, arc=2), Z_, mat='rubber'); fw.join(q); return m, fw
def lid_edge(y):
    """Edge of the fender beside the hood at y: (x, z)."""
    y = np.asarray(y, float); q = y.copy()
    for _ in range(6): P = HOOD.raw(np.stack([0 * q + HX + .003, q], 1)); q = q + (y - P[:, 1])
    return P[:, 0], P[:, 2]
def bay_side():
    """Right wall of the engine bay with the shelf that carries the fender, and the wheel housing behind it."""
    m = MB(); y = np.unique(np.round(np.r_[L_(FIRE, 1.57, 9), 1.59, 1.61, L_(1.66, 1.96, 6), 2.01, 2.03, L_(2.08, SUP, 4)], 4)); xe, ze = lid_edge(y); o = np.ones_like(y); zb = np.where((y > 1.60) & (y < 2.02), .668, .560); R = [(xe + .003, ze - .006), (xe + .002, ze - .034), (xe - .008, ze - .044), (.700 * o, ze - .048), (.660 * o, ze - .052), (.645 * o, ze - .064)]; zt = ze - .080
    for t in (0, .12, .16, .24, .28, .46, .50, .58, .62, .80, 1): R.append((WALL + .007 * bead(t, (.20, .54), .040, .04) * sstep((y - FIRE - .05) / .03) * sstep((SUP - .05 - y) / .03), lerp(zt, zb, t)))
    G = np.stack([np.stack([x, y, z], 1) for x, z in R]); sheet(m, G, V(-1, 0, 1), 0, PB, 34); sheet(m, G[6:] + V(.0016, 0, 0), X_, 0, PU, 34)
    for q in (1.22, 1.42, 1.62, 1.82, 2.02, 2.15): u, v = lid_edge(A([q])); hexhead(m, xf((float(u[0]) - .032, q, float(v[0]) - .0455), Z_), .010, .006, PB, True)
    q = G[:, -1]; sheet(m, np.stack([q[1:12], np.column_stack([q[1:12, 0], q[1:12, 1] + .001, np.minimum(q[1:12, 2], 1.030)])]), Y_, 0, PB)                      # ends of the shelf at the slam panel, and the gutter beside it
    q = np.r_[L_(SUP - .004, 2.40, 7), 2.418, 2.430, 2.438]; u, v = lid_edge(q); sheet(m, rows(np.stack([u + .003, q, v - .006], 1), np.stack([u + .002, q, np.minimum(v - .020, 1.050)], 1), np.stack([u - .014, q, 0 * q + 1.0455], 1)), V(-1, 0, 1), 0, PB, 34)
    t = L_(.30, math.pi - .10, 26); xo = lambda yy, zz: float(smooth_side(yy, zz)) - .014; S_ = A([[[lerp(WALL, xo(YF + RA * math.cos(a), ARCH_Z + RA * math.sin(a)), k), YF + RA * math.cos(a), ARCH_Z + RA * math.sin(a)] for k in L_(0, 1, 6)] for a in t]); sheet(m, S_, ('to', V(.8, YF, ARCH_Z)), 0, PU, 50)
    for a, d in ((t[0], 1), (t[-1], -1)): yy, zz = YF + RA * math.cos(a), ARCH_Z + RA * math.sin(a); x = L_(WALL, xo(yy, zz), 6); sheet(m, rows(np.stack([x, 0 * x + yy, 0 * x + zz], 1), np.stack([x, 0 * x + yy + d * .012, 0 * x + zz - .002], 1)), -Z_, 0, PU)
    return m
def bay_front():
    """Radiator support, slam panel and latch."""
    m = MB(); C = Func(lambda ab: np.stack([ab[:, 0], SUP + 0 * ab[:, 0], ab[:, 1]], 1), 1); _, N = C(np.array([[0., .8]])); C.sign = -1 if N[0][1] > 0 else 1; zt = 1.046; xs = lambda z: float(smooth_side(SUP, z)) - .016; o = rpoly([(.60, .560, .02), (.60, .640, .02), (xs(.64), .640, .01), (xs(.98), .98), (xs(1.0), zt - .01), (-xs(1.0), zt - .01), (-xs(.98), .98), (-xs(.64), .640, .01), (-.60, .640, .02), (-.60, .560, .02)], .06)
    hs = [rpoly([(.322, .640, .02), (.322, 1.000, .02), (-.322, 1.000, .02), (-.322, .640, .02)], .06)] + [rpoly([(s * .420, .770, .03), (s * .420, .985, .03), (s * .600, .985, .03), (s * .600, .770, .03)], .05) for s in (-1, 1)]; hs = [ccw(h) for h in hs]
    panel(m, C, o, [(h, edge(gap=0, r=.003, fold=.010)) for h in hs], cell=.07, e=BUTT, mat=PB); panel(m, Rev(C, .0015), o, hs, cell=.10, e=BUTT, mat=PB)
    u = L_(-1, 1, 31); s = [(SUP - .012, zt - .040), (SUP - .012, zt - .006), (SUP - .006, zt), (SUP + .075, zt), (SUP + .082, zt - .007), (SUP + .118, zt - .007), (SUP + .125, zt)]; w = lambda y: float(lid_edge(A([y]))[0][0]) - .010; R = [np.stack([u * w(a), 0 * u + a, 0 * u + b], 1) for a, b in s]; x = u * (w(2.44) - .006); f = np.minimum(FRONT(x, 1.05) - .030, 2.52); R += [np.stack([x, f - .010, 0 * x + zt], 1), np.stack([x, f, 0 * x + zt - .008], 1), np.stack([x, f, 0 * x + zt - .040], 1)]; sheet(m, rows(*R), ('from', V(0, 2.35, .9)), .0015, PB, 34)
    M = xf((0, 2.415, zt), Z_); plate(m, rpoly([(-.055, -.036, .010), (.055, -.036, .010), (.055, .036, .010), (-.055, .036, .010)], .1), .003, [circle2((0, 0), .013, 16)], M, .0008, 'steel_zinc', False); q = MB(); lathe(q, [(.013, .003), (.0125, -.012), (0, -.012)], 16, M, 'black_void'); [face(k, Z_) for k in q.p]; m.join(q); rbox(m, (.022, .002, .0055), (.052, .012, .003), .001, 1, M, 'steel_zinc')
    for u in (-.042, .042): hexhead(m, M @ xf((u, 0, .003)), .010, .006, 'steel_zinc', True)
    for q in (-.70, -.35, .35, .70): lathe(m, [(.016, 0), (.015, .012), (.010, .016), (0, .016)], 12, xf((q, 2.40, zt)), 'rubber')
    return m
def sill():
    """Step between the door opening and the floor, box of the sill underneath, walls ahead of and behind the door. Right side."""
    m = MB(); y = L_(YE - .012, YD + .012, 18); xi = smooth_side(y, 0 * y + SILL) - .0775; o = np.ones_like(y); G = rows(np.stack([xi, y, o * (SILL + .0165)], 1), np.stack([xi - .003, y, o * (SILL + .026)], 1), np.stack([xi - .004, y, o * (FLO - .014)], 1), np.stack([xi - .008, y, o * (FLO - .002)], 1), np.stack([o * HALF - .004, y, floor_z(o * HALF - .004, y) + .002], 1)); sheet(m, G, ('to', V(.95, .4, .9)), 0, PB, 34)
    y = L_(-.412, FIRE, 20); o = np.ones_like(y); xo = smooth_side(y, o * (LOW + .008)) - .004; G = rows(np.stack([xo, y, o * (LOW + .018)], 1), np.stack([xo, y, o * LOW], 1), np.stack([xo - .003, y, o * LOW], 1), np.stack([xo - .003, y, o * (LOW + .016)], 1), np.stack([o * .800, y, o * (LOW + .020)], 1), np.stack([o * .786, y, o * (LOW + .036)], 1), np.stack([o * .784, y, floor_z(.784 * o, y) - .001], 1)); sheet(m, G, V(-.5, 0, -1), 0, PU, 34)
    for q, d in ((-.413, -1), (FIRE + .001, 1)):
        z = L_(LOW + .018, FLO + (.02 if d < 0 else .46), 6); x1 = smooth_side(q, z) - .010; sheet(m, np.stack([np.stack([lerp(.786, x1, k), 0 * z + q, z], 1) for k in (0, .5, 1)]), V(0, d, 0), 0, PU)
    # walls beside the feet and behind the door
    z = L_(FLO - .02, 1.135, 9); a = np.stack([smooth_side(YD, z) - .0775, 0 * z + YD - .0165, z], 1); b = np.stack([0 * z + .872, 0 * z + 1.02, z], 1); c = np.stack([0 * z + HALF + .002, 0 * z + FIRE - .002, z], 1); sheet(m, rows(a, b, c), V(-1, 0, 0), 0, PB, 34)
    z = np.r_[L_(FLO - .02, 1.16, 9), L_(1.20, 1.655, 9)]; xr = lambda d, lo=9: np.minimum(smooth_side(YE, z) - d, lo); q = rows(np.stack([xr(.0775), 0 * z + YE + .0165, z], 1), np.stack([xr(.083), 0 * z + YE - .02, z], 1), np.stack([xr(.090), 0 * z - .30, z], 1), np.stack([xr(.120), CB(xr(.120), z) + .030, z], 1)); sheet(m, q, V(-1, .3, 0), 0, PB, 34)
    for q_ in (.30, .52): lathe(m, [(.0098, 0), (.0094, .0014), (.0070, .0020), (.0060, .0008), (0, .0008)], 12, xf((float(smooth_side(q_, SILL)) - .0818, q_, .56), X_), 'rubber', ang=30)
    return m
def back():
    """Inside of the back wall round the window, seen over and behind the seat."""
    m = MB(); w = ccw(back_window()); z = L_(FLO - .012, 1.655, 14); s = np.stack([XB(z) - .050, z], 1); t = L_(s[-1, 0], -s[-1, 0], 12)[1:-1]; o = np.vstack([s, np.stack([t, 0 * t + 1.655], 1), (s * [-1, 1])[::-1]]); panel(m, Rev(CABB, .024), o, [(w, edge(gap=0, r=.004, fold=.010))], us=np.r_[L_(-.75, .75, 13)], vs=[.70, .80, .95, 1.10, 1.17, 1.20, 1.23, 1.30, 1.40, 1.50, 1.60, 1.63], e=BUTT, mat=PB)
    for c in (-.45, 0, .45): rbox(m, (c, float(CB(c, .9)) + .031, .87), (.050, .016, .42), .006, 1, None, PB)
    return m
# ---------------------------------------------------------------- bed
WBOX = .575, .530                                              # wheel boxes in the bed: inner side, radius round the hub
NR = 9                                                         # ribs in the floor of the bed
def bed():
    m = MB(); u = MB(); p = 2 * .735 / NR; X = [-BX, -.785]
    for i in range(NR): c = -.735 + (i + .5) * p; X += [c - p * .30, c - p * .20, c + p * .20, c + p * .30]
    X = A(X + [.785, BX]); r = lambda x: BZ - .013 + .013 * np.clip(1.5 + .5 - np.abs(((x + .735) % p) - p / 2) / (p * .10) + 1, 0, 1) * (np.abs(x) < .736); Y = A([BYF, -.56, -1.0, -1.5, -2.0, -2.48, -2.536]); xx, yy = np.meshgrid(X, Y, indexing='ij'); zz = r(xx); end = 1 - (np.abs(yy + 1.5) < .99); zz = np.where((yy > -.54), BZ - .013, zz); G = np.stack([xx, yy, zz], 2)
    G = np.concatenate([G, np.stack([xx[:, -1:], yy[:, -1:] - .003, zz[:, -1:] * 0 + .700], 2), np.stack([xx[:, -1:], yy[:, -1:] - .034, zz[:, -1:] * 0 + .698], 2)], 1); sheet(m, G, V(0, -.2, 1), 0, PB, 30); sheet(u, G[:, :7] - V(0, 0, .0018), -Z_, 0, PU, 30)
    for y in (-.66, -.98, -1.98, -2.42):                        # sills across, on the frame
        P = A([(-.90, y, BZ - .016), (.90, y, BZ - .016)]); sweep(u, P, rpoly([(-.055, 0), (-.034, 0, .004), (-.030, -.028, .005), (.030, -.028, .005), (.034, 0, .004), (.055, 0)], .2, closed=False, arc=2), Z_, caps=False, mat=PU)
    # front wall in one piece with its rolled top
    x = L_(-BX, BX, 24); zs_ = [BZ - .013, .80, .835, .845, .895, .905, .965, .975, 1.025, 1.035, 1.095, 1.120]; R = [np.stack([x, BYF + .008 * bead(z, (.870, 1.000), .028, .006) * sstep((.74 - np.abs(x)) / .02) + 0 * x, 0 * x + z], 1) for z in zs_] + [np.stack([x, 0 * x + a, 0 * x + b], 1) for a, b in ((BYF, 1.136), (BYF + .004, 1.145), (BYF + .012, 1.149), (BF - .012, 1.149), (BF - .004, 1.145), (BF, 1.136), (BF, 1.0), (BF, .8), (BF, .690))]; sheet(m, rows(*R), ('from', V(0, (BF + BYF) / 2, .9)), 0, PB, 34)
    sheet(u, rows(*[np.stack([x, 0 * x + a, 0 * x + b], 1) for a, b in ((BF + .001, .690), (BYF, .690), (BYF, BZ - .015))]), V(0, -.2, -1), 0, PU)
    for s in (-1, 1):
        y = np.unique(np.round(np.r_[BYF, L_(-.58, -2.46, 14), -2.52, -2.572], 4)); o = np.ones_like(y); inn = lambda z: .7955 + .0045 * np.clip((1.10 - z) / .3, 0, 1); zz = [(BX - .022, BZ - .013), (BX - .008, BZ - .008), (BX, BZ + .008), *[(None, z) for z in (.80, .868, .876, .908, .916, .952, .960, .992, 1.0, 1.06, 1.110, 1.136)]]
        R = [np.stack([s * ((inn(z) if a is None else a) + .006 * bead(z, (.892, .976), .016, .008) * sstep((y + 2.50) / .02) * sstep((-.54 - y) / .02) * o), y, o * z], 1) for a, z in zz]; sheet(m, rows(*R), V(-s, 0, .2), 0, PB, 34)
        # wheel box: round over the wheel, flat inside
        Xi, Rb = WBOX; a0 = math.asin((BZ - .012 - ARCH_Z) / Rb); t = L_(a0, math.pi - a0, 19); c, q = np.cos(t), np.sin(t); W_ = []
        for xx_, rr in [(BX - .001, Rb), (Xi + .10, Rb), (Xi + .034, Rb), *[(Xi + .030 - .030 * math.sin(a), Rb - .030 + .030 * math.cos(a)) for a in L_(0, np.pi / 2, 5)][1:]]: W_.append(np.stack([0 * t + s * xx_, YR + rr * c, np.maximum(ARCH_Z + rr * q, BZ - .012)], 1))
        W_.append(np.stack([0 * t + s * Xi, W_[-1][:, 1], 0 * t + BZ - .012], 1)); sheet(m, np.stack(W_), ('from', V(s * .8, YR, .6)), 0, PB, 40)
        t = L_(.18, math.pi - .18, 24); xo = lambda yy, zz: float(smooth_side(yy, zz)) - .014; Q_ = lambda rr: A([[[s * k_, YR + rr * math.cos(a), ARCH_Z + rr * math.sin(a)] for k_ in (Xi + .006, .66, .74, .82, .90, xo(YR + rr * math.cos(a), ARCH_Z + rr * math.sin(a)))] for a in t]); G = Q_(Rb - .006); sheet(u, G, ('to', V(s * .8, YR, ARCH_Z)), 0, PU, 50)
        w = np.stack([G[:, 0], np.stack([0 * t + s * (Xi + .006), G[:, 0, 1], np.maximum(np.minimum(G[:, 0, 2], .70), .50)], 1)]); w[1, :, 2] = np.minimum(w[1, :, 2], w[0, :, 2]); sheet(u, w, V(s, 0, 0), 0, PU); sheet(u, w - V(s * .0016, 0, 0), V(-s, 0, 0), 0, PU)
        # corner between front wall and outside, floors of the stake pockets, hooks for ropes
        z = L_(.475, 1.132, 8); xo_ = smooth_side(BF, z) - .012; sheet(m, np.stack([np.stack([s * lerp(BX - .012, xo_, k), 0 * z + BF - .003, z], 1) for k in (0, .5, 1)]), Y_, 0, PB)
        for yy in (-.560, -1.50, -2.40): rbox(u, (s * .866, yy, 1.110), (.062, .072, .003), .0005, 1, None, 'black_void')
        for yy in (-.85, -2.15): M = xf((s * .797, yy, 1.060), (-s, 0, 0), Y_); rbox(m, (0, 0, .003), (.052, .030, .006), .0015, 1, M, 'steel_black'); tube(m, app(M, smooth_path(A([(-.018, 0, .004), (-.018, 0, .022), (0, 0, .030), (.018, 0, .022), (.018, 0, .004)]), n=11)), .0042, 7, 'steel_black')
    [q.__setitem__('P', np.column_stack([q['P'][:, 0], np.maximum(q['P'][:, 1], REAR(q['P'][:, 0], .7) + .010), q['P'][:, 2]])) for q in m.p]; return m, u
def gate_inner():
    """Inside of the tailgate: ribbed like the floor, with its latch cover, bolts at the sides and the pins it turns on."""
    m = MB(); o = offset2(ccw(gate_loop(.045)), .0035); C0 = Rev(BTAIL, .036); f = lambda ab: .010 * sum(rib(ab[:, 1] - c, .020, .010) for c in (.835, .915, .995)) * sstep((.70 - np.abs(ab[:, 0])) / .02); C = Func(lambda ab: C0(ab)[0] + V(0, 1, 0) * f(ab)[:, None], 1); _, N = C(np.array([[0., .75]])); C.sign = 1 if N[0][1] > 0 else -1; vs = sorted([.752, .775, 1.03, 1.06, 1.10, 1.13] + [c + d for c in (.835, .915, .995) for d in (-.030, -.020, .020, .030)]); panel(m, C, o, us=np.r_[L_(-.76, -.72, 2), -.70, -.68, L_(-.60, .60, 9), .68, .70, .72, .76], vs=vs, e=edge(gap=0, r=.005, fold=.014), mat=PB)
    y = float(C0(np.array([[0., 1.09]]))[0][0, 1]); plate(m, rpoly([(-.15, 1.055, .012), (.15, 1.055, .012), (.15, 1.128, .012), (-.15, 1.128, .012)], .05), .0025, (), np.array([[-1, 0, 0, 0], [0, 0, 1, y], [0, 1, 0, 0], [0, 0, 0, 1.]]), .0008, 'steel_zinc', False)
    for u in (-.135, .135): hexhead(m, xf((u, y + .0025, 1.0915), Y_), .010, .005, 'steel_zinc', False)
    for s in (-1, 1):
        rbox(m, (s * (GX - .014), y - .014, 1.085), (.026, .024, .060), .003, 1, None, 'steel_zinc'); lathe(m, [(0, -.004), (.0065, -.004), (.0065, .0105), (.0045, .0125), (0, .0125)], 10, xf((s * (GX - .004), y - .014, 1.085), (s, 0, 0)), 'steel_bare'); lathe(m, [(0, -.010), (.011, -.010), (.011, .010), (0, .011)], 14, xf((s * (GX - .003), HINGE_HATCH[1], HINGE_HATCH[2] + .012), (s, 0, 0)), 'steel_zinc')
    return m
def make():
    o = {}; o['jamb'], o['jseal'] = jamb(); o['door'] = door_inner(); o['latch_d'], o['latch_b'] = latch(); o['hood'] = hood_inner(); o['floor'], o['fire'] = cab_floor(); o['side'] = bay_side(); o['front'] = bay_front(); o['sill'] = sill(); o['back'] = back(); o['bed'], o['bed_u'] = bed(); o['gate'] = gate_inner(); return o
def build(s, B):
    o = B.cached('inner', make, 'common_inner', 'hauler_inner'); h = s.h; f = V(-1, 1, 1); L = lambda m: m.mirrored(); two = lambda k: MB().join(o[k]).join(L(o[k]))
    s.add('body_shuts', two('jamb').join(two('sill')).join(o['back'])); s.add('seal_doors', two('jseal')); s.add('body_front', two('side').join(o['front']).join(o['fire'])); s.add('body_floor', o['floor']); s.add('body_strikers', two('latch_b')); s.add('body_bed', o['bed']); s.add('body_trunk', o['bed_u']); s.add('hood_inner', o['hood'], h['hood'], 'hinge_hood'); s.add('tailgate_inner', o['gate'], h['hatch'], 'hinge_tailgate')
    for S_, F_ in (('r', lambda m: m), ('l', L)): dh = h['door'] * (f if S_ == 'l' else 1); s.add('door_inner_' + S_, F_(o['door']), dh, 'hinge_door_' + S_); s.add('door_latch_' + S_, F_(o['latch_d']), dh, 'hinge_door_' + S_)
