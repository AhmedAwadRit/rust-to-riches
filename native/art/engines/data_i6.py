"""Writes native/mech/data/engines/i6.json, the straight six. Same rules as data.py for the four; what the engines share is in datakit.py. Plain Python: python data_i6.py"""
import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import layout_i6 as L
from datakit import *

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../mech/data/engines/i6.json')
LEFT, RIGHT = (0, 1, 0), (0, -1, 0)
unit = lambda *v: np.array(v, float) / np.linalg.norm(v)
BOX = 'gearbox'
NAMES = {'air_box_3': 'Intake hose clamp', 'alternator_1': 'Alternator pivot bolt', 'alternator_strap_1': 'Belt adjuster bolt', 'alternator_strap_2': 'Strap bolt', 'belt_tensioner_1': 'Tensioner bolt',
         'belt_tensioner_2': 'Tensioner guide bolt', 'cam_pulley_1': 'Cam bolt', 'clutch_cable_1': 'Cable adjuster nut', 'clutch_cable_2': 'Cable bracket nut', 'crank_pulley_1': 'Crank bolt',
         'distributor_1': 'Distributor clamp bolt', 'oil_cap': 'Oil filler cap', 'drain_plug': 'Sump plug'}
part = (book := Book(L, NAMES)).part

# ---- breathing and fuel
part('air_box_lid', 'Air cleaner lid', 'Three clips. One of them always lets go in your face.', 'fuel', .6, 28, UP, 60, holds=['air_filter'], shows=['airFilter'])
part('air_filter', 'Air filter', 'Six cylinders breathe through this. It should not be the color of a mouse.', 'fuel', .35, 22, UP, 190, by=['air_box_lid'], shows=['airFilter'], cures=['airFilter'], wear=True)
part('air_box', 'Air cleaner housing', 'A tin drum on a bracket. Everything on the right side starts with moving it.', 'fuel', 1.6, 52, unit(.3, 0, .95), 110, by=['air_filter'])
part('vacuum_hose', 'Vacuum hose', 'Whispers to the distributor how hard the engine is working. A split one lies.', 'fuel', .1, 12, RIGHT, 24, shows=['vacuumLeak'], cures=['vacuumLeak'], wear=True)
part('fuel_rail', 'Fuel rail', 'One pipe, six customers, and pressure in it even with the key in your pocket.', 'fuel', .9, 140, UP, 26, on='intake_manifold', loose='vacuumLeak')
for c in range(1, 7):
    part(f'injector_{c}', f'Fuel injector {c}', 'A tap that opens fifty times a second. The mechanic before you had never seen one and hit it.', 'fuel', .1, 46, UP, 48, by=['fuel_rail'], on='intake_manifold')
part('carburetor', 'Throttle and metering unit', 'Where a carburetor would sit on an honest car. This one does the math by itself, or used to.', 'fuel', 2.2, 420, BELT, 60, by=['air_box'], on='intake_manifold',
     shows=['fuelling'], cures=['fuelling'], loose='vacuumLeak')
part('intake_manifold', 'Intake manifold', 'Six long pipes, because somebody at the factory liked the sound.', 'fuel', 6.4, 210, unit(0, -.17, .985), 130, by=['air_box', 'vacuum_hose', 'ignition_leads', 'dipstick'], loose='vacuumLeak')
# ---- ignition
part('ignition_leads', 'Ignition leads', 'One, five, three, six, two, four. Say it out loud while you plug them in.', 'ignition', .6, 34, L.PLUG_D, 38, wear=True)
for c in range(1, 7):
    part(f'spark_plug_{c}', f'Spark plug {c}', 'You reach it past a runner, with two fingers and a prayer.', 'ignition', .05, 5, L.PLUG_D, 95, by=['ignition_leads'], on='cylinder_head', shows=['plugs'], cures=['plugs'], wear=True)
part('distributor', 'Distributor', 'Leans out of the block like a neighbor out of a window, and knows everything about timing.', 'ignition', 1.7, 125, L.DIST_A, 75, by=['ignition_leads', 'vacuum_hose'], loose='plugs')
part('ignition_coil', 'Ignition coil', 'Hums quietly. Bites once.', 'ignition', .8, 34, RIGHT, 60, by=['ignition_leads'], loose='plugs')
# ---- top end
part('oil_cap', 'Oil filler cap', 'Turn it over. Brown mayonnaise under there costs a head gasket.', 'engine', .06, 6, UP, 40, on='valve_cover', shows=['headGasket'])
part('valve_cover', 'Valve cover', 'Sixty centimeters of cast fins. Owners polish it. Owners do not look under it.', 'engine', 2.9, 86, UP, 90, by=['ignition_leads'], holds=['valve_cover_gasket'], shows=['tappets'])
part('valve_cover_gasket', 'Valve cover gasket', 'One long loop of rubber that has given up in one corner.', 'engine', .08, 26, UP, 80, on='cylinder_head', shows=['rockerGasket'], cures=['rockerGasket'], wear=True)
for c in range(1, 5):
    part(f'cam_cap_{c}', f'Cam cap {c}', 'Half a bearing for the camshaft. It belongs exactly here and nowhere else.', 'engine', .12, 18, UP, 40, by=['valve_cover_gasket'], holds=['camshaft'], on='cylinder_head', oily=True, loose='tappets')
part('camshaft', 'Camshaft', 'Twelve lobes on one long stick, right on top where you can admire them.', 'engine', 3.4, 190, UP, 70, by=['cam_pulley'], on='cylinder_head', shows=['tappets'], oily=True)
for c in range(1, 7):
    part(f'tappet_{c}', f'Lifters, cylinder {c}', 'Two steel cups. When they click, the car sounds like a typewriter.', 'engine', .1, 12, UP, 50, by=['camshaft'], on='cylinder_head', shows=['tappets'], cures=['tappets'], wear=True, oily=True)
for c in range(1, 7):
    part(f'valve_spring_{c}', f'Valve springs, cylinder {c}', 'Two springs with their caps and keepers. The keepers are the size of a lost afternoon.', 'engine', .14, 12, UP, 60, by=[f'tappet_{c}'], on='cylinder_head')
part('valve_seals', 'Valve stem seals', 'Twelve rubber hats. Blue smoke in the morning means they are bald.', 'engine', .05, 32, UP, 60, by=names('valve_spring', 6), on='cylinder_head', shows=['valveSeals'], cures=['valveSeals'], wear=True)
for c in range(1, 7):
    burnt = ['burntValve'] if c == 5 else []
    part(f'valve_{c}', f'Valves, cylinder {c}', 'A cool one and a hot one. The hot one is always the one with the hole in it.', 'engine', .16, 52, DOWN, 130, by=['cylinder_head', f'valve_spring_{c}'], on='cylinder_head', shows=burnt, cures=burnt)
part('cylinder_head', 'Cylinder head', 'Alloy, long as a loaf rack, and warped the first time somebody ignored the needle. Fourteen bolts, from the middle outward.', 'engine', 19.0, 560, UP, 150,
     by=['valve_cover', 'valve_cover_gasket', 'timing_belt', 'ignition_leads', 'intake_manifold', 'exhaust_manifold'], holds=['head_gasket'], shows=['headGasket', 'burntValve'], wet='coolant', loose='headGasket')
part('head_gasket', 'Head gasket', 'The thinnest part of this car and the reason most of them are for sale.', 'engine', .3, 58, UP, 60, shows=['headGasket'], cures=['headGasket'], wear=True)
# ---- belt side
part('cooling_fan', 'Cooling fan', 'Six blades at chin height.', 'cooling', 1.2, 38, BELT, 60, loose='waterPump')
part('fan_belt', 'Fan belt', 'One belt for the pump, the fan and the lights. It sings before it goes.', 'engine', .15, 22, BELT, 45, by=['alternator_strap', 'cooling_fan'], shows=['belt'], cures=['belt'], wear=True)
part('crank_pulley', 'Crank pulley and damper', 'A long crankshaft likes to twist. The rubber ring in here talks it out of it.', 'engine', 4.6, 110, BELT, 90, by=['fan_belt'])
part('water_pump', 'Water pump', 'Straddles the timing cover on two legs. If it weeps, the road gets the coolant and you get the bill.', 'cooling', 4.2, 145, BELT, 70, by=['fan_belt', 'alternator_strap', 'cooling_fan'], shows=['waterPump'],
     cures=['waterPump'], wet='coolant', loose='waterPump')
part('timing_cover', 'Timing cover', 'Black plastic over the one belt you do not want to meet broken.', 'engine', .7, 32, BELT, 70, by=['crank_pulley', 'water_pump'])
part('belt_tensioner', 'Belt tensioner', 'A roller on an arm. Too loose and the belt jumps, too tight and it whines.', 'engine', .4, 34, BELT, 60, by=['timing_cover'], loose='burntValve')
part('timing_belt', 'Timing belt', 'A hundred and twenty-two rubber teeth between twelve valves and six pistons.', 'engine', .24, 32, BELT, 60, by=['timing_cover', 'belt_tensioner', 'crank_pulley'], wear=True, loose='burntValve')
part('cam_pulley', 'Cam pulley', 'Line up its dot. Then line it up again.', 'engine', .8, 38, BELT, 60, by=['timing_belt'], on='camshaft', loose='burntValve')
part('crank_sprocket', 'Crank sprocket', 'Twenty-two teeth. Two turns of this make one of the other.', 'engine', .35, 22, BELT, 60, by=['timing_belt'])
part('thermostat_housing', 'Thermostat housing', 'Two bolts, a paper gasket, and a puddle.', 'cooling', .5, 30, BELT, 40, holds=['thermostat'], on='cylinder_head', shows=['thermostat'], wet='coolant', loose='radiator')
part('thermostat', 'Thermostat', 'A door with a wax lock. It either opens at eighty-eight degrees or takes the head gasket with it.', 'cooling', .08, 24, BELT, 60, on='cylinder_head', shows=['thermostat'], cures=['thermostat'], wear=True)
part('alternator_strap', 'Alternator strap', 'Bent flat steel with a slot in it. It sets the belt and nothing else.', 'electric', .2, 9, BELT, 30, loose='belt')
part('alternator', 'Alternator', 'Keeps the clock right and the battery polite.', 'electric', 4.9, 175, unit(0, .5, .87), 110, by=['fan_belt', 'alternator_strap'], shows=['alternator'], cures=['alternator'], loose='belt')
part('starter', 'Starter motor', 'Hides between the block and the frame, where only the short-armed can see it and only the long-armed can reach it.', 'electric', 5.9, 155, BELT, 70, shows=['starter'], cures=['starter'], where='under', loose='starter')
# ---- exhaust
part('heat_shield', 'Heat shield', 'Keeps the manifold from baking the paint. Three bolts, two of them rusted.', 'exhaust', .5, 24, LEFT, 70, shows=['heatShield', 'manifold'], cures=['heatShield'], optional=True, loose='heatShield')
part('exhaust_manifold', 'Exhaust manifold', 'Six ports into one pipe. A crack in it ticks like a cheap watch.', 'exhaust', 9.6, 165, unit(-.42, .91, 0), 90, by=['heat_shield'], shows=['manifold'], cures=['manifold'], loose='manifold')
# ---- oil and the bottom end
part('dipstick', 'Dipstick', 'Wipe, dip, look, sigh.', 'engine', .06, 8, (L.DIP1 - L.DIP0) / np.linalg.norm(L.DIP1 - L.DIP0), 480)
part('oil_filter', 'Oil filter', 'Sideways, so it empties itself down your sleeve.', 'engine', .5, 9, LEFT, 60, where='under', wet='oil', wear=True)
part('drain_plug', 'Sump plug', 'Six liters are waiting behind it.', 'engine', .06, 4, (0, .94, -.342), 50, on='oil_pan', where='under', wet='oil')
part('oil_pan', 'Oil pan', 'Deep at the front, flat at the back, dented where every jack in town has been.', 'engine', 3.6, 84, DOWN, 170, shows=['bigEnd'], where='under', wet='oil')
part('oil_pump', 'Oil pump', 'Sits on the nose of the crank with one long straw in the soup.', 'engine', 2.0, 92, BELT, 70, by=['crank_sprocket', 'timing_cover', 'oil_pan'], where='under', oily=True, loose='bigEnd')
for c in range(1, 7):
    pin, wrist = L.rod(c - 1)
    part(f'rod_cap_{c}', f'Rod cap {c} and bearing', 'Half a bearing and two nuts. If the oil glitters, start here.', 'engine', .26, 40, (pin - wrist) / L.ROD, 12, by=['oil_pan'], holds=[f'piston_{c}'], shows=['bigEnd'], cures=['bigEnd'], where='under',
         oily=True, loose='bigEnd', wear=True)
for c in range(1, 7):
    part(f'piston_{c}', f'Piston {c} and rod', 'Goes up and down three thousand times a minute and has never seen the view.', 'engine', 1.0, 98, UP, 300, by=['cylinder_head', 'head_gasket'], shows=['rings'], cures=['rings'], oily=True, loose='rings')
for c in range(1, 8):
    part(f'main_cap_{c}', f'Main cap {c}', 'Seven of these hold the crank. That is why it runs so smoothly, and why it takes all day.', 'engine', .7, 32, DOWN, 30, by=['oil_pan', 'rear_main_seal'] + (['oil_pump'] if c == 1 else []), holds=['crankshaft'], where='stand', oily=True, loose='bigEnd')
part('crankshaft', 'Crankshaft', 'As long as your arm and twice as heavy as it looks. Do not stand it on its end.', 'engine', 24.0, 560, DOWN, 170, by=['oil_pump', 'rear_main_seal', 'flywheel'] + names('rod_cap', 6), where='stand', oily=True)
part('rear_main_seal', 'Rear main seal', 'A rubber lip that decides where you may park.', 'engine', .5, 38, GEAR, 60, by=['flywheel', 'oil_pan'], shows=['rearMain'], cures=['rearMain'], where='under', wear=True, loose='rearMain', oily=True)
# ---- drivetrain
part('flywheel', 'Flywheel', 'Twelve kilos of patience.', 'drivetrain', 11.6, 185, GEAR, 80, by=['clutch'], shows=['rearMain'], where='under', oily=True, loose='clutch')
part('clutch', 'Clutch kit', 'Disc and pressure plate. Lasts a hundred thousand kilometers, or one driving lesson.', 'drivetrain', 6.9, 330, GEAR, 60, by=[BOX], shows=['clutch'], cures=['clutch'], where='under', wear=True, loose='clutch')
part('clutch_cable', 'Clutch cable', 'A bicycle part doing a grown-up job.', 'drivetrain', .3, 28, LEFT, 80, shows=['clutchCable'], cures=['clutchCable'], where='under', wear=True, loose='clutchCable')
part(BOX, 'Gearbox', 'Four gears and one of them is reached by asking nicely.', 'drivetrain', 38.0, 590, GEAR, 150, by=['starter', 'clutch_cable', 'engine_mount_3'], where='under', loose='clutch')
part('gearbox_cover', 'Gearbox tail housing', 'Eight bolts to the smell of old gear oil.', 'drivetrain', 5.0, 115, GEAR, 260, by=['engine_mount_3'], on=BOX, where='under', shows=['synchro'], oily=True, loose='synchro')
part('synchro_set', 'Gear cluster and synchros', 'Crunches into second on every one of these ever built. The brochure called it character.', 'drivetrain', 12.8, 640, GEAR, 330, by=[BOX, 'gearbox_cover'], on=BOX, shows=['synchro'], cures=['synchro'],
     where='under', oily=True)
part('engine_mount_1', 'Engine mount, right', 'Rubber between the engine and your teeth.', 'chassis', 1.6, 36, DOWN, 90, where='under', loose='bushes')
part('engine_mount_2', 'Engine mount, left', 'The same rubber on the hot side, so it is older.', 'chassis', 1.6, 36, DOWN, 90, where='under', loose='bushes')
part('engine_mount_3', 'Gearbox mount', 'Carries the back half and never gets mentioned.', 'chassis', 1.1, 30, DOWN, 60, where='under', loose='bushes')
part('block', 'Engine block', 'Seventy kilos of iron with six round holes. Nobody walks off with it.', 'engine', 70.0, 460, DOWN, 220, where='stand',
     by=['crankshaft', 'head_gasket', 'water_pump', 'alternator', 'alternator_strap', 'oil_filter', 'oil_pump', 'dipstick', 'distributor', 'ignition_coil', 'engine_mount_1', 'engine_mount_2', 'starter', BOX, 'belt_tensioner', 'timing_cover'] + names('piston', 6))

if __name__ == '__main__':
    book.write(OUT, order=['cylinder_head'], ring=['flywheel', 'clutch'], id='i6', name='Straight six, twelve valves', model='res://assets/engines/i6.glb',
               about='Six cylinders in one long row under an overhead camshaft. Iron block, alloy head, fuel injection from the time when that was science fiction. 3.2 liters, as smooth as a good excuse.',
               hoist={'off': ['air_box', 'cooling_fan', 'clutch_cable', 'engine_mount_1', 'engine_mount_2', 'engine_mount_3']}, cure_any=[])
