"""The Pico for the data file: what it is, and where its parts differ from the list in make_data.py."""
CAR = dict(name='Fazzari Pico 1.1 S', engine='i4', years=[1986, 1996], size=[1.55, 1.41, 3.64], colors=['#c8443a', '#e9e4d6', '#3f7fae', '#e0b13a', '#5b8f6a'],
           mass=780, com=[0, .44, -.24], drive='fwd', lock_turns=1.7,
           open=(60, 80, 66),                                                        # how far hood, hatch and doors open, degrees
           needles={'speed': [0, -288], 'temp': [0, -136], 'fuel': [0, -136]})       # degrees from the low to the high end of the scale
PARTS = {}                       # part id -> fields that differ: {'tank': dict(about='55 liters under the trunk.', kg=9.0), 'antiroll': None}; None drops the part
def finish(D, part, fst): pass   # last changes: D is the whole file as a dictionary, part(...) adds a part
