"""What stands where. Building axes as in plan.py: x right, y to the back wall, z up, rz = degrees counterclockwise seen from above.
A prop's front is its +Y side, so something with its back to the back wall gets rz 180.   Used by write_scene.py."""
from plan import *
S = 'shell/'; P = 'props/'; wb = YI + .1; ff = -YI
# group, node name, file, (x, y, z), rz, (kind, label, verb) or None
SHELL = [('building', n, S + n, (0, 0, 0), 0, None) for n in ('floor', 'brick', 'cladding', 'frame', 'roof', 'office')]
for i, (c, w) in enumerate(SHUT): SHELL.append(('building', f'shutter_{i + 1}', S + 'shutter', (c, ff, 0), 0, ('shutter', f'Roller shutter {i + 1}', 'Open')))
SHELL.append(('building', 'door_personnel', S + 'door_personnel', (DOOR[0], -4.89, 0), 0, None))
WZ = sum(WIN_Z) / 2
for i, (c, w) in enumerate(WIN_BACK): SHELL.append(('building', f'window_back_{i + 1}', S + ('window_high_broken' if i == 1 else 'window_high'), (c, wb, WZ), 180, None))
for i, (c, w) in enumerate(WIN_LEFT): SHELL.append(('wall_left', f'window_left_{i + 1}', S + 'window_high', (-XO + .115, c, WZ), -90, None))
SHELL.append(('building', 'window_office', S + 'window_office', (XO - .115, WIN_OFF[0], (WIN_OFF[2] + WIN_OFF[3]) / 2), 90, None))
PROPS = []
MARK = {'spawn_player': (-1.9, -1.0, 0, 145), 'bay_1': (SHUT[0][0], -1.35, 0, 0), 'bay_2': (SHUT[1][0], -1.35, 0, 0), 'bay_3': (SHUT[2][0], -1.35, 0, 0), 'engine_stand': (-2.1, 2.3, 0, 0), 'bench_top': (-5.2, 4.45, .91, 180),
        'customer_spot': (5.3, .55, 0, 90), 'lift_post_left': (SHUT[0][0] - 1.62, -.55, 0, 0), 'lift_post_right': (SHUT[0][0] + 1.62, -.55, 0, 0)}
TUBES = [('tube_1', (-5.2, -1.9, 4.05), 0), ('tube_2', (-5.2, 1.2, 4.05), 0), ('tube_3', (-.8, -.4, 4.05), 0), ('tube_4', (3.0, .4, 4.05), 0), ('tube_office', (5.95, 3.1, 2.40), 90)]
def extra(w):
    """lights, sky and probes"""
    node, tf, sub, res, q = w['node'], w['tf'], w['sub'], w['res'], w['q']; col = lambda h: 'Color(%s, 1)' % ', '.join('%.4g' % (int(h[i:i + 2], 16) / 255) for i in (1, 3, 5))
    sky = sub('ShaderMaterial', shader=res('world/garage/sky.gdshader', 'Shader'), shader_parameter__noise_tex=res('assets/materials/textures/grunge.png', 'Texture2D')).replace('__', '/')
    s = sub('Sky', sky_material=sky, process_mode=2, radiance_size=2)
    env = sub('Environment', background_mode=2, sky=s, ambient_light_source=3, ambient_light_sky_contribution=1.0, ambient_light_energy=1.0, tonemap_mode=4, tonemap_exposure=1.0, tonemap_agx_contrast=1.25, tonemap_agx_white=8.0, ssao_enabled='true', ssao_radius=.7, ssao_intensity=2.2, ssao_power=1.6, ssao_light_affect=.12,
        glow_enabled='true', glow_intensity=.35, glow_bloom=0.0, glow_hdr_threshold=1.6, volumetric_fog_enabled='true', volumetric_fog_density=.012, volumetric_fog_albedo='Color(0.95, 0.96, 1, 1)', volumetric_fog_anisotropy=.55, volumetric_fog_length=28.0, volumetric_fog_ambient_inject=.0, volumetric_fog_gi_inject=0.6)
    node('environment', 'WorldEnvironment', environment=env)
    node('lights', 'Node3D')
    node('sun', 'DirectionalLight3D', 'lights', light_energy=2.6, shadow_enabled='true', directional_shadow_mode=2, directional_shadow_max_distance=60.0, directional_shadow_split_1=.12, directional_shadow_split_2=.28, directional_shadow_split_3=.55, shadow_bias=.03, shadow_normal_bias=1.2, shadow_blur=1.0, light_angular_distance=.5, light_volumetric_fog_energy=1.6)
    for n, (x, y, z), rz in TUBES:
        off = n == 'tube_office'; node(n, 'AreaLight3D', 'lights', groups=['garage_tubes'], transform=tf((x, y, z - .05), rz, -90), light_color=col('#eaf2e6'), light_energy=1.0, area_size='Vector2(1.5, 0.16)', area_range=6.0 if off else 9.0, shadow_enabled='true' if n in ('tube_2', 'tube_office') else 'false', light_volumetric_fog_energy=.4)
    bx = SHUT[0][0]
    node('bench_lamp', 'SpotLight3D', 'lights', transform=tf((bx - .1, 4.32, 1.90), 0, -84), light_color=col('#ffc58f'), light_energy=3.0, spot_range=5.0, spot_angle=62.0, spot_attenuation=1.0, spot_angle_attenuation=.7, shadow_enabled='true', light_size=.05)
    for i, (c, wd) in enumerate(SHUT): node(f'day_shutter_{i + 1}', 'AreaLight3D', 'lights', groups=['garage_daylight'], transform=tf((c, -4.7, SHUT_H / 2), 0, 0), area_size=f'Vector2({wd}, {SHUT_H})', area_range=11.0, light_energy=1.0, light_specular=.4, light_volumetric_fog_energy=0.0)
    for i, (c, wd) in enumerate(WIN_BACK): node(f'day_window_{i + 1}', 'AreaLight3D', 'lights', groups=['garage_daylight'], transform=tf((c, YI - .05, WZ), 180, -12), area_size=f'Vector2({wd - .1}, 0.9)', area_range=7.0, light_energy=1.0, light_specular=.3, light_volumetric_fog_energy=0.0)
    for i, (a, b) in enumerate(SKY_X): node(f'day_roof_{i + 1}', 'AreaLight3D', 'lights', groups=['garage_daylight'], transform=tf(((a + b) / 2, 0, 5.35), 0, -90), area_size=f'Vector2({b - a:.2f}, 4.6)', area_range=9.0, light_energy=1.0, light_specular=.3, light_volumetric_fog_energy=0.0)
