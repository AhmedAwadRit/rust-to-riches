"""The Loaf for the data file: what it is, and where its parts differ from the list in make_data.py."""
CAR = dict(name='Kasai Loaf 1.1', engine='i4', years=[1988, 1999], size=[1.45, 1.86, 3.50], colors=['#eceae2', '#8fb7c4', '#d9d2a8', '#4b6f7f'],
           mass=860, com=[0, .53, -.16], drive='fwd', lock_turns=1.9,
           open=(58, 84, 68),
           needles={'speed': [0, -288], 'temp': [0, -136], 'fuel': [0, -136]})
_W = dict(about='Four bolts and it is in your arms. Pressed steel, 12 inches, 145/70 tire. Small, because the floor had to be low.', kg=10.6, price=48)
PARTS = {**{'wheel_' + k: _W for k in ('fl', 'fr', 'rl', 'rr')},
         'tank': dict(about='38 liters under the load floor, held by two straps.'),
         'battery': dict(about='12 volts, 44 amp hours, 13 kilos. It stands over the gearbox, because there was no room left anywhere else.'),
         'heater_core': dict(about='A small radiator behind the dashboard. It heats two people and tries to heat the rest of the bread box.'),
         'beam': dict(about='One piece of steel from wheel to wheel. It has carried more flour than it was asked to.')}
def finish(D, part, fst):
    """The sliding door and the bare bay are painted too, and the lid of the spare wheel shows through the windows, so it stays."""
    D['paint']['nodes'] += ['body_side_slide', 'body_bay', 'trunk_board']; D['hide_when']['hatch_shut'].remove('trunk_board'); D['hide_when']['hood_shut'].append('battery_console')
