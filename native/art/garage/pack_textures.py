"""Repacks the raw CC0 sets into what the game loads: <name>_albedo.jpg, <name>_normal.jpg, <name>_orm.jpg (occlusion, roughness, metal),
plus a few maps that are drawn here from scratch (galvanized spangle, vinyl tiles, peg board, grunge, net).   python pack_textures.py <raw_dir>"""
import sys, os
import numpy as np
from PIL import Image
from scipy import ndimage as nd
RAW = sys.argv[1]; OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../assets/materials/textures'); os.makedirs(OUT, exist_ok=True)
rng = np.random.default_rng(7)
def load(p, size, mode='RGB'):
    im = Image.open(p).convert(mode); im = im.resize((size, size), Image.LANCZOS) if im.size != (size, size) else im
    return np.asarray(im, np.float32) / 255
def have(a, m):
    for e in ('jpg', 'png'):
        if os.path.exists(f'{RAW}/{a}/{m}.{e}'): return f'{RAW}/{a}/{m}.{e}'
def save(a, name, q=92): Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8)).save(f'{OUT}/{name}', quality=q, subsampling=0)
def lum(a): return (a @ np.array([.299, .587, .114], np.float32))[..., None]
def grade(a, sat=1., gain=1., gamma=1., tint=(1, 1, 1), contrast=1.):
    l = lum(a); a = l + (a - l) * sat; m = a.mean((0, 1)); a = m + (a - m) * contrast; return np.clip(a, 0, 1) ** gamma * gain * np.array(tint, np.float32)
def pack(src, name, size, col=None, rough=(1., 0.), metal=None, normal=1.):
    a = load(have(src, 'color'), size); a = grade(a, **col) if col else a; save(a, f'{name}_albedo.jpg', 90)
    n = load(have(src, 'normal'), size)
    if normal != 1.: n[..., :2] = .5 + (n[..., :2] - .5) * normal
    save(n, f'{name}_normal.jpg', 92)
    one = np.ones((size, size), np.float32)
    ao = load(have(src, 'ao'), size, 'L') if have(src, 'ao') else one
    r = load(have(src, 'rough'), size, 'L') * rough[0] + rough[1] if have(src, 'rough') else one * .6
    m = one * metal if metal is not None else (load(have(src, 'metal'), size, 'L') if have(src, 'metal') else one * 0)
    save(np.stack([ao, r, m], -1), f'{name}_orm.jpg', 90)
def height_normal(h, strength):
    gx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * strength; gy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * strength
    n = np.stack([-gx, gy, np.ones_like(h)], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True); return n * .5 + .5
def blur(a, s): return nd.gaussian_filter(a, s, mode='wrap')
def noise(size, s, seed=0):
    a = blur(np.random.default_rng(seed).standard_normal((size, size)).astype(np.float32), s); a -= a.min(); return a / a.max()

pack('garage_floor', 'concrete_floor', 2048, dict(sat=.45, gain=1.12, tint=(1.0, .99, .97)))
pack('dirty_concrete', 'concrete_out', 2048, dict(sat=.6, gain=.80, contrast=.62))
pack('red_brick', 'brick', 2048, dict(sat=.8, gain=.92))
pack('asphalt_02', 'asphalt', 2048, dict(sat=.6, gain=.85))
pack('wood_table_worn', 'wood_bench', 1024, dict(sat=.62, gain=1.5, contrast=1.25))
pack('plywood', 'wood_ply', 1024, dict(sat=.62, gain=1.42))
def boards():
    """One board without gaps and nail rows: the insides of single planks laid side by side, grain along u."""
    s = 1024; seams = [30, 84, 139, 195, 250, 305, 361, 417, 472]; k = s / 496; keep = [1, 2, 3, 6]; w = s // len(keep)
    def cut(a):
        cols = []
        for i in keep: x0, x1 = int((seams[i] + 7) * k), int((seams[i + 1] - 7) * k); c = a[:, x0:x1]; c = np.repeat(c, 3, 2) if c.shape[2] == 1 else c; cols.append(np.asarray(Image.fromarray((c.clip(0, 1) * 255).astype(np.uint8)).resize((w + 48, s), Image.LANCZOS), np.float32) / 255)
        o = np.zeros((s, s, cols[0].shape[2]), np.float32); t = np.linspace(0, 1, 48)[None, :, None]
        for i, c in enumerate(cols): o[:, i * w:(i + 1) * w] = c[:, 48:]; p = cols[i - 1][:, -48:]; o[:, i * w:i * w + 48] = p * (1 - t) + c[:, 48:96] * t
        return np.rot90(o).copy()
    a = grade(load(have('weathered_planks', 'color'), s), sat=.7, gain=1.45); n = load(have('weathered_planks', 'normal'), s); r = load(have('weathered_planks', 'rough'), s, 'L')[..., None]
    a = cut(a); m = a.mean((0, 1)); col_ = nd.gaussian_filter(a, (60, 60, 0), mode='wrap'); a = np.clip(a - col_ * .7 + m * .7, 0, 1); save(a, 'wood_planks_albedo.jpg', 90)
    n = cut(n); n = np.stack([1 - n[..., 1], n[..., 0], n[..., 2]], -1); save(n, 'wood_planks_normal.jpg'); r = cut(r)[..., 0]; save(np.stack([r * 0 + 1, r, r * 0], -1), 'wood_planks_orm.jpg', 90)
boards()
pack('Metal055A', 'steel', 1024, dict(sat=.3, gain=.72), metal=1.)
pack('Metal046B', 'cast_iron', 1024, dict(sat=.6, gain=1.35), metal=.9)
pack('Rust004', 'rust', 1024, dict(sat=.85, gain=1.25), metal=0.)
pack('Cardboard004', 'cardboard', 1024, dict(sat=.62, gain=.78))
pack('Foil001', 'foil', 1024, dict(gain=1.3), metal=1.)
pack('PaintedPlaster015', 'plaster', 1024, dict(sat=.5, gain=1.2, contrast=.3, tint=(1., .98, .92)))
pack('Fabric030', 'fabric', 1024, dict(sat=0., gain=1.9))
pack('Fabric045', 'canvas', 1024, dict(sat=.5, gain=1.05))
pack('Leather026', 'vinyl', 1024, dict(sat=0., gain=5.5))
pack('Rubber004', 'rubber', 1024, dict(sat=.1, gain=.9), rough=(.9, .05))
pack('Plastic013A', 'plastic', 512, dict(sat=0., gain=1.05))
pack('OfficeCeiling001', 'ceiling_tile', 1024, dict(sat=.5, gain=.86, tint=(1, .97, .88)))
pack('Rope001', 'rope', 512, dict(sat=.8, gain=1.1))

# one grunge texture for every shader: R blotches, G vertical streaks, B scratches, A slow noise
s = 1024
R = load(have('SurfaceImperfections014', 'opacity'), s, 'L'); G = load(have('SurfaceImperfections003', 'opacity'), s, 'L'); Bc = load(have('Scratches003', 'opacity'), s, 'L')
def norm(a): lo, hi = np.percentile(a, [1, 99]); return np.clip((a - lo) / (hi - lo), 0, 1)
slow = norm(noise(s, 60, 1) * .6 + noise(s, 22, 2) * .3 + noise(s, 8, 3) * .1)
Image.fromarray((np.stack([norm(R), norm(G), np.clip(Bc * 1.6, 0, 1), slow], -1) * 255).astype(np.uint8), 'RGBA').save(f'{OUT}/grunge.png', optimize=True)

# galvanized steel: spangles are crystals, so a jittered voronoi with a random brightness and roughness each
s = 1024; k = 34; gy, gx = np.mgrid[0:k, 0:k]; p = (np.stack([gx, gy], -1) + rng.random((k, k, 2))) * s / k
pts = np.concatenate([p.reshape(-1, 2) + np.array(o) * s for o in [(i, j) for i in (-1, 0, 1) for j in (-1, 0, 1)]]); val = np.tile(rng.random((k * k, 3)), (9, 1))
from scipy.spatial import cKDTree
yy, xx = np.mgrid[0:s, 0:s]; d, i = cKDTree(pts).query(np.stack([xx, yy], -1).reshape(-1, 2), k=2)
v = val[i[:, 0]].reshape(s, s, 3).astype(np.float32); feather = np.sin((xx * np.cos(v[..., 1] * 3.14) + yy * np.sin(v[..., 1] * 3.14)) * .5) * .5 + .5
b = .60 + v[..., 0] * .12 + feather * .035 - slow * .10
save(np.stack([b * .98, b * 1.0, b * 1.01], -1), 'galv_albedo.jpg'); save(height_normal(blur(v[..., 2], 1.5) * .35 + slow * 6, 1.), 'galv_normal.jpg')
save(np.stack([np.ones((s, s)), .36 + v[..., 2] * .16 + norm(R) * .16, np.ones((s, s)) * .95], -1), 'galv_orm.jpg')

# vinyl floor tiles, 4 x 4 of 30 cm, laid by hand: small tone and gap differences
lin = load(have('linoleum_brown', 'color'), 1024); lr = load(have('linoleum_brown', 'rough'), 1024, 'L'); t = 256; out = np.zeros_like(lin); h = np.ones((1024, 1024), np.float32)
det = lum(lin) / lum(lin).mean() - 1
for j in range(4):
    for i in range(4):
        c = np.array([.40, .45, .40] if (i + j) % 2 else [.70, .67, .57], np.float32) * rng.uniform(.93, 1.05); sl = (slice(j * t, j * t + t), slice(i * t, i * t + t)); out[sl] = c * (1 + det[sl] * .8)
gap = np.zeros((1024, 1024), np.float32)
for q in range(4): gap[:, (q * t) % 1024:(q * t) % 1024 + 2] = 1; gap[(q * t) % 1024:(q * t) % 1024 + 2, :] = 1
h -= gap; marb = noise(1024, 3, 9) * .5 + noise(1024, 9, 8) * .5; out *= (.90 + marb * .2)[..., None]; out = out * (1 - .75 * blur(gap, 1.2) * 1.6)[..., None].clip(0, 1)
save(out, 'vinyl_floor_albedo.jpg'); save(height_normal(blur(h, .8) * 2 + marb * .25, 1.), 'vinyl_floor_normal.jpg'); save(np.stack([1 - blur(gap, 1.5) * .6, .32 + slow * .25 + norm(R) * .12, slow * 0], -1), 'vinyl_floor_orm.jpg')

# peg board: painted hardboard, 25.4 mm grid of 6 mm holes, 8 x 8 holes a tile
s = 512; c = (np.indices((s, s)) % 64) - 31.5; r = np.hypot(c[0], c[1]); hole = np.clip((8.2 - r) / 1.5, 0, 1).astype(np.float32); rim = np.clip(1 - abs(r - 9.5) / 2.5, 0, 1)
hb = noise(s, 1.2, 4) * .5 + noise(s, 20, 5) * .5; a = np.array([.62, .55, .42], np.float32) * (.86 + hb * .25)[..., None]; a = a * (1 - rim * .18)[..., None] * (1 - hole * .93)[..., None]
save(a, 'pegboard_albedo.jpg'); save(height_normal(blur(1 - hole, 1.) * 3 + hb * .4, 1.), 'pegboard_normal.jpg'); save(np.stack([1 - hole * .9, .62 + hb * .15 + hole * .2, hole * 0], -1), 'pegboard_orm.jpg')

# fishing net, 45 mm diamond mesh, alpha in PNG
s = 512; y, x = np.mgrid[0:s, 0:s].astype(np.float32); q = 64
def strand(u): w = np.abs(((u / q) % 1) - .5) * q; return np.clip((3.1 - w) / 1.6, 0, 1)
wob = np.sin(x / s * 6.283 * 2) * 3 + np.sin(y / s * 6.283 * 3) * 3; a1 = strand(x + y + wob); a2 = strand(x - y + wob); al = np.maximum(a1, a2)
kn = np.minimum(blur(a1, 2), blur(a2, 2)); al = np.maximum(al, np.clip((kn - .36) * 14, 0, 1)); tw = .7 + .3 * np.sin((x + y) * .8)
Image.fromarray((np.stack([.26 * tw + .02, .42 * tw + .02, .36 * tw + .02, al], -1).clip(0, 1) * 255).astype(np.uint8), 'RGBA').save(f'{OUT}/net_albedo.png', optimize=True)

# wall leaks as decals (albedo with alpha)
for src, name in (('Leaking004', 'leak_top'), ('Leaking008', 'leak_base')):
    c = load(have(src, 'color'), 1024); o = load(have(src, 'opacity'), 1024, 'L'); c = grade(c, sat=.55, gain=1.1) + .02
    Image.fromarray((np.dstack([c, np.clip(o * 1.0, 0, 1)]).clip(0, 1) * 255).astype(np.uint8), 'RGBA').resize((512, 512), Image.LANCZOS).save(f'{OUT}/{name}.png', optimize=True)
print(len(os.listdir(OUT)), 'files', sum(os.path.getsize(f'{OUT}/{f}') for f in os.listdir(OUT)) // 1024, 'KB')
