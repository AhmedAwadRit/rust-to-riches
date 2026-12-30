"""Pictures for checking. Workbench for clay, wire and zebra (fast), Cycles for the real look."""
import bpy, math, os, time
from mathutils import Vector
OUT = os.environ.get('CAR_SHOTS') or os.path.join(os.environ.get('TEMP', '/tmp'), os.environ.get('CAR', 'pico') + '_shots')          # where the pictures go
VIEWS = {                              # camera, look at, lens (mm) or ortho width as negative
    'front': ((0, 8, .75), (0, 0, .70), -2.3), 'rear': ((0, -8, .75), (0, 0, .70), -2.3), 'right': ((8, .06, .72), (0, .06, .72), -4.0), 'left': ((-8, .06, .72), (0, .06, .72), -4.0),
    'top': ((0, .06, 8), (0, .061, 0), -4.0), 'under': ((0, .06, -8), (0, .061, 0), -4.0),
    'q_front': ((2.6, 3.9, 1.55), (0, .15, .62), 50), 'q_rear': ((2.6, -3.9, 1.6), (0, -.15, .62), 50), 'q_front_l': ((-2.6, 3.9, 1.2), (0, .15, .62), 50), 'q_low': ((-2.2, 3.4, .45), (0, .3, .6), 40),
    'eye': ((-.34, -.17, 1.13), (-.20, 1.0, .86), 20), 'bay': ((-.1, 2.35, 1.75), (0, 1.25, .60), 32), 'nose': ((.55, 2.9, .85), (.25, 1.6, .6), 45), 'tailc': ((.9, -2.7, .95), (.35, -1.6, .7), 45), 'sidec': ((2.0, .9, 1.1), (.7, .4, .75), 40),
}
def cam(v, fov=None):
    s = bpy.context.scene; p, t, l = VIEWS[v] if isinstance(v, str) else v; c = s.camera
    if not c: c = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); s.collection.objects.link(c); s.camera = c
    c.location = p; d = Vector(t) - Vector(p); c.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler() if abs(d.normalized().z) < .999 else (0 if d.z < 0 else math.pi, 0, 0)
    if d.normalized().z > .999: c.rotation_euler = (math.pi, 0, 0)
    c.data.type = 'ORTHO' if l < 0 else 'PERSP'; c.data.clip_start = .01
    if l < 0: c.data.ortho_scale = -l
    else: c.data.lens = l
def size(w, h): r = bpy.context.scene.render; r.resolution_x, r.resolution_y, r.resolution_percentage = w, h, 100
def bench(v, name, mode='clay', w=1280, h=800):
    s = bpy.context.scene; s.render.engine = 'BLENDER_WORKBENCH'; sh = s.display.shading; size(w, h); cam(v); s.display.render_aa = '16'
    sh.show_backface_culling = True; sh.show_cavity = mode != 'zebra'; sh.cavity_type = 'BOTH'; sh.show_shadows = False; sh.color_type = 'SINGLE'; sh.single_color = (.62, .62, .62); sh.show_object_outline = False
    if mode == 'zebra': sh.light = 'MATCAP'; sh.studio_light = 'check_reflection_horizontal.exr' if 'check_reflection_horizontal.exr' in [x.name for x in bpy.context.preferences.studio_lights] else sh.studio_light
    elif mode == 'mat': sh.light = 'STUDIO'; sh.color_type = 'MATERIAL'
    elif mode == 'rnd': sh.light = 'STUDIO'; sh.color_type = 'RANDOM'
    else: sh.light = 'STUDIO'
    s.render.filepath = f'{OUT}/{name}.png'; bpy.ops.render.render(write_still=True)
def wire(v, name, w=1600, h=1000):
    s = bpy.context.scene; tmp = []; m = bpy.data.materials.get('_wire') or bpy.data.materials.new('_wire'); m.diffuse_color = (.02, .02, .02, 1)
    for o in [o for o in s.objects if o.type == 'MESH' and not o.hide_render]:
        c = o.copy(); c.data = o.data; s.collection.objects.link(c); q = c.modifiers.new('w', 'WIREFRAME'); q.thickness = .0022; q.use_even_offset = False; q.offset = 1; tmp.append(c); c.color = (0, 0, 0, 1); o.color = (.75, .75, .75, 1)
    s.render.engine = 'BLENDER_WORKBENCH'; sh = s.display.shading; size(w, h); cam(v); sh.light = 'STUDIO'; sh.color_type = 'OBJECT'; sh.show_backface_culling = True; sh.show_cavity = False
    s.render.filepath = f'{OUT}/{name}.png'; bpy.ops.render.render(write_still=True)
    for c in tmp: bpy.data.objects.remove(c)
def studio():
    s = bpy.context.scene; w = s.world or bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True; n = w.node_tree; n.nodes.clear(); L = n.links
    o = n.nodes.new('ShaderNodeOutputWorld'); b = n.nodes.new('ShaderNodeBackground'); r = n.nodes.new('ShaderNodeValToRGB'); g = n.nodes.new('ShaderNodeSeparateXYZ'); t = n.nodes.new('ShaderNodeTexCoord')
    L.new(t.outputs['Generated'], g.inputs[0]); m = n.nodes.new('ShaderNodeMapRange'); m.inputs[1].default_value = -1; m.inputs[2].default_value = 1; L.new(g.outputs[2], m.inputs[0]); L.new(m.outputs[0], r.inputs[0]); L.new(r.outputs[0], b.inputs[0]); L.new(b.outputs[0], o.inputs[0])
    e = r.color_ramp.elements; e[0].position = .0; e[0].color = (.10, .10, .11, 1); e[1].position = 1; e[1].color = (.62, .72, .85, 1)
    for p, c in ((.485, (.16, .16, .165, 1)), (.51, (.75, .76, .76, 1)), (.60, (.60, .67, .74, 1))): x = e.new(p); x.color = c
    b.inputs[1].default_value = .75
    if 'sun' not in bpy.data.objects:
        l = bpy.data.lights.new('sun', 'SUN'); l.energy = 2.6; l.angle = .06; o = bpy.data.objects.new('sun', l); o.rotation_euler = (.75, .35, .5); s.collection.objects.link(o)
        for i, (x, y) in enumerate(((3.2, 0), (-3.2, 0))):
            l = bpy.data.lights.new('soft%d' % i, 'AREA'); l.energy = 90; l.shape = 'RECTANGLE'; l.size = 5; l.size_y = 1.2; o = bpy.data.objects.new('soft%d' % i, l); o.location = (x, y, 3.2); o.rotation_euler = Vector((x, y, 2.4)).to_track_quat('Z', 'Y').to_euler(); s.collection.objects.link(o)
        me = bpy.data.meshes.new('ground'); me.from_pydata([(-12, -12, 0), (12, -12, 0), (12, 12, 0), (-12, 12, 0)], [], [(0, 1, 2, 3)]); g = bpy.data.objects.new('ground', me); m = bpy.data.materials.new('_ground'); m.use_nodes = True
        q = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'); q.inputs['Base Color'].default_value = (.22, .22, .22, 1); q.inputs['Roughness'].default_value = .8; me.materials.append(m); s.collection.objects.link(g)
def cycles(v, name, w=1280, h=800, spp=48):
    s = bpy.context.scene; studio(); s.render.engine = 'CYCLES'; s.cycles.samples = spp; s.cycles.use_denoising = True; s.cycles.max_bounces = 8; s.cycles.transparent_max_bounces = 16; size(w, h); cam(v); s.view_settings.view_transform = 'AgX'
    g = bpy.data.objects['ground']; g.hide_render = VIEWS[v][0][2] < 0 if isinstance(v, str) else v[0][2] < 0
    s.render.filepath = f'{OUT}/{name}.png'; t = time.time(); bpy.ops.render.render(write_still=True); print('cycles', name, round(time.time() - t, 1))
