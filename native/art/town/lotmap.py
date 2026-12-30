"""Where each yard, forecourt and car park lives in the lot mask (6 cm per pixel). Same channels as the road mask: R patch of newer asphalt, G distance to a crack
or joint, B distance to paint, A dirt and oil; above 0.93 standing water. One texture for all lots, no extra draw."""
import numpy as np
from plan import P, PLOTS
PX, W, H, PAD = .06, 4096, 2816, 6
LOTS = [p['id'] for p in P['plots'] if p['id'][0] in 'ABCDEFI' and p['id'] not in ('I1', 'I4') or p['id'] == 'H1']
def _pack():
    """Largest first, each to the lowest place it fits (skyline)."""
    s = sorted(((round((PLOTS[i]['x'][1] - PLOTS[i]['x'][0]) / PX) + 2 * PAD, round((PLOTS[i]['z'][1] - PLOTS[i]['z'][0]) / PX) + 2 * PAD, i) for i in LOTS), key=lambda t: (-t[1], -t[0], t[2])); o = {}; top = np.zeros(W, int)
    for w, h, i in s:
        c = [0] + [int(k) + 1 for k in np.flatnonzero(np.diff(top))]; y, x = min((int(top[k:k + w].max()), k) for k in c if k + w <= W); assert y + h <= H, ('the lot mask is full', i, y + h); top[x:x + w] = y + h; o[i] = (x + PAD, y + PAD)
    return o
AT = _pack()
def px(i, X):
    """Pixels of world points on lot i."""
    p, (u, v) = PLOTS[i], AT[i]; X = np.asarray(X, float); return np.stack([u + (X[..., 0] - p['x'][0]) / PX, v + (X[..., 1] - p['z'][0]) / PX], -1)
def uv(i, X): return px(i, X) / (W, H)
if __name__ == '__main__': print(len(AT), 'lots, lowest row', max(AT[i][1] + (PLOTS[i]['z'][1] - PLOTS[i]['z'][0]) / PX for i in AT))
