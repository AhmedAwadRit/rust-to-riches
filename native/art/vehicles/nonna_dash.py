"""Cabin of the Nonna, 1963: a dash of painted steel with one round instrument in a pod, thin ivory wheel, seats on bent tube, a bench over the gearbox. What follows the car's own lines comes from common_cabin."""
import common_cabin as K
from common_cabin import *
from nonna_numbers import *
from nonna_inner import floor_z_, tuck, tuckz, SHELF, PAN, FW, shelf_y, tun, FL
from nonna_shape import SIDE, CAB, RW, WS, RAIL_ROOF, ROOFC, door_loop, quarter_window, smooth_side, body
IV_, CR, PNT = 'plastic_ivory', 'chrome', 'paint_wheel'
W = np.linspace
fy = lambda x: .500 - .060 * (np.asarray(x) / .58) ** 2        # front edge of the dash
wz = lambda z: np.interp(z, [.62, .74, .81, .872], [1, .985, .950, .885])          # it gets narrower toward the glass
DW = .562
SIDEWAYS = lambda x, s=1: np.array([[0, 0, float(s), x], [1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 0, 1.]])
def loft(m, sec, xs, mat, d, ang=35): xs = A(xs, float); sheet(m, rows(*[np.stack([xs * wz(z), y(xs * wz(z)) if callable(y) else np.full(len(xs), y), np.full(len(xs), z)], 1) for y, z in sec]), d, 0, mat, ang)
off = lambda o: (lambda x: fy(x) + o)
def on_dash(x, z, o=0):
    """Frame on the face of the dash: z toward the seats."""
    y = float(fy(x)) + np.interp(z, [.722, .835], [.016, .001]); n = unit(V(-.36 * x / .58 * .58, -1, .13)); return xf(V(x, y, z) + n * o, n, (1, 0, 0))
CL = V(DX, .4560, .8080); CLM = xf(CL, unit(V(0, -1, .30)), (1, 0, 0)); DR_ = .0585       # the dial
RADIO = (.0, .492, .662)
def dash():
    m = MB(); X = np.r_[-DW, W(-.545, .545, 29), DW]; loft(m, [(lambda x: WS(x, .890) - .009, .887), (lambda x: WS(x, .880) - .016, .8755), (lambda x: WS(x, .880) - .030, .8725), (off(.050), .8705), (off(.018), .8680), (off(.010), .8655)], X, 'plastic_dash_top', V(0, 0, 1))
    loft(m, [(off(.0105), .8660), (off(.0035), .8620), (off(-.0010), .8540), (off(-.0015), .8450), (off(.0010), .8350), (off(.0080), .7820), (off(.0145), .7330), (off(.0150), .7220), (off(.0115), .7145), (off(.0045), .7105), (off(.0010), .7030), (off(.0045), .6955), (off(.0140), .6920), (off(.0400), .6920)], X, PB, V(0, -1, .1), 40)
    for s in (-1, 1): e = [(float(fy(DW * wz(z))) + o, z, DW * wz(z)) for o, z in ((.018, .868), (.0035, .862), (-.0015, .845), (.001, .835), (.0145, .733), (.0045, .7105), (.001, .703), (.0140, .692), (.040, .692))]; sheet(m, rows([(s * x, y, z) for y, z, x in e], [(s * x, y + .11, z) for y, z, x in e]), V(s, 0, 0), 0, PB, 60)
    for s in (-1, 1): z = W(.655, .866, 8); xo = smooth_side(.500, z) - .024; sheet(m, tuck(np.stack([np.column_stack([s * lerp(.440, xo, k), 0 * z + .520 - .012 * k, z]) for k in (0, .35, .7, 1)]), .022), V(0, -1, 0), 0, PB, 60)
    P = np.stack([X[1:-1] * wz(.7275), fy(X[1:-1] * wz(.7275)) + .0148, 0 * X[1:-1] + .7275], 1); sweep(m, P, [(-.0030, -.0004), (.0030, -.0004), (.0024, .0018), (0, .0026), (-.0024, .0018)], V(0, 0, 1), mat=CR, ang=70)
    # pod of the instrument, standing half in the dash
    g = MB(); lathe(g, [(.0660, -.0020), (.0705, -.0030), (.0722, -.0090), (.0716, -.030), (.0690, -.062), (.0640, -.098), (.0540, -.130)], 40, CLM, PB, ang=50); face(g.p[0], ('from', app(CLM, [(0, 0, -.06)])[0])); m.join(g)
    # demister slots, knobs with their collars, lock, lighter
    for x0 in (-.20, .20): rbox(m, (x0, .600, .8722), (.250, .014, .003), .0012, 1, None, CR); rbox(m, (x0, .600, .8740), (.240, .0065, .0012), .0004, 1, None, 'black_void')
    for i, x in enumerate((-.030, .020, .070, .120)): M = on_dash(x, .7800); lathe(m, [(.0120, 0), (.0120, .0022), (.0095, .0036), (.0055, .0040), (.0050, .0150)], 16, M, CR); lathe(m, [(.0050, .0150), (.0090, .0165), (.0112, .0215), (.0105, .0270), (.0062, .0300), (0, .0308)], 16, M, IV_, ang=60)
    # open parcel tray for the passenger, steel with a rolled edge, a vinyl floor
    T = W(.135, .520, 9); loft(m, [(off(.020), .6040), (off(.012), .6080), (off(.004), .6060), (off(.001), .5985), (off(.005), .5915), (off(.014), .5890), (off(.110), .5890)], T, PB, V(0, -1, -.2), 50); loft(m, [(off(.020), .6040), (off(.022), .5945), (.612, .5945), (.614, .640)], T, 'vinyl', V(0, -.5, 1), 40); loft(m, [(off(.014), .589), (.614, .589)], T, PB, V(0, 0, -1))
    for x, d in ((.135, 1), (.520, -1)): o = [(float(fy(x)) + a, z) for a, z in ((.004, .5900), (.002, .6030), (.018, .6120), (.040, .6935), (.110, .6935), (.110, .5900))]; plate(m, A(o), .0030, (), SIDEWAYS(x - .0015), .0008, PB, True)
    # seam of the glovebox frame
    return m
GX, GZ = (.185, .430), (.7440, .8260)
def glovebox():
    """Steel lid in the dash, hinged below, with a chrome knob."""
    m = MB(); X = W(*GX, 8); P = lambda t, o: np.stack([X, fy(X) + np.interp(lerp(*GZ, t), [.733, .782, .835], [.0145, .0080, .0010]) - o, 0 * X + lerp(*GZ, t)], 1); sheet(m, rows(P(0, -.012), P(0, .0010), P(.03, .0032), P(.5, .0036), P(.97, .0032), P(1, .0010), P(1, -.012)), V(0, -1, .1), 0, PB, 34); sheet(m, rows(P(.02, -.010), P(.98, -.010)), V(0, 1, 0), 0, DB)
    for x, i, d in ((GX[0], 0, -1), (GX[1], -1, 1)): e = A([P(t, o)[i] for t, o in ((0, -.012), (0, .001), (.03, .0032), (.97, .0032), (1, .001), (1, -.012))]); plate(m, e[:, 1:], .0010, (), SIDEWAYS(x - .0005), .0002, PB, True)
    for x in (GX[0] + .008, GX[1] - .008): f = float(fy(x)); plate(m, A([(f + .020, .748), (f + .012, .815), (f + .060, .782), (f + .072, .750)]), .002, (), SIDEWAYS(x), .0004, DB, True)
    sheet(m, rows(np.stack([X, fy(X) + .018, 0 * X + .7485], 1), np.stack([X, fy(X) + .072, 0 * X + .7505], 1)), V(0, 0, 1), .0015, DB); x = sum(GX) / 2; M = on_dash(x, .807, .004); lathe(m, [(.0120, -.002), (.0120, .001), (.0060, .003), (.0055, .009), (.0090, .012), (.0095, .017), (.0060, .020), (0, .0205)], 18, M, CR, ang=60); return m, V(x, float(fy(x)) + .012, GZ[0])
def radio():
    m = MB(); c = V(*RADIO); M = xf(c, unit(V(0, -1, .10)), (1, 0, 0)); rbox(m, (0, 0, -.052), (.168, .046, .100), .003, 1, M, BK_); plate(m, rpoly([(-.086, -.0245, .006), (.086, -.0245, .006), (.086, .0245, .006), (-.086, .0245, .006)], .1), .004, (), M @ xf((0, 0, -.003)), .0014, CR, False); plate(m, rpoly([(-.052, -.0165, .003), (.052, -.0165, .003), (.052, .0165, .003), (-.052, .0165, .003)], .2), .0012, (), M @ xf((0, 0, .0010)), .0003, 'face_radio', False); uvfit_(m, .104, .033)
    for s in (-1, 1): lathe(m, [(.0125, .001), (.0125, .010), (.0105, .0135), (0, .0140)], 18, M @ xf((s * .069, 0, 0)), IV_); lathe(m, [(.0142, .001), (.0142, .0030), (.0120, .0040)], 18, M @ xf((s * .069, 0, 0)), CR)
    return m
BK_ = 'steel_black'
LAMP = {'oil': (-.0300, -.0290), 'battery': (-.0185, -.0375), 'indicator': (-.0062, -.0420), 'high_beam': (.0062, -.0420), 'temp': (.0185, -.0375), 'brake': (.0300, -.0290)}
SPEED, TEMP, FUEL = (0, 0, .0010), (-.0205, -.0100, .0004), (.0205, -.0100, .0004)
def cluster():
    m = MB(); g = MB(); lathe(g, [(.0575, -.0040), (.0575, .0015), (.0592, .0062), (.0628, .0078), (.0668, .0062), (.0690, .0010), (.0690, -.0050)], 44, CLM, CR, ang=70); face(g.p[0], ('from', app(CLM, [(0, 0, -.03)])[0])); m.join(g); plate(m, circle2((0, 0), DR_, 40), .001, (), CLM @ xf((0, 0, -.0035)), .0001, 'face_gauges', False); uvfit_(m, DR_ * 2, DR_ * 2); L = {}
    for k, (x, y) in LAMP.items(): q = MB(); lathe(q, [(.0038, -.0026), (.0034, -.0012), (.0018, -.0004), (0, -.0002)], 12, CLM @ xf((x, y, 0)), 'lamp_' + ('red' if k in ('oil', 'battery', 'temp', 'brake') else 'blue' if k == 'high_beam' else 'green')); L[k] = (q, app(CLM, [(x, y, 0)])[0])
    c = MB(); lathe(c, [(.0580, .0042), (.040, .0066), (.020, .0080), (0, .0084)], 32, CLM, 'glass_gauges', ang=80); face(c.p[0], CLM[:3, 2]); return m, L, c
def needle(l, w=.0024, tail=.010, cap=.0050):
    m = MB(); plate(m, A([(-w * .5, -tail), (w * .5, -tail), (w * .42, l * .7), (.0003, l), (-.0003, l), (-w * .42, l * .7)]), .0008, (), None, .0002, 'needle_red', False); lathe(m, [(cap, 0), (cap * .95, .0022), (cap * .7, .0030), (0, .0030)], 14, None, 'plastic_black'); return m
WR_ = .194
def wheel():
    """Two-spoke wheel, thin ivory rim, half a chrome horn ring, shield in the middle."""
    m = MB(); M = WM_; R = WR_; t = np.arange(64) / 64 * 2 * np.pi; a = np.arange(8) / 8 * 2 * np.pi; sweep(m, app(M, np.stack([R * np.cos(t), R * np.sin(t), 0 * t], 1)), np.stack([.0084 * np.cos(a), .0100 * np.sin(a)], 1), M[:3, 2], True, mat=IV_, ang=70); u = W(0, 1, 11)
    for s in (-1, 1): a0 = math.radians(-12); d = V(s * math.cos(a0), math.sin(a0), 0); P = np.array([d * r + V(0, 0, h) for r, h in zip(lerp(.028, R - .002, u), -.034 + .034 * u ** 1.5)]); sweep(m, app(M, P), rpoly([(-.012, -.0045, .003), (.012, -.0045, .003), (.012, .0045, .003), (-.012, .0045, .003)], .1, arc=2), M[:3, 2], mat=IV_, scale=np.stack([W(1.5, .75, 11), W(1.2, .9, 11)], 1))
    lathe(m, [(.016, -.100), (.0230, -.095), (.0250, -.060), (.0420, -.046), (.0460, -.036), (.0440, -.026), (.0340, -.0210)], 28, M, IV_, ang=60); lathe(m, [(.0345, -.0225), (.0350, -.0175), (.0310, -.0120), (.0200, -.0090), (0, -.0080)], 28, M, CR, ang=60)
    b = W(math.pi * 1.10, math.pi * 1.90, 25); Q = np.stack([.112 * np.cos(b), .112 * np.sin(b), 0 * b - .012], 1); tube(m, app(M, Q), .0032, 7, CR)
    for s in (-1, 1): e = Q[0] if s < 0 else Q[-1]; tube(m, app(M, [e, e * V(.72, .72, 1) + V(0, 0, -.004), e * V(.36, .36, 1) + V(0, 0, -.007)]), .0030, 7, CR)
    m.join(own('trim').badge(M @ xf((0, 0, -.0078)), .40)); return m
def column():
    m = MB(); M = WM_; lathe(m, [(.0205, -.108), (.0215, -.112), (.0215, -.262), (.0170, -.268), (0, -.268)], 20, M, PB); lathe(m, [(.0300, -.150), (.0315, -.154), (.0315, -.166), (.0300, -.170)], 20, M, CR); a = WC - WA * .262; b, c = V(-.283, .590, .330), V(-.262, .772, .262); tube(m, [a, lerp(a, b, .5), b, lerp(b, c, .5), c], .0080, 8, 'steel_bare')
    for p in (a - V(0, -.006, .012), c - unit(c - b) * .03): lathe(m, [(0, -.016), (.0135, -.014), (.0135, .014), (0, .016)], 12, xf(p, unit(b - a)), 'steel_black')
    Bk = on_dash(DX, .706); rbox(m, a + WA * .075 + V(0, .016, .020), (.060, .014, .050), .003, 1, None, PB); lathe(m, [(.026, -.004), (.024, .004), (.012, .012)], 14, xf(V(-.2835, .588, .338), unit(a - b)), 'rubber'); st = {}
    for s, nm in ((-1, 'stalk_l'), (1, 'stalk_r')): q = MB(); P = smooth_path([(s * .028, .006, -.160), (s * .080, .010, -.150), (s * .142, .018, -.120)], n=8); tube(q, app(M, P), .0030, 8, CR); T = unit(P[-1] - P[-2]); lathe(q, [(.0035, -.008), (.0068, -.004), (.0084, .006), (.0074, .015), (.0040, .0185), (0, .019)], 14, xf(app(M, [P[-1]])[0], M[:3, :3] @ T), IV_); st[nm] = (q, app(M, [P[0]])[0])
    k = on_dash(-.180, .7800); k = xf(k[:3, 3], k[:3, 2], (0, 0, 1)); lathe(m, [(.0165, -.004), (.0165, .0035), (.0145, .0060), (.0110, .0060)], 20, k, CR); b_ = MB(); lathe(b_, [(.0110, .0040), (.0110, .0070), (.0098, .0080), (0, .0080)], 18, k, 'steel_zinc'); rbox(b_, (0, 0, .0083), (.0018, .0080, .0010), .0003, 1, k, 'black_void'); return m, st, b_, k @ xf((0, 0, -.0100))
def pedals():
    o = {}
    for nm, x, w in (('pedal_clutch', -.352, .046), ('pedal_brake', -.272, .048)):
        m = MB(); top = V(x, .572, .566); pad = V(x, .487, .338); sweep(m, smooth_path([top, V(x, .566, .47), V(x, .530, .395), pad + V(0, .014, .006)], n=9), [(-.0035, -.009), (.0035, -.009), (.0035, .009), (-.0035, .009)], V(1, 0, 0), mat=BK_); M = xf(pad, unit(V(0, -.82, .57)), (1, 0, 0)); rbox(m, (0, 0, .001), (w, .050, .005), .002, 1, M, BK_); rbox(m, (0, 0, .0065), (w + .005, .055, .009), .003, 2, M, 'rubber_pedal'); [rbox(m, (0, v, .0115), (w - .008, .0042, .003), .0008, 1, M, 'rubber_pedal') for v in W(-.018, .018, 4)]; lathe(m, [(0, -.016), (.010, -.016), (.010, .016), (0, .016)], 12, xf(top, (1, 0, 0)), BK_); o[nm] = (m, top)
    m = MB(); x = -.186; top = V(x, .598, .520); tube(m, smooth_path([top, V(x, .590, .44), V(x, .560, .372), V(x, .535, .342)], n=8), .0042, 8, BK_); M = xf(V(x, .515, .312), unit(V(0, -.80, .60)), (1, 0, 0)); rbox(m, (0, 0, .003), (.038, .098, .008), .003, 2, M, 'rubber_pedal'); [rbox(m, (0, v, .0075), (.030, .0035, .002), .0006, 1, M, 'rubber_pedal') for v in W(-.038, .038, 8)]; o['pedal_throttle'] = (m, top); b = MB(); rbox(b, (-.312, .592, .568), (.150, .050, .056), .004, 1, None, BK_); return o, b
def levers():
    """Long bent gear stick with an ivory ball, short handbrake, choke lever behind it."""
    g = MB(); zt = lambda y: FL + float(tun(0, y)); p = V(0, .165, zt(.165) + .006); q = smooth_path([p, p + V(0, .010, .10), p + V(0, -.004, .19), p + V(0, -.052, .285)], n=12); tube(g, q, W(.0062, .0048, 12), 10, CR); d = unit(q[-1] - q[-2]); N_ = xf(q[-1], d); t = W(-.95, 1.571, 9); lathe(g, [(.0190 * math.cos(a), .0170 + .0190 * math.sin(a)) for a in t], 20, N_, IV_, ang=70); lathe(g, [(.0085, -.010), (.0085, .0030), (.0108, .0032)], 14, N_, CR)
    lathe(g, [(.0085, .056), (.0150, .050), (.0140, .043), (.0230, .035), (.0210, .028), (.0330, .019), (.0310, .012), (.0440, .004), (.0460, .000)][::-1], 20, xf(p), 'rubber', ang=50); bz = MB(); lathe(bz, [(.0520, -.004), (.0510, .0020), (.0440, .0038)], 24, xf(p), CR); fixout_(bz, p)
    h = MB(); hp = V(0, -.090, zt(-.09) + .016); P = smooth_path([hp, hp + V(0, -.055, .010), hp + V(0, -.110, .026)], n=6); sweep(h, P, [(-.006, -.008), (.006, -.008), (.006, .008), (-.006, .008)], V(0, .2, 1), mat=PNT); H_ = xf(P[-1], unit(P[-1] - P[-2]), (1, 0, 0)); lathe(h, [(.0090, -.004), (.0110, .003), (.0120, .030), (.0110, .062), (.0125, .092), (.0095, .100), (.0050, .101)], 16, H_, IV_, ang=60); lathe(h, [(.0042, .100), (.0042, .110), (0, .112)], 10, H_, CR); b2 = MB(); rbox(b2, hp + V(0, -.020, -.008), (.036, .090, .026), .005, 2, None, PNT)
    c = V(.034, -.055, zt(-.055) - .010); tube(b2, [c, c + V(.002, .004, .030), c + V(.004, .012, .058)], .0028, 6, CR); lathe(b2, [(0, -.004), (.0068, 0), (.0080, .007), (.0060, .014), (0, .016)], 12, xf(c + V(.004, .012, .058), (.05, .2, 1)), IV_); return g, p, bz, h, hp, b2
def fixout_(m, c):
    for q in m.p: face(q, ('from', A(c) - V(0, 0, .05)))
def heater_core():
    """Heater box under the middle of the dash, two pipes down through the toe board."""
    m = MB(); c = V(.010, .560, .562); rbox(m, c, (.210, .096, .120), .012, 2, None, BK_); rbox(m, c + V(0, 0, .010), (.216, .100, .008), .002, 1, None, BK_); lathe(m, [(.040, .046), (.040, .052), (.036, .056), (.030, .052), (0, .052)], 24, xf(c, (0, -1, 0)), 'plastic_black', ang=40); [rbox(m, c + V(0, -.0545, z), (.062, .003, .004), .001, 1, None, CR) for z in (-.018, 0, .018)]
    for s in (-1, 1): tube(m, smooth_path([c + V(s * .040, .010, -.056), V(s * .048, .580, .440), V(s * .048, .592, .350)], n=8), .0085, 9, 'alloy_dull')
    return m
def carpet():
    m = MB(); X = np.r_[0, .040, .062, .076, .092, .108, .135, .19, .26, .34, .42, .49, .53, .552]; X = np.unique(np.round(np.r_[-X, X], 4)); Y = np.r_[W(-.494, -.436, 8), W(-.395, -.09, 6), -.055, -.031, -.013, .03, .073, .091, .110, W(.14, .42, 6), W(.455, .598, 8)]; xx, yy = np.meshgrid(X, Y, indexing='ij'); z = floor_z_(xx, yy) + .011 + .0012 * np.sin(xx * 23 + yy * 11) * np.sin(yy * 17); sheet(m, np.stack([xx, yy, z], 2), V(0, 0, 1), 0, CA, 70)
    q = X; h = lambda x: .605 - .012 * (np.abs(x) / .5) ** 4; sheet(m, rows(np.stack([q, 0 * q + .598, z[:, -1]], 1), np.stack([q, h(q), 0 * q + .400], 1), np.stack([q, h(q), 0 * q + .52], 1), np.stack([q, h(q), 0 * q + .66], 1)), V(0, -1, 0), 0, CA, 60)
    for s in (-1, 1): y = W(.470, .606, 6); sheet(m, np.stack([np.stack([s * (smooth_side(y, 0 * y + max(z_, .3)) - .085 - k), y, 0 * y + z_], 1) for z_, k in ((.205, .02), (.32, .008), (.50, 0), (.66, 0), (.80, .012))]), V(-s, 0, 0), 0, 'vinyl', 60)
    z = W(.205, .80, 13); k = np.interp(z, [.205, .32, .50, .66, .80], [.02, .008, 0, 0, .012]); at = lambda y, d: np.stack([smooth_side(0 * z + y, np.maximum(z, .3)) - d, 0 * z + y, z], 1); q = MB(); sheet(q, rows(at(.4715, .085 + k), at(.4660, .0862 + k), at(.4600, .0835 + k * .6), at(.4594, .0725)), V(-1, -.5, 0), 0, 'vinyl', 60); m.join(q); m.join(q.mirrored())          # rolled edge up to the flange of the door opening: one looked past it into the fender
    return m
def mats():
    m = MB()
    for s in (-1, 1):
        o = rpoly([(.128, .115, .03), (.500, .115, .03), (.500, .400, .04), (.128, .400, .04)], .06); z = FL + .0195; panel(m, Func(lambda ab, s=s: np.stack([s * ab[:, 0], ab[:, 1], z + 0 * ab[:, 0]], 1), 1 if s > 0 else -1), o, cell=.12, e=edge(gap=0, r=.002, fold=.003), mat='rubber_mat')
        for q in np.arange(.155, .480, .026): sweep(m, [(s * q, .145, z), (s * q, .370, z)], [(-.0050, 0), (.0050, 0), (.0030, .0026), (-.0030, .0026)], V(0, 0, 1), mat='rubber_mat')
    return m
SEAT = V(.300, -.155, .352); BOLTS = [(sx * .165, y) for sx in (-1, 1) for y in (-.206, .206)]        # clear of the legs, so that a socket goes on
def seat():
    """Small bucket on a frame of bent tube. Built round x = 0, right seat."""
    m = MB(); C = V(0, SEAT[1], SEAT[2]); M = xf(C, unit(V(0, -.12, 1)), (1, 0, 0)); w = .140; n = 7; seams = W(-w, w, n + 1); us = np.unique(np.round(np.r_[np.concatenate([[s - .008, s, s + .008] for s in seams]), (seams[1:] + seams[:-1]) / 2, -.178, .178], 4)); mt = lambda c: np.where((np.abs(c[:, 0]) < w), 'fabric_seat', 'vinyl')
    h = lambda ab: .062 + pleats(ab[:, 0], w, n, .0075) + .010 * sstep((np.abs(ab[:, 0]) - w) / .03) - .026 * sstep((ab[:, 1] - .12) / .12) - .010 * (1 - (ab[:, 0] / .2) ** 2) * (1 - (ab[:, 1] / .22) ** 2); m.join(soft(M, rpoly([(-.205, -.220, .06), (.205, -.220, .06), (.200, .225, .07), (-.200, .225, .07)], .035), h, .030, us, W(-.17, .20, 8), mt, r=.026, pipe=.0036, side='vinyl'))
    B = xf(C + V(0, -.222, .030), unit(V(0, .935, .355)), (1, 0, 0)); B[:3, :3] = B[:3, :3] if (B[:3, 1] @ V(0, 0, 1)) > 0 else B[:3, :3] @ np.diag([-1, -1, 1.]); ht = .480
    hb = lambda ab: .040 + pleats(ab[:, 0], w, n, .0075) * (1 - sstep((ab[:, 1] - .345) / .02)) + .008 * sstep((np.abs(ab[:, 0]) - w) / .03) + .012 * np.exp(-((ab[:, 1] - .15) / .10) ** 2) - .008 * (1 - (ab[:, 0] / .2) ** 2) - .010 * sstep((ab[:, 1] - .36) / .1); mb = lambda c: np.where((np.abs(c[:, 0]) < w) & (c[:, 1] < .352), 'fabric_seat', 'plastic_trim' if False else 'vinyl')
    m.join(soft(B, rpoly([(-.198, .0, .04), (.198, .0, .04), (.200, .30, .2), (.172, ht, .110), (-.172, ht, .110), (-.200, .30, .2)], .035), hb, .028, us, np.r_[.05, .11, .17, .23, .29, .335, .352, .368, .41, .45], mb, r=.024, pipe=.0036, side='vinyl')); q = MB(); G = app(B, np.array([[x, y, -.0290] for x in (-.16, .16) for y in (.03, .40)])).reshape(2, 2, 3); sheet(q, G, -B[:3, 2], 0, 'vinyl'); m.join(q)
    f = FL + .024; bk = lambda x, y: app(B, [(x, y, -.034)])[0]
    for s in (-1, 1): x = s * .165; tube(m, smooth_path([V(x, C[1] + .165, f + .026), V(x, C[1] + .180, f + .07), V(x, C[1] + .175, C[2] - .046), V(x, C[1] + .02, C[2] - .048), V(x, C[1] - .17, C[2] - .052), bk(s * .176, .02), bk(s * .178, .18), bk(s * .165, .33)], ds=.032), .0105, 9, PNT); tube(m, smooth_path([V(x, C[1] - .165, f), V(x, C[1] - .150, f + .05), V(x, C[1] - .110, C[2] - .050)], n=7), .0100, 9, PNT); [rbox(m, (x, C[1] + k * .188, FL + (.0430 if k > 0 else .0170)), (.036, .074, .006), .002, 1, None, PNT) for k in (-1, 1)]
    tube(m, [V(-.165, C[1] + .172, C[2] - .062), V(.165, C[1] + .172, C[2] - .062)], .0085, 8, PNT); tube(m, [bk(-.165, .33), bk(-.120, .40), bk(.120, .40), bk(.165, .33)], .0100, 8, PNT); lathe(m, [(.0070, 0), (.0070, .035), (.0110, .038), (.0110, .062), (.008, .066), (0, .066)], 12, xf(V(.165, C[1] + .06, C[2] - .058), (1, 0, 0)), IV_); return m
def bench():
    c, b = MB(), MB(); w = .345; n = 12; mt = lambda q: np.where(np.abs(q[:, 0]) < w, 'fabric_seat', 'vinyl'); seams = W(-w, w, n + 1); us = np.unique(np.round(np.r_[np.concatenate([[s - .008, s, s + .008] for s in seams]), (seams[1:] + seams[:-1]) / 2, -.368, .368], 4)); M = xf(V(0, -.668, .522), unit(V(0, -.10, 1)), (1, 0, 0)); h = lambda ab: .050 + pleats(ab[:, 0], w, n, .0070) - .020 * sstep((ab[:, 1] - .10) / .10) - .008 * (1 - (np.abs(np.abs(ab[:, 0]) - .19) / .19) ** 2); c.join(soft(M, rpoly([(-.392, -.190, .03), (.392, -.190, .03), (.392, .184, .045), (-.392, .184, .045)], .045), h, .040, us, np.r_[-.15, -.08, -.01, .06, .11, .150], mt, r=.022, side='vinyl', bottom=False))
    o = offset2(ccw(rpoly([(-.392, -.190, .03), (.392, -.190, .03), (.392, .184, .045), (-.392, .184, .045)], .045)), .020); up = lambda P: np.column_stack([P[:, :2], np.maximum(P[:, 2], np.where(np.abs(P[:, 0]) < .20, floor_z_(P[:, 0], P[:, 1]) + .010, 0))]); U = Func(lambda ab: up(app(M, np.column_stack([ab, 0 * ab[:, 0] - .040]))), 1); _, N = U(np.array([[.3, 0.]])); U.sign = 1 if N[0][2] < 0 else -1
    for q in c.p: q['P'] = up(q['P'])
    panel(c, U, o, us=[-.17, -.14, -.11, 0, .11, .14, .17], vs=[-.17, -.1, 0, .1], cell=.06, e=BUTT, mat='vinyl')      # its underside goes over the hump of the pan
    B = xf(V(0, -.868, .562), unit(V(0, .955, .295)), (1, 0, 0)); B[:3, :3] = B[:3, :3] if (B[:3, 1] @ V(0, 0, 1)) > 0 else B[:3, :3] @ np.diag([-1, -1, 1.]); h = lambda ab: .036 + pleats(ab[:, 0], w, n, .0070) * (1 - sstep((ab[:, 1] - .245) / .02)) + .008 * np.exp(-((ab[:, 1] - .12) / .08) ** 2); mb = lambda q: np.where((np.abs(q[:, 0]) < w) & (q[:, 1] < .250), 'fabric_seat', 'vinyl'); b.join(soft(B, rpoly([(-.390, 0, .03), (.390, 0, .03), (.386, .315, .045), (-.386, .315, .045)], .045), h, .026, us, np.r_[.04, .09, .14, .19, .235, .250, .265, .29], mb, r=.020, side='vinyl')); return c, b
def lining():
    """Headliner cut to this roof, with the headers over both windows; small visors; mirror, dome lamp and strap from the shared cabin."""
    _, _, r, g, l = K.lining(); m = MB(); xs = .468; C = Rev(ROOFC, .022); yf = lambda x: WS(x, 1.225) - .052; yb = lambda x: RW(np.clip(np.abs(x), 0, .43), 1.236) + .040; X = W(-xs, xs, 24); q = W(float(yb(xs)), float(yf(xs)), 26)[1:-1]
    bows = lambda ab: V(0, 0, -.005) * (1 - np.abs(np.sin(ab[:, 1:2] * np.pi / .36)) ** .35); L = Func(lambda ab: C(ab)[0] - bows(ab), 1); _, N = L(np.array([[0, -.3]])); L.sign = 1 if N[0][2] < 0 else -1; o = np.vstack([np.stack([X, yb(X)], 1), np.stack([0 * q + xs, q], 1), np.stack([X, yf(X)], 1)[::-1], np.stack([0 * q - xs, q], 1)[::-1]])
    panel(m, L, o, us=W(-.44, .44, 15), vs=np.unique(np.round(np.r_[W(-.84, .24, 14), -.72, -.725, -.715, -.36, -.365, -.355, 0, -.005, .005], 4)), cell=.05, e=edge(gap=0, r=.005, fold=.008), mat='headliner')
    top = lambda x, y: L(np.stack([x, y], 1))[0]; X = W(-.440, .440, 21); P = top(X, yf(X) - .006); sheet(m, rows(P + V(0, -.006, .004), P + V(0, 0, -.001), P + V(0, .012, -.003), *[np.stack([X, WS(X, z) - d, 0 * X + z], 1) for z, d in ((1.226, .026), (1.212, .020), (1.202, .013))]), V(0, -1, -.4), 0, 'headliner', 60)
    X = W(-.456, .456, 23); P = top(X, yb(X) + .006); sheet(m, rows(P + V(0, .006, .004), P + V(0, 0, -.001), P + V(0, -.010, -.003), *[np.stack([X * k, RW(X * k, z) + d, 0 * X + z], 1) for z, d, k in ((1.232, .024, .97), (1.220, .017, .93), (1.212, .012, .90))]), V(0, 1, -.4), 0, 'headliner', 60)
    v = MB()
    for s in (-1, 1): P, N = C(np.array([[s * .250, .212]])); n = N[0] if N[0][2] < 0 else -N[0]; M = xf(P[0] + n * .012, n, (1, 0, 0)); v.join(soft(M, rpoly([(-.150, -.058, .02), (.150, -.058, .02), (.150, .052, .03), (-.150, .052, .03)], .05), lambda ab: .005 + 0 * ab[:, 0], .007, None, None, lambda c: np.full(len(c), 'headliner'), bulge=.002, r=.005, pipe=0, side='headliner')); [tube(v, app(M, [(e * .140, .047, -.001), (e * .166, .050, -.008)]), .0045, 8, CR) for e in (-1, 1)]
    return m, v, r, g, l
def back_w(z, x=.440):
    """Side chart w of the edge beside the rear window at height z."""
    z = np.atleast_1d(A(z, float)); return CAB.inv(np.stack([0 * z + x, RW(x, z), z], 1), np.stack([0 * z - 1.02, z], 1))
def pillars():
    """A pillar in painted steel; quarter panel from the door round to the rear window in cream vinyl on board. Right side."""
    m = MB(); q = K.pillars(); m.p = [dict(q.p[0])]; hy = W(PILLAR + .005, YE - .015, 15); hz = np.array([float(RAIL_ROOF(min(v, PILLAR))) - .042 for v in hy]); xb = smooth_side(hy, hz) - .072; P = Rev(ROOFC, .015)(np.stack([0 * hy + .425, hy], 1))[0]; h0 = np.stack([xb, hy, hz], 1); sheet(m, rows(h0, h0 + V(-.007, 0, .003), lerp(h0, P, .55) + V(-.009, 0, .001), P), V(-1, 0, -.6), 0, 'headliner', 60)
    for p in m.p: p['mat'] = PB if p['mat'] == 'plastic_trim' else p['mat']
    Z = DR.z; C = Rev(CAB, .052); qw = ccw(quarter_window(.035)); yj = lambda z: np.interp(z, [Z(.62), Z(.90), Z(1.29)], [YE - .004 + .0145, YE + .0145, YE + .038 + .0105]); z0 = .612; zz = W(z0, 1.215, 12); vr = np.r_[W(YE + .030, -.70, 9), W(-.75, -.96, 6)]; rt = float(back_w([1.205])[0, 0]); vr = np.r_[W(YE + .030, -.72, 9), W(-.76, rt, 7)]; tz = np.minimum(np.array([float(RAIL_ROOF(max(v, -.90))) - .050 for v in vr]), 1.215 + (vr + 1.02) * .02 + .03); hz = W(tz[-1], .905, 9); rb = back_w(hz)[:, 0]; wf = -.905; o = np.vstack([np.stack([yj(zz), zz], 1), np.stack([vr, tz], 1), np.stack([rb, hz], 1)[1:], [(float(back_w([.880])[0, 0]) + .02, .880), (-.965, .878), (-.935, .876), (wf, .872), (wf, .74)], np.stack([W(wf, YE + .010, 12), 0 * W(0, 1, 12) + z0], 1)[:-1]])
    panel(m, C, o, [(offset2(qw, .004), edge(gap=0, r=.005, fold=.036))], us=np.r_[W(rb.min() + .02, -.80, 10), W(-.77, YE - .030, 11)], vs=np.r_[.64, .70, .76, .82, .86, .90, .95, 1.0, 1.05, 1.1, 1.15, 1.19], e=edge(gap=0, r=.004, fold=.012), mat='plastic_trim')
    # corner beside the rear window, from the board to the rubber; soft strip between board and headliner
    z = W(.884, 1.222, 11); a = C(np.stack([back_w(z)[:, 0] + .006, z], 1))[0]; xw = np.interp(z, [.884, .930, 1.180, 1.222], [.392, .417, .388, .366]) - .0185 * sstep((z - .905) / .02); b = np.stack([xw, RW(xw, z) + .0125, z], 1); sheet(m, rows(a + V(0, .0015, 0), lerp(a, b, .12) + V(-.004, .004, 0), lerp(a, b, .5) + V(-.006, .004, 0), lerp(a, b, .9) + V(-.002, .003, 0), b), V(-1, 1.5, 0), 0, 'plastic_trim', 50)
    z = W(z0 + .002, .876, 7); a = C(np.stack([0 * z + wf - .004, z], 1))[0]; sheet(m, rows(a + V(.001, 0, 0), a + V(.0015, -.010, 0), np.stack([a[:, 0] + .002, shelf_y(z) + .001, z], 1)), V(-1, 0, 0), 0, 'plastic_trim', 60)
    x = W(0, .400, 9); sheet(m, rows(*[np.stack([x, RW(x, h) + d, 0 * x + h], 1) for h, d in ((.922, .012), (.914, .0155), (.878, .0165))]), V(0, 1, 0), 0, 'plastic_trim', 50)
    y = np.r_[W(YE + .042, -.72, 10), W(-.76, -.862, 6)]; zt = np.interp(-y, -vr, tz) - .010; a = C(np.stack([np.maximum(y, rt + .006), zt], 1))[0]; P = Rev(ROOFC, .015)(np.stack([0 * y + .452, y], 1))[0]; sheet(m, rows(a + V(-.002, 0, 0), a + V(-.008, 0, .010), lerp(a, P, .5) + V(-.008, 0, -.002), P), V(-1, 0, -.6), 0, 'headliner', 60)
    return m
def quarter():
    """Ledge over the wheel housing with its vinyl cover; lower B post. Right side."""
    m = MB(); y = W(-.592, FW + .006, 9); xo = lambda y, z: smooth_side(y, 0 * y + z) - .048; sheet(m, np.stack([np.column_stack([lerp(.399, 0, 0) + 0 * y, y, 0 * y + PAN + .010]), np.column_stack([0 * y + .399, y, 0 * y + .598]), np.column_stack([0 * y + .403, y, 0 * y + .6045]), np.column_stack([0 * y + .412, y, 0 * y + .6070]), np.column_stack([lerp(.412, xo(y, .612), .5), y, 0 * y + .609]), np.column_stack([xo(y, .612), y, 0 * y + .611])]), V(-1, 0, .5), 0, 'vinyl', 45)
    y = W(YE + .010, -.592, 5); z = [(.220, .072), (.40, .070), (.60, .066), (.614, .060)]; sheet(m, np.stack([np.column_stack([smooth_side(y, 0 * y + max(a, .3)) - b, y, 0 * y + a]) for a, b in z]), V(-1, 0, 0), 0, 'vinyl', 60)
    for za, zb, k, mt in ((.215, .612, 7, 'vinyl'), (.612, 1.215, 12, 'plastic_trim')): q = W(za, zb, k); yq = np.interp(q, [.62, .90, 1.29], [YE - .004, YE, YE + .038]); sx = smooth_side(yq, np.maximum(q, .3)); sheet(m, rows(np.column_stack([sx - .046, yq + .008, q]), np.column_stack([sx - .062, yq + .002, q]), np.column_stack([sx - .074, yq + .010, q]), np.column_stack([sx - .0785, yq + .0165, q])), V(-1, -.5, 0), 0, mt, 60)
    x = W(.398, float(smooth_side(-.592, .5)) - .066, 4); sheet(m, np.stack([np.column_stack([x, 0 * x - .590, 0 * x + a]) for a in (PAN, .54, .6085)]), V(0, 1, 0), 0, 'vinyl')
    y = W(-.590, -.478, 5); sheet(m, np.stack([np.column_stack([lerp(.385, smooth_side(y, 0 * y + .47) - .062, k), y, 0 * y + PAN + .006]) for k in (0, .5, 1)]), V(0, 0, 1), 0, 'vinyl'); x = W(.40, .565, 5); sheet(m, np.stack([np.column_stack([x, 0 * x + b, 0 * x + a]) for a, b in ((.20, -.447), (.34, -.455), (PAN + .006, -.476))]), V(0, 1, 0), 0, CA)
    z = W(.600, SHELF + .002, 6); g = tuck(np.stack([np.column_stack([lerp(.372, .560, k) + 0 * z, shelf_y(z) + .004, z]) for k in (0, .33, .67, 1)]), .014); sheet(m, g, V(0, 1, 0), 0, 'vinyl'); return m
def card():
    """Door card: brown vinyl, a cream field between two bright strips, armrest, chrome lever and winder."""
    m = MB(); offs = .0830; Y, Z = DR.y, DR.z; za, zb = Z(.575), Z(.800); ch = Func(lambda ab: np.stack([smooth_side(ab[:, 0], ab[:, 1]) - offs, ab[:, 0], ab[:, 1]], 1), 1); _, N = ch(np.array([[0, .7]])); ch.sign = 1 if N[0][0] < 0 else -1; o = rpoly(DR.yz([(.605, .305, .03), (.605, .868, .02), (-.480, .876, .02), (-.480, .305, .035)]), .05); k = MB(); panel(k, ch, o, us=Y(W(-.45, .575, 14)), vs=np.r_[Z(W(.33, .54, 5)), za - .004, za + .004, Z(W(.62, .76, 4)), zb - .004, zb + .004, Z(.835)], e=edge(gap=0, r=.004, fold=.006), mat='vinyl')
    for i, q in enumerate(k.p):
        c = q['UV'].mean(1); w = (c[:, 1] > za) & (c[:, 1] < zb) if i < 2 else np.zeros(len(c), bool)
        for sel, mt in ((w, 'plastic_trim'), (~w, 'vinyl')):
            if sel.any(): m.p.append(dict(q, F=q['F'][sel], UV=q['UV'][sel], N=q['N'][sel], mat=mt))
    for z in (za, zb): y = Y(W(.590, -.466, 12)); sweep(m, ch(np.stack([y, 0 * y + z], 1), .0005)[0], [(-.0036, 0), (.0036, 0), (.0024, .0024), (-.0024, .0024)], V(-1, 0, 0), mat=CR)
    P, _ = ch(np.array([[Y(-.12), Z(.625)]])); p = P[0]; rbox(m, p + V(-.026, 0, 0), (.054, .270, .034), .013, 3, None, 'vinyl', taper=lambda Q_: Q_ + np.stack([.012 * (Q_[:, 1] / .135) ** 2, 0 * Q_[:, 0], .010 * (Q_[:, 1] / .135)], 1)); [lathe(m, [(.0060, 0), (.0055, .0020), (0, .0026)], 10, xf(p + V(-.053 + .012 * .55, s * .10, .003 + s * .0074), (-1, 0, 0)), CR) for s in (-1, 1)]
    P, _ = ch(np.array([[Y(.10), Z(.735)]])); H_ = xf(P[0], (-1, 0, 0), (0, -1, 0)); lathe(m, [(.0200, 0), (.0200, .0030), (.0150, .0060), (0, .0062)], 20, H_, CR, ang=50); lv = MB(); lathe(lv, [(.0085, .004), (.0085, .018), (.0060, .021), (0, .021)], 14, H_, CR); sweep(lv, app(H_, smooth_path([(0, 0, .0175), (.030, .001, .0190), (.070, .004, .0215), (.092, .006, .0190)], n=8)), rpoly([(-.0075, -.0022, .002), (.0075, -.0022, .002), (.0075, .0022, .002), (-.0075, .0022, .002)], .1, arc=2), H_[:3, 2], mat=CR, scale=W(1.1, .75, 8))
    P, _ = ch(np.array([[Y(.290), Z(.640)]])); W_ = xf(P[0], (-1, 0, 0), (0, -.5, .85)); wd = MB(); lathe(m, [(.0230, 0), (.0230, .0025), (.0170, .0050), (0, .0052)], 20, W_, CR, ang=50); lathe(wd, [(.0095, .004), (.0095, .022), (.0060, .025), (0, .025)], 14, W_, CR); sweep(wd, app(W_, smooth_path([(0, 0, .0200), (.040, 0, .0220), (.085, 0, .0290)], n=6)), rpoly([(-.0065, -.0022, .002), (.0065, -.0022, .002), (.0065, .0022, .002), (-.0065, .0022, .002)], .1, arc=2), W_[:3, 2], mat=CR); lathe(wd, [(.0045, .026), (.0095, .031), (.0108, .043), (.0085, .050), (0, .0515)], 14, W_ @ xf((.083, 0, 0)), IV_, ang=60)
    y_ = Y(-.440); P = V(float(smooth_side(y_, Z(.9))) - .032, y_, Z(.899)); kn = MB(); lathe(kn, [(.0032, -.02), (.0032, .006), (.0050, .009), (.0058, .017), (.0046, .023), (0, .0245)], 10, xf(P), IV_, ang=60); return m, lv, H_, wd, W_, kn, P
def sill_trim():
    m = K.sill_trim(); return m
def shelf():
    m = MB(); x = W(-.500, .500, 15); f = shelf_y(SHELF) + .112; yb = RW(np.clip(np.abs(x), 0, .47), .880) + .016; sheet(m, tuck(rows(np.column_stack([x, 0 * x + f + .001, 0 * x + SHELF - .010]), np.column_stack([x, 0 * x + f, 0 * x + SHELF + .004]), np.column_stack([x, 0 * x + f - .006, 0 * x + SHELF + .0075]), np.column_stack([x, lerp(f, yb, .5), 0 * x + SHELF + .0080]), np.column_stack([x, yb, 0 * x + SHELF + .0070])), .016), V(0, .1, 1), 0, 'vinyl', 40); return m
def belts():
    """Lap belts, added later: they hang from the tunnel and from the sill."""
    m = MB(); pr = [(-.0225, -.0006), (.0225, -.0006), (.0225, .0006), (-.0225, .0006)]
    a = V(.092, -.400, .290); P = smooth_path([a, a + V(.006, .006, .060), a + V(.012, .040, .110), a + V(.010, .090, .120)], n=8); sweep(m, P, pr, V(1, .2, 0), mat='webbing'); hexhead(m, xf(a + V(-.001, 0, .006), (1, 0, .2)), .017, .006, CR, True); T = P[-1] - P[-2]; M = xf(P[-1], unit(np.cross(unit(T), V(1, 0, 0))), T); rbox(m, (.030, 0, 0), (.064, .048, .014), .003, 2, M, CR); rbox(m, (.038, 0, .008), (.030, .026, .004), .001, 1, M, 'steel_black')
    b = V(.540, -.395, .250); P = smooth_path([b, b + V(-.010, .003, .060), b + V(-.016, .030, .105), b + V(-.018, .080, .070), b + V(-.018, .115, -.020)], n=11); sweep(m, P, pr, V(1, 0, 0), mat='webbing'); hexhead(m, xf(b + V(.001, 0, .004), (-1, 0, 0)), .017, .006, CR, True); T = P[-1] - P[-2]; M = xf(P[-1], V(1, 0, 0), T); plate(m, rpoly([(0, -.024, .004), (.020, -.024, .004), (.024, -.010), (.055, -.010, .003), (.055, .010, .003), (.024, .010), (.020, .024, .004), (0, .024, .004)], .1), .0024, (), M, .0005, CR); return m
def build():
    o = {}; o['carpet'] = carpet(); o['mats'] = mats(); o['dash'] = dash(); o['glove'] = glovebox(); o['radio'] = radio(); o['cl'] = cluster(); o['nl'] = needle(.0470); o['ns'] = needle(.0140, .0018, .0040, .0030); o['wheel'] = wheel(); o['col'] = column(); o['ped'] = pedals(); o['lev'] = levers(); o['seat'] = seat(); o['bench'] = bench(); o['belt'] = belts(); o['lin'] = lining(); o['pil'] = pillars(); o['quarter'] = quarter(); o['sill'] = sill_trim(); o['card'] = card(); o['shelf'] = shelf(); o['heat'] = heater_core(); o['key'] = K.key(o['col'][3]); return o
