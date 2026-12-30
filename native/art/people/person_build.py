"""Builds one person: body, face with moods, hair, clothes, skeleton. 

Run make_people.py; this file holds the parts.

One mesh per kind of motion: `head` carries the shape keys of the face, `body` the clothes and hands, `hair` the hair.
Material names say what the game has to dress them in: skin_head, skin_body, eye, brow, lash, mouth, hair, and the names of the garments.
"""
import json, os, sys
from functools import lru_cache
import numpy as np
from scipy.spatial import cKDTree
import glb, mh, tailor, wardrobe as W

FINGERS = ("thumb", "index", "middle", "ring", "pinky")
# bone: (parent, name in the MakeHuman rig)
SPINE = [("pelvis", None), ("spine_01", "pelvis"), ("spine_02", "spine_01"), ("spine_03", "spine_02"), ("neck_01", "spine_03"), ("head", "neck_01")]
LIMB = [("clavicle", "spine_03"), ("upperarm", "clavicle"), ("lowerarm", "upperarm"), ("hand", "lowerarm"), ("thigh", "pelvis"), ("calf", "thigh"), ("foot", "calf"), ("ball", "foot")]
BONES = [("root", None)] + [(n, p or "root") for n, p in SPINE] + [("eye_r", "head"), ("eye_l", "head")] + [(f"{n}_{s}", p if p in ("spine_03", "pelvis") else f"{p}_{s}") for s in "rl" for n, p in LIMB]
BONES += [(f"{f}_0{k}_{s}", f"hand_{s}" if k == 1 else f"{f}_0{k - 1}_{s}") for s in "rl" for f in FINGERS for k in (1, 2, 3)] + [(f"{n}_twist_{s}", f"{n}_{s}") for s in "rl" for n in ("upperarm", "lowerarm")]
NAMES = [n for n, _ in BONES]
unit = lambda v: v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-12)
# what the face can do: {unit target: weight}. '*' stands for left and right.
FACE = dict(blink={"eye-*-closure": 1}, squint={"eye-*-slit": .8}, wide={"eye-*-opened-up": .9}, brow_up={"eyebrows-*-up": 1, "eyebrows-*-extern-up": .4}, brow_down={"eyebrows-*-down": 1}, brow_worry={"eyebrows-*-inner-up": 1},
            smile={"mouth-corner-puller": .85, "eye-*-slit": .12}, frown={"mouth-depression": .9}, sneer={"nose-*-elevation": .8, "mouth-elevation": .25}, press={"mouth-compression": .9}, open={"mouth-open": .75}, round={"mouth-pursing": .75, "mouth-open": .12}, wide_mouth={"mouth-retraction": .8, "mouth-part-later": .3},
            brow_one={"eyebrows-right-up": 1, "eyebrows-right-extern-up": .6})


def frame(o, y, z):
    y = unit(y); z = unit(z - y * (z @ y)); m = np.eye(4); m[:3, :3] = np.stack([np.cross(y, z), y, z], 1); m[:3, 3] = o; return m


def skeleton(v, off):
    """Global rest frames, Y along each bone. Z looks back for the body, to the back of the hand for the arms, ahead (up the instep) for the feet."""
    r, _ = mh.rig("game_engine"); P = lambda n, e: mh.joint(v, r[n][e]) * mh.FLIP + off; G = {"root": np.eye(4)}; back = np.array([0, 0, 1.])
    chain = ["pelvis", "spine_01", "spine_02", "spine_03", "neck_01", "head"]; pts = [P(n, "head") for n in chain] + [P("head", "tail")]
    pts[1:4] = [np.array([0, p[1], p[2]]) for p in pts[1:4]]
    for i, n in enumerate(chain): G[n] = frame(pts[i], np.array([0, 1., 0]), back)  # upright frames: bends then mean the same for everybody
    for s in "rl":
        e = v[mh.group(f"joint-{s}-eye")].mean(0) * mh.FLIP + off; G[f"eye_{s}"] = frame(e, np.array([0, 1., 0]), back); sg = 1 if s == "r" else -1
        kn = [P(f"{f}_01_{s}", "head") for f in FINGERS]; wrist = P(f"hand_{s}", "head"); up = unit(np.cross(kn[1] - kn[4], kn[2] - wrist)) * sg  # back of the hand
        up = up if up @ np.array([0, 1, 0]) > 0 else -up
        sh, el = P(f"upperarm_{s}", "head"), P(f"lowerarm_{s}", "head"); hinge = unit(np.cross(el - sh, wrist - el)); ab = np.cross(hinge, unit(el - sh))
        G[f"clavicle_{s}"] = frame(P(f"clavicle_{s}", "head"), sh - P(f"clavicle_{s}", "head"), np.array([0, 1., 0])); G[f"upperarm_{s}"] = frame(sh, el - sh, np.cross(hinge, unit(el - sh))); G[f"lowerarm_{s}"] = frame(el, wrist - el, np.cross(hinge, unit(wrist - el)))
        G[f"hand_{s}"] = frame(wrist, kn[2] * .6 + kn[3] * .4 - wrist, up)
        for n in ("upperarm", "lowerarm"): m = G[f"{n}_{s}"].copy(); m[:3, 3] = (sh + el) / 2 if n == "upperarm" else (el + wrist) / 2; G[f"{n}_twist_{s}"] = m
        for i, f in enumerate(FINGERS):
            q = [P(f"{f}_0{k}_{s}", "head") for k in (1, 2, 3)] + [P(f"{f}_03_{s}", "tail")]; ax = unit(q[3] - q[0]); z = up if f != "thumb" else unit(np.cross(np.cross(q[1] - q[0], q[3] - q[1]) + 1e-5 * up, ax)) * 1.0
            if f == "thumb": z = z if z @ (q[2] - (q[0] + q[3]) / 2) > 0 else -z
            for k in range(3): G[f"{f}_0{k + 1}_{s}"] = frame(q[k], q[k + 1] - q[k], z)
        hip, knee, ank, ball, toe = P(f"thigh_{s}", "head"), P(f"calf_{s}", "head"), P(f"foot_{s}", "head"), P(f"ball_{s}", "head"), P(f"ball_{s}", "tail"); fwd = np.array([0, 0, -1.])
        G[f"thigh_{s}"], G[f"calf_{s}"] = frame(hip, knee - hip, fwd), frame(knee, ank - knee, fwd); G[f"foot_{s}"] = frame(ank, np.array([ball[0] - ank[0], 0, ball[2] - ank[2]]), np.array([0, 1., 0])); G[f"ball_{s}"] = frame(ball, np.array([toe[0] - ball[0], 0, toe[2] - ball[2]]), np.array([0, 1., 0]))
    return G


@lru_cache(None)
def base_weights():
    """Weights of all 19158 base vertices over NAMES, with the upper and lower arm split so a turning wrist does not wring the sleeve."""
    w, n = mh.weights("game_engine"); out = np.zeros((len(w), len(NAMES)), np.float32)
    for i, k in enumerate(n): out[:, NAMES.index("root" if k == "Root" else k)] += w[:, i]
    v = mh.base()["v"]; r, _ = mh.rig("game_engine")
    for s in "rl":
        for b in ("upperarm", "lowerarm"):
            a, e = mh.joint(v, r[f"{b}_{s}"]["head"]), mh.joint(v, r[f"{b}_{s}"]["tail"]); t = ((v - a) @ (e - a)) / ((e - a) @ (e - a)); t = np.clip((t - .15) / .7, 0, 1); i, j = NAMES.index(f"{b}_{s}"), NAMES.index(f"{b}_twist_{s}"); x = out[:, i].copy(); out[:, i], out[:, j] = x * (1 - t), x * t
        e = mh.group(f"helper-{s}-eye"); out[e] = 0; out[e, NAMES.index(f"eye_{s}")] = 1
    # what has no weight of its own (skirt, tights and hair helpers) follows the nearest skin
    none = np.nonzero(out.sum(1) < .5)[0]; have = np.nonzero(out[:13380].sum(1) > .5)[0]; near = cKDTree(v[have]).query(v[none])[1]; out[none] = out[have[near]]; return out / out.sum(1, keepdims=True)


def bound_weights(bind):
    w = np.clip(bind["w"], 0, None); w = w / np.maximum(w.sum(1, keepdims=True), 1e-9); x = np.einsum("nk,nkb->nb", w, base_weights()[bind["idx"]]); return x / x.sum(1, keepdims=True)


@lru_cache(None)
def face_units(race):
    out = {}
    for n, parts in FACE.items():
        d = np.zeros((len(mh.base()["v"]), 3))
        for t, w in parts.items():
            for q in (("left", "right") if "*" in t else ("",)):
                i, x = mh.target(f"expression/units/{race}/{t.replace('*', q)}"); d[i] += x * w
        out[n] = d
    return out


def solid(pos, tri, uv, tuv, w, name, morphs=None, nrm=None):
    """Splits a mesh where its uv does and packs it as one surface. Shape keys: {name: moved positions}."""
    a, b, t = glb.split_uv(tri, tuv); n = glb.normals(pos, tri) if nrm is None else nrm; j, x = glb.top4(w[a]); s = dict(pos=pos[a], tri=t, nrm=n[a], uv=uv[b], jnt=j, wgt=x, name=name); s["tan"] = glb.tangents(s["pos"], s["nrm"], s["uv"], t)
    if morphs is not None: s["morphs"] = [(k, (q - pos)[a], (glb.normals(q, tri) - n)[a]) for k, q in morphs.items()]
    return s


def join(parts, name):
    """Several surfaces of one material into one."""
    o, tri = 0, []
    for p in parts: tri.append(p["tri"] + o); o += len(p["pos"])
    s = {k: np.concatenate([p[k] for p in parts]) for k in ("pos", "nrm", "uv", "jnt", "wgt", "tan")}; s.update(tri=np.concatenate(tri), name=name)
    if "morphs" in parts[0]: s["morphs"] = [(m[0], np.concatenate([p["morphs"][i][1] for p in parts]), np.concatenate([p["morphs"][i][2] for p in parts])) for i, m in enumerate(parts[0]["morphs"])]
    return s


# ---------------------------------------------------------------- the parts
@lru_cache(None)
def skin_faces():
    """Body faces with uv in the two skin pictures: head and body, faces of the mouth's inside and the eye sockets apart."""
    b = mh.base(); m = b["fg"] == "body"; fv, ft = b["fv"][m], b["ft"][m]; vt = b["vt"].copy(); vt[:, 1] = 1 - vt[:, 1]; c = vt[ft].mean(1); H, D, B = W.HEAD, W.HANDS, W.BODY; inside = lambda r: (c[:, 0] > r[0]) & (c[:, 0] < r[2]) & (c[:, 1] > r[1]) & (c[:, 1] < r[3])
    to = lambda r, y0, y1: np.stack([(vt[:, 0] - r[0]) / (r[2] - r[0]), y0 + (vt[:, 1] - r[1]) / (r[3] - r[1]) * (y1 - y0)], 1); disc = (c[:, 0] > .74) & (c[:, 1] > .855); sock = (c[:, 0] < .155) & (c[:, 1] > .355) & (c[:, 1] < .465); y = b["v"][fv].mean(1)[:, 1]; head = inside(H) & ~disc
    hands = inside(D) & ~disc & ~head & (np.abs(b["v"][fv].mean(1)[:, 0]) > 3); rest = ~(head | disc | sock | hands)
    return dict(fv=fv, ft=ft, head=head, hands=hands, body=rest, mouth=disc, socket=sock, uv_head=to(H, 0, 1), uv_hands=to(D, 0, .5), uv_body=to(B, .5, 1))


def push_inside(inner, tri_in, outer, tri_out, gap=.0035, reach=.03):
    """Moves points of an inner garment (or skin) under the outer one where they would show through."""
    n = glb.normals(outer, tri_out); q = outer[tri_out].mean(1); qn = unit(n[tri_out].sum(1)); P, N_ = np.concatenate([outer, q]), np.concatenate([n, qn]); d, i = cKDTree(P).query(inner, k=4); w = 1 / (d + 1e-4); w /= w.sum(1, keepdims=True); h = (((inner[:, None] - P[i]) * N_[i]).sum(2) * w).sum(1); nn = unit((N_[i] * w[..., None]).sum(1)); m = (d[:, 0] < reach) & (h > -gap); D = np.zeros_like(inner); D[m] = -nn[m] * (h[m] + gap)[:, None]
    if tri_in is not None and m.any():  # the cloth around it gives way too, or collars crumple
        e = np.unique(np.sort(np.concatenate([tri_in[:, [0, 1]], tri_in[:, [1, 2]], tri_in[:, [2, 0]]]), 1), axis=0); c = np.bincount(e.ravel(), minlength=len(inner))[:, None] + 1e-9
        for _ in range(4): s = np.zeros_like(D); np.add.at(s, e[:, 0], D[e[:, 1]]); np.add.at(s, e[:, 1], D[e[:, 0]]); s /= c; D = np.where(m[:, None], .55 * D + .45 * s, .35 * D + .65 * s)
        return push_inside(inner + D, None, outer, tri_out, gap * .75, reach)
    return inner + D


def build(rec, detail=1.0):
    v = mh.verts(mh.shape(**rec["shape"])); race = ("asian", "caucasian", "african")[int(np.argmax(rec["shape"].get("race", (0, 1, 0))))]; sole = 0
    if rec.get("shoes"): sole = max(0, -(mh.to_game(mh.fit(mh.clothes("clothes", rec["shoes"]), v), False)[:, 1].min() - mh.to_game(v, False)[:13380, 1].min()))
    off = np.array([0, -mh.to_game(v, False)[:13380, 1].min() + sole, 0]); g = v * mh.FLIP + off; G = skeleton(v, off); bones = [(n, NAMES.index(p) if p else -1, G[n]) for n, p in BONES]; BW = base_weights(); units = face_units(race); moved = {k: v + d for k, d in units.items()}
    put = lambda bind, x: mh.fit(bind, x) * mh.FLIP + off; S = skin_faces(); hide = np.zeros(len(v), bool); body, head, hair, info = [], [], [], {}
    allt = glb.tris(S["fv"]); nrm = glb.normals(g, allt); mg = {k: x * mh.FLIP + off for k, x in moved.items()}; hm_ = S["head"]; av = avg_head()
    ctx = dict(g=g, G=G, BW=BW, nrm=nrm, skin=np.unique(S["fv"][S["head"] | S["body"]]), avg=av, mg=mg, face_tri=(glb.tris(S["fv"][hm_]), glb.tris(S["ft"][hm_])), uv_head=S["uv_head"], bone=NAMES.index)
    # clothes, from the outside in
    worn = []
    for w in rec["clothes"]:
        p = W.piece(w["piece"]); a = dict(w=w, pos=put(p["bind"], v), tri=p["tri"], uv=p["uv"], tuv=p["tuv"], wgt=bound_weights(p["bind"]))
        for cut in w.get("cut", []): cut(a, ctx)
        worn.append(a); hide[hidden(w["piece"], w.get("bare", 0))] = True
    for i, a in enumerate(worn):
        for b in worn[:i]: a["pos"] = push_inside(a["pos"], a["tri"], b["pos"], b["tri"], gap=.007 if a["w"]["piece"] == "jacket_shirt" or b["w"]["piece"] == "dungarees" else .0035)
    for a in worn: body.append(solid(a["pos"], a["tri"], a["uv"], a["tuv"], a["wgt"], a["w"].get("as", a["w"]["piece"])))
    if rec.get("shoes"):
        c = mh.clothes("clothes", rec["shoes"]); q = put(c, v); T, U = fan(c); uv = c["vt"].copy(); uv[:, 1] = 1 - uv[:, 1]; wg = bound_weights(c)
        for a in worn:  # socks and heels stay inside the legs of the trousers
            if a["pos"][:, 1].min() < .2: up = q[:, 1] > a["pos"][:, 1].min() + .012; q[up] = push_inside(q[up], None, a["pos"], a["tri"], gap=.006, reach=.05)
        body.append(solid(q, T, uv, U, wg, "shoes")); hide[c["delete"]] = True
    # skin
    ok = ~hide[S["fv"]].all(1); Q = lambda m: (glb.tris(S["fv"][m]), glb.tris(S["ft"][m]))
    t, u = Q(S["head"] & ok); patch = np.zeros((len(mh.base()["vt"]), 2)); hm = [solid(g, t, S["uv_head"], u, BW, "skin_head", mg, nrm)]
    for k, x in (("mouth", 20), ("socket", 60)): t, u = Q(S[k] & ok); hm.append(solid(g, t, patch + [(W.PATCH[0] + x) / 1024, (W.PATCH[1] + 20) / 1024], u, BW, "skin_head", mg, nrm))
    head.append(join(hm, "skin_head")); legs = (g[S["fv"]].mean(1)[:, 1] < G["pelvis"][1, 3] + .05) & S["body"] if rec.get("tights") else np.zeros(len(S["fv"]), bool)
    bs = [solid(g, *(lambda t, u: (t, S["uv_" + k], u))(*Q(S[k] & ok & ~legs)), BW, "skin_body", None, nrm) for k in ("hands", "body") if (S[k] & ok & ~legs).any()]; body.append(join(bs, "skin_body"))
    if (legs & ok).any(): body.append(solid(g, *(lambda t, u: (t, S["uv_body"], u))(*Q(legs & ok)), BW, "tights", None, nrm))
    # eyes, brows, lashes, teeth
    c = mh.clothes("eyes", "low-poly"); T, U = fan(c); uv = c["vt"].copy(); uv[:, 1] = 1 - uv[:, 1]; wg = np.zeros((len(c["idx"]), len(NAMES))); q = put(c, v); wg[q[:, 0] > 0, NAMES.index("eye_r")] = 1; wg[q[:, 0] <= 0, NAMES.index("eye_l")] = 1; still = {k: q for k in FACE}; body_eye = solid(q, T, uv, U, wg, "eye", still); head.append(body_eye)
    for kind, name, mat in (("eyebrows", rec.get("brows", "eyebrow001"), "brow"), ("eyelashes", rec.get("lashes", "eyelashes01"), "lash")):
        c = mh.clothes(kind, name); T, U = fan(c); uv = c["vt"].copy(); uv[:, 1] = 1 - uv[:, 1]
        head.append(solid(put(c, v), T, uv, U, bound_weights(c), kind, {k: put(c, x) for k, x in moved.items()}))
    b0 = mh.base(); tm = np.isin(b0["fg"], ("helper-upper-teeth", "helper-lower-teeth", "helper-tongue")); vt = b0["vt"].copy(); vt[:, 1] = 1 - vt[:, 1]; M = W.MOUTH; tw = np.zeros_like(BW); tw[:, NAMES.index("head")] = 1
    head.append(solid(g, glb.tris(b0["fv"][tm]), (vt - M[:2]) / (np.array(M[2:]) - M[:2]), glb.tris(b0["ft"][tm]), tw, "teeth", mg))
    extra = [x for f in rec.get("extra", []) for x in f(ctx)]
    if rec.get("hair"):
        c = mh.clothes("hair", rec["hair"]); T, U = fan(c); uv = c["vt"].copy(); uv[:, 1] = 1 - uv[:, 1]; q = put(c, v)
        if rec["hair"] in ("bob01", "bob02", "braid01", "short03"): q = sweep(q, (G["eye_r"][:3, 3] + G["eye_l"][:3, 3]) / 2)
        if rec.get("hair_keep"): k = rec["hair_keep"](q[T].mean(1), G); T, U = T[k], U[k]
        if "hat" in ctx:  # only what hangs out from under it stays
            hp, ht, brim = ctx["hat"]; m = q[T].mean(1); y = brim[cKDTree(brim[:, [0, 2]]).query(m[:, [0, 2]])[1], 1]; k = m[:, 1] < y + .018; T, U = T[k], U[k]; q = push_inside(q, T, hp, ht, gap=.004, reach=.09)
        hair.append(solid(q, T, uv, U, bound_weights(c), "hair"))
    for kind, x in extra: s_ = solid(x["pos"], x["tri"], x["uv"], x["tuv"], x["wgt"], x["name"], x.get("morphs")); s_.update({"uv2": x["uv2"][glb.split_uv(x["tri"], x["tuv"])[1]]} if "uv2" in x else {}); dict(head=head, hair=hair, body=body)[kind].append(s_)
    return dict(v=v, g=g, G=G, bones=bones, head=head, body=body, hair=hair, off=off, nrm=nrm, tri=allt, worn=worn, sole=sole)


def sweep(q, eye):
    """Moves a fringe that hangs over one eye to the side of the face."""
    p = q - eye; m = (np.abs(p[:, 0]) < .045) & (p[:, 1] > -.03) & (p[:, 1] < .02) & (p[:, 2] < .03)
    if m.sum() < 4: return q
    s = np.sign(p[m, 0].sum()); z = p[:, 2] - .075; a = np.degrees(np.arctan2(p[:, 0] * s, -z)); r = np.hypot(p[:, 0], z); k = np.clip((.082 - p[:, 1]) / .065, 0, 1); k = k * k * (3 - 2 * k); on = (a > -30) & (a < 95); b = np.radians(np.where(on, a + 62 * k * (95 - a) / 125, a)); r = r * np.where(on, 1 + .06 * k * np.clip((95 - a) / 60, 0, 1) * 0 + .0, 1); return np.stack([np.sin(b) * r * s, p[:, 1], -np.cos(b) * r + .075], 1) + eye


def fan(c):
    T, U = [], []
    for a, b in c["faces"]:
        for i in range(1, len(a) - 1): T.append((a[0], a[i], a[i + 1])); U.append((b[0], b[i], b[i + 1]))
    return np.array(T), np.array(U)


@lru_cache(None)
def hidden(name, bare=0):
    """Body vertices a single garment covers: those of its suit that lie near its own cloth. `bare` keeps the skin within that many cm of its edges."""
    p = W.piece(name); v = mh.base()["v"]; q = mh.fit(p["bind"], v); T = q[p["tri"]]; pts = np.concatenate([q, T.mean(1), T[:, [0, 1]].mean(1), T[:, [1, 2]].mean(1)]); d = p["delete"]; dist = cKDTree(pts).query(v[d])[0]; d = d[dist < .55]
    if bare: rim = np.concatenate([q[l] for l in tailor.loops(p["tri"])]); d = d[cKDTree(rim).query(v[d])[0] > bare / 10]
    return d


@lru_cache(None)
def avg_head():
    v = mh.verts(mh.shape(.5, .6, .5, .5, .5)); e = (v[mh.group("joint-r-eye")].mean(0) + v[mh.group("joint-l-eye")].mean(0)) / 2; return (v - e) * mh.FLIP


def write(b, path):
    out = glb.Glb(); mats = {}
    def mat(n):
        if n not in mats: mats[n] = out.material(n, two_sided=n in ("hair", "eyebrows", "eyelashes") or n.startswith("fur"))
        return mats[n]
    skin = out.skeleton(b["bones"])
    for name in ("body", "head", "hair"):
        if b[name]: out.mesh(name, [dict(s, mat=mat(s["name"])) for s in b[name]], skin)
    out.save(path); return sum(len(s["tri"]) for n in ("body", "head", "hair") for s in b[n])
