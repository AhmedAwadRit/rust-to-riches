"""Builds every car as a low-poly GLB with separate panels, plus a baked AO map in the paint atlas.

Run:  blender --background --factory-startup --python tools/blender/build_cars.py -- [ids...] [--preview DIR]

Car space: x forward, y left, z up, metres. The glTF exporter turns that into three.js (x, z, -y).
The paint atlas is 256 x 384 at 48 texels per metre, laid out by projection, so one texel is
the same size everywhere on the body. The game paints rust into this atlas.
"""
import bpy, bmesh, json, math, os, sys
import numpy as np
from mathutils import Vector, Matrix

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
OUT = os.path.join(ROOT, 'art', 'models')
ATLAS_W, ATLAS_H, DENSITY, PAD = 256, 384, 48.0, 3

MATS = {  # name: (color, metallic, roughness)
    'paint': ((.8, .8, .8), 0, .35), 'inner': ((.10, .11, .12), 0, .9), 'glass': ((.12, .2, .22), 0, .1),
    'trim': ((.055, .06, .065), 0, .7), 'chrome': ((.75, .78, .8), 1, .25), 'lamp': ((.95, .95, .85), 0, .2),
    'tail': ((.6, .04, .04), 0, .3), 'signal': ((.95, .42, .05), 0, .3), 'tire': ((.035, .035, .04), 0, .95),
    'rim': ((.66, .69, .70), .35, .45), 'cabin': ((.13, .13, .14), 0, .95), 'seat': ((.3, .27, .24), 0, .95),
    'under': ((.09, .09, .095), 0, .95), 'block': ((.32, .34, .35), .4, .6), 'cover': ((.55, .12, .1), .1, .5),
    'plastic': ((.06, .06, .065), 0, .6), 'brass': ((.6, .45, .2), .7, .4), 'battery': ((.09, .12, .3), 0, .6),
    'plate': ((.85, .85, .78), 0, .6), 'rotor': ((.45, .43, .42), .8, .45), 'hose': ((.03, .03, .03), 0, .8),
    'coolant': ((.2, .65, .3), 0, .3), 'canvas': ((.12, .11, .10), 0, .95),
}

def smooth(t):
    t = max(0.0, min(1.0, t)); return t * t * (3 - 2 * t)
def poly(points, x):
    pts = sorted(points)
    if x <= pts[0][0]: return pts[0][1]
    for (a, za), (b, zb) in zip(pts, pts[1:]):
        if x <= b: return za + (zb - za) * (x - a) / (b - a)
    return pts[-1][1]

CARS = {
    'pico': dict(xF=1.64, xR=-1.72, axF=1.12, axR=-1.10, r=.265, W=1.52, sill=.21, top=[(-1.72, .80), (-1.6, .86), (.62, .87), (1.45, .79), (1.64, .70)],
                 A0=.62, A1=.14, C1=-1.36, C0=-1.62, roof=1.40, splits=[-.44], doors=['F'], hood=(.68, 1.52), trunk=None, lamps='rect', rim='steel', bumper='trim',
                 grille=(.62, .10), seats=2, tuck=.12),
    'loaf': dict(xF=1.56, xR=-1.74, axF=1.02, axR=-1.02, r=.25, W=1.46, sill=.24, top=[(-1.74, .96), (1.12, .96), (1.34, .92), (1.50, .82), (1.56, .74)],
                 A0=1.20, A1=.86, C1=-1.60, C0=-1.70, roof=1.84, splits=[.30, -.62], doors=['F'], panels=[1, 2], hood=(1.22, 1.50), trunk=None, lamps='round', rim='steel', bumper='trim',
                 grille=(.0, .0), seats=1, tuck=.08, engineX=1.0, engineS=.62),
    'wagon': dict(xF=2.30, xR=-2.42, axF=1.42, axR=-1.24, r=.31, W=1.72, sill=.25, top=[(-2.42, .84), (-2.34, .92), (.78, .93), (2.12, .87), (2.30, .82)],
                  A0=.78, A1=.30, C1=-2.02, C0=-2.32, roof=1.46, splits=[-.20, -1.10], doors=['F', 'R'], hood=(.86, 2.18), trunk=None, lamps='rect', rim='alloy', bumper='trim',
                  grille=(.62, .16), seats=2, tuck=.07, rails=True, stripe=True),
    'sedan': dict(xF=2.10, xR=-2.22, axF=1.35, axR=-1.22, r=.30, W=1.66, sill=.23, top=[(-2.22, .84), (-2.12, .90), (-1.4, .90), (.66, .89), (1.95, .80), (2.10, .74)],
                  A0=.66, A1=.14, C1=-1.14, C0=-1.45, roof=1.38, splits=[-.24, -1.02], doors=['F', 'R'], hood=(.74, 1.98), trunk=(-2.12, -1.50), lamps='twin', rim='alloy', bumper='trim',
                  grille=(.22, .15), seats=2, tuck=.10, seatX=.80),
    'sprint': dict(xF=2.10, xR=-2.12, axF=1.30, axR=-1.16, r=.30, W=1.68, sill=.19, top=[(-2.12, .82), (-2.02, .87), (-1.5, .86), (.60, .83), (1.90, .70), (2.10, .60)],
                   A0=.60, A1=.0, C1=-.70, C0=-1.52, roof=1.23, splits=[-.56], doors=['F'], hood=(.68, 1.96), trunk=(-2.02, -1.60), lamps='slim', rim='sport', bumper='paint',
                   grille=(.0, .0), seats=2, tuck=.13, seatX=.70, spoiler=True),
    'brute': dict(xF=2.46, xR=-2.40, axF=1.56, axR=-1.26, r=.345, W=1.90, sill=.24, top=[(-2.40, .86), (-2.30, .94), (-1.4, .96), (-.9, .97), (.52, .93), (2.36, .90), (2.46, .84)],
                  A0=.52, A1=-.04, C1=-.78, C0=-1.48, roof=1.30, splits=[-.62], doors=['F'], hood=(.60, 2.34), trunk=(-2.30, -1.54), lamps='quad', rim='rally', bumper='chrome',
                  grille=(1.40, .18), seats=2, tuck=.08, seatX=.70, scoop=True, engineS=1.15),
    'hauler': dict(xF=2.26, xR=-2.64, axF=1.50, axR=-1.62, r=.37, W=1.94, sill=.42, top=[(-2.64, 1.06), (.72, 1.08), (2.12, 1.05), (2.26, .98)],
                   A0=.70, A1=.36, C1=-.52, C0=-.64, roof=1.72, splits=[-.50], doors=['F'], hood=(.80, 2.14), trunk=None, bed=(-2.56, -.76), lamps='rect', rim='steel', bumper='chrome',
                   grille=(1.20, .20), seats=1, tuck=.04, engineS=1.15),
    'cuneo': dict(xF=2.14, xR=-2.06, axF=1.28, axR=-1.26, r=.325, W=1.94, sill=.15, top=[(-2.06, .84), (-1.96, .88), (-.9, .87), (.9, .80), (1.36, .77), (1.72, .62), (2.14, .38)],
                  A0=.96, A1=-.06, C1=-.70, C0=-1.02, roof=1.11, splits=[-.34], doors=['F'], hood=(1.02, 1.98), trunk=(-1.96, -1.10), lamps='popup', rim='sport', bumper='paint',
                  grille=(.0, .0), seats=1, tuck=.16, engineX=-1.45, engineS=.95, mid=True, wing=True),
    # Rear engine, so the lid with the slats in it is the interesting one.
    'nonna': dict(xF=1.52, xR=-1.52, axF=.98, axR=-.98, r=.255, W=1.38, sill=.20, top=[(-1.52, .62), (-1.44, .74), (-1.02, .89), (.62, .89), (1.05, .84), (1.38, .73), (1.52, .60)],
                  A0=.62, A1=.24, C1=-.66, C0=-1.00, roof=1.35, splits=[-.36], doors=['F'], hood=(.68, 1.38), trunk=(-1.44, -1.04), lamps='round', rim='steel', bumper='chrome',
                  grille=(.0, .0), seats=1, tuck=.16, engineX=-1.20, engineS=.5, mid=True, tails='round', slats=(-1.12, 4, .075)),
    'magpie': dict(xF=1.86, xR=-1.80, axF=1.16, axR=-1.06, r=.28, W=1.52, sill=.19, top=[(-1.80, .66), (-1.70, .78), (-.9, .84), (.34, .84), (1.3, .77), (1.70, .69), (1.86, .56)],
                   A0=.32, A1=-.02, C1=-.66, C0=-.98, roof=1.20, splits=[-.56], doors=['F'], panels=[1], hood=(.40, 1.68), trunk=(-1.70, -1.06), lamps='round', rim='wire', bumper='chrome',
                   grille=(.56, .09), seats=1, tuck=.12, seatX=.60, soft=True, tails='round'),
    'quarry': dict(xF=2.06, xR=-2.12, axF=1.32, axR=-1.24, r=.38, W=1.78, sill=.44, top=[(-2.12, 1.10), (.76, 1.11), (1.94, 1.09), (2.06, 1.03)],
                   A0=.76, A1=.56, C1=-1.98, C0=-2.06, roof=1.80, splits=[-.18, -1.04], doors=['F', 'R'], hood=(.84, 1.96), trunk=None, lamps='round', rim='steel', bumper='trim',
                   grille=(.86, .17), seats=2, tuck=.03, rack=True, spare=True),
    'kanzler': dict(xF=2.40, xR=-2.44, axF=1.54, axR=-1.40, r=.325, W=1.84, sill=.23, top=[(-2.44, .84), (-2.34, .92), (-1.7, .94), (.74, .93), (2.26, .88), (2.40, .82)],
                    A0=.74, A1=.18, C1=-1.40, C0=-1.76, roof=1.43, splits=[-.28, -1.18], doors=['F', 'R'], hood=(.82, 2.28), trunk=(-2.34, -1.82), lamps='rect', rim='alloy', bumper='chrome',
                    grille=(.46, .19), seats=2, tuck=.06, crest=True, engineS=1.15),
    'goshawk': dict(xF=2.32, xR=-2.10, axF=1.40, axR=-1.18, r=.325, W=1.70, sill=.20, top=[(-2.10, .62), (-1.98, .76), (-1.5, .86), (-.4, .88), (.14, .87), (1.2, .85), (1.9, .75), (2.18, .65), (2.32, .52)],
                    A0=.12, A1=-.28, C1=-.86, C0=-1.62, roof=1.23, splits=[-.78], doors=['F'], hood=(.20, 2.14), trunk=(-2.00, -1.68), lamps='round', rim='wire', bumper='chrome',
                    grille=(.50, .09), seats=1, tuck=.15, seatX=.62, wallEnd=1.62, tails='round', bulge=True, engineX=1.10, engineS=1.05),
}

class Builder:
    def __init__(self, cid):
        self.id, self.s = cid, CARS[cid]
        self.objs = []
        s = self.s
        self.archR = s['r'] * 1.2
        self.axZ = s['r']
        self.crease = self.axZ + self.archR + .035

    # ---- body section functions ----
    def halfw(self, x):
        s = self.s; w = s['W'] / 2
        f = smooth((x - (s['xF'] - .55)) / .55); b = smooth(((s['xR'] + .45) - x) / .45)
        return w * (1 - s['tuck'] * f * f - .06 * b * b)
    def ztop(self, x): return poly(self.s['top'], x)
    def zcrease(self, x): return min(self.crease, self.ztop(x) - .075)
    def zbottom(self, x):
        s = self.s; z = s['sill']
        z += .07 * smooth((x - (s['xF'] - .35)) / .35) + .09 * smooth(((s['xR'] + .4) - x) / .4)
        for ax in (s['axF'], s['axR']):
            d = abs(x - ax)
            if d < self.archR: z = max(z, self.axZ + math.sqrt(self.archR ** 2 - d * d))
        return min(z, self.zcrease(x) - .02)
    def section(self, x):
        w, zt = self.halfw(x), self.ztop(x)
        return [Vector((x, w * .955, self.zbottom(x))), Vector((x, w, self.zcrease(x))), Vector((x, w * .965, zt - .035)),
                Vector((x, w * .90, zt)), Vector((x, w * .46, zt + .018)), Vector((x, 0, zt + .024))]
    def stations(self):
        s = self.s
        xs = {s['xF'], s['xR'], s['xF'] - .06, s['xR'] + .06, s['A0'], s['C0'], *s['splits']}
        for ax in (s['axF'], s['axR']):
            for a in (0, 28, 55, 78, 90, 102, 125, 152, 180): xs.add(round(ax + self.archR * math.cos(math.radians(a)), 4))
        for k in ('hood', 'trunk', 'bed'):
            if s.get(k): xs.update(s[k])
        out = []
        keep = {s['A0'], s['C0'], *s['splits'], s['xF'], s['xR'], *(s.get('hood') or ()), *(s.get('trunk') or ()), *(s.get('bed') or ())}
        for x in sorted(xs):  # merge stations that nearly touch, keeping the structural ones
            if out and x - out[-1] < .035:
                if x in keep and out[-1] not in keep: out[-1] = x
                elif x in keep and out[-1] in keep: out.append(x)
                continue
            out.append(x)
        return out

    # ---- object helpers ----
    def add(self, name, verts, faces, mat, smooth_=False):
        me = bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in verts], [], faces); me.update()
        ob = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(ob)
        mats = mat if isinstance(mat, list) else [mat]
        for m in mats: me.materials.append(bpy.data.materials[m])
        for p in me.polygons: p.use_smooth = smooth_
        self.objs.append(ob); return ob
    def box(self, name, c, size, mat, bevel=.01, rot=None, taper=1.0):
        cx, cy, cz = c; sx, sy, sz = (v / 2 for v in size)
        vs = [Vector((x * (taper if z > 0 else 1), y * (taper if z > 0 else 1), z)) for x in (-sx, sx) for y in (-sy, sy) for z in (-sz, sz)]
        if rot: vs = [Matrix.Rotation(rot[1], 3, rot[0]) @ v for v in vs]
        vs = [v + Vector(c) for v in vs]
        ob = self.add(name, vs, [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], mat)
        if bevel: self.mod(ob, 'BEVEL', width=bevel, segments=1, limit_method='ANGLE', angle_limit=.6); self.apply(ob)
        return ob
    def cyl(self, name, c, r, h, mat, axis='Z', n=12, r2=None, cap=True):
        r2 = r if r2 is None else r2; vs, fs = [], []
        for i in range(n):
            a = 2 * math.pi * (i + .5) / n
            vs += [Vector((r * math.cos(a), r * math.sin(a), -h / 2)), Vector((r2 * math.cos(a), r2 * math.sin(a), h / 2))]
        for i in range(n):
            j = (i + 1) % n; fs.append((2 * i, 2 * j, 2 * j + 1, 2 * i + 1))
        if cap: fs += [tuple(2 * i for i in reversed(range(n))), tuple(2 * i + 1 for i in range(n))]
        R = {'Z': Matrix.Identity(3), 'X': Matrix.Rotation(math.pi / 2, 3, 'Y'), 'Y': Matrix.Rotation(-math.pi / 2, 3, 'X')}[axis]
        return self.add(name, [R @ v + Vector(c) for v in vs], fs, mat)
    def tube(self, name, pts, r, mat, n=6):
        vs, fs = [], []; pts = [Vector(p) for p in pts]
        for k, p in enumerate(pts):
            d = (pts[min(k + 1, len(pts) - 1)] - pts[max(k - 1, 0)]).normalized()
            u = d.cross(Vector((0, 0, 1)) if abs(d.z) < .9 else Vector((1, 0, 0))).normalized(); w = d.cross(u)
            for i in range(n):
                a = 2 * math.pi * i / n; vs.append(p + (u * math.cos(a) + w * math.sin(a)) * r)
        for k in range(len(pts) - 1):
            for i in range(n):
                j = (i + 1) % n; fs.append((k * n + i, k * n + j, (k + 1) * n + j, (k + 1) * n + i))
        fs += [tuple(reversed(range(n))), tuple((len(pts) - 1) * n + i for i in range(n))]
        return self.add(name, vs, fs, mat)
    def mod(self, ob, kind, **kw):
        m = ob.modifiers.new(kind.lower(), kind)
        for k, v in kw.items(): setattr(m, k, v)
        return m
    def apply(self, ob):
        dg = bpy.context.evaluated_depsgraph_get()
        me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg)
        old = ob.data; ob.modifiers.clear(); ob.data = me; bpy.data.meshes.remove(old)
    def join(self, name, obs, origin=None):
        obs = [o for o in obs if o]
        if not obs: return None
        with bpy.context.temp_override(active_object=obs[0], object=obs[0], selected_objects=obs, selected_editable_objects=obs):
            bpy.ops.object.join()
        for o in obs[1:]: self.objs.remove(o)
        ob = obs[0]; ob.name = name; ob.data.name = name
        if origin is not None: self.origin(ob, origin)
        return ob
    def origin(self, ob, p):
        p = Vector(p); ob.data.transform(Matrix.Translation(-p)); ob.location = p

    # ---- the shell ----
    def shell(self):
        s = self.s; xs = self.stations(); sec = [self.section(x) for x in xs]
        parts = {}
        def face(part, vs, mat='paint'):
            parts.setdefault(part, []).append((vs, mat))
        def mirror(vs): return [Vector((v.x, -v.y, v.z)) for v in reversed(vs)]
        def both(part, vs, mat='paint', sided=False):
            face(part + 'L' if sided else part, vs, mat); face(part + 'R' if sided else part, mirror(vs), mat)
        cuts = [s['A0'], *s['splits'], s['C0']]
        def door_of(x):
            for i, d in enumerate(s['doors']):
                if cuts[i + 1] < x < cuts[i]: return 'door' + d
            return None
        for i in range(len(xs) - 1):
            a, b = sec[i], sec[i + 1]; xm = (xs[i] + xs[i + 1]) / 2
            d = door_of(xm)
            for r in range(3):
                both(d or 'body', [a[r], b[r], b[r + 1], a[r + 1]], sided=bool(d))
            in_cab = s['C0'] < xm < s['A0']; in_bed = s.get('bed') and s['bed'][0] < xm < s['bed'][1]
            if in_cab or in_bed: continue
            part = 'body'
            if s.get('hood') and s['hood'][0] < xm < s['hood'][1]: part = 'hood'
            if s.get('trunk') and s['trunk'][0] < xm < s['trunk'][1]: part = 'trunk'
            for r in range(3, 5): both(part, [a[r], b[r], b[r + 1], a[r + 1]])
        for end, sgn in ((sec[0], -1), (sec[-1], 1)):   # nose and tail
            for r in range(5):
                q = [end[r], Vector((end[r].x, -end[r].y, end[r].z)), Vector((end[r + 1].x, -end[r + 1].y, end[r + 1].z)), end[r + 1]]
                if r == 4: q = [end[4], Vector((end[4].x, -end[4].y, end[4].z)), end[5]]
                face('body', q if sgn < 0 else list(reversed(q)))
        # greenhouse
        zr = s['roof']; wr = s['W'] / 2 * .74; zb = lambda x: self.ztop(x) - .002
        slope = lambda i: i / (len(cuts) - 1)
        topx = [s['A1'], *[c - (.05 if s['A0'] - s['A1'] > .4 else .02) for c in s['splits']], s['C1']]
        lo = [Vector((x, self.halfw(x) * .895, zb(x))) for x in cuts]
        hi = [Vector((x, wr * (1 if 0 < i < len(cuts) - 1 else .97), zr - (.0 if 0 < i < len(cuts) - 1 else .025))) for i, x in enumerate(topx)]
        solid = set(s.get('panels', [])); skin = 'canvas' if s.get('soft') else 'paint'
        def window(part, quad, sided, inset=.045, lower=.02, frame='paint'):
            """A painted frame with glass set into it."""
            c = sum(quad, Vector()) / 4; n = (quad[1] - quad[0]).cross(quad[3] - quad[0]).normalized()
            inner = []
            for k, v in enumerate(quad):
                p, nx = quad[k - 1], quad[(k + 1) % 4]
                e1, e2 = (p - v).normalized(), (nx - v).normalized()
                q = v + (e1 + e2) * (inset / max(.35, e1.cross(e2).length))
                inner.append(q)
            put = (lambda vs, m: both(part, vs, m, sided)) if sided is not None else (lambda vs, m: face(part, vs, m))
            for k in range(4): put([quad[k], quad[(k + 1) % 4], inner[(k + 1) % 4], inner[k]], frame)
            put([v - n * .012 for v in inner], 'glass')
        for i in range(len(cuts) - 1):
            q = [lo[i + 1], lo[i], hi[i], hi[i + 1]]
            d = ('door' + s['doors'][i]) if i < len(s['doors']) else 'body'
            if i in solid: both('body', q, skin)
            else: window(d, q, i < len(s['doors']), frame=skin)
        m = lambda v: Vector((v.x, -v.y, v.z))
        window('body', [lo[0], m(lo[0]), m(hi[0]), hi[0]], None, .05)                      # windshield
        window('body', [m(lo[-1]), lo[-1], hi[-1], m(hi[-1])], None, .13 if s.get('soft') else .06 if s['C0'] - s['xR'] > .3 else .09, frame=skin)  # rear glass
        for i in range(len(hi) - 1):                                                       # roof
            mid = lambda k: Vector((hi[k].x, 0, hi[k].z + (.022 if 0 < k < len(hi) - 1 else 0)))
            both('body', [hi[i + 1], hi[i], mid(i), mid(i + 1)], skin)
        self.make_parts(parts)

    def make_parts(self, parts):
        s = self.s
        pivots = {'hood': (s['hood'][0], 0, self.ztop(s['hood'][0])) if s.get('hood') else None}
        if s.get('trunk'): pivots['trunk'] = (s['trunk'][1], 0, self.ztop(s['trunk'][1]))
        x0 = s['A0']
        for side, sg in (('L', 1), ('R', -1)):
            for i, d in enumerate(s['doors']):
                x = [s['A0'], *s['splits']][i]; pivots[f'door{d}{side}'] = (x, sg * self.halfw(x), .5)
        for name, faces in parts.items():
            bm = bmesh.new(); mats = ['paint', 'inner', 'glass', 'glass', 'canvas', 'inner']
            for vs, mat in faces:
                c = sum(vs, Vector()) / len(vs); n = (vs[1] - vs[0]).cross(vs[2] - vs[0])
                if len(vs) > 3: n += (vs[2] - vs[0]).cross(vs[3] - vs[0])
                if n.dot(c - Vector((c.x * .7, 0, .5))) < 0: vs = list(reversed(vs))
                try: f = bm.faces.new([bm.verts.new(v) for v in vs])
                except ValueError: continue
                f.material_index = {'paint': 0, 'glass': 2, 'canvas': 4}[mat]
            bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=.0008)
            bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=.0005)
            me = bpy.data.meshes.new(name)
            for mm in mats: me.materials.append(bpy.data.materials[mm])
            # Shrink every panel a touch so shut lines are real gaps.
            if name != 'body':
                c = sum((v.co for v in bm.verts), Vector()) / len(bm.verts)
                for v in bm.verts:
                    if v.is_boundary:
                        d = Vector((c.x - v.co.x, 0 if 'door' in name else c.y - v.co.y, (c.z - v.co.z) if 'door' in name else 0))
                        for ax in range(3):
                            if abs(d[ax]) > .05: v.co[ax] += math.copysign(.0045, d[ax])
            bm.to_mesh(me); bm.free()
            ob = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(ob); self.objs.append(ob)
            self.mod(ob, 'SOLIDIFY', thickness=.022, offset=-1, material_offset=1, material_offset_rim=1, use_even_offset=False)
            self.mod(ob, 'BEVEL', width=.012, segments=2, limit_method='ANGLE', angle_limit=math.radians(24), harden_normals=False)
            self.apply(ob)
            for p in ob.data.polygons: p.use_smooth = True
            if pivots.get(name): self.origin(ob, pivots[name])
        self.panel_names = list(parts)

    # ---- everything bolted on ----
    def dressing(self):
        s = self.s; W = s['W']; xF, xR = s['xF'], s['xR']
        g = []
        def pair(fn):
            for sg in (1, -1): g.append(fn(sg))
        nose_w = self.halfw(xF) * 2; tail_w = self.halfw(xR) * 2
        zt = self.ztop(xF); zc = self.zcrease(xF)
        # bumpers
        bm = s['bumper']; zb = min(self.axZ + .12, zc - .10) if self.id != 'cuneo' else .24
        for nm, x, w, sg in (('bumperF', xF, nose_w, 1), ('bumperR', xR, tail_w, -1)):
            zz = zb if sg > 0 else self.axZ + .14
            h = .16 if bm != 'chrome' else .12
            mat = 'trim' if bm == 'trim' else bm
            if bm == 'paint': mat = 'trim'; h = .07; zz -= .08
            o = [self.box(nm, (x + sg * .03, 0, zz), (.13, w * 1.02, h), mat, .02)]
            for q in (1, -1): o.append(self.box(nm + 's', (x - sg * .10, q * w * .515, zz), (.26, .05, h), mat, .015))
            o.append(self.box('plate', (x + sg * .10, 0, zz), (.012, .34, .10), 'plate', 0))
            self.join(nm, o, (x, 0, zz))
        # lamps
        y = nose_w / 2; L = s['lamps']; x = xF + .012; zl = (zc + zt) / 2 + .01
        if L in ('rect', 'slim'):
            h, w = (.13, .24) if L == 'rect' else (.075, .30)
            pair(lambda q: self.box('lamp', (x, q * (y - w / 2 - .06), zl), (.05, w, h), 'lamp', .008))
            pair(lambda q: self.box('sig', (x - .012, q * (y - .03), zl), (.05, .05, h), 'signal', .006))
        elif L == 'round':
            pair(lambda q: self.cyl('lamp', (x, q * (y - .17), zl - .02), .085, .05, 'lamp', 'X', 12))
            pair(lambda q: self.cyl('ring', (x - .006, q * (y - .17), zl - .02), .10, .04, 'chrome', 'X', 12))
        elif L in ('twin', 'quad'):
            g.append(self.box('face', (x - .012, 0, zl), (.03, nose_w * .94, .155), 'trim', .006))
            for k in (.13, .29) if L == 'twin' else (.12, .27):
                pair(lambda q: self.cyl('lamp', (x + .008, q * (y - k), zl), .066, .04, 'lamp', 'X', 12))
                pair(lambda q: self.cyl('ring', (x + .002, q * (y - k), zl), .076, .036, 'chrome', 'X', 12))
        elif L == 'popup':
            pair(lambda q: self.box('lampdoor', (xF - .42, q * (self.halfw(xF - .4) - .32), self.ztop(xF - .42) + .024), (.26, .30, .012), 'inner', .004, ('Y', math.atan2(.24, .42))))
            pair(lambda q: self.box('sig', (xF + .01, q * (y - .16), zc - .06), (.04, .22, .045), 'signal', .006))
        # grille
        gw, gh = s['grille']; zl -= .045 if s.get('crest') else 0
        if s.get('crest'): g.append(self.box('crest', (x - .02, 0, zl), (.05, gw + .06, gh + .05), 'chrome', .012)); g.append(self.box('star', (x - .05, 0, zl + gh / 2 + .075), (.012, .05, .07), 'chrome', .004))
        if gw:
            g.append(self.box('grille', (x - .012, 0, zl), (.035, gw, gh), 'trim', .006))
            if self.id == 'sedan':
                for q in (1, -1):
                    g.append(self.box('kidney', (x + .012, q * .062, zl), (.03, .10, .15), 'chrome', .012)); g.append(self.box('kidin', (x + .02, q * .062, zl), (.03, .075, .125), 'trim', .008))
            else:
                n = 4 if gh > .12 else 3
                for k in range(n): g.append(self.box('bar', (x + .008, 0, zl - gh / 2 + gh * (k + .5) / n), (.02, gw * .96, .012), 'chrome' if s['bumper'] == 'chrome' else 'plastic', 0))
        # tail lamps
        xr = xR - .012; y = tail_w / 2; zr = (self.zcrease(xR) + self.ztop(xR)) / 2 + .01
        tall = self.id in ('wagon', 'hauler', 'loaf', 'pico', 'quarry')
        if s.get('tails') == 'round':
            for k, m_ in ((.13, 'tail'), (.27, 'signal')) if s['W'] > 1.5 else ((.15, 'tail'),):
                pair(lambda q: self.cyl('tail', (xr - .004, q * (y - k), zr), .058, .05, m_, 'X', 12)); pair(lambda q: self.cyl('ring', (xr + .004, q * (y - k), zr), .07, .046, 'chrome', 'X', 12))
        elif self.id in ('brute', 'cuneo', 'sprint'):
            pair(lambda q: self.box('tail', (xr, q * (y - .30), zr), (.04, .46, .085), 'tail', .008)); pair(lambda q: self.box('tsig', (xr - .002, q * (y - .09), zr), (.04, .07, .085), 'signal', .006))
        else:
            hh = .24 if tall else .13
            pair(lambda q: self.box('tail', (xr, q * (y - .10), zr - (.02 if tall else 0)), (.04, .15 if tall else .30, hh), 'tail', .008))
            pair(lambda q: self.box('tsig', (xr - .002, q * (y - .10), zr - hh * .38), (.045, .15 if tall else .10, hh * .25), 'signal', .004))
        # mirrors, handles, wipers, side molding
        mx = s['A0'] - .16; mw = self.halfw(mx)
        pair(lambda q: self.box('mirror', (mx, q * (mw + .07), self.ztop(mx) + .07), (.07, .15, .10), 'trim' if s['bumper'] != 'chrome' else 'chrome', .012))
        self.extras = g
        for i, d in enumerate(s['doors']):
            cuts = [s['A0'], *s['splits']]; hx = cuts[i + 1] + .13
            for side, q in (('L', 1), ('R', -1)):
                h = self.box('handle', (hx, q * (self.halfw(hx) * .985 + .008), self.ztop(hx) - .10), (.13, .025, .028), 'trim' if s['bumper'] != 'chrome' else 'chrome', .005)
                self.attach(h, f'door{d}{side}')
        if s['bumper'] == 'trim':
            zz = self.crease - .02 if self.id != 'loaf' else self.crease + .06
            seg = [s['axF'] - self.archR - .05, *[c for c in s['splits']], s['axR'] + self.archR + .05]
            seg = [x for x in seg if s['axR'] + self.archR + .04 <= x <= s['axF'] - self.archR - .04]
            for a, b in zip(seg, seg[1:]):
                for side, q in (('L', 1), ('R', -1)):
                    xm = (a + b) / 2; m_ = self.box('molding', (xm, q * (self.halfw(xm) + .006), zz), (a - b - .02, .02, .045), 'trim', .005)
                    i = next((k for k in range(len(s['doors'])) if [s['A0'], *s['splits']][k + 1] < xm < [s['A0'], *s['splits']][k]), None)
                    if i is not None: self.attach(m_, f"door{s['doors'][i]}{side}")
                    else: g.append(m_)
        A = Vector((s['A0'], 0, self.ztop(s['A0'])))
        for q in (.28, -.12): g.append(self.box('wiper', (s['A0'] - .06, q, A.z + .055), (.018, .42, .012), 'trim', 0))
        # arches
        for ax in (s['axF'], s['axR']):
            for q in (1, -1): g.append(self.arch(ax, q))
        if s.get('rails'):
            pair(lambda q: self.box('rail', ((s['A1'] + s['C1']) / 2 - .1, q * W * .33, s['roof'] + .045), (abs(s['A1'] - s['C1']) - .5, .03, .025), 'trim', .006))
        if s.get('rack'):
            z = s['roof'] + .075; a, b = s['A1'] - .25, s['C1'] + .15
            pair(lambda q: self.box('rail', ((a + b) / 2, q * W * .33, z), (a - b, .03, .035), 'trim', .006)); g += [self.box('bar', (b + (a - b) * (k + .5) / 7, 0, z), (.05, W * .66, .022), 'trim', .004) for k in range(7)]
            for xx in (a - .1, b + .1): pair(lambda q: self.box('foot', (xx, q * W * .33, z - .045), (.05, .03, .07), 'trim', 0))
        if s.get('spare'):
            c = (s['xR'] - .13, -.12, 1.0); g += [self.cyl('spare', c, s['r'] * .95, .21, 'tire', 'X', 16), self.cyl('spdish', (c[0] - .10, c[1], c[2]), s['r'] * .58, .03, 'rim', 'X', 16), self.cyl('spcup', (c[0] - .118, c[1], c[2]), s['r'] * .24, .03, 'trim', 'X', 10)]
        if s.get('slats'):
            x0, n, d = s['slats']; tilt = math.atan2(self.ztop(x0) - self.ztop(x0 - n * d), n * d)
            for k in range(n): self.attach(self.box('slat', (x0 - k * d, 0, self.ztop(x0 - k * d) + .032), (.045, W * .42, .012), 'trim', .003, ('Y', -tilt - .3)), 'trunk')
        if s.get('bulge'): self.attach(self.box('bulge', (.95, 0, self.ztop(.95) + .016), (1.10, .40, .08), 'paint', .018, ('Y', .05), .8), 'hood')
        if s.get('spoiler'):
            g.append(self.box('lip', (s['xR'] + .10, 0, self.ztop(s['xR'] + .1) + .075), (.16, W * .80, .022), 'paint', .006)); pair(lambda q: self.box('post', (s['xR'] + .12, q * W * .33, self.ztop(s['xR'] + .1) + .04), (.07, .03, .07), 'trim', .004))
        if s.get('wing'):
            g.append(self.box('wing', (s['xR'] + .06, 0, 1.13), (.30, W * .94, .03), 'trim', .008, ('Y', .1))); pair(lambda q: self.box('strut', (s['xR'] + .14, q * W * .30, .99), (.16, .03, .26), 'trim', .006))
            for k in range(4): self.attach(self.box('slat', (-1.28 - k * .15, 0, self.ztop(-1.3) + .05), (.11, W * .5, .014), 'trim', .003, ('Y', -.28)), 'trunk')
        if s.get('scoop'): self.attach(self.box('scoop', (1.35, 0, self.ztop(1.35) + .055), (.62, .52, .07), 'paint', .02, None, .82), 'hood')
        if s.get('bed'): self.bed()
        ex_y = -W * .30; self.exhaust_tip = (xR - .06, ex_y, .24 if s['sill'] < .3 else .36)
        self.join('dress', g)

    def attach(self, ob, name):
        p = next(o for o in self.objs if o.name == name)
        ob.data.transform(Matrix.Translation(-p.location)); ob.location = p.location
        self.join(name, [p, ob])

    def arch(self, ax, q):
        s = self.s; vs, fs = [], []; n = 9
        for i in range(n):
            a = math.pi * i / (n - 1); x = ax + self.archR * math.cos(a); z = self.axZ + self.archR * math.sin(a)
            if i in (0, n - 1): z = max(self.axZ, s['sill'])
            w = self.halfw(x) * .955
            vs += [Vector((x, q * w, z)), Vector((x, q * (w - .30), z))]
        for i in range(n - 1):
            f = (2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1); fs.append(f if q > 0 else tuple(reversed(f)))
        return self.add('arch', vs, fs, 'under')

    def bed(self):
        s = self.s; b, f = s['bed']; w = s['W'] / 2 * .86; z = .62; t = self.ztop(-1.5) - .005; vs = []; xs = (b, f)
        vs = [Vector((x, y, zz)) for x in xs for y in (-w, w) for zz in (z, t)]
        self.add('bedbox', vs, [(0, 1, 3, 2), (6, 7, 5, 4), (0, 4, 5, 1), (3, 7, 6, 2), (0, 2, 6, 4)], 'inner')
        for k in range(7): self.box('rib', ((b + f) / 2, -w + (k + .5) * 2 * w / 7, z + .012), (f - b - .04, .06, .02), 'under', 0)
        for q in (1, -1): self.box('well', (s['axR'], q * (w - .13), z + .10), (.86, .26, .22), 'under', .03)
        obs = [o for o in self.objs if o.name.split('.')[0] in ('bedbox', 'rib', 'well')]; self.join('bed', obs)

    def cabin(self):
        s = self.s; o = []; W = s['W']; z0 = s['sill'] + .10
        xf, xr = min(s['A0'] + .05, s['axF'] - self.archR if not self.id in ('loaf',) else 9), (s['C0'] if not s.get('bed') else s['C0'])
        o.append(self.box('floor', ((xf + xr) / 2, 0, z0), (xf - xr, W * .84, .04), 'cabin', 0))
        dz = self.ztop(s['A0'])
        o.append(self.box('dash', (s['A0'] - .16, 0, dz - .10), (.30, W * .80, .20), 'cabin', .03))
        o.append(self.box('binnacle', (s['A0'] - .24, W * .20, dz + .01), (.14, .30, .08), 'plastic', .02))
        o.append(self.cyl('wheel', (s['A0'] - .40, W * .20, dz - .04), .175, .022, 'plastic', 'X', 12)); o[-1].data.materials[0] = bpy.data.materials['plastic']
        o.append(self.cyl('hub', (s['A0'] - .39, W * .20, dz - .04), .05, .05, 'cabin', 'X', 8))
        o.append(self.box('tunnel', ((xf + xr) / 2 + .1, 0, z0 + .09), (xf - xr - .3, .20, .16), 'cabin', .02))
        o.append(self.tube('shift', [(s['A0'] - .55, 0, z0 + .16), (s['A0'] - .60, 0, z0 + .36)], .012, 'plastic')); o.append(self.box('knob', (s['A0'] - .60, 0, z0 + .37), (.04, .04, .05), 'plastic', .01))
        roomy = s['roof'] - dz
        sx = s['A0'] - s.get('seatX', .92); sh = z0 + .17; back = min(.56, s['roof'] - sh - .20)
        for q in (1, -1):
            y = q * W * .215
            o.append(self.box('cushion', (sx, y, sh), (.50, .46, .15), 'seat', .04)); o.append(self.box('back', (sx - .28, y, sh + back / 2 + .02), (.13, .44, back), 'seat', .04, ('Y', -.18)))
            o.append(self.box('head', (sx - .36, y, sh + back + .10), (.09, .24, .13), 'seat', .03))
            o.append(self.box('pedal', (s['A0'] - .05, W * .20 + q * .07, z0 + .13), (.03, .06, .08), 'plastic', .005))
        if s['seats'] > 1:
            rx = sx - .86; o.append(self.box('bench', (rx, 0, sh), (.46, W * .70, .15), 'seat', .04)); o.append(self.box('bback', (rx - .26, 0, sh + .26), (.12, W * .70, .46), 'seat', .04, ('Y', -.2)))
        if self.id == 'loaf': o.append(self.box('cargo', (-.7, 0, z0 + .03), (1.7, W * .82, .03), 'under', 0))
        self.join('cabin', o)

    def engine(self):
        s = self.s; o = []; mid = s.get('mid'); k = s.get('engineS', .85)
        x = s.get('engineX', s['axF'] + (.0 if self.id in ('pico',) else .02)); W = s['W']
        top = self.ztop(x) - .10; h = .34 * k; z = top - h / 2 - .06
        # bay walls
        a, b = (s['hood'] if not mid else s['trunk']); a -= .02; b += .02
        o.append(self.box('bayfloor', ((a + b) / 2, 0, max(s['sill'] + .05, z - h * .75)), (b - a, W * .70, .03), 'under', 0))
        e = s.get('wallEnd', b if mid else b - .22)
        for q in (1, -1): o.append(self.box('baywall', ((a + e) / 2, q * W * .40, top - .15), (e - a, .03, .34), 'inner', 0))
        o.append(self.box('firewall', (a if not mid else b, 0, top - .14), (.03, W * .8, .36), 'inner', 0))
        wide = MODELS_ENGINE[self.id] == 'v8'
        o.append(self.box('block', (x, 0, z), (.50 * k, (.40 if wide else .26) * k, h), 'block', .02))
        if wide:
            for q in (1, -1):
                o.append(self.box('cover', (x, q * .17 * k, z + h * .52), (.48 * k, .13 * k, .07), 'cover', .02, ('X', -q * .5)))
                for i in range(4): o.append(self.tube('header', [(x + (i - 1.5) * .11 * k, q * .2 * k, z + .06), (x + (i - 1.5) * .11 * k, q * .30 * k, z - .02), (x - .22, q * .30 * k, z - h * .5)], .018, 'rotor'))
            o.append(self.cyl('filter', (x, 0, z + h * .5 + .09), .17 * k, .07, 'chrome', 'Z', 14)); o.append(self.cyl('carb', (x, 0, z + h * .5 + .03), .07, .09, 'brass', 'Z', 8))
            self.p_intake = (x, 0, z + h * .5 + .1)
        else:
            o.append(self.box('cover', (x, .0, z + h * .56), (.46 * k, .16 * k, .07), 'cover', .02)); o.append(self.cyl('cap', (x + .12 * k, 0, z + h * .56 + .05), .028, .03, 'plastic', 'Z', 8))
            o.append(self.box('filterbox', (x + .05, -W * .24, top - .10), (.26, .22, .14), 'plastic', .02)); o.append(self.tube('duct', [(x + .05, -W * .20, top - .06), (x + .02, -W * .10, top - .03), (x, -.06, top - .10)], .035, 'hose'))
            n = int(MODELS_ENGINE[self.id][1])
            for i in range(n): o.append(self.tube('lead', [(x + (i - (n - 1) / 2) * .40 / n * k, .05, z + h * .5), (x + (i - (n - 1) / 2) * .24 / n, .16, z + h * .62), (x - .22, .22, z + h * .3)], .009, 'hose', 5))
            self.p_intake = (x + .05, -W * .24, top - .05)
        fx = x + .25 * k + .03 if not mid else x - .25 * k - .03
        for (yy, zz, rr) in ((0, z - .06, .07), (.13 * k, z + .08, .045), (-.12 * k, z + .06, .05)): o.append(self.cyl('pulley', (fx, yy, zz), rr, .03, 'rotor', 'X', 10))
        o.append(self.tube('belt', [(fx, .06, z - .1), (fx, .17 * k, z + .08), (fx, 0, z + .12), (fx, -.17 * k, z + .06), (fx, -.06, z - .1)], .009, 'hose', 4))
        o.append(self.cyl('alternator', (fx - .07, -.16 * k, z + .05), .06, .12, 'rotor', 'X', 10))
        rx = (s['hood'][1] - .10) if not mid else (s['trunk'][0] + .10); rz = min(top - .02, self.ztop(rx) - .06)
        o.append(self.box('radiator', (rx, 0, rz - .15), (.06, W * .46, .30), 'rotor', .01)); o.append(self.box('radtop', (rx, 0, rz + .005), (.08, W * .48, .04), 'plastic', .01))
        o.append(self.tube('hose', [(rx, .18, rz - .02), ((rx + fx) / 2, .20, rz + .01), (fx - .04, .06, z + h * .3)], .024, 'hose'))
        o.append(self.box('tank', (a + .20 if not mid else b - .2, W * .28, top - .10), (.18, .16, .15), 'plate', .02)); o.append(self.box('level', (a + .20 if not mid else b - .2, W * .28, top - .145), (.184, .164, .05), 'coolant', .005))
        bx = a + .22 if not mid else b - .22
        o.append(self.box('battery', (bx, -W * .29, top - .11), (.18, .24, .17), 'battery', .01))
        for q in (-1, 1): o.append(self.cyl('terminal', (bx, -W * .29 + q * .08, top - .015), .014, .03, 'brass', 'Z', 6))
        self.p_engine, self.p_belt, self.p_rad, self.p_batt = (x, 0, z + h * .6), (fx, 0, z + .05), (rx, 0, rz), (bx, -W * .29, top)
        self.join('engine', o)

    def under(self):
        s = self.s; o = []; W = s['W']; z = s['sill'] + .03
        o.append(self.box('pan', (0, 0, z + .03), (s['axF'] - s['axR'] - 2 * self.archR - .02, W * .88, .03), 'under', 0))
        for x0, x1 in ((s['axF'] - self.archR, s['xF'] - .12), (s['xR'] + .12, s['axR'] + self.archR)): o.append(self.box('pan', ((x0 + x1) / 2, 0, z + .05), (x1 - x0, W * .50, .03), 'under', 0))
        for q in (1, -1): o.append(self.box('railx', ((s['xF'] + s['xR']) / 2, q * W * .22, z), (s['xF'] - s['xR'] - .5, .07, .08), 'under', .01))
        for ax in (s['axF'], s['axR']): o.append(self.tube('axle', [(ax, -W * .42, self.axZ), (ax, W * .42, self.axZ)], .035, 'under'))
        o.append(self.cyl('diff', (s['axR'], 0, self.axZ), .11, .18, 'block', 'Y', 8)); o.append(self.box('gearbox', (s['axF'] - .55, 0, z + .04), (.50, .24, .20), 'block', .04))
        o.append(self.tube('shaft', [(s['axF'] - .8, 0, z + .04), (s['axR'], 0, self.axZ)], .03, 'rotor')); o.append(self.box('sump', (s['axF'] + .02, 0, z), (.36, .24, .10), 'block', .03))
        ex, ey, ez = self.exhaust_tip
        o.append(self.tube('pipe', [(s['axF'] - .1, ey * .4, z - .02), (s['axF'] - .6, ey, z - .02), (s['axR'] + .5, ey, z - .02), (s['axR'], ey, z + .06), (s['xR'] + .3, ey, ez), (ex, ey, ez)], .028, 'rotor'))
        o.append(self.cyl('muffler', (s['axR'] + .75, ey, z - .01), .08, .42, 'rotor', 'X', 10))
        self.join('under', o)

    def wheel(self, name, x, y):
        s = self.s; r = s['r']; w = .18 if s['r'] < .32 else .23; q = 1 if y > 0 else -1; o = []; n = 16
        prof = [(r * .62, -w / 2), (r * .93, -w / 2), (r, -w * .32), (r, w * .32), (r * .93, w / 2), (r * .62, w / 2)]
        vs, fs = [], []
        for i in range(n):
            a = 2 * math.pi * i / n
            for (rr, yy) in prof: vs.append(Vector((rr * math.cos(a), yy, rr * math.sin(a))))
        m = len(prof)
        for i in range(n):
            j = (i + 1) % n
            for k in range(m - 1): fs.append((i * m + k, i * m + k + 1, j * m + k + 1, j * m + k))
        o.append(self.add('tire', vs, fs, 'tire'))
        face = w * .42; style = s['rim']
        o.append(self.cyl('barrel', (0, 0, 0), r * .64, w * .9, 'rim', 'Y', n, cap=False)); me = o[-1].data; me.flip_normals()
        o.append(self.cyl('rotor', (0, -w * .1, 0), r * .50, .02, 'rotor', 'Y', 14)); o.append(self.box('caliper', (r * .36, -w * .08, .02), (.08, .06, .14), 'block', .01))
        o.append(self.cyl('hub', (0, face - .02, 0), r * .16, .05, 'rim' if style != 'steel' else 'trim', 'Y', 8))
        spokes, sw = {'wire': (18, .012), 'steel': (0, 0), 'alloy': (10, .035), 'sport': (5, .075), 'rally': (5, .10)}[style]
        for i in range(spokes):
            a = 2 * math.pi * i / spokes; c = (r * .38 * math.cos(a), face - .03, r * .38 * math.sin(a))
            b = self.box('spoke', (0, 0, 0), (r * .52, .025, sw), 'rim', .004); b.data.transform(Matrix.Translation(c) @ Matrix.Rotation(-a, 4, 'Y')); o.append(b)
        if style == 'steel':
            o.append(self.cyl('dish', (0, face - .045, 0), r * .60, .03, 'rim', 'Y', n)); o.append(self.cyl('cup', (0, face - .025, 0), r * .30, .03, 'rim', 'Y', 10, r2=r * .22))
            for i in range(8):
                a = 2 * math.pi * (i + .5) / 8; o.append(self.cyl('hole', (r * .46 * math.cos(a), face - .027, r * .46 * math.sin(a)), r * .06, .008, 'trim', 'Y', 6))
        ring = self.cyl('lip', (0, face - .005, 0), r * .645, .03, 'rim', 'Y', n, cap=False); o.append(ring)
        ob = self.join(name, o)
        if q < 0: ob.data.transform(Matrix.Rotation(math.pi, 4, 'Z'))
        ob.location = (x, y, r)
        return ob

    # ---- atlas ----
    def unwrap(self):
        s = self.s; D = DENSITY; x0, x1 = s['xR'] - .20, s['xF'] + .16; zmax = max(s['roof'] + .08, 1.2); hw = s['W'] / 2 + .04
        hs, ht = math.ceil(zmax * D) + PAD, math.ceil(2 * hw * D) + PAD
        rows = {'L': 0, 'R': hs, 'T': 2 * hs, 'F': 2 * hs + ht}
        assert rows['F'] + hs <= ATLAS_H, (self.id, rows['F'] + hs); assert (x1 - x0) * D <= ATLAS_W, (self.id, (x1 - x0) * D)
        for ob in self.objs:
            me = ob.data; uv = me.uv_layers.get('UVMap') or me.uv_layers.new(name='UVMap'); off = ob.location
            paint = [i for i, m in enumerate(me.materials) if m and m.name == 'paint']
            for p in me.polygons:
                n = p.normal
                if p.material_index not in paint:
                    for li in p.loop_indices: uv.data[li].uv = (.999, .999)
                    continue
                ax = max(range(3), key=lambda i: abs(n[i]) * (1.0, 1.05, 1.0)[i])
                for li in p.loop_indices:
                    v = me.vertices[me.loops[li].vertex_index].co + off
                    if ax == 1: px, py = (v.x - x0) * D, rows['L' if n.y > 0 else 'R'] + v.z * D
                    elif ax == 2: px, py = (v.x - x0) * D, rows['T'] + (v.y + hw) * D
                    else: px, py = (v.y + hw) * D + (0 if n.x > 0 else ATLAS_W / 2), rows['F'] + v.z * D
                    uv.data[li].uv = ((px + 1) / ATLAS_W, 1 - (py + 1) / ATLAS_H)
            me.uv_layers.active = uv

    def bake(self):
        sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.samples = 96; sc.cycles.device = 'CPU'; sc.world.light_settings.distance = .7
        bpy.ops.mesh.primitive_plane_add(size=12, location=(0, 0, 0)); plane = bpy.context.object
        img = bpy.data.images.new(self.id + '_ao', ATLAS_W, ATLAS_H, alpha=False); img.generated_color = (1, 1, 1, 1)
        nodes = []
        for m in bpy.data.materials:
            if not m.node_tree: continue
            nd = m.node_tree.nodes.new('ShaderNodeTexImage'); nd.image = img; m.node_tree.nodes.active = nd; nodes.append((m, nd))
        painted = [o for o in self.objs if any(m and m.name == 'paint' for m in o.data.materials)]
        rest = [o for o in self.objs]
        for ob in rest:
            if not ob.data.color_attributes.get('Color'): ob.data.color_attributes.new('Color', 'BYTE_COLOR', 'CORNER')
            ob.data.color_attributes.active_color = ob.data.color_attributes['Color']
        def run(obs, target):
            for o in bpy.context.view_layer.objects: o.select_set(False)
            for o in obs: o.select_set(True)
            bpy.context.view_layer.objects.active = obs[0]
            bpy.ops.object.bake(type='AO', target=target, margin=2, use_clear=(target == 'IMAGE_TEXTURES'))
        run(rest, 'VERTEX_COLORS'); run(painted, 'IMAGE_TEXTURES')
        for m, nd in nodes: m.node_tree.nodes.remove(nd)
        bpy.data.objects.remove(plane)
        img.filepath_raw = os.path.join(OUT, self.id + '_ao.png'); img.file_format = 'PNG'; img.save()

    def spots(self):
        s = self.s; hw = s['W'] / 2; t = lambda p: [round(p[0], 3), round(p[2], 3), round(-p[1], 3)]
        ex = self.exhaust_tip; dz = self.ztop(s['A0'])
        P = dict(engine=self.p_engine, belt=self.p_belt, radiator=self.p_rad, battery=self.p_batt, intake=self.p_intake, exhaust=ex,
                 dash=(s['A0'] - .2, hw * .4, dz + .02), cabin=(s['A0'] - 1.0, 0, s['sill'] + .4), under=(0, 0, s['sill'] - .02), body=((s['A0'] + s['splits'][0]) / 2, hw, self.crease + .08),
                 wheelFL=(s['axF'], hw, s['r']), wheelFR=(s['axF'], -hw, s['r']), wheelRL=(s['axR'], hw, s['r']), wheelRR=(s['axR'], -hw, s['r']))
        return dict(length=round(s['xF'] - s['xR'], 3), width=s['W'], height=s['roof'], front=s['xF'], rear=s['xR'], axF=s['axF'], axR=s['axR'], r=s['r'], arch=round(self.archR, 3), sill=s['sill'],
                    engineLid='trunk' if s.get('mid') else 'hood', roof=[s['A1'], s['C1']], mid=bool(s.get('mid')), doors=s['doors'], panels=[p for p in self.panel_names], spots={k: t(v) for k, v in P.items()})

    def build(self):
        s = self.s
        self.shell(); self.dressing(); self.cabin(); self.engine(); self.under()
        for nm, ax, q in (('wheelFL', s['axF'], 1), ('wheelFR', s['axF'], -1), ('wheelRL', s['axR'], 1), ('wheelRR', s['axR'], -1)):
            self.wheel(nm, ax, q * (s['W'] / 2 - .125 if s['r'] < .32 else s['W'] / 2 - .14))
        self.unwrap(); self.bake()
        return self.spots()

MODELS_ENGINE = dict(pico='i4', loaf='i4', wagon='i4', sedan='i4', sprint='i4', brute='v8', hauler='v8', cuneo='v8', nonna='i2', magpie='i4', quarry='i4', kanzler='v8', goshawk='i6')

def fresh():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    w = bpy.data.worlds.new('World'); bpy.context.scene.world = w; w.use_nodes = True
    for name, (c, m, r) in MATS.items():
        mt = bpy.data.materials.new(name); mt.use_nodes = True; b = mt.node_tree.nodes['Principled BSDF']
        b.inputs['Base Color'].default_value = (*c, 1); b.inputs['Metallic'].default_value = m; b.inputs['Roughness'].default_value = r; mt.use_backface_culling = True

def preview(cid, folder, color):
    sc = bpy.context.scene; sc.cycles.samples = 24; sc.render.resolution_x, sc.render.resolution_y = 640, 400
    bpy.data.materials['paint'].node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (*color, 1)
    bpy.ops.mesh.primitive_plane_add(size=30); sun = bpy.data.lights.new('s', 'SUN'); sun.energy = 3; so = bpy.data.objects.new('s', sun); so.rotation_euler = (.7, .3, .4); sc.collection.objects.link(so)
    sc.world.node_tree.nodes['Background'].inputs[0].default_value = (.55, .7, .75, 1)
    cam = bpy.data.cameras.new('c'); co = bpy.data.objects.new('c', cam); sc.collection.objects.link(co); sc.camera = co; cam.lens = 50
    for tag, loc in (('a', (5.2, 4.6, 2.4)), ('b', (-5.2, -4.8, 2.6))):
        co.location = loc; co.rotation_euler = (Vector((0, 0, .6)) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
        sc.render.filepath = os.path.join(folder, f'{cid}_{tag}.png'); bpy.ops.render.render(write_still=True)

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
folder = args[args.index('--preview') + 1] if '--preview' in args else None
ids = [a for a in args if a in CARS] or list(CARS)
os.makedirs(OUT, exist_ok=True); jp = os.path.join(ROOT, 'src', 'render', 'cars.json')
info = json.load(open(jp)) if os.path.exists(jp) else {}
for cid in ids:
    fresh(); b = Builder(cid); info[cid] = b.build()
    bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, cid + '.glb'), export_format='GLB', export_yup=True, export_apply=True, export_vertex_color='ACTIVE', export_all_vertex_colors=True, export_animations=False, export_skins=False, export_morph=False)
    print('BUILT', cid, sum(len(o.data.polygons) for o in b.objs), 'faces')
    if folder: preview(cid, folder, (.35, .10, .08))
json.dump(info, open(jp, 'w'), indent=1)
