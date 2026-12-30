"""The face and the outside fittings of the Sprint GT: slim lamps, grille, air dam with fog lamps, lamp band across the tail, vents, strips, badges."""
import common_trim as T_
import common_lamps as LP
from common_trim import *
from car import *
from kit import *
from loaf_letters import word, kasai
LOOK = {}
# black plastic under the painted covers, (out, z[, radius]) from the upper inside round the face to the lower inside
BUMPER_F = [(-.050, .3430), (-.014, .3430, .002), (-.011, .3380, .002), (-.013, .290, .01), (-.026, .205, .012), (-.034, .188, .008), (-.060, .186, .004), (-.064, .196)]
BUMPER_R = [(-.050, .3280), (-.014, .3280, .002), (-.011, .3230, .002), (-.016, .255, .02), (-.040, .238, .006), (-.060, .244)]
STRIP = [(-.002, .4675), (.0065, .4660, .003), (.0085, .4605, .002), (.0085, .4440, .002), (.0065, .4385, .003), (-.002, .4370)]
_rz = lambda y: .4523 + 0 * np.asarray(y, float)
RUB = (YD - .011, YE + .011, _rz), (YE - .011, -.842, _rz), (.834, YD + .011, _rz)      # door, side behind it, fender
WIPERS = dict(l=((-.385, .8660), ((-.575, .8960), (-.085, .8840))), r=((.105, .8660), ((-.070, .9080), (.420, .8960))), rear=((.0, b_of(-1.602)), ((-.330, b_of(-1.500)), (.150, b_of(-1.505)))))
PLATES = .378, .6300                  # height of the number plates
def shell(P0, P1, mat): f = MB(); grid(f, np.stack([P0, P1]), cv=True, mat=mat); return MB().join(f).join(copy(f).flip())
def nose_y(x, z): return float(FACE(np.array([[x, z]]))[0][0, 1])
_bp = {}
def bump_chart(front=True, out=lambda z: 0 * z):
    """The outer line of a bumper as a chart (x, z), upright, or leaning by out(z)."""
    if front not in _bp: _bp[front] = full(bumper_path(front))
    P = _bp[front]; o = np.argsort(P[:, 0]); x, y = P[o, 0], P[o, 1]; k = np.r_[True, np.diff(x) > 1e-5]; x, y = x[k], y[k]; sg = 1 if front else -1; return Func(lambda ab: np.stack([ab[:, 0], np.interp(ab[:, 0], x, y) + sg * out(ab[:, 1]), ab[:, 1]], 1), -sg)
DAM = lambda z: np.interp(z, [.205, .290, .338], [-.026, -.013, -.011])
def quad(x0, x1, z0, z1, r=.008, ds=.03): return rpoly([(x0, z0, r), (x1, z0, r), (x1, z1, r), (x0, z1, r)], ds, arc=3)
def bumper(front, prof):
    """Black lower part, the strip in the painted cover and, in front, an intake and fog lamps."""
    m, F_ = T_.bumper(front, prof); m.join(T_.bumper(front, STRIP)[0])
    if not front: return m, F_
    C = bump_chart(True, DAM); x = np.linspace(-.285, .285, 13); v = MB(); P = np.stack([C(np.stack([x, 0 * x + z], 1), .0008)[0] for z in np.linspace(.222, .312, 4)]); grid(v, P, mat='black_void'); fixf(v.p[0], V(0, 1, 0)); m.join(v)
    on_chart(m, C, ccw(quad(-.292, .292, .216, .318, .012)), rpoly([(-.004, -.003), (-.004, .006, .002), (.004, .006, .002), (.004, -.003)], .1, arc=2), 0, True, mat=PB, ang=50)
    for z in (.245, .267, .289): P, N = C(np.stack([x, 0 * x + z], 1), .0005); sweep(m, P, rpoly([(-.0030, 0), (-.0018, .0050, .001), (.0036, .0062, .001), (.0036, 0)], .1), N, mat=PB, caps=False)
    for sg in (-1, 1):                                                                       # fog lamps: a bezel, a mirror, a fluted glass
        L = quad(*sorted((sg * .352, sg * .472)), .226, .302, .012); on_chart(m, C, ccw(L), rpoly([(-.006, -.003), (-.006, .0045, .002), (.0005, .0090, .002), (.0040, .0080, .001), (.0040, -.003)], .1, arc=2), 0, True, mat=PB, ang=50)
        b = MB(); P = np.stack([C(np.array([[q, z] for z in (.230, .298)]), .0012)[0] for q in np.linspace(sg * .358, sg * .466, 5)]); grid(b, P, mat='reflector'); fixf(b.p[0], V(0, 1, 0)); m.join(b); a, c = sorted((sg * .358, sg * .466)); lens(m, C, quad(a, c, .232, .296, .009), np.linspace(a + .010, c - .010, 26), np.linspace(.242, .286, 3), 'lens_clear', .0066, amp=.28, pitch=.010, ax=V(1, 0, 0), thick=.003)
    return m, F_
def lamps_front():
    """Right side. name -> MB"""
    o = {}; (cx, cz) = LAMP_AT; hx, hz = LAMP_HX, LAMP_HZ; ly = lambda x, z: FACE(np.stack([np.broadcast_to(x, np.shape(z)), z], 1))[0][:, 1]
    m = MB(); lens(m, FACE, lamp_loop(.0050), np.linspace(cx - hx + .014, cx + hx - .014, 44), np.linspace(cz - hz + .012, cz + hz - .012, 4), 'lens_clear', .0040, amp=.18, pitch=.0135, ax=V(1, .25, 0), thick=.010); o['glass_head_r'] = m
    # two mirrors side by side: main beam inside, low beam outside
    m = MB(); w = hx - .005
    for i, q in enumerate((cx - hx / 2, cx + hx / 2)): m.join(LP.bowl(V(q, nose_y(q, cz) - .060, cz), w / 2 - .007, hz - .009, d=.044, lean=.010 + .010 * i, lens=ly))
    o['light_head_r'] = m
    # turn signal in the painted cover: a lens in a black frame
    C = bump_chart(); L = lambda g: quad(.402 + g, .572 - g, .3700 + g, .4080 - g, .009, .02)
    m = MB(); lens(m, C, L(.0040), np.linspace(.412, .562, 32), np.linspace(.378, .400, 4), 'lens_amber', .0045, amp=.30, pitch=.0085, ax=V(1, .1, 0), thick=.006); o['light_indicator_fr'] = m
    # rubber round the head lamp, the box behind it, frame of the turn signal, repeater on the fender
    m = MB(); on_chart(m, FACE, ccw(lamp_loop(.0012, .022)), rpoly([(-.0060, -.004), (-.0060, .0035, .002), (-.0030, .0055, .002), (.0040, .0042, .002), (.0048, .0025), (.0048, -.012)], .1, arc=2), 0, True, mat=PB, ang=50); q = lamp_loop(.0045); P0, _ = FACE(q, -.003); yb = nose_y(cx + hx, cz) - .062; P1 = P0 * 1; P1[:, 1] = yb; m.join(shell(P0, P1, PB)); bk = MB(); grid(bk, np.array([[(a, yb + .0005, z) for z in cz + V(-1, 1) * hz] for a in cx + V(-1, 1) * hx]), mat=PB); fixf(bk.p[0], V(0, 1, 0)); m.join(bk)
    on_chart(m, C, ccw(L(.0008)), rpoly([(-.0035, -.003), (-.0035, .0045, .0015), (.0030, .0057, .0015), (.0042, -.002)], .1, arc=2), 0, True, mat=PB, ang=50); bk = MB(); grid(bk, np.stack([C(np.array([[x_, z_] for z_ in (.372, .406)]), .0006)[0] for x_ in np.linspace(.404, .570, 6)]), mat='reflector'); fixf(bk.p[0], V(0, 1, 0)); m.join(bk)
    M = on(SIDE, (1.660, .588), 0, V(0, 1, 0)); s_ = rpoly([(-.030, -.011, .005), (.030, -.011, .005), (.030, .011, .005), (-.030, .011, .005)], .02, arc=3); plate(m, s_, .0040, (), M, .0015, PB, False); plate(m, offset2(ccw(s_), .0028), .0052, (), M @ xf((0, 0, .0032)), .0024, 'lens_amber', False); o['lamp_front_r'] = m
    return o
def lamps_rear():
    """From the middle outward: reverse, brake, tail; the turn signal goes round the corner."""
    return LP.rear(lambda g=0: tail_loop(g=g), [('light_indicator_rr', 'lens_amber', None, .672, 0, 1), ('light_tail_r', 'lens_red', .672, .545, 0, 1), ('light_brake_r', 'lens_red', .545, .425, 0, 1), ('light_reverse_r', 'lens_clear', .425, None, 0, 1)])
def grille():
    """Black insert between the lamps: a frame, three slats, a void behind them."""
    m = MB(); X, z0, z1 = GR; C = FACE.shifted(-.004); F_ = grille_loop(.0020); I = offset2(ccw(F_), .007); panel(m, C, F_, [(I, edge(gap=0, r=.002, fold=.020))], us=np.linspace(-X + .02, X - .02, 9), vs=[z0 + .005, z1 - .005], cell=.03, e=edge(gap=0, r=.002, fold=.010), mat=PB); x = np.linspace(-X + .008, X - .008, 17)
    for z in np.linspace(z0 + .0200, z1 - .0175, 3): P, N = FACE(np.stack([x, x * 0 + z], 1), -.010); sweep(m, P, rpoly([(.0032, 0, .0015), (.0050, -.022, .002), (-.0012, -.022, .001), (-.0032, 0, .0015)], .1), N, mat=PB, caps=False)
    for q in (-.200, .200): P, N = FACE(np.stack([np.full(4, q), np.linspace(z0 + .006, z1 - .006, 4)], 1), -.018); sweep(m, P, rpoly([(-.002, .004, .001), (-.002, -.014), (.002, -.014), (.002, .004, .001)], .1), N, mat=PB, caps=False)
    return m
badge = kasai
def vent():
    """Four slots behind the front wheel."""
    y, z0, z1, w, n = .728, .598, .690, .040, 4; m = MB(); L = rpoly([(y - w, z0, .006), (y - w, z1, .006), (y + w, z1, .006), (y + w, z0, .006)], .03); h = (z1 - z0 - .012) / n; H_ = [rpoly([(y - w + .007, z0 + .006 + h * i + .003, .003), (y - w + .007, z0 + .006 + h * (i + 1) - .003, .003), (y + w - .007, z0 + .006 + h * (i + 1) - .003, .003), (y + w - .007, z0 + .006 + h * i + .003, .003)], .04, arc=2) for i in range(n)]
    panel(m, SIDE.shifted(.0026), L, [(q, edge(gap=0, r=.0012, fold=.010, seg=1)) for q in H_], cell=.05, e=edge(gap=0, r=.002, fold=.0035), mat=PB); b = MB(); panel(b, SIDE.shifted(-.004), offset2(ccw(L), .004), cell=.04, e=BUTT, mat='black_void'); m.join(b)
    for i in range(n): zc = z0 + .006 + h * (i + .5); P, N = SIDE(np.array([[q, zc] for q in np.linspace(y - w + .006, y + w - .006, 3)]), .0003); sweep(m, P, [(-.0085, -.004), (-.0065, -.0045), (.0082, .0018), (.0070, .0026)], N, mat=PB, caps=False)
    return m
def garnish():
    """Ribbed black panel between the rear lamps; the number plate sits on it."""
    m = MB(); X = XL - .006; z0, z1 = TZ[0] + .001, TZ[1] - .001; panel(m, TAIL.shifted(.0045), quad(-X, X, z0, z1, .008), us=np.linspace(-X + .03, X - .03, 9), vs=[z0 + .02, z1 - .02], cell=.06, e=edge(gap=0, r=.0025, fold=.0055), mat=PB)
    for z in np.linspace(z0 + .018, z1 - .018, 6):
        for sg in (-1, 1): x = np.linspace(sg * .280, sg * (X - .009), 3); P, N = TAIL(np.stack([x, 0 * x + z], 1), .0042); sweep(m, P, rpoly([(-.0055, 0), (-.0040, .0040, .001), (.0040, .0040, .001), (.0055, 0)], .1), N, mat=PB)
    return m
def plate_no(front, z):
    m, f, M = T_.plate_no(front, z)
    if front: return m, f, M
    D = np.eye(4); D[:3, 3] = M[:3, 2] * .0085; return m.moved(D), f.moved(D), D @ M                 # it stands on the garnish
def aerial(): return T_.aerial((-.40, .115))
def rub(y0, y1, z=_rz):
    """Narrow black strip along the side, in line with the strip in the bumpers."""
    m = MB(); y = np.linspace(y0, y1, max(4, int(abs(y1 - y0) / .06))); on_chart(m, SIDE, np.stack([y, z(y)], 1), rpoly([(.0165, -.002), (.0165, .005, .002), (.0125, .0090, .003), (-.0125, .0090, .003), (-.0165, .005, .002), (-.0165, -.002)], .1, arc=2), mat=PB, ang=50, bulge=.003); return m
def drip():
    """Gutter over the door; beside the rear window it runs out."""
    m = MB(); r = rail(.028); r = r[r[:, 0] > -.80]; on_chart(m, SIDE, r, rpoly([(.0065, -.003), (.0065, .0060, .002), (.0040, .0070, .001), (.0026, .0030, .001), (-.0040, .0026, .001), (-.0065, -.003)], .1, arc=2), 0, mat='paint_body'); return m
def badges(s, h):
    """Badge on the grille; names and the lock of the hatch on the tail, which stays where it is when the hatch opens."""
    M = on(FACE, (0, .588), .0010, V(-1, 0, 0)); s.add('badge_front', badge(M, .86), None, None, M); H_ = lambda x, z: on(TAIL, (x, z), .0005, V(1, 0, 0)); m, w = word('Kasai', H_(-.585, .762), .032); w2 = word('Sprint GT', H_(0, .762), .032)[1]; m.join(word('Sprint GT', H_(.585 - w2, .762), .032)[0])
    G = H_(0, .800); lathe(m, [(.0135, 0), (.0135, .0035), (.0115, .0048), (.0095, .0042), (0, .0042)], 20, G, 'chrome'); rbox(m, (0, 0, .0044), (.0016, .009, .0010), .0003, 1, G, 'black_void'); s.add('badge_rear', m)
