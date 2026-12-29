"""Builds the garage and the three places you meet sellers. All light is baked in Cycles into
one pixel texture per place, at about the same texel size as the cars, and shown unlit.

Run:  blender --background --factory-startup --python tools/blender/build_world.py -- [garage street barn lot people] [--fast]
Space here: x right, y away from the street camera, z up.
"""
import bpy, bmesh, math, os, sys, random
from mathutils import Vector, Matrix

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..')); OUT = os.path.join(ROOT, 'public', 'models')
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
FAST = '--fast' in args
R = random.Random(7)

# ---------- materials ----------
def lin(h):
    h = h.lstrip('#'); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple((v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4) for v in c)
class M:
    cache = {}
def mat(name, a, b=None, scale=3.0, contrast=.5, detail=4, bricks=None, stripes=None, emit=0, checker=None, stain=None):
    """A matte material: two colors mixed by noise, optionally brick, stripes, checker or stains on top."""
    if name in M.cache: return M.cache[name]
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; N, L = nt.nodes, nt.links; out = N['Material Output']; bs = N['Principled BSDF']
    bs.inputs['Roughness'].default_value = 1; bs.inputs['Specular IOR Level'].default_value = 0
    co = N.new('ShaderNodeTexCoord').outputs['Object']
    def noise(sc, det=detail):
        n = N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = sc; n.inputs['Detail'].default_value = det; L.new(co, n.inputs['Vector']); return n.outputs['Fac']
    def ramp(sock, lo, hi):
        r = N.new('ShaderNodeMapRange'); r.inputs['From Min'].default_value = lo; r.inputs['From Max'].default_value = hi; L.new(sock, r.inputs['Value']); return r.outputs['Result']
    def mix(fac, c1, c2):
        x = N.new('ShaderNodeMix'); x.data_type = 'RGBA'
        if hasattr(fac, 'links') or not isinstance(fac, (int, float)): L.new(fac, x.inputs[0])
        else: x.inputs[0].default_value = fac
        for sock, c in ((x.inputs[6], c1), (x.inputs[7], c2)):
            if isinstance(c, tuple): sock.default_value = (*c, 1)
            else: L.new(c, sock)
        return x.outputs[2]
    A, B = lin(a), lin(b or a); col = mix(ramp(noise(scale), .5 - contrast / 2, .5 + contrast / 2), A, B)
    if bricks:
        t = N.new('ShaderNodeTexBrick'); mp = N.new('ShaderNodeMapping'); L.new(co, mp.inputs['Vector']); mp.inputs['Rotation'].default_value = bricks.get('rot', (math.pi / 2, 0, 0))
        L.new(mp.outputs[0], t.inputs['Vector']); t.inputs['Scale'].default_value = 1; t.inputs['Brick Width'].default_value = bricks['w']; t.inputs['Row Height'].default_value = bricks['h']; t.inputs['Mortar Size'].default_value = bricks.get('m', .012)
        L.new(col, t.inputs['Color1']); t.inputs['Color2'].default_value = (*lin(bricks['c2']), 1); t.inputs['Mortar'].default_value = (*lin(bricks['mortar']), 1); col = t.outputs['Color']
    if stripes:  # (axis, period, color, duty)
        ax, per, c, duty = stripes; sep = N.new('ShaderNodeSeparateXYZ'); L.new(co, sep.inputs[0]); mt = N.new('ShaderNodeMath'); mt.operation = 'PINGPONG'; L.new(sep.outputs[ax], mt.inputs[0]); mt.inputs[1].default_value = per / 2
        g = N.new('ShaderNodeMath'); g.operation = 'LESS_THAN'; L.new(mt.outputs[0], g.inputs[0]); g.inputs[1].default_value = per / 2 * duty; col = mix(g.outputs[0], col, lin(c))
    if checker:
        t = N.new('ShaderNodeTexChecker'); L.new(co, t.inputs['Vector']); t.inputs['Scale'].default_value = checker[1]; L.new(col, t.inputs['Color1']); t.inputs['Color2'].default_value = (*lin(checker[0]), 1); col = t.outputs['Color']
    if stain: col = mix(ramp(noise(stain[1], 2), stain[2], stain[2] + .06), col, lin(stain[0]))
    L.new(col, bs.inputs['Base Color'])
    if emit: L.new(col, bs.inputs['Emission Color']); bs.inputs['Emission Strength'].default_value = emit
    M.cache[name] = m; return m

# ---------- geometry ----------
class Set:
    def __init__(self): self.obs = []
    def mesh(self, vs, fs, m):
        me = bpy.data.meshes.new('m'); me.from_pydata([tuple(v) for v in vs], [], fs); me.materials.append(m); ob = bpy.data.objects.new('o', me); bpy.context.collection.objects.link(ob); self.obs.append(ob); return ob
    def box(self, x, y, z, sx, sy, sz, m, rz=0, bevel=0, taper=1, skip=''):
        """Box standing on z, centred on x, y. `skip` drops faces nobody can see: b(ottom) t(op) f(ront) k(back) l r."""
        vs = [Vector((i * sx / 2 * (taper if k else 1), j * sy / 2 * (taper if k else 1), k * sz)) for i in (-1, 1) for j in (-1, 1) for k in (0, 1)]
        R_ = Matrix.Rotation(rz, 3, 'Z'); vs = [R_ @ v + Vector((x, y, z)) for v in vs]
        F = dict(l=(0, 1, 3, 2), r=(4, 6, 7, 5), f=(0, 4, 5, 1), k=(2, 3, 7, 6), b=(0, 2, 6, 4), t=(1, 5, 7, 3))
        ob = self.mesh(vs, [f for k, f in F.items() if k not in skip], m)
        if bevel:
            md = ob.modifiers.new('b', 'BEVEL'); md.width = bevel; md.segments = 1; md.limit_method = 'ANGLE'; bake_mods(ob)
        return ob
    def cyl(self, x, y, z, r, h, m, axis='Z', n=10, r2=None):
        r2 = r if r2 is None else r2; vs, fs = [], []
        for i in range(n):
            a = 2 * math.pi * i / n; vs += [Vector((r * math.cos(a), r * math.sin(a), 0)), Vector((r2 * math.cos(a), r2 * math.sin(a), h))]
        for i in range(n): j = (i + 1) % n; fs.append((2 * i, 2 * j, 2 * j + 1, 2 * i + 1))
        fs += [tuple(2 * i for i in reversed(range(n))), tuple(2 * i + 1 for i in range(n))]
        R_ = {'Z': Matrix.Identity(3), 'X': Matrix.Rotation(math.pi / 2, 3, 'Y'), 'Y': Matrix.Rotation(-math.pi / 2, 3, 'X')}[axis]
        return self.mesh([R_ @ v + Vector((x, y, z)) for v in vs], fs, m)
    def quad(self, pts, m): return self.mesh([Vector(p) for p in pts], [tuple(range(len(pts)))], m)
    def beam(self, a, b, t, m):
        a, b = Vector(a), Vector(b); d = b - a; q = d.to_track_quat('Z', 'Y').to_matrix(); vs = [a + q @ Vector((i * t / 2, j * t / 2, k * d.length)) for i in (-1, 1) for j in (-1, 1) for k in (0, 1)]
        return self.mesh(vs, [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], m)
    def tires(self, x, y, n, r=.31):
        for i in range(n): self.cyl(x + R.uniform(-.03, .03), y + R.uniform(-.03, .03), i * .19, r, .18, mat('rubber', '#22282b', '#353c3f', 9)); self.cyl(x, y, i * .19 + .181, r * .5, .004, mat('hole', '#0c1012'))
    def drum(self, x, y, z=0, c='#2f6f86'): self.cyl(x, y, z, .29, .86, mat('drum' + c, c, '#7a4a34', 4, .35), n=12); self.cyl(x, y, z + .28, .30, .03, mat('drum' + c, c), n=12); self.cyl(x, y, z + .56, .30, .03, mat('drum' + c, c), n=12)
    def crate(self, x, y, z, s, rz=0): self.box(x, y, z, s, s, s * .8, mat('wood', '#8d8672', '#6d6a5c', 5, .6, stripes=(2, .16, '#4a4b44', .14)), rz)
    def join(self, name):
        obs = self.obs
        for o in obs: o.select_set(False)
        with bpy.context.temp_override(active_object=obs[0], object=obs[0], selected_objects=obs, selected_editable_objects=obs): bpy.ops.object.join()
        ob = obs[0]; ob.name = name; ob.data.name = name; self.obs = []; return ob
def bake_mods(ob):
    dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg)); ob.modifiers.clear(); ob.data = me

# ---------- baking ----------
def unwrap(ob, margin=.0012):
    bpy.context.view_layer.objects.active = ob; ob.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.smart_project(angle_limit=math.radians(60), island_margin=margin, area_weight=0, correct_aspect=True, scale_to_bounds=False)
    bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.average_islands_scale(); bpy.ops.uv.pack_islands(rotate=True, rotate_method='CARDINAL', margin=margin, shape_method='AABB')
    bpy.ops.object.mode_set(mode='OBJECT'); ob.select_set(False)
def bake(ob, name, size, samples):
    sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.samples = 24 if FAST else samples; sc.cycles.use_denoising = False; sc.cycles.max_bounces = 5
    img = bpy.data.images.new(name, size, size, alpha=False); img.colorspace_settings.name = 'sRGB'
    for m in ob.data.materials:
        nd = m.node_tree.nodes.new('ShaderNodeTexImage'); nd.image = img; nd.name = 'BAKE'; m.node_tree.nodes.active = nd
    for o in bpy.context.view_layer.objects: o.select_set(False)
    ob.select_set(True); bpy.context.view_layer.objects.active = ob
    bpy.ops.object.bake(type='COMBINED', pass_filter={'EMIT', 'DIRECT', 'INDIRECT', 'DIFFUSE'}, margin=3, use_clear=True)
    for m in ob.data.materials: m.node_tree.nodes.remove(m.node_tree.nodes['BAKE'])
    img.filepath_raw = os.path.join(OUT, name + '.png'); img.file_format = 'PNG'; img.save(); print('BAKED', name, size)
def export(obs, name):
    for o in bpy.context.view_layer.objects: o.select_set(False)
    plain = bpy.data.materials.get('baked') or bpy.data.materials.new('baked')
    for o in obs: o.data.materials.clear(); o.data.materials.append(plain); o.select_set(True); o.data.validate()
    for o in obs:
        for p in o.data.polygons: p.material_index = 0
    bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, name + '.glb'), export_format='GLB', use_selection=True, export_normals=True, export_animations=False)
def fresh(sun=(.95, .25, -.7), sun_c='#fff3dd', sun_e=3.4, sky='#8fc4d6', sky_e=.95):
    bpy.ops.wm.read_factory_settings(use_empty=True); M.cache.clear(); w = bpy.data.worlds.new('W'); bpy.context.scene.world = w; w.use_nodes = True
    b = w.node_tree.nodes['Background']; b.inputs[0].default_value = (*lin(sky), 1); b.inputs[1].default_value = sky_e
    l = bpy.data.lights.new('sun', 'SUN'); l.energy = sun_e; l.color = lin(sun_c); l.angle = .02; o = bpy.data.objects.new('sun', l); o.rotation_euler = sun; bpy.context.scene.collection.objects.link(o)
    bpy.context.scene.view_settings.view_transform = 'Standard'
def tube_light(x, y, z, sx, sy, e=60, c='#dff6ff'):
    l = bpy.data.lights.new('t', 'AREA'); l.shape = 'RECTANGLE'; l.size, l.size_y = sx, sy; l.energy = e; l.color = lin(c); o = bpy.data.objects.new('t', l); o.location = (x, y, z); bpy.context.scene.collection.objects.link(o)

# ---------- the garage ----------
BAY = 3.7
def garage():
    fresh(); s = Set()
    conc = mat('concrete', '#93a5a6', '#7d9092', 1.2, .5, 6, stain=('#5b6a6e', 1.1, .62)); asph = mat('asphalt', '#54646a', '#64757a', 2.2, .6, 8, stain=('#46555b', .5, .6))
    inside = mat('floor', '#8d9d9c', '#a3b1ae', 1.1, .5, 6, stain=('#4c5a5e', 1.6, .60)); block = mat('block', '#c7d8d2', '#b3c8c3', 2, .6, 5, bricks=dict(w=.44, h=.215, c2='#bccfca', mortar='#9db3af', m=.010))
    dado = mat('dado', '#2f7f7d', '#276d6e', 2.4, .6, 5, bricks=dict(w=.44, h=.215, c2='#2b7675', mortar='#225f61', m=.010)); trimm = mat('trimwhite', '#e3ebe6', '#cfdad6', 4, .5); steel = mat('steel', '#8ea3a8', '#768b91', 5, .5)
    dark = mat('darksteel', '#2c3b42', '#374850', 4); roofm = mat('roof', '#7da3a4', '#6a9092', 2, .5, 4, stripes=(0, .22, '#577b7e', .28)); wood = mat('bench', '#8a8f7e', '#737a6c', 5, .6, stripes=(1, .2, '#5a6158', .08))
    W2 = BAY * 2; H = 4.1; D = 7.6
    # ground
    for i in range(8):
        for j in range(4): s.quad([(-10 + i * 4, -13 + j * 3.25, 0), (-6.03 + i * 4, -13 + j * 3.25, 0), (-6.03 + i * 4, -9.78 + j * 3.25, 0), (-10 + i * 4, -9.78 + j * 3.25, 0)], conc)
    s.quad([(-10, -13, -.012), (22, -13, -.012), (22, 0, -.012), (-10, 0, -.012)], dark)
    s.quad([(W2, 0, 0), (22, 0, 0), (22, 10, 0), (W2, 10, 0)], conc)
    s.quad([(-26, -22, -.09), (34, -22, -.09), (34, -13.3, -.09), (-26, -13.3, -.09)], asph); s.box(6, -13.15, -.09, 60, .3, .10, trimm, skip='b')
    s.quad([(-26, -13, -.02), (-10, -13, -.02), (-10, 10, -.02), (-26, 10, -.02)], mat('scrub', '#6f8a78', '#8c9b86', 1.5, .7, 8)); s.quad([(22, -13, -.02), (34, -13, -.02), (34, 10, -.02), (22, 10, -.02)], conc)
    # floor, walls, roof
    s.quad([(-W2, 0, .005), (W2, 0, .005), (W2, D, .005), (-W2, D, .005)], inside)
    for z0, z1, m in ((0, 1.25, dado), (1.25, 1.32, trimm), (1.32, H, block)):
        s.quad([(-W2, D, z0), (W2, D, z0), (W2, D, z1), (-W2, D, z1)], m)
        for q in (-1, 1): s.quad([(q * W2, 0 if q < 0 else D, z0), (q * W2, D if q < 0 else 0, z0), (q * W2, D if q < 0 else 0, z1), (q * W2, 0 if q < 0 else D, z1)], m); s.quad([(q * (W2 + .22), D if q < 0 else -.0, z0), (q * (W2 + .22), 0 if q < 0 else D, z0), (q * (W2 + .22), 0 if q < 0 else D, z1), (q * (W2 + .22), D if q < 0 else 0, z1)], m)
    for i in range(5):  # piers between the doors
        x = -W2 + i * BAY; w = .44 if 0 < i < 4 else .66; x += .11 * ((i == 0) * -1 + (i == 4))
        s.box(x, .12, 0, w, .5, 1.25, dado, skip='bt'); s.box(x, .12, 1.25, w + .02, .52, .07, trimm); s.box(x, .12, 1.32, w, .5, 1.88, block, skip='bt')
        if 0 < i < 4:
            s.box(x, .75, 0, .16, .1, 1.0, mat('hazard', '#d7c640', '#c3b23a', 6, .4, stripes=(2, .22, '#273236', .5)))
    s.box(0, .12, 3.2, W2 * 2 + .66, .5, 1.35, trimm, skip='b'); s.box(0, .06, 4.55, W2 * 2 + .9, .74, .12, dark)
    s.quad([(-W2 - .3, .3, 4.45), (W2 + .3, .3, 4.45), (W2 + .3, D + .3, 4.05), (-W2 - .3, D + .3, 4.05)], roofm); s.quad([(-W2, D, H), (W2, D, H), (W2, .2, H), (-W2, .2, H)], mat('ceil', '#c4d2ce', '#b1c1be', 3, .5, 4, stripes=(0, .3, '#a1b3b0', .12)))
    for i in range(6): s.box(0, .9 + i * 1.25, H - .22, W2 * 2, .09, .2, dark, skip='t')
    # lights, one tube pair per bay
    tube = mat('tube', '#eafcff', emit=4)
    for i in range(4):
        x = -W2 + BAY * (i + .5)
        for y in (2.2, 5.2): s.box(x, y, 3.62, 1.5, .12, .05, tube); s.box(x, y, 3.67, 1.6, .2, .05, trimm); tube_light(x, y, 3.58, 1.5, .15, 62)
        for q in (-1.25, 1.25): s.quad([(x + q - .05, .5, .009), (x + q + .05, .5, .009), (x + q + .05, 6.1, .009), (x + q - .05, 6.1, .009)], mat('line', '#d9cf6a', '#a8a98a', 6, .8))
    # bay 1: bench, pegboard, phone, radio, calendar
    x = -W2 + BAY / 2; peg = mat('peg', '#9db4a8', '#8ba398', 6, .4, checker=('#6f887e', 22)); s.box(x, D - .05, 1.42, 2.7, .04, 1.25, peg)
    s.box(x, D - .38, .86, 3.0, .7, .07, wood); [s.box(x + a, D - .38 + b, 0, .09, .09, .86, dark) for a in (-1.4, 1.4) for b in (-.28, .28)]; s.box(x, D - .38, .22, 2.8, .6, .04, wood)
    red = mat('toolred', '#b8443c', '#9c3a35', 5); yel = mat('toolyel', '#d8b23a', '#c29f34', 5)
    for i, (hh, c) in enumerate([(.42, steel), (.36, red), (.5, steel), (.3, yel), (.44, steel), (.38, dark), (.48, red), (.28, steel), (.4, steel)]): s.box(x - 1.15 + i * .28, D - .09, 2.42 - hh, .05, .03, hh, c); s.box(x - 1.15 + i * .28, D - .09, 2.42 - hh, .12, .035, .08, c)
    s.box(x - .95, D - .4, .93, .52, .3, .24, red, bevel=.015); s.box(x - .95, D - .4, 1.17, .3, .03, .03, dark); s.box(x + .15, D - .32, .93, .34, .16, .2, dark, bevel=.01); s.box(x + .15, D - .40, .97, .26, .01, .09, mat('dial', '#d6f5b0', emit=1.2)); s.cyl(x + .75, D - .4, .93, .1, .22, yel); s.box(x + 1.2, D - .38, .93, .22, .26, .3, steel, .3, bevel=.02)
    s.box(-W2 + .06, 5.2, 1.5, .03, .55, .75, mat('paper', '#e8efe8', '#dfe7e0', 8, stripes=(2, .11, '#8fa7a8', .16))); s.box(-W2 + .07, 5.2, 2.0, .03, .55, .3, mat('calpic', '#d3603f', '#3b8f8c', 4, .1))
    s.box(-W2 + .4, 3.1, 0, .62, .5, 1.05, red, bevel=.015); [s.box(-W2 + .72, 3.1, .12 + k * .22, .02, .44, .02, dark) for k in range(4)]; s.tires(-W2 + .5, 1.5, 4)
    # bay 2: two-post lift and drums
    x = -W2 + BAY * 1.5
    for q in (-1.62, 1.62): s.box(x + q, 3.7, 0, .2, .28, 3.0, mat('lift', '#3f86a6', '#35748f', 4)); s.box(x + q, 3.7, 0, .42, .6, .05, dark); s.box(x + q * .93, 3.7, .5, .14, .34, .3, dark)
    s.box(x, 3.7, 3.0, 3.44, .2, .12, mat('lift', '#3f86a6')); s.drum(x - 1.2, 6.9); s.drum(x - .55, 7.0, 0, '#5a8a62'); s.box(x + .8, 7.1, 0, 1.3, .5, 2.0, dark, skip='b')
    for k in range(4): s.box(x + .8, 7.06, .1 + k * .5, 1.24, .46, .03, steel); [s.box(x + .3 + j * .24, 7.0, .13 + k * .5, .18, .26, R.uniform(.12, .32), R.choice([red, yel, steel, trimm, wood])) for j in range(5)]
    # bay 3: engine hoist, crates
    x = -W2 + BAY * 2.5; s.box(x + 1.2, 6.6, 0, .12, 1.2, .1, yel); s.box(x + 1.5, 6.6, 0, .12, 1.2, .1, yel); s.box(x + 1.35, 7.1, .1, .12, .12, 1.5, yel); s.beam((x + 1.35, 7.1, 1.55), (x + 1.35, 5.9, 2.0), .1, yel); s.beam((x + 1.35, 6.95, .7), (x + 1.35, 6.5, 1.75), .06, steel)
    s.beam((x + 1.35, 5.95, 1.98), (x + 1.35, 5.95, 1.25), .03, dark); s.box(x + 1.35, 5.95, .72, .42, .5, .5, steel, .2, bevel=.04); s.crate(x - 1.2, 7.0, 0, .7, .1); s.crate(x - .45, 7.05, 0, .6, -.15); s.crate(x - 1.1, 7.0, .56, .5, .4); s.tires(x + .3, 7.1, 5)
    # bay 4: the smart one
    x = -W2 + BAY * 3.5; s.quad([(x - 1.7, .4, .012), (x + 1.8, .4, .012), (x + 1.8, D - .02, .012), (x - 1.7, D - .02, .012)], mat('check', '#dfe8e4', '#d2dcd9', 3, .3, checker=('#2f6f74', 1.7)))
    s.box(x, 7.2, 0, 1.8, .5, 1.0, trimm, bevel=.03); s.box(x, 7.2, 1.0, 1.9, .6, .05, wood); s.box(x - .5, 7.15, 1.05, .34, .3, .3, dark, bevel=.02); s.cyl(W2 - .4, 6.6, 0, .22, .35, mat('pot', '#c5d3ce')); s.cyl(W2 - .4, 6.6, .35, .1, 1.1, mat('plant', '#3e8c5c', '#2d6d48', 6), r2=.42, n=7)
    # outside dressing
    vend = mat('vend', '#d24a57', '#bb3f4d', 4); s.box(-W2 - .75, .45, 0, .85, .75, 1.85, vend, bevel=.03); s.box(-W2 - .75, .06, .75, .62, .03, .92, mat('vendglow', '#e9fbff', '#bfeaf2', 6, .3, checker=('#58b7c4', 7), emit=1.6)); s.tires(-W2 - 1.7, .7, 3); s.drum(-W2 - 2.5, .7)
    s.box(W2 + .6, 1.2, 0, .5, .7, 1.1, steel, bevel=.02); s.box(W2 + .35, 4.2, 1.0, .12, 1.3, .9, mat('window', '#7fb4bf', '#a9d3d8', 2, .4)); s.box(W2 + .33, 4.2, .92, .12, 1.45, .08, trimm)
    s.crate(-9.2, 2.2, 0, .8, .2); s.crate(-9.1, 3.2, 0, .7, .5); s.box(-8.6, 6, 0, 1.6, 2.6, 1.2, mat('skip', '#4f8297', '#7a5a48', 2, .4), bevel=.04)
    # sales lot: bays, bunting posts, sea wall
    line = mat('lotline', '#dfe9e6', '#b8c8c6', 6, .7)
    for i in range(5): xx = 8.9 + i * 2.95; s.quad([(xx, -6.6, .006), (xx + .1, -6.6, .006), (xx + .1, -.6, .006), (xx, -.6, .006)], line)
    pole = mat('pole', '#dbe6e4', '#b9cbca', 5)
    for xx, yy in ((8.6, -7.4), (15.0, -7.4), (21.4, -7.4), (8.6, 1.2), (21.4, 1.2), (15.0, 1.2)): s.cyl(xx, yy, 0, .05, 4.4, pole, n=6); s.cyl(xx, yy, 0, .16, .12, conc, n=8)
    s.box(20.9, 10.1, 0, 28, .4, .95, conc, skip='b'); s.box(20.9, 10.1, .95, 28, .55, .1, trimm); s.box(22.2, 1, 0, .4, 18, .95, conc, skip='b'); s.box(22.2, 1, .95, .55, 18, .1, trimm)
    for i in range(7): s.cyl(9.2 + i * 2, 9.4, 0, .07, .8, dark, n=6)
    s.cyl(-9.6, -11.8, 0, .1, 6.6, pole, n=8); s.beam((-9.6, -11.8, 6.5), (-7.6, -11.8, 6.9), .09, pole); s.box(-7.5, -11.8, 6.85, .7, .25, .1, dark)
    s.box(-15, 4, 0, 5, 7, 3.4, mat('shed', '#8fb3b4', '#7ba0a2', 2, .5, stripes=(0, .3, '#6a9092', .2))); s.box(-15, 4, 3.4, 5.4, 7.4, .2, dark); s.box(-21, 7, 0, 5, 6, 4.6, mat('shed2', '#a9bdb6', '#98aea8', 2)); s.box(-21, 7, 4.6, 5.3, 6.3, .2, dark)
    main = s.join('garage'); unwrap(main)
    # roller doors, one per bay, closed until you rent the bay
    sh = Set(); shut = mat('shutter', '#7fa9ad', '#6f999e', 3, .5, stripes=(2, .16, '#557d83', .22), stain=('#7d5c49', 1.4, .70)); doors = []
    for i in range(4):
        x = -W2 + BAY * (i + .5); sh.quad([(x - 1.65, .22, 0), (x + 1.65, .22, 0), (x + 1.65, .22, 3.22), (x - 1.65, .22, 3.22)], shut); sh.box(x, .18, .0, 3.3, .08, .1, dark); sh.box(x, .16, .5, .3, .05, .06, dark); d = sh.join(f'door{i}'); d.location = (0, 0, 0); doors.append(d)
    for d in doors: d.hide_render = True
    bake(main, 'garage', 2048, 220)
    for d in doors: d.hide_render = False
    for o in bpy.context.view_layer.objects: o.select_set(False)
    for d in doors: d.select_set(True)
    bpy.context.view_layer.objects.active = doors[0]
    j = doors[0]; bpy.ops.object.join(); unwrap(j); bake(j, 'doors', 512, 128)
    # split back into four by position
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.separate(type='LOOSE'); bpy.ops.object.mode_set(mode='OBJECT')
    groups = {}
    for o in [o for o in bpy.context.scene.objects if o.type == 'MESH' and o != main]:
        cx = sum(v.co.x for v in o.data.vertices) / len(o.data.vertices); groups.setdefault(int((cx + W2) // BAY), []).append(o)
    out = []
    for i, obs in sorted(groups.items()):
        with bpy.context.temp_override(active_object=obs[0], object=obs[0], selected_objects=obs, selected_editable_objects=obs): bpy.ops.object.join()
        obs[0].name = f'door{i}'; out.append(obs[0])
    export([main, *out], 'garage')

# ---------- where sellers live ----------
def ground(s, m, r=16): s.quad([(-r, -r, 0), (r, -r, 0), (r, r, 0), (-r, r, 0)], m)
def tree(s, x, y, h=3.2, c=('#4f8a6c', '#3c7259')):
    s.cyl(x, y, 0, .13, h * .5, mat('trunk', '#6f6a5e', '#5b584f', 6), n=6, r2=.09); lm = mat('leaf' + c[0], *c, 3, .6)
    for i in range(3): s.cyl(x + R.uniform(-.2, .2), y + R.uniform(-.2, .2), h * (.35 + i * .2), h * (.34 - i * .08), h * .3, lm, n=7, r2=h * (.16 - i * .05))
def street():
    fresh(sun=(.8, .35, -.5)); s = Set(); R.seed(3)
    grass = mat('grass', '#6f9a78', '#86a886', 1.6, .7, 8); drive = mat('drive', '#9caeb0', '#879b9e', 1.1, .5, 6, stain=('#5f7074', 1.3, .63)); asph = mat('asph', '#53646b', '#5f7178', 2, .6, 8)
    ground(s, grass, 18); s.quad([(-2.6, -9, .01), (2.6, -9, .01), (2.6, 5.4, .01), (-2.6, 5.4, .01)], drive); s.quad([(-18, -18, .012), (18, -18, .012), (18, -9, .012), (-18, -9, .012)], asph); s.box(-10.3, -9, 0, 15.4, .3, .1, drive); s.box(10.3, -9, 0, 15.4, .3, .1, drive)
    side = mat('siding', '#b9d2d3', '#a8c4c6', 3, .4, stripes=(2, .19, '#8fb0b3', .14)); roof = mat('shingle', '#4f6470', '#435863', 5, .6, stripes=(1, .3, '#3b4e58', .2)); trimw = mat('tw', '#eaf1ee', '#dbe5e2', 4); door = mat('gdoor', '#d9e4e2', '#cad8d6', 4, .4, stripes=(2, .56, '#9fb4b5', .08)); glass = mat('win', '#7fb0bd', '#a3cbd2', 1.5, .5)
    s.box(0, 9.2, 0, 6.2, 7.4, 3.0, side, skip='b'); s.box(0, 5.46, 0, 4.6, .1, 2.4, door); s.box(0, 5.44, 2.4, 5.0, .16, .18, trimw); s.box(9.0, 10.2, 0, 11.8, 7.0, 3.2, side, skip='b'); s.box(7.0, 6.66, 0, 1.0, .1, 2.1, mat('fdoor', '#2f7f86', '#2a737a', 4)); s.box(7.0, 6.2, 0, 1.8, 1.0, .18, drive)
    for x in (4.4, 9.8, 12.8): s.box(x, 6.64, 1.0, 1.5, .1, 1.2, glass); s.box(x, 6.62, .9, 1.7, .14, .1, trimw); s.box(x, 6.62, 2.2, 1.7, .14, .1, trimw); s.box(x, 6.6, 1.0, .06, .12, 1.2, trimw)
    for (x0, x1, y0, y1, z, h) in ((-3.5, 3.5, 5.0, 13.2, 3.0, 1.7), (3.0, 15.3, 6.2, 14.2, 3.2, 2.0)):
        m = (y0 + y1) / 2; s.mesh([Vector(p) for p in ((x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z), (x0, m, z + h), (x1, m, z + h))], [(0, 1, 5, 4), (2, 3, 4, 5), (3, 0, 4), (1, 2, 5), (0, 3, 2, 1)], roof)
    for i in range(9): s.box(-3.6 - i * 1.5, 6.4, 0, 1.44, .07, 1.7, mat('fence', '#a9b9ae', '#94a69c', 5, .5, stripes=(0, .19, '#7d9087', .1)))
    tree(s, -7.5, 1.5, 4.6); tree(s, -12, 4, 3.8); tree(s, 6.6, .5, 2.4); s.box(4.0, 5.6, 0, 1.8, .7, .8, mat('hedge', '#3f7a5c', '#4f8d6b', 5, .7), bevel=.06); s.box(-3.3, 4.3, 0, .6, .6, 1.05, mat('bin', '#2d6d73', '#286066', 4), bevel=.03)
    s.cyl(3.4, -8.2, 0, .05, 1.1, trimw, n=6); s.box(3.4, -8.25, 1.05, .24, .42, .22, mat('mail', '#c2504b', '#ad4643', 4), bevel=.03); s.box(-3.1, 3.2, 0, .5, .4, .4, mat('box', '#b5ab8d', '#a29a7f', 5), .3); s.box(-3.2, 2.5, 0, .4, .4, .35, mat('box', '#b5ab8d'), -.2); s.cyl(3.5, 2.4, .32, .32, .06, mat('rubber', '#22282b', '#353c3f', 9), 'Y', 12)
    for x, y, h in ((-14, 14, 4.4), (-7, 15, 5)): s.box(x, y, 0, 6, 5, h, mat(f'far{x}', '#9fbcc0', '#91b0b5', 2)); s.box(x, y, h, 6.6, 5.6, .4, roof)
    o = s.join('place'); unwrap(o); bake(o, 'street', 1024, 200); export([o], 'street')
def barn():
    fresh(sun=(.9, .1, .6), sky='#9ccad0'); s = Set(); R.seed(5)
    dirt = mat('dirt', '#93998a', '#7f887c', 1.0, .6, 8, stain=('#667067', .8, .6)); field = mat('field', '#8fa87f', '#a3b48a', 1.2, .7, 8); plank = mat('plank', '#5f7d80', '#73898a', 4, .8, 6, stripes=(0, .24, '#435e63', .1)); roof = mat('tin', '#93a9ab', '#8a6652', 1.4, .35, 6, stripes=(0, .3, '#728b8f', .2)); hay = mat('hay', '#c3b97a', '#aba369', 9, .8, 8); dark = mat('dk', '#22333a', '#1c2b31', 3)
    ground(s, field, 18); s.quad([(-6, -14, .01), (6.5, -14, .01), (5.5, 6, .01), (-5, 6, .01)], dirt)
    s.box(-4.1, 8, 0, 3.8, 6, 3.6, plank, skip='b'); s.box(4.1, 8, 0, 3.8, 6, 3.6, plank, skip='b'); s.box(0, 11, 0, 4.6, .2, 5.4, dark); s.box(0, 5.02, 3.4, 4.6, .16, 1.9, plank); s.box(-2.3, 8, 0, .1, 6, 5, plank); s.box(2.3, 8, 0, .1, 6, 5, plank)
    s.mesh([Vector(p) for p in ((-6, 5, 3.6), (6, 5, 3.6), (0, 5, 6.6))], [(0, 1, 2)], plank); s.quad([(-6.5, 4.6, 3.35), (0, 4.6, 6.7), (0, 11.6, 6.7), (-6.5, 11.6, 3.35)], roof); s.quad([(0, 4.6, 6.7), (6.5, 4.6, 3.35), (6.5, 11.6, 3.35), (0, 11.6, 6.7)], roof)
    s.box(-3.3, 4.75, 0, 2.2, .12, 3.3, plank, .12); s.box(3.35, 4.7, 0, 2.2, .12, 3.3, plank, -.15); [s.beam((x - .95, 4.6, .3), (x + .95, 4.62, 3.0), .12, mat('tw', '#c9d6d2')) for x in (-3.3, 3.35)]
    for (x, y, z, rz) in ((1.4, 7.6, 0, .1), (-1.3, 8.2, 0, -.1), (1.2, 7.8, .5, 0), (-3.9, 2.8, 0, .4), (-4.6, 3.4, 0, .2), (-4.2, 3.0, .5, .3), (5.0, 2.6, 0, -.3)): s.box(x, y, z, 1.1, .55, .5, hay, rz, bevel=.03)
    for i in range(8):
        for q in (-1, 1): s.box(q * (8.2), -11 + i * 2.4, 0, .12, .12, 1.15, mat('post', '#87948b', '#75837b', 5)); s.box(q * 8.2, -9.8 + i * 2.4, .4, .05, 2.4, .1, mat('post', '#87948b')); s.box(q * 8.2, -9.8 + i * 2.4, .85, .05, 2.4, .1, mat('post', '#87948b'))
    s.drum(4.9, 4.1, 0, '#4f8297'); s.tires(-5.6, 4.6, 2, .42); s.cyl(-10.5, 11, 0, 1.7, 7.5, mat('silo', '#b6c8c9', '#a4b9bb', 2, .5, stripes=(2, .9, '#8ea6a9', .06)), n=14); s.cyl(-10.5, 11, 7.5, 1.75, 1.2, roof, n=14, r2=.3); tree(s, 10.5, 6, 5.2); tree(s, 12.5, 1, 4.2); tree(s, -12, 2, 4)
    o = s.join('place'); unwrap(o); bake(o, 'barn', 1024, 200); export([o], 'barn')
def lot():
    fresh(sun=(.85, -.25, .4), sky='#93c0d2'); s = Set(); R.seed(9)
    grav = mat('gravel', '#8b9a9c', '#74868a', 3.2, .7, 9, stain=('#58696e', .9, .62)); fence = mat('chain', '#8fa5a9', '#7f979c', 8, .4, checker=('#4f676e', 9)); cabin = mat('porta', '#cfdcd6', '#bccbc6', 3, .5, stripes=(0, .4, '#a6bab6', .1)); dark = mat('dk', '#2b3c44', '#354850', 4); glass = mat('win', '#6fa7b6', '#9acad2', 1.5, .5)
    ground(s, grav, 18); s.box(3.6, 7.0, .3, 6.4, 2.6, 2.6, cabin, bevel=.03); s.box(3.6, 7.0, 2.9, 6.6, 2.8, .14, dark); s.box(1.5, 5.66, .35, .95, .06, 2.05, mat('fd', '#a8413d', '#963a37', 4)); s.box(1.5, 5.2, 0, 1.3, .9, .3, dark); s.box(4.6, 5.66, 1.2, 2.4, .06, 1.1, glass); s.box(4.6, 5.64, 1.72, 2.4, .08, .05, dark); s.box(3.6, 5.7, 3.04, 3.8, .12, .8, mat('board', '#2f7f7d', '#2a7371', 4))
    for i in range(14): s.box(-13 + i * 2, 9.4, 0, .07, .07, 2.4, dark); s.box(-12 + i * 2, 9.4, .1, 1.94, .02, 2.2, fence)
    for i in range(9): s.box(-9.2, -8 + i * 2, 0, .07, .07, 2.4, dark); s.box(-9.2, -7 + i * 2, .1, .02, 1.94, 2.2, fence)
    # crushed cars, stacked
    for (x, y, n, rz) in ((-6.4, 6.9, 3, .1), (-3.0, 7.3, 2, -.08), (-7.0, 2.9, 2, 1.5)):
        z = 0
        for k in range(n):
            c = R.choice(['#5b8a96', '#93a7a2', '#7a5347', '#4d6d7d', '#a89f76']); m = mat('wreck' + c, c, '#7b5140', 1.6, .5, 6); s.box(x + R.uniform(-.15, .15), y, z + .06, 3.6, 1.6, .5, m, rz + R.uniform(-.05, .05), bevel=.08); s.box(x - .2, y, z + .56, 1.9, 1.45, .3, m, rz + R.uniform(-.06, .06), bevel=.08, taper=.86); [s.box(x + a * math.cos(rz), y + a * math.sin(rz) - .78 * math.cos(rz), z + .02, .5, .1, .3, dark, rz) for a in (-1.1, 1.1)]; z += .9
    s.tires(-1.0, 6.2, 6); s.tires(-.3, 6.5, 4); s.tires(7.6, 5.4, 5); s.drum(-4.3, 5.4); s.drum(7.4, 4.3, 0, '#5a8a62'); s.crate(-4.8, 4.4, 0, .7, .3)
    for x in (-8, 8): s.cyl(x, -6, 0, .06, 4.6, mat('pole', '#dbe6e4'), n=6)
    s.cyl(7.9, 8.2, 0, .1, 7, mat('pole', '#dbe6e4'), n=8); s.box(7.9, 8.2, 7, 1.1, .3, .16, dark); s.box(-13, 14, 0, 8, 5, 5.5, mat('far', '#a3bfc3', '#94b3b8', 2)); s.box(9, 15, 0, 12, 5, 7, mat('far2', '#96b4ba', '#8aaab1', 2, .5, stripes=(0, .8, '#7f9fa6', .1)))
    o = s.join('place'); unwrap(o); bake(o, 'lot', 1024, 200); export([o], 'lot')

# ---------- people ----------
def people():
    """One jointed figure. The game recolors it per character, swaps hair, and draws the face."""
    fresh(); parts = []
    def part(name, origin, build, m):
        s = Set(); build(s); o = s.join(name); o.data.transform(Matrix.Translation(-Vector(origin))); o.location = origin; o.data.materials.clear(); o.data.materials.append(bpy.data.materials.get(m) or bpy.data.materials.new(m)); [setattr(p, 'material_index', 0) for p in o.data.polygons]; parts.append(o); return o
    x = mat('x', '#ffffff')
    part('hips', (0, 0, .92), lambda s: s.box(0, 0, .84, .34, .22, .20, x, bevel=.03), 'legs')
    part('torso', (0, 0, 1.0), lambda s: (s.box(0, 0, 1.0, .34, .22, .30, x, bevel=.03), s.box(0, 0, 1.24, .42, .25, .24, x, bevel=.045)), 'top')
    part('head', (0, 0, 1.48), lambda s: (s.box(0, 0, 1.46, .11, .11, .10, x), s.box(0, -.01, 1.53, .215, .235, .265, x, bevel=.035), s.box(0, -.135, 1.63, .04, .05, .06, x, bevel=.01)), 'skin')
    hz = 1.53
    part('hair_short', (0, 0, 1.48), lambda s: (s.box(0, .01, hz + .20, .235, .25, .085, x, bevel=.025), s.box(0, .09, hz + .07, .235, .09, .16, x, bevel=.02)), 'hair')
    part('hair_bun', (0, 0, 1.48), lambda s: (s.box(0, .01, hz + .19, .24, .255, .095, x, bevel=.025), s.box(0, .085, hz - .02, .24, .10, .26, x, bevel=.02), s.box(0, .15, hz + .22, .12, .12, .12, x, bevel=.03)), 'hair')
    part('hair_slick', (0, 0, 1.48), lambda s: (s.box(0, .025, hz + .21, .225, .25, .07, x, bevel=.03, taper=.85), s.box(0, .11, hz + .04, .225, .06, .19, x, bevel=.02)), 'hair')
    part('hair_cap', (0, 0, 1.48), lambda s: (s.box(0, .005, hz + .185, .24, .255, .10, x, bevel=.03), s.box(0, -.18, hz + .185, .20, .14, .02, x, bevel=.005)), 'cap')
    for q, sd in ((-1, 'L'), (1, 'R')):
        part('armU' + sd, (q * .245, 0, 1.43), lambda s: s.box(q * .255, 0, 1.13, .10, .12, .33, x, bevel=.02), 'top'); part('armL' + sd, (q * .255, 0, 1.15), lambda s: (s.box(q * .255, 0, .90, .085, .10, .26, x, bevel=.018), s.box(q * .255, 0, .80, .08, .09, .11, x, bevel=.02)), 'skin')
        part('legU' + sd, (q * .09, 0, .88), lambda s: s.box(q * .09, 0, .46, .14, .16, .42, x, bevel=.02), 'legs'); part('legL' + sd, (q * .09, 0, .47), lambda s: (s.box(q * .09, 0, .08, .125, .14, .40, x, bevel=.02), s.box(q * .09, -.035, 0, .13, .26, .09, x, bevel=.02)), 'legs')
    part('bag', (0, 0, 1.0), lambda s: (s.box(.30, .02, .84, .10, .30, .26, x, bevel=.03), s.beam((.27, .02, 1.08), (-.10, 0, 1.47), .03, x)), 'bag')
    for o in parts:
        if not o.data.uv_layers: o.data.uv_layers.new()
        o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, 'person.glb'), export_format='GLB', use_selection=True, export_animations=False)

which = [a for a in args if a in ('garage', 'street', 'barn', 'lot', 'people')] or ['garage', 'street', 'barn', 'lot', 'people']
for w in which: globals()[w](); print('DONE', w)
