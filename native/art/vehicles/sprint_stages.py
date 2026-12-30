"""What only the Sprint GT has: a tail that stays where it is under the hatch, a low cabin."""
import __main__ as B
import bpy
from kit import *
import car as sh
own = sh.own; f_ = V(-1, 1, 1); L = lambda m: m.mirrored()
def drop(s, *names):
    for n in names: o = s.o.pop(n); s.world.pop(n); bpy.data.objects.remove(o)
def fresh(stage, s, opt):
    """A shared stage with pieces of this car in it: its store must also notice changes in this file."""
    c = B.cached; B.cached = lambda n, fn, *m: c(n, fn, *m, 'sprint_stages')
    try: stage(s, opt)
    finally: B.cached = c
def trim(s, opt):
    """The number plate and the names sit on the body, not on the hatch."""
    B.trim(s, opt); T = own('trim'); o = {}; o['pr'], o['prf'], o['Mr'] = T.plate_no(False, T.PLATES[1]); drop(s, 'plate_r', 'plate_frame_r'); s.add('plate_r', o['pr'], None, None, o['Mr']); s.add('plate_frame_r', MB().join(o['prf'])); s.add('tail_garnish', T.garnish())
STAGES = dict(trim=trim)
