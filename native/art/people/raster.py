"""Draws triangles into numpy buffers: for baking textures from 3D positions, and for quick looks at a mesh without Godot or Blender."""
import numpy as np


def raster(xy, tri, w, h, z=None, pad=0.0):
    """xy (n,2) in pixels. Returns face index (h,w), -1 where empty, and barycentric (h,w,3). With z the nearest (smallest) wins."""
    p = xy[tri]; lo = np.floor(p.min(1) - 0.5 - pad).astype(int); hi = np.ceil(p.max(1) - 0.5 + pad).astype(int)
    lo = np.maximum(lo, 0); hi = np.minimum(hi, [w - 1, h - 1])
    d = (p[:, 1, 0] - p[:, 0, 0]) * (p[:, 2, 1] - p[:, 0, 1]) - (p[:, 1, 1] - p[:, 0, 1]) * (p[:, 2, 0] - p[:, 0, 0])
    ok = (hi >= lo).all(1) & (np.abs(d) > 1e-12)
    size = (hi - lo + 1).max(1)
    face = np.full(w * h, -1, int); bary = np.zeros((w * h, 3), np.float32); best = np.full(w * h, np.inf)
    k = 1
    while k <= 2 * max(w, h):
        sel = np.nonzero(ok & (size <= k) & (size > k // 2))[0]
        step = max(1, int(4e6 // (k * k)))
        for s in range(0, len(sel), step):
            i = sel[s:s + step]; gx, gy = np.meshgrid(np.arange(k), np.arange(k))
            x = lo[i, 0, None] + gx.reshape(1, -1); y = lo[i, 1, None] + gy.reshape(1, -1)
            q = p[i]; px, py = x + 0.5, y + 0.5; di = d[i, None]
            b1 = ((px - q[:, 0, None, 0]) * (q[:, 2, None, 1] - q[:, 0, None, 1]) - (py - q[:, 0, None, 1]) * (q[:, 2, None, 0] - q[:, 0, None, 0])) / di
            b2 = ((q[:, 1, None, 0] - q[:, 0, None, 0]) * (py - q[:, 0, None, 1]) - (q[:, 1, None, 1] - q[:, 0, None, 1]) * (px - q[:, 0, None, 0])) / di
            b0 = 1 - b1 - b2
            e = pad * np.sqrt(((q[:, [1, 2, 0]] - q) ** 2).sum(-1)).max(1)[:, None] / np.abs(di) if pad else 1e-6
            m = (b0 >= -e) & (b1 >= -e) & (b2 >= -e) & (x <= hi[i, 0, None]) & (y <= hi[i, 1, None])
            r, c = np.nonzero(m)
            if not len(r):
                continue
            px1 = y[r, c] * w + x[r, c]; b = np.stack([b0[r, c], b1[r, c], b2[r, c]], 1)
            if z is not None:
                zz = (z[tri[i[r]]] * b).sum(1)
            else:
                zz = -b.min(1)  # inside beats padding
            o = np.argsort(-zz, kind="stable"); px1, zz, b, f = px1[o], zz[o], b[o], i[r][o]
            win = np.full(0, 0)
            keep = np.zeros(w * h, int); keep[px1] = np.arange(len(px1)); u = np.unique(px1); win = keep[u]
            better = zz[win] < best[u]; u, win = u[better], win[better]
            best[u], face[u], bary[u] = zz[win], f[win], b[win]
        k *= 2
    return face.reshape(h, w), bary.reshape(h, w, 3), best.reshape(h, w)


def look(eye, at, up=(0, 1, 0)):
    eye, at = np.array(eye, float), np.array(at, float); f = at - eye; f /= np.linalg.norm(f)
    r = np.cross(f, up if abs(f[1]) < 0.97 else (0, 0, -1)); r /= np.linalg.norm(r)
    return np.stack([r, np.cross(r, f), -f]), eye


def view(parts, eye, at, fov=30, w=640, h=560, lights=(((-0.5, 0.8, -0.6), 0.85), ((0.8, 0.2, 0.5), 0.3)), ambient=0.28, bg=(0.42, 0.45, 0.47), cam=None):
    """parts: dicts pos, tri, optional nrm, color or (uv, tex), nmap+tan. Returns uint8 picture. Lights turn with the world, not the eye."""
    R, e = cam or look(eye, at); f = h / 2 / np.tan(np.radians(fov) / 2)
    img = np.ones((h, w, 3)) * np.array(bg); zb = np.full((h, w), np.inf)
    for p in parts:
        c = (p["pos"] - e) @ R.T; d = -c[:, 2]; t = p["tri"][(d[p["tri"]] > 0.012).all(1)]
        if not len(t):
            continue
        dd = np.maximum(d, 1e-3); xy = np.stack([w / 2 + c[:, 0] / dd * f, h / 2 - c[:, 1] / dd * f], 1)
        q = xy[t]; area = (q[:, 1, 0] - q[:, 0, 0]) * (q[:, 2, 1] - q[:, 0, 1]) - (q[:, 1, 1] - q[:, 0, 1]) * (q[:, 2, 0] - q[:, 0, 0])
        if not p.get("two", False):
            t = t[area < 0]
        if not len(t):
            continue
        fc, b, z = raster(xy, t, w, h, d); m = (fc >= 0) & (z < zb)
        for _ in range(p.get("cut", 0)):  # cards with holes: look behind the nearest one where it is see-through
            y, x = np.nonzero(m); tt = t[fc[m]]; bb = b[m] / dd[tt]; bb /= bb.sum(1, keepdims=True); hole = sample(p["tex"], (p["uv"][tt] * bb[..., None]).sum(1))[:, 3] < 0.45
            if not hole.any(): break
            bad = np.unique(fc[y[hole], x[hole]]); keep = np.ones(len(t), bool); keep[bad] = False; m[y[hole], x[hole]] = False
            f2, b2, z2 = raster(xy, t[keep], w, h, d); back = np.nonzero(keep)[0]; q = (f2 >= 0) & (z2 < zb) & ~m; fc[q] = back[f2[q]]; b[q] = b2[q]; z[q] = z2[q]; m |= q
        if not m.any():
            continue
        tt = t[fc[m]]; bb = b[m] / dd[tt]; bb /= bb.sum(1, keepdims=True)
        mix = lambda a: (a[tt] * bb[..., None]).sum(1)
        n = mix(p["nrm"]) if "nrm" in p else np.cross(p["pos"][tt[:, 1]] - p["pos"][tt[:, 0]], p["pos"][tt[:, 2]] - p["pos"][tt[:, 0]])
        n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)
        ev = e - mix(p["pos"]); ev /= np.linalg.norm(ev, axis=1, keepdims=True)
        n *= np.where((n * ev).sum(1, keepdims=True) < 0, -1, 1) if p.get("two", False) else 1
        if "uv" in p:
            uv = mix(p["uv"])
        if "nmap" in p:
            T = mix(p["tan"][:, :3]); T -= n * (T * n).sum(1, keepdims=True); T /= np.maximum(np.linalg.norm(T, axis=1, keepdims=True), 1e-9)
            B = np.cross(n, T) * p["tan"][tt[:, 0], 3:]; s = sample(p["nmap"], uv) * 2 - 1; n = T * s[:, :1] + B * s[:, 1:2] + n * s[:, 2:3]; n /= np.linalg.norm(n, axis=1, keepdims=True)
        col = sample(p["tex"], uv)[:, :3] if "tex" in p else (mix(p["vcol"]) if "vcol" in p else np.broadcast_to(np.array(p.get("color", (0.6, 0.45, 0.36))), n.shape))
        if "tint" in p:
            col = col * np.array(p["tint"])
        lit = ambient * (0.75 + 0.25 * n[:, 1:2]); spec = np.zeros((len(n), 1))
        for l, k in lights:
            l = np.array(l, float); l /= np.linalg.norm(l); nl = (n @ l)[:, None]; lit = lit + k * np.maximum(nl * 0.85 + 0.15, 0)
            hv = l + ev; hv /= np.linalg.norm(hv, axis=1, keepdims=True); g = p.get("gloss", 24); spec += k * p.get("spec", 0.12) * np.maximum((n * hv).sum(1), 0)[:, None] ** g * (nl > 0)
        img[m] = (col ** 2.2 * lit * 1.25 + spec); img[m] = np.clip(img[m], 0, 1) ** (1 / 2.2); zb[m] = z[m]
    return (np.clip(img, 0, 1) * 255).astype(np.uint8)


def sample(tex, uv):
    h, w = tex.shape[:2]; x = np.clip(uv[:, 0] * w - 0.5, 0, w - 1.001); y = np.clip(uv[:, 1] * h - 0.5, 0, h - 1.001)
    i, j = x.astype(int), y.astype(int); a, b = (x - i)[:, None], (y - j)[:, None]
    i1, j1 = np.minimum(i + 1, w - 1), np.minimum(j + 1, h - 1)
    return (tex[j, i] * (1 - a) + tex[j, i1] * a) * (1 - b) + (tex[j1, i] * (1 - a) + tex[j1, i1] * a) * b


def sheet(pics, cols, path, q=90):
    from PIL import Image
    h, w = pics[0].shape[:2]; rows = -(-len(pics) // cols); s = np.zeros((rows * h, cols * w, 3), np.uint8)
    for i, p in enumerate(pics):
        s[i // cols * h:(i // cols + 1) * h, i % cols * w:(i % cols + 1) * w] = p
    Image.fromarray(s).save(path, quality=q)
