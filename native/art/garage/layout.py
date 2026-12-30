"""What stands where. Building axes as in plan.py: x right, y to the back wall, z up, rz = degrees counterclockwise seen from above.
A prop's front is its +Y side, so something with its back to the back wall gets rz 180.   Used by write_scene.py."""
from plan import *
S = 'shell/'; P = 'props/'; wb = YI + .1; ff = -YI; PB = YI - .019; PL = -XI + .019; PR = XI - .019     # faces of the plywood on the back, left and right wall
# group, node name, file, (x, y, z), rz, (kind, label, verb) or None
SHELL = [('building', n, S + n, (0, 0, 0), 0, None) for n in ('floor', 'brick', 'cladding', 'frame', 'roof', 'office', 'services')]
for i, (c, w) in enumerate(SHUT): SHELL.append(('building', f'shutter_{i + 1}', S + 'shutter', (c, ff, 0), 0, None))
SHELL.append(('building', 'door_personnel', S + 'door_personnel', (DOOR[0], -4.89, 0), 0, None))
WZ = sum(WIN_Z) / 2
for i, (c, w) in enumerate(WIN_BACK): SHELL.append(('building', f'window_back_{i + 1}', S + ('window_high_broken' if i == 1 else 'window_high'), (c, wb, WZ), 180, None))
for i, (c, w) in enumerate(WIN_LEFT): SHELL.append(('wall_left', f'window_left_{i + 1}', S + 'window_high', (-XO + .115, c, WZ), -90, None))
SHELL.append(('building', 'window_office', S + 'window_office', (XO - .115, WIN_OFF[0], (WIN_OFF[2] + WIN_OFF[3]) / 2), 90, None))
for n in ('ground', 'coast', 'front'): SHELL.append(('outside', n, S + n, (0, 0, 0), 0, None))
LAMPS = [('wall_lamp_1', (-3.0, -5.03, 3.18)), ('wall_lamp_2', (1.4, -5.03, 3.18)), ('wall_lamp_door', (DOOR[0], -5.03, 2.62))]
for n, p in LAMPS: SHELL.append(('outside', n, S + 'wall_lamp', p, 180, None))
def w(n, f, x, y, z=0., rz=0., it=None): return ('workshop', n, P + f, (x, y, z), rz, it)
def o(n, f, x, y, z=0., rz=0., it=None): return ('office_things', n, P + f, (x, y, z), rz, it)
def j(b, n, f, x, y, z=0., rz=0.): return (f'junk_bay_{b}', n, P + f, (x, y, z), rz, None)
BX, BY = SHUT[0][0], YI - .355        # bench: middle
DX, DY = XI - .39, 3.10; dk = lambda a, b: (DX - b, DY + a)   # desk: local (along, toward the chair) to building axes for rz 90
PROPS = [
 # the bench wall
 w('workbench', 'workbench', BX, BY, 0, 180, ('workbench', 'Workbench', 'Use')), w('pegboard', 'pegboard', BX, PB, 1.70, 180), w('bench_clutter', 'bench_clutter', BX, BY, .90, 180), w('notebook', 'notebook', BX + .30, BY - .20, .90, 195, ('notebook', 'Notebook', 'Read')), w('radio', 'radio', BX - .52, BY + .16, .90, 172, ('radio', 'Radio', 'Switch on')),
 w('tool_chest', 'tool_chest', -3.52, YI - .29, 0, 180, ('tool_chest', 'Tool chest', 'Open')), w('bench_lamp_prop', 'bench_lamp', BX, PB, 2.26, 180), w('stool', 'stool', BX + .75, 3.72, 0, 20), w('wall_calendar', 'wall_calendar', -3.56, PB, 1.86, 180, ('calendar', 'Wall calendar', 'Read')),
 w('inspection_lamp', 'inspection_lamp', -6.72, PB - .06, 2.02, 180), w('bin', 'bin', -2.98, 4.02, 0, 40), w('clock', 'clock', -3.0, 4.568, 2.86, 180), w('bench_grinder', 'bench_grinder', .62, 4.42, 0, 174),
 # shelves
 w('shelf_unit_1', 'shelf_unit', -2.26, YI - .23, 0, 180, ('shelf', 'Parts shelf', 'Look through')), w('shelf_load_1', 'shelf_load_a', -2.26, YI - .23, 0, 180), w('shelf_unit_2', 'shelf_unit', -1.20, YI - .23, 0, 180, ('shelf', 'Parts shelf', 'Look through')), w('shelf_load_2', 'shelf_load_b', -1.20, YI - .23, 0, 180),
 # left wall
 w('compressor', 'compressor', -7.17, 3.62, 0, -90, ('compressor', 'Air compressor', 'Switch on')), w('hose_reel', 'hose_reel', PL, 2.86, 1.86, -90), w('sink', 'sink', -XI, 1.55, 0, -90, ('sink', 'Sink', 'Wash hands')), w('first_aid', 'first_aid', PL, 2.20, 1.66, -90), w('bucket', 'bucket', -7.30, .86, 0, 60),
 w('broom', 'broom', -7.36, .42, 0, -84), w('creeper', 'creeper', -7.36, -.55, 0, -90), w('poster_oil', 'poster_oil', PL, .0, 0, -90) if 0 else w('rope_hung_1', 'rope_hung', -7.42, -1.62, 2.28, -90),
 # bay 1: only what gets used there. 0.9 m stays free around a car of 4.6 x 1.8 m in every bay (tests: x center +- 1.8, 3.2 m before and behind the marker); between bays that leaves x -3.4 to -2.6 for jack, stands and tires
 w('parts_cart', 'parts_cart', -7.32, -2.40, 0, 92), w('floor_jack', 'floor_jack', -3.12, .55, 0, 196), w('jack_stand_1', 'jack_stand', -2.82, 1.30, 0, 12), w('jack_stand_2', 'jack_stand', -3.12, 1.42, 0, 50), w('jack_stand_3', 'jack_stand', -2.90, 1.62, 0, -20), w('jack_stand_4', 'jack_stand', -3.20, 1.74, 0, 8), w('drain_pan', 'drain_pan', -3.05, 2.14, 0, 30), w('extension_reel', 'extension_reel', -3.95, 2.62, 0, 150),
 w('tire_1', 'tire', -3.02, -4.16, 0, 0), w('tire_2', 'tire', -3.00, -4.18, .136, 40), w('tire_3', 'tire', -3.04, -4.15, .272, 80), w('tire_4', 'tire', -3.01, -4.17, .408, 10), w('rim_1', 'rim', -3.02, -4.16, .60, 20), w('rim_2', 'rim', -3.03, -4.15, .712, 65), w('fire_extinguisher', 'fire_extinguisher', -2.70, ff, .95, 0),
 w('shutter_control', '../shell/shutter_control', -3.0, -4.57, 1.24, 0, ('shutter', 'Roller shutter 1', 'Close')), w('light_switch_bay', '../shell/light_switch', -3.0, -4.57, 1.50, 0, ('light_switch', 'Workshop lights', 'Switch')), w('light_switch_door', '../shell/light_switch', 5.72, ff, 1.26, 0, ('light_switch', 'Workshop lights', 'Switch')),
 # behind the bays
 w('engine_stand', 'engine_stand', -2.10, 2.44, 0, 150), w('engine_hoist', 'engine_hoist', .05, 2.85, 0, 168), w('oil_drum', 'oil_drum', 3.72, 4.34, 0, 170), w('oil_drum_2', 'oil_drum', 3.10, 4.42, 0, 60), w('welder', 'welder', 1.62, 3.72, 0, 172),
 w('panel_hood', 'panel_hood', OFF_X - .27, 2.53, 0, 90), w('panel_door', 'panel_door', OFF_X - .14, 2.62, 0, 94), w('panel_fender', 'panel_fender', OFF_X - .15, 3.62, 0, 90), w('poster_engine', 'poster_engine', 2.30, PB, 1.84, 180), w('poster_boat', 'poster_boat', 3.42, PB, 1.86, 181),
 # by the people's door
 w('bicycle', 'bicycle', XI - .43, -1.55, 0, -90), w('customer_chair', 'customer_chair', 6.56, 1.10, 0, 176), w('door_mat', 'door_mat', DOOR[0], -4.42, 0, 2), w('sign_smoke', 'sign_smoke', PR, -3.10, 1.86, 90), w('poster_jack', 'poster_jack', PR, -2.40, 1.84, 90.6), w('poster_oil', 'poster_oil', PR, -1.62, 1.82, 89.5), w('sign_exit', 'sign_exit', DOOR[0], ff + .02, 2.30, 0) if 0 else w('ladder', 'ladder', XI - .42, .42, 0, 90),
 # office
 o('desk', 'desk', DX, DY, 0, 90), o('desk_clutter', 'desk_clutter', DX, DY, .741, 90), o('computer', 'computer', *dk(.38, -.06), .741, 90, ('computer', 'Office computer', 'Use')), o('ledger', 'ledger', *dk(-.47, -.06), .7645, 97, ('ledger', 'The books', 'Open')), o('phone', 'phone', *dk(-.145, -.20), .741, 90, ('phone', 'Phone', 'Pick up')), o('swivel_chair', 'swivel_chair', 6.36, 3.32, 0, -68), o('filing_cabinet', 'filing_cabinet', XI - .27, YI - .345, 0, 180, ('filing_cabinet', 'Tool catalog', 'Look through')),
 o('fridge', 'fridge', 4.74, YI - .33, 0, 180, ('fridge', 'Fridge', 'Open')), o('coffee_corner', 'coffee_corner', 6.15, YI - .245, 0, 180), o('notice_board', 'notice_board', 4.95, YI - .036, 1.83, 180), o('binder_shelf', 'binder_shelf', 6.62, YI - .036, 1.60, 180), o('key_board', 'key_board', XI - .036, 2.30, 1.56, 90, ('key_board', 'Key board', 'Take keys')), o('coat_rack', 'coat_rack', XI - .036, 1.82, 1.78, 90),
 # bay 2: the last tenant's small stuff
 j(2, 'pallet_1', 'pallet', -1.55, -3.30, 0, 4), j(2, 'pallet_2', 'pallet', -1.53, -3.28, .145, 1), j(2, 'net_pile', 'net_pile', -1.55, -3.30, .287, 12), j(2, 'engine_tarp', 'engine_tarp', -1.75, -1.55, 0, 28), j(2, 'outboard', 'outboard', .30, -3.95, 0, 12), j(2, 'crab_pot_1', 'crab_pot', -.35, -4.15, 0, 3), j(2, 'crab_pot_2', 'crab_pot', -.33, -4.13, .42, -5), j(2, 'crab_pot_3', 'crab_pot', -.32, -3.52, 0, 10),
 j(2, 'boxes_pile', 'boxes_pile', -.55, -1.05, 0, 184), j(2, 'buoy_1', 'buoy', -.92, -2.42, 0, 0), j(2, 'buoy_2', 'buoy', -.62, -2.62, 0, 140), j(2, 'rope_coil', 'rope_coil', .28, -2.75, 0, 0), j(2, 'paint_tins', 'paint_tins', .45, -1.95, 0, 30), j(2, 'tub', 'tub', -.30, -1.78, 0, 100),
 *[j(2, f'fish_crate_{i + 1}', 'fish_crate', x, y, z, r) for i, (x, y, z, r) in enumerate(((.92, -2.95, 0, 92), (.93, -2.94, .206, 88), (.91, -2.96, .412, 93), (.92, -2.93, .618, 85), (1.02, -2.28, 0, 80), (1.00, -2.27, .206, 86)))],
 # bay 3: the boat
 j(3, 'dinghy', 'dinghy', 3.02, -2.05, 0, 4), j(3, 'sail_roll', 'sail_roll', 1.72, -.95, 0, 82), j(3, 'sign_tenant', 'sign_tenant', 3.55, -4.60, .27, 0), j(3, 'timber', 'timber', 2.45, 4.60, 0, 180), j(3, 'life_ring', 'life_ring', 1.4, 4.568, 2.55, 180), j(3, 'rope_hung_2', 'rope_hung', .62, 4.86, 2.30, 180), j(3, 'rope_hung_3', 'rope_hung', .30, 4.86, 2.30, 180), j(3, 'crab_pot_4', 'crab_pot', 4.30, -4.10, 0, 94), j(3, 'buoy_3', 'buoy', 4.02, -3.55, 0, 60),
 # on the office roof
 *[j(3, n, f, x, y, OFF_Z + .165, r) for n, f, x, y, r in (('roof_boxes', 'boxes_pile', 5.2, 3.6, 10), ('roof_pot', 'crab_pot', 6.7, 2.6, 70), ('roof_crate_1', 'fish_crate', 4.9, 2.1, 84), ('roof_sail', 'sail_roll', 6.3, 4.2, 6), ('roof_rope', 'rope_coil', 5.8, 2.2, 0), ('roof_buoy', 'buoy', 6.1, 1.85, 200))],
]
MARK = {'spawn_player': (-3.0, -.95, 0, 145), 'bay_1': (SHUT[0][0], -1.35, 0, 180), 'bay_2': (SHUT[1][0], -1.35, 0, 180), 'bay_3': (SHUT[2][0], -1.69, 0, 180), 'engine_stand': (-2.1, 2.44, 0, 0), 'bench_top': (BX, 4.45, .91, 180),
        'customer_spot': (5.65, .55, 0, 90), 'lift_post_left': (SHUT[0][0] - 1.62, -.55, 0, 0), 'lift_post_right': (SHUT[0][0] + 1.62, -.55, 0, 0)}
CAMS = [('title_camera_a', (-6.68, -7.65, 1.48), (-6.66, 3.0, 1.30)), ('title_camera_b', (-6.75, -6.85, 1.32), (-6.75, 3.0, 1.22))]   # fov 42. Outside, a slow walk toward bay 1: the dark end of the front wall fills the left 45 %, the car stands on the right
# the two over bay 1 hang beside the car, not over it: from straight above they light the roof and leave both sides in flat dark. tube_1 hangs before an open hood, not behind it, so the engine gets light too
TUBES = [('tube_1', (-3.3, -3.4, 4.05), 90), ('tube_2', (-6.7, 1.2, 4.05), 90), ('tube_3', (-.8, -.4, 4.05), 90), ('tube_4', (3.0, .4, 4.05), 90), ('tube_office', (5.95, 3.1, 2.33), 0)]
for n, p, r in TUBES: PROPS.append(('lamps', n, P + 'batten', p, r, None))
# over roller shutter 1, shining in: an open hood leans over the engine like a roof, so light from the ceiling never gets there
DOOR_LAMP = (-5.0, ff + .02, 4.16); PROPS.append(('lamps', 'door_lamp', P + 'bench_lamp', DOOR_LAMP, 0, None))
FAILING = 'tube_4'   # flickers; kept out of the light grid, which would have to be worked out again with every flash
DEAD = ('tube_3',)     # has no tubes that work; the landlord was told
def extra(w):
    """lights, sky, probes, baked light and stains"""
    node, tf, sub, res, q = w['node'], w['tf'], w['sub'], w['res'], w['q']; col = lambda h: 'Color(%s, 1)' % ', '.join('%.4g' % (int(h[i:i + 2], 16) / 255) for i in (1, 3, 5)); g = w['g']
    sky = sub('ShaderMaterial', shader=res('world/garage/sky.gdshader', 'Shader'), shader_parameter__noise_tex=res('assets/materials/textures/grunge.png', 'Texture2D'))
    s = sub('Sky', sky_material=sky, process_mode=2, radiance_size=2)
    env = sub('Environment', background_mode=2, sky=s, ambient_light_source=3, ambient_light_sky_contribution=1.0, ambient_light_energy=1.0, tonemap_mode=4, tonemap_exposure=1.0, tonemap_agx_contrast=1.25, tonemap_agx_white=8.0, ssao_enabled='true', ssao_radius=.7, ssao_intensity=2.2, ssao_power=1.6, ssao_light_affect=.12,
        glow_enabled='true', glow_intensity=.3, glow_bloom=0.0, glow_hdr_threshold=1.8, volumetric_fog_enabled='true', volumetric_fog_density=.006, volumetric_fog_albedo='Color(0.95, 0.96, 1, 1)', volumetric_fog_anisotropy=.3, volumetric_fog_length=26.0, volumetric_fog_ambient_inject=.0, volumetric_fog_gi_inject=0.5)
    node('environment', 'WorldEnvironment', environment=env); node('lights', 'Node3D')
    node('sun', 'DirectionalLight3D', 'lights', light_energy=2.6, shadow_enabled='true', directional_shadow_mode=0, directional_shadow_max_distance=34.0, shadow_caster_mask=1, shadow_bias=.03, shadow_normal_bias=1.0, shadow_blur=1.0, light_angular_distance=.0, light_volumetric_fog_energy=1.2)
    for n, (x, y, z), rz in TUBES:
        off = n == 'tube_office'; dead = n in DEAD
        node(n, 'OmniLight3D', 'lights', groups=['garage_tubes'], transform=tf((x, y, z - .10)), light_color=col('#eaf2e6'), light_energy=0.0 if dead else (1.0 if off else 2.4 if n == 'tube_1' else 1.9), omni_range=5.0 if off else 9.0, omni_attenuation=1.1, shadow_enabled='false' if dead else 'true', shadow_bias=0.09, shadow_blur=2.5, light_size=.0, light_volumetric_fog_energy=.35, light_specular=.6, light_bake_mode=0 if n == FAILING else 2, **({'visible': 'false'} if dead else {}))
    # the failing tube's share of the light grid, without its flicker: lights no surface itself (cull mask 0), only what bounces
    fx, fy, fz = dict((n, p) for n, p, _ in TUBES)[FAILING]
    node(FAILING + '_bounce', 'OmniLight3D', 'lights', groups=['garage_tubes'], transform=tf((fx, fy, fz - .10)), light_color=col('#eaf2e6'), light_energy=1.7, omni_range=9.0, omni_attenuation=1.1, light_cull_mask=0, light_bake_mode=2, light_volumetric_fog_energy=0.0, light_specular=0.0)
    node('bench_lamp', 'SpotLight3D', 'lights', transform=tf((BX, PB - .52, 2.14), 0, -86), light_color=col('#ffc58f'), light_energy=4.0, spot_range=5.0, spot_angle=64.0, spot_attenuation=1.0, spot_angle_attenuation=.7, shadow_enabled='true', shadow_bias=0.06, shadow_blur=1.5)
    # shadow_bias: what lies farther from a lamp than its bias allows for shades itself, and the lamp seems not to reach it. 0.04 was too little for the door lamp beyond 3.8 m.
    x, y, z = DOOR_LAMP; node('door_lamp', 'SpotLight3D', 'lights', transform=tf((x, y + .52, z - .12), 2, -63), light_color=col('#ffe6c4'), light_energy=5.0, spot_range=8.0, spot_angle=36.0, spot_attenuation=1.0, spot_angle_attenuation=.8, shadow_enabled='true', shadow_bias=0.1, shadow_blur=2.0, light_volumetric_fog_energy=.4)
    for n, (x, y, z) in LAMPS: node('light_' + n, 'SpotLight3D', 'lights', groups=['garage_outdoor'], transform=tf((x, y - .52, z), 0, -84), light_color=col('#ff9a3d'), light_energy=6.0, spot_range=9.0, spot_angle=68.0, spot_attenuation=1.0, spot_angle_attenuation=.8, shadow_enabled='true', shadow_bias=0.1, visible='false')
    # what a second and third bounce would give at night; no shadow, weak, garage.gd fades it out by day
    node('night_fill', 'OmniLight3D', 'lights', transform=tf((5.0, -3.7, 2.4)), light_color=col('#cfd8cf'), light_energy=.0, omni_range=9.5, omni_attenuation=.7, light_specular=0.0, light_volumetric_fog_energy=0.0, light_bake_mode=0, visible='false')
    # only for the title picture: a hand lamp held out of frame, on the open hood of the car in bay 1. garage.gd title_look() switches it
    node('title_lamp', 'SpotLight3D', 'lights', transform=tf((-3.9, -6.6, 1.75), 18, -11.5), light_color=col('#ffc58f'), light_energy=5.0, spot_range=7.0, spot_angle=30.0, spot_attenuation=1.0, spot_angle_attenuation=1.4, shadow_enabled='true', shadow_bias=0.08, shadow_blur=2.0, light_volumetric_fog_energy=.4, visible='false')
    node('gi', 'VoxelGI', transform=tf((0, -1.65 + .0, 2.75)), subdiv=0, size='Vector3(16.6, 6.4, 14.6)')
    node('probe_shop', 'ReflectionProbe', transform=tf((-1.6, .2, 2.0)), size='Vector3(16.4, 6.6, 10.8)', origin_offset='Vector3(-1.5, -0.2, -1.0)', box_projection='true', interior='true', ambient_mode=0, max_distance=60.0)
    node('probe_office', 'ReflectionProbe', transform=tf(((OFF_X + XI) / 2, (OFF_Y + YI) / 2, 1.25)), size=f'Vector3({XI - OFF_X + .1:.3f}, 2.5, {YI - OFF_Y + .1:.3f})', box_projection='true', interior='true', ambient_mode=0, max_distance=30.0)
    # stains where water really comes in: under the windows, at the feet of the downpipes, below the taps
    top, base = (res(f'assets/materials/textures/leak_{k}.png', 'Texture2D') for k in ('top', 'base')); node('stains', 'Node3D', '.')
    import random as _r; r = _r.Random(4)
    def stain(n, p, rz, wd, h, tex, a=.8, tilt=90): node(n, 'Decal', 'stains', transform=tf(p, rz, tilt), size=f'Vector3({wd}, 0.7, {h})', texture_albedo=tex, albedo_mix=a, normal_fade=.45, cull_mask=1, upper_fade=.2, lower_fade=.2)
    k = 0
    for c, wd in WIN_BACK: k += 1; stain(f'stain_{k}', (c + .3, YI, 1.9), 0, 1.9, 1.3, top, .75)
    for c in (-6.6, -2.0, .4, 2.2): k += 1; stain(f'stain_{k}', (c, YI, .62), 0, r.uniform(1.2, 2.0), 1.2, base, .8)
    for c in (-3.6, -1.2, .4, 3.0): k += 1; stain(f'stain_{k}', (-XI, c, .62), 90, r.uniform(1.4, 2.2), 1.2, base, .8)
    for c in (-3.9, -1.0): k += 1; stain(f'stain_{k}', (XI, c, .62), -90, 1.8, 1.2, base, .7)
    for n, c, tx in (('ghost_2', SHUT[1][0], 'ghost_left'), ('ghost_3', SHUT[2][0], 'ghost_right')): node(n, 'Decal', 'stains', transform=tf((c, -YI - .02, 1.95), 0, 90), size='Vector3(2.7, 0.25, 1.35)', texture_albedo=res(f'assets/garage/{tx}.png', 'Texture2D'), albedo_mix=.8, normal_fade=.6, cull_mask=1)
    # walls hide what is behind them (needs occlusion culling in the project settings)
    for n, grp, p, sz in (('occ_back', 'building', (0, YI + .1, 1.22), (15.2, 2.4, .1)), ('occ_left', 'wall_left', (-XI - .1, 0, 1.22), (.1, 2.4, 9.6)), ('occ_right', 'building', (XI + .1, -1.2, 1.9), (.1, 3.7, 7.0)), ('occ_shutter_2', 'building', (SHUT[1][0], -YI, 1.7), (3.2, 3.2, .06)), ('occ_shutter_3', 'building', (SHUT[2][0], -YI, 1.7), (3.2, 3.2, .06))):
        node(n, 'OccluderInstance3D', grp, transform=tf(p), occluder=sub('BoxOccluder3D', size='Vector3(%s, %s, %s)' % sz))
