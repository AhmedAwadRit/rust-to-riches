"""Proves <engine>.json against the metal: each part is slid out along `slide`, past every part and bolt that could still be there.
What could still be there: everything the graph does not force off first. blender -b --python check.py -- [--fine] [part ...]      --fine: the parts as they were built, before the thinning
"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
import json
import fasteners as Fa
from datakit import from_game
from mathutils.bvhtree import BVHTree
from mathutils import Vector

LIMIT = .8          # mm: less is a fit, a thread or a facet of a round hole
SKIN = .30          # mm taken off the moving part, so surfaces that only touch do not count
# What is meant to touch: hoses on their nipples, teeth in their belt, shafts and bearings in their bores, plugs in their threads, and round things that both have flat facets.
FIT = L.FIT if hasattr(L, 'FIT') else {('crank_pulley', 'crankshaft'), ('synchro_set', 'gearbox'), ('camshaft', 'cylinder_head'), ('drain_plug', 'oil_pan'), ('air_box', 'carburetor'), ('fuel_pump', 'carburetor'), ('vacuum_hose', 'distributor'), ('vacuum_hose', 'intake_manifold'), ('oil_cap', 'valve_cover'), ('belt_tensioner', 'timing_belt'),
       ('timing_belt', 'cam_pulley'), ('timing_belt', 'crank_sprocket'), ('fan_belt', 'water_pump'), ('fan_belt', 'crank_pulley'), ('fan_belt', 'alternator'), ('dipstick', 'block'),
       ('crankshaft', 'block'), ('distributor', 'valve_cover_gasket'), ('distributor', 'cylinder_head')} | {('ignition_leads', f'spark_plug_{i}') for i in range(1, 5)} \
    | {(f'{a}_{i}', b) for i in range(1, 5) for a, b in (('spark_plug', 'cylinder_head'), ('piston', 'block'))} \
    | {(f'{a}_{i}', b) for i in range(1, 9) for a, b in (('tappet', 'cylinder_head'), ('valve', 'cylinder_head'), ('valve', 'valve_seals'))}
J = json.load(open(os.path.join(store.HERE, f'../../mech/data/engines/{store.ENGINE}.json'), encoding='utf8'))
PT = {p['id']: p for p in J['parts']}
RIDE = {i: p.get('rides_on') for i, p in PT.items()}


def before(i, seen=None):
    seen = set() if seen is None else seen
    for b in PT[i]['blocked_by']:
        if b not in seen:
            seen.add(b); before(b, seen)
    return seen


def host(i):
    out = []
    while RIDE.get(i):
        i = RIDE[i]; out.append(i)
    return out


def tree(p, off=0.0, skin=0.0):
    v = p.v
    if skin:
        n = np.zeros_like(v)
        fn = p.fn()
        for k in range(3):
            np.add.at(n, p.t[:, k], fn)
        v = v - n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9) * skin
    return v


store.clean_scene()
FINE = '--fine' in sys.argv
mesh = {i: piece(i, not FINE) for i in PT}
bolt = {}
cache = {}
for f in L.F:
    if f.own:
        continue
    if f.mesh not in cache:
        cache[f.mesh] = store.load('m_' + f.mesh)
    b = cache[f.mesh]; u, v, d = Fa.basis(f)
    bolt.setdefault(f.part, []).append(Piece(b.v @ np.array([u, v, d]) + f.seat, b.t, b.m))
obst = {}
for i, p in mesh.items():
    obst[i] = [(BVHTree.FromPolygons(p.v.tolist(), p.t.tolist()), p.lo, p.hi, i)]
for i, bs in bolt.items():
    for k, b in enumerate(bs):
        obst.setdefault('bolt ' + i, []).append((BVHTree.FromPolygons(b.v.tolist(), b.t.tolist()), b.lo, b.hi, f'bolts of {i}'))


def deep(o, x):
    """How far a point lies below the nearest surface."""
    loc, n, i, d = o.find_nearest(Vector(x), 12)
    if loc is None or d < 1e-6:
        return 0.0
    # at an edge or a corner every face that meets there has a say, or a sharp edge looks like the inside
    n = sum({tuple(round(c, 2) for c in m): m for _, m, _, e in o.find_nearest_range(Vector(x), d + 1e-3)}.values(), Vector())
    return d if n.length > 1e-6 and (Vector(x) - loc).dot(n.normalized()) < -.4 * d else 0.0


bad, fits = 0, {}
for i in [a for a in store.args() if a[0] != '-'] or list(PT):
    gone = before(i)
    gone |= {j for j in PT if any(h in gone for h in host(j))} - {i}
    hs = [h for h in host(i) if h in before(i)]
    if hs:      # done on the bench: only what rides on the same part is near
        near = {j for j in PT if j == hs[0] or (hs[0] in host(j) and j not in before(i))}
    else:
        near = set(PT) - gone
    group = {i} | {j for j in PT if i in host(j) and j not in gone}
    near -= group
    d = unit(from_game(PT[i]['slide'], L)); T = PT[i]['travel'] * 1000
    P = join(*[mesh[g] for g in sorted(group)] + [b for g in group - {i} for b in bolt.get(g, [])])
    v0 = tree(P, skin=SKIN)
    tl = P.t.tolist()
    steps = np.unique(np.r_[np.arange(0, min(T, 24), 2), np.arange(24, T, 6), T])
    hit = {}
    for st in steps:
        v = v0 + d * st
        lo, hi = v.min(0), v.max(0)
        tr = None
        for j in near:
            for key in (j, 'bolt ' + j):
                for (o, a, b, nm) in obst.get(key, []):
                    if np.any(a > hi) or np.any(b < lo):
                        continue
                    tr = tr or BVHTree.FromPolygons(v.tolist(), tl)
                    r = tr.overlap(o)
                    if r:
                        c = v[P.t[sorted({x[0] for x in r})]].reshape(-1, 3)
                        q = np.array([deep(o, x) for x in c])
                        k = q.argmax()
                        hit.setdefault(nm, []).append((st, q[k] + SKIN, c[k]))
    for k, h in hit.items():
        if (i, k) in FIT:
            fits[i, k] = max(x[1] for x in h)
    hit = {k: h for k, h in hit.items() if max(x[1] for x in h) > LIMIT and (i, k) not in FIT}
    if hit:
        bad += 1
        out = []
        for k, h in hit.items():
            w = max(h, key=lambda x: x[1])
            out.append('%s %.1f mm deep at %.0f of %.0f..%.0f near %s' % (k, w[1], w[0], h[0][0], h[-1][0], w[2].round(0)))
        print(f'{i}: ' + '; '.join(out), flush=True)
print(f'{len(PT)} parts, {bad} touch something')
print('fits, deepest first: ' + ', '.join(f'{a} in {b} {d:.1f}' for (a, b), d in sorted(fits.items(), key=lambda x: -x[1])))
