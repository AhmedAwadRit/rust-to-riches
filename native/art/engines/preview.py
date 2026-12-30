"""blender -b --python preview.py -- out_prefix view,view part,part|all|prefix* [--bolts] [--res WxH] [--fast (Workbench)] [--center x,y,z --radius mm]"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
from lib import view, mats
import bpy, fnmatch
a = store.args()
opt = {}
while any(x.startswith('--') for x in a):
    i = next(i for i, x in enumerate(a) if x.startswith('--'))
    k = a.pop(i)[2:]
    opt[k] = a.pop(i) if i < len(a) and k not in ('bolts', 'full', 'fast') else True
out, views, ask = a[0], a[1].split(','), a[2].split(',')
store.clean_scene()
M = mats.build(store.TEX, list(mats.DEF))
al = parts_ = parts()
use = []
for q in ask:
    neg = q.startswith('-')
    hit = al if q == 'all' else fnmatch.filter(sorted(set(store.names()) | set(al)), q.lstrip('-'))
    use = [u for u in use if u not in hit] if neg else use + [h for h in hit if h not in use]
obs, tot = [], 0
for n in use:
    p = piece(n, 'full' not in opt)
    tot += len(p)
    o = store.obj('part_' + n, p, M)
    obs.append(o)
if 'bolts' in opt:
    import fasteners
    bs = fasteners.place(M, {n for n in use})
    obs += bs
    tot += sum(len(b.data.polygons) for b in bs)
bpy.context.view_layer.update()
lo, hi = view.bounds(obs)
c = (lo + hi) / 2 if 'center' not in opt else np.array([float(x) for x in opt['center'].split(',')]) * .001
R = np.linalg.norm(hi - lo) / 2 * .92 if 'radius' not in opt else float(opt['radius']) * .001
print('TRIS', tot, 'size mm', ((hi - lo) * 1000).round(0), flush=True)
res = tuple(int(x) for x in opt.get('res', '960x720').split('x'))
if 'fast' in opt:
    view.quick(res)
    for n, m in M.items():
        rgb = [min(1, 1.6 * x ** .45) for x in m['pbr'][:3]]          # brighter than life, so shapes can be read
        m.diffuse_color = (*rgb, 1); m.metallic, m.roughness = 0, .5
else:
    view.studio(res, samples=int(opt.get('samples', 32)))
    view.lights((lo + hi) / 2, np.linalg.norm(hi - lo) / 2)
for v in views:
    d = v if v in view.VIEWS else tuple(float(x) for x in v.split('/'))
    view.shot(f"{out}_{v.replace('/', '_')}.png", d, c, R)
