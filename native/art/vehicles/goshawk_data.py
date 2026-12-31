"""The Goshawk for the data file: what it is, and where its parts differ from the list in make_data.py."""
CAR = dict(name='Hobday Goshawk', engine='i6', years=[1967, 1975], size=[1.67, 1.22, 4.46], colors=['#5d6f79', '#8c1c20', '#1e3a2c', '#e4dcc6', '#23262b'],
           mass=1300, com=[0, .44, -.19], drive='rwd', lock_turns=1.6,
           open=(52, 62, 66),                                                        # hood, trunk, doors, degrees
           needles={'speed': [0, -189], 'rpm': [0, -252], 'fuel': [0, -120], 'temp': [0, -120]})          # the speed dial goes to 240 over 252 degrees, the game sends 180 for full
_W = dict(about='Four bolts and it is in your arms. Cast alloy, 15 inches, eight slots, 185/70 tire. The slots were meant to cool the brakes. The brakes had other plans.', kg=16.4, price=165)
_D = dict(about='268 mm of cast iron. It was enough on paper. Then somebody put an engine in the car.', kg=6.2, price=96)
PARTS = {**{'wheel_' + k: _W for k in ('fl', 'fr', 'rl', 'rr')}, **{'disc_' + k: _D for k in ('fl', 'fr')},
         **{'caliper_' + k: dict(kg=4.6, price=210) for k in ('fl', 'fr')}, **{'pads_' + k: dict(kg=1.1, price=38) for k in ('fl', 'fr')},
         'tank': dict(about='68 liters under the trunk floor, held by two straps. It is gone after one good road.', kg=10.5, price=210),
         'battery': dict(about='12 volts, 60 amp hours, 17 kilos. It has to turn six pistons as long as your hand.', kg=17.0, price=110),
         'radiator': dict(about='Tall, narrow, and older than most of the drivers behind it. A six this long makes a lot of heat, and this is where all of it goes.', kg=6.4, price=290),
         'fan': dict(about='A second fan, electric, behind the grille. The one on the engine turns only as fast as the engine does, which in traffic is not fast.'),
         'loom': dict(about='Every wire of the car in one arm of cloth tape. Behind the dash it ends in seven round holes, and at least one of them is dead.', price=560),
         'rack': dict(about='A bar with teeth and a small wheel on it, just ahead of the oil pan. Everything the long hood does starts here.', price=260),
         'propshaft': dict(price=240), 'axle_rear': dict(price=520), 'panhard': dict(price=44),
         'exhaust_front': dict(name='Front pipes', about='From the six ports down along the left side. The nuts have been hot and wet since they were new.', kg=5.2, price=120),
         'exhaust_mid': dict(price=110), 'exhaust_rear': dict(about='One plain pipe under the bumper. The last thing most people see of it.', price=160),
         'seat_l': dict(about='Seven flutes of oxblood leather. The outer roll is worn through, because everybody gets in there.', kg=18.5, price=420),
         'seat_r': dict(about='Seven flutes of oxblood leather, and a tear where a dog once rode along.', kg=18.5, price=420),
         'heater_core': dict(about='A small radiator behind the radio. In summer you cannot turn it off, in winter you cannot turn it on.', price=220),
         'seal_windshield': dict(about='Four meters of rubber round a very flat window. It leaks at the lower corners, onto your left foot.', price=80)}
def finish(D, part, fst):
    D['paint']['nodes'] += [n for n in ('body_floor',) if n not in D['paint']['nodes']]; D['hide_when']['far'] += ['trim_vent_*', 'cabin_ledge', 'mats', 'spare_clamp']; D['hide_when']['trunk_shut'] += ['tire_spare', 'spare_clamp']
