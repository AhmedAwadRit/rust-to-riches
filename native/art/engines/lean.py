"""Last step of every part: thin it out to its share of the triangle budget.

The cached parts are as fine as they were built. Here each one loses the triangles that change its shape least, and the corners of what is left
take their normals from the fine part, so a coarse casting still shades like the fine one.
blender -b --python lean.py -- [part ...]
"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
import bpy, bmesh
from mathutils.bvhtree import BVHTree
from mathutils import Vector

TOTAL = getattr(L, 'TOTAL', 159800)          # everything, bolts included; tools/gltf/check.mjs stops at 160000
WANT = L.WANT if hasattr(L, 'WANT') else dict(gearbox=11200, synchro_set=6000, block=9400, cylinder_head=11600, carburetor=5000, alternator=3700, clutch=3700, oil_pan=3900, crankshaft=4000,
            ignition_leads=2700, oil_pump=2700, exhaust_manifold=3700, water_pump=2100, intake_manifold=3500, flywheel=3000, fuel_pump=1900, distributor=1600,
            starter=2700, valve_cover=3200, air_box=2900, timing_cover=2500, camshaft=2300, heat_shield=1700, gearbox_cover=2000, cam_pulley=1700, crank_pulley=1600,
            head_gasket=1300, engine_mount_3=1300, air_box_lid=1400, timing_belt=1700, air_filter=1300, rear_main_seal=1100, thermostat_housing=1350, vacuum_hose=800,
            engine_mount_1=1150, valve_seals=900, thermostat=1000, belt_tensioner=950, oil_filter=4000, valve_cover_gasket=750, oil_cap=650, engine_mount_2=700,
            clutch_cable=620, crank_sprocket=650, alternator_strap=420, dipstick=360, fan_belt=360, drain_plug=240)
GROUP = L.GROUP if hasattr(L, 'GROUP') else dict(piston_=1650, main_cap_=480, cam_cap_=330, rod_cap_=300, valve_spring_=400, valve_=300, tappet_=190, spark_plug_=680)


def kept(n):
    """The rule for what stays, by the part's name or by its name without the number."""
    return KEEP.get(n) or KEEP.get(n.rstrip('0123456789'))


def want(n):
    if n in WANT:
        return WANT[n]
    for k, w in sorted(GROUP.items(), key=lambda x: -len(x[0])):
        if n.startswith(k) and n[len(k):].isdigit():
            return w
    return None


# Collapsing suits castings. Turned and bent parts get uneven corners from it, so these go through as they are; lib/geo.STEPS sets how fine they are made.
EVEN = L.EVEN if hasattr(L, 'EVEN') else ('clutch', 'ignition_leads', 'air_box', 'air_box_lid', 'oil_filter', 'crank_pulley', 'vacuum_hose', 'thermostat', 'belt_tensioner', 'fan_belt', 'dipstick')
# Parts that are a casting with turned pieces on it: only the casting is thinned, and WANT is for the casting alone
CAST = ('alloy_cast', 'alloy_machined')
ROUND = lambda m: m == 'steel_zinc'
KEEP = dict(gearbox=lambda m: m in ('steel_bare', 'steel_zinc'), synchro_set=lambda m: m in ('steel_chrome', 'iron_machined'), block=ROUND, cylinder_head=ROUND, fuel_pump=ROUND, alternator=lambda m: m not in CAST, water_pump=lambda m: m not in CAST, distributor=lambda m: m not in CAST)


if hasattr(L, 'KEEP'):
    KEEP = L.KEEP
RIMS = getattr(L, 'RIMS', ())             # castings whose machined holes keep their edges


def fixed(p, name):
    """Triangles that stay as they are: threads, whatever has a UV layout of its own, and the turned pieces of KEEP."""
    fix = p.m == G.MI['steel_thread']
    fix |= np.abs(p.uv - G.box_uv(p)).max((1, 2)) > 1e-3
    if kept(name):
        fix |= np.array([kept(name)(m) for m in G.MATS])[p.m]
    if name in getattr(L, 'FIXED', {}):
        fix |= L.FIXED[name](p.v[p.t])
    return fix


def held(p, name):
    """Points that stay so that an outline keeps its shape: HOLD in the layout gives for a part (which points, mm between two of them)."""
    out = []
    for test, step in getattr(L, 'HOLD', {}).get(name, ()):
        i = np.flatnonzero(test(p.v))
        near = np.full(len(i), np.inf)
        k = 0
        while len(i) and near.max() > step:                 # always the one farthest from those already picked
            k = int(near.argmax()) if np.isfinite(near).all() else 0
            out.append(int(i[k])); near = np.minimum(near, np.linalg.norm(p.v[i] - p.v[i[k]], axis=1))
    return sorted(set(out))


def thin(p, goal, fix, rimmed=False, name=''):
    """Collapse what is not fixed to `goal` triangles, normals and UVs taken over or made new."""
    keep, rest = part(p, fix), part(p, ~fix)
    if len(rest) <= goal:
        return p
    ob = G.to_obj(rest)
    bm = bmesh.new(); bm.from_mesh(ob.data)
    border = [v.index for v in bm.verts if len({f.material_index for f in v.link_faces}) > 1 or v.is_boundary]
    hold = sorted(set(rims(bm, rest, keep) if rimmed else []) | set(held(rest, name)))
    bm.free()
    if len(hold) * 2 > goal:
        print(f'   {len(hold)} rim points want {len(hold) * 2} triangles, there are {goal}')
    d = ob.modifiers.new('d', 'DECIMATE'); d.ratio = goal / len(rest); d.use_collapse_triangulate = True
    if border:
        g = ob.vertex_groups.new(name='free'); g.add(range(len(rest.v)), 1.0, 'REPLACE'); g.add(border, .25, 'REPLACE')
        d.vertex_group = 'free'; d.vertex_group_factor = .06
        if hold:                                            # the same pull on borders, and one nothing overcomes on the rims
            g.add(border, 1 - .75 * .06 / 50, 'REPLACE'); g.add(hold, 0.0, 'REPLACE'); d.vertex_group_factor = 50
    me = G.evaluated(ob)
    q = G.from_mesh(me)
    bpy.data.meshes.remove(me); G.drop(ob)
    old = BVHTree.FromPolygons(rest.v.tolist(), rest.t.tolist())      # collapsing throws a point off the surface now and then: back with it
    for i, x in enumerate(q.v):
        at, _, _, far = old.find_nearest(Vector(x))
        if far > .4:
            q.v[i] = at
    c = q.v[q.t]
    ok = np.linalg.norm(np.cross(c[:, 1] - c[:, 0], c[:, 2] - c[:, 0]), axis=1) > 1e-5
    q = Piece(q.v, q.t[ok], q.m[ok])
    q.n = normals_from(rest, q)
    q.uv = G.box_uv(q)
    return join(keep, q) if len(keep) else q


SKIN = {G.MI[m] for m in ('alloy_cast', 'cast_iron_painted', 'cast_iron', 'iron_raw', 'steel_painted', 'gasket_paper', 'gasket_metal', 'rubber')}


def rims(bm, p, keep):
    """Points on the edges of machined holes and where the piece was split: collapsing turns a bolt hole into a triangle, so they stay."""
    used = sorted(set(p.m.tolist()))                         # to_obj numbers the materials anew
    skin = {i for i, m in enumerate(used) if m in SKIN}
    at = {tuple(x) for x in np.round(keep.v[np.unique(keep.t)], 2).tolist()} if len(keep) else set()
    out = {v.index for v in bm.verts if v.is_boundary and tuple(round(c, 2) for c in p.v[v.index].tolist()) in at}
    for e in bm.edges:
        f = e.link_faces
        if len(f) == 2 and f[0].material_index not in skin and f[1].material_index not in skin and e.calc_face_angle(0) > .5:
            out |= {v.index for v in e.verts}
    return sorted(out)


def count_rims(p, keep):
    ob = G.to_obj(p); bm = bmesh.new(); bm.from_mesh(ob.data)
    n = len(rims(bm, p, keep)); bm.free(); G.drop(ob)
    return n


def part(p, sel):
    t = p.t[sel]
    u, i = np.unique(t, return_inverse=True)
    return Piece(p.v[u], i.reshape(-1, 3), p.m[sel], p.n[sel], p.uv[sel])


def normals_from(a, q):
    """For each corner of q: the shading normal of a at that place, on the face that looks the same way."""
    fa, fq = a.fn(), q.fn()
    trees = {}
    for m in set(q.m.tolist()):
        i = np.flatnonzero(a.m == m)
        trees[m] = (BVHTree.FromPolygons(a.v.tolist(), a.t[i].tolist()) if len(i) else None, i)
    C = q.v[q.t]; mid = C.mean(1, keepdims=True)
    S_ = C + (mid - C) * .08
    out = np.repeat(fq[:, None], 3, 1)
    for k in range(len(q.t)):
        tree, idx = trees[q.m[k]]
        if tree is None:
            continue
        for j in range(3):
            s = Vector(S_[k, j])
            loc, _, i, dist = tree.find_nearest(s)
            best = None
            if i is not None and fa[idx[i]] @ fq[k] > .7:
                best = (loc, idx[i])
            else:
                top = .35
                for lo, _, i2, di in tree.find_nearest_range(s, (dist or 0) + 1.2):
                    w = fa[idx[i2]] @ fq[k] - .25 * di
                    if w > top:
                        top, best = w, (lo, idx[i2])
            if best is None:
                continue
            x, f = np.array(best[0]), best[1]
            A, B, D = a.v[a.t[f]]
            u, v, w = B - A, D - A, x - A
            uu, uv, vv, wu, wv = u @ u, u @ v, v @ v, w @ u, w @ v
            den = uu * vv - uv * uv
            if den < 1e-14:
                continue
            b, c = (vv * wu - uv * wv) / den, (uu * wv - uv * wu) / den
            b, c = np.clip(b, 0, 1), np.clip(c, 0, 1)
            n = a.n[f, 0] * max(0, 1 - b - c) + a.n[f, 1] * b + a.n[f, 2] * c
            l = np.linalg.norm(n)
            if l > 1e-6 and n @ fq[k] / l > .2:
                out[k, j] = n / l
    return out


if __name__ == '__main__':
    store.clean_scene()
    al = [n for n in store.names() if not n.startswith(('m_', 'tool_', 'socket_', 'fault_', 'dress_'))]
    times = {n: 1 + sum(t[0] == n for t in TWIN.values()) for n in al}      # drawn that often
    pick = store.args() or al
    nb = sum(len(store.load('m_' + f.mesh)) for f in L.F if not f.own)
    P = {n: store.load(n) for n in al}
    F = {n: np.ones(len(p), bool) if n in EVEN else fixed(p, n) for n, p in P.items()}
    nf = {n: int(f.sum()) for n, f in F.items()}
    low = {n: (2 * count_rims(part(P[n], ~F[n]), part(P[n], F[n])) if n in RIMS else 0) + 2 * len(held(part(P[n], ~F[n]), n)) for n in al}

    def goal(n, k):
        free = len(P[n]) - nf[n]
        if n in RIMS:                                       # the rims come first, WANT is what the rest of the surface gets
            return int(min(free, low[n] + max(60, want(n) or free) * k))
        if RIMS:
            return int(min(free, low[n] + max(60, (want(n) or len(P[n])) - (0 if kept(n) else nf[n]))))
        return int(min(free, low[n] + max(60, (want(n) or len(P[n])) * k - (0 if kept(n) else nf[n]))))
    a, b = .3, 1.3                                      # one share for all, so that the sum comes out right
    for _ in range(30):
        k = (a + b) / 2
        a, b = (k, b) if nb + sum((nf[n] + goal(n, k)) * times[n] for n in al) < TOTAL else (a, k)
    print(f'bolts {nb}, left alone {sum(nf.values())}, the rest scaled by {a:.3f}')
    tot = 0
    for n in pick:
        q = P[n] if n in EVEN else thin(P[n], goal(n, a), F[n], n in RIMS, n)
        store.save_lean(n, q, P[n].o)
        tot += len(q) * times[n]
    print('LEAN', tot, '+', nb, '=', tot + nb)
