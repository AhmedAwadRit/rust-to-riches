"""Chassis of the Nonna: struts in front, semi-trailing arms and coils behind, water-cooled engine and gearbox at the back axle, trunk with tank and spare in the nose."""
from common_rear import *
from nonna_numbers import *
from kit import *
E = V(*ENGINE_AT)                    # the engine shop gives its places from the middle of the crank; here x right, y forward, z up
FLANGE = E + V(.100, .380, -.030)    # where a driveshaft leaves the gearbox
EXH = E + V(.130, 0, .050)           # exhaust pipe starts, pointing down
MOUNTS = E + V(.170, -.020, -.030)   # rubber mounts on both sides
NOSE = E + V(0, .620, -.110)         # mount under the gearbox nose
WTOP, WLOW = E + V(-.130, .100, .280), E + V(-.150, -.140, .050)          # water stubs, both pointing left
STRUT = CF + V(-.122, -.012, .420), CF + V(-.0945, -.0055, .0715)         # top under the tower, foot at the upright
BJ, P1, P2 = CF + V(-.026, 0, -.108), V(.300, 1.020, .172), V(.300, .840, .172)     # lower arm: ball joint, body pivots
TIE_ = CF + V(-.062, -.128, .010); RACK_ = V(0, .800, .246); RX = .84                # tie rod end, rack, how much the rack is shortened
PO, PI = V(.452, -.560, .262), V(.175, -.640, .286)                      # pivots of the trailing arm
SPR, SHK_LO, SHK_HI = V(.372, -.752, .268), CR + V(-.112, -.098, -.010), V(.452, -1.000, .515)
RAIL = [(.330, 1.360, .262), (.330, 1.10, .205), (.330, .70, .165), (.330, .58, .146), (.330, .0, .144), (.330, -.42, .146), (.330, -.56, .200), (.330, -.70, .330), (.330, -.86, .372), (.330, -1.06, .352), (.330, -1.42, .345)]
SIL = V(.348, -1.240, .252)          # silencer
def scaled(m, k): return m.moved(np.diag([k, k, k, 1.]))
def rim60():
    """Pressed steel wheel, 12 x 4, ten small slots, four bolts on 98 mm. Built in the Pico's size and then brought to this car's."""
    m = MB(); mat = 'steel_wheel'; n = 40
    o = [(.1385, .010), (.1405, .022), (.1565, .032), (.1590, .050), (.1660, .0575), (.1735, .0595), (.1738, .0625), (.1700, .0637), (.1595, .0580), (.1548, .0500), (.1525, .0345), (.1380, .0260), (.1380, -.004), (.1485, -.015), (.1502, -.050), (.1600, -.0590), (.1715, -.0637), (.1738, -.0610), (.1690, -.0575), (.1585, -.0520), (.1560, -.012), (.1405, -.002)]; solid(m, o, n, wm((0, 0, 0)), mat, 40)
    h = Spline([(.028, .0405), (.036, .0405), (.062, .0405), (.0700, .0425), (.0790, .0490), (.0880, .0540), (.0980, .0535), (.1080, .0470), (.1200, .0370), (.1310, .0290), (.1385, .0225)]); Rm = .10; L = 2 * np.pi * Rm
    for s, off in ((1, 0), (-1, -.0032)):
        fn = lambda ab, off=off: np.stack([h(ab[:, 1]) + off, ab[:, 1] * np.cos(ab[:, 0] / Rm), ab[:, 1] * np.sin(ab[:, 0] / Rm)], 1); ch = Func(fn, 1); _, N = ch(np.array([[.1, .05]])); ch.sign = s if N[0][0] > 0 else -s
        k = 40; u = np.linspace(0, L, k + 1); sv = np.r_[.0290, .036, .049, .062, .070, .079, .088, .098, .108, .120, .131, .1385]; outer = [(np.stack([u, u * 0 + .0290], 1), BUTT), (np.stack([0 * sv + L, sv], 1), BUTT), (np.stack([u[::-1], u * 0 + .1385], 1), BUTT), (np.stack([0 * sv, sv[::-1]], 1), BUTT)]
        holes = [([tuple(p) for p in np.stack([(i + .5) * L / 10 + .0158 * np.sign(np.cos(t)) * np.abs(np.cos(t)) ** .75 * Rm / .108, .1130 + .0062 * np.sin(t)], 1)], edge(gap=0, r=.0016, fold=.0022 if s > 0 else 0, seg=2 if s > 0 else 0)) for i in range(10) for t in [np.arange(12) / 12 * 2 * np.pi]]
        g = MB(); panel(g, ch, outer, holes, us=u[1:-1] if s > 0 else u[2:-1:4], vs=[.036, .049, .062, .070, .079, .088, .098, .1035, .1225, .131] if s > 0 else [.045, .070, .088, .100, .131], cell=.012, mat=mat, clear=.2); m.join(g)
    for i in range(4): a = i * np.pi / 2 + np.pi / 4; lathe(m, [(.0135, .0004), (.0125, .0012), (.0085, .0000)], 14, wm((0, .049 * np.cos(a), .049 * np.sin(a)), .0405), mat, ang=20)
    a = -1.15; tube(m, [(.036, .140 * np.cos(a), .140 * np.sin(a)), (.050, .137 * np.cos(a), .137 * np.sin(a)), (.068, .134 * np.cos(a), .134 * np.sin(a))], [.0052, .0042, .0034], 8, 'rubber'); return m
def cap60():
    """Small chrome dome over the hub, and a bright ring on the rim."""
    m = MB(); X = wm((0, 0, 0)); lathe(m, [(.0330, .0405), (.0335, .0450), (.0318, .0540), (.0262, .0615), (.0150, .0655), (0, .0665)], 16, X, 'chrome', ang=60); fixout(m, V(1, 0, 0)); g = MB(); lathe(g, [(.1500, .0525), (.1560, .0625), (.1700, .0675), (.1745, .0640)], 28, X, 'chrome', ang=60); fixout(g, V(1, 0, 0)); return m.join(g)
def white():
    """Narrow white band on the outside of the tire."""
    p = [(.1885, .0733), (.1925, .0752), (.2020, .0776), (.2055, .0780)]; m = MB(); lathe(m, [(r, x) for r, x in p], 48, wm((.0019, 0, 0)), 'band_white', ang=60); fixout(m, V(1, 0, 0)); return m
def crossmember():
    """Boxed member under the nose: carries the lower arms, the rack and the front of the rails."""
    m = MB(); box_sweep(m, smooth_path([(-.352, .930, .232), (-.300, .930, .205), (-.18, .930, .182), (.18, .930, .182), (.300, .930, .205), (.352, .930, .232)], n=21), .088, .044, .010, (0, 0, 1))
    for s in (-1, 1):
        for p in (P1, P2): q = p * V(s, 1, 1); sg = 1 if p[1] > .93 else -1; box_sweep(m, [V(q[0] - s * .012, .93 + sg * .030, .197), q + V(-s * .012, -sg * .026, .014)], .050, .030, .005); [rbox(m, q + V(0, k * .0245, .008), (.046, .004, .052), .002, 1, None, BK) for k in (-1, 1)]
        rbox(m, (s * .338, .930, .252), (.070, .110, .010), .003, 1, None, BK); box_sweep(m, [V(s * .190, .90, .186), V(s * .190, .815, .212)], .040, .022, .004)
    return m
def gearbox_mount():
    """Crossmember under the gearbox nose, from rail to rail, with its rubber block."""
    m = MB(); y, z = NOSE[1], NOSE[2] - .046; box_sweep(m, smooth_path([(-.335, y, .180), (-.285, y, .176), (-.16, y, z), (.16, y, z), (.285, y, .176), (.335, y, .180)], n=17), .062, .026, .006); rbox(m, NOSE + V(0, 0, -.018), (.060, .044, .030), .004, 2, None, 'rubber'); rbox(m, NOSE + V(0, 0, -.002), (.074, .050, .004), .001, 1, None, BK); [rbox(m, (s * .318, y, .194), (.052, .070, .006), .002, 1, None, BK) for s in (-1, 1)]; return m
def exhaust():
    """name -> (patches, place); then tip, its direction, clamp seats"""
    o = {}; seats = {}; r = .0170; X = 'exhaust_steel'; m = MB(); f = SIL + V(0, .150, 0); P = smooth_path([EXH, EXH + V(0, .002, -.060), EXH + V(.004, .020, -.130), V(.158, -1.120, .216), V(.225, -1.050, .200), V(.300, -1.016, .218), V(f[0] - .004, -1.028, .245), f + V(0, .028, 0), f + V(0, .006, 0)], n=46); tube(m, P, r, 14, X, caps=False); flange2(m, xf(EXH - V(0, 0, .009)), r - .0005); solid(m, [(r, -.016), (r + .003, -.016), (r + .003, .014), (r, .014)], 18, xf(P[-3], (0, 1, 0)), X); o['part_exhaust_front'] = (m, EXH)
    m = silencer(SIL, .300, .060, .056); lathe(m, [(r + .0008, -.020), (r + .0008, .026), (r - .0008, .026)], 16, xf(f, (0, 1, 0)), X); b = SIL - V(0, .150, 0); lathe(m, [(r + .0008, -.018), (r + .0008, .026)], 16, xf(b, (0, -1, 0)), X); seats['exhaust_mid_1'] = clamp(m, f + V(0, .020, 0), V(0, 1, 0), r + .0028)
    for y in (-1.150, -1.330): sweep(m, [SIL + V(.0615 * math.cos(a), y - SIL[1], .0575 * math.sin(a)) for a in np.linspace(-.35, math.pi + .35, 15)], [(-.011, -.001), (.011, -.001), (.011, .001), (-.011, .001)], V(0, 1, 0), mat='steel_zinc') if False else tube(m, [SIL + V(-.02, y - SIL[1], .050), SIL + V(-.02, y - SIL[1], .070), SIL + V(-.02, y - SIL[1] - .018, .072)], .004, 6, X); hanger(m, (SIL[0] - .02, y - .012, SIL[2] + .070), (SIL[0] - .02, y - .012, SIL[2] + .094))
    o['part_exhaust_mid'] = (m, SIL); m = MB(); P = smooth_path([b + V(0, -.004, 0), b + V(0, -.040, -.002), b + V(.006, -.085, -.026), b + V(.010, -.130, -.040), b + V(.012, -.170, -.044)], n=20); tube(m, P, r - .0005, 14, X, caps=False); pipe_end(m, P, r - .0005); seats['exhaust_rear_1'] = clamp(m, b + V(0, -.018, 0), V(0, -1, 0), r + .0028); o['part_exhaust_rear'] = (m, b); T, _, _ = frames(P); return o, P[-1], T[-1], seats
TANK = V(.130, .717, .455), (.255, .072, .128)
FILL = V(.604, .690, .690)           # under the flap
def tank():
    c, (hx, hy, hz) = TANK; m = tank_box(c, hx, hy, hz)
    for x in (-.15, .13): sweep(m, smooth_path([c + V(x, hy + .0040, -hz - .004), c + V(x, hy + .0042, 0), c + V(x, hy + .0040, hz * .74), c + V(x, hy - .001, hz * .93), c + V(x, hy - .012, hz + .0022), c + V(x, 0, hz + .0030), c + V(x, -hy + .012, hz + .0022), c + V(x, -hy + .001, hz * .93), c + V(x, -hy - .0040, hz * .70)], n=22), [(-.0011, -.012), (.0011, -.012), (.0011, .012), (-.0011, .012)], V(1, 0, 0), mat='steel_zinc')
    lathe(m, [(.028, -.002), (.028, .005), (.011, .007), (.011, .015), (0, .016)], 18, xf(c + V(-.10, 0, hz)), 'steel_zinc'); rbox(m, c + V(-.10, 0, hz + .013), (.012, .006, .008), .001, 1, None, 'brass')
    P = smooth_path([c + V(hx - .012, 0, hz * .62), c + V(hx + .034, 0, hz * .84), V(.480, .704, .612), V(.548, .694, .665), FILL], n=22); tube(m, P, .0235, 12, 'rubber', caps=False); T, _, _ = frames(P); lathe(m, [(.0245, -.010), (.0265, 0), (.0305, .001), (.0305, .012), (.0280, .016), (0, .017)], 20, xf(P[-1], T[-1]), 'steel_zinc'); return m
def lines():
    """Brake, fuel, clutch, throttle, gear and heater runs through the tunnel and along the floor."""
    m = MB(); z = .236; p = lambda *q: smooth_path([V(*x) for x in q], ds=.070); B, FU, RB = 'brake_line', 'fuel_line', 'rubber'
    tube(m, p((-.150, .652, .560), (-.150, .650, .30), (-.180, .570, .170), (-.200, .30, .158), (-.200, -.45, .158), (-.190, -.62, .230), (-.150, -.735, .300), (-.02, -.760, .312)), .0024, 4, B); tube(m, p((-.158, .652, .560), (-.158, .656, .30), (-.200, .730, .240), (-.300, .770, .235), (-.330, .930, .262), (-.390, .965, .330), (-.420, .960, .345)), .0024, 4, B); tube(m, p((-.142, .652, .560), (-.142, .656, .30), (-.10, .775, .215), (.20, .775, .215), (.320, .860, .235), (.390, .960, .330), (.420, .960, .345)), .0024, 4, B)
    tube(m, p((.02, .640, .350), (.02, .590, .235), (.020, .54, .212), (.020, -.40, .212), (.060, -.52, .230), (.150, -.66, .330), (.150, -.90, .400), (.06, -1.09, .440), (-.130, -1.090, .448)), .0040, 5, FU)
    tube(m, p((-.270, .560, .330), (-.12, .540, .240), (-.030, .48, .220), (-.030, -.38, .220), (.030, -.55, .330), (.075, -.78, .470), E + V(.080, .300, .130)), .0046, 5, RB); tube(m, p((-.205, .560, .330), (-.09, .545, .250), (-.012, .48, .232), (-.012, -.38, .232), (-.09, -.55, .340), (-.135, -.80, .560), (-.155, -1.12, .655), E + V(-.150, -.050, .300)), .0038, 5, RB)
    tube(m, [V(0, .06, .262), V(0, -.40, .262), NOSE + V(0, .060, .090)], .0090, 10, 'steel_bare'); lathe(m, [(.015, 0), (.018, .006), (.018, .030), (.014, .036)], 14, xf(V(0, -.33, .262), (0, -1, 0)), RB)
    for s in (-1, 1):
        for q in ((s * .026, .10, .200),): tube(m, p((s * .018, .02, .270), (s * .030, -.35, .240), (s * .110, -.52, .220), (s * .280, -.68, .240), (s * .430, -.82, .236), (s * .500, -.880, .235)), .0050, 5, RB)
        tube(m, p((s * .02, -.760, .312), (s * .22, -.735, .300), (s * .36, -.665, .276), (s * .44, -.74, .292), (s * .500, -.870, .310)), .0024 if s else 0, 5, B); tube(m, p((s * .420, .960, .345), (s * .455, .968, .330), (s * .488, .950, .300)), .0056, 7, RB)
        tube(m, p((s * .046, .600, .255), (s * .046, .52, .205), (s * .046, -.42, .205), (s * .10, -.54, .250), (s * .19, -.70, .392), (s * .20, -.90, .405), (s * .20, -1.000, .425), (s * .20, -1.004, .500)), .0092, 8, 'exhaust_steel' if False else 'steel_zinc')
    rbox(m, (0, -.760, .312), (.030, .020, .016), .003, 1, None, 'brass'); [rbox(m, (-.200, y, .160), (.030, .012, .012), .003, 1, None, 'plastic_black') for y in (.42, .14, -.14, -.42)]; return m
def engine_brackets():
    """Brackets on the rails that hold the rubber engine mounts."""
    m = MB()
    for s in (-1, 1):
        k = V(s, 1, 1); q = MOUNTS * k; box_sweep(m, [V(s * .322, q[1], .356), V(s * .255, q[1], .322), q + V(s * .020, 0, -.034), q + V(-s * .022, 0, -.034)], .060, .012, .003); rbox(m, q + V(0, 0, -.014), (.052, .050, .028), .006, 2, None, 'rubber'); rbox(m, (s * .306, q[1], .360), (.010, .080, .060), .002, 1, None, BK)
    return m
def build():
    o = dict(tire=to_size(tire()), spare=to_size(tire_spare()), white=to_size(white()), rim=to_size(rim60()), cap=to_size(cap60()), disc=scaled(disc(), .94), hubf=hub_front(), drum=scaled(drum(), .94), shoes=scaled(shoes(), .94), hubr=hub_rear()); cal, M = caliper(); K = np.diag([.94, .94, .94, 1.]); o['cal'] = cal.moved(K), M; o['pads'] = pads(M).moved(K)
    for k in ('disc', 'drum', 'shoes'): o[k] = o[k].moved(xf((FACE_X * .06, 0, 0)))
    o['cal'] = o['cal'][0].moved(xf((FACE_X * .06, 0, 0))); o['pads'] = o['pads'].moved(xf((FACE_X * .06, 0, 0)))
    st, Ms, L_ = strut(*STRUT); o['strut'] = st, Ms, L_; o['spring_f'] = coil(Ms, .0560, .197, L_ - .034, 4.2, .0058, seg=12); o['arm_f'] = arm_front(BJ, P1, P2); o['tie'] = tie_rod(TIE_, V(.352, RACK_[1], RACK_[2])); o['rack'] = rack(RACK_, -.262 / RX).moved(np.diag([RX, 1, 1, 1.])); o['cross'] = crossmember()
    o['arm_r'] = semi_arm(PO, PI, CR, SPR, SHK_LO); o['spring_r'] = coil(xf(SPR), .0480, .004, .168, 4.2, .0062, seg=12); o['shock_r'] = damper(SHK_LO, SHK_HI, top_pin=False); o['half'] = halfshaft(FLANGE, CR + V(-.054, 0, 0)); o['gmount'] = gearbox_mount(); o['rail'] = rail_(RAIL); o['ex'] = exhaust(); o['tank'] = tank(); o['lines'] = lines(); o['ebr'] = engine_brackets(); return o
