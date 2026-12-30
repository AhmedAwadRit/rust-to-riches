"""Closes a hand around a thing until the skin touches it, so no finger hangs in the air and none goes through."""
import numpy as np
from scipy.spatial import cKDTree
import glb, hand_geo as H

SOFT = 0.0011  # how far flesh gives way, meters


def rod(c, a, r, half=1.0):
    c, a = np.array(c, float), H.unit(a)
    def f(p):
        q = p - c; t = q @ a; return np.maximum(np.linalg.norm(q - t[:, None] * a, axis=1) - r, np.abs(t) - half)
    f.shape = [("rod", c, a, r, half)]; return f


def ball(c, r):
    f = lambda p: np.linalg.norm(p - np.array(c, float), axis=1) - r; f.shape = [("ball", np.array(c, float), r)]; return f


def slab(c, R, half, round_=0.002):
    """A box; R has its axes as columns."""
    c, R, half = np.array(c, float), np.array(R, float), np.array(half, float) - round_
    def f(p):
        q = np.abs((p - c) @ R) - half; return np.linalg.norm(np.maximum(q, 0), axis=1) + np.minimum(q.max(1), 0) - round_
    f.shape = [("slab", c, R, half + round_)]; return f


def union(*fs):
    g = lambda p: np.min([f(p) for f in fs], 0); g.shape = [x for f in fs for x in f.shape]; return g


class Hand:
    """The right hand on its own, in the hand bone's space (Y fingers, Z back of the hand, X toward the little finger)."""
    def __init__(self):
        A = H.arm(0); self.A = A; self.arm_rest = {n: m for n, _, m in A["bones"]}; ix = A["idx"]; self.root = np.linalg.inv(dict((n, m) for n, _, m in A["bones"])["hand"]); hand = [i for n, i in ix.items() if i >= ix["hand"]]
        self.use = A["w"][:, hand].sum(1) > .98; self.pos, self.w = A["pos"][self.use] @ self.root[:3, :3].T + self.root[:3, 3], A["w"][self.use]
        pick = lambda *n: self.w[:, [ix[k] for k in n if k in ix]].sum(1) > .55
        self.seg = {(f, k): pick(f"{f}_{k}", f"{f}_{k}_half") for f in H.FINGERS for k in (1, 2, 3)}; self.palm = pick("hand", "palm_ring", "palm_pinky"); self.seg["thumb", 1] = pick("thumb_1")
        tri = glb.tris(A["fv"]); ren = -np.ones(len(A["pos"]), int); ren[self.use] = np.arange(self.use.sum()); self.tri = ren[tri[self.use[tri].all(1)]]
        self.B = [(n, p, self.root @ m) for n, p, m in A["bones"]]; self.Bd = {n: m for n, _, m in self.B}

    def bent(self, loc):
        G = H.fk(dict(bones=self.B), loc); return H.skin(dict(bones=self.B), G, self.pos, self.w), G

    def settle(self, make, down=(0, 0, -1), lo=0.0, hi=0.09):
        """Moves a thing along `down` out of the palm until it only just rests in it. `make(offset)` returns its distance function."""
        p, _ = self.bent({f"{f}_1": H.curl(14) for f in H.FINGERS[1:]}); p = p[np.logical_or.reduce([self.palm] + [self.seg[f, 1] for f in H.FINGERS[1:]])]; d = np.array(down, float)
        # come in from outside: the hand is a hollow shell, so from the inside nothing would touch
        m = hi
        while m > lo and make(d * m)(p).min() > -SOFT:
            m -= .0005
        return d * m

    def close(self, sdf, start=None, order=None, speed=None, thumb=True, limit=None, step=3.0, stop=None):
        """Curls every finger joint by joint until that part of it touches. Returns {bone: 3x3}, and angles for reading."""
        ang = {f: [0., 0., 0.] for f in H.FINGERS}; spread = {f: 0. for f in H.FINGERS}; base = dict(start or {}); speed = speed or {}; lim = dict(dict.fromkeys(H.FINGERS[1:], (92, 108, 72)), thumb=(0, 62, 82)); lim.update(limit or {})
        for f, v in base.items():
            if f in ang and isinstance(v, (tuple, list)):
                ang[f] = list(v[:3]); spread[f] = v[3] if len(v) > 3 else 0.
        loc = lambda: {**{f"{f}_{k + 1}": H.curl(ang[f][k], spread[f] if k == 0 else 0) for f in H.FINGERS[1:] for k in range(3)}, "thumb_1": base.get("thumb_1", np.eye(3)), "thumb_2": H.curl(ang["thumb"][1]), "thumb_3": H.curl(ang["thumb"][2]), **{k: v for k, v in base.items() if k.startswith("palm")}}
        fixed = []
        for f in (order or ("index", "middle", "ring", "pinky") + (("thumb",) if thumb else ())):
            if stop and f in stop: continue
            v = speed.get(f, (.9, 1.0, .62) if f != "thumb" else (0, .8, 1.0)); live = [v[0] > 0, True, True]; p, _ = self.bent(loc()); wall = None
            block = [p[self.palm]] if f != "thumb" else [p[self.palm]] ; block += [p[self.seg[g, k]] for g in fixed for k in (1, 2, 3)] if f == "thumb" else []
            tree = cKDTree(np.concatenate(block)); nr = glb.normals(p, self.tri); kept = np.concatenate([np.nonzero(self.palm)[0]] + ([np.nonzero(self.seg[g, k])[0] for g in fixed for k in (1, 2, 3)] if f == "thumb" else [])); wn = nr[kept]; wp = p[kept]
            def hit(k):
                q = self.bent(loc())[0][self.seg[f, k]]; a = sdf(q).min()
                if k >= 2 and not (f == "thumb" and k == 2):
                    d, i = tree.query(q); near = d < .012; inside = (((q - wp[i]) * wn[i]).sum(1) - 0)[near]; a = min(a, inside.min() + .0002 if len(inside) else 1)
                return a < -SOFT * .7
            for t in range(60):
                if not any(live): break
                for k in range(3):
                    if not live[k]: continue
                    old = ang[f][k]; ang[f][k] = min(lim[f][k], old + step * v[k])
                    # whatever is beyond this joint moves too: stop if any of it touches
                    if any(hit(j) for j in range(k + 1, 4)):
                        ang[f][k] = old; live[k] = False
                    elif ang[f][k] >= lim[f][k]: live[k] = False
            fixed.append(f)
        return loc(), {f: [round(float(x), 1) for x in a] for f, a in ang.items()}

    def thumb(self, loc, sdf, want=None, pad=None, comfort=1.0, fixed=("index", "middle", "ring", "pinky"), start=(18, 4, -10, 18, 22), reach=None):
        """Finds how the thumb lies on the thing or on the fingers around it: five angles (toward the palm, across it, roll, middle joint, end joint),
        searched so that its pad touches, nothing goes inside, and it stays close to `want`."""
        self.last = getattr(sdf, "shape", [])  # for pictures
        want = np.array(want if want is not None else start, float); G0 = H.fk(dict(bones=self.B), loc); keep = np.nonzero(self.seg["thumb", 1] | self.seg["thumb", 2] | self.seg["thumb", 3])[0]
        p, _ = self.bent(loc); nr = glb.normals(p, self.tri); others = np.concatenate([np.nonzero(self.seg[f, k])[0] for f in fixed for k in (1, 2, 3)]) if fixed else np.nonzero(self.palm)[0]
        tree, op, on = cKDTree(p[others]), p[others], nr[others]; R1 = self.Bd["thumb_1"]; inv = {n: np.linalg.inv(self.Bd[n]) for n in ("thumb_1", "thumb_2", "thumb_2_half", "thumb_3", "thumb_3_half", "hand")}
        ix = self.A["idx"]; W = self.w[keep][:, [ix[n] for n in inv]]; P = self.pos[keep]; bn = glb.normals(self.pos, self.tri)[keep]
        in3 = (P - self.Bd["thumb_3"][:3, 3]) @ self.Bd["thumb_3"][:3, :3]; n3 = bn @ self.Bd["thumb_3"][:3, :3]; is_pad = self.seg["thumb", 3][keep] & (n3[:, 2] < -.45) & (in3[:, 1] > in3[:, 1].max() * .45) & (in3[:, 1] < in3[:, 1].max() * .92)
        low = np.array([-15, -25, -50, -8, -12]); high = np.array([62, 40, 30, 62, 85]); lims = np.radians(1)
        turn = self._thumb_turn
        def mesh(q):
            l = {"thumb_1": turn(q), "thumb_2": H.curl(q[3]), "thumb_3": H.curl(q[4])}; G = {"hand": np.eye(4)}; par = {"thumb_1": "hand", "thumb_2": "thumb_1", "thumb_2_half": "thumb_1", "thumb_3": "thumb_2", "thumb_3_half": "thumb_2"}
            for n in ("thumb_1", "thumb_2", "thumb_2_half", "thumb_3", "thumb_3_half"):
                m = inv[par[n]] @ self.Bd[n]; r = l.get(n); r = H.half(l[n[:-5]]) if r is None else r; m = m.copy(); m[:3, :3] = m[:3, :3] @ r; G[n] = G[par[n]] @ m
            out = np.zeros_like(P)
            for i, n in enumerate(inv):
                M = G[n] @ inv[n]; out += W[:, i, None] * (P @ M[:3, :3].T + M[:3, 3])
            return out, l
        def cost(q):
            v, _ = mesh(q); a = sdf(v); d, i = tree.query(v, distance_upper_bound=.02); near = np.isfinite(d); b = np.full(len(v), .02); b[near] = np.where(((v[near] - op[i[near]]) * on[i[near]]).sum(1) < 0, -1, 1) * d[near]
            s = np.minimum(a, b); deep = np.maximum(0, -s - SOFT); tip = s[is_pad]; c = (np.abs(np.sort(tip)[:4].mean()) * 1000) ** 2 * .6 + (deep * 1000).max() ** 2 * 3 + (deep.sum() * 1000) * .4 + comfort * (((q - want) / 22) ** 2).sum()
            if reach is not None: c += 30 * np.linalg.norm(v[is_pad].mean(0) - reach) * 100
            return c
        best, bq = 1e9, None
        for a in (-5, 10, 25, 40):
            for b_ in (-15, 0, 15, 30):
                for r in (-35, -10, 15):
                    for m in (5, 30):
                        for e in (10, 45):
                            q = np.array([a, b_, r, m, e], float); c = cost(q)
                            if c < best: best, bq = c, q
        size = 8.0
        while size > .4:
            moved = False
            for k in range(5):
                for s in (1, -1):
                    q = bq.copy(); q[k] = np.clip(q[k] + s * size, low[k], high[k]); c = cost(q)
                    if c < best - 1e-6: best, bq, moved = c, q, True
            if not moved: size *= .5
        return {**loc, **mesh(bq)[1]}, [round(float(x), 1) for x in bq], round(float(best), 2)


    def _thumb_turn(self, q):
        R1 = self.Bd["thumb_1"]; d = R1[:3, 1]; m = mat_axis(np.cross(d, [0, 0, -1.]), q[0]); m = mat_axis([0, 0, -1.], -q[1]) @ m; m = mat_axis(m @ d, q[2]) @ m; return R1[:3, :3].T @ m @ R1[:3, :3]

    def lay_thumb(self, loc, q):
        """The thumb exactly where it is asked to be: the same five angles as in `thumb`."""
        return {**loc, "thumb_1": self._thumb_turn(q), "thumb_2": H.curl(q[3]), "thumb_3": H.curl(q[4])}

    def pad(self, loc, f, side=None, k=3):
        """Middle and outward direction of a fingertip's pad, or of the flank of finger bone k that looks to `side`."""
        p, G = self.bent(loc); n = glb.normals(p, self.tri); m = np.nonzero(self.seg[f, k])[0]; A = G[self.A["idx"][f"{f}_{k}"]] if not isinstance(G, dict) else G[f"{f}_{k}"]
        want = -A[:3, 2] if side is None else H.unit(np.array(side, float)); y = (p[m] - A[:3, 3]) @ A[:3, 1]; top = y.max(); c = n[m] @ want; ok = (c > .8) & (y > top * (.4 if k == 3 else .3)) & (y < top * (.85 if k == 3 else .8)); ok = ok if ok.any() else c > c.max() - .1; return p[m][ok].mean(0), H.unit(n[m][ok].mean(0))


def mat_axis(a, deg):
    a = H.unit(a); s, c = np.sin(np.radians(deg)), np.cos(np.radians(deg)); k = np.array([[0, -a[2], a[1]], [a[2], 0, -a[0]], [-a[1], a[0], 0]]); return np.eye(3) + s * k + (1 - c) * k @ k
