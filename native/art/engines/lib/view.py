"""Preview pictures of cached parts: neutral studio, Cycles on the CPU."""
import bpy, math, numpy as np
from mathutils import Vector


def studio(res=(960, 720), bg=.32, samples=32):
    s = bpy.context.scene
    s.render.engine = 'CYCLES'        # Eevee crashes in background mode on this machine's driver
    s.cycles.device = 'CPU'; s.cycles.samples = samples; s.cycles.use_adaptive_sampling = True; s.cycles.adaptive_threshold = .04
    s.cycles.use_denoising = True; s.cycles.max_bounces = 5; s.cycles.diffuse_bounces = 3; s.cycles.glossy_bounces = 4
    s.cycles.caustics_reflective = s.cycles.caustics_refractive = False
    s.render.use_persistent_data = True
    s.render.resolution_x, s.render.resolution_y = res
    s.view_settings.view_transform = 'AgX'
    s.view_settings.look = 'AgX - Medium High Contrast'
    w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True
    nt = w.node_tree; nt.nodes.clear()
    o = nt.nodes.new('ShaderNodeOutputWorld'); b = nt.nodes.new('ShaderNodeBackground'); g = nt.nodes.new('ShaderNodeValToRGB')
    t = nt.nodes.new('ShaderNodeTexCoord'); x = nt.nodes.new('ShaderNodeSeparateXYZ'); m = nt.nodes.new('ShaderNodeMapRange')
    m.inputs[1].default_value = -1
    nt.links.new(t.outputs['Generated'], x.inputs[0]); nt.links.new(x.outputs['Z'], m.inputs[0]); nt.links.new(m.outputs[0], g.inputs[0])
    g.color_ramp.elements[0].color = (.10, .10, .11, 1); g.color_ramp.elements[1].color = (.95, 1.0, 1.08, 1)
    e = g.color_ramp.elements.new(.5); e.color = (.34, .35, .37, 1)
    nt.links.new(g.outputs[0], b.inputs[0]); nt.links.new(b.outputs[0], o.inputs[0]); b.inputs[1].default_value = bg * 2


def quick(res):
    """Workbench: flat colors with shadow in the corners, seconds instead of minutes."""
    s = bpy.context.scene
    s.render.engine = 'BLENDER_WORKBENCH'
    s.render.resolution_x, s.render.resolution_y = res
    d = s.display
    d.shading.light = 'STUDIO'; d.shading.color_type = 'MATERIAL'; d.shading.show_cavity = True; d.shading.cavity_type = 'BOTH'; d.shading.show_shadows = False
    d.render_aa = '8'
    s.view_settings.view_transform = 'Standard'
    s.world = s.world or bpy.data.worlds.new('w'); s.world.color = (.05, .055, .06)


def lights(c, R):
    for d, e, col, sz in (((.9, 1.2, 1.5), 60, (1, .93, .84), .9), ((-1.6, .6, .7), 26, (.8, .9, 1), 1.2), ((.4, -1.7, 1.0), 40, (.88, .94, 1), .8), ((0, .3, 2.2), 22, (1, 1, 1), 1.4), ((.6, 1.5, -.6), 8, (1, .9, .8), 1.5)):
        l = bpy.data.lights.new('a', 'AREA'); l.energy = e * R * R * 2.2; l.size = sz * R * 1.5; l.color = col
        o = bpy.data.objects.new('a', l); bpy.context.scene.collection.objects.link(o)
        o.location = Vector(c) + Vector(d) * R * 1.6
        o.rotation_euler = (Vector(c) - o.location).to_track_quat('-Z', 'Y').to_euler()


VIEWS = {'front': (0, 1, .12), 'rear': (0, -1, .12), 'timing': (1, .05, .1), 'flywheel': (-1, .05, .1), 'top': (0, .02, 1), 'bottom': (0, .05, -1),
         'q1': (.75, .8, .5), 'q2': (-.75, .8, .5), 'q3': (.75, -.8, .5), 'q4': (-.75, -.8, .5), 'low1': (.7, .8, -.5), 'low2': (-.7, -.8, -.5)}


def bounds(obs):
    lo, hi = np.full(3, 1e9), np.full(3, -1e9)
    for o in obs:
        if o.type != 'MESH':
            continue
        for c in o.bound_box:
            w = o.matrix_world @ Vector(c)
            lo, hi = np.minimum(lo, w), np.maximum(hi, w)
    return lo, hi


def shot(path, view, c, R, lens=70, ortho=False, fit=1.0):
    s = bpy.context.scene
    d = Vector(VIEWS[view] if isinstance(view, str) else view).normalized()
    cam = bpy.data.cameras.new('c'); o = bpy.data.objects.new('c', cam); s.collection.objects.link(o)
    cam.lens = lens; cam.clip_start = .005
    asp = s.render.resolution_y / s.render.resolution_x
    dist = R / math.tan(math.atan(18 / lens) * min(1, asp)) * fit
    o.location = Vector(c) + d * dist
    up = 'Y'
    o.rotation_euler = (Vector(c) - o.location).to_track_quat('-Z', up).to_euler()
    s.camera = o
    bpy.context.view_layer.update()
    s.render.filepath = path
    bpy.ops.render.render(write_still=True)
    bpy.data.objects.remove(o)
    print('saved', path, flush=True)
