"""Puts the Quarry together: one body with a rear door on a frame with two live axles. Every stage here replaces the one of the same name in build.py."""
import sys
from kit import *
from car import *
B = sys.modules['__main__']; cached = B.cached
import view
view.VIEWS.update({'front': ((0, 8, 1.0), (0, 0, .98), -2.8), 'rear': ((0, -8, 1.0), (0, 0, .98), -2.8), 'right': ((8, -.05, 1.0), (0, -.05, 1.0), -4.6), 'left': ((-8, -.05, 1.0), (0, -.05, 1.0), -4.6), 'top': ((0, -.05, 9), (0, -.049, 0), -4.6), 'under': ((0, -.05, -9), (0, -.049, 0), -4.6),
    'q_front': ((3.8, 5.0, 1.75), (0, .05, .92), 50), 'q_rear': ((3.8, -5.0, 2.1), (0, -.10, .90), 50), 'q_front_l': ((-3.8, 5.0, 1.75), (0, .05, .92), 50), 'q_rear_l': ((-3.8, -5.0, 2.1), (0, -.10, .90), 50), 'q_low': ((-2.7, 3.9, .55), (0, .2, .90), 42),
    'eye': ((-.36, -.30, 1.60), (-.18, .9, 1.22), 17), 'bay': ((-.1, 2.5, 2.15), (0, 1.2, .85), 32), 'nose': ((.65, 3.3, 1.25), (.3, 1.7, .95), 45), 'tailc': ((1.2, -3.2, 1.40), (.35, -1.7, 1.0), 45), 'sidec': ((2.4, .9, 1.55), (.75, .3, 1.1), 40)})
POSE = {'hinge_tailgate': ('Z', -1, 'hatch')}
def hinge_points():
    P, _ = SIDE(np.array([[YD - .004, DR.z(.55)]])); return dict(door=V(P[0][0] + .012, YD + .006, DR.z(.55)), hood=V(*HINGE_HOOD), hatch=V(*HINGE_HATCH))
def skin(s, opt):
    import quarry_skin as K
    d = cached('skins', K.skins, 'hauler_kin', 'hauler_skin', 'quarry_skin'); h = s.h = hinge_points(); L = lambda m: m.mirrored()
    s.add('body_side_r', d['side_r']); s.add('body_side_l', L(d['side_l'])); s.add('body_roof', d['roof']); s.add('body_ends', MB().join(d['nose']).join(d['ends'])); s.add('fender_r', d['fender']); s.add('fender_l', L(d['fender'])); s.add('hinge_hood', d['hood'], h['hood']); s.add('hinge_tailgate', d['gate'], h['hatch'])
    s.add('hinge_door_r', d['door'], h['door']); s.add('hinge_door_l', L(d['door']), h['door'] * [-1, 1, 1]); P, _ = SIDE(np.array([[-.475, 1.076]])); s.add('hinge_fuel', d['flap'], P[0] + V(-.003, 0, 0))
def middle(m): return np.vstack([q['P'][np.unique(q['F'])] for q in m.p]).mean(0)
def trim(s, opt):
    import quarry_trim as T
    h = s.h; o = cached('trim', lambda: T.everything(h['door'][:2]), 'common_trim', 'hauler_kin', 'hauler_trim', 'quarry_trim', 'quarry_stages'); L = lambda m: m.mirrored(); f = V(-1, 1, 1); G = h['hatch'], 'hinge_tailgate'
    s.add('bumper_front', o['front']); s.add('bumper_rear', o['rear']); s.add('grille', o['grille']); s.add('cowl_grille', o['cowl']); s.add('aerial', o['aerial'])
    for k in ('lamp_front_r', 'light_head_r', 'glass_head_r', 'light_indicator_fr', 'lamp_rear_r', 'light_brake_r', 'light_reverse_r', 'light_tail_r', 'light_indicator_rr'): c = middle(o[k]); s.add(k, o[k], c); s.add(k[:-1] + 'l', L(o[k]), c * f)
    s.add('glass_windshield', o['g']['windshield']); s.add('part_seal_windshield', o['s']['windshield']); s.add('glass_rear', o['g']['rear'], *G); s.add('seal_rear_glass', o['s']['rear'], *G)
    for S_, F_, k in (('r', lambda m: m, V(1, 1, 1)), ('l', L, f)):
        D = 'hinge_door_' + S_; dh = h['door'] * k; s.add('glass_door_' + S_, F_(o['g']['door']), dh, D); s.add('seal_door_glass_' + S_, F_(o['s']['door']), dh, D); s.add('drip_rail_' + S_, F_(o['drip'])); s.add('handle_' + S_, F_(o['handle']), dh, D); c = np.vstack([q['P'][np.unique(q['F'])] for q in o['flap'].p]); c = V(c[:, 0].max() - .012, c[:, 1].mean(), c[:, 2].max())
        s.add('handle_flap_' + S_, F_(o['flap']), c * k, D); s.add('mirror_' + S_, F_(o['mirror']), o['mirror_at'] * k, D); s.add('mirror_glass_' + S_, F_(o['mirror_glass']), o['mirror_at'] * k, 'mirror_' + S_); s.add('badge_side_' + S_, o['signs']['side_' + S_])
        s.add('glass_quarter_' + S_, F_(o['g']['quarter'])); s.add('seal_quarter_' + S_, F_(o['s']['quarter'])); s.add('trim_side_' + S_, F_(o['vents']).join(F_(o['dh'][0]))); s.add('trim_door_' + S_, F_(o['dh'][1]), dh, D)
    for n, k in (('wiper_l', 'w1'), ('wiper_r', 'w2')): m, b, nn = o[k]; s.add(n, m, None, None, xf(b, nn, (1, 0, 0)))
    for e, (m, fr, M) in zip('fr', o['plates']): s.add('plate_' + e, m, None, None, M); s.add('plate_frame_' + e, fr)
    s.add('badge_front', o['signs']['front']); s.add('badge_rear', o['signs']['rear'], *G); s.add('tailgate_hinges', o['gh'][0]); s.add('tailgate_straps', MB().join(o['gh'][1]).join(o['carrier']).join(o['ghandle'][0]), *G); s.add('handle_tailgate', o['ghandle'][1], o['ghandle'][2], 'hinge_tailgate')
def chassis(s, opt):
    import common_frame as F, hauler_kin as K, quarry_trim as T
    F.build(s, B, K, 'hauler_kin'); M = xf(T.SPARE, (0, 0, 1), (0, -1, 0)); G = 'hinge_tailgate' if 'hinge_tailgate' in s.world else None; s.inst('part_wheel_spare', s.me['rim'], M, G); s.inst('tire_spare', s.me['tire'], M, 'part_wheel_spare'); s.empty('mount_spare', T.SPARE, G)
    m = MB(); [hexhead(m, M @ xf((.0408, BOLT_R * np.cos(a), BOLT_R * np.sin(a)), (1, 0, 0)), .021, .014, 'steel_zinc', True) for a in np.array((0, 2, 3)) * 2 * np.pi / WHEEL_BOLTS + np.pi / 2]; s.add('spare_nuts', m, None, 'part_wheel_spare', M)
def inner(s, opt): __import__('quarry_inner').build(s, B)
def bay(s, opt): __import__('quarry_bay').build(s, B)
def cabin(s, opt): __import__('quarry_dash').build(s, B)
def finish(s, opt): __import__('quarry_finish').build(s, B)
STAGES = dict(skin=skin, trim=trim, chassis=chassis, inner=inner, bay=bay, cabin=cabin, finish=finish)
