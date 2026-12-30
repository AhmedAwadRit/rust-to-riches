"""Draws the small pictures of the Brute that differ from the shared ones: four round dials, plate, type plate, stickers, stitched seat vinyl, tire. Run with any Python that has Pillow and numpy."""
import os, shutil, numpy as np
import hauler_textures as H
from hauler_textures import *
H.OUT = OUT = os.path.join(os.path.dirname(H.OUT), 'brute'); os.makedirs(OUT, exist_ok=True); IV, GR = (236, 230, 212), (118, 176, 150)
def gauges():
    """Speed and engine speed large in the middle, fuel and temperature small outside, three lamps under each small one. Places are those of brute_dash: DIAL, LAMP_AT, PANEL."""
    PW, PH = .410, .132; W, H_ = 1024, 330; k = 2 * W / PW; im = Image.new('RGB', (W * 2, H_ * 2), (20, 19, 18)); d = ImageDraw.Draw(im); P = lambda x, y: ((x / PW + .5) * W * 2, (.5 - y / PH) * H_ * 2)
    def dial(cx, cy, r, a0, a1, n, sub, labels, fs, red=None, rl=.66):
        c = P(cx, cy); q = r * k; d.ellipse((c[0] - q, c[1] - q, c[0] + q, c[1] + q), fill=(8, 9, 9)); b = q * .955; d.ellipse((c[0] - b, c[1] - b, c[0] + b, c[1] + b), outline=GR, width=3)
        if red is not None: b = q * .915; d.arc((c[0] - b, c[1] - b, c[0] + b, c[1] + b), -(a0 + (a1 - a0) * red[0]), -(a0 + (a1 - a0) * red[1]), fill=RED, width=13)
        for i in range(n * sub + 1): t = i / (n * sub); a = math.radians(a0 + (a1 - a0) * t); big = i % sub == 0; r0, r1 = q * .94, q * (.78 if big else .86); d.line([(c[0] + r0 * math.cos(a), c[1] - r0 * math.sin(a)), (c[0] + r1 * math.cos(a), c[1] - r1 * math.sin(a))], fill=IV, width=8 if big else 3)
        for i, l in enumerate(labels): a = math.radians(a0 + (a1 - a0) * i / max(1, len(labels) - 1)); text(d, (c[0] + q * rl * math.cos(a), c[1] - q * rl * math.sin(a)), l, F(fs), IV)
        return c
    c = dial(-.0625, 0, .0530, 218, -38, 12, 2, [str(i * 20) for i in range(13)], 34, None, .63); text(d, (c[0], c[1] - .0150 * k), 'km/h', F(26), GR)
    b = (c[0] - 88, c[1] + 62, c[0] + 88, c[1] + 104); d.rectangle(b, fill=(4, 4, 4), outline=(80, 76, 66), width=2)
    for i, ch in enumerate('093517'): x = b[0] + 15 + i * 29.2; text(d, (x, (b[1] + b[3]) / 2), ch, F(33), IV); d.line([(x + 14, b[1] + 3), (x + 14, b[3] - 3)], fill=(48, 46, 40), width=2)
    c = dial(.0625, 0, .0530, 218, -38, 7, 5, [str(i) for i in range(8)], 52, (.80, 1), .62); text(d, (c[0], c[1] - .0150 * k), 'x 1000', F(26), GR); text(d, (c[0], c[1] + .0230 * k), 'rpm', F(28), GR)
    for x, a, m_, e, nm, red in ((-.1620, 'E', '½', 'F', 'FUEL', (0, .12)), (.1620, 'C', '', 'H', 'TEMP', (.84, 1))): c = dial(x, .0150, .0315, 210, -30, 4, 2, [], 20, red); q = .0190 * k; [text(d, (c[0] + q * math.cos(math.radians(g)), c[1] - q * math.sin(math.radians(g))), t, F(36), IV) for g, t in ((210, a), (90, m_), (-30, e))]; text(d, (c[0], c[1] + .0180 * k), nm, F(24), GR)
    for (x, y), s in zip(((-.1860, -.0440), (-.1620, -.0440), (-.1380, -.0440), (.1380, -.0440), (.1620, -.0440), (.1860, -.0440)), ('OIL', 'CHARGE', 'BRAKE', 'TEMP', 'BEAM', 'TURN')): text(d, (P(x, y)[0], P(x, y)[1] + .0088 * k), s, F(20), DIM)
    save(im.resize((W, H_), Image.LANCZOS), 'face_gauges')
def plate():
    W, H_ = 1024, 217; im = Image.new('RGB', (W, H_), (228, 226, 214)); d = ImageDraw.Draw(im); d.rounded_rectangle((8, 8, W - 9, H_ - 9), 16, outline=(25, 25, 28), width=6); d.rectangle((20, 20, 92, H_ - 21), fill=(196, 92, 40)); text(d, (56, 160), 'CM', F(44), (240, 236, 222)); p = [(56 + 24 * math.sin(a), 78 - 24 * math.cos(a)) for a in np.arange(6) * math.pi / 3]; d.polygon(p, outline=(240, 236, 222), width=5); text(d, (560, H_ / 2 + 4), 'BR 7000 S', F(168), (22, 23, 26)); save(im.resize((512, 108), Image.LANCZOS), 'plate')
def labels():
    im = Image.new('RGB', (512, 130), (176, 176, 172)); d = ImageDraw.Draw(im); [text(d, (22, y), t, F(s), (28, 28, 30), 'lm') for y, t, s in ((26, 'STALLARD MOTOR WORKS', 34), (66, 'ST1 BR70V 00 052968', 34), (104, 'BRUTE V8   2080 kg   1080 / 1010', 24))]; save(im.resize((256, 65), Image.LANCZOS), 'label_vin')
    W, H_ = 1024, 640; im = Image.new('RGB', (W, H_), (226, 218, 196)); d = ImageDraw.Draw(im); K = (32, 28, 24); d.rectangle((0, 0, W, 84), fill=(38, 40, 44)); text(d, (30, 43), 'SERVICE   BRUTE V8', F(56), (246, 238, 218), 'lm'); text(d, (W - 30, 43), 'STALLARD', F(44), (246, 238, 218), 'rm')
    for i, (a, b) in enumerate((('ENGINE OIL  15W-40', '5.0 L'), ('COOLANT  -25 C', '14.0 L'), ('SPARK PLUG GAP', '0.9 mm'), ('LEADED FUEL ONLY', 'A LOT OF IT'))): text(d, (30, 116 + i * 53), a, F(42), K, 'lm'); text(d, (W - 30, 116 + i * 53), b, F(42), K, 'rm'); d.line([(30, 143 + i * 53), (W - 30, 143 + i * 53)], fill=(152, 142, 120), width=2)
    d.rectangle((0, 320, W, H_), fill=(232, 228, 214)); d.rectangle((0, 320, W, 408), fill=(38, 40, 44)); text(d, (W / 2, 366), '225/70 R 15    TIRES COLD', F(58), (240, 234, 220))
    for i, r in enumerate((('', 'FRONT', 'REAR'), ('2 UP', '2.0 bar', '1.9 bar'), ('4 UP', '2.1 bar', '2.2 bar'))):
        for j, t in enumerate(r): text(d, ((170, 480, 810)[j], 446 + i * 68), t, F(58), K)
    save(im.resize((512, 256), Image.LANCZOS), 'label_notes')
def cloth():
    """Seat covers, 16 cm repeat: saddle brown vinyl with rows of small air holes and a fine grain."""
    n = 512; y, x = np.mgrid[0:n, 0:n]; r = np.random.default_rng(68); g = np.asarray(Image.fromarray((r.random((n, n)) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.3)), float) / 255; big = np.asarray(Image.fromarray((np.tile(r.random((16, 16)), (3, 3)) * 255).astype(np.uint8)).resize((n * 3, n * 3), Image.BICUBIC), float)[n:2 * n, n:2 * n] / 255
    base = np.array([.255, .118, .052]) * (1 + 1.1 * (g - .5) + .16 * (big - .5))[..., None]; p = 32; dx, dy = (x + (y // (p // 2) % 2) * (p // 2)) % p - p / 2, y % (p // 2) - p / 4; k = np.clip((3.4 - np.hypot(dx, dy)) / 1.6, 0, 1)[..., None]; base = base * (1 - .82 * k)
    save(Image.fromarray((np.clip(base, 0, 1) ** (1 / 1.35) * 255).astype(np.uint8)).resize((256, 256), Image.LANCZOS), 'fabric_seat')
def sidewall():
    """Black tire with raised cream letters, as on every poster of the time."""
    W, H_ = 2048, 192; im = Image.new('L', (W, H_), 90); wh = Image.new('L', (W, H_), 0); d, e = ImageDraw.Draw(im), ImageDraw.Draw(wh)
    for y, t, c in ((24, 6, 155), (168, 6, 140), (38, 2, 120), (154, 2, 120)): d.rectangle((0, y - t // 2, W, y + t // 2), fill=c)
    def t(x, s, f, tr=6, bright=False):
        for ch in s:
            d.text((x, 96), ch, font=F(f), fill=205, anchor='lm')
            if bright: e.text((x, 96), ch, font=F(f), fill=255, anchor='lm')
            x += d.textlength(ch, font=F(f)) + tr
    t(80, 'BOULDER', 108, 14, True); t(650, '225 / 70 R 15  100 H', 52); t(1210, 'WIDE  70', 100, 12, True); t(1800, 'TUBELESS', 38); h = np.asarray(im.filter(ImageFilter.GaussianBlur(1.6)), float) / 255
    gx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * 3.2; gy = -(np.roll(h, -1, 0) - np.roll(h, 1, 0)) * 3.2; nn = np.stack([-gx, -gy, np.ones_like(h)], 2); nn /= np.linalg.norm(nn, axis=2, keepdims=True); save(Image.fromarray(((nn * .5 + .5) * 255).astype(np.uint8)).resize((1024, 96), Image.LANCZOS), 'tire_sidewall_n')
    w = np.asarray(wh.filter(ImageFilter.GaussianBlur(.8)), float)[..., None] / 255; c = (.085 + .05 * (h - .35))[..., None] * np.array([1, 1, 1.03]) * 1.6; c = c * (1 - w) + np.array([.80, .77, .68]) * w; save(Image.fromarray((np.clip(c, 0, 1) * 255).astype(np.uint8)).resize((1024, 96), Image.LANCZOS), 'tire_sidewall')
if __name__ == '__main__':
    for f in (gauges, plate, labels, cloth, sidewall): f()
