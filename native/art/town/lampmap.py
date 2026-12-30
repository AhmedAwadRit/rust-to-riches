"""Paints the light of all lamps on the ground, seen from above: assets/town/textures/lamps.png, half a meter per pixel, x -232..232, z -256..88.
RGB: street lamps and shop lamps, the same falloff as the real lights in town_import.gd (they fade out at a distance, the picture takes over).
A: light out of lit windows and shop fronts, used at every distance. Square roots of half the light are stored.   python lampmap.py [preview dir]"""
import glob, json, math, os, struct, sys
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter
from plan import *
import street as ST
S = .5; X0, Z0, W, H = -232., -256., 928, 688; T = os.path.join(ROOT, 'assets', 'town')
# kind: energy, reach, half angle of a spot (0 = all round), color.  The same numbers stand in town_import.gd.
KIND = dict(street=(17.0, 34., 76., '#ffa552'), sodium=(6.5, 18., 0, '#ffa552'), shop=(6.0, 13., 0, '#ffc58f'), sign=(4.6, 11., 0, '#ffc58f'), canopy=(5.0, 14., 0, '#fff0dc'), porch=(2.6, 8., 0, '#ffc58f'))
lin = lambda h: np.array([int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]) ** 2.2
def glb(p): b = open(p, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; return json.loads(b[20:20 + n]), b[28 + n:]
def acc(J, B, i):
    a = J['accessors'][i]; v = J['bufferViews'][a['bufferView']]; t = {5126: 'f4', 5125: 'u4', 5123: 'u2', 5121: 'u1'}[a['componentType']]; c = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4}[a['type']]; o = v.get('byteOffset', 0) + a.get('byteOffset', 0); k = np.dtype(t).itemsize * c; s = v.get('byteStride', k)
    return np.frombuffer(B, t, a['count'] * c, o).reshape(-1, c) if s == k else np.stack([np.frombuffer(B, t, c, o + s * q) for q in range(a['count'])])
def main(preview=None):
    gx, gz = np.meshgrid(X0 + (np.arange(W) + .5) * S, Z0 + (np.arange(H) + .5) * S); L = np.zeros((H, W, 3)); A = np.zeros((H, W)); n = 0; ws = 0
    B_ = [(q['center'], q['size'], q.get('rotation', 0), p['floor']) for p in P['plots'] for q in p['buildings']]
    def light(x, h, z, kind):
        E, R, ang, c = KIND[kind]; r = R + 1; i0, i1, j0, j1 = (int(np.clip(v, 0, m)) for v, m in (((x - r - X0) / S, W), ((x + r - X0) / S, W), ((z - r - Z0) / S, H), ((z + r - Z0) / S, H))); dx, dz = gx[j0:j1, i0:i1] - x, gz[j0:j1, i0:i1] - z; d = np.sqrt(dx ** 2 + dz ** 2 + h * h); co = h / d
        f = np.clip(1 - (d / R) ** 4, 0, 1) ** 2 / d * co * E
        if ang: ca = math.cos(math.radians(ang)); f = f * (1 - np.clip((1 - co) / (1 - ca), 1e-4, 1) ** .7)
        L[j0:j1, i0:i1] += f[..., None] * lin(c)
    for p in sorted(glob.glob(os.path.join(T, '*.glb'))):
        J, B = glb(p)
        for o in J['nodes']:
            e = o.get('extras', {})
            if 'lamps' in e:
                for x, y, z, kind, *_ in (json.loads(e['lamps']) if isinstance(e['lamps'], str) else e['lamps']): light(x, max(.6, y - ST.H_(x, z)), z, kind); n += 1
            if 'mesh' not in o or 'shade' in o['name']: continue
            for q in J['meshes'][o['mesh']]['primitives']:
                if J['materials'][q['material']]['name'] != 'town_solid' or 'TEXCOORD_1' not in q['attributes']: continue
                D = acc(J, B, q['attributes']['TEXCOORD_1']); 
                if D[:, 1].max() < .02: continue
                V = acc(J, B, q['attributes']['POSITION']); N = acc(J, B, q['attributes']['NORMAL']); I = acc(J, B, q['indices']).reshape(-1, 3).astype(int); m = (D[I[:, 0], 1] > .02) & (D[I[:, 0], 1] < 1) & (np.abs(N[I[:, 0], 1]) < .3); I = I[m]
                if not len(I): continue
                a = np.linalg.norm(np.cross(V[I[:, 1]] - V[I[:, 0]], V[I[:, 2]] - V[I[:, 0]]), axis=1) / 2; c = V[I].mean(1); nn = N[I[:, 0]]; k = np.round(np.c_[c[:, 0] / 1.5, c[:, 1] / 2, c[:, 2] / 1.5, nn[:, 0], nn[:, 2]]).astype(int); u, inv = np.unique(k, axis=0, return_inverse=True); inv = inv.ravel(); s = np.bincount(inv, a); C = np.stack([np.bincount(inv, a * c[:, j]) for j in range(3)], 1) / s[:, None]; M = np.stack([np.bincount(inv, a * nn[:, j]) for j in range(3)], 1) / s[:, None]
                for area, (x, y, z), nm in zip(s, C, M):
                    if area < .25: continue
                    for (bx, bz), (w_, d_, _), rot, f in B_:  # only the walls that look out of the front they are nearest to
                        if rot % 180: w_, d_ = d_, w_
                        ex, ez = w_ / 2 - abs(x - bx), d_ / 2 - abs(z - bz)
                        if ex > -.4 and ez > -.4:
                            out = np.array([np.sign(x - bx), 0]) if ex < ez else np.array([0, np.sign(z - bz)]); 
                            if out @ nm[[0, 2]] < .7: break
                            h = max(.5, y - f); e = out * (min(ex, ez) if min(ex, ez) > 0 else 0); wx, wz = x + e[0], z + e[1]; r = 11; i0, i1, j0, j1 = (int(np.clip(v, 0, g_)) for v, g_ in (((wx - r - X0) / S, W), ((wx + r - X0) / S, W), ((wz - r - Z0) / S, H), ((wz + r - Z0) / S, H)))
                            dx, dz = gx[j0:j1, i0:i1] - wx, gz[j0:j1, i0:i1] - wz; t = dx * out[0] + dz * out[1]; d2 = dx ** 2 + dz ** 2 + h * h; A[j0:j1, i0:i1] += np.where(t > 0, min(area, 5) * t * h / (d2 * d2 + .5) * np.clip(1.2 - np.sqrt(d2) / r, 0, 1), 0) * 1.1; ws += 1; break
    a = np.dstack([np.minimum(L / 2, 1), np.minimum(gaussian_filter(A, .8) / 2, 1)[..., None]]) ** .5; a[:2] = a[-2:] = 0; a[:, :2] = a[:, -2:] = 0; f = os.path.join(T, 'textures', 'lamps.png'); Image.fromarray((a * 255 + .5).astype('u1'), 'RGBA').save(f)
    p = f + '.import'
    if not os.path.exists(p): open(p, 'w', newline='\n').write('[remap]\n\nimporter="texture"\ntype="CompressedTexture2D"\n\n[deps]\n\nsource_file="res://assets/town/textures/lamps.png"\n\n[params]\n\ncompress/mode=0\nmipmaps/generate=true\nroughness/mode=1\nprocess/fix_alpha_border=false\ndetect_3d/compress_to=0\n')
    print(f'lamps ok: {n} lamps, {ws} lit window walls, brightest {L.max():.2f}, windows {A.max():.2f}')
    if preview: Image.fromarray((np.clip(a[..., :3] + a[..., 3:] * np.array([1, .8, .6]), 0, 1) * 255).astype('u1')).save(os.path.join(preview, 'lamps_view.png'))
if __name__ == '__main__': main(sys.argv[1] if len(sys.argv) > 1 else None)
