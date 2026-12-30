"""The small twin in one table, like layout.py for the four: shafts, bores, every fastener. Holes, bolts and i2.json all read it.

Millimeters. X along the crank (+ is the belt end), +Y the exhaust side, +Z up, 0 = crank center line, middle of the block.
72 x 68 mm, 554 cc: exactly half of the 1108 cc four, with the same pistons, valves and heights. Both pistons go up and down together and fire in turn.
It stands behind the rear axle with the belts to the back of the car, so +Y is the car's right, -Y its left. In front of the clutch sits a gearbox with the final drive in it.
The belt end is the four's, 80 mm further back; the flywheel end the four's, 80 mm further forward; carburetor and fuel pump the four's, 40 mm further forward.
"""
import numpy as np
from table import table

ID = 'i2'
BORE, STROKE, THROW, ROD, CH = 72.0, 68.0, 34.0, 118.0, 32.0
CYL, UPC = [40.0, -40.0], [True, True]
MAIN = [83.0, 0.0, -83.0]
R_MAIN, R_PIN = 24.0, 20.0
DECK, RAIL, FACE = 184.5, -52.0, 98.0
GAS = 1.5
HB = DECK + GAS
CAMZ = 300.0
CAMJ = [81.5, 0.0, -81.5]
VX = [57.5, 22.5, -22.5, -57.5]                     # valve 1..4
EXH = [True, False, False, True]
PORTZ = 212.0
PLUGX = [30.0, -30.0]
PLUG_D = np.array([0, np.cos(np.radians(55)), np.sin(np.radians(55))])
PLUG_TIP = np.array([0, 24.0, 195.0])
PLUG_SEAT = 21.0
FRONT4, BACK4, MID4 = -80.0, 80.0, 40.0             # where the four's belt end, flywheel end and carburetor are moved to
BELTX, VBX = (120.0, 139.0), 158.0
N_CRANK, N_CAM, PITCH = 22, 44, 8.0
R_CS, R_CP = N_CRANK * PITCH / 2 / np.pi, N_CAM * PITCH / 2 / np.pi
R_ROLL, TENS = 24.0, [60.0, 150.0]                  # the tensioner is on the exhaust side: the water pump needs the other one
PUMP = (-95.0, 108.0)
PUMP_IN = np.array([140.0, -150.0, 50.0])           # end of its inlet, looking left
ALT, ALT_PIVOT, ALT_EAR, STRAP_FIX = (170.0, 300.0), (118.0, 248.0), (130.0, 350.0), (88.0, 284.0)
R_ALT = 50.0
R_CPUL, R_PPUL, R_APUL = 62.0, 43.0, 32.0
THERMO = (-15.0, 225.0)                             # on the rear face of the head
TOP_HOSE = np.array([-100.0, -130.0, 280.0])        # end of its pipe, looking left
CARB = (40.0, -150.0)
FUELP = (-40.0, 282.0)
FUEL = np.array([-114.0, -130.0, 99.0])             # end of the fuel hose, looking to the front of the car
FILTER = (-55.5, -4.0)                              # between the bell housing and the exhaust pipe
STARTER = (-113.0, 36.0)
COIL = np.array([-140.0, 124.0, 158.0])             # far enough out that the clutch lever moves behind it
EXIT = np.array([0.0, 130.0, 50.0])                 # exhaust flange, looking down
DIP0, DIP1 = np.array([-83.0, -65.0, 48.0]), np.array([-80.0, -87.0, 318.0])      # between fuel pump and thermostat, straight up past the edge of the engine lid
R_AIR = 88.0                                        # air cleaner

X, Y, Z = np.eye(3)
F, Fst, bolts = table()
# ---- block, head, pan
bolts('cylinder_head', [(x, y, 266) for x, y in ((0, 47), (0, -47), (80, -47), (80, 47), (-80, 47), (-80, -47))], 10, 17, 110, Z, 95, 'block', thru=['cylinder_head', 'head_gasket'])
bolts('valve_cover', [(x, y, 311) for y in (57, -57) for x in (40, -40)], 6, 10, 15, Z, 9, 'cylinder_head', thru=['valve_cover', 'valve_cover_gasket'])
PAN_PTS = [(x, s * 88) for s in (1, -1) for x in (72, 0, -72)] + [(108, 36), (108, -36), (-104, 36), (-104, -36)]
for i, (x, y) in enumerate(PAN_PTS):
    Fst('oil_pan', i + 1, 'bolt', 6, 10, 16, (x, y, RAIL - 3), -Z, 9, 'oil_pump' if x > 98 else 'rear_main_seal' if x < -98 else 'block')
# ---- rotating parts
for c, x in enumerate(MAIN):
    for j, y in enumerate((35, -35)):
        Fst(f'main_cap_{c + 1}', j + 1, 'bolt', 10, 17, 70, (x, y, -40), -Z, 68, 'block')         # their heads end above the oil pan's flange
for c, x in enumerate(CYL):
    for j, y in enumerate((26.5, -26.5)):
        Fst(f'rod_cap_{c + 1}', j + 1, 'nut', 8, 14, 12, (x, y, THROW - 30), -Z, 42, f'piston_{c + 1}')
bolts('oil_pump', [(110, y, z) for y, z in ((30, 39), (-30, 39), (60, -4), (-60, -4), (64, -38), (-64, -38))], 6, 10, 28, X, 9, 'block')
bolts('rear_main_seal', [(-106, y, z) for y, z in ((0, 51), (45, 26), (-45, 26), (54, -32), (-50, -34))], 6, 10, 22, -X, 9, 'block')
A6 = np.radians(np.arange(6) * 60 + 30)
bolts('flywheel', [(-124, 24 * np.cos(a), 24 * np.sin(a)) for a in A6], 10, 17, 25, -X, 80, 'crankshaft', pitch=1.25)
bolts('clutch', [(-136.5, 93 * np.cos(a), 93 * np.sin(a)) for a in A6 - np.radians(30)], 8, 12, 16, -X, 20, 'flywheel')
# ---- valve gear and timing
for c, x in enumerate(CAMJ):
    for j, y in enumerate((22, -22)):
        Fst(f'cam_cap_{c + 1}', j + 1, 'bolt', 6, 10, 38, (x, y, CAMZ + 18), Z, 10, 'cylinder_head')
Fst('cam_pulley', 1, 'bolt', 10, 17, 36, (129, 0, CAMZ), X, 70, 'camshaft')
Fst('crank_pulley', 1, 'bolt', 14, 22, 45, (160, 0, 0), X, 100, 'crankshaft', thru=['crank_pulley', 'crank_sprocket'])
Fst('belt_tensioner', 1, 'bolt', 10, 17, 60, (141, *TENS), X, 45, 'block')
Fst('belt_tensioner', 2, 'bolt', 8, 13, 25, (106, 66, 108), X, 22, 'block')
COVER_PTS = [(106, -72, 262), (106, 72, 262), (106, 92, 90), (125, -53, 20), (125, 53, 20)]
for i, p in enumerate(COVER_PTS):
    Fst('timing_cover', i + 1, 'bolt', 5, 8, 18, p, X, 5, 'oil_pump' if p[0] > 120 else 'cylinder_head' if p[2] > 186 else 'block')
# ---- belt side
bolts('water_pump', [(108, PUMP[0] - 60 * np.cos(a), PUMP[1] + 60 * np.sin(a)) for a in np.radians((95, 40, -20, -112))], 8, 13, 30, X, 22, 'block')
Fst('alternator', 1, 'bolt', 10, 17, 80, (120, *ALT_PIVOT), X, 45, 'cylinder_head')
Fst('alternator_strap', 1, 'bolt', 8, 13, 20, (110, *ALT_EAR), X, 22, 'alternator')
Fst('alternator_strap', 2, 'bolt', 8, 13, 26, (110, *STRAP_FIX), X, 20, 'cylinder_head')
bolts('thermostat_housing', [(-110, THERMO[0] + s * 36, THERMO[1]) for s in (1, -1)], 8, 13, 30, -X, 20, 'cylinder_head')
# ---- fuel and spark
bolts('distributor', [(-107, 34, 282), (-107, -34, 282)], 8, 13, 25, -X, 18, 'cylinder_head')
bolts('fuel_pump', [(FUELP[0] + 26, -78, FUELP[1]), (FUELP[0] - 26, -78, FUELP[1])], 8, 13, 25, -Y, 18, 'cylinder_head')
bolts('intake_manifold', [(x, -79, z) for x, z in ((0, 241), (53, 212), (-52, 212))], 8, 13, 30, -Y, 22, 'cylinder_head')
for i, (a, b) in enumerate(((27, 27), (-27, 27), (-27, -27), (27, -27))):
    Fst('carburetor', i + 1, 'nut', 8, 13, 8, (CARB[0] + a, CARB[1] + b, 277), Z, 16, 'intake_manifold')
for i, a in enumerate(np.radians((90, 210, 330))):
    Fst('air_box', i + 1, 'nut', 6, 10, 6, (CARB[0] + 40 * np.cos(a), CARB[1] + 40 * np.sin(a), 356), Z, 6, 'carburetor')
Fst('air_box_lid', 1, 'wingnut', 6, 0, 8, (CARB[0], CARB[1], 414), Z, 3, 'air_box', head='hand', typ='nut')
bolts('ignition_coil', [(x, COIL[1] - 28.6, 98) for x in (COIL[0] + 16, COIL[0] - 16)], 6, 10, 18, Y, 8, 'gearbox')
VAC_A, VAC_B = np.array([8.0, -180.0, 236.0]), np.array([-136.0, -76.0, 300.0])      # both nipples look left
for i, p in enumerate((VAC_A, VAC_B)):
    Fst('vacuum_hose', i + 1, 'clamp', 13, 0, 0, p - [0, 6, 0], Z, 2, None, head='slotted')
# ---- exhaust
EXB = [(83, 212), (32, 206), (-32, 206), (-83, 212)]
bolts('exhaust_manifold', [(x, 79, z) for x, z in EXB], 8, 13, 30, Y, 24, 'cylinder_head')
bolts('heat_shield', [(-52, 156, 180), (14, 156, 180), (-20, 156, 206)], 6, 10, 14, Y, 8, 'exhaust_manifold')
# ---- below
bolts('starter', [(-84, STARTER[0] - 13.5, STARTER[1] - 41.8), (-84, STARTER[0] + 13.5, STARTER[1] + 41.8)], 10, 17, 32, X, 40, 'gearbox')
MZ = -14.0                                          # bolts of the engine mounts
bolts('engine_mount_1', [(x, 102, MZ) for x in (46, 84)], 10, 17, 32, Y, 45, 'block')
bolts('engine_mount_2', [(x, -102, MZ) for x in (-6, 46)], 10, 17, 32, -Y, 45, 'block')
FOOT = np.array([20.0, 170.0, -30.0])               # what the two mounts stand on, right side
for i, s in ((1, 1), (2, -1)):
    Fst(f'engine_mount_{i}', 3, 'nut', 10, 17, 10, FOOT * [1, s, 1] + [0, 0, 14], Z, 34, None)
# ---- gearbox with final drive
GBX = [(45, 123), (-45, 123), (118, 57), (120, -52), (-118, -48)]
bolts('gearbox', [(-112, y, z) for y, z in GBX], 10, 17, 40, -X, 45, 'block')
OUTPUT = (0.0, -54.4)                               # second shaft
FINAL = np.array([-380.0, 0.0, -30.0])               # middle of the final drive
FLANGE = 100.0                                      # its drive flanges, both sides
XE = -646.0                                         # end of the case
RODY = (43.0, -64.0)                                # shift rail
CASE_C = [((0, 0), 48), (OUTPUT, 49.6), (RODY, 15)]
GBC = [(38, 40), (-38, 40), (58, -14), (-52, -20), (58, -88), (-46, -84)]
bolts('gearbox_cover', [(XE - 10, y, z) for y, z in GBC], 8, 13, 26, -X, 22, 'gearbox')
CABLE = (80.0, 130.0)
Fst('clutch_cable', 1, 'nut', 8, 13, 8, (-146.6, *CABLE), X, 6, None)
Fst('clutch_cable', 2, 'nut', 12, 19, 7, (-243, *CABLE), X, 15, None)
bolts('engine_mount_3', [(x, 0, -110) for x in (-598, -636)], 10, 17, 22, -Z, 45, 'gearbox')
# ---- parts that are their own fastener
FRAME = {}
for c in range(2):
    p = PLUG_TIP + [PLUGX[c], 0, 0] + PLUG_D * PLUG_SEAT
    Fst(f'spark_plug_{c + 1}', 0, 'plug', 14, 21, 19, p, PLUG_D, 25, 'cylinder_head', typ='plug', own=True, pitch=1.25)
    FRAME[f'spark_plug_{c + 1}'] = (np.stack([X, np.cross(PLUG_D, X), PLUG_D]), p)
    FRAME[f'piston_{c + 1}'] = (np.eye(3), np.array([CYL[c], 0, THROW + ROD]))
Fst('oil_filter', 0, 'filter', 18, 0, 14, (FILTER[0], 90, FILTER[1]), Y, 14, 'block', typ='filter', head='hand', own=True)
Fst('drain_plug', 0, 'plug', 14, 19, 14, (20, -84.5, -118), (0, -.94, -.342), 35, 'oil_pan', typ='plug', own=True)
Fst('oil_cap', 0, 'cap', 40, 0, 10, (-40, 0, 358), Z, 2, 'valve_cover', typ='plug', head='hand', own=True)

# ---- the camshaft: the second cylinder is half a turn behind the first
LIFT, HALF_, BASE, SHIM = 7.0, 74.0, 17.0, .2
NOSE = [(55 if e else -55) - 180 * (i // 2) for i, e in enumerate(EXH)]
TWIN = {n + '_2': (n + '_1', np.eye(3), np.array([CYL[1] - CYL[0] if n == 'rod_cap' else PLUGX[1] - PLUGX[0], 0, 0])) for n in ('rod_cap', 'spark_plug')}

# ---- what the game file is allowed to weigh, and how it is colored -------------------------------------------------------------------
LIGHT = True
STEPS = dict(distributor=.7, alternator=.68, clutch=.6, water_pump=.74, thermostat=.74, belt_tensioner=.74, fuel_pump=.68, synchro_set=.46, starter=.8, vacuum_hose=.8, ignition_coil=.74, crankshaft=.7, camshaft=.76, flywheel=.66,
             gearbox=.76, gearbox_cover=.8, rear_main_seal=.6, oil_pump=.66, ignition_leads=.76, pistons=.74, carburetor=.84, crank_pulley=.84, air_cleaner=.86, valve_gear=.84, head_gasket=.7)
WANT = dict(synchro_set=4100, cylinder_head=9000, block=11000, carburetor=4200, exhaust_manifold=5200, gearbox=13000, valve_cover=6000, intake_manifold=4200, crankshaft=5200, gearbox_cover=3800, water_pump=3000, oil_pan=3600, alternator=3600,
            timing_cover=2800, distributor=2000, engine_mount_1=1800, engine_mount_2=1800, starter=1900, oil_pump=2400, heat_shield=2200, rear_main_seal=1200, thermostat_housing=1700, fuel_pump=1400, engine_mount_3=900,
            main_cap_1=500, main_cap_2=460, main_cap_3=500, valve_cover_gasket=700, air_box=3000, clutch=2600)
GROUP = dict(cam_cap_=420)
CAST_ = ('alloy_cast', 'alloy_machined', 'cast_iron_painted', 'cast_iron', 'iron_machined', 'iron_raw')
_turned = lambda m: m not in CAST_
KEEP = dict(clutch=lambda m: m in ('spring_steel', 'friction', 'brass'), synchro_set=lambda m: m in ('steel_chrome', 'iron_machined'), water_pump=_turned, distributor=_turned, alternator=_turned, carburetor=_turned, fuel_pump=_turned, block=lambda m: m == 'steel_zinc',
            cylinder_head=lambda m: m in ('steel_zinc', 'steel_bare', 'brass'), oil_pump=_turned, intake_manifold=_turned, gearbox=lambda m: m in ('steel_bare', 'steel_zinc', 'rubber'))
EVEN = tuple(f'{a}_{i}' for a, k in (('piston', 2), ('tappet', 4), ('valve', 4), ('valve_spring', 4), ('rod_cap', 2), ('spark_plug', 2)) for i in range(1, k + 1)) + (
    'valve_seals', 'head_gasket', 'air_filter', 'air_box_lid', 'oil_filter', 'crank_pulley', 'vacuum_hose', 'fan_belt', 'timing_belt', 'dipstick', 'clutch_cable', 'ignition_leads', 'camshaft', 'cam_pulley',
    'crank_sprocket', 'belt_tensioner', 'flywheel', 'ignition_coil', 'oil_cap', 'thermostat', 'drain_plug', 'alternator_strap')


def _bores(c):
    """Walls of the cylinders: collapsing would make them oval."""
    out = np.zeros(len(c), bool)
    for x in CYL:
        r = np.hypot(c[..., 0] - x, c[..., 1])
        out |= ((r > 35.5) & (r < 37.5) & (c[..., 2] > 60)).all(1)
    return out


def _tappets(c):
    out = np.zeros(len(c), bool)
    for x in VX:
        out |= ((np.abs(np.hypot(c[..., 0] - x, c[..., 1]) - 14.05) < .3) & (c[..., 2] > 235)).all(1)
    return out


FIXED = dict(block=_bores, cylinder_head=_tappets)
RIMS = ('cylinder_head', 'block', 'gearbox', 'gearbox_cover', 'intake_manifold', 'exhaust_manifold', 'water_pump', 'starter', 'oil_pump', 'engine_mount_1', 'engine_mount_2', 'thermostat_housing', 'oil_pan', 'valve_cover',
        'main_cap_1', 'main_cap_2', 'main_cap_3', 'alternator', 'distributor', 'carburetor', 'fuel_pump')
# Outlines that keep points at equal distances, so they stay round: {part: ((which points, mm between two), ...)}
HOLD = {'gearbox': ((lambda v: (np.abs(v[:, 0] + 98) < .06) & (np.hypot(v[:, 1], v[:, 2]) > 95), 14),),
        'alternator': tuple((lambda v, x=x: (np.abs(v[:, 0] - (VBX + x)) < 1.2) & (np.abs(np.hypot(v[:, 1] - ALT[0], v[:, 2] - ALT[1]) - R_ALT) < .25), 10) for x in (-62, -37, -124, -102))}
COLOR = {'cast_iron_painted': (.085, .088, .084), 'steel_painted': (.012, .012, .013)}      # dark raw iron, black tin
TOTAL = 158400

FIT = {('crank_pulley', 'crankshaft'), ('crank_sprocket', 'crankshaft'), ('oil_pump', 'crankshaft'), ('clutch', 'flywheel'), ('fuel_pump', 'carburetor'), ('synchro_set', 'gearbox'), ('drain_plug', 'oil_pan'), ('air_box', 'carburetor'), ('vacuum_hose', 'distributor'), ('vacuum_hose', 'intake_manifold'),
       ('oil_cap', 'valve_cover'), ('fan_belt', 'water_pump'), ('fan_belt', 'crank_pulley'), ('fan_belt', 'alternator'), ('dipstick', 'block'), ('crankshaft', 'block'), ('camshaft', 'cylinder_head'), ('camshaft', 'distributor'),
       ('belt_tensioner', 'timing_belt'), ('timing_belt', 'cam_pulley'), ('timing_belt', 'crank_sprocket'), ('thermostat', 'cylinder_head'), ('ignition_leads', 'distributor'), ('ignition_leads', 'ignition_coil')} \
    | {(f'tappet_{i}', 'cylinder_head') for i in range(1, 5)} | {(f'valve_{i}', 'cylinder_head') for i in range(1, 5)} | {('ignition_leads', f'spark_plug_{i}') for i in (1, 2)}
