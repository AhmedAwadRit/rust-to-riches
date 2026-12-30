"""Stages of the Cuneo that differ from the shared ones: an engine lid behind the cabin, a trunk in the nose, head lamps that hide."""
from kit import *
import car as sh
from cuneo_numbers import *
import build as B_
F_ = V(-1, 1, 1); L = lambda m: m.mirrored(); I = lambda m: m
def cached(name, fn, *mods): return B_.cached(name, fn, *mods)
def mid(m): return np.vstack([q['P'][np.unique(q['F'])] for q in m.p]).mean(0)
def join(*a): return sum((list(m.p) for m in a), []) and _j(a)
def _j(a):
    m = MB(); [m.join(q) for q in a]; return m
def skin(s, opt):
    import cuneo_skin as K
    d = cached('skins', K.skins, 'cuneo_skin', 'common_skin'); z = .50; P, _ = sh.SIDE(np.array([[YD - .004, z]])); s.h = h = dict(door=V(P[0][0] - .016, YD + .006, z + .01), hood=V(*HINGE_HOOD), engine=V(*HINGE_ENGINE), hatch=V(*HINGE_ENGINE), trunk=V(*HINGE_HOOD)); s.skins = d
    s.add('body_side_r', join(d['side_r'], d['fin'])); s.add('body_side_l', join(L(d['side_l']), L(d['fin']))); s.add('body_roof', join(d['roof'], d['back'])); s.add('body_ends', join(d['nose'], d['top'], d['deck'], d['tail'])); s.add('fender_r', d['fender']); s.add('fender_l', L(d['fender']))
    s.add('hinge_hood', d['hood'], h['hood']); s.add('hinge_engine', d['lid'], h['engine']); s.add('hinge_door_r', d['door'], h['door']); s.add('hinge_door_l', L(d['door']), h['door'] * F_); P, _ = sh.SIDE(np.array([[K.FLAP[0] + .054, K.FLAP[1]]])); s.add('hinge_fuel', d['flap'], P[0] + V(-.003, 0, 0))
def trim(s, opt):
    import cuneo_trim as T
    def make():
        o = dict(front=T.bumpers(True), rear=T.bumpers(False), grille=T.grille(), strips=T.side_strips(), handle=T.handle(), mirror=T.mirror(), plates=T.plates(), slats=T.slats(), ins=T.inserts(), aerial=T.aerial(), jets=T.jets(), cowl=T.cowl(), cap=T.fuel_cap(), pop=T.popup(), LH=T.LH, lf=T.lamps_front(), lr=T.lamps_rear()); o['g'], o['s'] = T.seals()
        o['w1'], o['w2'] = T.wiper(*T.WIPERS['l']), T.wiper(*T.WIPERS['r']); o['name'] = T.name(T.TAILC, A([0, .685]), .040, -.0125); o['badge'] = T.hood_badge(); return o
    o = cached('trim', make, 'cuneo_trim', 'cuneo_skin', 'common_trim'); h = s.h; hd, en = ('hinge_hood', h['hood']), ('hinge_engine', h['engine'])
    s.add('bumper_front', o['front'], (0, 1.98, .36)); s.add('bumper_rear', o['rear'], (0, -2.05, .36)); s.add('grille', o['grille']); s.add('cowl_grille', join(o['cowl'], o['jets']))
    for q in (o['lf'], o['lr']):
        for k, m in q.items(): c = mid(m); l = k[:-1] + 'l'; s.add(k, m, c); s.add(l, L(m), c * F_)
    # the lamps that hide; the light starts where the lamp stands when it is up
    pod, gl, rf, well, light = o['pop']; R = xf(o['LH']) @ T._rot(T.LUP) @ np.linalg.inv(xf(o['LH'])); up = app(R, light)
    for S_, F in (('r', I), ('l', L)): k = V(1, 1, 1) if S_ == 'r' else F_; n = 'hinge_lamp_' + S_; s.add(n, F(join(s.skins['lamp'], pod)), o['LH'] * k); s.add('glass_head_' + S_, F(gl), mid(gl) * k, n); s.add('light_head_' + S_, F(rf), up * k, n)
    s.add('body_lamp_wells', join(well, L(well)))
    g, r = o['g'], o['s']; s.add('glass_windshield', g['glass_windshield']); s.add('part_seal_windshield', r['seal_windshield'], mid(r['seal_windshield'])); s.add('glass_rear', g['glass_rear']); s.add('seal_rear_glass', r['seal_rear_glass'])
    for S_, F in (('r', I), ('l', L)):
        k = V(1, 1, 1) if S_ == 'r' else F_; D = 'hinge_door_' + S_; dh = h['door'] * k; s.add('glass_door_' + S_, F(g['glass_door_r']), dh, D); s.add('seal_door_glass_' + S_, join(F(r['seal_door_glass_r']), F(r['seal_waist_r'])), dh, D)
        a, b, c = o['strips']; s.add('trim_side_' + S_, join(F(a), F(c), F(o['ins']))); s.add('trim_door_' + S_, F(b), dh, D); m, f = o['handle']; s.add('handle_' + S_, F(m), dh, D); s.add('handle_flap_' + S_, F(f), mid(f) * k, D); m, q, p = o['mirror']; s.add('mirror_' + S_, F(m), p * k, D); s.add('mirror_glass_' + S_, F(q), p * k, 'mirror_' + S_)
    for n, k in (('wiper_l', 'w1'), ('wiper_r', 'w2')): m, b, nn = o[k]; s.add(n, m, None, None, xf(b, nn, (1, 0, 0)))
    pf, ff, Mf, pr, fr, Mr, pl = o['plates']; s.add('plate_f', pf, None, None, Mf); s.add('plate_frame_f', ff, Mf[:3, 3]); s.add('plate_r', pr, None, None, Mr); s.add('plate_frame_r', join(fr, pl), Mr[:3, 3])
    s.add('aerial', o['aerial']); s.add('trim_engine_lid', o['slats'], en[1], en[0]); s.add('badge_front', o['badge'][0], None, None, o['badge'][1]); s.add('badge_rear', o['name'], mid(o['name'])); s.add('body_filler', o['cap'])
def chassis(s, opt):
    import cuneo_chassis as C
    o = cached('chassis', C.build, 'cuneo_chassis', 'cuneo_trim', 'common_rear', 'common_wheels', 'common_fwd'); me = s.me = {}; s.chassis = o; TURN = xf((0, 0, 0), (0, 0, 1), (-1, 0, 0))
    for key, right, c in (('fr', 1, C.CF), ('fl', 0, C.CF * F_), ('rr', 1, C.CR), ('rl', 0, C.CR * F_)):
        B = np.eye(4); B[:3, 3] = c; W = B if right else B @ TURN; front = key[0] == 'f'; K = ('knuckle_' if front else 'carrier_') + key; s.empty(K, c); side = I if right else L; at = lambda m: side(m).moved(B); k = V(1, 1, 1) if right else F_
        for n, q in (('part_wheel_', 'rim' if front else 'rim_r'), ('tire_', 'tire' if front else 'tire_r'), ('cap_', 'cap')):
            if q not in me: me[q] = tomesh(q, o[q], s)
            s.inst(n + key, me[q], W, 'part_wheel_' + key if n != 'part_wheel_' else K)
        for i in range(4): a = i * np.pi / 2 + np.pi / 4; Mb = W @ C.wm((0, .049 * np.cos(a), .049 * np.sin(a)), .0408); B_.screw(s, f'wheel_{key}_{i+1}', 17, 12, 22, Mb[:3, 3], Mb[:3, 2], K)
        s.add('part_disc_' + key, at(o['disc']), c, K); s.add('part_caliper_' + key, at(o['cal']), c, K); s.add('part_pads_' + key, at(o['pads']), c, K); s.add('part_hub_' + key, at(o['hubf' if front else 'hubr']), c, K); d, sp, M, L_ = o['cf' if front else 'cr']; lo, hi = C.COIL_F if front else C.COIL_R
        s.add(('part_strut_' if front else 'part_shock_') + key, side(d), lo * k); s.add('part_spring_' + key, side(sp), lerp(lo, hi, .6) * k)
        if front: s.add('part_arm_' + key, side(o['arm_f']), (C.P1 + C.P2) / 2 * k); t, a = o['tie']; s.add('part_tie_rod_' + key, side(t), a * k)
        else: s.add('part_arm_' + key, side(o['arm_r']), (C.R1 + C.R2) / 2 * k); s.add('part_driveshaft_' + key, side(o['half']), c)
    s.add('part_rack', o['rack'], C.RACK_); s.add('part_subframe', o['cross'], (0, 1.150, .20)); s.add('part_crossmember', o['gmount'], (0, C.TAILM[1], .19)); s.add('part_rail_r', o['rail'], (.402, .05, .12)); s.add('part_rail_l', L(o['rail']), (-.402, .05, .12)); s.add('part_tank', o['tank'], C.TANK[0]); s.add('body_lines', o['lines']); s.add('body_engine_mounts', o['ebr'])
    ex, tip, td, s.seats = o['ex']
    for n, (m, p) in ex.items(): s.add(n, m, p)
    s.empty('mount_exhaust_front', C.EXH[0]); s.empty('mount_engine', None, None, xf(V(*ENGINE_AT), (0, 0, 1), (0, 1, 0))); s.empty('mount_exhaust_tip', None, None, xf(tip, td))
def inner(s, opt):
    import cuneo_inner as N
    o = cached('inner', N.build, 'cuneo_inner', 'cuneo_skin', 'common_inner'); h = s.h; two = lambda k: join(o[k], L(o[k])); u = N.under
    s.add('body_shuts', u(join(two('jamb'), two('sill')))); s.add('seal_doors', two('jseal')); s.add('body_front', join(o['trunk'], o['bulk'])); s.add('body_trunk', join(o['bay'], o['rear'], o['pan'], o['hinges'])); s.add('body_floor', join(o['floor'], two('house'), o['flank'], o['belly'], o['trunk_u'], o['bay_u']))
    s.add('seal_hood', o['trunk_s']); s.add('seal_engine', o['bay_s']); s.add('body_strikers', two('latch_b')); s.add('hood_inner', o['hood'], h['hood'], 'hinge_hood'); s.add('engine_lid_inner', o['lid'], h['engine'], 'hinge_engine')
    for S_, F in (('r', I), ('l', L)): dh = h['door'] * (F_ if S_ == 'l' else 1); s.add('door_inner_' + S_, F(o['door']), dh, 'hinge_door_' + S_); s.add('door_latch_' + S_, F(o['latch_d']), dh, 'hinge_door_' + S_)
def bay(s, opt):
    import cuneo_bay as Y
    o = cached('bay', Y.build, 'cuneo_bay', 'cuneo_inner', 'cuneo_chassis', 'common_bay', 'common_inner', 'common_wheels'); s.bay = o; X, Z = V(1, 0, 0), V(0, 0, 1)
    s.add('part_radiator', o['rad'], Y.RC); s.add('body_radiator_ears', o['ears']); s.add('part_fan', o['fan'], Y.FANC); s.add('fan_blades', o['blades'], None, 'part_fan', xf(Y.FANC, -Y.NV, X)); H_ = o['hoses']; s.add('part_hose_top', H_['top'], mid(H_['top'])); s.add('part_hose_bottom', H_['bottom'], mid(H_['bottom'])); s.add('part_hose_heater', H_['heater'], mid(H_['heater'])); s.add('part_coolant_tank', o['over'], Y.OVER); s.add('body_regulator', o['ign']); s.add('part_loom', o['loom'], (.40, -1.05, .78)); s.add('body_loom_front', o['loom_f'])
    s.add('part_battery', o['bat'], Y.BAT); s.add('body_battery_tray', o['tray']); s.add('part_battery_clamp', o['clamp'], Y.BAT + V(0, 0, .17))
    for k, m in o['leads'].items(): p = o['ends'][k]; s.add('part_battery_lead_' + k, m, p); d = 1 if k == 'pos' else -1; B_.screw(s, 'battery_lead_%s_1' % k, 10, 6, 14, p + V(.0101 * d, .0184, 0), V(d, 0, 0), None, True)
    for i, p in enumerate(o['rods']): B_.screw(s, f'battery_clamp_{i+1}', 10, 6, 0, p, Z, None, True)
    s.add('part_brake_servo', o['cyl'], Y.MC); s.add('part_brake_reservoir', o['res'], Y.MC + V(0, .056, .03)); s.add('part_fuse_box', o['fuse'], Y.FUSE); s.add('part_washer_bottle', o['wash'], Y.WASH); s.add('part_horn', *o['horn']); s.add('body_spare_clamp', o['wing'], (0, Y.SPARE_Y, .42)); t, r, M = o['spare']; s.add('part_wheel_spare', r, None, None, M); s.add('tire_spare', t, None, 'part_wheel_spare', M)
    a, p, b, q, c = o['stays']; s.add('hood_stay', a, p); s.add('engine_stay', b, q); s.add('hood_stay_clip', c); s.add('label_vin', o['stick'])
def cabin(s, opt):
    import cuneo_dash as D
    o = cached('cabin', D.build, 'cuneo_dash', 'cuneo_inner', 'cuneo_trim', 'common_cabin', 'common_inner'); s.cab = o; h = s.h; two = lambda k: join(o[k], L(o[k])); under = __import__('cuneo_inner').under
    s.add('carpet', o['carpet']); s.add('mats', o['mats']); s.add('dashboard', under(o['dash'], .010)); s.add('hinge_glovebox', *o['glove']); s.add('radio', o['radio'], D.RADIO); m, lamps, gl = o['cl']; s.add('cluster', m, D.CL); s.add('glass_gauges', gl, D.CL, 'cluster')
    for k, (x, c) in lamps.items(): s.add('light_warn_' + k, x, c, 'cluster')
    for n, m, p, a in (('needle_speed', o['nl'], D.SPEED, 120), ('needle_rpm', o['nl'], D.REV, 120), ('needle_temp', o['ns'], D.TEMP, 45), ('needle_fuel', o['ns'], D.FUEL, 45)): R = np.eye(4); c_, s_ = math.cos(math.radians(a)), math.sin(math.radians(a)); R[:2, :2] = [[c_, -s_], [s_, c_]]; M = D.CLM @ xf(p) @ R; s.add(n, m.moved(M), None, 'cluster', M @ np.array([[1, 0, 0, 0], [0, 0, 1, 0], [0, -1, 0, 0], [0, 0, 0, 1.]]))
    s.add('part_steering_wheel', o['wheel'], None, None, D.WM_); m, st, b, k = o['col']; s.add('steering_column', m, D.WC - D.WA * .14)
    for n, (q, p) in st.items(): s.add(n, q, p)
    s.add('ignition_barrel', b, None, None, k); s.add('ignition_key', o['key'], None, 'ignition_barrel', k); ped, br = o['ped']; s.add('pedal_box', br)
    for n, (q, p) in ped.items(): s.add(n, q, p)
    g, gp, bz, hb, hp, b2 = o['lev']; s.add('gear_lever', g, gp); s.add('handbrake', hb, hp); s.add('console', join(o['con'], bz, b2))
    for k, F in (('r', I), ('l', L)): x = D.SEAT[0] * (1 if k == 'r' else -1); T = np.eye(4); T[0, 3] = x; s.add('part_seat_' + k, F(o['seat']).moved(T), (x, D.SEAT[1], .20))
    s.add('belts', two('belt')); m, v, r, g, l = o['lin']; s.add('headliner', m); s.add('visors', v); s.add('part_heater_core', o['heat'], (0, .61, .49)); s.add('cabin_fittings', r); s.add('mirror_glass_inside', g); s.add('light_dome', l, (0, sh.RF.y(-.12), sh.RF.z(1.365)))
    s.add('trim_pillars', under(two('pil'), .008)); s.add('trim_sills', two('sill')); m, lv, H_, kn, P = o['card']
    for S_, F in (('r', I), ('l', L)): k = F_ if S_ == 'l' else V(1, 1, 1); dh = h['door'] * k; D_ = 'hinge_door_' + S_; s.add('door_card_' + S_, F(m), dh, D_); s.add('door_pull_' + S_, F(lv), H_[:3, 3] * k, D_); s.add('lock_knob_' + S_, F(kn), P * k, D_)
def finish(s, opt): __import__('cuneo_finish').finish(s, B_.screw)
STAGES = dict(skin=skin, trim=trim, chassis=chassis, inner=inner, bay=bay, cabin=cabin, finish=finish)
