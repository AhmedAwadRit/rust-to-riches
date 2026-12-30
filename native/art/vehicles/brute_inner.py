"""What the skin of the Brute hides: door shuts, front end, one floor from the toe board over the axle to the tail, wheel boxes, inner sides, trunk and its lid."""
from common_inner import jamb, door_inner, latch, hood_inner, PB, PU
from hauler_inner import rib, bead, rmaxs, lid_edge
import common_trunk as T
import common_inner as CI_
from car import *
from kit import *
L_ = np.linspace; X_, Y_, Z_ = V(1, 0, 0), V(0, 1, 0), V(0, 0, 1)
WALL, FIRE, SUP, ZSH = FIT['wall'], FIT['fire'], 1.840, .885   # side wall of the engine bay, firewall, radiator support, top of the firewall
FLO, HALF = FIT['floor'], .720                                 # floor, its half width in front
XI, RB = .603, .442                                            # wheel boxes behind: inner side, radius
PAN = (-2.40, .490), (-1.665, .490), (-1.560, .590), (-1.120, .590), (-1.070, .583), (-1.000, .552), (-.900, .508), (-.800, .478), (-.664, .466), (-.640, FLO)       # floor behind the front seats: heel board, under the rear seat, over the axle, trunk
YH, YTR = PAN[-1][0], -2.215                                   # heel board, rear end of the trunk floor
SEAT = lambda z: -1.075 - (np.asarray(z, float) - .590) * .56   # sheet metal behind the backrest
SHELF = .862                                                   # sheet metal under the shelf
T.SEAT, T.SHELF, T._arch = SEAT, SHELF, lambda y: np.where(np.abs(y - YR) < RB, ARCH_Z + np.sqrt(np.maximum(RB ** 2 - (y - YR) ** 2, 0)) - .010, .452)
def tun_w(y): a = np.interp(y, [-.5, 0, .4, .62, .84], [.075, .085, .115, .150, .205]); return a, a + np.interp(y, [-.5, .84], [.050, .070])
def tunnel(x, y):
    """Height of the gearbox tunnel above the ground."""
    top = np.interp(y, [-.80, -.64, -.30, 0, .38, .50, .60, .70, .84], [.440, .452, .464, .480, .514, .546, .566, .596, .646]); a, b = tun_w(y); return FLO - .01 + (top - FLO + .01) * (1 - sstep((np.abs(x) - a) / (b - a)))
RIBF = .305, .415, .525, .635
def floor_xy(Y, half=HALF, w=(-.020, -.012, .012, .020)):
    """Grid lines of the floor: beside the tunnel they follow its foot, further out they run straight along the ribs."""
    o = []
    for y in Y: a, b = tun_w(y); r = np.r_[a * .4, a * .8, a, lerp(a, b, L_(0, 1, 6)[1:]), b + .008, [c + d for c in RIBF if c + .021 < half for d in w], half]; o.append(np.r_[-r[::-1], 0, r])
    X = A(o).T; return X, np.broadcast_to(A(Y, float), X.shape)
def floor_z(x, y):
    """Floor with toe board, tunnel and ribs; behind the front seats it climbs over the axle and drops again into the trunk."""
    x, y = np.asarray(x, float), np.asarray(y, float); base = np.where(y > YH, FLO + .86 * hinge(y - .565, .020), np.interp(y, *zip(*PAN))); r = sum(rib(np.abs(x) - c) for c in RIBF) * (sstep((y + .56) / .03) * sstep((.49 - y) / .03) + sstep((y - YTR - .05) / .03) * sstep((-1.700 - y) / .03)); t = np.where(y > -.80, tunnel(x, y), 0); return rmaxs(base + .007 * r * (t < base), t)
def floor():
    m = MB(); a = RB + .006
    for Y, half in ((np.r_[L_(YH, .4, 12), .43, .46, .49, .52, L_(.545, .620, 5), L_(.66, .84, 5)], HALF), (np.r_[YR + a, -.880, -.80, -.73, -.664, -.657, -.648, YH], .885), (np.r_[YR - a, -1.735, -1.70, -1.665, -1.640, -1.585, -1.560, L_(-1.45, -1.12, 4), -1.07, -1.0, -.95, YR + a], XI), (np.r_[YTR, YTR + .05, YTR + .08, -2.0, YR - a], .885)):
        xx, yy = floor_xy(np.unique(np.round(Y, 4)), half); zz = floor_z(xx, yy); xx = np.clip(xx, .020 - smooth_side(yy, zz), smooth_side(yy, zz) - .020); G = np.stack([xx, yy, zz], 2); sheet(m, G, -Z_, 0, PU, 40); sheet(m, G + V(0, 0, .0016), Z_, 0, PB, 40)
    for y in (.620, -.340):                                    # brackets under the floor that sit on the rubber mounts of the frame
        for s in (-1, 1): P = A([(s * .470, y, FLO - .003), (s * .80, y, FLO - .003)]); sweep(m, P, rpoly([(-.050, .003), (-.040, -.004), (.040, -.004), (.050, .003)], .2, closed=False), Z_, caps=False, mat=PU)
    x = np.unique(np.round(np.r_[L_(-HALF, HALF, 31), 0], 4)); z0 = floor_z(x, 0 * x + .84); zt = ZSH - .008; R = [np.stack([x, 0 * x + .84, z0], 1), np.stack([x, 0 * x + FIRE - .006, z0 + .012], 1)]; k = np.r_[.10, .18, .22, .30, .34, .42, .46, .54, .58, .66, .70, .78, .84, 1]
    for t in k: z = lerp(z0 + .022, zt, t); d = .007 * sum(rib(t - c, .045, .035) for c in (.26, .50, .74)) * rib(np.abs(x) - .43, .16, .02); R.append(np.stack([x, FIRE + d, z], 1))
    G = np.stack(R); fw = MB(); sheet(fw, G, Y_, 0, PB, 40); sheet(fw, G - V(0, .0016, 0), -Y_, 0, PU, 40)
    # channel under the cowl grille, with the rubber lip the hood closes on
    x = L_(-.692, .692, 25); hb = HOOD_BACK(x) - .010; h = H(x, hb); zg = .932; a = np.stack([x, 0 * x + FIRE, 0 * x + zt], 1); b = np.stack([x, hb - .004, 0 * x + ZSH], 1); c = np.stack([x, hb - .004, h - .026], 1); d = np.stack([x, hb + .010, h - .025], 1); sheet(fw, rows(a, b, c, d), ('from', V(0, .48, .70)), 0, PB, 34)
    yg = lambda z, q: np.minimum(WS(x, z) - q, hb - .016); sheet(fw, rows(d + V(0, 0, .001), c + V(0, -.0015, .001), b + V(0, -.0015, 0), np.stack([x, yg(zg, .050), 0 * x + ZSH - .004], 1), np.stack([x, yg(zg, .020), 0 * x + zg - .010], 1)), ('to', V(0, .80, 1.3)), 0, PB, 34)
    for s in (-1, 1): P = A([[(s * .688, .770, ZSH - .003), (s * .688, FIRE + .004, ZSH - .003)], [(s * .770, .770, ZSH - .003), (s * .770, FIRE + .004, ZSH - .003)]]); sheet(fw, P, Z_, .0015, PB)
    q = MB(); sweep(q, d + V(0, -.002, .002), rpoly([(-.008, -.001), (.008, -.001), (.008, .005, .002), (0, .014, .004), (-.008, .005, .002)], .1, arc=2), Z_, mat='rubber'); fw.join(q); return m, fw
AF = lambda z: math.asin((z - ARCH_Z) / RA)
def bay_side():
    """Right wall of the engine bay with the shelf that carries the fender, and the wheel housing behind it."""
    m = MB(); y = np.unique(np.round(np.r_[L_(FIRE, 1.03, 5), 1.05, 1.07, 1.10, L_(1.16, 1.70, 10), SUP], 4)); xe, ze = lid_edge(y); o = np.ones_like(y); zb = np.interp(y, [1.05, 1.10], [.490, .660]); R = [(xe + .003, ze - .006), (xe + .002, ze - .034), (xe - .008, ze - .044), (.655 * o, ze - .048), (.620 * o, ze - .052), (.605 * o, ze - .062)]; zt = ze - .076
    for t in (0, .12, .16, .24, .28, .46, .50, .58, .62, .80, 1): R.append((WALL + .007 * bead(t, (.20, .54), .040, .04) * sstep((y - FIRE - .05) / .03) * sstep((SUP - .05 - y) / .03), lerp(zt, zb, t)))
    G = np.stack([np.stack([x, y, z], 1) for x, z in R]); sheet(m, G, V(-1, 0, 1), 0, PB, 34); sheet(m, G[6:] + V(.0016, 0, 0), X_, 0, PU, 34)
    for q in (.92, 1.10, 1.28, 1.46, 1.64, 1.82, 2.00, 2.17): u, v = lid_edge(A([q])); hexhead(m, xf((float(u[0]) - .026, q, float(v[0]) - .0455), Z_), .010, .006, PB, True) if q < SUP else None
    zc = FIT['slam_z'] - .028; e = G[:7, -1] * V(1, 0, 1) + V(0, SUP + .0012, 0); e = e[e[:, 2] > zc]; e = np.vstack([e, [[WALL, SUP + .0012, zc]]]); b = e * V(1, 1, 0) + V(0, 0, zc); sheet(m, rows(e, b), Y_, 0, PB); sheet(m, rows(e, b) - V(0, .0016, 0), -Y_, 0, PB)          # front end of the shelf, down to the cover over the radiator
    q = np.r_[L_(SUP - .004, 2.16, 11), 2.19, 2.215, 2.235]; u, v = lid_edge(q); zs_ = FIT['slam_z'] - .016; sheet(m, rows(np.stack([u + .003, q, v - .006], 1), np.stack([u + .002, q, np.minimum(v - .020, zs_ + .02)], 1), np.stack([u - .003, q, 0 * q + zs_ + .002], 1), np.stack([u - .016, q, 0 * q + zs_ - .0045], 1)), V(-1, 0, 1), 0, PB, 34)
    t = L_(AF(.318), math.pi - AF(LOW + .012), 32); xo = lambda yy, zz: float(smooth_side(yy, zz)) - .014; C_ = lambda a: (YF + RA * math.cos(a), ARCH_Z + RA * math.sin(a)); S_ = A([[[lerp(WALL, xo(*C_(a)), k), *C_(a)] for k in L_(0, 1, 6)] for a in t]); sheet(m, S_, ('to', V(.8, YF, ARCH_Z)), 0, PU, 50); sheet(m, S_ + (S_ - V(0, YF, ARCH_Z)) * V(0, .004, .004), ('from', V(.8, YF, ARCH_Z)), 0, PU, 50)
    for a, d in ((t[0], 1), (t[-1], -1)): yy, zz = C_(a); x = L_(WALL, xo(yy, zz), 6); sheet(m, rows(np.stack([x, 0 * x + yy, 0 * x + zz], 1), np.stack([x, 0 * x + yy + d * .012, 0 * x + zz - .002], 1)), -Z_, 0, PU)
    y = L_(YF + RA * math.cos(AF(.318)) - .002, 2.150, 7); x1 = smooth_side(y, 0 * y + .33) - .012; sheet(m, rows(*[np.stack([lerp(WALL, x1, k), y, np.interp(y, [1.93, 2.15], [.318, .312])], 1) for k in (0, .35, .7, 1)]), -Z_, 0, PU, 50); q = np.stack([0 * y + WALL, y, 0 * y + .316], 1); sheet(m, rows(q, q + V(0, 0, .16)), -X_, 0, PU); sheet(m, rows(q, q + V(0, 0, .16)) + V(.0016, 0, 0), X_, 0, PU)          # splash pan in front of the wheel
    # apron between the wheel housing and the wall: its edge follows the arch, the suspension arms pass under it
    t = L_(AF(.655), AF(.42), 7); w = A([[[WALL + .001, *C_(a)], [WALL + .001, C_(a)[0], .660]] for a in t]); sheet(m, w, X_, 0, PU); sheet(m, w - V(.0016, 0, 0), -X_, 0, PB); w = w * V(1, -1, 1) + V(0, 2 * YF, 0); sheet(m, w, X_, 0, PU); sheet(m, w - V(.0016, 0, 0), -X_, 0, PB); return m
RADW = .300, .412, .752                                        # hole for the radiator: half width, lower and upper edge
def bay_front():
    """Radiator support, the long cover over it, latch."""
    m = MB(); C = Func(lambda ab: np.stack([ab[:, 0], SUP + 0 * ab[:, 0], ab[:, 1]], 1), 1); _, N = C(np.array([[0., .6]])); C.sign = -1 if N[0][1] > 0 else 1; zt = FIT['slam_z'] - .020; xs = lambda z: float(smooth_side(SUP, z)) - .016; h_ = [(.322, .385, .012), (.322, .492, .012), (.585, .492, .02), (.585, .622, .01), (xs(.626), .622, .01), (xs(.75), zt - .004)]; o = rpoly(h_ + [(-q[0],) + q[1:] for q in h_[::-1]], .06)
    w, a, b = RADW; hs = [rpoly([(w, a, .02), (w, b, .02), (-w, b, .02), (-w, a, .02)], .06)] + [rpoly([(s * .355, .535, .03), (s * .355, .725, .03), (s * .540, .725, .03), (s * .540, .535, .03)], .05) for s in (-1, 1)]; hs = [ccw(h) for h in hs]
    panel(m, C, o, [(h, edge(gap=0, r=.003, fold=.010)) for h in hs], cell=.07, e=BUTT, mat=PB); panel(m, Rev(C, .0015), o, hs, cell=.10, e=BUTT, mat=PB)
    u = L_(-1, 1, 27); y1 = 2.16; s = [(SUP - .008, zt - .040), (SUP - .008, zt - .006), (SUP - .002, zt), (SUP + .034, zt), (SUP + .042, zt - .007), (SUP + .100, zt - .007), (SUP + .108, zt), (SUP + .150, zt), (SUP + .158, zt - .007), (SUP + .290, zt - .007), (SUP + .298, zt)]; wd = lambda y: float(lid_edge(A([y]))[0][0]) - .012; R = [np.stack([u * wd(a), 0 * u + a, 0 * u + b], 1) for a, b in s]; x = u * (wd(2.16) - .004); f = np.minimum(FRONT(x, .77) - .034, 2.262); R += [np.stack([x, f - .010, 0 * x + zt], 1), np.stack([x, f, 0 * x + zt - .008], 1), np.stack([x, f, 0 * x + zt - .026], 1)]; sheet(m, rows(*R), ('from', V(0, 2.0, .6)), .0015, PB, 34)
    M = xf((0, LATCH, zt), Z_); plate(m, rpoly([(-.055, -.030, .010), (.055, -.030, .010), (.055, .030, .010), (-.055, .030, .010)], .1), .003, [circle2((0, 0), .013, 16)], M, .0008, 'steel_zinc', False); q = MB(); lathe(q, [(.013, .003), (.0125, -.012), (0, -.012)], 16, M, 'black_void'); [face(k, Z_) for k in q.p]; m.join(q); rbox(m, (.022, .002, .0055), (.052, .012, .003), .001, 1, M, 'steel_zinc')
    for u in (-.042, .042): hexhead(m, M @ xf((u, 0, .003)), .010, .006, 'steel_zinc', True)
    for q in (-.56, -.28, .28, .56): lathe(m, [(.016, 0), (.015, .010), (.010, .014), (0, .014)], 12, xf((q, 2.185, zt)), 'rubber')
    return m
LATCH = float(on(HOOD, (0, HD.y(1.672)), -.016, V(1, 0, 0))[1, 3])                 # where the pin of the hood comes down
def sill():
    """Step between the door opening and the floor, box of the sill underneath, walls beside the feet and behind the door. Right side."""
    m = MB(); y = L_(YE - .012, YD + .012, 18); xi = smooth_side(y, 0 * y + SILL) - .0775; o = np.ones_like(y); G = rows(np.stack([xi, y, o * (SILL + .0165)], 1), np.stack([xi - .004, y, o * (SILL + .0185)], 1), np.stack([xi - .012, y, o * (SILL + .0160)], 1), np.stack([xi - .034, y, o * (FLO + .006)], 1), np.stack([xi - .042, y, o * (FLO + .002)], 1), np.stack([o * HALF - .004, y, np.where(y > YH, floor_z(o * HALF - .004, y), FLO) + .002], 1)); sheet(m, G, V(-.4, 0, 1), 0, PB, 34)
    y = L_(YR + RB + .006, FIRE + .20, 24); o = np.ones_like(y); xo = smooth_side(y, o * (LOW + .008)) - .004; G = rows(np.stack([xo, y, o * (LOW + .018)], 1), np.stack([xo, y, o * LOW], 1), np.stack([xo - .003, y, o * LOW], 1), np.stack([xo - .003, y, o * (LOW + .012)], 1), np.stack([o * .800, y, o * (LOW + .013)], 1), np.stack([o * .770, y, o * (LOW + .001)], 1), np.stack([o * .700, y, o * (LOW + .001)], 1), np.stack([o * .690, y, np.where(y > YH, np.maximum(floor_z(.690 * o, y), FLO), FLO) - .001], 1)); sheet(m, G, V(-.5, 0, -1), 0, PU, 34)
    z = L_(FLO - .02, ZSH, 8); a = np.stack([smooth_side(YD, z) - .0775, 0 * z + YD - .0165, z], 1); b = np.stack([0 * z + .755, 0 * z + .822, z], 1); c = np.stack([0 * z + HALF + .002, 0 * z + FIRE - .002, z], 1); sheet(m, rows(a, b, c), V(-1, 0, 0), 0, PB, 34); x1 = smooth_side(FIRE + .004, z) - .012; sheet(m, np.stack([np.stack([lerp(HALF - .01, x1, k), 0 * z + FIRE + .004, z], 1) for k in (0, .5, 1)]), Y_, 0, PU)
    for q_ in (.10, .30): lathe(m, [(.0098, 0), (.0094, .0014), (.0070, .0020), (.0060, .0008), (0, .0008)], 12, xf((float(smooth_side(q_, SILL)) - .0810, q_, SILL + .0188), Z_), 'rubber', ang=30)
    return m
DI = .048                                                      # how far the inner side lies behind the outer one
def side_ch(d):
    """The side seen from inside, d behind the outer one and without its pressed ribs."""
    C = Func(lambda ab: np.stack([smooth_side(ab[:, 0], ab[:, 1]) - d, ab[:, 0], ab[:, 1]], 1), 1); _, N = C(np.array([[-.8, .85]])); C.sign = 1 if N[0][0] < 0 else -1; return C
def side_in():
    """Inside of the body beside the rear seat: one sheet from floor to roof with the hole of the quarter window, a post beside the door, box over the wheel. Right side."""
    m = MB(); C = side_ch(DI); y0 = YE - .030; w = ccw(quarter_window()); r = RB + .004; roof = lambda y: float(RAIL_ROOF(y)) - .046; cs = c_seam(.04)[2:-1]; n = normals2(cs); n = n if n[len(n) // 2] @ V(1, 0) > 0 else -n; cp = cs + n * .036; cp = cp[(cp[:, 1] > .90) & (cp[:, 1] < roof(-.80) - .02)]; cp = cp[np.argsort(-cp[:, 1])]
    a = L_(math.acos((-1.400 - YR) / r), AF_(FLO + .004, r), 16); up = L_(y0, -.80, 8)
    o = np.vstack([[[y0, z] for z in L_(FLO, roof(y0), 14)], [[y, roof(y)] for y in up[1:]], cp, [[-1.400, .905], [-1.400, .85]], np.stack([YR + r * np.cos(a), ARCH_Z + r * np.sin(a)], 1), [[y, FLO + .004] for y in L_(YR + r, y0, 6)[1:-1]]])
    panel(m, C, o, [(w, edge(gap=0, r=.004, fold=DI - .012))], us=np.r_[L_(-1.36, -.62, 14), -.59], vs=np.r_[L_(.32, .86, 10), .885, .90, L_(.96, 1.16, 5), 1.195], e=BUTT, mat=PB)
    z = np.r_[L_(FLO - .02, .90, 9), L_(.94, roof(YE - .01), 7)]; p = np.stack([smooth_side(YE, z) - .0775, 0 * z + YE + .0165, z], 1); b = C(np.stack([0 * z + y0, z], 1))[0]; sheet(m, rows(p, lerp(p, b, .5) + V(-.008, 0, 0), b), V(-1, .5, 0), 0, PB, 34)
    t = L_(AF_(FLO, RB), math.pi - AF_(.485, RB), 22); c, q = np.cos(t), np.sin(t); yy, zz = YR + RB * c, ARCH_Z + RB * q; W_ = [np.stack([smooth_side(yy, zz) - DI + .004, yy, zz], 1), np.stack([0 * t + .76, yy, zz], 1), np.stack([0 * t + XI + .036, yy, zz], 1)]          # box over the wheel
    W_ += [np.stack([0 * t + XI + .032 - .032 * math.sin(a), YR + (RB - .032 + .032 * math.cos(a)) * c, ARCH_Z + (RB - .032 + .032 * math.cos(a)) * q], 1) for a in L_(0, np.pi / 2, 5)[1:]]; W_.append(np.stack([0 * t + XI, W_[-1][:, 1], np.minimum(W_[-1][:, 2], np.where(yy > -1.0, .455, .485))], 1)); sheet(m, np.stack(W_), ('from', V(.8, YR, .4)), 0, PB, 40)
    t = L_(AF_(LOW + .012, RA_R), math.pi - AF_(ZA + .010, RA_R), 32); xo = lambda yy, zz: float(smooth_side(yy, zz)) - .014; P_ = lambda a: (YR + RA_R * math.cos(a), ARCH_Z + RA_R * math.sin(a)); G = A([[[k, *P_(a)] for k in (XI + .004, .66, .72, .78, .84, xo(*P_(a)))] for a in t]); sheet(m, G, ('to', V(.8, YR, ARCH_Z)), 0, PU, 50)
    g = np.stack([G[:, 0], np.stack([0 * t + XI + .004, G[:, 0, 1], np.minimum(G[:, 0, 2], np.where(G[:, 0, 1] > -1.0, .450, .480))], 1)]); sheet(m, g, X_, 0, PU)
    for y1_, y2_, zf in ((YTR, YR - RA_R - .002, .488), (YR + RA_R + .002, YE - .010, None)):           # closing sheets between the floor and the outer skin
        y = L_(y1_, y2_, 6); z = 0 * y + (ZA + .010 if zf else LOW + .016); H = [np.stack([lerp(smooth_side(y, z) - .010, .640, k), y, z], 1) for k in (0, .5, 1)] + [np.stack([0 * y + .630, y, 0 * y + (zf or FLO) - .003], 1)]; [h.__setitem__((slice(None), 1), np.maximum(h[:, 1], apron_y(h[:, 0]) + .008)) for h in H[:3]]; sheet(m, rows(*H), -Z_, 0, PU, 34) if zf else None
    return m
def AF_(z, r): return math.asin((z - ARCH_Z) / r)
ZA = .335                                                      # lower edge of the side behind the rear wheel
def corner_walls(m):
    """Upright sheet at the four corners of the trunk opening, from under the skin down into the gutter: there three skins meet and none of them has a fold that reaches round."""
    L = lid_loop(); L = resample(np.vstack([L, L[:1]]), n=600)[:-1]; P, N = LIDC(L); d = normals2(L); d = d if inside(L, L[:1] + d[:1] * 1e-3)[0] else -d; Q, _ = LIDC(L + d * 1e-3); T_ = unit(P - Q); x, y = np.abs(L[:, 0]).max(), L[:, 1]
    for sx in (-1, 1):
        for ye in (y.min(), y.max()):
            i = np.nonzero(np.hypot(L[:, 0] - sx * x, y - ye) < .075)[0]; j = np.nonzero(np.diff(i) > 1)[0]; i = np.roll(i, -(j[0] + 1)) if len(j) else i; p, n, u = P[i], N[i], T_[i]; sheet(m, rows(p + u * .0052 - n * .0010, p + u * .0050 - n * .0070, p + u * .0040 - n * .0150), ('to', V(0, -1.85, .90)), 0, 'paint_body', 60)
def apron_y(x, z=.345):
    """Where the apron is at a distance x from the middle."""
    w = np.linspace(YR - RA - .02, float(YB(z)) - 1.10, 400); P, _ = SIDE(np.stack([w, 0 * w + z], 1)); P = P[P[:, 0] > 0]; i = np.argsort(P[:, 0]); return np.interp(np.abs(x), P[i, 0], P[i, 1])
def tail_edge(m):
    """Lower edge of the apron, turned in and up to the floor. It follows the apron round the corners; the shared one runs straight across and would come through there."""
    x = L_(-.80, .80, 25); y = apron_y(x); o = np.ones_like(x)
    sheet(m, rows(np.stack([x, y + .005, o * .3375], 1), np.stack([x, y + .030, o * .336], 1), np.stack([x, y + .036, o * .370], 1), np.stack([x * .9, o * -2.05, o * .450], 1)), V(0, .3, -1), 0, PU, 40)
CI_.valance = tail_edge
def under_card(m):
    """The inner face of the door 6 mm further out where the door card covers it: after the thinning the two would touch, and paint shows through the card."""
    L = CI_.DGAP(); n = 0
    for q in m.p:
        P = np.array(q['P'], float); ab = P[:, 1:]; d = smooth_side(ab[:, 0], ab[:, 1]) - P[:, 0]; w = sstep((dist_poly(L, ab) - .035) / .025) * (d > .060) * sstep((.885 - ab[:, 1]) / .020); P[:, 0] += .006 * w; q['P'] = P; n += int((w > .5).sum())
    assert n > 50, n; return m
def kick_side(m):
    """The step between sill and toe board, beside the feet, is trimmed and not painted."""
    part = lambda q, w: {**q, **{n: None if q[n] is None else np.asarray(q[n])[w] for n in ('F', 'UV', 'N')}}
    for i, q in enumerate(list(m.p)):
        if q['mat'] != 'paint_body': continue
        P, F = np.asarray(q['P']), np.asarray(q['F']); c = P[F].mean(1); N = unit(np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]])); k = (c[:, 0] < .742) & (c[:, 1] > .50) & (np.abs(N[:, 0]) > .5)
        if k.any(): m.p[i] = part(q, ~k); m.p.append({**part(q, k), 'mat': 'plastic_trim'})
    return m
def make():
    o = {}; o['jamb'], o['jseal'] = jamb(); o['door'] = under_card(door_inner()); o['latch_d'], o['latch_b'] = latch(z=.62); o['hood'] = hood_inner(); o['floor'], o['fire'] = floor(); o['side'] = bay_side(); o['front'] = bay_front(); o['sill'] = kick_side(sill()); o['quarter'] = side_in(); o['rear'], o['rseal'] = T.trunk_body(); corner_walls(o['rear']); o['lid'], o['arms'] = T.lid_inner(); return o
def build(s, B):
    o = B.cached('inner', make, 'common_inner', 'common_trunk', 'hauler_inner', 'brute_inner'); h = s.h; f = V(-1, 1, 1); L = lambda m: m.mirrored(); two = lambda k: MB().join(o[k]).join(L(o[k])); G = h['hatch'], 'hinge_trunk'
    s.add('body_shuts', two('jamb').join(two('sill'))); s.add('seal_doors', two('jseal')); s.add('body_front', two('side').join(o['front']).join(o['fire'])); s.add('body_floor', o['floor']); s.add('body_strikers', two('latch_b')); s.add('body_trunk', two('quarter').join(o['rear'])); s.add('seal_trunk', o['rseal'])
    s.add('hood_inner', o['hood'], h['hood'], 'hinge_hood'); s.add('trunk_inner', o['lid'], *G); s.add('trunk_arms', o['arms'], *G)
    for S_, F_ in (('r', lambda m: m), ('l', L)): dh = h['door'] * (f if S_ == 'l' else 1); s.add('door_inner_' + S_, F_(o['door']), dh, 'hinge_door_' + S_); s.add('door_latch_' + S_, F_(o['latch_d']), dh, 'hinge_door_' + S_)
