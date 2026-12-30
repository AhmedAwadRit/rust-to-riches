"""Builds the town's models.   blender --background --python build.py -- <what> [<what> ...]   (no names = everything)"""
import json, sys, os, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.dont_write_bytecode = True
import numpy as np, tk
ONLY_BLEND = '--only-blend' in sys.argv  # the .glb files come from direct.py, which needs no Blender
OUT = os.path.normpath(os.path.join(HERE, '..', '..', 'assets', 'town')); BLEND = os.path.join(HERE, 'blend')
def import_settings(path, lods=True):
    """Godot reads these before it imports the model: our import script, levels of detail on, no animation."""
    import re
    f = path + '.import'; want = {'import_script/path': '"res://world/town/town_import.gd"', 'meshes/generate_lods': str(lods).lower(), 'animation/import': 'false', 'meshes/create_shadow_meshes': 'true', 'nodes/use_name_suffixes': 'false', 'meshes/light_baking': '1', 'meshes/ensure_tangents': 'true'}
    s = open(f, encoding='utf8').read() if os.path.exists(f) else '[remap]\n\nimporter="scene"\nimporter_version=1\ntype="PackedScene"\n\n[deps]\n\nsource_file="res://assets/town/%s"\n\n[params]\n\n' % os.path.basename(path)
    for k, v in want.items(): s = re.sub(r'(?m)^' + re.escape(k) + r'=.*$', lambda m: k + '=' + v, s) if re.search(r'(?m)^' + re.escape(k) + '=', s) else s + f'{k}={v}\n'
    open(f, 'w', encoding='utf8', newline='\n').write(s)
def save(name, items, data=None, blend=True):
    """items: (node name, Mesh, material, props)"""
    import blocks
    tk.clear(); n = 0; items, extra = blocks.join(name, items); [tk.empty(nm, {k: json.dumps(v) if isinstance(v, (list, dict)) else v for k, v in p.items()}) for nm, p in extra]
    for nm, m, mat, props in items:
        if m.n: tk.to_blender(nm, m, mat, props); n += m.tris()
    if not n: [os.remove(q) for q in (os.path.join(OUT, name + '.glb'), os.path.join(OUT, name + '.glb.import')) if os.path.exists(q)]; print(f'  {name}: nothing left to build, file removed'); return
    if data: tk.empty('data', data)
    import bpy, direct
    if blend: os.makedirs(BLEND, exist_ok=True); bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=os.path.join(BLEND, name + '.blend'), compress=True, check_existing=False)
    if ONLY_BLEND: print(f'  {name}: {len(items)} nodes, {n} triangles, .blend only', flush=True); return
    direct.glb(os.path.join(OUT, name + '.glb'), items, data, extra); import_settings(os.path.join(OUT, name + '.glb'), name != 'plants'); print(f'  {name}: {len(items)} nodes, {n} triangles')
def roads():
    import roads as R
    out = []; R.build(out); save('roads', out)
def ground():
    import roads as R, ground as G
    X, T, lines = R.build([]); out = []; G.build(out, lines); save('ground', out)
def masses():
    import masses as Q
    out = []; Q.build(out, DONE); save('masses', out)
def coast():
    import coast as C
    out = []; C.build(out); save('coast', out)
def far():
    import coast as C
    out = []; C.far(out); save('far', out)
def houses():
    import houses as H
    out = []; H.build(out); save('houses', out); json.dump(dict(hedges=H.HEDGES, beds=H.BEDS), open(os.path.join(HERE, 'made_houses.json'), 'w'))
def front():
    import front as F
    F.BEDS.clear(); F.HEDGES.clear(); out = []; F.build(out); save('front', out); json.dump(dict(hedges=F.HEDGES, beds=F.BEDS), open(os.path.join(HERE, 'made_front.json'), 'w'))
def works():
    import works as F
    F.HEDGES.clear(); out = []; F.build(out); save('works', out); json.dump(dict(hedges=F.HEDGES, beds=F.BEDS), open(os.path.join(HERE, 'made_works.json'), 'w'))
def street():
    import street as F
    out = []; F.build(out); save('street', out)
def plants():
    import plants as F
    out = []; F.build(out); save('plants', out)
def shops():
    import shops as F
    F.HEDGES.clear(); out = []; F.build(out); save('shops', out); json.dump(dict(hedges=F.HEDGES, beds=F.BEDS), open(os.path.join(HERE, 'made_shops.json'), 'w'))
def rail():
    import rail as F
    F.HEDGES.clear(); out = []; F.build(out); save('rail', out); json.dump(dict(hedges=F.HEDGES, beds=F.BEDS), open(os.path.join(HERE, 'made_rail.json'), 'w'))
def lots():
    import lots as F
    out = []; F.build(out); save('lots', out); json.dump(dict(hedges=[], beds=F.BEDS), open(os.path.join(HERE, 'made_yards.json'), 'w'))
DONE = {'I1', 'I2', 'I3', 'I4', 'I5', 'I7', 'I8', 'F3', 'K1', 'K2', 'B1', 'B2', 'B3', 'C1', 'C2', 'C3', 'C4', 'C5', 'D1', 'D2', 'D3', 'D4', 'D5', 'E1', 'E2', 'F1', 'F2', 'A2', 'A3', 'A4', 'H1', 'I6', 'J1', 'S1', 'S2', 'S3', 'S4', 'S5', 'N1', 'N2', 'N3', 'N4', 'N5'}
WHAT = {k: v for k, v in list(globals().items()) if callable(v) and k in ('roads', 'ground', 'masses', 'coast', 'houses', 'front', 'works', 'shops', 'rail', 'lots', 'street', 'props', 'plants', 'far')}
if __name__ == '__main__':
    a = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    for w in [k for k in a if k != '--only-blend'] or WHAT:
        t = time.time(); print('building', w); WHAT[w](); print(f'  {time.time() - t:.1f} s')
