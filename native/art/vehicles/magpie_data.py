"""The Magpie for the data file: what it is, and where its parts differ from the list in make_data.py."""
CAR = dict(name='Hobday Magpie', engine='i4', years=[1966, 1979], size=[1.49, 1.21, 3.70], colors=['#1f4a36', '#b3272a', '#e6dfc8', '#2c4f7c', '#d79a2b'],
           mass=930, com=[0, .41, -.02], drive='rwd', lock_turns=1.55,
           open=(62, 62, 70),                                                        # hood, trunk, doors, degrees
           needles={'speed': [0, -252], 'rpm': [0, -252], 'fuel': [0, -120], 'temp': [0, -120]})
_W = dict(about='Four bolts and it is in your arms. Pressed steel, 13 inches, 155/80 tire. Narrow, and it lets you know early.', kg=12.4, price=52)
PARTS = {**{'wheel_' + k: _W for k in ('fl', 'fr', 'rl', 'rr')},
         'tank': dict(about='38 liters under the trunk floor, held by two straps. Keep it more than half full and you will never learn what is at the bottom.'),
         'battery': dict(about='12 volts, 44 amp hours, 13 kilos. It never quite trusts the wires it is tied to.'),
         'loom': dict(about='Every wire of the car in one arm of cloth tape. The insulation is older than the person who sold it to you.'),
         'seal_windshield': dict(about='Four meters of rubber between you and the rain. It has been losing for years.')}
def finish(D, part, fst):
    P = D['paint']['nodes']
    for n in ('body_roof', 'body_back'):
        if n in P: P.remove(n)          # an open car
    D['hide_when']['trunk_shut'] += ['tire_spare', 'spare_clamp']; D['hide_when']['far'] += ['trim_vent_*', 'top_up_frame', 'spare_clamp']
    D['soft_top'] = {'up': ['top_up', 'glass_door_l', 'glass_door_r'], 'down': ['top_down']}          # the first of each list is the roof itself
