"""Writes the shared Godot materials (.tres) and the .import settings for textures and models.   python write_materials.py
Edit the table, run again. Hand edits to a .tres are lost on the next run, so put them here."""
import os, glob, re
HERE = os.path.dirname(os.path.abspath(__file__)); NAT = os.path.normpath(HERE + '/../..'); MAT = NAT + '/assets/materials'; RES = 'res://assets/materials/'
def lin(h):  # '#rrggbb' to a Godot Color; source_color uniforms take sRGB values
    return 'Color(%s, 1)' % ', '.join('%.4g' % (int(h[i:i + 2], 16) / 255) for i in (1, 3, 5))
W = 'worn'; D = 'worn_double'
RUSTY = dict(under_albedo='#4a2a1a', under_metallic=0., under_rough=.85); PRIMER = dict(under_albedo='#4c4a47', under_metallic=.7, under_rough=.5)
M = {  # name: (shader, texture set, parameters)
 'steel_painted': (W, 'steel', dict(size_m=1.2, metallic=0., rough_mul=.7, rough_add=.12, albedo='#ffffff', edge_wear=.42, face_wear=.10, scratches=.25, grime=.7, dust=.3, normal_depth=.35, **PRIMER)),
 'steel_frame': (W, 'steel', dict(size_m=1.4, metallic=0., rough_mul=.7, rough_add=.25, edge_wear=.5, face_wear=.26, scratches=.1, grime=.8, dust=.55, normal_depth=.6, **RUSTY)),
 'steel_bare': (W, 'steel', dict(size_m=.6, metallic=1., albedo='#d9d6d0', rough_mul=.9, edge_wear=.3, scratches=.35, grime=.75, dust=.12, under_albedo='#b5b2ad', under_metallic=1., under_rough=.28)),
 'steel_dark': (W, 'cast_iron', dict(size_m=.5, metallic=.85, albedo='#9a9a9c', rough_mul=.9, edge_wear=.55, scratches=.3, grime=.7, dust=.15, under_albedo='#8d8b88', under_metallic=1., under_rough=.35)),
 'cast_iron': (W, 'cast_iron', dict(size_m=.45, metallic=.6, albedo='#8c857e', rough_mul=1., rough_add=.1, edge_wear=.45, scratches=.1, grime=.8, dust=.2, normal_depth=1.4, under_albedo='#9a9690', under_metallic=.9, under_rough=.4)),
 'alloy_cast': (W, 'cast_iron', dict(size_m=.4, metallic=.8, albedo='#e9e9ea', rough_mul=.95, rough_add=.05, edge_wear=.3, scratches=.15, grime=.7, dust=.15, under_albedo='#c9c9ca', under_metallic=1., under_rough=.35)),
 'chrome': (W, 'steel', dict(size_m=1., metallic=1., albedo='#ffffff', rough_mul=.25, edge_wear=.1, scratches=.2, grime=.45, dust=.1, normal_depth=.2, under_albedo='#8a7466', under_metallic=.5, under_rough=.5)),
 'steel_galv': (W, 'galv', dict(size_m=.42, metallic=1., rough_mul=1.05, edge_wear=.35, face_wear=.05, scratches=.1, grime=.75, dust=.3, under_albedo='#6b5546', under_metallic=.2, under_rough=.8)),
 'steel_sheet': (D, 'galv', dict(size_m=.7, metallic=.55, albedo='#d6d8d6', rough_mul=1.1, rough_add=.08, edge_wear=.9, face_wear=.24, scratches=.05, grime=.85, dust=.3, **RUSTY)),
 'steel_rust': (W, 'rust', dict(size_m=.9, metallic=0., albedo='#d8b8a6', edge_wear=.3, scratches=.1, grime=.5, dust=.2, normal_depth=1.2, under_albedo='#6d5a50', under_metallic=.5, under_rough=.6)),
 'wood_ply': (W, 'wood_ply', dict(size_m=1.0, albedo='#d9d2c4', rough_mul=1., edge_wear=.35, face_wear=.05, scratches=.2, grime=.65, dust=.25, under_albedo='#7d6a50', under_metallic=0., under_rough=.9)),
 'wood_bench': (W, 'wood_bench', dict(size_m=.8, albedo='#c9b8a4', rough_mul=.9, edge_wear=.55, scratches=.45, grime=.9, dust=.12, normal_depth=1.3, under_albedo='#8a6f50', under_metallic=0., under_rough=.85)),
 'wood_planks': (W, 'wood_planks', dict(size_m=1.6, albedo='#e8e0d4', edge_wear=.35, scratches=.1, grime=.7, dust=.3, under_albedo='#7a6a55', under_metallic=0., under_rough=.95)),
 'wood_painted': (W, 'wood_ply', dict(size_m=1.0, albedo='#ffffff', rough_mul=.5, rough_add=.15, edge_wear=.5, face_wear=.08, scratches=.2, grime=.75, dust=.3, normal_depth=.6, under_albedo='#8a7355', under_metallic=0., under_rough=.9, flat_albedo=1)),
 'cardboard': (D, 'cardboard', dict(size_m=.7, albedo='#e6ddd0', edge_wear=.3, scratches=.05, grime=.6, dust=.35, under_albedo='#b09a78', under_metallic=0., under_rough=.95, grime_color='#3d3022')),
 'paper': (D, 'plastic', dict(size_m=.5, rough_add=.3, edge_wear=.15, scratches=0., grime=.5, dust=.08, normal_depth=.3, under_albedo='#c9bfa6', under_metallic=0., under_rough=.95, grime_color='#4a3d2a')),
 'plastic': (W, 'plastic', dict(size_m=.35, rough_mul=.9, rough_add=.02, edge_wear=.12, scratches=.15, grime=.6, dust=.2, normal_depth=.6, under_albedo='#9a9890', under_metallic=0., under_rough=.7)),
 'rubber': (W, 'rubber', dict(size_m=.4, albedo='#c8c8c8', rough_mul=1., edge_wear=.12, scratches=.05, grime=.6, dust=.38, normal_depth=1., under_albedo='#4a4845', under_metallic=0., under_rough=.95, grime_color='#2a2621')),
 'vinyl': (D, 'vinyl', dict(size_m=.5, rough_mul=.9, edge_wear=.35, scratches=.1, grime=.7, dust=.12, under_albedo='#8a7a66', under_metallic=0., under_rough=.9)),
 'fabric': (D, 'fabric', dict(size_m=.4, rough_add=.1, edge_wear=.1, scratches=0., grime=.7, dust=.15, normal_depth=1.2, specular=.2, under_albedo='#9a948a', under_metallic=0., under_rough=1.)),
 'canvas': (D, 'canvas', dict(size_m=.6, rough_add=.05, edge_wear=.25, face_wear=.06, scratches=0., grime=.8, dust=.45, normal_depth=1., specular=.3, under_albedo='#8a8474', under_metallic=0., under_rough=1.)),
 'rope': (W, 'rope', dict(size_m=.12, albedo='#e0d6c2', edge_wear=0., scratches=0., grime=.6, dust=.2, normal_depth=1.5)),
 'foil': (D, 'foil', dict(size_m=1.1, metallic=.9, albedo='#d8d4c8', rough_add=.12, edge_wear=.2, scratches=.05, grime=.8, dust=.2, normal_depth=1.6, under_albedo='#c2a24a', under_metallic=0., under_rough=1.)),
 'plaster': (W, 'plaster', dict(size_m=1.5, rough_mul=.9, edge_wear=.4, scratches=.05, grime=.75, dust=.1, under_albedo='#9a9284', under_metallic=0., under_rough=.95)),
 'vinyl_floor': (W, 'vinyl_floor', dict(size_m=1.2, rough_mul=1.1, edge_wear=.4, scratches=.3, grime=.9, dust=.22, under_albedo='#5a5348', under_metallic=0., under_rough=.9, grime_color='#2b241b')),
 'ceiling_tile': (W, 'ceiling_tile', dict(size_m=3.6, edge_wear=0., scratches=0., grime=.7, dust=0., normal_depth=1., grime_color='#5c4a2c')),
 'pegboard': (W, 'pegboard', dict(size_m=.2032, edge_wear=.4, face_wear=.04, scratches=.15, grime=.7, dust=.05, under_albedo='#5b4630', under_metallic=0., under_rough=.9)),
 'concrete_out': (W, 'concrete_out', dict(size_m=3., edge_wear=.35, face_wear=.05, scratches=0., grime=.8, dust=.0, under_albedo='#8d877b', under_metallic=0., under_rough=.95)),
 'asphalt': (W, 'asphalt', dict(size_m=3., edge_wear=.2, scratches=0., grime=.6, dust=.0, under_albedo='#6a665f', under_metallic=0., under_rough=.95)),
 'print': (D, 'PRINT', dict(size_m=1., rough_add=0., rough_mul=.55, edge_wear=.0, scratches=0., grime=.35, dust=0., normal_depth=0., grime_color='#4a3d2a')),
}
def res(name, sh, tex, par):
    ext = [f'[ext_resource type="Shader" path="{RES}shaders/{sh}.gdshader" id="s"]']; body = ['shader = ExtResource("s")']
    def t(p, f): ext.append(f'[ext_resource type="Texture2D" path="{f}" id="{len(ext)}"]'); body.append(f'shader_parameter/{p} = ExtResource("{len(ext) - 1}")')
    if tex:
        base = 'res://assets/garage/print_albedo.png' if tex == 'PRINT' else f'{RES}textures/{tex}_albedo.jpg'
        flat = par.pop('flat_albedo', 0)
        if tex == 'steel' and name in ('steel_painted', 'steel_frame') or flat or name in ('paper',): t('albedo_tex', f'{RES}textures/plastic_albedo.jpg')
        else: t('albedo_tex', base)
        if tex != 'PRINT': t('normal_tex', f'{RES}textures/{tex}_normal.jpg'); t('orm_tex', f'{RES}textures/{tex}_orm.jpg')
    t('grunge_tex', f'{RES}textures/grunge.png')
    for k, v in par.items():
        if k.endswith('_tex') or k.startswith('mask_'): t(k, v); continue
        body.append(f'shader_parameter/{k} = ' + (lin(v) if isinstance(v, str) else repr(v)))
    open(f'{MAT}/{name}.tres', 'w', newline='\n').write(f'[gd_resource type="ShaderMaterial" load_steps={len(ext) + 1} format=3]\n\n' + '\n'.join(ext) + '\n\n[resource]\nresource_name = "%s"\n' % name + '\n'.join(body) + '\n')
def std(name, **p):
    open(f'{MAT}/{name}.tres', 'w', newline='\n').write('[gd_resource type="StandardMaterial3D" format=3]\n\n[resource]\nresource_name = "%s"\n' % name + '\n'.join(f'{k} = {v}' for k, v in p.items()) + '\n')
for n, (sh, tex, par) in M.items(): res(n, sh, tex, dict(par))
TX = RES + 'textures/'
res('brick_inside', 'wall_brick', 'brick', dict(size_m=1.4, painted=1., paint_low='#51685c', paint_high='#b9b19a', paint_loss=.30))
res('brick_outside', 'wall_brick', 'brick', dict(size_m=1.4, painted=0., grime=.9))
res('concrete_floor', 'floor_masked', 'concrete_floor', dict(size_m=1.9, albedo='#e4e2de', patch_tex=TX + 'concrete_out_albedo.jpg', mask_a='res://assets/garage/floor_mask_a.png', mask_b='res://assets/garage/floor_mask_b.png'))
res('glass_window', 'glass_dirty', None, dict(dirt=.5)); res('glass_clear', 'glass_dirty', None, dict(dirt=.16, clear_alpha=.10)); res('skylight', 'glass_dirty', None, dict(dirt=.85, clear_alpha=.6, tint='#c8cbb0', dirt_color='#8d8f70', rough=.5))
std('lamp_tube', albedo_color='Color(0.9, 0.93, 0.95, 1)', emission_enabled='true', emission='Color(0.86, 0.95, 1, 1)', emission_energy_multiplier='6.0', roughness='0.3')
std('lamp_bulb', albedo_color='Color(1, 0.9, 0.75, 1)', emission_enabled='true', emission='Color(1, 0.72, 0.38, 1)', emission_energy_multiplier='14.0', roughness='0.2')
std('lamp_dead', albedo_color='Color(0.62, 0.64, 0.62, 1)', roughness='0.25')
std('screen_crt', albedo_color='Color(0.025, 0.032, 0.03, 1)', metallic='0.0', roughness='0.12', clearcoat_enabled='true')
std('indicator', albedo_color='Color(0.5, 0.1, 0.05, 1)', emission_enabled='true', emission='Color(1, 0.25, 0.08, 1)', emission_energy_multiplier='2.0')
std('oil', albedo_color='Color(0.012, 0.01, 0.008, 1)', roughness='0.06', metallic_specular='0.6')
std('glass_jar', transparency='1', albedo_color='Color(0.72, 0.8, 0.78, 0.22)', roughness='0.05', cull_mode='2')
std('net', transparency='2', alpha_scissor_threshold='0.4', cull_mode='2', roughness='0.95', vertex_color_use_as_albedo='false')
p = f'{MAT}/net.tres'; s = open(p).read().replace('format=3]\n', f'load_steps=2 format=3]\n\n[ext_resource type="Texture2D" path="{TX}net_albedo.png" id="1"]\n', 1) + 'albedo_texture = ExtResource("1")\nuv1_scale = Vector3(2.8, 2.8, 2.8)\n'; open(p, 'w', newline='\n').write(s)

# ---- import settings
def tex_import(f):
    n = os.path.basename(f); nm = '_normal' in n; rough = '_orm' in n; size = 0
    r = 'res://' + os.path.relpath(f, NAT).replace('\\', '/'); p = f + '.import'; uid = ''
    if os.path.exists(p): m = re.search(r'uid="[^"]+"', open(p).read()); uid = m.group(0) + '\n' if m else ''
    new = f'''[remap]

importer="texture"
type="CompressedTexture2D"
{uid}
[deps]

source_file="{r}"

[params]

compress/mode=2
compress/high_quality={'true' if n.endswith('.png') or rough else 'false'}
compress/lossy_quality=0.7
compress/normal_map={1 if nm else 2}
mipmaps/generate=true
mipmaps/limit=-1
roughness/mode=0
process/fix_alpha_border=true
detect_3d/compress_to=0
'''
    if not os.path.exists(p) or 'compress/mode=2' not in open(p).read(): open(p, 'w', newline='\n').write(new)
LOD = ()  # Godot's automatic LOD mixes the wear mask of a bevel into the face next to it, so only list models without painted edges
def glb_import(f):
    r = 'res://' + os.path.relpath(f, NAT).replace('\\', '/'); p = f + '.import'
    if os.path.exists(p) and 'import_by_name' in open(p).read(): return
    open(p, 'w', newline='\n').write(f'''[remap]

importer="scene"
importer_version=1
type="PackedScene"

[deps]

source_file="{r}"

[params]

nodes/root_type=""
nodes/root_name=""
nodes/apply_root_scale=true
nodes/root_scale=1.0
meshes/ensure_tangents=true
meshes/generate_lods={'true' if os.path.basename(f)[:-4] in LOD else 'false'}
meshes/create_shadow_meshes=true
meshes/light_baking=1
animation/import=false
import_script/path="res://assets/materials/import_by_name.gd"
''')
for f in glob.glob(MAT + '/textures/*.jpg') + glob.glob(MAT + '/textures/*.png') + glob.glob(NAT + '/assets/garage/*.png'): tex_import(f)
for f in glob.glob(NAT + '/assets/garage/**/*.glb', recursive=True): glb_import(f)
print('ok', len(M) + 14, 'materials')
