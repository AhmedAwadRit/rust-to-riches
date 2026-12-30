"""Stages of the Nonna that differ from the shared ones: no hatch, an engine lid in the tail, a trunk in the nose."""
from kit import *
import car as sh
from nonna_numbers import *
def under(m, *a): import nonna_inner; return nonna_inner.under(m, *a)
import build as B_
F_ = V(-1, 1, 1); L = lambda m: m.mirrored()
def cached(name, fn, *mods): return B_.cached(name, fn, *mods)
def skin(s, opt):
    import nonna_skin as K
    d = cached('skins', K.skins, 'nonna_skin', 'common_skin'); z = .55; P, _ = sh.SIDE(np.array([[YD - .004, z]])); s.h = h = dict(door=V(P[0][0] - .016, YD + .006, z + .01), hood=V(*HINGE_HOOD), engine=V(*HINGE_ENGINE), hatch=V(*HINGE_ENGINE)); s.h['trunk'] = s.h['hood']
    s.add('body_side_r', d['side']); s.add('body_side_l', L(d['side'])); s.add('body_roof', MB().join(d['roof']).join(d['back'])); s.add('body_ends', MB().join(d['nose']).join(d['top']).join(d['deck']))
    s.add('fender_r', d['fender_r']); s.add('fender_l', L(d['fender_l'])); s.add('hinge_hood', d['hood'], h['hood']); s.add('hinge_engine', d['lid'], h['engine']); s.add('part_tail_panel', d['tail'], V(0, -1.46, .33))
    s.add('hinge_door_r', d['door'], h['door']); s.add('hinge_door_l', L(d['door']), h['door'] * F_); P, _ = sh.SIDE(np.array([[K.FLAP[0] + .040, K.FLAP[1]]])); s.add('hinge_fuel', d['flap'], P[0] + V(-.003, 0, 0))
def mid(m): return np.vstack([q['P'][np.unique(q['F'])] for q in m.p]).mean(0)
def trim(s, opt):
    import nonna_trim as T
    def make():
        o = dict(front=T.bumpers(True), rear=T.bumpers(False), grille=T.grille(), strips=T.side_strips(), hood=T.hood_trim(), handle=T.handle(), mirror=T.mirror(), bar=T.vent_bar(), gutter=T.gutter(), plates=T.plates(), lid=T.lid_handle(), aerial=T.aerial(), jets=T.jets()); o['lf'] = T.lamps_front(); o['lr'] = T.lamps_rear(); o['g'], o['s'] = T.seals()
        o['w1'], o['w2'] = T.wiper(*T.WIPERS['l']), T.wiper(*T.WIPERS['r']); o['name'] = T.script(sh.HATCH, (.150, .6120), .050); M = T.on(sh.FACE, (0, .597), .001, V(-1, 0, 0)); o['badge'] = T.badge(M, .92), M; return o
    o = cached('trim', make, 'nonna_trim', 'nonna_skin', 'common_trim'); h = s.h; I = lambda m: m; hd, en = ('hinge_hood', h['hood']), ('hinge_engine', h['engine'])
    s.add('bumper_front', o['front'], (0, 1.5, .39)); s.add('bumper_rear', o['rear'], (0, -1.5, .37), 'part_tail_panel'); s.add('grille', o['grille']); s.add('cowl_grille', o['jets'])
    for q in (o['lf'], o['lr']):
        for k, m in q.items(): c = mid(m); l = k[:-1] + 'l'; s.add(k, m, c); s.add(l, L(m), c * F_)
    g, r = o['g'], o['s']; s.add('glass_windshield', g['glass_windshield']); s.add('part_seal_windshield', r['seal_windshield'], mid(r['seal_windshield'])); s.add('glass_rear', g['glass_rear']); s.add('seal_rear_glass', r['seal_rear_glass']); s.add('drip_rail', o['gutter'])
    for S_, F in (('r', I), ('l', L)):
        k = V(1, 1, 1) if S_ == 'r' else F_; D = 'hinge_door_' + S_; dh = h['door'] * k; s.add('glass_quarter_' + S_, F(g['glass_quarter_r'])); s.add('seal_quarter_' + S_, F(r['seal_quarter_r'])); s.add('glass_door_' + S_, F(g['glass_door_r']), dh, D); s.add('seal_door_glass_' + S_, MB().join(F(r['seal_door_glass_r'])).join(F(r['seal_waist_r'])), dh, D)
        a, b, c = o['strips']; s.add('trim_side_' + S_, MB().join(F(a)).join(F(c))); s.add('trim_door_' + S_, MB().join(F(b)).join(F(o['bar'])), dh, D); m, f = o['handle']; s.add('handle_' + S_, F(m), dh, D); s.add('handle_flap_' + S_, F(f), mid(f) * k, D); m, gl, p = o['mirror']; s.add('mirror_' + S_, F(m), p * k, D); s.add('mirror_glass_' + S_, F(gl), p * k, 'mirror_' + S_)
    for n, k in (('wiper_l', 'w1'), ('wiper_r', 'w2')): m, b, nn = o[k]; s.add(n, m, None, None, xf(b, nn, (1, 0, 0)))
    pf, ff, Mf, pr, fr, Mr, pl = o['plates']; s.add('plate_f', pf, None, None, Mf); s.add('plate_frame_f', ff, Mf[:3, 3]); s.add('plate_r', pr, None, en[0], Mr); s.add('plate_frame_r', MB().join(fr).join(pl).join(o['lid']), en[1], en[0])
    s.add('aerial', o['aerial']); s.add('trim_hood', o['hood'], hd[1], hd[0]); s.add('badge_front', o['badge'][0], None, None, o['badge'][1]); s.add('badge_rear', o['name'], en[1], en[0])
def chassis(s, opt):
    import nonna_chassis as C
    o = cached('chassis', C.build, 'nonna_chassis', 'common_rear', 'common_wheels', 'common_fwd'); me = s.me = {}; s.chassis = o; TURN = xf((0, 0, 0), (0, 0, 1), (-1, 0, 0)); I = lambda m: m
    for key, right, c in (('fr', 1, C.CF), ('fl', 0, C.CF * F_), ('rr', 1, C.CR), ('rl', 0, C.CR * F_)):
        B = np.eye(4); B[:3, 3] = c; W = B if right else B @ TURN; front = key[0] == 'f'; K = ('knuckle_' if front else 'carrier_') + key; s.empty(K, c); side = I if right else L; at = lambda m: side(m).moved(B); k = V(1, 1, 1) if right else F_
        for n, q in (('part_wheel_', 'rim'), ('tire_', 'tire'), ('tire_white_', 'white'), ('cap_', 'cap')):
            if q not in me: me[q] = tomesh(q, o[q], s)
            s.inst(n + key, me[q], W, 'part_wheel_' + key if n != 'part_wheel_' else K)
        for i in range(4): a = i * np.pi / 2 + np.pi / 4; Mb = W @ C.wm((0, .049 * np.cos(a), .049 * np.sin(a)), .0408); B_.screw(s, f'wheel_{key}_{i+1}', 17, 12, 22, Mb[:3, 3], Mb[:3, 2], K)
        if front:
            s.add('part_hub_' + key, at(o['hubf']), c, K); s.add('part_disc_' + key, at(o['disc']), c, K); s.add('part_caliper_' + key, at(o['cal']), c, K); s.add('part_pads_' + key, at(o['pads']), c, K); st, M, L_ = o['strut']; top, bot = C.STRUT; s.strut = (M, L_); s.add('part_strut_' + key, side(st), bot * k, K); s.add('part_spring_' + key, side(o['spring_f']), (bot + (top - bot) * .6) * k, K)
            s.add('part_arm_' + key, side(o['arm_f']), (C.P1 + C.P2) / 2 * k); s.add('part_tie_rod_' + key, side(o['tie']), V(.352, *C.RACK_[1:]) * k)
        else:
            s.add('part_hub_' + key, at(o['hubr']), c, K); s.add('part_shoes_' + key, at(o['shoes']), c, K); s.add('part_drum_' + key, at(o['drum']), c, K); s.add('part_arm_' + key, side(o['arm_r']), (C.PO + C.PI) / 2 * k); s.add('part_spring_' + key, side(o['spring_r']), C.SPR * k); s.add('part_shock_' + key, side(o['shock_r']), C.SHK_LO * k); s.add('part_driveshaft_' + key, side(o['half']), c)
    s.add('part_rack', o['rack'], C.RACK_); s.add('part_subframe', o['cross'], (0, .930, .20)); s.add('part_crossmember', o['gmount'], (0, C.NOSE[1], .19)); s.add('part_rail_r', o['rail'], (.330, .05, .15)); s.add('part_rail_l', L(o['rail']), (-.330, .05, .15)); s.add('part_tank', o['tank'], C.TANK[0]); s.add('body_lines', o['lines']); s.add('body_engine_mounts', o['ebr'])
    ex, tip, td, s.seats = o['ex']
    for n, (m, p) in ex.items(): s.add(n, m, p)
    s.empty('mount_exhaust_front', C.EXH); s.empty('mount_engine', None, None, xf(V(*ENGINE_AT), (0, 0, 1), (0, -1, 0))); s.empty('mount_exhaust_tip', None, None, xf(tip, td))
    M = xf(V(0, 1.085, .372), (1, 0, 0), (0, 0, 1)) @ np.eye(4); M = np.array([[0, 1, 0, 0], [0, 0, 1, 1.085], [1, 0, 0, .368], [0, 0, 0, 1.]]); s.inst('part_wheel_spare', me['rim'], M); s.add('tire_spare', o['spare'].moved(M), None, 'part_wheel_spare', M)
def inner(s, opt):
    import nonna_inner as N
    o = cached('inner', N.build, 'nonna_inner', 'common_inner'); h = s.h; two = lambda k: MB().join(o[k]).join(L(o[k]))
    s.add('body_shuts', under(two('jamb').join(two('sill')))); s.add('seal_doors', two('jseal')); s.add('body_front', under(MB().join(o['trunk']).join(o['bulk']), .022, .76, .62)); tail, bay = N.split(o['bay'], N.LOWER); st, sb = N.split(o['bay_s'], N.LOWER); s.add('tail_inner', under(tail), (0, -1.45, .39), 'part_tail_panel'); s.add('seal_tail', st, (0, -1.45, .42), 'part_tail_panel'); s.add('body_trunk', under(MB().join(bay).join(o['rear']).join(o['pan']).join(o['hinges']))); s.add('body_floor', MB().join(o['floor']).join(two('house')).join(o['belly']).join(o['trunk_u']).join(o['bay_u']))
    s.add('seal_hood', o['trunk_s']); s.add('seal_engine', sb); s.add('body_strikers', two('latch_b')); s.add('hood_inner', o['hood'], h['hood'], 'hinge_hood'); s.add('engine_lid_inner', o['lid'], h['engine'], 'hinge_engine')
    for S_, F in (('r', lambda m: m), ('l', L)): dh = h['door'] * (F_ if S_ == 'l' else 1); s.add('door_inner_' + S_, F(o['door']), dh, 'hinge_door_' + S_); s.add('door_latch_' + S_, F(o['latch_d']), dh, 'hinge_door_' + S_)
def bay(s, opt):
    import nonna_bay as Y
    o = cached('bay', Y.build, 'nonna_bay', 'nonna_inner', 'nonna_chassis', 'common_bay', 'common_inner', 'common_wheels'); s.bay = o; X, Z = V(1, 0, 0), V(0, 0, 1); C3 = V(*Y.RAD, .57)
    s.add('part_radiator', o['rad'], V(*Y.RAD, Y.RZ[0])); s.add('part_fan', o['fan'], Y.FANC); s.add('fan_blades', o['blades'], None, 'part_fan', xf(Y.FANC, X, (0, 1, 0))); s.add('part_hose_top', o['hoses']['top'], (Y.IN_T + Y.WTOP) / 2); s.add('part_hose_bottom', o['hoses']['bottom'], (Y.IN_B + Y.WLOW) / 2); s.add('part_hose_heater', o['hoses']['heater'], (0, -.99, .58)); s.add('part_coolant_tank', o['over'], Y.OVER); s.add('body_regulator', o['reg']); s.add('part_loom', o['loom'], (.30, -1.05, .72)); s.add('body_loom_front', o['loom_f'])
    s.add('part_battery', o['bat'], Y.BAT); s.add('body_battery_tray', o['tray']); s.add('part_battery_clamp', o['clamp'], Y.BAT + V(0, 0, .17))
    for k, m in o['leads'].items(): p = o['ends'][k]; s.add('part_battery_lead_' + k, m, p); d = 1 if k == 'pos' else -1; B_.screw(s, 'battery_lead_%s_1' % k, 10, 6, 14, p + V(.0101 * d, .0184, 0), V(d, 0, 0), None, True)
    for i, p in enumerate(o['rods']): B_.screw(s, f'battery_clamp_{i+1}', 10, 6, 0, p, Z, None, True)
    s.add('part_brake_servo', o['cyl'], Y.MC); s.add('part_brake_reservoir', o['res'], Y.MC + V(0, .056, .03)); s.add('part_fuse_box', o['fuse'], Y.FUSE); s.add('part_washer_bottle', o['wash'], Y.WASH); s.add('part_horn', *o['horn']); s.add('body_spare_clamp', o['wing'], (0, 1.085, .40))
    a, p, b, q, c = o['stays']; s.add('hood_stay', a, p); s.add('engine_stay', b, q); s.add('hood_stay_clip', c); s.add('label_vin', o['stick'])
def cabin(s, opt):
    import nonna_dash as D
    o = cached('cabin', D.build, 'nonna_dash', 'nonna_inner', 'nonna_trim', 'common_cabin', 'common_inner'); s.cab = o; h = s.h; two = lambda k: MB().join(o[k]).join(L(o[k]))
    s.add('carpet', o['carpet']); s.add('mats', o['mats']); s.add('dashboard', under(o['dash'], .010)); s.add('hinge_glovebox', *o['glove']); s.add('radio', o['radio'], D.RADIO); m, lamps, gl = o['cl']; s.add('cluster', m, D.CL); s.add('glass_gauges', gl, D.CL, 'cluster')
    for k, (x, c) in lamps.items(): s.add('light_warn_' + k, x, c, 'cluster')
    for n, m, p, a in (('needle_speed', o['nl'], D.SPEED, 128), ('needle_temp', o['ns'], D.TEMP, 68), ('needle_fuel', o['ns'], D.FUEL, 68)): R = np.eye(4); c_, s_ = math.cos(math.radians(a)), math.sin(math.radians(a)); R[:2, :2] = [[c_, -s_], [s_, c_]]; M = D.CLM @ xf(p) @ R; s.add(n, m.moved(M), None, 'cluster', M @ np.array([[1, 0, 0, 0], [0, 0, 1, 0], [0, -1, 0, 0], [0, 0, 0, 1.]]))
    s.add('part_steering_wheel', o['wheel'], None, None, D.WM_); m, st, b, k = o['col']; s.add('steering_column', m, D.WC - D.WA * .14)
    for n, (q, p) in st.items(): s.add(n, q, p)
    s.add('ignition_barrel', b, None, None, k); s.add('ignition_key', o['key'], None, 'ignition_barrel', k); ped, br = o['ped']; s.add('pedal_box', br)
    for n, (q, p) in ped.items(): s.add(n, q, p)
    g, gp, bz, hb, hp, b2 = o['lev']; s.add('gear_lever', g, gp); s.add('handbrake', hb, hp); s.add('console', MB().join(bz).join(b2))
    for k, F in (('r', lambda m: m), ('l', L)): x = D.SEAT[0] * (1 if k == 'r' else -1); T = np.eye(4); T[0, 3] = x; s.add('part_seat_' + k, F(o['seat']).moved(T), (x, D.SEAT[1], .22))
    s.add('part_bench_cushion', o['bench'][0], (0, -.67, .49)); s.add('part_bench_back', o['bench'][1], (0, -.87, .57)); s.add('belts', two('belt')); m, v, r, g, l = o['lin']; s.add('headliner', m); s.add('visors', v); s.add('part_heater_core', o['heat'], (.01, .56, .56)); s.add('cabin_fittings', r); s.add('mirror_glass_inside', g); s.add('light_dome', l, (0, sh.RF.y(-.12), sh.RF.z(1.365)))
    s.add('trim_pillars', under(two('pil'), .008)); s.add('trim_quarter', under(two('quarter'), .010)); s.add('trim_sills', two('sill')); s.add('parcel_shelf', o['shelf']); m, lv, H_, wd, W_, kn, P = o['card']
    for S_, F in (('r', lambda m: m), ('l', L)): k = F_ if S_ == 'l' else V(1, 1, 1); dh = h['door'] * k; D_ = 'hinge_door_' + S_; s.add('door_card_' + S_, F(m), dh, D_); s.add('door_pull_' + S_, F(lv), H_[:3, 3] * k, D_); s.add('winder_' + S_, F(wd), W_[:3, 3] * k, D_); s.add('lock_knob_' + S_, F(kn), P * k, D_)
def finish(s, opt): __import__('nonna_finish').finish(s, B_.screw)
STAGES = dict(skin=skin, trim=trim, chassis=chassis, inner=inner, bay=bay, cabin=cabin, finish=finish)
