"""Outside sheet metal of the Magpie, cut out of the one surface in magpie_shape: two sides, a nose with the scuttle, a tail with the deck, and between them hood, doors and trunk lid."""
from common_skin import layers_for
from car import *
from kit import *
W = lambda lo, hi, n: np.linspace(lo, hi, n)
def zlevels(sill=False, n=8):
    """Grid lines that follow crease and rolled edge on their way up."""
    L = ([lambda w, z=z: np.full(np.shape(w), z) for z in (.184, .200, .218, .236)] if sill else []) + [lambda w, t=t: lerp(.285, zs(w) - .050, t) for t in W(0, 1, n)]
    return L + [lambda w, d=d: zs(w) + d for d in (-.034, -.020, -.009, 0, .009, .022)] + [lambda w, a=a: ZR(w) + RC * math.radians(a) for a in (2, 13, 24, 35, 45, 57, 69, 81, 93)]
def near(q, d=.0018):
    """A line with one more point close to each end: where it meets a butted seam the gap would close slowly instead of at once."""
    return A(q)          # the kit now slides such corners along the seam by itself
def post(y, top):
    """Heights along the door gap from the sill to the seam, close together where the side starts to roll over."""
    k = float(ZR(y)) - .02; return np.r_[W(SILL, k, 11), W(k, top, 6)[1:]]
def across(y, n=15):
    """The door gap over the rolled edge, from the seam to the glass slot, in the side chart."""
    return near(np.stack([np.full(n, y), W(float(seam_b(y)), float(SLOT(y)), n)], 1))
def low(p, q, n=9): t = W(0, 1, n); return np.stack([lerp(p[0], q[0], t), lerp(p[1], q[1], t ** .62)], 1)          # lower edge from the end of the car to the wheel, rising to the end
hole = lambda fold=.016, r=.003: edge(gap=0, r=r, fold=fold)
def tail_lamp(g=0, n=36):
    """Upright oval of a rear lamp in the chart of the tail (x, b), g outside it."""
    t = np.arange(n) / n * 2 * np.pi; k = 2 / 2.3; c, s = np.cos(t), np.sin(t); return np.stack([.536 + (.037 + g) * np.sign(c) * np.abs(c) ** k, .606 + (.074 + g) * np.sign(s) * np.abs(s) ** k], 1)
def skins():
    """name -> MB for the right side and the middle."""
    out = {}; e = edge(); under = edge(gap=.001, r=.002, fold=.010); arc_ = edge(gap=0, r=.0035, fold=.020, hem=.010); rows_ = [.010, .0145, .020, .027, .035, .044]; lip = edge(gap=0, r=.004, fold=.016, seg=3)
    m = MB(); panel(m, HOOD, hood_outline(), us=np.r_[-.43, -.405, W(-.37, -.22, 6), -.195, -.175, -.155, -.135, W(-.105, .105, 7), .135, .155, .175, .195, W(.22, .37, 6), .405, .43], vs=np.r_[.735, .757, W(.795, 1.665, 22), 1.697, 1.720], e=edge(fold=.014, hem=.012), back=.0011); out['hood'] = m
    # side in front of the door, round the corner into the nose
    sf, sr = seam_front(), seam_rear(); f0, r0 = float(seam_b(YD)), float(seam_b(YE)); m = MB(); a = arch(YF, .262, LOW)
    gapf = lambda s: near([[YD, z] for z in post(YD, f0)][::s])
    o = [(a, arc_), (np.array([a[-1], [.72, LOW], [.61, LOW], [YD, LOW]]), under), (np.array([[YD, LOW], [YD, SILL]]), under), (gapf(1), e), (near(sf), BUTT), (low(sf[-1], a[0]), under)]          # the loop starts where no gap meets a welded seam: that corner would not be moved
    panel(m, SIDE, o, us=np.r_[W(.535, 1.60, 35), W(1.622, 1.790, 11)], vs=zlevels(True, 16), layers=layers_for(o, 0, rows_) + layers_for(o, 4, [.005, .010, .016, .023, .031, .040]), e=e); out['fender'] = m
    m = MB(); panel(m, SIDE, door_loop(), us=W(YE + .03, YD - .03, 27), vs=zlevels(), e=edge(fold=.010, hem=.010)); out['door'] = m
    # sill and rear fender, round the corner into the tail
    m = MB(); a = arch(YR, LOW, .272); w = W(YD, a[0, 0], 26); zd = list(post(YE, r0)[::-1]); d = np.vstack([near([[YE, z] for z in zd])[:-1], [[y, SILL] for y in W(YE, YD, 30)]])
    o = [(a, arc_), (low(sr[-1], a[-1])[::-1], under), (near(sr[::-1]), BUTT), (d, e), (np.array([[YD, SILL], [YD, LOW]]), under), (np.stack([w, 0 * w + LOW], 1), under)]
    us = np.r_[W(-1.76, -1.70, 4), W(-1.67, YE - .03, 36), W(YE, YD - .02, 30)]; kw = dict(us=us, vs=zlevels(True), layers=layers_for(o, 0, rows_), e=e)
    panel(m, SIDE, o, [(flap_loop(), hole(.014, .002))], **kw); out['side_r'] = m; m = MB(); panel(m, SIDE, o, **kw); out['side_l'] = m
    m = MB(); panel(m, SIDE, offset2(ccw(flap_loop()), -.002), cell=.02, e=edge(gap=0, r=.0015, fold=.006), back=.002); out['flap'] = m
    # nose, fender tops and scuttle: one piece with a hole for the hood
    m = MB(); f = V(-1, 1, 1); ss = to_nose(SIDE(near(sf))[0]); ac = to_nose(SIDE(across(YD))[0]); xs = W(ac[-1, 0], -ac[-1, 0], 24); sc = np.stack([xs, nose_b(SCUT(xs))], 1); sc[[0, -1]] = ac[-1], ac[-1] * [-1, 1]; xb = W(ss[-1, 0], -ss[-1, 0], 26)
    o = [(sc[::-1], under), (ac[::-1], e), (ss, BUTT), (np.stack([xb, 0 * xb + ss[-1, 1]], 1), under), ((ss * [-1, 1])[::-1], BUTT), (ac * [-1, 1], e)]
    hb = to_nose(HOOD(hood_outline())[0]); L = to_nose(FACE(lamp_ring(n=48))[0]); L2 = to_nose(FACE(lamp_ring(LR + .0185, 48))[0]); M_ = to_nose(FACE(mouth())[0])
    ua = np.r_[.045, .10, .15, .20, .25, .30, .345, .375, *W(.395, .600, 15), .614, .628, .641, .653, .664]; b1 = float(nose_b(1.655)); us = np.r_[-ua[::-1], 0, ua]; vs = np.r_[W(.325, .43, 4), *W(.442, .745, 27), W(b1, nose_b(.60), 34), nose_b(.575), nose_b(.55), nose_b(.525)]
    panel(m, NOSE, o, [(hb, e), (L2, BUTT), (L2 * [-1, 1], BUTT), (M_, hole(.022, .005))], us=us, vs=vs, e=e, cell=.04)
    for k in (1, -1): c = ccw(L2 * [k, 1]); panel(m, NOSE, c, [(L * [k, 1], hole(.030))], cell=.03, layers=[(0, len(c) - 1, [.0035, .0070, .0105, .0135])], e=BUTT)          # rings of quads round the lamps, where the skin turns sharply
    out['nose'] = m
    # tail and deck: one piece with a hole for the lid, the cockpit cut out at the front
    m = MB(); ss = to_tail(SIDE(near(sr))[0]); ac = to_tail(SIDE(across(YE))[0]); ck = cockpit(); P, _ = LIDC(ck); ck = to_tail(P); xb = W(ss[-1, 0], -ss[-1, 0], 26); st = near([ac[-1], ck[0]], .001)
    o = [(ck[::-1], lip), (st[::-1], e), (ac[::-1], e), (ss, BUTT), (np.stack([xb, 0 * xb + ss[-1, 1]], 1), under), ((ss * [-1, 1])[::-1], BUTT), (ac * [-1, 1], e), ((st * [-1, 1]), e)]
    lb = to_tail(LIDC(lid_loop())[0]); T_ = tail_lamp(); us = np.r_[-ua[::-1], 0, ua]; vs = np.r_[W(.355, .515, 5), .540, .555, .575, .60, .625, .65, .672, .69, .703, .714, .725, .736, .748, .762, .78, W(tail_b(-1.62), tail_b(-.62), 28), tail_b(-.585), tail_b(-.565)]
    panel(m, TAILC, o, [(lb, e), (T_, hole(.022)), (T_ * [-1, 1], hole(.022))], us=us, vs=vs, e=e, cell=.04); out['tail'] = m
    m = MB(); panel(m, LIDC, lid_loop(), us=np.r_[-.455, -.43, W(-.40, .40, 19), .43, .455], vs=np.r_[W(-1.665, -1.10, 16)], e=edge(fold=.014, hem=.012), back=.0011); out['trunk'] = m
    return out
