"""Charts and curves every car is built from. The shape file of a car calls these with its own functions."""
from kit import *
from which import own
ARCH_R, ARCH_Z, ARCH_N = (getattr(own('numbers'), k) for k in ('ARCH_R', 'ARCH_Z', 'ARCH_N'))
def arch_d(y, z, yc):
    """Distance outside a wheel opening: slightly squared circle above, straight down below."""
    dy, dz = np.abs(y - yc), np.maximum(z - ARCH_Z, 0); return (dy ** ARCH_N + dz ** ARCH_N) ** (1 / ARCH_N) - ARCH_R
def side_chart(body, S, YB, YA, RHO=.165):
    """The side of the car as (w, z): w is y along the side, then the way round the corner. Continues across the nose and the tail.
    S(y, z) half width, YB(z) and YA where the side starts to turn into tail and nose, RHO radius of the turn."""
    Q = RHO * math.pi / 2
    def rays(ab):
        w, z = ab[:, 0], ab[:, 1]; yb = YB(z); y = np.clip(w, yb, YA); x0 = S(y, np.clip(z, .3, 1.3)) - .17; s = np.maximum(np.maximum(yb - w, w - YA), 0); a = np.minimum(s / RHO, math.pi / 2)
        return np.stack([x0 - np.maximum(s - Q, 0), y, z], 1), np.stack([np.cos(a), np.sin(a) * np.where(w < yb, -1, 1), 0 * a], 1)
    return Chart(body, rays)
def dome(body, p0, r, q0, q1, zc, ry=None):
    """Hood, roof, trunk lid: seen from above, folding down over all four sides. (p, q) = (x, y). Rays start at height zc, over |x| < p0 and q0 < y < q1, and turn with radius r at the sides, ry at the ends."""
    ry = ry or r
    def rays(ab):
        p, q = ab[:, 0], ab[:, 1]; a = np.clip((np.abs(p) - p0) / r, 0, math.pi / 2) * np.sign(p); b = np.clip((q - q1) / ry, 0, math.pi / 2) - np.clip((q0 - q) / ry, 0, math.pi / 2)
        return np.stack([np.clip(p, -p0, p0), np.clip(q, q0, q1), np.full(len(p), zc)], 1), unit(np.stack([np.sin(a), np.sin(b), np.cos(a) * np.cos(b)], 1))
    return Chart(body, rays)
def hatch_chart(body, y, z, r):
    """Seen from behind, folding forward over the top: (x, b), b is the height up to z, then the way round with radius r."""
    def rays(ab): x, b = ab[:, 0], ab[:, 1]; a = np.clip((b - z) / r, 0, math.pi / 2); return np.stack([x, np.full(len(x), y), np.minimum(b, z)], 1), np.stack([0 * a, -np.cos(a), np.sin(a)], 1)
    return Chart(body, rays)
def flat_chart(body, y, d):
    """Nose (d = 1) or tail (d = -1), looked at straight: (x, z)."""
    return Chart(body, lambda ab: (np.stack([ab[:, 0], np.full(len(ab), y), ab[:, 1]], 1), np.broadcast_to(V(0, d, 0), (len(ab), 3))))
def on(ch, ab, off=0, x=None):
    """4x4 frame on a chart: z out of the surface, x along the first chart axis (or the given vector)."""
    ab = A([ab], float); P, N = ch(ab, off); q, _ = ch(ab + [1e-3, 0], off); return xf(P[0], N[0], q[0] - P[0] if x is None else x)
class Screen(Chart):
    """The windshield itself, without the body around it: (x, z)."""
    def __init__(s, pt): s.pt = pt
    def __call__(s, ab, off=0):
        ab = A(ab, float); h = 1e-3; P = s.pt(ab[:, 0], ab[:, 1]); a = s.pt(ab[:, 0] + h, ab[:, 1]) - P; b = s.pt(ab[:, 0], ab[:, 1] + h) - P; N = unit(np.cross(b, a)); return P + N * off, N
def arch(yc, z0, z1=None, n=26):
    """From the front bottom of a wheel opening over the top to its rear bottom, in (y, z)."""
    t = np.linspace(0, math.pi, n + 1); c, s = np.cos(t), np.sin(t); k = 2 / ARCH_N
    P = np.stack([yc + ARCH_R * np.sign(c) * np.abs(c) ** k, ARCH_Z + ARCH_R * np.abs(s) ** k], 1); z1 = z0 if z1 is None else z1; P = resample(P, n=n + 1); k = len(P) // 2
    def end(Q, z):                                          # Q runs from the top down; stop at z or go on straight
        if z < ARCH_Z: return np.vstack([Q, [[Q[-1, 0], z]]])
        i = np.argmax(Q[:, 1] < z); t = (Q[i-1, 1] - z) / (Q[i-1, 1] - Q[i, 1]); return np.vstack([Q[:i], [lerp(Q[i-1], Q[i], t)]])
    return np.vstack([end(P[k::-1], z0)[::-1], end(P[k:], z1)[1:]])
def along(p, d, y): return p + d * ((y - p[0]) / d[0])
def meet(p, d, f):
    """Where a line through p along d reaches the height f(y)."""
    t = 0.
    for _ in range(30): q = p + d * t; t += (float(f(q[0])) - q[1]) / d[1] * .9
    return p + d * t
def lid_outline(lid, p0, q1, r, hx, back, side, qs1, zf, ends=()):
    """Outline of a hood in its chart (p, q): the rear edge q = back(p), then down the side at the height side(y) and across the nose at height zf.
    lid is the chart from dome(body, p0, r, .., q1, ..), hx the half width of the rear edge, qs1 the y where side and nose meet, ends extra points |p| along the rear edge, for a rounder corner."""
    def solve(fn, lo, hi, target):
        lo = np.full(len(target), lo); hi = np.full(len(target), hi)
        for _ in range(40):
            m = (lo + hi) / 2; z = lid.raw(fn(m))[:, 2]; up = z > target; lo = np.where(up, m, lo); hi = np.where(up, hi, m)
        return lo
    c = solve(lambda a: np.stack([p0 + a, q1 + a], 1), 0, .267, V(float(side(qs1))))[0]; pc, qc = p0 + c, q1 + c
    qs = np.linspace(back(hx), qc, 30); y = np.minimum(qs, q1 + r * np.sin(np.clip((qs - q1) / r, 0, 1.57)))
    ps = solve(lambda m: np.stack([m, qs], 1), p0 - .07, p0 + .267, side(y)); sd = np.stack([ps, qs], 1)
    pf = np.linspace(pc, -pc, 36)[1:-1]; front = np.stack([pf, solve(lambda m: np.stack([pf, m], 1), q1, q1 + .265, np.full(len(pf), zf))], 1)
    pb = np.linspace(-ps[0], ps[0], 30)[:-1]; e_ = A([p for p in ends if p < ps[0] - .003]); pb = np.unique(np.r_[pb, e_, -e_]) if len(e_) else pb; return np.vstack([np.stack([pb, back(pb)], 1), sd, front, (sd * [-1, 1])[::-1][:-1]])
