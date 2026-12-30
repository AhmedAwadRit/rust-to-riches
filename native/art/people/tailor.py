"""Things people wear and grow that no pack has: fleeces and track jackets cut from a sweater, stand collars, caps, glasses, beards, cropped hair.

Garment changers get and return (pos, tri, uv, tuv, wgt). Extras return a list of (mesh name, surface) for person_build.
"""
import numpy as np
from scipy.spatial import cKDTree
import glb, mh, noise as N

unit = lambda v: v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-12)


def loops(tri):
    """Open edges of a mesh, each as an ordered list of vertices."""
    e = np.sort(np.concatenate([tri[:, [0, 1]], tri[:, [1, 2]], tri[:, [2, 0]]]), 1); u, c = np.unique(e, axis=0, return_counts=True); nb, seen, out = {}, set(), []
    for a, b in u[c == 1]: nb.setdefault(a, []).append(b); nb.setdefault(b, []).append(a)
    for s in nb:
        if s in seen: continue
        l = [s]; seen.add(s)
        while True:
            k = [x for x in nb[l[-1]] if x not in seen]
            if not k: break
            l.append(k[0]); seen.add(k[0])
        out.append(l)
    return out


def neck_loop(pos, tri): return max((l for l in loops(tri) if len(l) > 9), key=lambda l: pos[l][:, 1].mean())


def thicker(k, cuff=.0, hem=.0):
    """Stands k meters off the body all over; tight again at the wrists and the waist, with the cloth blousing just above."""
    def f(a, c):
        pos, tri = a["pos"], a["tri"]; n = glb.normals(pos, tri); L = loops(tri); nk = neck_loop(pos, tri); d = cKDTree(pos[nk]).query(pos)[0]; w = np.clip(d / .05, .35, 1); out = pos + n * (k * w)[:, None]
        for l in L:
            if l is nk or len(l) < 9: continue
            q = pos[l]; d = cKDTree(q).query(pos)[0]; wide = abs(q[:, 0].mean()) > .2; g = cuff if wide else hem
            if g: e = np.exp(-((d - .055) / .028) ** 2) - np.clip(1 - d / .035, 0, 1) * (k / g if g else 0) * .9; out += n * (g * e)[:, None]
        a["pos"] = out
    return f


def longer(d):
    """Lets the hem down by d."""
    def f(a, c):
        p = a["pos"]; lo = p[:, 1].min(); hem = min((l for l in loops(a["tri"]) if len(l) > 20), key=lambda l: p[l][:, 1].mean()); y = p[hem][:, 1].mean(); w = np.clip((y + .22 - p[:, 1]) / .22, 0, 1) * (np.abs(p[:, 0]) < .30); a["pos"] = p - np.array([0, 1., 0]) * (w * d)[:, None]
    return f


def collar(h=.045, flare=.006, open_=0.0, fold=False):
    """A stand collar grown from the neck edge; `open_` parts it at the front, `fold` turns it over (polo, plain shirt)."""
    def f(a, c):
        pos, tri = a["pos"], a["tri"]; l = neck_loop(pos, tri); P = pos[l]; m = P.mean(0); ax = unit(c["G"]["head"][:3, 3] - c["G"]["neck_01"][:3, 3]); rad = P - m; rad -= np.outer(rad @ ax, ax); rad = unit(rad); front = np.clip((-rad[:, 2] - .75) / .25, 0, 1); g, skin = c["g"], c["skin"]
        prof = [(0.0, -.002), (.35, .001), (.75, .003), (1.0, flare), (.97, flare + .0035), (.6, .0065), (.12, .0060)] if not fold else [(0.0, -.002), (.45, .002), (.8, .004), (.92, .008), (.6, .014), (.15, .021), (-.25, .026)]
        rings = [P]; tr = cKDTree(g[skin])
        for t, r in prof[1:]:
            q = P + ax * (h * t) * (1 - .45 * front * (fold or open_ > 0))[:, None] + rad * (r + open_ * front * max(t, 0))[:, None]; d, i = tr.query(q); s = g[skin][i]; need = np.maximum(0, .004 - ((q - s) * c["nrm"][skin][i]).sum(1)); rings.append(q + rad * need[:, None])
        n0, k = len(pos), len(l); al = np.concatenate(rings[1:]); idx = np.concatenate([np.array(l)[None], n0 + np.arange(len(al)).reshape(-1, k)]); T = []
        for r in range(len(rings) - 1):
            for j in range(k): u, v = j, (j + 1) % k; T += [(idx[r, u], idx[r, v], idx[r + 1, v]), (idx[r, u], idx[r + 1, v], idx[r + 1, u])]
        T = np.array(T); mid = np.concatenate([pos, al]); nn = np.cross(mid[T[:, 1]] - mid[T[:, 0]], mid[T[:, 2]] - mid[T[:, 0]]); out = (nn[:k * 2] * np.repeat(rad, 2, 0)).sum()
        if out < 0: T = T[:, [0, 2, 1]]
        w = c["BW"][skin][tr.query(al)[1]]; b = np.tile(a["wgt"][l], (len(rings) - 1, 1)); mix = np.repeat(np.clip(np.array([p[0] for p in prof[1:]]), 0, 1) * .75, k)[:, None]; w = w * mix + b * (1 - mix)
        first = {}  # one uv for the whole height: the ribbed or plain band next to the neck
        for x, y in zip(tri.ravel(), a["tuv"].ravel()): first.setdefault(x, y)
        cu = a["uv"][[first[x] for x in l]]; step = a["uv"].mean(0) * 0; nu = np.concatenate([a["uv"]] + [cu + step] * (len(rings) - 1)); ui = np.concatenate([np.array([first[x] for x in l])[None], len(a["uv"]) + np.arange(len(al)).reshape(-1, k)]); look = {int(x): int(y) for x, y in zip(idx.ravel(), ui.ravel())}; TU = np.array([[look[int(x)] for x in t] for t in T])
        a.update(pos=mid, tri=np.concatenate([tri, T]), uv=nu, tuv=np.concatenate([a["tuv"], TU]), wgt=np.concatenate([a["wgt"], w / w.sum(1, keepdims=True)]))
    return f


def no_sleeves(a, c):
    """Cuts the sleeves off at the shoulder seam: a body warmer."""
    arm = sum(a["wgt"][:, c["bone"](f"{n}_{s}")] for n in ("upperarm", "upperarm_twist", "lowerarm", "lowerarm_twist", "hand") for s in "rl"); s, e = c["G"]["upperarm_r"][:3, 3], c["G"]["lowerarm_r"][:3, 3]; d = unit(e - s); P = a["pos"]; h = (np.stack([np.abs(P[:, 0]), P[:, 1], P[:, 2]], 1) - s) @ d - .018; off = (arm > .12) & (h > 0); t = a["tri"]; keep = ~off[t].any(1); a["tri"], a["tuv"] = t[keep], a["tuv"][keep]
    side = np.sign(P[:, 0]); edge = [i for l in loops(a["tri"]) for i in l if abs(P[i, 0]) > .1 and P[i, 1] > s[1] - .17 and arm[i] > .04]; D = np.stack([side * d[0], np.full(len(P), d[1]), np.full(len(P), d[2])], 1); P = P.copy(); k = np.array(edge, int); P[k] -= D[k] * (h[k] * np.clip(arm[k] / .3, 0, 1) * .9)[:, None]; a["pos"] = P


def even_hem(down=0.0):
    """A skirt that hangs level, let down by `down`."""
    def f(a, c):
        p = a["pos"].copy(); l = min((x for x in loops(a["tri"]) if len(x) > 12), key=lambda x: p[x][:, 1].mean()); q = p[l]; m = q.mean(0); ang = lambda v: np.arctan2(v[:, 0] - m[0], v[:, 2] - m[2]); A = ang(q); o = np.argsort(A); hem = np.interp(ang(p), A[o], q[o, 1], period=2 * np.pi); want = np.median(q[:, 1]) - down; top = p[:, 1].max(); w = np.clip((top - .12 - p[:, 1]) / np.maximum(top - .12 - hem, .05), 0, 1); p[:, 1] += (want - hem) * w
        front = np.clip((.4 - np.abs(p[:, 0]) / .1), 0, 1) * 0; a["pos"] = p
    return f


# ---------------------------------------------------------------- hats and glasses
def shell(c, dirs, extra):
    """How far the skull (with a little hair) reaches from its middle in each direction."""
    head = c["skin"][c["g"][c["skin"]][:, 1] > c["G"]["head"][1, 3]]; q = c["g"][head]; o = (c["G"]["eye_r"][:3, 3] + c["G"]["eye_l"][:3, 3]) / 2 + np.array([0, .035, .085]); d = unit(q - o); r = np.linalg.norm(q - o, axis=1); t = cKDTree(d); dist, i = t.query(dirs, k=12); w = np.exp(-(dist / .16) ** 2) + 1e-6; return o, (r[i] * w).sum(1) / w.sum(1) + extra


def hat(kind="cap", tilt=0.0, up=0.0):
    """cap: baseball cap. flat: flat cap of wool. beanie: knitted hat."""
    def f(c):
        A, R = 40, 14; az = np.arange(A) / A * 2 * np.pi; low = dict(cap=-2, flat=2, beanie=-9)[kind]; el = np.radians(np.linspace(low, 90, R)); D = np.array([[np.sin(a) * np.cos(e), np.sin(e), -np.cos(a) * np.cos(e)] for e in el for a in az]); o, r = shell(c, D, dict(cap=.013, flat=.016, beanie=.011)[kind]); r = r.reshape(R, A)
        for _ in range(3): r = (np.roll(r, 1, 1) + np.roll(r, -1, 1) + r * 2) / 4
        for _ in range(2): r[1:-1] = (r[:-2] + r[2:] + 2 * r[1:-1]) / 4
        r[-1] = r[-2].mean() * .995; e = np.degrees(el)[:, None]; fr = np.cos(az)[None]
        if kind == "cap": r = r + .012 * np.exp(-((e - 48) / 28) ** 2) * (.6 + .5 * fr)
        if kind == "flat": r = r * (1 - .10 * np.clip((e - 40) / 50, 0, 1)) + (.020 * np.exp(-((e - 24) / 16) ** 2)) * (.7 + .5 * fr)
        if kind == "beanie": r = r + .006 * np.exp(-((e + 2) / 9) ** 2)
        P = (D.reshape(R, A, 3) * r[..., None]).reshape(-1, 3); uv = np.array([[a / A, .06 + .50 * i / (R - 1)] for i in range(R) for a in range(A + 1)]); T, U = [], []
        for i in range(R - 1):
            for a in range(A):
                b = (a + 1) % A; q = (i * A + a, i * A + b, (i + 1) * A + b, (i + 1) * A + a); k = (i * (A + 1) + a, i * (A + 1) + a + 1, (i + 1) * (A + 1) + a + 1, (i + 1) * (A + 1) + a); T += [(q[0], q[2], q[1]), (q[0], q[3], q[2])]; U += [(k[0], k[2], k[1]), (k[0], k[3], k[2])]
        # the inside edge, so nobody looks through
        n0 = len(P); inner = P[:A] * .94 + np.array([0, .012, 0]); P = np.concatenate([P, inner]); u0 = len(uv); uv = np.concatenate([uv, np.array([[a / A, .02] for a in range(A + 1)])])
        for a in range(A): b = (a + 1) % A; T += [(a, b, n0 + b), (a, n0 + b, n0 + a)]; U += [(a, a + 1, u0 + a + 1), (a, u0 + a + 1, u0 + a)]
        if kind != "beanie":  # the peak
            wide, long_, m, k = (1.0, .072, 16, 6) if kind == "cap" else (.92, .040, 16, 5); base = np.linspace(-wide, wide, m + 1); B = np.array([[np.interp(x % (2 * np.pi), np.append(az, 2 * np.pi), np.append(P[:A, j], P[0, j])) for j in range(3)] for x in base]); top = []
            for s in (0, 1):
                for i in range(k + 1):
                    t = i / k; out = np.stack([np.sin(base) * .30, base * 0, -np.ones_like(base)], 1); L = long_ * np.sqrt(np.clip(1 - (base / wide) ** 2 * .93, 0, 1)); q = B + out * (L * t)[:, None]; q[:, 1] += -(.020 if kind == "cap" else .016) * t - .010 * (base / wide) ** 2 * t + (.0025 if s == 0 else -.0005) * (1 - t * .6); top.append(q)
            n0 = len(P); P = np.concatenate([P] + top); u0 = len(uv); uv = np.concatenate([uv] + [np.stack([np.linspace(.05, .95, m + 1), np.full(m + 1, .62 + .34 * i / k)], 1) for s in (0, 1) for i in range(k + 1)])
            at = lambda s, i, j: s * (k + 1) * (m + 1) + i * (m + 1) + j
            for s in (0, 1):
                for i in range(k):
                    for j in range(m):
                        q = [at(s, i, j), at(s, i + 1, j), at(s, i + 1, j + 1), at(s, i, j + 1)]; q = q if s == 0 else q[::-1]
                        for x in ((0, 2, 1), (0, 3, 2)): T.append(tuple(n0 + q[y] for y in x)); U.append(tuple(u0 + q[y] for y in x))
            for j in range(m): q = [at(0, k, j), at(1, k, j), at(1, k, j + 1), at(0, k, j + 1)]; T += [tuple(n0 + q[y] for y in (0, 2, 1)), tuple(n0 + q[y] for y in (0, 3, 2))]; U += [tuple(u0 + q[y] for y in (0, 2, 1)), tuple(u0 + q[y] for y in (0, 3, 2))]
        if tilt: a = np.radians(tilt); P = P @ np.array([[1, 0, 0], [0, np.cos(a), np.sin(a)], [0, -np.sin(a), np.cos(a)]])
        P = P + o + np.array([0, up, 0]); T = np.array(T); mid = P[T].mean(1) - o; c["hat"] = (P[:A * R].copy(), np.array([t for t in T if max(t) < A * R]), P[:A].copy()); w = np.zeros((len(P), c["BW"].shape[1])); w[:, c["bone"]("head")] = 1
        return [("hair", dict(pos=P, tri=T, uv=uv, tuv=np.array(U), wgt=w, name="hat_" + kind))]
    return f


def glasses(w=.052, h=.040, thick=.0019, square=2.6, drop=.0):
    """Two rims, bridge and sides around this person's own eyes, down on the nose."""
    def f(c):
        r, l = c["G"]["eye_r"][:3, 3], c["G"]["eye_l"][:3, 3]; g, skin = c["g"], c["skin"]; mid = (r + l) / 2; face = g[skin]; z = lambda x, y: face[(np.abs(face[:, 0] - x) < .006) & (np.abs(face[:, 1] - y) < .006) & (face[:, 2] < mid[2] + .03)][:, 2].min(initial=mid[2] - .012); y0 = mid[1] - .004 - drop; plane = min(z(0, y0 + .004) + .004, mid[2] - .021); half = abs(r[0] - l[0]) / 2; parts, L = [], []
        def tube(P, k, closed, flat=1.0):
            P = np.array(P); n = len(P); d = unit((np.roll(P, -1, 0) - np.roll(P, 1, 0)) if closed else np.gradient(P, axis=0)); up = np.array([0, 0, 1.]) if closed else np.array([0, 1., 0]); s = unit(np.cross(d, up)); u = np.cross(s, d); K = 6; a = np.arange(K) / K * 2 * np.pi; V = (P[:, None] + s[:, None] * (np.cos(a) * k)[None, :, None] + u[:, None] * (np.sin(a) * k * flat)[None, :, None]).reshape(-1, 3); T = []
            for i in range(n if closed else n - 1):
                for j in range(K): x = lambda i_, j_: (i_ % n) * K + j_ % K; T += [(x(i, j), x(i + 1, j + 1), x(i + 1, j)), (x(i, j), x(i, j + 1), x(i + 1, j + 1))]
            parts.append((V, np.array(T)))
        for sg, e in ((1, r), (-1, l)):
            cx = sg * max(half, w / 2 + .008); a = np.linspace(0, 2 * np.pi, 28, endpoint=False); q = 2 / square; X, Y = np.sign(np.cos(a)) * np.abs(np.cos(a)) ** q * w / 2, np.sign(np.sin(a)) * np.abs(np.sin(a)) ** q * h / 2; Y = Y * (1 + .10 * X * sg / w * 2); rim = np.stack([cx + X, y0 + Y, plane + (np.abs(cx + X) / .07) ** 2 * .009], 1); tube(rim, thick, True); m = rim.mean(0); L.append((np.concatenate([[m], rim]), np.array([(0, 1 + (i + 1) % 28, 1 + i) for i in range(28)])))
            ear = face[np.argmax(np.where((np.abs(face[:, 1] - mid[1]) < .03) & (face[:, 2] > mid[2] + .05) & (face[:, 2] < mid[2] + .12), face[:, 0] * sg, -1))]; side = np.array([cx + sg * w / 2, y0 + h * .22, plane + ((abs(cx) + w / 2) / .07) ** 2 * .009]); hinge = side + np.array([sg * .004, 0, .006]); ex = max(abs(ear[0]) - .010, abs(hinge[0]) - .002); end = np.array([sg * ex, mid[1] + .012, mid[2] + .088]); tube([side, hinge, hinge * .6 + end * .4 + np.array([sg * .003, 0, 0]), hinge * .2 + end * .8 + np.array([sg * .001, 0, 0]), end, end + np.array([-sg * .002, -.012, .014]), end + np.array([-sg * .004, -.030, .020])], thick * .8, False, 1.5)
        b = half - w / 2; b = max(b, .008); tube([[-b, y0 + h * .16, plane + .0005], [-b * .5, y0 + h * .27, plane - .002], [0, y0 + h * .30, plane - .003], [b * .5, y0 + h * .27, plane - .002], [b, y0 + h * .16, plane + .0005]], thick, False); out = []
        for name, q in (("frame", parts), ("lens", L)):
            o, V, T = 0, [], []
            for p, t in q: V.append(p); T.append(t + o); o += len(p)
            V, T = np.concatenate(V), np.concatenate(T); wg = np.zeros((len(V), c["BW"].shape[1])); wg[:, c["bone"]("head")] = 1; out.append(("hair", dict(pos=V, tri=T, uv=np.zeros((len(V), 2)), tuv=T, wgt=wg, name=name)))
        return out
    return f


# ---------------------------------------------------------------- short hair and beards: thin layers over the skin
def spot(avg):
    """Where hair can grow, 0..1 for every base vertex, on the average head: x to the side, y from the eyes up, z from the eyes back."""
    x, y, z = np.abs(avg[:, 0]), avg[:, 1], avg[:, 2]; s = lambda a, b, v: np.clip((v - a) / (b - a), 0, 1); ahead = s(.012, .0, z)
    lip = s(-.049, -.054, y) * s(-.0665, -.0625, y) * s(.031, .024, x) * ahead; under = s(-.079, -.083, y) * s(-.097, -.090, y) * s(.020, .010, x) * ahead; chin = s(-.083, -.090, y) * s(-.122, -.112, y) * s(.034, .024, x) * s(.035, .02, z); sides = s(.022, .027, x) * s(.038, .031, x) * s(-.055, -.062, y) * s(-.1, -.09, y) * s(.02, .01, z)
    top = -.064 + .74 * np.clip(z, 0, .07); cheek = s(.024, .034, x) * s(top + .004, top - .008, y) * s(-.124, -.112, y) * s(.076, .064, z); burn = s(.050, .058, x) * s(.012, .0, y) * s(-.07, -.05, y) * s(.034, .044, z) * s(.070, .062, z)
    lobe = 1 - s(.0705, .0735, x) * s(.046, .054, z); cheek, burn = cheek * lobe, burn * lobe  # nothing grows on ears
    full = np.maximum.reduce([lip, under, chin, cheek, sides, burn])
    return dict(moustache=lip, goatee=np.maximum.reduce([lip, under, chin, sides]), burns=burn, full=full, **scalp(avg))


def scalp(avg):
    """Where the hair of the head grows: all of it, short at the sides (fade), and what is left when the top has gone (horseshoe)."""
    x, y, z = np.abs(avg[:, 0]), avg[:, 1], avg[:, 2]; s = lambda a, b, v: np.clip((v - a) / (b - a), 0, 1); line = np.interp(z, [-.03, .0, .02, .034, .044, .054, .062, .072, .098, .108, .122, .2], [.078, .070, .056, .030, .0, -.030, -.026, .024, .024, -.012, -.050, -.060]) - .05 * np.clip(.045 - x, 0, .045) * 0
    peak = np.where(z < .035, .066 - .55 * np.clip(x - .035, 0, .03) * 0, line); edge = np.where(z < .03, .064 + .10 * np.clip(x - .02, 0, .04), line); ear = (x > .0755) & (z > .058) & (z < .12) & (y < .026) & (y > -.06); all_ = s(edge - .004, edge + .007, y) * ~ear * (z > -.05) * (y > -.075); top = s(.062, .046, y + .10 * np.clip(.1 - z, 0, .1)) * s(.040, .056, z)
    return dict(scalp=all_, fade=all_ * (.45 + .55 * s(.02, .06, y)), horseshoe=all_ * top)


def region(where, c, size=1024):
    """The picture that says how thick the hair grows, on the skin's own layout: everybody shares the head's layout, so one per style is enough. The edge is frayed."""
    import os; from PIL import Image; import raster, noise, imports
    path = f"native/assets/people/tex/fur_{where}.png"
    if os.path.exists(path): return
    T_, U = c["face_tri"]; f, b, _ = raster.raster(c["uv_head"] * size, U, size, size, pad=2.0); m = f >= 0; P = (c["avg"][T_][f[m]] * b[m][..., None]).sum(1); q = np.stack([np.abs(P[:, 0]), P[:, 1], P[:, 2]], 1); fine = np.stack([noise.fbm(P / .0045 + k * 17, 3, 5 + k) - .5 for k in range(3)], 1); wide = np.stack([noise.fbm(P / .018 + k * 9, 2, 25 + k) - .5 for k in range(3)], 1)
    k = np.mean([spot(P + fine * .011 + wide * .010 + np.array([dx, dy, 0.]) * .0035)[where] for dx, dy in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1), (1.4, 1.4), (-1.4, -1.4), (1.4, -1.4), (-1.4, 1.4))], 0); out = np.zeros((size, size)); out[m] = k; Image.fromarray((np.clip(out, 0, 1) * 255).astype(np.uint8)).resize((512, 512), Image.LANCZOS).save(path); imports.stub(path)


def growth(where, length=.006, layers=5, name="fur", density=1.0):
    """Hair as layers over the skin. `where` is a name from spot() or a function of (avg, c) giving 0..1 per base vertex."""
    def f(c):
        m = spot(c["avg"])[where] if isinstance(where, str) else where(c["avg"], c); T, U = c["face_tri"]; region(where, c); ok = (m[T] > .02).any(1); near = np.zeros(len(m), bool); near[T[ok]] = True; ok = near[T].any(1); T, U = T[ok], U[ok]; name = "fur_" + where; w_ = m.copy()
        for _ in range(3): a_, n_ = np.zeros_like(m), np.full(len(m), 1e-9); [(np.add.at(a_, T[:, i], w_[T[:, j]]), np.add.at(n_, T[:, i], 1)) for i, j in ((0, 1), (1, 2), (2, 0), (1, 0), (2, 1), (0, 2))]; w_ = .5 * w_ + .5 * a_ / n_
        m = w_; out = []; vi = np.unique(T); back = -np.ones(len(c["g"]), int); back[vi] = np.arange(len(vi)); ui = np.unique(U); bu = -np.ones(U.max() + 1, int); bu[ui] = np.arange(len(ui)); P, n = c["g"][vi], c["nrm"][vi]; w = m[vi]; down = np.array([0, -1., 0]) - n * (n @ np.array([0, -1., 0]))[:, None]
        V, Ts, Us, UV, UV2, k0, u0 = [], [], [], [], [], 0, 0; lay = (np.arange(layers) + .35) / layers; D = []
        for t in lay: off = (n * (length * t) + down * (length * .7 * t * t)) * np.clip(w * 1.6, .12, 1)[:, None] + n * .0004; V.append(P + off); Ts.append(back[T] + k0); k0 += len(P); D.append(vi)
        pos = np.concatenate(V); tri = np.concatenate(Ts); src = np.concatenate(D); uvv = c["uv_head"][ui]; first = np.zeros(len(vi), int); first[back[T].ravel()] = bu[U].ravel(); uv = np.tile(uvv, (layers, 1)); tuv = np.concatenate([bu[U] + i * len(ui) for i in range(layers)]); wu = np.zeros(len(ui)); wu[bu[U].ravel()] = w[back[T]].ravel(); uv2 = np.concatenate([np.stack([np.full(len(ui), t), wu], 1) for t in lay])
        still = where in ("scalp", "fade", "horseshoe")  # the top of the head does not move with the face
        return [("hair" if still else "head", dict(pos=pos, tri=tri, uv=uv, tuv=tuv, wgt=c["BW"][src], name=name, uv2=uv2, morphs=None if still else {k: pos + (q - c["g"])[src] for k, q in c["mg"].items()}))]
    return f
