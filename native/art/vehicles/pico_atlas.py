"""UV2 of the Pico: one atlas for everything painted. Collects the faces in Blender, lets pack_atlas.py find the places, writes them back.

Islands keep their real proportions. Outer skins get the most room, inner panels 60%, the coated underside 42% (per meter)."""
import bpy, numpy as np, os, time, hashlib, shutil, subprocess
HERE = os.path.dirname(os.path.abspath(__file__)); CACHE = os.path.join(os.environ.get('TEMP', '/tmp'), 'pico_cache')
OUTER = ('body_side', 'body_roof', 'body_ends', 'fender_', 'hinge_hood', 'hinge_hatch', 'hinge_door', 'hinge_fuel')
def share(name, mat): return .42 if mat == 'paint_under' else 1.0 if name.startswith(OUTER) else .60
def painted(s):
    """All faces with paint, as arrays in space: object, loops, corner positions, UV1."""
    out = []
    for n, o in s.o.items():
        if o.type != 'MESH': continue
        me = o.data; mats = [m.name for m in me.materials]
        if not {'paint_body', 'paint_under'} & set(mats): continue
        nl = len(me.loops); vi = np.empty(nl, int); me.loops.foreach_get('vertex_index', vi); co = np.empty(len(me.vertices) * 3); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3)
        uv = np.empty(nl * 2); me.uv_layers['UV1'].data.foreach_get('uv', uv); uv = uv.reshape(-1, 2); nr = np.empty(nl * 3); me.corner_normals.foreach_get('vector', nr); nr = nr.reshape(-1, 3)
        k = len(me.polygons); ls = np.empty(k, int); lt = np.empty(k, int); mi = np.empty(k, int); me.polygons.foreach_get('loop_start', ls); me.polygons.foreach_get('loop_total', lt); me.polygons.foreach_get('material_index', mi)
        W = s.world[n]; P = co[vi] @ W[:3, :3].T + W[:3, 3]; N = nr @ W[:3, :3].T
        for j, m in enumerate(mats):
            if m in ('paint_body', 'paint_under'):
                f = np.nonzero(mi == j)[0]
                if len(f): out.append(dict(name=n, o=o, mat=m, ls=ls[f], lt=lt[f], P=P, N=N, uv=uv, all=ls))
    return out
def fan(q):
    """Triangles as loop numbers, cut the way the exporter cuts them."""
    me = q['o'].data; me.calc_loop_triangles(); n = len(me.loop_triangles); T = np.empty(n * 3, int); p = np.empty(n, int); me.loop_triangles.foreach_get('loops', T); me.loop_triangles.foreach_get('polygon_index', p); k = np.zeros(len(me.polygons), bool); k[np.searchsorted(q['all'], q['ls'])] = True; q['poly'] = p[k[p]]; return T.reshape(-1, 3)[k[p]]
def atlas(s, faces=None):
    """Writes the layer UV2. `faces`: also save the painted triangles there, for the mask painter."""
    t0 = time.time(); src = painted(s); uv = []; P = []; N = []; idx = []; und = []; sh = []; pl = []
    for i, q in enumerate(src): q['T'] = T = fan(q); uv.append(q['uv'][T]); P.append(q['P'][T]); N.append(q['N'][T]); idx.append(np.full(len(T), i)); und.append(np.full(len(T), q['mat'] == 'paint_under')); sh.append(np.full(len(T), share(q['name'], q['mat']))); pl.append(q['poly'] + i * 10 ** 6)
    d = dict(uv1=np.vstack(uv), P=np.vstack(P).astype(np.float32), N=np.vstack(N).astype(np.float32), i=np.concatenate(idx), under=np.concatenate(und), share=np.concatenate(sh), poly=np.concatenate(pl), names=np.array([q['name'] for q in src]))
    h = hashlib.md5(np.round(d['uv1'] * 1e5).astype(np.int64).tobytes() + np.round(d['P'] * 1e4).astype(np.int64).tobytes() + open(os.path.join(HERE, 'pack_atlas.py'), 'rb').read()).hexdigest()[:12]; a, b = (os.path.join(CACHE, f'atlas_{x}_{h}.npz') for x in ('in', 'out'))
    if not os.path.exists(b): np.savez(a, **d); r = subprocess.run([shutil.which('python'), os.path.join(HERE, 'pack_atlas.py'), a, b], capture_output=True, text=True, env={k: v for k, v in os.environ.items() if not k.startswith('PYTHON')}); print(r.stdout, r.stderr[-1500:]); assert os.path.exists(b)
    uv2 = np.load(b)['uv']; k = 0
    for q in src:
        T = q['T']; m = q['o'].data; l2 = m.uv_layers.get('UV2') or m.uv_layers.new(name='UV2'); x = np.zeros(len(m.loops) * 2, np.float32); l2.data.foreach_get('uv', x); x = x.reshape(-1, 2); x[T.ravel()] = uv2[k:k+len(T)].reshape(-1, 2); l2.data.foreach_set('uv', x.ravel()); k += len(T)
    if faces: np.savez(faces, uv=uv2.astype(np.float32), **{x: d[x] for x in ('P', 'N', 'i', 'under', 'names')})
    print('atlas', len(src), 'surfaces', k, 'triangles, time', round(time.time() - t0, 1)); return b
