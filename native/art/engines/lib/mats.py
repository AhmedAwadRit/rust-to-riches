"""Tiling PBR textures made here from filtered noise (no outside files), and the Blender materials that use them.

Six small sets are shared by all materials: factor x texture, the way glTF multiplies them.
Vertex color 'grime' is multiplied into the base color: see mask.py for how it is packed.
"""
import bpy, os, numpy as np

# name: (texture set, linear-ish sRGB color, metallic, roughness factor, normal strength)
DEF = {
    'cast_iron_painted': ('sand', (0.27, 0.36, 0.40), 0.0, 0.62, 0.8),
    'cast_iron': ('rust', (1, 1, 1), 0.35, 1.0, 1.0),
    'iron_raw': ('sand', (0.47, 0.455, 0.44), 0.85, 0.78, 0.9),
    'alloy_cast': ('sand', (0.63, 0.63, 0.615), 0.9, 0.80, 0.8),
    'alloy_machined': ('mill', (0.86, 0.86, 0.85), 1.0, 0.62, 0.35),
    'iron_machined': ('mill', (0.68, 0.67, 0.655), 1.0, 0.75, 0.35),
    'steel_bare': ('fine', (0.72, 0.71, 0.70), 1.0, 0.55, 0.3),
    'steel_chrome': ('fine', (0.86, 0.86, 0.87), 1.0, 0.28, 0.15),
    'steel_zinc': ('fine', (0.79, 0.765, 0.685), 1.0, 0.72, 0.3),
    'steel_black': ('fine', (0.21, 0.205, 0.20), 0.75, 0.86, 0.4),
    'steel_painted': ('sand', (0.085, 0.09, 0.095), 0.0, 0.60, 0.25),
    'spring_steel': ('fine', (0.36, 0.35, 0.35), 1.0, 0.62, 0.3),
    'steel_thread': ('thread', (0.66, 0.63, 0.56), 1.0, 0.75, 1.0),
    'rubber': ('skin', (0.055, 0.055, 0.057), 0.0, 0.95, 0.6),
    'plastic_black': ('skin', (0.075, 0.077, 0.08), 0.0, 0.70, 0.5),
    'plastic_brown': ('skin', (0.20, 0.085, 0.05), 0.0, 0.48, 0.25),
    'plastic_yellow': ('skin', (0.88, 0.60, 0.10), 0.0, 0.60, 0.3),
    'plastic_red': ('skin', (0.66, 0.13, 0.09), 0.0, 0.60, 0.3),
    'plastic_orange': ('skin', (0.79, 0.36, 0.14), 0.0, 0.52, 0.10),
    'plastic_green': ('skin', (0.33, 0.53, 0.43), 0.0, 0.52, 0.10),
    'gasket_paper': ('fiber', (0.36, 0.40, 0.36), 0.0, 0.95, 0.6),
    'gasket_metal': ('fiber', (0.40, 0.40, 0.41), 0.55, 0.75, 0.4),
    'friction': ('fiber', (0.30, 0.25, 0.20), 0.05, 0.95, 1.0),
    'filter_paper': ('fiber', (0.86, 0.74, 0.48), 0.0, 1.0, 0.7),
    'filter_paint': ('skin', (0.80, 0.37, 0.16), 0.0, 0.42, 0.2),
    'ceramic': ('fine', (0.93, 0.92, 0.89), 0.0, 0.25, 0.05),
    'brass': ('fine', (0.83, 0.725, 0.49), 1.0, 0.60, 0.3),
    'copper': ('fine', (0.75, 0.49, 0.37), 1.0, 0.60, 0.3),
}
S = 1024


def noise(rng, lo, hi, n=S, ax=(1, 1)):
    """Tileable noise with features between lo and hi cycles per tile, mean 0, deviation 1. ax stretches it."""
    f = np.fft.fft2(rng.standard_normal((n, n)))
    k = np.hypot(np.fft.fftfreq(n)[:, None] * n * ax[1], np.fft.fftfreq(n)[None] * n * ax[0])
    f *= np.exp(-(k / hi) ** 2) * (1 - np.exp(-(k / lo) ** 2))
    a = np.fft.ifft2(f).real
    return (a - a.mean()) / a.std()


def normal(h, s):
    """Height in pixels to an OpenGL normal map. Row 0 is the bottom of the image, as Blender stores it."""
    x = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * s / 2
    y = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * s / 2
    n = np.stack([-x, -y, np.ones_like(h)], -1)
    return n / np.linalg.norm(n, axis=-1, keepdims=True) * .5 + .5


def smooth(a, lo, hi):
    t = np.clip((a - lo) / (hi - lo), 0, 1)
    return t * t * (3 - 2 * t)


def make():
    rng = np.random.default_rng(1108)
    out = {}

    def put(name, col, rough, nrm):
        col = np.clip(col, 0, 1)
        if col.ndim == 2:
            col = np.repeat(col[..., None], 3, -1)
        orm = np.stack([np.ones_like(rough), np.clip(rough, .03, 1), np.ones_like(rough)], -1)
        out[name] = (col, orm, nrm)

    grain = noise(rng, 60, 220); lump = noise(rng, 10, 45); wide = noise(rng, 1.5, 6); pit = smooth(noise(rng, 40, 120), 1.7, 2.6)
    h = grain * .55 + lump * .9 - pit * 3
    put('sand', .93 + grain * .018 + lump * .018 + wide * .022 - pit * .25, .84 + lump * .04 + wide * .05 + pit * .1, normal(h, .30))
    r = smooth(noise(rng, 1.5, 9) + .35 * noise(rng, 20, 120), -1.2, 1.8)[..., None]
    v = (1 + .10 * noise(rng, 20, 250) + .08 * lump)[..., None]
    base = np.array([.29, .235, .205]) * (1 - r) + np.array([.39, .275, .205]) * r
    ember = .55 * smooth(noise(rng, 12, 60), 1.1, 2.8)[..., None]
    put('rust', (base * (1 - ember) + np.array([.45, .30, .20]) * ember) * v, .74 + .16 * r[..., 0] + .03 * grain, normal(h + 1.2 * r[..., 0] + noise(rng, 90, 300) * .5, .42))
    lines = noise(rng, 30, 420, ax=(.012, 1)); arcs = noise(rng, 4, 40, ax=(.05, 1))
    put('mill', .95 + lines * .025 + wide * .008, .56 + lines * .05 + wide * .012, normal(lines * .5 + arcs * .3, .32))
    scr = sum(smooth(np.abs(noise(rng, 2, 9 + i, ax=(1, .3 + i * .4))), .03, .0) * smooth(noise(rng, 3, 12), .4, 1.6) for i in range(4))
    smear = noise(rng, 2, 14)
    put('fine', .94 + noise(rng, 50, 300) * .012 + smear * .012 - scr * .05, .62 + smear * .022 + noise(rng, 60, 300) * .02 + scr * .08, normal(noise(rng, 80, 400) * .25 - scr * .8, .28))
    skin = noise(rng, 70, 200)
    put('skin', .93 + skin * .02 + wide * .03, .82 + skin * .03 + wide * .06, normal(np.abs(skin) * .8, .35))
    fib = noise(rng, 20, 200, ax=(.25, 1)) + noise(rng, 20, 200, ax=(1, .25)); fleck = smooth(noise(rng, 50, 160), 1.9, 2.8)
    put('fiber', .88 + fib * .035 + wide * .03 + fleck * .12, .9 + fib * .02 - fleck * .3, normal(fib * .7, .4))
    # Thread: one pitch per 1/16 tile, a slight lean gives the helix
    n = S
    ph = (np.arange(n)[:, None] / n * 16 + np.arange(n)[None] / n) % 1
    tri = 1 - np.abs(ph * 2 - 1)
    hh = smooth(tri, .08, .92) * 26
    put('thread', .62 + .36 * smooth(tri, .1, .8) + .02 * grain, .50 + .3 * (1 - tri) + .03 * lump, normal(hh, 1.0))
    return out


def image(name, a, folder, srgb):
    path = os.path.join(folder, name + '.png')
    if name in bpy.data.images:
        return bpy.data.images[name]
    if not os.path.exists(path):
        im = bpy.data.images.new(name, a.shape[1], a.shape[0], alpha=False)
        im.colorspace_settings.name = 'sRGB' if srgb else 'Non-Color'
        px = np.ones((*a.shape[:2], 4), np.float32); px[..., :3] = a
        im.pixels.foreach_set(px.ravel())
        im.filepath_raw = path; im.file_format = 'PNG'; im.save()
        bpy.data.images.remove(im)
    im = bpy.data.images.load(path); im.name = name
    im.colorspace_settings.name = 'sRGB' if srgb else 'Non-Color'
    return im


def srgb2lin(c):
    c = np.asarray(c, float)
    return np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)


def build(folder, names):
    """Blender materials by name. Textures are cached as PNG in folder."""
    os.makedirs(folder, exist_ok=True)
    sets = {DEF[n][0] for n in names}
    tex = make() if any(not os.path.exists(os.path.join(folder, f'{s}_{k}.png')) for s in sets for k in ('color', 'orm', 'normal')) else {}
    out = {}
    for n in names:
        st, col, met, rgh, ns = DEF[n]
        a = tex.get(st, (None,) * 3)
        im = [image(f'{st}_{k}', a[i], folder, i == 0) for i, k in enumerate(('color', 'orm', 'normal'))]
        m = bpy.data.materials.get(n) or bpy.data.materials.new(n)
        m.use_nodes = True
        nt = m.node_tree; nt.nodes.clear()
        N, L = nt.nodes.new, nt.links.new
        o = N('ShaderNodeOutputMaterial'); b = N('ShaderNodeBsdfPrincipled'); L(b.outputs['BSDF'], o.inputs['Surface'])
        t = [N('ShaderNodeTexImage') for _ in im]
        for q, i in zip(t, im):
            q.image = i
        f = N('ShaderNodeMix'); f.data_type = 'RGBA'; f.blend_type = 'MULTIPLY'; f.inputs[0].default_value = 1
        L(t[0].outputs['Color'], f.inputs[6]); f.inputs[7].default_value = (*srgb2lin(col), 1)
        g = N('ShaderNodeVertexColor'); g.layer_name = 'grime'
        f2 = N('ShaderNodeMix'); f2.data_type = 'RGBA'; f2.blend_type = 'MULTIPLY'; f2.inputs[0].default_value = 1
        L(f.outputs[2], f2.inputs[6]); L(g.outputs['Color'], f2.inputs[7]); L(f2.outputs[2], b.inputs['Base Color'])
        s = N('ShaderNodeSeparateColor'); L(t[1].outputs['Color'], s.inputs['Color'])
        for sock, ch, k in (('Roughness', 1, rgh), ('Metallic', 2, met)):
            u = N('ShaderNodeMath'); u.operation = 'MULTIPLY'; L(s.outputs[ch], u.inputs[0]); u.inputs[1].default_value = k; L(u.outputs[0], b.inputs[sock])
        nm = N('ShaderNodeNormalMap'); nm.inputs['Strength'].default_value = ns
        L(t[2].outputs['Color'], nm.inputs['Color']); L(nm.outputs['Normal'], b.inputs['Normal'])
        m['pbr'] = [*srgb2lin(col), met, rgh, ns]
        out[n] = m
    return out
