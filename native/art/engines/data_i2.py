"""Writes native/mech/data/engines/i2.json, the small twin. Same rules as data.py for the four; what the engines share is in datakit.py. Plain Python: python data_i2.py"""
import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import layout_i2 as L
from datakit import *

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../mech/data/engines/i2.json')
RIGHT, LEFT = (0, 1, 0), (0, -1, 0)                 # as seen from the driver's seat: the belts look to the back of the car
unit = lambda *v: np.array(v, float) / np.linalg.norm(v)
DIP = unit(*(L.DIP1 - L.DIP0))
BOX, HEAD = 'gearbox', 'cylinder_head'
NAMES = {'air_box_lid_1': 'Wing nut', 'alternator_1': 'Alternator pivot bolt', 'alternator_strap_1': 'Belt adjuster bolt', 'alternator_strap_2': 'Strap bolt', 'belt_tensioner_1': 'Tensioner bolt',
         'belt_tensioner_2': 'Tensioner guide bolt', 'cam_pulley_1': 'Cam bolt', 'clutch_cable_1': 'Cable adjuster nut', 'clutch_cable_2': 'Cable bracket nut', 'crank_pulley_1': 'Crank bolt',
         'engine_mount_1_3': 'Rubber nut', 'engine_mount_2_3': 'Rubber nut', 'oil_cap': 'Oil filler cap', 'drain_plug': 'Sump plug'}
part = (book := Book(L, NAMES)).part

# ---- breathing and fuel
part('air_box_lid', 'Air cleaner lid', 'One wing nut. This is as easy as the car will ever be.', 'fuel', .35, 16, UP, 60, holds=['air_filter'], shows=['airFilter'])
part('air_filter', 'Air filter', 'The size of a doughnut, and usually about as greasy.', 'fuel', .12, 10, UP, 90, by=['air_box_lid'], shows=['airFilter'], cures=['airFilter'], wear=True)
part('air_box', 'Air cleaner housing', 'A cake tin for a small cake. Three nuts hide under the filter.', 'fuel', .7, 28, UP, 90, by=['air_filter'])
part('vacuum_hose', 'Vacuum hose', 'Half a meter of rubber that decides how the engine idles.', 'fuel', .08, 10, LEFT, 45, by=['air_box'], shows=['vacuumLeak'], cures=['vacuumLeak'], wear=True)
part('fuel_pump', 'Fuel pump', 'A lever, a rubber skin, and the camshaft poking it in the ribs all day.', 'fuel', .5, 34, LEFT, 90, by=['air_box', 'vacuum_hose'])
part('carburetor', 'Carburetor', 'One barrel, two cylinders, no hurry.', 'fuel', 1.9, 170, UP, 60, by=['air_box', 'fuel_pump'], on='intake_manifold', shows=['fuelling'], cures=['fuelling'], loose='vacuumLeak')
part('intake_manifold', 'Intake manifold', 'Two pipes that share one breath.', 'fuel', 1.6, 60, LEFT, 70, by=['air_box', 'fuel_pump', 'vacuum_hose'], loose='vacuumLeak')
# ---- ignition
part('ignition_leads', 'Ignition leads', 'Two of them. You can still get it wrong.', 'ignition', .2, 12, L.PLUG_D, 70, wear=True)
for c in (1, 2):
    part(f'spark_plug_{c}', f'Spark plug {c}', 'There are only two, so when one quits, half the engine goes home.', 'ignition', .05, 4, L.PLUG_D, 95, by=['ignition_leads'], on=HEAD, shows=['plugs'], cures=['plugs'], wear=True)
part('distributor', 'Distributor', 'Left, right, left, right. The easiest job in the building.', 'ignition', 1.2, 70, GEAR, 60, by=['ignition_leads', 'vacuum_hose'], on=HEAD, loose='plugs')
part('ignition_coil', 'Ignition coil', 'Bolted to the gearbox, where it can listen to everything.', 'ignition', .7, 30, RIGHT, 60, by=['ignition_leads'], loose='plugs')
# ---- top end
part('oil_cap', 'Oil filler cap', 'Under it is either oil or a confession.', 'engine', .06, 6, UP, 40, on='valve_cover', shows=['headGasket'])
part('valve_cover', 'Valve cover', 'No bigger than a lunch box. Four bolts.', 'engine', 1.1, 34, UP, 90, by=['air_box'], holds=['valve_cover_gasket'], shows=['tappets'])
part('valve_cover_gasket', 'Valve cover gasket', 'A rubber frame around a small picture of neglect.', 'engine', .04, 16, UP, 80, on=HEAD, shows=['rockerGasket'], cures=['rockerGasket'], wear=True)
for c in range(1, 4):
    part(f'cam_cap_{c}', f'Cam cap {c}', 'Numbered, for people who drop things.', 'engine', .12, 16, UP, 70, by=['valve_cover_gasket'], holds=['camshaft'], on=HEAD, oily=True, loose='tappets')
part('camshaft', 'Camshaft', 'Four lobes. You could learn their names.', 'engine', 1.3, 85, UP, 90, by=['cam_pulley', 'distributor', 'fuel_pump'], on=HEAD, shows=['tappets'], oily=True)
for v in range(1, 5):
    part(f'tappet_{v}', f'Lifter {v}', 'A steel cup that takes the hits so the valve does not have to.', 'engine', .05, 5, UP, 60, by=['camshaft'], holds=[f'valve_spring_{v}'], on=HEAD, shows=['tappets'], cures=['tappets'], wear=True)
for v in range(1, 5):
    part(f'valve_spring_{v}', f'Valve spring {v}', 'Holds the door shut. Stronger than it looks, and it looks strong.', 'engine', .06, 6, UP, 70, by=[f'tappet_{v}'], on=HEAD)
part('valve_seals', 'Valve stem seals', 'Four rubber hats. Blue smoke at the traffic light means they are gone.', 'engine', .02, 14, UP, 60, by=names('valve_spring', 4), on=HEAD, shows=['valveSeals'], cures=['valveSeals'], wear=True)
for v in range(1, 5):
    hot = L.EXH[v - 1]
    burnt = ['burntValve'] if v == 4 else []
    part(f'valve_{v}', f"{'Exhaust' if hot else 'Intake'} valve {v}", 'Lives in a flame and complains less than you do.' if hot else 'The cool one. It breathes in.', 'engine', .07, 28 if hot else 22, DOWN, 120,
         by=[HEAD, f'valve_spring_{v}'], on=HEAD, shows=burnt, cures=burnt)
part(HEAD, 'Cylinder head', 'You can lift it with one arm. Six bolts, the middle two first.', 'engine', 6.4, 220, UP, 150,
     by=['valve_cover', 'valve_cover_gasket', 'timing_belt', 'fuel_pump', 'ignition_leads', 'intake_manifold', 'exhaust_manifold', 'alternator', 'alternator_strap'], holds=['head_gasket'], shows=['headGasket', 'burntValve'], wet='coolant',
     loose='headGasket')
part('head_gasket', 'Head gasket', 'Two holes and a grudge. A hot summer and an empty radiator are all it needs.', 'engine', .12, 26, UP, 60, by=[HEAD], shows=['headGasket'], cures=['headGasket'], wear=True)
# ---- belt side
part('fan_belt', 'Fan belt', 'Turns the water pump and the alternator. When it snaps you have three minutes.', 'engine', .12, 18, BELT, 45, by=['alternator_strap'], shows=['belt'], cures=['belt'], wear=True)
part('crank_pulley', 'Crank pulley', 'The last thing on the car, right behind the bumper.', 'engine', 1.9, 44, BELT, 60, by=['fan_belt'])
part('timing_cover', 'Timing cover', 'Plastic. It keeps gravel away from the one belt that matters.', 'engine', .5, 26, BELT, 60, by=['crank_pulley'])
part('belt_tensioner', 'Belt tensioner', 'One roller, one bolt, one chance.', 'engine', .35, 30, BELT, 50, by=['timing_cover'], loose='burntValve')
part('timing_belt', 'Timing belt', 'Same belt as in the big one. It costs a tenth of the car.', 'engine', .18, 24, BELT, 60, by=['timing_cover', 'belt_tensioner', 'crank_pulley'], wear=True, loose='burntValve')
part('cam_pulley', 'Cam pulley', 'Forty-four teeth and a dot. Respect the dot.', 'engine', .8, 36, BELT, 50, by=['timing_belt'], on=HEAD, loose='burntValve')
part('crank_sprocket', 'Crank sprocket', 'Half as many teeth, twice as busy.', 'engine', .3, 20, BELT, 60, by=['timing_belt'])
part('water_pump', 'Water pump', 'Sends water all the way to the front of the car and hopes for its return.', 'cooling', 1.7, 95, BELT, 60, by=['fan_belt'], shows=['waterPump'], cures=['waterPump'], wet='coolant', loose='waterPump')
part('thermostat_housing', 'Thermostat housing', 'An elbow with two bolts, squeezed in above the clutch.', 'cooling', .35, 28, GEAR, 60, by=['vacuum_hose'], on=HEAD, holds=['thermostat'], shows=['thermostat'], wet='coolant', loose='radiator')
part('thermostat', 'Thermostat', 'A small brass doorman. Asleep in summer, stubborn in winter.', 'cooling', .08, 24, GEAR, 60, by=['thermostat_housing'], on=HEAD, shows=['thermostat'], cures=['thermostat'], wear=True)
part('alternator_strap', 'Alternator strap', 'Bent steel with a slot. Pull, tighten, regret, repeat.', 'electric', .15, 9, BELT, 40, loose='belt')
part('alternator', 'Alternator', 'Makes enough for the lights or the wipers. Choose.', 'electric', 3.8, 140, RIGHT, 90, by=['fan_belt', 'alternator_strap'], shows=['alternator'], cures=['alternator'], loose='belt')
part('starter', 'Starter motor', 'Lies on its side under the intake and wakes the whole street.', 'electric', 3.9, 130, BELT, 26, shows=['starter'], cures=['starter'], where='under', loose='starter')
# ---- exhaust
part('heat_shield', 'Heat shield', 'A bent sheet between a red pipe and a black bumper.', 'exhaust', .3, 16, RIGHT, 70, shows=['heatShield', 'manifold'], cures=['heatShield'], optional=True, loose='heatShield')
part('exhaust_manifold', 'Exhaust manifold', 'Two pipes meet, and the neighbors hear about it.', 'exhaust', 3.4, 70, RIGHT, 80, by=['heat_shield'], shows=['manifold'], cures=['manifold'], loose='manifold')
# ---- oil and the bottom end
part('dipstick', 'Dipstick', 'Two notches. The truth is somewhere below the lower one.', 'engine', .05, 7, DIP, 340)
part('oil_filter', 'Oil filter', 'Hangs out on the side like a thermos. Hand tight.', 'engine', .35, 7, RIGHT, 60, where='under', wet='oil', wear=True)
part('drain_plug', 'Sump plug', 'Between you and two and a half liters of warm oil.', 'engine', .06, 4, (0, -.94, -.342), 50, on='oil_pan', where='under', wet='oil')
part('oil_pan', 'Oil pan', 'Tin, black, and the first thing to meet a high curb.', 'engine', 1.5, 48, DOWN, 130, shows=['bigEnd'], where='under', wet='oil')
part('oil_pump', 'Oil pump', 'Sits on the crank and drinks through a straw.', 'engine', 1.4, 70, BELT, 60, by=['crank_sprocket', 'timing_cover', 'oil_pan'], where='under', oily=True, loose='bigEnd')
for c in (1, 2):
    part(f'rod_cap_{c}', f'Rod cap {c} and bearing', 'Two nuts and half a shell. If it knocks, it is one of these two.', 'engine', .2, 45, DOWN, 50, by=['oil_pan'], holds=[f'piston_{c}'], shows=['bigEnd'], cures=['bigEnd'], where='under', oily=True,
         loose='bigEnd', wear=True)
for c in (1, 2):
    part(f'piston_{c}', f'Piston {c} and rod', 'Goes up with its brother, comes down with its brother. That is what you feel in the seat.', 'engine', .75, 95, UP, 260, by=[HEAD, 'head_gasket'], shows=['rings'], cures=['rings'], oily=True, loose='rings')
for c in range(1, 4):
    part(f'main_cap_{c}', f'Main cap {c}', 'Three of these hold the crank. Three is not many.', 'engine', .45, 30, DOWN, 50, by=['oil_pan', 'rear_main_seal'] + (['oil_pump'] if c == 1 else []), holds=['crankshaft'], where='stand', oily=True, loose='bigEnd')
part('crankshaft', 'Crankshaft', 'Six kilos of iron with both elbows on the same side.', 'engine', 6.2, 240, DOWN, 160, by=['oil_pump', 'rear_main_seal', 'flywheel'] + names('rod_cap', 2), where='stand', oily=True)
part('rear_main_seal', 'Rear main seal', 'The oil on your driveway comes from here. So does the bill.', 'engine', .4, 34, GEAR, 60, by=['flywheel', 'oil_pan'], shows=['rearMain'], cures=['rearMain'], where='under', wear=True, loose='rearMain', oily=True)
# ---- drivetrain
part('flywheel', 'Flywheel', 'Heavier than it needs to be, so two cylinders can pretend to be four.', 'drivetrain', 7.4, 140, GEAR, 70, by=['clutch'], shows=['rearMain'], where='under', oily=True, loose='clutch')
part('clutch', 'Clutch kit', 'Disc and pressure plate. Somebody learned to drive on this one.', 'drivetrain', 4.1, 260, GEAR, 60, by=[BOX], shows=['clutch'], cures=['clutch'], where='under', wear=True, loose='clutch')
part('clutch_cable', 'Clutch cable', 'Runs the whole length of the car, and stretches the whole length of the car.', 'drivetrain', .3, 28, UP, 46, shows=['clutchCable'], cures=['clutchCable'], wear=True, loose='clutchCable')
part(BOX, 'Gearbox and final drive', 'Four gears and both back wheels hang on this. Second gear is a matter of opinion.', 'drivetrain', 27.0, 460, GEAR, 130, by=['starter', 'clutch_cable', 'ignition_coil', 'engine_mount_3'], where='under', loose='clutch')
part('gearbox_cover', 'Gearbox nose', 'Six bolts, and the shift rod comes with it.', 'drivetrain', 1.9, 50, GEAR, 70, on=BOX, where='under', by=['engine_mount_3'], shows=['synchro'], oily=True, loose='synchro')
part('synchro_set', 'Gear cluster and synchros', 'Small gears, small rings, normal-sized invoice.', 'drivetrain', 5.6, 420, GEAR, 300, by=[BOX, 'gearbox_cover'], on=BOX, shows=['synchro'], cures=['synchro'], where='under', oily=True)
part('engine_mount_1', 'Engine mount, right', 'Two cylinders shake for four. This is where the shaking stops, or used to.', 'chassis', 1.1, 32, RIGHT, 60, where='under', loose='bushes')
part('engine_mount_2', 'Engine mount, left', 'The same iron arm on the other side, with the same tired rubber.', 'chassis', 1.1, 32, LEFT, 60, where='under', loose='bushes')
part('engine_mount_3', 'Gearbox saddle', 'The front of the gearbox sits in this like a cat in a box.', 'chassis', .6, 22, DOWN, 60, where='under', loose='bushes')
part('block', 'Engine block', 'Eighteen kilos of iron with two holes. You could carry it home on the bus.', 'engine', 18.0, 220, DOWN, 200, where='stand',
     by=['crankshaft', 'head_gasket', 'water_pump', 'oil_filter', 'oil_pump', 'dipstick', 'engine_mount_1', 'engine_mount_2', 'starter', BOX, 'belt_tensioner', 'timing_cover', 'piston_1', 'piston_2'])

if __name__ == '__main__':
    book.write(OUT, order=[HEAD], ring=['flywheel', 'clutch'], id='i2', name='Parallel twin, 554 cc', model='res://assets/engines/i2.glb',
               about='554 cc, two cylinders, one overhead camshaft on a belt, one carburetor, water-cooled from the far end of the car. Twenty-three horsepower, most of them present.',
               hoist={'off': ['air_box', 'clutch_cable', 'engine_mount_1', 'engine_mount_2', 'engine_mount_3']}, cure_any=[])
