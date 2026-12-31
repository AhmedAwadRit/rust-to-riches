"""Draws the small pictures of the Hobday Goshawk that differ from the shared ones: the seven dials, radio, type plate, stickers, tire, veneer. Run with any Python that has Pillow and numpy. The drawing tools are those of the Magpie."""
import os, math, shutil, numpy as np
import magpie_textures as T
from PIL import Image, ImageDraw, ImageFilter
T.OUT = os.path.join(T.HERE, 'textures', 'goshawk'); os.makedirs(T.OUT, exist_ok=True); F, text, save = T.F, T.text, T.save
WH, RED, DIM, OR = (240, 238, 230), (206, 44, 30), (150, 150, 146), (226, 104, 30)
def gauges():
    """Black faces with fine white marks. Places are those of goshawk_dash (SHEET, ON), in meters."""
    N_ = 2560; k = N_ / .28; big = Image.new('RGB', (N_, round(N_ * .17 / .28)), (11, 11, 12)); d = ImageDraw.Draw(big); H = big.size[1]
    def dial(cx, cy, r, a0, a1, n, sub, labels, fs, red=None, rl=.66):
        c = (cx * k, H - cy * k); p = lambda q, a: (c[0] + q * k * math.cos(a), c[1] - q * k * math.sin(a)); d.ellipse((c[0] - r * k * .62, c[1] - r * k * .62, c[0] + r * k * .62, c[1] + r * k * .62), fill=(16, 16, 17)) if r > .04 else None
        if red is not None: b = [c[0] - r * k * .95, c[1] - r * k * .95, c[0] + r * k * .95, c[1] + r * k * .95]; d.arc(b, -(a0 + (a1 - a0) * red), -a1, fill=RED, width=int(r * k * .055))
        for i in range(n * sub + 1): a = math.radians(a0 + (a1 - a0) * i / (n * sub)); g = i % sub == 0; h = not g and sub % 2 == 0 and i % (sub // 2) == 0; d.line([p(r * .95, a), p(r * (.80 if g else .85 if h else .89), a)], fill=WH, width=(10 if g else 6 if h else 4) if r > .04 else (7 if g else 4))
        for i, l in enumerate(labels): a = math.radians(a0 + (a1 - a0) * i / max(1, len(labels) - 1)); text(d, p(r * rl, a), l, F(fs), WH)
        return c
    c = dial(.060, .1125, .0480, 216, -36, 6, 8, [str(i * 40) for i in range(7)], 62); text(d, (c[0], c[1] - 128), 'km/h', F(38), DIM); b = (c[0] - 92, c[1] + 100, c[0] + 92, c[1] + 150); d.rectangle(b, fill=(4, 4, 4), outline=(90, 90, 88), width=2); [text(d, (b[0] + 17 + i * 30, (b[1] + b[3]) / 2), ch, F(38), WH if i < 5 else RED) for i, ch in enumerate('083127')]; text(d, (c[0], c[1] + 226), 'HOBDAY', F(28), DIM)
    c = dial(.180, .1125, .0480, 216, -36, 7, 4, [str(i * 10) for i in range(8)], 62, 5.6 / 7); text(d, (c[0], c[1] - 128), 'RPM', F(38), DIM); text(d, (c[0], c[1] - 88), 'x 100', F(28), DIM); text(d, (c[0], c[1] + 226), 'GOSHAWK', F(28), DIM)
    X = [.030 + .055 * i for i in range(5)]; R = .0248
    for x, l, nm, red, rest in ((X[0], ('C', '', 'H'), 'WATER', .84, None), (X[1], ('0', '3', '6'), 'OIL', None, 0), (X[2], ('E', '', 'F'), 'FUEL', None, None), (X[3], ('-', '', '+'), 'AMP', None, .5)):
        c = dial(x, .029, R, 150, 30, 4, 2, [], 30, red); r = R * k; text(d, (c[0], c[1] + 74), nm, F(36), DIM)
        for t, q in zip(l, (150, 90, 30)): text(d, (c[0] + r * .60 * math.cos(math.radians(q)), c[1] - r * .60 * math.sin(math.radians(q)) + (12 if q == 90 else 0)), t, F(40), RED if t == 'H' else WH)
        if rest is not None: a = math.radians(150 - 120 * rest); d.line([(c[0] - 34 * math.cos(a), c[1] + 34 * math.sin(a)), (c[0] + r * .80 * math.cos(a), c[1] - r * .80 * math.sin(a))], fill=OR, width=8); d.ellipse((c[0] - 26, c[1] - 26, c[0] + 26, c[1] + 26), fill=(4, 4, 4), outline=(60, 60, 60), width=2)
    c = dial(X[4], .029, R, 90, -270, 12, 1, [], 30); r = R * k; [text(d, (c[0] + r * .60 * math.sin(math.radians(q * 30)), c[1] - r * .60 * math.cos(math.radians(q * 30))), str(q), F(44), WH) for q in (12, 3, 6, 9)]
    for a, l, w in ((math.radians(90 - 128), .52, 12), (math.radians(90 - 96), .80, 8)): d.line([c, (c[0] + r * l * math.cos(a), c[1] - r * l * math.sin(a))], fill=OR, width=w)
    d.ellipse((c[0] - 15, c[1] - 15, c[0] + 15, c[1] + 15), fill=OR); im = big.resize((1024, 1024), Image.LANCZOS); im.save(os.path.join(T.OUT, 'face_gauges.png'), optimize=True)
def radio():
    W, H = 1024, 393; im = Image.new('RGB', (W, H), (18, 19, 20)); d = ImageDraw.Draw(im); d.rounded_rectangle((36, 40, W - 36, 214), 12, fill=(10, 14, 13), outline=(84, 84, 80), width=4); G = (212, 220, 170)
    for i in range(12): x = 92 + i * 76; d.line([(x, 126), (x, 146)], fill=G, width=5); text(d, (x, 98), str((54, 57, 60, 65, 70, 80, 90, 100, 110, 120, 140, 160)[i]), F(36), G); [d.line([(x + 19 * j, 134), (x + 19 * j, 146)], fill=G, width=2) for j in (1, 2, 3) if i < 11]
    text(d, (92, 184), 'MW', F(34), G); text(d, (W - 92, 184), 'x 10 kHz', F(28), G, 'rm'); d.line([(420, 50), (420, 206)], fill=RED, width=7); [d.rounded_rectangle((60 + i * 186, 256, 220 + i * 186, 330), 10, fill=(196, 194, 186), outline=(110, 110, 106), width=3) for i in range(5)]; [text(d, (140 + i * 186, 293), str(i + 1), F(34), (40, 40, 38)) for i in range(5)]; text(d, (W / 2, 364), 'WARBLER', F(30), (170, 170, 164)); im.resize((512, 256), Image.LANCZOS).save(os.path.join(T.OUT, 'face_radio.png'), optimize=True)
def labels():
    im = Image.new('RGB', (512, 130), (150, 152, 150)); d = ImageDraw.Draw(im); [text(d, (22, y), t, F(s), (22, 22, 24), 'lm') for y, t, s in ((26, 'HOBDAY MOTORS  -  COVENEY', 32), (66, 'HG 6 L   01183', 36), (104, 'GOSHAWK   1330 kg   690 / 640', 24))]; save(im.resize((256, 65), Image.LANCZOS), 'label_vin')
    W, H = 1024, 640; im = Image.new('RGB', (W, H), (226, 222, 206)); d = ImageDraw.Draw(im); K = (30, 32, 36); d.rectangle((0, 0, W, 84), fill=(34, 52, 72)); text(d, (30, 43), 'GOSHAWK   SERVICE', F(56), (236, 232, 216), 'lm'); text(d, (W - 30, 43), 'HOBDAY', F(42), (206, 170, 92), 'rm')
    for i, (a, b) in enumerate((('ENGINE OIL  SAE 20W-50', '6.5 L'), ('SPARK PLUGS, 6', '0.6 mm'), ('COOLANT', '13 L'), ('REAR AXLE  SAE 90', '1.6 L'))): text(d, (30, 116 + i * 53), a, F(42), K, 'lm'); text(d, (W - 30, 116 + i * 53), b, F(42), K, 'rm'); d.line([(30, 143 + i * 53), (W - 30, 143 + i * 53)], fill=(166, 162, 146), width=2)
    d.rectangle((0, 320, W, 408), fill=(120, 34, 28)); text(d, (W / 2, 366), '185/70 R 15    TIRES COLD', F(58), (240, 236, 220))
    for i, r in enumerate((('', 'FRONT', 'REAR'), ('ALONE', '2.0 bar', '2.0 bar'), ('OVER 180 km/h', '2.3 bar', '2.4 bar'))):
        for j, t in enumerate(r): text(d, ((230, 580, 850)[j], 446 + i * 68), t, F(54), K)
    save(im.resize((512, 256), Image.LANCZOS), 'label_notes')
def sidewall():
    W, H = 2048, 192; im = Image.new('L', (W, H), 90); d = ImageDraw.Draw(im)
    for y, t, c in ((24, 5, 150), (168, 6, 145), (38, 2, 120)): d.rectangle((0, y - t // 2, W, y + t // 2), fill=c)
    for x in range(0, W, 16): d.line([(x + 6, 174), (x, 188)], fill=135, width=5)
    def t(x, s, f, tr=6):
        for ch in s: d.text((x, 100), ch, font=F(f), fill=200, anchor='lm'); x += d.textlength(ch, font=F(f)) + tr
    t(80, 'BRACKEN', 88, 20); t(640, '185 / 70 V R 15', 62); t(1190, 'GRAND ROUTE', 70, 6); t(1800, 'TUBELESS', 36, 3); h = np.asarray(im.filter(ImageFilter.GaussianBlur(1.6)), float) / 255
    gx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * 3.0; gy = -(np.roll(h, -1, 0) - np.roll(h, 1, 0)) * 3.0; nn = np.stack([-gx, -gy, np.ones_like(h)], 2); nn /= np.linalg.norm(nn, axis=2, keepdims=True); save(Image.fromarray(((nn * .5 + .5) * 255).astype(np.uint8)).resize((1024, 96), Image.LANCZOS), 'tire_sidewall_n')
    c = (.085 + .05 * (h - .35))[..., None] * np.array([1, 1, 1.02]); save(Image.fromarray((np.clip(c, 0, 1) * 255 * 1.6).astype(np.uint8)).resize((1024, 96), Image.LANCZOS), 'tire_sidewall')
def same():
    for n in ('plate',): shutil.copyfile(os.path.join(T.HERE, 'textures', 'loaf', n + '.png'), os.path.join(T.OUT, n + '.png'))
if __name__ == '__main__':
    for f in (T.wood, gauges, radio, labels, sidewall, same): f()
