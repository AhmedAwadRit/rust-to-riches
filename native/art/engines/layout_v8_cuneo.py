"""The V8 as the Cuneo wears it: everything as in layout_v8.py, but eight parts have another shape. All bolts stay where they are, so v8.json serves both.

The parts are built with v8_cuneo.py into a work folder of their own, next to copies of the V8's other parts, so check.py can try them against the whole engine.
"""
from layout_v8 import *
import layout_v8 as V8

ID, DATA = 'v8_cuneo', 'v8'                         # DATA: whose rules and dirt it uses
DRESS = ('air_box', 'air_box_lid', 'air_filter', 'valve_cover_l', 'valve_cover_r', 'gearbox', 'gearbox_cover', 'synchro_set')      # what goes into v8_cuneo.glb
FINAL, FLANGE = np.array([-470.0, 0.0, -40.0]), 130.0          # middle of the final drive; its flanges to both sides
TAILE = -742.0                                      # end of the tail housing
WANT = {**V8.WANT, 'gearbox': 8000, 'gearbox_cover': 3200, 'valve_cover_l': 2600}
STEPS = {**V8.STEPS, 'dress_gearbox': .8, 'dress_tail': .8}
