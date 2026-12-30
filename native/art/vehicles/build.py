"""Builds one car. CAR=<name> says which, the Pico without it.

CAR=pico blender --background --factory-startup --python build.py -- [--only skin,trim,...] [--uv2] [--bake] [--blend] [--glb] [--shots view:mode,...] [--script file.py]

--uv2   lays out the paint atlas (also done by the next three)   --bake   shade with everything shut and everything open
--blend  saves <car>.blend beside this file
--glb   writes the full mesh to %TEMP%/<car>_cache/<car>_full.glb and the painted faces to <car>_faces.npz; then ship.sh thins it, paints masks and
        shade and puts the car into the game. Stages: skin, trim, chassis, inner, bay, cabin, finish. A car can replace or add stages in <car>_stages.py.
"""
import sys, os, time, pickle, hashlib, math, json
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import bpy, numpy as np
from kit import *
import car, car as sh
from car import NAME, CACHE, LAYOUT, DOORS, LID, own
from materials import MATS
def cached(name, fn, *mods):
    """Geometry of a stage, kept until one of its files changes."""
    h = hashlib.md5(b''.join(open(os.path.join(HERE, m + '.py'), 'rb').read() for m in ('kit', 'common_shape', 'fit', NAME + '_numbers', NAME + '_shape') + mods)).hexdigest()[:12]; p = os.path.join(CACHE, f'{name}_{h}.pkl')
    if os.path.exists(p): return pickle.load(open(p, 'rb'))
    t = time.time(); r = fn(); pickle.dump(r, open(p, 'wb')); print(f'  built {name} in {time.time() - t:.1f}s'); return r
EXTRA = (['common_doors'] if DOORS == 4 else []) + (['common_trunk'] if LID == 'trunk' else [])          # shared files only some cars use
HINGE = {}                                              # filled as parts are placed; written to the data file
def mir(M): F = np.diag([-1, 1, 1, 1.]); return F @ M @ F

def hinge_points():
    """Hinge lines, in space."""
    z = sh.DR.z(.55); P, _ = sh.SIDE(np.array([[sh.YD - .004, z]])); door = V(P[0][0] - .016, sh.YD + .006, z + .01)
    h = dict(door=door, hood=V(*sh.HINGE_HOOD), hatch=V(*sh.HINGE_HATCH))
    if DOORS == 4: P, _ = sh.SIDE(np.array([[sh.YE - .004, z]])); h['door_r'] = V(P[0][0] - .016, sh.YE + .006 - .012, z + .01)
    return h

def skin(s, opt):
    d = cached('skins', own('skin').skins, 'common_skin', NAME + '_skin'); h = hinge_points(); s.h = h
    s.add('body_side_r', d['side_r']); s.add('body_side_l', d['side_l'].mirrored()); s.add('body_roof', d['roof']); m = MB(); m.join(d['nose']); m.join(d['tail']); s.add('body_ends', m)
    if 'back' in d: s.add('body_back', d['back'])
    s.add('fender_r', d['fender']); s.add('fender_l', d['fender'].mirrored()); s.add('hinge_hood', d['hood'], h['hood']); s.add('hinge_' + LID, d[LID], h['hatch'])
    s.add('hinge_door_r', d['door'], h['door']); s.add('hinge_door_l', d['door'].mirrored(), h['door'] * [-1, 1, 1])
    if DOORS == 4: s.add('hinge_door_rr', d['door_r'], h['door_r']); s.add('hinge_door_rl', d['door_r'].mirrored(), h['door_r'] * [-1, 1, 1])
    fl = sh.flap_loop(); P, _ = sh.SIDE(np.array([[-1.300, .745]]) if sh.UN.same else np.array([[fl[:, 0].max(), (fl[:, 1].min() + fl[:, 1].max()) / 2]])); s.add('hinge_fuel', d['flap'], P[0] + V(-.003, .0, 0))
def trim(s, opt):
    T = own('trim')
    def make():
        o = {}; o['front'], F = T.bumper(True, T.BUMPER_F); o['rear'], R = T.bumper(False, T.BUMPER_R); o.update(T.lamps_front()); o.update(T.lamps_rear()); o['grille'] = T.grille(); g, sl = T.glasses(); __import__('common_doors').glass(g, sl) if DOORS == 4 else None; o['g'] = g; o['s'] = sl; o['drip'] = T.drip(); o['rub_door'] = T.rub(*T.RUB[0]); o['rub_side'] = T.rub(*T.RUB[1]) if T.RUB[1] else MB(); o['rub_fender'] = T.rub(*T.RUB[2]); o['vent'] = T.vent(); o.update(T.more()) if hasattr(T, 'more') else None; o['handle'], o['flap'] = T.handle(*getattr(T, 'HANDLE', ()))
        o['mirror'], o['mirror_glass'], o['mirror_at'] = T.mirror(); o['cowl'] = T.cowl(); o['w1'] = T.wiper(*T.WIPERS['l']); o['w2'] = T.wiper(*T.WIPERS['r']); o['w3'] = T.wiper(*T.WIPERS['rear'], ch=sh.HATCH) if 'rear' in T.WIPERS else None; o['pf'], o['pff'], o['Mf'] = T.plate_no(True, T.PLATES[0]); o['pr'], o['prf'], o['Mr'] = T.plate_no(False, T.PLATES[1]); o['aerial'] = T.aerial(); return o
    o = cached('trim', make, 'common_trim', 'common_lamps', NAME + '_trim', *EXTRA); h = s.h; L = lambda m: m.mirrored(); f = V(-1, 1, 1)
    [o[k].join(o[j]) for k, j in (('front', 'strip_f'), ('rear', 'strip_r')) if j in o]; s.add('bumper_front', o['front']); s.add('bumper_rear', o['rear']); s.add('grille', o['grille']); s.add('cowl_grille', o['cowl']); 'roof_rack' in o and s.add('roof_rack', o['roof_rack'])
    for k in ('lamp_front_r', 'light_head_r', 'glass_head_r', 'lamp_rear_r', 'light_brake_r', 'light_reverse_r', 'light_tail_r'): c = np.vstack([q['P'][np.unique(q['F'])] for q in o[k].p]).mean(0); s.add(k, o[k], c); s.add(k[:-1] + 'l', L(o[k]), c * f)
    for k, l in (('light_indicator_fr', 'light_indicator_fl'), ('light_indicator_rr', 'light_indicator_rl')): c = np.vstack([q['P'][np.unique(q['F'])] for q in o[k].p]).mean(0); s.add(k, o[k], c); s.add(l, L(o[k]), c * f)
    s.add('glass_windshield', o['g']['glass_windshield']); s.add('part_seal_windshield', o['s']['seal_windshield']); (s.add('glass_rear', o['g']['glass_rear']), s.add('seal_rear_glass', o['s']['seal_rear_glass'])) if LID == 'trunk' else (s.add('glass_hatch', o['g']['glass_hatch'], h['hatch'], 'hinge_hatch'), s.add('seal_hatch_glass', o['s']['seal_hatch_glass'], h['hatch'], 'hinge_hatch'))
    if DOORS == 4: rear_doors_trim(s, o, T)
    for S_, F_ in (('r', lambda m: m), ('l', L)):
        k = f if S_ == 'l' else V(1, 1, 1); D = 'hinge_door_' + S_; dh = h['door'] * k; s.add('glass_quarter_' + S_, F_(o['g']['glass_quarter_r'])); s.add('seal_quarter_' + S_, F_(o['s']['seal_quarter_r'])); s.add('glass_door_' + S_, F_(o['g']['glass_door_r']), dh, D); m = MB(); m.join(F_(o['s']['seal_door_glass_r'])); m.join(F_(o['s']['seal_waist_r'])); s.add('seal_door_glass_' + S_, m, dh, D)
        s.add('drip_rail_' + S_, F_(o['drip'])); m = MB(); m.join(F_(o['rub_side'])); m.join(F_(o['rub_fender'])); m.join(F_(o['vent'])); s.add('trim_side_' + S_, m); s.add('trim_door_' + S_, F_(o['rub_door']), dh, D); s.add('handle_' + S_, F_(o['handle']), dh, D); c = np.vstack([q['P'][np.unique(q['F'])] for q in o['flap'].p]).max(0) * V(1, 0, 1) + V(-.012, -.43, 0); s.add('handle_flap_' + S_, F_(o['flap']), c * k, D); s.add('mirror_' + S_, F_(o['mirror']), o['mirror_at'] * k, D); s.add('mirror_glass_' + S_, F_(o['mirror_glass']), o['mirror_at'] * k, 'mirror_' + S_)
    for n, k, p in (('wiper_l', 'w1', None), ('wiper_r', 'w2', None), ('wiper_rear', 'w3', 'hinge_hatch')):
        if o[k] is None: continue
        m, b, nn = o[k]; s.add(n, m, None, p, xf(b, nn, (1, 0, 0)))
    m = MB(); m.join(o['pff']); s.add('plate_frame_f', m); m = MB(); m.join(o['prf']); q = getattr(T, 'PLATE_ON', 'hinge_hatch' if LID == 'hatch' else None); s.add('plate_frame_r', m, h['hatch'] if q else (0, 0, 0), q); s.add('plate_f', o['pf'], None, None, o['Mf']); s.add('plate_r', o['pr'], None, q, o['Mr']); s.add('aerial', o['aerial'])
    T.badges(s, h)
def rear_doors_trim(s, o, T):
    """Glass, seals, molding and handle of the rear doors. The handle is the one of the front door, moved back."""
    dh = s.h['door_r']
    import common_doors as D
    with D.rear(): hd, fl = T.handle(*getattr(T, 'HANDLE', ()))
    for S_ in 'rl':
        F_ = (lambda m: m) if S_ == 'r' else (lambda m: m.mirrored()); k = V(1, 1, 1) if S_ == 'r' else V(-1, 1, 1); p = 'hinge_door_r' + S_
        s.add('glass_door_r' + S_, F_(o['g']['glass_door_rr']), dh * k, p); s.add('seal_door_glass_r' + S_, F_(MB().join(o['s']['seal_door_glass_rr']).join(o['s']['seal_waist_rr'])), dh * k, p); s.add('handle_r' + S_, F_(hd), dh * k, p)
        if 'rub_door_r' in o: s.add('trim_door_r' + S_, F_(o['rub_door_r']), dh * k, p)
        c = np.vstack([q['P'][np.unique(q['F'])] for q in fl.p]); s.add('handle_flap_r' + S_, F_(fl), V(c[:, 0].max() - .012, c[:, 1].max(), c[:, 2].max()) * k, p)
def screw(s, fid, af, d, L, p, n, parent=None, nut=False):
    """One fastener as its own object, sharing one mesh per size. p: seat under the head, n: out of the hole."""
    if not hasattr(s, 'fm'): s.fm = {}
    k = f"{'nut' if nut else 'screw' if af == 0 else 'bolt'}_m{d}" + (f'_{af}' if af else '') + (f'_{L}' if af and not nut and 0 < L < 20 else '')          # a long one would come out on the other side
    if k not in s.fm: s.fm[k] = tomesh(k, fastener(af * 1e-3, d * 1e-3, L * 1e-3, nut), s)
    s.inst('bolt_' + fid, s.fm[k], xf(p, n, (1, 0, 0) if abs(n[0]) < .9 else (0, 1, 0)), parent)
def wheels(s, o, C):
    """Carriers, wheels, tires, caps and wheel bolts. Returns for every corner: key, right?, middle, name of the carrier, how to place a piece drawn around the wheel."""
    me = s.me = {}; s.spare = o['spare']; TURN = xf((0, 0, 0), (0, 0, 1), (-1, 0, 0)); out = []
    for key, right, c in (('fr', 1, C.CF), ('fl', 0, C.CF * V(-1, 1, 1)), ('rr', 1, C.CR), ('rl', 0, C.CR * V(-1, 1, 1))):
        B = np.eye(4); B[:3, 3] = c; W = B if right else B @ TURN; front = key[0] == 'f'; K = ('knuckle_' if front else 'carrier_') + key; s.empty(K, c); side = (lambda m: m) if right else (lambda m: m.mirrored()); at = lambda m, side=side, B=B: side(m).moved(B)
        for n, k in (('part_wheel_', 'rim'), ('tire_', 'tire'), ('cap_', 'cap')):
            if k not in me: me[k] = tomesh(k, o[k], s)
            s.inst(n + key, me[k], W, 'part_wheel_' + key if n != 'part_wheel_' else K)
        for i in range(4):
            a = i * np.pi / 2 + np.pi / 4; Mb = W @ C.wm((0, .049 * np.cos(a), .049 * np.sin(a)), .0408)
            screw(s, f'wheel_{key}_{i+1}', 17, 12, 22, Mb[:3, 3], Mb[:3, 2], K)
        out.append((key, right, c, K, side, at))
    return out
def chassis(s, opt):
    """Engine across the front, front-wheel drive. What sits on a wheel is placed from the wheel, the rest is bent from the Pico to this car."""
    if LAYOUT != 'fwd': return __import__('common_' + LAYOUT).chassis(s, opt, sys.modules[__name__])
    import common_fwd as C
    f = V(-1, 1, 1); u = s.un; U = sh.UN; tb = lambda: dict(tire=C.to_size(C.tire()), spare=C.to_size(C.tire_spare()), rim=C.to_size((C.rim if C.RIM == 'steel' else C.rim_cast)()), cap=C.to_size((C.wheelcap if C.PLAIN_CAP else C.cap_own)()), disc=C.disc(), cal=C.caliper(), hubf=C.hub_front(), drum=C.drum(), shoes=C.shoes(), hubr=C.hub_rear(), rack=C.rack(), sub=C.subframe(), arb=C.antiroll(), beam=C.beam(), shock=C.shock(), ex=C.exhaust(), tank=C.tank(), lines=C.lines())
    o = cached('chassis', tb, 'common_wheels', 'common_fwd', NAME + '_trim')
    for key, right, c, K, side, at in wheels(s, o, C):
        front = key[0] == 'f'
        if front:
            s.add('part_hub_' + key, at(o['hubf']), c, K); s.add('part_disc_' + key, at(o['disc']), c, K); s.add('part_caliper_' + key, at(o['cal'][0]), c, K); s.add('part_pads_' + key, at(C.pads(o['cal'][1])), c, K)
            k = V(1, 1, 1) if right else f; top, bot = U.v(.535, 1.165, .752), U.v(.5745, 1.1745, .345); st, M, L_ = C.strut(top, bot); s.add('part_strut_' + key, side(st), bot * k, K); cz = C.coil(M, .0590, .197, L_ - .034, 4.6, .0060); s.strut = (M, L_); s.add('part_spring_' + key, side(cz), (bot + (top - bot) * .6) * k, K)
            s.add('part_arm_' + key, side(C.arm_front(C.CF + V(-.026, 0, -.112), U.v(.398, 1.250, .212), U.v(.398, .990, .212))), U.v(.398, 1.12, .212) * k); s.add('part_tie_rod_' + key, side(C.tie_rod(C.CF + C.TIE)), U.v(.405, *C.RACK[1:]) * k); s.add('part_driveshaft_' + key, side(C.driveshaft(-.083 if right else .232, C.CF)), c)
        else:
            k = V(1, 1, 1) if right else f; s.add('part_hub_' + key, at(o['hubr']), c, K); s.add('part_shoes_' + key, at(o['shoes']), c, K); s.add('part_drum_' + key, at(o['drum']), c, K); s.add('part_shock_' + key, side(C.UN.warp(o['shock'])), U.p(C.SHOCK_LO) * k); s.add('part_spring_' + key, side(C.coil(xf(U.v(.405, -1.100, .243), (0, 0, 1)), .052, 0, .166, 4.2, .0060, r1=.058)), U.v(.405, -1.10, .243) * k)
    u.add('part_rack', o['rack'], C.RACK, way='warp'); u.add('part_subframe', o['sub'], (0, .955, .21), way='warp'); u.add('part_antiroll', o['arb'], (0, .888, .266), way='warp'); u.add('part_beam', o['beam'], (0, C.PIV[1], C.PIV[2]), way='warp'); ex, tip, td, seats = o['ex']; s.seats = seats
    for k, (m, p) in ex.items(): u.add(k, m, p, way='warp')
    s.empty('mount_exhaust_front', U.p(C.EX[0])); s.empty('mount_engine', U.v(.10, 1.306, .345)); s.empty('mount_exhaust_tip', None, None, xf(U.p(tip), td)); u.add('part_tank', o['tank'], (-.175, -.765, .34), way='warp'); u.add('body_lines', o['lines'], way='warp')
def inner(s, opt):
    import common_inner as I
    def make():
        o = {}; o['jamb'], o['jseal'] = I.jamb(); o['door'] = I.door_inner(); o['latch_d'], o['latch_b'] = I.latch(); o['hood'] = I.hood_inner(); o['hatch'] = I.hatch_inner() if LID != 'trunk' else None; o['bay_side'] = I.bay_side(); o['bay_front'] = I.bay_front(); o['fire'] = I.firewall(); o['floor'], o['trunk'] = I.floor(); o['rail'] = I.rails(); o['sill'] = I.sills(); o['arch_r'] = I.rear_arch(); 
        if LID == 'trunk': import common_trunk as K; o['rear'], o['rseal'] = K.trunk_body(); o['lid'], o['arms'] = K.lid_inner()
        else: o['rear'], o['rseal'] = I.rear_body()
        if DOORS == 4: import common_doors as D; o['jamb_r'], o['jseal_r'], o['door_r'], o['latch_dr'], o['latch_br'] = D.inner(); o['pan'] = D.pan_side()
        return o
    o = cached('inner', make, 'common_inner', *EXTRA); h = s.h; f = V(-1, 1, 1); L = lambda m: m.mirrored(); two = lambda k: MB().join(o[k]).join(L(o[k]))
    four = DOORS == 4; s.add('body_shuts', two('jamb').join(two('jamb_r').join(two('pan')) if four else MB()).join(two('sill'))); s.add('seal_doors', two('jseal').join(two('jseal_r') if four else MB())); s.add('body_front', two('bay_side').join(o['bay_front']).join(o['fire'])); s.add('body_floor', o['floor']); s.add('body_trunk', MB().join(o['trunk']).join(two('arch_r')).join(o['rear'])); s.add('seal_' + LID, o['rseal']); s.add('body_strikers', two('latch_b').join(two('latch_br') if four else MB()))
    s.un.add('part_rail_r', o['rail'], (.400, .05, .197), way='warp'); s.un.add('part_rail_l', L(o['rail']), (-.400, .05, .197), way='warp'); s.add('hood_inner', o['hood'], h['hood'], 'hinge_hood'); (s.add('hatch_inner', o['hatch'], h['hatch'], 'hinge_hatch') if LID != 'trunk' else (s.add('trunk_inner', o['lid'], h['hatch'], 'hinge_trunk'), s.add('trunk_arms', o['arms'], h['hatch'], 'hinge_trunk')))
    for S_, F_ in (('r', lambda m: m), ('l', L)): dh = h['door'] * (f if S_ == 'l' else 1); s.add('door_inner_' + S_, F_(o['door']), dh, 'hinge_door_' + S_); s.add('door_latch_' + S_, F_(o['latch_d']), dh, 'hinge_door_' + S_)
    for S_, F_ in (('r', lambda m: m), ('l', L)) if four else (): dh = h['door_r'] * (f if S_ == 'l' else 1); s.add('door_inner_r' + S_, F_(o['door_r']), dh, 'hinge_door_r' + S_); s.add('door_latch_r' + S_, F_(o['latch_dr']), dh, 'hinge_door_r' + S_)
def bay(s, opt):
    import common_bay as B
    fwd = LAYOUT == 'fwd'; u = s.un; BAT = V(.343, .906, .612); RAD = V(B.RX0 / 2 + B.RX1 / 2, B.RY, B.RZ0)             # battery and radiator with what hangs on them move as one
    def make():
        o = {}; o['bat'] = B.battery(); o['rad'] = B.radiator(1 if fwd else __import__('common_' + LAYOUT).LOW); o['fan'] = B.fan(); o['bot'] = B.bottles(); o['brk'] = B.brakes(); o['fuse'] = B.fusebox(); o['loom'] = B.harness(None if fwd else __import__('common_' + LAYOUT).cables()); o['horn'] = B.horn(); o['stay'] = B.stay(); o['heat'] = B.heater_hoses(); o['mounts'] = B.mounts(); o['stick'] = B.stickers()
        o['top'] = B.hose([(B.RX0 + .020, B.RY - .036, B.RZ1 - .055), (B.RX0 + .020, B.RY - .078, B.RZ1 - .053), (-.240, 1.500, .588), (-.130, 1.478, .609), (-.106, 1.440, .6025), (-.106, 1.398, .5925)], .0192); o['bottom'] = B.hose([(B.RX1 + .013, B.RY, B.RZ0 + .045), (.250, B.RY, .343), (.292, 1.600, .392), (.303, 1.572, .446), (.300, 1.525, .4665), (.300, 1.468, .4605)], .0180); return o
    o = cached('bay', make, 'common_bay', 'common_' + LAYOUT, 'common_inner', 'common_wheels'); b, t, cl, leads, ends, c0, c1 = o['bat']; u.add('part_battery', b, BAT, way='move'); u.add('body_battery_tray', t, way='move', near=BAT); u.add('part_battery_clamp', cl, (.343, .906, .794), way='move', near=BAT)
    for k in leads: u.add('part_battery_lead_' + k, leads[k], ends[k], way='move', near=BAT); n = 'battery_lead_%s_1' % k; screw(s, n, 10, 6, 14, u.seat(n, ends[k] + V(.011 if k == 'pos' else -.011, .020, 0)), V(1 if k == 'pos' else -1, 0, 0), None, True)
    screw(s, 'battery_clamp_1', 10, 6, 0, u.seat('battery_clamp_1', c0), V(0, 0, 1), None, True); screw(s, 'battery_clamp_2', 10, 6, 0, u.seat('battery_clamp_2', c1), V(0, 0, 1), None, True); u.add('part_radiator', o['rad'], RAD, way='move'); u.add('part_fan', o['fan'][0], B.FAN, way='move', near=RAD); u.add('fan_blades', o['fan'][1], (0, 0, 0), 'part_fan', xf(B.FAN, (0, -1, 0), (1, 0, 0)), way='move', near=RAD)
    q = None if fwd else __import__('common_' + LAYOUT).bay_parts(s)
    if fwd: u.add('part_hose_top', o['top'], (-.27, 1.46, .565), way='warp'); u.add('part_hose_bottom', o['bottom'], (.25, 1.49, .36), way='warp')
    else: [s.add('part_' + k, *q[k]) for k in ('hose_top', 'hose_bottom')]
    u.add('part_coolant_tank', o['bot'][0], (.085, .862, .728), way='move'); u.add('part_washer_bottle', o['bot'][1], (-.432, 1.555, .560), way='move'); m, r, c = o['brk']; u.add('part_brake_servo', m, c, way='move'); u.add('part_brake_reservoir', r, c + V(0, .148, .03), way='move', near=c); fy = float(sh.UN.y(.905)); own('numbers').PLACE.setdefault('part_fuse_box', (float(sh.UN.x(-.605)), fy, float(sh.zs(fy)) - .0285)); u.add('part_fuse_box', o['fuse'], (-.605, .905, .741), way='move'); s.add('part_loom', o['loom'], (0, .82, .80)); u.add('part_horn', o['horn'], (.30, 1.69, .435), way='move')
    s.add('hood_stay', o['stay'][0], o['stay'][2]); s.add('hood_stay_clip', o['stay'][1]); u.add('part_hose_heater', o['heat']['part_hose_heater'], (.145, .806, .64), way='warp') if fwd else s.add('part_hose_heater', *q['hose_heater']); u.add('body_engine_mounts', o['mounts'], way='warp') if fwd else s.add('body_engine_mounts', q['mounts']); s.add('label_vin', o['stick'])
def cabin(s, opt):
    K = own('dash'); LOAD = getattr(own('numbers'), 'LOAD', False); r_ = s.rm; four = DOORS == 4; TK = __import__('common_trunk') if LID == 'trunk' else None; D = __import__('common_doors') if four else None
    def make():
        o = {}; o['carpet'] = K.carpet(); o['mats'] = K.mats(); o['dash'] = K.dash(); o['stack'] = K.stack(); o['cl'] = K.cluster(); o['nl'] = K.needle(.036); o['ns'] = K.needle(.017, .0020, .005); o['wheel'] = K.wheel(); o['col'] = K.column(); o['ped'] = K.pedals(); o['lev'] = K.levers(); o['seat'] = K.seat(); o['bench'] = K.bench(); o['belt'] = K.belts(); o['lin'] = K.lining(); o['pil'] = K.pillars() if not four else D.moldings(TK.BACK_IN() if TK else K.back_in() if LOAD else None); o['quarter'] = K.quarter() if not four else D.bolster(); o['sill'] = K.sill_trim() if not four else K.sill_trim().join(D.sill()); o['card_r'] = D.card() if four else None; o['frame'] = TK.window_frame() if TK else None; o['card'] = K.card(); (o.update(zip(('shelf', 'board', 'load'), K.load_area())) if LOAD else o.update(shelf=TK.shelf() if TK else K.shelf(), board=K.trunk())); return o
    o = cached('cabin', make, 'common_cabin', 'common_dash', 'common_inner', 'common_' + LAYOUT, NAME + '_dash', NAME + '_trim', *EXTRA); f = V(-1, 1, 1); L = lambda m: m.mirrored(); two = lambda k: MB().join(o[k]).join(L(o[k])); h = s.h
    r_.add('carpet', o['carpet'], way='warp'); r_.add('mats', o['mats'], way='warp'); s.add('dashboard', MB().join(o['dash']).join(o['stack'][0])); gb = K.glovebox(); s.add('hinge_glovebox', gb[0], gb[1]); s.add('radio', o['stack'][1], K.RADIO); m, lamps, gl = o['cl']; s.add('cluster', m, K.CL); s.add('glass_gauges', gl, K.CL, 'cluster')
    for k, (x, c) in lamps.items(): s.add('light_warn_' + k, x, c, 'cluster')
    for n, m, p, a in (('needle_speed', o['nl'], (-.082, -.002, .003), 128), ('needle_temp', o['ns'], (.062, .012, .003), 68), ('needle_fuel', o['ns'], (.062, -.022, .003), 68)): M = K.CLM @ xf(p); R = np.eye(4); c_, s_ = math.cos(math.radians(a)), math.sin(math.radians(a)); R[:2, :2] = [[c_, -s_], [s_, c_]]; M = M @ R; Q = M @ np.array([[1, 0, 0, 0], [0, 0, 1, 0], [0, -1, 0, 0], [0, 0, 0, 1.]]); s.add(n, m.moved(M), None, 'cluster', Q)
    s.add('part_steering_wheel', o['wheel'], None, None, K.WM_); m, st, b, k = o['col']; s.add('steering_column', m, K.WC - K.WA * .14)
    for n, (q, p) in st.items(): s.add(n, q, p)
    s.add('ignition_barrel', b, None, None, k); s.add('ignition_key', K.key(k), None, 'ignition_barrel', k); ped, br = o['ped']; box = V(-.392, .742, .565); r_.add('pedal_box', br, way='move', near=box)
    for n, (q, p) in ped.items(): r_.add(n, q, p, way='move', near=box)
    g, gp, bz, hb, hp, b2 = o['lev']; r_.add('gear_lever', g, gp, way='move'); r_.add('handbrake', hb, hp, way='move'); r_.add('console', MB().join(bz).join(b2), way='warp')
    T = np.eye(4); T[0, 3] = .34; r_.add('part_seat_r', o['seat'].moved(T), (.34, -.215, .270), way='move'); T = T.copy(); T[0, 3] = -.34; r_.add('part_seat_l', L(o['seat']).moved(T), (-.34, -.215, .270), way='move'); r_.add('part_bench_cushion', o['bench'][0], (0, -.735, .40), way='warp'); r_.add('part_bench_back', o['bench'][1], (0, -.975, .405), way='warp'); s.add('belts', two('belt'))
    m, v, r, g, l = o['lin']; s.add('headliner', m); s.add('visors', v); r_.add('part_heater_core', K.heater_core(), (.02, .690, .560), way='move'); s.add('cabin_fittings', r); s.add('mirror_glass_inside', g); s.add('light_dome', l, (0, sh.RF.y(-.12), sh.RF.z(1.365))); s.add('trim_pillars', two('pil')); r_.add('trim_quarter', two('quarter'), way='warp') if not four else s.add('trim_quarter', two('quarter').join(two('load')) if LOAD else two('quarter')); s.add('trim_sills', two('sill')); s.add('parcel_shelf', o['shelf']) if LOAD else r_.add('parcel_shelf', o['shelf'], (0, -1.125, .872), way='warp') if not TK else (s.add('parcel_shelf', o['shelf']), s.add('trim_rear_window', o['frame'])); s.add('trunk_board', o['board']) if LOAD else r_.add('trunk_board', o['board'], (0, -1.02, .426), way='warp')
    m, lv, H_, wd, W_, kn, P = o['card']
    for S_, F_ in (('r', lambda m: m), ('l', L)): k = f if S_ == 'l' else V(1, 1, 1); dh = h['door'] * k; D = 'hinge_door_' + S_; s.add('door_card_' + S_, F_(m), dh, D); s.add('door_pull_' + S_, F_(lv), H_[:3, 3] * k, D); s.add('winder_' + S_, F_(wd), W_[:3, 3] * k, D); s.add('lock_knob_' + S_, F_(kn), P * k, D)
    if four:
        m, lv, H_, wd, W_, kn, P = o['card_r']
        for S_, F_ in (('r', lambda m: m), ('l', L)): k = f if S_ == 'l' else V(1, 1, 1); dh = h['door_r'] * k; p = 'hinge_door_r' + S_; s.add('door_card_r' + S_, F_(m), dh, p); s.add('door_pull_r' + S_, F_(lv), H_[:3, 3] * k, p); s.add('winder_r' + S_, F_(wd), W_[:3, 3] * k, p); s.add('lock_knob_r' + S_, F_(kn), P * k, p)
    from common_inner import WELL
    M = xf(V(*WELL, sh.RM.z(.322)), (0, 0, 1)) @ np.array([[0, 0, 1, 0], [0, 1, 0, 0], [-1, 0, 0, 0], [0, 0, 0, 1.]]); 
    if 'rim' in s.me: s.inst('part_wheel_spare', s.me['rim'], M); s.add('tire_spare', s.spare.moved(M), None, 'part_wheel_spare', M)
STAGES = dict(skin=skin, trim=trim, chassis=chassis, inner=inner, bay=bay, cabin=cabin, finish=lambda s, opt: __import__('common_finish').finish(s, screw))
try: EX = own('stages')
except ModuleNotFoundError as e:
    if e.name != NAME + '_stages': raise
    EX = None
POSE = getattr(EX, 'POSE', {})
LIDS = {'hinge_hood': ('X', 1, 'hood'), 'hinge_hatch': ('X', -1, 'hatch'), 'hinge_trunk': ('X', -1, 'hatch'), 'hinge_engine': ('X', -1, 'hatch'), 'hinge_tailgate': ('X', 1, 'hatch'),
        'hinge_door_r': ('Z', 1, 'doors'), 'hinge_door_l': ('Z', -1, 'doors'), 'hinge_door_rr': ('Z', 1, 'doors'), 'hinge_door_rl': ('Z', -1, 'doors')}      # axis, direction, which angle turns it
def pose(s, hood=0, doors=0, hatch=0):
    """Opens what the car has. POSE in <car>_stages.py overrules single lids."""
    from mathutils import Matrix
    a = dict(hood=hood, doors=doors, hatch=hatch)
    for n, (ax, sg, k) in {**LIDS, **POSE}.items():
        if n in s.o: s.o[n].matrix_local = Matrix.Translation(s.world[n][:3, 3]) @ Matrix.Rotation(math.radians(sg * (min(a[k], 88) if n == 'hinge_tailgate' else a[k])), 4, ax)
    bpy.context.view_layer.update()
def export(s, path):
    pose(s); [print('repaired', o.name) for o in s.o.values() if o.type == 'MESH' and o.data.validate(clean_customdata=False)]; bpy.ops.export_scene.gltf(filepath=path, export_format='GLB', export_yup=True, export_apply=False, export_normals=True, export_texcoords=True, export_tangents=False, export_materials='EXPORT', export_image_format='AUTO', export_animations=False, export_skins=False, export_morph=False, export_cameras=False, export_lights=False, export_extras=False, export_vertex_color='NONE'); print('exported', round(os.path.getsize(path) / 1e6, 1), 'MB')
def main():
    a = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []; opt = {}
    for i, x in enumerate(a):
        if x.startswith('--'): opt[x[2:]] = a[i+1] if i + 1 < len(a) and not a[i+1].startswith('--') else True
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    s = Scene(NAME, {**MATS, **getattr(own('trim'), 'LOOK', {})}); s.un, s.rm = sh.Put(s, sh.UN), sh.Put(s, sh.RM); STAGES.update(getattr(EX, 'STAGES', {})); t = time.time()
    for k in (opt['only'].split(',') if 'only' in opt else STAGES): STAGES[k](s, opt)
    tri = {o.name: sum(len(p.vertices) - 2 for p in o.data.polygons) for o in bpy.data.objects if o.type == 'MESH'}; print('objects', len(bpy.data.objects), 'triangles', sum(tri.values()), 'time', round(time.time() - t, 1))
    if 'tris' in opt: print('\n'.join(f'{v:7d} {k}' for k, v in sorted(tri.items(), key=lambda x: -x[1])[:int(opt['tris'])]))
    if 'pose' in opt: pose(s, *map(float, opt['pose'].split(',')))
    if 'shots' in opt:
        import view
        for x in opt['shots'].split(','):
            v, m = (x.split(':') + ['clay'])[:2]; (view.cycles if m == 'cyc' else view.wire if m == 'wire' else view.bench)(v, f'{m}_{v}', **({} if m in ('cyc', 'wire') else dict(mode=m)))
    if {'uv2', 'glb', 'blend', 'bake'} & set(opt): import atlas; atlas.atlas(s, os.path.join(CACHE, NAME + '_faces.npz'))
    if 'bake' in opt: import bake; bake.shade(s, pose, CACHE)
    if 'glb' in opt: export(s, os.path.join(CACHE, NAME + '_full.glb'))
    if 'blend' in opt: bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, NAME + '.blend'), compress=True, relative_remap=True)
    if 'script' in opt: exec(open(opt['script']).read(), dict(globals(), s=s, opt=opt))
    return s, opt
if __name__ == '__main__': main()

