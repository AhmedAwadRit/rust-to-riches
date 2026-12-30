"""The numbers (<car>_numbers.py), the surface with its lines (<car>_shape.py) and the fits (fit.py) of the car that is being built. Shared files say `from car import *`."""
from which import NAME, CACHE, own
from fit import UN, RM, DR, DRR, HD, HT, RF, FR, TUN, TW, Put
for _m in ('numbers', 'shape'): globals().update({k: v for k, v in vars(own(_m)).items() if not k.startswith('__')})
LAYOUT = getattr(own('numbers'), 'LAYOUT', 'fwd')          # common_<LAYOUT>.py builds the chassis and what hangs on the engine
DOORS, LID = getattr(own('numbers'), 'DOORS', 2), getattr(own('numbers'), 'LID', 'hatch')          # 4: rear doors too; 'trunk': a lid of its own and a fixed rear window
__all__ = [k for k in globals() if not k.startswith('__') and k != '_m']
