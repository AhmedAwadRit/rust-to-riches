"""Writes world/town/town.tscn: the models, the sun and sky, and a marker for every place in the plan.   python write_scene.py"""
import json, math, os, re
import numpy as np
from plan import *
NAT = ROOT; OUT = NAT + '/world/town/town.tscn'; ext, subs, nodes = {}, [], []
def uid(p):
    f = NAT + '/' + p + '.import'; m = re.search(r'uid="(uid://[^"]+)"', open(f, encoding='utf8').read()) if os.path.exists(f) else None; return m.group(1) if m else None
def res(p, t='PackedScene'):
    if p not in ext: ext[p] = (len(ext) + 1, t)
    return f'ExtResource("{ext[p][0]}")'
def sub(t, **k): i = f'{t}_{len(subs)}'; subs.append(f'[sub_resource type="{t}" id="{i}"]\n' + ''.join(f'{a.replace("__", "/")} = {b}\n' for a, b in k.items())); return f'SubResource("{i}")'
def node(name, typ=None, parent='.', inst=None, **k): nodes.append(f'[node name="{name}"' + (f' type="{typ}"' if typ else '') + ('' if parent is None else f' parent="{parent}"') + (f' instance={inst}' if inst else '') + ']\n' + ''.join(f'{a.replace("__", "/")} = {b}\n' for a, b in k.items()))
def tf(x, y, z, ry): c, s = math.cos(math.radians(ry)), math.sin(math.radians(ry)); return 'Transform3D(' + ', '.join('%.6g' % (v + 0.) for v in (c, 0, s, 0, 1, 0, -s, 0, c, x, y, z)) + ')'
q = json.dumps
def ground(x, z):
    """Height of what you stand on."""
    X = np.array([[x, z]], float); o, _, _ = owner(X)
    if o[0] >= 0: return float(road_height(X)[0][0])
    p = plot_of(X)[0]
    if p: return float(PLOTS[p]['floor'])
    y, d, b = road_height(X); r = ROADS[ORDER[b[0]]]; s, l = r.project(X); w = r.side['right'] if l[0] > 0 else r.side['left']
    return float(y[0] + CURB + .02 * d[0]) if d[0] <= w else float(free_height(X)[0])
node('town', 'Node3D', None, script=res('world/town/town.gd', 'Script'))
for n in ('roads', 'ground', 'coast', 'masses', 'houses', 'front', 'shops', 'works', 'rail', 'lots', 'street', 'plants', 'far'):
    if os.path.exists(f'{NAT}/assets/town/{n}.glb'): node(n, None, '.', res(f'assets/town/{n}.glb'))
sky = sub('Sky', sky_material=sub('ShaderMaterial', shader=res('assets/town/materials/town_sky.gdshader', 'Shader'), shader_parameter__noise_tex=res('assets/materials/textures/grunge.png', 'Texture2D')), process_mode=2, radiance_size=2)
env = sub('Environment', background_mode=2, sky=sky, ambient_light_source=3, ambient_light_sky_contribution=1.0, ambient_light_energy=1.0, reflected_light_source=2, tonemap_mode=4, tonemap_exposure=1.0, tonemap_agx_contrast=1.25, tonemap_agx_white=8.0, ssao_enabled='true', ssao_radius=1.2, ssao_intensity=1.8, ssao_power=1.5, ssao_light_affect=.1,
          glow_enabled='true', glow_intensity=.35, glow_bloom=0.0, glow_hdr_threshold=1.6, fog_enabled='true', fog_mode=0, fog_density=.0009, fog_aerial_perspective=.55, fog_sky_affect=0.0, fog_sun_scatter=.08, fog_height=-3.0, fog_height_density=.004)
node('environment', 'WorldEnvironment', environment=env)
node('sun', 'DirectionalLight3D', light_energy=2.6, shadow_enabled='true', directional_shadow_mode=2, directional_shadow_max_distance=140.0, directional_shadow_split_1=.07, directional_shadow_split_2=.2, directional_shadow_split_3=.45, directional_shadow_blend_splits='true', shadow_bias=.04, shadow_normal_bias=1.4, shadow_blur=1.0, light_angular_distance=0.0)
# The garage hides most of the town from somebody inside it. Its own scene covers the back, the right side and the closed shutters; these are the piers between the openings, the wall above them and the top of the back wall.
node('garage_front', 'Node3D')
for i, (x0, x1, y0, y1, z) in enumerate([(-7.75, -6.9, 0, 3.4, -.12), (-3.5, -2.5, 0, 3.4, -.12), (.9, 1.9, 0, 3.4, -.12), (5.3, 5.95, 0, 3.4, -.12), (6.95, 7.75, 0, 3.4, -.12), (-7.75, 7.75, 3.45, 4.7, -.12), (-7.75, 7.75, 3.5, 4.7, -9.88)]):
    node(f'pier_{i}', 'OccluderInstance3D', 'garage_front', transform=tf((x0 + x1) / 2, (y0 + y1) / 2, z, 0), occluder=sub('BoxOccluder3D', size=f'Vector3({x1 - x0:g}, {y1 - y0:g}, 0.1)'))
node('spots', 'Node3D')
def mark(n, x, z, ry, y=None, **m): node(n, 'Marker3D', 'spots', transform=tf(x, ground(x, z) if y is None else y, z, ry), **{f'metadata__{a}': q(b) for a, b in m.items()})
snake = lambda s: re.sub(r'\W+', '_', s.lower())
for s in P['spots']: mark(s['id'], *s['at'], s['rotation'], plot=s['plot'], use=s['use'])
for who, s in P['sellers'].items():
    n = snake(who); x, z = s['door']; r = s['door_rotation']; f = np.array([-math.sin(math.radians(r)), -math.cos(math.radians(r))]); c = np.array(SPOTS[s['spot']]['at'], float); d = np.array([x, z], float)
    mark('door_' + n, x + f[0] * .35, z + f[1] * .35, r, address=s['address'], place=s['place'], car=s['spot'], car_b=s['second_spot']); v = d + f * 1.75; mark('visit_' + n, *v, r + 180)
    t = d + f * 1.0 - c; k = np.sign(t[0]) if abs(t[0]) > .5 else -1; st = c + np.array([1.75 * k, .4 * f[1]]); mark('stand_' + n, *st, math.degrees(math.atan2(-(c - st)[0], -(c - st)[1])))
# customers: where they arrive, stop at the car, look for you
for n, x, z, r in [('customer_arrive_east', 33, 12.2, 90), ('customer_arrive_west', -34, 12.2, -90), ('customer_car', 11.6, 6.8, 180), ('customer_park', 20, 14.1, 90), ('customer_wait', 4.4, 6.5, 0), ('player_home', 0, 6, 180),
                   ('rico_stand', 14.2, 30.6, 0), ('auction_stand', -128, -13, 45), ('auctioneer', -132, -21.5, 180), ('auction_gate', -132, 9, 0), ('junkyard_gate', -124, 41, 180), ('junkyard_car', -118, 47, 180), ('gas_pump', 106.4, 3.2, 90), ('gas_counter', 126, -7.6, 0), ('parts_counter', -67.6, 2, 90), ('paint_counter', -56.2, -19, -90), ('bait_counter', 33, 25.4, 180), ('bus_stop', 47.5, 12.2, 180),
                   ('view_apron', 0, 9, 180), ('view_road', -28, 17, 0), ('view_overlook', -14, -64, 180), ('view_steps_top', 40.5, -88.5, 180), ('view_market_top', -62, -93, 180), ('view_hill', 168, -120, 180), ('view_quay', 0, 45.6, 180), ('view_rico_back', 0, 24.4, 0)]: mark(n, x, z, r)
for s in P['test_loop']['stretches']:
    r = ROADS[s['road']]; a, _ = r.project(np.array([s['start']], float)); b, _ = r.project(np.array([s['end']], float)); a, b = float(np.clip(a[0], 0, r.length)), float(np.clip(b[0], 0, r.length)); sg = 1 if b > a else -1; a0 = np.clip(a + sg * 2, 0, r.length)
    p = r.at(np.array(a0), np.array(1.95 * sg)); d = r.dir(np.array(a0)) * sg; mark('test_' + s['id'], *p, math.degrees(math.atan2(-d[0], -d[1])), y=float(road_height(p[None])[0][0]), test=s['test'] or '', road=s['road'], length=str(round(abs(b - a))))
o = f'[gd_scene load_steps={len(ext) + len(subs) + 1} format=3]\n\n'
for p, (i, t) in ext.items(): u = uid(p); o += f'[ext_resource type="{t}"' + (f' uid="{u}"' if u else '') + f' path="res://{p}" id="{i}"]\n'
open(OUT, 'w', newline='\n', encoding='utf8').write(o + '\n' + '\n'.join(subs) + '\n' + '\n'.join(nodes)); print(len(nodes), 'nodes')
