"""Bakes how much sky every painted spot sees, into the atlas: once with everything shut, once with everything open. Cycles on the processor."""
import bpy, os, numpy as np
from which import NAME
SIZE = 1024                                                                      # shade is soft: half the size of the atlas is plenty
def shade(s, pose, out, samples=32):
    sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = samples; sc.cycles.use_denoising = False; sc.world = sc.world or bpy.data.worlds.new('w'); sc.world.light_settings.distance = .60
    b = sc.render.bake; b.margin = 8; b.use_clear = False; b.target = 'IMAGE_TEXTURES'; hid = []
    for n, o in s.o.items():
        if o.type == 'MESH' and (n.startswith(('col_', 'glass_', 'bolt_', 'needle_', 'light_warn')) or any(m.name.startswith(('glass_', 'lens_')) for m in o.data.materials)): hid.append((o, o.hide_render)); o.hide_render = True
    objs = [o for n, o in s.o.items() if o.type == 'MESH' and 'UV2' in o.data.uv_layers]; dummy = bpy.data.images.new('none', 8, 8); im = bpy.data.images.new('shade', SIZE, SIZE, float_buffer=True); nodes = []
    for m in {m for o in objs for m in o.data.materials}: t = m.node_tree.nodes.new('ShaderNodeTexImage'); t.image = im if m.name in ('paint_body', 'paint_under') else dummy; m.node_tree.nodes.active = t; nodes.append((m, t))
    keep = [(o, o.data.uv_layers.active_index) for o in objs]
    for o in objs: o.data.uv_layers.active = o.data.uv_layers['UV2']; o.data.uv_layers['UV2'].active_render = True
    for name, p in (('shut', (0, 0, 0)), ('open', (60, 66, 80))):
        pose(s, *p); im.pixels.foreach_set(np.ones(SIZE * SIZE * 4, np.float32)); [x.select_set(False) for x in sc.objects]; [o.select_set(True) for o in objs]; bpy.context.view_layer.objects.active = objs[0]; bpy.ops.object.bake(type='AO'); a = np.empty(SIZE * SIZE * 4, np.float32); im.pixels.foreach_get(a); a = a.reshape(SIZE, SIZE, 4)[..., 0]
        np.save(os.path.join(out, f'{NAME}_shade_{name}.npy'), (np.clip(a, 0, 1) * 255).astype(np.uint8)); print('shade', name, 'mean', a.mean().round(3), flush=True)
    pose(s)
    for m, t in nodes: m.node_tree.nodes.remove(t)
    for o, i in keep: o.data.uv_layers.active_index = i; o.data.uv_layers['UV1'].active_render = True
    for o, h in hid: o.hide_render = h
