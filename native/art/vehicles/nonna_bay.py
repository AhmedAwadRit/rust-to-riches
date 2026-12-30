"""What belongs to the body of the Nonna in its two bays. Tail: radiator on the left ledge with an electric fan, hoses, overflow bottle, regulator, harness. Nose: battery, brake cylinder, fuse box, washer bottle, horn, spare wheel clamp."""
import common_bay as B
from common_bay import tank_bottle, hose, uvfit, Z_
from common_inner import jamb_at, note_uv
from common_wheels import solid
from nonna_chassis import E, WTOP, WLOW, TANK
from nonna_inner import LEDGE, TF, WL, WELL_C, rim, deep, shelf_y
from nonna_numbers import *
from nonna_shape import HOOD, HATCH, hood_outline, hatch_loop
from car import DR
from kit import *
BK = 'steel_black'
RAD, RH, RZ = V(-.352, -1.145), .160, (.440, .704)             # radiator: middle (x, y), half length along the car, bottom and top
FANC = V(RAD[0] + .0195, RAD[1], .562); FK = .70               # fan, and its size against the Pico's
IN_T, IN_B, IN_H, IN_R = V(RAD[0] + .020, -1.072, .683), V(RAD[0] + .020, -1.285, .459), V(RAD[0] + .020, -1.012, .685), V(RAD[0] + .020, -1.020, .459)      # stubs: hot in, cold out, heater feed and return
BAT = V(-.283, .729, .338); BKK = .92                          # battery: middle and underside of the tray, size
MC = V(-.268, .640, .640)                                      # brake master cylinder on the trunk's rear wall
FUSE = V(.020, .6425, .700); WASH = V(.352, .722, .668); OVER = V(.338, -1.012, .665); REG = V(WL - .001, -1.215, .600)
def turn(o, x, y, z): M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = x, y, z, o; return M
def about(M, old, k=1): S = np.diag([k, k, k, 1.]); T = np.eye(4); T[:3, 3] = -A(old, float); return M @ S @ T
FM = about(turn(FANC, (0, 1, 0), (0, 0, 1), (1, 0, 0)) , (0, 0, 0), FK) @ np.linalg.inv(xf(B.FAN, (0, -1, 0), (1, 0, 0)))      # Pico's fan to this one, blowing toward the engine
def radiator():
    m = MB(); x, y = RAD; z0, z1 = RZ; w = .017; za, zb = z0 + .034, z1 - .040; ya, yb = y - RH + .008, y + RH - .008
    for a, b in ((z0, za), (zb, z1)): rbox(m, (x, y, (a + b) / 2), (.044, RH * 2, b - a), .010, 3, None, BK); rbox(m, (x, y, za if a == z0 else zb), (.050, RH * 2 + .004, .005), .0015, 1, None, BK)
    for s in (-1, 1): rbox(m, (x, y + s * (RH - .004), (za + zb) / 2), (.040, .008, zb - za), .002, 1, None, BK)
    for s in (-1, 1): sheet(m, np.array([[[x + s * w * .80, a, b] for b in (za, zb)] for a in (ya, yb)]), V(s, 0, 0), 0, 'rad_core')
    for z in W(za + .006, zb - .006, 23):
        for s in (-1, 1): sheet(m, rows([(x + s * w * .86, ya, z - .0013), (x + s * w * .86, yb, z - .0013)], [(x + s * w * .98, ya, z), (x + s * w * .98, yb, z)], [(x + s * w * .86, ya, z + .0013), (x + s * w * .86, yb, z + .0013)]), V(s, 0, 0), 0, 'alloy_dull', 60)
    for p, r in ((IN_T, .0160), (IN_B, .0180), (IN_H, .0085), (IN_R, .0085)): lathe(m, [(r + .004, -.002), (r + .003, .002), (r, .003), (r, .018), (r + .0012, .021), (r, .024), (r - .002, .024), (r - .0022, .004)], 16, xf(p, (1, 0, 0)), BK)
    c = V(x, -1.022, z1); lathe(m, [(.019, -.002), (.019, .006), (.0225, .007), (.0225, .011), (0, .011)], 20, xf(c), 'brass'); g = MB(); t = np.arange(32) / 32 * 2 * np.pi; k = 1 + .10 * np.maximum(np.cos(2 * t), 0) ** 6; sheet(g, np.stack([np.stack([c[0] + np.cos(t) * r * (k if r > .02 else 1), c[1] + np.sin(t) * r * (k if r > .02 else 1), 0 * t + c[2] + h], 1) for r, h in ((.0235, .010), (.0240, .012), (.0240, .017), (.0225, .019), (.012, .0195), (.010, .0225), (1e-6, .023))]), ('from', c), 0, Z_, 40, cv=True); m.join(g); lathe(m, [(.0032, 0), (.0032, .016), (0, .016)], 8, xf(c + V(0, .018, .003), (0, 1, 0)), 'brass')
    for s in (-1, 1): q = V(x, y + s * (RH + .013), 0); rbox(m, q + V(0, -s * .001, LEDGE + .0055), (.040, .034, .004), .001, 1, None, BK); rbox(m, q + V(0, -s * .013, LEDGE + .030), (.040, .004, .052), .001, 1, None, BK); rbox(m, q + V(0, 0, LEDGE + .0020), (.036, .030, .004), .001, 1, None, 'rubber')
    lathe(m, [(.006, 0), (.006, .010), (.0035, .012), (0, .012)], 8, xf((x + .021, -1.225, z0 + .012), (1, 0, 0)), 'brass'); return m
def hoses():
    o = {}; o['top'] = hose([IN_T + V(.004, 0, 0), IN_T + V(.045, -.002, 0), V(-.235, -1.092, .672), V(-.190, -1.105, .640), WTOP + V(-.022, 0, 0), WTOP + V(.002, 0, 0)], .0185); o['bottom'] = hose([IN_B + V(.004, 0, 0), IN_B + V(.040, -.004, 0), V(-.262, -1.310, .449), V(-.222, -1.342, .412), WLOW + V(-.026, 0, 0), WLOW + V(.002, 0, 0)], .0205)
    a = hose([V(-.20, -1.004, .488), V(-.20, -1.004, .540), V(-.215, -1.002, .640), V(-.262, -1.008, .684), IN_H + V(.035, 0, 0), IN_H + V(.004, 0, 0)], .0112, n=18); b = hose([V(.20, -1.004, .488), V(.20, -1.004, .530), V(.165, -.992, .582), V(.02, -.986, .590), V(-.12, -.986, .575), V(-.225, -1.000, .500), V(-.275, -1.018, .459), IN_R + V(.004, 0, 0)], .0112, n=30); o['heater'] = a.join(b); return o
def overflow():
    c = OVER; m = tank_bottle(c, (.078, .078, .125), .020, (0, 0, .063), 'plastic_milk', 'plastic_black', r=.014); rbox(m, c + V(0, 0, -.022), (.072, .072, .070), .012, 2, None, 'coolant'); y = shelf_y(c[2]); rbox(m, (c[0], y - .0085, c[2] - .005), (.100, .003, .030), .001, 1, None, BK); rbox(m, (c[0], y - .0045, c[2] - .005), (.030, .008, .026), .001, 1, None, BK)
    P = smooth_path([V(RAD[0], -1.022 + .034, RZ[1] + .003), V(RAD[0] + .02, -.990, .725), V(-.27, -.993, .752), V(0, -.993, .760), V(.24, -.993, .756), V(.30, -1.005, .748), c + V(-.012, 0, .078)], ds=.045); tube(m, P, .0034, 6, 'rubber'); return m
def regulator():
    """Voltage regulator on the right wall."""
    m = MB(); M = turn(REG, (0, 1, 0), (0, 0, -1), (-1, 0, 0)); rbox(m, (0, 0, .004), (.092, .070, .004), .001, 1, M, Z_); rbox(m, (0, -.004, .022), (.074, .054, .034), .004, 2, M, BK); [lathe(m, [(.0035, 0), (.0035, .007), (0, .007)], 8, M @ xf((x, .024, .012), (0, 1, 0)), 'brass') for x in (-.024, -.008, .008, .024)]; [hexhead(m, M @ xf((x, -.018, .006)), .008, .004, Z_, False) for x in (-.041, .041)]; return m
def harness():
    """Tail: up the right wall, along it to both lamps, one arm to the engine. Nose: from the fuse box to the lamps and through the bulkhead."""
    m, f = MB(), MB(); T = 'tape_black'; P = lambda *p: smooth_path([V(*q) for q in p], ds=.034); x = WL - .009
    tube(m, P((.300, -.960, .405), (.360, -.975, .455), (x, -.990, .540), (x, -1.020, .690), (x, -1.09, .722), (x, -1.20, .712), (x, -1.29, .690), (x + .002, -1.360, .640), (x + .004, -1.400, .600)), .0080, 8, T); y = shelf_y(.80) - .009
    tube(m, P((x, -1.045, .712), (x - .010, -1.012, .775), (.330, y, .806), (.10, y, .812), (-.15, y, .812), (-.340, y, .806), (-x, -1.020, .775), (-x, -1.10, .745), (-x, -1.25, .726), (-x, -1.33, .690), (-x - .002, -1.392, .620)), .0062, 7, T)
    tube(m, P((x, -1.130, .720), (x - .020, -1.135, .700), (.330, -1.150, .660), (.285, -1.155, .640)), .0055, 7, T); rbox(m, (.274, -1.157, .6345), (.030, .022, .018), .003, 1, turn((0, 0, 0), (1, 0, 0), (0, 1, 0), (0, 0, 1)), 'plastic_black')
    tube(m, P((x, -1.17, .716), (x - .008, -1.195, .690), (x - .012, -1.205, .628)), .0045, 6, T)
    for q, w in (((x + .004, -1.24, .702), (.018, .014, .026)), ((x + .004, -1.005, .610), (.018, .026, .014)), ((-x - .004, -1.17, .736), (.016, .014, .022)), ((0, y + .004, .812), (.014, .018, .022)), ((-.24, y + .004, .810), (.014, .018, .022)), ((.24, y + .004, .810), (.014, .018, .022))): rbox(m, q, w, .003, 1, None, 'plastic_black')
    sweep(m, P((.392, -1.31, LEDGE + .003), (.330, -1.300, LEDGE + .012), (.262, -1.270, .420), (.215, -1.240, .345)), [(-.007, -.0011), (.007, -.0011), (.007, .0011), (-.007, .0011)], V(0, 1, 0), mat='copper'); w = .650
    tube(f, P((.115, w, .735), (.170, w, .770), (.300, w + .004, .772), (.368, .690, .762), (.388, .80, .748), (.384, .95, .728), (.356, 1.10, .698), (.318, 1.26, .664), (.300, 1.335, .640)), .0066, 7, T); tube(f, P((-.075, w, .725), (-.130, w, .765), (-.300, w + .004, .772), (-.368, .690, .762), (-.388, .80, .748), (-.384, .95, .728), (-.356, 1.10, .698), (-.318, 1.26, .664), (-.300, 1.335, .640)), .0066, 7, T); tube(f, P((-.03, w, .655), (-.035, w, .600), (-.060, w - .004, .560), (-.060, w - .030, .545)), .0072, 7, T); lathe(f, [(.016, 0), (.016, .003), (.010, .006), (.008, .006)], 14, xf((-.060, .641, .550), (0, 1, 0)), 'rubber')
    for s in (-1, 1): [rbox(f, q, (.014, .020, .020), .003, 1, None, 'plastic_black') for q in ((s * .386, .86, .741), (s * .372, 1.03, .713), (s * .336, 1.19, .681))]
    return m, f
def nose():
    o = {}; b, t, cl, leads, ends, c0, c1 = B.battery(); M = about(turn(BAT + V(0, 0, .004), (1, 0, 0), (0, 1, 0), (0, 0, 1)), (.343, .906, .612), BKK); o['bat'] = b.moved(M); o['clamp'] = cl.moved(M); o['leads'] = {k: q.moved(M) for k, q in leads.items()}; o['ends'] = {k: app(M, [p])[0] for k, p in ends.items()}; o['rods'] = [app(M, [p])[0] for p in (c0, c1)]
    t = MB(); rbox(t, BAT, (.206, .176, .004), .001, 1, None, BK); [rbox(t, BAT + V(*d), w, .001, 1, None, BK) for d, w in (((0, .087, .009), (.206, .003, .022)), ((-.1015, 0, .009), (.003, .176, .022)), ((.1015, 0, .009), (.003, .176, .022)))]; [rbox(t, (BAT[0], BAT[1] + y, (BAT[2] + TF) / 2), (.180, .026, BAT[2] - TF), .002, 1, None, BK) for y in (-.05, .05)]; o['tray'] = t
    m = MB(); X = turn(MC, (1, 0, 0), (0, 0, -1), (0, 1, 0)); plate(m, rpoly([(-.044, -.012, .010), (0, -.032, .02), (.044, -.012, .010), (.044, .012, .010), (0, .032, .02), (-.044, .012, .010)], .1), .006, (), X, .001, 'cast_iron'); lathe(m, [(.024, .005), (.0225, .012), (.0225, .050), (.0205, .054), (.0205, .108), (.016, .114), (.010, .118), (0, .118)], 20, X, 'cast_iron')
    for y in (.030, .082): lathe(m, [(.0095, 0), (.0095, .012)], 10, xf(MC + V(0, y, .018)), 'cast_iron'); p = MC + V(.019, y, -.004); lathe(m, [(.006, 0), (.006, .008), (.0035, .009)], 8, xf(p, (1, 0, 0)), 'brass')
    for k, (y, x) in enumerate(((.030, -.150), (.082, -.142), (.082, -.158))): p = MC + V(.026, y, -.004); tube(m, smooth_path([p, p + V(.022, 0, -.002), V(x - .012, .690 - .01 * k, .616 - .012 * k), V(x, .654, .590), V(x, .652, .556)], n=14), .0024, 6, 'brake_line')
    o['cyl'] = m; r = tank_bottle(MC + V(0, .056, .054), (.050, .086, .044), .018, (0, 0, .021), 'plastic_milk', 'cap_yellow', r=.011); rbox(r, MC + V(0, .056, .047), (.045, .081, .026), .009, 2, None, 'brake_fluid'); o['res'] = r
    o['fuse_M'] = Q = turn(FUSE, (0, 0, 1), (1, 0, 0), (0, 1, 0)); o['fuse'] = B.fusebox().moved(about(Q, (-.605, .905, .741)))
    w = tank_bottle(WASH, (.056, .104, .128), .017, (0, .020, .064), 'plastic_milk', 'cap_blue', r=.014); rbox(w, WASH + V(0, 0, -.018), (.051, .099, .082), .012, 2, None, 'washer_fluid'); lathe(w, [(.010, 0), (.011, .004), (.011, .030), (.008, .033), (0, .033)], 12, xf(WASH + V(-.030, -.02, -.040), (-1, 0, 0)), 'plastic_black'); tube(w, smooth_path([WASH + V(-.050, -.02, -.028), WASH + V(-.050, -.034, .02), WASH + V(-.052, -.058, .090), WASH + V(-.06, -.064, .110)], n=10), .0028, 6, 'rubber'); rbox(w, (.390, WASH[1], WASH[2] + .02), (.018, .080, .020), .002, 1, None, BK); o['wash'] = w
    h = V(.210, 1.342, .276); K = about(turn(h, (1, 0, 0), (0, 0, 1), (0, -1, 0)), (0, 0, 0), .82) @ np.linalg.inv(xf((.300, 1.690, .435), (0, 1, 0))); o['horn'] = B.horn().moved(K), h
    c = V(*WELL_C, 0); m = MB(); z = .3985; lathe(m, [(.046, z), (.050, z + .002), (.050, z + .005), (.030, z + .009), (.0085, z + .009)], 24, xf(c), BK, ang=30); lathe(m, [(.0105, z + .009), (.0105, z + .022), (.0070, z + .023), (.0070, z + .012)], 14, xf(c), Z_)
    for s in (-1, 1): rbox(m, c + V(s * .019, 0, z + .020), (.022, .005, .018), .002, 2, None, Z_)
    o['wing'] = m; return o
def stays():
    """Both stays lie in the gutter beside their lid."""
    a, b, c = MB(), MB(), MB(); o = deep; g = lambda ch, q, i, h: rim(ch, q, (1, 0), i, h)[:3, 3]; y = W(.830, 1.250, 14); x = np.array([-.4245 + max(0, t - .95) * .20 + max(0, t - 1.1) * .22 for t in y]); P = np.array([g(HOOD, (u, v), .012, .0305) for u, v in zip(x, y)]); tube(a, np.vstack([P[0] + V(.004, -.012, .001), P]), .0030, 7, Z_); rbox(a, P[-1], (.018, .022, .012), .003, 1, None, 'plastic_black'); rbox(c, P[2] + V(.002, 0, -.001), (.016, .014, .010), .003, 1, None, 'plastic_black')
    t = W(.50, .88, 16); q = [(-(LID_X - max(0, v - .60) * .055 - max(0, v - .80) * .060), v) for v in t]; Q = np.array([g(HATCH, u, .012, .0305) for u in q]); tube(b, np.vstack([Q, Q[-1] + V(.010, .004, .001)]), .0030, 7, Z_); rbox(b, Q[0], (.020, .014, .020), .003, 1, None, 'plastic_black'); rbox(c, Q[-3], (.014, .016, .012), .003, 1, None, 'plastic_black'); return a, P[-1], b, Q[0], c
def stickers():
    m = MB(); M = xf((.285, .6415, .728), (0, 1, 0), (-1, 0, 0)); plate(m, rpoly([(-.055, -.014, .002), (.055, -.014, .002), (.055, .014, .002), (-.055, .014, .002)], .2), .0005, (), M, .0001, 'label_vin', False); uvfit(m, .11, .028)
    J = jamb_at(DR.y(-.60), DR.z(.735), .0435); J = np.diag([-1, 1, 1, 1.]) @ J; J = xf(J[:3, 3], J[:3, 2], (1, 0, 0)); q = MB(); plate(q, rpoly([(-.0125, -.022, .002), (.0125, -.022, .002), (.0125, .022, .002), (-.0125, .022, .002)], .2), .0003, (), J, .0001, 'label_notes', False)
    for k in q.p: k['UV'] = np.stack([k['UV'][..., 1], -k['UV'][..., 0]], -1)
    note_uv(q, .044, .025, 1); m.join(q); return m
W = np.linspace
def build(): o = nose(); o['rad'] = radiator(); f, bl = B.fan(); o['fan'], o['blades'] = f.moved(FM), bl.moved(FM); o['hoses'] = hoses(); o['over'] = overflow(); o['reg'] = regulator(); o['loom'], o['loom_f'] = harness(); o['stays'] = stays(); o['stick'] = stickers(); return o
