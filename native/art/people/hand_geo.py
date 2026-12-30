"""The player's right arm: surface, bones and weights, from the MakeHuman body. The left one is its mirror image."""
import numpy as np
import mh, glb, subdiv

FINGERS = ("thumb", "index", "middle", "ring", "pinky")
LOOK = dict(gender=1, age=.62, muscle=.72, weight=.56, height=.55,
            extra={"hands/*-hand-fingers-diameter-incr": .55, "hands/*-hand-fingers-length-incr": .22, "arms/*-lowerarm-muscle-incr": .35})


def unit(x):
    x = np.asarray(x, float); return x / np.maximum(np.linalg.norm(x, axis=-1, keepdims=True), 1e-12)


def frame(o, y, z):
    """4x4 with Y along the bone and Z on the back of the hand side. X = Y x Z."""
    y = unit(y); z = np.asarray(z, float); z = unit(z - y * (z @ y)); m = np.eye(4); m[:3, 0], m[:3, 1], m[:3, 2], m[:3, 3] = np.cross(y, z), y, z, o; return m


def arm(level=1, look=LOOK):
    v = mh.verts(mh.shape(**look)); g = mh.to_game(v, False); B = mh.base(); bones, _ = mh.rig("default"); W, names = mh.weights("default")
    J = lambda k, e="head": mh.joint(v, bones[k + ".R"][e]) * mh.FLIP
    # ---- bones
    wrist = J("wrist"); mcp = {f: J(f"finger{i + 1}-1") for i, f in enumerate(FINGERS)}
    fwd = unit(mcp["middle"] - wrist); side = unit(mcp["pinky"] - mcp["index"]); dors = unit(np.cross(side, fwd))
    # right hand, palm down, pointing ahead: side is +X, forward -Z, back of the hand up
    out = [("upperarm", "", None), ("elbow_half", "upperarm", None), ("lowerarm", "upperarm", None), ("twist", "lowerarm", None), ("hand", "lowerarm", None)]
    rest = {}
    sh, el = J("upperarm01"), J("lowerarm01"); hinge = unit(np.cross(el - sh, wrist - el))
    rest["upperarm"] = frame(sh, el - sh, np.cross(hinge, el - sh)); rest["lowerarm"] = frame(el, wrist - el, np.cross(hinge, wrist - el))
    rest["elbow_half"] = rest["lowerarm"].copy(); rest["twist"] = frame((el + wrist) / 2, wrist - el, np.cross(hinge, wrist - el)); rest["hand"] = frame(wrist, fwd, dors)
    for k, i in (("palm_ring", 3), ("palm_pinky", 4)):
        out.append((k, "hand", None)); h = J(f"metacarpal{i}"); rest[k] = frame(h, mcp[FINGERS[i]] - h, dors)
    # thumb: its nail looks sideways. The bend plane comes from the thumb's own three joints and the palm.
    for i, f in enumerate(FINGERS):
        p = [J(f"finger{i + 1}-{k}") for k in (1, 2, 3)] + [J(f"finger{i + 1}-3", "tail")]
        if i == 0:
            z = unit(np.cross(p[3] - p[1], unit(mcp["middle"] - wrist) * 0 + np.cross(side, fwd))); z = z if z @ side < 0 else -z
            z = unit(z * .80 + dors * .60)
        else:
            z = dors
        parent = {"ring": "palm_ring", "pinky": "palm_pinky"}.get(f, "hand")
        for k in range(3):
            n = f"{f}_{k + 1}"; rest[n] = frame(p[k], p[k + 1] - p[k], z)
            out.append((n, parent if k == 0 else f"{f}_{k}", None))
            if not (i == 0 and k == 0):
                rest[n + "_half"] = rest[n].copy(); out.append((n + "_half", parent if k == 0 else f"{f}_{k}", None))
    order = [(n, p, rest[n]) for n, p, _ in out]
    # ---- surface
    pick = [i for i, n in enumerate(names) if n.endswith(".R") and n.startswith(("finger", "metacarpal", "wrist", "lowerarm", "upperarm"))]
    m = np.zeros(len(g), bool); m[:13380] = W[:13380][:, pick].sum(1) > .5
    sel = np.all(m[B["fv"]], 1) & (B["fg"] == "body"); fv, ft = B["fv"][sel], B["ft"][sel]
    u, inv = np.unique(fv, return_inverse=True); fv = inv.reshape(fv.shape); ut, inv = np.unique(ft, return_inverse=True); ft = inv.reshape(ft.shape)
    pos, uv, w = g[u], B["vt"][ut], W[u]
    # ---- weights: MakeHuman's bones to ours, with a half bone in every bend so knuckles stay round
    idx = {n: i for i, (n, _, _) in enumerate(order)}; new = np.zeros((len(u), len(order)))
    def take(*q):
        return w[:, [names.index(x + ".R") for x in q]].sum(1)
    new[:, idx["upperarm"]] = take("upperarm01", "upperarm02"); new[:, idx["lowerarm"]] = take("lowerarm01"); new[:, idx["twist"]] = take("lowerarm02")
    new[:, idx["hand"]] = take("wrist", "metacarpal1", "metacarpal2"); new[:, idx["palm_ring"]] = take("metacarpal3"); new[:, idx["palm_pinky"]] = take("metacarpal4")
    for i, f in enumerate(FINGERS):
        for k in (1, 2, 3):
            new[:, idx[f"{f}_{k}"]] = take(f"finger{i + 1}-{k}")
    new /= np.maximum(new.sum(1, keepdims=True), 1e-9)
    data = [new]
    for _ in range(level):
        pos, fv, uv, ft, data = subdiv.catmull_clark(pos, fv, uv, ft, data)
    new = data[0]
    pairs = [("upperarm", "lowerarm", "elbow_half")] + [(p, n, n + "_half") for n, p, _ in order if n + "_half" in idx]
    for a, b, h in reversed(pairs):
        wa, wb = new[:, idx[a]].copy(), new[:, idx[b]].copy(); s = wa + wb; t = np.where(s > 1e-6, wb / np.maximum(s, 1e-9), 0)
        t = np.clip((t - .5) * 1.25 + .5, 0, 1)
        new[:, idx[a]], new[:, idx[b]], new[:, idx[h]] = s * np.maximum(0, 1 - 2 * t), s * np.maximum(0, 2 * t - 1), s * (1 - np.abs(2 * t - 1))
    return dict(pos=pos, fv=fv, uv=uv, ft=ft, w=new, bones=order, idx=idx)


# ---------------------------------------------------------------- posing, for checks and for the grip solver
def rot(axis, a):
    c, s = np.cos(a), np.sin(a); m = np.eye(3); i, j = {"x": (1, 2), "y": (2, 0), "z": (0, 1)}[axis]; m[i, i] = m[j, j] = c; m[i, j], m[j, i] = -s, s; return m


def fk(A, local, root=None):
    """local: {bone: 3x3 turn on top of its rest}. Returns global 4x4 per bone; half bones follow by themselves."""
    G = {}; R = {n: m for n, _, m in A["bones"]}
    for n, p, m in A["bones"]:
        l = (np.linalg.inv(R[p]) @ m) if p else (np.eye(4) if root is None else root) @ m
        q = local.get(n)
        if n.endswith("_half"):
            c = local.get("lowerarm" if n == "elbow_half" else n[:-5]); q = None if c is None else half(c)
        if q is not None:
            l = l.copy(); l[:3, :3] = l[:3, :3] @ q
        G[n] = G[p] @ l if p else l
    return G


def half(m):
    q = glb.quat(m); q = q if q[3] >= 0 else -q; q = q + [0, 0, 0, 1]; q /= np.linalg.norm(q); return mat(q)


def mat(q):
    x, y, z, w = q
    return np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
                     [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])


def skin(A, G, pos=None, w=None):
    pos = A["pos"] if pos is None else pos; w = A["w"] if w is None else w; out = np.zeros_like(pos)
    for i, (n, _, m) in enumerate(A["bones"]):
        k = w[:, i] > 1e-4
        if k.any():
            M = G[n] @ np.linalg.inv(m); out[k] += w[k, i, None] * (pos[k] @ M[:3, :3].T + M[:3, 3])
    return out


def curl(a, spread=0, twist=0):
    """Finger joint: `a` degrees toward the palm, spread in degrees toward the little finger side."""
    return rot("z", np.radians(-spread)) @ rot("x", np.radians(-a)) @ rot("y", np.radians(twist))
