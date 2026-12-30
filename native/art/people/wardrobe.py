"""Clothes, hair and skins for the people: which CC0 piece each comes from, and the textures that let a material dye it any color.

  python native/art/people/wardrobe.py [skins|garments|hair|shoes|cloth|all]

Every piece of cloth gets two maps instead of a finished picture:
  <name>_n   normal
  <name>_m   R light and dark (0.5 = as dyed), G second color, B third color, A shine
"""
import os, sys
from functools import lru_cache
import numpy as np
from PIL import Image
from scipy.ndimage import binary_closing, binary_dilation, binary_erosion, gaussian_filter as blur, distance_transform_edt as edt
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
import glb, mh, raster, noise as N

OUT = "native/assets/people/tex"
# name: (kind, asset, component picked by a point of the body it covers: 'up', 'low', 'all' or a list of sizes in faces)
GARMENTS = dict(
    jeans=("male_casualsuit03", "low"), jeans_slim=("female_casualsuit01", "low"), trousers=("male_elegantsuit01", "low"), skirt=("female_elegantsuit01", "low"), dungarees=("male_worksuit01", [2312, 44, 44, 44]),
    tee=("male_casualsuit06", "up"), tee_slim=("female_casualsuit01", "up"), tee_under=("male_worksuit01", [1048]), sweater=("male_casualsuit02", "up"), shirt=("male_casualsuit03", "up"), blouse=("female_elegantsuit01", "up"),
    jacket=("male_casualsuit05", [1600]), jacket_shirt=("male_casualsuit05", [308, 234]), blazer=("male_elegantsuit01", "up"),
    fleece=("male_casualsuit02", "up"), track=("male_casualsuit02", "up"), cardigan=("male_casualsuit02", "up"), polo=("male_casualsuit06", "up"), track_pants=("male_elegantsuit01", "low"))
HAIR = ("bob01", "bob02", "braid01", "long01", "ponytail01", "short01", "short02", "short03", "short04")
SHOES = ("shoes01", "shoes02", "shoes03", "shoes04")  # shoes05 and shoes06 stay out: their pictures show real brands
SKINS = {f"{a}_{r}_{g}": (f"{b}_{r}_{g}",) for a, b in (("young", "young"), ("mid", "middleage"), ("old", "old")) for r in ("african", "asian", "caucasian") for g in ("female", "male")}
SKINS.update(young2_caucasian_female=("young_caucasian_female2",), young2_caucasian_male=("young_caucasian_male2",))
HEAD = (.632, .180, 1.0, .862)   # the head's part of the skin picture: left, top, right, bottom, from the top
HANDS, BODY = (.355, .790, .770, 1.0), (0, 0, .770, .870)


def asset(kind, name, what="diffuse"):
    d = os.path.join(mh.ASSETS, kind, name); f = [x for x in os.listdir(d) if x.endswith(".png") and what in x]
    return np.asarray(Image.open(os.path.join(d, f[0])).convert("RGBA")).astype(np.float32) / 255 if f else None


@lru_cache(None)
def piece(name):
    """One garment: rows of the clothes file it uses, faces over them, uv squeezed into its own picture, and the picture's frame."""
    src, pick = GARMENTS[name]; c = mh.clothes("clothes", src); fv, ft = c["faces"] and [f[0] for f in c["faces"]], [f[1] for f in c["faces"]]; n = len(c["idx"])
    e = np.array([(f[i], f[(i + 1) % len(f)]) for f in fv for i in range(len(f))]); _, l = connected_components(coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), (n, n)), False)
    lab = np.array([l[f[0]] for f in fv]); size = np.bincount(lab); y = mh.fit(c, mh.base()["v"])[:, 1]
    if isinstance(pick, list): keep = [i for i in range(len(size)) if size[i] in pick]
    else:
        big = np.argsort(-size)[:2]; mid = [np.mean([y[fv[j][0]] for j in np.nonzero(lab == i)[0]]) for i in big]; keep = [big[int(np.argmax(mid))] if pick == "up" else big[int(np.argmin(mid))]]
    use = np.isin(lab, keep); fv = [f for f, u in zip(fv, use) if u]; ft = [f for f, u in zip(ft, use) if u]
    vi = np.unique(np.concatenate([np.array(f) for f in fv])); back = -np.ones(n, int); back[vi] = np.arange(len(vi)); T, U = [], []
    for a, b in zip(fv, ft):
        for i in range(1, len(a) - 1): T.append((back[a[0]], back[a[i]], back[a[i + 1]])); U.append((b[0], b[i], b[i + 1]))
    T, U = np.array(T), np.array(U); ti = np.unique(U); vt = c["vt"][ti].copy(); vt[:, 1] = 1 - vt[:, 1]; lo, hi = vt.min(0) - .004, vt.max(0) + .004; tb = np.zeros(len(c["vt"]), int); tb[ti] = np.arange(len(ti))
    return dict(name=name, src=src, bind=dict(idx=c["idx"][vi], w=c["w"][vi], off=c["off"][vi], scale=c["scale"]), tri=T, tuv=tb[U], uv=(vt - lo) / (hi - lo), frame=(lo, hi), delete=c["delete"], clothes=c)


def crop(a, frame, size):
    lo, hi = frame; h, w = a.shape[:2]; im = Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8), "RGBA"); return np.asarray(im.transform((size, size), Image.Transform.EXTENT, (lo[0] * w, lo[1] * h, hi[0] * w, hi[1] * h), Image.Resampling.BICUBIC)).astype(np.float32) / 255


def baked(g, size):
    """Where every texel lies on an average body: position (size,size,3) in meters, and which texels are cloth at all."""
    v = mh.verts(mh.shape(.5 if g["name"] not in ("blouse", "skirt", "tee_slim", "jeans_slim") else 0, .6, .5, .5, .5)); p = mh.to_game(mh.fit(g["bind"], v), False); p[:, 1] -= mh.to_game(v, False)[:13380, 1].min()
    uv, tuv = g["uv"], g["tuv"]; f, b, _ = raster.raster(uv * size, tuv, size, size, pad=1.5); m = f >= 0; out = np.zeros((size, size, 3), np.float32); q = p[g["tri"]][f[m]]; out[m] = (q * b[m][..., None]).sum(1); return out, m


def rims(g):
    """Points along the open edges of a garment on an average body: neck, hem and cuffs."""
    v = mh.verts(mh.shape(.5 if g["name"] not in ("blouse", "skirt", "tee_slim", "jeans_slim") else 0, .6, .5, .5, .5)); p = mh.to_game(mh.fit(g["bind"], v), False); p[:, 1] -= mh.to_game(v, False)[:13380, 1].min(); t = g["tri"]
    e = np.sort(np.concatenate([t[:, [0, 1]], t[:, [1, 2]], t[:, [2, 0]]]), 1); u, c = np.unique(e, axis=0, return_counts=True); o = u[c == 1]; k = np.linspace(0, 1, 5)[:, None, None]; q = (p[o[:, 0]] * (1 - k) + p[o[:, 1]] * k).reshape(-1, 3)
    neck = (q[:, 1] > 1.33) & (np.abs(q[:, 0]) < .17); hem = q[:, 1] < 1.02; return dict(neck=q[neck], hem=q[hem & ~neck & (np.abs(q[:, 0]) < .3)], cuff=q[~neck & (np.abs(q[:, 0]) > .22) & (q[:, 1] > 1.02)])


def near(pos, m, pts, wide, soft=.0012):
    from scipy.spatial import cKDTree
    out = np.zeros(m.shape, np.float32)
    if len(pts): out[m] = np.clip((wide - cKDTree(pts).query(pos[m])[0]) / soft + .5, 0, 1)
    return out


def spread(a, m):
    """Fills what is outside the cloth with its nearest neighbor, so mipmaps do not bleed."""
    i = edt(~m, return_distances=False, return_indices=True); return a[tuple(i)]


def even(l, m, r):
    """Light and dark around 0.5: a picture with its own slow changes taken out by half."""
    w = blur(m.astype(np.float32), r) + 1e-4; mean = blur(l * m, r) / w; return l / np.maximum(mean, .02)


def save(name, a, q=93):
    a = (np.clip(a, 0, 1) * 255).astype(np.uint8); p = f"{OUT}/{name}"; Image.fromarray(a, {2: "L", 3: "RGB" if a.shape[-1] == 3 else "RGBA"}[a.ndim]).save(p + (".png" if not p.endswith(".jpg") else ""), **(dict(quality=q) if p.endswith(".jpg") else {})); print("  ", name, a.shape[:2], flush=True)


# ---------------------------------------------------------------- one recipe per garment
def garment(name, size=1024):
    g = piece(name); src = g["src"]; d = crop(asset("clothes", src), g["frame"], size)[..., :3]; ao = asset("clothes", src, "_ao"); ao = np.ones((size, size), np.float32) if ao is None else crop(ao, g["frame"], size)[..., 0]
    nm = asset("clothes", src, "_normal"); nm = np.ones((size, size, 3), np.float32) * (.5, .5, 1) if nm is None else crop(nm, g["frame"], size)[..., :3]; pos, m = baked(g, size); P = pos.reshape(-1, 3); x, y, z = pos[..., 0], pos[..., 1], pos[..., 2]
    l = d @ np.array([.3, .59, .11], np.float32); sat = d.max(-1) - d.min(-1); one, zero = np.ones_like(l), np.zeros_like(l); shade = one * .5; b = zero; c = zero; shine = zero; ao = np.clip(ao * 1.05, .35, 1)
    step = lambda lo, hi, v: np.clip((v - lo) / (hi - lo), 0, 1); soft = lambda s, k: N.fbm(P * s, 3, k).reshape(size, size); line = lambda v, w: np.clip(1.5 - np.abs(v) / w, 0, 1)
    if name in ("jeans", "jeans_slim"):
        shade = np.clip(l / .36 * .5, 0, 1) * (.55 + .45 * ao); tan = (d[..., 0] > d[..., 2] + .05) & (y > .85); b = blur(tan.astype(np.float32), 1.2)
    elif name == "trousers":
        shade = .5 * (.5 + .5 * np.clip(even(l, m, 30), .4, 1.5)) * one; crease = line(np.abs(np.abs(x) - (.135 + (.93 - y) * .055)), .003) * (y < .82); nm = nm.copy(); shade += crease * .05 * (z < 0); b = line(np.abs(x) - (.205 + (.93 - y) * .058), .011) * 0
    elif name == "skirt": shade = .5 * (.6 + .4 * ao) * (.92 + .16 * soft(60, 3))
    elif name == "dungarees":
        shade = np.clip(l / .52 * .5, 0, 1) * (.6 + .4 * ao); b = blur(((l < .16) | (sat < .12)).astype(np.float32), 1.0) * (y > .85); shine = b * .8
    elif name in ("tee", "tee_slim", "tee_under"):
        shade = .5 * (.45 + .55 * ao); r = rims(g); b = near(pos, m, r["neck"], .021); c = near(pos, m, r["cuff"], .016); shade = shade * (1 - .22 * line(near(pos, m, r["neck"], .021, .004) - .5, .25)) * (1 - .12 * line(near(pos, m, np.concatenate([r["cuff"], r["hem"]]), .018, .003) - .5, .3))
        if name != "tee": nm = flat_folds(nm, pos, m, 4)
    elif name == "sweater":
        shade = .5 * (.45 + .55 * ao); r = rims(g); b = np.maximum(near(pos, m, r["neck"], .024), np.maximum(near(pos, m, r["hem"], .050), near(pos, m, r["cuff"], .055))); shade = shade * (1 - .25 * line(np.maximum(near(pos, m, r["neck"], .024, .005), np.maximum(near(pos, m, r["hem"], .050, .005), near(pos, m, r["cuff"], .055, .005))) - .5, .3)); nm = flat_folds(nm, pos, m, 7, .75)
    elif name in ("fleece", "track", "cardigan"):
        shade = .5 * (.5 + .5 * ao); r = rims(g); neck, hem, cuff = (near(pos, m, r[k], w) for k, w in (("neck", .020), ("hem", .045), ("cuff", .045))); ends = np.maximum(hem, cuff); edge = lambda q, k: line(near(pos, m, r[q], k, .005) - .5, .3); front = (z < -.02) & (y > .9)
        if name == "fleece": zip_ = (np.abs(x) < .0045) * front; tape = (np.abs(x) < .013) * front; b = np.maximum(tape, near(pos, m, r["neck"], .012)); b = np.maximum(b, np.maximum(near(pos, m, r["hem"], .012), near(pos, m, r["cuff"], .012))); c = zip_ * 1.0; shine = zip_ * (.4 + .5 * (np.sin(y * 2600) > 0)); shade = shade * (1 - .3 * line(np.abs(x) - .014, .0018) * front) * (1 - .25 * line(y - (1.36 - .12 * np.abs(x)), .002) * (np.abs(x) < .19)); nm = flat_folds(nm, pos, m, 11, .8)
        elif name == "track": yoke = step(-.004, .004, y - (1.245 + .55 * np.abs(np.abs(x) - .0) * (np.abs(x) < .2) + .11 * (np.abs(x) >= .2))); band = step(-.004, .004, y - (1.205 + .55 * np.abs(x) * (np.abs(x) < .2) + .11 * (np.abs(x) >= .2))) * (1 - yoke); b = yoke * (np.abs(x) < .24); c = np.maximum(band * (np.abs(x) < .24), (np.abs(x) < .005) * front); arm = (np.abs(x) > .24); b = np.where(arm, step(.36, .368, np.abs(x)), b); c = np.where(arm, step(.335, .34, np.abs(x)) * (1 - step(.36, .365, np.abs(x))), c); shine = (np.abs(x) < .0035) * front * .6; gather = np.sin(np.arctan2(z + .03, x) * 60 + 2 * soft(20, 8)); shade = shade * (1 + .16 * ends * gather) * (1 - .25 * np.maximum(edge("hem", .045), edge("cuff", .045))); nm = flat_folds(nm, pos, m, 13, 2.0)
        else: plac = (np.abs(x) < .017) * front; ribs = np.maximum(ends, neck); b = np.maximum(ribs, plac); yy = (y - .95) / .085; c = ((np.hypot(x, (yy - np.round(yy)) * .085) < .0065) * front * (y < 1.38)).astype(np.float32); shine = c * .25; shade = shade * (1 - .3 * line(np.abs(x) - .017, .0022) * front) * (1 - .18 * (np.sin(np.arctan2(z + .03, x) * 150) > .3) * ends) * (1 - .25 * np.maximum(edge("hem", .045), edge("cuff", .045))); nm = flat_folds(nm, pos, m, 17, .75)
        b, c, shine = (blur(np.asarray(q, np.float32), .7) for q in (b * (1 - np.clip(c, 0, 1)), c, shine))
    elif name == "polo":
        shade = .5 * (.45 + .55 * ao); r = rims(g); front = (z < -.02) & (y > 1.27); plac = (np.abs(x) < .015) * front; b = np.maximum(near(pos, m, r["neck"], .016), near(pos, m, r["cuff"], .018)); yy = (y - 1.29) / .05; c = ((np.hypot(x, (yy - np.round(yy)) * .05) < .0055) * front).astype(np.float32); shade = shade * (1 - .3 * line(np.abs(x) - .015, .002) * front) * (1 - .2 * line(near(pos, m, np.concatenate([r["cuff"], r["hem"]]), .018, .003) - .5, .3)); shine = c * .3; nm = nm.copy()
    elif name == "track_pants":
        shade = .5 * one; leg = np.sign(x); side = zero.copy(); yb = np.round(y / .03).astype(int)
        for sg in (-1, 1):
            for k in np.unique(yb[m]):
                q = m & (yb == k) & (leg == sg)
                if q.sum() > 20: lo, hi = np.percentile(x[q] * sg, [2, 98]); zl, zh = np.percentile(z[q], [2, 98]); cx, cz, rr = (lo + hi) / 2, (zl + zh) / 2, (zh - zl) / 2 + 1e-4; a = np.arctan2(z[q] - cz, (x[q] * sg - cx)) * rr; side[q] = np.where((x[q] * sg) > cx, a, 9)
        b = (np.abs(side) < .017).astype(np.float32); c = (np.abs(np.abs(side) - .0) < .0055).astype(np.float32); b = blur(b * (1 - c), .8); c = blur(c, .8); nm = flat_folds(np.ones((size, size, 3), np.float32) * (.5, .5, 1), pos * (1, .8, 1), m, 23, 2.0); shade = shade * (.94 + .12 * soft(30, 5))
    elif name in ("shirt", "blouse", "jacket_shirt"):
        base = np.array([.17, .07, .10]); stripe = step(.12, .30, l); white = step(.62, .78, l) * (sat < .16); shade = .5 * (.45 + .55 * ao); b = blur(stripe * (1 - white), .8); c = blur(white.astype(np.float32), .8); shine = c * .5
        if name == "jacket_shirt": g_or = (d[..., 1] > d[..., 0]) & (l < .4); b[g_or] = 0
    elif name == "jacket":
        shade = np.clip(l / np.median(l[m]) * .5, .1, 1) * (.6 + .4 * ao); b = zero
    elif name == "blazer":
        white = step(.42, .62, l) * (sat < .2) * (np.abs(x) < .14) * (y > 1.1) + step(.42, .62, l) * (np.abs(x) > .4); tie = (d[..., 2] > d[..., 0] + .04) & (np.abs(x) < .06) & (y > 1.05); tie = blur(tie.astype(np.float32), 2.5) > .35
        # The dark creases between collar, shirt and tie are shirt in shadow. Left alone they would be dyed like the jacket.
        disk = lambda r: np.hypot(*np.mgrid[-r:r + 1, -r:r + 1]) <= r + .3; chest = (np.abs(x) < .14) & (y > 1.05); core = ((white > .4) & chest) | tie; gap = binary_closing(core, disk(9 * size // 1024)) & ~core & m; white = np.where(gap | ((white > .4) & chest), 1., white * ~chest); near_ = blur(binary_dilation(core | gap, disk(6 * size // 1024)).astype(np.float32), 2.)[..., None]
        under = tie & binary_dilation((white > .5) & chest & ~tie, disk(5 * size // 1024)); b = blur(np.where(under, 1., np.clip(white * ~tie, 0, 1)).astype(np.float32), 1.0); c = blur(tie.astype(np.float32), 1.0); cloth_l = np.where(tie, np.clip(l / .30 * .5, .2, 1), np.where(white > .5, np.clip(l / .8 * .5, .26, .6), np.clip(even(l, m & ~tie & (white < .5), 24), .5, 1.5) * .5)); shade = cloth_l; nm = from_height(l * (1 - np.clip(white + tie, 0, 1)) * 2.2, 1.6); nm = nm * (1 - near_) + np.array([.5, .5, 1.], np.float32) * near_; shine = zero
    shade = spread(shade, m); save(name + "_m", np.stack([shade, spread(b, m), spread(c, m), spread(shine, m)], -1)); save(name + "_n", spread(nm, m & (nm[..., 2] > .45)))


def from_height(h, k):
    dx, dy = np.gradient(blur(h, .8), axis=1) * k * 8, np.gradient(blur(h, .8), axis=0) * k * 8; n = np.stack([-dx, dy, np.ones_like(h)], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True); return n * .5 + .5


def flat_folds(nm, pos, m, seed, k=1.0):
    """Soft pulls and drapes for a piece whose own normal map is empty: long at the sides and arms, none at the chest."""
    x, y, z = pos[..., 0], pos[..., 1], pos[..., 2]; s = pos.shape[0]; ax = np.abs(x); arm = np.clip((ax - .20) / .06, 0, 1)
    q = np.stack([x * 9, (y + ax * .5) * 26, z * 9], -1).reshape(-1, 3); h = N.fbm(q, 3, seed).reshape(s, s); q2 = np.stack([(ax + y) * 16, (y - ax) * 48, z * 14], -1).reshape(-1, 3); h2 = N.fbm(q2, 3, seed + 9).reshape(s, s)
    q3 = np.stack([x * 30, y * 6, z * 30], -1).reshape(-1, 3); h3 = N.fbm(q3, 3, seed + 5).reshape(s, s); low = np.clip((1.12 - y) / .2, 0, 1) * (1 - arm); amp = .25 + .75 * np.clip((1.30 - y) / .25, 0, 1); f = (h * amp * (1 - arm) * (1 - low) + h3 * low * .8 + h2 * arm * 1.1); f = spread(f, m); return from_height(f * .55 * k, 1.0 * s / 1024 * 3)


# ---------------------------------------------------------------- skins, hair, shoes, weaves
def rect(a, r, w, h):
    H, W = a.shape[:2]; im = Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)[..., :3], "RGB"); return np.asarray(im.transform((w, h), Image.Transform.EXTENT, (r[0] * W, r[1] * H, r[2] * W, r[3] * H), Image.Resampling.BICUBIC)).astype(np.float32) / 255


def close(a):
    """The pictures have one flat color around the skin, and it shows as pale scratches where the skin's edges meet. Skin grows over it."""
    q = (a * 255).round().astype(int); k = q @ [65536, 256, 1]; v, n = np.unique(k, return_counts=True); v = v[n.argmax()]; flat = np.abs(q - [v >> 16, v >> 8 & 255, v & 255]).max(-1) < 2; flat = binary_dilation(binary_erosion(flat, np.ones((7, 7))), np.ones((7, 7))); h, w = flat.shape; y, x = np.nonzero(a[h * 6 // 10:, w * 8 // 10:].min(-1) > .96)
    if len(x) > 200: flat[max(h * 6 // 10 + y.min() - 8, 0):h * 6 // 10 + y.max() + 9, max(w * 8 // 10 + x.min() - 8, 0):] = True  # some have a white label in that corner
    return spread(a, ~binary_dilation(flat, iterations=3))


def skin(name):
    a = asset("skins", SKINS[name][0])[..., :3]; h = close(rect(a, HEAD, 1024, 1024)); x, y = PATCH; h[y:y + 40, x:x + 40] = (.30, .10, .09); h[y:y + 40, x + 40:x + 80] = (.62, .36, .32)  # inside of the mouth, eyelid lining
    save(f"skin_{name}_head.jpg", h); b = np.concatenate([close(rect(a, HANDS, 1024, 512)), close(rect(a, BODY, 1024, 512))]); save(f"skin_{name}_body.jpg", b)


PATCH = (900, 92)  # two flat colors in the head picture, at a place no face, ear or arm of anybody uses
MOUTH = (.245, .625, .445, .845)  # teeth, gums and tongue in the skin picture


def eyes():
    d = os.path.join(mh.ASSETS, "eyes", "materials")
    for f in os.listdir(d):
        if f.endswith("_eye.png"): Image.open(os.path.join(d, f)).convert("RGB").resize((256, 256), Image.Resampling.LANCZOS).save(f"{OUT}/eye_{f[:-8]}.jpg", quality=94)
    save("mouth.jpg", rect(asset("skins", SKINS["young_caucasian_male"][0]), MOUTH, 256, 256))
    for k in ("eyebrows", "eyelashes"):
        for n in sorted(os.listdir(os.path.join(mh.ASSETS, k))):
            a = asset(k, n, n)
            im = Image.fromarray((a * 255).astype(np.uint8), "RGBA"); a_ = np.asarray(im.getchannel("A").resize((256, 256), Image.Resampling.LANCZOS)); l = np.asarray(im.convert("L").resize((256, 256), Image.Resampling.LANCZOS)); Image.fromarray(np.stack([l, l, l, a_], -1), "RGBA").save(f"{OUT}/{n}.png")


def hair(name, size=1024):
    a = asset("hair", name); im = Image.fromarray((a * 255).astype(np.uint8), "RGBA").resize((size, size), Image.Resampling.LANCZOS); a = np.asarray(im).astype(np.float32) / 255; al = a[..., 3]; m = al > .3; l = a[..., :3] @ np.array([.3, .59, .11], np.float32)
    w = blur(m.astype(np.float32), 60) + 1e-4; mean = blur(l * m, 60) / w; g = np.clip(.5 * (l / np.maximum(mean, .02)) ** (.75 if mean[m].mean() < .15 else 1.0), 0, 1); g = spread(np.where(m, g, .5), m); slow = np.clip(mean / mean[m].mean() * .5, .25, .8); save(f"hair_{name}", np.stack([g, spread(slow, m), np.zeros_like(g), al], -1))


def shoe(name, size=512):
    a = asset("clothes", name); im = Image.fromarray((a * 255).astype(np.uint8), "RGBA").resize((size, size), Image.Resampling.LANCZOS); n = asset("clothes", name, "normal"); print("  ", name)
    if name == "shoes02":  # a sneaker in any colors: a upper, b sole and toe, c lining and sock
        d = np.asarray(im.convert("RGB")).astype(np.float32) / 255; l = d @ np.array([.3, .59, .11], np.float32); m = np.asarray(im.getchannel("A")) > 128; m &= l > .03; y, x = np.mgrid[0:size, 0:size] / size; g = np.clip(even(l, m, 22), .35, 1.7) * .5
        sole = (y < .27) & (x > .2); r = np.hypot((x - .49) / .62, (y - .22) / .76); toe = (y > .27) & (r > .93) & (y < .985) & (x < .97); lining = ((y > .26) & (y < .52) & (np.abs(x - .5) < .22) & (l > .5)) | ((x > .75) & (y > .83)); save("sneaker_m", np.stack([spread(g, m), blur(np.where(sole | toe, 1., 0.), 1), blur(np.where(lining, 1., 0.), 1), blur(np.where((y > .52) & (np.abs(x - .5) < .1), .0, 0.), 1)], -1)); save("sneaker_n", from_height(spread(l, m) * 1.6, .7)); return
    im.convert("RGB").save(f"{OUT}/{name}.jpg", quality=92)
    if n is not None: Image.fromarray((n * 255).astype(np.uint8), "RGBA").convert("RGB").resize((size, size), Image.Resampling.LANCZOS).save(f"{OUT}/{name}_n.png")


def hats(s=512):
    y, x = np.mgrid[0:s, 0:s] / s; line = lambda v, w: np.clip(1.5 - np.abs(v) / w, 0, 1); dome, peak = y < .6, y >= .6; six = lambda o: np.abs(((x * 6 + o) % 1) - .5) / 6; seam = line(.0833 - six(.5) - .0833 + 0, .004); pz = np.zeros((s, s)); flatn = np.dstack([pz + .5, pz + .5, pz + 1]).astype(np.float32)
    seam = np.maximum.reduce([line(((x - k / 6 + .5) % 1) - .5, .0035) for k in range(6)]); st = np.maximum.reduce([line(np.abs(((x - k / 6 + .5) % 1) - .5) - .010, .002) for k in range(6)]) * (np.sin(y * 620) > -.2); row = np.maximum.reduce([line(y - (.62 + .34 * q), .004) for q in (.2, .4, .6, .8, .95)]) * peak; sh = .5 * (1 - .35 * seam * dome) * (1 + .22 * st * dome) * (1 - .2 * line(y - .09, .004)) * (1 - .22 * row); front = ((x < 1 / 6) | (x > 5 / 6)) & dome
    save("hat_cap_m", np.dstack([sh, front * 1.0, peak * 1.0, pz])); save("hat_cap_n", from_height(-seam * dome * .8 - row * .5, .5))
    her = np.abs(((x * 120 + np.abs(((y * 80) % 2) - 1) * 1.0) % 1) - .5) * 2; sh = .5 * (.92 + .16 * her) * (1 - .3 * line(((x + .5) % 1) - .5, .003) * dome); save("hat_flat_m", np.dstack([sh, (her > .6) * .35, pz, pz])); save("hat_flat_n", flatn)
    rib = np.abs(np.sin(x * np.pi * 44)); band = y < .19; sh = .5 * (.55 + .55 * rib) * (1 - .4 * line(y - .19, .012)); save("hat_beanie_m", np.dstack([sh, band * 1.0, pz, pz])); save("hat_beanie_n", from_height(rib * 1.2 + band * 1.5, .8))
    r = np.random.default_rng(3); n = 256; k = 60; h = np.zeros((n, n)); v = np.zeros((n, n)); yy, xx = np.mgrid[0:n, 0:n]
    for i in range(k):
        for j in range(k):  # one hair each: a random height, thinning to its tip
            cx, cy = (i + r.random()) * n / k, (j + r.random()) * n / k; t = r.random(); X, Y = np.arange(int(cx) - 3, int(cx) + 4), np.arange(int(cy) - 3, int(cy) + 4); dx, dy = np.meshgrid(X - cx, Y - cy); q = np.clip(1.15 - np.hypot(dx, dy) / 2.1, 0, 1) * (.35 + .65 * t); ix = np.ix_(Y % n, X % n); m = q > h[ix]; a = h[ix]; a[m] = q[m]; h[ix] = a; b = v[ix]; b[m] = r.random(); v[ix] = b
    save("fur", np.dstack([.3 + .4 * v, .5 + 0 * v, v, h]))


def weaves(s=256):
    """Seamless close-ups: R G normal, B height, A color change. knit, nylon, fleece, plain, denim comes from twill."""
    y, x = np.mgrid[0:s, 0:s] / s; t = 2 * np.pi; r = np.random.default_rng(5)
    def tile(oct_, seed):  # seamless noise from sines
        q = np.random.default_rng(seed); o = np.zeros((s, s))
        for f in oct_:
            for _ in range(7): a, b = q.integers(-f, f + 1, 2); o += np.sin(t * (a * x + b * y) + q.random() * t) / np.sqrt(f)
        return (o - o.min()) / (o.max() - o.min())
    def out(n, h, k, tone): d = lambda a: (np.roll(h, -1, a) - np.roll(h, 1, a)) * k; v = np.stack([-d(1), d(0), np.ones_like(h)], -1); v /= np.linalg.norm(v, axis=-1, keepdims=True); save("weave_" + n, np.stack([v[..., 0] * .5 + .5, v[..., 1] * .5 + .5, h, tone], -1))
    k = 8; u = (x * k) % 1 - .5; vv = (y * k * 1.25 * .8 + np.abs(u) * .55) % 1 - .5; out("knit", np.clip(1 - (vv / .42) ** 2, 0, 1) * np.clip(1 - (np.abs(np.abs(u) - .25) / .24) ** 2, 0, 1), 6, .5 + .3 * tile((6, 9), 1) - .15)
    n = 32; p = np.abs(np.sin(t * x * n / 2)) * .5 + np.abs(np.sin(t * y * n / 2)) * .5; out("plain", p, 2.0, .42 + .16 * r.random((s, s))); c = tile((2, 3, 5, 8), 3); out("nylon", c * .8 + p * .06, 5, .5 + .06 * (c - .5)); f = blur(r.random((s, s)), 1.6, mode="wrap"); f = (f - f.min()) / (f.max() - f.min()); f = .6 * f + .4 * tile((8, 13, 21), 6); out("fleece", f, 7, .35 + .3 * f)


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True); a = sys.argv[1:] or ["all"]; go = lambda k: k in a or "all" in a
    if go("cloth"): weaves()
    if go("hats"): hats()
    for n in GARMENTS:
        if go("garments") or n in a: garment(n)
    if go("hair"): [hair(n) for n in HAIR]
    if go("shoes"): [shoe(n) for n in SHOES]
    if go("eyes"): eyes()
    if go("skins"): [skin(n) for n in SKINS]
