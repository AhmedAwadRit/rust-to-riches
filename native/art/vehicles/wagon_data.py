"""The 240 Wagon for the data file: what it is, and where its parts differ from the list in make_data.py."""
CAR = dict(name='Vollmer 240 Wagon', engine='i4', years=[1983, 1993], size=[1.70, 1.49, 4.76], colors=['#7c2f34', '#2f4a63', '#d8d3c4', '#53604a', '#a99a78'],
           mass=1290, com=[0, .50, .02], drive='rwd', lock_turns=2.0,
           open=(60, 82, 66, 64),                                                    # how far hood, hatch, front and rear doors open, degrees
           needles={'speed': [0, -256], 'temp': [0, -136], 'fuel': [0, -136]})       # degrees from the low to the high end of the scale
_W = dict(about='Four bolts and it is in your arms. 14 inches, 185/70 tire. Wear on the inside edge means somebody carried bricks.', kg=14.9, price=60)
PARTS = {'wheel_' + k: _W for k in ('fl', 'fr', 'rl', 'rr')}
def finish(D, part, fst): pass
