"""The 320 for the data file: what it is, and where its parts differ from the list in make_data.py."""
CAR = dict(name='Bremer 320', engine='i4', years=[1984, 1994], size=[1.64, 1.40, 4.36], colors=['#20262c', '#a8adb0', '#8d2a2a', '#28527a', '#e8e6de'],
           mass=1090, com=[0, .47, -.02], drive='rwd', lock_turns=1.9,
           open=(60, 72, 66, 64),                                                    # how far hood, trunk lid, front and rear doors open, degrees
           needles={'speed': [0, -230.4], 'temp': [0, -136], 'fuel': [0, -136]})       # degrees; the dial goes to 200, the game sends 180 for full
_W = dict(about='Four bolts and it is in your arms. Cast alloy, 14 inches, 185/65 tire. Curb marks tell you who parked it.', kg=14.6, price=85)
PARTS = {'wheel_' + k: _W for k in ('fl', 'fr', 'rl', 'rr')}
def finish(D, part, fst): pass
