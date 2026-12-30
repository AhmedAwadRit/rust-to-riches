"""Puts the Quarry together: one body with a rear door on a frame with two live axles. Every stage here replaces the one of the same name in build.py."""
import sys
from kit import *
from car import *
B = sys.modules['__main__']; cached = B.cached
import view
view.VIEWS.update({'front': ((0, 8, 1.0), (0, 0, .98), -2.8), 'rear': ((0, -8, 1.0), (0, 0, .98), -2.8), 'right': ((8, -.05, 1.0), (0, -.05, 1.0), -4.6), 'left': ((-8, -.05, 1.0), (0, -.05, 1.0), -4.6), 'top': ((0, -.05, 9), (0, -.049, 0), -4.6), 'under': ((0, -.05, -9), (0, -.049, 0), -4.6),
    'q_front': ((3.8, 5.0, 1.75), (0, .05, .92), 50), 'q_rear': ((3.8, -5.0, 2.1), (0, -.10, .90), 50), 'q_front_l': ((-3.8, 5.0, 1.75), (0, .05, .92), 50), 'q_rear_l': ((-3.8, -5.0, 2.1), (0, -.10, .90), 50), 'q_low': ((-2.7, 3.9, .55), (0, .2, .90), 42),
    'eye': ((-.36, -.30, 1.60), (-.18, .9, 1.22), 17), 'bay': ((-.1, 2.5, 2.15), (0, 1.2, .85), 32), 'nose': ((.65, 3.3, 1.25), (.3, 1.7, .95), 45), 'tailc': ((1.2, -3.2, 1.40), (.35, -1.7, 1.0), 45), 'sidec': ((2.4, .9, 1.55), (.75, .3, 1.1), 40)})
POSE = {'hinge_tailgate': ('Z', 1, 'hatch')}
def hinge_points():
    P, _ = SIDE(np.array([[YD - .004, DR.z(.55)]])); return dict(door=V(P[0][0] + .012, YD + .006, DR.z(.55)), hood=V(*HINGE_HOOD), hatch=V(*HINGE_HATCH))
def skin(s, opt):
    import quarry_skin as K
    d = cached('skins', K.skins, 'hauler_kin', 'hauler_skin', 'quarry_skin'); h = s.h = hinge_points(); L = lambda m: m.mirrored()
    s.add('body_side_r', d['side_r']); s.add('body_side_l', L(d['side_l'])); s.add('body_roof', d['roof']); s.add('body_ends', MB().join(d['nose']).join(d['ends'])); s.add('fender_r', d['fender']); s.add('fender_l', L(d['fender'])); s.add('hinge_hood', d['hood'], h['hood']); s.add('hinge_tailgate', d['gate'], h['hatch'])
    s.add('hinge_door_r', d['door'], h['door']); s.add('hinge_door_l', L(d['door']), h['door'] * [-1, 1, 1]); P, _ = SIDE(np.array([[-.475, 1.076]])); s.add('hinge_fuel', d['flap'], P[0] + V(-.003, 0, 0))
STAGES = dict(skin=skin)
