"""Which car is built: CAR=<name> in the environment, the Pico without it. Needs nothing from Blender, so the picture and data scripts use it too."""
import importlib, os
NAME = os.environ.get('CAR', 'pico')
CACHE = os.environ.get('CAR_CACHE') or os.path.join(os.environ.get('TEMP', '/tmp'), NAME + '_cache'); os.makedirs(CACHE, exist_ok=True)
own = lambda what: importlib.import_module(f'{NAME}_{what}')          # own('trim') is pico_trim or whatever the car's file is
# painted panels you see with everything shut. slim.mjs (RULES) and far.mjs (PAINT) have the same list as a pattern
OUTER = ('body_side', 'body_roof', 'body_ends', 'body_back', 'body_bed', 'fender_', 'hinge_hood', 'hinge_hatch', 'hinge_trunk', 'hinge_tailgate', 'hinge_engine', 'hinge_door', 'hinge_fuel', 'part_tail_panel')
