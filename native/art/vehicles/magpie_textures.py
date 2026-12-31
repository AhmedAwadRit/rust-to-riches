"""Draws the small pictures of the Hobday Magpie that differ from the shared ones: veneer, the five dials, radio, type plate, stickers, tire. Run with any Python that has Pillow and numpy."""
import os, math, shutil, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, 'textures', 'magpie'); os.makedirs(OUT, exist_ok=True)
F = lambda s: ImageFont.truetype('C:/Windows/Fonts/bahnschrift.ttf', s)
IV, RED, DIM = (236, 230, 208), (196, 48, 34), (160, 154, 136)
def save(im, n):
    w, h = (2 ** round(math.log2(v)) for v in im.size); im = im.resize((w, h), Image.LANCZOS) if (w, h) != im.size else im; im.save(os.path.join(OUT, n + '.png'), optimize=True)
def text(d, p, t, f, c, a='mm'): d.text(p, t, font=f, fill=c, anchor=a)
def noise(w, h, nx, ny, r):
    """Smooth noise that repeats in both directions, nx by ny waves at most."""
    a = r.random((ny, nx)); a = np.pad(a, ((0, 1), (0, 1)), 'wrap'); y, x = np.linspace(0, ny, h, endpoint=False), np.linspace(0, nx, w, endpoint=False); i, j = y.astype(int), x.astype(int); s = lambda t: t * t * (3 - 2 * t); u, v = s(y - i)[:, None], s(x - j)[None]
    return (a[i][:, j] * (1 - v) + a[i][:, j + 1] * v) * (1 - u) + (a[i + 1][:, j] * (1 - v) + a[i + 1][:, j + 1] * v) * u
def wood():
    """Walnut, 1.2 by 0.3 meters: long wavy bands, fine pores along the grain, two darker streaks."""
    w, h = 1024, 256; r = np.random.default_rng(12); y = np.linspace(0, 1, h, endpoint=False)[:, None]; bend = .10 * noise(w, h, 3, 2, r) + .035 * noise(w, h, 9, 4, r); k = y + bend; band = .5 + .5 * np.sin(2 * np.pi * k * 9 + 5 * noise(w, h, 2, 6, r)); fine = .5 + .5 * np.sin(2 * np.pi * k * 41 + 4 * noise(w, h, 4, 9, r)); pore = noise(w, h, 40, 128, r); pore = np.clip((pore - .70) / .2, 0, 1); streak = np.clip(noise(w, h, 2, 5, r) * 2.2 - 1.25, 0, 1)
    t = .52 * band + .22 * fine + .26 * noise(w, h, 6, 3, r); a, b = np.array([.155, .062, .026]), np.array([.420, .205, .088]); c = a + (b - a) * t[..., None]; c = c * (1 - .42 * pore[..., None]) * (1 - .45 * streak[..., None]); save(Image.fromarray((np.clip(c, 0, 1) ** (1 / 1.55) * 255).astype(np.uint8)), 'wood')
def gauges():
    """Five black faces with ivory marks. Places are those of magpie_dash (SHEET, ON), in meters."""
    N_ = 2048; k = N_ / .21; ky = N_ / .16; big = Image.new('RGB', (N_, round(N_ * .16 / .21)), (13, 13, 13)); d = ImageDraw.Draw(big); H = big.size[1]
    def dial(cx, cy, r, a0, a1, n, sub, labels, fs, red=None, rl=.68):
        c = (cx * k, H - cy * k); p = lambda q, a: (c[0] + q * k * math.cos(a), c[1] - q * k * math.sin(a)); d.ellipse((c[0] - r * k * .985, c[1] - r * k * .985, c[0] + r * k * .985, c[1] + r * k * .985), outline=(58, 56, 50), width=3)
        for i in range(n * sub + 1):
            t = i / (n * sub); a = math.radians(a0 + (a1 - a0) * t); g = i % sub == 0; hot = red is not None and t >= red - 1e-6; d.line([p(r * .95, a), p(r * (.80 if g else .88), a)], fill=RED if hot else IV, width=9 if g else 4)
        for i, l in enumerate(labels): a = math.radians(a0 + (a1 - a0) * i / max(1, len(labels) - 1)); text(d, p(r * rl, a), l, F(fs), IV)
        return c
    c = dial(.0525, .1075, .0475, 216, -36, 9, 4, [str(i * 20) for i in range(10)], 50); text(d, (c[0], c[1] - 118), 'km/h', F(36), DIM); b = (c[0] - 88, c[1] + 92, c[0] + 88, c[1] + 140); d.rectangle(b, fill=(5, 5, 5), outline=(96, 92, 80), width=2)
    for i, ch in enumerate('071964'): text(d, (b[0] + 16 + i * 29, (b[1] + b[3]) / 2), ch, F(36), IV)
    text(d, (c[0], c[1] + 210), 'HOBDAY', F(27), DIM)
    c = dial(.1575, .1075, .0475, 216, -36, 7, 4, [str(i * 10) for i in range(8)], 58, 5.8 / 7); text(d, (c[0], c[1] - 118), 'RPM', F(36), DIM); text(d, (c[0], c[1] - 80), 'x100', F(28), DIM); text(d, (c[0], c[1] + 210), 'MAGPIE', F(27), DIM)
    for x, a, z, nm, red in ((.035, 'E', 'F', 'FUEL', None), (.175, 'C', 'H', 'TEMP', .82)): c = dial(x, .0275, .0245, 150, 30, 4, 2, [], 30, red); text(d, (c[0] - 122, c[1] - 14), a, F(42), IV); text(d, (c[0] + 122, c[1] - 14), z, F(42), RED if red else IV); text(d, (c[0], c[1] + 96), nm, F(36), DIM)
    c = dial(.105, .0275, .0245, 90, -270, 12, 1, [], 30); [text(d, (c[0] + .0245 * k * .60 * math.sin(math.radians(q * 30)), c[1] - .0245 * k * .60 * math.cos(math.radians(q * 30))), str(q), F(44), IV) for q in (12, 3, 6, 9)]
    for a, l, w in ((math.radians(90 - 305), .54, 11), (math.radians(90 - 60), .82, 8)): d.line([c, (c[0] + .0245 * k * l * math.cos(a), c[1] - .0245 * k * l * math.sin(a))], fill=IV, width=w)
    d.ellipse((c[0] - 14, c[1] - 14, c[0] + 14, c[1] + 14), fill=IV); save(big.resize((1024, 1024), Image.LANCZOS), 'face_gauges')
def radio():
    """Two bands behind glass, a chrome face, no cassette: it is 1970."""
    W, H = 1024, 316; im = Image.new('RGB', (W, H), (150, 150, 146)); d = ImageDraw.Draw(im); [d.line([(0, y), (W, y)], fill=(150 + (y * 37) % 13,) * 3) for y in range(H)]; d.rounded_rectangle((210, 52, W - 210, 168), 14, fill=(16, 18, 16), outline=(60, 60, 58), width=4)
    for i in range(10): x = 250 + i * 58; d.line([(x, 104), (x, 120)], fill=(210, 196, 120), width=4); text(d, (x, 84), str((54, 60, 70, 80, 90, 100, 110, 130, 150, 160)[i]), F(26), (222, 206, 128))
    text(d, (W / 2, 146), 'MEDIUM   LONG', F(24), (170, 160, 110)); d.line([(520, 60), (520, 160)], fill=RED, width=5); text(d, (W / 2, 288), 'WARBLER', F(34), (46, 46, 44)); save(im.resize((512, 128), Image.LANCZOS), 'face_radio')
def labels():
    im = Image.new('RGB', (512, 130), (172, 160, 118)); d = ImageDraw.Draw(im); [text(d, (22, y), t, F(s), (24, 24, 24), 'lm') for y, t, s in ((26, 'HOBDAY MOTORS  -  COVENEY', 32), (66, 'HM 2 S   04417', 36), (104, 'MAGPIE   1120 kg   560 / 560', 24))]; save(im.resize((256, 65), Image.LANCZOS), 'label_vin')
    W, H = 1024, 640; im = Image.new('RGB', (W, H), (232, 222, 192)); d = ImageDraw.Draw(im); K = (34, 32, 28); d.rectangle((0, 0, W, 84), fill=(28, 66, 48)); text(d, (30, 43), 'MAGPIE   LUBRICATION', F(56), (240, 232, 206), 'lm'); text(d, (W - 30, 43), 'HOBDAY', F(42), (214, 180, 96), 'rm')
    for i, (a, b) in enumerate((('ENGINE OIL  SAE 20W-50', '4.0 L'), ('GREASE, 8 NIPPLES', '5000 km'), ('SPARK PLUG GAP', '0.6 mm'), ('REAR AXLE  SAE 90', '1.1 L'))): text(d, (30, 116 + i * 53), a, F(42), K, 'lm'); text(d, (W - 30, 116 + i * 53), b, F(42), K, 'rm'); d.line([(30, 143 + i * 53), (W - 30, 143 + i * 53)], fill=(160, 150, 124), width=2)
    d.rectangle((0, 320, W, 408), fill=(120, 36, 26)); text(d, (W / 2, 366), '155/80 R 13    TIRES COLD', F(58), (240, 232, 206))
    for i, r in enumerate((('', 'FRONT', 'REAR'), ('ALONE', '1.5 bar', '1.6 bar'), ('WITH LUGGAGE', '1.6 bar', '1.9 bar'))):
        for k, t in enumerate(r): text(d, ((230, 580, 850)[k], 446 + i * 68), t, F(54), K)
    save(im.resize((512, 256), Image.LANCZOS), 'label_notes')
def sidewall():
    W, H = 2048, 192; im = Image.new('L', (W, H), 90); d = ImageDraw.Draw(im)
    for y, t, c in ((26, 5, 150), (166, 6, 145), (40, 2, 120)): d.rectangle((0, y - t // 2, W, y + t // 2), fill=c)
    for x in range(0, W, 14): d.line([(x, 172), (x, 186)], fill=135, width=5)
    def t(x, s, f, tr=6):
        for ch in s: d.text((x, 100), ch, font=F(f), fill=200, anchor='lm'); x += d.textlength(ch, font=F(f)) + tr
    t(90, 'BRACKEN', 92, 18); t(660, '155 / 80 R 13  79 S', 58); t(1290, 'TOURING', 78, 14); t(1760, 'TUBE TYPE', 38); h = np.asarray(im.filter(ImageFilter.GaussianBlur(1.6)), float) / 255
    gx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * 3.0; gy = -(np.roll(h, -1, 0) - np.roll(h, 1, 0)) * 3.0; nn = np.stack([-gx, -gy, np.ones_like(h)], 2); nn /= np.linalg.norm(nn, axis=2, keepdims=True); save(Image.fromarray(((nn * .5 + .5) * 255).astype(np.uint8)).resize((1024, 96), Image.LANCZOS), 'tire_sidewall_n')
    c = (.085 + .05 * (h - .35))[..., None] * np.array([1, 1, 1.02]); save(Image.fromarray((np.clip(c, 0, 1) * 255 * 1.6).astype(np.uint8)).resize((1024, 96), Image.LANCZOS), 'tire_sidewall')
def same():
    """The number plate of the country and the little picture of the far model are the same on every car."""
    for n in ('plate', 'far_far_trim'): shutil.copyfile(os.path.join(HERE, 'textures', 'loaf', n + '.png'), os.path.join(OUT, n + '.png'))
if __name__ == '__main__':
    for f in (wood, gauges, radio, labels, sidewall, same): f()
