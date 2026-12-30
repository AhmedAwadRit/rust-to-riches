"""Writes world/garage/garage.tscn from layout.py.   python write_scene.py
Everything under the nodes named here is generated; behavior lives in garage.gd."""
import os, math, re, json
from plan import *; import layout as L
HERE = os.path.dirname(os.path.abspath(__file__)); NAT = os.path.normpath(HERE + '/../..'); OUT = NAT + '/world/garage/garage.tscn'
ext, subs, nodes = {}, [], []
def uid(path):
    p = NAT + '/' + path + '.import'
    if os.path.exists(p): m = re.search(r'uid="(uid://[^"]+)"', open(p, encoding='utf8').read()); return m.group(1) if m else None
def res(path, typ='PackedScene'):
    if path not in ext: ext[path] = (len(ext) + 1, typ)
    return f'ExtResource("{ext[path][0]}")'
def g(x, y, z): return (x, z, -y - YO)     # building axes to garage.tscn
def tf(p, rz=0, rx=0, s=1):
    c, n = math.cos(math.radians(rz)), math.sin(math.radians(rz)); a, b = math.cos(math.radians(rx)), math.sin(math.radians(rx)); o = g(*p)
    m = [c, n * b, n * a, 0, a, -b, -n, c * b, c * a]; return 'Transform3D(' + ', '.join('%.6g' % (v * s + 0.) for v in m) + ', ' + ', '.join('%.6g' % (v + 0.) for v in o) + ')'
def node(name, typ=None, parent='.', inst=None, groups=None, **k):
    h = f'[node name="{name}"' + (f' type="{typ}"' if typ else '') + ('' if parent is None else f' parent="{parent}"') + (f' groups=[{", ".join(chr(34) + q + chr(34) for q in groups)}]' if groups else '') + (f' instance={inst}' if inst else '') + ']'
    nodes.append(h + '\n' + ''.join(f'{a.replace("__", "/")} = {b}\n' for a, b in k.items()))
def sub(typ, **k): i = f'{typ}_{len(subs)}'; subs.append(f'[sub_resource type="{typ}" id="{i}"]\n' + ''.join(f'{a.replace("__", "/")} = {b}\n' for a, b in k.items())); return f'SubResource("{i}")'
def q(s): return json.dumps(s)
node('garage', 'Node3D', None, script=res('world/garage/garage.gd', 'Script')); made = set()
def group(p):
    if p in made: return
    made.add(p); par, _, n = p.rpartition('/'); 
    if par: group(par)
    node(n, 'Node3D', par or '.')
def fix(f): return os.path.normpath(f).replace(chr(92), '/')
have = lambda f: os.path.exists(f'{NAT}/assets/garage/{f}.glb'); miss = []
def marks(kind, label, verb): return dict(groups=['interact'], metadata__kind=q(kind), metadata__label=q(label), metadata__verb=q(verb))
for grp, name, f, p, rz, it in L.SHELL + L.PROPS:
    group(grp); f = fix(f)
    if not have(f): miss.append(f); continue
    node(name, None, grp, res(f'assets/garage/{f}.glb'), transform=tf(p, rz), **(marks(*it) if it else {}))
group('markers')
for n, (x, y, z, rz) in L.MARK.items(): node(n, 'Marker3D', 'markers', transform=tf((x, y, z), rz))
for n, a, b in getattr(L, 'CAMS', []):
    A, B = g(*a), g(*b); f = [A[i] - B[i] for i in range(3)]; l = math.hypot(*f); f = [v / l for v in f]; r = [f[2], 0, -f[0]]; l = math.hypot(*r); r = [v / l for v in r]; u = [f[1] * r[2] - f[2] * r[1], f[2] * r[0] - f[0] * r[2], f[0] * r[1] - f[1] * r[0]]
    node(n, 'Marker3D', 'markers', transform='Transform3D(' + ', '.join('%.6g' % v for i in range(3) for v in (r[i], u[i], f[i])) + ', ' + ', '.join('%.6g' % v for v in A) + ')')
if hasattr(L, 'extra'): L.extra(globals())
o = f'[gd_scene load_steps={len(ext) + len(subs) + 1} format=3]\n\n'
for p, (i, t) in ext.items(): u = uid(p); o += f'[ext_resource type="{t}"' + (f' uid="{u}"' if u else '') + f' path="res://{p}" id="{i}"]\n'
open(OUT, 'w', newline='\n', encoding='utf8').write(o + '\n' + '\n'.join(subs) + ('\n' if subs else '') + '\n'.join(nodes)); print('nodes', len(nodes), 'missing', sorted(set(miss)))
