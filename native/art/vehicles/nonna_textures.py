"""Draws the small pictures of the Nonna that differ from the shared ones: the round instrument, radio dial, type plate, stickers, number plate, seat cloth, tire. Run with any Python that has Pillow and numpy."""
import os, math, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'textures', 'nonna'); os.makedirs(OUT, exist_ok=True)
F = lambda s: ImageFont.truetype('C:/Windows/Fonts/bahnschrift.ttf', s)
def G(s):
    for n in ('GILSANUB.TTF', 'CENTURY.TTF', 'georgiab.ttf', 'bahnschrift.ttf'):
        if os.path.exists('C:/Windows/Fonts/' + n): return ImageFont.truetype('C:/Windows/Fonts/' + n, s)
PAPER, INK, GRN, RED, DIM = (232, 221, 190), (44, 34, 24), (38, 82, 74), (176, 44, 28), (120, 104, 78)
def save(im, n):
    w, h = (2 ** round(math.log2(v)) for v in im.size); im = im.resize((w, h), Image.LANCZOS) if (w, h) != im.size else im; im.save(os.path.join(OUT, n + '.png'), optimize=True)
def text(d, p, t, f, c, a='mm'): d.text(p, t, font=f, fill=c, anchor=a)
def gauges():
    """Speed all round, temperature and fuel as two small arcs inside, mileage above the middle. Places are those of nonna_dash.cluster, in meters."""
    n = 1024; k = n / .117; im = Image.new('RGB', (n, n), PAPER); d = ImageDraw.Draw(im); P = lambda x, y: (n / 2 + x * k, n / 2 - y * k); c = P(0, 0); d.ellipse((6, 6, n - 6, n - 6), outline=GRN, width=10); r = .0585 * k
    d.arc((c[0] - r * .93, c[1] - r * .93, c[0] + r * .93, c[1] + r * .93), 142, 398, fill=GRN, width=5)
    for i in range(25):
        t = i / 24; a = math.radians(218 - 256 * t); b = i % 4 == 0; m = i % 2 == 0; r0, r1 = r * .93, r * (.80 if b else .84 if m else .88); col = RED if t > .84 else INK; d.line([(c[0] + r0 * math.cos(a), c[1] - r0 * math.sin(a)), (c[0] + r1 * math.cos(a), c[1] - r1 * math.sin(a))], fill=col, width=13 if b else 6)
        if b: q = r * .66; text(d, (c[0] + q * math.cos(a), c[1] - q * math.sin(a)), str(int(t * 120)), G(62), col)
    x, y = P(0, .0165); d.rectangle((x - 92, y - 22, x + 92, y + 22), fill=(24, 22, 20))
    for i, ch in enumerate('071482'): u = x - 77 + i * 30.6; text(d, (u, y), ch, F(36), (236, 230, 214)); d.line([(u + 15, y - 20), (u + 15, y + 20)], fill=(70, 66, 60), width=2)
    text(d, P(0, .0265), 'km/h', F(28), DIM); text(d, P(0, .0100), 'Fazzari', G(22), RED)
    for px, a, b, nm, rd in ((-.0205, 'C', 'H', 'TEMP', 1), (.0205, 'E', 'F', 'FUEL', 0)):
        q = P(px, -.0100); R = .0145 * k; d.arc((q[0] - R, q[1] - R, q[0] + R, q[1] + R), 202, 338, fill=INK, width=4); e = (290, 338) if rd else (202, 232); d.arc((q[0] - R, q[1] - R, q[0] + R, q[1] + R), *e, fill=RED, width=11)
        for i in range(5): t = math.radians(158 - 34 * i); d.line([(q[0] + R * math.cos(t), q[1] - R * math.sin(t)), (q[0] + R * .80 * math.cos(t), q[1] - R * .80 * math.sin(t))], fill=INK, width=5)
        text(d, (q[0] - R * .98, q[1] + 8), a, F(30), INK); text(d, (q[0] + R * .98, q[1] + 8), b, F(30), INK); text(d, (q[0], q[1] + 44), nm, F(24), DIM)
    save(im.resize((512, 512), Image.LANCZOS), 'face_gauges')
def radio():
    W, H = 1024, 325; im = Image.new('RGB', (W, H), (224, 210, 172)); d = ImageDraw.Draw(im); d.rectangle((0, 0, W, 78), fill=(60, 34, 20)); text(d, (W / 2, 41), 'SIRENA   TRANSISTOR 7', F(52), (238, 226, 194))
    for y, nm, a in ((132, 'MW', (52, 60, 70, 80, 100, 120, 150)), (232, 'LW', (150, 170, 190, 210, 240, 270))):
        text(d, (46, y), nm, F(44), RED); d.line([(100, y + 32), (W - 40, y + 32)], fill=INK, width=4)
        for i, v in enumerate(a): x = 130 + i * (W - 200) / (len(a) - 1); text(d, (x, y), str(v), F(44), INK); d.line([(x, y + 20), (x, y + 44)], fill=INK, width=4)
    d.line([(612, 84), (612, H)], fill=RED, width=9); save(im.resize((512, 162), Image.LANCZOS), 'face_radio')
def plate():
    W, H = 1024, 217; im = Image.new('RGB', (W, H), (226, 223, 208)); d = ImageDraw.Draw(im); d.rounded_rectangle((8, 8, W - 9, H - 9), 16, outline=(25, 25, 28), width=6); d.rectangle((20, 20, 92, H - 21), fill=(196, 92, 40)); text(d, (56, 160), 'CM', F(44), (240, 236, 222)); p = [(56 + 24 * math.sin(a), 78 - 24 * math.cos(a)) for a in np.arange(6) * math.pi / 3]; d.polygon(p, outline=(240, 236, 222), width=5); text(d, (560, H / 2 + 4), 'NN 1967 A', F(168), (22, 23, 26)); save(im.resize((512, 108), Image.LANCZOS), 'plate')
def labels():
    im = Image.new('RGB', (512, 130), (176, 176, 170)); d = ImageDraw.Draw(im); [text(d, (22, y), t, F(s), (28, 28, 30), 'lm') for y, t, s in ((26, 'FAZZARI AUTO S.p.A.', 34), (66, 'FZN 058 B21 0 0236114', 34), (104, 'NONNA 600   880 kg   350 / 530', 24))]; save(im.resize((256, 65), Image.LANCZOS), 'label_vin')
    W, H = 1024, 640; im = Image.new('RGB', (W, H), (228, 220, 196)); d = ImageDraw.Draw(im); K = (34, 28, 22); d.rectangle((0, 0, W, 84), fill=(38, 82, 74)); text(d, (30, 43), 'SERVICE   NONNA', F(56), (240, 232, 208), 'lm'); text(d, (W - 30, 43), 'FAZZARI', F(44), (240, 232, 208), 'rm')
    for i, (a, b) in enumerate((('ENGINE OIL  SAE 30', '2.5 L'), ('COOLANT', '4.0 L'), ('SPARK PLUG GAP', '0.6 mm'), ('VALVES, COLD', '0.15 / 0.15'))): text(d, (30, 116 + i * 53), a, F(42), K, 'lm'); text(d, (W - 30, 116 + i * 53), b, F(42), K, 'rm'); d.line([(30, 143 + i * 53), (W - 30, 143 + i * 53)], fill=(156, 146, 120), width=2)
    d.rectangle((0, 320, W, H), fill=(230, 224, 204)); d.rectangle((0, 320, W, 408), fill=(120, 40, 28)); text(d, (W / 2, 366), '135 R 12    TIRES COLD', F(58), (240, 232, 208))
    for i, r in enumerate((('', 'FRONT', 'REAR'), ('1 - 2', '1.2 bar', '1.7 bar'), ('4', '1.3 bar', '1.9 bar'))):
        for k, t in enumerate(r): text(d, ((170, 480, 810)[k], 446 + i * 68), t, F(58), K)
    save(im.resize((512, 256), Image.LANCZOS), 'label_notes')
def cloth():
    """Seat cloth, 16 cm repeat: woven straw and brown in small squares, as on a kitchen chair."""
    n = 512; y, x = np.mgrid[0:n, 0:n]; r = np.random.default_rng(63); a, b = np.array([.50, .37, .20]), np.array([.235, .115, .055]); u = (x // 8) % 4 < 2; v = (y // 8) % 4 < 2; over = ((x // 8 + y // 8) % 2 == 0); c = np.where(over, u, v)[..., None]; base = np.where(c, a, b); s = np.where(over, np.abs((y % 8) - 3.5), np.abs((x % 8) - 3.5)) / 4; base = base * (1.06 - .42 * s ** 3)[..., None] * (1 + .16 * (r.random((n, n, 1)) - .5))
    save(Image.fromarray((np.clip(base, 0, 1) ** (1 / 1.6) * 255).astype(np.uint8)).resize((256, 256), Image.LANCZOS), 'fabric_seat')
def sidewall():
    W, H = 2048, 192; im = Image.new('L', (W, H), 90); d = ImageDraw.Draw(im)
    for y, t, c in ((26, 5, 150), (166, 5, 140), (38, 2, 120)): d.rectangle((0, y - t // 2, W, y + t // 2), fill=c)
    def t(x, s, f, tr=6):
        for ch in s: d.text((x, 78), ch, font=F(f), fill=205, anchor='lm'); x += d.textlength(ch, font=F(f)) + tr
    t(120, 'CORVO', 72, 22); t(640, '135 R 12  68 S', 54); t(1230, 'VELLUTO', 66, 16); t(1720, 'RADIALE', 40); h = np.asarray(im.filter(ImageFilter.GaussianBlur(1.6)), float) / 255
    gx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * 3.2; gy = -(np.roll(h, -1, 0) - np.roll(h, 1, 0)) * 3.2; nn = np.stack([-gx, -gy, np.ones_like(h)], 2); nn /= np.linalg.norm(nn, axis=2, keepdims=True); save(Image.fromarray(((nn * .5 + .5) * 255).astype(np.uint8)).resize((1024, 96), Image.LANCZOS), 'tire_sidewall_n')
    c = (.085 + .05 * (h - .35))[..., None] * np.array([1, 1, 1.03]); save(Image.fromarray((np.clip(c, 0, 1) * 255 * 1.6).astype(np.uint8)).resize((1024, 96), Image.LANCZOS), 'tire_sidewall')
for f in (gauges, radio, plate, labels, cloth, sidewall): f()
