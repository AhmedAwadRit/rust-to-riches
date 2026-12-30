"""Draws the small pictures of the Loaf that differ from the shared ones: instruments, type plate, stickers, number plate, seat cloth, tire. Run with any Python that has Pillow and numpy."""
import os, math, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'textures', 'loaf'); os.makedirs(OUT, exist_ok=True)
F = lambda s: ImageFont.truetype('C:/Windows/Fonts/bahnschrift.ttf', s)
IV, YE, RED, DIM = (238, 236, 226), (232, 186, 62), (214, 58, 44), (156, 158, 154)
def save(im, n):
    w, h = (2 ** round(math.log2(v)) for v in im.size); im = im.resize((w, h), Image.LANCZOS) if (w, h) != im.size else im; im.save(os.path.join(OUT, n + '.png'), optimize=True)
def text(d, p, t, f, c, a='mm'): d.text(p, t, font=f, fill=c, anchor=a)
def gauges():
    """One big round speedometer in the middle, two small half dials at the left, a block of warning lamps at the right. Places are those of loaf_dash.cluster, in meters."""
    W, H = 1024, 304; k = 2 * W / .33; im = Image.new('RGB', (W * 2, H * 2), (17, 18, 18)); d = ImageDraw.Draw(im); P = lambda x, y: ((x / .33 + .5) * W * 2, (.5 - (y + .003) / .098) * H * 2)
    def dial(cx, cy, r, a0, a1, n, sub, labels, fs, red=None, rl=.66):
        c = P(cx, cy)
        for i in range(n * sub + 1):
            t = i / (n * sub); a = math.radians(a0 + (a1 - a0) * t); big = i % sub == 0; r0, r1 = r * k * .97, r * k * (.83 if big else .90); d.line([(c[0] + r0 * math.cos(a), c[1] - r0 * math.sin(a)), (c[0] + r1 * math.cos(a), c[1] - r1 * math.sin(a))], fill=RED if red is not None and t >= red else IV, width=8 if big else 3)
        for i, l in enumerate(labels): a = math.radians(a0 + (a1 - a0) * i / max(1, len(labels) - 1)); q = r * k * rl; text(d, (c[0] + q * math.cos(a), c[1] - q * math.sin(a)), l, F(fs), IV)
        return c
    c = dial(0, -.002, .0415, 218, -38, 8, 2, [str(i * 20) for i in range(9)], 38); text(d, (c[0], c[1] - .0135 * k), 'km/h', F(28), YE)
    b = (c[0] - 92, c[1] + 66, c[0] + 92, c[1] + 110); d.rectangle(b, fill=(5, 5, 5), outline=(80, 80, 80), width=2)
    for i, ch in enumerate('211907'): x = b[0] + 16 + i * 30.5; text(d, (x, (b[1] + b[3]) / 2), ch, F(34), IV); d.line([(x + 15, b[1] + 3), (x + 15, b[3] - 3)], fill=(50, 50, 50), width=2)
    for x0, x1 in ((-.155, -.058), (.058, .155)): a, b = P(x0, .040), P(x1, -.046); d.rounded_rectangle((*a, *b), 22, outline=(92, 94, 92), width=4)
    for cy, a, bb, nm in ((.014, 'C', 'H', 'TEMP'), (-.026, 'E', 'F', 'FUEL')):
        q = dial(-.105, cy, .0245, 158, 22, 4, 2, [], 20, .80 if nm == 'TEMP' else None); text(d, (q[0] - .0290 * k, q[1] - .0035 * k), a, F(30), RED if nm == 'FUEL' else IV); text(d, (q[0] + .0290 * k, q[1] - .0035 * k), bb, F(30), RED if nm == 'TEMP' else IV); text(d, (q[0], q[1] + 24), nm, F(19), DIM)
    for i, s in enumerate(('OIL', 'CHARGE', 'TEMP', 'BRAKE', 'BEAM', 'TURN')): x, y = P(.0805 + .026 * (i % 3), .0315 - .036 * (i // 3)); text(d, (x, y), s, F(21), DIM)
    text(d, P(.106, -.036), 'LOAF', F(26), YE); save(im.resize((W, H), Image.LANCZOS), 'face_gauges')
def plate():
    W, H = 1024, 217; im = Image.new('RGB', (W, H), (226, 223, 208)); d = ImageDraw.Draw(im); d.rounded_rectangle((8, 8, W - 9, H - 9), 16, outline=(25, 25, 28), width=6); d.rectangle((20, 20, 92, H - 21), fill=(196, 92, 40)); text(d, (56, 160), 'CM', F(44), (240, 236, 222)); p = [(56 + 24 * math.sin(a), 78 - 24 * math.cos(a)) for a in np.arange(6) * math.pi / 3]; d.polygon(p, outline=(240, 236, 222), width=5); text(d, (560, H / 2 + 4), 'LF 2207 B', F(168), (22, 23, 26)); save(im.resize((512, 108), Image.LANCZOS), 'plate')
def labels():
    im = Image.new('RGB', (512, 130), (176, 178, 178)); d = ImageDraw.Draw(im); [text(d, (22, y), t, F(s), (28, 28, 30), 'lm') for y, t, s in ((26, 'KASAI MOTOR CO., LTD.', 34), (66, 'KS1 LF11V 00 207734', 34), (104, 'LOAF 1.1   1410 kg   690 / 780', 24))]; save(im.resize((256, 65), Image.LANCZOS), 'label_vin')
    W, H = 1024, 640; im = Image.new('RGB', (W, H), (226, 222, 206)); d = ImageDraw.Draw(im); K = (30, 30, 32); d.rectangle((0, 0, W, 84), fill=(28, 66, 104)); text(d, (30, 43), 'SERVICE   LOAF 1.1', F(56), (246, 240, 226), 'lm'); text(d, (W - 30, 43), 'KASAI', F(44), (246, 240, 226), 'rm')
    for i, (a, b) in enumerate((('ENGINE OIL  15W-40', '4.0 L'), ('COOLANT  -25 C', '5.0 L'), ('SPARK PLUG GAP', '0.7 mm'), ('VALVES, COLD', '0.20 / 0.25'))): text(d, (30, 116 + i * 53), a, F(42), K, 'lm'); text(d, (W - 30, 116 + i * 53), b, F(42), K, 'rm'); d.line([(30, 143 + i * 53), (W - 30, 143 + i * 53)], fill=(150, 146, 134), width=2)
    d.rectangle((0, 320, W, H), fill=(232, 230, 222)); d.rectangle((0, 320, W, 408), fill=(150, 44, 30)); text(d, (W / 2, 366), '145/70 R 12    TIRES COLD', F(58), (240, 238, 230))
    for i, r in enumerate((('', 'FRONT', 'REAR'), ('EMPTY', '1.9 bar', '2.0 bar'), ('450 kg', '2.0 bar', '2.8 bar'))):
        for k, t in enumerate(r): text(d, ((170, 480, 810)[k], 446 + i * 68), t, F(58), K)
    save(im.resize((512, 256), Image.LANCZOS), 'label_notes')
def cloth():
    """Seat cloth, 16 cm repeat: gray-brown tweed with narrow stripes, made not to show dirt."""
    n = 512; y, x = np.mgrid[0:n, 0:n]; r = np.random.default_rng(21); w = ((x // 3 + y // 3) % 2) * .5 + ((x // 3 + y // 6) % 4 == 0) * .6; base = np.stack([.205 + .05 * w, .190 + .046 * w, .168 + .040 * w], 2) * (1 + .26 * (r.random((n, n, 1)) - .5))
    for c, wd, col in ((64, 7, (.60, .42, .12)), (84, 3, (.09, .22, .30)), (192, 3, (.09, .22, .30)), (320, 7, (.60, .42, .12)), (340, 3, (.09, .22, .30)), (448, 3, (.09, .22, .30))): k = np.abs(x - c) < wd; base[k] = base[k] * .45 + np.array(col) * .5 * (.8 + .4 * ((y[k] // 3) % 2))[:, None]
    save(Image.fromarray((np.clip(base, 0, 1) ** (1 / 1.35) * 255).astype(np.uint8)).resize((256, 256), Image.LANCZOS), 'fabric_seat')
def sidewall():
    W, H = 2048, 192; im = Image.new('L', (W, H), 90); d = ImageDraw.Draw(im)
    for y, t, c in ((26, 5, 150), (166, 5, 140), (38, 2, 120), (154, 2, 120)): d.rectangle((0, y - t // 2, W, y + t // 2), fill=c)
    for x in range(0, W, 14): d.line([(x, 170), (x + 6, 184)], fill=130, width=5)
    def t(x, s, f, tr=6):
        for ch in s: d.text((x, 96), ch, font=F(f), fill=205, anchor='lm'); x += d.textlength(ch, font=F(f)) + tr
    t(110, 'TANUKI', 100, 14); t(660, '145 / 70 R 12  78 T', 62); t(1300, 'CARGO', 88, 14); t(1740, 'TUBELESS', 40); h = np.asarray(im.filter(ImageFilter.GaussianBlur(1.6)), float) / 255
    gx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * 3.2; gy = -(np.roll(h, -1, 0) - np.roll(h, 1, 0)) * 3.2; nn = np.stack([-gx, -gy, np.ones_like(h)], 2); nn /= np.linalg.norm(nn, axis=2, keepdims=True); save(Image.fromarray(((nn * .5 + .5) * 255).astype(np.uint8)).resize((1024, 96), Image.LANCZOS), 'tire_sidewall_n')
    c = (.085 + .05 * (h - .35))[..., None] * np.array([1, 1, 1.03]); save(Image.fromarray((np.clip(c, 0, 1) * 255 * 1.6).astype(np.uint8)).resize((1024, 96), Image.LANCZOS), 'tire_sidewall')
for f in (gauges, plate, labels, cloth, sidewall): f()
