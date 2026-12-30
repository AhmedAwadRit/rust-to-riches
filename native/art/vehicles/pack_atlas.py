"""Finds a place in the unit square for every UV island. python pack_atlas.py in.npz out.npz

in: uv1 (tris, 3, 2) in meters, i (object of each triangle), share (size factor). out: uv, same layout, 0..1.
Big islands first, each at the lowest free place that the FFT of the occupied map shows, in up to four rotations; small ones
fill the holes by their bounding boxes. Everything keeps at least GAP cells of the 512 map to its neighbors (4 px at 2048)."""
import sys, time, numpy as np
from scipy import fft, ndimage
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
G, GAP = 512, 1
def islands(uv, P, i, poly):
    D = (uv[:, 1, 0] - uv[:, 0, 0]) * (uv[:, 2, 1] - uv[:, 0, 1]) - (uv[:, 2, 0] - uv[:, 0, 0]) * (uv[:, 1, 1] - uv[:, 0, 1]); _, q = np.unique(poly, return_inverse=True); turn = np.bincount(q, D)[q] < -1e-9          # front and back of a sheet without thickness share places and corners: they are two islands. A whole face goes one way, its halves share corners
    key = np.column_stack([np.round(uv.reshape(-1, 2) * 2e4).astype(np.int64), np.round(P.reshape(-1, 3) * 1e4).astype(np.int64), np.repeat(i * 2 + turn, 3)]); u, iv = np.unique(key, axis=0, return_inverse=True); iv = iv.reshape(-1, 3); n = len(iv)
    g = coo_matrix((np.ones(2 * n), (np.r_[iv[:, 0], iv[:, 1]], np.r_[iv[:, 1], iv[:, 2]])), shape=(len(u),) * 2); c, lab = connected_components(g, False); return c, lab[iv[:, 0]]
def unfold(tris, scale, poly):
    """Where an island folds over itself (rims in inner corners), the smaller triangles there become islands of their own. Gives lists of triangle numbers."""
    t = tris * scale; t = t - t.reshape(-1, 2).min(0); w, h = np.ceil(np.ptp(t.reshape(-1, 2), 0)).astype(int) + 2; own = np.full((h, w), -1); a, b, c = t[:, 0], t[:, 1], t[:, 2]; D = (b[:, 0] - a[:, 0]) * (c[:, 1] - a[:, 1]) - (c[:, 0] - a[:, 0]) * (b[:, 1] - a[:, 1]); out = set(); lo = np.floor(t.min(1)).astype(int); hi = np.ceil(t.max(1)).astype(int)
    for k in np.argsort(-np.abs(D)):                                               # large ones claim their place first
        if abs(D[k]) < 1e-9: continue
        x, y = np.meshgrid(np.arange(lo[k, 0], hi[k, 0]) + .5, np.arange(lo[k, 1], hi[k, 1]) + .5); u = ((x - a[k, 0]) * (c[k, 1] - a[k, 1]) - (c[k, 0] - a[k, 0]) * (y - a[k, 1])) / D[k]; v = ((b[k, 0] - a[k, 0]) * (y - a[k, 1]) - (x - a[k, 0]) * (b[k, 1] - a[k, 1])) / D[k]; m = (u > 1e-4) & (v > 1e-4) & (u + v < 1 - 1e-4)
        if not m.any(): continue
        z = own[lo[k, 1]:hi[k, 1], lo[k, 0]:hi[k, 0]]
        if (z[m] >= 0).any(): out.add(k)
        else: z[m] = k
    return np.nonzero(np.isin(poly, poly[list(out)]))[0]                          # both halves of a face move together: they share corners
def cover(tri):
    """Every cell of the map that the triangles touch, by dense samples; tri in cells, starting at 0."""
    e = np.linalg.norm(tri - np.roll(tri, 1, 1), axis=2).max(1); w, h = np.ceil(tri.reshape(-1, 2).max(0)).astype(int) + 1; m = np.zeros((h, w), bool)
    k = np.maximum(1, np.ceil(e / .45)).astype(int); k = 2 ** np.ceil(np.log2(k)).astype(int)
    for q in np.unique(k):
        a, b = np.meshgrid(np.arange(q + 1), np.arange(q + 1)); f = a + b <= q; a, b = a[f] / q, b[f] / q; t = tri[k == q]
        for s in range(0, len(t), max(1, 400000 // len(a))): x = t[s:s + max(1, 400000 // len(a))]; p = x[:, None, 0] * (1 - a - b)[:, None] + x[:, None, 1] * a[:, None] + x[:, None, 2] * b[:, None]; p = np.minimum(p.astype(int).reshape(-1, 2), [w - 1, h - 1]); m[p[:, 1], p[:, 0]] = True
    return m
def pack(tris, scale, say=False):
    """tris: per island (n, 3, 2) in meters. Gives per island (rotation, x, y) in cells, or None if it does not fit."""
    B = np.ones((G, G), bool); B[1:-1, 1:-1] = False; order = np.argsort([-np.prod(np.ptp(t.reshape(-1, 2), 0) * scale + 2 * GAP) for t in tris]); out = [None] * len(tris); F = None
    ring = ndimage.generate_binary_structure(2, 2)
    for c, j in enumerate(order):
        t = tris[j] * scale; t = t - t.reshape(-1, 2).min(0); w, h = np.ptp(t.reshape(-1, 2), 0); best = None
        if w * h > 150 or max(w, h) > 40:
            m = cover(t); m = np.pad(m, GAP); m = ndimage.binary_dilation(m, ring, GAP)
            for r in range(4 if c < 60 else 2):
                q = np.rot90(m, r); a, b = q.shape
                if a > G or b > G: continue
                if F is None: F = fft.rfft2(B.astype(np.float32), workers=4)
                K = np.zeros((G, G), np.float32); K[:a, :b] = q; hit = fft.irfft2(F * np.conj(fft.rfft2(K, workers=4)), s=(G, G), workers=4)[:G - a + 1, :G - b + 1]; ok = hit < .5
                if not ok.any(): continue
                y, x = np.nonzero(ok); cost = np.maximum(y + a, x + b) * 1.0 + .25 * (y + x); k = np.argmin(cost)
                if best is None or cost[k] < best[0]: best = (cost[k], r, x[k], y[k], q)
            if best is None: return None, c / len(tris)
            _, r, x, y, q = best; B[y:y+q.shape[0], x:x+q.shape[1]] |= q; F = None; out[j] = (r, x, y, m.shape)
        else:
            a, b = int(np.ceil(h)) + 1 + 2 * GAP, int(np.ceil(w)) + 1 + 2 * GAP
            I = np.zeros((G + 1, G + 1), np.int32); I[1:, 1:] = B.cumsum(0, dtype=np.int32).cumsum(1, dtype=np.int32)
            for r, (p, q) in enumerate(((a, b), (b, a))):
                f = I[p:, q:] - I[:-p, q:] - I[p:, :-q] + I[:-p, :-q] == 0
                if f.any(): k = np.argmax(f.any(1)); x = np.argmax(f[k]); best = (r, x, k, p, q) if best is None or k + p < best[2] + best[3] else best
            if best is None: return None, c / len(tris)
            r, x, y, p, q = best; B[y:y+p, x:x+q] = True; F = None; out[j] = (r, x, y, (a, b))
    return out, B.mean()
def place(t, scale, spot):
    r, x, y, (a, b) = spot; q = t * scale; q = q - q.reshape(-1, 2).min(0) + GAP; X, Y = q[..., 0], q[..., 1]                    # rot90: (row, col) -> (b - 1 - col, row)
    for _ in range(r): X, Y, a, b = Y, b - X, b, a
    return np.stack([(X + x) / G, (Y + y) / G], -1)
if __name__ == '__main__':
    t0 = time.process_time(); d = np.load(sys.argv[1]); uv = d['uv1'] * d['share'][:, None, None]; c, lab = islands(d['uv1'], d['P'], d['i'], d['poly']); o = np.argsort(lab, kind='stable'); cut = np.searchsorted(lab[o], np.arange(c + 1)); ids = [o[cut[k]:cut[k+1]] for k in range(c)]; tris = [uv[k] for k in ids]
    s = G * np.sqrt(.70 / 17.96) * 4; new = c; look = np.unique(lab)
    for _ in range(3):                                                              # what was cut out may fold over itself again
        again = []
        for k in look:
            ix = np.nonzero(lab == k)[0]; f = unfold(uv[ix], s, d['poly'][ix]) if len(ix) > 3 else []
            if len(f): n, l2 = islands(d['uv1'][ix[f]], d['P'][ix[f]], d['i'][ix[f]], d['poly'][ix[f]]); lab[ix[f]] = new + l2; again += [k, *range(new, new + n)]; new += n
        look = again
    _, lab = np.unique(lab, return_inverse=True); c = lab.max() + 1; o = np.argsort(lab, kind='stable'); cut = np.searchsorted(lab[o], np.arange(c + 1)); ids = [o[cut[k]:cut[k+1]] for k in range(c)]; tris = [uv[k] for k in ids]; print('unfolded into', c, 'time %.0f' % (time.process_time() - t0), flush=True)
    ar = sum(np.abs((t[:, 1, 0] - t[:, 0, 0]) * (t[:, 2, 1] - t[:, 0, 1]) - (t[:, 2, 0] - t[:, 0, 0]) * (t[:, 1, 1] - t[:, 0, 1])).sum() / 2 for t in tris); s = G * np.sqrt(.70 / ar); print(c, 'islands, area %.2f m2' % ar, 'time %.0f' % (time.process_time() - t0), flush=True)
    while True:
        spots, k = pack(tris, s); print('  %.1f px/m at 2048:' % (s * 2048 / G), 'fits, %.0f%% full' % (k * 100) if spots else 'no, stopped after %.0f%%' % (k * 100), 'time %.0f' % (time.process_time() - t0), flush=True)
        if spots: break
        s *= .965
    out = np.zeros_like(uv)
    for t, k, p in zip(tris, ids, spots): out[k] = place(t, s, p)
    np.savez(sys.argv[2], uv=out, scale=s * 2048 / G)
