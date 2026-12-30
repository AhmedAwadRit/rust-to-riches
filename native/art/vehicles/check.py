"""Finds faces seen from behind, by shooting rays from many places. Prints object, material and how often."""
import bpy, math, numpy as np
from mathutils import Vector
from collections import Counter
def backfaces(views=None, n=130, hide=(), top=25):
    dg = bpy.context.evaluated_depsgraph_get(); sc = bpy.context.scene; C = Counter(); T = Counter()
    views = views or [((math.cos(a) * 5 * math.cos(e), math.sin(a) * 5 * math.cos(e), .7 + 5 * math.sin(e)), (0, 0, .7), 1.9) for a in np.arange(10) * math.pi / 5 + .2 for e in (.15, .75, -.55)]
    for p, t, w in views:
        p, t = Vector(p), Vector(t); d = (t - p).normalized(); r = d.cross(Vector((0, 0, 1))).normalized(); u = r.cross(d)
        for i in range(n):
            for j in range(n):
                x, y = (i / (n - 1) - .5) * 2 * w, (j / (n - 1) - .5) * 2 * w; o = p + r * x + u * y; k = 0
                while k < 6:
                    ok, loc, nrm, idx, ob, _ = sc.ray_cast(dg, o, d)
                    if not ok: break
                    m = ob.data.materials[ob.data.polygons[idx].material_index].name if ob.type == 'MESH' and ob.data.materials else ''
                    T[(ob.name, m)] += 1; back = ob.data.polygons[idx].normal @ (ob.matrix_world.inverted().to_3x3() @ d) > 0
                    if back: C[(ob.name, m)] += 1
                    if back or m.startswith(('glass', 'lens', 'bulb')): o = loc + d * 1e-4; k += 1; continue
                    break
    for k, v in C.most_common(top): print(f'  back {v:5d} of {T[k]:6d}  {k[0]} / {k[1]}')
