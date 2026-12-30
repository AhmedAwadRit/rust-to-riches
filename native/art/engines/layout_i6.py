"""The straight six in one table, like layout.py for the four: shafts, bores, every fastener. Holes, bolts and i6.json all read it.

Millimeters. X along the crank (+ is the belt end), +Y the exhaust side, +Z up, 0 = crank center line.
85 x 94 mm, 3.2 liters, one overhead camshaft on a toothed belt, fuel injection. Cylinder 1 is at the belt end. Firing order 1-5-3-6-2-4, shown with 1 and 6 at the top.
The upper half is the four's grown by two cylinders, everything behind the block is the V8's, 40 mm further back. The plugs stand on the intake side.
"""
import numpy as np
from table import table

ID = 'i6'
BORE, STROKE, THROW, ROD, CH = 85.0, 94.0, 47.0, 154.0, 37.8
CYL = [230.0, 138.0, 46.0, -46.0, -138.0, -230.0]
MAIN = [271.0, 184.0, 92.0, 0.0, -92.0, -184.0, -274.0]
R_MAIN, R_PIN, R_NOSE = 28.0, 23.0, 16.0
FACE, REAR = 285.0, 292.0                           # front face of block and head; rear face of the block. The head ends at -FACE
DECK, RAIL = 239.6, -62.0
CAMZ = 355.0                                        # cam center and head top
HB = CAMZ - 114                                     # head bottom
GAS = HB - DECK
UP4 = CAMZ - 300                                    # the four's head stands this much lower
FRONT4, BACK8 = 107.0, -40.0                        # and its belt end this much further back; the V8's rear end this much further forward
CAMJ = [268.5, 92.0, -92.0, -268.5]
VE, VI = [c + 18.5 for c in CYL], [c - 18.5 for c in CYL]      # exhaust and intake valve of each cylinder
PORTE, PORTI = VE, [c - 22.0 for c in CYL]          # where their ports come out: the intake makes room for the plug
PORTZ, VIN, VEX = HB + 26, -69.0, 69.0              # intake to -Y, exhaust to +Y
PLUGX = [c + 10 for c in CYL]
PLUG_D = np.array([0, -np.cos(np.radians(55)), np.sin(np.radians(55))])
PLUG_TIP = np.array([0, -24.0, HB + 9])
PLUG_SEAT = 21.0
BELTX, VBX = (307.0, 326.0), 407.0
N_CRANK, N_CAM, PITCH = 22, 44, 8.0
R_CS, R_CP = N_CRANK * PITCH / 2 / np.pi, N_CAM * PITCH / 2 / np.pi
R_ROLL, TENS = 24.0, [-63.0, 205.0]
PUMP, LEGY, LEGZ = (0.0, 155.0), 114.0, (140.0, 96.0)
ALT, ALT_PIVOT, ALT_EAR, STRAP_FIX = (180.0, 250.0), (168.0, 177.0), (116.0, 287.0), (58.0, 200.0)
R_CPUL, R_PPUL, R_APUL = 76.0, 66.0, 32.0
THERMO = (-98.0, 292.0)                             # (y, z) on the front face, on an ear of the head beside the timing cover
TOP_HOSE = np.array([372.0, -105.0, 340.0])         # end of its pipe: the hose passes above the fan
R_FAN = 190.0
PLEN = (-190.0, 372.0)                              # middle of the plenum and of the throttle (y, z)
RAILY, RAILZ, INJZ = -124.0, 334.0, 289.0           # fuel rail; where an injector sits on its runner
CAN = (350.0, -218.0)                               # air cleaner
R_CAN, CAN0, CAN1 = 82.0, 284.0, 442.0
FILTER = (150.0, 5.0)
STARTER = (-152.0, -62.0)
R_FLY, R_RING, R_CL = 144.0, 150.0, 134.0
COUNTER = (0.0, -80.0)
DIP0, DIP1 = np.array([87.0, -84.0, 48.0]), np.array([87.0, -96.4, 300.0])

X, Y, Z = np.eye(3)
F, Fst, bolts = table()
# ---- head and what sits on it
bolts('cylinder_head', [(x, y, CAMZ - 34) for x, y in ((0, 47), (0, -47), (92, -47), (92, 47), (-92, 47), (-92, -47), (184, 47), (184, -47), (-184, -47), (-184, 47), (273, 47), (273, -47), (-273, -47), (-273, 47))],
      10, 17, 116, Z, 88, 'block', thru=['cylinder_head', 'head_gasket'])
bolts('valve_cover', [(x, y, CAMZ + 11) for y in (57, -57) for x in (210, 70, -70, -210)], 6, 10, 22, Z, 9, 'cylinder_head', thru=['valve_cover', 'valve_cover_gasket'])
for c, x in enumerate(CAMJ):
    for j, y in enumerate((22, -22)):
        Fst(f'cam_cap_{c + 1}', j + 1, 'bolt', 6, 10, 38, (x, y, CAMZ + 18), Z, 10, 'cylinder_head')
# ---- block and pan
for c, x in enumerate(MAIN):
    for j, y in enumerate((42, -42)):
        Fst(f'main_cap_{c + 1}', j + 1, 'bolt', 12, 19, 80, (x, y, -48), -Z, 92, 'block')
PAN_PTS = [(x, s * 103) for s in (1, -1) for x in (240, 144, 48, -48, -144, -240)] + [(295, 36), (295, -36), (-298, 46), (-298, -46)]
for i, (x, y) in enumerate(PAN_PTS):
    Fst('oil_pan', i + 1, 'bolt', 8, 13, 20, (x, y, RAIL - 3.6), -Z, 14, 'rear_main_seal' if x < -250 else 'oil_pump' if x > 280 else 'block')
# ---- crank, rods, pistons
PINA = np.radians([0, 240, 120, 120, 240, 0])       # crank pins from straight up, toward the exhaust side
PINP = [np.array([CYL[k], THROW * np.sin(PINA[k]), THROW * np.cos(PINA[k])]) for k in range(6)]
BY, NUT = 31.0, 29.0                                # rod bolts beside the pin, seat of their nuts below it


def rod(c):
    """Crank pin and wrist pin of cylinder c (0..5)."""
    p = PINP[c]
    return p, np.array([p[0], 0, p[2] + np.sqrt(ROD ** 2 - p[1] ** 2)])


FRAME = {}                                          # part: (rows x, y, z; origin) of its own frame
for c in range(6):
    pin, wrist = rod(c)
    r = (wrist - pin) / ROD
    lean = np.sign(np.round(pin[1], 3))
    x = X * (1 if lean == 0 else -lean)             # a rod that leans the other way is the same one turned round
    FRAME[f'piston_{c + 1}'] = (np.stack([x, np.cross(Z, x), Z]), wrist)
    FRAME[f'rod_cap_{c + 1}'] = (np.stack([x, np.cross(r, x), r]), pin)
    t = np.cross(r, x)
    for j, s in enumerate((BY, -BY)):
        Fst(f'rod_cap_{c + 1}', j + 1, 'nut', 9, 14, 9, pin + t * s - r * NUT, -r, 50, f'piston_{c + 1}')
for c in range(7):
    FRAME[f'main_cap_{c + 1}'] = (np.eye(3), np.array([MAIN[c], 0, 0]))
bolts('oil_pump', [(297, y, z) for y, z in ((30, 39), (-30, 39), (60, -4), (-60, -4), (64, -40), (-64, -40))], 6, 10, 28, X, 9, 'block')
A6 = np.radians(np.arange(6) * 60 + 30)
bolts('rear_main_seal', [(-300, 62 * np.cos(a), 62 * np.sin(a)) for a in A6[[0, 1, 2]]] + [(-300, 48, -42), (-300, -48, -42)], 6, 10, 22, -X, 9, 'block')
for f in F[-2:]:
    f.into = 'main_cap_7'                           # the lower two hold in the cap
bolts('flywheel', [(-318, 32 * np.cos(a), 32 * np.sin(a)) for a in A6], 12, 19, 26, -X, 90, 'crankshaft', pitch=1.25)
bolts('clutch', [(-331.2, 127 * np.cos(a), 127 * np.sin(a)) for a in A6 - np.radians(30)], 8, 13, 18, -X, 24, 'flywheel')
# ---- belt side
Fst('cam_pulley', 1, 'bolt', 10, 17, 36, (316, 0, CAMZ), X, 70, 'camshaft')
Fst('crank_pulley', 1, 'bolt', 14, 22, 48, (369, 0, 0), X, 115, 'crankshaft', thru=['crank_pulley', 'crank_sprocket'])
Fst('belt_tensioner', 1, 'bolt', 10, 17, 60, (328, *TENS), X, 45, 'block')
Fst('belt_tensioner', 2, 'bolt', 8, 13, 25, (293, TENS[0] - 6, TENS[1] - 42), X, 22, 'block')
TAB = .66                                           # the third one's tab is narrow, the tensioner's roller is close
COVER_PTS = [(293, 72, 313), (293, -72, 337), (293, -100, 200), (312, 53, 20), (312, -53, 20)]
for i, p in enumerate(COVER_PTS):
    Fst('timing_cover', i + 1, 'bolt', 5, 8, 18, p, X, 5, 'oil_pump' if p[0] > 300 else 'cylinder_head' if p[2] > HB else 'block')
bolts('water_pump', [(325, s * LEGY, z) for z in LEGZ for s in (1, -1)], 10, 17, 62, X, 40, 'block')
bolts('cooling_fan', [(438.4, 24 * np.cos(a), PUMP[1] + 24 * np.sin(a)) for a in np.radians((45, 135, 225, 315))], 8, 13, 36, X, 22, 'water_pump')
Fst('alternator', 1, 'bolt', 10, 17, 122, (369, *ALT_PIVOT), X, 45, 'block')
Fst('alternator_strap', 1, 'bolt', 8, 13, 20, (359, *ALT_EAR), X, 22, 'alternator')
Fst('alternator_strap', 2, 'bolt', 8, 13, 20, (359, *STRAP_FIX), X, 22, 'water_pump')
bolts('thermostat_housing', [(FACE + 11, THERMO[0], THERMO[1] + s * 36) for s in (1, -1)], 8, 13, 28, X, 20, 'cylinder_head')
# ---- intake side
IBZ, EBZ = PORTZ - 9, PORTZ + 1                     # the bolts between the ports
INB = [(238, PORTZ - 14)] + [(x - 46, IBZ) for x in PORTI[:5]] + [(-270, PORTZ - 14)]
EXB = [(273, PORTZ - 14)] + [(x - 46, EBZ) for x in PORTE[:5]] + [(-240, PORTZ - 14)]
bolts('intake_manifold', [(x, -82, z) for x, z in INB], 8, 13, 32, -Y, 22, 'cylinder_head')
bolts('exhaust_manifold', [(x, 82, z) for x, z in EXB], 8, 13, 32, Y, 26, 'cylinder_head')
bolts('carburetor', [(164, PLEN[0] + a, PLEN[1] + b) for a, b in ((30, 30), (-30, 30), (-30, -30), (30, -30))], 8, 13, 26, X, 18, 'intake_manifold')
LEDGE = 280.0                                       # what the air cleaner's foot stands on
bolts('air_box', [(x, -150, LEDGE + 3) for x in (250, 278)], 8, 13, 20, Z, 16, 'intake_manifold')
Fst('air_box', 3, 'clamp', 70, 0, 0, (243, PLEN[0], PLEN[1] + 39.1), Z, 3, None, head='slotted')
for i, a in enumerate(np.radians((-20, 100, 220))):
    Fst('air_box_lid', i + 1, 'clip', 0, 0, 0, (CAN[0] + (R_CAN + 3.4) * np.cos(a), CAN[1] + (R_CAN + 3.4) * np.sin(a), CAN1), (np.cos(a), np.sin(a), 0), 0, 'air_box', head='hand')
RAIL_FIX = [(148, -146, 298), (-132, -146, 298)]
bolts('fuel_rail', [(x, y, z + 2) for x, y, z in RAIL_FIX], 6, 10, 16, Z, 9, 'intake_manifold')
VAC_A, VAC_B = np.array([4.0, -226.0, 356.0]), np.array([14.0, -166.0, 74.0])     # both look outward
AXIS = {'air_box': X}                               # which way the hose runs in its clamp; along Y if not named
for i, p in enumerate((VAC_A, VAC_B)):
    Fst('vacuum_hose', i + 1, 'clamp', 13, 0, 0, p - [0, 6, 0], Z, 2, None, head='slotted')
# ---- ignition: the distributor leans out of the block below the runners
DIST_A = np.array([0, -np.sqrt(.5), np.sqrt(.5)])   # its axis
DIST_O = np.array([-60.0, -104.0, 34.0])            # where it stands on the block
DIST = np.stack([X, np.cross(DIST_A, X), DIST_A])   # rows: its own x, y, z
Fst('distributor', 1, 'bolt', 8, 13, 26, DIST_O + X * 38 + DIST_A * 8, DIST_A, 18, 'block', thru=['distributor'])
COIL = np.array([-226.0, -136.0, 118.0])
bolts('ignition_coil', [(x, -103, 150) for x in (-204, -248)], 6, 10, 18, -Y, 8, 'block')
# ---- exhaust
LOG = np.array([0, 130.0, 214.0])
EXIT = np.array([-100.0, 160.0, 30.0])
bolts('heat_shield', [(x, 164, 216) for x in (120, -20, -170)], 6, 10, 14, Y, 8, 'exhaust_manifold')
# ---- below and behind: the V8's places
bolts('starter', [(-278, -144, -112), (-278, -182, -20)], 10, 17, 26, X, 45, 'gearbox')
GBX = [(74, 162), (-74, 162), (168, 62), (-168, 62), (172, -50), (124, -128)]
bolts('gearbox', [(-308, y, z) for y, z in GBX], 12, 19, 40, -X, 60, 'block')
CASE_C = [((0, 0), 66), (COUNTER, 62), ((20, 58), 20), ((-20, 58), 20)]
TAILX = -664.0
GBC = [(45, 68), (-45, 68), (77, 10), (-77, 10), (74, -76), (-74, -76), (30, -148), (-30, -148)]
bolts('gearbox_cover', [(TAILX - 12, y, z) for y, z in GBC], 8, 13, 30, -X, 24, 'gearbox')
CABLE = (182.0, 26.0)
Fst('clutch_cable', 1, 'nut', 8, 13, 8, (-390.1, *CABLE), -X, 6, None)
Fst('clutch_cable', 2, 'nut', 12, 19, 7, (-340, *CABLE), -X, 15, None)
MX, MY, MZ = 30.0, 118.0, -22.0                     # mounts: the V8's, moved here
bolts('engine_mount_1', [(MX + x, -MY - 10, MZ + z) for x, z in ((34, 12), (-34, 12), (0, -30))], 10, 17, 32, -Y, 50, 'block')
bolts('engine_mount_2', [(MX - x, MY + 10, MZ + z) for x, z in ((34, 12), (-34, 12), (0, -30))], 10, 17, 32, Y, 50, 'block')
bolts('engine_mount_3', [(-740, 40, -92), (-740, -40, -92)], 10, 17, 24, -Z, 50, 'gearbox_cover')
# ---- parts that are their own fastener
for c in range(6):
    p = PLUG_TIP + [PLUGX[c], 0, 0] + PLUG_D * PLUG_SEAT
    Fst(f'spark_plug_{c + 1}', 0, 'plug', 14, 21, 19, p, PLUG_D, 25, 'cylinder_head', typ='plug', own=True, pitch=1.25)
    FRAME[f'spark_plug_{c + 1}'] = (np.stack([X, np.cross(PLUG_D, X), PLUG_D]), p)
    FRAME[f'injector_{c + 1}'] = (np.eye(3), np.array([PORTI[c], RAILY, INJZ]))
Fst('oil_filter', 0, 'filter', 18, 0, 14, (FILTER[0], 112, FILTER[1]), Y, 16, 'block', typ='filter', head='hand', own=True)
Fst('drain_plug', 0, 'plug', 14, 19, 14, (140, 106, -176), (0, .94, -.342), 35, 'oil_pan', typ='plug', own=True)
Fst('oil_cap', 0, 'cap', 40, 0, 10, (180, 0, CAMZ + 58), Z, 2, 'valve_cover', typ='plug', head='hand', own=True)

# ---- the camshaft: how far each cylinder is behind number 1, in cam degrees
LAG = [0, 240, 120, 300, 60, 180]                   # firing order 1-5-3-6-2-4
LIFT, HALF_, BASE, SHIM = 5.4, 64.9, 17.0, .2
NOSE = [(55 - g, -55 - g) for g in LAG]             # noses of the exhaust and the intake lobe, from straight up toward +Y


def lifted(c):
    out = []
    for n in NOSE[c]:
        a = np.radians((180 - n + 180) % 360 - 180)
        out.append(float(LIFT * np.cos(np.pi / 2 / np.radians(HALF_) * a) ** 2) if abs(a) < np.radians(HALF_) else 0.0)
    return tuple(out)


SHUT = [c for c in range(6) if max(lifted(c)) < 1e-6]
# ---- what is the same thing twice: {part: (the part that is built, rows of the turn, shift)}, p' = p @ turn + shift
TWIN = {'engine_mount_2': ('engine_mount_1', np.diag([-1.0, -1, 1]), np.array([2 * MX, 0, 0]))}


def same(name, src):
    (m1, o1), (m2, o2) = FRAME[src], FRAME[name]
    m = m1.T @ m2
    TWIN[name] = (src, m, o2 - o1 @ m)


for c in range(1, 6):
    for b in ('rod_cap', 'spark_plug', 'injector'):
        same(f'{b}_{c + 1}', f'{b}_1')
    if c != 1:
        same(f'piston_{c + 1}', 'piston_1' if c == 5 else 'piston_2')
    if c in SHUT:
        for b in ('tappet', 'valve', 'valve_spring'):
            TWIN[f'{b}_{c + 1}'] = (f'{b}_1', np.eye(3), np.array([CYL[c] - CYL[0], 0, 0]))
for c in range(3, 7):
    same(f'main_cap_{c}', 'main_cap_2')

# ---- what the game file is allowed to weigh, and how it is colored -------------------------------------------------------------------
LIGHT = True
STEPS = dict(distributor=.6, alternator=.56, clutch=.58, air_cleaner=.72, crank_pulley=.74, water_pump=.64, starter=.74, ignition_coil=.6, engine_mount=.7, thermostat=.6, throttle=.6,
             synchro_set=.46, crankshaft=.66, camshaft=.7, flywheel=.64, gearbox=.76, gearbox_cover=.8, rear_main_seal=.56, belt_and_fan=.74, oil_pump=.66, belt_tensioner=.66, fuel_side=.7, vacuum_hose=.8, ignition_leads=.66,
             head_gasket=.8, small_parts=.9)
WANT = dict(cylinder_head=5200, block=5600, carburetor=1100, exhaust_manifold=3400, gearbox=5400, valve_cover=3400, intake_manifold=4400, crankshaft=3000, gearbox_cover=2400, water_pump=1500, oil_pan=2800,
            alternator=2700, camshaft=1700, clutch=1500, timing_cover=1900, flywheel=2000, distributor=700, engine_mount_1=1000, starter=1000, oil_pump=1300, heat_shield=1300, rear_main_seal=420, thermostat_housing=900,
            engine_mount_3=700, air_box=2500, main_cap_1=420, main_cap_2=380, main_cap_7=420, valve_cover_gasket=600)
GROUP = dict(cam_cap_=330)
CAST_ = ('alloy_cast', 'alloy_machined', 'cast_iron_painted', 'cast_iron', 'iron_machined', 'iron_raw')
_turned = lambda m: m not in CAST_
KEEP = dict(clutch=lambda m: m in ('spring_steel', 'friction', 'brass'), water_pump=_turned, distributor=_turned, alternator=_turned, carburetor=_turned, block=lambda m: m == 'steel_zinc',
            cylinder_head=lambda m: m in ('steel_zinc', 'steel_bare', 'brass'), oil_pump=_turned, intake_manifold=_turned,
            gearbox=lambda m: m in ('steel_bare', 'steel_zinc'), gearbox_cover=lambda m: m in ('steel_bare', 'steel_zinc', 'iron_machined'))
EVEN = tuple(f'{a}_{i}' for a in ('piston', 'tappet', 'valve', 'valve_spring', 'rod_cap', 'spark_plug', 'injector') for i in range(1, 7)) + (
    'valve_seals', 'head_gasket', 'synchro_set', 'air_filter', 'air_box_lid', 'oil_filter', 'crank_pulley', 'vacuum_hose', 'fuel_rail', 'fan_belt', 'timing_belt', 'dipstick', 'clutch_cable', 'cooling_fan',
    'ignition_leads', 'camshaft', 'cam_pulley', 'crank_sprocket', 'belt_tensioner', 'flywheel', 'rear_main_seal', 'ignition_coil', 'oil_cap', 'thermostat', 'drain_plug', 'engine_mount_3', 'alternator_strap')


def _bores(c):
    """Walls of the cylinders: collapsing would make them oval."""
    out = np.zeros(len(c), bool)
    for x in CYL:
        r = np.hypot(c[..., 0] - x, c[..., 1])
        out |= ((r > 42) & (r < 44) & (c[..., 2] > 72)).all(1)
    return out


def _tappets(c):
    """The bores the springs come out through."""
    out = np.zeros(len(c), bool)
    for x in VE + VI:
        out |= ((np.abs(np.hypot(c[..., 0] - x, c[..., 1]) - 14.05) < .3) & (c[..., 2] > UP4 + 235)).all(1)
    return out


FIXED = dict(block=_bores, cylinder_head=_tappets)
RIMS = ('cylinder_head', 'block', 'gearbox', 'gearbox_cover', 'intake_manifold', 'exhaust_manifold', 'water_pump', 'starter', 'oil_pump', 'engine_mount_1', 'thermostat_housing', 'oil_pan', 'valve_cover',
        'main_cap_1', 'main_cap_2', 'main_cap_7', 'alternator', 'distributor', 'carburetor')
# Outlines that keep points at equal distances, so they stay round: {part: ((which points, mm between two), ...)}
HOLD = {'gearbox': ((lambda v: (np.abs(v[:, 0] + 292) < .06) & (np.hypot(v[:, 1], v[:, 2]) > 128), 15),),
        'alternator': tuple((lambda v, x=x: (np.abs(v[:, 0] - (VBX + x)) < 1.2) & (np.abs(np.hypot(v[:, 1] - ALT[0], v[:, 2] - ALT[1]) - 56) < .25), 10) for x in (-62, -37, -124, -102))}
COLOR = {'cast_iron_painted': (.055, .125, .118), 'steel_painted': (.012, .012, .013)}      # sea green iron, black tin
TOTAL = 158800

FIT = {('crank_pulley', 'crankshaft'), ('crank_sprocket', 'crankshaft'), ('synchro_set', 'gearbox'), ('drain_plug', 'oil_pan'), ('air_box', 'carburetor'), ('vacuum_hose', 'distributor'), ('vacuum_hose', 'intake_manifold'),
       ('oil_cap', 'valve_cover'), ('fan_belt', 'water_pump'), ('fan_belt', 'crank_pulley'), ('fan_belt', 'alternator'), ('dipstick', 'block'), ('crankshaft', 'block'), ('camshaft', 'cylinder_head'),
       ('belt_tensioner', 'timing_belt'), ('timing_belt', 'cam_pulley'), ('timing_belt', 'crank_sprocket'), ('thermostat', 'cylinder_head'), ('distributor', 'block'), ('ignition_leads', 'distributor'), ('ignition_leads', 'ignition_coil')} \
    | {(f'{a}_{i}', b) for i in range(1, 7) for a, b in (('spark_plug', 'cylinder_head'), ('valve', 'cylinder_head'), ('valve', 'valve_seals'), ('tappet', 'cylinder_head'), ('piston', 'block'), ('injector', 'intake_manifold'))} \
    | {('ignition_leads', f'spark_plug_{i}') for i in range(1, 7)} | {('fuel_rail', f'injector_{i}') for i in range(1, 7)}
# Collets and seals grip the stems and the guides, shells lie on the crank, the clutch cover sits on the flywheel's pins, the pump turns on the crank's flats.
FIT |= {(f'valve_spring_{i}', f'valve_{i}') for i in range(1, 7)} | {('valve_seals', f'valve_{i}') for i in range(1, 7)} | {('valve_seals', 'cylinder_head'), ('clutch', 'flywheel'), ('oil_pump', 'crankshaft'), ('main_cap_1', 'crankshaft'), ('main_cap_7', 'crankshaft')}
# Four of the six rods lean while 1 and 6 stand at the top. A hand straightens them on the way out, the game pulls straight: they pass through the wall of the bore, out of sight.
LEANING = [2, 3, 4, 5]
FIT |= {(f'piston_{c}', o) for c in LEANING for o in ['crankshaft'] + [f'{a}_{i}' for a in ('piston', 'rod_cap') for i in range(1, 7)]} | {('crankshaft', f'piston_{i}') for i in range(1, 7)}
