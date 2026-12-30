"""Skin of the player's hands: creases, knuckles, pores, veins and nails, worked out from where each texel sits on the hand.

Writes to assets/people/tex: hand_n (normal, green up), hand_m (R palm, G redness, B creases that hold grease, A nail),
hand_d (R light and dark, G roughness, B veins). Everything is colorless: the shader adds skin tone, dirt and light.
"""
import os, sys
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
import glb, hand_geo as H, mh, noise as N, raster

SKIN = os.path.join(mh.ASSETS, "skins", "middleage_caucasian_male", "middleage_lightskinned_male_diffuse.png")
CUFF = 0.150  # bare forearm that needs texture, meters from the wrist


def layout(A):
    """Packs the hand island on top and the forearm below it. Returns uv 0..1 (v down), faces kept, and the old uv."""
    uv0 = A["uv"] * [1, -1] + [0, 1]; ft = A["ft"]; hand = np.zeros(len(uv0), bool)
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    e = np.stack([ft, np.roll(ft, -1, 1)], 2).reshape(-1, 2); _, lab = connected_components(coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), (len(uv0),) * 2), False)
    big = np.bincount(lab).argmax(); hand = lab == big; uv = np.zeros_like(uv0)
    def place(m, x, y, w, h, spin=None):
        p = uv0[m]; best = None
        for a in np.radians(np.arange(0, 180, 2)) if spin is None else [np.radians(spin)]:
            q = p @ np.array([[np.cos(a), -np.sin(a)], [np.sin(a), np.cos(a)]]); s = min(w / np.ptp(q[:, 0]), h / np.ptp(q[:, 1]))
            if best is None or s > best[0]:
                best = (s, q)
        s, q = best; uv[m] = (q - q.min(0)) * s + [x, y]; return s
    R = {n: m for n, _, m in A["bones"]}; d = (A["pos"] - R["hand"][:3, 3]) @ R["lowerarm"][:3, 1]
    keep = hand[ft[:, 0]] | (d[A["fv"]].min(1) > -CUFF); arm = np.zeros(len(uv0), bool); arm[ft[keep & ~hand[ft[:, 0]]]] = True
    s1 = place(hand, .006, .006, .988, .74); s2 = place(arm, .006, .76, .988, .234)
    print("uv scale hand %.2f arm %.2f, hand bottom %.3f" % (s1, s2, uv[hand][:, 1].max()))
    return uv, keep, uv0


def bake(A, uv, keep, uv0, size=2048, out="native/assets/people/tex", src="native/art/people/tex"):
    R = {n: m for n, _, m in A["bones"]}; t, tt = glb.tris(A["fv"][keep]), glb.tris(A["ft"][keep]); P, nr = A["pos"], glb.normals(A["pos"], glb.tris(A["fv"]))
    f, b, _ = raster.raster(uv * size, tt, size, size, pad=1.0); m = f >= 0; f, b = f[m], b[m][..., None]
    p = (P[t[f]] * b).sum(1); n = H.unit((nr[t[f]] * b).sum(1)); W = (A["w"][t[f]] * b).sum(1); old = (uv0[tt[f]] * b).sum(1)
    e = np.cross(P[t][:, 1] - P[t][:, 0], P[t][:, 2] - P[t][:, 0]); a3 = np.linalg.norm(e, axis=1); q = uv[tt] * size
    a2 = np.abs((q[:, 1, 0] - q[:, 0, 0]) * (q[:, 2, 1] - q[:, 0, 1]) - (q[:, 1, 1] - q[:, 0, 1]) * (q[:, 2, 0] - q[:, 0, 0])); mm = np.sqrt(a3 / a2) * 1000  # mm per pixel
    print("texels", m.sum(), "px per mm: median %.1f" % np.median(1 / mm[f]))
    loc = lambda k: ((p - R[k][:3, 3]) @ R[k][:3, :3]) * 1000; nl = lambda k: n @ R[k][:3, :3]
    idx = A["idx"]; g = lambda x, w: np.exp(-(x / w) ** 2); step = lambda a, b_, x: (lambda s: s * s * (3 - 2 * s))(np.clip((x - a) / (b_ - a), 0, 1))
    pm = p * 1000; h = np.zeros(len(p)); crease = np.zeros(len(p)); red = np.zeros(len(p)); light = np.zeros(len(p)); rough = np.zeros(len(p)); nail = np.zeros(len(p)); under = np.zeros(len(p))
    hl, hn = loc("hand"), nl("hand"); warp = (N.fbm(pm / 5, 3, 3) - .5); warp2 = (N.fbm(pm / 1.6, 2, 5) - .5); mott = N.fbm(pm / 9, 4, 11)
    # ---- which side: palm 1, back 0
    palm = step(-.05, .55, -hn[:, 2]); wf = {}
    for i, fn in enumerate(H.FINGERS):
        ks = [idx[k] for k in idx if k.startswith(fn)]; w = W[:, ks].sum(1); wf[fn] = w; z = np.zeros(len(p)); s = 0
        for k in (1, 2, 3):
            wk = W[:, idx[f"{fn}_{k}"]] + (W[:, idx[f"{fn}_{k}_half"]] if f"{fn}_{k}_half" in idx else 0); z += wk * nl(f"{fn}_{k}")[:, 2]; s = s + wk
        z = z / np.maximum(s, 1e-6); u = step(.45, .95, w); u = u * (step(20, 34, loc("thumb_1")[:, 1]) if i == 0 else 1)
        palm = palm * (1 - u) + step(-.25, .35, -z) * u
    armz = nl("twist")[:, 2]; on_arm = step(4, -14, hl[:, 1])
    # ---- joints
    def groove(d, w): return g(d, w)
    for i, fn in enumerate(H.FINGERS):
        w = step(.5, .9, wf[fn]); big = 1.15 if i == 0 else (.95 if i in (1, 2) else .85 if i == 3 else .72)
        for k in (2, 3):
            if i == 0 and k == 2:
                pass
            j = loc(f"{fn}_{k}_half"); jn = nl(f"{fn}_{k}_half"); back = step(.15, .75, jn[:, 2]) * w; front = step(-.3, .35, -jn[:, 2]) * w
            main = (k == 2 and i > 0) or (k == 3 and i == 0)
            # back: loose skin, folded in bows around the knuckle
            rng = np.random.default_rng(100 + i * 10 + k); x, y = j[:, 0] / big, j[:, 1] / big + warp * 2.2
            lines = np.linspace(-6.5, 5.5, 9) if main else np.linspace(-2.6, 2.4, 4)
            for li, y0 in enumerate(lines):
                bow = np.sign(y0 + .2) * (.022 if main else .01) * x ** 2 * min(1, abs(y0) / 3 + .25); reach = rng.uniform(4.5, 7.5) * (1 if main else .8); off = rng.uniform(-1.2, 1.2)
                d = y - y0 - bow - warp2 * .8; a = g(x - off, reach) * (rng.uniform(.6, 1) if main else .6) * g(y0, 7); v = groove(d, .34) * a * back
                h -= .20 * v; crease = np.maximum(crease, v * .9)
            if main:
                h += back * .35 * g(y, 6) * g(x, 6); red += .55 * back * g(y, 8) * g(x, 8.5)
            else:
                red += .28 * back * g(y, 6) * g(x, 7)
            # front: the fold itself
            for y0, a in (((-1.0, 1), (1.3, .8), (3.4, .25), (-3.6, .3)) if main else ((0, 1), (1.7, .3), (-1.8, .25))):
                v = groove(j[:, 1] - y0 * big + warp * 1.4 + .012 * j[:, 0] ** 2 * np.sign(y0 + .01), .38) * a * front; h -= .38 * v; crease = np.maximum(crease, v)
            h -= front * .3 * g(j[:, 1], 3.2)
        # root of the finger
        if i:
            j = loc(f"{fn}_1_half"); jn = nl(f"{fn}_1_half"); L = np.linalg.norm(R[f"{fn}_2"][:3, 3] - R[f"{fn}_1"][:3, 3]) * 1000
            front = step(-.35, .3, -jn[:, 2]) * step(.35, .8, wf[fn])
            for y0, a in ((L * .52, 1), (L * .52 + 2.6, .55)):
                v = groove(j[:, 1] - y0 + warp * 1.6, .42) * a * front; h -= .40 * v; crease = np.maximum(crease, v)
            top = step(.3, .8, jn[:, 2]) * g(j[:, 0], 9) * g(j[:, 1] + 2, 10); red += .42 * top
            for y0 in (-5, -2.2, 0.4, 3, 6):
                v = groove(j[:, 1] - y0 + warp * 4 + warp2, .45) * top * .18; h -= .14 * v; crease = np.maximum(crease, v)
    # ---- palm
    ix, px_, md = (R["index_1"], R["pinky_1"], R["middle_1"]); X = lambda o: ((o[:3, 3] - R["hand"][:3, 3]) @ R["hand"][:3, :3]) * 1000
    I, K, M = X(ix), X(px_), X(md); uvp = hl[:, :2] + np.stack([warp * 2.6 + warp2 * .5, warp * 2.6], 1); pf = step(.0, .35, -hn[:, 2]) * step(.9, .4, sum(wf[k] for k in H.FINGERS[1:])) * step(-16, -6, hl[:, 1])
    lines = [([(I[0] - 9, I[1] - 24), (I[0] + 6, I[1] - 27), (I[0] + 21, I[1] - 42), (I[0] + 29, I[1] - 66), (I[0] + 27, I[1] - 92), (I[0] + 21, 6)], .62, .75),
             ([(I[0] - 9, I[1] - 23), (I[0] + 12, I[1] - 24), (I[0] + 34, I[1] - 36), (I[0] + 54, I[1] - 50), (K[0] + 2, K[1] - 42)], .58, .65),
             ([(K[0] + 9, K[1] - 15), (K[0] - 6, K[1] - 13), (K[0] - 26, K[1] - 9), (M[0] + 2, M[1] - 10), (M[0] - 8, M[1] + 3)], .60, .7),
             ([(M[0] + 4, 14), (M[0] + 6, 46), (M[0] + 8, 84)], .4, .22), ([(K[0] - 4, 30), (K[0] - 18, 52), (K[0] - 26, 70)], .4, .2),
             ([(I[0] + 16, 24), (I[0] + 4, 44), (I[0] - 4, 60)], .5, .22), ([(I[0] + 22, 34), (I[0] + 10, 54), (I[0] + 6, 70)], .5, .18)]
    for pts, width, amp in lines:
        d, at = N.polyline(uvp, N.smooth_line(pts)); v = g(d, width * (1.15 - .5 * np.abs(at - .4))) * pf * np.clip(np.minimum(at, 1 - at) * 7, 0, 1); h -= .55 * amp * v + .22 * amp * g(d, 2.6) * pf; crease = np.maximum(crease, g(d, width * 2.1) * pf * np.clip(np.minimum(at, 1 - at) * 7, 0, 1) * min(1, amp * 1.35) * (.30 + .45 * N.value(pm / 6, 77)))
    for y0, a in ((-3.5, .9), (1.5, .75), (-9, .3)):  # wrist
        v = groove(hl[:, 1] - y0 + warp * 3 - .004 * hl[:, 0] ** 2, .5) * step(.1, .6, -hn[:, 2]) * a; h -= .20 * v; crease = np.maximum(crease, v * .3)
    # ---- back of the hand: tendons and veins
    back = step(.35, .8, hn[:, 2]) * step(.75, .2, sum(wf[k] for k in H.FINGERS)); q2 = hl[:, :2] + np.stack([N.fbm(pm / 16, 2, 51) - .5, N.fbm(pm / 16, 2, 52) - .5], 1) * 16
    for fn in H.FINGERS[1:]:
        o = X(R[fn + "_1"]); d, at = N.polyline(hl[:, :2], N.smooth_line([(o[0] * .25 - 2, 12), (o[0] * .62, o[1] * .5), (o[0], o[1])])); h += .55 * back * g(d, 2.4) * step(0, .55, at)
    vein = np.zeros(len(p))
    for pts in ([(-6, -30), (-10, 6), (-16, 34), (-12, 60), (I[0] + 12, I[1] - 18), (I[0] + 14, I[1] - 2)], [(-16, 34), (-25, 58), (I[0] - 4, I[1] - 22)], [(26, 2), (20, 30), (12, 52), (14, 78), (M[0] + 12, M[1] - 6)],
                [(20, 30), (33, 52), (K[0] - 10, K[1] - 14), (K[0] - 9, K[1] + 2)], [(-12, 60), (2, 68), (14, 78)], [(26, 2), (30, -40), (22, -90), (24, -150)], [(-6, -30), (-14, -80), (-6, -150)]):
        d, at = N.polyline(q2, N.smooth_line(pts)); v = g(d, 1.9) * np.clip(np.minimum(at, 1 - at) * 6 + .15, 0, 1); vein = np.maximum(vein, v * (.35 + .65 * step(.3, .6, N.value(pm / 20, 61))))
    dorsal = np.maximum(back, step(.2, .7, armz) * on_arm); h += .5 * vein * dorsal
    tw = loc("twist"); inner = step(.2, .7, -armz) * on_arm; v2 = np.zeros(len(p))
    for pts in ([(-6, 140), (-10, 90), (-2, 40), (-8, 0)], [(8, 140), (4, 100), (12, 50), (8, 0)]):
        d, _ = N.polyline(tw[:, :2] + warp[:, None] * 4, N.smooth_line(pts)); v2 = np.maximum(v2, g(d, 2.0))
    vein = np.maximum(vein * dorsal, v2 * inner * .7); h += .18 * v2 * inner
    # ---- fine skin
    c1, r1 = N.cells(pm / 1.05, 1); c2, _ = N.cells(pm / .62, 2); fine = step(0, .16, c1) * .6 + step(0, .16, c2) * .4; loose = 1 - palm
    h += (fine - .8) * (.055 * loose + .018 * palm) * (1 - .45 * on_arm); h += (N.fbm(pm / .35, 2, 21) - .5) * .02
    arm_hair = on_arm * step(-.2, .4, armz); light -= arm_hair * .0
    for i, fn in enumerate(H.FINGERS):  # prints
        j = loc(f"{fn}_3_half"); L = np.linalg.norm(A["tip"][fn] - R[f"{fn}_3"][:3, 3]) * 1000 if "tip" in A else 22
        d = np.sqrt((j[:, 0] * 1.05) ** 2 + ((j[:, 1] - L * .55) * .72) ** 2 + .4) + warp * 1.3; pad = palm * step(.6, .95, W[:, idx[f"{fn}_3"]] + W[:, idx[f"{fn}_3_half"]]); h += np.sin(d * 2 * np.pi / .55) * .016 * pad; red += .35 * pad * g(j[:, 1] - L * .7, 9)
    ridge = np.sin((hl[:, 0] * .8 + hl[:, 1] * .45 + warp * 7) * 2 * np.pi / .75) * .008; h += ridge * palm * pf
    # ---- nails
    for i, fn in enumerate(H.FINGERS):
        nx, lean, hw, y0, y1 = A["nail"][fn]; j = loc(f"{fn}_3"); jn = nl(f"{fn}_3"); w = step(.5, .8, W[:, idx[f"{fn}_3"]] + W[:, idx[f"{fn}_3_half"]])
        x = (j[:, 0] - nx - lean * j[:, 1]) / hw; y = (j[:, 1] - y0) / (y1 - y0); base_ = .30 * np.sqrt(np.clip(1 - x ** 2, 0, 1)) - .02; tip = 1 - .16 * x ** 2
        inside = np.minimum(np.minimum(1 - np.abs(x), (y + base_ * .6) * 1.9), (tip - y) * 1.9); up = step(.0, .3, jn[:, 2]) * w
        nm = step(-.02, .05, inside) * up; ring = np.exp(-(inside / .05) ** 2) * up * step(1.0, .7, y); nail = np.maximum(nail, nm)
        h = h * (1 - nm) + nm * (.10 + .012 * np.sin(x * 26 + warp * 2) + .05 * (1 - x ** 2)); h -= ring * .16; crease = np.maximum(crease * (1 - nm), ring * .5)
        edge = step(.84, .93, y / tip) * nm; under = np.maximum(under, edge); light += nm * (g(y + base_ * .55 + .02, .17) * .16 - .05 * y * (1 - edge)) + edge * .20 + nm * (np.sin(x * 17 + warp * 3) * .008); red += nm * (.16 + .30 * step(.1, .75, y)) * (1 - edge) + .35 * ring; rough -= .26 * nm
        crease = np.maximum(crease, np.exp(-((y / tip - 1.0) / .05) ** 2) * up * (np.abs(x) < 1.02) * .9)
    # ---- low frequencies of a real skin photograph, so the hand is not one flat color
    src_ = np.asarray(Image.open(SKIN).convert("RGB"), np.float32) / 255; ph = np.stack([ndi.gaussian_filter(src_[..., c], 1.2) for c in range(3)], -1); col = raster.sample(ph, old); lum = col.mean(1); base_l = np.median(lum)
    light += np.clip((lum / base_l - 1) * .55, -.12, .1) * (1 - nail) + (mott - .5) * .16 * (1 - nail); light += (r1 - .5) * .035 * loose - (1 - fine) * .05 * loose
    spots = N.cells(pm / 6.5, 9)[1]; fr = N.cells(pm / 6.5, 9)[0]; light -= .10 * step(.80, .95, spots) * step(.18, .42, fr) * loose * (1 - nail)
    red += (N.fbm(pm / 14, 3, 31) - .5) * .5 + .12 * palm; light -= .05 * crease
    rough += .5 + (N.fbm(pm / 3, 3, 41) - .5) * .25 + .10 * loose - .06 * palm - .10 * crease
    # ---- write
    def spread(x, fill):
        im = np.full((size, size), fill, np.float32); im[m] = x; i = ndi.distance_transform_edt(~m, return_distances=False, return_indices=True); return im[i[0], i[1]]
    H_ = spread(h, 0); mmp = spread(mm[f], .2); dx = (np.roll(H_, -1, 1) - np.roll(H_, 1, 1)) / 2 / mmp; dy = (np.roll(H_, -1, 0) - np.roll(H_, 1, 0)) / 2 / mmp; far = ndi.distance_transform_edt(~m) > 14; dx[far] = dy[far] = 0
    nn = H.unit(np.stack([-dx, dy, np.ones_like(dx)], -1)); to8 = lambda a: (np.clip(a, 0, 1) * 255 + .5).astype(np.uint8)
    os.makedirs(out, exist_ok=True); save = lambda name, ch, mode: Image.fromarray(np.stack([to8(c) for c in ch], -1), mode).save(os.path.join(out, name))
    save("hand_n.png", [nn[..., 0] * .5 + .5, nn[..., 1] * .5 + .5, nn[..., 2] * .5 + .5], "RGB")
    save("hand_m.png", [spread(palm, 0), spread(np.clip(red, 0, 1), 0), spread(np.clip(np.maximum(crease * (.35 + .65 * step(.35, .62, N.fbm(pm / 4, 3, 71))), under * .5), 0, 1), 0), spread(nail, 0)], "RGBA")
    pads = sum(step(.5, .9, W[:, idx[f + "_3"]] + W[:, idx[f + "_3_half"]]) for f in H.FINGERS) * (.5 + .5 * palm) + palm * .55 + step(0, -30, hl[:, 0]) * .5 + .3; blot = N.fbm(pm / 11, 4, 81) + .35 * (N.fbm(pm / 2.2, 3, 82) - .5)
    smudge = step(.50, .72, blot) * np.clip(pads, 0, 1) * (1 - .6 * nail)  # where a dirty rag missed
    save("hand_d.png", [spread(.5 + light, .5), spread(np.clip(rough, 0, 1), .5), spread(vein, 0), spread(smudge, 0)], "RGBA")
    return H_


PLATES = dict(thumb=[998, 999, 1000, 1001], index=[324, 325, 327, 1046, 1047, 326], pinky=[882, 883, 885, 1160, 1161, 884])  # faces of the coarse arm


def nails(A):
    """Nail plates in the last finger bone's own space, mm: center x, lean, half width, base y, tip y. The plate is six large quads inside a ring of thin ones."""
    out, tips = {}, {}; A0 = A["coarse"]; R = {n: m for n, _, m in A["bones"]}; nr = glb.normals(A0["pos"], glb.tris(A0["fv"]))
    for f in H.FINGERS:
        o = R[f + "_3"]; q = (A0["pos"] - o[:3, 3]) @ o[:3, :3] * 1000; k = A0["w"][:, A["idx"][f + "_3"]] + A0["w"][:, A["idx"][f + "_3_half"]] > .5
        p = q[A0["fv"]]; c = p.mean(1); area = np.linalg.norm(np.cross(p[:, 2] - p[:, 0], p[:, 3] - p[:, 1]), axis=1) / 2; nz = (nr[A0["fv"]].mean(1) @ o[:3, :3])[:, 2]; end = q[k][:, 1].max()
        fn = nr[A0["fv"]].mean(1); ok = np.nonzero(k[A0["fv"]].all(1) & (nz > .8) & (c[:, 1] > end * .5))[0]
        six = PLATES.get(f, ok[np.argsort(-area[ok])[:6]])
        r = p[six].reshape(-1, 3)
        lean = np.polyfit(c[six][:, 1], c[six][:, 0], 1)[0]; x = r[:, 0] - lean * r[:, 1]
        out[f] = (float((x.min() + x.max()) / 2), float(lean), float(np.ptp(x) / 2), float(r[:, 1].min()), float(end - .9)); tips[f] = A0["pos"][k][np.argmax(q[k][:, 1])]
        print(f, "nail", np.round(out[f], 2), "tip", round(end, 1), "faces", len(six), "normal", (fn[six].mean(0) @ o[:3, :3]).round(2))
    A["nail"], A["tip"] = out, tips


if __name__ == "__main__":
    A = H.arm(1); A["coarse"] = H.arm(0); nails(A); uv, keep, old = layout(A); bake(A, uv, keep, old, int(sys.argv[1]) if len(sys.argv) > 1 else 2048, *(sys.argv[2:3]))
