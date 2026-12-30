"""MakeHuman's base mesh, body shapes, clothes and rigs as plain numpy arrays. Needs numpy only, so it runs without Blender.

The data is the CC0 part of MPFB 2.0.18 and the makehuman_system_assets pack (see docs/ASSET_LICENSES.md); no MPFB code is used.
Everything that leaves this file is in Godot space: meters, Y up, front -Z, the person's right is +X.
"""
import gzip, itertools, json, os
from functools import lru_cache
import numpy as np

EXT = os.path.join(os.path.expanduser("~"), "Tools", "blender-rtr", "extensions")
DATA = os.path.join(EXT, "user_default", "mpfb", "data")
ASSETS = os.path.join(EXT, ".user", "user_default", "mpfb", "data")
FLIP = np.array([-0.1, 0.1, -0.1])  # decimeters facing +Z -> meters facing -Z


@lru_cache(None)
def base():
    """v (19158,3) in MakeHuman's own space, vt, faces [(group, [vi x4], [ti x4])] as arrays, groups name -> face mask."""
    v, vt, fv, ft, fg, g = [], [], [], [], [], ""
    for l in open(os.path.join(DATA, "3dobjs", "base.obj"), encoding="utf8"):
        w = l.split()
        if not w:
            continue
        if w[0] == "v":
            v.append([float(x) for x in w[1:4]])
        elif w[0] == "vt":
            vt.append([float(x) for x in w[1:3]])
        elif w[0] == "g":
            g = w[1]
        elif w[0] == "f":
            p = [x.split("/") for x in w[1:]]
            fv.append([int(x[0]) - 1 for x in p]); ft.append([int(x[1]) - 1 for x in p]); fg.append(g)
    return dict(v=np.array(v), vt=np.array(vt), fv=np.array(fv), ft=np.array(ft), fg=np.array(fg))


@lru_cache(None)
def target(name):
    """A shape change as (indices, deltas), MakeHuman space."""
    i, d = [], []
    with gzip.open(os.path.join(DATA, "targets", name + ".target.gz"), "rt", encoding="utf8") as f:
        for l in f:
            w = l.split()
            if len(w) == 4 and w[0].isdigit():
                i.append(int(w[0])); d.append([float(x) for x in w[1:]])
    return np.array(i, int), np.array(d).reshape(-1, 3)


@lru_cache(None)
def _macro():
    return json.load(open(os.path.join(DATA, "targets", "macrodetails", "macro.json")))["macrotargets"]


def _parts(kind, value):
    out = []
    for p in _macro()[kind]["parts"]:
        if p["lowest"] < value < p["highest"]:
            k = min(1.0, max(0.0, (value - p["lowest"]) / (p["highest"] - p["lowest"])))
            out = [(p["low"], 1 - k), (p["high"], k)]
    return [(n, w) for n, w in out if n and w > 0.01]


def shape(gender=1.0, age=0.6, muscle=0.5, weight=0.5, height=0.5, proportions=0.6, cup=0.5, firm=0.5,
          race=(0.0, 1.0, 0.0), extra=None):
    """Weighted list of targets. gender 0 female..1 male, age 0.5 = 25 years, 1.0 = 90. race: asian, caucasian, african.
    `extra`: {target: weight}; 'l-'/'r-' names may be given once as '*-'; 'a|b' picks a for negative and b for positive weights."""
    q = {k: _parts(k, x) for k, x in dict(gender=gender, age=age, muscle=muscle, weight=weight, height=height,
                                          proportions=proportions, cupsize=cup, firmness=firm).items()}
    out = []
    for r, rw in zip(("asian", "caucasian", "african"), race):
        out += [(f"macrodetails/{r}-{g}-{a}", rw * gw * aw) for (g, gw), (a, aw) in itertools.product(q["gender"], q["age"])]
    for (g, gw), (a, aw), (m, mw), (w, ww) in itertools.product(q["gender"], q["age"], q["muscle"], q["weight"]):
        k, n = gw * aw * mw * ww, f"{g}-{a}-{m}-{w}"
        out.append(("macrodetails/universal-" + n, k))
        out += [(f"macrodetails/height/{n}-{h}", k * hw) for h, hw in q["height"]]
        out += [(f"macrodetails/proportions/{n}-{p}", k * pw) for p, pw in q["proportions"]]
        if g == "female":
            out += [(f"breast/{n}-{c}-{f}", k * cw * fw) for (c, cw), (f, fw) in itertools.product(q["cupsize"], q["firmness"])]
    for n, w in (extra or {}).items():
        if "|" in n:
            head, tail = n.rsplit("/", 1)
            stem, ends = tail.rsplit("-", 1) if "-" in tail else ("", tail)
            lo, hi = ends.split("|")
            n = f"{head}/{stem}-{hi if w > 0 else lo}"; w = abs(w)
        for s in ("l-", "r-") if "*-" in n else ("",):
            out.append((n.replace("*-", s), w))
    return [(n, w) for n, w in out if w > 0.005]


def verts(targets):
    v = base()["v"].copy()
    for n, w in targets:
        try:
            i, d = target(n)
        except FileNotFoundError:
            if n.startswith(("macrodetails/proportions", "breast/", "macrodetails/height", "macrodetails/universal")):
                continue  # some average combinations have no file because they change nothing
            raise
        v[i] += d * w
    return v


def to_game(v, ground=True):
    """Meters, Godot axes, feet on y=0."""
    out = v * FLIP
    if ground:
        out[:, 1] -= out[:13380, 1].min()
    return out


# ---------------------------------------------------------------- clothes and hair
@lru_cache(None)
def clothes(kind, name):
    """A piece bound to the base mesh: verts idx/w/off, scales, own uv and faces, base verts it hides."""
    d = os.path.join(ASSETS, kind, name)
    idx, w, off, dele, scale, mode, obj = [], [], [], [], {}, "", name + ".obj"
    for l in open(os.path.join(d, name + ".mhclo"), encoding="utf8", errors="replace"):
        s = l.split()
        if not s or s[0].startswith("#"):
            continue
        if s[0].isdigit() and mode == "v":
            if len(s) == 1:
                idx.append([int(s[0])] * 3); w.append([1, 0, 0]); off.append([0, 0, 0])
            else:
                idx.append([int(x) for x in s[:3]]); w.append([float(x) for x in s[3:6]]); off.append([float(x) for x in s[6:9]])
        elif s[0].isdigit() and mode == "d":
            it = iter(s); last = 0; rng = False
            for x in it:
                if x == "-":
                    rng = True
                elif rng:
                    dele += range(last, int(x) + 1); rng = False
                else:
                    last = int(x); dele.append(last)
        else:
            mode = {"verts": "v", "delete_verts": "d", "weights": ""}.get(s[0], mode)
            if s[0] == "obj_file":
                obj = s[1]
            if s[0] in ("x_scale", "y_scale", "z_scale"):
                scale["xyz".index(s[0][0])] = (int(s[1]), int(s[2]), float(s[3]))
    vt, faces = [], []
    for l in open(os.path.join(d, obj), encoding="utf8", errors="replace"):
        s = l.split()
        if s and s[0] == "vt":
            vt.append([float(x) for x in s[1:3]])
        elif s and s[0] == "f":
            p = [x.split("/") for x in s[1:]]
            faces.append(([int(x[0]) - 1 for x in p], [int(x[1]) - 1 for x in p]))
    return dict(idx=np.array(idx), w=np.array(w), off=np.array(off), delete=np.array(sorted(set(dele)), int), scale=scale,
                vt=np.array(vt), faces=faces, dir=d)


def fit(c, v):
    """Clothes vertices for body `v` (MakeHuman space)."""
    s = np.array([abs(v[c["scale"][a][0], a] - v[c["scale"][a][1], a]) / c["scale"][a][2] if a in c["scale"] else 1.0 for a in range(3)])
    return (v[c["idx"]] * c["w"][..., None]).sum(1) + c["off"] * s


# ---------------------------------------------------------------- skeleton
@lru_cache(None)
def rig(name):
    r = json.load(open(os.path.join(DATA, "rigs", "standard", f"rig.{name}.json")))
    w = json.load(open(os.path.join(DATA, "rigs", "standard", f"weights.{name}.json")))["weights"]
    return r.get("bones", r), w


@lru_cache(None)
def groups():
    return json.load(open(os.path.join(DATA, "mesh_metadata", "basemesh_vertex_groups.json")))


def group(name):
    out = []
    for a, b in groups()[name]:
        out += range(a, b + 1)
    return np.array(out)


def joint(v, end):
    """Where one end of a bone is, for body v."""
    s = end["strategy"]
    if s == "CUBE":
        return v[group(end["cube_name"])].mean(0)
    if s == "VERTEX":
        return v[end["vertex_index"]]
    if s in ("MEAN", "XYZ"):
        q = v[np.array(end["vertex_indices"])]
        return q.mean(0) if s == "MEAN" else np.array([q[0][0], q[1][1], q[2][2]])
    raise ValueError(s)


def weights(name):
    """Dense (19158, bones) skin weights of a standard rig and the bone order."""
    bones, w = rig(name)
    names = list(bones)
    out = np.zeros((len(base()["v"]), len(names)))
    for i, n in enumerate(names):
        for vi, x in w.get(n, []):
            out[vi, i] += x
    return out / np.maximum(out.sum(1, keepdims=True), 1e-9), names
