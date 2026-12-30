"""Draws the small pictures of the Pico: gauges, radio, heater, plates, labels, seat cloth, tire sidewall. Run with any Python that has Pillow and numpy."""
import os, math, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'textures'); os.makedirs(OUT, exist_ok=True)
F = lambda s, b=True: ImageFont.truetype('C:/Windows/Fonts/bahnschrift.ttf', s)
IV, OR, RED, DIM = (236, 232, 220), (240, 120, 45), (214, 58, 44), (150, 150, 146)
def save(im, n):
    w, h = (2 ** round(math.log2(v)) for v in im.size); im = im.resize((w, h), Image.LANCZOS) if (w, h) != im.size else im; im.save(os.path.join(OUT, n + '.png'), optimize=True)
def text(d, p, t, f, c, a='mm'): d.text(p, t, font=f, fill=c, anchor=a)
def gauges():
    W, H = 1024, 304; S = 4; k = 1024 / .33; im = Image.new('RGB', (W * 2, H * 2), (13, 14, 15)); d = ImageDraw.Draw(im); P = lambda x, y: ((x / .33 + .5) * W * 2, (.5 - (y + .003) / .098) * H * 2); K = k * 2
    def dial(cx, cy, r, a0, a1, n, sub, labels, fs, red=None, rl=.66):
        c = P(cx, cy)
        for i in range(n * sub + 1):
            t = i / (n * sub); a = math.radians(a0 + (a1 - a0) * t); big = i % sub == 0; r0, r1 = r * K * .97, r * K * (.84 if big else .90); col = RED if red is not None and t >= red else IV
            d.line([(c[0] + r0 * math.cos(a), c[1] - r0 * math.sin(a)), (c[0] + r1 * math.cos(a), c[1] - r1 * math.sin(a))], fill=col, width=6 if big else 3)
        for i, l in enumerate(labels): a = math.radians(a0 + (a1 - a0) * i / max(1, len(labels) - 1)); q = r * K * rl; text(d, (c[0] + q * math.cos(a), c[1] - q * math.sin(a)), l, F(fs), IV)
        return c
    c = dial(-.082, -.002, .0415, 218, -38, 8, 4, ['0', '20', '40', '60', '80', '100', '120', '140', '160'], 34); text(d, (c[0], c[1] - .0125 * K), 'km/h', F(26), DIM); text(d, (c[0], c[1] - .0215 * K) if 0 else (c[0], c[1] - .0215 * K), 'FAZZARI', F(18), OR)
    b = (c[0] - 92, c[1] + 66, c[0] + 92, c[1] + 110); d.rectangle(b, fill=(5, 5, 5), outline=(70, 70, 70), width=2)
    for i, ch in enumerate('084316'): x = b[0] + 16 + i * 30.5; d.rectangle((x - 13, b[1] + 4, x + 13, b[3] - 4), fill=(232, 228, 214) if i == 5 else (18, 18, 18)); text(d, (x, (b[1] + b[3]) / 2), ch, F(34), (20, 20, 20) if i == 5 else IV)
    c = P(.062, -.002); d.ellipse((c[0] - .0415 * K, c[1] - .0415 * K, c[0] + .0415 * K, c[1] + .0415 * K), outline=(60, 60, 60), width=3)
    for cy, a, bb, nm in ((.012, 'C', 'H', 'temp'), (-.022, 'E', 'F', 'fuel')):
        q = dial(.062, cy, .0225, 158, 22, 4, 2, [], 20, .80 if nm == 'temp' else None); text(d, (q[0] - .0250 * K, q[1] - .0045 * K), a, F(26), RED if nm == 'fuel' else IV); text(d, (q[0] + .0250 * K, q[1] - .0045 * K), bb, F(26), RED if nm == 'temp' else IV)
        if nm == 'temp': x, y = q[0], q[1] - 2; d.line([(x, y - 14), (x, y + 8)], fill=IV, width=5); d.ellipse((x - 7, y + 2, x + 7, y + 16), fill=IV); [d.line([(x + 4, y - 12 + i * 7), (x + 13, y - 12 + i * 7)], fill=IV, width=3) for i in range(3)]
        else: x, y = q[0], q[1] + 20; d.rectangle((x - 10, y - 12, x + 5, y + 12), fill=IV); d.rectangle((x - 7, y - 9, x + 2, y - 2), fill=(13, 14, 15)); d.line([(x + 5, y - 6), (x + 12, y - 1), (x + 12, y + 9)], fill=IV, width=3)
    for i, s in enumerate(('OIL', 'BAT', 'TEMP', 'BRAKE', 'BEAM', 'TURN')): x, y = P(-.0375 + i * .0150, -.0310); text(d, (x, y), s, F(17), DIM)
    save(im.resize((W, H), Image.LANCZOS), 'face_gauges')
def heater():
    W, H = 512, 108; im = Image.new('RGB', (W * 2, H * 2), (20, 21, 22)); d = ImageDraw.Draw(im); k = W * 2 / .22; P = lambda x, y: ((x / .22 + .5) * W * 2, (.5 - (y - .001) / .046) * H * 2)
    for y, a, b in ((.011, (90, 140, 200), RED), (-.004, DIM, IV)):
        for i in range(40): t = i / 39; x0, y0 = P(-.060 + .116 * t, y + .0062); d.rectangle((x0 - 9, y0 - 3, x0 + 9, y0 + 3), fill=tuple(int(a[j] + (b[j] - a[j]) * t) for j in range(3)))
    for x, y, s in ((-.082, .011, 'TEMP'), (-.082, -.004, 'AIR'), (-.060, -.0155, 'FEET'), (-.002, -.0155, 'FACE'), (.054, -.0155, 'GLASS'), (.088, .0175, '0'), (.0705, .004, '1'), (.1035, .004, '2'), (.088, -.0175, 'FAN')): text(d, P(x, y), s, F(20), IV)
    save(im.resize((W, H), Image.LANCZOS), 'face_heater')
def radio():
    W, H = 512, 158; im = Image.new('RGB', (W * 2, H * 2), (24, 24, 25)); d = ImageDraw.Draw(im); P = lambda x, y: ((x / .185 + .5) * W * 2, (.5 - y / .057) * H * 2)
    a, b = P(-.051, .0125), P(.051, -.0005); d.rectangle((*a, *b), fill=(6, 10, 9)); 
    for i in range(27): x, y = P(-.047 + .094 * i / 26, .0035); d.line([(x, y), (x, y - (14 if i % 5 else 24))], fill=(120, 200, 150), width=2)
    for i, s in enumerate(('88', '92', '96', '100', '104', '108')): text(d, P(-.045 + .018 * i, .0098), s, F(20), (150, 220, 170))
    for i, s in enumerate(('LW', 'MW', 'FM1', 'FM2', 'TP')): text(d, P(-.036 + i * .018, -.0085), s, F(17), DIM)
    text(d, P(0, .0205), 'MARINA  STEREO  CR-14', F(26), IV); text(d, P(-.076, -.0195), 'VOL', F(18), DIM); text(d, P(.076, -.0195), 'TUNE', F(18), DIM); save(im.resize((W, H), Image.LANCZOS), 'face_radio')
def knob():
    im = Image.new('RGB', (256, 256), (22, 22, 23)); d = ImageDraw.Draw(im); xs = (70, 128, 186)
    for x in xs[:2]: d.line([(x, 76), (x, 180)], fill=IV, width=7)
    d.line([(186, 76), (186, 180)], fill=IV, width=7); d.line([(70, 128), (186, 128)], fill=IV, width=7)
    for t, p in (('1', (70, 52)), ('2', (70, 204)), ('3', (128, 48)), ('4', (128, 208)), ('5', (186, 52)), ('R', (186, 204))): text(d, p, t, F(38), OR if t == 'R' else IV)
    save(im.resize((128, 128), Image.LANCZOS), 'face_knob')
def plate():
    W, H = 1024, 217; im = Image.new('RGB', (W, H), (226, 223, 208)); d = ImageDraw.Draw(im); d.rounded_rectangle((8, 8, W - 9, H - 9), 16, outline=(25, 25, 28), width=6); d.rectangle((20, 20, 92, H - 21), fill=(196, 92, 40)); text(d, (56, 160), 'CM', F(44), (240, 236, 222))
    p = [(56 + 24 * math.sin(a), 78 - 24 * math.cos(a)) for a in np.arange(6) * math.pi / 3]; d.polygon(p, outline=(240, 236, 222), width=5); text(d, (560, H / 2 + 4), 'PC 4186 K', F(168), (22, 23, 26)); im = im.resize((512, 108), Image.LANCZOS); save(im, 'plate')
def labels():
    im = Image.new('RGB', (512, 328), (186, 48, 30)); d = ImageDraw.Draw(im); d.rectangle((0, 210, 512, 328), fill=(236, 230, 214)); text(d, (256, 78), 'NORVA', F(104), (244, 238, 222)); text(d, (256, 160), 'STARTER BATTERY', F(36), (244, 238, 222)); text(d, (256, 246), '12 V   44 Ah   360 A', F(42), (30, 30, 32)); text(d, (256, 294), 'KEEP UPRIGHT  -  ACID INSIDE', F(24), (150, 40, 28)); save(im.resize((256, 164), Image.LANCZOS), 'label_battery')
    im = Image.new('RGB', (512, 130), (176, 178, 178)); d = ImageDraw.Draw(im); text(d, (22, 26), 'FAZZARI AUTO S.p.A.', F(34), (28, 28, 30), 'lm'); text(d, (22, 66), 'FZP 086 C10 0 0418663', F(34), (28, 28, 30), 'lm'); text(d, (22, 104), 'PICO 1.1 S   1270 kg   720 / 640', F(24), (28, 28, 30), 'lm'); save(im.resize((256, 65), Image.LANCZOS), 'label_vin')
def notes():
    """Two stickers in one picture: service data for the hood, tire pressures for the door post."""
    W, H = 1024, 640; im = Image.new('RGB', (W, H), (226, 222, 206)); d = ImageDraw.Draw(im); K = (30, 30, 32)
    d.rectangle((0, 0, W, 84), fill=(190, 78, 26)); text(d, (30, 43), 'SERVICE   PICO 1.1', F(56), (246, 240, 226), 'lm'); text(d, (W - 30, 43), 'FAZZARI', F(44), (246, 240, 226), 'rm')
    for i, (a, b) in enumerate((('ENGINE OIL  15W-40', '4.0 L'), ('COOLANT  -25 C', '5.0 L'), ('SPARK PLUG GAP', '0.7 mm'), ('VALVES, COLD', '0.20 / 0.25'))): text(d, (30, 116 + i * 53), a, F(42), K, 'lm'); text(d, (W - 30, 116 + i * 53), b, F(42), K, 'rm'); d.line([(30, 143 + i * 53), (W - 30, 143 + i * 53)], fill=(150, 146, 134), width=2)
    d.rectangle((0, 320, W, H), fill=(232, 230, 222)); d.rectangle((0, 320, W, 408), fill=(36, 60, 96)); text(d, (W / 2, 366), '155/70 R 13    TIRES COLD', F(58), (240, 238, 230))
    for i, r in enumerate((('', 'FRONT', 'REAR'), ('1 - 3', '1.9 bar', '1.8 bar'), ('5', '2.0 bar', '2.2 bar'))):
        for k, t in enumerate(r): text(d, ((170, 480, 810)[k], 446 + i * 68), t, F(58), K)
    save(im.resize((512, 256), Image.LANCZOS), 'label_notes')
def cloth():
    """Seat cloth, 16 cm repeat: a dark weave with a broken diagonal in two colors."""
    n = 512; y, x = np.mgrid[0:n, 0:n]; r = np.random.default_rng(7); w = ((x // 2 + y // 2) % 2) * .16 + ((x // 4 - y // 4) % 3 == 0) * .10; base = np.stack([.150 + .05 * w, .165 + .055 * w, .200 + .07 * w], 2) * (1 + .20 * (r.random((n, n, 1)) - .5)) * (.86 + .5 * w[..., None])
    u = (x + y) % 128; v = (x - y) % 128; a = (u < 10) & (v < 74); b = (u > 20) & (u < 25) & (v > 30) & (v < 112); base[a] = base[a] * .35 + np.array([.62, .27, .09]) * .55; base[b] = base[b] * .4 + np.array([.42, .47, .52]) * .6
    save(Image.fromarray((np.clip(base, 0, 1) ** (1 / 1.35) * 255).astype(np.uint8)).resize((256, 256), Image.LANCZOS), 'fabric_seat')
def sidewall():
    """Half a turn of tire sidewall: height drawn once, saved as normals and as a faint color."""
    W, H = 2048, 192; im = Image.new('L', (W, H), 90); d = ImageDraw.Draw(im)
    for y, t, c in ((26, 5, 150), (166, 5, 140), (38, 2, 120), (154, 2, 120)): d.rectangle((0, y - t // 2, W, y + t // 2), fill=c)
    for x in range(0, W, 16): d.line([(x, 8), (x + 6, 22)], fill=130, width=5)
    def t(x, s, f, tr=6): 
        for ch in s: d.text((x, 96), ch, font=F(f), fill=205, anchor='lm'); x += d.textlength(ch, font=F(f)) + tr
        return x
    t(120, 'CORVO', 104, 16); t(700, '155 / 70 R 13  75 T', 62); t(1330, 'CITTA', 84, 14); t(1720, 'TUBELESS', 40); h = np.asarray(im.filter(ImageFilter.GaussianBlur(1.6)), float) / 255
    gx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * 3.2; gy = -(np.roll(h, -1, 0) - np.roll(h, 1, 0)) * 3.2; nn = np.stack([-gx, -gy, np.ones_like(h)], 2); nn /= np.linalg.norm(nn, axis=2, keepdims=True); save(Image.fromarray(((nn * .5 + .5) * 255).astype(np.uint8)).resize((1024, 96), Image.LANCZOS), 'tire_sidewall_n')
    c = (.085 + .05 * (h - .35))[..., None] * np.array([1, 1, 1.03]); save(Image.fromarray((np.clip(c, 0, 1) * 255 * 1.6).astype(np.uint8)).resize((1024, 96), Image.LANCZOS), 'tire_sidewall')
def grain():
    """Molded leather grain for the plastics, 5.5 cm repeat: soft pebbles with fine creases between them."""
    from scipy.spatial import cKDTree; from scipy.ndimage import gaussian_filter
    n = 512; r = np.random.default_rng(3); g = 34; p = (np.stack(np.meshgrid(np.arange(g), np.arange(g)), 2).reshape(-1, 2) + r.random((g * g, 2)) * .95) / g; q = np.vstack([p + (a, b) for a in (-1, 0, 1) for b in (-1, 0, 1)]); y, x = np.mgrid[0:n, 0:n]; d, _ = cKDTree(q).query(np.stack([x + .5, y + .5], 2).reshape(-1, 2) / n, k=2)
    h = np.clip((d[:, 1] - d[:, 0]) * g / .55, 0, 1).reshape(n, n) ** .6; h = gaussian_filter(h, 1.6, mode='wrap') + .35 * gaussian_filter(r.random((n, n)), 1.2, mode='wrap'); k = 2.6; gx, gy = -(np.roll(h, -1, 1) - np.roll(h, 1, 1)) * k, (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * k; v = np.stack([gx, gy, np.ones_like(h)], 2); v /= np.linalg.norm(v, axis=2, keepdims=True); save(Image.fromarray(((v * .5 + .5) * 255).round().astype(np.uint8)), 'grain_n')
def pile():
    """Needled carpet, 9 cm repeat (color and tufts), and the same tufts finer for the headliner."""
    from scipy.ndimage import gaussian_filter
    n = 256; r = np.random.default_rng(11); h = gaussian_filter(r.random((n, n)), (2.2, .9), mode='wrap') + gaussian_filter(r.random((n, n)), (.9, 2.2), mode='wrap'); h = (h - h.mean()) / h.std(); big = gaussian_filter(r.random((n, n)), 9, mode='wrap'); big = (big - big.mean()) / big.std()
    c = np.array([.036, .035, .036]) * (1 + .34 * h + .10 * big)[..., None]; c += (gaussian_filter((r.random((n, n)) > .985) * 1., .7, mode='wrap') * .10)[..., None] * np.array([1, .96, .9]); c = np.clip(c, .004, 1); save(Image.fromarray(((1.055 * c ** (1 / 2.4) - .055) * 255).clip(0, 255).astype(np.uint8)), 'carpet')
    gx, gy = -(np.roll(h, -1, 1) - np.roll(h, 1, 1)) * .42, (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * .42; v = np.stack([gx, gy, np.ones_like(h)], 2); v /= np.linalg.norm(v, axis=2, keepdims=True); save(Image.fromarray(((v * .5 + .5) * 255).round().astype(np.uint8)), 'pile_n')
for f in (grain, pile, gauges, heater, radio, knob, plate, labels, notes, cloth, sidewall): f()
