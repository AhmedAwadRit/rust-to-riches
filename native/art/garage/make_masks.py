"""Paints the two floor masks from causes: where cars stand and leak, where they roll in, where people walk, where water comes in, where the slab cracked.
Shares positions with plan.py. x right, y to the back; covers the building once.   python make_masks.py"""
import os, math
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as nd
from plan import *
OUT = os.path.normpath(os.path.dirname(os.path.abspath(__file__)) + '/../../assets/garage'); N = 2048; r = np.random.default_rng(11)
SX, SY = N / (2 * XO), N / (2 * YO); bx, b2, b3 = (s[0] for s in SHUT); OX = OFF_X + 1.34
def px(x, y): return ((x + XO) * SX, (YO - y) * SY)
def lay(): im = Image.new('L', (N, N), 0); return im, ImageDraw.Draw(im)
def arr(im, b=0): a = np.asarray(im, np.float32) / 255; return nd.gaussian_filter(a, (b * SY, b * SX)) if b else a
def nz(s, seed): a = nd.gaussian_filter(np.random.default_rng(seed).standard_normal((N, N)).astype(np.float32), (s * SY, s * SX), mode='wrap'); a -= a.min(); return a / a.max()
n1, n2, n3, n4 = nz(.25, 1), nz(.06, 2), nz(.6, 3), nz(.018, 4); Y, X = np.mgrid[0:N, 0:N].astype(np.float32); WX = X / SX - XO; WY = YO - Y / SY
def blob(x, y, rad, amt=1., rough=.35, sq=1.): d = np.hypot((WX - x) * sq, WY - y) / rad; return np.clip((1 - d + (n2 - .5) * rough * 1.6 + (n1 - .5) * rough * 2.2) * 2.6, 0, 1) * amt
def stain(x, y, rad, amt):   # a ring where it dried, a darker middle where it kept dripping, an edge that follows the concrete
    d = np.hypot((WX - x) * 1.1, WY - y) / rad + (n1 - .5) * 1.1 + (n2 - .5) * .7 + (n4 - .5) * .45; ring = np.exp(-((d - .92) / .07) ** 2) * .16
    return np.clip(np.clip(1.05 - d, 0, 1) ** .8 * .55 + np.clip(.55 - d, 0, 1) * 1.1 + ring * (d < 1.1), 0, 1) * amt
def path(pts, w, amt, b=.05):
    im, d = lay(); d.line([px(*p) for p in pts], fill=255, width=int(w * SX), joint='curve'); return arr(im, b) * amt
oil, trf, crk, pat, yel, whi, dmp, dst = (np.zeros((N, N), np.float32) for _ in range(8))
# oil: the engine is over one of two spots. The oldest stains are wide and dry, the last ones wet
for x, y, rad, a in ((bx + .1, -2.35, .55, .62), (bx - .05, -2.1, .28, .95), (bx + .22, -2.55, .12, 1.), (bx - .1, .35, .22, .6), (bx + .1, 1.45, .38, .55), (bx + .35, 1.25, .1, .9), (-2.0, 2.3, .33, .7), (-2.15, 2.15, .13, .95), (3.1, 4.05, .42, .75), (2.8, 3.75, .15, .9), (-6.8, 3.9, .3, .6), (1.6, 2.9, .12, .6), (-3.4, 3.6, .16, .55), (b2 + .2, -2.4, .5, .5), (b3 + .1, -1.9, .4, .45)): oil = np.maximum(oil, stain(x, y, rad, a))
for k in range(170):   # drips from the bench and drum to the bay, following somebody with a pan
    t = r.random(); a, b = [((-4.9, 3.9), (bx, -2.2)), ((3.1, 3.9), (bx, 1.2)), ((-2.0, 2.2), (-4.9, 3.8))][r.integers(3)]; x = a[0] + (b[0] - a[0]) * t + r.normal(0, .16); y = a[1] + (b[1] - a[1]) * t + r.normal(0, .16); rr = abs(r.normal(.012, .012)) + .006; m = (abs(WX - x) < .08) & (abs(WY - y) < .08); oil[m] = np.maximum(oil[m], np.clip((1 - np.hypot(WX[m] - x, WY[m] - y) / rr) * 3, 0, 1) * r.uniform(.5, .95))
# tires: two bands per bay, darkest at the threshold where they turn and brake
tread = (np.sin(WY * 2 * np.pi / .028 + np.sin(WX * 90)) * .5 + .5) * .35 + .65
for (cx, w), amt in zip(SHUT, (1., .4, .35)):
    for k in range(9 if amt == 1 else 4):
        o = r.normal(0, .15); an = r.normal(0, .018)
        for s in (-1, 1): e = r.uniform(-1.4, 2.4); trf = np.maximum(trf, path([(cx + o + s * .66 - an * 5, -5), (cx + o + s * .66, -2), (cx + o + s * .66 + an * 3, e)], .13, amt * r.uniform(.3, .62), .018) * tread)
for s in (-1, 1): trf = np.maximum(trf, path([(bx + s * .66, -3.1), (bx + s * .66 + .03, -2.3)], .15, .9, .02) * tread)
trf *= .55 + .7 * n1
walk = np.zeros_like(trf)   # feet: bench, bay, tool chest, office, door, drum
for p, w, a in (([(-6.3, 3.75), (-2.6, 3.7)], .7, .55), ([(-4.2, 3.7), (-3.4, 1.0), (-2.9, -2.5), (-3.1, -4.2)], .6, .42), ([(-2.8, 3.6), (1.0, 3.4), (3.4, 2.3), (OX - .2, .95), (OX, 1.5)], .7, .45), ([(OX, .9), (6.4, -1.5), (6.45, -5)], .7, .5), ([(3.0, 3.5), (.8, 3.4)], .5, .35)): walk = np.maximum(walk, path(p, w, a, .16))
trf = np.clip(np.maximum(trf, walk * (.55 + .8 * n1)), 0, 1)
def crack(x, y, a, L, w=1.3, dep=0):   # cracks start at the corners of slabs and at the drain
    p = [(x, y)]; im, d = lay(); q = a
    while L > 0: q += r.normal(0, .35); q = a + (q - a) * .8; s = r.uniform(.03, .09); x += math.cos(q) * s; y += math.sin(q) * s; p.append((x, y)); L -= s
    d.line([px(*k) for k in p], fill=255, width=2 if w > 1 else 1); o = arr(im) * w
    if dep < 2:
        for k in range(2 if dep == 0 else 1): i = r.integers(len(p) // 4, len(p) - 1); o = np.maximum(o, crack(*p[i], a + r.choice([-1, 1]) * r.uniform(.5, 1.1), r.uniform(.3, .9), w * .75, dep + 1))
    return o
F = FRAMES
for c in ((F[1], 0, 2.5, 3.0), (*DRAIN, -.7, 2.4), (F[2], 0, .6, 2.2), (-7.5, .9, -.35, 2.1), (F[2], -4.0, 1.9, 1.7), (F[1], -4.05, 2.1, 1.7), (F[3], 0, -2.2, 1.6), (-5.2, 4.7, -1.4, 1.3)): crk = np.maximum(crk, crack(*c))
crk = np.clip(nd.gaussian_filter(crk, .7) * 1.35, 0, 1)
# patches: a trench for the drain, a square where the boat winch was bolted down
dx, dy = DRAIN; im, d = lay()
for q in (((dx - .26, 4.8), (dx + .22, 4.8), (dx + .26, dy + .15), (dx - .22, dy + .13)), ((2.35, 1.1), (3.4, 1.05), (3.43, .35), (2.32, .38)), ((-7.6, -3.0), (-7.0, -3.1), (-6.9, -3.7), (-7.6, -3.8))): d.polygon([px(*p) for p in q], fill=255)
pat = nd.map_coordinates(arr(im, .010), [np.mgrid[0:N, 0:N][0] + (n1 - .5) * 14 + (n4 - .5) * 1.2, np.mgrid[0:N, 0:N][1] + (n1 - .5) * 10 + (n4 - .5) * 1.2], order=1, mode='nearest'); edge = np.clip((abs(nd.sobel(pat, 0)) + abs(nd.sobel(pat, 1))) * .8, 0, 1); pat = np.clip(pat + (n2 - .5) * .35 * (pat > .02) * (pat < .98), 0, 1); crk = np.maximum(crk, np.clip(edge * (.16 + n1 * .34), 0, .42))
# paint: bay lines, two lift post positions with centers and anchor holes, a keep clear box at the door
im, d = lay()
def ln(a, b, w=.075): d.line([px(*a), px(*b)], fill=255, width=max(1, int(w * SX)))
for x in ((bx + b2) / 2, (b2 + b3) / 2, F[3] - .05): ln((x, -3.9), (x, 1.9))
ln((-7.45, 2.0), (F[1], 2.0)); yel = arr(im, .004) * .80
im, d = lay(); lx = 1.62
for s in (-1, 1):
    x, y = bx + s * lx, -.55; q = [(x - .2, y - .26), (x + .2, y - .26), (x + .2, y + .26), (x - .2, y + .26)]; [ln(q[i], q[(i + 1) % 4], .035) for i in range(4)]; ln((x - .1, y), (x + .1, y), .02); ln((x, y - .1), (x, y + .1), .02); [d.ellipse([*px(x + i * .14 - .018, y + j * .2 + .018), *px(x + i * .14 + .018, y + j * .2 - .018)], outline=255, width=2) for i in (-1, 1) for j in (-1, 0, 1)]
ln((bx - lx + .2, -.55), (bx + lx - .2, -.55), .018); ln((bx, -2.9), (bx, 1.6), .018); whi = arr(im, .005) * .62
im, d = lay(); D = DOOR[0]; [d.line([px(D - .35 + i * .22, -4.1), px(D - .35 + i * .22 + .5, -3.3)], fill=255, width=int(.07 * SX)) for i in range(-2, 5)]; m, d2 = lay(); d2.polygon([px(*p) for p in ((D - .45, -4.05), (D + .45, -4.05), (D + .45, -3.35), (D - .45, -3.35))], fill=255); yel = np.maximum(yel, arr(im, .004) * arr(m) * .6)
wear = np.clip(1.15 - trf * 1.15 - n3 * .35 - n1 * .25, 0, 1); yel *= wear; whi *= np.clip(wear + .3, 0, 1)
# water: at the sink, the drain, under the leaky rooflight, at the shutters after rain
for x, y, rad, a in ((-7.2, 1.55, .42, .9), (dx, dy, .33, .8), (.4, -4.55, .5, .7), (-2.6, -4.6, .35, .6), (2.6, -4.6, .45, .55), (-1.0, 1.35, .28, .55)): dmp = np.maximum(dmp, blob(x, y, rad, a, .3))
im, d = lay(); d.line([px(dx, dy), px(dx + .5, .2), px(-1.0, 1.35)], fill=255, width=6); dmp = np.maximum(dmp, arr(im, .03) * .8); dmp = np.maximum(dmp, np.clip((-4.55 - WY) / .4, 0, 1) * .45 * (n1 + .3))
# dust: where nobody goes
wall = np.minimum(np.minimum(XI - abs(WX), YI - WY), 1.); dst = np.clip(.75 - wall * 1.4, 0, 1) * (.4 + n1 * .8); dst = np.maximum(dst, nd.gaussian_filter((((WX + (n1 - .5) * 2.4) > F[1] + .7) & ((WX + (n1 - .5) * 2.4) < F[3] - .5) & (WY + (n3 - .5) * 2.5 < .7) & (WY > -3.8)).astype(np.float32), 60) * (.15 + .7 * n1 * n2 * 1.8) * .7); dst = nd.gaussian_filter(dst, 14) * (1 - np.clip(walk * 1.6 + trf * .7 + dmp, 0, 1)); dst = np.clip(dst, 0, .85)
def out(n, *c): Image.fromarray((np.stack(c, -1).clip(0, 1) * 255).astype(np.uint8), 'RGBA').save(f'{OUT}/{n}.png', optimize=True)
out('floor_mask_a', oil, trf, crk, pat); out('floor_mask_b', yel, whi, dmp, dst); print('masks ok')
