"""Writes native/mech/data/engines/v8.json. Same rules as data.py for the four; what the two share is in datakit.py. Plain Python: python data_v8.py"""
import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import layout_v8 as L
from datakit import *

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../mech/data/engines/v8.json')
LEFT, RIGHT = (0, 1, 0), (0, -1, 0)
BOX = 'gearbox'
SIDES = (('l', 'left', 1), ('r', 'right', -1))
up_ = lambda s: L.way((0, 0, 1), s)                 # out of the bores of that bank
out_ = lambda s: L.way((0, 1, 0), s)                # away from its exhaust side
PUSH = np.array([0, L.PUSH1[0] - L.PUSH0[0], L.PUSH1[1] - L.PUSH0[1]]); PUSH /= np.linalg.norm(PUSH)
side = lambda c: SIDES[0] if c <= 4 else SIDES[1]
of = lambda s, *q: [f'{x}_{s}' for x in q]
NAMES = {'air_box_lid_1': 'Air cleaner wing nut', 'alternator_1': 'Alternator pivot bolt', 'alternator_strap_1': 'Belt adjuster bolt', 'alternator_strap_2': 'Strap bolt',
         'clutch_cable_1': 'Cable adjuster nut', 'clutch_cable_2': 'Cable bracket nut', 'crank_pulley_1': 'Crank bolt', 'distributor_1': 'Distributor clamp bolt',
         'oil_cap': 'Oil filler cap', 'breather': 'Breather cap', 'drain_plug': 'Sump plug'} | {f'cam_pulley_{i}': 'Cam bolt' for i in (1, 2, 3)}
part = (book := Book(L, NAMES)).part

# ---- breathing and fuel
part('air_box_lid', 'Air cleaner lid', 'One wing nut. The last easy thing on this engine.', 'fuel', .8, 26, UP, 60, holds=['air_filter'], shows=['airFilter'])
part('air_filter', 'Air filter', 'Thirty-five centimeters across, and it still wants more.', 'fuel', .4, 19, UP, 90, by=['air_box_lid'], shows=['airFilter'], cures=['airFilter'], wear=True)
part('air_box', 'Air cleaner housing', 'Lifts straight off. Whatever falls into the carburetor now stays yours.', 'fuel', 1.4, 44, UP, 110, by=['air_filter'])
part('fuel_line', 'Fuel line', 'Pump at the bottom, thirst at the top.', 'fuel', .2, 14, BELT, 45, by=['air_box'])
part('vacuum_hose', 'Vacuum hose', 'Tells the distributor how hard the engine is working. When it splits, it tells lies.', 'fuel', .1, 12, LEFT, 22, by=['air_box'], shows=['vacuumLeak'],
     cures=['vacuumLeak'], wear=True)
part('fuel_pump', 'Fuel pump', 'One small lever feeding eight open mouths.', 'fuel', .6, 38, RIGHT, 90, by=['fuel_line'], where='under')
part('carburetor', 'Carburetor', 'Four barrels. Two for driving, two for telling people about it.', 'fuel', 4.1, 380, UP, 70, by=['air_box', 'fuel_line', 'vacuum_hose'], on='intake_manifold',
     shows=['fuelling'], cures=['fuelling'], loose='vacuumLeak')
part('intake_manifold', 'Intake manifold', 'Eight runners and the roof of the valley. Nothing gets to the lifters without a ticket from it.', 'fuel', 8.2, 170, UP, 130,
     by=['air_box', 'fuel_line', 'vacuum_hose', 'distributor', 'ignition_leads', 'ignition_leads_l'], loose='vacuumLeak', wet='coolant')
# ---- ignition
part('ignition_leads', 'Ignition leads, right', 'Four for the right bank and the fat one from the coil. Every one looks like the right one.', 'ignition', .4, 21, RIGHT, 42, wear=True)
part('ignition_leads_l', 'Ignition leads, left', 'Four more. Mix them up once and the car will tell the whole street.', 'ignition', .35, 17, LEFT, 42, wear=True)
for c in range(1, 9):
    k, _, s = side(c)
    part(f'spark_plug_{c}', f'Spark plug {c}', 'A small lightning factory. This engine runs eight of them.', 'ignition', .05, 4, L.way(L.PLUG_L, s), 95, by=['ignition_leads_l' if s > 0 else 'ignition_leads'], on=f'cylinder_head_{k}',
         shows=['plugs'], cures=['plugs'], wear=True)
part('distributor', 'Distributor', 'Deals the spark to eight cylinders. One, five, four, two, and so on, if you marked it.', 'ignition', 1.8, 110, UP, 150, by=['ignition_leads', 'ignition_leads_l', 'vacuum_hose'], loose='plugs')
part('ignition_coil', 'Ignition coil', 'Twelve volts in, twenty thousand out. The bill is somewhere in the middle.', 'ignition', .8, 32, UP, 60, by=['ignition_leads', 'air_box'], on='intake_manifold', loose='plugs')
# ---- top end
part('oil_cap', 'Oil filler cap', 'Look at the inside. It cannot lie.', 'engine', .06, 6, up_(1), 40, on='valve_cover_l', shows=['headGasket'])
part('breather', 'Crankcase breather', 'Lets the engine sigh.', 'engine', .08, 9, up_(-1), 40, on='valve_cover_r')
for k, w, s in SIDES:
    part(f'valve_cover_{k}', f'Valve cover, {w}', 'Four bolts along half a meter of thin steel. That is why it leaks.', 'engine', 1.6, 42, up_(s), 90, by=['ignition_leads_l' if s > 0 else 'ignition_leads'],
         holds=[f'valve_cover_gasket_{k}'], shows=['tappets'])
for k, w, s in SIDES:
    part(f'valve_cover_gasket_{k}', f'Valve cover gasket, {w}', 'Cork and rubber, squashed since the day it left the factory.', 'engine', .06, 16, up_(s), 80, on=f'cylinder_head_{k}', shows=['rockerGasket'],
         cures=['rockerGasket'], wear=True)
for k, w, s in SIDES:
    part(f'rocker_shaft_{k}', f'Rocker shaft, {w}', 'Eight little seesaws on one pipe.', 'engine', 2.4, 130, up_(s), 90, by=[f'valve_cover_gasket_{k}'], on=f'cylinder_head_{k}', shows=['tappets'], oily=True,
         loose='tappets')
for k, w, s in SIDES:
    part(f'pushrods_{k}', f'Pushrods, {w}', 'Eight hollow sticks between the camshaft and the news.', 'engine', .5, 48, L.way(PUSH, s), 260, by=[f'rocker_shaft_{k}'], oily=True)
for c in range(1, 9):
    k, _, s = side(c)
    part(f'tappet_{c}', f'Lifters, cylinder {c}', 'A pair on a link. They ride the camshaft and complain about it.', 'engine', .2, 18, up_(s), 60, by=['intake_manifold', f'pushrods_{k}'],
         shows=['tappets'], cures=['tappets'], wear=True, oily=True)
for c in range(1, 9):
    k, _, s = side(c)
    part(f'valve_spring_{c}', f'Valve springs, cylinder {c}', 'Two springs, two caps, four small keepers that want to leave.', 'engine', .3, 14, up_(s), 70, by=[f'rocker_shaft_{k}'], on=f'cylinder_head_{k}')
for k, w, s in SIDES:
    part(f'valve_seals_{k}', f'Valve stem seals, {w}', 'Eight rubber hats. When they go hard, the car smokes in the morning.', 'engine', .04, 22, up_(s), 60,
         by=[f'valve_spring_{c}' for c in ((1, 2, 3, 4) if s > 0 else (5, 6, 7, 8))], on=f'cylinder_head_{k}', shows=['valveSeals'], cures=['valveSeals'], wear=True)
for c in range(1, 9):
    k, _, s = side(c)
    burnt = ['burntValve'] if c == 5 else []
    part(f'valve_{c}', f'Valves, cylinder {c}', 'One lets the good stuff in, one glows red and lets it out.', 'engine', .26, 58, -up_(s), 130, by=[f'cylinder_head_{k}', f'valve_spring_{c}'], on=f'cylinder_head_{k}',
         shows=burnt, cures=burnt)
for k, w, s in SIDES:
    part(f'cylinder_head_{k}', f'Cylinder head, {w}', 'Iron, and it knows it. Ten bolts, from the middle outward, twice.', 'engine', 21.5, 410, up_(s), 150,
         by=[f'valve_cover_{k}', f'valve_cover_gasket_{k}', f'rocker_shaft_{k}', f'pushrods_{k}', 'intake_manifold', f'exhaust_manifold_{k}'] + (['alternator'] if s > 0 else []), holds=[f'head_gasket_{k}'],
         shows=['headGasket'] + (['burntValve'] if s < 0 else []), wet='coolant', loose='headGasket')
for k, w, s in SIDES:
    part(f'head_gasket_{k}', f'Head gasket, {w}', 'There are two. Guess which one it is.', 'engine', .2, 44, up_(s), 60, shows=['headGasket'], cures=['headGasket'], wear=True)
# ---- front
part('cooling_fan', 'Cooling fan', 'Six blades, no guard, no opinion about fingers.', 'cooling', 1.3, 36, BELT, 60, loose='waterPump')
part('fan_belt', 'Fan belt', 'Turns the alternator, the pump and the fan. Screams when it is unhappy.', 'engine', .16, 21, BELT, 45, by=['alternator_strap', 'cooling_fan'], shows=['belt'], cures=['belt'], wear=True)
part('crank_pulley', 'Crank pulley and damper', 'Two rings of iron with rubber between them, so the crankshaft can shiver in private.', 'engine', 5.2, 98, BELT, 90, by=['fan_belt'])
part('water_pump', 'Water pump', 'Two legs, one per bank. When the seal goes, it waters the road.', 'cooling', 4.6, 130, BELT, 70, by=['fan_belt', 'alternator_strap', 'cooling_fan'], shows=['waterPump'], cures=['waterPump'],
     wet='coolant', loose='waterPump')
part('timing_cover', 'Timing cover', 'Thin steel over the only two gears that must never argue.', 'engine', 1.1, 34, BELT, 70, by=['crank_pulley', 'water_pump'])
part('timing_chain', 'Timing chain', 'Lasts forever. Forever turned out to be a number.', 'engine', .6, 46, BELT, 60, by=['timing_cover', 'cam_pulley'], wear=True, loose='burntValve')
part('cam_pulley', 'Cam sprocket', 'Forty-two teeth and one dot that has to look at the other dot.', 'engine', 1.0, 40, BELT, 60, by=['timing_cover'], loose='burntValve')
part('crank_sprocket', 'Crank sprocket', 'Twenty-one teeth. Half of forty-two, and that is the whole secret.', 'engine', .4, 22, BELT, 100, by=['timing_chain'])
part('thermostat_housing', 'Thermostat housing', 'The bend where the top hose lives.', 'cooling', .5, 28, UP, 32, holds=['thermostat'], shows=['thermostat'], wet='coolant', loose='radiator', on='intake_manifold')
part('thermostat', 'Thermostat', 'Decides when the engine is warm enough. Holds grudges.', 'cooling', .08, 24, UP, 60, on='intake_manifold', shows=['thermostat'], cures=['thermostat'], wear=True)
part('alternator_strap', 'Alternator strap', 'A piece of flat steel that sets the belt tension.', 'electric', .2, 9, BELT, 30, by=['cooling_fan'], loose='belt')
part('alternator', 'Alternator', 'Turns gasoline into light.', 'electric', 4.9, 170, L.way((.0696, .4972, .865)), 110, by=['fan_belt', 'alternator_strap'], shows=['alternator'], cures=['alternator'], loose='belt')
part('starter', 'Starter motor', 'Has to turn five and a half liters from a standstill, and lets you hear it.', 'electric', 6.8, 160, BELT, 70, shows=['starter'], cures=['starter'], where='under', loose='starter')
# ---- exhaust
part('heat_shield', 'Heat shield', 'Keeps the manifold from cooking the wires. Rattles for attention.', 'exhaust', .5, 21, out_(-1), 70, shows=['heatShield', 'manifold'], cures=['heatShield'], optional=True, loose='heatShield')
for k, w, s in SIDES:
    leak = ['manifold'] if s < 0 else []
    part(f'exhaust_manifold_{k}', f'Exhaust manifold, {w}', 'Four pipes that meet in the middle and shout.', 'exhaust', 7.4, 120, out_(s), 90, by=['heat_shield'] if s < 0 else [], shows=leak, cures=leak, loose='manifold')
# ---- oil and the bottom end
part('dipstick', 'Dipstick', 'The cheapest instrument on the car, and the most honest.', 'engine', .06, 8, (L.DIP1 - L.DIP0) / np.linalg.norm(L.DIP1 - L.DIP0), 380)
part('oil_filter', 'Oil filter', 'Hand tight. Everybody says so, nobody believes it.', 'engine', .5, 9, LEFT, 60, where='under', wet='oil', wear=True)
part('drain_plug', 'Sump plug', 'Between you and five liters of warm oil.', 'engine', .06, 4, (0, .94, -.342), 50, on='oil_pan', where='under', wet='oil')
part('oil_pan', 'Oil pan', 'Five liters of oil and whatever fell off the bearings.', 'engine', 3.4, 78, DOWN, 170, shows=['bigEnd'], where='under', wet='oil')
part('oil_pump', 'Oil pump', 'Two gears in a box, hanging in their own soup.', 'engine', 2.1, 85, DOWN, 170, by=['oil_pan'], where='under', oily=True, loose='bigEnd')
for c in range(1, 9):
    pin, wrist, _ = L.rod(c - 1)
    part(f'rod_cap_{c}', f'Rod cap {c} and bearing', 'Half a bearing shell and two nuts between you and a hole in the block.', 'engine', .3, 38, (pin - wrist) / L.ROD, 4 if c in (4, 7) else 12, by=['oil_pan'], holds=[f'piston_{c}'],
         shows=['bigEnd'], cures=['bigEnd'], where='under', oily=True, loose='bigEnd', wear=True)
for c in range(1, 9):
    k, _, s = side(c)
    part(f'piston_{c}', f'Piston {c} and rod', 'The size of a coffee can, and about as subtle.', 'engine', 1.4, 105, up_(s), 300, by=[f'cylinder_head_{k}', f'head_gasket_{k}'], shows=['rings'], cures=['rings'], oily=True, loose='rings')
for c in range(1, 6):
    part(f'main_cap_{c}', f'Main cap {c}', 'Holds the crank down. Numbered, and proud of it.', 'engine', .9, 34, DOWN, 30, by=['oil_pan', 'rear_main_seal'] + (['oil_pump'] if c == 5 else []), holds=['crankshaft'], where='stand',
         oily=True, loose='bigEnd')
part('crankshaft', 'Crankshaft', 'Twenty-five kilos of iron with the counterweights of a church clock.', 'engine', 25.0, 520, DOWN, 170, by=['crank_sprocket', 'timing_chain', 'rear_main_seal', 'flywheel'] + names('rod_cap', 8), where='stand', oily=True)
part('cam_plate', 'Cam thrust plate', 'Two bolts and a washer with a title.', 'engine', .2, 12, BELT, 60, by=['cam_pulley', 'timing_chain'], holds=['camshaft'], oily=True, loose='tappets')
part('camshaft', 'Camshaft', 'Sixteen lobes. It decides what kind of car this is.', 'engine', 4.6, 210, BELT, 560, by=['distributor', 'fuel_pump'] + names('tappet', 8), where='stand', shows=['tappets'], oily=True)
part('rear_main_seal', 'Rear main seal', 'A fourteen-dollar ring behind eight hours of work.', 'engine', .5, 38, GEAR, 60, by=['flywheel', 'oil_pan'], shows=['rearMain'], cures=['rearMain'], where='under', wear=True, loose='rearMain', oily=True)
# ---- drivetrain
part('flywheel', 'Flywheel', 'Remembers the last stroke so the engine survives the next one.', 'drivetrain', 12.8, 190, GEAR, 80, by=['clutch'], shows=['rearMain'], where='under', oily=True, loose='clutch')
part('clutch', 'Clutch kit', 'Disc and pressure plate. The only part you can wear out with your left foot.', 'drivetrain', 7.6, 340, GEAR, 60, by=[BOX], shows=['clutch'], cures=['clutch'], where='under', wear=True, loose='clutch')
part('clutch_cable', 'Clutch cable', 'A steel string from your foot to the gearbox.', 'drivetrain', .3, 28, LEFT, 80, shows=['clutchCable'], cures=['clutchCable'], where='under', wear=True, loose='clutchCable')
part(BOX, 'Gearbox', 'Four gears forward. With this engine, two would do.', 'drivetrain', 41.0, 560, GEAR, 150, by=['starter', 'clutch_cable', 'engine_mount_3'], where='under', loose='clutch')
part('gearbox_cover', 'Gearbox tail housing', 'Behind it, everything is oily and expensive.', 'drivetrain', 5.2, 110, GEAR, 260, by=['engine_mount_3'], on=BOX, where='under', shows=['synchro'], oily=True, loose='synchro')
part('synchro_set', 'Gear cluster and synchros', 'Brass rings that make strangers match speed before they hold hands.', 'drivetrain', 13.5, 620, GEAR, 330, by=[BOX, 'gearbox_cover'], on=BOX, shows=['synchro'], cures=['synchro'],
     where='under', oily=True)
part('engine_mount_1', 'Engine mount, right', 'Rubber and steel, tired of each other.', 'chassis', 1.8, 36, DOWN, 90, where='under', loose='bushes')
part('engine_mount_2', 'Engine mount, left', 'This one lifts when you step on it. The other one gets squashed.', 'chassis', 1.8, 36, DOWN, 90, where='under', loose='bushes')
part('engine_mount_3', 'Gearbox mount', 'Takes the weight of the gearbox and none of the credit.', 'chassis', 1.1, 30, DOWN, 60, where='under', loose='bushes')
part('block', 'Engine block', 'Eighty kilos of iron. The one part you cannot lose behind the bench.', 'engine', 82.0, 480, DOWN, 220, where='stand',
     by=['crankshaft', 'camshaft', 'cam_plate', 'head_gasket_l', 'head_gasket_r', 'water_pump', 'oil_filter', 'dipstick', 'engine_mount_1', 'engine_mount_2', 'starter', BOX, 'timing_cover', 'fuel_pump'] + names('piston', 8))

if __name__ == '__main__':
    book.write(OUT, order=['cylinder_head_l', 'cylinder_head_r', 'intake_manifold'], ring=['flywheel', 'clutch'], id='v8', name='V8, sixteen valves', model='res://assets/engines/v8.glb',
               about='Eight cylinders, one camshaft in the valley, one carburetor with four barrels. Cast iron from end to end. Between five and seven liters, depending on who is selling.',
               hoist={'off': ['air_box', 'cooling_fan', 'clutch_cable', 'engine_mount_1', 'engine_mount_2', 'engine_mount_3']}, cure_any=['headGasket'])
