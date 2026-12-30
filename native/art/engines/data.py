"""Writes native/mech/data/engines/i4.json: what every part is, how it comes off, what is in its way and what holds it.

Bolts, sizes and torques come from layout.py, so the file and the model cannot disagree. Directions below are Blender's (millimeters, +X belt end,
+Y front, +Z up); the file has Godot's. check.py proves the graph against the geometry: every part is slid out past everything that may still be there.
Plain Python with numpy, no Blender needed:  python data.py
"""
import json, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import layout as L

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../mech/data/engines/i4.json')
UP, DOWN, FRONT, REAR, BELT, GEAR = (0, 0, 1), (0, 0, -1), (0, 1, 0), (0, -1, 0), (1, 0, 0), (-1, 0, 0)
PLUG = tuple(L.PLUG_D)
DIP = tuple((L.DIP1 - L.DIP0) / np.linalg.norm(L.DIP1 - L.DIP0))
HEAD, BOX = 'cylinder_head', 'gearbox'
P = []


def part(i, name, about, sys_, kg, price, slide, travel, by=(), holds=(), on=None, shows=(), cures=(), where='bay', wear=False, **more):
    d = dict(id=i, name=name, about=about, sys=sys_, kg=kg, price=price, consumable=wear,
             slide=[round(float(x), 4) + 0.0 for x in (slide[0], slide[2], -slide[1])], travel=round(travel / 1000, 4),
             blocked_by=list(by), holds=list(holds), fasteners=[fastener(f) for f in L.F if f.part == i], shows=list(shows), cures=list(cures), where=where)
    if on:
        d['rides_on'] = on
    d.update(more)
    P.append(d)


NAMES = {'air_box_lid_1': 'Air cleaner wing nut', 'air_box_lid_2': 'Air cleaner clip', 'air_box_lid_3': 'Air cleaner clip', 'air_box_lid_4': 'Air cleaner clip',
         'alternator_1': 'Alternator pivot bolt', 'alternator_strap_1': 'Belt adjuster bolt', 'alternator_strap_2': 'Strap bolt', 'belt_tensioner_1': 'Tensioner pivot bolt',
         'belt_tensioner_2': 'Tensioner lock bolt', 'clutch_cable_1': 'Cable adjuster nut', 'clutch_cable_2': 'Cable bracket nut', 'crank_pulley_1': 'Crank bolt',
         'cam_pulley_1': 'Cam bolt', 'oil_cap': 'Oil filler cap', 'drain_plug': 'Sump plug'}


def fastener(f):
    head = 'hand' if f.head == 'hand' else f.head
    typ = {'cap': 'plug', 'wingnut': 'nut'}.get(f.type, f.type)
    size = f.hex if head == 'hex' else {'clamp': 7, 'clip': 0}.get(f.kind, 76 if f.type == 'filter' else f.M)
    d = dict(id=f.id, type=typ, head=head, size=size, thread=max(int(round(f.L)), 8), pitch=f.pitch, torque=f.torque or 1)
    if f.id in NAMES:
        d['name'] = NAMES[f.id]
    return d


def names(p, n):
    return [f'{p}_{i + 1}' for i in range(n)]


# ---- breathing and fuel
part('air_box_lid', 'Air cleaner lid', 'The biggest thing under the hood, and it weighs nothing.', 'fuel', .7, 22, UP, 60, holds=['air_filter'], shows=['airFilter'])
part('air_filter', 'Air filter', 'Lets the air in and keeps the road out.', 'fuel', .2, 14, UP, 90, by=['air_box_lid'], shows=['airFilter'], cures=['airFilter'], wear=True)
part('air_box', 'Air cleaner housing', 'A cake tin with a snorkel. Three nuts hide under the filter.', 'fuel', 1.1, 38, UP, 90, by=['air_filter'])
part('vacuum_hose', 'Vacuum hose', 'Tells the distributor how hard the engine is working. When it splits, it tells lies.', 'fuel', .1, 12, REAR, 45, by=['air_box'],
     shows=['vacuumLeak'], cures=['vacuumLeak'], wear=True)
part('fuel_pump', 'Fuel pump', 'A small lever, a rubber skin, and an eccentric on the camshaft that never lets it rest.', 'fuel', .5, 34, REAR, 90, by=['air_box', 'vacuum_hose'])
part('carburetor', 'Carburetor', 'Mixes fuel and air by trusting physics.', 'fuel', 2.4, 240, UP, 60, by=['air_box', 'fuel_pump'], on='intake_manifold',
     shows=['fuelling'], cures=['fuelling'], loose='vacuumLeak')
part('intake_manifold', 'Intake manifold', 'Four pipes that share one breath.', 'fuel', 2.8, 90, REAR, 70, by=['air_box', 'fuel_pump', 'vacuum_hose'], loose='vacuumLeak')
# ---- ignition
part('ignition_leads', 'Ignition leads', 'Twenty thousand volts, looking for a shortcut.', 'ignition', .4, 20, PLUG, 70, wear=True)
for c in range(4):
    part(f'spark_plug_{c + 1}', f'Spark plug {c + 1}', 'A small lightning factory.', 'ignition', .05, 4, PLUG, 95, by=['ignition_leads'], on=HEAD, shows=['plugs'], cures=['plugs'], wear=True)
part('distributor', 'Distributor', 'Deals the spark to four cylinders. In the right order, if you marked it.', 'ignition', 1.3, 85, GEAR, 60, by=['ignition_leads', 'vacuum_hose'], on=HEAD, loose='plugs')
# ---- top end
part('oil_cap', 'Oil filler cap', 'Look at the inside. It cannot lie.', 'engine', .06, 6, UP, 40, on='valve_cover', shows=['headGasket'])
part('valve_cover', 'Valve cover', 'Keeps the oil in and your fingers out.', 'engine', 1.9, 48, UP, 90, by=['air_box'], holds=['valve_cover_gasket'], shows=['tappets'])
part('valve_cover_gasket', 'Valve cover gasket', 'A strip of rubber with one job.', 'engine', .06, 22, UP, 80, on=HEAD, shows=['rockerGasket'], cures=['rockerGasket'], wear=True)
for c in range(3):
    part(f'cam_cap_{c + 1}', f'Cam cap {c + 1}', 'Numbered, because they only fit where they came from.', 'engine', .12, 16, UP, 70, by=['valve_cover_gasket'], holds=['camshaft'], on=HEAD,
         oily=True, loose='tappets')
part('camshaft', 'Camshaft', 'Eight lobes and one belt between it and disaster.', 'engine', 2.2, 120, UP, 90, by=['cam_pulley', 'distributor', 'fuel_pump'], on=HEAD, shows=['tappets'], oily=True)
for v in range(8):
    n = v + 1
    part(f'tappet_{n}', f'Lifter {n}', 'A steel cup that gets hit fifty times a second.', 'engine', .05, 5, UP, 60, by=['camshaft'], holds=[f'valve_spring_{n}'], on=HEAD, shows=['tappets'], cures=['tappets'], wear=True)
for v in range(8):
    n = v + 1
    part(f'valve_spring_{n}', f'Valve spring {n}', 'Closes the door behind every breath.', 'engine', .06, 6, UP, 70, by=[f'tappet_{n}'], on=HEAD)
part('valve_seals', 'Valve stem seals', 'Eight rubber hats. When they go hard, the car smokes in the morning.', 'engine', .04, 24, UP, 60, by=names('valve_spring', 8), on=HEAD,
     shows=['valveSeals'], cures=['valveSeals'], wear=True)
for v in range(8):
    n = v + 1
    kind = 'exhaust' if L.EXH[v] else 'intake'
    burnt = ['burntValve'] if n == 5 else []
    part(f'valve_{n}', f'{kind.capitalize()} valve {n}', 'Glows red at full throttle, and is expected to.' if L.EXH[v] else 'Lets the good stuff in.', 'engine', .07, 28 if L.EXH[v] else 22,
         DOWN, 120, by=[HEAD, f'valve_spring_{n}'], on=HEAD, shows=burnt, cures=burnt)
part(HEAD, 'Cylinder head', 'Where it all happens. Ten bolts, from the middle outward, twice.', 'engine', 11.5, 340, UP, 150,
     by=['valve_cover', 'valve_cover_gasket', 'timing_belt', 'fuel_pump', 'ignition_leads', 'intake_manifold', 'exhaust_manifold'], holds=['head_gasket'],
     shows=['headGasket', 'burntValve'], wet='coolant', loose='headGasket')
part('head_gasket', 'Head gasket', 'Two millimeters between fire, water and oil.', 'engine', .2, 38, UP, 60, by=[HEAD], shows=['headGasket'], cures=['headGasket'], wear=True)
# ---- timing side
part('fan_belt', 'Fan belt', 'Turns the alternator and the water pump. Screams when it is unhappy.', 'engine', .12, 18, BELT, 45, by=['alternator_strap'], shows=['belt'], cures=['belt'], wear=True)
part('crank_pulley', 'Crank pulley', 'Everything outside the engine starts here.', 'engine', 1.9, 44, BELT, 60, by=['fan_belt'])
part('timing_cover', 'Timing cover', 'A plastic lid on the most important belt you own.', 'engine', .5, 26, BELT, 60, by=['crank_pulley'])
part('belt_tensioner', 'Belt tensioner', 'One roller, one spring, no second chances.', 'engine', .35, 30, BELT, 50, by=['timing_cover'], loose='burntValve')
part('timing_belt', 'Timing belt', 'Nobody remembers when it was last changed.', 'engine', .18, 24, BELT, 60, by=['timing_cover', 'belt_tensioner', 'crank_pulley'], wear=True, loose='burntValve')
part('cam_pulley', 'Cam pulley', 'Forty-four teeth and one mark that matters.', 'engine', .8, 36, BELT, 50, by=['timing_belt'], on=HEAD, loose='burntValve')
part('crank_sprocket', 'Crank sprocket', 'Twenty-two teeth. Half of forty-four, and that is the whole secret.', 'engine', .3, 20, BELT, 60, by=['timing_belt'])
# ---- cooling and electrics
part('water_pump', 'Water pump', 'Pushes water in circles. When the seal goes, it pushes it onto the road.', 'cooling', 1.7, 110, BELT, 60, by=['fan_belt'], shows=['waterPump'], cures=['waterPump'], wet='coolant', loose='waterPump')
part('thermostat_housing', 'Thermostat housing', 'The bend where the top hose lives.', 'cooling', .35, 28, GEAR, 60, on=HEAD, holds=['thermostat'], shows=['thermostat'], wet='coolant', loose='radiator')
part('thermostat', 'Thermostat', 'Decides when the engine is warm enough. Holds grudges.', 'cooling', .08, 24, GEAR, 60, by=['thermostat_housing'], on=HEAD, shows=['thermostat'], cures=['thermostat'], wear=True)
part('alternator_strap', 'Alternator strap', 'A bent piece of steel that sets the belt tension.', 'electric', .15, 9, FRONT, 60, loose='belt')
part('alternator', 'Alternator', 'Turns gasoline into light.', 'electric', 4.6, 160, FRONT, 90, by=['fan_belt', 'alternator_strap'], shows=['alternator'], cures=['alternator'], loose='belt')
part('starter', 'Starter motor', 'Two seconds of work a day, and it still complains.', 'electric', 3.9, 130, BELT, 70, shows=['starter'], cures=['starter'], where='under', loose='starter')
# ---- exhaust side
part('heat_shield', 'Heat shield', 'Keeps the manifold from cooking its neighbors. Rattles for attention.', 'exhaust', .4, 18, FRONT, 70, shows=['heatShield', 'manifold'], cures=['heatShield'],
     optional=True, loose='heatShield')
part('exhaust_manifold', 'Exhaust manifold', 'Red hot, then cold, then red hot, for thirty years.', 'exhaust', 5.2, 95, FRONT, 80, by=['heat_shield'], shows=['manifold'], cures=['manifold'], loose='manifold')
# ---- oil and the bottom end
part('dipstick', 'Dipstick', 'The cheapest instrument on the car, and the most honest.', 'engine', .05, 7, DIP, 340)
part('oil_filter', 'Oil filter', 'Hand tight. Everybody says so, nobody believes it.', 'engine', .4, 8, FRONT, 60, where='under', wet='oil', wear=True)
part('drain_plug', 'Sump plug', 'Between you and four liters of warm oil.', 'engine', .06, 4, (0, -.94, -.342), 50, on='oil_pan', where='under', wet='oil')
part('oil_pan', 'Oil pan', 'Four liters of oil and whatever fell off the bearings.', 'engine', 2.3, 62, DOWN, 130, shows=['bigEnd'], where='under', wet='oil')
part('oil_pump', 'Oil pump', 'Rides on the crank and feeds everything above it.', 'engine', 1.5, 75, BELT, 60, by=['crank_sprocket', 'timing_cover', 'oil_pan'], where='under', oily=True, loose='bigEnd')
for c in range(4):
    part(f'rod_cap_{c + 1}', f'Rod cap {c + 1} and bearing', 'Half a bearing shell and two nuts between you and a hole in the block.', 'engine', .2, 45, DOWN, 50, by=['oil_pan'],
         holds=[f'piston_{c + 1}'], shows=['bigEnd'], cures=['bigEnd'], where='under', oily=True, loose='bigEnd', wear=True)
for c in range(4):
    part(f'piston_{c + 1}', f'Piston {c + 1} and rod', 'Goes up, goes down, sixty times a second.', 'engine', .75, 95, UP, 260, by=[HEAD, 'head_gasket'], shows=['rings'], cures=['rings'], oily=True, loose='rings')
for c in range(5):
    part(f'main_cap_{c + 1}', f'Main cap {c + 1}', 'Holds the crank down. Numbered, and proud of it.', 'engine', .45, 30, DOWN, 50, by=['oil_pan', 'rear_main_seal'], holds=['crankshaft'], where='stand', oily=True, loose='bigEnd')
part('crankshaft', 'Crankshaft', 'Eleven kilos of turned iron. Everything else is a consequence.', 'engine', 10.8, 380, DOWN, 160, by=['oil_pump', 'rear_main_seal', 'flywheel'] + names('rod_cap', 4), where='stand', oily=True)
part('rear_main_seal', 'Rear main seal', 'A twelve-dollar ring behind six hours of work.', 'engine', .4, 34, GEAR, 60, by=['flywheel', 'oil_pan'], shows=['rearMain'], cures=['rearMain'], where='under', wear=True, loose='rearMain', oily=True)
# ---- drivetrain
part('flywheel', 'Flywheel', 'Remembers the last stroke so the engine survives the next one.', 'drivetrain', 7.4, 140, GEAR, 70, by=['clutch'], shows=['rearMain'], where='under', oily=True, loose='clutch')
part('clutch', 'Clutch kit', 'Disc and pressure plate. The only part you can wear out with your left foot.', 'drivetrain', 4.1, 260, GEAR, 60, by=[BOX], shows=['clutch'], cures=['clutch'], where='under', wear=True, loose='clutch')
part('clutch_cable', 'Clutch cable', 'A steel string from your foot to the gearbox.', 'drivetrain', .3, 28, UP, 80, shows=['clutchCable'], cures=['clutchCable'], wear=True, loose='clutchCable')
part(BOX, 'Gearbox', 'Four gears forward, one back, and a fifth for optimists.', 'drivetrain', 24.0, 420, GEAR, 130, by=['starter', 'clutch_cable', 'engine_mount_2', 'engine_mount_3'], where='under', loose='clutch')
part('gearbox_cover', 'Gearbox end cover', 'Behind it, everything is oily and expensive.', 'drivetrain', 1.4, 40, GEAR, 70, on=BOX, where='under', shows=['synchro'], oily=True, loose='synchro')
part('synchro_set', 'Gear cluster and synchros', 'Brass rings that make strangers match speed before they hold hands.', 'drivetrain', 7.8, 480, GEAR, 300, by=[BOX, 'gearbox_cover'], on=BOX, shows=['synchro'],
     cures=['synchro'], where='under', oily=True)
part('engine_mount_1', 'Engine mount, right', 'Rubber and steel, tired of each other.', 'chassis', 1.2, 32, REAR, 60, loose='bushes')
part('engine_mount_2', 'Gearbox mount', 'Takes the weight of the gearbox and none of the credit.', 'chassis', .7, 26, UP, 70, by=['clutch_cable'], loose='bushes')
part('engine_mount_3', 'Torque rod', 'Stops the engine from climbing out when you drop the clutch.', 'chassis', 1.0, 24, DOWN, 60, where='under', loose='bushes')
part('block', 'Engine block', 'Iron. The one part you cannot lose behind the bench.', 'engine', 31.0, 300, DOWN, 200, where='stand',
     by=['crankshaft', 'head_gasket', 'water_pump', 'alternator', 'alternator_strap', 'oil_filter', 'oil_pump', 'dipstick', 'engine_mount_1', 'starter', BOX, 'belt_tensioner', 'timing_cover'] + names('piston', 4))


def write():
    d = dict(id='i4', name='Fazzari 1108 cc four', model='res://assets/engines/i4.glb',
             about='1108 cc, eight valves, one overhead camshaft on a belt, one carburetor. Fifty horsepower when it was new, and it has been old for a while.',
             hoist={'off': ['air_box', 'clutch_cable', 'engine_mount_1', 'engine_mount_2', 'engine_mount_3']}, cure_any=[], parts=P)
    for p in P:                                     # tightening order: the lists in layout.py are already in it
        n = len(p['fasteners'])
        if p['id'] == HEAD:
            p['order'] = [f['id'] for f in p['fasteners']]
        elif p['id'] in ('flywheel', 'clutch'):
            p['order'] = [p['fasteners'][k]['id'] for k in (0, 3, 1, 4, 2, 5)]
    ids = {p['id'] for p in P}
    for p in P:
        for k in ('blocked_by', 'holds'):
            assert set(p[k]) <= ids, (p['id'], k)
        for h in p['holds']:
            q = next(q for q in P if q['id'] == h)
            if p['id'] not in q['blocked_by']:
                q['blocked_by'].append(p['id'])
    left = {f.id for f in L.F} - {f['id'] for p in P for f in p['fasteners']}
    assert not left, left
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    s = json.dumps(d, ensure_ascii=False)
    # one part per line block: readable, and small changes give small diffs
    lines = ['{'] + [f' {json.dumps(k)}: {json.dumps(v, ensure_ascii=False)},' for k, v in d.items() if k != 'parts'] + [' "parts": [']
    for i, p in enumerate(P):
        f = p['fasteners']
        a = {k: v for k, v in p.items() if k != 'fasteners'}
        t = '  ' + json.dumps(a, ensure_ascii=False)[:-1] + ',\n   "fasteners": ['
        t += ('\n' + ',\n'.join('    ' + json.dumps(x, ensure_ascii=False) for x in f) + '\n   ]}') if f else ']}'
        lines.append(t + (',' if i < len(P) - 1 else ''))
    lines += [' ]', '}']
    open(OUT, 'w', encoding='utf8', newline='\n').write('\n'.join(lines) + '\n')
    assert json.loads(open(OUT, encoding='utf8').read()) == json.loads(s)
    print(len(P), 'parts,', sum(len(p['fasteners']) for p in P), 'fasteners')


if __name__ == '__main__':
    write()
