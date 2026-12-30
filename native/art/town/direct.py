"""Same models as build.py, written straight to .glb without starting Blender: seconds instead of minutes while things change.
build.py stays the one that also saves the .blend files.   python direct.py <what> [<what> ...]"""
import sys, os, types, json, struct, time
sys.dont_write_bytecode = True
for m in ('bpy', 'mathutils', 'mathutils.geometry', 'bmesh'): sys.modules.setdefault(m, types.ModuleType(m))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
def cdt(verts, edges, faces, kind, eps, ids):
    """Stands in for mathutils.geometry.delaunay_2d_cdt: every given edge is in the result, split where edges cross or where a corner lies on one.
    Returns (points, None, triangles, None, None, per triangle a list that is empty outside all faces)."""
    from scipy.spatial import Delaunay, cKDTree
    P = np.array([tuple(v) for v in verts], float); S = [tuple(e) for e in edges] + [(f[i], f[(i + 1) % len(f)]) for f in faces for i in range(len(f))]
    tol = max(eps, 1e-4) * 10; n_given = len(P); go = np.arange(n_given)
    def close(P, S, go):  # corners that are as good as the same become one
        root = np.arange(len(P)); par = cKDTree(P).query_pairs(tol, output_type='ndarray')
        for a, b in par:
            while root[a] != a: a = root[a]
            while root[b] != b: b = root[b]
            root[max(a, b)] = min(a, b)
        for i in range(len(P)): root[i] = root[root[i]]
        own = np.unique(root); new = np.full(len(P), -1); new[own] = np.arange(len(own)); S = new[root[S]]; S = S[S[:, 0] != S[:, 1]]; return P[own], np.unique(np.sort(S, 1), axis=0), len(par)
    S = np.array(S)
    for turn in range(12):  # cut the edges where they cross or run through a corner, until none does any more
        P, S, joined = close(P, S, go); A, B = P[S[:, 0]], P[S[:, 1]]; d = B - A; L = np.linalg.norm(d, axis=1); lo, hi = np.minimum(A, B), np.maximum(A, B); cut = [[] for _ in S]; add = []; tree = cKDTree(P); done = 0
        for i, near in enumerate(tree.query_ball_point((A + B) / 2, L / 2 + tol)):
            near = np.array([k for k in near if k != S[i, 0] and k != S[i, 1]], int)
            if len(near): q = P[near] - A[i]; t = q @ d[i] / L[i] ** 2; h = np.abs(q[:, 0] * d[i, 1] - q[:, 1] * d[i, 0]) / L[i]; cut[i] += [(t[k], near[k]) for k in np.nonzero((h < tol) & (t > 0) & (t < 1))[0]]
        for i in range(len(S)):
            if cut[i]: done += 1; continue  # first the corners, the crossings in the next turn
            j = np.nonzero((lo[i + 1:, 0] < hi[i, 0]) & (hi[i + 1:, 0] > lo[i, 0]) & (lo[i + 1:, 1] < hi[i, 1]) & (hi[i + 1:, 1] > lo[i, 1]))[0] + i + 1
            j = j[(S[j] != S[i, 0]).all(1) & (S[j] != S[i, 1]).all(1)]; j = np.array([k for k in j if not cut[k] or cut[k][-1][1] >= len(P)], int)
            if not len(j): continue
            den = d[i, 0] * d[j, 1] - d[i, 1] * d[j, 0]; w = A[j] - A[i]; ok = np.abs(den) > 1e-12; den = np.where(ok, den, 1); t = (w[:, 0] * d[j, 1] - w[:, 1] * d[j, 0]) / den; u = (w[:, 0] * d[i, 1] - w[:, 1] * d[i, 0]) / den
            for k in np.nonzero(ok & (t > 0) & (t < 1) & (u > 0) & (u < 1))[0]: n = len(P) + len(add); add.append(A[i] + d[i] * t[k]); cut[i].append((t[k], n)); cut[j[k]].append((u[k], n)); done += 1
        E = []
        for (a, b), c in zip(S, cut): k = [a] + [n for _, n in sorted(c)] + [b]; E += [(x, y) for x, y in zip(k, k[1:]) if x != y]
        S = np.array(E); P = np.concatenate([P, np.array(add).reshape(-1, 2)])
        if not done and not joined: break
    P, S, _ = close(P, S, go); E = {tuple(e) for e in S.tolist()}; print(f'    lines cut in {turn + 1} turns', flush=True)
    T = Delaunay(P, qhull_options='Qbb Qc Qz Q12 Qt').simplices; a = P[T]; cr = (a[:, 1, 0] - a[:, 0, 0]) * (a[:, 2, 1] - a[:, 0, 1]) - (a[:, 1, 1] - a[:, 0, 1]) * (a[:, 2, 0] - a[:, 0, 0]); T = np.where((cr < 0)[:, None], T[:, ::-1], T)
    X = [(float(x), float(y)) for x, y in P]; O = {}; N = {}  # directed edge -> third corner, and the corners around each corner
    def orient(i, j, k): return (X[j][0] - X[i][0]) * (X[k][1] - X[i][1]) - (X[j][1] - X[i][1]) * (X[k][0] - X[i][0])
    def tri(i, j, k):
        for u, v, w in ((i, j, k), (j, k, i), (k, i, j)): O[(u, v)] = w; N.setdefault(u, set()).add(v)
    def untri(i, j, k):
        for u, v in ((i, j), (j, k), (k, i)): O.pop((u, v), None); N[u].discard(v)
    for i, j, k in T.tolist(): tri(i, j, k)
    todo = [e for e in E if e not in O and (e[1], e[0]) not in O]; first = len(todo); lost = 0; pops = 0; print(f'    {len(P)} points, {len(E)} edges, {first} missing', flush=True)
    while todo:  # turn the edges that stand in the way until the wanted one is there
        a, b = todo.pop(); pops += 1
        if pops > first * 12 + 500: lost += len(todo) + 1; break
        if (a, b) in O or (b, a) in O: continue
        way, hit = [], None
        for v in list(N.get(a, ())):
            w = O.get((a, v))
            if w is None: continue
            o1, o2 = orient(a, b, v), orient(a, b, w)
            if o1 < 0 < o2 and orient(v, w, b) * orient(v, w, a) < 0: way = [(v, w)]; break
            for q, o_ in ((v, o1), (w, o2)):
                if abs(o_) < 1e-9 and (X[q][0] - X[a][0]) * (X[b][0] - X[a][0]) + (X[q][1] - X[a][1]) * (X[b][1] - X[a][1]) > 0: hit = q
        if not way:
            if hit is not None and hit != b: todo += [(a, hit), (hit, b)]
            else: lost += 1
            continue
        for _ in range(4000):
            v, w = way[-1]; x = O.get((w, v))
            if x is None or x == b: break
            o_ = orient(a, b, x)
            if abs(o_) < 1e-12: hit = x; break
            way.append((v, x) if o_ > 0 else (x, w))
        else: lost += 1; continue
        if hit is not None and x == hit and x != b: todo += [(a, hit), (hit, b)]; continue
        turns = 0
        while way and turns < 3000:
            v, w = way.pop(0); turns += 1; m, n = O.get((v, w)), O.get((w, v))
            if m is None or n is None: continue
            if orient(n, w, m) > 0 and orient(m, v, n) > 0:
                untri(v, w, m); untri(w, v, n); tri(n, w, m); tri(m, v, n)
                if len({m, n, a, b}) == 4 and orient(a, b, m) * orient(a, b, n) < 0 and orient(m, n, a) * orient(m, n, b) < 0: way.append((m, n))
            else: way.append((v, w))
        lost += (a, b) not in O and (b, a) not in O
    T = np.array([(i, j, k) for (i, j), k in O.items() if i < j and i < k]); print(f'  triangulated: {len(P)} points, {len(T)} triangles; {first} edges had to be turned in, {lost} not possible', flush=True)
    c = P[T].mean(1); inside = np.zeros(len(T), bool); o = np.argsort(c[:, 0]); cx = c[o, 0]; P_ = np.array([tuple(v) for v in verts], float)
    for f in faces:
        q = P_[list(f)]; a, b = np.searchsorted(cx, [q[:, 0].min(), q[:, 0].max()]); k = o[a:b]; k = k[~inside[k]]; p = c[k]
        if not len(k): continue
        r = np.zeros(len(k), bool)
        for u, v in zip(q, np.roll(q, -1, 0)): s = (u[1] > p[:, 1]) != (v[1] > p[:, 1]); r ^= s & (p[:, 0] < (v[0] - u[0]) * (p[:, 1] - u[1]) / (v[1] - u[1] if v[1] != u[1] else 1) + u[0])
        inside[k[r]] = True
    return P, None, T.tolist(), None, None, [[0] if v else [] for v in inside]
IN_BLENDER = hasattr(sys.modules['bpy'], 'data')
if not IN_BLENDER: sys.modules['mathutils.geometry'].delaunay_2d_cdt = cdt; sys.modules['mathutils'].Vector = tuple; argv = sys.argv; sys.argv = argv[:1]
def glb(path, items, data=None, extra=()):
    """items: (node name, tk.Mesh, material, props). Same layout as Blender's exporter: position, normal, two UV sets, color in 16 bit."""
    J = dict(asset=dict(version='2.0', generator='Rust to Riches town kit'), scene=0, scenes=[dict(name='Scene', nodes=[])], nodes=[], meshes=[], materials=[], accessors=[], bufferViews=[]); B = bytearray(); mats = {}
    def put(a, ty, ct, target, **k):
        b = a.tobytes(); J['bufferViews'].append(dict(buffer=0, byteLength=len(b), byteOffset=len(B), target=target)); B.extend(b); B.extend(b'\0' * (-len(B) % 4)); J['accessors'].append(dict(bufferView=len(J['bufferViews']) - 1, componentType=ct, count=len(a), type=ty, **k)); return len(J['accessors']) - 1
    n = 0
    for nm, m, mat, props in items:
        if not m.n: continue
        V, N, U, D, C, T = m.arrays(); V, N, U, D = (np.ascontiguousarray(q, '<f4') for q in (V, N, U, D)); n += len(T); only = props and (props.get('shadow') == 2 or props.get('hidden'))
        if only: V, i = np.unique(np.round(V, 3), axis=0, return_inverse=True); T = i.reshape(-1)[T]; T = T[(T[:, 0] != T[:, 1]) & (T[:, 1] != T[:, 2]) & (T[:, 0] != T[:, 2])]; V = np.ascontiguousarray(V, '<f4'); N = np.zeros((len(V), 3)); f = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]).astype(float); [np.add.at(N, T[:, k], f) for k in range(3)]; l = np.linalg.norm(N, axis=1)[:, None]; N = np.ascontiguousarray(np.where(l > 1e-9, N / np.maximum(l, 1e-9), [0, 1., 0]), '<f4')  # a shadow or something to stand on needs the shape and nothing else
        if mat not in mats: mats[mat] = len(mats); J['materials'].append(dict(name=mat, pbrMetallicRoughness=dict(baseColorFactor=[.8, .8, .8, 1], metallicFactor=0, roughnessFactor=.5)))
        at = dict(POSITION=put(V, 'VEC3', 5126, 34962, min=V.min(0).tolist(), max=V.max(0).tolist()))
        at.update(NORMAL=put(N, 'VEC3', 5126, 34962))
        if not only: at.update(TEXCOORD_0=put(U, 'VEC2', 5126, 34962), TEXCOORD_1=put(D, 'VEC2', 5126, 34962), COLOR_0=put((np.clip(C, 0, 1) * 65535 + .5).astype('<u2'), 'VEC4', 5123, 34962, normalized=True))
        ix = put(T.astype('<u4' if len(V) > 65535 else '<u2').ravel(), 'SCALAR', 5125 if len(V) > 65535 else 5123, 34963); J['meshes'].append(dict(name=nm, primitives=[dict(attributes=at, indices=ix, material=mats[mat])])); o = dict(name=nm, mesh=len(J['meshes']) - 1)
        if props: o['extras'] = {a: json.dumps(b) if isinstance(b, (list, dict)) else b for a, b in props.items()}
        J['nodes'].append(o)
    if data: J['nodes'].append(dict(name='data', extras=data))
    for nm, p in extra: J['nodes'].append(dict(name=nm, extras={a: json.dumps(b) if isinstance(b, (list, dict)) else b for a, b in p.items()}))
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
    import blocks
    k = len(items); items, extra = blocks.join(name, items); n = glb(p, items, data, extra); X.import_settings(p, name != 'plants'); print(f'  {name}: {k} pieces joined to {len(items)}, {n} triangles, {os.path.getsize(p) / 1e6:.1f} MB', flush=True)
if __name__ == '__main__':
    import build as X
    X.save = save
    for k in argv[1:] or list(X.WHAT): t = time.time(); print('building', k, flush=True); X.WHAT[k](); print('  %.1f s' % (time.time() - t), flush=True)
