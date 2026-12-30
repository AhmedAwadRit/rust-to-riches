"""Puts the Brute together: a coupe with a trunk on a frame, V8 in front, live axle behind. The stages here replace those of the same name in build.py."""
import sys
from kit import *
from car import *
B = sys.modules['__main__']; cached = B.cached
import view
view.VIEWS.update({'front': ((0, 9, .70), (0, 0, .69), -2.6), 'rear': ((0, -9, .70), (0, 0, .69), -2.6), 'right': ((9, .02, .70), (0, .02, .70), -5.2), 'left': ((-9, .02, .70), (0, .02, .70), -5.2), 'top': ((0, .02, 9), (0, .021, 0), -5.2), 'under': ((0, .02, -9), (0, .021, 0), -5.2),
    'q_front': ((3.7, 5.3, 1.45), (0, .15, .60), 48), 'q_rear': ((3.7, -5.3, 1.75), (0, -.15, .60), 48), 'q_front_l': ((-3.7, 5.3, 1.45), (0, .15, .60), 48), 'q_low': ((-2.7, 4.3, .45), (0, .35, .60), 42),
    'eye': ((-.375, -.20, 1.115), (-.22, .9, .84), 17), 'bay': ((-.1, 2.75, 1.80), (0, 1.40, .55), 30), 'nose': ((.75, 3.6, .95), (.35, 2.1, .62), 45), 'tailc': ((1.2, -3.5, 1.15), (.40, -2.1, .68), 45), 'sidec': ((2.4, 1.3, 1.3), (.8, .5, .80), 40)})
def hinge_points():
    P, _ = SIDE(np.array([[YD - .004, .55]])); return dict(door=V(P[0][0] - .018, YD + .007, .55), hood=V(*HINGE_HOOD), hatch=V(*HINGE_HATCH))
def skin(s, opt):
    import brute_skin as K
    d = cached('skins', K.skins, 'hauler_kin', 'hauler_skin', 'brute_skin'); h = s.h = hinge_points(); L = lambda m: m.mirrored()
    s.add('body_side_r', d['side_r']); s.add('body_side_l', L(d['side_l'])); s.add('body_roof', d['roof']); s.add('body_ends', MB().join(d['nose']).join(d['tail'])); s.add('body_back', d['back']); s.add('fender_r', d['fender']); s.add('fender_l', L(d['fender'])); s.add('hinge_hood', d['hood'], h['hood']); s.add('hinge_trunk', d['trunk'], h['hatch'])
    s.add('hinge_door_r', d['door'], h['door']); s.add('hinge_door_l', L(d['door']), h['door'] * [-1, 1, 1]); P, _ = SIDE(np.array([[FUEL[0] + .070, FUEL[1]]])); s.add('hinge_fuel', d['flap'], P[0] + V(-.003, 0, 0))
def middle(m): return np.vstack([q['P'][np.unique(q['F'])] for q in m.p]).mean(0)
def trim(s, opt):
    import brute_trim as T
    h = s.h; o = cached('trim', T.everything, 'common_trim', 'common_lamps', 'hauler_kin', 'hauler_trim', 'brute_trim'); L = lambda m: m.mirrored(); f = V(-1, 1, 1)
    s.add('bumper_front', o['front']); s.add('bumper_rear', o['rear']); s.add('grille', o['grille']); s.add('cowl_grille', o['cowl']); s.add('aerial', o['aerial'])
    for k in ('lamp_front_r', 'light_head_r', 'glass_head_r', 'light_indicator_fr', 'lamp_rear_r', 'light_brake_r', 'light_reverse_r', 'light_tail_r', 'light_indicator_rr'): c = middle(o[k]); s.add(k, o[k], c); s.add(k[:-1] + 'l', L(o[k]), c * f)
    s.add('glass_windshield', o['g']['windshield']); s.add('part_seal_windshield', o['s']['windshield']); s.add('glass_rear', o['g']['rear']); s.add('seal_rear_glass', o['s']['rear'])
    for S_, F_, k in (('r', lambda m: m, V(1, 1, 1)), ('l', L, f)):
        D = 'hinge_door_' + S_; dh = h['door'] * k; s.add('glass_door_' + S_, F_(o['g']['door']), dh, D); s.add('seal_door_glass_' + S_, F_(o['s']['door']), dh, D); s.add('drip_rail_' + S_, F_(o['drip'])); s.add('handle_' + S_, F_(o['handle']), dh, D); c = np.vstack([q['P'][np.unique(q['F'])] for q in o['flap'].p]); c = V(c[:, 0].max() - .012, c[:, 1].mean(), c[:, 2].max())
        s.add('handle_flap_' + S_, F_(o['flap']), c * k, D); s.add('mirror_' + S_, F_(o['mirror']), o['mirror_at'] * k, D); s.add('mirror_glass_' + S_, F_(o['mirror_glass']), o['mirror_at'] * k, 'mirror_' + S_); s.add('badge_side_' + S_, o['signs']['side_' + S_]); s.add('glass_quarter_' + S_, F_(o['g']['quarter'])); s.add('seal_quarter_' + S_, F_(o['s']['quarter']))
    for n, k in (('wiper_l', 'w1'), ('wiper_r', 'w2')): m, b, nn = o[k]; s.add(n, m, None, None, xf(b, nn, (1, 0, 0)))
    for e, (m, fr, M) in zip('fr', o['plates']): s.add('plate_' + e, m, None, None, M); s.add('plate_frame_' + e, fr)
    s.add('badge_front', o['signs']['front']); s.add('badge_rear', o['signs']['rear'])
def chassis(s, opt):
    import common_frame as F, brute_kin as K
    o = F.build(s, B, K, 'hauler_kin', 'brute_kin'); from brute_finish import SPARE, TILT; M = xf(SPARE, TILT, (1, 0, 0)) @ np.array([[0, 0, 1, 0], [0, 1, 0, 0], [-1, 0, 0, 0], [0, 0, 0, 1.]]); s.inst('part_wheel_spare', s.me['rim'], M); s.add('tire_spare', o['spare'].moved(M), None, 'part_wheel_spare', M); s.empty('mount_spare', SPARE)
def inner(s, opt): __import__('brute_inner').build(s, B)
def bay(s, opt): __import__('brute_bay').build(s, B)
def cabin(s, opt): __import__('brute_dash').build(s, B)
def finish(s, opt): __import__('brute_finish').build(s, B)
STAGES = dict(skin=skin, trim=trim, chassis=chassis, inner=inner, bay=bay, cabin=cabin, finish=finish)
