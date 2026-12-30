"""Draws the small pictures of the Cuneo that differ from the shared ones: the four dials, radio, type plate, stickers, number plate, leather, tire. Run with any Python that has Pillow and numpy."""
import os, math, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'textures', 'cuneo'); os.makedirs(OUT, exist_ok=True)
F = lambda s: ImageFont.truetype('C:/Windows/Fonts/bahnschrift.ttf', s)
BG, INK, AMB, RED, DIM = (12, 12, 13), (232, 228, 214), (240, 146, 40), (214, 44, 26), (140, 138, 130)
def save(im, n):
    w, h = (2 ** round(math.log2(v)) for v in im.size); im = im.resize((w, h), Image.LANCZOS) if (w, h) != im.size else im; im.save(os.path.join(OUT, n + '.png'), optimize=True)
def text(d, p, t, f, c, a='mm'): d.text(p, t, font=f, fill=c, anchor=a)
def gauges():
    """Speed and revs large, temperature and fuel small beside them. Places are those of cuneo_dash.cluster, in meters."""
    FW, FH = .330, .0940; W = 2048; k = W / FW; H = int(FH * k); im = Image.new('RGB', (W, H), BG); d = ImageDraw.Draw(im); P = lambda x, y: (W / 2 + x * k, H / 2 - y * k)
    def dial(x, y, r, n, big, lab, red, sweep, a0, unit_, size, q=.70, mid=None):
        c = P(x, y); R = r * k; d.ellipse((c[0] - R, c[1] - R, c[0] + R, c[1] + R), fill=(17, 17, 18)); L = lambda a, e: (c[0] + e * R * math.cos(a), c[1] - e * R * math.sin(a))
        for i in range(n + 1):
            t = i / n; a = math.radians(a0 - sweep * t); b = i % big == 0; col = RED if red(t) else INK; d.line([L(a, .95), L(a, .80 if b else .87)], fill=col, width=9 if b else 4)
            if b and lab: text(d, L(a, q), lab(i // big), F(size), col)
        text(d, (c[0], c[1] + (mid or .36) * R), unit_, F(int(size * .62)), DIM); return c, R
    dial(-.0560, .001, .0440, 60, 10, lambda i: str(i * 50), lambda t: False, 240, 210, 'km/h', 50, q=.63); c = P(-.0560, -.0215); d.rectangle((c[0] - 92, c[1] - 21, c[0] + 92, c[1] + 21), fill=(4, 4, 4), outline=(70, 70, 70), width=2)
    for i, ch in enumerate('046318'): text(d, (c[0] - 75 + i * 30, c[1]), ch, F(36), INK if i < 5 else AMB)
    c, R = dial(.0560, .001, .0440, 40, 5, lambda i: str(i), lambda t: t > .87, 240, 210, 'RPM  x1000', 52); d.arc((c[0] - R * .97, c[1] - R * .97, c[0] + R * .97, c[1] + R * .97), -210 + 240 * .875, 30, fill=RED, width=11); text(d, (c[0], c[1] + .62 * R), 'FAZZARI', F(28), AMB)
    for x, a, b, nm, red in ((-.1330, 'C', 'H', 'WATER', lambda t: t > .85), (.1330, 'E', 'F', 'FUEL', lambda t: t < .15)):
        c, R = dial(x, .0120, .0235, 8, 4, None, red, 90, 135, nm, 46, mid=.50); text(d, (c[0] - R * .60, c[1] - R * .30), a, F(34), INK); text(d, (c[0] + R * .60, c[1] - R * .30), b, F(34), INK)
    save(im.resize((1024, 292), Image.LANCZOS), 'face_gauges')
def radio():
    W, H = 1024, 411; im = Image.new('RGB', (W, H), (14, 14, 15)); d = ImageDraw.Draw(im); d.rectangle((0, 0, W, 74), fill=(26, 26, 28)); text(d, (28, 39), 'SIRENA', F(48), INK, 'lm'); text(d, (W - 28, 39), 'STEREO CASSETTE', F(40), AMB, 'rm'); d.rectangle((60, 96, W - 60, 214), fill=(3, 3, 3), outline=(84, 84, 88), width=5); d.rectangle((92, 118, W - 92, 194), fill=(20, 20, 22))
    text(d, (30, 262), 'FM', F(40), AMB, 'lm'); text(d, (30, 330), 'AM', F(40), AMB, 'lm'); d.line([(120, 296), (W - 40, 296)], fill=INK, width=3)
    for i, v in enumerate((88, 92, 96, 100, 104, 108)): text(d, (150 + i * 160, 262), str(v), F(40), INK)
    for i, v in enumerate((54, 60, 80, 100, 130, 160)): text(d, (150 + i * 160, 330), str(v), F(40), INK)
    d.line([(560, 236), (560, 356)], fill=RED, width=9); [d.rectangle((60 + i * 185, 372, 210 + i * 185, 400), fill=(58, 58, 62)) for i in range(5)]; save(im.resize((512, 205), Image.LANCZOS), 'face_radio')
def plate():
    W, H = 1024, 217; im = Image.new('RGB', (W, H), (226, 223, 208)); d = ImageDraw.Draw(im); d.rounded_rectangle((8, 8, W - 9, H - 9), 16, outline=(25, 25, 28), width=6); d.rectangle((20, 20, 92, H - 21), fill=(196, 92, 40)); text(d, (56, 160), 'CM', F(44), (240, 236, 222)); p = [(56 + 24 * math.sin(a), 78 - 24 * math.cos(a)) for a in np.arange(6) * math.pi / 3]; d.polygon(p, outline=(240, 236, 222), width=5); text(d, (560, H / 2 + 4), 'CN 1984 V', F(168), (22, 23, 26)); save(im.resize((512, 108), Image.LANCZOS), 'plate')
def labels():
    im = Image.new('RGB', (512, 130), (176, 176, 170)); d = ImageDraw.Draw(im); [text(d, (22, y), t, F(s), (28, 28, 30), 'lm') for y, t, s in ((26, 'FAZZARI AUTO S.p.A.', 34), (66, 'FZC 081 V84 0 0001907', 34), (104, 'CUNEO   1390 kg   620 / 770', 24))]; save(im.resize((256, 65), Image.LANCZOS), 'label_vin')
    W, H = 1024, 640; im = Image.new('RGB', (W, H), (226, 224, 214)); d = ImageDraw.Draw(im); K = (28, 28, 30); d.rectangle((0, 0, W, 84), fill=(24, 24, 26)); text(d, (30, 43), 'SERVICE   CUNEO', F(56), (240, 146, 40), 'lm'); text(d, (W - 30, 43), 'FAZZARI', F(44), (236, 232, 220), 'rm')
    for i, (a, b) in enumerate((('ENGINE OIL  10W-50', '8.5 L'), ('COOLANT', '14.0 L'), ('SPARK PLUG GAP', '0.7 mm'), ('TIMING BELT', '40 000 km'))): text(d, (30, 116 + i * 53), a, F(42), K, 'lm'); text(d, (W - 30, 116 + i * 53), b, F(42), K, 'rm'); d.line([(30, 143 + i * 53), (W - 30, 143 + i * 53)], fill=(150, 148, 140), width=2)
    d.rectangle((0, 320, W, H), fill=(232, 230, 222)); d.rectangle((0, 320, W, 408), fill=(190, 84, 28)); text(d, (W / 2, 366), 'TIRES COLD', F(58), (244, 240, 230))
    for i, r in enumerate((('', 'FRONT', 'REAR'), ('SIZE', '215/50', '265/45'), ('ALWAYS', '2.3 bar', '2.6 bar'))):
        for k, t in enumerate(r): text(d, ((170, 480, 810)[k], 446 + i * 68), t, F(58), K)
    save(im.resize((512, 256), Image.LANCZOS), 'label_notes')
def leather():
    """Middle of the seats, 16 cm repeat: tan leather with rows of small round holes."""
    n = 512; y, x = np.mgrid[0:n, 0:n].astype(float); r = np.random.default_rng(81); nz = np.asarray(Image.fromarray((r.random((64, 64)) * 255).astype(np.uint8)).resize((n, n), Image.BICUBIC), float) / 255; c = np.array([.360, .215, .110]) * (1 + .10 * (nz[..., None] - .5) + .05 * (r.random((n, n, 1)) - .5)); p = 32; u = (x + (np.floor(y / p) % 2) * p / 2) % p - p / 2; v = y % p - p / 2; q = np.hypot(u, v); hole = np.clip((5.2 - q) / 2.0, 0, 1); edge = np.clip(1 - np.abs(q - 7) / 2.4, 0, 1); c = c * (1 - .82 * hole + .14 * edge)[..., None]
    save(Image.fromarray((np.clip(c, 0, 1) ** (1 / 1.6) * 255).astype(np.uint8)), 'fabric_seat')
def sidewall():
    W, H = 2048, 192; im = Image.new('L', (W, H), 90); d = ImageDraw.Draw(im)
    for y, t, c in ((22, 5, 150), (170, 5, 140), (34, 2, 120)): d.rectangle((0, y - t // 2, W, y + t // 2), fill=c)
    def t(x, s, f, tr=6):
        for ch in s: d.text((x, 98), ch, font=F(f), fill=205, anchor='lm'); x += d.textlength(ch, font=F(f)) + tr
    t(90, 'CORVO', 104, 26); t(640, '215/50 VR 16', 64); t(1160, 'VENTO', 104, 22); t(1690, 'TUBELESS', 48); h = np.asarray(im.filter(ImageFilter.GaussianBlur(1.6)), float) / 255
    gx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * 3.2; gy = -(np.roll(h, -1, 0) - np.roll(h, 1, 0)) * 3.2; nn = np.stack([-gx, -gy, np.ones_like(h)], 2); nn /= np.linalg.norm(nn, axis=2, keepdims=True); save(Image.fromarray(((nn * .5 + .5) * 255).astype(np.uint8)).resize((1024, 96), Image.LANCZOS), 'tire_sidewall_n')
    c = (.085 + .05 * (h - .35))[..., None] * np.array([1, 1, 1.03]); save(Image.fromarray((np.clip(c, 0, 1) * 255 * 1.6).astype(np.uint8)).resize((1024, 96), Image.LANCZOS), 'tire_sidewall')
for f in (gauges, radio, plate, labels, leather, sidewall): f()
