"""The V8 in one table, like layout.py for the four: shafts, bores, every fastener. Holes, bolts and v8.json all read it.

Millimeters. X along the crank (+ is the belt end), +Y the left bank, +Z up, 0 = crank center line, middle of the block.
101 x 86 mm, 90 degrees, one camshaft in the valley. Cylinders 1 to 4 are the left bank, 5 to 8 the right one, 1 and 5 at the belt end.

A bank has a frame of its own: x along the crank from the middle of the bank, v out to the exhaust side, w up the bores.
The right bank is the left one turned half round, so heads, covers, gaskets and manifolds are one mesh each, drawn twice.
The file keeps +X as the belt end, like the four's; the car turns its mount_engine.
"""
import copy
import numpy as np

ID = 'v8'
BORE, STROKE, THROW, ROD, CH = 101.0, 86.0, 43.0, 142.0, 45.0
H = np.sqrt(.5)
OFF = 12.0                                          # the left bank sits this much ahead of the crank pins, the right one behind
PIN = [168.0, 56.0, -56.0, -168.0]
BX = [168.0, 56.0, -56.0, -168.0]                   # bores in the bank's frame
MAIN = [224.0, 112.0, 0.0, -112.0, -224.0]
R_MAIN, R_PIN, R_NOSE = 31.0, 26.5, 17.0
DECK, RAIL, FACE = 230.0, -62.0, 252.0
GAS = 1.2
HB, HT = DECK + GAS, 331.0                          # head bottom and head top, along w
HALF = 236.0                                        # half the length of a head
VIN, VEX = -88.0, 78.0                              # intake face and exhaust face
CAMZ = 122.0
VV = 4.0                                            # the valves stand in one row
VE, VI = [192.0, 32.0, -32.0, -192.0], [144.0, 80.0, -80.0, -144.0]     # exhaust and intake valve of cylinder 1..4, x in the bank
PE, PI = [192.0, 32.0, -32.0, -192.0], [151.0, 73.0, -73.0, -151.0]     # their pushrods
SHAFT = (-36.0, 378.0)                              # rocker shaft (v, w)
PUSH0, PUSH1 = (-86.0, 147.0), (-62.0, 374.0)       # pushrod ends (v, w)
PORTI, PORTE = [127.0, 97.0, -97.0, -127.0], [192.0, 32.0, -32.0, -192.0]
PWI, PWE = 279.0, 270.0                             # port heights
PLUGX = [156.0, 68.0, -68.0, -156.0]
PHI = np.radians(50)
PLUG_L = np.array([0, np.cos(PHI), np.sin(PHI)])    # in the bank's frame
PLUG_TIP = np.array([0, 29.0, 238.0])
PLUG_SEAT = 21.0
VBX = 388.0                                         # middle of the fan belt
PUMP, ALT, ALT_PIVOT, ALT_EAR, STRAP_FIX = (0.0, 160.0), (192.0, 263.0), (205.0, 190.0), (128.0, 300.0), (58.0, 205.0)
R_CPUL, R_PPUL, R_APUL = 76.0, 66.0, 32.0
CHAIN = 9.525
N_CRANK, N_CAM, CHX = 21, 42, 271.0                 # teeth and the plane of the timing chain
CARB = (20.0, 0.0)
PAD = 302.0                                         # carburetor flange on the intake manifold
DIST = (-224.0, 41.0)                              # on the left: the last lifter of the left bank stands further forward
FILTER = (-172.0, 6.0)
FUELP = (150.0, -4.0)
STARTER = (-152.0, -62.0)
R_FLY, R_RING, R_CL = 144.0, 150.0, 134.0
COUNTER = (0.0, -80.0)                              # countershaft of the gearbox (y, z)
DIP0, DIP1 = np.array([231.0, -99.0, 0.0]), np.array([249.0, -199.0, 338.0])

X, Y, Z = np.eye(3)
A_L, B_L = np.array([0, H, H]), np.array([0, H, -H])
HALFTURN = np.diag([-1.0, -1.0, 1.0])
BANK = np.stack([X, B_L, A_L])                      # rows: where the bank's x, v and w point


def world(p, side=1):
    """A point in a bank's frame to the engine's."""
    q = np.asarray(p, float) @ BANK + [OFF, 0, 0]
    return q if side > 0 else q @ HALFTURN


def way(d, side=1):
    q = np.asarray(d, float) @ BANK
    return q if side > 0 else q @ HALFTURN


F = []


class Fst:
    """seat: point under the head. d: out of the hole. L: thread below the seat. into: tapped part. thru: parts it passes."""

    def __init__(s, part, i, kind, M, hexa, L, seat, d, torque, into, thru=None, pitch=None, head='hex', typ=None, own=False, loc=None, side=0):
        s.part, s.id, s.kind, s.M, s.hex, s.L = part, (f'{part}_{i}' if i else part), kind, M, hexa, L
        s.seat, s.d = np.asarray(seat, float), np.asarray(d, float)
        s.torque, s.into, s.thru, s.head = torque, into, thru if thru is not None else [part], head
        s.pitch = pitch or {5: .8, 6: 1.0, 8: 1.25, 10: 1.5, 12: 1.75, 14: 1.5, 18: 1.5}.get(M, 1.0)
        s.type, s.own = typ or kind, own
        s.loc, s.side = loc, side
        F.append(s)

    @property
    def tip(s):
        return s.seat - s.d * s.L

    @property
    def mesh(s):
        return f'{s.kind}_m{s.M}_h{s.hex}_l{int(round(s.L))}'


def local(side=1):
    """The fasteners of one bank in the bank's own frame, for drilling a part that is built there."""
    out = []
    for f in F:
        if f.side == side:
            g = copy.copy(f)
            g.seat, g.d = f.loc
            out.append(g)
    return out


BOTH = ('cylinder_head', 'head_gasket', 'valve_cover', 'valve_cover_gasket', 'exhaust_manifold', 'rocker_shaft')


def bank(part, pts, kind, M, hexa, L, d, torque, into, thru=None, **k):
    """The same fasteners on both banks. Part names get their _l and _r here."""
    for side, sfx in ((1, '_l'), (-1, '_r')):
        n = lambda q: q + sfx if q in BOTH else q
        for i, p in enumerate(pts):
            Fst(n(part), i + 1, kind, M, hexa, L, world(p, side), way(d, side), torque, n(into), thru=[n(q) for q in (thru or [part])],
                loc=(np.asarray(p, float), np.asarray(d, float)), side=side, **k)


def bolts(part, pts, *a, **k):
    for i, p in enumerate(pts):
        Fst(part, i + 1, 'bolt', *a[:3], p, *a[3:], **k)


OUT_, UPW = (0, 1, 0), (0, 0, 1)                    # in a bank: out to the exhaust, up the bore
RISE = (0, -H, H)                                   # in a bank: straight up in the world
# ---- heads and what sits on them
bank('cylinder_head', [(0, 50, 318), (0, -50, 318), (112, -50, 318), (112, 50, 318), (-112, 50, 318), (-112, -50, 318), (218, 50, 318), (218, -50, 318), (-218, -50, 318), (-218, 50, 318)],
     'bolt', 12, 19, 126, UPW, 110, 'block', thru=['cylinder_head', 'head_gasket'])
bank('valve_cover', [(160, 68, 339), (-160, 68, 339), (-160, -80, 339), (160, -80, 339)], 'bolt', 6, 10, 20, UPW, 7, 'cylinder_head', thru=['valve_cover', 'valve_cover_gasket'])
bank('rocker_shaft', [(x, SHAFT[0], 389) for x in (56, -56, 168, -168)], 'bolt', 8, 13, 76, UPW, 30, 'cylinder_head')
bank('exhaust_manifold', [(x, VEX + 13, 296) for x in (0, 112, -112, 216, -216)], 'bolt', 8, 13, 32, OUT_, 28, 'cylinder_head')
q = np.array([0, VIN, 263.0])                       # where the intake bolts cross the joint; they stand straight up
for side, sfx in ((1, '_l'), (-1, '_r')):
    for i, x in enumerate((50, -50, 171, -171)):
        p = q + [x, 0, 0] + np.array(RISE) * 25
        Fst('intake_manifold', i + 1 + (0 if side > 0 else 4), 'bolt', 10, 17, 46, world(p, side), Z, 40, 'cylinder_head' + sfx, loc=(p, np.array(RISE)), side=side)
bolts('heat_shield', [world((x, 158, 256), -1) for x in (84, -84)], 6, 10, 14, way((0, 1, 0), -1), 8, 'exhaust_manifold_r')
# ---- block and pan
for c, x in enumerate(MAIN):
    for j, y in enumerate((60, -60)):
        Fst(f'main_cap_{c + 1}', j + 1, 'bolt', 12, 19, 84, (x, y, -48), -Z, 95, 'block')
PAN_PTS = [(x, s * 95) for s in (1, -1) for x in (196, 98, 0, -98, -196)] + [(242, 86), (242, -86), (-258, 46), (-258, -46)]
for i, (x, y) in enumerate(PAN_PTS):
    Fst('oil_pan', i + 1, 'bolt', 8, 13, 20, (x, y, RAIL - 3.6), -Z, 14, 'rear_main_seal' if x < -250 else 'block')
# ---- crank, rods, pistons: where they stand with cylinder 1 at the top
PINA = np.radians([45, -45, 135, 225])              # from straight up, toward the left bank
PINP = [np.array([PIN[k], THROW * np.sin(PINA[k]), THROW * np.cos(PINA[k])]) for k in range(4)]


def cyl(c):
    """Cylinder c (0..7): side, x in the bank's frame, crank pin."""
    side = 1 if c < 4 else -1
    return side, (BX[c] if side > 0 else -BX[c - 4]), c % 4


def rod(c):
    """Crank pin, wrist pin and the frame of piston and rod, all in the engine's frame."""
    side, x, k = cyl(c)
    a, b = way((0, 0, 1), side), way((0, 1, 0), side)
    pin = PINP[k].copy(); pin[0] = world((x, 0, 0), side)[0]
    v, w = pin @ b, pin @ a
    wrist = world((x, 0, w + np.sqrt(ROD ** 2 - v ** 2)), side)
    return pin, wrist, side


FRAME = {}                                          # part: (rows x, y, z; origin) of its own frame
for c in range(8):
    pin, wrist, side = rod(c)
    r = (wrist - pin) / ROD
    a = way((0, 0, 1), side)
    lean = np.sign(np.round((pin @ way((0, 1, 0), side)), 3))
    x = X * (side if lean == 0 else -lean)          # a rod that leans the other way is the same one turned round
    FRAME[f'piston_{c + 1}'] = (np.stack([x, np.cross(a, x), a]), wrist)
    FRAME[f'rod_cap_{c + 1}'] = (np.stack([x, np.cross(r, x), r]), pin)
    t = np.cross(r, x)
    for j, s in enumerate((34.0, -34.0)):
        Fst(f'rod_cap_{c + 1}', j + 1, 'nut', 10, 17, 9, pin + t * s - r * 30, -r, 62, f'piston_{c + 1}', pitch=1.0)
for c in range(5):
    FRAME[f'main_cap_{c + 1}'] = (np.eye(3), np.array([MAIN[c], 0, 0]))
bolts('oil_pump', [(-224, 2, -64), (-224, -32, -64)], 8, 13, 26, -Z, 25, 'main_cap_5')
A6 = np.radians(np.arange(6) * 60 + 30)
bolts('rear_main_seal', [(-260, 62 * np.cos(a), 62 * np.sin(a)) for a in A6[[0, 1, 2]]] + [(-260, 56, -36), (-260, -56, -36)], 6, 10, 22, -X, 9, 'block')
for f in F[-2:]:
    f.into = 'main_cap_5'                           # the lower two hold in the cap
bolts('flywheel', [(-278, 32 * np.cos(a), 32 * np.sin(a)) for a in A6], 12, 19, 26, -X, 90, 'crankshaft', pitch=1.25)
bolts('clutch', [(-291.2, 127 * np.cos(a), 127 * np.sin(a)) for a in A6 - np.radians(30)], 8, 13, 18, -X, 24, 'flywheel')
# ---- timing side
bolts('cam_plate', [(257, 34, CAMZ), (257, -34, CAMZ)], 6, 10, 18, X, 10, 'block')
bolts('cam_pulley', [(281, 17 * np.cos(a), CAMZ + 17 * np.sin(a)) for a in np.radians((90, 210, 330))], 8, 13, 26, X, 25, 'camshaft')
COVER_PTS = [(56, 187), (-56, 187), (82, 118), (-82, 118), (84, 44), (-84, 44), (87, -22), (-87, -22)]
bolts('timing_cover', [(256.5, y, z) for y, z in COVER_PTS], 6, 10, 22, X, 9, 'block')
Fst('crank_pulley', 1, 'bolt', 14, 22, 48, (350, 0, 0), X, 115, 'crankshaft', thru=['crank_pulley'])
bolts('water_pump', [(292, y, z) for y, z in ((108, 164), (-108, 164), (108, 116), (-108, 116))], 10, 17, 62, X, 40, 'block')
bolts('cooling_fan', [(419.4, 24 * np.cos(a), PUMP[1] + 24 * np.sin(a)) for a in np.radians((45, 135, 225, 315))], 8, 13, 36, X, 22, 'water_pump')
Fst('alternator', 1, 'bolt', 10, 17, 122, (350, *ALT_PIVOT), X, 45, 'cylinder_head_l', loc=None, side=0)
Fst('alternator_strap', 1, 'bolt', 8, 13, 20, (340, *ALT_EAR), X, 22, 'alternator')
Fst('alternator_strap', 2, 'bolt', 8, 13, 28, (340, *STRAP_FIX), X, 22, 'water_pump')
# ---- on top
THERMO = (212.0, 0.0, 296.0)                        # flange face on the manifold
bolts('thermostat_housing', [(THERMO[0], y, THERMO[2] + 11) for y in (37, -37)], 8, 13, 28, Z, 20, 'intake_manifold')
Fst('distributor', 1, 'bolt', 8, 13, 26, (DIST[0] + 41, DIST[1], 244), Z, 18, 'intake_manifold', thru=['distributor'])
COIL = np.array([-129.0, -40.0, 320.0])             # lies across the engine, its tower to the right
bolts('ignition_coil', [(-168, -18, 276), (-168, -62, 276)], 6, 10, 18, Z, 8, 'intake_manifold')
for i, (a, b) in enumerate(((66, 62), (-66, 62), (-66, -62), (66, -62))):
    Fst('carburetor', i + 1, 'nut', 8, 13, 8, (CARB[0] + a, CARB[1] + b, PAD + 18), Z, 16, 'intake_manifold')
AIR = 402.0                                         # where the air cleaner sits on the carburetor
Fst('air_box_lid', 1, 'wingnut', 6, 0, 8, (CARB[0], CARB[1], AIR + 74), Z, 3, 'air_box', head='hand', typ='nut')
bolts('fuel_pump', [(FUELP[0] + s * 31, -122, FUELP[1]) for s in (1, -1)], 8, 13, 28, -Y, 20, 'block')
FUEL_A, FUEL_B = np.array([196.0, -166.0, 14.0]), np.array([116.0, -34.0, 352.0])      # both nipples look forward, so the line pulls straight off
VAC_A, VAC_B = np.array([-40.0, 90.0, 342.0]), np.array([-224.0, 108.0, 282.0])         # both look to the left
for i, p in enumerate((FUEL_A, FUEL_B)):
    Fst('fuel_line', i + 1, 'clamp', 13, 0, 0, p + [6, 0, 0], Z, 2, None, head='slotted')
for i, p in enumerate((VAC_A, VAC_B)):
    Fst('vacuum_hose', i + 1, 'clamp', 13, 0, 0, p + [0, 6, 0], Z, 2, None, head='slotted')
AXIS = {'fuel_line': X}                             # which way the hose runs in its clamp; along Y if not named
# ---- below and behind
bolts('starter', [(-238, -144, -112), (-238, -182, -20)], 10, 17, 26, X, 45, 'gearbox')
GBX = [(74, 162), (-74, 162), (168, 62), (-168, 62), (172, -50), (124, -128)]
bolts('gearbox', [(-268, y, z) for y, z in GBX], 12, 19, 40, -X, 60, 'block')
CASE_C = [((0, 0), 66), (COUNTER, 62), ((20, 58), 20), ((-20, 58), 20)]      # shafts below, the shift rails on top
TAILX = -624.0
GBC = [(45, 68), (-45, 68), (77, 10), (-77, 10), (74, -76), (-74, -76), (30, -148), (-30, -148)]
bolts('gearbox_cover', [(TAILX - 12, y, z) for y, z in GBC], 8, 13, 30, -X, 24, 'gearbox')
CABLE = (182.0, 26.0)
Fst('clutch_cable', 1, 'nut', 8, 13, 8, (-350.1, *CABLE), -X, 6, None)
Fst('clutch_cable', 2, 'nut', 12, 19, 7, (-300, *CABLE), -X, 15, None)
bolts('engine_mount_1', [(x, -118, z) for x, z in ((34, 12), (-34, 12), (0, -30))], 10, 17, 32, -Y, 50, 'block')
bolts('engine_mount_2', [(-x, 118, z) for x, z in ((34, 12), (-34, 12), (0, -30))], 10, 17, 32, Y, 50, 'block')
bolts('engine_mount_3', [(-700, 40, -92), (-700, -40, -92)], 10, 17, 24, -Z, 50, 'gearbox_cover')
# ---- parts that are their own fastener
for c in range(8):
    side = 1 if c < 4 else -1
    x = PLUGX[c] if side > 0 else -PLUGX[c - 4]
    p = PLUG_TIP + [x, 0, 0] + PLUG_L * PLUG_SEAT
    Fst(f'spark_plug_{c + 1}', 0, 'plug', 14, 21, 19, world(p, side), way(PLUG_L, side), 25, 'cylinder_head' + ('_l' if side > 0 else '_r'), typ='plug', own=True, pitch=1.25, loc=(p, PLUG_L), side=side)
    FRAME[f'spark_plug_{c + 1}'] = (np.stack([X * side, np.cross(way(PLUG_L, side), X * side), way(PLUG_L, side)]), world(p, side))
Fst('oil_filter', 0, 'filter', 18, 0, 14, (FILTER[0], 122, FILTER[1]), Y, 16, 'block', typ='filter', head='hand', own=True)
DRAIN = np.array([60.0, 100.0, -176.0])
Fst('drain_plug', 0, 'plug', 14, 19, 14, DRAIN, (0, .94, -.342), 35, 'oil_pan', typ='plug', own=True)
CAPX, CAPV, CAPW = 118.0, 4.0, 414.0                # filler hole in a cover; the right cover has a breather in it
Fst('oil_cap', 0, 'cap', 40, 0, 10, world((CAPX, CAPV, CAPW)), way((0, 0, 1)), 2, 'valve_cover_l', typ='plug', head='hand', own=True)
Fst('breather', 0, 'cap', 40, 0, 10, world((CAPX, CAPV, CAPW), -1), way((0, 0, 1), -1), 2, 'valve_cover_r', typ='plug', head='hand', own=True)

# ---- what is the same thing twice: {part: (the part that is built, rows of the turn, shift)}, p' = p @ turn + shift
TWIN = {}


def same(name, src):
    (m1, o1), (m2, o2) = FRAME[src], FRAME[name]
    m = m1.T @ m2
    TWIN[name] = (src, m, o2 - o1 @ m)


for b in BOTH + ('pushrods', 'valve_seals'):
    TWIN[b + '_r'] = (b + '_l', HALFTURN, np.zeros(3))
TWIN['engine_mount_2'] = ('engine_mount_1', HALFTURN, np.zeros(3))
for c in range(4):                                  # cylinder 8 is cylinder 1 turned round, 7 is 2 and so on
    for b in ('tappet', 'valve', 'valve_spring'):
        TWIN[f'{b}_{8 - c}'] = (f'{b}_{c + 1}', HALFTURN, np.zeros(3))
STRAIGHT = [c for c in range(8) if abs(rod(c)[0] @ way((0, 1, 0), rod(c)[2])) < 1]
for c in range(8):
    src = STRAIGHT[0] if c in STRAIGHT else next(k for k in range(8) if k not in STRAIGHT)
    if c != src:
        same(f'piston_{c + 1}', f'piston_{src + 1}')
    if c:
        same(f'rod_cap_{c + 1}', 'rod_cap_1')
        same(f'spark_plug_{c + 1}', 'spark_plug_1')
for c in (2, 3):                                    # the front cap carries the end of the oil pan, the rear one the oil pump
    same(f'main_cap_{c + 1}', 'main_cap_2')

# ---- what the game file is allowed to weigh, and how it is colored -------------------------------------------------------------------
# Share of the full number of steps of turned pieces, by the function that builds them (see lib/geo.STEPS)
LIGHT = True                                        # simpler bolt heads: there are 194
STEPS = dict(carburetor=.6, distributor=.52, alternator=.52, clutch=.56, air_cleaner=.66, crank_pulley=.7, water_pump=.65, starter=.7, fuel_side=.8, ignition_coil=.55, engine_mount=.8, thermostat=.6,
             synchro_set=.72, crankshaft=.62, camshaft=.66, flywheel=.7, gearbox=.76, gearbox_cover=.8, rear_main_seal=.62, rear_seal=.62, caps=.8, small_parts=.72, belt_and_fan=.7, valves=.9, tappets=1, chain_drive=.8, oil_pump=.7)
# What the skin of a casting gets on top of its machined rims, times the share that fits; for a part without RIMS: what it gets altogether (see lean.py)
WANT = dict(cylinder_head_l=2400, block=4200, carburetor=1600, exhaust_manifold_l=2600, gearbox=5200, valve_cover_l=1500, intake_manifold=4200, crankshaft=3600,
            gearbox_cover=2400, water_pump=1500, oil_pan=2600, alternator=2600, camshaft=1100, clutch=1400, timing_cover=1700, flywheel=2000, distributor=1100, engine_mount_1=900, starter=900, oil_pump=600,
            cam_pulley=300, fuel_pump=450, heat_shield=1000, rear_main_seal=400, thermostat_housing=900, ignition_coil=600, crank_sprocket=250, thermostat=700, valve_cover_gasket_l=420, oil_cap=300,
            engine_mount_3=700, alternator_strap=380, drain_plug=120, main_cap_1=420, main_cap_2=380, main_cap_5=400)
GROUP = {}
# Turned, bent and bolted-on pieces that go through the thinning untouched (see lean.KEEP); EVEN: the whole part does
CAST_ = ('alloy_cast', 'alloy_machined', 'cast_iron_painted', 'cast_iron', 'iron_machined', 'iron_raw')
_turned = lambda m: m not in CAST_
KEEP = dict(clutch=lambda m: m in ('spring_steel', 'friction', 'brass'), water_pump=_turned, distributor=_turned, alternator=_turned, fuel_pump=_turned, block=lambda m: m == 'steel_zinc', cylinder_head_l=lambda m: m in ('steel_zinc', 'steel_bare'),
            gearbox=lambda m: m in ('steel_bare', 'steel_zinc'), gearbox_cover=lambda m: m in ('steel_bare', 'steel_zinc', 'iron_machined'))
EVEN = tuple(f'{a}_{i}' for a in ('piston', 'tappet', 'valve', 'valve_spring', 'rod_cap', 'spark_plug') for i in range(1, 9)) + ('valve_seals_l', 'pushrods_l', 'head_gasket_l', 'synchro_set', 'air_filter', 'cam_plate', 'air_box', 'air_box_lid', 'oil_filter', 'crank_pulley', 'vacuum_hose', 'fuel_line', 'fan_belt', 'dipstick', 'breather', 'clutch_cable', 'cooling_fan', 'ignition_leads', 'ignition_leads_l', 'rocker_shaft_l', 'timing_chain', 'camshaft', 'cam_pulley', 'crank_sprocket', 'flywheel', 'rear_main_seal', 'ignition_coil', 'oil_cap', 'thermostat', 'drain_plug', 'engine_mount_3',
                                                 'alternator_strap', 'valve_cover_gasket_l')


def _bores(c):
    """Which triangles (n, 3, 3) lie on the walls of the eight cylinders: collapsing would make them oval."""
    out = np.zeros(len(c), bool)
    for s in (1, -1):
        v, w = (c[..., 1] * s - c[..., 2]) * H, (c[..., 1] * s + c[..., 2]) * H
        for x in BX:
            r = np.hypot(c[..., 0] - s * x - OFF * s, v)
            out |= ((r > 50) & (r < 52) & (w > 60)).all(1)
    return out




def _well(c):
    """Walls of the hole the distributor stands in."""
    r = np.hypot(c[..., 0] - DIST[0], c[..., 1] - DIST[1])
    return ((r > 21) & (r < 22.6) & (c[..., 2] > 95)).all(1)


FIXED = dict(block=lambda c: _bores(c) | _well(c), intake_manifold=_well)
RIMS = ('cylinder_head_l', 'block', 'gearbox', 'gearbox_cover', 'intake_manifold', 'exhaust_manifold_l', 'water_pump', 'starter', 'oil_pump', 'engine_mount_1', 'timing_cover', 'fuel_pump', 'thermostat_housing',
        'oil_pan', 'valve_cover_l', 'main_cap_1', 'main_cap_2', 'main_cap_5', 'alternator', 'distributor', 'carburetor')      # their machined holes keep their edges
# Outlines that keep points at equal distances, so they stay round: {part: ((which points, mm between two), ...)}
HOLD = {'gearbox': ((lambda v: (np.abs(v[:, 0] + 252) < .06) & (np.hypot(v[:, 1], v[:, 2]) > 128), 15),),
        'alternator': tuple((lambda v, x=x: (np.abs(v[:, 0] - (VBX + x)) < 1.2) & (np.abs(np.hypot(v[:, 1] - ALT[0], v[:, 2] - ALT[1]) - 56) < .25), 10) for x in (-62, -37, -124, -102))}
COLOR = {'cast_iron_painted': (.20, .030, .016), 'steel_painted': (.012, .012, .013)}      # brick red block, black tin
TOTAL = 173780                                      # aimed at; collapsing stops a little short of it

# What is meant to touch when it comes off (see check.py): hoses on nipples, shafts in bores, threads, a chain on its wheels.
FIT = {('crank_pulley', 'crankshaft'), ('crank_sprocket', 'crankshaft'), ('synchro_set', 'gearbox'), ('drain_plug', 'oil_pan'), ('air_box', 'carburetor'), ('vacuum_hose', 'distributor'), ('vacuum_hose', 'carburetor'),
       ('fuel_line', 'fuel_pump'), ('fuel_line', 'carburetor'), ('oil_cap', 'valve_cover_l'), ('breather', 'valve_cover_r'), ('fan_belt', 'water_pump'), ('fan_belt', 'crank_pulley'), ('fan_belt', 'alternator'),
       ('dipstick', 'block'), ('crankshaft', 'block'), ('camshaft', 'block'), ('timing_chain', 'crank_sprocket'), ('timing_chain', 'cam_pulley'), ('cam_pulley', 'timing_chain'), ('thermostat', 'intake_manifold')} \
    | {(f'{a}_{i}', f'{b}_{"l" if i < 5 else "r"}') for i in range(1, 9) for a, b in (('spark_plug', 'cylinder_head'), ('valve', 'cylinder_head'), ('valve', 'valve_seals'))} \
    | {('crankshaft', f'piston_{i}') for i in range(1, 9)} | {(a, b) for a in ('ignition_leads', 'ignition_leads_l') for b in ('distributor', 'ignition_coil')} \
    | {(f'{a}_{i}', 'block') for i in range(1, 9) for a in ('tappet', 'piston')} | {('ignition_leads_l' if i < 5 else 'ignition_leads', f'spark_plug_{i}') for i in range(1, 9)}
# Collets and seals grip the stems, rockers lie on them, the clutch cover sits on the flywheel's pins, gaskets lie on the deck, the intake on the heads, the front seal on the pulley's hub.
FIT |= {('intake_manifold', 'cylinder_head_l'), ('intake_manifold', 'cylinder_head_r'), ('head_gasket_l', 'block'), ('head_gasket_r', 'block'), ('crank_pulley', 'timing_cover')} | {(f'valve_spring_{i}', f'valve_{i}') for i in range(1, 9)} | {(f'{a}_{"l" if i < 5 else "r"}', f'valve_{i}') for i in range(1, 9) for a in ('valve_seals', 'rocker_shaft')} | {('clutch', 'flywheel')}
# Four of the eight rods lean at any place of a crank with its pins at right angles. A hand straightens them on the way out, the game pulls straight:
# they pass through the wall of the bore, out of sight.
LEANING = [c + 1 for c in range(8) if c not in STRAIGHT]
FIT |= {(f'piston_{c}', o) for c in LEANING for o in ['crankshaft', 'camshaft', 'fuel_pump', 'engine_mount_1', 'engine_mount_2', 'bolts of engine_mount_1', 'bolts of engine_mount_2'] + [f'{a}_{i}' for a in ('tappet', 'piston', 'rod_cap') for i in range(1, 9)]}
