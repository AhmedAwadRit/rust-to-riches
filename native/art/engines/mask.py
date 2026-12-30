"""Vertex color: where twenty years of dust, oil and shade sit on the assembled engine. White is a clean part.

Two packings, chosen by material, because the game treats the materials in two ways (native/shaders/car_materials.gd):
  cast iron, alloy, rubber, chrome: read by our shaders. red 1 clean .. 0 dust and crust, green 1 dry .. 0 oil, blue 1 open .. 0 shaded.
  all others (zinc, plastic, paper, brass): the stock glTF material multiplies the color, so it is the tint itself.
Alpha is the oil share in both, for whoever wants to clean the second group with a shader of their own.
blender -b --python mask.py -- [part ...]      (after lean.py)
"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
import importlib
from mathutils.bvhtree import BVHTree
from mathutils import Vector

OURS = {'cast_iron_painted', 'cast_iron', 'alloy_cast', 'alloy_machined', 'iron_raw', 'iron_machined', 'rubber', 'steel_chrome'}
BATH = ('camshaft', 'cam_cap', 'tappet', 'valve_', 'crankshaft', 'main_cap', 'rod_cap', 'piston', 'oil_pump', 'synchro_set')      # live in oil: no dust
DUST, OIL = np.array([.60, .53, .43]), np.array([.20, .155, .115])
RAYS, FAR = 28, 55.0
try:                                                # another engine leaks in other places
    OWN = importlib.import_module('mask_' + getattr(L, 'DATA', store.ENGINE))
    BATH = OWN.BATH
except ModuleNotFoundError:
    OWN = None


def wave(p, f, seed):
    """Cheap smooth noise in space, 0..1."""
    r = np.random.default_rng(seed)
    s = np.zeros(len(p))
    for i in range(7):
        k = r.normal(size=3) * f * (1 + i * .45)
        s += np.sin(p @ k + r.uniform(0, 6.28)) / (1 + i * .35)
    return np.clip(s / 5 + .5, 0, 1)


def hemi(n):
    g = np.pi * (3 - 5 ** .5)
    i = np.arange(n) + .5
    z = np.sqrt(1 - i / n * .97); r = np.sqrt(1 - z * z)
    return np.stack([r * np.cos(g * i), r * np.sin(g * i), z], 1)


H = hemi(RAYS)


def shade_at(v, n, tree):
    out = np.zeros(len(v))
    for k in range(len(v)):
        a, b, c = S.frame(n[k])
        o = Vector(v[k] + n[k] * .4)
        s = 0.0
        for d in H @ np.array([a, b, c]):
            h = tree.ray_cast(o, Vector(d), FAR)[3]
            if h is not None:
                s += 1 - (h / FAR) ** .7 * .8
        out[k] = s / RAYS
    return out


def oil_at(p):
    if OWN:
        return OWN.oil_at(p, wave)
    x, y, z = p.T
    streak = np.clip(wave(np.stack([x, y * .5, z * .06], 1), .10, 3) * 2.2 - .75, 0, 1)
    blot = wave(p, .03, 5)
    o = np.zeros(len(p))
    outside = np.clip((np.abs(y) - 46) / 14, 0, 1) * (np.abs(x) < 182)
    o = np.maximum(o, outside * (z < 306) * np.exp(-np.maximum(303 - z, 0) / np.where(y < 0, 95, 60)) * (.25 + .8 * streak))       # below the valve cover
    r = np.hypot(y, z)
    o = np.maximum(o, (x > 172) * np.exp(-np.maximum(r - 26, 0) / 42) * (.35 + .5 * blot) * np.where(z < 10, 1, .6))                     # front crank seal
    o = np.maximum(o, (x < -172) * (x > -300) * np.exp(-np.maximum(np.abs(y) - 60, 0) / 50) * np.clip((40 - z) / 90, 0, 1) * (.4 + .5 * blot))   # rear seal, bell housing
    d = np.linalg.norm(p - V(-180, 0, 285), axis=1)
    o = np.maximum(o, (x < -172) * (z < 312) * np.exp(-d / 55) * (.3 + .6 * streak))                                                     # distributor
    d = np.linalg.norm((p - V(-80, -74, 270)) * V(1, 1, .5), axis=1)
    o = np.maximum(o, (y < -60) * (z < 292) * np.exp(-d / 45) * (.35 + .6 * streak))                                                     # fuel pump
    o = np.maximum(o, np.clip((-38 - z) / 14, 0, 1) * (.25 + .6 * blot) * (x > -190))                                                    # pan rail and pan
    d = np.linalg.norm((p - V(-115, 92, 0)) * V(1, .6, .6), axis=1)
    o = np.maximum(o, (y > 60) * (z < 30) * np.exp(-d / 40) * (.3 + .5 * streak))                                                        # oil filter
    o = np.maximum(o, (x < -300) * np.clip((-55 - z) / 60, 0, 1) * (.3 + .6 * blot))                                                     # belly of the gearbox
    o = np.maximum(o, np.exp(-np.abs(x + 456) / 9) * (x < -300) * (.2 + .6 * blot))                                                      # its cover joint
    return np.clip(o, 0, 1)


def soot(n, p):
    """Combustion surfaces."""
    if OWN:
        return OWN.soot(n, p, wave)
    x, y, z = p.T
    if n.startswith('piston'):
        top = p[:, 2].max()
        return np.clip((z - (top - 4.5)) / 3, 0, 1) * (.75 + .2 * wave(p, .09, 8))
    if n == 'cylinder_head':
        r = np.min([np.hypot(x - c, y) for c in L.CYL], axis=0)
        ch = (z > L.HB + .3) * (z < L.HB + 26) * np.clip((37.5 - r) / 1.5, 0, 1)
        ex = (y > 20) * (y < 66.5) * np.min([np.hypot(x - v, z - L.PORTZ) for v, e in zip(L.VX, L.EXH) if e], axis=0) 
        port = (y > 20) * (y < 66.5) * (np.min([np.hypot(x - v, z - L.PORTZ) for v, e in zip(L.VX, L.EXH) if e], axis=0) < 16.5)
        return np.maximum(ch * .8, port * .9)
    if n.startswith('valve_') and n[6:].isdigit():
        top = p[:, 2].min()
        e = L.EXH[int(n[6:]) - 1]
        return np.clip((top + (16 if e else 7) - z) / 6, 0, 1) * (.55 if e else .85)
    if n.startswith('spark_plug'):
        t = p @ L.PLUG_D - (L.PLUG_TIP + 0) @ L.PLUG_D
        return np.clip((3 - t) / 4, 0, 1) * .7
    if n == 'exhaust_manifold':
        return (np.min([np.hypot(x - v, z - L.PORTZ) for v, e in zip(L.VX, L.EXH) if e], axis=0) < 15) * (y < 80) * .9
    return np.zeros(len(p))


def paint(n, p, tree):
    vn = np.zeros_like(p.v)
    for k in range(3):
        np.add.at(vn, p.t[:, k], p.fn())
    ln = np.linalg.norm(vn, axis=1, keepdims=True)
    vn = np.where(ln > 1e-6, vn / np.maximum(ln, 1e-9), [0, 0, 1])
    occ = shade_at(p.v, vn, tree)[p.t]
    c = p.v[p.t].reshape(-1, 3); m = p.n.reshape(-1, 3)
    occ = occ.reshape(-1)
    up = np.clip(m[:, 2], 0, 1) ** 2
    bath = n.startswith(BATH) or n == 'valve_seals'
    w = wave(c, .035, 11) * .6 + wave(c, .12, 12) * .4
    if bath:
        dust = np.zeros(len(c)); oil = .18 + .45 * np.clip(occ - .25, 0, 1) + .15 * (w - .5)
    else:
        dust = np.clip(1.15 * np.clip(occ - .22, 0, 1) + .34 * up * np.clip(1.15 - occ, 0, 1) + (w - .5) * .55, 0, 1)
        oil = oil_at(c) * (.75 + .5 * np.clip(occ, 0, .5))
        if n in ('air_filter', 'timing_belt', 'cam_pulley', 'crank_sprocket', 'belt_tensioner', 'fan_belt', 'clutch', 'thermostat', 'head_gasket') or OWN and n in OWN.LITTLE:
            oil *= .25
        if n in ('fan_belt', 'timing_belt'):
            dust *= .25                     # it runs, so nothing settles on it
        elif n in ('vacuum_hose', 'fuel_line', 'ignition_leads', 'ignition_leads_l', 'clutch_cable', 'oil_filter'):
            dust *= .55
        if n in ('exhaust_manifold', 'exhaust_manifold_l', 'heat_shield'):
            oil *= .2; dust *= .7
    k = soot(n, c)
    dust, oil = np.clip(np.maximum(dust, k * .95), 0, 1), np.clip(np.maximum(oil, k * .30), 0, 1)
    sh = 1 - np.clip(occ, 0, 1) * .85
    ours = np.isin(np.repeat(p.m, 3), [G.MI[x] for x in OURS])
    A = np.stack([1 - dust, 1 - oil, sh], 1)
    t = 1 - (1 - DUST) * (dust * .75)[:, None]
    t = t * (1 - (1 - OIL) * (oil * .8)[:, None]) * (.55 + .45 * sh)[:, None]
    t = t * (1 - (1 - np.array([.36, .31, .27])) * k[:, None])
    col = np.where(ours[:, None], A, t)
    return np.concatenate([col, 1 - oil[:, None]], 1).reshape(-1, 3, 4)


if __name__ == '__main__':
    al = [f[:-4] for f in sorted(os.listdir(store.LEAN)) if f.endswith('.npz')]
    ps = {n: store.load(n, True) for n in al}
    whole = join(*[Piece(p.v, p.t, p.m, p.n, p.uv) for p in list(ps.values()) + [piece(n, True) for n in TWIN]])      # shade falls on it from its twins too
    tree = BVHTree.FromPolygons(whole.v.tolist(), whole.t.tolist())
    for n in store.args() or al:
        p = ps[n]
        c = paint(n, p, tree)
        store.save_lean(n, p, p.o, c)
    print('MASK done', len(al), flush=True)
