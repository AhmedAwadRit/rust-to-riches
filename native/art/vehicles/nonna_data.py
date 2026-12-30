"""The Nonna for the data file: engine, radiator and gearbox in the tail, trunk with tank, battery and spare wheel in the nose."""
CAR = dict(name='Fazzari Nonna', engine='i2', years=[1963, 1974], size=[1.38, 1.35, 3.10], colors=['#a9c6c2', '#e8dcb8', '#c9553d', '#6f8f5a', '#d9d5cc'],
           mass=520, com=[0, .43, .19], drive='rwd', lock_turns=1.6,
           open=(62, 88, 68),
           needles={'speed': [0, -384], 'temp': [0, -136], 'fuel': [0, -136]})          # one round dial, 0 to 120 km/h over 256 degrees; the game counts to 180
_W = dict(about='Four bolts and it is in your arms. Pressed steel, 12 inches, 135 R 12 tire. You could carry two.', kg=9.2, price=44)
_BOOT = {k: {'where': 'boot'} for k in ('battery', 'battery_clamp', 'battery_lead_neg', 'battery_lead_pos', 'fuse_box', 'tank')}
PARTS = {
    **{'wheel_' + k: _W for k in ('fl', 'fr', 'rl', 'rr')}, **_BOOT, 'driveshaft_fl': None, 'driveshaft_fr': None, 'beam': None, 'antiroll': None,
    **{'disc_' + k: dict(about='213 mm of cast iron. A lip at the edge means the middle has gone.', kg=2.9) for k in ('fl', 'fr')},
    **{'arm_' + k: dict(kg=2.3) for k in ('fl', 'fr')},
    **{'hub_' + k: dict(about='The driveshaft comes through the middle of it. Spin it: a good one says nothing.') for k in ('rl', 'rr')},
    'battery': dict(where='boot', about='12 volts, 32 amp hours, 11 kilos. It rides in the front, to give the front wheels something to do.', kg=11.0, price=62),
    'tank': dict(where='boot', about='22 liters in the front trunk, held by two straps. Your suitcase leans on it.', kg=5.2, price=90, slide=[0, 1, -.15], travel=.26, blocked_by=[]),
    'fuse_box': dict(where='boot', about='Six fuses on the back wall of the trunk, next to the picnic.', slide=[0, .3, -.95], travel=.10),
    'rack': dict(about='A bar with teeth and a small wheel on it, bolted behind the front crossmember. With this little weight on it, one finger is enough.', kg=4.8, slide=[0, -1, 0]),
    'radiator': dict(about='Stands on its side next to the engine and breathes through the louvers in the lid. Every leaf on the road ends up in it.', kg=3.1, price=110, slide=[.12, .45, .88], travel=.34),
    'fan': dict(about='A small electric motor with five blades. It pushes the hot air across the engine and out at the back.', kg=1.3, slide=[.10, .50, .86], travel=.30),
    'hose_top': dict(slide=[0, .6, .8]), 'hose_bottom': dict(where='bay', slide=[0, -.2, .98]),
    'coolant_tank': dict(slide=[0, .3, .95]),
    'loom': dict(about='Every wire of the car in one arm of black tape. There are not many, and all of them run the whole length of the car.', price=260, slide=[0, .4, .9]),
    'exhaust_front': dict(about='From the engine down and around into the silencer. The two nuts have been hot and wet for years.', kg=2.1),
    'exhaust_mid': dict(name='Silencer', about='Lies right behind the rear wheel, where the road throws everything.', kg=4.4, price=48, slide=[0, -.94, .34]),
    'exhaust_rear': dict(name='Tail pipe', about='As long as your arm. It gives the two cylinders their opinion.', kg=1.1, price=20, slide=[0, -.2, .98]),
    'seat_l': dict(kg=9.5, price=60), 'seat_r': dict(kg=9.5, price=60),
    'seal_windshield': dict(about='Three meters of rubber between you and the rain.', price=30),
    'heater_core': dict(about='Its hot water comes from the other end of the car. That explains the temperature.')}
def finish(D, part, fst):
    P = D['parts']; by = {p['id']: p for p in P}; bay = dict(where='bay')
    for k, nm, sx in (('rl', 'Rear left', -1), ('rr', 'Rear right', 1)):
        part('driveshaft_' + k, nm + ' driveshaft', 'Short, with two joints packed in grease. It goes straight from the gearbox to the wheel.', 'drivetrain', 4.1, 80, [sx, 0, 0], .16, 'under', [], ['hub_' + k])
        part('arm_' + k, nm + ' trailing arm', 'Leads the wheel up and down. When its bushings are soft, the back of the car steers too.', 'chassis', 5.6, 95, [0, -.94, -.34], .16, 'under', [fst(f'arm_{k}_{i+1}', 'bolt', 19, 62, 1.75, 78) for i in range(2)], ['driveshaft_' + k, 'spring_' + k, 'hub_' + k])
        by['shock_' + k].update(where='wheel', slide=[sx * .35, -.2, .92], blocked_by=['wheel_' + k], fasteners=[fst(f'shock_{k}_1', 'bolt', 17, 38, 1.5, 55, name='upper bolt'), fst(f'shock_{k}_2', 'bolt', 17, 38, 1.5, 55, name='lower bolt')])
        by['spring_' + k].update(about='Stands loose between arm and body once the shock absorber is off.', slide=[0, -.5, -.87])
    part('crossmember', 'Gearbox crossmember', 'Four bolts, and the nose of the gearbox lies on it. Put a jack under there first.', 'chassis', 2.6, 34, [0, -1, 0], .14, 'under', [fst(f'crossmember_{i+1}', 'bolt', 17, 30, 1.5, 55) for i in range(4)])
    part('tail_panel', 'Rear panel', 'The piece of body under the engine lid. Six bolts, and the engine can leave through the back door.', 'chassis', 3.4, 55, [0, .1, .99], .20, 'bay', [fst(f'tail_panel_{i+1}', 'bolt', 10, 16, 1.0, 8) for i in range(6)])
    D['engine_lid'], D['engine_out'], D['engine_ties'] = 'engine', 'back', ['crossmember', 'tail_panel']
    H = D['hinges']; D['hinges'] = {('engine' if k == 'hatch' else k): ({**v, 'node': 'hinge_engine'} if k == 'hatch' else v) for k, v in H.items()}
    n = D['paint']['nodes']; n[n.index('hinge_hatch')], n[n.index('hatch_inner')] = 'hinge_engine', 'engine_lid_inner'; n += ['part_tail_panel', 'tail_inner', 'body_floor', 'dashboard', 'hinge_glovebox', 'trim_pillars', 'trim_quarter', 'steering_column']
    h = D['hide_when']; del h['hatch_shut']; bolts = lambda *a: [f'bolt_{x}_*' for x in a]
    h['hood_shut'] = ['part_battery', 'part_battery_clamp', 'part_battery_lead_neg', 'part_battery_lead_pos', 'body_battery_tray', 'part_fuse_box', 'part_brake_servo', 'part_brake_reservoir', 'part_washer_bottle', 'part_horn', 'body_loom_front', 'part_wheel_spare', 'body_spare_clamp', 'hood_inner', 'hood_stay', 'hood_stay_clip', 'label_vin', *bolts('battery', 'brake_servo', 'fuse_box', 'strut', 'tank')]
    h['engine_shut'] = ['part_radiator', 'part_fan', 'part_hose_top', 'part_hose_bottom', 'part_hose_heater', 'part_coolant_tank', 'body_regulator', 'part_loom', 'body_engine_mounts', 'engine_lid_inner', 'engine_stay', *bolts('radiator', 'fan', 'hose', 'coolant_tank', 'loom')]
