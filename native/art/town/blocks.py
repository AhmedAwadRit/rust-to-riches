"""Few draws instead of many. Joins what one builder made: same material, same shadow and distance class, same block of 40 m (80 m for what is seen from everywhere).
Collision, occluders and lamps keep nodes of their own, so a block is only something to look at. Called by save() in build.py and direct.py."""
import math, numpy as np
CELL = 40.0; WIDE = 80.0  # pieces that vanish with distance and stand-ins for the shadow; everything that is always there
FAR = (75, 130, 260)  # draw distances that exist, few so that more can be joined; measured from the middle of a block
NEAR_ENOUGH = 95  # what asked for less than this gets the first one

class Done:
    """Finished arrays that look like a tk.Mesh to whoever writes them: position, normal, uv, data, color, triangles."""
    shade = None
    def __init__(s, q): s.q = tuple(q); s.n = len(q[0])
    def arrays(s): return s.q
    def tris(s): return len(s.q[5])

def cat(L):
    o = np.cumsum([0] + [len(q[0]) for q in L]); return tuple(np.concatenate([q[i] for q in L]) for i in range(5)) + (np.concatenate([q[5] + k for q, k in zip(L, o)]),)
def tidy(L):
    """Pieces to one mesh, normals made as long as they should be: tk.Mesh.arrays() does it for a whole mesh."""
    if not L: return None
    q = list(cat(L)); l = np.linalg.norm(q[1], axis=1); q[1] = np.where((l < .5)[:, None], [0, 1., 0], q[1] / np.maximum(l, .5)[:, None]); return tuple(q)
def pick(q, keep):
    """The triangles that are kept, with only the corners they use."""
    T = q[5][keep]; u, i = np.unique(T.ravel(), return_inverse=True); return tuple(a[u] for a in q[:5]) + (i.reshape(-1, 3),)
def mend(q):
    """Triangles whose texture coordinates have no area give no tangent, and a missing tangent is a black dot with a ball of glow around it. They get corners of their own with plain coordinates in meters."""
    V, N, U, D, C, T = q; e, f = V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]; c = np.cross(e, f); a = np.linalg.norm(c, axis=1); u, v = U[T[:, 1]] - U[T[:, 0]], U[T[:, 2]] - U[T[:, 0]]; bad = np.abs(u[:, 0] * v[:, 1] - u[:, 1] * v[:, 0]) < 1e-8
    T = T[a > 1e-10]; bad = bad[a > 1e-10]; c = c[a > 1e-10]; a = a[a > 1e-10]
    if not bad.any(): return V, N, U, D, C, T
    i = T[bad].ravel(); n = np.repeat(c[bad] / a[bad][:, None], 3, 0); up = np.where(np.abs(n[:, 1:2]) > .9, [[1., 0, 0]], [[0, 1., 0]]); s = np.cross(up, n); s /= np.linalg.norm(s, axis=1)[:, None]; T = T.copy(); T[bad] = len(V) + np.arange(len(i)).reshape(-1, 3)
    w = np.stack([(V[i] * s).sum(1), (V[i] * np.cross(n, s)).sum(1)], 1); return np.concatenate([V, V[i]]), np.concatenate([N, N[i]]), np.concatenate([U, w]), np.concatenate([D, D[i]]), np.concatenate([C, C[i]]), T
def place(q, I):
    """Copies of a mesh at x, y, z, turn, scale, tilt x, tilt z: what the importer does with them, but as real corners."""
    from tk import rot_x, rot_y, rot_z
    out = []
    for t in I:
        R = rot_y(t[3]); R = R @ rot_x(t[5]) @ rot_z(t[6]) if len(t) > 5 else R; R = np.asarray(R)[:3, :3]; k = t[4] if len(t) > 4 else 1.0; out.append((q[0] @ R.T * k + np.array(t[:3]), q[1] @ R.T, q[2], q[3], q[4], q[5]))
    return cat(out)
def big_only(m, size=.5):
    """The pieces of a mesh that are large enough to throw a shadow anybody would miss. A piece is what one call to add() made."""
    L = [(np.asarray(v), n, u, d, c, t) for v, n, u, d, c, t in zip(m.V, m.N, m.U, m.D, m.C, m.T)]; o = 0; keep = []
    for v, n, u, d, c, t in L:
        if len(v) and (v.max(0) - v.min(0)).max() >= size: keep.append((v, n, u, d, c, np.asarray(t) - o))
        o += len(v)
    return tidy(keep)
def thin_out(m, size=.07):
    """(thick, thin): rails, bars and pipes thinner than a pixel or two from 75 m away go to the pieces that vanish there."""
    a, b, o = [], [], 0
    for v, n, u, d, c, t in zip(m.V, m.N, m.U, m.D, m.C, m.T):
        v = np.asarray(v); (b if len(v) and np.sort(v.max(0) - v.min(0))[1] < size else a).append((v, n, u, d, c, np.asarray(t) - o)); o += len(v)
    return tidy(a), tidy(b)
def cells(q, cell):
    """Whole when it is not much larger than a block, cut triangle by triangle when it is longer."""
    V = q[0]; a, b = V.min(0), V.max(0); key = lambda p: (np.floor(p[..., 0] / cell + .5).astype(int), np.floor(p[..., 2] / cell + .5).astype(int))  # the garage at the origin lies in the middle of one block: fewer of them reach its lamps
    if max(b[0] - a[0], b[2] - a[2]) <= cell * 1.6: i, j = key((a + b) / 2); return {(int(i), int(j)): q}
    i, j = key(V[q[5]].mean(1)); c = (i + 5000) * 10000 + j + 5000; return {(int(k // 10000 - 5000), int(k % 10000 - 5000)): pick(q, c == k) for k in np.unique(c)}

CLEAR = ('town_glass', 'town_sign', 'town_decal', 'town_net', 'town_wire')
ROOM = (-8.4, 8.4, -10.75, 4.05)  # x and z of the baked light in the garage ("gi" in garage.tscn), a little larger
def around_garage(q, k, size):
    """See-through things get all their sky light from the garage's baked light as soon as their box touches it, and none at all outside of it: Rico's signs were black.
    So nothing see-through may reach across the garage: in the blocks around it, one mesh for each side."""
    if (k[0] - .8) * size > ROOM[1] or (k[0] + .8) * size < ROOM[0] or (k[1] - .8) * size > ROOM[3] or (k[1] + .8) * size < ROOM[2]: return {'': q}
    m = q[0][q[5]]; lo, hi = m.min(1), m.max(1); side = np.select([lo[:, 2] > ROOM[3], hi[:, 2] < ROOM[2], lo[:, 0] > ROOM[1], hi[:, 0] < ROOM[0]], [1, 2, 3, 4], 0); return {('', 's', 'n', 'e', 'w')[i]: pick(q, side == i) for i in np.unique(side)}

def join(part, items, cell=CELL):
    """items: (name, mesh, material, props) -> the same, joined."""
    out, B, extra = [], {}, []
    def put(q, mat, cl, size=cell):
        if mat == 'town_solid': q = mend(q)
        for k, p in cells(q, size).items():
            for e, p_ in (around_garage(p, k, size) if mat in CLEAR else {'': p}).items(): B.setdefault((mat, cl, k + (e,)), []).append(p_)
    for nm, m, mat, props in items:
        p = dict(props)
        if not m.n: continue
        if p.get('hidden') or p.get('alone') or 'vis_begin' in p or mat in ('town_sea', 'town_far', 'town_land', 'town_beacon'): p.pop('alone', 0); out.append((nm, m, mat, p)); continue
        if 'bake' in p: out.append((nm, Done(mend(m.arrays())) if mat == 'town_solid' else m, mat, p)); continue  # the importer joins these, the file stays small
        body = {k: p.pop(k) for k in ('boxes', 'occ', 'lamps') if k in p}
        if body: extra.append((nm + '_body', dict(body, **({'surface': p['surface']} if 'surface' in p else {}), **({'grip': p['grip']} if 'grip' in p else {}))))
        q = m.arrays(); I = p.pop('inst', None); p.pop('cell', 0); q = place(q, I) if I else q; far = float(p.get('vis_end', 0)); far = (FAR[0] if far <= NEAR_ENOUGH else next((f for f in FAR if f >= far), 0)) if far else 0; sh = p.get('shadow', 1); col = (p['col'], p.get('surface', 'concrete'), float(p.get('grip', 1.0)), p.get('road', '')) if p.get('col') else None
        if mat in ('town_glass', 'town_sign', 'town_decal', 'town_net'): sh = 0
        if sh == 1 and mat == 'town_solid':  # drawn once for the eye, once more, simpler, for the sun
            sh = 0; s_ = None if I and np.ptp(m.arrays()[0], axis=0).max() < .5 else (big_only(m) if hasattr(m, 'V') and not I else q)
            if s_ is not None and len(s_[5]): put(s_, mat, ('shade', 0, None, 0))
        if mat == 'town_solid' and not (sh or far or col or I) and hasattr(m, 'V'):
            q, t_ = thin_out(m)
            if t_ is not None: put(t_, mat, ('', FAR[0], None, p.get('lod_bias', 0)))
            if q is None: continue
        put(q, mat, ('shade' if sh == 2 else 'leaf_shadow' if sh else '', far, col, p.get('lod_bias', 0)), cell if far == FAR[0] or sh else WIDE)
    names = {}
    for (mat, (kind, far, col, bias), k), L in sorted(B.items(), key=lambda t: str(t[0])):
        n = '_'.join(str(x) for x in (part, mat[5:] if mat != 'town_solid' or not kind else kind, *((col[1], col[3]) if col else ()), *((f'{far}m',) if far else ()), *k) if x != '').replace('-', 'm'); names[n] = names.get(n, 0) + 1; n += f'_{names[n]}' if names[n] > 1 else ''
        p = dict(shadow=2 if kind == 'shade' else 1 if kind else 0); p.update(dict(vis_end=far) if far else {}); p.update(dict(col=col[0], surface=col[1], grip=col[2]) if col else {}); p.update(dict(road=col[3]) if col and col[3] else {}); p.update(dict(lod_bias=bias) if bias else {}); out.append((n, Done(cat(L)), mat, p))
    return out, extra
