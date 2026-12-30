"""Overlaps, gaps and use of the UV2 atlas, from the triangles pico_atlas wrote. Run with any Python that has numpy and scipy."""
import sys, numpy as np
from scipy import ndimage
def raster(uv, val, S, dtype=np.int32, fill=-1):
    """Center-sampled triangles. Returns the image and how often each texel was hit."""
    im = np.full((S, S), fill, dtype); hit = np.zeros((S, S), np.int16); p = uv * S
    for k in range(len(p)):
        a, b, c = p[k]; x0, x1 = int(np.floor(min(a[0], b[0], c[0]))), int(np.ceil(max(a[0], b[0], c[0]))); y0, y1 = int(np.floor(min(a[1], b[1], c[1]))), int(np.ceil(max(a[1], b[1], c[1])))
        d = (b[0]-a[0])*(c[1]-a[1]) - (c[0]-a[0])*(b[1]-a[1])
        if abs(d) < 1e-9: continue
        x, y = np.meshgrid(np.arange(x0, x1) + .5, np.arange(y0, y1) + .5); w1 = ((x-a[0])*(c[1]-a[1]) - (c[0]-a[0])*(y-a[1])) / d; w2 = ((b[0]-a[0])*(y-a[1]) - (x-a[0])*(b[1]-a[1])) / d; e = -1e-4
        m = (w1 > -e) & (w2 > -e) & (w1 + w2 < 1 + e)
        if m.any(): s = np.s_[max(y0, 0):y1, max(x0, 0):x1]; im[s][m] = val[k]; hit[s][m] += 1
    return im, hit
if __name__ == '__main__':
    d = np.load(sys.argv[1]); S = 2048; uv = d['uv']; n = len(uv); key = np.round(uv * 1e5).astype(np.int64).reshape(-1, 2); u, iv = np.unique(np.column_stack([key, np.repeat(d['i'], 3)]), axis=0, return_inverse=True); iv = iv.reshape(-1, 3)
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
    g = coo_matrix((np.ones(2 * n), (np.r_[iv[:, 0], iv[:, 1]], np.r_[iv[:, 1], iv[:, 2]])), shape=(len(u),) * 2); c, lab = connected_components(g, False); isl = lab[iv[:, 0]]; im, hit = raster(uv, isl, S)
    print('islands', c, 'texels used %.1f%%' % ((im >= 0).mean() * 100), 'hit twice', int((hit > 1).sum()), 'of', int((hit > 0).sum())); two = hit > 1
    cnt = np.bincount(im[two], minlength=c); top = np.argsort(-cnt)[:8]; print('overlap inside or between:', [(str(d['names'][d['i'][isl == t][0]]), int(cnt[t])) for t in top if cnt[t]])
    near = 0; fr = ndimage.maximum_filter(im, 5); lo = np.where(im < 0, 1 << 30, im); lo = ndimage.minimum_filter(lo, 5); near = ((fr >= 0) & (lo < (1 << 30)) & (fr != lo)).sum(); print('texels with two islands within 2 px on either side:', int(near))
    P = d['P']; ar = np.linalg.norm(np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]), axis=1).sum() / 2; print('painted area %.2f m2' % ar)
    for nm in ('body_side_r', 'hinge_hood', 'body_front', 'body_floor'):
        k = d['i'] == list(d['names']).index(nm); a3 = np.linalg.norm(np.cross(P[k][:, 1] - P[k][:, 0], P[k][:, 2] - P[k][:, 0]), axis=1).sum(); q = uv[k] * S; a2 = np.abs((q[:, 1, 0]-q[:, 0, 0])*(q[:, 2, 1]-q[:, 0, 1]) - (q[:, 2, 0]-q[:, 0, 0])*(q[:, 1, 1]-q[:, 0, 1])).sum(); print(nm, 'texels per meter %.0f' % np.sqrt(a2 / a3))
