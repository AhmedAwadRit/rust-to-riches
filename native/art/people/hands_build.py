"""Builds assets/people/hands.glb and its textures: both arms in the sleeves of a work jacket, with gloves to put on.

  python native/art/people/hands_build.py [--tex 2048] [--no-tex]      (plain Python with numpy, scipy and Pillow; Blender is not needed)
"""
import argparse, os
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
import glb, hand_geo as H, hand_tex as T, noise as N, subdiv

OUT = "native/assets/people"
BUDGET = 2700     # hand and forearm, quads or their equal, per side
CUFF_AT = 0.098   # where the rolled cuff ends, meters up from the wrist
CUFF_LONG = 0.058
RINGS, AROUND = 40, 30


def adaptive(budget=BUDGET):
    """The coarse arm with extra faces only where it is round enough to show corners."""
    A0, A1 = H.arm(0), H.arm(1); fv, ft = A0["fv"], A0["ft"]; n, m = len(A0["pos"]), len(A0["uv"]); p = A0["pos"]
    e, fe, cnt = subdiv.edges(fv); _, fte, _ = subdiv.edges(ft); ne = len(e); nte = fte.max() + 1
    fn = H.unit(np.cross(p[fv[:, 2]] - p[fv[:, 0]], p[fv[:, 3]] - p[fv[:, 1]])); size = np.linalg.norm(p[fv] - np.roll(p[fv], -1, 1), axis=2).mean(1)
    pair = np.full((ne, 2), -1)
    for k in range(4):
        for f, g in enumerate(fe[:, k]):
            pair[g, 0 if pair[g, 0] < 0 else 1] = f
    bend = np.zeros(ne); ok = pair[:, 1] >= 0; bend[ok] = np.arccos(np.clip((fn[pair[ok, 0]] * fn[pair[ok, 1]]).sum(1), -1, 1))
    err = bend[fe].max(1) * size
    A1["coarse"], A1["bones"] = A0, A1["bones"]; T.nails(A1); uv, keep1, old = T.layout(A1); keep = keep1.reshape(-1, 4).all(1)
    err[~keep] = -1; k = max(0, (budget - keep.sum()) // 3); fine = np.zeros(len(fv), bool); fine[np.argsort(-err)[:k]] = True; fine &= keep
    split = np.zeros(ne, bool); split[fe[fine].reshape(-1)] = True
    tri, tuv = [], []
    for f in np.nonzero(keep)[0]:
        if fine[f]:
            c, tc = n + ne + f, m + nte + f
            for i in range(4):
                a = [fv[f, i], n + fe[f, i], c, n + fe[f, i - 1]]; b = [ft[f, i], m + fte[f, i], tc, m + fte[f, i - 1]]
                tri += [[a[0], a[1], a[2]], [a[0], a[2], a[3]]]; tuv += [[b[0], b[1], b[2]], [b[0], b[2], b[3]]]
        else:
            a, b = [], []
            for i in range(4):
                a.append(fv[f, i]); b.append(ft[f, i])
                if split[fe[f, i]]:
                    a.append(n + fe[f, i]); b.append(m + fte[f, i])
            if len(a) == 4:
                q = [(0, 1, 2), (0, 2, 3)] if np.linalg.norm(p[a[0]] - p[a[2]]) < np.linalg.norm(p[a[1]] - p[a[3]]) else [(0, 1, 3), (1, 2, 3)]
                tri += [[a[i] for i in t] for t in q]; tuv += [[b[i] for i in t] for t in q]
            else:
                c, tc = n + ne + f, m + nte + f
                tri += [[a[i], a[(i + 1) % len(a)], c] for i in range(len(a))]; tuv += [[b[i], b[(i + 1) % len(b)], tc] for i in range(len(b))]
    tri, tuv = np.array(tri), np.array(tuv); nrm = glb.normals(A1["pos"], glb.tris(A1["fv"]))
    print("arm: %d of %d faces refined, %d triangles" % (fine.sum(), keep.sum(), len(tri)))
    return A1, uv, keep1, old, tri, tuv, nrm


def surface(pos, nrm, uv, w, tri, tuv, mat):
    k = np.stack([tri.reshape(-1), tuv.reshape(-1)], 1); u, inv = np.unique(k, axis=0, return_inverse=True); t = inv.reshape(-1, 3); v, x = u[:, 0], u[:, 1]
    j, ww = glb.top4(w[v]); return dict(pos=pos[v], nrm=nrm[v], uv=uv[x], tri=t, jnt=j, wgt=ww, tan=glb.tangents(pos[v], nrm[v], uv[x], t), mat=mat)


def both(s, bones):
    """The right side and its mirror image in one surface. Left bones follow the right ones in the list."""
    M = np.array([-1, 1, 1]); n = len(s["pos"]); out = dict(mat=s["mat"])
    out["pos"] = np.concatenate([s["pos"], s["pos"] * M]); out["nrm"] = np.concatenate([s["nrm"], s["nrm"] * M]); out["uv"] = np.concatenate([s["uv"]] * 2)
    out["tan"] = np.concatenate([s["tan"], s["tan"] * [-1, 1, 1, -1]]); out["tri"] = np.concatenate([s["tri"], s["tri"][:, ::-1] + n])
    out["jnt"] = np.concatenate([s["jnt"], np.where(s["wgt"] > 0, s["jnt"] + bones, bones)]); out["wgt"] = np.concatenate([s["wgt"]] * 2); return out


# ---------------------------------------------------------------- the sleeve
def fold(s, a):
    """Height of the cloth in mm at distance s (mm from the wrist) and angle a (0 at the back of the arm)."""
    c = np.stack([np.cos(a) * 9, np.sin(a) * 9, s / 26], -1); q = np.stack([np.cos(a) * 1.6, np.sin(a) * 1.6, s / 22 + .35 * np.sin(a * 1 + 1)], -1)
    ridge = lambda x: 1 - np.abs(2 * x - 1)
    push = np.exp(-((s - 176) / 26) ** 2)          # cloth pushed up behind the rolled cuff
    elbow = np.exp(-((s - 262) / 48) ** 2) * (.55 + .45 * np.cos(a + np.pi))  # the inside of the elbow
    h = 7.0 * push * (ridge(N.value(q * [1, 1, 1.25], 3)) - .45) + 7.5 * elbow * (ridge(N.value(q * [.8, .8, 1.1], 8)) - .5)
    long = np.stack([np.cos(a) * 2.2 + s / 160, np.sin(a) * 2.2, s / 95], -1); h += 5.0 * (ridge(N.fbm(long, 2, 12)) - .55) * np.clip((s - 170) / 60, 0, 1)
    return h + .5 * (N.fbm(c * .45, 3, 15) - .5)


def sleeve(A):
    R = {n: m for n, _, m in A["bones"]}; sh, el, wr = R["upperarm"][:3, 3], R["lowerarm"][:3, 3], R["hand"][:3, 3]
    L1, L2 = np.linalg.norm(el - wr), np.linalg.norm(sh - el); d1, d2 = H.unit(el - wr), H.unit(sh - el); z1, z2 = R["lowerarm"][:3, 2], R["upperarm"][:3, 2]
    def axis(s):  # s meters up from the wrist: center, direction, back of the arm; the elbow is a soft bend
        t = np.clip((s - L1 + .05) / .10, 0, 1); t = t * t * (3 - 2 * t); d = H.unit(d1 * (1 - t)[..., None] + d2 * t[..., None]); z = z1 * (1 - t)[..., None] + z2 * t[..., None]; z = H.unit(z - d * (z * d).sum(-1, keepdims=True))
        step = np.arange(0, s.max() + .001, .001); tt = np.clip((step - L1 + .05) / .10, 0, 1); tt = tt * tt * (3 - 2 * tt); dd = H.unit(d1 * (1 - tt)[:, None] + d2 * tt[:, None]); path = wr + np.concatenate([[[0, 0, 0]], np.cumsum(dd[:-1] * .001, 0)])
        return np.stack([np.interp(s, step, path[:, i]) for i in range(3)], -1), d, z
    end = L1 + L2 - .035; sg = np.linspace(.03, end, 60); c, d, z = axis(sg); x = np.cross(d, z)
    # how thick the arm is, all round
    ang = np.linspace(-np.pi, np.pi, 24, endpoint=False); skin = np.zeros((60, 24)); P = A["pos"]
    for i in range(60):
        q = P - c[i]; near = np.abs(q @ d[i]) < .012; r = np.hypot(q[near] @ z[i], q[near] @ x[i]); aa = np.arctan2(q[near] @ x[i], q[near] @ z[i]); far = r < .085
        for k in range(24):
            m = far & (np.abs((aa - ang[k] + np.pi) % (2 * np.pi) - np.pi) < .3); skin[i, k] = r[m].max() if m.any() else np.nan
    for i in range(60):
        bad = np.isnan(skin[i]); skin[i, bad] = np.nanmean(skin[i]) if not bad.all() else np.nan
    skin = ndi.gaussian_filter(np.where(np.isnan(skin), np.nanmean(skin), skin), [1.5, 1.2], mode=["nearest", "wrap"])
    def skin_r(s, a):
        i = np.interp(s, sg, np.arange(60)); k = (a + np.pi) / (2 * np.pi) * 24; return ndi.map_coordinates(np.pad(skin, ((0, 0), (0, 1)), mode="wrap"), [i, k % 24], order=1, mode="nearest")
    a0 = np.linspace(-np.pi, np.pi, AROUND + 1); lo, hi = CUFF_AT, CUFF_AT + CUFF_LONG
    round_ = lambda s: 0.5 * skin_r(s, 0 * s) + 0.5 * skin_r(s, 0 * s + np.pi / 2)
    def loose(s, a):  # the sleeve hangs away from the arm, more below than above
        r = .55 * skin_r(s, a) + .45 * np.mean([skin_r(s, a * 0 + k) for k in ang[::3]], 0); return r + .0105 + .004 * np.clip((s - hi) / .1, 0, 1)
    rows = []  # (s, radius offset from `loose`, texture v, kind) from inside the cuff, over it, up the arm
    cuff = [(lo + .045, -.0062, .000), (lo + .020, -.0052, .035), (lo + .004, -.0030, .062), (lo + .0006, .0004, .070), (lo, .0034, .076), (lo + .0016, .0060, .083), (lo + .006, .0073, .092), (lo + .020, .0082, .125), (lo + .0205, .0066, .129),
            (lo + .034, .0072, .160), (lo + .050, .0068, .196), (hi - .0025, .0056, .206), (hi, .0034, .212), (hi - .0008, .0008, .218), (hi - .006, -.0012, .226)]
    body = [(s, 0, .23 + .77 * (s - hi + .006) / (end - hi + .006)) for s in np.concatenate([np.linspace(hi + .002, hi + .075, 11), np.linspace(hi + .085, end, RINGS - 27)])]
    rows = cuff + body; pos, uv, sv, kind = [], [], [], []
    for i, (s, off, v) in enumerate(rows):
        s_ = np.full(AROUND + 1, s); wob = .0022 * np.sin(a0 + 1.1) + .0012 * np.sin(2 * a0 + .4) if i < len(cuff) else 0; s_ = s_ + wob; cc, dd, zz = axis(s_); xx = np.cross(dd, zz)
        soft = np.clip((s - hi + .004) / .02, 0, 1); r = loose(s_, a0) + off + fold(s_ * 1000, a0) / 1000 * soft + (1 - soft) * .0012 * (N.value(np.stack([np.cos(a0) * 2, np.sin(a0) * 2, 0 * a0 + s * 30], -1), 5) - .5)
        if i >= len(cuff):
            r = np.maximum(r, skin_r(s_, a0) + .003)
        pos.append(cc + zz * (np.cos(a0) * r)[:, None] + xx * (np.sin(a0) * r)[:, None]); uv.append(np.stack([(a0 + np.pi) / (2 * np.pi), 0 * a0 + v], 1)); sv.append(s_); kind.append(np.full(AROUND + 1, i < len(cuff)))
    pos, uv, sv, kind = np.array(pos), np.array(uv), np.array(sv), np.array(kind); n, k = pos.shape[:2]; q = np.arange(n * k).reshape(n, k)
    f = np.stack([q[:-1, :-1], q[:-1, 1:], q[1:, 1:], q[1:, :-1]], -1).reshape(-1, 4); tri = glb.tris(f)
    P_ = pos.reshape(-1, 3); weld = q.copy(); weld[:, -1] = weld[:, 0]; nr = glb.normals(P_, weld.reshape(-1)[tri]); nr = nr[weld.reshape(-1)]
    mid = P_[tri].mean(1); outward = np.einsum("ij,ij->i", np.cross(P_[tri[:, 1]] - P_[tri[:, 0]], P_[tri[:, 2]] - P_[tri[:, 0]]), mid - axis(sv.reshape(-1)[tri].mean(1))[0])
    if np.median(outward[len(outward) // 3:]) < 0:
        tri = tri[:, ::-1]; nr = -nr
    # weights: along the arm only, the cuff stiff
    s = np.where(kind, lo + .02, sv).reshape(-1); W = np.zeros((len(s), len(A["bones"]))); ix = A["idx"]
    up = np.clip((s - L1 + .055) / .11, 0, 1); W[:, ix["upperarm"]] = np.maximum(0, 2 * up - 1); W[:, ix["elbow_half"]] = 1 - np.abs(2 * up - 1); low = np.maximum(0, 1 - 2 * up)
    tw = np.clip((.17 - s) / .12, 0, 1) * .75; W[:, ix["twist"]] = low * tw; W[:, ix["lowerarm"]] = low * (1 - tw)
    j, w = glb.top4(W); print("sleeve:", len(tri), "triangles")
    return dict(pos=P_, nrm=nr, uv=uv.reshape(-1, 2), tri=tri, jnt=j, wgt=w, tan=glb.tangents(P_, nr, uv.reshape(-1, 2), tri), mat=1), dict(end=end, hi=hi, lo=lo)


def sleeve_tex(info, size=1024):
    """Folds finer than the mesh, seams and stitches (normal), and shade, wear, lining and stitch masks."""
    v, u = np.meshgrid((np.arange(size) + .5) / size, (np.arange(size) + .5) / size, indexing="ij"); a = u * 2 * np.pi - np.pi; hi, end, lo = info["hi"], info["end"], info["lo"]
    s = np.where(v > .23, hi - .006 + (v - .23) / .77 * (end - hi + .006), lo + np.abs(v - .076) / .154 * .06) * 1000; body = v > .222; h = np.where(body, fold(s, a), 0)
    h = np.concatenate([h, h, h], 1); h = (h - ndi.gaussian_filter(h, [10, 26])) [:, size:2 * size]; h = h * 1.0
    P = np.stack([np.cos(a) * 58, np.sin(a) * 58, s], -1); shade = (N.fbm(P / 30, 4, 2) - .5) * .5; h += (N.fbm(P / 7, 3, 9) - .5) * .5
    seam = np.abs(((a - 2.2 + np.pi) % (2 * np.pi)) - np.pi) * 58; run = body & True  # one felled seam down the back of the arm
    h += run * (1.0 * np.exp(-(np.maximum(seam - 4.5, 0) / 1.0) ** 2) - .5); st = np.zeros_like(h)
    for off in (-3.4, 3.4):
        d = ((a - 2.2 + np.pi) % (2 * np.pi) - np.pi) * 58 - off; k = np.exp(-(d / .45) ** 2) * ((s / 3.1) % 1 < .68) * run; h += .55 * k - .5 * np.exp(-(d / 1.1) ** 2) * run; st = np.maximum(st, k)
    for v0 in (.1235,):  # hem of the roll
        d = (v - v0 + .012) * 390; k = np.exp(-(d / .5) ** 2) * ((a * 58 / 3.1) % 1 < .68); h += .5 * k; st = np.maximum(st, k)
    mx = 2 * np.pi * 58 / size; my = np.where(body, (end - hi) * 1000 / .77, 390) / size; g = lambda q, ax: (np.roll(q, -1, ax) - np.roll(q, 1, ax)) / 2
    dx, dy = g(h, 1) / mx, g(h, 0) / my; dy[:2] = dy[-2:] = 0; dy[np.abs(v - .2225) < 2.5 / size] = 0; n = H.unit(np.stack([-dx, dy, np.ones_like(dx)], -1))
    inside = (v < .07) * 1.0; lining = ((v > .064) & (v < .2225)) * 1.0; curve = np.clip(-ndi.gaussian_laplace(np.where(body, fold(s, a), 0), 5) * 2.5, -1, 1)
    wear = np.clip(curve * .6 + np.exp(-((v - .078) / .006) ** 2) * .8 + np.exp(-((v - .205) / .006) ** 2) * .5, 0, 1) * (.4 + .6 * N.fbm(P / 5, 3, 33)); grime = np.clip((N.fbm(P / 24, 4, 44) - .52) * 3.2, 0, 1) * np.where(body, .7, 1) + np.clip(-curve, 0, 1) * .35
    to8 = lambda q: (np.clip(q, 0, 1) * 255 + .5).astype(np.uint8); save = lambda f, c, m: Image.fromarray(np.stack([to8(x) for x in c], -1), m).save(os.path.join(OUT, "tex", f))
    save("sleeve_n.png", [n[..., i] * .5 + .5 for i in range(3)], "RGB"); save("sleeve_m.png", [.5 + shade * .5 - inside * .2, wear, np.clip(grime, 0, 1), np.clip(lining * .6 + st * .4, 0, 1)], "RGBA")


def cloth_tile(size=256, threads=32):
    """Cotton twill, seamless: R G normal, B height, A how much a thread stands out."""
    y, x = np.meshgrid(np.arange(size), np.arange(size), indexing="ij"); t = size / threads; i, j = np.floor(x / t), np.floor(y / t); fx, fy = x / t - i - .5, y / t - j - .5
    over = ((i + j) % 4) < 2; r = np.random.default_rng(4); vx, vy = r.random(threads), r.random(threads)
    h = np.where(over, np.sqrt(np.clip(1 - (fx * 1.9) ** 2, 0, 1)) * (.8 + .4 * vx[i.astype(int)]), np.sqrt(np.clip(1 - (fy * 1.9) ** 2, 0, 1)) * (.55 + .4 * vy[j.astype(int)])); h = ndi.gaussian_filter(h, .8, mode="wrap"); g = lambda ax: (np.roll(h, -1, ax) - np.roll(h, 1, ax)) * 1.1
    n = H.unit(np.stack([-g(1), g(0), np.ones_like(h)], -1)); q = np.stack([n[..., 0] * .5 + .5, n[..., 1] * .5 + .5, h / h.max(), .5 * h / h.max() + .5 * r.random(h.shape)], -1); Image.fromarray((np.clip(q, 0, 1) * 255).astype(np.uint8), "RGBA").save(os.path.join(OUT, "tex", "twill.png"))


# ---------------------------------------------------------------- gloves
def glove(A, uv, tri, tuv, nrm):
    """Work gloves: the hand's own faces, thicker, without nails, ending in a knitted band past the wrist."""
    w = A["w"]; ix = A["idx"]; arm = w[:, [ix["lowerarm"], ix["twist"], ix["upperarm"], ix["elbow_half"]]].sum(1); y = (A["pos"] - dict((n, m) for n, _, m in A["bones"])["hand"][:3, 3]) @ dict((n, m) for n, _, m in A["bones"])["hand"][:3, 1]
    p = A["pos"].copy(); e, _, _ = subdiv.edges(A["fv"])
    for _ in range(6):  # iron out nails and knuckles
        s, c = np.zeros_like(p), np.zeros(len(p)); np.add.at(s, e[:, 0], p[e[:, 1]]); np.add.at(s, e[:, 1], p[e[:, 0]]); np.add.at(c, e.reshape(-1), 1); p = p * .5 + s / np.maximum(c, 1)[:, None] * .5
    n = glb.normals(p, glb.tris(A["fv"])); lost = ((A["pos"] - p) * n).sum(1); thick = .0016 + np.maximum(lost, 0); band = np.clip((.004 - y) / .012, 0, 1); p = p + n * (thick + .0008 * band)[:, None]
    end = -.055; keep = (y[tri] > end).any(1); n = glb.normals(p, glb.tris(A["fv"])); axis = dict((n_, m) for n_, _, m in A["bones"])["hand"][:3, 1]
    past = y < end; p[past] -= axis * (y[past] - end)[:, None]  # a straight hem
    p += n * (np.exp(-((y - end) / .004) ** 2) * .0009)[:, None]; return p, tri[keep], tuv[keep], n


if __name__ == "__main__":
    a = argparse.ArgumentParser(); a.add_argument("--tex", type=int, default=2048); a.add_argument("--no-tex", action="store_true"); a = a.parse_args(); os.makedirs(OUT + "/tex", exist_ok=True)
    A, uv, keep, old, tri, tuv, nrm = adaptive(); R = {n: m for n, _, m in A["bones"]}
    G = glb.Glb(); mats = [G.material("skin", (.7, .52, .42, 1), .55), G.material("sleeve", (.2, .25, .32, 1), .9), G.material("glove", (.25, .22, .18, 1), .85)]
    sl, info = sleeve(A); nb = len(A["bones"]); M = np.diag([-1., 1, 1, 1]); names = [n for n, _, _ in A["bones"]]
    bones = [("r_" + n, names.index(p) if p else -1, m) for n, p, m in A["bones"]] + [("l_" + n, nb + names.index(p) if p else -1, M @ m @ M) for n, p, m in A["bones"]]
    sk = G.skeleton(bones, "arms"); arm_only = A["w"][:, A["idx"]["hand"]:].sum(1) < .02
    H4 = R["hand"]; along = (A["pos"] - H4[:3, 3]) @ H4[:3, 1]; is_arm = (along[tri] < -.030).all(1)  # reaches 2 cm into the glove
    sf = lambda q: both(surface(A["pos"], nrm, uv, A["w"], tri[q], tuv[q], mats[0]), nb)
    G.mesh("skin_hands", [sf(~is_arm)], sk); G.mesh("skin_arms", [sf(is_arm)], sk); G.mesh("sleeves", [both(sl, nb)], sk)
    gp, gt, gu, gn = glove(A, uv, tri, tuv, nrm); G.mesh("gloves", [both(surface(gp, gn, uv, A["w"], gt, gu, mats[2]), nb)], sk); G.save(OUT + "/hands.glb")
    print("both arms: skin", len(tri) * 2, "sleeves", len(sl["tri"]) * 2, "gloves", len(gt) * 2)
    if not a.no_tex:
        cloth_tile(); sleeve_tex(info); T.bake(A, uv, keep, old, a.tex, OUT + "/tex")
