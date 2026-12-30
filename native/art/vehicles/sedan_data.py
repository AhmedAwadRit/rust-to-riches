"""The 320 for the data file: what it is, and where its parts differ from the list in make_data.py."""
CAR = dict(name='Bremer 320', engine='i4', years=[1984, 1994], size=[1.64, 1.40, 4.36], colors=['#20262c', '#a8adb0', '#8d2a2a', '#28527a', '#e8e6de'],
           mass=1090, com=[0, .47, -.02], drive='rwd', lock_turns=1.9,
           open=(60, 72, 66, 64),                                                    # how far hood, trunk lid, front and rear doors open, degrees
           needles={'speed': [0, -288], 'temp': [0, -136], 'fuel': [0, -136]})       # degrees from the low to the high end of the scale
PARTS = {}
def finish(D, part, fst): pass
