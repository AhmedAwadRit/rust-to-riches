"""blender -b --python preview.py -- out_prefix view,view part,part|all|prefix* [--bolts] [--res WxH] [--center x,y,z --radius mm] [--explode k]"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
from lib import view, mats
import bpy, fnmatch
a = store.args()
opt = {}
while any(x.startswith('--') for x in a):
    i = next(i for i, x in enumerate(a) if x.startswith('--'))
    k = a.pop(i)[2:]
    opt[k] = a.pop(i) if i < len(a) and k not in ('bolts', 'full') else True
out, views, parts = a[0], a[1].split(','), a[2].split(',')
store.clean_scene()
M = mats.build(store.TEX, list(mats.DEF))
al = [n for n in store.names() if not n.startswith(('m_', 'tool_', 'socket_', 'fault_'))]
use = []
for q in parts:
    neg = q.startswith('-')
    hit = al if q == 'all' else fnmatch.filter(store.names(), q.lstrip('-'))
    use = [u for u in use if u not in hit] if neg else use + [h for h in hit if h not in use]
obs, tot = [], 0
E_ = float(opt.get('explode', 0))
import json
sl = {}
if E_:
    J = json.load(open(os.path.join(store.HERE, '../../mech/data/engines/i4.json')))
    sl = {p['id']: p for p in J['parts']}
for n in use:
    p = store.load(n, 'full' not in opt)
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
view.studio(res)
view.lights((lo + hi) / 2, np.linalg.norm(hi - lo) / 2)
for v in views:
    d = v if v in view.VIEWS else tuple(float(x) for x in v.split('/'))
    view.shot(f"{out}_{v.replace('/', '_')}.png", d, c, R)
