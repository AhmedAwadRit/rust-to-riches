"""Chassis of a car with the engine lengthwise in front and rear-wheel drive. Everything in here is placed in the car's own coordinates, from the numbers file.

LAYOUT = 'rwd'      in the numbers file selects it
RWD = dict(rear='arms' | 'axle',      trailing arms with the differential bolted to the body, or a live axle on links with a Panhard rod
           brake='drum' | 'disc',     at the rear
           engine=(x, y, z),          place of mount_engine; without it the engine stands just ahead of the bulkhead
           kind='i4',                 which engine, see ENGINES: 'i4', 'v8', 'i6'
           cross=y)                   where the front crossmember stands; without it just behind the axle
Front: struts, lower arms, rack ahead of the axle, anti-roll bar ahead of the rack. Exhaust on the left, tank behind the axle on the right."""
import sys
from common_fwd import *
from common_bay import hose, RX0, RX1, RY, RZ0, RZ1
from fit import TUN
OPT = getattr(own('numbers'), 'RWD', {}); REAR = OPT.get('rear', 'arms'); BRAKE_R = OPT.get('brake', 'drum'); f_ = V(-1, 1, 1); B_ = 'steel_black'
# Outside points of the engines, from mount_engine, in the car: x right, y forward, z up. front, back: pulley and end of the gearbox; tail: where the propeller shaft starts
ENGINES = {'i4': dict(front=.258, back=-.512, tail=(.026, -.023), sump=-.140, pan=.207, exhaust=[(-.118, 0, .091)], top=((-.1056, -.206, .2508), (-.97, 0, .24)), low=((-.176, .200, .117), (-.99, 0, .12)),
                      heater=[((.06, -.225, .235), (0, -1, .1)), ((-.02, -.225, .215), (0, -1, .1))], mount=(.187, .135, .06), foot=(.16, -.370, -.146), knee=(.020, -.330, .125)),
           # the eight stands on two feet of the front crossmember and has the back end of its gearbox with it; both banks end in a flange that looks down
           'v8': dict(front=.435, back=-.860, tail=(0, 0), sump=-.205, pan=.258, exhaust=[(-.260, .010, -.010), (.260, -.010, -.010)], top=((0, .290, .340), (0, 1, 0)), low=((-.110, .330, .070), (-1, 0, 0)), necks=(.0222, .0242),
                      heater=[((.100, .178, .330), (0, -1, 0)), ((.142, .308, .140), (1, 0, 0))], mount=(.187, 0, -.056), foot=(0, -.700, -.108), knee=None, up=(-.68, -.55, .48), height=.072,
                      run_top=[(-.205, .420, .372), (-.105, .372, .372), (-.012, .350, .350)], run_low=[(-.285, .430, .045), (-.250, .362, .060), (-.185, .331, .070)]),
           # the six stands on the crossmember like the eight; exhaust on the left, air cleaner on the right in front
           'i6': dict(front=.470, back=-.900, tail=(0, 0), sump=-.210, pan=.298, exhaust=[(-.160, -.100, .030)], top=((.105, .370, .340), (0, 1, 0)), low=((-.120, .350, .050), (-1, 0, 0)), necks=(.0172, .0192),
                      heater=[((.090, -.290, .300), (1, 0, 0)), ((.130, .220, .120), (0, -1, 0))], mount=(.200, .030, -.078), foot=(0, -.740, -.108), knee=None, up=(-.68, -.55, .48), height=.075,
                      run_top=[(-.170, .522, .396), (-.050, .520, .398), (.050, .500, .380), (.100, .455, .348)], run_low=[(-.285, .480, .040), (-.255, .385, .046), (-.195, .351, .050)])}
KIND = OPT.get('kind', 'i4'); E = ENGINES[KIND]; LONG = KIND != 'i4'; FI = own('numbers').FIT
ENG = V(*OPT['engine']) if 'engine' in OPT else V(-E['tail'][0], FI['fire'] - E['back'] + .025, WZ + .062) if KIND == 'i4' else V(0, YF + .128 - .036 - E['pan'], WZ + E['height'])
ENGINE_M = xf(ENG, (0, 0, 1), (0, 1, 0))                                                   # the crank pulley, +x of the engine, points to the front
TIE = V(-.062, .128, .010); RK = V(0, max(ENG[1] + E['pan'] + .036, YF + .128 if LONG else -9), min(WZ - .036, ENG[2] - .100)); PIN = -.250; FEET = (-.165, .215)     # steering arms point forward
UPR = E.get('up', (-.05, -.88, .44)); STEER = V(PIN - .004, RK[1] - .078, RK[2] + .040) if KIND == 'i4' else V(PIN, RK[1] + .004, RK[2] + .005) + unit(V(*UPR)) * .092; LOW = -1                                 # end of the steering shaft; side of the lower radiator outlet
RAIL = FI['rail']; HEEL = FI['heel']; TAILY = FI['tail']
turn_y = lambda m: m.mirrored().moved(np.diag([-1., -1., 1., 1.]))                          # mirrored front to back
def crossmember_front():
    """Under the oil pan. The lower arms and the right engine mount are bolted to it."""
    m = MB(); X = UN.x; y = OPT.get('cross', YF - .090); z0 = min(ENG[2] + E['sump'] - .040, WZ - .10); pr = rpoly([(-.036, -.018, .008), (.036, -.018, .008), (.036, .018, .008), (-.036, .018, .008)], .1, arc=3)
    if LONG: z0 += .012; pr = pr[:, ::-1] * [-1, 1]                                                                # lying flat under the deep oil pan
    sweep(m, smooth_path([(-X(.450), y, WZ + .078), (-X(.436), y, WZ + .004), (-X(.375), y, z0 + .010), (-.16, y, z0), (.16, y, z0), (X(.375), y, z0 + .010), (X(.436), y, WZ + .004), (X(.450), y, WZ + .078)], n=27), pr, V(0, 1, 0), mat=B_)
    for s in (-1, 1): sweep(m, smooth_path([(s * X(.385), min(YF - .225, y - .050), WZ - .062), (s * X(.390), YF - .05, WZ - .066), (s * X(.395), YF + .110, WZ - .062), (s * X(.418), YF + .185, WZ - .010), (s * X(.450), YF + .200, WZ + .078)], n=17), rpoly([(-.022, -.016, .006), (.022, -.016, .006), (.022, .016, .006), (-.022, .016, .006)], .1, arc=2), V(0, 0, 1), mat=B_)
    if LONG: feet(m, y, z0)
    return m
def feet(m, y, z):
    """Two pressed feet on the crossmember, one under each mount of a six or an eight."""
    a = ENG + V(*E['mount'])
    for s in (-1, 1):
        p = a * V(s, 1, 1); sweep(m, smooth_path([(s * .200, y - .004, z + .006), (s * .200, y - .010, z + .060), (p[0], p[1] + .022, p[2] - .055), (p[0], p[1], p[2] - .004)], n=9), rpoly([(-.019, -.032, .006), (.019, -.032, .006), (.019, .032, .006), (-.019, .032, .006)], .1, arc=2), V(1, 0, 0), mat=B_, scale=np.linspace(1.15, .85, 9)); rbox(m, p - V(0, 0, .004), (.070, .066, .006), .0025, 1, None, B_); hexhead(m, xf(p - V(0, 0, .0075), (0, 0, -1)), .017, .009, 'steel_zinc')
def antiroll_front():
    m = MB(); y1 = RK[1] + .095; z1 = RK[2] - .016; X = UN.x; H_ = [(X(.500), YF - .012, WZ - .078), (X(.490), YF + .10, WZ - .070), (X(.468), y1 - .060, z1 - .008), (X(.430), y1 - .008, z1), (X(.390), y1, z1), (0, y1, z1)]
    P = np.vstack([A(H_), A(H_)[:-1][::-1] * f_]); tube(m, smooth_path(P, n=61), .0098, 8, B_); x = X(.350)
    for s in (-1, 1): rbox(m, (s * x, y1, z1), (.026, .034, .032), .006, 2, None, 'rubber'); sweep(m, smooth_path([(s * x, y1 + .027, z1 + .021), (s * x, y1 + .024, z1 - .014), (s * x, y1, z1 - .022), (s * x, y1 - .024, z1 - .014), (s * x, y1 - .027, z1 + .021)], n=9), [(-.011, -.001), (.011, -.001), (.011, .001), (-.011, .001)], V(1, 0, 0), mat='steel_zinc'); sweep(m, [(s * x, y1, z1 + .020), (s * X(.392), y1, z1 + .055), (s * RAIL, y1, UN.z(.366))], [(-.034, -.003), (.034, -.003), (.034, .003), (-.034, .003)], V(0, .2, 1), mat=B_); lathe(m, [(.010, -.020), (.013, -.014), (.013, .014), (.010, .020)], 12, xf((s * X(.500), YF - .012, WZ - .078), (.1, 1, 0)), 'rubber')
    return m, V(x, y1, z1)
GBX = V(ENG[0] + E['foot'][0] * .6, ENG[1] + E['foot'][1], ENG[2] + E['foot'][2] - .028)
def crossmember():
    """Carries the back of the gearbox; four bolts into the frame rails."""
    from common_inner import rail_dz
    m = MB(); y, z = GBX[1], GBX[2]; q = A([.66, .73, .795, .85, .895, .97]); zr = float(np.interp(y, UN.y(q), UN.z(A([.170, .172, .212, .285, .365, .410]) + rail_dz(q)))) - .050; zr = float(UN.z(.154 + float(rail_dz(0)))) - .012 if y < UN.y(.66) else zr; P = smooth_path([(-RAIL - .03, y, zr), (-RAIL + .03, y, zr), (-RAIL + .09, y, lerp(z, zr, .4)), (-.20, y, z), (.24, y, z), (RAIL - .09, y, lerp(z, zr, .4)), (RAIL - .03, y, zr), (RAIL + .03, y, zr)] if not LONG else [(x, y, h) for x, h in ((-RAIL - .03, zr), (-RAIL + .06, zr), (-.205, zr), (-.170, lerp(zr, z, .10)), (-.132, lerp(zr, z, .88)), (-.100, z), (0, z), (.100, z), (.132, lerp(zr, z, .88)), (.170, lerp(zr, z, .10)), (.205, zr), (RAIL - .06, zr), (RAIL + .03, zr))], n=29 if not LONG else 49)          # a long engine has its gearbox in the tunnel: only the middle goes up there
    sweep(m, P, rpoly([(-.034, -.012, .005), (-.026, -.012, .003), (-.022, .006, .004), (.022, .006, .004), (.026, -.012, .003), (.034, -.012, .005), (.028, .012, .005), (-.028, .012, .005)], .2, arc=2), V(0, 0, 1), mat=B_, ang=40); x = ENG[0] + E['foot'][0]; KIND == 'i4' and lathe(m, [(0, -.004), (.026, -.004), (.028, .000), (.028, .016), (.022, .022), (0, .022)], 20, xf((x, y, z + .008)), 'rubber'); return m, [(s * RAIL + u * .012, y + u * .021, zr - .012) for s in (-1, 1) for u in (-1, 1)]
def engine_brackets():
    """On the body side: an arm from the right rail to the mount on the block, and one from the bulkhead to the mount on top of the gearbox. Six and eight need neither: here are their cables."""
    if LONG: return (lines_v8 if KIND == 'v8' else lines_i6)()
    m = MB(); a = ENG + V(*E['mount']); zr = UN.z(.418); x1 = RAIL - .028; P = A([(x1, a[1] - .01, zr), (lerp(x1, a[0], .35), a[1] - .006, lerp(zr, a[2], .3)), (a[0] + .012, a[1], a[2])]); sweep(m, smooth_path(P, n=7), rpoly([(-.027, -.020, .005), (.027, -.020, .005), (.027, .020, .005), (-.027, .020, .005)], .1, arc=2), V(0, 0, 1), mat=B_, scale=np.linspace(1.2, .85, 7)); rbox(m, a + V(.006, 0, 0), (.014, .060, .056), .003, 1, None, B_)
    F_ = xf((x1 + .001, a[1] - .01, zr), (-1, 0, 0), (0, 1, 0)); plate(m, rpoly([(-.048, -.040, .01), (.048, -.040, .01), (.048, .040, .01), (-.048, .040, .01)], .1), .004, (), F_, .001, B_); [hexhead(m, F_ @ xf((u, v, .004)), .013, .007, 'steel_zinc', False) for u in (-.037, .037) for v in (-.028, .028)]
    k = ENG + V(*E['knee']); y0 = FI['fire'] - .002; sweep(m, smooth_path([(k[0], y0, k[2] + .035), (k[0], lerp(y0, k[1], .5), k[2] + .028), (k[0], k[1] - .012, k[2] + .006)], n=7), rpoly([(-.030, -.004, .003), (.030, -.004, .003), (.030, .004, .003), (-.030, .004, .003)], .1, arc=2), V(0, 0, 1), mat=B_); rbox(m, (k[0], y0 + .004, k[2] + .030), (.090, .006, .080), .003, 1, None, B_); lathe(m, [(0, -.004), (.020, -.004), (.021, .010), (0, .010)], 16, xf((k[0], k[1] - .014, k[2] - .006)), 'rubber'); return m
# ---- driveline
T0 = ENG + V(E['tail'][0], E['back'], E['tail'][1])                                         # end of the gearbox
DIFF = V(0, YR + .004, WZ + .004); NOSE = .190                                              # middle of the differential, length to its front flange
COUP = T0 - (V(0, .175, .006) if not LONG else V(0, .0155, 0))                                                                # rubber coupling
def tail_housing():
    """The back end of the gearbox, in the tunnel."""
    m = MB(); M = xf(T0 + V(0, .012, 0), (0, -1, 0), (1, 0, 0)); lathe(m, [(.070, 0), (.071, .008), (.058, .014), (.050, .040), (.041, .100), (.041, .128), (.036, .134), (.030, .138), (.024, .160), (0, .160)], 26, M, 'alloy_cast')
    for a in np.arange(5) * 2 * np.pi / 5 + .3: hexhead(m, M @ xf((.062 * np.cos(a), .062 * np.sin(a), .010)), .013, .007, 'steel_zinc', False); sweep(m, app(M, [(.056 * np.cos(a + .6), .056 * np.sin(a + .6), .014), (.047 * np.cos(a + .6), .047 * np.sin(a + .6), .100)]), [(-.0025, -.005), (.0025, -.005), (.0025, .005), (-.0025, .005)], None, mat='alloy_cast')
    return m
def joint(m, p, d, r=.030):
    """Universal joint: two forks and a cross."""
    M = xf(p, d, (1, 0, 0))
    for q, s in ((M, 1), (M @ xf((0, 0, 0), (0, 0, -1), (0, 1, 0)), -1)):
        lathe(m, [(r * .75, .030), (r, .034), (r, .046), (0, .046)], 18, q, 'steel_bare')
        for u in (-1, 1): sweep(m, app(q, [(u * r * .80, 0, .036), (u * r * .86, 0, .010), (u * r * .80, 0, -.012)]), rpoly([(-.013, -.005, .003), (.013, -.005, .003), (.013, .005, .003), (-.013, .005, .003)], .1, arc=2), q[:3, 0], mat='steel_bare'); lathe(m, [(0, r * .60), (.0095, r * .60), (.0095, r * .99), (.007, r * 1.02), (0, r * 1.02)], 12, q @ xf((0, 0, 0), (u, 0, 0)), 'steel_zinc')
MID = lerp(COUP, DIFF + V(0, NOSE, 0), .50); MID = V(0, MID[1], min(MID[2], RM.z(.197) + .078))        # center bearing, under the tunnel
def propshaft(end):
    """Coupling, front half, center bearing with its bracket, slip joint, joint, rear half, flange. Returns the seats of its bolts too."""
    m = MB(); seats = {}; d1 = unit(MID - COUP); d2 = unit(end - MID); M = xf(COUP, d1, (1, 0, 0))
    lathe(m, [(.018, -.030), (.022, -.030), (.022, -.016), (.040, -.016), (.040, -.012)], 20, M, 'steel_bare'); solid(m, [(.016, -.012), (.050, -.012), (.052, -.008), (.052, .012), (.050, .016), (.016, .016)], 30, M, 'rubber'); lathe(m, [(.040, .016), (.040, .020), (.030, .022), (.030, .034), (.0300, .036)], 20, M, 'steel_bare')
    for i, a in enumerate(np.arange(3) * 2 * np.pi / 3): q = M @ xf((.036 * np.cos(a), .036 * np.sin(a), .0205)); seats[f'propshaft_{i+1}'] = (q[:3, 3], q[:3, 2], 13, 8, 40); q = M @ xf((.036 * np.cos(a + np.pi / 3), .036 * np.sin(a + np.pi / 3), -.0165), (0, 0, -1)); hexhead(m, q, .013, .007, 'steel_zinc', False)
    L = np.linalg.norm(MID - COUP); lathe(m, [(.0300, .036), (.0300, L - .085), (.026, L - .075), (.0175, L - .070), (.0175, L + .030)], 20, M, B_); C_ = xf(MID, d1, (1, 0, 0))
    solid(m, [(.019, -.012), (.033, -.012), (.033, .012), (.019, .012)], 20, C_, 'steel_bare'); solid(m, [(.033, -.009), (.040, -.013), (.049, -.013), (.052, -.010), (.052, .010), (.049, .013), (.040, .013), (.033, .009)], 26, C_, 'rubber')
    top = RM.z(.197 + float(TUN(0, RM.one(1, MID[1], True)))) - .006; w = .092; sweep(m, smooth_path([(-w, MID[1], top - .004), (-.066, MID[1], top - .004), (-.056, MID[1], MID[2] + .010), (-.040, MID[1], MID[2] - .040), (0, MID[1], MID[2] - .056), (.040, MID[1], MID[2] - .040), (.056, MID[1], MID[2] + .010), (.066, MID[1], top - .004), (w, MID[1], top - .004)], n=33), [(-.017, -.0015), (.017, -.0015), (.017, .0015), (-.017, .0015)], V(0, 0, 1), mat='steel_zinc')
    for i, s in enumerate((-1, 1)): seats[f'propshaft_{i+4}'] = (V(s * .080, MID[1], top - .0065), V(0, 0, -1), 13, 8, 12)
    J = MID + d2 * .085; lathe(m, [(.022, .014), (.022, .042)], 18, C_, 'steel_bare'); joint(m, J, d2); R = xf(J, d2, (1, 0, 0)); Lr = np.linalg.norm(end - J); lathe(m, [(.030, .046), (.030, Lr - .098), (.0305, Lr - .096), (.0305, Lr - .090)], 20, R, B_); joint(m, end - d2 * .046, d2)
    Q = xf(end, d2, (1, 0, 0)); lathe(m, [(0, -.004), (.034, -.004), (.046, -.001), (.0465, .000), (.0465, .008)], 24, Q, 'steel_bare')
    for i, a in enumerate(np.arange(4) * np.pi / 2 + np.pi / 4): q = Q @ xf((.0385 * np.cos(a), .0385 * np.sin(a), -.0030), (0, 0, -1)); seats[f'propshaft_{i+6}'] = (q[:3, 3], q[:3, 2], 13, 8, 24)
    return m, seats
def diff_body(m, C, mat='cast_iron', cover='alloy_cast', necks=.100):
    """Housing round C with its nose to the front, ribbed cover at the back."""
    M = xf(C, (0, 1, 0), (1, 0, 0)); lathe(m, [(.080, -.050), (.088, -.044), (.090, -.020), (.092, .010), (.086, .045), (.070, .078), (.052, .100), (.044, .125), (.042, .160), (.038, .166), (.030, .168)], 30, M, mat); lathe(m, [(.022, .160), (.022, .176), (.044, .178), (.0455, .180), (.0455, NOSE - .001), (0, NOSE - .001)], 24, M, 'steel_bare')
    for s in (-1, 1): lathe(m, [(.062, .030), (.060, .070), (.052, .084), (.052, necks - .004), (.046, necks)], 24, xf(C, (s, 0, 0)), mat)
    K = xf(C - V(0, .050, 0), (0, -1, 0), (1, 0, 0)); o = circle2((0, 0), .094, 30, .100); plate(m, o, .010, (), K, .002, cover); lathe(m, [(.080, .010), (.076, .024), (.055, .036), (.030, .040), (0, .041)], 28, K, cover)
    for a in np.arange(10) * np.pi / 5 + .3: hexhead(m, K @ xf((.087 * np.cos(a), .092 * np.sin(a), .010)), .013, .006, 'steel_zinc', False)
    for u in np.linspace(-.048, .048, 5): rbox(m, (u, 0, .028), (.004, .110 - abs(u) * .8, .030), .0015, 1, K, cover)
    lathe(m, [(.011, .038), (.011, .046), (.009, .047), (0, .047)], 6, K @ xf((.0, -.030, 0)), 'steel_zinc'); return m
def differential():
    """Bolted to the rear crossmember in front and to a rubber block under the trunk at the back."""
    m = diff_body(MB(), DIFF); y = DIFF[1] + .092; z = DIFF[2] + .058
    for s in (-1, 1): rbox(m, (s * .066, y, z - .012), (.050, .044, .040), .006, 2, None, 'cast_iron'); lathe(m, [(.036, necks_), (.044, necks_ + .002), (.044, necks_ + .010), (0, necks_ + .010)], 22, xf(DIFF, (s, 0, 0)), 'steel_bare')
    e = V(0, DIFF[1] - .078, DIFF[2] + .072); rbox(m, e, (.060, .040, .034), .006, 2, None, 'cast_iron'); return m, {'differential_1': (V(-.070, y, z + .009), V(0, 0, 1), 17, 10, 40), 'differential_2': (V(.070, y, z + .009), V(0, 0, 1), 17, 10, 40), 'differential_3': (e + V(0, -.0215, .002), V(0, -1, 0), 17, 10, 50)}
necks_ = .100
SUB_Y = YR + .335; SUB_Z = WZ - .010
def subframe_rear():
    """Tube across the car that carries the trailing arms and the nose of the differential."""
    m = MB(); X = RM.x; P = smooth_path([(-X(.470), SUB_Y + .020, RM.z(.338)), (-X(.455), SUB_Y + .016, SUB_Z + .012), (-X(.37), SUB_Y, SUB_Z - .015), (-.20, SUB_Y - .006, SUB_Z - .040), (-.09, SUB_Y - .010, SUB_Z - .064), (.09, SUB_Y - .010, SUB_Z - .064), (.20, SUB_Y - .006, SUB_Z - .040), (X(.37), SUB_Y, SUB_Z - .015), (X(.455), SUB_Y + .016, SUB_Z + .012), (X(.470), SUB_Y + .020, RM.z(.338))], n=45)
    tube(m, P, .027, 14, B_); y = DIFF[1] + .092; z = DIFF[2] + .058
    for s in (-1, 1): lathe(m, [(0, -.004), (.036, -.004), (.038, .002), (.036, .024), (.026, .030), (0, .030)], 22, xf((s * X(.470), SUB_Y + .020, RM.z(.338) - .012)), 'rubber'); sweep(m, smooth_path([(s * .175, SUB_Y - .004, SUB_Z - .030), (s * .145, lerp(SUB_Y, y, .45), SUB_Z + .035), (s * .078, y + .010, z + .0035)], n=9), rpoly([(-.026, -.0045, .003), (.026, -.0045, .003), (.026, .0045, .003), (-.026, .0045, .003)], .1, arc=2), V(0, 0, 1), mat=B_)
    rbox(m, (0, DIFF[1] - .112, RM.z(.392) - .026), (.090, .024, .048), .006, 2, None, 'rubber'); rbox(m, (0, DIFF[1] - .114, RM.z(.392)), (.130, .050, .008), .003, 1, None, B_); return m
ARM_P = V(.190, SUB_Y - .045, SUB_Z - .038), V(RM.x(.465), SUB_Y - .050, SUB_Z - .012)      # inner and outer pivot of the right trailing arm
SPRING_R = V(CR[0] - .270, YR + .098, WZ - .072)
def arm_rear():
    """Right trailing arm: pressed steel from two pivots to the bearing housing, with the seat of the spring."""
    p, q = ARM_P; c = CR; z = lambda ab: lerp(p[2], q[2], np.clip((ab[:, 0] - p[0]) / (q[0] - p[0]), 0, 1)) * np.clip((ab[:, 1] - YR) / (p[1] - YR), 0, 1) + (WZ - .068) * (1 - np.clip((ab[:, 1] - YR) / (p[1] - YR), 0, 1)) + .016; s = SPRING_R
    o = [(p[0] - .020, p[1] + .004, .010), (p[0] + .026, p[1] + .006, .010), (lerp(p[0], q[0], .56), YR + .190, .050), (q[0] - .028, q[1] + .004, .010), (q[0] + .020, q[1] + .004, .010), (c[0] - .085, YR + .10, .040), (c[0] - .076, YR - .052, .014), (c[0] - .160, YR - .058, .025), (s[0] - .060, YR + .010, .040), (s[0] - .076, YR + .100, .04)]
    m = pressed(rpoly(o, .03), z, [((s[0], s[1]), .020), ((c[0] - .135, YR + .02), .016)], .030)
    for k in (p, q): bush(m, xf(k, unit(q - p)), .0190, .050)
    lathe(m, [(.046, -.112), (.050, -.108), (.050, -.052), (.046, -.046), (.030, -.046)], 26, wm(c), 'cast_iron'); lathe(m, [(0, -.116), (.034, -.116), (.036, -.112), (.046, -.112)], 26, wm(c), 'cast_iron'); rbox(m, (c[0] - .082, YR, WZ - .052), (.058, .096, .034), .008, 2, None, B_)
    lathe(m, [(.018, -.001), (.060, -.001), (.064, .004), (.0645, .012), (.0625, .012), (.058, .002), (.018, .002)], 26, xf((s[0], s[1], s[2] + .012)), B_); lo = shock_ends()[1]; rbox(m, (lo[0] - .012, lo[1] + .010, lo[2] + .020), (.010, .044, .070), .004, 1, None, B_); lathe(m, [(.009, 0), (.009, .026)], 10, xf(lo - V(.012, 0, 0), (1, 0, 0)), 'steel_bare'); return m
# ---- live axle
LINK = V(CR[0] - .175, YR + .455, WZ + .010)                                               # front end of the right link
def axle_rear():
    """Live axle: two tubes with the differential between them, seats for links, springs, dampers and the Panhard rod."""
    m = MB(); C = V(0, YR, WZ); diff_body(m, C, necks=.090)
    for s in (-1, 1):
        lathe(m, [(.046, .088), (.036, .100), (.034, .110), (.034, CR[0] - .085), (.046, CR[0] - .080), (.046, CR[0] - .062), (.030, CR[0] - .060)], 22, xf(C, (s, 0, 0)), B_); x = s * LINK[0]
        for z in (-1, 1): plate(m, rpoly([(-.042, -.062, .014), (.042, -.062, .014), (.042, .060, .014), (-.042, .060, .014)], .1), .005, [circle2((0, -.044), .007, 10)], xf((x + z * .022, YR, WZ), (1, 0, 0), (0, 1, 0)), .001, B_)
        sx = s * SPRING_R[0]; lathe(m, [(.012, -.002), (.060, -.002), (.064, .003), (.0645, .012), (.0625, .012), (.058, .001), (.012, .001)], 26, xf((sx, *SPRING_R[1:])), B_); sweep(m, smooth_path([(sx, YR + .010, WZ - .030), (sx, YR + .040, WZ - .060), (sx, YR + .070, SPRING_R[2] - .006), (sx, YR + .130, SPRING_R[2] - .006)], n=9), rpoly([(-.030, -.004, .003), (.030, -.004, .003), (.030, .004, .003), (-.030, .004, .003)], .1, arc=2), V(0, 0, 1), mat=B_)
        lo = SHOCK_AX[1] * V(s, 1, 1); rbox(m, (lo[0] - s * .020, (lo[1] + YR) / 2 - .012, lo[2] + .012), (.008, abs(lo[1] - YR) + .030, .044), .003, 1, None, B_); lathe(m, [(.008, 0), (.008, .034)], 10, xf(lo - V(s * .020, 0, 0), (s, 0, 0)), 'steel_bare')
    e = PAN[0]; rbox(m, (e[0] - .010, lerp(YR, e[1], .5), e[2]), (.010, abs(e[1] - YR) + .024, .050), .003, 1, None, B_); tube(m, smooth_path([(-CR[0] + .10, YR - .036, WZ + .020), (-.12, YR - .040, WZ + .032), (0, YR - .02, WZ + .096), (.12, YR - .040, WZ + .032), (CR[0] - .10, YR - .036, WZ + .020)], n=24), .0024, 5, 'brake_line'); return m
def axle_mounts():
    """On the body: the boxes the front ends of the links are bolted into, and the bracket of the Panhard rod."""
    m = MB(); zt = RM.z(.352)
    for s in (-1, 1):
        p = LINK * V(s, 1, 1)
        for z in (-1, 1): plate(m, rpoly([(-.034, -.026, .010), (.034, -.026, .010), (.052, zt - p[2], .004), (-.052, zt - p[2], .004)], .1), .004, [circle2((0, 0), .0065, 10)], xf(p + V(z * .0225 - .002, 0, 0), (1, 0, 0), (0, 1, 0)), .001, B_)
        rbox(m, (p[0], p[1], zt), (.062, .120, .006), .002, 1, None, B_)
    q = PAN[1]; zf = RM.z(.394)
    for u in (-1, 1): plate(m, rpoly([(-.026, -.026, .010), (.026, -.026, .010), (.040, zf - q[2], .004), (-.040, zf - q[2], .004)], .1), .004, [circle2((0, 0), .0065, 10)], xf(q + V(0, u * .0195 - .002, 0), (0, 1, 0), (1, 0, 0)), .001, B_)
    rbox(m, (q[0], q[1], zf), (.090, .056, .006), .002, 1, None, B_); return m
SHOCK_AX = UN.v(.520, -1.205, .598), V(UN.x(.520), YR - .085, WZ - .050)                    # top and bottom of the right damper
PAN = V(CR[0] - .200, YR - .110, WZ - .010), V(-RM.x(.470), YR - .110, WZ + .030)           # Panhard rod: at the axle, at the body
def rod(a, b, r=.013, eye=.0165, axis=(1, 0, 0), l=.040):
    m = MB(); d = unit(b - a); tube(m, [a + d * eye, b - d * eye], r, 12, B_); [bush(m, xf(p, axis), eye, l) for p in (a, b)]; return m
def damper(hi, lo):
    m = MB(); d = hi - lo; L = np.linalg.norm(d); M = xf(lo, d); bush(m, xf(lo, (1, 0, 0)), .013, .030); b = L * .50; lathe(m, [(0, .014), (.018, .014), (.0205, .018), (.0205, b * .92), (.0245, b * .925), (.0245, L - .055), (.022, L - .050), (.010, L - .049)], 18, M, B_); lathe(m, [(.0055, L - .050), (.0055, L + .030), (0, L + .031)], 8, M, 'chrome'); lathe(m, [(.008, L - .022), (.018, L - .020), (.020, L - .010), (.016, L - .002), (.0, L - .002)], 14, M, 'rubber'); return m
def shock_ends(): return SHOCK_AX if REAR == 'axle' else (UN.v(.548, -1.225, .598), V(UN.x(.560), YR - .088, WZ - .062))
# ---- exhaust, tank, lines
def silencer(m, c, y0, y1, rx, rz, k=.8):
    """Pressed can along y with rolled seams at both ends."""
    t = np.arange(28) / 28 * 2 * np.pi; s = lambda q: (np.sign(np.cos(t)) * np.abs(np.cos(t)) ** k * q * rx, np.sign(np.sin(t)) * np.abs(np.sin(t)) ** k * q * rz); ys = [(0, .15), (.010, .60), (.021, .95), (.029, 1.025), (.035, 1.025), (.041, .975)]; ys = [(y0 - d, q) for d, q in ys] + [(y1 + d, q) for d, q in ys[::-1]]
    G = np.stack([np.stack([c[0] + s(q)[0], 0 * t + y, c[2] + s(q)[1]], 1) for y, q in ys], 1); g = MB(); grid(g, G, cu=True, mat='exhaust_steel', ang=34); f = g.p[0]; x = f['P'][f['F']]; nn = np.cross(x[:, 1] - x[:, 0], x[:, 2] - x[:, 0])
    if (nn * (x.mean(1) - A(c)) * V(1, 0, 1)).sum() < 0: g.flip()
    m.join(g)
EX0 = ENG + V(*E['exhaust'][0]); XP = -.087                                                  # exhaust flange under the manifold; the pipe's x in the tunnel
def front_v8(y1):
    """Both downpipes: the right one crosses under the bell housing and joins the left one, which goes on into the tunnel."""
    ex = 'exhaust_steel'; m = MB(); g = lambda dx, dy, dz: ENG + V(dx, dy, dz); l, r = (ENG + V(*p) for p in E['exhaust']); seats = {}; zc = WZ - .058; b = GBX[2] - .012 - .036; yj = -.560
    pl = smooth_path([l, l - V(0, .002, .030), g(-.254, -.060, -.120), g(-.225, -.170, -.182), g(-.180, -.330, -.197), g(-.125, -.470, -.193), g(-.096, yj, -.186), (XP - .004, GBX[1], b), (XP, GBX[1] - .10, lerp(b, zc, .55)), (XP, y1 + .06, zc), (XP, y1, zc)], n=58)
    pr_ = smooth_path([r, r - V(0, .002, .030), g(.254, -.070, -.120), g(.222, -.180, -.184), g(.140, -.300, -.200), g(.020, -.400, -.200), g(-.060, -.485, -.195), g(-.094, yj + .005, -.187)], n=44)
    k = np.linalg.norm(pl - g(-.096, yj, -.186), axis=1).argmin(); rl = np.where(np.arange(len(pl)) < k, .0190, .0225); tube(m, pl, rl, 14, ex, caps=False); tube(m, pr_, .0190, 14, ex, caps=False)
    for i, e in enumerate((l, r)):
        plate(m, rpoly([(-.012, -.058, .012), (.012, -.058, .012), (.034, 0, .02), (.012, .058, .012), (-.012, .058, .012), (-.034, 0, .02)], .1), .009, [circle2((0, 0), .0180, 16), circle2((0, -.044), .0055, 8), circle2((0, .044), .0055, 8)], xf(e - V(0, 0, .009), (0, 0, 1), (0, 1, 0)), .001, ex)
        for j, u in enumerate((1, -1)): seats[f'exhaust_front_{2 * i + j + 1}'] = (e + V(u * .044, 0, -.0092), V(0, 0, -1), 14, 10, 26)
    solid(m, [(.0190, -.02), (.0225, -.02), (.0225, .028), (.0190, .028)], 18, xf(pl[-1], (0, 1, 0)), ex); return m, seats
def exhaust_rwd():
    o = {}; ex = 'exhaust_steel'; seats = {}; m = MB(); e = EX0; g = lambda dx, dy, dz: ENG + V(dx, dy, dz); y1 = min(FI['fire'] - .39, GBX[1] - .17) if LONG else FI['fire'] - .39
    if KIND == 'i6':
        b = GBX[2] - .012 - .036; zc = WZ - .058; pf = smooth_path([e, e - V(0, .002, .032), g(-.168, -.130, -.095), g(-.182, -.230, -.172), g(-.172, -.360, -.194), g(-.135, -.500, -.192), g(-.100, -.610, -.186), (XP - .004, GBX[1], b), (XP, GBX[1] - .10, lerp(b, zc, .55)), (XP, y1 + .06, zc), (XP, y1, zc)], n=58)
    if KIND == 'v8': m, seats = front_v8(y1); o['part_exhaust_front'] = (m, e); return exhaust_back(o, seats, y1)
    if KIND == 'i4': pf = smooth_path([e, g(-.119, -.005, .015), g(-.128, -.040, -.055), g(-.152, -.13, -.100), g(-.172, -.27, -.124), g(-.172, E['back'] + .08, -.132), (lerp(-.172 + ENG[0], XP, .55), FI['fire'] - .03, WZ - .064), (XP - .012, FI['fire'] - .16, WZ - .058), (XP, FI['fire'] - .27, WZ - .058), (XP, y1, WZ - .058)], n=52)
    tube(m, pf, .0195, 14, ex, caps=False)
    plate(m, rpoly([(-.049, -.012, .012), (0, -.032, .02), (.049, -.012, .012), (.049, .012, .012), (0, .032, .02), (-.049, .012, .012)], .1), .009, [circle2((0, 0), .0185, 16), circle2((-.036, 0), .0045, 8), circle2((.036, 0), .0045, 8)], xf(e - V(0, 0, .009), (0, 0, 1), (0, 1, 0)), .001, ex); solid(m, [(.0190, -.02), (.0225, -.02), (.0225, .028), (.0190, .028)], 18, xf(pf[-1], (0, 1, 0)), ex); o['part_exhaust_front'] = (m, e)
    for i, s in enumerate((-1, 1)): seats[f'exhaust_front_{i+1}'] = (e + V(0, s * .036, -.0092), V(0, 0, -1))
    return exhaust_back(o, seats, y1)
def exhaust_back(o, seats, y1):
    ex = 'exhaust_steel'; m = MB(); z = WZ - .058; yb = y1 - .20; tube(m, resample(A([V(XP, y1 + .025, z), V(XP, yb + .01, z)]), n=6), .0178, 14, ex, caps=False); silencer(m, V(XP - .008, 0, z), yb + .02, yb - .32, .034, .036, 1.); x2 = -.215; zo = WZ + (.066 if REAR == 'axle' else .062)
    mid = smooth_path([V(XP, yb - .30, z), V(XP, HEEL + .16, z), V(XP - .020, HEEL + .02, z + .006), V(-.150, HEEL - .11, z + .038), V(-.200, YR + .33, WZ + .008), V(x2, YR + .20, WZ + .026), V(x2 - .004, YR + .05, zo), V(x2 - .008, YR - .06, zo), V(x2 - .030, YR - .16, WZ + .030), V(x2 - .055, YR - .235, WZ - .002)], n=60); tube(m, mid, .0178, 12, ex, caps=False); o['part_exhaust_mid'] = (m, V(XP, y1, z)); seats['exhaust_mid_1'] = clamp(m, V(XP, y1 + .010, z), V(0, 1, 0), .0225); tube(m, [V(XP - .018, HEEL + .20, z + .008), V(XP - .024, HEEL + .20, z + .040)], .004, 6, ex); hanger(m, (XP - .024, HEEL + .20, z + .034), (XP - .024, HEEL + .20, z + .062))
    m = MB(); ys = YR - .275; ye = max(ys - .42, TAILY + .17); C = V(x2 - .100, 0, WZ - .036); silencer(m, C, ys, ye, .098, .060); j = mid[-1]; tube(m, smooth_path([j + V(.004, .028, .006), j, V(x2 - .072, ys - .012, WZ - .016)], n=7), .0208, 14, ex, caps=False); seats['exhaust_rear_1'] = clamp(m, j + V(.002, .014, .003), unit(mid[-1] - mid[-3]), .0212)
    tp = smooth_path([V(C[0] - .035, ye + .010, C[2] - .012), V(C[0] - .046, ye - .06, C[2] - .020), V(C[0] - .052, min(ye - .10, TAILY + .03), C[2] - .032), V(C[0] - .053, TAILY - .045, C[2] - .038)], n=12); tube(m, tp, .0185, 14, ex, caps=False); q = MB(); tube(q, tp[-4:], .0168, 14, 'soot', caps=False); q.flip(); m.join(q); T, _, _ = frames(tp); G = MB(); lathe(G, [(.0185, 0), (.0168, 0)], 14, xf(tp[-1], T[-1]), ex); m.join(G); t = np.arange(14) / 14 * 2 * np.pi; cap(m, tp[-4] + np.stack([np.cos(t) * .0168, 0 * t, np.sin(t) * .0168], 1), T[-1], 'soot')
    for y in (lerp(ys, ye, .25), lerp(ys, ye, .8)): p = V(C[0] + .02, y, C[2] + .058); tube(m, [p - V(0, 0, .006), p + V(0, 0, .012), p + V(0, -.018, .014)], .004, 6, ex); hanger(m, p + V(0, -.012, .012), p + V(0, -.012, .046))
    o['part_exhaust_rear'] = (m, j); return o, tp[-1], T[-1], seats
TANK = V(.165, YR - (.213 if REAR == 'arms' else .255), WZ - .020)
def tank_rwd():
    P, _ = SIDE(np.array([[UN.y(-1.355) if 'FUEL' not in vars(own('numbers')) else own('numbers').FUEL[0], .745 if 'FUEL' not in vars(own('numbers')) else own('numbers').FUEL[1]]])); e = P[0] - V(.030, 0, .004)
    if e[1] < YR - RA_R - .03: return tank(TANK, .270, .095, [TANK + V(.235, -.120, .020), V(lerp(TANK[0] + .24, .690, .6), e[1] + .055, RM.z(.352) - .040), V(.715, e[1] + .02, RM.z(.352) + .015), V(.735, e[1] + .005, lerp(RM.z(.352), e[2], .6)), e + V(-.018, 0, -.045), e])          # behind the wheel housing, outside the trunk
    return tank(TANK, .270, .095, [TANK + V(.300, -.03, .090), V(lerp(TANK[0] + .30, e[0], .55), lerp(TANK[1], e[1], .5), lerp(TANK[2] + .09, e[2], .55)), e + V(-.055, 0, -.055), e])
def lines_rwd():
    """Brake, fuel and handbrake runs along the left rail, then to the right behind the seat."""
    m = MB(); X = RM.x; z = RM.z(.197) - .010; y0 = FI['fire']; P = lambda *p: smooth_path([V(*q) for q in p], ds=.035); h = HEEL
    for i, (x, r, n) in enumerate(((-.300, .0024, 'brake_line'), (-.291, .0024, 'brake_line'), (-.274, .0040, 'fuel_line'), (-.264, .0032, 'fuel_line'))):
        x = X(x); rear = [(x, h + .08, z), (x, h + .025, z), (x, h - .045, z + .055), (x, h - .10, z + .140), (x + .02, SUB_Y - .05, RM.z(.357) - .012)] + ([(.0 if i == 0 else -.03, SUB_Y - .09, RM.z(.357) - .012)] if i < 2 else [(TANK[0] - .10 + i * .03, YR + .12, RM.z(.40) - .012), (TANK[0] - .06 + i * .03, TANK[1] + .06, TANK[2] + .085)]); tube(m, P((x, y0 + .014, .46), (x, y0 + .012, .34), (x, y0 - .020, .272), (x, y0 - .12, z + .012), (x, y0 - .22, z), *rear), r, 5, n)
    for y in np.linspace(y0 - .28, h + .16, 4): rbox(m, (X(-.282), y, z + .001), (.056, .012, .012), .003, 1, None, 'plastic_black')
    for s in (-1, 1):
        q = V(s * CR[0], YR, WZ); w = [(s * .02, -.30, .285)]; tube(m, P((s * .045, h + .32, RM.z(.197) + float(TUN(0, -.28)) - .012), (s * .058, h + .08, RM.z(.197) + .095), (s * .16, h - .10, RM.z(.340)), (s * (LINK[0] - .10), SUB_Y - .12, RM.z(.340)), (s * (LINK[0] - .02), YR + .12, WZ + .055), (q[0] - s * .085, YR + .070, WZ - .030)), .0052, 7, 'rubber')
        if REAR == 'arms': tube(m, P((0, SUB_Y - .09, RM.z(.357) - .012), (s * .22, SUB_Y - .09, RM.z(.357) - .012), (s * .34, SUB_Y - .10, RM.z(.338)), (s * .40, YR + .13, WZ + .012), (q[0] - s * .085, YR + .030, WZ + .040)), .0024, 5, 'brake_line')
        tube(m, P((s * UN.x(.47), YF - .13, WZ + .146), (s * UN.x(.50), YF - .12, WZ + .126), (s * UN.x(.545), YF - .105, WZ + .096), (s * (CF[0] - .078), YF - .08, WZ + .071), (s * (CF[0] - .046), YF - .065, WZ + .048)), .0056, 7, 'rubber')
    rbox(m, (-.012, SUB_Y - .09, RM.z(.357) - .012), (.040, .020, .016), .003, 1, None, 'brass'); return m
# ---- stages
def chassis(s, opt, bd):
    screw = bd.screw; U = UN; made = dict(tire=lambda: to_size(tire()), spare=lambda: to_size(tire_spare()), rim=lambda: to_size((rim if RIM == 'steel' else rim_cast)()), cap=lambda: to_size((wheelcap if PLAIN_CAP else cap_own)()), disc=disc, cal=caliper, hubf=lambda: turn_y(hub_front()), hubr=hub_rear, drum=drum, shoes=shoes, sub=crossmember_front, arb=antiroll_front, gbx=crossmember, tail=tail_housing, ex=exhaust_rwd, tank=tank_rwd, lines=lines_rwd)
    made.update(dict(diff=differential, subr=subframe_rear, arm=arm_rear, shock=lambda: damper(*shock_ends())) if REAR == 'arms' else dict(axle=axle_rear, shock=lambda: damper(*SHOCK_AX), pan=lambda: rod(*PAN, axis=(0, 1, 0), l=.034)))
    end = DIFF + V(0, NOSE, 0) if REAR == 'arms' else V(0, YR + NOSE, WZ); made['prop'] = lambda: propshaft(end)
    o = bd.cached('chassis', lambda: {k: fn() for k, fn in made.items()}, 'common_wheels', 'common_fwd', 'common_rwd', bd.NAME + '_trim'); s.seats = {}; seats = s.seats
    for key, right, c, K, side, at in bd.wheels(s, o, sys.modules[__name__]):
        k = V(1, 1, 1) if right else f_
        if key[0] == 'f':
            s.add('part_hub_' + key, at(o['hubf']), c, K); s.add('part_disc_' + key, at(o['disc']), c, K); s.add('part_caliper_' + key, at(o['cal'][0]), c, K); s.add('part_pads_' + key, at(pads(o['cal'][1])), c, K); top, bot = U.v(.535, 1.165, .752), U.v(.5745, 1.1745, .345); st, M, L_ = strut(top, bot); s.add('part_strut_' + key, side(st), bot * k, K); s.strut = (M, L_); s.add('part_spring_' + key, side(coil(M, .0590, .197, L_ - .034, 4.6, .0060)), (bot + (top - bot) * .6) * k, K)
            s.add('part_arm_' + key, side(arm_front(CF + V(-.026, 0, -.112), U.v(.398, 1.250, .212), U.v(.398, .990, .212))), U.v(.398, 1.12, .212) * k); a = V(UN.x(.405), *RK[1:]); s.add('part_tie_rod_' + key, side(tie_rod(CF + TIE, a)), a * k)
        else:
            s.add('part_hub_' + key, at(o['hubr']), c, K); hi, lo = shock_ends(); s.add('part_shock_' + key, side(o['shock']), lo * k)
            if BRAKE_R == 'drum': s.add('part_shoes_' + key, at(o['shoes']), c, K); s.add('part_drum_' + key, at(o['drum']), c, K)
            else: s.add('part_disc_' + key, at(o['disc']), c, K); s.add('part_caliper_' + key, at(o['cal'][0]), c, K); s.add('part_pads_' + key, at(pads(o['cal'][1])), c, K)
            if REAR == 'arms': b = SPRING_R + V(0, 0, .016); s.add('part_arm_' + key, side(o['arm']), (ARM_P[0] + ARM_P[1]) / 2 * k); s.add('part_driveshaft_' + key, side(driveshaft(necks_ + .008, CR)), c)
            else: b = SPRING_R + V(0, 0, .004); e = V(LINK[0], YR, WZ - .044); s.add('part_arm_' + key, side(rod(LINK, e)), LINK * k)
            h = RM.z(.400) - b[2]; s.add('part_spring_' + key, side(coil(xf(b), .052, 0, h, max(3.4, h / .036), .0062, r1=.058)), b * k)
    s.add('part_rack', rack(RK, PIN, UPR, FEET), RK); s.add('part_subframe', o['sub'], (0, YF - .09, WZ - .09)); s.add('part_antiroll', o['arb'][0], (0, *o['arb'][1][1:])); s.add('part_crossmember', o['gbx'][0], GBX * V(0, 1, 1)); KIND == 'i4' and s.add('gearbox_tail', o['tail'], T0); s.add('part_propshaft', o['prop'][0], MID); s.add('part_tank', o['tank'], TANK); s.add('body_lines', o['lines'])
    for i, p in enumerate(o['gbx'][1]): seats[f'crossmember_{i+1}'] = (V(*p), V(0, 0, -1), 17, 10, 30)
    ex, tip, td, es = o['ex']; seats.update(es); seats.update(o['prop'][1]); [s.add(k, m, p) for k, (m, p) in ex.items()]
    if REAR == 'arms': s.add('part_differential', o['diff'][0], DIFF); seats.update(o['diff'][1]); s.add('part_subframe_rear', o['subr'], (0, SUB_Y, SUB_Z))
    else: s.add('part_axle_rear', o['axle'], (0, YR, WZ)); s.add('body_axle_mounts', axle_mounts()); s.add('part_panhard', o['pan'], PAN[1])
    s.empty('mount_exhaust_front', EX0); s.empty('mount_engine', None, None, ENGINE_M); s.empty('mount_exhaust_tip', None, None, xf(tip, td))
def bolts(s, screw, un):
    """Fasteners that belong to this chassis. Those of wheels, brakes and struts are in common_finish.py."""
    X, Y, Z = V(1, 0, 0), V(0, 1, 0), V(0, 0, 1); y, z = RK[1:]; a = V(UN.x(.350), RK[1] + .095, RK[2] - .016)
    for i, (j, u) in enumerate(((0, 1), (0, -1), (1, 1), (1, -1))): screw(s, f'rack_{i+1}', 13, 8, 30, V(FEET[j], y - .004 + u * .027, z - .030), -Z); screw(s, f'antiroll_{i+1}', 13, 8, 22, V((-1, 1)[j] * a[0], a[1] + u * .0275, a[2] + .0195), -Z)
    for i in (0, 1): screw(s, f'tank_{i+1}', 13, 8, 28, TANK + V((-.14, .13)[i], .1035, -.058), unit(V(0, .5, -1)))
    for fid, q in s.seats.items(): af, d, L = q[2:] if len(q) > 2 else (13, 8, 26); screw(s, fid, af, d, L, q[0], q[1])
    for k, sx in (('r', 1), ('l', -1)):
        g = V(sx, 1, 1)
        if REAR == 'arms': d = unit(ARM_P[1] - ARM_P[0]); [screw(s, f'arm_r{k}_{i+1}', 19, 12, 62, (p + d * .0262) * g, d * g) for i, p in enumerate(ARM_P)]
        else: [screw(s, f'arm_r{k}_{i+1}', 19, 12, 56, (p + V(.0262 if i == 0 else .0275, 0, 0)) * g, X * g) for i, p in enumerate((LINK, V(LINK[0], YR, WZ - .044)))]
    if REAR == 'axle': screw(s, 'panhard_1', 19, 12, 50, PAN[1] + V(0, -.0185, 0), -Y); screw(s, 'panhard_2', 19, 12, 50, PAN[0] + V(0, -.0185, 0), -Y)
    for h, ends in hose_ends(s).items():
        for i, (p, n, r) in enumerate(ends): M = xf(p, n); screw(s, f'hose_{h}_{i+1}', 0, 5, 10, app(M, [(r + .0045, .0075, 0)])[0], M[:3, 1])
NT, NL = E.get('necks', (.0192, .0180))                                                     # outside of the hoses over the necks of the engine
def hose_ends(s):
    """Both ends of the two radiator hoses: where the clamp sits, which way the hose leaves, radius. First the radiator, then the engine."""
    d = s.un.by.get('radiator', V(0, 0, 0)); t, l = E['top'], E['low']; x = RX0 if LOW < 0 else RX1
    return dict(top=[(V(RX0 + .020, RY - .050, RZ1 - .055) + d, V(0, -1, 0), .0192), (ENG + V(*t[0]) + unit(V(*t[1])) * .014, unit(V(*t[1])), NT)], bottom=[(V(x + LOW * .027, RY, RZ0 + .045) + d, V(LOW, 0, 0), .0180), (ENG + V(*l[0]) + unit(V(*l[1])) * .014, unit(V(*l[1])), NL)])
def cables():
    """Where the cables between body and engine run; the harness in common_bay.py draws them."""
    y0 = FI['fire']; g = lambda *p: ENG + V(*p); u = UN.v; at = lambda x, d, z: V(UN.x(x), y0 + d, UN.z(z))
    if KIND == 'i6': return dict(plug=[at(-.10, .026, .800), at(-.02, .055, .795), g(.060, -.330, .400), g(.140, -.290, .340), g(.150, -.250, .230), g(.136, -.226, .172)], vacuum=[at(-.26, .022, .72), at(-.24, .060, .760), g(-.060, -.330, .430), g(.110, -.300, .415), g(.156, -.262, .388), g(.160, -.232, .380)],
                                speedo=[at(-.12, .004, .60), at(-.13, .040, .57), V(-.158, y0 + .035, ENG[2] + .080), V(-.152, y0 - .02, ENG[2] + .010), g(-.110, -.765, 0), g(-.084, -.790, 0)], strap=[at(.20, .018, .53), at(.215, .060, .50), g(.205, -.34, .062), g(.168, -.314, .062)])
    if KIND == 'v8': return dict(plug=[at(-.10, .026, .800), at(-.02, .060, .790), g(.078, -.24, .385), g(.082, -.145, .330), g(.082, -.129, .306)], vacuum=[at(-.26, .022, .72), at(-.24, .070, .755), g(-.185, -.26, .405), g(-.125, -.170, .350), g(-.075, -.140, .305), g(-.032, -.118, .283), g(-.022, -.094, .280)],
                                speedo=[at(-.12, .004, .60), at(-.13, .040, .57), V(-.158, y0 + .035, ENG[2] + .080), V(-.152, y0 - .02, ENG[2] + .010), g(-.110, -.725, 0), g(-.084, -.750, 0)], strap=[at(.20, .018, .53), at(.215, .060, .50), g(.205, -.30, .062), g(.168, -.274, .062)])
    return dict(plug=[at(-.10, .026, .800), at(-.06, .060, .760), g(.050, -.36, .30), g(.055, -.335, .075)], vacuum=[at(-.26, .022, .72), at(-.16, .055, .745), g(.06, -.33, .37), g(.150, -.215, .300)],
                speedo=[at(-.12, .004, .60), at(-.12, .045, .59), g(-.105, -.42, .12), g(-.062, -.425, -.004)], strap=[at(.20, .018, .53), at(.20, .050, .50), g(.170, -.36, .05), g(.112, -.375, .004)])
def post(m):
    """Block on the inner fender where the thick cable of the starter meets the one of the battery, and the clip of the loom's branch on the other side."""
    w = FI['wall']; y, z = YF + .22, UN.z(.60); rbox(m, (w - .011, y, z + .010), (.022, .044, .060), .003, 1, None, 'plastic_black'); rbox(m, (w - .024, y, z + .022), (.008, .026, .024), .003, 1, None, 'cable_red')
    if KIND == 'v8': rbox(m, (-w + .016, YF + .16, UN.z(.690)), (.034, .018, .022), .003, 1, None, 'plastic_black')
def lines_v8():
    """Cables that end on the eight: throttle, clutch, alternator, starter, backup lamps."""
    m = MB(); y0 = FI['fire']; g = lambda *p: ENG + V(*p); at = lambda x, d, z: V(UN.x(x), y0 + d, UN.z(z)); S_ = lambda P, n: smooth_path(A([tuple(p) for p in P], float), n=n); T = 'tape_black'
    tube(m, S_([at(-.34, .004, .700), at(-.335, .050, .715), g(-.190, -.24, .385), g(-.095, -.080, .352), g(-.081, 0, .334), g(-.080, .030, .332)], 20), .0036, 6, 'rubber')
    tube(m, S_([at(-.30, .004, .520), at(-.300, .070, .520), g(-.300, -.40, .150), g(-.260, -.355, .156), g(-.233, -.348, .156)], 14), .0052, 7, 'rubber')
    x = -FI['wall'] + .030; tube(m, S_([(x, YF + .16, UN.z(.690)), (x + .06, YF + .20, UN.z(.670)), (-.360, g(0, .30, 0)[1], ENG[2] + .275), g(-.240, .262, .250), g(-.200, .252, .250)], 16), .0045, 7, T)
    tube(m, S_([(FI['wall'] - .004, YF + .22, UN.z(.60)), (.420, YF + .16, UN.z(.46)), (.345, g(0, .06, 0)[1], ENG[2] - .015), g(.262, -.075, -.075), g(.205, -.120, -.082), g(.190, -.126, -.080)], 20), .0056, 7, 'cable_red'); post(m)
    tube(m, S_([at(-.08, .012, .600), at(-.095, .040, .560), (-.150, y0 + .045, ENG[2] + .070), (-.146, y0 + .010, ENG[2] - .010), g(-.110, -.588, -.030), g(-.097, -.588, -.030)], 14), .0036, 6, T); return m
def lines_i6():
    """Cables that end on the six: throttle, clutch, starter, backup lamps."""
    m = MB(); y0 = FI['fire']; g = lambda *p: ENG + V(*p); at = lambda x, d, z: V(UN.x(x), y0 + d, UN.z(z)); S_ = lambda P, n: smooth_path(A([tuple(p) for p in P], float), n=n); T = 'tape_black'
    tube(m, S_([at(-.34, .004, .700), at(-.330, .050, .730), g(-.080, -.340, .440), g(.140, -.200, .420), g(.215, .040, .374), g(.220, .170, .362)], 24), .0036, 6, 'rubber')
    tube(m, S_([at(-.30, .004, .520), at(-.300, .070, .520), g(-.300, -.44, .150), g(-.260, -.395, .156), g(-.233, -.388, .156)], 14), .0052, 7, 'rubber')
    tube(m, S_([(FI['wall'] - .004, YF + .22, UN.z(.60)), (.420, YF + .10, UN.z(.46)), (.345, g(0, .02, 0)[1], ENG[2] - .015), g(.262, -.115, -.075), g(.205, -.160, -.082), g(.190, -.166, -.080)], 20), .0056, 7, 'cable_red'); post(m)
    tube(m, S_([at(-.08, .012, .600), at(-.095, .040, .560), (-.150, y0 + .045, ENG[2] + .070), (-.146, y0 + .010, ENG[2] - .010), g(-.110, -.628, -.030), g(-.097, -.628, -.030)], 14), .0036, 6, T); return m
def bay_v8(s):
    """Hoses of the six and the eight."""
    h = hose_ends(s); back = lambda q: (q[0] - q[1] * .014, q[1]); (a, da), (b, db) = map(back, h['top']); (c, dc), (e, de) = map(back, h['bottom']); g = lambda *p: ENG + V(*p); y0 = FI['fire'] + .006
    top = hose([a, a + da * .045, (lerp(a[0], E['run_top'][0][0], .4), lerp(a[1], g(0, E['front'], 0)[1], .55), lerp(a[2], ENG[2] + E['run_top'][0][2], .6)), *(g(*q) for q in E['run_top']), b], np.r_[np.full(17, .0192), np.linspace(.0192, NT, 9), np.full(14, NT)], n=40)
    low = hose([c, c + dc * .040, V(c[0] + LOW * .045, c[1] - .060, lerp(c[2], e[2], .3)), (c[0] - .010, lerp(c[1], g(0, E['front'], 0)[1], .75), lerp(c[2], e[2], .6)), *(g(*q) for q in E['run_low']), e], np.r_[np.full(15, .0180), np.linspace(.0180, NL, 9), np.full(16, NL)], n=40)
    p, r = (ENG + V(*q) for q, _ in E['heater']); z = UN.z(.640); BD = s.un.by.get('battery', V(0, 0, 0)); zb = .612 + BD[2] - .034; yb = .906 + BD[1];          # the return passes under the battery
    w = lambda x, d: (UN.x(x), y0 + d, z); xs = .392
    if KIND == 'i6': sup = hose([w(.12, 0), w(.12, .040), p + V(.075, -.020, .010), p + V(.034, 0, 0), p], .0105, n=18); ret = hose([w(.17, 0), w(.17, .040), (.300, yb - .04, zb), (.350, max(yb + .13, y0 + .16), zb), g(.345, -.100, .210), g(.335, .060, .150), g(.200, .160, .124), r - V(0, .034, 0), r], .0105, n=34)
    else:
        sup = hose([w(.12, 0), w(.12, .040), g(.150, -.300, .300), g(.158, -.120, .352), g(.120, .060, .352), g(.101, .125, .333), p], .0105, n=26)
        ret = hose([w(.17, 0), w(.17, .040), (.300, yb - .03, zb), (xs - .010, yb + .13, zb), (xs, YF - .23, lerp(zb, z, .5)), (xs, YF - .02, z - .020), (.360, YF + .10, ENG[2] + .190), g(.280, .316, .150), g(.200, .309, .141), r], .0105, n=34)
    return dict(hose_top=(top, (a + b) / 2), hose_bottom=(low, (c + e) / 2), hose_heater=(MB().join(sup).join(ret), V(UN.x(.145), y0, z)), mounts=engine_brackets())
def bay_parts(s):
    """What joins engine and body: hoses, heater hoses, brackets. s has the radiator in place already."""
    if LONG: return bay_v8(s)
    h = hose_ends(s); back = lambda q: (q[0] - q[1] * .014, q[1]); (a, da), (b, db) = map(back, h['top']); (c, dc), (e, de) = map(back, h['bottom']); xl = min(b[0] - .085, a[0] + .02)
    top = hose([a, a + da * .045, V(lerp(a[0], xl, .55), lerp(a[1], b[1], .30), a[2] + .012), V(xl + .004, lerp(a[1], b[1], .62), lerp(a[2], b[2], .7) + .012), V(xl + .012, b[1] + .055, b[2] + .014), b + db * .050, b], .0192, n=34)
    low = hose([c, c + dc * .040, V(c[0] + LOW * .050, c[1] - .050, lerp(c[2], e[2], .25)), V(lerp(c[0] + LOW * .04, e[0], .5), lerp(c[1], e[1], .60), lerp(c[2], e[2], .75)), e + de * .055 + V(0, .012, 0), e], .0180, n=28); y0 = FI['fire'] + .006; H = []
    for (p, d), x in zip(E['heater'], (.17, .12)): q = ENG + V(*p); H.append(hose([(UN.x(x), y0, UN.z(.640)), (UN.x(x), y0 + .040, UN.z(.640)), (lerp(UN.x(x), q[0], .5), lerp(y0 + .04, q[1], .5), lerp(UN.z(.640), q[2], .6)), q + unit(V(*d)) * .030, q], .0105, n=16))
    return dict(hose_top=(top, (a + b) / 2), hose_bottom=(low, (c + e) / 2), hose_heater=(MB().join(H[0]).join(H[1]), V(UN.x(.145), y0, UN.z(.64))), mounts=engine_brackets())
