"""The simple versions of a person for a distance: one mesh, one surface, one baked picture.

  python native/art/people/far.py [id ...]      after make_people.py; without names: everybody

Writes out/<id>_far.bin with the meshes `mid` (from 8 m) and `far` (from 20 m), out/<id>_far.json, which says what lies where in it, and out/<id>_far.png: color, and how rough in alpha.
The colors repeat what the shaders in native/people do; whoever changes one of those changes `bake` too.
"""
import json, os, struct, subprocess, sys, tempfile, time
from functools import lru_cache
import numpy as np
from PIL import Image
from scipy.spatial import cKDTree

RAW, TEX, SIZE = "native/art/people/out", "native/assets/people/tex", 512
MID, FAR = 5600, 1760                                # triangles
TILE = dict(skin_head=224, skin_body=128, jacket_shirt=120, shoes=88, hair=96, eye=40, tights=16, frame=12, jeans=152, jeans_slim=152, trousers=152, track_pants=152, skirt=120)  # pixels; everything else is a top
WEAVE = dict(twill="twill.png", plain="weave_plain.png", knit="weave_knit.png", nylon="weave_nylon.png", fleece="weave_fleece.png")
ROUGH = dict(twill=.92, plain=.9, knit=.95, nylon=.42, fleece=1.0)
lin = lambda c: ((np.maximum(c, 0) + .055) / 1.055) ** 2.4 * (c > .04045) + c / 12.92 * (c <= .04045)
srgb = lambda c: np.where(c <= .0031308, c * 12.92, 1.055 * np.maximum(c, 1e-9) ** (1 / 2.4) - .055)
step = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
hexa = lambda s: lin(np.array([int(s.lstrip("#")[i:i + 2], 16) for i in (0, 2, 4)]) / 255)
grey = lambda c: (c @ np.array([.3, .59, .11]))[..., None]


@lru_cache(5)
def pic(n):
    a = np.asarray(Image.open(f"{TEX}/{n}")).astype(np.float32) / 255; a = a[..., None] if a.ndim == 2 else a
    return np.concatenate([a, np.ones(a.shape[:2] + (1,), np.float32)], -1) if a.shape[2] == 3 else a


def at(a, u, v):
    """Smooth look-up; u and v count from 0 to 1."""
    u, v = np.asarray(u, np.float32), np.asarray(v, np.float32); h, w = a.shape[:2]; x, y = np.clip(u, 0, 1) * w - .5, np.clip(v, 0, 1) * h - .5; i, j = np.floor(x).astype(int), np.floor(y).astype(int); f, g = (x - i)[..., None], (y - j)[..., None]
    q = lambda p, r: a[np.clip(r, 0, h - 1), np.clip(p, 0, w - 1)]
    return (q(i, j) * (1 - f) + q(i + 1, j) * f) * (1 - g) + (q(i, j + 1) * (1 - f) + q(i + 1, j + 1) * f) * g


def read(path):
    b = open(path, "rb").read(); n = struct.unpack("<I", b[12:16])[0]; J = json.loads(b[20:20 + n]); B = b[28 + n:]
    def acc(i):
        a = J["accessors"][i]; v = J["bufferViews"][a["bufferView"]]; t = {5126: "<f4", 5125: "<u4", 5123: "<u2", 5121: "u1"}[a["componentType"]]; k = dict(SCALAR=1, VEC2=2, VEC3=3, VEC4=4)[a["type"]]
        return np.frombuffer(B, t, a["count"] * k, v.get("byteOffset", 0) + a.get("byteOffset", 0)).reshape(-1, k)
    keys = dict(pos="POSITION", nrm="NORMAL", uv="TEXCOORD_0", uv2="TEXCOORD_1", jnt="JOINTS_0", wgt="WEIGHTS_0")
    return {J["materials"][p["material"]]["name"]: dict({k: acc(p["attributes"][q]).copy() for k, q in keys.items() if q in p["attributes"]}, tri=acc(p["indices"]).reshape(-1, 3).astype(int)) for m in J["meshes"] for p in m["primitives"]}


# ---------------------------------------------------------------- colors
def cloth(g, u, v):
    m = at(pic(g["m"]), u, v); a, b, c = hexa(g.get("a", "#aaaaaa")), hexa(g.get("b", "#959595")), hexa(g.get("c", "#e6e6e6")); w = pic(WEAVE[g.get("weave", "plain")])[..., 3].mean(); k = g.get("check", 0.); col = np.broadcast_to(a, u.shape + (3,)); mix = lambda x, y, t: x + (y - x) * t[..., None]
    if k:
        s = g.get("check_size", 9.); qx, qy = (u * s) % 1, (v * s) % 1; thin = lambda q: (np.abs(q - .25) < .022) * 1. + (np.abs(q - .75) < .014)
        col = mix(col, b, k * ((qx >= .5) * 1. + (qy >= .5)) * .5 * .875); col = mix(col, c, k * np.clip(thin(qx) + thin(qy), 0, 1) * .4 * .75)
    else: col = mix(col, b, m[..., 1])
    col = mix(col, c, m[..., 2]); r = m[..., :1]; col = col * (.24 + 1.52 * r) * (.82 + .36 * w); worn = g.get("worn", 0.)
    col = col + (col * .35 + .02) * worn * step(.5, .75, r); col = col + (np.array([.03, .026, .02]) - col) * worn * .4 * step(.5, .2, r)
    col = col * (1 + .6 * g.get("fuzz", 0.))  # as in person_cloth.gdshader
    return col, g.get("rough", ROUGH[g.get("weave", "plain")]) * (1 - m[..., 3]) + .35 * m[..., 3]


def warmth(L):
    if "warmth" in L: return L["warmth"]
    if "african" in L["skin"]: return .74 if L["skin"].startswith("old") else 1.05
    return 1.22 if L.get("years", 40) < 58 else .98


def skin(L, part, u, v):
    t = hexa(L.get("tint", "#ffffff")) * (np.array([.90, 1.08, 1.0]) if L["skin"].startswith("old_african") else 1.); c = lin(at(pic(f"skin_{L['skin']}_{part}.jpg"), u, v)[..., :3]) * t
    return np.maximum(grey(c) + (c - grey(c)) * warmth(L), 0), np.full(u.shape, .52)


def bake(k, L, u, v):
    if k in ("skin_head", "skin_body"): return skin(L, k[5:], u, v)
    if k == "eye":
        c = lin(at(pic(f"eye_{L.get('eye', 'brown')}.jpg"), u, v)[..., :3]); l = grey(c); c = c * (1.9 - .9 * step(.10, .45, l)) * step(-.02, .03, l); return (grey(c) + (c - grey(c)) * .68) * .72, np.full(u.shape, .35)
    if k == "hair":
        t = at(pic(f"hair_{L['hair']}.png"), u, v); h = hexa(L.get("hair_color", "#2a1d14")); r, g = t[..., :1], t[..., 1:2]; c = h * (.45 + .55 * np.clip(r * 1.4, 0, 1)) * (.7 + .6 * g) + h * step(.55, .95, r) * .9
        return c + (np.array([.50, .49, .47]) * (.5 + r) - c) * L.get("grey", 0.) * step(.35, .65, (r * 7.3 + g * 3.1) % 1), np.full(u.shape, .52)
    if k == "tights": return np.broadcast_to(hexa(L.get("tights", "#2a2422")), u.shape + (3,)), np.full(u.shape, .62)
    if k == "frame": return np.broadcast_to(hexa(L.get("frame", "#20180f")), u.shape + (3,)) * (.55 if L.get("frame_metal") else 1), np.full(u.shape, .35)
    if k == "shoes" and L["shoes"] != "sneaker": return lin(at(pic(L["shoes"] + ".jpg"), u, v)[..., :3]) * hexa(L.get("shoe_tint", "#ffffff")), np.full(u.shape, .6)
    g = dict(L["sneaker"], tex="sneaker", rough=.6) if k == "shoes" else L.get("hat", {}) if k.startswith("hat_") else L["cloth"].get(k, {}); return cloth(dict(g, m=g.get("tex", k) + "_m.png"), u, v)


def paint(img, uv, tri, src, uvs, ink):
    """Lays the hairs of eyebrows and lashes on the head's picture. uv: where each point sits on the head."""
    n = img.shape[0]; P = uv * n
    for t in tri:
        p = P[t]; lo, hi = np.floor(p.min(0)).astype(int).clip(0, n - 1), np.ceil(p.max(0)).astype(int).clip(0, n - 1); d = (p[1, 0] - p[0, 0]) * (p[2, 1] - p[0, 1]) - (p[2, 0] - p[0, 0]) * (p[1, 1] - p[0, 1])
        if abs(d) < 1e-6 or (hi - lo).max() > n // 6: continue
        x, y = np.meshgrid(np.arange(lo[0], hi[0] + 1) + .5, np.arange(lo[1], hi[1] + 1) + .5); b = ((x - p[0, 0]) * (p[2, 1] - p[0, 1]) - (p[2, 0] - p[0, 0]) * (y - p[0, 1])) / d; c = ((p[1, 0] - p[0, 0]) * (y - p[0, 1]) - (x - p[0, 0]) * (p[1, 1] - p[0, 1])) / d
        w = np.stack([1 - b - c, b, c], -1); inside = (w > -.02).all(-1); q = w @ uvs[t]; a = at(src, q[..., 0], q[..., 1]); k = (a[..., 3] * ink[1] * inside)[..., None]; s = img[lo[1]:hi[1] + 1, lo[0]:hi[0] + 1]; s += (ink[0] * (.7 + .8 * a[..., :1]) - s) * k


def on_head(q, H):
    """Where points close to the head lie on its picture."""
    t = H["pos"][H["tri"]]; near = cKDTree(t.mean(1)).query(q, 12)[1]; out = np.zeros((len(q), 2)); best = np.full(len(q), 9.)
    for k in range(near.shape[1]):
        i = near[:, k]; a, e, f = t[i, 0], t[i, 1] - t[i, 0], t[i, 2] - t[i, 0]; r = q - a; ee, ef, ff, re, rf = [(x * y).sum(1) for x, y in ((e, e), (e, f), (f, f), (r, e), (r, f))]; d = np.maximum(ee * ff - ef * ef, 1e-18)
        b, c = np.clip((ff * re - ef * rf) / d, 0, 1), np.clip((ee * rf - ef * re) / d, 0, 1); s = np.maximum(b + c, 1); b, c = b / s, c / s; g = np.linalg.norm(a + e * b[:, None] + f * c[:, None] - q, axis=1); m = g < best
        best[m] = g[m]; u = H["uv"][H["tri"][i]]; out[m] = (u[:, 0] * (1 - b - c)[:, None] + u[:, 1] * b[:, None] + u[:, 2] * c[:, None])[m]
    return out


# ---------------------------------------------------------------- one person
def shelves(want):
    """Places squares in the picture, the big ones first."""
    x = y = high = 0; at_ = {}
    for k, s in sorted(want.items(), key=lambda q: -q[1]):
        if x + s > SIZE: x, y, high = 0, y + high, 0
        if y + s > SIZE: return None
        at_[k] = (x, y, s); x += s; high = max(high, s)
    return at_


def make(n):
    S = read(f"{RAW}/{n}.glb"); L = json.load(open(f"{RAW}/{n}.json"))["look"]; H = S["skin_head"]; over = 768; g = ((np.arange(over) + .5) / over).astype(np.float32); u, v = np.meshgrid(g, g); head = bake("skin_head", L, u, v)[0].copy(); rough = np.full(u.shape + (1,), .6)
    for k in ("eyebrows", "eyelashes"):
        if k in S: c = hexa(L.get("hair_color", "#2a1d14")) * .7 if k == "eyebrows" else hexa("#0d0a08"); paint(head, on_head(S[k]["pos"], H), S[k]["tri"], pic((L.get("brows", "eyebrow001") if k == "eyebrows" else "eyelashes01") + ".png"), S[k]["uv"], (c, .9 if k == "eyebrows" else .5))
    for k in [k for k in S if k.startswith("fur_")]:  # beards and cropped hair: painted on, and the head grows by most of their thickness
        grown = step(0, .75, at(pic(k + ".png"), u, v)[..., 0]); c = hexa(L.get("fur_color", L.get("hair_color", "#2a1d14"))); q = L.get("fur_grey", L.get("grey", 0.)); c = c + (np.array([.60, .585, .56]) - c) * q * .5
        cover = (step(.45, .75, grown) * .96)[..., None]; head += (c * .60 - head) * cover; rough += (.95 - rough) * cover; F = S[k]; m = np.abs(F["uv2"][:, 0] - .65) < .2
        if m.any(): d, i = cKDTree(F["uv"][m]).query(H["uv"]); ok = (d < .012) & (step(0, .75, at(pic(k + ".png"), H["uv"][:, 0], H["uv"][:, 1])[..., 0]) > .5); move = F["pos"][m][i[ok]] - H["pos"][ok]; far_ = np.linalg.norm(move, axis=1) > .03; move[far_] = 0; H["pos"][ok] += move
    use = {k: S[k] for k in S if not k.startswith("fur_") and k not in ("eyebrows", "eyelashes", "teeth", "lens")}
    if "hair" in use:
        a = pic(f"hair_{L['hair']}.png")[..., 3:]; h = use["hair"]; w = np.array([[1, 1, 1], [4, 1, 1], [1, 4, 1], [1, 1, 4]]) / np.array([[3], [6], [6], [6]]); q = np.einsum("kj,njd->nkd", w, h["uv"][h["tri"]]); h["tri"] = h["tri"][at(a, q[..., 0], q[..., 1])[..., 0].mean(1) > .42]
    want = {k: TILE.get(k, 88 if k.startswith("hat_") else 200) for k in use}; want = dict({k: s if s < 40 else s * 13 // 10 for k, s in want.items()}, white=8); place = shelves(want)
    while place is None: want = {k: s if s < 40 else int(s * .96) for k, s in want.items()}; place = shelves(want)
    names_ = list(use); sheet = np.zeros((SIZE, SIZE, 4)); parts = []; o = 0; pad = 2
    for k, (x, y, s) in place.items():
        if k == "white": sheet[y:y + s, x:x + s] = 1; white = np.array([x + s / 2, y + s / 2]) / SIZE; continue  # for the simplest body, which has its colors in the points
        f = 2; g = ((np.arange(s * f) + .5) / f).astype(np.float32); g = (g - pad) / (s - 2 * pad); uu, vv = np.meshgrid(g, g)
        c, r = (at(head, uu, vv), at(rough, uu, vv)[..., 0]) if k == "skin_head" else bake(k, L, uu, vv); q = np.concatenate([np.broadcast_to(c, uu.shape + (3,)), np.broadcast_to(r, uu.shape)[..., None]], -1).reshape(s, f, s, f, 4).mean((1, 3)); sheet[y:y + s, x:x + s] = q
        m = use[k]; parts.append(dict(pos=m["pos"], nrm=m["nrm"], jnt=m["jnt"], wgt=m["wgt"], uv=(np.clip(m["uv"], 0, 1) * (s - 2 * pad) + pad + [x, y]) / SIZE, tri=m["tri"] + o, of=np.full(len(m["tri"]), names_.index(k)))); o += len(m["pos"])
    sheet[..., :3] = srgb(sheet[..., :3]); Image.fromarray((np.clip(sheet, 0, 1) * 255 + .5).astype(np.uint8), "RGBA").save(f"{RAW}/{n}_far.png")
    x, y, s = place["skin_head"]; eyes = (np.array([940, 112]) / 1024 * (s - 2 * pad) + pad + [x, y]) / SIZE; A = {k: np.concatenate([p[k] for p in parts]) for k in parts[0]}; bones = json.load(open(f"{RAW}/{n}.json"))["names"]; data = b""; where = {}; note = []
    for name, m in (("mid", fewer(A)), ("far", simplest(A, names_, np.clip(sheet, 0, 1), bones, white, eyes))):
        i, t = np.unique(m["tri"], return_inverse=True); w = np.maximum(m["wgt"][i], 0); w = w / w.sum(1, keepdims=True); where[name] = {}; note.append(f"{name} {len(m['tri'])} triangles {len(i)} points"); out = dict(pos=m["pos"][i].astype("<f4"), nrm=m["nrm"][i].astype("<f4"), uv=m["uv"][i].astype("<f4"), jnt=m["jnt"][i].astype("<i4"), wgt=w.astype("<f4"), tri=t.reshape(-1, 3)[:, ::-1].astype("<i4"))
        if "col" in m: out["col"] = m["col"][i].astype("<f4")
        for k, a in out.items(): where[name][k] = [len(data), a.nbytes]; data += a.tobytes()
    where["mid"]["head"] = s / SIZE  # the corner of the picture that is head and arms, for person_shade.gdshader
    open(f"{RAW}/{n}_far.bin", "wb").write(data); json.dump(where, open(f"{RAW}/{n}_far.json", "w")); return ", ".join(note)


@lru_cache(1)
def cutter(): return subprocess.Popen(["node", "native/art/people/far_cut.mjs"], stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True)


def cut(pos, att, weights, tri, most, loose, lock=None):
    """Fewer triangles through meshoptimizer (tools/gltf): it keeps points as they are, so weights and picture places stay true."""
    with tempfile.TemporaryDirectory() as d:
        for k, a, t in (("pos", pos, "<f4"), ("att", att, "<f4"), ("tri", tri, "<u4"), ("lock", lock, "u1")):
            if a is not None: np.ascontiguousarray(a).astype(t).tofile(f"{d}/{k}")
        c = cutter(); c.stdin.write(json.dumps(dict(dir=d, pos="pos", att="att", tri="tri", out="out", most=int(most), weights=weights, loose=loose, lock=None if lock is None else "lock")) + "\n"); c.stdin.flush()
        if not c.stdout.readline().strip(): sys.exit("far_cut.mjs gave up")
        return np.fromfile(f"{d}/out", "<u4").reshape(-1, 3).astype(int)


def fewer(A): return dict(A, tri=cut(A["pos"], np.concatenate([A["nrm"], A["uv"] * 2], 1), [.25, .25, .25, .4, .4], A["tri"], MID, .05))


def seen(P, tri):
    """Which triangles can be seen from outside at all: a shirt under a jacket cannot."""
    T = P[tri]; area = np.linalg.norm(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]), axis=1) / 2; k = np.clip(np.ceil(area / .006 ** 2), 1, 60).astype(int); i = np.repeat(np.arange(len(tri)), k); g = np.random.default_rng(1).random((len(i), 2)); f = g.sum(1) > 1; g[f] = 1 - g[f]; q = T[i, 0] + (T[i, 1] - T[i, 0]) * g[:, :1] + (T[i, 2] - T[i, 0]) * g[:, 1:]; ok = np.zeros(len(tri), bool)
    for up in (-.25, .2, .8):
        for a in np.arange(12) * np.pi / 6 + up:
            d = np.array([np.cos(a), up, np.sin(a)]); d /= np.linalg.norm(d); e = np.cross(d, [0, 1, 0]); e /= np.linalg.norm(e); c = np.floor(np.stack([q @ e, q @ np.cross(e, d)], 1) / .009).astype(int); c -= c.min(0); c = c[:, 0] * (c[:, 1].max() + 1) + c[:, 1]; z = q @ -d; near = np.full(c.max() + 1, 9.); np.minimum.at(near, c, z); ok[i[z < near[c] + .008]] = True
    return ok


def simplest(A, names, sheet, bones, white, patch):
    """From 20 m a person is 80 pixels high. Points are joined across the seams of the pictures and carry the color themselves, or so few triangles would tear."""
    of = A["of"]; tri = A["tri"]; use = of != (names.index("frame") if "frame" in names else -1); use[use] = seen(A["pos"], tri[use]); tri, of = tri[use], of[use]; skin_ = [names.index(k) for k in ("skin_head", "skin_body") if k in names]; piece = np.where(np.isin(of, skin_), -1, of)
    P = A["pos"][tri]; w = np.array([[1, 1, 1], [4, 1, 1], [1, 4, 1], [1, 1, 4]]) / np.array([[3], [6], [6], [6]]); q = np.einsum("kj,njd->nkd", w, A["uv"][tri]); col = at(sheet, q[..., 0], q[..., 1]).mean(1); lids = np.abs(A["uv"][tri].mean(1) - patch).max(1) < .01; col[lids | (of == (names.index("eye") if "eye" in names else -1)), :3] = (.24, .19, .17); area = np.linalg.norm(np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]), axis=1) + 1e-9
    key = np.concatenate([np.round(P.reshape(-1, 3) / 1e-4), np.repeat(piece, 3)[:, None]], 1).astype(np.int64); _, first, t = np.unique(key, axis=0, return_index=True, return_inverse=True); t = t.reshape(-1, 3); src = tri.reshape(-1)[first]; part = np.repeat(piece, 3)[first]; n = len(first); fine = (t[:, 0] != t[:, 1]) & (t[:, 1] != t[:, 2]) & (t[:, 0] != t[:, 2])
    C = np.zeros((n, 4)); N = np.zeros((n, 3)); W = np.zeros(n)
    for k in range(3): np.add.at(C, t[:, k], col * area[:, None]); np.add.at(W, t[:, k], area); np.add.at(N, t[:, k], A["nrm"][tri[:, k]] * area[:, None])
    C /= W[:, None]; N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9); t = t[fine]; pos = A["pos"][src]; J = A["jnt"][src]; G = A["wgt"][src]; att = np.concatenate([N, C[:, :3]], 1); K = [.25] * 3 + [.35] * 3
    finger = np.array([b.startswith(("hand_", "thumb", "index", "middle", "ring", "pinky")) for b in bones])[J[np.arange(n), G.argmax(1)]]; h = finger[t].all(1); lock = np.zeros(n, bool); lock[t[~h]] = True; hands = cut(pos, att, K, t[h], 240, .3, lock) if h.any() else t[:0]; far_ = cut(pos, att, K, np.concatenate([hands, t[~h]]), FAR, .3)
    used = np.unique(far_); out = C.copy()
    for k in np.unique(part[used]):  # each point left stands for the cloth or skin around it
        a = np.nonzero(part == k)[0]; b = used[part[used] == k]; near = cKDTree(pos[a]).query_ball_point(pos[b], .018)
        for i, l in zip(b, near): g = W[a[l]]; out[i] = (C[a[l]] * g[:, None]).sum(0) / g.sum()
    return dict(pos=pos, nrm=N, uv=np.broadcast_to(white, (n, 2)), jnt=J, wgt=G, col=out, tri=far_)


if __name__ == "__main__":
    for n in sys.argv[1:] or sorted(f[:-4] for f in os.listdir(RAW) if f.endswith(".glb")): t = time.time(); print(n, make(n), round(time.time() - t, 1), "s", flush=True)
    cutter().stdin.close()
