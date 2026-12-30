"""Every pose of the player's hands, solved against the thing they hold, and written to assets/people/hands_poses.json.

  python native/art/people/hand_poses.py [pose ...]          only the named grips are solved again, the rest come from the last run

Space: the player's camera, meters, -Z ahead, +X right, +Y up. A hand is given by where its grip point sits, where its fingers point and
where the back of the hand looks. Left hands are written down as they are and stored as right hands seen in a mirror.
"""
import json, os, sys
import numpy as np
import glb, grip, hand_geo as H
from grip import mat_axis, rod, ball, slab, union

OUT = "native/assets/people/hands_poses.json"
v = lambda *a: np.array(a, float)
D = lambda deg, sp=0: H.curl(deg, sp)


def lying(ang, y=.086, x=.004):
    """Axis (toward the thumb side) and center of a handle lying across the palm."""
    a = np.radians(ang); return v(-np.cos(a), np.sin(a), 0), v(x, y, 0)


def frame_of(axis, up):
    """Tool space in the hand: tools have their working end at -X and their upper side at +Y."""
    x = -H.unit(axis); y = H.unit(up - x * (up @ x)); return np.stack([x, y, np.cross(x, y)], 1)


def held(hd, ang, r, y=.086, x=.004, want=None, up=(0, 1, .0), half=.2, **k):
    a, c = lying(ang, y, x); mk = lambda o: rod(c + o, a, r, half); o = hd.settle(mk); loc, an = hd.close(mk(o), thumb=False, **k); loc, q, cost = hd.thumb(loc, mk(o), want); return loc, c + o, frame_of(a, v(*up)), dict(an, thumb=q, cost=cost)


def grips(hd):
    """name: function giving (finger turns, grip point, tool axes in the hand, notes)"""
    E = np.eye(3)
    def bend(**k):  # index=(knuckle, middle joint, end joint, spread)
        l = {}
        for f, a in k.items():
            l[f + "_1"], l[f + "_2"], l[f + "_3"] = D(a[0], a[3] if len(a) > 3 else 0), D(a[1]), D(a[2])
        return l
    def loose(m, i, r_, p, th):
        return hd.lay_thumb(bend(**{f: (18 * k, 30 * k, 17 * k, sp) for f, k, sp in (("index", i, -2), ("middle", m, 0), ("ring", r_, 1.5), ("pinky", p, 3))}), th)
    def relaxed(): return loose(1.0, .8, 1.2, 1.35, (12, 8, -8, 14, 16)), v(0, .09, -.02), E, {}
    def flat(): return loose(.18, .12, .22, .3, (2, -4, 0, 6, 6)), v(0, .10, -.02), E, {}
    def reach(): return loose(.62, .35, .85, 1.1, (8, 0, -6, 10, 10)), v(0, .16, -.03), E, {}
    def press():
        l = bend(index=(12, 14, 8, -1), middle=(66, 84, 48), ring=(70, 88, 50), pinky=(72, 86, 50)); l, q, c = hd.thumb(l, lambda p: np.full(len(p), .05), (34, 14, -24, 34, 34), fixed=("middle",)); return l, v(-.034, .195, -.035), E, dict(thumb=q, cost=c)
    def thing():  # a part the size of an alternator pulley
        c = v(-.008, .112, 0); mk = lambda o: ball(c + o, .034); o = hd.settle(mk) + v(0, 0, -.007); l, an = hd.close(mk(o), {"index": [14, 0, 0, -6], "middle": [14, 0, 0, 0], "ring": [16, 0, 0, 4], "pinky": [20, 0, 0, 8]}, thumb=False, speed=dict.fromkeys(H.FINGERS[1:], (.7, .9, .5)), limit=dict(index=(50, 60, 40), middle=(50, 60, 40), pinky=(48, 56, 34), ring=(50, 58, 34))); l, q, k = hd.thumb(l, mk(o), (36, 12, -18, 14, 26)); return l, c + o, E, dict(an, thumb=q, cost=k)
    def between(l, r, long, axis, want, sink=.0008, fixed=("index", "middle"), comfort=1.0):  # a rod lying on the pads of the first finger, the thumb against it
        p, n = hd.pad(l, "index"); a = H.unit(np.array(axis, float)); a = H.unit(a - n * (a @ n)); c = p + n * (r - sink); mk = rod(c, a, r, long); l, q, k = hd.thumb(l, mk, want, fixed=fixed, reach=c + n * r, comfort=comfort); return l, c, a, dict(thumb=q, cost=k)
    def pinch():
        l = bend(index=(44, 46, 18, 0), middle=(52, 50, 22, -2), ring=(46, 40, 22, 1), pinky=(44, 38, 20, 4)); l, c, a, note = between(l, .006, .015, (.9, .2, .3), (30, 14, -20, 14, 22)); return l, c, frame_of(a, v(0, 0, 1)), note
    def pen():
        l = bend(index=(46, 44, 12, 2), middle=(52, 58, 24, -2), ring=(58, 66, 34, -1), pinky=(60, 66, 34, 1)); p, _ = hd.pad(l, "index"); l, c, a, note = between(l, .0045, .09, v(-.036, .088, .012) - p, (32, 14, -24, 22, 26)); return l, c, frame_of(-a, v(0, 0, 1)), note
    def side(l, half, along, out, want):  # flat thing between the thumb and the flank of the first finger
        p, n = hd.pad(l, "index", (-.9, .1, -.25), 2); y = H.unit(np.array(along, float)); y = H.unit(y - n * (y @ n)); R = np.stack([np.cross(y, n), y, n], 1); c = p + n * (half[2] - .0006) + y * .012; mk = slab(c + y * out, R, half, .0004); l, q, k = hd.thumb(l, mk, want, fixed=("index",), reach=c + n * half[2]); return l, c, R, dict(thumb=q, cost=k)
    def key():
        l = bend(index=(46, 62, 34), middle=(54, 70, 38), ring=(60, 74, 40), pinky=(64, 74, 40)); l, c, R, note = side(l, v(.012, .013, .0014), (0, .8, -.6), .004, (14, 4, -16, 12, 18)); return l, c, np.stack([-R[:, 1], R[:, 2], np.cross(-R[:, 1], R[:, 2])], 1), note
    def notes():
        l = bend(index=(34, 42, 20), middle=(42, 48, 24), ring=(50, 52, 26), pinky=(56, 54, 28)); return side(l, v(.034, .068, .0022), (0, .9, -.45), .045, (14, 4, -14, 10, 16))
    def under():  # flat against the side of a box, fingers folded below it
        return hd.lay_thumb(bend(index=(20, 30, 16, -4), middle=(24, 34, 20), ring=(26, 36, 20, 2), pinky=(26, 36, 20, 6)), (-2, -10, 4, 8, 10)), v(0, .09, -.028), E, {}
    def board():  # a clipboard: its back lies on the fingers, its near edge in the fork of the thumb, the thumb on top
        l = bend(index=(-2, 8, 5, -7), middle=(-1, 9, 6, -1), ring=(0, 10, 7, 4), pinky=(2, 13, 8, 10)); n = H.unit(v(0, .16, 1)); y = np.cross(n, v(1, 0, 0)); R = np.stack([v(1, 0, 0), y, n], 1); p, _ = hd.bent(l); w = p[np.logical_or.reduce([hd.palm] + [hd.seg[f, k] for f in H.FINGERS[1:] for k in (1, 2, 3)])]; w = w[w[:, 1] > .10]
        c = v(0, .100, 0); c = c + n * (((w - c) @ n).min() - .0008); mk = slab(c + y * .16 + v(.02, 0, 0), R, v(.115, .16, .0016), .0004); l, q, k = hd.thumb(l, mk, (52, 6, -30, 8, 16), fixed=(), comfort=.4, reach=c - n * .002 + y * .022 + v(-.036, 0, 0)); return l, c, R, dict(thumb=q, cost=k)
    def fist(): return hd.lay_thumb(bend(index=(66, 84, 50), middle=(72, 88, 50), ring=(74, 90, 50), pinky=(74, 88, 50)), (-22, -34, 6, -10, -16)), v(-.03, .09, -.02), E, {}
    def shake():
        return hd.lay_thumb(bend(index=(26, 26, 14, -2), middle=(32, 30, 16), ring=(38, 32, 18, 1), pinky=(42, 34, 20, 3)), (16, -4, -8, 16, 18)), v(.012, .10, -.040), E, {}
    def hook():  # four fingers behind a door handle
        a, c = v(-1, .10, 0), v(.004, .130, -.056); mk = rod(c, a, .009, .06); l, an = hd.close(mk, {f: [16, 10, 4] for f in H.FINGERS[1:]}, thumb=False, speed=dict.fromkeys(H.FINGERS[1:], (.3, 1.0, .5)), limit=dict.fromkeys(H.FINGERS[1:], (46, 84, 44))); l = hd.lay_thumb(l, (10, -4, -8, 14, 16)); hd.last = mk.shape; return l, c, frame_of(a, v(0, 0, 1)), an
    def knob():
        c = v(-.002, .098, 0); mk = lambda o: ball(c + o, .023); o = hd.settle(mk); l, an = hd.close(mk(o + v(0, 0, -.004)), {"index": [14, 0, 0, -4], "middle": [16, 0, 0, 0], "ring": [18, 0, 0, 0], "pinky": [20, 0, 0, 3]}, thumb=False, limit=dict(index=(60, 70, 40), middle=(60, 70, 40), ring=(60, 70, 40), pinky=(54, 58, 40))); l, q, k = hd.thumb(l, mk(o), (34, 8, -20, 24, 30)); return l, c + o, E, dict(an, thumb=q)
    def pistol():  # spray gun: three fingers round the handle, the first on the trigger
        a, c = lying(12, .084); mk = lambda o: rod(c + o, a, .0155, .07); o = hd.settle(mk); trig = rod(c + o + v(-.036, .040, -.004), v(-.9, .1, 0), .005, .012); l, an = hd.close(union(mk(o), trig), {"index": [6, 0, 0, -4]}, thumb=False, speed={"index": (.45, 1, .5)}, limit=dict(index=(60, 70, 34))); l, q, k = hd.thumb(l, mk(o), (30, 6, -18, 14, 24), fixed=("middle",)); return l, c + o, frame_of(a, v(0, 1, 0)), dict(an, thumb=q)
    return dict(relaxed=relaxed, flat=flat, reach=reach, press=press, thing=thing, pinch=pinch, pen=pen, key=key, under=under, board=board, notes=notes, fist=fist, shake=shake, hook=hook, knob=knob, pistol=pistol,
                ratchet=lambda: held(hd, 20, .0125, want=(6, 4, -20, 12, 16), up=(0, 0, 1)), driver=lambda: held(hd, 58, .0165, y=.092, x=-.004, want=(14, 4, -20, 14, 20), up=(0, 0, 1), limit=dict(index=(50, 62, 36), middle=(80, 90, 60))), torch=lambda: held(hd, 46, .0175, y=.090, want=(18, 10, -18, 18, 24), up=(0, 0, 1), limit=dict(index=(60, 70, 44))),
                grinder=lambda: held(hd, 14, .0300, want=(22, 20, -14, 10, 34), up=(0, 1, 0)), rim=lambda: held(hd, 16, .0135, want=(4, -4, -12, 6, 8), up=(0, 1, 0)), bar=lambda: held(hd, 14, .0155, want=(28, 24, -14, 28, 38), up=(0, 1, 0)))


def at(p, fingers, back, f, spin=0.0, **more):
    """A hand with its grip point at p. `spin` turns it about the way the fingers point."""
    y = H.unit(v(*fingers)); z = v(*back); z = H.unit(z - y * (z @ y)); z = mat_axis(y, spin) @ z; return dict(p=v(*p), R=np.stack([np.cross(y, z), y, z], 1), f=f, **more)


def tool(p, points, f, top=None, roll=None, keep=None, **more):
    """A hand holding a tool at p whose working end points along `points`. The hand rolls around it to where the wrist is at ease,
    unless `top` says where the tool's upper side has to look."""
    x = -H.unit(v(*points)); y = v(*(top or keep or (0.1, 1, .2))); y = H.unit(y - x * (y @ x)); T = np.stack([x, y, np.cross(x, y)], 1); return dict(p=v(*p), T=mat_axis(x, roll or 0) @ T, f=f, roll=0 if top else None, **more)


def on_bolt(deg, pivot=(-.085, -.075, -.50)):
    """A ratchet on a bolt in front of the player, its handle swung out to the right by deg from straight at them."""
    a = np.radians(deg); u = H.unit(v(np.sin(a), -.30, np.cos(a))); return tool(np.array(pivot) + u * .178, -u, "ratchet")


def on_rim(s, clock=74, wheel=(0, -.28, -.50), lean=-22, radius=.17):
    """A hand at a quarter to three on a wheel of 34 cm. The same frame as `_on_rim` in people/hands.gd."""
    face = mat_axis(v(1, 0, 0), lean) @ v(0, 0, 1); up = H.unit(v(0, 1, 0) - face * face[1]); spoke = mat_axis(face, -clock * s) @ up; along = H.unit(np.cross(spoke, face)) * -s
    return tool(np.array(wheel) + spoke * radius, along, "rim")


OFF_R, OFF_L = at((.27, -.47, -.26), (-.10, -.42, -.9), (.75, .55, -.2), "relaxed"), at((-.27, -.47, -.26), (.10, -.42, -.9), (-.75, .55, -.2), "relaxed")
POSES = dict(
    idle=(OFF_R, OFF_L),
    show=(at((.115, -.115, -.40), (-.28, .30, -.9), (.25, .85, .4), "relaxed"), at((-.115, -.115, -.40), (.28, .30, -.9), (-.25, .85, .4), "relaxed")),
    walk_a=(at((.215, -.285, -.46), (-.16, .02, -1), (.80, .5, .0), "relaxed"), at((-.25, -.36, -.34), (.10, -.25, -.95), (-.8, .5, -.2), "relaxed")),
    walk_b=(at((.25, -.36, -.34), (-.10, -.25, -.95), (.8, .5, -.2), "relaxed"), at((-.215, -.285, -.46), (.16, .02, -1), (-.80, .5, .0), "relaxed")),
    reach=(at((.055, -.075, -.60), (-.22, .20, -.95), (.42, .88, .1), "reach"), OFF_L),
    press=(at((.012, -.020, -.60), (-.22, .16, -.95), (.50, .84, .1), "press"), OFF_L),
    press_in=(at((.008, -.014, -.622), (-.21, .13, -.96), (.50, .84, .1), "press"), OFF_L),
    grab=(at((.105, -.115, -.46), (-.36, .22, -.9), (.62, .75, .1), "thing"), OFF_L),
    hold_small=(at((.055, -.070, -.37), (-.45, .34, -.82), (.62, .55, .55), "pinch"), OFF_L),
    carry=(at((.185, -.205, -.47), (-.10, .02, -1), (.95, -.28, .0), "under"), at((-.185, -.205, -.47), (.10, .02, -1), (-.95, -.28, .0), "under")),
    ratchet=(on_bolt(76), OFF_L), ratchet_a=(on_bolt(58), OFF_L), ratchet_b=(on_bolt(100), OFF_L),
    screwdriver=(tool((.095, -.110, -.42), (-.50, .10, -.86), "driver"), OFF_L),
    screwdriver_a=(tool((.097, -.112, -.418), (-.50, .10, -.86), "driver", turn=20), OFF_L),
    screwdriver_b=(tool((.094, -.108, -.424), (-.50, .10, -.86), "driver", turn=-26), OFF_L),
    spray=(tool((.120, -.165, -.43), (-.12, .97, .10), "pistol", (-.15, .10, -.98)), OFF_L),
    grinder=(tool((.135, -.175, -.38), (-.985, .06, -.17), "grinder", keep=(0, 1, 0), exact=True), tool((-.102, -.076, -.421), (.06, .998, .01), "bar", exact=True)),
    flashlight=(tool((.140, -.125, -.42), (-.42, .10, -.90), "torch"), OFF_L),
    clipboard=(OFF_R, at((-.055, -.155, -.40), (.42, .72, -.55), (-.35, -.42, -.84), "board")),
    write=(at((.060, -.105, -.385), (-.62, .42, -.66), (.52, .62, .58), "pen"), at((-.055, -.155, -.40), (.42, .72, -.55), (-.35, -.42, -.84), "board")),
    write_a=(at((.030, -.100, -.387), (-.62, .42, -.66), (.52, .62, .58), "pen"), at((-.055, -.155, -.40), (.42, .72, -.55), (-.35, -.42, -.84), "board")),
    write_b=(at((.072, -.107, -.384), (-.60, .44, -.66), (.52, .62, .58), "pen"), at((-.055, -.155, -.40), (.42, .72, -.55), (-.35, -.42, -.84), "board")),
    door=(at((.075, -.060, -.60), (-.22, .30, -.93), (.35, -.90, -.2), "hook"), OFF_L),
    door_pull=(at((.150, -.110, -.44), (-.10, .26, -.95), (.45, -.86, -.15), "hook"), OFF_L),
    steer=(on_rim(1), on_rim(-1)),
    gear=(at((.27, -.36, -.42), (-.25, -.25, -.93), (.25, .93, -.2), "knob"), OFF_L),
    key=(at((.085, -.115, -.50), (-.35, .15, -.92), (.85, .45, .1), "key"), OFF_L),
    key_on=(at((.085, -.115, -.50), (-.33, .15, -.93), (.45, .85, .1), "key"), OFF_L),
    handshake=(at((.030, -.120, -.56), (-.22, .10, -.97), (.95, .15, -.2), "shake"), OFF_L),
    money=(at((.040, -.090, -.47), (-.35, .30, -.88), (.86, -.10, .3), "notes"), OFF_L),
    money_out=(at((.010, -.075, -.60), (-.22, .22, -.95), (.86, -.10, .25), "notes"), OFF_L),
    thumbs_up=(at((.085, -.080, -.46), (-.62, .10, -.78), (.62, .10, -.6), "fist"), OFF_L))
# time and pose; the last key of a loop leads back to the first
CLIPS = dict(
    walk=dict(loop=True, keys=[(0, "walk_a"), (.5, "walk_b"), (1.0, "walk_a")]),
    press=dict(keys=[(0, "press"), (.12, "press_in"), (.34, "press")]),
    ratchet_swing=dict(loop=True, keys=[(0, "ratchet_b"), (.55, "ratchet_a"), (1.0, "ratchet_b")]),
    screwdriver_turn=dict(loop=True, keys=[(0, "screwdriver_a"), (.5, "screwdriver_b"), (.62, "screwdriver_b"), (1.05, "screwdriver_a")]),
    write=dict(loop=True, keys=[(0, "write_a"), (1.6, "write_b"), (1.95, "write_a")], jitter=.0022),
    door=dict(keys=[(0, "door"), (.16, "door"), (.62, "door_pull")]),
    key=dict(keys=[(0, "key"), (.18, "key"), (.42, "key_on"), (1.1, "key_on"), (1.4, "key")]),
    handshake=dict(keys=[(0, "handshake"), (.30, "handshake"), (.95, "handshake")], pump=.028),
    money=dict(keys=[(0, "money"), (.45, "money_out"), (1.2, "money_out")]))


# ---------------------------------------------------------------- arms: the same sums as in people/hands.gd
SHOULDER, POLE = v(.20, -.27, .02), v(.55, -1, .25)


def solve_arm(rest, target, handR, pole=POLE):
    """Right side. rest: {bone: 4x4}. Returns global 4x4 of upperarm, lowerarm, twist, hand for a wrist at target, and the wrist's twist, bend back and lean to the little finger."""
    L1 = np.linalg.norm(rest["lowerarm"][:3, 3] - rest["upperarm"][:3, 3]); L2 = np.linalg.norm(rest["hand"][:3, 3] - rest["lowerarm"][:3, 3]); S = SHOULDER.copy(); d = target - S; L = np.linalg.norm(d); far = (L1 + L2) * .97
    if L > far: S = S + d / L * (L - far); L = far; d = target - S
    d = d / L; c = np.clip((L1 * L1 + L * L - L2 * L2) / (2 * L1 * L), -1, 1); p = H.unit(pole - d * (pole @ d)); E = S + d * L1 * c + p * L1 * np.sqrt(1 - c * c); x = H.unit(np.cross(E - S, target - E))
    f = lambda o, y: H.frame(o, y, np.cross(x, H.unit(y))); up, lo = f(S, E - S), f(E, target - E); ha = np.eye(4); ha[:3, :3], ha[:3, 3] = handR, target
    free = lo[:3, :3] @ rest["lowerarm"][:3, :3].T @ rest["hand"][:3, :3]; q = glb.quat(handR @ free.T); y = lo[:3, 1]; tw = 2 * np.arctan2(q[:3] @ y, q[3]); tw = (tw + np.pi - np.radians(-40)) % (2 * np.pi) - np.pi + np.radians(-40)
    t = lo.copy(); t[:3, :3] = mat_axis(y, np.degrees(tw) * .62) @ lo[:3, :3]; t[:3, 3] = (E + target) / 2; w = handR.T @ y; bend = (np.degrees(tw), np.degrees(np.arctan2(-w[2], w[1])), np.degrees(np.arctan2(-w[0], w[1])))
    lo = lo.copy(); lo[:3, :3] = mat_axis(y, np.degrees(tw) * .12) @ lo[:3, :3]; return dict(upperarm=up, lowerarm=lo, twist=t, hand=ha), bend


def strain(b):
    """How uncomfortable a wrist is. Free range: twist -78..85, 45 back, 40 forward, 12 to the thumb, 24 to the little finger."""
    over = lambda x, lo, hi: max(0, lo - x, x - hi); return (over(b[0], -78, 85) / 12) ** 2 + (over(b[1], -30, 40) / 10) ** 2 + (over(b[2], -10, 22) / 7) ** 2 + ((b[0] - 10) / 95) ** 2 + ((b[1] - 12) / 45) ** 2 + ((b[2] - 4) / 25) ** 2


def around(pole, d, deg):
    return mat_axis(d, deg) @ pole


def natural(g, h, left, rest):
    """Finds the roll of the hand about a tool, a small lean, and how far the elbow stands out, so that the wrist is comfortable."""
    best = None; free = "T" in h and h.get("roll") is None; base = (place(g, h, left)[1])
    for sw in (h["elbow"],) if "elbow" in h else (-20, 0, 20, 40):
        for roll in range(0, 360, 12) if free else (0,):
            for la, lb in [(0, 0)] if h.get("exact") else [(a, b) for a in (-16, -8, 0, 8, 16) for b in (-16, -8, 0, 8, 16)]:
                k = dict(h)
                if "T" in h: k["T"] = mat_axis(v(0, 1, 0), la) @ mat_axis(v(1, 0, 0), lb) @ mat_axis(h["T"][:, 0], roll) @ h["T"]
                else: k["R"] = h["R"] @ mat_axis(v(0, 0, 1), la) @ mat_axis(v(1, 0, 0), lb)
                p, R = place(g, k, left); pole = around(POLE, H.unit(p - SHOULDER), sw); b = solve_arm(rest, p, R, pole)[1]; c = strain(b) + (sw / 60) ** 2 * .25 + (la * la + lb * lb) / 500
                if best is None or c < best[0]: best = (c, p, R, pole, b, roll, sw, k)
    if "turn" in h:  # turning a tool about its own length starts from the comfortable middle
        c, p, R, pole, b, roll, sw, k = best; k["T"] = mat_axis(k["T"][:, 0], (-1 if left else 1) * h["turn"]) @ k["T"]; p, R = place(g, k, left); b = solve_arm(rest, p, R, pole)[1]; best = (strain(b), p, R, pole, b, roll, sw, k)
    return best


def place(g, h, left):
    """Wrist position and hand turn, as a right hand."""
    M = np.diag([-1., 1, 1]); p = h["p"] * ([-1, 1, 1] if left else 1)
    if "T" in h:
        T = M @ h["T"] @ np.diag([1., 1, -1]) if left else h["T"]; R = T @ np.array(g["axes"]).T
    else:
        R = M @ h["R"] @ M if left else h["R"]
    return p - R @ np.array(g["point"]), R


def main(only):
    old = json.load(open(OUT)) if os.path.exists(OUT) else {}; done = old.get("grips", {}); hd = grip.Hand()
    for n, f in grips(hd).items():
        if n in done and only and n not in only: continue
        if n in done and not only and "--all" not in sys.argv: continue
        loc, pt, ax, note = f(); done[n] = dict(fingers={k: [round(float(x), 5) for x in glb.quat(m)] for k, m in loc.items() if not k.endswith("_half")}, point=[round(float(x), 5) for x in pt], axes=np.round(ax, 5).tolist()); print(n, note, flush=True)
    poses, seen = {}, {}
    for n, (r, l) in POSES.items():
        poses[n] = {}
        for s, h in (("r", r), ("l", l)):
            key = id(h)
            if key not in seen: seen[key] = natural(done[h["f"]], h, s == "l", hd.arm_rest)
            c, p, R, pole, b, roll, sw, _ = seen[key]; poses[n][s] = dict(p=np.round(p, 5).tolist(), q=[round(float(x), 5) for x in glb.quat(R)], f=h["f"], e=np.round(pole, 4).tolist(), **(dict(r=roll if s == "l" else -roll) if roll else {}))
            if h is not OFF_R and h is not OFF_L: print(f"{n:15s} {s}  strain {c:5.2f}  twist {b[0]:5.0f}  back {b[1]:4.0f}  lean {b[2]:4.0f}   roll {roll} elbow {sw}")
    json.dump(dict(grips=done, poses=poses, clips=CLIPS, shoulder=SHOULDER.tolist(), pole=POLE.tolist()), open(OUT, "w"), indent=None, separators=(",", ":"))
    print("wrote", len(done), "grips,", len(poses), "poses,", len(CLIPS), "clips")


if __name__ == "__main__":
    main([a for a in sys.argv[1:] if not a.startswith("-")])
