"""Same models as build.py, written straight to .glb without starting Blender: seconds instead of minutes while things change.
build.py stays the one that also saves the .blend files.   python direct.py <what> [<what> ...]"""
import sys, os, types, json, struct, time
sys.dont_write_bytecode = True
for m in ('bpy', 'mathutils', 'mathutils.geometry', 'bmesh'): sys.modules.setdefault(m, types.ModuleType(m))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
argv = sys.argv; sys.argv = argv[:1]
def glb(path, items, data=None):
    """items: (node name, tk.Mesh, material, props). Same layout as Blender's exporter: position, normal, two UV sets, color in 16 bit."""
    J = dict(asset=dict(version='2.0', generator='Rust to Riches town kit'), scene=0, scenes=[dict(name='Scene', nodes=[])], nodes=[], meshes=[], materials=[], accessors=[], bufferViews=[]); B = bytearray(); mats = {}
    def put(a, ty, ct, target, **k):
        b = a.tobytes(); J['bufferViews'].append(dict(buffer=0, byteLength=len(b), byteOffset=len(B), target=target)); B.extend(b); B.extend(b'\0' * (-len(B) % 4)); J['accessors'].append(dict(bufferView=len(J['bufferViews']) - 1, componentType=ct, count=len(a), type=ty, **k)); return len(J['accessors']) - 1
    n = 0
    for nm, m, mat, props in items:
        if not m.n: continue
        V, N, U, D, C, T = m.arrays(); V, N, U, D = (np.ascontiguousarray(q, '<f4') for q in (V, N, U, D)); n += len(T)
        if mat not in mats: mats[mat] = len(mats); J['materials'].append(dict(name=mat, pbrMetallicRoughness=dict(baseColorFactor=[.8, .8, .8, 1], metallicFactor=0, roughnessFactor=.5)))
        at = dict(POSITION=put(V, 'VEC3', 5126, 34962, min=V.min(0).tolist(), max=V.max(0).tolist()), NORMAL=put(N, 'VEC3', 5126, 34962), TEXCOORD_0=put(U, 'VEC2', 5126, 34962), TEXCOORD_1=put(D, 'VEC2', 5126, 34962), COLOR_0=put((np.clip(C, 0, 1) * 65535 + .5).astype('<u2'), 'VEC4', 5123, 34962, normalized=True))
        ix = put(T.astype('<u4' if len(V) > 65535 else '<u2').ravel(), 'SCALAR', 5125 if len(V) > 65535 else 5123, 34963); J['meshes'].append(dict(name=nm, primitives=[dict(attributes=at, indices=ix, material=mats[mat])])); o = dict(name=nm, mesh=len(J['meshes']) - 1)
        if props: o['extras'] = {a: json.dumps(b) if isinstance(b, (list, dict)) else b for a, b in props.items()}
        J['nodes'].append(o)
    if data: J['nodes'].append(dict(name='data', extras=data))
    J['scenes'][0]['nodes'] = list(range(len(J['nodes']))); J['buffers'] = [dict(byteLength=len(B))]; s = json.dumps(J, separators=(',', ':')).encode(); s += b' ' * (-len(s) % 4)
    with open(path + '.new', 'wb') as f: f.write(struct.pack('<4sII', b'glTF', 2, 28 + len(s) + len(B)) + struct.pack('<I4s', len(s), b'JSON') + s + struct.pack('<I4s', len(B), b'BIN\0') + B)
    for k in range(60):  # the importer may be reading the old one
        try: os.replace(path + '.new', path); break
        except PermissionError: time.sleep(1)
    else: raise SystemExit(path + ' stayed locked')
    return n
def save(name, items, data=None, blend=True):
    import build as X
    p = os.path.join(X.OUT, name + '.glb')
    if not any(m.n for _, m, _, _ in items): [os.remove(q) for q in (p, p + '.import') if os.path.exists(q)]; print(f'  {name}: nothing left to build, file removed'); return
    n = glb(p, items, data); X.import_settings(p, name != 'plants'); print(f'  {name}: {len(items)} nodes, {n} triangles', flush=True)
def splice(path, items):
    """Put new versions of some nodes into a file that is there, the rest stays."""
    b = open(path, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; J = json.loads(b[20:20 + n]); B = b[28 + n:]; CT = {5123: '<u2', 5125: '<u4', 5126: '<f4'}; NC = dict(SCALAR=1, VEC2=2, VEC3=3, VEC4=4); new = {q[0] for q in items}; keep = []
    class Old:  # looks like a tk.Mesh to glb()
        pass
    def arr(i): a = J['accessors'][i]; v = J['bufferViews'][a['bufferView']]; k = NC[a['type']]; return np.frombuffer(B, CT[a['componentType']], a['count'] * k, v.get('byteOffset', 0) + a.get('byteOffset', 0)).reshape(-1, k)
    for o in J['nodes']:
        if o['name'] in new or 'mesh' not in o: continue
        p = J['meshes'][o['mesh']]['primitives'][0]; q = [arr(p['attributes'][k]) for k in ('POSITION', 'NORMAL', 'TEXCOORD_0', 'TEXCOORD_1', 'COLOR_0')]; q[4] = q[4] / 65535; T = arr(p['indices']).reshape(-1, 3); m = Old(); m.n = len(q[0]); m.arrays = (lambda r: lambda: r)((*q, T)); keep.append((o['name'], m, J['materials'][p['material']]['name'], o.get('extras')))
    return glb(path, keep + items)
if __name__ == '__main__':
    import build as X
    X.save = save
    if argv[1:] == ['walls']:  # the edges of the plots alone: the rest of the ground needs Blender's triangulation
        import ground as G
        out = []; G.walls(out); print('  ground:', splice(os.path.join(X.OUT, 'ground.glb'), out), 'triangles'); sys.exit()
    for k in argv[1:] or list(X.WHAT): t = time.time(); print('building', k, flush=True); X.WHAT[k](); print('  %.1f s' % (time.time() - t), flush=True)
