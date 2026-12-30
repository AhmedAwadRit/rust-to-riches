"""Paints the road mask: patches with a reason, cracks, sealed seams, paint, oil.   python paint_roads.py
See roadmap.py for the layout. Everything is drawn in road meters: q along, l across (right positive)."""
import os, math, random, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from scipy.ndimage import distance_transform_edt as edt, gaussian_filter
from plan import *
import roadmap as RM
Image.MAX_IMAGE_PIXELS = None; K = 2  # supersampling for distance fields
OUT = os.path.normpath(os.path.join(HERE, '..', '..', 'assets', 'town', 'textures', 'road_mask.webp')); ap = os.path.dirname(OUT)
A = np.zeros((RM.H, RM.W, 4), 'u1'); A[..., 1] = 255
class Strip:
    def __init__(s, seg):
        s.road, s.a, s.b, s.row, s.c, *_ = seg; s.r = ROADS[s.road]; s.h = float(s.r.half(np.array((s.a + s.b) / 2))); s.w = int((s.b - s.a) / RM.PX) + 80
        n = (s.w * K, RM.ROW * K); s.crack, s.paint = Image.new('L', n), Image.new('L', n); m = (s.w, RM.ROW); s.patch, s.dirt = Image.new('L', m), Image.new('L', m); s.dc, s.dp, s.dr, s.dd = (ImageDraw.Draw(i) for i in (s.crack, s.paint, s.patch, s.dirt)); s.rng = random.Random(hash((s.row, s.c)) & 0xffff)
    def px(s, q, l, k=1): return ((40 + (q - s.a) / RM.PX) * k, (RM.ROW / 2 + l / RM.PX) * k)
    def rect(s, d, q0, l0, q1, l1, v=255, k=1): (x0, y0), (x1, y1) = s.px(q0, l0, k), s.px(q1, l1, k); d.rectangle([min(x0, x1), min(y0, y1), max(x0, x1), max(y0, y1)], fill=v)
    def line(s, pts, w=.02): s.dc.line([s.px(q, l, K) for q, l in pts], fill=255, width=max(1, int(w / RM.PX * K)))
    def mark(s, q0, l0, q1, l1): s.rect(s.dp, q0, l0, q1, l1, 255, K)
    def new(s, q0, l0, q1, l1, tone=.7, seal=True):
        r = s.rng; j = lambda: r.uniform(-.04, .04); P = [(q0 + j(), l0 + j()), (q1 + j(), l0 + j()), (q1 + j(), l1 + j()), (q0 + j(), l1 + j())]; s.dr.polygon([s.px(q, l) for q, l in P], fill=int(255 * tone))
        if seal: s.line(P + [P[0]], .03)
    def crack_to(s, q, l, dq, dl, n=9, wob=.12, w=.015, branch=.25):
        r = s.rng; P = [(q, l)]
        for _ in range(n): q += dq / n + r.gauss(0, wob * .3); l += dl / n + r.gauss(0, wob * .3); P.append((q, l))
        s.line(P, w)
        for p in P[1:-1]:
            if r.random() < branch: s.crack_to(*p, r.uniform(-.6, .6), r.uniform(-.6, .6), 4, .1, .015, 0)
    def dash(s, l, on, off, w=.11, q0=None, q1=None):
        q = s.a if q0 is None else q0; q1 = s.b if q1 is None else q1; q = math.ceil(q / (on + off)) * (on + off)
        while q < q1: s.mark(q, l - w / 2, min(q + on, q1), l + w / 2); q += on + off
    def blot(s, q, l, rq, rl, v=200):
        for _ in range(7): a, b = s.rng.gauss(0, rq * .35), s.rng.gauss(0, rl * .35); k = s.rng.uniform(.35, .9); (x0, y0), (x1, y1) = s.px(q + a - rq * k, l + b - rl * k), s.px(q + a + rq * k, l + b + rl * k); s.dd.ellipse([x0, y0, x1, y1], fill=int(v * s.rng.uniform(.4, 1)))
    def skid(s, q0, q1, l, w=.17):
        for sg in (-.72, .72): s.dd.line([s.px(q0, l + sg), s.px((q0 + q1) / 2, l + sg + .02), s.px(q1, l + sg + s.rng.uniform(-.1, .1))], fill=230, width=int(w / RM.PX))
    def text(s, t, q, l, size, turn):
        f = ImageFont.truetype(os.path.join(ROOT, 'assets', 'ui', 'fonts', 'BarlowCondensed-SemiBold.ttf'), 160); x0, y0, x1, y1 = f.getbbox(t); im = Image.new('L', (x1 - x0 + 8, y1 - y0 + 8)); ImageDraw.Draw(im).text((4 - x0, 4 - y0), t, font=f, fill=255); w = size[0]; h = size[1]; im = im.resize((int(w / RM.PX * K), int(h / RM.PX * K))).rotate(turn, expand=True); x, y = s.px(q, l, K); s.paint.paste(255, (int(x - im.width / 2), int(y - im.height / 2)), im)
    def wear(s, density=1.0, lo=None, hi=None):
        """Cracks every road of this age has: across the lanes from frost, along the seam between the two lanes, crumbling at the gutter."""
        r = s.rng; q = lo if lo is not None else s.a; hi = s.b if hi is None else hi
        while q < hi:
            q += r.uniform(3, 11) / density; k = r.random()
            if q >= hi: break
            if k < .5: a = r.choice([-1, 1]); s.crack_to(q, a * s.h, r.uniform(-1, 1), -a * s.h * r.uniform(.6, 1.9), 14, .2)
            elif k < .8: s.crack_to(q, r.uniform(-.1, .1) + r.choice([0, 1.25, -1.25, 2.7, -2.7]), r.uniform(3, 8), r.uniform(-.3, .3), 16, .12, .015, .15)
            else:
                a = r.choice([-1, 1]); c = a * (s.h - r.uniform(.5, 1.3))
                for _ in range(22): s.crack_to(q + r.gauss(0, .8), c + r.gauss(0, .28), r.uniform(-.5, .5), r.uniform(-.5, .5), 3, .1, .012, 0)
                s.blot(q, c, .9, .4, 70)
    def done(s):
        n = lambda im: np.asarray(im) > 127; D = lambda im: edt(~n(im)) * RM.PX / K; c = np.clip(D(s.crack) / .20, 0, 1); p = np.asarray(s.paint) > 127; sd = np.clip(.5 + (edt(p) - edt(~p)) * RM.PX / K / .24, 0, 1)
        dn = lambda a: a.reshape(RM.ROW, K, s.w, K).mean((1, 3)); R = [np.asarray(s.patch), dn(c) * 255, dn(sd) * 255, gaussian_filter(np.asarray(s.dirt, float), 2.2)]; y = s.row * RM.ROW; x = s.c - 40; x1 = min(x + s.w, RM.W)
        for i, a in enumerate(R): A[y:y + RM.ROW, x:x1, i] = np.clip(a, 0, 255)[:, :x1 - x]
S = {(g[0], g[1]): Strip(g) for g in RM.SEG}
def on(road):  return [s for s in S.values() if s.road == road]
for s in on('harbor_road'):
    X = lambda x: x + 225  # world x to q
    nx = [(60, 165)]; s.dash(0, 3, 4.5, .11, None, None)
    s.wear(1.0, s.a, min(s.b, X(58)) if s.a > 0 else None); 
    if s.b > X(170): s.wear(.9, X(167), s.b)
    s.line([(q, .02 + .02 * math.sin(q * .7)) for q in np.arange(s.a, min(s.b, X(60)), 1.0)], .02) if True else None  # seam between the two lanes
    r = s.rng
    if s.a == 225:
        s.rect(s.dr, X(60), -5.5, X(165), 5.5, 255); s.line([(X(60), -4), (X(60), 4)], .04); s.line([(X(165), -4), (X(165), 4)], .04)
        # water main under the north lane, dug up twice; branch to the garage; gas to Rico; storm drain across at the Steps
        s.new(X(4), -3.15, X(29.5), -2.35, .62); s.new(X(9.6), -4.0, X(10.5), -3.15, .55); s.new(X(20), -3.4, X(23.8), -2.1, .85); s.new(X(14.6), .3, X(15.4), 4.0, .58); s.new(X(36.8), -4.0, X(38), 4.0, .7); s.new(X(47), 1.0, X(52), 3.7, .6); s.new(X(1), 1.6, X(3.4), 3.5, .9)
        for q in np.arange(X(40.5) - 1.75, X(40.5) + 1.8, .5) if False else []: pass
        for l in np.arange(-3.6, 3.7, .9): s.mark(X(43.2), l - .225, X(46.2), l + .225)  # zebra beside the Steps
        s.mark(X(42.4), 0.1, X(42.7), 3.9); s.mark(X(46.7), -3.9, X(47.0), -.1)
        s.blot(X(0), -2.2, 2.6, 1.2, 190); s.blot(X(-3 + 225 - 225), -3.4, 3, .5, 150); s.blot(X(6), -1.8, 1.0, .5, 220); s.blot(X(8), 3.3, 2, .5, 120); s.skid(X(20), X(27), 1.9); s.skid(X(112), X(121), -1.95)
        for q in (X(1.5), X(3.1)): s.dd.line([s.px(q, -4.2), s.px(q + 1.4, -2.6), s.px(q + 4.6, -1.7)], fill=120, width=5)  # tires turning out of the yard
    else:
        s.new(X(-58), -3.9, X(-40), -3.0, .6); s.new(X(-31), -4, X(-29.9), 4, .7); s.new(X(-18.5), .6, X(-14.2), 2.9, .8); s.new(X(-9.5), -3.2, X(0) - .2, -2.35, .62); s.new(X(-12), 2.2, X(-7.5), 3.6, .55); s.new(X(-100), 1, X(-82), 1.9, .6); s.new(X(-146), -3.6, X(-139), -1.4, .8); s.new(X(-172), 0, X(-160), 3.8, .65); s.new(X(-206), -4, X(-203), 4, .75)
        for x0 in (-55, ):
            for l in np.arange(-3.6, 3.7, .9): s.mark(X(x0), l - .225, X(x0 + 3), l + .225)
        s.mark(X(-51.6), -3.9, X(-51.3), -.1); s.mark(X(-55.7), .1, X(-55.4), 3.9); s.blot(X(-22), 2.5, 2, 1, 150); s.blot(X(-6), -2.4, 3, 1.2, 170); s.skid(X(-70), X(-77), -1.9); s.blot(X(-132), -3.2, 5, .8, 130)
        s.text('BUS', X(-24), -3.05, (3.2, 1.1), 180) if False else None
for s in on('market_street'):
    pk = -s.h + 2.2; s.mark(8.5, pk - .05, 100, pk + .05)
    for q in np.arange(11, 101, 5.6): s.mark(q - .05, -s.h + .1, q + .05, pk)
    s.dash((pk + s.h) / 2, 2, 4, .10, 10, 100); s.mark(5.0, (pk + s.h) / 2 + .1, 5.35, s.h - .1) if False else s.mark(5.2, -1.0 + .1 - 3.0, 5.55, .95)  # give way to Harbor Road (left lane comes down the hill)
    s.mark(106.9, 1.1, 107.2, 4.0); s.wear(.5, 10, 104); s.new(30, -1.4, 58, -.6, .6); s.new(57, -.8, 58.1, 4.1, .7); s.new(76, 1.2, 80, 3.6, .8)
    for q in (22, 45, 68, 88): s.blot(q, -3, 1.6, .7, 120)
for s in on('caulkers_row'):
    pk = -s.h + 2.0; X = lambda x: x + 104
    for i, x in enumerate([14, 22.8, 36, 44, 57, 66, 74, 87, 96, 109, 118, 131]): 
        q = X(x); 
        if s.a < q < s.b: s.new(q - .3, -s.h if i % 2 else -1.0, q + .3, .9 if i % 2 else s.h, .55 + .3 * s.rng.random())
    s.new(max(s.a, 45) + 1, .55, min(s.b, 262) - 1, 1.15, .6); s.wear(1.1)
    for q in np.arange(s.a + 3, s.b - 6, 6.0):
        if 48 < q < 254 and not any(abs(q - d[2]) < d[3] + 1 for d in []): s.mark(q - .04, -s.h + .25, q + .04, pk + .05)
    for q in np.arange(s.a + 6, s.b, 17): s.blot(q + s.rng.uniform(-3, 3), -s.h + 1.1, .9, .5, 200)
    if s.b > 270: s.mark(265.4, .1, 265.75, 3.3)
    else: s.mark(48.2, -3.3, 48.5, -.1) if False else None
for s in on('railside'):
    s.dash(0, 3, 6, .11); s.wear(1.3); X = lambda x: x + 150
    for x0, x1, l0, l1, t in [(-120, -112, .4, 3.7, .7), (-78, -52, 1.5, 2.6, .6), (-30, -22, -3.8, -.4, .8), (12, 17, .3, 3.9, .65), (58, 74, -2.9, -1.8, .6), (96, 104, -3.9, 3.9, .7), (128, 133, .5, 3.4, .85)]:
        if s.a <= X(x0) and X(x1) <= s.b: s.new(X(x0), l0, X(x1), l1, t)
    if s.b > 300: 
        s.mark(X(158), .1, X(158.5), 3.9)
        for a, b in ((124, 141), (133, 152), (138, 156), (129, 144)): s.skid(X(a), X(b), 1.9 + s.rng.uniform(-.25, .25), .19)
        s.text('STOP', X(151), 1.95, (2.6, 2.4), 90)
    for q in range(int(s.a) + 5, int(s.b), 23): s.blot(q, s.rng.choice([1.9, -1.9]), 1.8, .4, 130)
for s in on('ropewalk_bends'):
    for sg in (-1, 1): s.mark(max(s.a, 12), sg * (s.h - .32) - .05, min(s.b, 284), sg * (s.h - .32) + .05)
    s.dash(0, 2, 2, .11, max(s.a, 6), min(s.b, 283)); s.wear(1.2)
    for q, l in ((40, 1.8), (86, 1.7), (140, 1.9), (182, -1.9), (244, 1.7)):
        if s.a < q - 5 and q + 5 < s.b: s.new(q - 5, l - 1.2, q + 4, l + 1.2, .75)
        if s.a < q < s.b: s.skid(q - 7, q, l - .4)
    if s.b > 290: s.mark(284.2, -3.2 if False else .1, 284.55, 3.2)
for s in on('customs_hill'):
    for q in np.arange(5, 214, 5.0): s.line([(q, -s.h), (q, s.h)], .02)
    s.line([(4, 0), (213, 0)], .025); s.wear(.45); s.dash(-.12, 2, 4, .10, 8, 205); s.mark(5.2, -3.3, 5.55, -.1); s.mark(208, .1, 208.4, 3.3)
    for q in (60, 95, 128): s.blot(q, -1.8, 5, .35, 110)
    for a, b in ((14, 24), (18, 27)): s.skid(a, b, -1.75)
    s.new(66, .4, 71, 3.2, .7); s.new(150, -3.2, 155, -.3, .6)
for s in on('slip_lane'):
    for q in range(5, 116, 5): s.line([(q, -s.h), (q, s.h)], .035)
    s.line([(1, 0), (115, 0)], .03)
    r = s.rng
    for q in range(0, 115, 5):
        for _ in range(r.choice([0, 1, 1, 2])): sg = r.choice([-1, 1]); s.crack_to(q + r.choice([.05, 4.95]), sg * r.uniform(.6, 2.6), r.uniform(-2, 2), sg * r.uniform(.4, 1.6), 9, .12, .02)
    for h in HOLES:
        q, l = s.r.project(np.array([h['at']], float)); q, l = float(q[0]), float(l[0]); w = h['width'] / 2; s.blot(q, l, w * 1.2, w * 1.2, 230)
        for k in range(7): a = k * .9 + q; s.crack_to(q + w * math.cos(a), l + w * math.sin(a), w * 1.6 * math.cos(a), w * 1.6 * math.sin(a), 5, .1, .018, .1)
    s.new(20, .1, 25, 2.9, .5)
for s in on('farm_track'):
    for l in (-.8, .8): s.dd.line([s.px(0, l), s.px(20, l)], fill=150, width=14)
for s in S.values(): s.done()
A[..., 3] = np.maximum(A[..., 3], 6)
Image.fromarray(A, 'RGBA').save(OUT, quality=92, alpha_quality=85, method=2, exact=True); p = OUT + '.import'
if not os.path.exists(p): open(p, 'w', newline='\n').write('[remap]\n\nimporter="texture"\ntype="CompressedTexture2D"\n\n[deps]\n\nsource_file="res://assets/town/textures/road_mask.webp"\n\n[params]\n\ncompress/mode=2\ncompress/high_quality=true\ncompress/normal_map=2\nmipmaps/generate=true\ndetect_3d/compress_to=0\nroughness/mode=1\n')
Image.fromarray(np.dstack([A[..., 0], A[..., 1], A[..., 2]]), 'RGB').resize((2048, 1024)).save(os.path.join(os.environ.get('SCRATCH', '.'), 'road_mask_view.png')); print('ok')
