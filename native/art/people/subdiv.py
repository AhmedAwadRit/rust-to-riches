"""Catmull-Clark for quad meshes with face-varying UVs and any per-vertex data."""
import numpy as np


def edges(fv):
    e = np.stack([fv, np.roll(fv, -1, 1)], 2).reshape(-1, 2); s = np.sort(e, 1)
    u, inv, cnt = np.unique(s, axis=0, return_inverse=True, return_counts=True)
    return u, inv.reshape(fv.shape), cnt


def catmull_clark(v, fv, vt, ft, data=(), smooth=1.0):
    """Returns v, fv, vt, ft, data. `smooth` < 1 keeps more of the original surface (1 = true Catmull-Clark)."""
    n, F = len(v), len(fv)
    def split(x, fx, soft):
        u, fe, cnt = edges(fx); fp = x[fx].mean(1); ep = x[u].mean(1); m = len(x)
        if soft:
            s = np.zeros((len(u), x.shape[1])); np.add.at(s, fe.reshape(-1), np.repeat(fp, 4, 0)); inner = cnt == 2
            e2 = ep.copy(); e2[inner] = (x[u[inner]].sum(1) + s[inner]) / 4
            k = np.zeros(m); Q = np.zeros_like(x); np.add.at(k, fx.reshape(-1), 1); np.add.at(Q, fx.reshape(-1), np.repeat(fp, 4, 0))
            ne = np.zeros(m); Rr = np.zeros_like(x); np.add.at(ne, u.reshape(-1), 1); np.add.at(Rr, u.reshape(-1), np.repeat(ep, 2, 0))
            kk = np.maximum(k, 1)[:, None]; nx = (Q / kk + 2 * Rr / np.maximum(ne, 1)[:, None] + (kk - 3) * x) / kk
            b = u[cnt == 1]
            if len(b):
                isb = np.zeros(m, bool); isb[b.reshape(-1)] = True; bs = np.zeros_like(x); np.add.at(bs, b.reshape(-1), np.repeat(x[b].mean(1), 2, 0))
                nx[isb] = x[isb] * 0.5 + bs[isb] * 0.25
            nx[k == 0] = x[k == 0]
            ep, nv = ep + (e2 - ep) * smooth, x + (nx - x) * smooth
        else:
            nv = x
        out = np.concatenate([nv, ep, fp]); a = fx; e = m + fe; c = (m + len(u) + np.arange(F))[:, None]
        q = np.stack([np.stack([a[:, i], e[:, i], c[:, 0], e[:, i - 1]], 1) for i in range(4)], 1).reshape(-1, 4)
        return out, q
    v2, f2 = split(v, fv, True); t2, ft2 = split(vt, ft, False)
    d2 = [split(d, fv, False)[0] for d in data]
    return v2, f2, t2, ft2, d2
