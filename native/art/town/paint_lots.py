"""Paints the lot mask (see lotmap.py): yards, forecourts and car parks. Wheel tracks run from the gate to where cars stand, oil lies under the bays, trenches
follow the pipes, frost breaks the corners, water stays where the ground sags. Writes the places where weeds come through the cracks to made_lots.json.
   python paint_lots.py"""
import json, math, os, random
import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import distance_transform_edt as edt, gaussian_filter
from plan import *
import lotmap as LM
Image.MAX_IMAGE_PIXELS = None; K = 2; PX = LM.PX
TEX = os.path.normpath(os.path.join(HERE, '..', '..', 'assets', 'town', 'textures')); A = np.zeros((LM.H, LM.W, 4), 'u1'); A[..., 1] = 255; WEEDS = []
class Lot:
    def __init__(s, i):
        p = PLOTS[i]; s.i, s.x, s.z = i, p['x'], p['z']; s.w, s.h = round((s.x[1] - s.x[0]) / PX), round((s.z[1] - s.z[0]) / PX); s.r = random.Random(sum(map(ord, i)) * 7)
        n = (s.w * K, s.h * K); s.crack, s.paint, m = Image.new('L', n), Image.new('L', n), (s.w, s.h); s.new, s.dirt, s.wet = (Image.new('L', m) for _ in range(3)); s.dc, s.dp, s.dn, s.dd, s.dw = (ImageDraw.Draw(q) for q in (s.crack, s.paint, s.new, s.dirt, s.wet)); s.weedy = .10
        s.solid = [(b['center'][0] - b['size'][0] / 2, b['center'][0] + b['size'][0] / 2, b['center'][1] - b['size'][1] / 2, b['center'][1] + b['size'][1] / 2) for b in p['buildings']]
    def q(s, x, z, k=1): return (x - s.x[0]) / PX * k, (z - s.z[0]) / PX * k
    def line(s, P, w=.02): s.dc.line([s.q(*p, K) for p in P], fill=255, width=max(1, round(w / PX * K)))
    def patch(s, x0, z0, x1, z1, tone=.7, seal=True):
        j = lambda: s.r.uniform(-.05, .05); P = [(x0 + j(), z0 + j()), (x1 + j(), z0 + j()), (x1 + j(), z1 + j()), (x0 + j(), z1 + j())]; s.dn.polygon([s.q(*p) for p in P], fill=int(255 * tone)); s.line(P + [P[0]], .03) if seal else None
    def walk(s, x, z, a, L, w=.02, wob=.33, branch=.10):
        r = s.r; P = [(x, z)]
        while L > 0 and s.x[0] < x < s.x[1] and s.z[0] < z < s.z[1]:
            q = r.uniform(.18, .5); a += r.gauss(0, wob); x += math.cos(a) * q; z += math.sin(a) * q; L -= q; P.append((x, z))
            if r.random() < s.weedy: WEEDS.append((s.i, round(x, 2), round(z, 2)))
            if r.random() < branch and L > .8: s.walk(x, z, a + r.choice((-1, 1)) * r.uniform(.6, 1.2), L * .5, .015, wob, branch * .5)
        if len(P) > 1: s.line(P, w)
    def wear(s, per=26, w=.02):
        """Frost cracks: from the edges inward, and from corners of buildings."""
        r = s.r; n = int((s.x[1] - s.x[0]) * (s.z[1] - s.z[0]) / per)
        for _ in range(n):
            if r.random() < .35: k = r.randrange(4); x, z, a = ((r.uniform(*s.x), s.z[0] + .1, 1.57), (r.uniform(*s.x), s.z[1] - .1, -1.57), (s.x[0] + .1, r.uniform(*s.z), 0), (s.x[1] - .1, r.uniform(*s.z), 3.14))[k]
            else: x, z, a = r.uniform(*s.x), r.uniform(*s.z), r.uniform(0, 6.28)
            s.walk(x, z, a + r.uniform(-.5, .5), r.uniform(2, 9), w)
        for x0, x1, z0, z1 in s.solid: [s.walk(x, z, a, r.uniform(1.5, 4), .02) for x, z, a in ((x0, z0, -2.4), (x1, z0, -.8), (x0, z1, 2.4), (x1, z1, .8)) if s.x[0] < x < s.x[1] and s.z[0] < z < s.z[1]]
    def crazed(s, x, z, R=1.4, n=46):
        r = s.r; [s.walk(x + r.gauss(0, R * .45), z + r.gauss(0, R * .45), r.uniform(0, 6.28), r.uniform(.3, .9), .016, .5, 0) for _ in range(n)]; s.blot(x, z, R, 60)
    def blot(s, x, z, R, v=170, squash=1.0):
        r = s.r
        for _ in range(9): a, b, k = r.gauss(0, R * .33), r.gauss(0, R * .33 * squash), r.uniform(.3, .85); (x0, y0), (x1, y1) = s.q(x + a - R * k, z + b - R * k * squash), s.q(x + a + R * k, z + b + R * k * squash); s.dd.ellipse([x0, y0, x1, y1], fill=int(v * r.uniform(.45, 1)))
    def oil(s, x, z, v=210): s.blot(x, z, s.r.uniform(.25, .5), v); [s.dd.ellipse([*s.q(a - k, b - k), *s.q(a + k, b + k)], fill=v) for a, b, k in ((x + s.r.gauss(0, .5), z + s.r.gauss(0, .5), s.r.uniform(.04, .1)) for _ in range(9))]
    def puddle(s, x, z, R, squash=.6): r = s.r; [s.dw.ellipse([*s.q(x + a - R * k, z + b - R * k * squash), *s.q(x + a + R * k, z + b + R * k * squash)], fill=255) for a, b, k in ((r.gauss(0, R * .4), r.gauss(0, R * .4 * squash), r.uniform(.3, .7)) for _ in range(8))]; s.blot(x, z, R * 1.35, 120, squash)
    def curve(s, P, n=40):
        """Smooth path through points."""
        P = np.array(P, float); P = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]]); o = []
        for a, b, c, d in zip(P, P[1:], P[2:], P[3:]): t = np.linspace(0, 1, n, endpoint=False)[:, None]; o.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t ** 2 + (3 * b - a - 3 * c + d) * t ** 3))
        return np.vstack(o + [P[-2:-1]])
    def tracks(s, P, v=95, w=.24, gauge=.74, times=3, spread=.35):
        """Wheels of many cars on the same way."""
        for _ in range(times):
            C = s.curve([(x + s.r.gauss(0, spread), z + s.r.gauss(0, spread)) for x, z in P]); d = np.gradient(C, axis=0); nn = np.stack([-d[:, 1], d[:, 0]], 1) / np.maximum(np.linalg.norm(d, axis=1), 1e-6)[:, None]
            for g in (-gauge, gauge): im = Image.new('L', (s.w, s.h)); ImageDraw.Draw(im).line([s.q(*p) for p in C + nn * g], fill=int(v * s.r.uniform(.6, 1)), width=max(1, round(w / PX)), joint='curve'); s.dirt.paste(Image.fromarray(np.maximum(np.asarray(s.dirt), np.asarray(im)))); s.dd = ImageDraw.Draw(s.dirt)
    def skid(s, P): s.tracks(P, 205, .20, .72, 1, .1)
    def mark(s, x0, z0, x1, z1): s.dp.rectangle([*s.q(min(x0, x1), min(z0, z1), K), *s.q(max(x0, x1), max(z0, z1), K)], fill=255)
    def stripe(s, a, b, w=.11): a, b = np.array(a, float), np.array(b, float); d = (b - a) / np.linalg.norm(b - a); n = np.array([-d[1], d[0]]) * w / 2; s.dp.polygon([s.q(*p, K) for p in (a + n, b + n, b - n, a - n)], fill=255)
    def stalls(s, x0, z0, n, pitch, depth, along='x', skew=0.0, base=False):
        """n bays beside each other from (x0, z0); depth may be negative; skew leans the lines."""
        for k in range(n + 1): a = (x0 + k * pitch, z0) if along == 'x' else (x0, z0 + k * pitch); b = (a[0] + skew, a[1] + depth) if along == 'x' else (a[0] + depth, a[1] + skew); s.stripe(a, b)
        if base: s.stripe((x0, z0), (x0 + n * pitch, z0) if along == 'x' else (x0, z0 + n * pitch))
        for k in range(n):
            if s.r.random() < .8: t = s.r.uniform(.55, .75); s.oil(*((x0 + (k + .5) * pitch + skew * t, z0 + depth * t) if along == 'x' else (x0 + depth * t, z0 + (k + .5) * pitch + skew * t)), s.r.randrange(120, 215))
    def arrow(s, x, z, dx, dz, L=2.2): d = np.array([dx, dz], float); n = np.array([-dz, dx], float); c = np.array([x, z], float); s.stripe(c - d * L / 2, c + d * L * .15, .16); s.dp.polygon([s.q(*p, K) for p in (c + d * L / 2, c + d * L * .1 + n * .36, c + d * L * .1 - n * .36)], fill=255)
    def hatch(s, x0, z0, x1, z1, step=.75):
        for a, b in (((x0, z0), (x1, z0)), ((x1, z0), (x1, z1)), ((x1, z1), (x0, z1)), ((x0, z1), (x0, z0))): s.stripe(a, b)
        w, h = x1 - x0, z1 - z0
        for t in np.arange(step, w + h, step): a = (x0 + min(t, w), z0 + max(0, t - w)); b = (x0 + max(0, t - h), z0 + min(t, h)); s.stripe(a, b)
    def lanes(s, step=3.4, along='x'):
        """Seams where the paver's strips meet; tar has been run into them."""
        a, b = (s.z if along == 'x' else s.x); q = a + step
        while q < b - 1: P = [((t, q + .03 * math.sin(t * .8)) if along == 'x' else (q + .03 * math.sin(t * .8), t)) for t in np.arange(*(s.x if along == 'x' else s.z), .8)]; s.line(P, .018); q += step
    def done(s):
        D = lambda im: edt(~(np.asarray(im) > 127)) * PX / K; dn = lambda a: a.reshape(s.h, K, s.w, K).mean((1, 3)); c = np.clip(D(s.crack) / .24, 0, 1); p = np.asarray(s.paint) > 127; sd = np.clip(.5 + (edt(p) - edt(~p)) * PX / K / .30, 0, 1) if p.any() else np.zeros(p.shape)
        g = gaussian_filter(np.asarray(s.dirt, float), 1.8); wet = gaussian_filter(np.asarray(s.wet, float), 2.5); a = np.minimum(g, 215); a = np.where(wet > 40, np.maximum(a, np.minimum(wet * 1.15, 255)), a); x, y = s_at = LM.AT[s.i]
        for k, m in enumerate((gaussian_filter(np.asarray(s.new, float), .6), dn(c) * 255, dn(sd) * 255, a)): A[y:y + s.h, x:x + s.w, k] = np.clip(m, 0, 255)
        e = LM.PAD - 1; B = A[y:y + s.h, x:x + s.w]; A[y - e:y + s.h + e, x - e:x + s.w + e] = np.pad(B, ((e, e), (e, e), (0, 0)), 'edge')
L = {i: Lot(i) for i in LM.LOTS}
def bays(l, spots, gate, v=100):
    """Tracks from the gate to each spot, oil under it."""
    for x, z in spots: g = gate; l.tracks([(g[0], g[1]), ((g[0] * .55 + x * .45), g[1] * .5 + z * .5), (x, z + (1.5 if g[1] > z else -1.5)), (x, z)], v, times=1, spread=.2); l.oil(x + l.r.uniform(-.2, .2), z + l.r.uniform(-1, 1))
at = lambda pid: [s['at'] for s in P['spots'] if s['plot'] == pid]
# --- the player's yard: gravel, a newer strip of asphalt for the cars that are for sale, ruts round the back
l = L['A1']; l.patch(10.2, -.6, 31.6, 11, .62); l.patch(10.2, 7.2, 20, 8.0, .9); l.patch(24.5, .6, 27.2, 4.2, .92); [l.stripe((x, 1.3), (x, 6.9)) for x in (11, 16, 21, 26, 31)]; [l.oil(x, z + .8, 190) for x, z in at('A1')]; l.wear(40)
l.tracks([(17, 11), (15, 8), (11.2, 3), (10.4, -8), (4, -17), (-6, -19)], 130, times=5, spread=.4); l.tracks([(25, 11), (30, 6), (32.5, -6), (28, -20), (16, -24)], 110, times=4, spread=.5); [l.tracks([(20, 11), (x, 8.6), (x, 4)], 70, times=1) for x, _ in at('A1')]; l.blot(2, -14, 2.2, 150); l.blot(-6, -13, 1.6, 120); l.puddle(12.5, -13.5, 1.5); l.puddle(30.5, -9.5, 1.1); l.crazed(12.2, 9.4); l.crazed(29.8, .6)
# --- Valdane Motors: old harbor asphalt, dug up often, wheels from the gap in the chain
l = L['A2']; l.weedy = .05; l.lanes(3.8); l.wear(34); l.patch(-24, 36.4, 11.5, 37.3, .58); l.patch(5.2, 23, 9.4, 27.6, .8); l.patch(-12.4, 30.8, -8.2, 33.6, .9); l.patch(-21.5, 38.8, -17, 43.2, .66); l.patch(13.0, 40.5, 19.4, 43.0, .75); l.patch(-2.4, 40.4, 2.2, 42.0, .86); l.patch(-9, 24.4, -6.6, 26.8, .72)
bays(l, at('A2'), (7.4, 23), 120); l.tracks([(7.4, 23), (6.5, 29), (0, 34), (-10, 35), (-19, 33)], 120, times=5, spread=.5); l.tracks([(7.4, 23), (9, 30), (9.5, 38), (4, 43), (-6, 43)], 105, times=3, spread=.6); l.skid([(-6, 43), (-12, 41), (-13, 36), (-8, 34), (-4, 37), (-6, 42)]); l.puddle(10.8, 38.6, 1.2); l.puddle(-15.5, 44.3, 1.5, .4); l.puddle(-22.2, 35.0, .8); l.crazed(4.6, 28.5, 1.6); l.crazed(-15.2, 37.8, 1.8); l.crazed(1.5, 45); l.blot(21.8, 41.4, 1.8, 170)
# --- vacant lot: a floor slab breaking up
l = L['A3']; l.weedy = .28; l.wear(9); [l.crazed(x, z, 1.8, 40) for x, z in ((-22, 4), (-30, 2), (-24, -8), (-19, -12))]; l.tracks([(-25.5, 11), (-25, 4), (-22, -4), (-19, -10)], 120, times=3, spread=.5); l.blot(-23.2, -4.5, 1.2, 200); l.puddle(-28.2, 6.0, 1.2)
# --- bait shop: two bays
l = L['A4']; l.wear(22); l.stalls(28.6, 23.9, 1, 2.9, 5.2, 'x'); l.oil(30, 26.5); l.puddle(34.5, 25.0, .7); l.blot(33, 26, 1.0, 120)
# --- car wash: arrows into the lanes, wet concrete in front, soap runs to the drain
l = L['B1']; l.weedy = .04; l.wear(38)
for k in range(3): x = 60.67 + k * 5.33; l.arrow(x, 4.5, 0, -1, 2.4); l.tracks([(50 if k < 2 else 80, 11), (55 + k * 5, 8), (x, 4), (x, -2)], 110, times=3, spread=.15); l.blot(x, -1.4, 1.8, 150, .7); l.puddle(x + .6, -1.0, .9, .5); l.tracks([(x, -11), (x, -15), (x + 6, -18)], 70, times=2)
l.stalls(47.2, -20.5, 5, 2.9, 5.0); l.hatch(77.4, -21, 83, -16.6); l.patch(46, 6.2, 84, 7.0, .6); l.patch(79, -6, 82.6, -1, .85); l.crazed(49, 9); l.crazed(81, 9.4)
# --- Tern Gas: tank lids and trench to the pumps, arrows, bays beside the kiosk
l = L['B2']; l.weedy = .03; l.wear(40); l.patch(96.5, -20.6, 103.5, -14.4, .66); l.patch(99.4, -14.4, 100.4, -4, .6); l.patch(99.4, -4.6, 116, -3.7, .6); l.arrow(97.5, 7.2, 1, 0); l.arrow(118, 7.2, 1, 0); l.arrow(108, 4.4, 1, 0); l.arrow(108, -4.4, 1, 0)
for z in (3.2, -3.2, 5.0): l.tracks([(94, 11), (98, z + 2), (104, z), (112, z), (120, z + 2), (126, 11)], 105, times=3, spread=.3)
[l.oil(x, z) for x in (103, 105.6, 111, 113.6) for z in (2.4, -2.4)]; l.stalls(131.4, -7.2, 2, 3.0, 5.0); l.stalls(117.8, -7.2, 1, 3.0, 5.0); l.hatch(120.8, -7.4, 131.4, -5.6); l.puddle(116.6, 9.2, 1.2, .5); l.crazed(95, 9.5); l.crazed(127, 9.8); l.blot(94.5, -8, 2.2, 130)
# --- Customs House, Halyard, shops' backs, diner
l = L['B3']; l.wear(22); l.blot(146.5, 4, 1.4, 130); l.patch(159, -15, 163, 8, .7)
l = L['C1']; l.wear(30); l.stalls(-94.8, 10.2, 6, 2.9, -5.0); l.tracks([(-86, 11), (-88, 4), (-90, -4), (-88, -11)], 110, times=4, spread=.5); l.patch(-91.5, -3, -86.4, 1.2, .8); l.crazed(-87, 3.6, 1.8); l.puddle(-93, -6.4, 1.3); l.blot(-85.6, -8, 1.8, 170); l.hatch(-85.8, -13.4, -82, -10)
for i in ('C2', 'C3', 'C4', 'C5', 'D2', 'D3', 'D4', 'D5'):
    l = L[i]; west = i[0] == 'C'; b = l.solid[0]; l.wear(17); xs = (l.x[0] + .5, b[0] - .5) if west else (b[1] + .4, l.x[1] - .4)
    if west: l.stalls(xs[0], l.z[0] + 1.0, min(3, int((l.z[1] - l.z[0] - 2) / 2.9)), 2.9, 5.0, 'z'); l.tracks([(xs[1] - 1.5, l.z[0]), (xs[1] - 2, sum(l.z) / 2), (xs[1] - 1.6, l.z[1])], 110, times=3, spread=.4); l.puddle(xs[1] - 4, l.z[1] - 3, 1.0); l.patch(xs[1] - 5, l.z[0] + 5, xs[1] - 1.8, l.z[0] + 7, .8)
    l.blot(b[0] - 1 if west else b[1] + 1.2, b[2] + 3, 1.0, 180); l.crazed(l.r.uniform(*xs), l.r.uniform(*l.z), 1.2, 30)
l = L['D1']; l.wear(26); l.stalls(-54.6, -7.6, 5, 2.9, 4.4); l.blot(-50.6, 7.4, 1.2, 190); l.patch(-40.4, -8, -38.6, 11, .66); l.puddle(-39.6, 5.5, .8); l.tracks([(-39.6, 11), (-39.8, 0), (-44, -3.6), (-53, -3.6)], 100, times=3, spread=.2)
# --- town hall: setts, only dirt; cone yard: the council's machines
l = L['E1']; l.stalls(-81.4, -101.2, 5, 2.9, -5.0); l.blot(-58, -103, 1.6, 90); l.puddle(-77, -109, 1.0); l.patch(-54.6, -106, -52.8, -100.4, .6)
l = L['E2']; l.weedy = .2; l.lanes(3.6); l.wear(16); l.tracks([(-100, -100.4), (-101, -108), (-108, -114), (-108, -122)], 140, times=5, spread=.7); l.patch(-112, -124, -103, -118, .7); l.crazed(-94, -108, 2.4, 70); l.crazed(-105, -112, 2.2, 60); l.puddle(-98.5, -115, 1.6); l.blot(-108, -121, 2.2, 200)
# --- auctions: numbered rows, the way past the block, forklift marks
l = L['F1']; l.weedy = .07; l.wear(38); l.stalls(-163.8, -8, 5, 3.0, 5.0, 'z'); l.stalls(-101.2, -8, 5, 3.0, -5.0, 'z'); l.stalls(-150, 9.8, 5, 2.9, -4.8); l.stalls(-120.6, 9.8, 5, 2.9, -4.8)
l.tracks([(-132, 11), (-132, 3), (-126, -1), (-112, -2), (-106, -12), (-110, -24)], 120, times=6, spread=.7); l.tracks([(-132, 11), (-132.5, 2), (-140, -1.5), (-154, -3), (-157, -14), (-155, -40)], 115, times=6, spread=.7); bays(l, at('F1')[:4], (-132, 11), 70); l.patch(-134.6, 0, -129.4, 11, .7); l.patch(-165, -14.2, -100, -13.3, .62); l.patch(-108.6, 1, -103.2, 5.6, .86); l.patch(-159, 2, -154, 7.5, .78)
l.skid([(-128, -12.5), (-122, -13), (-117.5, -11), (-116.8, -6)]); l.skid([(-140, -15.6), (-133, -16), (-129, -14)]); [l.crazed(x, z, 1.9, 60) for x, z in ((-111, -7), (-143, 2.4), (-157, -20), (-104, -34))]; l.puddle(-109.5, -14.8, 2.0, .5); l.puddle(-146, -14.8, 1.5, .5); l.puddle(-161, 8.2, 1.2); [l.blot(x, -20.5, 1.3, 150) for x in (-146, -140, -120)]
# --- junkyard and cannery: oil-soaked slab
l = L['F2']; l.weedy = .16; l.wear(24, .025); l.tracks([(-124, 39), (-124, 46), (-120, 54), (-128, 60), (-138, 57), (-134, 47), (-126, 43)], 170, times=8, spread=.9); [l.blot(l.r.uniform(-149, -99), l.r.uniform(43, 75), l.r.uniform(.8, 2.2), 215) for _ in range(26)]; [l.puddle(*q) for q in ((-128, 53, 2.0), (-113, 58, 1.6), (-144, 70, 1.4), (-121, 42, 1.1))]
l = L['F3']; l.weedy = .2; l.wear(20); l.tracks([(-174, 39), (-174, 44), (-186, 45), (-198, 52), (-198, 74)], 100, times=4, spread=.6); l.patch(-196, 40, -186, 43.4, .7); [l.crazed(x, z, 2.2, 60) for x, z in ((-164, 43), (-190, 45), (-158, 64))]; l.puddle(-167, 45, 1.8, .5); l.puddle(-181, 41, 1.2); l.stalls(-171, 45.6, 4, 2.9, -5.0)
# --- lock-ups: ramps, one long joint
l = L['H1']; l.weedy = .12; l.wear(20); l.tracks([(8, -103.6), (0, -104.2), (-14, -104.0), (-28, -104.2), (-35, -103.8)], 115, times=5, spread=.4); [l.oil(x, z) for x, z in at('H1')]; l.patch(-36, -109.6, 8, -108.7, .62); l.patch(2, -121, 7.4, -112, .75); l.puddle(-31.5, -107.5, 1.4); l.puddle(3.6, -108.0, .9); l.blot(-17.2, -112.4, 1.2, 220); l.blot(-4.4, -112.2, 1.0, 200); l.crazed(-1, -102.6); l.crazed(-24, -102.4)
# --- Railside: body shop, engines, courier, pitches, storage, ice works
l = L['I2']; l.lanes(3.6); l.wear(24); l.stalls(-117.4, -193.4, 5, 2.9, 5.0); l.tracks([(-97, -194), (-97, -188), (-98, -184)], 150, times=4, spread=.25); l.tracks([(-104, -194), (-108, -190), (-114, -186), (-116, -170), (-114, -156)], 110, times=4, spread=.5); l.blot(-92, -186, 1.6, 200); l.blot(-110, -166, 2.4, 160); l.puddle(-103, -191, 1.5, .5); l.puddle(-115.5, -160, 1.4); l.patch(-103, -169, -96, -160, .8); l.crazed(-94, -191, 1.8)
l = L['I3']; l.lanes(3.6); l.wear(24); l.stalls(-85, -193.4, 4, 2.9, 5.0); l.tracks([(-66.5, -194), (-66.5, -188), (-67, -183)], 150, times=4, spread=.25); l.blot(-71, -188.4, 1.4, 215); l.blot(-61, -187, 1.6, 215); l.blot(-66.5, -186.5, 1.0, 215); l.patch(-73, -194, -72, -186, .6); l.patch(-84, -170, -77, -163, .72); l.puddle(-60.5, -191.4, 1.1); l.crazed(-77, -187.5, 1.7); l.crazed(-64, -164, 2.4)
l = L['I5']; l.lanes(3.7); l.wear(30); l.stalls(-50.3, -183.6, 8, 3.2, -5.6); l.tracks([(-30, -194), (-32, -191.4), (-44, -190.8), (-52.4, -188), (-52.4, -170), (-50, -160)], 125, times=6, spread=.35); l.hatch(-24.4, -188.4, -21, -182.6); l.patch(-54, -191.6, -20, -190.8, .6); l.patch(-41, -193.6, -36.4, -192, .85); l.puddle(-24, -191.8, 1.4, .5); l.puddle(-47, -160, 2.2); l.crazed(-51.6, -181, 1.6); l.crazed(-29, -186.8, 1.6)
l = L['I6']; bays(l, at('I6'), (0, -194), 0); [l.tracks([(x + 1.8, -194), (x + 1.6, -190), (x, -186)], 130, times=3, spread=.4) for x, _ in at('I6')[::2]]; [l.patch(a, -194, a + 4.6, -190.4, .7) for a in (-4.6, 11.4, 27.4, 42.4)]; l.puddle(3.2, -181.4, 1.2); l.puddle(33.6, -190.8, 1.4, .5); l.puddle(19.4, -178.6, .9); l.wear(60)
l = L['I7']; l.lanes(3.6); l.wear(40); l.weedy = .06
for z in (-190.4, -178, -166): l.tracks([(74, -194), (72, z - 1), (66, z), (58, z)], 110, times=3, spread=.4); l.tracks([(74, -194), (76, z - 1), (84, z), (107, z)], 110, times=3, spread=.4)
[l.oil(l.r.uniform(57, 107), z + l.r.uniform(-1, 1.5)) for z in (-190, -178, -166) for _ in range(8)]; l.patch(54, -178.6, 110, -177.8, .6); l.patch(96, -192.6, 102, -188.4, .82); l.patch(60, -167.4, 65, -164.6, .75); l.puddle(88, -178.8, 2.0, .4); l.puddle(62.5, -190.8, 1.3, .5); l.puddle(100, -165.4, 1.5, .5); l.arrow(72.4, -191.6, 0, 1); [l.crazed(x, z, 1.8, 50) for x, z in ((79, -190), (93, -167), (56.4, -172))]
l = L['I8']; l.weedy = .2; l.wear(18); l.tracks([(127, -194), (124, -189), (119, -182), (119, -158)], 95, times=3, spread=.5); [l.crazed(x, z, 2.2, 60) for x, z in ((130, -190.6), (150, -191), (157, -170))]; l.puddle(142, -190.6, 2.0, .45); l.puddle(118.6, -168, 1.2)
for l in L.values(): l.done()
A[..., 3] = np.maximum(A[..., 3], 5); f = os.path.join(TEX, 'lot_mask.webp'); Image.fromarray(A, 'RGBA').save(f, quality=90, alpha_quality=85, method=2, exact=True)
p = f + '.import'
if not os.path.exists(p): s = open(os.path.join(TEX, 'road_mask.webp.import'), encoding='utf8').read(); s = s[s.index('[params]'):]; open(p, 'w', encoding='utf8', newline='\n').write('[remap]\n\nimporter="texture"\ntype="CompressedTexture2D"\n\n[deps]\n\nsource_file="res://assets/town/textures/lot_mask.webp"\n\n' + s)
clear = np.array([s['at'] for s in P['spots']]); W_ = [w for w in WEEDS if np.hypot(*(clear - w[1:]).T).min() > 2.6 and not any(a - .3 < w[1] < b + .3 and c - .3 < w[2] < d + .3 for a, b, c, d in L[w[0]].solid)]; json.dump(W_, open(os.path.join(HERE, 'made_lots.json'), 'w')); print('lots ok', os.path.getsize(f) // 1024, 'KB,', len(W_), 'weeds in cracks')
if os.environ.get('SCRATCH'): v = A[..., :3].astype(float); g = 190 - .55 * v[..., 0] - .7 * A[..., 3]; g = g * np.clip(v[..., 1] / 90, .1, 1); g = np.where(v[..., 2] > 127, 235, g); g = np.where(A[..., 3] > 236, 40, g); Image.fromarray(np.clip(g, 0, 255).astype('u1')).resize((LM.W // 2, LM.H // 2), Image.LANCZOS).save(os.path.join(os.environ['SCRATCH'], 'lot_mask_view.png'))
