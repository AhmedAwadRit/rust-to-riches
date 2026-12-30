"""Fits pieces that were drawn on the Pico into a car of another size.

Shared files give places as they are in the Pico (REF). A fit moves them: between two lines places are interpolated, outside they shift with the last line.
Pairs of lines around an axle, a wall or a rail keep their distance, so what sits there keeps its shape. A car with the numbers of REF gets every piece untouched, bit for bit.

UN under the car and engine bay   RM floor and cabin   DR door   HD hood (chart p, q)   HT hatch (chart x, b)   RF roof lining   FR nose with slam panel and lamps
.v(x, y, z) one point   .p(points)   .x .y .z(values) one axis   .xy .yz .xz([(a, b, r), ...]) outlines, the radius stays   .warp(patches)   .back(points) from this car to the Pico
"""
import numpy as np, fnmatch
from which import own
A = np.asarray
REF = dict(nose=1.797, slam=1.612, axle_f=1.18, fire=.800, heel=-.600, back=-.975, axle_r=-1.18, tail=-1.700, rail=.400, wall=.497, track=.669, floor_x=.630, side=.772, hub=.2735, shelf=.735, floor=.197, waist=.905, roof=1.400, slam_z=.688,
           door_f=.655, door_r=-.530, sill=.262, cowl=.852, hood_x=.720, hatch_x=.585, hatch_lo=.537, hatch_hi=1.355, roof_f=.268, roof_r=-1.392, roof_x=.548)
FULL = (('tail', 0), ('axle_r', -.24), ('axle_r', .16), ('back', 0), ('heel', 0), ('fire', -.06), ('fire', .05), ('axle_f', -.26), ('axle_f', .26), ('slam', -.06), ('slam', .05), ('nose', 0)); MID = ((None, 0), (None, .14), ('rail', -.10), ('rail', .03), ('wall', 0)); GROUND = (None, 0)
class Fit:
    def __init__(s, num, x, y, z):
        s.ax = []
        for k, L in zip('xyz', (x, y, z)):
            a, b = (A([(0 if n is None else d[n]) + o for n, o in L], float) for d in (REF, num))
            if not ((np.diff(a) > 0).all() and (np.diff(b) > 0).all()): raise ValueError(f'FIT in the numbers file: lines cross on {k}: ' + ', '.join(f'{n or 0}{o:+.2f}={v:.3f}' for (n, o), v in zip(L, b)))
            s.ax.append((a, b))
        s.same = all((a == b).all() for a, b in s.ax)
    def one(s, i, v, back=False):
        if s.same: return v
        a, b = s.ax[i][::-1] if back else s.ax[i]; v = A(v, float); w = np.abs(v) if i == 0 else v; r = np.interp(w, a, b) + np.minimum(w - a[0], 0) + np.maximum(w - a[-1], 0); r = np.where(v < 0, -r, r) if i == 0 else r; return float(r) if r.ndim == 0 else r
    x = lambda s, v: s.one(0, v)
    y = lambda s, v: s.one(1, v)
    z = lambda s, v: s.one(2, v)
    def p(s, P, back=False):
        if s.same: return P
        P = A(P, float); return np.stack([s.one(i, P[..., i], back) for i in range(3)], -1)
    def v(s, *p): return s.p(A(p, float))
    def back(s, P): return s.p(P, True)
    def _two(s, i, j, L): return L if s.same else [(s.one(i, q[0]), s.one(j, q[1]), *q[2:]) for q in L]
    xy = lambda s, L: s._two(0, 1, L)
    yz = lambda s, L: s._two(1, 2, L)
    xz = lambda s, L: s._two(0, 2, L)
    def shift(s, at): return s.p(A(at, float)) - A(at, float)
    def warp(s, m):
        """Bends patches; their normals follow."""
        if s.same: return m
        from kit import MB, unit
        o = MB(); e = 1e-4
        for q in m.p:
            N = q['N']
            if N is not None: X = q['P'][q['F']]; N = unit(N / np.stack([(A(s.one(i, X[..., i] + e)) - A(s.one(i, X[..., i] - e))) / (2 * e) for i in range(3)], -1))
            o.p.append(dict(q, P=s.p(q['P']), N=N))
        return o
_n = own('numbers').FIT
UN = Fit(_n, MID + (('track', -.13), ('track', .10)), FULL, (GROUND, ('hub', -.12), ('hub', .09), ('shelf', -.02), ('shelf', .035), ('waist', 0)))
RM = Fit(_n, MID + (('floor_x', 0), ('side', 0)), FULL, (GROUND, ('floor', -.05), ('floor', .20), ('waist', 0), ('roof', -.08), ('roof', 0)))
DR = Fit(_n, (GROUND, ('side', 0)), (('door_r', 0), ('door_r', .10), ('door_f', -.10), ('door_f', 0)), (('sill', 0), ('sill', .10), ('waist', -.05), ('waist', 0), ('roof', -.08), ('roof', 0)))
DRR = Fit({**_n, 'door_f': own('numbers').YE, 'door_r': own('numbers').YR2}, (GROUND, ('side', 0)), (('door_r', 0), ('door_r', .10), ('door_f', -.10), ('door_f', 0)), (('sill', 0), ('sill', .10), ('waist', -.05), ('waist', 0), ('roof', -.08), ('roof', 0))) if getattr(own('numbers'), 'DOORS', 2) == 4 else None          # the front door's pieces, moved to the rear door
HD = Fit(_n, (GROUND, ('hood_x', 0)), (('cowl', 0), ('cowl', .06), ('slam', 0), ('nose', 0)), (GROUND,))
HT = Fit(_n, (GROUND, ('hatch_x', 0)), (GROUND,), (('hatch_lo', 0), ('hatch_lo', .10), ('waist', -.05), ('waist', 0), ('hatch_hi', 0)))
RF = Fit(_n, (GROUND, ('roof_x', 0)), (('roof_r', 0), ('roof_r', .10), ('roof_f', -.10), ('roof_f', 0)), (('waist', 0), ('roof', -.08), ('roof', 0)))
FR = Fit(_n, MID + (('track', -.13), ('track', .10)), FULL, (GROUND, ('hub', 0), ('slam_z', -.17), ('slam_z', 0)))

# Tunnel in the floor, as a height above it at (|x|, y) in the Pico. TUNNEL = dict(h=((y, height), ...), w=(half width at the top, at the bottom)) in the numbers file makes room for a gearbox and a propeller shaft
_t = getattr(own('numbers'), 'TUNNEL', None); TW = (.070, .130) if _t is None else _t['w']
def TUN(ax, y):
    from kit import sstep
    return (.118 if _t is None else np.interp(y, *zip(*_t['h']))) * (1 - sstep((ax - TW[0]) / (.060 if _t is None else TW[1] - TW[0])))
class Put:
    """Stands between a stage and the scene and fits what passes. Everything else goes straight through to the scene.
    add(..., way='move')  a stiff piece: goes where its anchor goes (`near`, or its origin), or to PLACE[name]; bolts named after it and what is `near` it follow
    add(..., way='warp')  bends with the car        add(...)  already drawn for this car"""
    def __init__(s, scene, f): s.__dict__.update(s=scene, f=f, by={}, at={})
    def __getattr__(s, k): return getattr(s.s, k)
    def __setattr__(s, k, v): setattr(s.s, k, v)
    def add(s, name, mb, at=(0, 0, 0), parent=None, M=None, way=None, near=None):
        if way is None or s.f.same and name not in own('numbers').PLACE: return s.s.add(name, mb, at, parent, M)
        o = A(near if near is not None else M[:3, 3] if M is not None else at, float); T = np.eye(4)
        if way == 'warp': mb = s.f.warp(mb); d = s.f.shift(at if M is None else M[:3, 3])
        else: g = own('numbers').PLACE.get(name); d = s.at.get(tuple(o), s.f.shift(o)) if g is None else A(g, float) - o; s.at.setdefault(tuple(o), d); T[:3, 3] = d; mb = mb.moved(T); s.by[name[5:] if name.startswith('part_') else name] = d
        if M is not None: M = A(M, float).copy(); M[:3, 3] += d
        return s.s.add(name, mb, A(at, float) + d, parent, M)
    def seat(s, name, p):
        """Where the bolt called `name` goes, when p is its place in the Pico."""
        if s.f.same and not s.by: return p
        d = s.by.get(max((k for k in s.by if name.startswith(k)), key=len, default=None)); return s.f.p(p) if d is None else A(p, float) + d
