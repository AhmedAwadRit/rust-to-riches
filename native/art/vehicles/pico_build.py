"""Builds the Fazzari Pico.

blender --background --factory-startup --python pico_build.py -- [--only skin,trim,...] [--uv2] [--bake] [--blend] [--glb] [--shots view:mode,...] [--script file.py]

--uv2   lays out the paint atlas (also done by the next three)   --bake   shade with everything shut and everything open
--blend  saves pico.blend beside this file
--glb   writes the full mesh to %TEMP%/pico_cache/pico_full.glb and the painted faces to pico_faces.npz; then
        node slim.mjs thins it into native/assets/vehicles/pico.glb, and make_masks.py paints masks and shade.
"""
import sys, os, time, pickle, hashlib, math, json
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import bpy, numpy as np
from kit import *
import pico_shape as sh
CACHE = os.path.join(os.environ.get('TEMP', '/tmp'), 'pico_cache'); os.makedirs(CACHE, exist_ok=True)
MATS = {
    'paint_body': dict(c=(.50, .058, .042), r=.30), 'paint_under': dict(c=(.045, .043, .042), r=.85), 'plastic_black': dict(c=(.030, .031, .033), r=.62), 'rubber': dict(c=(.016, .016, .017), r=.78), 'black_void': dict(c=(.004, .004, .004), r=.95),
    'chrome': dict(c=(.75, .76, .78), m=1, r=.14), 'enamel_orange': dict(c=(.80, .19, .035), r=.25), 'steel_zinc': dict(c=(.60, .58, .50), m=1, r=.42), 'steel_bare': dict(c=(.45, .44, .42), m=1, r=.45), 'steel_disc': dict(c=(.58, .57, .55), m=1, r=.30), 'steel_black': dict(c=(.028, .028, .029), r=.55),
    'steel_wheel': dict(c=(.52, .53, .54), m=.55, r=.42), 'cast_iron': dict(c=(.17, .155, .145), m=.65, r=.72), 'alloy_cast': dict(c=(.50, .50, .49), m=.9, r=.55), 'exhaust_steel': dict(c=(.27, .235, .20), m=.8, r=.62), 'tank_steel': dict(c=(.05, .05, .05), r=.65), 'soot': dict(c=(.008, .008, .008), r=1), 'spring': dict(c=(.035, .045, .06), r=.45),
    'brake_line': dict(c=(.32, .30, .24), m=.8, r=.5), 'fuel_line': dict(c=(.06, .06, .06), r=.6), 'brass': dict(c=(.62, .44, .17), m=1, r=.4), 'pad_lining': dict(c=(.075, .068, .062), r=.9), 'tire_tread': dict(c=(.021, .021, .022), r=.88), 'tire_sidewall': dict(tex='tire_sidewall', ntex='tire_sidewall_n', c=(.025, .025, .026), r=.74),
    'glass_clear': dict(c=(.16, .21, .19), r=.03, a=.13), 'lens_clear': dict(c=(.90, .92, .92), r=.06, a=.20), 'lens_amber': dict(c=(.95, .30, .015), r=.10, a=.80), 'lens_red': dict(c=(.52, .010, .012), r=.10, a=.84), 'reflector': dict(c=(.88, .88, .87), m=1, r=.10), 'bulb_glass': dict(c=(.95, .93, .85), r=.05, a=.45), 'mirror': dict(c=(.22, .31, .42), m=.45, r=.05),
    'plastic_battery': dict(c=(.035, .036, .040), r=.5), 'lead': dict(c=(.38, .38, .39), m=.8, r=.6), 'label_battery': dict(tex='label_battery', c=(.75, .20, .10), r=.5), 'label_notes': dict(tex='label_notes', c=(.75, .73, .66), r=.45), 'label_vin': dict(tex='label_vin', c=(.62, .62, .60), m=.4, r=.4), 'cable_red': dict(c=(.45, .02, .015), r=.55), 'cable_black': dict(c=(.018, .018, .018), r=.55), 'tape_black': dict(c=(.020, .020, .021), r=.7), 'copper': dict(c=(.60, .30, .16), m=1, r=.45),
    'alloy_dull': dict(c=(.42, .43, .44), m=.8, r=.55), 'rad_core': dict(c=(.05, .05, .052), m=.4, r=.7), 'plastic_milk': dict(c=(.78, .77, .70), r=.42, a=.62), 'coolant': dict(c=(.04, .42, .22), r=.2), 'washer_fluid': dict(c=(.10, .30, .55), r=.2), 'brake_fluid': dict(c=(.50, .33, .08), r=.2), 'cap_blue': dict(c=(.02, .10, .35), r=.45), 'cap_yellow': dict(c=(.75, .50, .03), r=.45),
    'plastic_dash': dict(ntex='grain_n', ns=0.55, c=(.047, .041, .035), r=.74), 'plastic_dash_dark': dict(ntex='grain_n', ns=0.35, c=(.0125, .0118, .0112), r=.58), 'plastic_trim': dict(ntex='grain_n', ns=0.5, c=(.105, .098, .090), r=.74), 'plastic_ivory': dict(c=(.60, .57, .50), r=.5), 'lens_milk': dict(c=(.85, .83, .76), r=.35), 'plastic_steering': dict(c=(.026, .026, .028), r=.60), 'fabric_seat': dict(tex='fabric_seat', c=(.115, .125, .150), r=.95), 'vinyl': dict(ntex='grain_n', ns=0.8, c=(.044, .043, .043), r=.62), 'carpet': dict(tex='carpet', ntex='pile_n', ns=1.0, c=(.036, .035, .036), r=1), 'rubber_mat': dict(c=(.020, .020, .021), r=.75), 'rubber_pedal': dict(c=(.018, .018, .018), r=.7), 'headliner': dict(ntex='pile_n', ns=0.45, c=(.52, .49, .42), r=.95), 'webbing': dict(c=(.030, .030, .033), r=.8),
    'face_gauges': dict(tex='face_gauges', c=(.03, .03, .03), r=.6), 'face_heater': dict(tex='face_heater', c=(.03, .03, .03), r=.5), 'face_radio': dict(tex='face_radio', c=(.04, .04, .04), r=.4), 'face_knob': dict(tex='face_knob', c=(.05, .05, .05), r=.4), 'glass_gauges': dict(c=(.02, .02, .02), r=.04, a=.06), 'needle_red': dict(c=(.85, .13, .03), r=.4), 'lamp_red': dict(c=(.28, .02, .015), r=.4), 'lamp_green': dict(c=(.02, .20, .06), r=.4), 'lamp_blue': dict(c=(.02, .06, .28), r=.4), 'marking_white': dict(c=(.75, .75, .72), r=.5),
    'plastic_dash_top': dict(ntex='grain_n', ns=1.0, c=(.0165, .0158, .0150), r=.86), 'plastic_gloss': dict(c=(.0100, .0098, .0096), r=.24), 'plastic_vent': dict(ntex='grain_n', ns=0.3, c=(.032, .029, .025), r=.90), 'marking_white': dict(c=(.70, .69, .65), r=.55),
    'collision': dict(c=(.2, .7, .3), a=.3),
    'plate': dict(tex='plate', c=(.82, .82, .78), r=.45),
}
def cached(name, fn, *mods):
    h = hashlib.md5(b''.join(open(os.path.join(HERE, m + '.py'), 'rb').read() for m in ('kit', 'pico_shape') + mods)).hexdigest()[:12]; p = os.path.join(CACHE, f'{name}_{h}.pkl')
    if os.path.exists(p): return pickle.load(open(p, 'rb'))
    t = time.time(); r = fn(); pickle.dump(r, open(p, 'wb')); print(f'  built {name} in {time.time() - t:.1f}s'); return r
HINGE = {}                                              # filled as parts are placed; written to the data file
def mir(M): F = np.diag([-1, 1, 1, 1.]); return F @ M @ F

def hinge_points():
    """Hinge lines, in space."""
    P, _ = sh.SIDE(np.array([[sh.YD - .004, .55]])); door = V(P[0][0] - .016, sh.YD + .006, .56)
    hood = V(0, .842, .872); hatch = V(0, -1.425, 1.368); return dict(door=door, hood=hood, hatch=hatch)

def skin(s, opt):
    import pico_skin
    d = cached('skins', pico_skin.skins, 'pico_skin'); h = hinge_points(); s.h = h
    s.add('body_side_r', d['side_r']); s.add('body_side_l', d['side_l'].mirrored()); s.add('body_roof', d['roof']); m = MB(); m.join(d['nose']); m.join(d['tail']); s.add('body_ends', m)
    s.add('fender_r', d['fender']); s.add('fender_l', d['fender'].mirrored()); s.add('hinge_hood', d['hood'], h['hood']); s.add('hinge_hatch', d['hatch'], h['hatch'])
    s.add('hinge_door_r', d['door'], h['door']); s.add('hinge_door_l', d['door'].mirrored(), h['door'] * [-1, 1, 1]); P, _ = sh.SIDE(np.array([[-1.300, .745]])); s.add('hinge_fuel', d['flap'], P[0] + V(-.003, .0, 0))
def trim(s, opt):
    import pico_trim as T
    def make():
        o = {}; o['front'], F = T.bumper(True); o['rear'], R = T.bumper(False); o.update(T.lamps_front()); o.update(T.lamps_rear()); o['grille'] = T.grille(); g, sl = T.glasses(); o['g'] = g; o['s'] = sl; o['drip'] = T.drip(); o['rub_door'] = T.rub(.644, -.519); o['rub_side'] = T.rub(-.541, -.835); o['rub_fender'] = T.rub(.835, .666); o['vent'] = T.vent(); o['handle'], o['flap'] = T.handle()
        o['mirror'], o['mirror_glass'], o['mirror_at'] = T.mirror(); o['cowl'] = T.cowl(); o['w1'] = T.wiper((-.40, .9130), (0, 0), ((-.600, .940), (-.130, .934))); o['w2'] = T.wiper((.115, .9130), (0, 0), ((-.080, .950), (.390, .938))); o['w3'] = T.wiper((.0, .905), (0, 0), ((-.075, .957), (.245, .957)), ch=sh.HATCH); o['pf'], o['pff'], o['Mf'] = T.plate_no(True); o['pr'], o['prf'], o['Mr'] = T.plate_no(False); o['aerial'] = T.aerial(); return o
    o = cached('trim', make, 'pico_trim', 'pico_skin'); h = s.h; L = lambda m: m.mirrored(); f = V(-1, 1, 1)
    s.add('bumper_front', o['front']); s.add('bumper_rear', o['rear']); s.add('grille', o['grille']); s.add('cowl_grille', o['cowl'])
    for k in ('lamp_front_r', 'light_head_r', 'glass_head_r', 'lamp_rear_r', 'light_brake_r', 'light_reverse_r', 'light_tail_r'): c = np.vstack([q['P'][np.unique(q['F'])] for q in o[k].p]).mean(0); s.add(k, o[k], c); s.add(k[:-1] + 'l', L(o[k]), c * f)
    for k, l in (('light_indicator_fr', 'light_indicator_fl'), ('light_indicator_rr', 'light_indicator_rl')): c = np.vstack([q['P'][np.unique(q['F'])] for q in o[k].p]).mean(0); s.add(k, o[k], c); s.add(l, L(o[k]), c * f)
    s.add('glass_windshield', o['g']['glass_windshield']); s.add('part_seal_windshield', o['s']['seal_windshield']); s.add('glass_hatch', o['g']['glass_hatch'], h['hatch'], 'hinge_hatch'); s.add('seal_hatch_glass', o['s']['seal_hatch_glass'], h['hatch'], 'hinge_hatch')
    for S_, F_ in (('r', lambda m: m), ('l', L)):
        k = f if S_ == 'l' else V(1, 1, 1); D = 'hinge_door_' + S_; dh = h['door'] * k; s.add('glass_quarter_' + S_, F_(o['g']['glass_quarter_r'])); s.add('seal_quarter_' + S_, F_(o['s']['seal_quarter_r'])); s.add('glass_door_' + S_, F_(o['g']['glass_door_r']), dh, D); m = MB(); m.join(F_(o['s']['seal_door_glass_r'])); m.join(F_(o['s']['seal_waist_r'])); s.add('seal_door_glass_' + S_, m, dh, D)
        s.add('drip_rail_' + S_, F_(o['drip'])); m = MB(); m.join(F_(o['rub_side'])); m.join(F_(o['rub_fender'])); m.join(F_(o['vent'])); s.add('trim_side_' + S_, m); s.add('trim_door_' + S_, F_(o['rub_door']), dh, D); s.add('handle_' + S_, F_(o['handle']), dh, D); c = np.vstack([q['P'][np.unique(q['F'])] for q in o['flap'].p]).max(0) * V(1, 0, 1) + V(-.012, -.43, 0); s.add('handle_flap_' + S_, F_(o['flap']), c * k, D); s.add('mirror_' + S_, F_(o['mirror']), o['mirror_at'] * k, D); s.add('mirror_glass_' + S_, F_(o['mirror_glass']), o['mirror_at'] * k, 'mirror_' + S_)
    for n, k, p in (('wiper_l', 'w1', None), ('wiper_r', 'w2', None), ('wiper_rear', 'w3', 'hinge_hatch')): m, b, nn = o[k]; s.add(n, m, None, p, xf(b, nn, (1, 0, 0)))
    m = MB(); m.join(o['pff']); s.add('plate_frame_f', m); m = MB(); m.join(o['prf']); s.add('plate_frame_r', m, h['hatch'], 'hinge_hatch'); s.add('plate_f', o['pf'], None, None, o['Mf']); s.add('plate_r', o['pr'], None, 'hinge_hatch', o['Mr']); s.add('aerial', o['aerial'])
    M = sh.on(sh.FACE, (0, .621), .003, V(-1, 0, 0)); s.add('badge_front', T.badge(M, .92), None, None, M)
    M = sh.on(sh.HATCH, (-.505, .835), .0005, V(1, 0, 0)); m, w = T.letters('Pico', M, .040); m2, _ = T.letters('1.1 S', sh.on(sh.HATCH, (.375, .835), .0005, V(1, 0, 0)), .028); m.join(m2); M3 = sh.on(sh.HATCH, (0, .845), .0005, V(1, 0, 0)); m.join(T.badge(M3, .72)); s.add('badge_rear', m, h['hatch'], 'hinge_hatch')
def screw(s, fid, af, d, L, p, n, parent=None, nut=False):
    """One fastener as its own object, sharing one mesh per size. p: seat under the head, n: out of the hole."""
    if not hasattr(s, 'fm'): s.fm = {}
    k = f"{'nut' if nut else 'screw' if af == 0 else 'bolt'}_m{d}" + (f'_{af}' if af else '')
    if k not in s.fm: s.fm[k] = tomesh(k, fastener(af * 1e-3, d * 1e-3, L * 1e-3, nut), s)
    s.inst('bolt_' + fid, s.fm[k], xf(p, n, (1, 0, 0) if abs(n[0]) < .9 else (0, 1, 0)), parent)
def chassis(s, opt):
    import pico_chassis as C
    f = V(-1, 1, 1); tb = lambda: dict(tire=C.tire(), spare=C.tire_spare(), rim=C.rim(), cap=C.wheelcap(), disc=C.disc(), cal=C.caliper(), hubf=C.hub_front(), drum=C.drum(), shoes=C.shoes(), hubr=C.hub_rear(), rack=C.rack(), sub=C.subframe(), arb=C.antiroll(), beam=C.beam(), shock=C.shock(), ex=C.exhaust(), tank=C.tank(), lines=C.lines())
    o = cached('chassis', tb, 'pico_chassis'); me = s.me = {}; TURN = xf((0, 0, 0), (0, 0, 1), (-1, 0, 0))
    for key, right, c in (('fr', 1, C.CF), ('fl', 0, C.CF * f), ('rr', 1, C.CR), ('rl', 0, C.CR * f)):
        B = np.eye(4); B[:3, 3] = c; W = B if right else B @ TURN; front = key[0] == 'f'; K = ('knuckle_' if front else 'carrier_') + key; s.empty(K, c); side = (lambda m: m) if right else (lambda m: m.mirrored()); at = lambda m: side(m).moved(B)
        for n, k in (('part_wheel_', 'rim'), ('tire_', 'tire'), ('cap_', 'cap')):
            if k not in me: me[k] = tomesh(k, o[k], s)
            s.inst(n + key, me[k], W, 'part_wheel_' + key if n != 'part_wheel_' else K)
        for i in range(4):
            a = i * np.pi / 2 + np.pi / 4; Mb = W @ C.wm((0, .049 * np.cos(a), .049 * np.sin(a)), .0408)
            screw(s, f'wheel_{key}_{i+1}', 17, 12, 22, Mb[:3, 3], Mb[:3, 2], K)
        if front:
            s.add('part_hub_' + key, at(o['hubf']), c, K); s.add('part_disc_' + key, at(o['disc']), c, K); s.add('part_caliper_' + key, at(o['cal'][0]), c, K); s.add('part_pads_' + key, at(C.pads(o['cal'][1])), c, K)
            k = V(1, 1, 1) if right else f; top, bot = V(.535, 1.165, .752), V(.5745, 1.1745, .345); st, M, L_ = C.strut(top, bot); s.add('part_strut_' + key, side(st), bot * k, K); cz = C.coil(M, .0590, .197, L_ - .034, 4.6, .0060); s.strut = (M, L_); s.add('part_spring_' + key, side(cz), (bot + (top - bot) * .6) * k, K)
            s.add('part_arm_' + key, side(C.arm_front(C.CF + V(-.026, 0, -.112), V(.398, 1.250, .212), V(.398, .990, .212))), V(.398, 1.12, .212) * k); s.add('part_tie_rod_' + key, side(C.tie_rod(C.CF + V(-.062, -.128, .010))), V(.405, *C.RACK[1:]) * k); s.add('part_driveshaft_' + key, side(C.driveshaft(-.083 if right else .232, C.CF)), c)
        else:
            k = V(1, 1, 1) if right else f; s.add('part_hub_' + key, at(o['hubr']), c, K); s.add('part_shoes_' + key, at(o['shoes']), c, K); s.add('part_drum_' + key, at(o['drum']), c, K); s.add('part_shock_' + key, side(o['shock']), C.SHOCK_LO * k); s.add('part_spring_' + key, side(C.coil(xf((.405, -1.100, .243), (0, 0, 1)), .052, 0, .166, 4.2, .0060, r1=.058)), V(.405, -1.10, .243) * k)
    s.add('part_rack', o['rack'], C.RACK); s.add('part_subframe', o['sub'], (0, .955, .21)); s.add('part_antiroll', o['arb'], (0, .888, .266)); s.add('part_beam', o['beam'], (0, C.PIV[1], C.PIV[2])); ex, tip, td, seats = o['ex']; s.seats = seats
    for k, (m, p) in ex.items(): s.add(k, m, p)
    s.empty('mount_exhaust_front', C.EX[0]); s.empty('mount_engine', (.10, 1.306, .345)); s.empty('mount_exhaust_tip', None, None, xf(tip, td)); s.add('part_tank', o['tank'], (-.175, -.765, .34)); s.add('body_lines', o['lines'])
def inner(s, opt):
    import pico_inner as I
    def make():
        o = {}; o['jamb'], o['jseal'] = I.jamb(); o['door'] = I.door_inner(); o['latch_d'], o['latch_b'] = I.latch(); o['hood'] = I.hood_inner(); o['hatch'] = I.hatch_inner(); o['bay_side'] = I.bay_side(); o['bay_front'] = I.bay_front(); o['fire'] = I.firewall(); o['floor'], o['trunk'] = I.floor(); o['rail'] = I.rails(); o['sill'] = I.sills(); o['arch_r'] = I.rear_arch(); o['rear'], o['rseal'] = I.rear_body(); return o
    o = cached('inner', make, 'pico_inner', 'pico_skin'); h = s.h; f = V(-1, 1, 1); L = lambda m: m.mirrored(); two = lambda k: MB().join(o[k]).join(L(o[k]))
    s.add('body_shuts', two('jamb').join(two('sill'))); s.add('seal_doors', two('jseal')); s.add('body_front', two('bay_side').join(o['bay_front']).join(o['fire'])); s.add('body_floor', MB().join(o['floor'])); s.add('body_trunk', MB().join(o['trunk']).join(two('arch_r')).join(o['rear'])); s.add('seal_hatch', o['rseal']); s.add('body_strikers', two('latch_b'))
    s.add('part_rail_r', o['rail'], (.400, .05, .197)); s.add('part_rail_l', L(o['rail']), (-.400, .05, .197)); s.add('hood_inner', o['hood'], h['hood'], 'hinge_hood'); s.add('hatch_inner', o['hatch'], h['hatch'], 'hinge_hatch')
    for S_, F_ in (('r', lambda m: m), ('l', L)): dh = h['door'] * (f if S_ == 'l' else 1); s.add('door_inner_' + S_, F_(o['door']), dh, 'hinge_door_' + S_); s.add('door_latch_' + S_, F_(o['latch_d']), dh, 'hinge_door_' + S_)
def bay(s, opt):
    import pico_bay as B
    def make():
        o = {}; o['bat'] = B.battery(); o['rad'] = B.radiator(); o['fan'] = B.fan(); o['bot'] = B.bottles(); o['brk'] = B.brakes(); o['fuse'] = B.fusebox(); o['loom'] = B.harness(); o['horn'] = B.horn(); o['stay'] = B.stay(); o['heat'] = B.heater_hoses(); o['mounts'] = B.mounts(); o['stick'] = B.stickers()
        o['top'] = B.hose([(B.RX0 + .020, B.RY - .036, B.RZ1 - .055), (B.RX0 + .020, B.RY - .078, B.RZ1 - .053), (-.240, 1.500, .588), (-.130, 1.478, .609), (-.106, 1.440, .6025), (-.106, 1.398, .5925)], .0192); o['bottom'] = B.hose([(B.RX1 + .013, B.RY, B.RZ0 + .045), (.250, B.RY, .343), (.292, 1.600, .392), (.303, 1.572, .446), (.300, 1.525, .4665), (.300, 1.468, .4605)], .0180); return o
    o = cached('bay', make, 'pico_bay', 'pico_inner', 'pico_chassis'); b, t, cl, leads, ends, c0, c1 = o['bat']; s.add('part_battery', b, (.343, .906, .612)); s.add('body_battery_tray', t); s.add('part_battery_clamp', cl, (.343, .906, .794))
    for k in leads: s.add('part_battery_lead_' + k, leads[k], ends[k]); screw(s, 'battery_lead_%s_1' % k, 10, 6, 14, ends[k] + V(.011 if k == 'pos' else -.011, .020, 0), V(1 if k == 'pos' else -1, 0, 0), None, True)
    screw(s, 'battery_clamp_1', 10, 6, 0, c0, V(0, 0, 1), None, True); screw(s, 'battery_clamp_2', 10, 6, 0, c1, V(0, 0, 1), None, True); s.add('part_radiator', o['rad'], (B.RX0 / 2 + B.RX1 / 2, B.RY, B.RZ0)); s.add('part_fan', o['fan'][0], B.FAN); s.add('fan_blades', o['fan'][1], None, 'part_fan', xf(B.FAN, (0, -1, 0), (1, 0, 0)))
    s.add('part_hose_top', o['top'], (-.27, 1.46, .565)); s.add('part_hose_bottom', o['bottom'], (.25, 1.49, .36)); s.add('part_coolant_tank', o['bot'][0], (.085, .862, .728)); s.add('part_washer_bottle', o['bot'][1], (-.432, 1.555, .560)); m, r, c = o['brk']; s.add('part_brake_servo', m, c); s.add('part_brake_reservoir', r, c + V(0, .148, .03)); s.add('part_fuse_box', o['fuse'], (-.605, .905, .741)); s.add('part_loom', o['loom'], (0, .82, .80)); s.add('part_horn', o['horn'], (.30, 1.69, .435))
    s.add('hood_stay', o['stay'][0], o['stay'][2]); s.add('hood_stay_clip', o['stay'][1]); s.add('part_hose_heater', o['heat']['part_hose_heater'], (.145, .806, .64)); s.add('body_engine_mounts', o['mounts']); s.add('label_vin', o['stick'])
def cabin(s, opt):
    import pico_cabin as K
    def make():
        o = {}; o['carpet'] = K.carpet(); o['mats'] = K.mats(); o['dash'] = K.dash(); o['stack'] = K.stack(); o['cl'] = K.cluster(); o['nl'] = K.needle(.036); o['ns'] = K.needle(.017, .0020, .005); o['wheel'] = K.wheel(); o['col'] = K.column(); o['ped'] = K.pedals(); o['lev'] = K.levers(); o['seat'] = K.seat(); o['bench'] = K.bench(); o['belt'] = K.belts(); o['lin'] = K.lining(); o['pil'] = K.pillars(); o['quarter'] = K.quarter(); o['sill'] = K.sill_trim(); o['card'] = K.card(); o['shelf'] = K.shelf(); o['board'] = K.trunk(); return o
    o = cached('cabin', make, 'pico_cabin', 'pico_inner', 'pico_skin', 'pico_trim'); f = V(-1, 1, 1); L = lambda m: m.mirrored(); two = lambda k: MB().join(o[k]).join(L(o[k])); h = s.h
    s.add('carpet', o['carpet']); s.add('mats', o['mats']); s.add('dashboard', MB().join(o['dash']).join(o['stack'][0])); gb = K.glovebox(); s.add('hinge_glovebox', gb[0], gb[1]); s.add('radio', o['stack'][1], (0, .4385, .640)); m, lamps, gl = o['cl']; s.add('cluster', m, K.CL); s.add('glass_gauges', gl, K.CL, 'cluster')
    for k, (x, c) in lamps.items(): s.add('light_warn_' + k, x, c, 'cluster')
    for n, m, p, a in (('needle_speed', o['nl'], (-.082, -.002, .003), 128), ('needle_temp', o['ns'], (.062, .012, .003), 68), ('needle_fuel', o['ns'], (.062, -.022, .003), 68)): M = K.CLM @ xf(p); R = np.eye(4); c_, s_ = math.cos(math.radians(a)), math.sin(math.radians(a)); R[:2, :2] = [[c_, -s_], [s_, c_]]; M = M @ R; Q = M @ np.array([[1, 0, 0, 0], [0, 0, 1, 0], [0, -1, 0, 0], [0, 0, 0, 1.]]); s.add(n, m.moved(M), None, 'cluster', Q)
    s.add('part_steering_wheel', o['wheel'], None, None, K.WM_); m, st, b, k = o['col']; s.add('steering_column', m, K.WC - K.WA * .14)
    for n, (q, p) in st.items(): s.add(n, q, p)
    s.add('ignition_barrel', b, None, None, k); s.add('ignition_key', K.key(k), None, 'ignition_barrel', k); ped, br = o['ped']; s.add('pedal_box', br)
    for n, (q, p) in ped.items(): s.add(n, q, p)
    g, gp, bz, hb, hp, b2 = o['lev']; s.add('gear_lever', g, gp); s.add('handbrake', hb, hp); s.add('console', MB().join(bz).join(b2))
    T = np.eye(4); T[0, 3] = .34; s.add('part_seat_r', o['seat'].moved(T), (.34, -.215, .270)); T = T.copy(); T[0, 3] = -.34; s.add('part_seat_l', L(o['seat']).moved(T), (-.34, -.215, .270)); s.add('part_bench_cushion', o['bench'][0], (0, -.735, .40)); s.add('part_bench_back', o['bench'][1], (0, -.975, .405)); s.add('belts', two('belt'))
    m, v, r, g, l = o['lin']; s.add('headliner', m); s.add('visors', v); s.add('part_heater_core', K.heater_core(), (.02, .690, .560)); s.add('cabin_fittings', r); s.add('mirror_glass_inside', g); s.add('light_dome', l, (0, -.12, 1.365)); s.add('trim_pillars', two('pil')); s.add('trim_quarter', two('quarter')); s.add('trim_sills', two('sill')); s.add('parcel_shelf', o['shelf'], (0, -1.125, .872)); s.add('trunk_board', o['board'], (0, -1.02, .426))
    m, lv, H_, wd, W_, kn, P = o['card']
    for S_, F_ in (('r', lambda m: m), ('l', L)): k = f if S_ == 'l' else V(1, 1, 1); dh = h['door'] * k; D = 'hinge_door_' + S_; s.add('door_card_' + S_, F_(m), dh, D); s.add('door_pull_' + S_, F_(lv), H_[:3, 3] * k, D); s.add('winder_' + S_, F_(wd), W_[:3, 3] * k, D); s.add('lock_knob_' + S_, F_(kn), P * k, D)
    import pico_chassis as C
    M = xf((-.115, -1.385, .322), (0, 0, 1)) @ np.array([[0, 0, 1, 0], [0, 1, 0, 0], [-1, 0, 0, 0], [0, 0, 0, 1.]]); 
    if 'rim' in s.me: s.inst('part_wheel_spare', s.me['rim'], M); s.add('tire_spare', cached('chassis', None, 'pico_chassis')['spare'].moved(M), None, 'part_wheel_spare', M)
STAGES = dict(skin=skin, trim=trim, chassis=chassis, inner=inner, bay=bay, cabin=cabin, finish=lambda s, opt: __import__('pico_finish').finish(s, screw))
def pose(s, hood=0, doors=0, hatch=0):
    from mathutils import Matrix
    for n, ax, a in (('hinge_hood', 'X', hood), ('hinge_hatch', 'X', -hatch), ('hinge_door_r', 'Z', doors), ('hinge_door_l', 'Z', -doors)): o = s.o[n]; o.matrix_local = Matrix.Translation(s.world[n][:3, 3]) @ Matrix.Rotation(math.radians(a), 4, ax)
    bpy.context.view_layer.update()
def export(s, path):
    pose(s); [print('repaired', o.name) for o in s.o.values() if o.type == 'MESH' and o.data.validate(clean_customdata=False)]; bpy.ops.export_scene.gltf(filepath=path, export_format='GLB', export_yup=True, export_apply=False, export_normals=True, export_texcoords=True, export_tangents=False, export_materials='EXPORT', export_image_format='AUTO', export_animations=False, export_skins=False, export_morph=False, export_cameras=False, export_lights=False, export_extras=False, export_vertex_color='NONE'); print('exported', round(os.path.getsize(path) / 1e6, 1), 'MB')
def main():
    a = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []; opt = {}
    for i, x in enumerate(a):
        if x.startswith('--'): opt[x[2:]] = a[i+1] if i + 1 < len(a) and not a[i+1].startswith('--') else True
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    s = Scene('pico', MATS); t = time.time()
    for k in (opt['only'].split(',') if 'only' in opt else STAGES): STAGES[k](s, opt)
    tri = {o.name: sum(len(p.vertices) - 2 for p in o.data.polygons) for o in bpy.data.objects if o.type == 'MESH'}; print('objects', len(bpy.data.objects), 'triangles', sum(tri.values()), 'time', round(time.time() - t, 1))
    if 'tris' in opt: print('\n'.join(f'{v:7d} {k}' for k, v in sorted(tri.items(), key=lambda x: -x[1])[:int(opt['tris'])]))
    if 'pose' in opt: pose(s, *map(float, opt['pose'].split(',')))
    if 'shots' in opt:
        import view
        for x in opt['shots'].split(','):
            v, m = (x.split(':') + ['clay'])[:2]; (view.cycles if m == 'cyc' else view.wire if m == 'wire' else view.bench)(v, f'{m}_{v}', **({} if m in ('cyc', 'wire') else dict(mode=m)))
    if {'uv2', 'glb', 'blend', 'bake'} & set(opt): import pico_atlas; pico_atlas.atlas(s, os.path.join(CACHE, 'pico_faces.npz'))
    if 'bake' in opt: import pico_bake; pico_bake.shade(s, pose, CACHE)
    if 'glb' in opt: export(s, os.path.join(CACHE, 'pico_full.glb'))
    if 'blend' in opt: bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, 'pico.blend'), compress=True, relative_remap=True)
    if 'script' in opt: exec(open(opt['script']).read(), dict(globals(), s=s, opt=opt))
    return s, opt
if __name__ == '__main__': main()
