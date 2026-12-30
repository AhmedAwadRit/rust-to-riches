"""What belongs to the body of the Cuneo in its two bays. Nose: radiator lying behind the slot with an electric fan, battery, brake booster, fuse box, washer bottle, spare wheel, horn. Behind the cabin: hoses, coolant tank, ignition box, harness."""
import common_bay as B
from common_bay import tank_bottle, hose, uvfit, Z_
from common_inner import jamb_at, note_uv
from common_wheels import solid, tire_spare, wm, fixout
from cuneo_chassis import E, WTOP, WLOW, PIPE
from cuneo_inner import TF, WL, FIRE, SPARE_Y, rim, fy
from cuneo_numbers import *
from cuneo_shape import HOOD, DECK
from car import DR
from kit import *
BK = 'steel_black'; W = np.linspace
def turn(o, x, y, z): M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = x, y, z, o; return M
def about(M, old, k=1): S = np.diag([k, k, k, 1.]); T = np.eye(4); T[:3, 3] = -A(old, float); return M @ S @ T
RC, UPV, NV = V(0, 1.840, .300), V(0, .6, .8), V(0, .8, -.6)    # radiator: middle, its up, its front (toward the air)
RR = turn(RC, (1, 0, 0), NV, UPV); RW_, RH_ = .300, .112        # half width and half height of the core
FANC = app(RR, [V(-.02, -.0225, 0)])[0]; FK = .66
FM = about(turn(FANC, (1, 0, 0), UPV, -NV), (0, 0, 0), FK) @ np.linalg.inv(xf(B.FAN, (0, -1, 0), (1, 0, 0)))
WALL = .905                                                    # rear wall of the trunk
BOO = V(-.245, WALL, .560); MC = BOO + V(0, .080, 0)            # brake booster on that wall, cylinder in front of it
BAT = V(.288, 1.002, TF + .012); BKK = .92; FUSE = V(.050, WALL + .0025, .590); WASH = V(.352, 1.168, TF + .067); OVER = V(-.310, -1.716, .700); IGN = V(WL - .007, -1.250, .660)
def radiator():
    m = MB(); w = .017
    for s in (-1, 1): rbox(m, (s * (RW_ + .018), 0, 0), (.040, .046, RH_ * 2 + .010), .010, 3, RR, BK); rbox(m, (s * (RW_ - .003), 0, 0), (.005, .052, RH_ * 2 + .014), .0015, 1, RR, BK); rbox(m, (0, 0, s * (RH_ + .003)), (RW_ * 2, .040, .008), .002, 1, RR, BK)
    for s in (-1, 1): sheet(m, app(RR, [(a, s * w * .80, b) for a in (-RW_, RW_) for b in (-RH_, RH_)]).reshape(2, 2, 3), NV * s, 0, 'rad_core')
    for z in W(-RH_ + .008, RH_ - .008, 17):
        for s in (-1, 1): sheet(m, np.stack([app(RR, [(a, s * w * d, z + e) for d, e in ((.86, -.0013), (.98, 0), (.86, .0013))]) for a in (-RW_, RW_)]), NV * s, 0, 'alloy_dull', 60)
    stub = {}
    for k, p, r in (('hot', V(RW_ + .018, -.022, .020), .0170), ('cold', V(-RW_ - .018, -.022, -.072), .0170)): X = RR @ xf(p, (0, -1, 0)); lathe(m, [(r + .004, -.002), (r + .003, .002), (r, .003), (r, .020), (r + .0012, .023), (r, .026), (r - .002, .026), (r - .0022, .004)], 14, X, BK); stub[k] = X[:3, 3]
    h = [stub['hot'] - NV * .004, stub['hot'] - NV * .045, V(.342, 1.712, .340), V(.350, 1.640, .304), V(.350, 1.596, .3005)]; m.join(hose(h, .0200, n=16)); h = [stub['cold'] - NV * .004, stub['cold'] - NV * .040, V(-.342, 1.690, .292), V(-.350, 1.630, .281), V(-.350, 1.596, .280)]; m.join(hose(h, .0200, n=14))
    for s in (-1, 1): rbox(m, (s * .372, 0, -.088), (.060, .036, .004), .001, 1, RR, BK); rbox(m, (s * .340, 0, -.060), (.004, .036, .056), .001, 1, RR, BK); rbox(m, (s * .374, 0, -.083), (.040, .030, .006), .001, 1, RR, 'rubber')
    lathe(m, [(.006, 0), (.006, .010), (.0035, .012), (0, .012)], 8, RR @ xf((-RW_ - .018, 0, -RH_ - .004), (0, 0, -1)), 'brass'); return m
def seats_():
    """On the body: ears that take the radiator."""
    m = MB(); [rbox(m, (s * .386, 0, -.0765), (.034, .034, .005), .001, 1, RR, 'paint_under') for s in (-1, 1)]; return m
def hoses():
    o = {}; d = unit(V(-.75, 0, -.66)); o['top'] = hose([WTOP + V(0, -.002, 0), WTOP + V(0, .024, .002), V(.045, -.562, .688), V(.170, -.556, .698), V(.300, -.556, .662), V(.376, -.560, .575), PIPE[1] + V(0, 0, .024), PIPE[1] - V(0, 0, .002)], .0220, n=26); o['bottom'] = hose([WLOW - d * .002, WLOW + d * .026, V(-.185, -.555, .345), V(-.290, -.520, .338), V(-.366, -.507, .352), PIPE[-1] + V(0, 0, .026), PIPE[-1] - V(0, 0, .002)], .0235, n=22)
    a, b = E + V(.100, .180, .330), E + V(.140, .310, .140); o['heater'] = hose([a + V(0, .002, 0), a + V(0, -.030, .004), V(.150, -.780, .690), V(.225, -.745, .706), V(.262, -.640, .706), V(.262, -.520, .690), V(.262, fy(.68) - .004, .680)], .0112, n=20).join(hose([b - V(.002, 0, 0), b + V(.030, 0, .002), V(.225, -.580, .505), V(.275, -.545, .580), V(.300, -.510, .640), V(.300, fy(.65) - .004, .650)], .0112, n=18))
    for x, z in ((.262, .680), (.300, .650)): lathe(o['heater'], [(.0165, 0), (.0165, .004), (.0125, .008)], 12, xf(V(x, fy(z) - .001, z), (0, -1, 0)), 'rubber')
    return o
def overflow():
    """Coolant tank on the tail wall, with its thin line to the front of the engine."""
    c = OVER; m = tank_bottle(c, (.150, .078, .130), .022, (.035, 0, .066), 'plastic_milk', 'plastic_black', r=.016); rbox(m, c + V(0, 0, -.022), (.142, .071, .074), .013, 2, None, 'coolant'); rbox(m, (c[0], -1.7660, c[2] - .005), (.176, .003, .034), .001, 1, None, BK); [rbox(m, (c[0] + s * .064, -1.7605, c[2] - .005), (.020, .010, .030), .001, 1, None, BK) for s in (-1, 1)]
    tube(m, smooth_path([c + V(-.040, .012, .064), c + V(-.052, .030, .090), V(-.415, -1.600, .790), V(-.430, -1.45, .794), V(-.430, -.700, .794), V(-.400, -.560, .770), V(-.200, -.520, .742), V(-.045, -.565, .712)], ds=.075), .0042, 6, 'rubber'); return m
def ignition():
    """Finned ignition box on the right wall, the coil under it."""
    m = MB(); M = turn(IGN, (0, 1, 0), (0, 0, 1), (1, 0, 0)) @ np.diag([1, 1, -1, 1.]) if False else turn(IGN, (0, -1, 0), (0, 0, 1), (-1, 0, 0)); rbox(m, (0, 0, .012), (.110, .084, .022), .003, 1, M, 'alloy_dull'); [rbox(m, (x, 0, .028), (.0030, .078, .012), .0008, 1, M, 'alloy_dull') for x in W(-.046, .046, 9)]; [hexhead(m, M @ xf((x, y, .003)), .008, .004, Z_, False) for x in (-.062, .062) for y in (0,)]; rbox(m, (0, 0, .0025), (.140, .024, .004), .001, 1, M, 'alloy_dull')
    c = IGN + V(-.030, .010, -.115); C_ = xf(c - V(0, 0, .050)); lathe(m, [(0, 0), (.0235, 0), (.0250, .003), (.0250, .086), (.0270, .088), (.0270, .094), (.0200, .098), (.0120, .104), (.0110, .122), (.0060, .124), (0, .122)], 18, C_, 'plastic_black'); lathe(m, [(.0262, .030), (.0262, .050)], 18, C_, Z_); rbox(m, c + V(.022, 0, -.010), (.016, .030, .020), .001, 1, None, Z_)
    tube(m, smooth_path([c + V(0, 0, .072), c + V(-.012, .010, .090), V(.340, -1.200, .650), V(.250, -1.120, .690), V(.150, -1.060, .700)], n=12), .0040, 6, 'cable_black'); return m
def harness():
    """Behind the cabin: in through the bulkhead, along the right wall to the lamps, over to the left, one arm to the engine. Nose: from the fuse box to both sides and through the wall."""
    m, f = MB(), MB(); T = 'tape_black'; P = lambda *p: smooth_path([V(*q) for q in p], ds=.060); x = WL - .010; t = -1.758
    lathe(m, [(.018, 0), (.018, .004), (.011, .008), (.009, .008)], 14, xf(V(.365, fy(.765) - .001, .765), (0, -1, 0)), 'rubber')
    tube(m, P((.365, fy(.765), .765), (.367, -.500, .775), (.400, -.535, .795), (x, -.60, .802), (x, -1.62, .797), (x - .015, -1.725, .785), (.380, t, .765), (.200, t, .755), (-.180, t, .755), (-.200, t, .753)), .0085, 8, T); tube(m, P((x, -1.18, .800), (x - .030, -1.185, .795), (.360, -1.150, .770), (.300, -1.100, .745)), .0060, 7, T); rbox(m, (.286, -1.090, .7385), (.032, .024, .020), .003, 1, None, 'plastic_black'); tube(m, P((x, -1.225, .799), (x - .010, -1.240, .760), (x - .014, -1.250, .706)), .0045, 6, T)
    tube(m, P((x, -.660, .800), (x - .008, -.690, .74), (x - .004, -.720, .60), (x - .004, -.730, .46), (.395, -.760, .365), (.310, -.830, .330), (.240, -.930, .275)), .0055, 7, T)
    for q, w in (((x + .004, -.80, .804), (.016, .014, .026)), ((x + .004, -1.05, .803), (.016, .014, .026)), ((x + .004, -1.45, .801), (.016, .014, .026)), ((.30, t - .005, .760), (.014, .016, .026)), ((0, t - .005, .755), (.014, .016, .026))): rbox(m, q, w, .003, 1, None, 'plastic_black')
    sweep(m, P((.415, -1.66, .300), (.360, -1.60, .310), (.260, -1.54, .330), (.150, -1.50, .340)), [(-.008, -.0012), (.008, -.0012), (.008, .0012), (-.008, .0012)], V(0, 1, 0), mat='copper'); w = WALL + .010
    for s in (-1, 1): tube(f, P((.050 + s * .095, w, .640), (.050 + s * .150, w, .668), (s * .330, w + .004, .672), (s * .386, w + .040, .664), (s * .390, 1.10, .640), (s * .388, 1.35, .596), (s * .384, 1.58, .545), (s * .382, 1.700, .500), (s * .386, 1.735, .470)), .0066, 7, T); [rbox(f, (s * .391, y, z), (.012, .020, .020), .003, 1, None, 'plastic_black') for y, z in ((1.02, .652), (1.25, .616), (1.48, .570))]
    tube(f, P((.02, w, .545), (.018, w, .500), (.0, w - .004, .455)), .0072, 7, T); lathe(f, [(.016, 0), (.016, .003), (.010, .006), (.008, .006)], 14, xf((0, WALL + .001, .452), (0, 1, 0)), 'rubber'); return m, f
def spare():
    """Narrow spare on a plain steel wheel, lying flat. Axis z, its middle at 0."""
    k = .905; m = tire_spare().moved(np.diag([.72, 1, 1, 1.])); r = MB()
    for q in m.p: P = q['P']; a = np.hypot(P[:, 1], P[:, 2]); s = np.interp(a, [.166, .2505], [.196, WR * k]) / a; q['P'] = np.column_stack([P[:, 0], P[:, 1] * s, P[:, 2] * s]); q['N'] = None
    solid(r, [(.1960, .040), (.2020, .044), (.2060, .043), (.2000, .036), (.1900, .030), (.1880, -.030), (.2000, -.036), (.2060, -.043), (.2020, -.044), (.1940, -.040), (.1840, -.032), (.1840, .012), (.1500, .020), (.1200, .030), (.0900, .032), (.0700, .024), (.0320, .024), (.0320, .021), (.0720, .021), (.0920, .028), (.1200, .026), (.1500, .016), (.1840, .006)], 32, wm((0, 0, 0)), 'steel_wheel', 36)
    for i in range(4): a = i * math.pi / 2 + .785; lathe(r, [(.0085, .0004), (0, .0004)], 8, wm((0, .049 * math.cos(a), .049 * math.sin(a)), .024), 'black_void'); fixout(r, V(1, 0, 0))
    M = turn((0, SPARE_Y, TF + .052), (0, 0, 1), (1, 0, 0), (0, 1, 0)); return m.moved(M), r.moved(M), M
def nose():
    o = {}; b, t, cl, leads, ends, c0, c1 = B.battery(); M = about(turn(BAT + V(0, 0, .004), (1, 0, 0), (0, 1, 0), (0, 0, 1)), (.343, .906, .612), BKK); o['bat'] = b.moved(M); o['clamp'] = cl.moved(M); o['leads'] = {k: q.moved(M) for k, q in leads.items()}; o['ends'] = {k: app(M, [p])[0] for k, p in ends.items()}; o['rods'] = [app(M, [p])[0] for p in (c0, c1)]
    t = MB(); rbox(t, BAT, (.206, .176, .004), .001, 1, None, BK); [rbox(t, BAT + V(*d), w, .001, 1, None, BK) for d, w in (((0, .087, .009), (.206, .003, .022)), ((-.1015, 0, .009), (.003, .176, .022)), ((.1015, 0, .009), (.003, .176, .022)))]; [rbox(t, (BAT[0], BAT[1] + y, (BAT[2] + TF) / 2), (.180, .026, BAT[2] - TF), .002, 1, None, BK) for y in (-.05, .05)]; o['tray'] = t
    m = MB(); X = turn(BOO, (1, 0, 0), (0, 0, -1), (0, 1, 0)); lathe(m, [(.060, .000), (.0900, .006), (.0960, .016), (.0965, .040), (.0990, .042), (.0990, .046), (.0960, .048), (.0900, .062), (.0560, .074), (.0400, .0765), (.0400, .080), (0, .080)], 32, X, BK); X = turn(MC, (1, 0, 0), (0, 0, -1), (0, 1, 0)); plate(m, rpoly([(-.044, -.012, .010), (0, -.030, .02), (.044, -.012, .010), (.044, .012, .010), (0, .030, .02), (-.044, .012, .010)], .1), .006, (), X, .001, 'alloy_dull'); lathe(m, [(.021, .005), (.0200, .012), (.0200, .108), (.016, .114), (.010, .118), (0, .118)], 18, X, 'alloy_dull')
    for y in (.030, .082): lathe(m, [(.0095, 0), (.0095, .012)], 10, xf(MC + V(0, y, .016)), 'alloy_dull')
    for k, (y, x) in enumerate(((.030, -.140), (.082, -.132), (.082, -.148))): p = MC + V(.019, y, -.004); lathe(m, [(.006, 0), (.006, .008), (.0035, .009)], 8, xf(p, (1, 0, 0)), 'brass'); tube(m, smooth_path([p + V(.007, 0, 0), p + V(.028, 0, -.004), V(x, .960 - .008 * k, .500), V(x, .925, .440), V(x, WALL + .008, .400), V(x, WALL + .008, TF + .004)], n=13), .0024, 5, 'brake_line')
    tube(m, smooth_path([BOO + V(.055, .066, .055), BOO + V(.062, .090, .064), BOO + V(.100, .070, .082), BOO + V(.140, .030, .070), BOO + V(.150, .004, .056)], n=10), .0060, 7, 'rubber'); o['cyl'] = m; r = tank_bottle(MC + V(0, .056, .052), (.050, .090, .046), .018, (0, 0, .022), 'plastic_milk', 'cap_yellow', r=.011); rbox(r, MC + V(0, .056, .045), (.045, .085, .027), .009, 2, None, 'brake_fluid'); o['res'] = r
    o['fuse_M'] = Q = turn(FUSE, (0, 0, 1), (1, 0, 0), (0, 1, 0)); o['fuse'] = B.fusebox().moved(about(Q, (-.605, .905, .741)))
    w = tank_bottle(WASH, (.062, .112, .128), .017, (0, .020, .064), 'plastic_milk', 'cap_blue', r=.014); rbox(w, WASH + V(0, 0, -.018), (.057, .107, .082), .012, 2, None, 'washer_fluid'); tube(w, smooth_path([WASH + V(.012, -.030, .062), WASH + V(.018, -.040, .110), WASH + V(.030, -.060, .180), V(.385, 1.04, .640), V(.360, WALL + .020, .672), V(.240, WALL + .006, .680)], n=14), .0028, 6, 'rubber'); rbox(w, (.390, WASH[1], WASH[2] + .02), (.014, .080, .020), .002, 1, None, BK); o['wash'] = w
    h = V(-.240, 1.640, .272); K = about(turn(h, (1, 0, 0), (0, 0, 1), (0, -1, 0)), (0, 0, 0), .82) @ np.linalg.inv(xf((.300, 1.690, .435), (0, 1, 0))); o['horn'] = B.horn().moved(K), h; c = V(0, SPARE_Y, 0); m = MB(); z = TF + .0745; lathe(m, [(.046, z), (.050, z + .002), (.050, z + .005), (.030, z + .009), (.0085, z + .009)], 22, xf(c), BK, ang=30); lathe(m, [(.0105, z + .009), (.0105, z + .022), (.0070, z + .023), (.0070, z + .012)], 12, xf(c), Z_)
    for s in (-1, 1): rbox(m, c + V(s * .019, 0, z + .020), (.022, .005, .018), .002, 2, None, Z_)
    o['wing'] = m; return o
def stays():
    """Both stays lie in the gutter beside their lid."""
    a, b, c = MB(), MB(), MB(); g = lambda ch, q, i, h: rim(ch, q, (1, 0), i, h)[:3, 3]; y = W(1.050, 1.700, 12); P = np.array([g(HOOD, (-float(np.interp(v, [.81, 1.30, 1.88], [.432, .424, .402])), v), .012, .0305) for v in y]); tube(a, np.vstack([P[0] + V(.004, -.012, .001), P]), .0030, 6, Z_); rbox(a, P[-1], (.018, .022, .012), .003, 1, None, 'plastic_black'); rbox(c, P[2] + V(.002, 0, -.001), (.016, .014, .010), .003, 1, None, 'plastic_black')
    Q = np.array([g(DECK, (-LID_X, v), .012, .0305) for v in W(-1.690, -1.000, 12)]); tube(b, np.vstack([Q, Q[-1] + V(.010, .004, .001)]), .0032, 6, Z_); rbox(b, Q[0], (.018, .022, .012), .003, 1, None, 'plastic_black'); rbox(c, Q[-3], (.016, .014, .010), .003, 1, None, 'plastic_black'); return a, P[-1], b, Q[0], c
def stickers():
    m = MB(); M = xf((.255, WALL + .0015, .640), (0, 1, 0), (-1, 0, 0)); plate(m, rpoly([(-.055, -.014, .002), (.055, -.014, .002), (.055, .014, .002), (-.055, .014, .002)], .2), .0005, (), M, .0001, 'label_vin', False); uvfit(m, .11, .028)
    J = jamb_at(DR.y(-.60), DR.z(.735), .0435); J = np.diag([-1, 1, 1, 1.]) @ J; J = xf(J[:3, 3], J[:3, 2], (1, 0, 0)); q = MB(); plate(q, rpoly([(-.0125, -.022, .002), (.0125, -.022, .002), (.0125, .022, .002), (-.0125, .022, .002)], .2), .0003, (), J, .0001, 'label_notes', False)
    for k in q.p: k['UV'] = np.stack([k['UV'][..., 1], -k['UV'][..., 0]], -1)
    note_uv(q, .044, .025, 1); m.join(q); return m
def build(): o = nose(); o['rad'] = radiator(); o['ears'] = seats_(); f, bl = B.fan(); o['fan'], o['blades'] = f.moved(FM), bl.moved(FM); o['hoses'] = hoses(); o['over'] = overflow(); o['ign'] = ignition(); o['loom'], o['loom_f'] = harness(); o['stays'] = stays(); o['stick'] = stickers(); o['spare'] = spare(); return o
