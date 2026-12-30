"""One table for the whole engine: where shafts, bores and every fastener are. Holes, bolts and i4.json all read it.

Millimeters, Blender axes: X along the crank (+ is the belt end), +Y front / exhaust, +Z up, 0 = crank center line, middle of the block.
72 x 68 mm: 1108 cc. Cylinder 1 is at the belt end. Firing order 1-3-4-2, shown with 1 and 4 at top dead center.
"""
import numpy as np

BORE, STROKE, THROW, ROD, CH = 72.0, 68.0, 34.0, 118.0, 32.0
CYL = [120.0, 40.0, -40.0, -120.0]
UPC = [True, False, False, True]                    # crank throw up?
MAIN = [163.0, 80.0, 0.0, -80.0, -163.0]
R_MAIN, R_PIN = 24.0, 20.0
DECK, RAIL, FACE = 184.5, -52.0, 178.0              # block top, block bottom, block ends (+-)
GAS = 1.5
HB = DECK + GAS                                     # head bottom
CAMZ = 300.0                                        # cam center and head top
CAMJ = [161.5, 0.0, -161.5]
VX = [137.5, 102.5, 57.5, 22.5, -22.5, -57.5, -102.5, -137.5]   # valve 1..8
EXH = [True, False, False, True, True, False, False, True]
PORTZ = 212.0
PLUGX = [110.0, 50.0, -50.0, -110.0]
PLUG_D = np.array([0, np.cos(np.radians(55)), np.sin(np.radians(55))])
PLUG_TIP = np.array([0, 24.0, 195.0])               # + x
PLUG_SEAT = 21.0                                    # along PLUG_D from the tip
BELTX, VBX = (200.0, 219.0), 238.0
N_CRANK, N_CAM, PITCH = 22, 44, 8.0
R_CS, R_CP = N_CRANK * PITCH / 2 / np.pi, N_CAM * PITCH / 2 / np.pi
PUMP = (95.0, 108.0)                                # water pump shaft (y, z)
ALT = (168.0, -5.0)
ALT_PIVOT = (112.0, -43.0)
STARTER = (-99.0, 65.5)
R_CPUL, R_PPUL, R_APUL = 62.0, 43.0, 32.0           # V-belt pitch radii
CARB = (0.0, -150.0)
FUELP = (-80.0, 282.0)
THERMO = (15.0, 225.0)
FILTER = (-115.0, 15.0)
OUTPUT = (-55.0, -40.0)                             # gearbox second shaft (y, z)
DIFF = (-150.0, -76.0)                              # far enough out that its drive flange clears the case
DIP0, DIP1 = np.array([143.0, -66.0, 40.0]), np.array([150.0, -90.0, 250.0])

X, Y, Z = np.eye(3)
F = []                                              # all fasteners


class Fst:
    """seat: point under the head. d: out of the hole. L: thread below the seat. into: tapped part. thru: parts it passes."""

    def __init__(s, part, i, kind, M, hexa, L, seat, d, torque, into, thru=None, pitch=None, head='hex', typ=None, own=False, tap=None):
        s.part, s.id, s.kind, s.M, s.hex, s.L = part, (f'{part}_{i}' if i else part), kind, M, hexa, L
        s.seat, s.d = np.asarray(seat, float), np.asarray(d, float)
        s.torque, s.into, s.thru, s.head = torque, into, thru if thru is not None else [part], head
        s.pitch = pitch or {5: .8, 6: 1.0, 8: 1.25, 10: 1.5, 12: 1.75, 14: 1.5, 18: 1.5}.get(M, 1.0)
        s.type, s.own = typ or kind, own            # own: the part itself is the fastener (spark plug, oil filter)
        s.tap = tap                                 # depth of the tapped hole measured from the seat
        F.append(s)

    @property
    def tip(s):
        return s.seat - s.d * s.L

    @property
    def mesh(s):
        return f'{s.kind}_m{s.M}_h{s.hex}_l{int(round(s.L))}'


def bolts(part, pts, *a, **k):
    for i, p in enumerate(pts):
        Fst(part, i + 1, 'bolt', *a[:3], p, *a[3:], **k)


# ---- block, head, pan
bolts('cylinder_head', [(x, y, 266) for x, y in ((0, 47), (0, -47), (80, -47), (80, 47), (-80, 47), (-80, -47), (160, 47), (160, -47), (-160, -47), (-160, 47))],
      10, 17, 110, Z, 95, 'block', thru=['cylinder_head', 'head_gasket'])
bolts('valve_cover', [(x, y, 311) for y in (57, -57) for x in (120, 40, -40, -120)], 6, 10, 22, Z, 9, 'cylinder_head', thru=['valve_cover', 'valve_cover_gasket'])
PAN_PTS = [(x, s * 88) for s in (1, -1) for x in (150, 75, 0, -75, -150)] + [(188, 36), (188, -36), (-184, 36), (-184, -36)]
for i, (x, y) in enumerate(PAN_PTS):
    Fst('oil_pan', i + 1, 'bolt', 6, 10, 16, (x, y, RAIL - 3), -Z, 9, 'oil_pump' if x > 178 else 'rear_main_seal' if x < -178 else 'block')
# ---- rotating parts
for c, x in enumerate(MAIN):
    for j, y in enumerate((35, -35)):
        Fst(f'main_cap_{c + 1}', j + 1, 'bolt', 10, 17, 70, (x, y, -42), -Z, 68, 'block')
for c, x in enumerate(CYL):
    for j, y in enumerate((26.5, -26.5)):
        Fst(f'rod_cap_{c + 1}', j + 1, 'nut', 8, 14, 12, (x, y, (THROW if UPC[c] else -THROW) - 30), -Z, 42, f'piston_{c + 1}')
bolts('oil_pump', [(190, y, z) for y, z in ((30, 39), (-30, 39), (60, -4), (-60, -4), (64, -38), (-64, -38))], 6, 10, 28, X, 9, 'block')
bolts('rear_main_seal', [(-186, y, z) for y, z in ((0, 51), (45, 26), (-45, 26), (54, -32), (-54, -32))], 6, 10, 22, -X, 9, 'block')
A6 = np.radians(np.arange(6) * 60 + 30)
bolts('flywheel', [(-204, 24 * np.cos(a), 24 * np.sin(a)) for a in A6], 10, 17, 25, -X, 80, 'crankshaft', pitch=1.25)
bolts('clutch', [(-216.5, 93 * np.cos(a), 93 * np.sin(a)) for a in A6 - np.radians(30)], 8, 12, 16, -X, 20, 'flywheel')
# ---- valve gear and timing
for c, x in enumerate(CAMJ):
    for j, y in enumerate((22, -22)):
        Fst(f'cam_cap_{c + 1}', j + 1, 'bolt', 6, 10, 38, (x, y, CAMZ + 18), Z, 10, 'cylinder_head')
Fst('cam_pulley', 1, 'bolt', 10, 17, 36, (209, 0, CAMZ), X, 70, 'camshaft')
Fst('crank_pulley', 1, 'bolt', 14, 22, 45, (240, 0, 0), X, 100, 'crankshaft', thru=['crank_pulley', 'crank_sprocket'])
R_ROLL = 24.0
TENS = [-60.0, 150.0]                               # roller center (y, z), presses the slack run in by 7 mm
Fst('belt_tensioner', 1, 'bolt', 10, 17, 60, (221, TENS[0], TENS[1]), X, 45, 'block')
Fst('belt_tensioner', 2, 'bolt', 8, 13, 25, (186, -66, 108), X, 22, 'block')
COVER_PTS = [(186, 72, 262), (186, -72, 262), (186, -92, 90), (205, 53, 20), (205, -53, 20)]
for i, p in enumerate(COVER_PTS):
    Fst('timing_cover', i + 1, 'bolt', 5, 8, 18, p, X, 5, 'oil_pump' if p[0] > 200 else 'cylinder_head' if p[2] > 186 else 'block')
# ---- outside
bolts('water_pump', [(188, PUMP[0] + 60 * np.cos(a), PUMP[1] + 60 * np.sin(a)) for a in np.radians((95, 40, -20, -112))], 8, 13, 30, X, 22, 'block')
Fst('alternator', 1, 'bolt', 10, 17, 84, (180, *ALT_PIVOT), X, 45, 'block')
_r = np.hypot(156 - ALT_PIVOT[0], 60 - ALT_PIVOT[1])
STRAP_A = np.radians([66.9, 81.0])
STRAP_R = _r
Fst('alternator_strap', 1, 'bolt', 8, 13, 20, (195, 156, 60), X, 22, 'alternator')
Fst('alternator_strap', 2, 'bolt', 8, 13, 30, (195, ALT_PIVOT[0] + _r * np.cos(STRAP_A[1]), ALT_PIVOT[1] + _r * np.sin(STRAP_A[1])), X, 22, 'block')
bolts('thermostat_housing', [(-190, THERMO[0] + 36, THERMO[1]), (-190, THERMO[0] - 36, THERMO[1])], 8, 13, 30, -X, 20, 'cylinder_head')
bolts('distributor', [(-187, 34, 282), (-187, -34, 282)], 8, 13, 25, -X, 18, 'cylinder_head')
bolts('fuel_pump', [(FUELP[0] + 26, -78, FUELP[1]), (FUELP[0] - 26, -78, FUELP[1])], 8, 13, 25, -Y, 18, 'cylinder_head')
bolts('intake_manifold', [(x, -79, z) for x, z in ((80, 241), (-80, 241), (28, 212), (-28, 212), (133, 212), (-133, 212))], 8, 13, 30, -Y, 22, 'cylinder_head')
bolts('exhaust_manifold', [(x, 79, z) for x, z in ((0, 235), (48, 206), (-48, 206), (112, 206), (-112, 206), (163, 212), (-163, 212))], 8, 13, 30, Y, 24, 'cylinder_head')
bolts('heat_shield', [(82, 150, 176), (-82, 150, 176), (0, 150, 196)], 6, 10, 14, Y, 8, 'exhaust_manifold')
for i, (a, b) in enumerate(((27, 27), (-27, 27), (-27, -27), (27, -27))):
    Fst('carburetor', i + 1, 'nut', 8, 13, 8, (CARB[0] + a, CARB[1] + b, 277), Z, 16, 'intake_manifold')
for i, a in enumerate(np.radians((90, 210, 330))):
    Fst('air_box', i + 1, 'nut', 6, 10, 6, (CARB[0] + 40 * np.cos(a), CARB[1] + 40 * np.sin(a), 356), Z, 6, 'carburetor')
Fst('air_box_lid', 1, 'wingnut', 6, 0, 8, (CARB[0], CARB[1], 414), Z, 3, 'air_box', head='hand', typ='nut')
for i, a in enumerate(np.radians((30, 150, 270))):
    Fst('air_box_lid', i + 2, 'clip', 0, 0, 0, (CARB[0] + 118 * np.cos(a), CARB[1] + 118 * np.sin(a), 396), (np.cos(a), np.sin(a), 0), 0, 'air_box', head='hand')
bolts('starter', [(-164, -123.4, 29), (-164, -74.6, 102)], 10, 17, 32, X, 40, 'gearbox')
VAC_A, VAC_B = np.array([-84.0, -150.0, 226.0]), np.array([-216.0, -76.0, 300.0])      # both nipples point to the rear, so the hose pulls straight off
for i, p in enumerate((VAC_A, VAC_B)):
    Fst('vacuum_hose', i + 1, 'clamp', 13, 0, 0, p - [0, 6, 0], Z, 2, None, head='slotted')
# ---- gearbox
GBX = [(45, 123), (-45, 123), (118, 57), (130, -18), (-130, -18)]
bolts('gearbox', [(-192, y, z) for y, z in GBX], 10, 17, 40, -X, 45, 'block')
CASE_C = [((0, 0), 60), (OUTPUT, 62)]               # case outline circles (y, z), outer radius
GBC = [(28, 60.5), (-28, 60.5), (66, 8), (47, -46), (-5, -92), (-68, -107), (-118, -66), (-106, 0)]
bolts('gearbox_cover', [(-466, y, z) for y, z in GBC], 8, 13, 28, -X, 22, 'gearbox')
Fst('clutch_cable', 1, 'nut', 8, 13, 8, (-225.9, 78, 132), X, 6, None)
Fst('clutch_cable', 2, 'nut', 12, 19, 7, (-323, 78, 132), X, 15, None)
bolts('engine_mount_1', [(x, -101, z) for x, z in ((110, 6), (158, 6), (134, -30))], 10, 17, 32, -Y, 50, 'block')
bolts('engine_mount_2', [(x, -20, 74) for x in (-335, -405)], 10, 17, 22, Z, 50, 'gearbox')
bolts('engine_mount_3', [(-345, -92, -106), (-395, -92, -106)], 10, 17, 22, -Z, 50, 'gearbox')
# ---- parts that are their own fastener
for c in range(4):
    Fst(f'spark_plug_{c + 1}', 0, 'plug', 14, 21, 19, PLUG_TIP + [PLUGX[c], 0, 0] + PLUG_D * PLUG_SEAT, PLUG_D, 25, 'cylinder_head', typ='plug', own=True, pitch=1.25)
Fst('oil_filter', 0, 'filter', 18, 0, 14, (FILTER[0], 90, FILTER[1]), Y, 14, 'block', typ='filter', head='hand', own=True)
Fst('drain_plug', 0, 'plug', 14, 19, 14, (-90, -84.5, -118), (0, -.94, -.342), 35, 'oil_pan', typ='plug', own=True)
Fst('oil_cap', 0, 'cap', 40, 0, 10, (100, 0, 358), Z, 2, 'valve_cover', typ='plug', head='hand', own=True)


# Outlines that keep points at equal distances through the thinning, so they stay round: {part: ((which points, mm between two), ...)}
_AT = np.array([f.seat[:2] for f in F if f.part == 'cylinder_head'])
HOLD = {'gearbox': ((lambda v: (np.abs(v[:, 0] + 178) < .06) & (np.hypot(v[:, 1], v[:, 2]) > 110), 15),),
        'alternator': tuple((lambda v, x=x: (np.abs(v[:, 0] - x) < 1.2) & (np.abs(np.hypot(v[:, 1] - ALT[0], v[:, 2] - ALT[1]) - 57.5) < .25), 10) for x in (97.5, 128.5, 169.5, 201.5)),
        'head_gasket': ((lambda v: np.linalg.norm(v[:, None, :2] - _AT, axis=2).min(1) < 6, 1),),
        'valve_cover_gasket': ((lambda v: np.hypot(v[:, 1], v[:, 2] - 300) < 21, 3),)}
