"""Helpers for cutting outside panels out of a surface: grid lines that follow the shoulder, the A pillar, seams between panels."""
from car import *
from kit import *
BELT, PZ0, PZ1, PZC, HZC, HX0 = [getattr(own('numbers'), 'HEIGHTS', {}).get(k, v) for k, v in dict(belt=.885, pillar_0=.885, pillar_1=1.350, pillar_bend=1.30, hatch_corner=1.29, hatch_foot=.585).items()]          # places a taller or wider car changes; hatch_foot is half the width of the hatch at its lower edge
def zlevels(lo, hi, sill=False):
    """Grid lines that follow the shoulder crease on their way up."""
    L = ([lambda w, z=z: np.full(np.shape(w), z) for z in (.188, .206, .226, .248)] if sill else []) + [lambda w, t=t: lerp(lo, zs(w) - .012, t) for t in np.linspace(0, 1, 11)]
    L += [lambda w, d=d: zs(w) + d for d in (-.004, 0, .004, .012)]
    return L + [lambda w, t=t: lerp(zs(w) + .012, BELT - .01 * w, t) for t in (.35, .7, 1)] + [lambda w, t=t: lerp(BELT - .01 * w, hi, t) for t in np.linspace(0, 1, 9)[1:]]
def door_part(d):
    """The door gap from the shoulder seam at the front, over the top and down to the front lower corner, for the body side."""
    i = np.argmin(np.linalg.norm(d - [YD, float(zs(YD))], axis=1)); q = np.roll(d, -i, 0); up = q[1, 1] > q[0, 1]; q = q if up else np.vstack([q[:1], q[1:][::-1]])
    k = np.nonzero((np.abs(q[:, 1] - .262) < 1e-6))[0]; return np.vstack([q[:k[-1] + 1], [[YD, .262]]])
PE = .235                             # y where the pillar skin hands over to the roof panel
def pillar(ns=22, nt=8):
    """A pillar outside: from the drip rail over the corner to the windshield rubber. Ends where the roof panel starts."""
    r = rail(.01); r = r[r[:, 0] > PE]; r = resample(r, n=ns); C1, _ = SIDE(r); z = np.linspace(PZ0, PZ1, ns); x = XS(z); x = x - .02 * sstep((z - PZC) / .06)
    C2 = ws_pt(x, z); O = (C1 + C2) / 2 + V(-.06, -.07, -.05); G = []; t = np.linspace(0, 1, nt + 1)
    a, b = unit(C1 - O), unit(C2 - O); w = np.arccos((a * b).sum(1))[:, None]; D = np.stack([(np.sin((1 - k) * w) * a + np.sin(k * w) * b) / np.sin(w) for k in t], 1)
    lo = np.zeros(D.shape[:2]); hi = lo + .5
    for _ in range(34): m = (lo + hi) / 2; i = body((O[:, None] + D * m[..., None]).reshape(-1, 3)).reshape(m.shape) < 0; lo = np.where(i, m, lo); hi = np.where(i, hi, m)
    P = O[:, None] + D * lo[..., None]; N = SIDE.nrm(P.reshape(-1, 3)).reshape(P.shape); return P, N
def puv(P, off): s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=2).mean(1))]); t = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=1), axis=2).mean(0))]); g = np.stack(np.meshgrid(s + off, t, indexing='ij'), 2); return g[:, ::-1]
def orient_flip(P, N): n = np.cross(P[1, 0] - P[0, 0], P[0, 1] - P[0, 0]); return bool(n @ N[0, 0] < 0)
def layers_for(o, k, ds, skip=(0, 0)):
    """Finds piece k of an outline in the finished loop. skip: points to leave out at its beginning and end, where rows would cross the next edge. The loop may be reversed by panel(), so work out the final order here."""
    P = []; tag = []
    for i, (q, _) in enumerate(o):
        q = A(q); q = q[1:] if len(P) and np.linalg.norm(P[-1] - q[0]) < 1e-6 else q; P += list(q); tag += [i] * len(q)
    if np.linalg.norm(P[0] - P[-1]) < 1e-6: P.pop(); tag.pop()
    P = A(P); tag = A(tag)
    if area2(P) < 0: tag = tag[::-1]; skip = skip[::-1]
    ix = np.nonzero(tag == k)[0]; return [(ix[0] + 1 + skip[0], ix[-1] - 1 - skip[1], ds)]
def hatch3d():
    """Right side line of the hatch gap, from bottom to where the top corner starts, in space."""
    h = hatch_loop(); r = h[h[:, 0] > 0]; r = r[np.argsort(r[:, 1])]; r = r[(r[:, 1] > HZ0 + .04) & (r[:, 1] < HZC)]; r = np.vstack([[HX0, HZ0], r]); return HATCH(r)[0]
def hatch_top():
    """The hatch gap over the top, right to left."""
    h = hatch_loop(); i = np.nonzero(h[:, 1] >= hatch3d_b())[0]; g = h[i]; k = np.argmax(np.linalg.norm(np.diff(np.vstack([g, g[:1]]), axis=0), axis=1)); g = np.roll(g, -(k + 1), 0); g = g if g[0, 0] > 0 else g[::-1]; return HATCH(g)[0]
def hatch3d_b(): h = hatch_loop(); r = h[(h[:, 0] > 0) & (h[:, 1] < HZC)]; return r[:, 1].max() - 1e-9
