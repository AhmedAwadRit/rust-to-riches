"""Belt paths round pulleys, exact: straight tangents and arcs on the pitch line. (y, z) plane seen from the belt end, counterclockwise."""
import numpy as np

PLD, TOOTH, BACK = 0.686, 3.38, 1.53      # 8 mm round-tooth profile: pitch line to land, tooth height, pitch line to back


def path(circles):
    """circles: (y, z, r) in counterclockwise order, r < 0 for a roller on the outside. Returns segments: (kind, length, data)."""
    n = len(circles)
    N = []
    for i in range(n):
        a, b = np.array(circles[i], float), np.array(circles[(i + 1) % n], float)
        d = b[:2] - a[:2]; D = np.hypot(*d)
        k = np.arccos(np.clip((b[2] - a[2]) / D, -1, 1)); base = np.arctan2(d[1], d[0])
        for s in (1, -1):
            nn = np.array([np.cos(base + s * k), np.sin(base + s * k)])
            if nn[1] * d[0] - nn[0] * d[1] > 0:      # travel direction t = n turned -90 deg goes from a to b
                break
        N.append(nn)
    seg = []
    for i in range(n):
        c = np.array(circles[i], float); r = c[2]
        a0, a1 = np.arctan2(*N[i - 1][::-1]), np.arctan2(*N[i][::-1])
        da = (a1 - a0) % (2 * np.pi)
        if r < 0:
            da -= 2 * np.pi if da > 1e-9 else 0
        seg.append(('arc', abs(da * r), (c[:2], r, a0, da)))
        p, q = c[:2] - N[i] * r, np.array(circles[(i + 1) % n][:2]) - N[i] * circles[(i + 1) % n][2]
        seg.append(('line', np.hypot(*(q - p)), (p, q, N[i])))
    return seg


def length(seg):
    return sum(s[1] for s in seg)


def at(seg, s):
    """Point on the pitch line and the normal toward the inside, s from the start of the first pulley's arc."""
    s = s % length(seg)
    for k, l, d in seg:
        if s <= l:
            if k == 'arc':
                c, r, a0, da = d
                a = a0 + da * s / l
                n = np.array([np.cos(a), np.sin(a)])
                return c - n * r, n
            p, q, n = d
            return p + (q - p) * s / l, n
        s -= l
    return at(seg, 0)


def timing(nc, nk, pitch, camz, ty, tz, roll):
    return path([(0, 0, nc * pitch / 2 / np.pi), (0, camz, nk * pitch / 2 / np.pi), (ty, tz, -(roll + BACK))])
