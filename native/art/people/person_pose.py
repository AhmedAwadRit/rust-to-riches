"""Everyday poses, solved for one body at a time: hands land on that person's own hips, chin and pockets, feet stay on the floor.

`solve(b)` takes what person_build.build returned and gives {pose: flat list}: pelvis xyz, for each foot (right first) the ankle xyz, turn xyzw and how far the heel is up in degrees, then a
turn xyzw for every bone in NAMES, local to its parent, as Skeleton3D wants it.
"""
import numpy as np
from scipy.spatial import cKDTree
import glb, mh
from grip import mat_axis
from person_build import NAMES, FINGERS, frame, unit

v3 = lambda *a: np.array(a, float)
D = np.radians
rx, ry, rz = (lambda a: mat_axis(v3(1, 0, 0), a)), (lambda a: mat_axis(v3(0, 1, 0), a)), (lambda a: mat_axis(v3(0, 0, 1), a))
turn = lambda bend=0, yaw=0, lean=0: ry(yaw) @ rx(-bend) @ rz(-lean)   # bend forward, turn to the left, lean to the right
# knuckle, middle, end joint and spread for index..pinky; thumb: to the palm, across, roll, middle, end
HANDS = dict(
    relaxed=((27, 38, 20, -1), (31, 42, 22, 0), (34, 44, 24, 1), (36, 44, 24, 2), (14, 6, -10, 16, 18)), open=((6, 12, 6, -4), (8, 14, 8, 0), (12, 18, 10, 3), (16, 22, 12, 7), (-4, -8, 0, 8, 6)), flat=((8, 10, 6, -1), (9, 11, 7, 0), (10, 12, 7, 1), (12, 14, 8, 2), (8, 2, -8, 8, 10)),
    fist=((66, 84, 48, 0), (72, 88, 50, 0), (74, 90, 50, 0), (74, 88, 50, 0), (40, 18, -26, 30, 38)), point=((4, 8, 4, 0), (62, 80, 46, 0), (68, 84, 48, 0), (70, 84, 48, 0), (36, 16, -24, 30, 30)), wrap=((34, 34, 18, -1), (38, 36, 18, 0), (42, 38, 20, 1), (46, 40, 22, 2), (18, 0, -10, 14, 18)),
    phone=((20, 40, 24, -3), (30, 44, 26, 0), (34, 46, 26, 1), (38, 46, 26, 3), (4, -2, -8, 12, 14)),
    chin=((30, 62, 34, 0), (48, 74, 40, 0), (56, 78, 42, 0), (60, 78, 42, 0), (-4, -16, -4, 8, 8)), pocket=((22, 14, 8, 0), (22, 14, 8, 0), (24, 16, 8, 0), (26, 18, 10, 0), (-2, -8, 0, 8, 8)), hold=((44, 50, 28, 0), (48, 54, 30, 0), (52, 56, 30, 0), (54, 56, 30, 0), (34, 14, -22, 20, 26)), shake=((26, 26, 14, -2), (32, 30, 16, 0), (38, 32, 18, 1), (42, 34, 20, 3), (16, -4, -8, 16, 18)))


class Body:
    def __init__(s, b):
        s.G, s.g, s.nrm, s.b = b["G"], b["g"], b["nrm"], b; s.par = {n: (NAMES[p] if p >= 0 else None) for n, p, _ in b["bones"]}; s.rel = {n: np.linalg.inv(s.G[p]) @ s.G[n] if p else s.G[n] for n, p in s.par.items()}
        from person_build import base_weights
        s.W = base_weights(); s.L = {k: np.linalg.norm(s.G[y][:3, 3] - s.G[x][:3, 3]) for k, x, y in (("ua", "upperarm_r", "lowerarm_r"), ("fa", "lowerarm_r", "hand_r"), ("th", "thigh_r", "calf_r"), ("sh", "calf_r", "foot_r"))}
        s.size = s.g[:13380, 1].max() / 1.75; s.chest = s.G["spine_03"][1, 3]; s.hip = s.G["thigh_r"][1, 3]; s.cloth = np.concatenate([w["pos"] for w in b["worn"]]); s.tree = cKDTree(s.cloth); s.marks = {}
        avg = mh.to_game(mh.verts(mh.shape(.5, .6, .5, .5, .5))); s.avg = avg

    def front_at(s, x, y):
        """How far back the front of the clothed trunk lies at a place seen from the breastbone; +9 beside the body."""
        if not hasattr(s, "map"):
            tr = [NAMES.index(n) for n in ("pelvis", "spine_01", "spine_02", "spine_03")]; o = (s.G["neck_01"][:3, 3] + s.G["spine_03"][:3, 3]) / 2; s.map = np.full((40, 60), 9.0)
            for w in s.b["worn"]:
                full = np.zeros((len(w["pos"]), len(NAMES))) if w["wgt"].shape[1] != len(NAMES) else w["wgt"]
                if full is not w["wgt"]: np.put_along_axis(full, w["jnt"].astype(int), w["wgt"], 1)
                q = w["pos"][full[:, tr].sum(1) > .75] - o; q = q[q[:, 2] < .02]; i, j = np.round(q[:, 0] / .015 + 20).astype(int), np.round(q[:, 1] / .015 + 44).astype(int); ok = (i >= 0) & (i < 40) & (j >= 0) & (j < 60); np.minimum.at(s.map, (i[ok], j[ok]), q[ok, 2])
            m = np.pad(s.map, 1, constant_values=9.0); s.map = np.min([m[1 + a:41 + a, 1 + b:61 + b] for a in (-1, 0, 1) for b in (-1, 0, 1)], 0)
        i, j = np.round(np.asarray(x) / .015 + 20).astype(int), np.round(np.asarray(y) / .015 + 44).astype(int); return np.where((i >= 0) & (i < 40) & (j >= 0) & (j < 60), s.map[np.clip(i, 0, 39), np.clip(j, 0, 59)], 9.0)

    def inside(s, G, A, B, r):
        """How deep a stretch of arm of radius r sits in the trunk."""
        o = (G["neck_01"][:3, 3] + G["spine_03"][:3, 3]) / 2; q = (A + (B - A) * np.linspace(0, 1, 9)[:, None] - o) @ G["spine_03"][:3, :3]; f = s.front_at(q[:, 0], q[:, 1]); return float(np.where(f < 5, np.maximum(0, q[:, 2] + r - f), 0).max())

    def mark(s, x, y, z):
        """The skin vertex closest to a point of the average body (1.70 m), and how far this person's clothes stand off it."""
        k = (x, y, z)
        if k not in s.marks:
            i = int(np.argmin(np.linalg.norm(s.avg[:13380] - v3(x, y, z), axis=1))); n = s.nrm[i]; e = s.cloth[s.tree.query_ball_point(s.g[i], .05)] - s.g[i]; h = e @ n; h = h[np.linalg.norm(e - h[:, None] * n, axis=1) < .02]; s.marks[k] = (i, max(0.0, h.max() if len(h) else 0.0))
        return s.marks[k]

    def at(s, G, m, out=0.0):
        """Where that point is when the bones stand as G, lifted off the clothes by `out`; and its normal."""
        i, h = s.mark(*m); M = sum(s.W[i, k] * (G[NAMES[k]] @ np.linalg.inv(s.G[NAMES[k]])) for k in np.nonzero(s.W[i] > .01)[0] if NAMES[k] in G); w = sum(s.W[i, k] for k in np.nonzero(s.W[i] > .01)[0] if NAMES[k] in G); M = M / w; n = unit(M[:3, :3] @ s.nrm[i]); return M[:3, :3] @ s.g[i] + M[:3, 3] + n * (h + out), n


def girth(s, bone, t, d):
    """How far the clothes reach out from the middle of a limb, `t` meters along the bone, in direction d as the bone sees it."""
    q = (s.cloth - s.G[bone][:3, 3]) @ s.G[bone][:3, :3]; m = (np.abs(q[:, 1] - t) < .03) & (np.hypot(q[:, 0], q[:, 2]) < .13); h = q[m] @ d; side = np.linalg.norm(q[m][:, [0, 2]] - h[:, None] * d[[0, 2]], axis=1); h = h[side < .035]; return float(h.max()) if len(h) else .05 * s.size


def two_bones(A, C, l1, l2, pole):
    d = C - A; L = np.linalg.norm(d); far = (l1 + l2) * .995; C = A + d * min(1, far / L); L = min(L, far); d = unit(d); c = np.clip((l1 * l1 + L * L - l2 * l2) / (2 * l1 * L), -1, 1); p = unit(pole - d * (pole @ d)); return A + d * l1 * c + p * l1 * np.sqrt(1 - c * c), C


def swing_twist(R, rest, axis):
    """Angle of R against `rest` carried along to the same axis, in degrees."""
    a, b = rest[:, 1], axis; c = np.cross(a, b); s_ = np.linalg.norm(c); S = np.eye(3) if s_ < 1e-6 else mat_axis(c, np.degrees(np.arctan2(s_, a @ b))); q = glb.quat(R @ (S @ rest).T); t = np.degrees(2 * np.arctan2(q[:3] @ axis, q[3])); return (t + 180) % 360 - 180


def apart(A, B, C, E):
    t = np.linspace(0, 1, 11)[:, None]; return float(np.linalg.norm((A + (B - A) * t)[:, None] - (C + (E - C) * t)[None], axis=2).min())


def arm(s, G, side, wrist, R, pole, ease=True):
    """Bends one arm to a wrist and hand direction. Looks for the elbow height that turns the wrist least."""
    sg = 1 if side == "r" else -1; A = (G[f"clavicle_{side}"] @ s.rel[f"upperarm_{side}"])[:3, 3]; best = None
    o = 'l' if side == 'r' else 'r'
    for sw in range(-60, 61, 6) if ease == 'wide' else (-30, -20, -10, 0, 10, 20, 30) if ease else (0,):
        E, C = two_bones(A, wrist, s.L["ua"], s.L["fa"], mat_axis(unit(wrist - A), sw * sg) @ pole); hinge = unit(np.cross(E - A, C - E)); up = frame(A, E - A, np.cross(hinge, unit(E - A))); lo = frame(E, C - E, np.cross(hinge, unit(C - E))); free = lo[:3, :3] @ s.rel[f"hand_{side}"][:3, :3]; q = glb.quat(R @ free.T); y = lo[:3, 1]; tw = np.degrees(2 * np.arctan2(q[:3] @ y, q[3])); tw = (tw + 180) % 360 - 180; w = R.T @ y; back, lean = np.degrees(np.arctan2(-w[2], w[1])), np.degrees(np.arctan2(-w[0], w[1])) * sg
        c = (max(0, abs(tw) - 75) / 12) ** 2 + (tw / 90) ** 2 + (max(0, abs(back - 5) - 45) / 10) ** 2 + (max(0, -10 - lean, lean - 28) / 8) ** 2 + (sw / 30) ** 2 * .4
        if ease == "wide":
            c += (s.inside(G, E, C, .040 * s.size) / .008) ** 2 + (s.inside(G, A + (E - A) * .5, E, .045 * s.size) / .012) ** 2
            if f"hand_{o}" in G: c += (max(0, .088 * s.size - apart(E, C, G[f"lowerarm_{o}"][:3, 3], G[f"hand_{o}"][:3, 3])) / .008) ** 2
        if best is None or c < best[0]: best = (c, up, lo, C, tw, back, lean)
    c, up, lo, C, tw, back, lean = best; y = lo[:3, 1]; h = np.eye(4); h[:3, :3], h[:3, 3] = R, C; rest_up = (G[f"clavicle_{side}"] @ s.rel[f"upperarm_{side}"])[:3, :3]; st = swing_twist(up[:3, :3], rest_up, up[:3, 1]); full = up.copy(); up = up.copy(); up[:3, :3] = mat_axis(up[:3, 1], -st * .55) @ up[:3, :3]
    t1 = full.copy(); t1[:3, 3] = (up[:3, 3] + lo[:3, 3]) / 2; t2 = lo.copy(); t2[:3, :3] = mat_axis(y, tw * .62) @ lo[:3, :3]; t2[:3, 3] = (lo[:3, 3] + C) / 2; lo = lo.copy(); lo[:3, :3] = mat_axis(y, tw * .12) @ lo[:3, :3]
    G.update({f"upperarm_{side}": up, f"upperarm_twist_{side}": t1, f"lowerarm_{side}": lo, f"lowerarm_twist_{side}": t2, f"hand_{side}": h}); return round(c, 2), round(tw), round(back), round(lean)


def fingers(s, G, side, shape):
    a = HANDS[shape]; sg = 1 if side == "r" else -1; H = G[f"hand_{side}"]; Hr = np.linalg.inv(s.G[f"hand_{side}"])
    for f, x in zip(FINGERS[1:], a[:4]):
        P = H
        for k in range(3):
            n = f"{f}_0{k + 1}_{side}"; m = s.rel[n].copy(); m[:3, :3] = m[:3, :3] @ (rz(-x[3] * sg) if k == 0 else np.eye(3)) @ rx(-x[k]); P = P @ m; G[n] = P
    q = a[4]; R1 = (Hr @ s.G[f"thumb_01_{side}"])[:3, :3]; R1 = R1 if sg > 0 else np.diag([-1., 1, 1]) @ R1 @ np.diag([-1., 1, 1]); d = R1[:, 1]; m = mat_axis(np.cross(d, [0, 0, -1.]), q[0]); m = mat_axis([0, 0, -1.], -q[1]) @ m; m = mat_axis(m @ d, q[2]) @ m; t = R1.T @ m @ R1; t = t if sg > 0 else np.diag([-1., 1, 1]) @ t @ np.diag([-1., 1, 1]); P = H
    for k, r in enumerate((t, rx(-q[3]), rx(-q[4]))): n = f"thumb_0{k + 1}_{side}"; m = s.rel[n].copy(); m[:3, :3] = m[:3, :3] @ r; P = P @ m; G[n] = P


def hand(fingers_, back):
    """Hand turn from where the fingers point and where the back of the hand looks."""
    y = unit(np.array(fingers_, float)); z = np.array(back, float); z = unit(z - y * (z @ y)); return np.stack([np.cross(y, z), y, z], 1)


def pose(s, p, log=None):
    G = {"root": np.eye(4)}; k = s.size; dx, dy, dz = p.get("shift", (0, 0, 0)); low = p.get("low", 0); G["pelvis"] = s.G["pelvis"].copy(); G["pelvis"][:3, 3] += v3(dx, dy, dz) * k; G["pelvis"][1, 3] = s.G["pelvis"][1, 3] * (1 - low) + dy * k; G["pelvis"][:3, :3] = turn(*p.get("hips", (0,)))
    sp = p.get("spine", (0, 0, 0)); sp = tuple(sp) + (0,) * (3 - len(sp))
    for n, w in (("spine_01", .3), ("spine_02", .3), ("spine_03", .4)): m = s.rel[n].copy(); m[:3, :3] = m[:3, :3] @ turn(*[x * w for x in sp]); G[n] = G[s.par[n]] @ m
    hd = p.get("head", (0, 0, 0)); hd = tuple(hd) + (0,) * (3 - len(hd))
    for n, w in (("neck_01", .4), ("head", .6)): m = s.rel[n].copy(); m[:3, :3] = m[:3, :3] @ turn(*[x * w for x in hd]); G[n] = G[s.par[n]] @ m
    for e in ("eye_r", "eye_l"): G[e] = G["head"] @ s.rel[e]
    for side in "rl":
        sg = 1 if side == "r" else -1; up, fw = p.get("shoulder_" + side, (0, 0)); m = s.rel[f"clavicle_{side}"].copy(); base = G["spine_03"][:3, :3]; c = G["spine_03"] @ m; c[:3, :3] = base @ rz(up * sg) @ ry(fw * sg) @ base.T @ c[:3, :3]; G[f"clavicle_{side}"] = c
    # legs: nobody stands with bent knees, so the hips come up until the straighter leg is nearly straight
    feet = p.get("feet", ((.02, 0, 0), (-.02, 0, 0))); out = []
    if not low:
        L = (s.L["th"] + s.L["sh"]) * .9972; top = []
        for side, f in zip("rl", feet): r = s.G[f"foot_{side}"]; hip = (G["pelvis"] @ s.rel[f"thigh_{side}"])[:3, 3]; q = v3(s.G[f"thigh_{side}"][0, 3] * .92 + f[0] * k, r[1, 3], r[2, 3] + f[1] * k) - hip; top.append(q[1] + np.sqrt(max(L * L - q[0] ** 2 - q[2] ** 2, .01)))
        up = min(top) + dy * k * .5
        for n in list(G)[1:]: G[n] = G[n].copy(); G[n][1, 3] += up
    for side, f in zip("rl", feet):
        sg = 1 if side == "r" else -1; r = s.G[f"foot_{side}"]; x = s.G[f"thigh_{side}"][0, 3] * .92; yaw = f[2] if len(f) > 2 else 0; toe = f[3] if len(f) > 3 else 0; h = f[4] if len(f) > 4 else 0; A = v3(x + f[0] * k, r[1, 3] + h * k, r[2, 3] + f[1] * k); base = ry(np.degrees(np.arctan2(r[0, 1], -r[2, 1]))) @ r[:3, :3]; F = ry(-sg * (8 + yaw)) @ base
        A0, F0 = A, F
        if toe:  # heel up, the ball of the foot stays
            ball = np.linalg.norm(s.G[f"ball_{side}"][:3, 3] - r[:3, 3]) ; pivot = A + F @ v3(0, ball, 0) * v3(1, 0, 1) + v3(0, s.G[f"ball_{side}"][1, 3] - A[1], 0) * 1; Q = mat_axis(F[:, 0], -toe); A = pivot + Q @ (A - pivot); F = Q @ F
        hip = (G["pelvis"] @ s.rel[f"thigh_{side}"])[:3, 3]; pole = F @ v3(0, 1, 0) * v3(1, 0, 1) + v3(sg * .12, 0, 0); pole = pole if "knee_" + side not in p else v3(*p["knee_" + side]); K, C = two_bones(hip, A, s.L["th"], s.L["sh"], pole); fwd = unit(pole)
        hinge = unit(np.cross(K - hip, C - K)); z1, z2 = np.cross(hinge, unit(K - hip)), np.cross(hinge, unit(C - K)); s1 = -1 if z1 @ fwd < 0 else 1; G[f"thigh_{side}"] = frame(hip, K - hip, z1 * s1); G[f"calf_{side}"] = frame(K, C - K, z2 * s1); m = np.eye(4); m[:3, :3], m[:3, 3] = F, C; G[f"foot_{side}"] = m; bl = s.rel[f"ball_{side}"].copy(); bl[:3, :3] = bl[:3, :3] @ rx(toe * .9) if toe else bl[:3, :3]; G[f"ball_{side}"] = m @ bl; out.append((A0, F0, toe))
    note = []
    for side in p.get("order", "rl"):
        a = p["arm_" + side](s, G, 1 if side == "r" else -1); w, R, pole, shape = a[:4]; note.append((side,) + arm(s, G, side, w, R, pole, a[4] if len(a) > 4 and a[4] == 'wide' else len(a) < 5)); fingers(s, G, side, shape)
    if log is not None: log.append(note)
    return G, out


# ---------------------------------------------------------------- where arms can go. g is +1 for the right arm
def hang(fwd=0.0, out=.050, bend=0, shape="relaxed"):
    def f(s, G, g):
        p, n = s.at(G, (g * .185, .86, -.02), out); A = (G[f"clavicle_{'r' if g > 0 else 'l'}"] @ s.rel[f"upperarm_{'r' if g > 0 else 'l'}"])[:3, 3]; L = (s.L["ua"] + s.L["fa"]) * (.982 - bend); x = max(g * p[0], g * A[0] + .02) - g * A[0]; z = -.045 - fwd; return A + v3(g * x, -np.sqrt(L * L - x * x - z * z), z), hand((g * -.04, -1, -.20 - fwd), (g * .90, .1, -.42)), v3(g * .5, -.1, .9), shape
    return f


def front(x, y, z, fingers_, back, shape="open", pole=(.5, -1, .3), exact=False):
    """A wrist at a place measured from the breastbone: x outward, y up, z ahead, in meters of a 1.75 m person; it goes with the chest."""
    def f(s, G, g):
        M = G["spine_03"][:3, :3]; o = (G["neck_01"][:3, 3] + G["spine_03"][:3, 3]) / 2; c = s.at(G, (0, 1.22, -.12))[0]; deep = max(0, -(M.T @ (c - o))[2] - .10); w = o + M @ (v3(g * x, y, -z - (deep if z > .1 else 0)) * s.size); m = v3(g, 1, 1); return (w, hand(M @ (v3(*fingers_) * m), M @ (v3(*back) * m)), M @ (v3(*pole) * m), shape) + ((1,) if exact else ())
    return f


def on(mark, out, fingers_, back, shape, pole, along=0.0):
    """The wrist sits so that the palm lies on a point of the body."""
    def f(s, G, g):
        m = v3(g, 1, 1); p, n = s.at(G, tuple(np.array(mark) * m), out); M = G["spine_03"][:3, :3]; R = hand(M @ (v3(*fingers_) * m), M @ (v3(*back) * m)); return p - R[:, 1] * (.075 * s.size + along), R, M @ (v3(*pole) * m), shape
    return f


def tucked(x=.055, y=-.115):
    """The forearm lies on the belly and the hand disappears under the other arm."""
    def f(s, G, g):
        M = G["spine_03"][:3, :3]; o = (G["neck_01"][:3, 3] + G["spine_03"][:3, 3]) / 2; m = v3(g, 1, 1); X, Y_ = -x * g * s.size, y * s.size; z = min(float(s.front_at(X + d, Y_)) for d in (-.10, -.05, 0, .05, .10)) - .042 * s.size
        return o + M @ v3(X, Y_, z), hand(M @ (v3(-.95, .10, .22) * m), M @ (v3(-.20, .12, -1) * m)), M @ (v3(.7, -1, -.25) * m), "flat", "wide"
    return f


def over_arm(along=.84, up=.06):
    """The palm lies on the outside of the other upper arm, just above the elbow; that arm has to be there already."""
    def f(s, G, g):
        o = "l" if g > 0 else "r"; U = G[f"upperarm_{o}"]; a = U[:3, 1]; M = G["spine_03"][:3, :3]; d = M @ v3(-g * .42, .10, -.9); d = unit(d - a * (d @ a)); t = s.L["ua"] * along; r = girth(s, f"upperarm_{o}", t, U[:3, :3].T @ d)
        f_ = np.cross(a, d); f_ = unit(f_ if f_ @ (M @ v3(-g, 0, 0)) > 0 else -f_); f_ = unit(f_ - a * up); c = U[:3, 3] + a * t + d * (r + .018 * s.size); R = hand(f_, d); return c - R[:, 1] * .092 * s.size, R, M @ v3(.55 * g, -1, -.75), "wrap", "wide"
    return f


POSES = dict(
    neutral=dict(shift=(.022, -.006, 0), hips=(0, 0, -2.0), spine=(1, 0, 2.6), head=(1, 0, -1), feet=((.0, .02, 2), (-.03, -.05, 8)), arm_r=hang(), arm_l=hang(.015)),
    neutral_b=dict(shift=(-.024, -.006, 0), hips=(0, 0, 2.2), spine=(1, 0, -3.0), head=(1, 0, 1), feet=((.03, -.05, 8), (.0, .02, 2)), arm_r=hang(.015), arm_l=hang()),
    open=dict(shift=(.0, -.004, .01), hips=(-1, 0, 0), spine=(-2, 0, 0), head=(3, 0, 4), feet=((.01, 0, 6), (-.01, -.02, 6)), shoulder_r=(4, 0), shoulder_l=(4, 0), arm_r=front(.27, -.27, .27, (.38, .25, -.88), (.52, -.80, -.10), "open", (.35, -1, .6)), arm_l=front(.26, -.29, .25, (.34, .18, -.9), (.52, -.80, -.10), "open", (.35, -1, .6))),
    crossed=dict(shift=(.015, -.004, .012), hips=(-1, 0, -1.2), spine=(-1, 0, 1.6), head=(2, 0, 0), feet=((.02, .01, 6), (-.03, -.03, 8)), shoulder_r=(1, 9), shoulder_l=(0, 8), order="lr", arm_l=tucked(), arm_r=over_arm()),
    hips=dict(shift=(.02, -.005, 0), hips=(0, 0, -1.8), spine=(-2, 0, 2.2), head=(1, 0, 0), feet=((.03, 0, 6), (-.05, -.02, 10)), shoulder_r=(3, -4), shoulder_l=(3, -4), arm_r=on((.155, 1.04, -.04), .022, (-.50, -.55, -.60), (.75, .50, -.30), "wrap", (1, .1, .15)), arm_l=on((.155, 1.04, -.04), .022, (-.50, -.55, -.60), (.75, .50, -.30), "wrap", (1, .1, .15))),
    pointing=dict(shift=(.01, -.004, -.015), hips=(1, 6, 0), spine=(3, 8, 0), head=(2, -10, 0), feet=((.02, -.08, 4), (-.03, .06, 12)), shoulder_r=(4, 10), arm_r=front(.21, .03, .46, (.02, -.06, -1), (.55, .82, .05), "point", (.6, -1, .1)), arm_l=hang(.02)),
    thinking=dict(shift=(.02, -.004, .008), hips=(-1, 0, -1.6), spine=(0, 2, 2), head=(5, -5, 4), feet=((.01, .01, 4), (-.03, -.05, 10)), shoulder_r=(1, 8), shoulder_l=(0, 7), arm_l=front(-.075, -.235, .150, (-.95, .10, -.10), (.0, -.75, -.65), "flat", (1, -.8, .1), True), arm_r=None),
    pockets=dict(shift=(-.02, -.005, .006), hips=(-1, 0, 1.6), spine=(2, 0, -2), head=(1, 0, 0), feet=((.03, -.04, 8), (.0, .02, 3)), shoulder_r=(2, 2), shoulder_l=(2, 2), arm_r=on((.135, .895, -.085), -.046, (-.16, -.95, -.28), (.66, .0, -.75), "pocket", (.75, -.1, .9), .03), arm_l=on((.135, .895, -.085), -.046, (-.16, -.95, -.28), (.66, .0, -.75), "pocket", (.75, -.1, .9), .03)),
    watch=dict(shift=(.012, -.004, .0), hips=(0, 0, -1), spine=(3, 0, 1), head=(24, 10, 4), feet=((.01, 0, 6), (-.02, -.03, 8)), shoulder_l=(3, 8), arm_l=front(-.03, -.115, .235, (-.94, .10, -.20), (-.05, .80, .62), "relaxed", (1, -.35, .1)), arm_r=hang(.02)),
    phone=dict(shift=(-.02, -.004, 0), hips=(0, 0, 1.8), spine=(2, 0, -2.4), head=(4, 6, 8), feet=((.03, -.04, 8), (0, .02, 2)), shoulder_r=(6, 3), arm_r=None, arm_l=on((.155, 1.04, -.04), .022, (-.50, -.55, -.60), (.75, .50, -.30), "wrap", (1, .1, .15))),
    handshake=dict(shift=(0, -.008, -.035), hips=(3, 5, 0), spine=(5, 7, 0), head=(-4, -10, 0), feet=((.0, -.12, 2), (-.02, .06, 10)), shoulder_r=(1, 10), arm_r=front(.200, -.255, .445, (.06, .10, -1), (1, .12, .05), "shake", (.6, -1, .3)), arm_l=hang(.02)),
    crouch=dict(low=.52, shift=(0, 0, .09), hips=(16, 0, 0), spine=(22, 0, 0), head=(-22, 0, 0), feet=((.03, -.16, 10), (-.02, .17, 6, 48)), shoulder_r=(2, 8), shoulder_l=(2, 8), knee_l=(-.30, -.45, -1), arm_r=None, arm_l=None),
    bend=dict(low=.03, shift=(0, -.01, .10), hips=(24, 0, 0), spine=(30, 0, 0), head=(-30, 0, 0), feet=((.02, -.03, 6), (-.02, .06, 8)), shoulder_r=(2, 8), shoulder_l=(2, 8), arm_r=None, arm_l=None),
    leaning=dict(low=.045, shift=(.0, 0, .16), hips=(-9, 0, 0), spine=(10, 0, 0), head=(3, 0, 0), feet=((.0, -.12, 4), (-.01, -.20, 8)), shoulder_r=(1, 9), shoulder_l=(0, 8), order="lr", arm_l=tucked(), arm_r=over_arm()),
    knock=dict(shift=(.0, -.006, -.02), hips=(6, 4, 0), spine=(8, 6, 0), head=(4, -8, 0), feet=((.0, -.10, 4), (-.02, .06, 10)), shoulder_r=(1, 8), arm_r=front(.10, -.20, .40, (-.25, .25, -.95), (.10, .75, -.65), "fist", (.7, -1, .2)), arm_l=hang(.02)),
    raise_hand=dict(shift=(-.018, -.004, 0), hips=(0, 0, 1.6), spine=(-1, 0, -3), head=(-2, 0, 2), feet=((.03, -.03, 8), (0, .02, 3)), shoulder_r=(16, 4), arm_r=front(.24, .36, .20, (-.05, 1, -.10), (.10, .10, 1), "flat", (1, -.3, -.2)), arm_l=hang(.02)))


def chin_arm(s, G, g):
    p, n = s.at(G, (0, 1.462, -.105)); M = G["head"][:3, :3]; R = hand(M @ v3(-.42, .72, .35), M @ v3(.30, .35, -.95)); knuckle = v3(-.022, .118, -.012) * s.size; return p + M @ v3(.004, -.012, -.022) - R @ knuckle, R, G["spine_03"][:3, :3] @ v3(.35, -1, -.25), "chin", 1


def knee_arm(side_out=.0, up=.0):
    def f(s, G, g):
        sd = "r" if g > 0 else "l"; K = G[f"calf_{sd}"][:3, 3]; T = G[f"thigh_{sd}"][:3, 1]; top = unit(np.cross(G[f"thigh_{sd}"][:3, 0], T)); top = top if top[1] > 0 or abs(top[1]) < .3 else -top; top = unit(top * v3(1, 1, 1)); up_ = unit(v3(0, 1, 0) - T * T[1]); w = K - T * (.055 + up) * s.size + up_ * .115 * s.size + v3(g * side_out, 0, 0); return w, hand(T + v3(-g * .25, -.45, 0), up_ + v3(g * .2, 0, 0) + T * .3), v3(g * .75, -.75, .25), "wrap"
    return f


def ear_point(s, G, g):
    """A phone along the cheek: the palm faces the cheek, the elbow hangs in front of the ribs. actor.gd puts the phone where this hand expects it."""
    e = s.at(G, (g * .080, 1.50, -.055), .040)[0]; M = G["head"][:3, :3]; m = v3(g, 1, 1); R = hand(M @ (v3(-.25, .92, .22) * m), M @ (v3(.80, .0, -.60) * m)); return e - R @ (v3(-.004 * g, .088, -.012) * s.size), R, G["spine_03"][:3, :3] @ (v3(.60, -1, -.50) * m), "phone"


POSES["thinking"]["arm_r"] = chin_arm
POSES["phone"]["arm_r"] = ear_point
POSES["crouch"].update(arm_r=knee_arm(), arm_l=knee_arm())
POSES["bend"].update(arm_r=knee_arm(.0, .02), arm_l=knee_arm(.0, .02))


def flat(s, G, feet):
    out = list(G["pelvis"][:3, 3])
    for C, F, toe in feet: out += list(C) + list(glb.quat(F)) + [toe]
    for n in NAMES: p = s.par[n]; out += list(glb.quat((np.linalg.inv(G[p][:3, :3]) if p else np.eye(3)) @ G[n][:3, :3]))
    return [round(float(x), 5) for x in out]


def solve(b, only=None, log=None):
    s = Body(b); return {n: flat(s, *pose(s, p, log)) for n, p in POSES.items() if not only or n in only}
