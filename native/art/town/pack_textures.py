"""Packs the town's surfaces into two texture arrays and writes the layer table for the shaders.   python pack_textures.py <raw_dir>
wall_a / ground_a: color + height in alpha.  wall_d / ground_d: normal x, normal y, roughness, occlusion.
Neutral layers (gain 2) are gray and take their color from the mesh; the others keep their own."""
import sys, os, numpy as np
from PIL import Image, ImageFilter, ImageDraw
Image.MAX_IMAGE_PIXELS = None; RAW = sys.argv[1]; HERE = os.path.dirname(os.path.abspath(__file__)); NAT = os.path.normpath(HERE + '/../..'); GAR = NAT + '/assets/materials/textures/'; OUT = NAT + '/assets/town/textures/'; os.makedirs(OUT, exist_ok=True); S = 1024
lin = lambda x: np.where(x <= .04045, x / 12.92, ((x + .055) / 1.055) ** 2.4); srgb = lambda x: np.where(x <= .0031308, x * 12.92, 1.055 * np.clip(x, 0, None) ** (1 / 2.4) - .055)
def img(p, mode='RGB'): return np.asarray(Image.open(p).convert(mode).resize((S, S), Image.LANCZOS), float) / 255
def raw(n): d = f'{RAW}/{n}/'; return dict(c=img(d + 'color.jpg'), n=img(d + 'normal.jpg'), r=img(d + 'rough.jpg', 'L'), ao=img(d + 'ao.jpg', 'L') if os.path.exists(d + 'ao.jpg') else np.ones((S, S)), h=norm(img(d + 'height.jpg', 'L')))
def gar(n): o = img(GAR + n + '_orm.jpg'); c = img(GAR + n + '_albedo.jpg'); return dict(c=c, n=img(GAR + n + '_normal.jpg'), r=o[..., 1], ao=o[..., 0], h=norm(c.mean(2)))
def norm(h): a, b = np.percentile(h, [1, 99]); return np.clip((h - a) / max(b - a, 1e-6), 0, 1)
def lum(c): return c @ np.array([.2126, .7152, .0722])
def grade(t, mean=None, sat=1.0, con=1.0, neutral=False):
    """Moves the mean color to `mean` (sRGB 0..255), keeps the detail. neutral: gray with a linear mean of 0.5."""
    c = lin(t['c']); g = lum(c)[..., None]; c = g + (c - g) * sat; m = c.reshape(-1, 3).mean(0); c = np.clip(m * (np.clip(c, 1e-4, None) / m) ** con, 0, 1)
    if neutral: c = np.repeat(lum(c)[..., None], 3, 2) * (1 - .0) ; c = c / c.mean() * .5
    elif mean is not None: c = c * (lin(np.array(mean, float) / 255) / c.reshape(-1, 3).mean(0))
    t = dict(t); t['c'] = srgb(np.clip(c, 0, 1)); return t
rng = np.random.default_rng(3)
def fbm(oct=6, base=4, fall=.55, sx=1, sy=1, seed=0):
    """Tiling noise."""
    r = np.random.default_rng(seed); o = np.zeros((S, S)); a = 1
    for k in range(oct):
        nx, ny = max(1, int(base * 2 ** k * sx)), max(1, int(base * 2 ** k * sy))
        if nx > S or ny > S: break
        g = r.random((ny, nx)); g = np.pad(g, ((0, 1), (0, 1)), 'wrap'); y = np.arange(S) / S * ny; x = np.arange(S) / S * nx; i, j = y.astype(int), x.astype(int); f = lambda t: t * t * (3 - 2 * t); u, v = f(y - i)[:, None], f(x - j)[None]
        o += a * ((g[i][:, j] * (1 - v) + g[i][:, j + 1] * v) * (1 - u) + (g[i + 1][:, j] * (1 - v) + g[i + 1][:, j + 1] * v) * u); a *= fall
    return norm(o)
def bump(h, meters, depth):
    """Normal map from a height field: depth in meters over a tile of `meters`."""
    k = depth * S / meters; dx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) / 2 * k; dy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) / 2 * k; n = np.stack([-dx, dy, np.ones_like(h)], 2); n /= np.linalg.norm(n, axis=2, keepdims=True); return n * .5 + .5
def make(color, h, meters, depth, rough, ao=None): return dict(c=np.repeat(color[..., None], 3, 2) if color.ndim == 2 else color, n=bump(h, meters, depth), r=np.clip(np.broadcast_to(rough, (S, S)), 0, 1), ao=np.ones((S, S)) if ao is None else ao, h=h)
f1, f2, f3 = fbm(7, 3, .6, seed=1), fbm(6, 16, .6, seed=2), fbm(5, 64, .7, seed=5)
grain = fbm(6, 2, .7, .5, 40, 7); grain2 = fbm(5, 4, .7, .4, 90, 8)
def siding(): h = .55 * grain + .3 * grain2 + .15 * f3; return make(.80 + .10 * (grain - .5) + .06 * (f1 - .5), h, 2.0, .0007, .52 + .22 * f1)
def plain(): return make(.80 + .04 * (f1 - .5), .7 * f2 + .3 * f3, 1.0, .00025, .45 + .2 * f1)
def sheet(): d = fbm(3, 2, .4, seed=11); return make(.80 + .06 * (f1 - .5) - .05 * (f3 > .8), d * .9 + .1 * f3, 2.0, .004, .5 + .25 * f1)
def cells(nx, ny, joint, stagger=.5, seed=3):
    """Brickwork: (joint mask 0..1 where 1 = stone, a value per stone)."""
    y, x = np.mgrid[0:S, 0:S] / S; r = np.floor(y * ny); xx = x * nx + (r % 2) * stagger; c = np.floor(xx) % nx; fx, fy = xx - np.floor(xx), y * ny - r; e = np.minimum(np.minimum(fx, 1 - fx) / nx, np.minimum(fy, 1 - fy) / ny); m = np.clip((e - joint) / joint, 0, 1); v = np.random.default_rng(seed).random((int(ny), int(nx))); return m, v[r.astype(int), c.astype(int)]
def block(): m, v = cells(4, 8, .0032); h = m * (.75 + .25 * f3); return make(np.where(m > .5, .78, .70) + .07 * (v - .5) + .10 * (f3 - .5), h, 1.6, .005, .85 + .1 * f3, .6 + .4 * m)
def tile():
    y, x = np.mgrid[0:S, 0:S] / S; w = .5 + .5 * np.cos(x * 8 * 2 * np.pi); ry = y * 5; fy = ry - np.floor(ry); lip = np.clip(fy * 14, 0, 1); h = .55 * w + .45 * (1 - fy) * lip; v = np.random.default_rng(4).random((5, 8))[np.floor(ry).astype(int) % 5, np.floor(x * 8 + .5).astype(int) % 8]; b = np.array([158, 92, 70]) / 255.; c = b[None, None] * (.82 + .3 * v + .16 * (f2 - .5) + .1 * (f1 - .5))[..., None]; moss = np.clip((f1 - .62) * 5, 0, 1)[..., None] * .55; c = c * (1 - moss) + np.array([96, 98, 74]) / 255. * moss; return make(np.clip(c, 0, 1), h, 1.5, .035, .82, np.clip(.35 + .5 * w + .4 * (fy > .1), .3, 1))
def curb():
    t = grade(raw('concrete_wall_006'), (158, 154, 147), .4, .8); x = np.arange(S) / S * 2; e = np.abs(x - np.round(x)); j = np.clip((e - .004) / .006, 0, 1)[None]; t['c'] = t['c'] * (.45 + .55 * j[..., None]); t['h'] = t['h'] * .3 + .7 * j; t['n'] = bump(t['h'] * 1, 2.0, .003); t['ao'] = np.broadcast_to(.4 + .6 * j, (S, S)); t['r'] = np.full((S, S), .85); return t
def felt():
    y, x = np.mgrid[0:S, 0:S] / S; e = np.abs(y * 2 - np.round(y * 2)); lap = np.clip((e - .004) / .01, 0, 1); return make(.80 + .10 * (f1 - .5) + .10 * (f3 - .5) - .12 * (1 - lap), .5 * lap + .5 * f3, 2.0, .004, .9)
def neutral(t, con=1.0): return grade(t, None, 0, con, True)
WALL = [('plain', neutral(plain()), 2, 0, .6, 0), ('siding', neutral(siding()), 2, 0, 1, 2), ('render', neutral(raw('painted_plaster_wall'), 1.2), 2, 0, 1.2, 3), ('concrete', grade(raw('concrete_wall_006'), (150, 147, 140), .35, .75), 1, 0, 1, 0), ('block', neutral(block()), 2, 0, 1, 3), ('brick', grade(gar('brick'), (134, 88, 72), .85), 1, 0, 1, 0),
        ('brick_paint', neutral(gar('brick'), .55), 2, 0, 1, 3), ('sheet', neutral(sheet()), 2, 0, 1, 1), ('zinc', grade(gar('galv'), (158, 162, 163), .5), 1, .35, .7, 1), ('rust', grade(gar('rust'), (96, 60, 42), .9), 1, 0, 1, 1), ('steel', grade(gar('steel'), (120, 121, 122), .5), 1, 1, .6, 1),
        ('shingle', neutral(raw('roof_slates_02'), .7), 2, 0, 1, 0), ('slate', grade(raw('grey_roof_tiles_02'), (98, 103, 108), .6), 1, 0, 1, 0), ('tile', tile(), 1, 0, 1, 0), ('felt', neutral(felt()), 2, 0, 1, 0), ('wood_old', grade(raw('weathered_brown_planks'), (128, 118, 106), .35), 1, 0, 1, 0),
        ('wood_dark', grade(raw('weathered_brown_planks'), (84, 72, 60), .5), 1, 0, 1, 0), ('wood_new', grade(gar('wood_ply'), (196, 164, 118), .8), 1, 0, 1, 0), ('stone', grade(raw('stone_wall_04'), (128, 124, 116), .5, .8), 1, 0, 1.2, 0), ('granite', grade(raw('rock_wall_08'), (112, 111, 107), .4, .85), 1, 0, 1.2, 0),
        ('paving', grade(raw('concrete_pavement'), (152, 148, 139), .35), .82, 0, 1, 0), ('curb', curb(), .82, 0, 1, 0), ('fabric', neutral(gar('fabric'), .8), 2, 0, 1, 0), ('plaster', neutral(gar('plaster'), .8), 2, 0, .8, 0), ('floorboard', grade(gar('wood_planks'), (136, 96, 62), .9), 1, 0, 1, 0), ('rubber', grade(gar('rubber'), (52, 52, 53), .3), 1, 0, 1, 0),
        ('card', grade(gar('cardboard'), (168, 134, 96)), 1, 0, 1, 0), ('rock', grade(raw('rock_face_03'), (118, 113, 104), .35), 1, 0, 1.4, 0), ('bark', grade(raw('pine_bark'), (96, 80, 68), .5), 1, 0, 1.4, 0), ('concrete_old', grade(raw('gravel_concrete_03'), (138, 134, 125), .3, .9), 1, 0, 1, 0), ('soil', neutral(raw('park_dirt'), .8), 2, 0, 1, 0), ('rope', grade(gar('rope'), (150, 128, 92)), 1, 0, 1, 0)]
GROUND = [('asphalt', grade(raw('asphalt_04'), (92, 91, 89), .3, 1.15), 4.0), ('asphalt_new', grade(raw('worn_asphalt'), (54, 54, 55), .25), 2.0), ('concrete', grade(raw('gravel_concrete_03'), (146, 142, 133), .3), 2.1), ('setts', grade(raw('cobblestone_embedded_asphalt'), (104, 98, 92), .35), 1.9), ('grass', grade(raw('leafy_grass'), (92, 98, 58), .85), 2.0), ('grass_dry', grade(raw('withered_grass'), (140, 126, 92), .6), 2.0),
          ('dirt', grade(raw('park_dirt'), (112, 96, 76), .55), 3.0), ('gravel', grade(raw('gravel_floor_02'), (134, 128, 118), .8), 2.0), ('pebbles', grade(raw('ganges_river_pebbles'), (122, 118, 112), .6), 2.16), ('leaves', grade(raw('forest_leaves_02'), (104, 84, 52), .75), 3.0), ('rock', grade(raw('rock_face_03'), (112, 108, 100), .3), 2.7), ('concrete_old', grade(raw('gravel_concrete_03'), (124, 120, 111), .3, 1.3), 2.1)]
def write(name, T, w):
    h = (len(T) + w - 1) // w; A = np.zeros((h * S, w * S, 4), 'u1'); D = np.zeros((h * S, w * S, 4), 'u1')
    for i, t in enumerate(T):
        y, x = i // w * S, i % w * S; b = lambda a: (np.clip(a, 0, 1) * 255 + .5).astype('u1'); A[y:y + S, x:x + S] = np.dstack([b(t['c']), np.maximum(b(t['h']), 8)]); D[y:y + S, x:x + S] = np.dstack([b(t['n'][..., 0]), b(t['n'][..., 1]), b(t['r']), b(t['ao'])])
    for n, a, hq in ((name + '_a', A, 'false'), (name + '_d', D, 'true')):
        Image.fromarray(a, 'RGBA').save(OUT + n + '.webp', quality=90, alpha_quality=80, method=2, exact=True)
        p = OUT + n + '.webp.import'
        if not os.path.exists(p): open(p, 'w', newline='\n').write(f'[remap]\n\nimporter="2d_array_texture"\ntype="CompressedTexture2DArray"\n\n[deps]\n\nsource_file="res://assets/town/textures/{n}.webp"\n\n[params]\n\ncompress/mode=2\ncompress/high_quality={hq}\ncompress/hdr_compression=1\ncompress/channel_pack=0\nmipmaps/generate=true\nmipmaps/limit=-1\nslices/horizontal={w}\nslices/vertical={h}\n')
write('wall', [w[1] for w in WALL], 8); write('ground', [g[1] for g in GROUND], 4)
o = '// Written by art/town/pack_textures.py. gain, metallic, normal strength, what decay does (0 stain, 1 rust, 2 bare wood, 3 bare render)\n' + f'const vec4 LAYER[{len(WALL)}] = vec4[{len(WALL)}](\n' + ',\n'.join(f'\tvec4({a:.1f}, {b:.1f}, {c:.1f}, {d:.1f})' for _, _, a, b, c, d in WALL) + ');\n'
os.makedirs(NAT + '/assets/town/materials', exist_ok=True); open(NAT + '/assets/town/materials/layers.gdshaderinc', 'w', newline='\n').write(o)
n = np.dstack([fbm(7, 3, .55, seed=21), fbm(5, 24, .6, seed=22), fbm(6, 6, .6, 3, .25, 23), fbm(5, 80, .8, seed=24)]); Image.fromarray((n * 255).astype('u1'), 'RGBA').save(OUT + 'noise.png')
w = fbm(5, 5, .5, seed=31) * .6 + fbm(4, 14, .5, seed=32) * .4; Image.fromarray((bump(w, 1, .035) * 255).astype('u1')).save(OUT + 'waves_n.png')
print('ok', len(WALL), len(GROUND))
sh = Image.new('RGB', (1600, 1610))
for nm, y in (('wall', 0), ('ground', 805)): im = Image.open(OUT + nm + '_a.webp').convert('RGB'); im.thumbnail((1600, 800)); sh.paste(im, (0, y))
sh.save(RAW + '/../pack.png')
