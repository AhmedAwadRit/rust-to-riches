"""Draws everything printed in the garage into one atlas: posters, calendar, notices, labels, dials.  Original artwork, invented brands.
Fonts (OFL): Bowlby One, Sofia Sans Semi Condensed, DejaVu.   python make_prints.py"""
import os, json, math, random, calendar
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.normpath(HERE + '/../../..'); OUT = os.path.normpath(HERE + '/../../assets/garage'); os.makedirs(OUT, exist_ok=True)
FB = ROOT + '/node_modules/@fontsource/bowlby-one/files/bowlby-one-latin-400-normal.woff2'; FS = ROOT + '/node_modules/@fontsource-variable/sofia-sans-semi-condensed/files/sofia-sans-semi-condensed-latin-wght-normal.woff2'
import matplotlib; DJ = matplotlib.get_data_path() + '/fonts/ttf/'
W, H = 4096, 2048; A = Image.new('RGB', (W, H), (128, 124, 112)); REG = {}; R = random.Random(5); cur = [0, 0, 0]
def f(s, w=700): x = ImageFont.truetype(FS, s); x.set_variation_by_axes([w]); return x
def bow(s): return ImageFont.truetype(FB, s)
def mono(s, b=False): return ImageFont.truetype(DJ + ('DejaVuSansMono-Bold.ttf' if b else 'DejaVuSansMono.ttf'), s)
def serif(s, b=True): return ImageFont.truetype(DJ + ('DejaVuSerif-Bold.ttf' if b else 'DejaVuSerif-Italic.ttf'), s)
SHELF = []; QUEUE = []
def put(name, im):
    QUEUE.append((name, im))
def pack(name, im):
    w, h = im.size
    for s in SHELF:
        if h <= s[1] and h > s[1] * .55 and s[2] + w + 4 <= W: x, y = s[2], s[0]; s[2] += w + 4; break
    else:
        y = SHELF[-1][0] + SHELF[-1][1] + 4 if SHELF else 0; assert y + h <= H, (name, 'atlas full', y); SHELF.append([y, h, w + 4]); x = 0
    A.paste(im, (x, y)); REG[name] = [x, y, w, h, W, H]
def page(w, h, c): im = Image.new('RGB', (w, h), c); return im, ImageDraw.Draw(im)
def ct(d, cx, y, s, font, fill, **k): b = d.textbbox((0, 0), s, font=font); d.text((cx - (b[2] + b[0]) / 2, y), s, font=font, fill=fill, **k); return b[3]
def fit(d, s, font, size, w, **k):
    while size > 6 and d.textlength(s, font=font(size)) > w: size -= 2
    return font(size)
def age(im, amt=.5, fold=True, stain=True, seed=1):
    """sun, folds, a stain: paper that has hung there for years"""
    r = np.random.default_rng(seed); a = np.asarray(im, np.float32) / 255; h, w = a.shape[:2]; n = np.asarray(Image.fromarray((r.random((h // 24 + 2, w // 24 + 2)) * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC), np.float32) / 255
    l = a.mean(-1, keepdims=True); a = a * (1 - .28 * amt) + l * .28 * amt; a = a * (1 - .10 * amt) + np.array([.93, .86, .68]) * .13 * amt; a *= (1 - amt * .16 * n)[..., None]
    y, x = np.mgrid[0:h, 0:w]; e = np.minimum(np.minimum(x, w - x), np.minimum(y, h - y)); a *= (1 - amt * .22 * np.exp(-e / 14.))[..., None]
    if fold:
        for q, s in ((x - w / 2, 1), (y - h / 2, 1), (y - h / 4, .6), (y - 3 * h / 4, .6)): a += (amt * .10 * s * (np.exp(-(q - 1.5) ** 2 / 2) - np.exp(-(q + 1.5) ** 2 / 2)))[..., None]
    if stain: cx, cy, rr = r.uniform(.2, .8) * w, r.uniform(.5, .9) * h, r.uniform(.05, .1) * h; q = np.hypot(x - cx, y - cy) + n * 9; a *= (1 - amt * .16 * np.exp(-((q - rr) / 4) ** 2) - amt * .04 * (q < rr))[..., None]
    return Image.fromarray((a.clip(0, 1) * 255).astype(np.uint8))
def grad(w, h, stops):
    a = np.zeros((h, 1, 3), np.float32); ys = np.linspace(0, 1, h)
    for c in range(3): a[:, 0, c] = np.interp(ys, [s[0] for s in stops], [s[1][c] for s in stops])
    return Image.fromarray(np.repeat(a, w, 1).astype(np.uint8))

# --- posters, about 0.6 x 0.85 m
def poster_boat():
    w, h = 600, 850; im = grad(w, h, [(0, (232, 178, 96)), (.42, (236, 206, 146)), (.55, (196, 196, 172)), (.56, (42, 92, 100)), (1, (18, 48, 58))]); d = ImageDraw.Draw(im)
    d.ellipse((370, 190, 520, 340), fill=(240, 226, 184))
    for i in range(16): y = 480 + i * i * 1.15; [d.line((x, y, x + R.randint(20, 90), y), fill=(232, 206, 150) if abs(x - 420) < 90 + i * 6 else (74, 128, 132), width=2 + i // 5) for x in range(R.randint(-60, 0), w, R.randint(70, 150))]
    hull = [(70, 455), (120, 540), (400, 552), (505, 420), (330, 462)]; d.polygon(hull, fill=(190, 66, 50)); d.polygon([(74, 455), (330, 462), (505, 420), (497, 436), (332, 480), (82, 474)], fill=(238, 228, 204)); d.polygon([(180, 458), (190, 386), (300, 384), (306, 461)], fill=(238, 228, 204)); d.rectangle((204, 402, 236, 430), fill=(42, 72, 82)); d.rectangle((250, 402, 284, 430), fill=(42, 72, 82))
    d.line((330, 460, 330, 220), fill=(52, 44, 40), width=8); d.line((330, 240, 480, 420), fill=(52, 44, 40), width=3); d.line((330, 230, 90, 455), fill=(52, 44, 40), width=3)
    d.rectangle((0, 640, w, h), fill=(24, 40, 46)); ct(d, w / 2, 652, 'CAREEN', bow(104), (240, 226, 190)); ct(d, w / 2, 778, 'WHERE BOATS COME TO GET BETTER', f(34, 800), (226, 150, 72)); return age(im, .95, seed=3)
def poster_oil():
    w, h = 560, 800; im, d = page(w, h, (226, 214, 180)); [d.polygon([(w / 2, 390), (w / 2 + 900 * math.cos(a), 390 + 900 * math.sin(a)), (w / 2 + 900 * math.cos(a + .13), 390 + 900 * math.sin(a + .13))], fill=(214, 92, 44)) for a in [i * TAU / 24 for i in range(24)]]
    d.rounded_rectangle((165, 205, 395, 610), 18, fill=(28, 60, 66)); d.rounded_rectangle((180, 220, 380, 595), 12, outline=(226, 214, 180), width=5); d.ellipse((165, 180, 395, 232), fill=(150, 156, 152)); d.ellipse((180, 186, 380, 224), fill=(108, 116, 114))
    d.polygon([(280, 285), (232, 375), (236, 410), (280, 436), (324, 410), (328, 375)], fill=(236, 170, 60)); ct(d, 280, 455, 'KORVO', bow(50), (240, 230, 200)); ct(d, 280, 525, '20W-50', f(44, 900), (236, 170, 60)); d.rectangle((0, 0, w, 135), fill=(28, 60, 66)); ct(d, w / 2, 10, 'OLD ENGINES', bow(58), (240, 230, 200)); ct(d, w / 2, 78, 'NEED THICK FRIENDS', f(46, 900), (236, 170, 60)); d.rectangle((0, 690, w, h), fill=(28, 60, 66)); ct(d, w / 2, 700, 'KORVO MOTOR OIL', f(58, 900), (240, 230, 200)); ct(d, w / 2, 758, 'Refined on this coast since 1931', f(28, 500), (190, 196, 180)); return age(im, .8, seed=5)
def poster_jack():
    w, h = 480, 660; im, d = page(w, h, (236, 196, 60)); d.rectangle((14, 14, w - 14, h - 14), outline=(24, 24, 24), width=8); ct(d, w / 2, 32, 'A JACK LIFTS.', bow(44), (24, 24, 24)); ct(d, w / 2, 88, 'A STAND HOLDS.', bow(44), (24, 24, 24))
    d.rectangle((60, 500, 420, 512), fill=(24, 24, 24)); d.rounded_rectangle((70, 250, 410, 320), 26, fill=(180, 50, 40)); d.polygon([(130, 255), (170, 190), (310, 190), (350, 255)], fill=(180, 50, 40)); d.polygon([(150, 250), (178, 204), (236, 204), (236, 250)], fill=(236, 196, 60)); d.polygon([(246, 250), (246, 204), (302, 204), (330, 250)], fill=(236, 196, 60))
    for x in (120, 360): d.polygon([(x - 36, 500), (x - 8, 330), (x + 8, 330), (x + 36, 500), (x + 24, 500), (x, 380), (x - 24, 500)], fill=(24, 24, 24)); d.rectangle((x - 14, 318, x + 14, 334), fill=(24, 24, 24))
    d.ellipse((205, 420, 245, 460), fill=(24, 24, 24)); d.rounded_rectangle((240, 432, 350, 470), 14, fill=(24, 24, 24)); d.rectangle((150, 470, 340, 486), fill=(90, 80, 50)); ct(d, w / 2, 532, 'NEVER GET UNDER A CAR', f(38, 900), (24, 24, 24)); ct(d, w / 2, 578, 'THAT ONLY A JACK IS HOLDING', f(31, 900), (24, 24, 24)); return age(im, .6, seed=8)
def poster_engine():
    w, h = 620, 440; im, d = page(w, h, (38, 66, 92)); L = (196, 214, 222); [d.line((x, 0, x, h), fill=(48, 78, 104)) for x in range(0, w, 20)]; [d.line((0, y, w, y), fill=(48, 78, 104)) for y in range(0, h, 20)]
    d.text((20, 14), 'FOUR STROKE ENGINE, CUTAWAY', font=f(30, 800), fill=L); d.text((20, 48), 'WALL CHART 7   SCHOOL AND WORKSHOP PRESS', font=f(18, 500), fill=L)
    for i in range(4):
        x = 90 + i * 112; d.rectangle((x, 130, x + 86, 290), outline=L, width=3); y = 160 + (0, 60, 60, 0)[i]; d.rectangle((x + 5, y, x + 81, y + 44), outline=L, width=3); [d.line((x + 5, y + q, x + 81, y + q), fill=L, width=2) for q in (8, 16, 24)]; cx, cy = x + 43, 350; t = (0, PI, PI, 0)[i]; px, py = cx, cy - 26 * math.cos(t); d.line((x + 43, y + 30, px, py), fill=L, width=6); d.ellipse((px - 13, py - 13, px + 13, py + 13), outline=L, width=3); d.ellipse((cx - 30, cy - 30, cx + 30, cy + 30), outline=L, width=2)
        for q in (20, 62): d.line((x + q, 92, x + q, 128), fill=L, width=4); d.line((x + q - 12, 130, x + q + 12, 130), fill=L, width=5)
        d.text((x + 34, 404), str(i + 1), font=f(24, 800), fill=(232, 150, 80))
    d.line((60, 350, 540, 350), fill=(232, 150, 80), width=2); d.rectangle((3, 3, w - 4, h - 4), outline=L, width=2); return age(im, .7, seed=12)
TAU = 2 * math.pi; PI = math.pi
def cal():
    w, h = 520, 760; im, d = page(w, h, (240, 234, 216)); p = grad(w - 40, 330, [(0, (150, 180, 196)), (.5, (214, 220, 208)), (.52, (92, 120, 112)), (1, (58, 82, 66))]); q = ImageDraw.Draw(p); q.polygon([(0, 176), (90, 120), (180, 160), (300, 90), (480, 172)], fill=(108, 128, 134)); q.polygon([(200, 330), (232, 175), (246, 175), (420, 330)], fill=(98, 98, 96)); [q.line((236 + i * 6, 180 + i * i * 2.6, 240 + i * 8, 190 + i * i * 2.9), fill=(230, 220, 160), width=2 + i // 2) for i in range(1, 8)]
    q.rounded_rectangle((258, 216, 372, 262), 16, fill=(196, 62, 46)); q.polygon([(280, 220), (296, 194), (344, 194), (358, 220)], fill=(196, 62, 46)); q.polygon([(287, 218), (300, 200), (340, 200), (350, 218)], fill=(40, 52, 58)); [q.ellipse((x, 246, x + 26, 272), fill=(26, 26, 26)) for x in (270, 336)]; im.paste(p, (20, 34))
    d.rectangle((20, 372, w - 20, 430), fill=(188, 58, 44)); ct(d, w / 2, 374, 'OCTOBER 1994', bow(38), (246, 240, 222)); m = calendar.Calendar(6).monthdayscalendar(1994, 10); cw = (w - 40) / 7
    for i, s in enumerate('S M T W T F S'.split()): ct(d, 20 + cw * (i + .5), 436, s, f(26, 800), (188, 58, 44) if i in (0,) else (60, 58, 54))
    for r, wk in enumerate(m):
        for i, x in enumerate(wk):
            y = 470 + r * 44; d.rectangle((20 + cw * i, y, 20 + cw * (i + 1), y + 44), outline=(190, 182, 164)); 
            if x: d.text((26 + cw * i, y + 1), str(x), font=f(30, 700), fill=(188, 58, 44) if i == 0 else (40, 38, 36))
            if x and x < 4: d.line((26 + cw * i, y + 8, 12 + cw * (i + 1), y + 38), fill=(40, 60, 140), width=3); d.line((12 + cw * (i + 1), y + 7, 28 + cw * i, y + 37), fill=(40, 60, 140), width=3)
            if x == 7: d.ellipse((20 + cw * i + 2, y - 2, 20 + cw * (i + 1) - 1, y + 44), outline=(190, 30, 30), width=3); d.text((34 + cw * i, y + 24), 'RENT', font=f(17, 800), fill=(190, 30, 30))
    ct(d, w / 2, 734, 'Kestrel Parts & Bearings, Harbor Road    555-0148', f(20, 600), (70, 66, 60)); d.rectangle((0, 0, w, 14), fill=(60, 60, 60)); [d.ellipse((x, 2, x + 9, 11), fill=(170, 170, 170)) for x in range(10, w, 22)]; return age(im, .35, fold=False, seed=2)
def label(w, h, bg, band, t1, t2, c1=(240, 232, 208), c2=None, big=None, seed=1, am=.3):
    im, d = page(w, h, bg); d.rectangle((0, int(h * .34), w, int(h * .66)), fill=band); ct(d, w / 2, h * .36, t1, fit(d, t1, bow, int(h * .22), w * .9), c1); ct(d, w / 2, h * .70, t2, fit(d, t2, lambda s: f(s, 800), int(h * .14), w * .9), c2 or c1); ct(d, w / 2, h * .06, big or '', fit(d, big or ' ', lambda s: f(s, 900), int(h * .24), w * .9), c2 or c1); return age(im, am, fold=False, stain=False, seed=seed)
def note(w, h, lines, paper=(240, 234, 210), ink=(38, 44, 110), hand=True, rules=True, seed=1, size=None):
    im, d = page(w, h, paper); s = size or int(h / (len(lines) + 2)); 
    if rules: [d.line((0, s * (i + 1.7), w, s * (i + 1.7)), fill=(188, 200, 214)) for i in range(int(h / s))]
    for i, l in enumerate(lines): d.text((w * .07 + R.uniform(-2, 2), s * (i + .7)), l, font=(serif(int(s * .66), False) if hand else mono(int(s * .62))), fill=ink)
    return age(im, .4, fold=hand, seed=seed)
def form(w, h, title, seed=1, col=(60, 70, 66), paper=(238, 236, 226)):
    im, d = page(w, h, paper); r = random.Random(seed); d.rectangle((w * .06, h * .05, w * .94, h * .13), fill=col); d.text((w * .09, h * .055), title, font=fit(d, title, lambda s: f(s, 800), int(h * .06), w * .8), fill=paper); y = h * .17
    while y < h * .9:
        d.line((w * .06, y + h * .03, w * .94, y + h * .03), fill=(190, 188, 178)); x = w * .08
        while x < w * r.uniform(.5, .9): q = r.uniform(.03, .1) * w; d.rectangle((x, y + h * .008, x + q, y + h * .02), fill=(96, 96, 104) if r.random() < .75 else (50, 60, 130)); x += q + w * .015
        y += h * .036
    return age(im, .35, seed=seed)
def sign(w, h, bg, fg, lines, border=True, seed=1, am=.45, sizes=None):
    im, d = page(w, h, bg); 
    if border: d.rounded_rectangle((w * .02, w * .02, w - w * .02, h - w * .02), w * .03, outline=fg, width=max(2, int(w * .012)))
    n = len(lines); hh = h * .86 / n
    for i, l in enumerate(lines): ft = fit(d, l, (lambda s: f(s, 900)), int(hh * .92), w * .86); b = d.textbbox((0, 0), l, font=ft); d.text((w / 2 - (b[0] + b[2]) / 2, h * .07 + hh * (i + .5) - (b[1] + b[3]) / 2), l, font=ft, fill=fg)
    return age(im, am, fold=False, stain=False, seed=seed)
def dial(s, face, ink, marks, labels, red=None, title='', start=225, sweep=270, needle=None):
    im, d = page(s, s, (30, 30, 30)); d.ellipse((2, 2, s - 3, s - 3), fill=face); c = s / 2
    if red: d.arc((s * .1, s * .1, s * .9, s * .9), -start + sweep * red + 0 if 0 else 360 - start + sweep * red, 360 - start + sweep, fill=(190, 50, 40), width=int(s * .05))
    for i in range(marks + 1):
        a = math.radians(start - sweep * i / marks); big = i % max(1, marks // (len(labels) - 1)) == 0; r1 = .34 if big else .39; d.line((c + s * r1 * math.cos(a), c - s * r1 * math.sin(a), c + s * .43 * math.cos(a), c - s * .43 * math.sin(a)), fill=ink, width=max(1, int(s * (.016 if big else .008))))
    for i, l in enumerate(labels): a = math.radians(start - sweep * i / (len(labels) - 1)); ft = f(int(s * .105), 700); b = d.textbbox((0, 0), l, font=ft); d.text((c + s * .26 * math.cos(a) - (b[0] + b[2]) / 2, c - s * .26 * math.sin(a) - (b[1] + b[3]) / 2), l, font=ft, fill=ink)
    ct(d, c, s * .66, title, f(int(s * .08), 600), ink)
    if needle is not None: a = math.radians(start - sweep * needle); d.line((c - s * .08 * math.cos(a), c + s * .08 * math.sin(a), c + s * .36 * math.cos(a), c - s * .36 * math.sin(a)), fill=(170, 40, 30), width=max(2, int(s * .02))); d.ellipse((c - s * .04, c - s * .04, c + s * .04, c + s * .04), fill=ink)
    return im
def clock():
    s = 300; im, d = page(s, s, (40, 40, 40)); c = s / 2; d.ellipse((1, 1, s - 2, s - 2), fill=(236, 230, 210))
    for i in range(60): a = math.radians(i * 6); r = .41 if i % 5 else .37; d.line((c + s * r * math.sin(a), c - s * r * math.cos(a), c + s * .455 * math.sin(a), c - s * .455 * math.cos(a)), fill=(30, 30, 30), width=2 if i % 5 else 5)
    for i in range(1, 13): a = math.radians(i * 30); ft = f(38, 800); b = d.textbbox((0, 0), str(i), font=ft); d.text((c + s * .295 * math.sin(a) - (b[0] + b[2]) / 2, c - s * .295 * math.cos(a) - (b[1] + b[3]) / 2), str(i), font=ft, fill=(30, 30, 30))
    ct(d, c, s * .62, 'TIDEWELL', f(17, 700), (150, 50, 40)); return age(im, .5, fold=False, seed=4)
def paperfront():
    w, h = 420, 560; im, d = page(w, h, (222, 216, 198)); ct(d, w / 2, 8, 'THE CAREEN LEDGER', serif(32), (30, 30, 30)); d.line((14, 54, w - 14, 54), fill=(30, 30, 30), width=2); ct(d, w / 2, 57, 'Monday, October 3, 1994            Fifty cents', f(16, 500), (50, 50, 50)); d.line((14, 78, w - 14, 78), fill=(30, 30, 30)); ct(d, w / 2, 84, 'Cannery: no buyer yet', serif(30), (24, 24, 24))
    d.rectangle((20, 132, 250, 290), fill=(110, 108, 102)); d.rectangle((20, 132, 250, 205), fill=(176, 174, 164)); d.polygon([(40, 250), (40, 190), (80, 170), (120, 190), (120, 170), (160, 190), (160, 172), (205, 192), (205, 250)], fill=(64, 62, 60)); d.rectangle((66, 140, 78, 190), fill=(64, 62, 60)); r = random.Random(3)
    for x0, x1, y0 in ((262, 402, 132), (20, 132, 305), (145, 262, 305), (274, 402, 305)):
        y = y0
        while y < h - 22: d.rectangle((x0, y, x1 - (r.random() < .16) * r.uniform(20, 80), y + 3), fill=(92, 90, 86)); y += 7
    return age(im, .5, seed=7)
def harbor():
    w, h = 460, 330; im, d = page(w, h, (206, 220, 216)); d.polygon([(0, 0), (w, 0), (w, 120), (380, 132), (330, 118), (300, 150), (180, 146), (168, 120), (60, 128), (0, 150)], fill=(224, 208, 164)); [d.line([(x, 0), (x + R.randint(-14, 14), 60), (x + R.randint(-10, 10), 122)], fill=(150, 120, 80), width=2) for x in range(30, w, 52)]; d.line([(0, 112), (170, 104), (300, 128), (w, 100)], fill=(170, 60, 44), width=4); [d.arc((60 - i * 26, 160 - i * 12, 400 + i * 26, 300 + i * 34), 180, 360, fill=(120, 160, 170), width=1) for i in range(6)]
    for i in range(46): d.text((R.randint(10, w - 30), R.randint(170, h - 24)), str(R.randint(2, 38)), font=f(13, 500), fill=(70, 100, 116))
    d.line((210, 250, 330, 214), fill=(60, 60, 60), width=5); d.ellipse((326, 206, 338, 218), fill=(190, 50, 40)); d.text((10, h - 34), 'CAREEN HARBOR   soundings in meters', font=f(20, 700), fill=(50, 70, 80)); d.rectangle((2, 2, w - 3, h - 3), outline=(60, 80, 90), width=2); return age(im, .8, seed=21)
def keys(w, h, cols, rows, bg, key, ink, txt):
    im, d = page(w, h, bg); kw, kh = w / cols, h / rows; k = 0
    for j in range(rows):
        for i in range(cols):
            d.rounded_rectangle((i * kw + 1.5, j * kh + 1.5, (i + 1) * kw - 1.5, (j + 1) * kh - 1.5), 3, fill=key); t = txt[k % len(txt)]; k += 1; ft = f(int(kh * .5), 600); b = d.textbbox((0, 0), t, font=ft); d.text((i * kw + kw / 2 - (b[0] + b[2]) / 2, j * kh + kh / 2 - (b[1] + b[3]) / 2), t, font=ft, fill=ink)
    return im
def carton(w, h, t1, t2, c):
    im, d = page(w, h, (150, 120, 82)); d.rectangle((w * .04, h * .06, w * .96, h * .94), outline=c, width=5); ct(d, w / 2, h * .16, t1, fit(d, t1, bow, int(h * .4), w * .84), c); ct(d, w / 2, h * .66, t2, fit(d, t2, lambda s: f(s, 800), int(h * .2), w * .84), c); return im
put('poster_boat', poster_boat()); put('poster_oil', poster_oil()); put('calendar', cal()); put('poster_jack', poster_jack()); put('newspaper', paperfront())
put('invoice', form(330, 470, 'KESTREL PARTS', 3, (54, 82, 110))); put('invoice2', form(330, 470, 'WORK ORDER', 4, (150, 66, 48), (240, 228, 180))); put('rent_letter', form(330, 470, 'NOTICE OF RENT DUE', 9, (60, 60, 60)))
put('poster_engine', poster_engine()); put('harbor_map', harbor()); put('tide_table', form(300, 420, 'TIDE TABLE 1994', 6, (40, 84, 100)))
put('note_cash', note(330, 200, ['Lena called. Cash only.', 'Asked about the van', 'again. Tell her no.'], seed=3)); put('note_buy', note(200, 260, ['belts', 'plugs x4', 'hand soap!!', 'coffee', 'bulbs, long', '13 mm socket'], (248, 236, 150), seed=4)); put('note_keys', note(300, 160, ['Bay 1 only until', 'the junk is gone'], (246, 244, 232), seed=6, rules=False))
put('clock', clock()); put('gauge_air', dial(200, (236, 232, 220), (30, 30, 30), 40, ['0', '40', '80', '120', '160'], .8, 'PSI', needle=.56)); put('gauge_small', dial(120, (236, 232, 220), (30, 30, 30), 20, ['0', '5', '10'], .8, 'BAR', needle=.0)); put('meter', sign(200, 150, (226, 222, 206), (30, 30, 30), ['0 4 7 1 9 3', 'kWh  240 V  60 A'], seed=2, am=.2))
put('sign_hours', sign(300, 220, (236, 230, 208), (40, 44, 48), ['OPEN', 'when the door is'], seed=9)); put('sign_office', sign(420, 110, (236, 230, 208), (40, 60, 52), ['OFFICE'], False, seed=4)); put('sign_pull', sign(160, 60, (60, 66, 66), (226, 222, 208), ['PULL'], seed=3)); put('sign_smoke', sign(300, 210, (190, 48, 40), (240, 234, 220), ['NO SMOKING', 'solvents in use'], seed=5)); put('sign_eyes', sign(300, 210, (40, 78, 130), (240, 234, 220), ['EYE PROTECTION', 'at the grinder'], seed=6))
put('sign_exit', sign(340, 130, (46, 118, 78), (240, 238, 226), ['WAY OUT'], seed=7)); put('sign_load', sign(300, 130, (232, 190, 50), (24, 24, 24), ['MAX 1000 KG'], seed=8)); put('sign_volt', sign(150, 150, (236, 192, 40), (24, 24, 24), ['240', 'VOLT'], seed=8, am=.2)); put('sign_hot', sign(200, 90, (236, 192, 40), (24, 24, 24), ['AUTOMATIC START'], seed=8, am=.2))
put('label_oil', label(300, 300, (28, 60, 66), (214, 92, 44), 'KORVO', '20W-50  1 QUART', big='MOTOR OIL', seed=1)); put('label_oil_drum', label(420, 420, (28, 60, 66), (214, 92, 44), 'KORVO', '20W-50   55 GAL', big='MOTOR OIL', seed=2, am=.8)); put('label_coolant', label(260, 280, (210, 214, 200), (58, 130, 92), 'FROSTEL', 'ANTIFREEZE', c2=(30, 60, 50), big='-34 F', seed=3)); put('label_brake', label(220, 220, (232, 196, 60), (30, 30, 30), 'HALDEN', 'BRAKE FLUID DOT 4', c2=(30, 30, 30), big='POISON', seed=4))
put('label_grease', label(220, 200, (150, 40, 34), (236, 226, 196), 'LODE', 'LITHIUM GREASE', c1=(150, 40, 34), c2=(236, 226, 196), big='No. 2', seed=5)); put('label_thinner', label(240, 240, (222, 220, 210), (46, 76, 140), 'THINNEX', 'PAINT THINNER', c2=(40, 50, 90), big='FLAMMABLE', seed=6)); put('label_filler', label(240, 180, (206, 90, 120), (240, 234, 220), 'SMOOTHLY', 'BODY FILLER', c1=(150, 40, 70), c2=(250, 240, 230), big='2 PART', seed=7)); put('label_hand', label(240, 180, (236, 150, 50), (250, 240, 214), 'GRITTA', 'HAND CLEANER', c1=(170, 80, 20), c2=(60, 40, 20), big='WITH SAND', seed=8)); put('label_coffee', label(240, 200, (96, 40, 30), (230, 196, 120), 'MORNING', 'GROUND COFFEE', c1=(96, 40, 30), c2=(236, 220, 190), big='TIDE', seed=8))
for i, (n, c) in enumerate((('red', (176, 40, 34)), ('blue', (44, 78, 132)), ('grey', (120, 124, 124)), ('green', (62, 110, 82)), ('primer', (120, 62, 44)))): put('spray_' + n, label(200, 260, (232, 228, 214), c, 'KOTE', n.upper(), c2=c, big='SPRAY', seed=20 + i))
put('carton_filters', carton(360, 220, 'FILTERS', '12 PCS   KESTREL', (60, 46, 34))); put('carton_fragile', carton(360, 220, 'FRAGILE', 'THIS WAY UP', (150, 40, 30))); put('carton_pads', carton(360, 180, 'HALDEN', 'BRAKE PADS  FRONT', (34, 50, 90))); put('carton_marine', carton(360, 220, 'SEAMARK', 'MARINE SPARES', (30, 70, 80)))
put('stencil_boat', sign(420, 130, (230, 226, 212), (40, 70, 86), ['SEA BISCUIT'], False, seed=11, am=.7)); put('stencil_reg', sign(300, 100, (230, 226, 212), (40, 70, 86), ['CR 417'], False, seed=12, am=.7)); put('name_tenant', sign(620, 150, (150, 158, 150), (92, 104, 104), ['PELL & SON  BOAT REPAIR'], False, seed=13, am=.9))
put('radio_dial', (lambda: (lambda im, d: ([d.line((12 + i * 7.6, 34 if i % 5 else 26, 12 + i * 7.6, 46), fill=(230, 210, 150), width=2) for i in range(41)], [d.text((8 + i * 38, 4), s, font=f(18, 700), fill=(230, 210, 150)) for i, s in enumerate('54 60 70 80 100 120 140 160'.split())], d.line((132, 4, 132, 72), fill=(220, 70, 40), width=3), d.text((10, 52), 'AM  FM   TIDEWELL', font=f(18, 700), fill=(200, 190, 160)), im)[-1])(*page(330, 80, (28, 26, 24))))())
put('keyboard', keys(420, 130, 15, 5, (196, 190, 172), (222, 216, 198), (60, 58, 54), list('1234567890QWERTYUIOPASDFGHJKLZXCVBNM,./') + ['', 'F1', '+'])); put('phone_keys', keys(120, 150, 3, 4, (40, 38, 36), (210, 204, 188), (40, 38, 36), list('123456789*0#'))); put('key_tags', keys(560, 60, 8, 1, (60, 60, 60), (236, 226, 190), (40, 40, 40), ['1', '2', '3', 'OFF', 'VAN', 'GATE', '?', 'BOAT']))
put('first_aid', (lambda im, d: (d.rectangle((78, 30, 122, 170), fill=(46, 130, 84)), d.rectangle((30, 78, 170, 122), fill=(46, 130, 84)), age(im, .3, fold=False, seed=3))[-1])(*page(200, 200, (238, 236, 226)))); put('ext_label', label(220, 260, (236, 230, 214), (180, 40, 34), 'FIRE', 'POWDER  ABC  6 KG', c2=(40, 40, 40), big='PULL PIN', seed=31))
put('photo_a', (lambda im: age(im, .7, seed=41))((lambda im, d: (d.rectangle((14, 14, 206, 150), fill=(150, 170, 176)), d.rectangle((14, 100, 206, 150), fill=(120, 116, 100)), d.rectangle((60, 60, 160, 110), fill=(120, 70, 56)), d.polygon([(52, 62), (110, 34), (168, 62)], fill=(80, 80, 84)), d.rectangle((90, 76, 128, 110), fill=(40, 44, 46)), [d.ellipse((x, 84, x + 9, 93), fill=(206, 170, 140)) or d.rectangle((x - 2, 93, x + 11, 120), fill=c) for x, c in ((70, (60, 80, 120)), (140, (170, 150, 80)))], im)[-1])(*page(220, 180, (238, 234, 222)))))
put('screen', (lambda im, d: ([d.text((14, 10 + i * 23), l, font=mono(18), fill=(120, 226, 150)) for i, l in enumerate(['LEDGER 2.1         10/03/94', '--------------------------', '1  STOCK', '2  MONEY IN AND OUT', '3  LETTERS', '4  QUIT', '', 'CASH ON HAND       1500.00', 'RENT DUE IN         4 DAYS', '', 'CHOICE? _'])], im)[-1])(*page(320, 270, (8, 20, 14))))
put('tape_measure', sign(160, 100, (226, 180, 40), (30, 30, 30), ['5 m'], seed=3, am=.2)); put('plate_maker', sign(180, 80, (150, 150, 146), (40, 40, 40), ['HALDEN', 'MODEL 2T  No. 11742'], seed=3, am=.4)); put('plate_comp', sign(220, 110, (40, 60, 90), (226, 224, 214), ['BORRIN', '100 L   8 BAR'], seed=3, am=.4)); put('fridge_badge', sign(120, 36, (150, 150, 146), (50, 50, 50), ['NORDFELL'], False, seed=3, am=.1)); put('magnet', sign(90, 70, (190, 60, 48), (240, 234, 214), ['EAT AT', 'THE DOCK'], seed=3, am=.1))
for n, im in sorted(QUEUE, key=lambda q: (-q[1].size[1], -q[1].size[0])): pack(n, im)
A.save(OUT + '/print_albedo.png', optimize=True); json.dump(REG, open(OUT + '/print_atlas.json', 'w')); print(len(REG), 'prints, used height', SHELF[-1][0] + SHELF[-1][1])
