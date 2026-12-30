"""Finished parts live in a cache as arrays, so one part can be rebuilt without the others."""
import bpy, os, sys, time, numpy as np
from . import geo, mats

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ENGINE = os.environ.get('RTR_ENGINE', 'i4')          # which engine the scripts work on: i4, v8 ...
BASE = os.environ.get('RTR_ENGINE_WORK') or os.path.join(__import__('tempfile').gettempdir(), 'rtr_engine')
WORK = BASE if ENGINE == 'i4' else os.path.join(BASE, ENGINE)
CACHE = os.path.join(WORK, 'cache')
LEAN = os.path.join(WORK, 'lean')           # after lean.py: what is exported
TEX = os.path.join(BASE, 'tex')


def clean_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def weld(p):
    k = np.round(p.v * 2000).astype(np.int64)
    _, i, j = np.unique(k, axis=0, return_index=True, return_inverse=True)
    j = j.ravel()
    t = j[p.t]
    ok = (t[:, 0] != t[:, 1]) & (t[:, 1] != t[:, 2]) & (t[:, 0] != t[:, 2])
    a, b, c = (p.v[i][t[:, x]] for x in range(3))
    ok &= np.linalg.norm(np.cross(b - a, c - a), axis=1) > 1e-6
    _, first = np.unique(np.sort(t, axis=1), axis=0, return_index=True)
    once = np.zeros(len(t), bool); once[first] = True
    ok &= once
    return geo.Piece(p.v[i], t[ok], p.m[ok], p.n[ok], None if p.uv is None else p.uv[ok])


def save(name, p, origin=None, z=None, x=None):
    """origin: where the part turns or is held. z, x: local axes for objects that are placed turned (fasteners)."""
    if p.n is None:
        p = geo.shade(p)
    geo.settle(p)
    if p.uv is None:
        p.uv = geo.box_uv(p)
    p = weld(p)
    o = (p.lo + p.hi) / 2 if origin is None else np.asarray(origin, float)
    os.makedirs(CACHE, exist_ok=True)
    np.savez_compressed(os.path.join(CACHE, name + '.npz'), v=p.v.astype(np.float32), t=p.t.astype(np.int32), m=np.array([geo.MATS[i] for i in range(len(geo.MATS))])[p.m],
                        n=p.n.astype(np.float32), uv=p.uv.astype(np.float32), o=o)
    print(f'  {name:28s} {len(p):6d} tris  size {np.round(p.hi - p.lo, 1)}  at {np.round(o, 1)}', flush=True)
    return p


def save_lean(name, p, o, c=None):
    os.makedirs(LEAN, exist_ok=True)
    extra = {} if c is None else {'c': c.astype(np.float32)}
    np.savez_compressed(os.path.join(LEAN, name + '.npz'), v=p.v.astype(np.float32), t=p.t.astype(np.int32), m=np.array(geo.MATS)[p.m],
                        n=p.n.astype(np.float32), uv=p.uv.astype(np.float32), o=o, **extra)


def load(name, lean=False):
    f = os.path.join(LEAN, name + '.npz')
    d = np.load(f if lean and os.path.exists(f) else os.path.join(CACHE, name + '.npz'))
    p = geo.Piece(d['v'], d['t'], np.array([geo.MI[x] for x in d['m']]), d['n'].astype(float), d['uv'])
    c = d['c'] if 'c' in d.files else None
    if c is None:
        p = weld(p)
    p.o, p.c = d['o'], c
    return p


def names(prefix=''):
    return sorted(f[:-4] for f in os.listdir(CACHE) if f.endswith('.npz') and f.startswith(prefix))


def obj(name, p, M, origin=None, mesh=None, turn=None):
    """A Blender object in meters with custom normals, UVs, grime color, origin moved to p.o. turn: rows of its rotation, for the second of two equal parts."""
    o = p.o if origin is None else np.asarray(origin, float)
    if mesh is None:
        me = bpy.data.meshes.new(name)
        me.vertices.add(len(p.v)); me.vertices.foreach_set('co', ((p.v - o) * .001).astype(np.float32).ravel())
        me.loops.add(len(p.t) * 3); me.loops.foreach_set('vertex_index', p.t.astype(np.int32).ravel())
        me.polygons.add(len(p.t)); me.polygons.foreach_set('loop_start', np.arange(0, len(p.t) * 3, 3, dtype=np.int32))
        used = sorted(set(p.m.tolist()))
        for i in used:
            me.materials.append(M[geo.MATS[i]])
        me.polygons.foreach_set('material_index', np.searchsorted(used, p.m).astype(np.int32))
        me.polygons.foreach_set('use_smooth', np.ones(len(p.t), bool))
        uv = me.uv_layers.new(name='UVMap'); uv.data.foreach_set('uv', p.uv.astype(np.float32).ravel())
        c = me.color_attributes.new('grime', 'FLOAT_COLOR', 'CORNER')
        col = np.ones((len(p.t) * 3, 4), np.float32) if getattr(p, 'c', None) is None else p.c.reshape(-1, 4)
        c.data.foreach_set('color', col.astype(np.float32).ravel())
        me.update(calc_edges=True); me.validate()
        me.normals_split_custom_set(p.n.reshape(-1, 3).tolist())
    else:
        me = mesh
    ob = bpy.data.objects.new(name, me)
    ob.location = o * .001
    if turn is not None:
        from mathutils import Matrix
        m = Matrix(np.asarray(turn).T.tolist()).to_4x4(); m.translation = (o * .001).tolist()
        ob.matrix_world = m
    bpy.context.scene.collection.objects.link(ob)
    return ob


def args():
    return sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []


def run(builders):
    """builders: {name: function}. Command line picks some of them."""
    want = [a for a in args() if not a.startswith('-')] or list(builders)
    clean_scene()
    for n in want:
        t = time.time()
        print(n, flush=True)
        geo.DETAIL = getattr(sys.modules.get('layout'), 'STEPS', geo.STEPS).get(n, 1.0)
        builders[n]()
        print(f'  [{time.time() - t:.1f} s]', flush=True)
