"""What the skin of the Quarry hides: door shuts, front end, one floor from the toe board to the rear door, wheel boxes, inner sides, frame and inside of the rear door."""
from common_inner import jamb, door_inner, latch, hood_inner, PB, PU
from hauler_inner import rib, bead, rmaxs, lid_edge
from car import *
from kit import *
L_ = np.linspace; X_, Y_, Z_ = V(1, 0, 0), V(0, 1, 0), V(0, 0, 1)
WALL, FIRE, SUP, ZSH = FIT['wall'], FIT['fire'], 1.600, 1.140  # side wall of the engine bay, firewall, radiator support, top of the firewall
FLO, HALF = FIT['floor'], .712                                 # floor, its half width
TX = .020                                                      # middle of the tunnel: the gearbox is not quite in the middle
XI, RB = .545, .470                                            # wheel boxes behind: inner side, radius round the hub
YB0, YB1 = YR - .325, YR + .325                                # where they stand in the floor
YT = -1.772                                                    # rear end of the floor
def tun_w(y): a = np.interp(y, [-.2, .1, .5, .8], [.060, .110, .110, .165]); return a, a + np.interp(y, [-.2, .8], [.040, .075])
def tunnel(x, y):
    """Height of the gearbox tunnel above the ground."""
    top = np.interp(y, [-.20, -.05, .08, .50, .66, .80, .90], [.728, .772, .795, .800, .822, .885, .900]); a, b = tun_w(y); return FLO - .01 + (top - FLO + .01) * (1 - sstep((np.abs(x - TX) - a) / (b - a)))
RIBF = .27, .39, .51, .63
def floor_xy(Y, half=HALF, w=(-.020, -.012, .012, .020)):
    """Grid lines of the floor: beside the tunnel they follow its foot, further out they run straight along the ribs."""
    o = []
    for y in Y:
        a, b = tun_w(y); r = [np.r_[a * .4, a * .8, a, lerp(a, b, L_(0, 1, 6)[1:]), b + .010] + TX * s for s in (1, -1)]; k = np.r_[[c + d for c in RIBF if c + .021 < half for d in w], half]; o.append(np.r_[-k[::-1], -r[1][::-1], TX, r[0], k])
    X = A(o).T; return X, np.broadcast_to(A(Y, float), X.shape)
def floor_z(x, y):
    """Floor with toe board, tunnel and ribs."""
    x, y = np.asarray(x, float), np.asarray(y, float); base = FLO + .84 * hinge(y - .540, .020); r = sum(rib(np.abs(x) - c) for c in RIBF) * sstep((y - YT - .06) / .03) * sstep((.47 - y) / .03); t = tunnel(x, y); return rmaxs(base + .007 * r * (t < base), t)
def floor():
    m = MB()
    for Y, half in ((np.r_[YB1, L_(-.85, -.30, 6), L_(-.2, .4, 9), .44, .47, .50, L_(.52, .60, 5), L_(.64, .805, 6)], HALF), (np.r_[YB0, L_(YB0, YB1, 7)[1:-1], YB1], XI), (np.r_[YT, YT + .03, YT + .06, YT + .09, L_(YT + .13, YB0, 3)], HALF)):
        xx, yy = floor_xy(np.unique(np.round(Y, 4)), half); G = np.stack([xx, yy, floor_z(xx, yy)], 2); sheet(m, G, -Z_, 0, PU, 50); sheet(m, G + V(0, 0, .0016), Z_, 0, PB, 50)
    for y in (.560, -.520, -1.640):                            # sills under the floor, on the rubber mounts
        for s in (-1, 1): P = A([(s * .25, y, FLO - .012), (s * .72, y, FLO - .012)]); sweep(m, P, rpoly([(-.046, .010), (-.030, -.016, .004), (.030, -.016, .004), (.046, .010)], .2, closed=False, arc=2), Z_, caps=False, mat=PU)
    x = np.unique(np.round(L_(-HALF, HALF, 31), 4)); z0 = floor_z(x, 0 * x + .805); zt = ZSH - .008; R = [np.stack([x, 0 * x + .805, z0], 1), np.stack([x, 0 * x + FIRE - .006, z0 + .014], 1)]; k = np.r_[.10, .18, .22, .30, .34, .42, .46, .54, .58, .66, .70, .78, .84, 1]
    for t in k: z = lerp(z0 + .025, zt, t); d = .007 * sum(rib(t - c, .045, .035) for c in (.26, .50, .74)) * rib(np.abs(x) - .36, .17, .02); R.append(np.stack([x, FIRE + d, z], 1))
    G = np.stack(R); fw = MB(); sheet(fw, G, Y_, 0, PB, 40); sheet(fw, G - V(0, .0016, 0), -Y_, 0, PU, 40)
    # channel under the cowl grille, with the rubber lip the hood closes on
    x = L_(-.692, .692, 25); hb = HOOD_BACK(x) - .010; h = H(x, hb); zg = 1.236; a = np.stack([x, 0 * x + FIRE, 0 * x + zt], 1); b = np.stack([x, hb - .004, 0 * x + ZSH], 1); c = np.stack([x, hb - .004, h - .026], 1); d = np.stack([x, hb + .010, h - .025], 1); sheet(fw, rows(a, b, c, d), ('from', V(0, .48, 1.0)), 0, PB, 34)
    sheet(fw, rows(d + V(0, 0, .001), c + V(0, -.0015, .001), b + V(0, -.0015, 0), np.stack([x, WS(x, zg) - .034, 0 * x + ZSH - .004], 1), np.stack([x, WS(x, zg) - .018, 0 * x + zg - .002], 1)), ('to', V(0, .74, 1.5)), 0, PB, 34)
    for s in (-1, 1): P = A([[(s * .688, .675, ZSH - .003), (s * .688, FIRE + .004, ZSH - .003)], [(s * .757, .675, ZSH - .003), (s * .757, FIRE + .004, ZSH - .003)]]); sheet(fw, P, Z_, .0015, PB)
    q = MB(); sweep(q, d + V(0, -.002, .002), rpoly([(-.008, -.001), (.008, -.001), (.008, .005, .002), (0, .014, .004), (-.008, .005, .002)], .1, arc=2), Z_, mat='rubber'); fw.join(q); return m, fw
def bay_side():
    """Right wall of the engine bay with the shelf that carries the fender, and the wheel housing behind it."""
    m = MB(); y = np.unique(np.round(np.r_[L_(FIRE, .96, 5), .98, 1.00, L_(1.04, 1.36, 6), 1.40, 1.42, L_(1.45, SUP, 4)], 4)); xe, ze = lid_edge(y); o = np.ones_like(y); zb = np.where((y > .99) & (y < 1.41), .705, .610); R = [(xe + .003, ze - .006), (xe + .002, ze - .034), (xe - .008, ze - .044), (.620 * o, ze - .048), (.580 * o, ze - .052), (.565 * o, ze - .064)]; zt = ze - .080
    for t in (0, .12, .16, .24, .28, .46, .50, .58, .62, .80, 1): R.append((WALL + .007 * bead(t, (.20, .54), .040, .04) * sstep((y - FIRE - .05) / .03) * sstep((SUP - .05 - y) / .03), lerp(zt, zb, t)))
    G = np.stack([np.stack([x, y, z], 1) for x, z in R]); sheet(m, G, V(-1, 0, 1), 0, PB, 34); sheet(m, G[6:] + V(.0016, 0, 0), X_, 0, PU, 34)
    for q in (.88, 1.03, 1.18, 1.33, 1.48, 1.57): u, v = lid_edge(A([q])); hexhead(m, xf((float(u[0]) - .026, q, float(v[0]) - .0455), Z_), .010, .006, PB, True)
    q = G[:, -1]; sheet(m, np.stack([q[1:12], np.column_stack([q[1:12, 0], q[1:12, 1] + .001, np.minimum(q[1:12, 2], FIT['slam_z'] - .034)])]), Y_, 0, PB)
    q = np.r_[L_(SUP - .004, 1.690, 6), 1.705, 1.716, 1.722]; u, v = lid_edge(q); zs_ = FIT['slam_z'] - .016; sheet(m, rows(np.stack([u + .003, q, v - .006], 1), np.stack([u + .002, q, np.minimum(v - .020, zs_)], 1), np.stack([u - .014, q, 0 * q + zs_ - .0045], 1)), V(-1, 0, 1), 0, PB, 34)
    t = L_(math.asin((.652 - ARCH_Z) / RA), math.pi - math.asin((LOW + .012 - ARCH_Z) / RA), 26); xo = lambda yy, zz: float(smooth_side(yy, zz)) - .014; S_ = A([[[lerp(WALL, xo(YF + RA * math.cos(a), ARCH_Z + RA * math.sin(a)), k), YF + RA * math.cos(a), ARCH_Z + RA * math.sin(a)] for k in L_(0, 1, 6)] for a in t]); sheet(m, S_, ('to', V(.7, YF, ARCH_Z)), 0, PU, 50)
    for a, d in ((t[0], 1), (t[-1], -1)): yy, zz = YF + RA * math.cos(a), ARCH_Z + RA * math.sin(a); x = L_(WALL, xo(yy, zz), 6); sheet(m, rows(np.stack([x, 0 * x + yy, 0 * x + zz], 1), np.stack([x, 0 * x + yy + d * .012, 0 * x + zz - .002], 1)), -Z_, 0, PU)
    return m
RADW = .275, .640, 1.075                                       # hole for the radiator: half width, lower and upper edge
def bay_front():
    """Radiator support, slam panel and latch."""
    m = MB(); C = Func(lambda ab: np.stack([ab[:, 0], SUP + 0 * ab[:, 0], ab[:, 1]], 1), 1); _, N = C(np.array([[0., .9]])); C.sign = -1 if N[0][1] > 0 else 1; zt = FIT['slam_z'] - .020; xs = lambda z: float(smooth_side(SUP, z)) - .016; o = rpoly([(.50, .610, .02), (.50, .700, .02), (xs(.70), .700, .01), (xs(1.05), 1.05), (xs(1.07), zt - .01), (-xs(1.07), zt - .01), (-xs(1.05), 1.05), (-xs(.70), .700, .01), (-.50, .700, .02), (-.50, .610, .02)], .06)
    w, a, b = RADW; hs = [rpoly([(w, a, .02), (w, b, .02), (-w, b, .02), (-w, a, .02)], .06)] + [rpoly([(s * .335, .870, .03), (s * .335, 1.065, .03), (s * .500, 1.065, .03), (s * .500, .870, .03)], .05) for s in (-1, 1)]; hs = [ccw(h) for h in hs]
    panel(m, C, o, [(h, edge(gap=0, r=.003, fold=.010)) for h in hs], cell=.07, e=BUTT, mat=PB); panel(m, Rev(C, .0015), o, hs, cell=.10, e=BUTT, mat=PB)
    u = L_(-1, 1, 27); s = [(SUP - .012, zt - .040), (SUP - .012, zt - .006), (SUP - .006, zt), (SUP + .040, zt), (SUP + .047, zt - .007), (SUP + .078, zt - .007), (SUP + .085, zt)]; wd = lambda y: float(lid_edge(A([y]))[0][0]) - .010; R = [np.stack([u * wd(a), 0 * u + a, 0 * u + b], 1) for a, b in s]; x = u * (wd(1.71) - .006); f = np.minimum(FRONT(x, 1.10) - .026, 1.79); R += [np.stack([x, f - .010, 0 * x + zt], 1), np.stack([x, f, 0 * x + zt - .008], 1), np.stack([x, f, 0 * x + zt - .040], 1)]; sheet(m, rows(*R), ('from', V(0, 1.70, .9)), .0015, PB, 34)
    M = xf((0, 1.722, zt), Z_); plate(m, rpoly([(-.055, -.030, .010), (.055, -.030, .010), (.055, .030, .010), (-.055, .030, .010)], .1), .003, [circle2((0, 0), .013, 16)], M, .0008, 'steel_zinc', False); q = MB(); lathe(q, [(.013, .003), (.0125, -.012), (0, -.012)], 16, M, 'black_void'); [face(k, Z_) for k in q.p]; m.join(q); rbox(m, (.022, .002, .0055), (.052, .012, .003), .001, 1, M, 'steel_zinc')
    for u in (-.042, .042): hexhead(m, M @ xf((u, 0, .003)), .010, .006, 'steel_zinc', True)
    for q in (-.58, -.30, .30, .58): lathe(m, [(.016, 0), (.015, .012), (.010, .016), (0, .016)], 12, xf((q, 1.712, zt)), 'rubber')
    return m
def sill():
    """Step between the door opening and the floor, box of the sill underneath, walls beside the feet and behind the door. Right side."""
    m = MB(); y = L_(YE - .012, YD + .012, 18); xi = smooth_side(y, 0 * y + SILL) - .0775; o = np.ones_like(y); G = rows(np.stack([xi, y, o * (SILL + .0165)], 1), np.stack([xi - .003, y, o * (SILL + .026)], 1), np.stack([xi - .004, y, o * (FLO - .014)], 1), np.stack([xi - .008, y, o * (FLO - .002)], 1), np.stack([o * HALF - .004, y, floor_z(o * HALF - .004, y) + .002], 1)); sheet(m, G, ('to', V(.78, .15, 1.1)), 0, PB, 34)
    y = L_(YB1 + .100, FIRE, 22); o = np.ones_like(y); xo = smooth_side(y, o * (LOW + .008)) - .004; G = rows(np.stack([xo, y, o * (LOW + .018)], 1), np.stack([xo, y, o * LOW], 1), np.stack([xo - .003, y, o * LOW], 1), np.stack([xo - .003, y, o * (LOW + .016)], 1), np.stack([o * .670, y, o * (LOW + .020)], 1), np.stack([o * .656, y, o * (LOW + .036)], 1), np.stack([o * .654, y, floor_z(.654 * o, y) - .001], 1)); sheet(m, G, V(-.5, 0, -1), 0, PU, 34)
    for q, d in ((YB1 + .100, -1), (FIRE + .001, 1)):
        z = L_(LOW + .018, FLO + (.02 if d < 0 else .40), 6); x1 = smooth_side(q, z) - .010; sheet(m, np.stack([np.stack([lerp(.656, x1, k), 0 * z + q, z], 1) for k in (0, .5, 1)]), V(0, d, 0), 0, PU)
    z = L_(FLO - .02, 1.185, 9); a = np.stack([smooth_side(YD, z) - .0775, 0 * z + YD - .0165, z], 1); b = np.stack([0 * z + .728, 0 * z + .685, z], 1); c = np.stack([0 * z + HALF + .002, 0 * z + FIRE - .002, z], 1); sheet(m, rows(a, b, c), V(-1, 0, 0), 0, PB, 34)
    for q_ in (.10, .30): lathe(m, [(.0098, 0), (.0094, .0014), (.0070, .0020), (.0060, .0008), (0, .0008)], 12, xf((float(smooth_side(q_, SILL)) - .0818, q_, .672), X_), 'rubber', ang=30)
    return m
DI = .048                                                      # how far the inner side lies behind the outer one
YQ = lambda z: YB(z) + .006                                    # where the side turns into the tail
def side_ch(d):
    """The side seen from inside, d behind the outer one and without its pressed ribs."""
    C = Func(lambda ab: np.stack([smooth_side(ab[:, 0], ab[:, 1]) - d, ab[:, 0], ab[:, 1]], 1), 1); _, N = C(np.array([[-.9, 1.05]])); C.sign = 1 if N[0][0] < 0 else -1; return C
def side_in():
    """Inside of the body behind the door: one sheet from floor to roof with the hole of the side window, a post beside the door, box over the wheel. Right side."""
    m = MB(); zt = 1.772; z = np.r_[L_(FLO - .004, 1.19, 10), L_(1.24, zt, 10)]; C = side_ch(DI); y0 = YE - .030; w = ccw(quarter_window()); zb = FLO - .004
    o = np.vstack([np.stack([0 * z + y0, z], 1), np.stack([L_(y0, YQ(zt), 14)[1:-1], 0 * L_(0, 1, 12) + zt], 1), np.stack([YQ(z), z], 1)[::-1], np.stack([L_(YQ(zb), y0, 16)[1:-1], 0 * L_(0, 1, 14) + zb], 1)])
    f = lambda ab: .007 * sum(1 - sstep((np.abs(ab[:, 1] - c) - .016) / .010) for c in (1.00, 1.09)) * sstep((-.46 - ab[:, 0]) / .02) * sstep((ab[:, 0] + 1.60) / .02); D = Func(lambda ab: C(ab)[0] + V(1, 0, 0) * f(ab)[:, None], 1); _, N = D(np.array([[-.9, 1.05]])); D.sign = 1 if N[0][0] < 0 else -1
    panel(m, D, o, [(w, edge(gap=0, r=.004, fold=DI - .012))], us=np.r_[-1.62, -1.58, L_(-1.52, -.52, 16), -.47, -.44], vs=[.80, .88, .95, .974, .984, 1.0, 1.016, 1.026, 1.064, 1.074, 1.09, 1.106, 1.116, 1.16, 1.19, 1.22, 1.30, 1.45, 1.60, 1.70, 1.745], e=BUTT, mat=PB)
    z = np.r_[L_(FLO - .02, 1.19, 9), L_(1.23, 1.735, 9)]; a = np.stack([smooth_side(YE, z) - .0775, 0 * z + YE + .0165, z], 1); b = C(np.stack([0 * z + y0, z], 1))[0]; sheet(m, rows(a, lerp(a, b, .5) + V(-.010, 0, 0), b), V(-1, .5, 0), 0, PB, 34)
    s = 1; a0 = math.asin((FLO - ARCH_Z) / RB); t = L_(a0, math.pi - a0, 19); c, q = np.cos(t), np.sin(t); W_ = []          # box over the wheel
    for x, r in [(.775, RB), (XI + .12, RB), (XI + .036, RB), *[(XI + .032 - .032 * math.sin(a), RB - .032 + .032 * math.cos(a)) for a in L_(0, np.pi / 2, 5)][1:]]: W_.append(np.stack([0 * t + x, YR + r * c, np.maximum(ARCH_Z + r * q, FLO)], 1))
    W_.append(np.stack([0 * t + XI, W_[-1][:, 1], 0 * t + FLO], 1)); sheet(m, np.stack(W_), ('from', V(.7, YR, .6)), 0, PB, 40)
    t = L_(math.asin((LOW + .012 - ARCH_Z) / RA_R), math.pi - math.asin((.677 - ARCH_Z) / RA_R), 26); xo = lambda yy, zz: float(smooth_side(yy, zz)) - .014; P_ = lambda a: (YR + RA_R * math.cos(a), ARCH_Z + RA_R * math.sin(a)); G = A([[[k, *P_(a)] for k in (XI + .004, .60, .66, .72, .77, xo(*P_(a)))] for a in t]); sheet(m, G, ('to', V(.7, YR, ARCH_Z)), 0, PU, 50)
    g = np.stack([G[:, 0], np.stack([0 * t + XI + .004, G[:, 0, 1], np.maximum(np.minimum(G[:, 0, 2], .720), .60)], 1)]); g[1, :, 2] = np.minimum(g[1, :, 2], g[0, :, 2]); sheet(m, g, X_, 0, PU); sheet(m, g - V(.0016, 0, 0), -X_, 0, PU)
    x = L_(.655, .78, 4)                                       # floor beside the wheel boxes, and the closing sheets under the rear corner
    for y0_, y1_ in ((YT, YB0), (YB1, YE - .010)): y = L_(y0_, y1_, 6); e = MB(); P = np.stack([np.stack([0 * y + q_, y, 0 * y + FLO], 1) for q_ in L_(HALF - .002, .790, 3)]); sheet(e, P, Z_, 0, PB); sheet(e, P - V(0, 0, .0016), -Z_, 0, PU); m.join(e)
    y = L_(YR - RA_R + .003, -1.700, 4); z = 0 * y + .672; P = np.stack([np.stack([smooth_side(y, z) - .010, y, z], 1), np.stack([0 * y + .66, y, z], 1), np.stack([0 * y + .655, y, 0 * y + FLO - .002], 1)]); sheet(m, P, V(0, 0, -1), 0, PU, 34); return m
def tail_in():
    """Frame of the rear door seen from inside, its step with the rubber, the valance under it."""
    m = MB(); s = MB(); L = ccw(gate_loop(.045)); n = normals2(L); n = n if abs(area2(L + n * .01)) > abs(area2(L)) else -n; pr = [(.0042, .010), (.0042, .022), (.0020, .0242), (-.0105, .0248), (-.0125, .0265), (-.0130, .046)]
    sheet(m, rows(*[TAIL(L + n * e, -d)[0] for e, d in pr]), ('to', V(0, -1.79, 1.2)), 0, PB, 34, cv=True); P, N = TAIL(L + n * -.0065, -.0262); sweep(s, P, circle2((0, .0045), .0066, 8), N, True, mat='rubber')
    z = np.r_[L_(FLO + .004, 1.19, 9), L_(1.24, 1.765, 9)]; X = lambda z: side_ch(DI)(np.stack([YQ(z), z], 1))[0]; e = X(z); C = Rev(TAIL, .046); xe = e[:, 0] - .002; o = np.vstack([np.stack([xe, z], 1), np.stack([L_(xe[-1], -xe[-1], 14)[1:-1], 0 * L_(0, 1, 12) + z[-1]], 1), np.stack([-xe, z], 1)[::-1], np.stack([L_(-xe[0], xe[0], 14)[1:-1], 0 * L_(0, 1, 12) + z[0]], 1)])
    panel(m, C, o, [(ccw(L + n * -.0130), edge(gap=0, r=.001, fold=.004, seg=1))], cell=.10, e=BUTT, mat=PB)
    q = C(np.stack([xe, z], 1))[0]; [sheet(m, rows(e * V(k, 1, 1), q * V(k, 1, 1)), V(-k, .5, 0), 0, PB) for k in (1, -1)]
    x = L_(-.76, .76, 16); yb = REAR(x, .67) + .012; sheet(m, rows(np.stack([x, yb, 0 * x + .667], 1), np.stack([x, yb + .010, 0 * x + .664], 1), np.stack([x, 0 * x + YT, 0 * x + .668], 1), np.stack([x, 0 * x + YT + .004, 0 * x + FLO - .002], 1)), V(0, .4, -1), 0, PU, 34); return m, s
def gate_inner():
    """Inside of the rear door with its latch; the straps outside are bolted through it."""
    m = MB(); o = offset2(ccw(gate_loop(.045)), .0035); C0 = Rev(TAIL, .034); f = lambda ab: .009 * (1 - sstep((np.abs(ab[:, 0]) - .43) / .018)) * (1 - sstep((np.abs(ab[:, 1] - .955) - .190) / .018)); C = Func(lambda ab: C0(ab)[0] + V(0, -1, 0) * f(ab)[:, None], 1); _, N = C(np.array([[0., .70]])); C.sign = 1 if N[0][1] > 0 else -1
    panel(m, C, o, [(ccw(offset2(ccw(back_window()), .004)), edge(gap=0, r=.004, fold=.018))], us=[-.57, -.54, -.50, -.449, -.438, -.429, *L_(-.36, .36, 7), .429, .438, .449, .50, .54, .57], vs=[.715, .735, .748, .757, .766, .82, .90, .98, 1.06, 1.12, 1.144, 1.153, 1.162, 1.19, 1.21, 1.24, *L_(1.30, 1.66, 5), 1.71], e=edge(gap=0, r=.005, fold=.014), mat=PB)
    P, N = C0(np.array([[.520, .905], [.578, .905]])); rbox(m, P[0] + V(0, .012, 0), (.070, .024, .120), .004, 2, None, 'steel_zinc'); rbox(m, (.590, P[1][1] - .012, .905), (.026, .022, .030), .003, 1, None, 'steel_bare'); [hexhead(m, xf(P[0] + V(u, .024, v), Y_), .010, .005, 'steel_zinc', False) for u in (-.024, .024) for v in (-.045, .045)]
    b = MB(); y = float(TAIL(np.array([[.625, .905]]), -.020)[0][0, 1]); rbox(b, (.6085, y + .003, .905), (.006, .040, .075), .002, 1, None, 'steel_zinc'); tube(b, smooth_path(A([(.606, y - .008, .905), (.594, y - .008, .905), (.592, y + .004, .905), (.594, y + .014, .905), (.606, y + .014, .905)]), n=11), .0045, 8, 'steel_bare'); return m, b
def make():
    o = {}; o['jamb'], o['jseal'] = jamb(); o['door'] = door_inner(); o['latch_d'], o['latch_b'] = latch(); o['hood'] = hood_inner(); o['floor'], o['fire'] = floor(); o['side'] = bay_side(); o['front'] = bay_front(); o['sill'] = sill(); o['quarter'] = side_in(); o['tail'], o['tseal'] = tail_in(); o['gate'], o['striker'] = gate_inner(); return o
def build(s, B):
    o = B.cached('inner', make, 'common_inner', 'hauler_inner', 'quarry_inner'); h = s.h; f = V(-1, 1, 1); L = lambda m: m.mirrored(); two = lambda k: MB().join(o[k]).join(L(o[k])); G = h['hatch'], 'hinge_tailgate'
    s.add('body_shuts', two('jamb').join(two('sill'))); s.add('seal_doors', two('jseal')); s.add('body_front', two('side').join(o['front']).join(o['fire'])); s.add('body_floor', o['floor']); s.add('body_strikers', two('latch_b').join(o['striker'])); s.add('body_trunk', two('quarter').join(o['tail'])); s.add('seal_tailgate', o['tseal'])
    s.add('hood_inner', o['hood'], h['hood'], 'hinge_hood'); s.add('tailgate_inner', o['gate'], *G)
    for S_, F_ in (('r', lambda m: m), ('l', L)): dh = h['door'] * (f if S_ == 'l' else 1); s.add('door_inner_' + S_, F_(o['door']), dh, 'hinge_door_' + S_); s.add('door_latch_' + S_, F_(o['latch_d']), dh, 'hinge_door_' + S_)
