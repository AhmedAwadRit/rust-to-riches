"""Paints <car>_masks.png (R where rust starts, G where dirt gathers, B 1 = paint you can reach with everything shut) and <car>_ao.png, both in UV2.
Needs <car>_faces.npz and the two shade files from build.py --bake. The rules below name places on the Pico; every spot of another car is first looked up there (fit.RM.back). Blender axes here: x right, y forward, z up, meters."""
import os, sys, numpy as np
from PIL import Image
from scipy import ndimage
from scipy.spatial import cKDTree
from check_atlas import raster
from which import NAME, CACHE, OUTER, own
from fit import RM
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.environ.get('CAR_OUT') or os.path.join(HERE, '..', '..', 'assets', 'vehicles'); S = 2048
d = np.load(os.path.join(CACHE, NAME + '_faces.npz')); uv, P3, N3, obj, under, names = (d[k] for k in ('uv', 'P', 'N', 'i', 'under', 'names')); T, _ = raster(uv, np.arange(len(uv)), S); on = T >= 0; t = T[on]
# place, normal and distance to the next seam for every texel
y, x = np.nonzero(on); q = np.stack([x + .5, y + .5], 1) / S; a, b, c = uv[t, 0], uv[t, 1], uv[t, 2]; D = (b[:, 0] - a[:, 0]) * (c[:, 1] - a[:, 1]) - (c[:, 0] - a[:, 0]) * (b[:, 1] - a[:, 1]); D = np.where(np.abs(D) < 1e-14, 1e-14, D)
u = ((q[:, 0] - a[:, 0]) * (c[:, 1] - a[:, 1]) - (c[:, 0] - a[:, 0]) * (q[:, 1] - a[:, 1])) / D; v = ((b[:, 0] - a[:, 0]) * (q[:, 1] - a[:, 1]) - (q[:, 0] - a[:, 0]) * (b[:, 1] - a[:, 1])) / D; w = np.clip(np.stack([1 - u - v, u, v], 1), 0, 1); w /= w.sum(1, keepdims=True)
P = np.einsum('ij,ijk->ik', w, P3[t]); N = np.einsum('ij,ijk->ik', w, N3[t]); N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-9; X, Y, Z = np.abs(P[:, 0]), P[:, 1], P[:, 2]; ob = obj[t]; un = under[t]; nm = names[ob]
def seams():
    """Points every 5 mm along open edges and folds sharper than 50 degrees, per object."""
    out = np.full(len(t), 1.0)
    for name in np.unique(names):
        f = np.isin(obj, np.nonzero(names == name)[0]); p = P3[f]; key = np.round(p.reshape(-1, 3) * 2e4).astype(np.int64); _, first, iv = np.unique(key, axis=0, return_index=True, return_inverse=True); iv = iv.reshape(-1, 3); V = p.reshape(-1, 3)[first]; n = np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0]); n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-12
        e = np.sort(np.vstack([iv[:, [0, 1]], iv[:, [1, 2]], iv[:, [2, 0]]]), 1); fi = np.tile(np.arange(len(iv)), 3); o = np.lexsort((e[:, 1], e[:, 0])); e, fi = e[o], fi[o]; same = np.r_[(e[1:] == e[:-1]).all(1), False]; prev = np.r_[False, same[:-1]]; lone = ~same & ~prev; k = np.nonzero(same)[0]; bent = k[(n[fi[k]] * n[fi[k + 1]]).sum(1) < .64]; E = np.vstack([e[lone], e[bent]]); E = E[E[:, 0] != E[:, 1]]
        if not len(E): continue
        A_, B_ = V[E[:, 0]], V[E[:, 1]]; m = np.maximum(1, np.ceil(np.linalg.norm(B_ - A_, axis=1) / .005)).astype(int); r = np.repeat(np.arange(len(E)), m); s = (np.arange(len(r)) - np.repeat(np.cumsum(m) - m, m)) / m[r]; g = np.nonzero(nm == name)[0]
        if len(g): out[g] = cKDTree(A_[r] + (B_[r] - A_[r]) * s[:, None]).query(P[g], workers=4)[0]
    return out
sm = lambda v, lo, hi: (lambda k: k * k * (3 - 2 * k))(np.clip((v - lo) / (hi - lo), 0, 1)); hump = lambda v, r: np.exp(-(v / r) ** 2); has = lambda *k: np.isin(nm, [n for n in np.unique(names) if n.startswith(k)])
rng = np.random.default_rng(5)
def noise(f, seed):
    """Smooth value noise in space, 0..1."""
    g = np.random.default_rng(seed).random((32, 32, 32)); return ndimage.map_coordinates(g, ((P * f + 100) % 32).T, order=1, mode='grid-wrap')
sh, op = (ndimage.zoom(np.load(os.path.join(CACHE, f'{NAME}_shade_{k}.npy')).astype(np.float32) / 255, 2, order=1, grid_mode=True, mode='nearest') for k in ('shut', 'open')); outer = has(*OUTER, 'drip_rail'); shut, opened = sh[on], op[on]
out_ = P - np.stack([0 * Y, np.clip(Y, -1.3, 1.3), 0 * Y + .55], 1); outer &= (out_ * N).sum(1) > -.12 * np.linalg.norm(out_, axis=1)              # not the back of a skin
e = seams(); NU = own('numbers'); lip = NU.ARCH_R - .322; Q = P; P = RM.back(P); X, Y, Z = np.abs(P[:, 0]), P[:, 1], P[:, 2]      # from here on P is the place on the Pico
near = np.exp(-e / .010); wide = np.exp(-e / .030); wheel = np.minimum(np.hypot(Y - 1.18, Z - .286), np.hypot(Y + 1.18, Z - .286)) - lip; rear = Y < 0; low = 1 - sm(Z, .20, .62)
FL = getattr(NU, 'FLAP_AT', None) or (('body_side_r', *NU.FUEL) if hasattr(NU, 'FUEL') else None)          # filler flap: object, y, z on this car
R = []; add = lambda k, v: R.append(np.clip(k * v, 0, 1))
add(.55, near * (.35 + .65 * low) * (Z < 1.3)); add(.30, wide * low)                                                        # any seam, more so near the road
add(.95, hump(wheel - .335, .030) * (X > .60) * (.62 + .38 * rear) * (.55 + .45 * (1 - sm(Z, .30, .62))))                     # arch lips
add(.90, (X > .60) * (1 - sm(Z, .215, .33)) * (Y < .90) * (Y > -.92) * (.55 + .45 * wide)); add(.9, (X > .60) * hump(Y - .84, .05) * (1 - sm(Z, .24, .42)))   # sill, foot of the fender
door = has('hinge_door', 'door_inner'); add(.80, door * (1 - sm(Z, .30, .375)) * (.4 + .6 * wide)); add(1., door * (hump(Y - .56, .045) + hump(Y - .14, .04) + hump(Y + .30, .045)) * (1 - sm(Z, .285, .345)))   # door foot and its drain holes
hatch = has('hinge_hatch', 'hatch_inner', 'hinge_trunk', 'trunk_inner', 'hinge_tailgate', 'tailgate_inner', 'hinge_engine', 'engine_inner', 'engine_lid_inner'); add(.88, hatch * (1 - sm(Z, .545, .625)) * (.5 + .5 * wide)); add(.55, hatch * hump(X - .53, .06) * hump(Z - .90, .06)); add(.75, has('body_ends', 'body_trunk') * (Y < -1.5) * hump(Z - .525, .03))
hood = has('hinge_hood', 'hood_inner'); add(.50, hood * sm(Y, 1.60, 1.76)); add(.85, hood * sm(Y, 1.50, 1.74) * sm(noise(55, 1), .80, .90)); add(.60, hood * near); add(.40, has('body_roof') * sm(Y, .10, .30) * sm(noise(60, 2), .82, .92))   # chips, and the fold of the hood
add(.72, (Z > .84) * (Z < .96) * (Y > .60) * (Y < .86) * hump(X - .60, .12)); add(.55, has('drip_rail')); add(.38, has('body_side', 'body_roof', 'body_back') * (Z > 1.26) * near)       # scuttle corners, drip rail
well = np.hypot(Q[:, 0] - NU.WELL[0], Q[:, 1] - NU.WELL[1]) if hasattr(NU, 'WELL') else np.hypot(P[:, 0] + .115, Y + 1.385); add(.90, has('body_trunk', 'body_floor') * (well < .30) * (1 - sm(Z, .20, .27)) * (.45 + .55 * hump(well - .26, .05))); add(.45, has('body_trunk') * wide)
add(.72, has('body_front') * hump(np.hypot(P[:, 0] - .343, Y - .906), .14) * (Z < .72)); add(.85, has('body_front') * hump(np.hypot(X - .535, Y - 1.165) - .075, .030) * (Z > .55)); add(.60, has('body_front') * (1 - sm(Z, .38, .52))); add(.50, (nm == FL[0]) * hump(np.hypot(Q[:, 1] - FL[1], Q[:, 2] - FL[2]) - .075, .03) if FL else (nm == 'body_side_r') * hump(np.hypot(Y + 1.30, Z - .745) - .075, .03))   # battery acid, strut tops, lower rails, fuel flap
add(.85, has('part_rail') * (.45 + .55 * sm(noise(9, 3), .35, .75))); fl = has('body_floor'); add(.62, fl * wide); add(.55, fl * sm(noise(6, 4), .55, .85)); add(.80, fl * hump(X - .60, .05) * (Y < .8) * (Y > -.8)); add(.92, (X > .55) * (hump(Y - .50, .06) + hump(Y + .70, .06)) * (Z < .22)); add(.60, has('body_shuts') * low)
rust = 1 - np.prod([1 - r for r in R], 0); rust = np.clip(.06 + .94 * rust * (.78 + .44 * noise(14, 6)), 0, 1)
# dirt: road spray low down and behind the wheels, dust on what faces up inside, the corners of the shuts, the whole tail
spray = sum(np.exp(-np.clip(c - .30 - Y, 0, 9) / .28) * (Y < c - .22) * (1 - sm(Z, .30, .30 + .42 * np.clip((c - .2 - Y) / .5, 0, 1) + .12)) for c in (1.18, -1.18)) * (X > .60)
G = .16 + .52 * (1 - sm(Z, .22, .80)) + .38 * spray + .22 * (N[:, 1] < -.3) * outer * (1 - sm(Z, .7, 1.2)) + .10 * outer * sm(N[:, 2], .6, .95) + .28 * np.exp(-e / .007) + .50 * (1 - np.minimum(shut, 1)) * outer
G = np.where(outer, G, .26 + .34 * sm(N[:, 2], .3, .9) + .42 * (1 - opened) + .20 * low); G = np.where(un | (has('body_front', 'body_trunk') & (wheel < .37) & (X > .5) & (opened < .5)), .86 + .14 * noise(12, 8), G); G = np.clip(G * (.86 + .28 * noise(9, 7)), 0, 1)
B = outer & (shut > .10) & ~un
def fill(v, bg=0.):
    im = np.full((S, S), bg, float); im[on] = v; k = ndimage.distance_transform_edt(~on, return_distances=False, return_indices=True); return im[tuple(k)]
smooth = lambda im, r=1.0: ndimage.gaussian_filter(im, r); idx = ndimage.distance_transform_edt(~on, return_distances=False, return_indices=True)
hard = np.zeros((S, S)); hard[on] = B; img = np.stack([smooth(fill(rust)), smooth(fill(G)), hard[tuple(idx)]], 2); os.makedirs(OUT, exist_ok=True); flip = lambda i: i[::-1]      # images count from the top
Image.fromarray((flip(img) * 255).round().astype(np.uint8)).save(os.path.join(OUT, NAME + '_masks.png'), optimize=True)
ao = np.where(outer, shut, np.maximum(opened, shut)); a = smooth(fill(ao, 1.), 1.2); Image.fromarray((flip(np.clip(a, 0, 1)) * 255).round().astype(np.uint8)).save(os.path.join(OUT, NAME + '_ao.png'), optimize=True)
print('rust mean %.2f dirt %.2f reach %.2f shade %.2f' % (rust.mean(), G.mean(), B.mean(), ao.mean()))
