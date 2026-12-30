"""Draws the small pictures of the Hauler that differ from the shared ones: instruments, plate, type plate, stickers, seat cloth, tire. Run with any Python that has Pillow and numpy."""
import os, math, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'textures', 'hauler'); os.makedirs(OUT, exist_ok=True)
F = lambda s: ImageFont.truetype('C:/Windows/Fonts/bahnschrift.ttf', s)
CR, OR, DIM, RED = (232, 222, 192), (226, 118, 40), (150, 142, 122), (206, 58, 40)
def save(im, n):
    w, h = (2 ** round(math.log2(v)) for v in im.size); im = im.resize((w, h), Image.LANCZOS) if (w, h) != im.size else im; im.save(os.path.join(OUT, n + '.png'), optimize=True)
def text(d, p, t, f, c, a='mm'): d.text(p, t, font=f, fill=c, anchor=a)
def gauges():
    """Speedometer in the middle, fuel and temperature beside it, warning lamps between. Places are those of hauler_dash: DIAL, LAMP_AT, PANEL."""
    PW, PH = .384, .124; W, H = 1024, 330; k = 2 * W / PW; im = Image.new('RGB', (W * 2, H * 2), (17, 15, 13)); d = ImageDraw.Draw(im); P = lambda x, y: ((x / PW + .5) * W * 2, (.5 - y / PH) * H * 2)
    def dial(cx, cy, r, a0, a1, n, sub, labels, fs, red=None, rl=.66):
        c = P(cx, cy); d.ellipse((c[0] - r * k, c[1] - r * k, c[0] + r * k, c[1] + r * k), fill=(9, 8, 7))
        if red is not None: b = r * k * .925; d.arc((c[0] - b, c[1] - b, c[0] + b, c[1] + b), -(a0 + (a1 - a0) * red[0]) if a1 > a0 else -(a0 + (a1 - a0) * red[0]), -(a0 + (a1 - a0) * red[1]), fill=RED, width=9)
        for i in range(n * sub + 1): t = i / (n * sub); a = math.radians(a0 + (a1 - a0) * t); big = i % sub == 0; r0, r1 = r * k * .96, r * k * (.80 if big else .88); d.line([(c[0] + r0 * math.cos(a), c[1] - r0 * math.sin(a)), (c[0] + r1 * math.cos(a), c[1] - r1 * math.sin(a))], fill=CR, width=8 if big else 3)
        for i, l in enumerate(labels): a = math.radians(a0 + (a1 - a0) * i / max(1, len(labels) - 1)); q = r * k * rl; text(d, (c[0] + q * math.cos(a), c[1] - q * math.sin(a)), l, F(fs), CR)
        return c
    c = dial(0, 0, .0440, 218, -38, 8, 2, [str(i * 20) for i in range(9)], 36, None, .63); text(d, (c[0], c[1] - .0130 * k), 'km/h', F(26), OR)
    b = (c[0] - 88, c[1] + 58, c[0] + 88, c[1] + 100); d.rectangle(b, fill=(4, 4, 4), outline=(80, 76, 66), width=2)
    for i, ch in enumerate('268841'): x = b[0] + 15 + i * 29.2; text(d, (x, (b[1] + b[3]) / 2), ch, F(33), CR); d.line([(x + 14, b[1] + 3), (x + 14, b[3] - 3)], fill=(48, 46, 40), width=2)
    for x, a, m_, e, nm, red in ((-.1220, 'E', '½', 'F', 'FUEL', (0, .12)), (.1220, 'C', '', 'H', 'TEMP', (.84, 1))): c = dial(x, 0, .0370, 210, -30, 4, 2, [], 20, red); q = .0230 * k; [text(d, (c[0] + q * math.cos(math.radians(g)), c[1] - q * math.sin(math.radians(g))), t, F(38), CR) for g, t in ((210, a), (90, m_), (-30, e))]; text(d, (c[0], c[1] + .0215 * k), nm, F(26), OR)
    for (x, y), s in zip(((-.0645, .0330), (-.0645, 0), (-.0645, -.0330), (.0645, .0330), (.0645, 0), (.0645, -.0330)), ('OIL', 'CHARGE', 'TEMP', 'BRAKE', 'BEAM', 'TURN')): text(d, (P(x, y)[0], P(x, y)[1] - .0092 * k), s, F(21), DIM)
    save(im.resize((W, H), Image.LANCZOS), 'face_gauges')
def plate():
    W, H = 1024, 217; im = Image.new('RGB', (W, H), (228, 226, 214)); d = ImageDraw.Draw(im); d.rounded_rectangle((8, 8, W - 9, H - 9), 16, outline=(25, 25, 28), width=6); d.rectangle((20, 20, 92, H - 21), fill=(196, 92, 40)); text(d, (56, 160), 'CM', F(44), (240, 236, 222)); p = [(56 + 24 * math.sin(a), 78 - 24 * math.cos(a)) for a in np.arange(6) * math.pi / 3]; d.polygon(p, outline=(240, 236, 222), width=5); text(d, (560, H / 2 + 4), 'HR 8150 S', F(168), (22, 23, 26)); save(im.resize((512, 108), Image.LANCZOS), 'plate')
def labels():
    im = Image.new('RGB', (512, 130), (176, 176, 172)); d = ImageDraw.Draw(im); [text(d, (22, y), t, F(s), (28, 28, 30), 'lm') for y, t, s in ((26, 'STALLARD MOTOR WORKS', 34), (66, 'ST7 HR50V 00 418226', 34), (104, 'HAULER V8   2650 kg   1210 / 1520', 24))]; save(im.resize((256, 65), Image.LANCZOS), 'label_vin')
    W, H = 1024, 640; im = Image.new('RGB', (W, H), (226, 218, 196)); d = ImageDraw.Draw(im); K = (32, 28, 24); d.rectangle((0, 0, W, 84), fill=(158, 74, 28)); text(d, (30, 43), 'SERVICE   HAULER V8', F(56), (246, 238, 218), 'lm'); text(d, (W - 30, 43), 'STALLARD', F(44), (246, 238, 218), 'rm')
    for i, (a, b) in enumerate((('ENGINE OIL  15W-40', '5.0 L'), ('COOLANT  -25 C', '14.0 L'), ('SPARK PLUG GAP', '0.9 mm'), ('REAR AXLE OIL  80W-90', '2.0 L'))): text(d, (30, 116 + i * 53), a, F(42), K, 'lm'); text(d, (W - 30, 116 + i * 53), b, F(42), K, 'rm'); d.line([(30, 143 + i * 53), (W - 30, 143 + i * 53)], fill=(152, 142, 120), width=2)
    d.rectangle((0, 320, W, H), fill=(232, 228, 214)); d.rectangle((0, 320, W, 408), fill=(52, 44, 38)); text(d, (W / 2, 366), '235/75 R 15    TIRES COLD', F(58), (240, 234, 220))
    for i, r in enumerate((('', 'FRONT', 'REAR'), ('EMPTY', '2.2 bar', '2.2 bar'), ('700 kg', '2.4 bar', '3.2 bar'))):
        for j, t in enumerate(r): text(d, ((170, 480, 810)[j], 446 + i * 68), t, F(58), K)
    save(im.resize((512, 256), Image.LANCZOS), 'label_notes')
def cloth():
    """Seat cloth, 16 cm repeat: a saddle blanket, coarse brown weave with bands of cream, rust and dark brown."""
    n = 512; y, x = np.mgrid[0:n, 0:n]; r = np.random.default_rng(47); w = ((x // 4 + y // 4) % 2) * .6 + ((x // 4) % 3 == 0) * .3; base = np.array([.205, .128, .076]) * (1 + .34 * w)[..., None] * (1 + .30 * (r.random((n, n, 1)) - .5))
    for c, wd, col in ((128, 30, (.42, .33, .20)), (92, 5, (.42, .13, .035)), (164, 5, (.42, .13, .035)), (128, 7, (.075, .042, .026)), (384, 12, (.075, .042, .026)), (384, 4, (.42, .33, .20))): k = np.abs(y - c) < wd; base[k] = base[k] * .30 + np.array(col) * .75 * (.78 + .44 * (((x[k] // 4 + y[k] // 4) % 2)))[:, None] * (1 + .24 * (r.random((k.sum(), 1)) - .5))
    save(Image.fromarray((np.clip(base, 0, 1) ** (1 / 1.35) * 255).astype(np.uint8)).resize((256, 256), Image.LANCZOS), 'fabric_seat')
def sidewall():
    W, H = 2048, 192; im = Image.new('L', (W, H), 90); d = ImageDraw.Draw(im)
    for y, t, c in ((24, 6, 155), (168, 6, 140), (38, 2, 120), (154, 2, 120)): d.rectangle((0, y - t // 2, W, y + t // 2), fill=c)
    for x in range(0, W, 26): d.polygon([(x, 172), (x + 13, 172), (x + 9, 190), (x - 4, 190)], fill=135)
    def t(x, s, f, tr=6):
        for ch in s: d.text((x, 96), ch, font=F(f), fill=205, anchor='lm'); x += d.textlength(ch, font=F(f)) + tr
    t(80, 'BOULDER', 100, 12); t(660, '235 / 75 R 15  105 S', 62); t(1300, 'RIDGE  A/T', 84, 10); t(1810, 'TUBELESS', 40); h = np.asarray(im.filter(ImageFilter.GaussianBlur(1.6)), float) / 255
    gx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * 3.2; gy = -(np.roll(h, -1, 0) - np.roll(h, 1, 0)) * 3.2; nn = np.stack([-gx, -gy, np.ones_like(h)], 2); nn /= np.linalg.norm(nn, axis=2, keepdims=True); save(Image.fromarray(((nn * .5 + .5) * 255).astype(np.uint8)).resize((1024, 96), Image.LANCZOS), 'tire_sidewall_n')
    c = (.085 + .05 * (h - .35))[..., None] * np.array([1, 1, 1.03]); save(Image.fromarray((np.clip(c, 0, 1) * 255 * 1.6).astype(np.uint8)).resize((1024, 96), Image.LANCZOS), 'tire_sidewall')
if __name__ == '__main__':
    for f in (gauges, plate, labels, cloth, sidewall): f()
