"""Puts the Hauler together: a cab, a bed and a frame. Every stage here replaces the one of the same name in build.py."""
import sys
from kit import *
from car import *
B = sys.modules['__main__']; cached = B.cached
import view
view.VIEWS.update({'front': ((0, 9, .95), (0, 0, .93), -3.0), 'rear': ((0, -9, .95), (0, 0, .93), -3.0), 'right': ((9, .03, .95), (0, .03, .95), -5.9), 'left': ((-9, .03, .95), (0, .03, .95), -5.9), 'top': ((0, .03, 9), (0, .031, 0), -5.9), 'under': ((0, .03, -9), (0, .031, 0), -5.9),
    'q_front': ((4.3, 6.2, 1.75), (0, .15, .82), 48), 'q_rear': ((4.3, -6.2, 2.2), (0, -.15, .78), 48), 'q_front_l': ((-4.3, 6.2, 1.75), (0, .15, .82), 48), 'q_low': ((-3.0, 4.8, .55), (0, .4, .80), 42),
    'eye': ((-.40, 0, 1.485), (-.22, 1.2, 1.10), 17), 'bay': ((-.1, 3.15, 2.05), (0, 1.75, .75), 30), 'nose': ((.75, 4.1, 1.15), (.35, 2.4, .85), 45), 'tailc': ((1.3, -4.0, 1.35), (.45, -2.4, .90), 45), 'sidec': ((2.6, 1.6, 1.5), (.9, .6, 1.0), 40), 'bed': ((1.2, -4.2, 2.3), (0, -1.5, .8), 40), 'cabq': ((2.9, 2.6, 2.0), (.3, .6, 1.2), 45)})
def hinge_points():
    P, _ = SIDE(np.array([[YD - .004, DR.z(.55)]])); return dict(door=V(P[0][0] - .018, YD + .007, DR.z(.55)), hood=V(*HINGE_HOOD), hatch=V(*HINGE_HATCH))
def skin(s, opt):
    import hauler_skin as K
    d = cached('skins', K.skins, 'hauler_kin', 'hauler_skin'); h = s.h = hinge_points(); L = lambda m: m.mirrored()
    s.add('body_side_r', d['side']); s.add('body_side_l', L(d['side'])); s.add('body_roof', d['roof']); s.add('body_ends', MB().join(d['nose']).join(d['tail']).join(d['back'])); s.add('body_side_bed_r', d['bed_r']); s.add('body_side_bed_l', L(d['bed_l']))
    s.add('fender_r', d['fender']); s.add('fender_l', L(d['fender'])); s.add('hinge_hood', d['hood'], h['hood']); s.add('hinge_tailgate', d['gate'], h['hatch']); s.add('hinge_door_r', d['door'], h['door']); s.add('hinge_door_l', L(d['door']), h['door'] * [-1, 1, 1]); P, _ = BSIDE(np.array([[-.740, 1.025]])); s.add('hinge_fuel', d['flap'], P[0] + V(-.003, 0, 0))
def middle(m): return np.vstack([q['P'][np.unique(q['F'])] for q in m.p]).mean(0)
def trim(s, opt):
    import hauler_trim as T
    o = cached('trim', T.everything, 'common_trim', 'hauler_kin', 'hauler_trim'); h = s.h; L = lambda m: m.mirrored(); f = V(-1, 1, 1)
    s.add('bumper_front', o['front']); s.add('bumper_rear', o['rear']); s.add('grille', o['grille']); s.add('cowl_grille', o['cowl']); s.add('aerial', o['aerial'])
    for k in ('lamp_front_r', 'light_head_r', 'glass_head_r', 'light_indicator_fr', 'lamp_rear_r', 'light_brake_r', 'light_reverse_r', 'light_tail_r', 'light_indicator_rr'): c = middle(o[k]); s.add(k, o[k], c); s.add(k[:-1] + 'l', L(o[k]), c * f)
    s.add('glass_windshield', o['g']['windshield']); s.add('part_seal_windshield', o['s']['windshield']); s.add('glass_rear', o['g']['rear']); s.add('seal_rear_glass', o['s']['rear'])
    for S_, F_, k in (('r', lambda m: m, V(1, 1, 1)), ('l', L, f)):
        D = 'hinge_door_' + S_; dh = h['door'] * k; s.add('glass_door_' + S_, F_(o['g']['door']), dh, D); s.add('seal_door_glass_' + S_, F_(o['s']['door']), dh, D); s.add('drip_rail_' + S_, F_(o['drip'])); s.add('handle_' + S_, F_(o['handle']), dh, D); c = np.vstack([q['P'][np.unique(q['F'])] for q in o['flap'].p]); c = V(c[:, 0].max() - .012, c[:, 1].mean(), c[:, 2].max())
        s.add('handle_flap_' + S_, F_(o['flap']), c * k, D); s.add('mirror_' + S_, F_(o['mirror']), o['mirror_at'] * k, D); s.add('mirror_glass_' + S_, F_(o['mirror_glass']), o['mirror_at'] * k, 'mirror_' + S_); s.add('badge_side_' + S_, o['signs']['side_' + S_])
    for n, k in (('wiper_l', 'w1'), ('wiper_r', 'w2')): m, b, nn = o[k]; s.add(n, m, None, None, xf(b, nn, (1, 0, 0)))
    for e, (m, fr, M) in zip('fr', o['plates']): s.add('plate_' + e, m, None, None, M); s.add('plate_frame_' + e, fr)
    s.add('badge_front', o['signs']['front']); s.add('badge_rear', o['signs']['rear'], h['hatch'], 'hinge_tailgate')
def chassis(s, opt):
    import common_frame as F, hauler_kin as K
    F.build(s, B, K, 'hauler_kin')
def inner(s, opt): __import__('hauler_inner').build(s, B)
def bay(s, opt): __import__('hauler_bay').build(s, B)
def cabin(s, opt): __import__('hauler_dash').build(s, B)
def finish(s, opt): __import__('hauler_finish').build(s, B)
STAGES = dict(skin=skin, trim=trim, chassis=chassis, inner=inner, bay=bay, cabin=cabin, finish=finish)
