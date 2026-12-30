"""Finds pieces that are inside out: they would be invisible in the game. blender -b --python inside_out.py -- [part ...]
Every closed piece of a part must have a positive volume; an open piece (a cap, a strip) must not look at the metal right behind it.
"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *


def pieces(p):
    """Triangles grouped by shared places."""
    k = np.unique((p.v * 200).round().astype(np.int64), axis=0, return_inverse=True)[1].reshape(-1)
    t = k[p.t]
    root = np.arange(k.max() + 1)
    while True:
        m = root[t].min(1)
        new = root.copy()
        for j in range(3):
            np.minimum.at(new, t[:, j], m)
        new = new[new]
        if (new == root).all():
            break
        root = new
    return root[t[:, 0]], t


if __name__ == '__main__':
    n_ = 0
    for n in store.args() or store.names():
        p = store.load(n)
        g, t = pieces(p)
        for c in np.unique(g):
            i = np.flatnonzero(g == c)
            q = p.v[p.t[i]] - p.v[p.t[i]].reshape(-1, 3).mean(0)
            vol = np.einsum('ij,ij->i', q[:, 0], np.cross(q[:, 1], q[:, 2])).sum() / 6
            e = np.sort(np.concatenate([t[i][:, [0, 1]], t[i][:, [1, 2]], t[i][:, [2, 0]]]), 1)
            closed = (np.unique(e, axis=0, return_counts=True)[1] % 2 == 0).all()
            ctr = p.v[p.t[i]].reshape(-1, 3); size = np.ptp(ctr, axis=0)
            if vol < -.05 and closed or (not closed and vol < -.02 * np.prod(np.maximum(size, .5))):
                n_ += 1
                print(f"{n}: {len(i)} triangles, {'closed' if closed else 'open'}, {G.MATS[p.m[i[0]]]}, size {size.round(1)}, middle {ctr.mean(0).round(1)}, volume {vol:.1f}")
    print(n_, 'pieces inside out')
