"""Puts the engine together: <engine>.glb for the game and <engine>.blend to edit. blender -b --python export.py -- [engine] [tools]
Objects: part_<id> and bolt_<fastener id>, origins where a part is held or turns, meters, scale and rotation applied (bolts keep their placement).
"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
from lib import mats
import bpy, json, struct
import fasteners as Fa
from datakit import turn

DEST = os.path.normpath(os.path.join(store.HERE, '../../assets/engines'))


def simple(M):
    """The exporter wants plain texture links; the factors are written into the file afterwards."""
    for m in M.values():
        nt = m.node_tree; N, K = nt.nodes, nt.links
        b = next(n for n in N if n.type == 'BSDF_PRINCIPLED')
        tex = {n.image.name.rsplit('_', 1)[1]: n for n in N if n.type == 'TEX_IMAGE'}
        sep = next(n for n in N if n.type == 'SEPARATE_COLOR')
        K.new(tex['color'].outputs['Color'], b.inputs['Base Color'])
        K.new(sep.outputs[1], b.inputs['Roughness']); K.new(sep.outputs[2], b.inputs['Metallic'])


def patch(path, M, generator='Rust to Riches engine shop'):
    d = open(path, 'rb').read()
    n = struct.unpack('<I', d[12:16])[0]
    j = json.loads(d[20:20 + n]); rest = d[20 + n:]
    for m in j['materials']:
        col, met, rgh, ns = M[m['name']]['pbr'][:3], *M[m['name']]['pbr'][3:]
        p = m.setdefault('pbrMetallicRoughness', {})
        p['baseColorFactor'] = [round(float(c), 4) for c in col] + [1.0]
        p['metallicFactor'], p['roughnessFactor'] = met, rgh
        if 'normalTexture' in m:
            m['normalTexture']['scale'] = ns
        m.pop('doubleSided', None)
        m.pop('extensions', None)
    j['asset']['generator'] = generator
    j.pop('extensionsUsed', None)
    s = json.dumps(j, separators=(',', ':')).encode()
    s += b' ' * (-len(s) % 4)
    open(path, 'wb').write(d[:8] + struct.pack('<I', 20 + len(s) + len(rest)) + struct.pack('<I', len(s)) + b'JSON' + s + rest)
    return j


def glb(path, M):
    for me in bpy.data.meshes:
        if 'grime' in me.color_attributes:
            me.color_attributes.active_color = me.color_attributes['grime']
            me.color_attributes.render_color_index = me.color_attributes.find('grime')
    bpy.ops.export_scene.gltf(filepath=path, export_format='GLB', export_image_format='JPEG', export_image_quality=88, export_jpeg_quality=88, export_normals=True, export_tangents=False,
                              export_vertex_color='ACTIVE', export_all_vertex_colors=False, export_apply=False, export_animations=False, export_yup=True, export_materials='EXPORT',
                              export_cameras=False, export_lights=False, export_extras=False)
    j = patch(path, M)
    tri = {}
    for i, me in enumerate(j['meshes']):
        tri[i] = sum(j['accessors'][p['indices']]['count'] // 3 for p in me['primitives'])
    tot = sum(tri[n['mesh']] for n in j['nodes'] if 'mesh' in n)
    print(f"{path}: {os.path.getsize(path) / 1e6:.1f} MB, {len(j['nodes'])} nodes, {len(j['meshes'])} meshes, {tot} triangles drawn, {len(j['materials'])} materials, {len(j.get('images', []))} images")


def blend(path):
    """Saves with the pictures inside. The project is public, so no folder of this computer may stay in the file."""
    for im in bpy.data.images:
        if im.source == 'FILE':
            if not im.packed_file:
                im.pack()
            n = '//' + bpy.path.basename(im.filepath)
            for o, a in [(im, 'filepath_raw')] + [(k, 'filepath') for k in im.packed_files]:
                setattr(o, a, '/' * 600)            # a shorter text leaves the tail of the longer one in the file
                setattr(o, a, n)
    for s in bpy.data.scenes:
        s.render.filepath = '//'
    for s in bpy.data.screens:
        for q in (q for ar in s.areas for q in ar.spaces if q.type == 'FILE_BROWSER' and q.params):
            q.params.directory = b'/' * 600
            q.params.directory = b'//'
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=path, compress=True, relative_remap=False)


def jpegs():
    """Textures as JPEG, so the .blend stays small."""
    for im in list(bpy.data.images):
        if im.source == 'FILE' and im.filepath.endswith('.png'):
            f = im.filepath[:-4] + '.jpg'
            if not os.path.exists(f) or os.path.getmtime(f) < os.path.getmtime(im.filepath):
                s = bpy.context.scene.render.image_settings
                s.file_format = 'JPEG'; s.quality = 90; s.color_mode = 'RGB'
                sv = bpy.context.scene.view_settings.view_transform
                bpy.context.scene.view_settings.view_transform = 'Raw' if 'Raw' in [e.identifier for e in bpy.context.scene.view_settings.bl_rna.properties['view_transform'].enum_items] else sv
                im.file_format = 'JPEG'
                im.save(filepath=f, quality=90)
            cs = im.colorspace_settings.name
            im.filepath = f; im.reload(); im.colorspace_settings.name = cs


def turned(p, T):
    q = Piece(p.v @ T, p.t, p.m, p.n @ T, p.uv)
    q.o, q.c = p.o @ T, p.c
    return q


def engine():
    """Parts named in TWIN use the mesh of the part they are equal to, so the graphics card draws both in one go."""
    store.clean_scene()
    E, T = store.ENGINE, turn(getattr(L, 'TURN', 0))
    only = getattr(L, 'DRESS', None)            # an engine in other clothes: just the parts that differ, no bolts
    al = [n for n in parts() if n not in TWIN and (only is None or n in only)]
    ps = {n: turned(store.load(n, True), T) for n in al}
    used = {G.MATS[i] for p in ps.values() for i in set(p.m.tolist())} | {'steel_zinc', 'steel_black', 'steel_thread', 'spring_steel'}
    M = mats.build(store.TEX, sorted(used))
    recolor(M)
    me = {n: store.obj('part_' + n, p, M).data for n, p in ps.items()}
    for n, (src, m, t) in TWIN.items():
        if only is not None and n not in only:
            continue
        p = ps[src]
        store.obj('part_' + n, p, M, origin=(p.o @ T.T @ m + t) @ T, mesh=me[src], turn=T.T @ m @ T)
    if only is None:
        Fa.place(M, turn=T)
    jpegs()
    bpy.context.view_layer.update()
    blend(os.path.join(store.HERE, E + '.blend'))
    simple(M)
    os.makedirs(DEST, exist_ok=True)
    glb(os.path.join(DEST, E + '.glb'), M)
    if only is not None:
        borrow(os.path.join(DEST, E + '.glb'), L.DATA)


def borrow(path, base):
    """Pictures that <base> has already lie next to it as <base>_<name>.jpg (tools/unpack_glb.py). The file points there, so the game loads them once."""
    b = open(path, 'rb').read()
    n = struct.unpack('<I', b[12:16])[0]
    j, body = json.loads(b[20:20 + n]), b[20 + n + 8:]
    cut = lambda v: body[v.get('byteOffset', 0):v.get('byteOffset', 0) + v['byteLength']]
    gone = set()
    for im in j['images']:
        f = f"{base}_{im['name']}.jpg"
        if os.path.exists(os.path.join(DEST, f)) and open(os.path.join(DEST, f), 'rb').read() == cut(j['bufferViews'][im['bufferView']]):
            gone.add(im.pop('bufferView')); im.pop('mimeType'); im['uri'] = f
    keep, out, new = {}, [], b''
    for i, v in enumerate(j['bufferViews']):
        if i not in gone:
            keep[i] = len(out)
            d = cut(v)
            out.append({**v, 'byteOffset': len(new)}); new += d + bytes(-len(d) % 4)
    for x in j['accessors'] + [im for im in j['images'] if 'bufferView' in im]:
        x['bufferView'] = keep[x['bufferView']]
    j['bufferViews'], j['buffers'][0]['byteLength'] = out, len(new)
    t = json.dumps(j, separators=(',', ':')).encode(); t += b' ' * (-len(t) % 4)
    open(path, 'wb').write(struct.pack('<4sII', b'glTF', 2, 28 + len(t) + len(new)) + struct.pack('<I4s', len(t), b'JSON') + t + struct.pack('<I4s', len(new), b'BIN\0') + new)
    print(f'{path}: {len(new) / 1e6:.1f} MB, {len(gone)} pictures shared with {base}')


def recolor(M):
    """An engine may have paint of its own: {material: linear color} in its layout."""
    for n, c in getattr(L, 'COLOR', {}).items():
        if n in M:
            M[n]['pbr'] = [*c, *M[n]['pbr'][3:]]


def hold(ob, name, o, x, up):
    """An empty where a hand closes. x: along the handle, away from the working end; up: its upper side, which is +Y in the game.
    A glTF file wants every name once, so it is called grip__<tool>; assets/engines/tools_import.gd shortens it to `grip`."""
    from mathutils import Matrix
    e = bpy.data.objects.new(name, None)
    e.empty_display_type = 'ARROWS'; e.empty_display_size = .03
    x = unit(np.asarray(x, float)); z = unit(np.asarray(up, float) - x * np.dot(up, x)); y = np.cross(z, x)
    m = np.eye(4); m[:3, 0], m[:3, 1], m[:3, 2], m[:3, 3] = x, y, z, np.asarray(o, float) * .001
    e.parent = ob
    e.matrix_local = Matrix(m.tolist())
    bpy.context.scene.collection.objects.link(e)


def tools():
    store.clean_scene()
    al = [n for n in store.names() if n.startswith(('tool_', 'socket_'))]
    ps = {n: store.load(n) for n in al}
    M = mats.build(store.TEX, sorted({G.MATS[i] for p in ps.values() for i in set(p.m.tolist())}))
    f = os.path.join(store.CACHE, 'hand_tools.json')      # written by tools_hand.py
    more = json.load(open(f)) if os.path.exists(f) else {'grips': {}, 'tint': {}}
    for n, p in ps.items():
        tint = more['tint'].get(n)
        if tint:
            c = np.ones((len(p.t), 3, 4))
            for mat, rgb in tint.items():
                c[p.m == G.MI[mat], :, :3] = rgb
            p.c = c
        ob = store.obj(n, p, M)
        for k, (o, x, up) in more['grips'].get(n, {}).items():
            hold(ob, f'{k}__{n}', o, x, up)
    jpegs()
    blend(os.path.join(store.HERE, 'tools.blend'))
    simple(M)
    glb(os.path.join(DEST, 'tools.glb'), M)


if __name__ == '__main__':
    want = store.args() or ['engine', 'tools']
    for w in want:
        dict(engine=engine, tools=tools)[w]()
