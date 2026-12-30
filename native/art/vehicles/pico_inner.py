"""What the skin hides: door shuts, inner frames of doors, hood and hatch, front structure, floor, trunk."""
from pico_shape import *
from pico_shape import _T, _shift
from pico_skin import hatch_window, hood_outline, tail_loop
from kit import *
PB = 'paint_body'; PU = 'paint_under'

def side_x(y, z): return S(np.asarray(y, float), np.asarray(z, float))
def smooth_side(y, z):
    """The side without wheel flares: inner panels follow this."""
    z = np.asarray(z, float); y = np.asarray(y, float); t = hinge(z - zs(y), .02); q = np.minimum(z, zs(y)); return .772 - .180 * (q - .54) ** 2 - .32 * hinge(.285 - z, .012) - .30 * t - .085 * t * t + _T(y)
DGAP = lambda: ccw(door_loop(.045))
def jamb():
    """Body side of the door opening: rebate, step and seal flange, all the way round; sill plate; seal."""
    m = MB(); L = DGAP(); n = normals2(L); out = -n                                     # out: away from the door
    pr = [(.0042, .010), (.0042, .024), (.0020, .0262), (-.0105, .0268), (-.0125, .0285), (-.0130, .058), (-.0150, .0605), (-.0170, .0610), (-.0172, .078)]
    R = []
    for e, d in pr: q = L + out * e; R.append(np.column_stack([smooth_side(L[:, 0], L[:, 1]) - d, q]))
    c = np.array([.66, .05, .75]); sheet(m, rows(*R), ('to', c), 0, PB, 34, cv=True)
    q = L + out * -.0172; P = np.column_stack([smooth_side(L[:, 0], L[:, 1]) - .070, q]); s = MB(); sweep(s, P, circle2((-.0065, 0), .0068, 8), V(1, 0, 0), True, mat='rubber')
    # tread strip on the sill, plugs in the posts (all rubber, so they come free with the seal)
    y_ = np.linspace(-.350, .500, 8); z_ = np.array([jamb_at(q_, .262, .0305)[2, 3] for q_ in y_]); x_ = np.array([jamb_at(q_, .262, .0435)[0, 3] for q_ in y_]); w = .0118
    sweep(s, np.stack([x_, y_, z_ + .0002], 1), [(-w, 0), (w, 0), (w, .0014), (w - .004, .0014), (w - .0052, .0026), (w - .0072, .0026), (w - .0084, .0014), (.0025, .0014), (.0013, .0026), (-.0013, .0026), (-.0025, .0014), (-w + .0084, .0014), (-w + .0072, .0026), (-w + .0052, .0026), (-w + .004, .0014), (-w, .0014)], V(0, 0, 1), ang=30)
    for y0, z0 in ((.70, .450), (.70, .610), (-.60, .420), (-.60, .520)): lathe(s, PLUG, 12, jamb_at(y0, z0, .0435), 'rubber', ang=30)
    return m, s
PLUG = [(.0098, 0), (.0094, .0014), (.0070, .0020), (.0060, .0008), (0, .0008)]
def jamb_at(y, z, d):
    """Frame on the tread of the door opening nearest to (y, z), d inward from the skin: z out of the metal, x along the car's x."""
    L = DGAP(); n = normals2(L); i = int(np.argmin(((L - [y, z]) ** 2).sum(1))); q = L[i] - n[i] * lerp(.0125, .0130, (d - .0285) / .0295); return xf((float(smooth_side(L[i, 0], L[i, 1])) - d, q[0], q[1]), (0, n[i, 0], n[i, 1]), (1, 0, 0))
def door_depth(z): return lerp(.080, .036, sstep((z - .868) / .050))
class DoorIn(Func):
    """Inner face of the door, (y, z), d further in."""
    def __init__(s, d=0): s.fn = lambda ab: np.stack([smooth_side(ab[:, 0], np.minimum(ab[:, 1], .95)) - np.where(ab[:, 1] > .95, .30 * (ab[:, 1] - .95), 0) - .080 - d, ab[:, 0], ab[:, 1]], 1); s.sign = 1; _, N = Func.__call__(s, np.array([[0, .6]])); s.sign = -1 if N[0][0] > 0 else 1
def door_inner():
    m = MB(); L = DGAP(); n = normals2(L); z = L[:, 1]; D = door_depth(z); xs_ = smooth_side(L[:, 0], z); R = []
    for e, d in ((.0040, .0115 + 0 * D), (.0085, .0145 + 0 * D), (.0165, .0165 + 0 * D), (.0195, .0195 + 0 * D), (.0205, D - .004), (.0245, D)): q = L + n * e; R.append(np.column_stack([xs_ - d, q]))
    sheet(m, rows(*R), ('from', V(.72, .05, .75)), 0, PB, 34, cv=True)
    # above the waist the frame folds back to the glass; below it the inner face closes the door
    w = ccw(door_window(.045)); up = z > .899; i = np.nonzero(up)[0]; k = np.nonzero(np.diff(i) > 1)[0]; i = np.roll(i, -(k[0] + 1)) if len(k) else i; a = L[i] + n[i] * .0245; xa = xs_[i] - D[i]
    b = a + n[i] * (dist_poly(w, a) - .001)[:, None]; m2 = rows(np.column_stack([xa, a]), np.column_stack([xa - .001, b]), np.column_stack([xa + .003, b + n[i] * .001]), np.column_stack([smooth_side(b[:, 0], b[:, 1]) - .017, b + n[i] * .001])); sheet(m, m2, V(-1, 0, 0), 0, PB, 34)
    low = L[~up]; low = L + n * .0245; lo = np.array([p for p in low if p[1] < .8985]); j = np.argmax(np.linalg.norm(np.diff(np.vstack([lo, lo[:1]]), axis=0), axis=1)); lo = np.roll(lo, -(j + 1), 0); top = np.linspace([lo[-1, 0], .8985], [lo[0, 0], .8985], 16)
    lo = np.vstack([lo, top]); hs = [rpoly([(.45, .36, .03), (.45, .60, .03), (.12, .60, .03), (.12, .36, .03)], .05), rpoly([(.02, .36, .03), (.02, .62, .03), (-.32, .62, .03), (-.32, .36, .03)], .05)]
    ch = DoorIn(); ch_ = Func(lambda ab: np.stack([smooth_side(ab[:, 0], ab[:, 1]) - door_depth(ab[:, 1] * 0 + .5) + (door_depth(.5) - door_depth(ab[:, 1])), ab[:, 0], ab[:, 1]], 1), 1); _, N = ch_(np.array([[0, .6]])); ch_.sign = -1 if N[0][0] > 0 else 1
    panel(m, ch_, lo, [(h, edge(gap=0, r=.003, fold=.008)) for h in hs], us=np.linspace(-.48, .62, 20), vs=np.r_[np.linspace(.30, .85, 10), .872, .888], e=BUTT, mat=PB)
    # top edge of the inner panel, up to the glass slot
    y = np.linspace(-.500, .610, 14); zt = .8985 + 0 * y; x0 = smooth_side(y, zt); sheet(m, rows(np.column_stack([x0 - door_depth(.8985), y, zt]), np.column_stack([x0 - .034, y, zt + .002]), np.column_stack([x0 - .024, y, zt - .002]), np.column_stack([x0 - .023, y, zt - .03])), V(0, 0, 1), 0, PB)
    return m
def latch():
    """Lock on the rear end of the door, striker on the B pillar, hinges and check strap at the front."""
    d = MB(); b = MB(); y = YE + .0205; z = .640; x = float(smooth_side(YE, z)) - .048; M = xf((x, y, z), (0, -1, 0), (1, 0, 0))
    plate(d, rpoly([(-.018, -.040, .006), (.022, -.040, .006), (.022, .040, .006), (-.018, .040, .006)], .1), .0022, [rpoly([(-.018, -.006, .002), (.006, -.006, .005), (.006, .006, .005), (-.018, .006, .002)], .1)], M, .0006, 'steel_zinc', False); rbox(d, (-.004, 0, -.006), (.026, .020, .010), .002, 1, M, 'black_void')
    lathe(d, [(.0035, -.002), (.0035, .0015), (0, .002)], 8, M @ xf((-.004, .010, 0)), 'steel_bare')
    for u, v in ((-.009, -.031), (.015, -.031), (.002, .031)): lathe(d, [(.0052, .002), (.0046, .0036), (.002, .0042), (0, .003)], 10, M @ xf((u, v, 0)), 'steel_zinc')
    yb = YE - .0125 - .001; Mb = xf((x, YE + .0122, z), (0, 1, 0), (1, 0, 0)); plate(b, rpoly([(-.017, -.024, .006), (.017, -.024, .006), (.017, .024, .006), (-.017, .024, .006)], .1), .003, (), Mb, .0008, 'steel_zinc', False); lathe(b, [(.0065, .003), (.0065, .006), (.0045, .007), (.0045, .016), (.0075, .017), (.0075, .020), (0, .021)], 14, Mb, 'steel_bare')
    for v in (-.017, .017): lathe(b, [(.0045, .003), (.004, .0048), (0, .0045)], 8, Mb @ xf((0, v, 0)), 'steel_zinc')
    # hinges: body half, door half, pin
    P, _ = SIDE(np.array([[YD - .004, .55]])); hx, hy = P[0][0] - .016, YD + .006
    for zc in (.375, .690):
        dx = float(smooth_side(YD, zc)) - float(smooth_side(YD, .55)); lathe(b, [(.0048, -.022), (.0068, -.022), (.0068, -.001), (.0048, -.001)], 12, xf((hx - .024 + dx, hy + .001, zc)), PB, ang=20); lathe(d, [(0, .0305), (.0045, .0300), (.0050, .028), (.0068, .0275), (.0068, .0005), (.0048, .0005)][::-1], 12, xf((hx - .024 + dx, hy + .001, zc)), PB, ang=20)
        rbox(b, (hx - .036 + dx, YD + .0135, zc - .011), (.034, .0035, .034), .001, 1, None, PB); rbox(d, (hx - .040 + dx, YD - .0205, zc + .013), (.046, .0035, .034), .001, 1, None, PB); rbox(d, (hx - .021 + dx, YD - .008, zc + .013), (.0035, .026, .030), .001, 1, None, PB)
        for u in (-.012, .012): hexhead(b, xf((hx - .044 + dx, YD + .0115, zc - .011 + u * .8), (0, -1, 0)), .010, .005, PB, False); hexhead(d, xf((hx - .050 + dx, YD - .0225, zc + .013 + u * .8), (0, -1, 0)), .010, .005, PB, False)
    rbox(d, (hx - .044, YD - .010, .535), (.012, .060, .003), .001, 1, None, 'steel_black')
    # rubber stops on the end of the door, switch of the inside lamp in the post
    for zc in (.470, .775): rbox(d, (float(smooth_side(YE, zc)) - .042, YE + .0205 - .0035, zc), (.014, .008, .026), .0025, 1, None, 'steel_black')
    J = jamb_at(-.60, .820, .0435); lathe(b, [(.0085, 0), (.0085, .0022), (.0050, .0030), (.0050, .0115), (.0040, .0128), (0, .0128)], 12, J, 'steel_bare'); return d, b
def hood_inner():
    """Pressed frame under the hood, with cut-outs, latch pin and stay clip."""
    m = MB(); o = ccw(hood_outline()); c = Rev(HOOD, .015); O = offset2(o, .017); O = resample(np.vstack([O, O[:1]]), .045)[:-1]
    rr = lambda *p: rpoly([(a, b, .028) for a, b in p], .05); hs = []
    for s in (-1, 1): hs += [rr((s * .045, .915), (s * .30, .905), (s * .165, 1.17), (s * .045, 1.27)), rr((s * .385, .905), (s * .575, .890), (s * .595, 1.30), (s * .405, 1.44), (s * .230, 1.20)), rr((s * .035, 1.40), (s * .185, 1.285), (s * .345, 1.50), (s * .345, 1.610), (s * .035, 1.630))]
    panel(m, c, O, [(h, edge(gap=0, r=.005, fold=.0085)) for h in hs], cell=.05, e=edge(gap=0, r=.005, fold=.007), mat=PB)
    M = on(HOOD, (0, 1.672), -.016, V(1, 0, 0)); M = xf(M[:3, 3], (0, 0, -1), (1, 0, 0)); rbox(m, (0, 0, .001), (.060, .040, .003), .001, 1, M, 'steel_zinc'); lathe(m, [(.0055, .002), (.0055, .030), (.0080, .032), (.0080, .036), (.0050, .042), (0, .043)], 12, M, 'steel_zinc'); m.join(coil_(M, .0095, .003, .029, 4))
    for s in (-1, 1): N = on(HOOD, (s * .30, .875), -.017, V(1, 0, 0)); rbox(m, (0, 0, -.004), (.046, .030, .005), .001, 1, N, PB)
    # mastic between frame and skin, plugs in the frame, the service sticker
    down = lambda x, y, d: (lambda K: xf(K[:3, 3], -K[:3, 2], K[:3, 0]))(on(HOOD, (x, y), -d))
    for h in hs:
        p = offset2(ccw(A(h)), .0045); k = np.cumsum(np.r_[0, np.linalg.norm(np.diff(np.vstack([p, p[:1]]), axis=0), axis=1)]); k = k[:-1] / k[-1]
        for t in (.10, .36, .62, .88): x, y = p[int(np.argmin(np.abs(k - t)))]; lathe(m, [(.0095, 0), (.0072, .0042), (0, .0058)], 7, down(x, y, .0012), 'rubber', ang=60)
    for x, y in ((0, 1.02), (0, 1.17), (-.345, 1.06), (.345, 1.06), (-.52, 1.50), (.52, 1.50)): lathe(m, PLUG, 10, down(x, y, .0151), 'rubber', ang=30)
    q = MB(); K = down(.24, 1.662, .0152); plate(q, rpoly([(-.056, -.0175, .003), (.056, -.0175, .003), (.056, .0175, .003), (-.056, .0175, .003)], .2), .0003, (), xf(K[:3, 3], K[:3, 2], (-1, 0, 0)), .0001, 'label_notes', False); note_uv(q, .112, .035, 0); m.join(q)
    return m
def note_uv(m, w, h, k):
    """Puts one of the two notes of label_notes on a plate of size w x h: 0 the upper half (service), 1 the lower half (tires)."""
    for q in m.p: q['UV'] = q['UV'] / V(w, h * 2) + [.5, .75 if k == 0 else .25]
def coil_(M, r, z0, z1, n):
    m = MB(); a = np.linspace(0, n * 2 * np.pi, n * 10 + 1); return tube(m, app(M, np.stack([r * np.cos(a), r * np.sin(a), np.linspace(z0, z1, len(a))], 1)), .0011, 5, 'steel_bare')
def hatch_inner():
    m = MB(); o = ccw(hatch_loop(.05)); c = Rev(HATCH, .020); O = offset2(o, .016); w = ccw(hatch_window(.045)); low = rpoly([(.47, .640, .03), (.47, .855, .03), (-.47, .855, .03), (-.47, .640, .03)], .06)
    panel(m, c, O, [(offset2(w, -.001), edge(gap=0, r=.004, fold=.013)), (low, edge(gap=0, r=.005, fold=.012))], cell=.055, e=edge(gap=0, r=.006, fold=.012), mat=PB)
    M = on(HATCH, (0, .566), -.021, V(1, 0, 0)); M = xf(M[:3, 3], -M[:3, 2], (1, 0, 0)); rbox(m, (0, -.004, .006), (.058, .040, .012), .003, 1, M, 'steel_zinc'); rbox(m, (0, -.014, .011), (.012, .022, .006), .001, 1, M, 'black_void')
    for s in (-1, 1): N = on(HATCH, (s * .345, 1.335), -.021, V(1, 0, 0)); rbox(m, (0, 0, -.003), (.050, .034, .006), .0015, 1, N, PB); [hexhead(m, N @ xf((u, 0, -.006), (0, 0, -1)), .010, .005, PB, False) for u in (-.014, .014)]
    return m

# ---------------------------------------------------------------- front structure
WALL = .497                           # inner wheel arch wall
TWR = V(.535, 1.165)                  # strut tower axis
RA = .347
def bay_side():
    """Right wall of the engine bay: apron, strut tower, shelf up to the fender, wheel housing."""
    m = MB(); ztop = lambda y: zs(y) - .030; yb, yf = .800, 1.660; r = .080; ro = .016
    y = lambda a: np.asarray(a); up = np.linspace(yf, TWR[1] + r, 12); dn = np.linspace(TWR[1] - r, yb, 9); W = Func(lambda ab: np.stack([0 * ab[:, 0] + WALL, ab[:, 0], ab[:, 1]], 1), 1); _, N = W(np.array([[1.2, .5]])); W.sign = -1 if N[0][0] > 0 else 1
    out = np.vstack([[(yb, .36)], [(q, .36) for q in np.linspace(yb, yf, 18)[1:-1]], [(yf, .36)], np.stack([up, ztop(up) - ro], 1), [(TWR[1] + r, .60)], rpoly([(TWR[1] + r, .56), (TWR[1] + r, .47, .05), (TWR[1] - r, .47, .05), (TWR[1] - r, .56)], .03, closed=False), [(TWR[1] - r, .60)], np.stack([dn, ztop(dn) - ro], 1)])
    beads = lambda ab: .006 * sum((1 - sstep((np.abs(ab[:, 0] - c) - .010) / .010)) * sstep((ab[:, 1] - .475) / .03) * sstep((.665 - ab[:, 1]) / .03) for c in (.885, .985, 1.345, 1.445, 1.555))
    W.fn = lambda ab: np.stack([WALL - beads(ab), ab[:, 0], ab[:, 1]], 1); us = np.sort(np.r_[[c + d for c in (.885, .985, 1.345, 1.445, 1.555) for d in (-.021, -.010, .010, .021)], 1.05, 1.28, 1.40, 1.50, 1.61]); vs = np.r_[.385, .43, .475, .505, .55, .61, .636, .665, .685]
    panel(m, W, out, us=us, vs=vs, e=BUTT, mat=PB); q = MB(); flat = Func(lambda ab: np.stack([0 * ab[:, 0] + WALL, ab[:, 0], ab[:, 1]], 1), W.sign); panel(q, Rev(flat, .0015), out, us=us[::4], vs=vs[::2], e=BUTT, mat=PU); m.join(q)
    # tower
    n = 32; a = np.arange(n) / n * 2 * np.pi; c, s = np.cos(a), np.sin(a); zt = .7655; R = []
    def ring(rr, z): return np.stack([TWR[0] + rr * c, TWR[1] + rr * s, np.full(n, z) if np.ndim(z) == 0 else z], 1)
    xin = TWR[0] + r * c < WALL; sh_ = np.where(xin, 0, 1); shelf = ztop(TWR[1]) + 0 * a
    base = ring(r + .006, 0); base[:, 2] = np.where(xin, .500, shelf); base[xin, 0] = WALL; base[xin, 1] = TWR[1] + np.clip((r + .012) * s[xin] * 1.05, -r - .004, r + .004); base[xin, 2] = .555 - .085 * np.sqrt(np.clip(1 - (s[xin] / .86) ** 2, 0, 1))
    mid = ring(r, 0); mid[:, 2] = np.where(xin, .600, shelf + .006); k = [base, mid, ring(r - .002, lerp(mid[:, 2], zt - .012, .5)), ring(r - .004, zt - .012), ring(r - .008, zt - .004), ring(r - .016, zt), ring(.050, zt), ring(.044, zt - .004), ring(.036, zt - .004), ring(.034, zt - .010)]
    sheet(m, rows(*k), ('from', V(TWR[0], TWR[1], .66)), .0016, PB, 40, cv=True)
    # shelf from the wall out to the fender flange, with the tower standing through it
    sx = lambda y: smooth_side(y, zs(y)) - .004; F = Func(lambda ab: np.stack([ab[:, 0], ab[:, 1], ztop(ab[:, 1]) + .014 * sstep((ab[:, 0] - (sx(ab[:, 1]) - .050)) / .010)], 1), 1); _, N = F(np.array([[.6, 1.4]])); F.sign = 1 if N[0][2] > 0 else -1; ye = np.linspace(yb, yf, 22); co = V(.535, 1.165)
    aa = np.linspace(math.acos((WALL - TWR[0]) / (r + .001)), -math.acos((WALL - TWR[0]) / (r + .001)), 22); notch = np.stack([TWR[0] + (r + .001) * np.cos(aa), TWR[1] + (r + .001) * np.sin(aa)], 1)
    o = np.vstack([np.stack([sx(ye), ye], 1), [(WALL + ro, y_) for y_ in np.linspace(yf, 1.26, 9)], notch, [(WALL + ro, y_) for y_ in np.linspace(1.07, yb, 6)]])
    for yy in (up, dn): sheet(m, rows(*[np.stack([WALL + ro - ro * math.cos(t) + 0 * yy, yy, ztop(yy) - ro + ro * math.sin(t)], 1) for t in np.linspace(0, math.pi / 2, 5)]), V(-1, 0, 1), 0, PB, 60); panel(m, F, o, us=[.53, .56, .59, .615], cell=.04, e=BUTT, mat=PB)
    sheet(m, rows(np.stack([sx(ye), ye, zs(ye) - .016], 1), np.stack([sx(ye), ye, zs(ye) - .050], 1)), V(-1, 0, 0), 0, PB)
    for y_ in (.86, 1.02, 1.32, 1.47, 1.61): hexhead(m, xf((float(sx(y_)) - .020, y_, float(ztop(y_)) + .014), (0, 0, 1)), .010, .006, PB, True)
    # wheel housing: arch shell over the wheel, seen from below
    th = np.linspace(-.36, math.pi + .42, 34); hx = np.linspace(WALL, .752, 7); xo = lambda y_, z_: side_x(y_, z_) - .012; G = []
    for t_ in th: yy = YF + RA * math.cos(t_); zz = ARCH_Z + RA * math.sin(t_); G.append([[lerp(WALL, float(xo(yy, max(zz, .3))), k_), yy, zz] for k_ in np.linspace(0, 1, 7)])
    G = A(G); C = Func(lambda ab: np.stack([ab[:, 1], YF + RA * np.cos(ab[:, 0] / RA), ARCH_Z + RA * np.sin(ab[:, 0] / RA)], 1), 1); _, N = C(np.array([[RA * 1.5, .6]])); C.sign = -1 if N[0][2] > 0 else 1
    u = th * RA; ob = np.stack([u, G[:, -1, 0]], 1); tw = [(RA * (math.pi / 2 - (y_ - YF) / RA), x_) for x_, y_ in notch]; tw = A(tw); tw = tw if tw[0, 0] < tw[-1, 0] else tw[::-1]; lo = np.linspace(u[0], tw[0, 0], 9); hi = np.linspace(tw[-1, 0], u[-1], 9)
    loop = np.vstack([ob, np.stack([hi[::-1], hi * 0 + WALL], 1), tw[::-1][1:-1], np.stack([lo[::-1], lo * 0 + WALL], 1)]); panel(m, C, loop, us=u[1:-1], vs=[.535, .58, .625, .665, .70], cell=.05, clear=.2, e=BUTT, mat=PU)
    return m
def bay_front():
    """Slam panel (stepping back behind the lamps), lamp panels, lower crossmember, front rails, latch."""
    m = MB(); X = np.unique(np.round(np.r_[np.linspace(-.700, .700, 29), -.374, -.358, .358, .374], 4)); zt = .688; back = lambda d: (0 if d < -.05 else .042 if d < -.027 else .066) * sstep((np.abs(X) - .357) / .018); yf = lambda x: FRONT(x, .70) - .022; ys = [(-.105, .655), (-.105, zt - .004), (-.100, zt), (-.030, zt), (-.026, zt - .006), (-.018, zt - .006), (-.014, zt), (.0, zt), (.004, zt - .004), (.004, .660)]
    R = [np.stack([X * (1 if i > 3 else .99), yf(X) - back(d) + d * np.interp(np.abs(X), [.45, .60], [1, .62]), 0 * X + z], 1) for i, (d, z) in enumerate(ys)]; sheet(m, rows(*R), ('from', V(0, 1.72, .60)), .0015, PB, 34)
    # latch in the middle
    c = V(0, float(yf(0)) - .062, zt); M = xf(c, (0, 0, 1)); plate(m, rpoly([(-.042, -.026, .008), (.042, -.026, .008), (.042, .026, .008), (-.042, .026, .008)], .1), .003, [circle2((0, 0), .013, 16)], M, .0008, 'steel_zinc', False); lathe(m, [(.013, .003), (.0125, -.012), (0, -.012)][::-1], 16, M, 'black_void'); m.p[-1:] = [face(m.p[-1], V(0, 0, 1))]; rbox(m, (.018, .002, .0055), (.040, .010, .003), .001, 1, M, 'steel_zinc')
    for u in (-.032, .032): hexhead(m, M @ xf((u, 0, .003)), .010, .006, 'steel_zinc', True)
    for s in (-1, 1):
        # lamp panel with a hole for the bulb, legs, crash box ends
        L = Func(lambda ab, s=s: np.stack([s * ab[:, 0], 1.640 - .06 * np.maximum(ab[:, 0] - .56, 0) / .1, ab[:, 1]], 1), 1); _, N = L(np.array([[.5, .6]])); L.sign = 1 if N[0][1] < 0 else -1; o = rpoly([(.378, .520, .01), (.690, .520, .01), (.690, .686, .01), (.378, .686, .01)], .05); h = [circle2((.487, .6235), .030, 18), circle2((.640, .622), .018, 14)]
        panel(m, L, o, h, cell=.05, e=edge(gap=0, r=.003, fold=.012), mat=PB); panel(m, Rev(L, .0015), o, h, cell=.08, e=BUTT, mat=PB)
        rbox(m, (s * .356, 1.652, .47), (.044, .034, .43), .006, 1, None, PB); rbox(m, (s * .47, 1.652, .475), (.23, .030, .092), .006, 1, None, PB)
        # front rail with folded seams
        pr = rpoly([(-.025, -.050, .006), (.025, -.050, .006), (.025, .050, .006), (-.025, .050, .006)], .2, arc=2); P = smooth_path([(s * .470, 1.66, .410), (s * .470, 1.30, .410), (s * .470, .97, .410), (s * .462, .895, .365), (s * .445, .850, .285), (s * .425, .795, .212), (s * .404, .73, .172), (s * .400, .66, .170)], n=26); k_ = np.stack([np.linspace(1, 1.1, 26), np.interp(np.linspace(0, 1, 26), [0, .55, .85, 1], [1, 1, .55, .42])], 1); i_ = int(np.argmin(np.abs(P[:, 1] - .90)))
        sweep(m, P[:i_ + 1], pr, V(0, 0, 1), mat=PB, scale=k_[:i_ + 1]); sweep(m, P[i_:], pr, V(0, 0, 1), mat=PU, scale=k_[i_:])
        for z in (.455, .365): sweep(m, [(s * .445, 1.64, z), (s * .445, .97, z)], [(-.006, -.001), (.006, -.001), (.006, .001), (-.006, .001)], V(0, 0, 1), mat=PB)
    P = smooth_path([(-.50, 1.650, .285), (-.35, 1.652, .262), (0, 1.655, .258), (.35, 1.652, .262), (.50, 1.650, .285)], n=15); sweep(m, P, rpoly([(-.022, -.032, .006), (.022, -.032, .006), (.022, .032, .006), (-.022, .032, .006)], .1, arc=2), V(0, 0, 1), mat=PB); rbox(m, (0, 1.700, .245), (.05, .05, .012), .004, 1, None, PU)
    tube(m, smooth_path([(.28, 1.66, .235), (.28, 1.70, .205), (.31, 1.725, .200), (.34, 1.70, .205), (.34, 1.66, .235)], n=13), .006, 8, 'steel_black'); return m
def firewall():
    """Bulkhead with pressed beads, the heater plenum above it and the sound mat behind."""
    m = MB(); yw = .800; X = .497; zt = .842
    def dep(ab): x, z = ab[:, 0], ab[:, 1]; b = sum((1 - sstep((np.abs(z - c) - .010) / .009)) * sstep((np.abs(x) - .10) / .02) * sstep((.43 - np.abs(x)) / .02) for c in (.50, .56, .62)); t = sstep((.40 - z) / .10); return .006 * b - .055 * t * t
    F = Func(lambda ab: np.stack([ab[:, 0], yw + dep(ab), ab[:, 1]], 1), 1); _, N = F(np.array([[0, .7]])); F.sign = 1 if N[0][1] > 0 else -1; T = [(-.115, .300), (-.105, .335, .05), (-.05, .372, .06), (.05, .372, .06), (.105, .335, .05), (.115, .300)]
    o = rpoly([(-X, .300), *T, (X, .300), (X, zt), (-X, zt)], .05); hs = [circle2((.12, .640), .017, 14), circle2((.17, .640), .017, 14), circle2((-.20, .690), .020, 14)]
    us = np.r_[np.linspace(-.47, -.45, 1), -.43, np.linspace(-.38, .38, 17), .43, .47]; vs = np.r_[.325, .35, .38, .41, .45, .479, .481, .490, .510, .5195, .5405, .550, .570, .5795, .6005, .610, .630, .6395, .69, .74, .79]
    panel(m, F, o, hs, us=us, vs=np.unique(np.round(vs, 4)), cell=.03, clear=.25, e=BUTT, mat=PB)
    for c in ((.12, .640), (.17, .640), (-.20, .690)): solid_ring(m, xf((c[0], yw + .002, c[1]), (0, 1, 0)), .0215 if c[0] > 0 else .0245, .011 if c[0] > 0 else .009, .006)
    # plenum: a trough under the cowl grille
    x = np.linspace(-.690, .690, 25); hb = HOOD_BACK(x); lip = np.stack([x, hb - .012, H(x, hb) - .020], 1); fr = np.stack([x, hb - .012, 0 * x + zt], 1); bo = np.stack([x, hb - .020, 0 * x + zt - .004], 1); br = np.stack([x, WS(x, .905) - .030, 0 * x + zt - .004], 1); bt = np.stack([x, WS(x, .905) - .018, 0 * x + .902], 1)
    sheet(m, rows(lip + V(0, .010, 0), lip, fr, bo, br, bt), ('to', V(0, .80, 1.2)), .0015, PB, 34); s = MB(); sweep(s, lip + V(0, .005, .0015), rpoly([(-.007, -.001), (.007, -.001), (.007, .004, .002), (0, .013, .004), (-.007, .004, .002)], .1, arc=2), V(0, 0, 1), mat='rubber'); m.join(s)
    for sg in (-1, 1):                                                             # closes the corner behind the wheel housing
        y = np.linspace(.66, .800, 5); a = np.stack([np.full(5, sg * X), y, 0 * y + .30], 1); G = rows(a, a * [1, 1, 0] + V(0, 0, .55), a * [1, 1, 0] + V(0, 0, zt)); 
        q = np.linspace(X, .705, 6); G = np.stack([np.stack([sg * q, 0 * q + .795, 0 * q + z], 1) for z in (.30, .50, .70, zt)]); sheet(m, G, V(0, 1, 0), .0015, PB)
    return m
def solid_ring(m, M, ro, ri, h): lathe(m, [(ro, -.001), (ro, h * .5), (ro * .85, h), (ri * 1.1, h), (ri, h * .6), (ri, -.02)], 16, M, 'rubber', ang=50)

# ---------------------------------------------------------------- floor
WELL = V(-.115, -1.385); WELL_R = .283
def floor_z(x, y, well=True):
    """Bottom of the car floor."""
    ax = np.abs(x); z = .197 + 0 * x
    z = z + .115 * sstep((y - .60) / .20)                                          # toe board
    z = np.maximum(z, .197 + .160 * sstep((-.555 - y) / .085))                       # heel board up to the rear seat pan
    z = z + .055 * sstep((-.95 - y) / .12) - .012 * sstep((-1.24 - y) / .06)          # over the axle, then the trunk floor
    tun = .118 * (1 - sstep((ax - .070) / .060)) * sstep((y + .66) / .10); z = np.maximum(z, .197 + tun)
    z = z + .040 * (1 - sstep((np.abs(y - .02) - .035) / .018)) * sstep((ax - .12) / .02) * sstep((.60 - ax) / .03)                                                                                                                                                   # seat crossmember
    rib = lambda t, w=.009, e=.008: 1 - sstep((np.abs(t) - w) / e)
    for c in (.225, .335, .445, .555): z = z + .0065 * rib(ax - c) * (sstep((y - .115) / .03) * sstep((.52 - y) / .03) + sstep((y + .49) / .03) * sstep((-.095 - y) / .03))
    for c in (-.36, -.24, .12, .24): z = z - .0055 * rib(x - c) * sstep((y + .945) / .03) * sstep((-.66 - y) / .03)
    if well: d = np.hypot(x - WELL[0], y - WELL[1]); w = 1 - sstep((d - (WELL_R - .012)) / .022); z = z - .165 * w * sstep((-1.04 - y) / .02) + .012 * w * (1 - sstep((d - .10) / .02))
    for c in (.20, .30, .40, .50): z = z + .006 * rib(x - c) * sstep((-1.27 - y) / .03) * sstep((y + 1.60) / .03)
    return z
def floor():
    m = MB(); t = MB(); Y = np.unique(np.round(np.r_[-1.665, -1.632, -1.60, -1.57, -1.50, -1.42, -1.34, -1.30, -1.27, -1.24, np.linspace(-1.21, -.94, 9), np.linspace(-.92, -.66, 8), np.linspace(-.645, -.54, 9), -.51, -.48, np.linspace(-.42, -.12, 7), -.095, -.07, -.05, -.035, -.022, 0, .04, .062, .075, .09, .115, .145, np.linspace(.20, .46, 6), .49, .52, np.linspace(.58, .80, 11)], 4))
    X = np.r_[0, .045, .070, .085, .1, .115, .130, .150, .19]; X = np.r_[X, *[[c - .017, c - .009, c + .009, c + .017] for c in (.225, .335, .445, .555)], .585, .60, .63]; X = np.unique(np.round(np.r_[-X, X], 4)); half = .640
    xx, yy = np.meshgrid(X, Y, indexing='ij'); wide = np.where(yy < -.86, np.where(yy > -1.53, .500 / .63, .62 / .63), 1); wide = np.where((yy <= -.80) & (yy >= -.86), lerp(1, .500 / .63, sstep((-.80 - yy) / .06)), wide); wide = np.where(yy > .775, .497 / .63, np.where(yy > .72, lerp(1, .497 / .63, sstep((yy - .72) / .055)), wide)); xw = xx * wide
    G = np.stack([xw, yy, floor_z(xw, yy, False)], 2); g = MB(); sheet(g, G, V(0, 0, -1), 0, PU, 60)
    # painted inside of the trunk and the seat pan; the front is under carpet
    i = Y < -.50; T = G[:, i] + V(0, 0, .0016); h = MB(); sheet(h, T, V(0, 0, 1), 0, PB, 60)
    # the spare wheel well is a round pressing of its own, welded in with a flange
    for q in g.p + h.p: c = q['P'][q['F']]; k = np.hypot(c[..., 0] - WELL[0], c[..., 1] - WELL[1]).min(1) > WELL_R + .017; q['F'] = q['F'][k]; q['UV'] = q['UV'][k]; q['N'] = None if q['N'] is None else q['N'][k]
    m.join(g); t.join(h); R = A([.374, .305, .297, .291, .285, .280, .272, .245, .190, .125, .108, .096, .050, 1e-6]); a = np.arange(56) / 56 * 2 * np.pi; px = WELL[0] + R[:, None] * np.cos(a); py = np.maximum(WELL[1] + R[:, None] * np.sin(a), -1.662); pz = floor_z(px, py)
    for mb, dz, d, mt in ((m, -.0012, -1, PU), (t, .0028, 1, PB)): sheet(mb, np.stack([px, py, pz + dz], 2), V(0, 0, d), 0, mt, 50, cv=True)
    return m, t
def rails():
    """Hat sections under the floor. These rot."""
    o = {}
    m = MB(); P = np.array([[.400, y, .176] for y in np.linspace(.70, -.60, 16)]); P[0, 2] = .182; pr = rpoly([(-.046, .021), (-.046, .019), (-.031, .019, .003), (-.027, -.022, .006), (.027, -.022, .006), (.031, .019, .003), (.046, .019), (.046, .021)], .2, closed=False, arc=3); g = MB(); T, Sd, U = frames(P, V(0, 0, 1)); G = P[:, None] + Sd[:, None] * pr[None, :, :1] + U[:, None] * pr[None, :, 1:]; sheet(m, G, V(0, 0, -1), 0, PU, 40)
    for y in (.45, .10, -.25, -.50): hexhead(m, xf((.400, y, .1535), (0, 0, -1)), .012, .003, PU, False)
    cap(m, G[0], V(0, 1, 0), PU); cap(m, G[-1], V(0, -1, 0), PU); return m
def sills():
    """Inside of the sill box, the seat belt side, and the flange the jack grips. Right side."""
    m = MB(); y = np.linspace(.785, -.845, 26); xo = lambda z: smooth_side(y, 0 * y + z); a = np.stack([0 * y + .630, y, 0 * y + .197], 1); G = rows(np.stack([xo(.262) - .062, y, 0 * y + .2585], 1), np.stack([xo(.262) - .078, y, 0 * y + .256], 1), np.stack([0 * y + .640, y, 0 * y + .235], 1), a); sheet(m, G, ('to', V(0, 0, .6)), 0, PB, 34)
    b = rows(np.stack([0 * y + .629, y, 0 * y + .1965], 1), np.stack([0 * y + .690, y, 0 * y + .1960], 1), np.stack([xo(.176) - .0065, y, 0 * y + .1900], 1), np.stack([xo(.176) - .0065, y, 0 * y + .160], 1)); sheet(m, b, V(-.3, 0, -1), 0, PU, 34); sheet(m, rows(np.stack([xo(.176) - .0065, y, 0 * y + .160], 1), np.stack([xo(.176) - .0035, y, 0 * y + .160], 1), np.stack([xo(.176) - .0035, y, 0 * y + .180], 1)), V(1, 0, -.5), 0, PU, 34)
    for y_, d in ((.80, 1), (-.86, -1)): z = np.array([.19, .24, .30, .40, .50, .60]); xo_ = smooth_side(y_, z) - .006; sheet(m, np.stack([np.stack([0 * z + .50 * (1 - k) + xo_ * k, 0 * z + y_ - d * .001, z], 1) for k in (0, .5, 1)]), V(0, d, 0), 0, PU)
    for y_ in (.50, -.70):                                                          # stiffeners at the jacking points
        x_ = float(smooth_side(y_, .176)) - .005; rbox(m, (x_, y_, .168), (.012, .070, .022), .002, 1, None, PU)
    return m
def rear_arch():
    """Right rear wheel housing, painted inside, with the damper dome."""
    m = MB(); R_ = .345; yc = YR; W_ = .500; th = np.linspace(-.26, math.pi + .07, 25); xo = lambda y_, z_: float(side_x(y_, max(z_, .3))) - .012; G = A([[[lerp(W_, xo(yc + R_ * math.cos(t), ARCH_Z + R_ * math.sin(t)), k), yc + R_ * math.cos(t), ARCH_Z + R_ * math.sin(t)] for k in np.linspace(0, 1, 6)] for t in th]); sheet(m, G, ('to', V(.62, yc, .286)), 0, PU, 50); q = G.copy(); q[..., 1:] = V(yc, ARCH_Z) + (G[..., 1:] - V(yc, ARCH_Z)) * 1.006; sheet(m, q, ('from', V(.62, yc, .286)), 0, PB, 50)
    ye = G[-1, 0, 1]; ze = G[-1, 0, 2]; sheet(m, np.stack([np.stack([[lerp(W_, xo(y_, .3), k), y_, ze]  for k in np.linspace(0, 1, 5)]) for y_ in (ye, -1.60, -1.664)]), V(0, 0, -1), 0, PU)
    F = Func(lambda ab: np.stack([0 * ab[:, 0] + W_, ab[:, 0], ab[:, 1]], 1), 1); _, N = F(np.array([[yc, .5]])); F.sign = 1 if N[0][0] > 0 else -1; o = np.vstack([[(yc + R_ * math.cos(t), ARCH_Z + R_ * math.sin(t)) for t in np.linspace(.16, math.pi - .16, 22)], [(yc + R_ * math.cos(t), .338) for t in np.linspace(math.pi - .16, .16, 14)[1:-1]]]); panel(m, F, o, cell=.06, e=BUTT, mat=PU); panel(m, Rev(F, .0016), o, cell=.06, e=BUTT, mat=PB)
    M = xf((.548, -1.206, .598)); lathe(m, [(.052, -.006), (.050, .032), (.042, .044), (.018, .046), (.014, .042), (0, .042)], 20, M, PB); lathe(m, [(0, .002), (.050, .002)], 20, M, PU); face(m.p[-1], V(0, 0, -1)); hexhead(m, M @ xf((0, 0, .042)), .013, .008, 'steel_zinc'); return m
def rear_body():
    """Rear panel inside, trunk sides, floor edge, latch striker, hatch seal, inner roof frame."""
    m = MB(); s = MB(); X = np.linspace(-.585, .585, 19); R0 = REAR(X, .5); G = rows(np.stack([X, REAR(X, .53) + .004, 0 * X + .5275], 1), np.stack([X, REAR(X, .53) + .012, 0 * X + .5275], 1), np.stack([X, REAR(X, .53) + .016, 0 * X + .521], 1), np.stack([X, REAR(X, .53) + .026, 0 * X + .5205], 1), np.stack([X, REAR(X, .53) + .030, 0 * X + .533], 1), np.stack([X, REAR(X, .53) + .033, 0 * X + .533], 1), np.stack([X, REAR(X, .53) + .037, 0 * X + .515], 1), np.stack([X, REAR(X, .5) + .045, 0 * X + .40], 1), np.stack([X, REAR(X, .5) + .045, 0 * X + .355], 1)); sheet(m, G, V(0, 1, 1), 0, PB, 34)
    # frame round the hatch opening on both sides and over the top
    h = ccw(hatch_loop(.05)); g = [p for p in h if p[1] > .55]; j = np.argmax(np.linalg.norm(np.diff(np.vstack([g, g[:1]]), axis=0), axis=1)); g = np.roll(A(g), -(j + 1), 0); g = np.vstack([[[g[0, 0], .53]], g, [[g[-1, 0], .53]]]); n = normals2(g, False); rr = []
    for e, d in ((-.0045, .011), (-.0045, .022), (-.0015, .025), (.0135, .0265), (.0155, .029), (.0160, .044), (.0190, .046), (.0200, .046), (.0205, .062)): P, N = HATCH(g + n * e); rr.append(P - N * d)
    sheet(m, rows(*rr), V(0, -1, 0), 0, PB, 34); P, N = HATCH(g + n * .0200); path = np.vstack([P - N * .052 + V(0, 0, 0)]); lowx = np.linspace(path[-1, 0], path[0, 0], 13)[1:-1]; low = np.stack([lowx, REAR(lowx, .53) + .0315, 0 * lowx + .536], 1); pp = np.vstack([path, low]); up = np.vstack([-N, np.broadcast_to(V(0, -.35, .94), (len(low), 3))]); up = unit(up); up[:len(path)] = unit(N); sweep(s, pp, circle2((0, .004), .0072, 8), up, True, mat='rubber')
    for sg in (-1, 1):                                                              # trunk side: from the wheel housing back to the lamp
        y = np.linspace(-1.50, -1.655, 5); G = np.stack([np.stack([sg * np.interp(y, [-1.655, -1.50], [.605, .640]), y, 0 * y + z], 1) for z in (.355, .45, .54)]); sheet(m, G, V(-sg, 0, 0), 0, PB)
        G = rows(*[np.stack([sg * np.interp(np.linspace(0, 1, 6), [0, 1], [.585, .625]), np.linspace(-1.625, -1.590, 6), 0 * np.zeros(6) + z], 1) for z in (.355, .535)]); sheet(m, G, V(0, 1, 0), 0, PB); y = np.linspace(-1.50, -.86, 9); G = np.stack([np.stack([sg * (0 * y + .640), y, 0 * y + z], 1) for z in (.63, .70, .78, .86)]); sheet(m, G, V(-sg, 0, 0), 0, PB)
    M = xf((0, float(REAR(0, .53)) + .020, .5215), (0, 0, 1)); rbox(m, (0, 0, .001), (.060, .026, .003), .001, 1, M, 'steel_zinc'); tube(m, app(M, [(-.012, 0, .002), (-.012, 0, .020), (-.006, 0, .026), (.006, 0, .026), (.012, 0, .020), (.012, 0, .002)]), .0035, 8, 'steel_zinc')
    # valance behind the bumper and lower edge
    x = np.linspace(-.62, .62, 15); G = rows(np.stack([x, REAR(x, .3) + .002, 0 * x + .262], 1), np.stack([x, REAR(x, .3) + .030, 0 * x + .258], 1), np.stack([x, REAR(x, .3) + .036, 0 * x + .30], 1), np.stack([x, 0 * x - 1.662, 0 * x + .352], 1)); sheet(m, G, V(0, .3, -1), 0, PU, 40); return m, s
def roof_inner():
    """Hidden bow and the headers; mostly behind the lining."""
    m = MB(); return m
