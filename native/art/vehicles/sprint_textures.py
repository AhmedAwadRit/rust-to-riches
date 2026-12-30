"""Draws the small pictures of the Sprint GT that differ from the shared ones: instruments, type plate, stickers, number plate, seat cloth, tire. Run with any Python that has Pillow and numpy."""
import os, math, shutil, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, 'textures', 'sprint'); os.makedirs(OUT, exist_ok=True)
F = lambda s: ImageFont.truetype('C:/Windows/Fonts/bahnschrift.ttf', s)
IV, OR, RED, DIM = (240, 238, 228), (240, 132, 44), (224, 58, 40), (150, 152, 150)
def save(im, n):
    w, h = (2 ** round(math.log2(v)) for v in im.size); im = im.resize((w, h), Image.LANCZOS) if (w, h) != im.size else im; im.save(os.path.join(OUT, n + '.png'), optimize=True)
def text(d, p, t, f, c, a='mm'): d.text(p, t, font=f, fill=c, anchor=a)
def gauges():
    """Speed and revs side by side, fuel and temperature outside. Places are those of sprint_dash (BIG, SMALL), in meters."""
    W, H = 1024, 304; k = 2 * W / .33; im = Image.new('RGB', (W * 2, H * 2), (15, 15, 16)); d = ImageDraw.Draw(im); P = lambda x, y: ((x / .33 + .5) * W * 2, (.5 - (y + .003) / .098) * H * 2)
    def dial(cx, cy, r, a0, a1, n, sub, labels, fs, red=None, rl=.66):
        c = P(cx, cy)
        if red is not None: b = [c[0] - r * k * .955, c[1] - r * k * .955, c[0] + r * k * .955, c[1] + r * k * .955]; d.arc(b, -(a0 + (a1 - a0) * red), -a1, fill=RED, width=13 if r > .03 else 8)
        for i in range(n * sub + 1):
            t = i / (n * sub); a = math.radians(a0 + (a1 - a0) * t); big = i % sub == 0; r0, r1 = r * k * .96, r * k * (.81 if big else .89); d.line([(c[0] + r0 * math.cos(a), c[1] - r0 * math.sin(a)), (c[0] + r1 * math.cos(a), c[1] - r1 * math.sin(a))], fill=RED if red is not None and t >= red - 1e-6 else OR if big else IV, width=8 if big else 3)
        for i, l in enumerate(labels): a = math.radians(a0 + (a1 - a0) * i / max(1, len(labels) - 1)); q = r * k * rl; text(d, (c[0] + q * math.cos(a), c[1] - q * math.sin(a)), l, F(fs), IV)
        return c
    c = dial(-.0475, -.001, .0385, 218, -38, 10, 2, [str(i * 20) for i in range(11)], 31, rl=.665); text(d, (c[0], c[1] - .0125 * k), 'km/h', F(26), OR); b = (c[0] - 80, c[1] + 58, c[0] + 80, c[1] + 98); d.rectangle(b, fill=(4, 4, 4), outline=(80, 80, 80), width=2)
    for i, ch in enumerate('168240'): x = b[0] + 14 + i * 26.5; text(d, (x, (b[1] + b[3]) / 2), ch, F(31), IV)
    c = dial(.0475, -.001, .0385, 218, -38, 7, 4, [str(i) for i in range(8)], 42, 6.2 / 7, .64); text(d, (c[0], c[1] - .0125 * k), 'x1000', F(26), OR); text(d, (c[0], c[1] + 74), 'r/min', F(24), DIM)
    for x, a, b_, nm, red in ((-.1235, 'E', 'F', 'FUEL', None), (.1235, 'C', 'H', 'TEMP', .82)):
        q = dial(x, .010, .0232, 150, 30, 4, 2, [], 20, red); text(d, (q[0] - .0150 * k, q[1] + .0030 * k), a, F(30), RED if nm == 'FUEL' else IV); text(d, (q[0] + .0150 * k, q[1] + .0030 * k), b_, F(30), RED if red else IV); text(d, (q[0], q[1] + 58), nm, F(22), DIM)
    save(im.resize((W, H), Image.LANCZOS), 'face_gauges')
def labels():
    im = Image.new('RGB', (512, 130), (176, 178, 178)); d = ImageDraw.Draw(im); [text(d, (22, y), t, F(s), (28, 28, 30), 'lm') for y, t, s in ((26, 'KASAI MOTOR CO., LTD.', 34), (66, 'KS1 GT16C 00 118462', 34), (104, 'SPRINT GT   1370 kg   720 / 650', 24))]; save(im.resize((256, 65), Image.LANCZOS), 'label_vin')
    W, H = 1024, 640; im = Image.new('RGB', (W, H), (226, 222, 206)); d = ImageDraw.Draw(im); K = (30, 30, 32); d.rectangle((0, 0, W, 84), fill=(34, 34, 38)); text(d, (30, 43), 'SERVICE   SPRINT GT', F(56), (246, 240, 226), 'lm'); text(d, (W - 30, 43), 'KASAI', F(44), (240, 150, 60), 'rm')
    for i, (a, b) in enumerate((('ENGINE OIL  10W-40', '4.2 L'), ('COOLANT  -30 C', '6.5 L'), ('SPARK PLUG GAP', '0.8 mm'), ('REAR AXLE  80W-90', '1.3 L'))): text(d, (30, 116 + i * 53), a, F(42), K, 'lm'); text(d, (W - 30, 116 + i * 53), b, F(42), K, 'rm'); d.line([(30, 143 + i * 53), (W - 30, 143 + i * 53)], fill=(150, 146, 134), width=2)
    d.rectangle((0, 320, W, H), fill=(232, 230, 222)); d.rectangle((0, 320, W, 408), fill=(150, 44, 30)); text(d, (W / 2, 366), '185/60 R 14    TIRES COLD', F(58), (240, 238, 230))
    for i, r in enumerate((('', 'FRONT', 'REAR'), ('2 PEOPLE', '1.9 bar', '1.9 bar'), ('4 PEOPLE', '2.0 bar', '2.3 bar'))):
        for k, t in enumerate(r): text(d, ((170, 480, 810)[k], 446 + i * 68), t, F(58), K)
    save(im.resize((512, 256), Image.LANCZOS), 'label_notes')
def cloth():
    """Seat cloth, 16 cm repeat: near-black weave with a scatter of short slanted dashes in two colors, straight out of 1990."""
    n = 512; y, x = np.mgrid[0:n, 0:n]; r = np.random.default_rng(7); w = ((x // 2 + y // 4) % 2) * .6 + ((x // 4 + y // 2) % 3 == 0) * .5; base = np.stack([.095 + .030 * w, .098 + .031 * w, .108 + .034 * w], 2) * (1 + .30 * (r.random((n, n, 1)) - .5))
    for i in range(5):
        for j in range(5):
            cx, cy = (i + .5 * (j % 2)) * n / 5 + r.integers(-10, 10), j * n / 5 + r.integers(-10, 10); col = ((.62, .16, .10), (.12, .38, .42), (.52, .50, .46))[(i * 2 + j) % 3]; a = math.radians(62); L, T = 27, 4.5
            dx, dy = (x - cx + n / 2) % n - n / 2, (y - cy + n / 2) % n - n / 2; u, v = dx * math.cos(a) + dy * math.sin(a), -dx * math.sin(a) + dy * math.cos(a); k = (np.abs(u) < L) & (np.abs(v) < T); base[k] = base[k] * .4 + np.array(col) * .55 * (.8 + .4 * ((y[k] // 3) % 2))[:, None]
    save(Image.fromarray((np.clip(base, 0, 1) ** (1 / 1.35) * 255).astype(np.uint8)).resize((256, 256), Image.LANCZOS), 'fabric_seat')
def sidewall():
    W, H = 2048, 192; im = Image.new('L', (W, H), 90); d = ImageDraw.Draw(im)
    for y, t, c in ((30, 6, 150), (164, 6, 145), (44, 2, 120)): d.rectangle((0, y - t // 2, W, y + t // 2), fill=c)
    for x in range(0, W, 11): d.line([(x, 170), (x + 9, 186)], fill=135, width=4)
    def t(x, s, f, tr=6):
        for ch in s: d.text((x, 100), ch, font=F(f), fill=205, anchor='lm'); x += d.textlength(ch, font=F(f)) + tr
    t(90, 'TANUKI', 96, 14); t(600, '185 / 60 R 14  82 H', 62); t(1240, 'SPORT-R', 88, 12); t(1730, 'TUBELESS', 40); h = np.asarray(im.filter(ImageFilter.GaussianBlur(1.6)), float) / 255
    gx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * 3.2; gy = -(np.roll(h, -1, 0) - np.roll(h, 1, 0)) * 3.2; nn = np.stack([-gx, -gy, np.ones_like(h)], 2); nn /= np.linalg.norm(nn, axis=2, keepdims=True); save(Image.fromarray(((nn * .5 + .5) * 255).astype(np.uint8)).resize((1024, 96), Image.LANCZOS), 'tire_sidewall_n')
    c = (.085 + .05 * (h - .35))[..., None] * np.array([1, 1, 1.03]); save(Image.fromarray((np.clip(c, 0, 1) * 255 * 1.6).astype(np.uint8)).resize((1024, 96), Image.LANCZOS), 'tire_sidewall')
def same():
    """The number plate of the country and the little picture of the far model are the same on every Kasai."""
    for n in ('plate', 'far_far_trim'): shutil.copyfile(os.path.join(HERE, 'textures', 'loaf', n + '.png'), os.path.join(OUT, n + '.png'))
if __name__ == '__main__':
    for f in (gauges, labels, cloth, sidewall, same): f()
