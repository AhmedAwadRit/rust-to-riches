"""Bolts, nuts, clamps and clips. One mesh per size, shared by every fastener of that size. Local origin is the seat, +Z points out of the hole."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
import bpy

HEAD_H = {8: 5, 10: 6, 12: 7.5, 13: 8, 14: 8.5, 17: 10, 19: 11, 21: 12, 22: 13}


def hexhead(af, h, flange=0, mat='steel_zinc', hole=0, th=1.8, z0=0.0, washer_seg=12):
    """Hex with chamfered corners on a washer flange. af: across flats. hole > 0 makes it a nut."""
    a = np.arange(12) * np.pi / 6
    R = np.where(np.arange(12) % 2 == 0, af / 2 / np.cos(np.pi / 6), af / 2)
    d = np.stack([np.cos(a), np.sin(a)], 1)
    c = h * .16
    low = np.where(np.arange(12) % 2 == 0, h - c, h - c * .35)
    zb = z0 + (th if flange else 0)
    rows = [np.c_[d * R[:, None], np.full(12, zb)], np.c_[d * R[:, None], z0 + low], np.c_[d * af / 2 * .93, np.full(12, z0 + h)]]
    if hole:
        rows += [np.c_[d * (hole + .8), np.full(12, z0 + h)], np.c_[d * hole, np.full(12, z0 + h - .9)], np.c_[d * hole, np.full(12, z0 + .0)]]
    v = np.concatenate(rows)
    fs = []
    for i in range(len(rows) - 1):
        for j in range(12):
            k = (j + 1) % 12
            f = [i * 12 + j, i * 12 + k, i * 12 + 12 + k, i * 12 + 12 + j]
            fs.append((f, 'steel_thread') if hole and i == 4 else f)
    if not hole:
        fs.append(list(range(24, 36)))
    if not flange and not hole:
        fs.append(list(range(12))[::-1])
    p = [polys(v, fs, mat)]
    if flange:
        ri = hole if hole else 0
        prof = ([(ri, z0)] if ri else [(0, z0)]) + [(flange, z0), (flange, z0 + th * .55), (af / 2 * .92, z0 + th + .5)]
        p.append(lathe(prof, segs=washer_seg, mat=mat))
    elif hole:
        p.append(lathe([(hole, z0), (af / 2 * 1.0, z0)], segs=12, mat=mat))
    return join(*p)


def lighthead(af, h, flange, mat, hole=0, th=1.6):
    """The same head with flat chamfers: for engines with so many bolts that every triangle counts two hundred times."""
    k = lambda r, z, n=6: [(r * np.cos(t), r * np.sin(t), z) for t in np.arange(n) * 2 * np.pi / n]
    R, c = af / 2 / np.cos(np.pi / 6), h * .17
    v = k(R, th * .8) + k(R, h - c) + k(R * .87, h)
    fs = [[i * 6 + j, i * 6 + (j + 1) % 6, i * 6 + 6 + (j + 1) % 6, i * 6 + 6 + j] for i in range(2) for j in range(6)]
    if hole:
        v += k(hole, h, 12) + k(hole, 0, 12)
        fs += [[12 + j, 12 + (j + 1) % 6, 18 + (2 * j + 2) % 12, 18 + 2 * j + 1, 18 + 2 * j] for j in range(6)]
        fs += [([18 + j, 18 + (j + 1) % 12, 30 + (j + 1) % 12, 30 + j], 'steel_thread') for j in range(12)]
    else:
        fs.append(list(range(12, 18)))
    return join(shade(polys(np.array(v), fs, mat), 20), lathe([(hole or af * .22, 0), (flange, .1), (af / 2 * .94, th + .7)], segs=8, mat=mat))


def shank(M, Lt, plain=0.0, mat='steel_thread', pitch=1.25, segs=8, end='steel_zinc'):
    """Threaded rod below the head: the thread texture runs along it at the true pitch."""
    r = M / 2
    segs = min(segs, 6) if segs == 8 and getattr(L, 'LIGHT', False) else segs
    c = min(1.0, r * .3)
    pr = [(0, -Lt), (r, -Lt)] if segs == 6 else [(0, -Lt), (r - c, -Lt), (r, -Lt + c)] + ([(r, -plain), (r * .97, -plain + .3)] if plain else []) + [(r, .5)]
    p = lathe(pr, segs=segs, mat=mat, mats=[end] + [mat] * (len(pr) - 3 if plain else len(pr) - 2) + ([end] if plain else []))
    p = shade(p)
    v = p.v[p.t]
    a = np.arctan2(v[..., 1], v[..., 0]) / (2 * np.pi)
    a = np.where(a - a[:, :1] > .5, a - 1, np.where(a - a[:, :1] < -.5, a + 1, a))
    p.uv = np.stack([a, v[..., 2] / (16 * pitch)], -1)      # 16 threads per texture tile
    return p


def bolt(M, hx, Lt, pitch, mat='steel_zinc'):
    fl = {8: 5.6, 10: 7.1, 12: 8.3, 13: 9.1, 14: 9.4, 17: 11.2, 19: 12.6, 21: 13.6, 22: 15.0}[hx]
    th = 1.6 if hx < 13 else 2.2
    return join(lighthead(hx, HEAD_H[hx] + 1.5, fl, mat, th=th) if getattr(L, 'LIGHT', False) else hexhead(hx, HEAD_H[hx] + 1.5, fl, mat, th=th), shank(M, Lt, Lt * .4 if Lt > 55 else 0, pitch=pitch, end=mat))


def nut(M, hx, h, pitch, mat='steel_zinc'):
    fl = {10: 7.1, 13: 9.1, 14: 9.4, 17: 11.2, 19: 12.6}[hx]
    return lighthead(hx, h, fl, mat, M / 2 + .05) if getattr(L, 'LIGHT', False) else hexhead(hx, h, fl, mat, hole=M / 2 + .05, th=1.6)


def wingnut():
    w = []
    for s in (1, -1):
        o = round_poly([(4 * s, 1), (9 * s, 3), (17 * s, 11), (16 * s, 17), (11.5 * s, 17), (5 * s, 9)], 2.2, 3)
        w.append(extrude(o, 'y', -1.5, 1.5, .6, mat='steel_zinc'))
    return join(lathe([(3.05, 0), (8, 0), (8, 1.4), (6, 3), (5, 10), (3.05, 10)], segs=14, mat='steel_zinc', closed=True), *w)


def clamp(r=6.6):
    """Hose clamp: band, folded ears, slotted screw. +Z is the way the screw backs out; the hose runs along local Y."""
    a = np.radians(np.linspace(-70, 250, 21))
    c = np.array([0, 0, -r - 4])
    band = sweep([c + (r * np.cos(t), 0, r * np.sin(t)) for t in a], 1, section=np.array([(-.5, -4), (.5, -4), (.5, 4), (-.5, 4)]) , mat='steel_zinc', up=(1, 0, 0))
    scr = join(lathe([(0, -4), (3.9, -4), (3.9, -.6), (3.3, 0), (0, 0)], segs=14, mat='steel_zinc'))
    scr = boolean(scr, slab((-5, -.5, -1.6), (5, .5, 2), 'steel_black'))
    hous = extrude(rect(-4, -4.6, 4, 4.6, 1), 'z', -9, -3.5, .5, mat='steel_zinc')
    return join(band, shade(scr), hous)


def clip():
    """Spring clip on the air cleaner lid. +Z points away from the housing."""
    pts = spline([(0, -16, 1), (0, -8, 2.5), (0, 0, 1.4), (0, 9, 3), (0, 14, 1), (0, 15, -4)], 3)
    s = sweep([(x, 0, z) for _, z, x in [(0, p[1], p[2]) for p in pts]], 1, section=np.array([(-.45, -6), (.45, -6), (.45, 6), (-.45, 6)]), mat='spring_steel', up=(1, 0, 0))
    return s


def meshes():
    """Every distinct fastener mesh, by its name in layout.py."""
    out = {}
    for f in L.F:
        if f.own or f.mesh in out:
            continue
        if f.kind == 'bolt':
            m = 'steel_black' if f.part.startswith(('cylinder_head', 'main_cap', 'flywheel', 'clutch', 'crank_pulley')) else 'steel_zinc'
            out[f.mesh] = bolt(f.M, f.hex, f.L, f.pitch, m)
        elif f.kind == 'nut':
            out[f.mesh] = nut(f.M, f.hex, max(f.L, 6.5) if f.part[:3] != 'rod' else 9.5, f.pitch, 'steel_black' if f.part[:3] == 'rod' else 'steel_zinc')
        elif f.kind == 'wingnut':
            out[f.mesh] = wingnut()
        elif f.kind == 'clamp':
            out[f.mesh] = clamp(f.M / 2 + .1)
        elif f.kind == 'clip':
            out[f.mesh] = clip()
    return out


def basis(f):
    """Local axes of a placed fastener."""
    if f.kind == 'clip':
        return Z, np.cross(f.d, Z), f.d
    if f.kind == 'clamp':
        a = getattr(L, 'AXIS', {}).get(f.part, Y)
        return np.cross(a, f.d), a, f.d
    u, v, d = S.frame(f.d)
    return u, v, d


def build():
    for n, p in meshes().items():
        store.save('m_' + n, p, (0, 0, 0))


def place(M, parts=None, turn=None):
    from mathutils import Matrix
    cache, out = {}, []
    for f in L.F:
        if f.own or (parts is not None and f.part not in parts):
            continue
        if f.mesh not in cache:
            p = store.load('m_' + f.mesh)
            o = store.obj('bolt_' + f.id, p, M)
            cache[f.mesh] = o.data; o.data.name = f.mesh
        else:
            o = bpy.data.objects.new('bolt_' + f.id, cache[f.mesh]); bpy.context.scene.collection.objects.link(o)
        w, o_ = np.array(basis(f)), f.seat
        if turn is not None:
            w, o_ = w @ turn, o_ @ turn
        m = Matrix(w.T.tolist()).to_4x4(); m.translation = o_ * .001
        o.matrix_world = m
        out.append(o)
    return out


if __name__ == '__main__':
    store.run({'fasteners': build})
