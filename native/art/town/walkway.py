"""Is there room to walk? Goes along every sidewalk in steps of 25 cm, puts everything that has a body into the cross-section and measures the widest free gap.
   python native/art/town/walkway.py [least width, 0.9]"""
import glob, json, math, os, struct, sys
sys.dont_write_bytecode = True
from plan import *
def bodies():
    out = []
    for p in sorted(glob.glob(os.path.join(ROOT, 'assets', 'town', '*.glb'))):
        b = open(p, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]
        for o in json.loads(b[20:20 + n])['nodes']:
            x = o.get('extras', {}).get('boxes'); x = json.loads(x) if isinstance(x, str) else x
            out += [(os.path.basename(p)[:-4] + ':' + o.get('name', '?'), q) for q in x or []]
    return out
def check(least=.9, say=True):
    B = bodies(); bad = []; step = .05
    for rid, R in ROADS.items():
        w = next(r for r in P['roads'] if r['id'] == rid)['sidewalks']; L = float(R.length)
        for side, sg in (('left', -1), ('right', 1)):
            W = w.get(side, 0)
            if W < 1: continue
            S = np.arange(1, L - 1, .25); off = np.arange(.1, W - .02, step); hw = R.half(S); G = R.at(np.repeat(S, len(off)), (hw[:, None] * sg + sg * off[None]).ravel()).reshape(len(S), len(off), 2); y = road_height(G.reshape(-1, 2))[0].reshape(len(S), len(off)) + .15
            inside = np.array([road_height(G[:, -1])[1] > W - .35]).reshape(-1)  # not where another road crosses
            hit = np.zeros(y.shape, bool); who = [set() for _ in S]
            lo, hi = G.reshape(-1, 2).min(0) - 1, G.reshape(-1, 2).max(0) + 1
            for n, b in B:
                r = math.hypot(b[3], b[5]) / 2
                if b[0] + r < lo[0] or b[0] - r > hi[0] or b[2] + r < lo[1] or b[2] - r > hi[1]: continue
                a = math.radians(b[6] if len(b) > 6 else 0); dx, dz = G[..., 0] - b[0], G[..., 1] - b[2]
                k = (np.abs(dx * math.cos(a) - dz * math.sin(a)) < b[3] / 2) & (np.abs(dx * math.sin(a) + dz * math.cos(a)) < b[5] / 2) & (b[1] - b[4] / 2 < y + 1.9) & (b[1] + b[4] / 2 > y + .12)
                for i in np.flatnonzero(k.any(1)): who[i].add((n, round(b[0], 1), round(b[2], 1)))
                hit |= k
            for i in np.flatnonzero(inside & hit.any(1)):
                f = np.concatenate([[1], hit[i].astype(int), [1]]); e = np.flatnonzero(f); gap = (np.diff(e) - 1).max() * step
                if gap < least: bad.append((rid, side, round(float(S[i]), 2), round(float(gap), 2), tuple(sorted(who[i]))))
    seen = {}
    for b in bad: seen.setdefault((b[0], b[1], b[4]), []).append(b)
    if say:
        for k, v in seen.items(): print(f'  {k[0]} {k[1]}: {min(q[3] for q in v):.2f} m left at {v[0][2]:.0f} to {v[-1][2]:.0f} m,', '; '.join(f'{n} ({x}, {z})' for n, x, z in k[2]))
        print(len(seen), 'narrow places')
    return seen
if __name__ == '__main__': check(float(sys.argv[1]) if len(sys.argv) > 1 else .9)
