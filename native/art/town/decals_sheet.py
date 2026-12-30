"""Marks that have a cause: rain runs, rust runs, damp, oil, cracks, tire marks, moss, torn posters. rect(name) gives the place on the sheet; running this file paints it.
   python decals_sheet.py [preview dir]"""
import math, os, sys
N = 2048
# name: (x, y, w, h) in pixels, meters wide
R = {'runs': (0, 0, 1024, 512, 4.0), 'runs_b': (1024, 0, 1024, 512, 4.0), 'rust_a': (0, 512, 256, 512, .5), 'rust_b': (256, 512, 256, 512, .5), 'rust_c': (512, 512, 256, 512, .5), 'damp': (768, 512, 768, 512, 3.0), 'moss': (1536, 512, 512, 256, 2.0), 'grime': (1536, 768, 512, 256, 2.0),
     'oil_a': (0, 1024, 384, 384, 1.2), 'oil_b': (384, 1024, 384, 384, 1.2), 'oil_c': (768, 1024, 384, 384, .8), 'crack_a': (1152, 1024, 448, 448, 2.4), 'crack_b': (1600, 1024, 448, 448, 2.4), 'tires': (0, 1408, 384, 640, 1.8), 'ghost': (384, 1408, 384, 256, 1.6), 'soot': (384, 1664, 384, 384, 1.2), 'tags': (768, 1408, 384, 256, 1.6), 'torn': (768, 1664, 384, 384, .9), 'mud': (1152, 1472, 448, 576, 2.4), 'leaves': (1600, 1472, 448, 576, 2.0)}
def rect(n): x, y, w, h, m = R[n]; e = 2; return (x + e) / N, 1 - (y + h - e) / N, (x + w - e) / N, 1 - (y + e) / N, w / h, m
def paint(preview=None):
    import numpy as np
    from PIL import Image, ImageDraw, ImageFilter
    g = np.random.default_rng(11); out = np.zeros((N, N, 4)); out[..., :3] = .1
    def noise(w, h, sx, sy=None, k=4):
        sy = sy or sx; a = np.zeros((h, w)); t = 0
        for i in range(k): qx, qy = max(1.5, sx / 2 ** i), max(1.5, sy / 2 ** i); a += np.asarray(Image.fromarray((g.random((int(h / qy) + 3, int(w / qx) + 3)) * 255).astype('uint8')).resize((w, h), Image.BICUBIC)) / 255 * .55 ** i; t += .55 ** i
        return a / t
    st = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
    def put(n, c, a):
        x, y, w, h, _ = R[n]; yy, xx = np.mgrid[0:h, 0:w]; e = np.minimum(np.minimum(xx, w - 1 - xx), np.minimum(yy, h - 1 - yy)); a = a * np.clip(e / 6, 0, 1); out[y:y + h, x:x + w, :3] = np.clip(c, 0, 1); out[y:y + h, x:x + w, 3] = np.clip(a, 0, 1)
    col = lambda c, h, w: np.broadcast_to(np.array(c, float), (h, w, 3)).copy()
    for n, s in (('runs', 26), ('runs_b', 44)):
        x, y, w, h, _ = R[n]; yy = np.mgrid[0:h, 0:w][0] / h; k = noise(w, h, s, 900, 4); L = noise(w, 1, 60, 1, 3); a = st(.46, .72, k) * st(1.0, .1, yy / (.35 + .9 * np.clip(L * 1.6 - .3, 0, 1))) ** 1.2 * .55; put(n, col((.085, .08, .07), h, w), a * (.6 + .5 * noise(w, h, 8)))
    for i, n in enumerate(('rust_a', 'rust_b', 'rust_c')):
        x, y, w, h, _ = R[n]; Y, X = np.mgrid[0:h, 0:w]; a = np.zeros((h, w)); c = col((.36, .16, .07), h, w)
        for q in range((1, 3, 5)[i]): cx = w * (.5 if i == 0 else g.uniform(.2, .8)); l = h * g.uniform(.5, .95); wd = w * g.uniform(.03, .07); dx = cx + 6 * np.sin(Y / 60 + q); f = np.clip(Y / l, 0, 1); a = np.maximum(a, np.exp(-((X - dx) / (wd * (1 + 1.6 * f))) ** 2) * (1 - f) ** 1.1 * (.65 + .5 * noise(w, h, 8, 80)))
        a = np.maximum(a, np.exp(-((X - w / 2) ** 2 + (Y - 18) ** 2) / 500.) * (i == 0)); c *= (.7 + .6 * noise(w, h, 20))[..., None]; put(n, c, a * .85)
    x, y, w, h, _ = R['damp']; yy = np.mgrid[0:h, 0:w][0] / h; e = .55 + .5 * (noise(w, 1, 160, 1) - .5) + .25 * (noise(w, h, 60) - .5); a = st(e - .12, e + .04, yy); put('damp', col((.10, .10, .085), h, w), a * .55 + .35 * np.exp(-((yy - e) / .02) ** 2))
    x, y, w, h, _ = R['moss']; yy = np.mgrid[0:h, 0:w][0] / h; k = noise(w, h, 40, k=5) + .7 * (yy - .7); c = col((.17, .21, .08), h, w) * (.55 + .9 * noise(w, h, 6, k=2))[..., None]; put('moss', c, st(.42, .60, k))
    x, y, w, h, _ = R['grime']; yy = np.mgrid[0:h, 0:w][0] / h; put('grime', col((.09, .08, .065), h, w), st(.25, 1.0, yy + .5 * (noise(w, h, 60) - .5)) * .7)
    for n, k0 in (('oil_a', .0), ('oil_b', .1), ('oil_c', .2)):
        x, y, w, h, _ = R[n]; Y, X = np.mgrid[0:h, 0:w]; r = np.hypot(X / w - .5, Y / h - .5) * 2; k = r + .7 * (noise(w, h, 90) - .5) + .2 * (noise(w, h, 14) - .5); a = st(.72, .30, k) * .75 + .2 * st(.9, .6, k)
        for q in range(26): cx, cy, rr = g.uniform(.08, .92) * w, g.uniform(.08, .92) * h, g.uniform(1, 7) ** 1.1; a = np.maximum(a, .7 * st(rr + 1.5, rr - 1, np.hypot(X - cx, Y - cy)))
        put(n, col((.028, .026, .024), h, w), a)
    for n in ('crack_a', 'crack_b'):
        x, y, w, h, _ = R[n]; im = Image.new('L', (w * 2, h * 2)); d = ImageDraw.Draw(im)
        def walk(px, py, a, l, t):
            while l > 0 and 0 < px < w * 2 and 0 < py < h * 2:
                q = g.uniform(8, 22); a += g.normal(0, .38); nx, ny = px + math.cos(a) * q, py + math.sin(a) * q; d.line((px, py, nx, ny), fill=255, width=max(1, int(t))); px, py = nx, ny; l -= q; t *= .985
                if g.random() < .10 and t > 1.6: walk(px, py, a + g.choice([-1, 1]) * g.uniform(.6, 1.3), l * .5, t * .7)
        for q in range(2): walk(20, h * g.uniform(.6, 1.4), g.uniform(-.3, .3), w * 2.2, 6)
        a = np.asarray(im.resize((w, h), Image.LANCZOS)) / 255; b = np.asarray(im.resize((w, h)).filter(ImageFilter.GaussianBlur(5))) / 255; put(n, col((.03, .03, .028), h, w), np.maximum(a * .9, b * .5))
    x, y, w, h, _ = R['tires']; Y, X = np.mgrid[0:h, 0:w]; a = np.zeros((h, w))
    for cx in (.18, .82): q = (X / w - cx) / .085; tr = (.55 + .45 * (np.sin(q * 9) > -.2)) * (np.abs(q) < 1) * st(1, .8, np.abs(q)); a = np.maximum(a, tr * st(.30, .62, noise(w, h, 30, 260)))
    put('tires', col((.05, .048, .045), h, w), a * .6 * st(0, .25, Y / h) * st(1, .75, Y / h))
    x, y, w, h, _ = R['ghost']; Y, X = np.mgrid[0:h, 0:w]; e = np.minimum(np.minimum(X - 30, w - 30 - X), np.minimum(Y - 30, h - 30 - Y)); put('ghost', col((.62, .58, .50), h, w), st(-2, 3, e) * .45 * (.5 + .6 * noise(w, h, 30)))
    x, y, w, h, _ = R['soot']; Y, X = np.mgrid[0:h, 0:w]; q = Y / h; a = np.exp(-((X / w - .5) / (.10 + .30 * (1 - q))) ** 2) * q ** .8 * (.6 + .6 * noise(w, h, 40)); put('soot', col((.03, .03, .03), h, w), a * .85)
    x, y, w, h, _ = R['tags']; im = Image.new('L', (w * 2, h * 2)); d = ImageDraw.Draw(im); P_ = [(.1 + .8 * i / 11 + .03 * math.sin(i * 2.3), .5 + .33 * math.sin(i * 2.6)) for i in range(12)]; Q_ = [(sum(P_[j][k] * c for j, c in zip((i, i + 1, i + 2, i + 3), ((1 - t) ** 3 / 6, (3 * t ** 3 - 6 * t * t + 4) / 6, (-3 * t ** 3 + 3 * t * t + 3 * t + 1) / 6, t ** 3 / 6))) for k in (0, 1)) for i in range(9) for t in np.linspace(0, 1, 12)]; d.line([(a * w * 2, b * h * 2) for a, b in Q_], fill=255, width=22, joint='curve'); d.line((w * .3, h * 1.7, w * 1.7, h * 1.55), fill=255, width=12); a = np.asarray(im.resize((w, h), Image.LANCZOS).filter(ImageFilter.GaussianBlur(1.2))) / 255; put('tags', col((.13, .22, .32), h, w), a * .8)
    x, y, w, h, _ = R['torn']; k = noise(w, h, 110, k=5); c = col((.74, .70, .60), h, w) * (.8 + .3 * noise(w, h, 9))[..., None]; m2 = st(.5, .52, noise(w, h, 80, k=4)); c = c * (1 - m2[..., None]) + np.array([.55, .27, .20]) * m2[..., None] * (.8 + .3 * noise(w, h, 12))[..., None]; put('torn', c, st(.44, .46, k))
    x, y, w, h, _ = R['mud']; k = noise(w, h, 120, 160, 5); put('mud', col((.21, .17, .12), h, w) * (.75 + .5 * noise(w, h, 10))[..., None], st(.45, .65, k) * .8)
    x, y, w, h, _ = R['leaves']; im = Image.new('RGBA', (w * 2, h * 2)); 
    for i in range(420):
        cx, cy = min(max(g.normal(.5, .2), .04), .96) * w * 2, g.uniform(.03, .97) * h * 2; l = g.uniform(14, 34); a = g.uniform(0, 6.28); t = Image.new('RGBA', (80, 80)); c = [(122, 84, 44), (150, 112, 54), (96, 62, 38), (110, 104, 58), (140, 74, 42)][g.integers(5)]; dd = ImageDraw.Draw(t); dd.ellipse((40 - l, 40 - l * .42, 40 + l, 40 + l * .42), fill=c + (255,)); dd.line((40 - l, 40, 40 + l, 40), fill=tuple(int(q * .7) for q in c) + (255,), width=2); t = t.rotate(math.degrees(a), Image.BICUBIC); im.alpha_composite(t, (int(min(max(cx - 40, 0), w * 2 - 80)), int(min(max(cy - 40, 0), h * 2 - 80))))
    q = np.asarray(im.resize((w, h), Image.LANCZOS)) / 255.; put('leaves', q[..., :3], q[..., 3])
    T = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'assets', 'town', 'textures', 'decals.png')); im = Image.fromarray((out * 255 + .5).astype('uint8'), 'RGBA'); im.save(T); print('decals ok')
    if preview: b = Image.new('RGBA', (N, N), (165, 160, 150, 255)); b.alpha_composite(im); b.convert('RGB').resize((1200, 1200), Image.LANCZOS).save(os.path.join(preview, 'decals_view.png'))
if __name__ == '__main__': paint(sys.argv[1] if len(sys.argv) > 1 else None)
