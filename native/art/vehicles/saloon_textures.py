"""Draws the small pictures of the sedan, the wagon and the Kanzler that differ from the shared ones: instruments, plate, type plate, stickers, seat cloth, tire.   python saloon_textures.py [sedan wagon kanzler]"""
import os, sys, math, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); F = lambda s: ImageFont.truetype('C:/Windows/Fonts/bahnschrift.ttf', s)
IV, RED, DIM = (236, 234, 226), (214, 58, 44), (150, 150, 146)
CARS = dict(
    sedan=dict(top=200, brand='BREMER', accent=(112, 176, 190), odo='172940', plate='BR 3204 T', maker='BREMER WAGENBAU AG', vin='BWA 320 E20 1 0092471', kind='320   1510 kg   830 / 780', head='SERVICE   320', bar=(24, 78, 96), tire='185/65 R 14', side='185 / 65 R 14  86 H', name='LINEA',
               oil='4.2 L', water='7.5 L', gap='0.8 mm', last=('REAR AXLE OIL  80W-90', '0.9 L'), press=(('1 - 3', '2.0 bar', '2.0 bar'), ('5', '2.1 bar', '2.5 bar')), cloth='pin', base=(.082, .092, .108), a=(.26, .36, .42), b=(.15, .17, .20)),
    wagon=dict(top=180, brand='VOLLMER', accent=(136, 178, 112), odo='318206', plate='VR 2401 L', maker='VOLLMER WERKE', vin='VLW 240 K23 5 0417733', kind='240 WAGON   1890 kg   840 / 1080', head='SERVICE   240 WAGON', bar=(34, 88, 52), tire='185/70 R 14', side='185 / 70 R 14  88 S', name='FORESTA',
               oil='4.0 L', water='9.5 L', gap='0.7 mm', last=('REAR AXLE OIL  80W-90', '1.3 L'), press=(('1 - 3', '1.9 bar', '1.9 bar'), ('5 + DOG', '2.0 bar', '2.8 bar')), cloth='stripe', base=(.150, .098, .058), a=(.30, .22, .13), b=(.075, .046, .026)),
    kanzler=dict(top=240, brand='BREMER', accent=(216, 166, 72), odo='209557', plate='KZ 5000 V', maker='BREMER WAGENBAU AG', vin='BWA 500 V50 1 0007316', kind='KANZLER   2130 kg   1010 / 1120', head='SERVICE   KANZLER V8', bar=(58, 44, 28), tire='205/70 R 14', side='205 / 70 R 14  95 V', name='GRANDE',
                 oil='6.5 L', water='12.0 L', gap='0.9 mm', last=('REAR AXLE OIL  80W-90', '1.4 L'), press=(('1 - 3', '2.1 bar', '2.2 bar'), ('5', '2.2 bar', '2.6 bar')), cloth='velour', base=(.120, .100, .084), a=(.165, .140, .118), b=(.085, .070, .058)))
def text(d, p, t, f, c, a='mm'): d.text(p, t, font=f, fill=c, anchor=a)
class Pictures:
    def __init__(s, car): s.c = CARS[car]; s.out = os.path.join(HERE, 'textures', car); os.makedirs(s.out, exist_ok=True)
    def save(s, im, n):
        w, h = (2 ** round(math.log2(v)) for v in im.size); im = im.resize((w, h), Image.LANCZOS) if (w, h) != im.size else im; im.save(os.path.join(s.out, n + '.png'), optimize=True)
    def gauges(s):
        """Two round dials at the places of the shared cluster. The speed scale runs over 256 degrees; how far the needle goes at the game's 180 km/h is in the data file."""
        c_ = s.c; AC = c_['accent']; W, H = 1024, 304; im = Image.new('RGB', (W * 2, H * 2), (12, 13, 14)); d = ImageDraw.Draw(im); P = lambda x, y: ((x / .33 + .5) * W * 2, (.5 - (y + .003) / .098) * H * 2); K = 1024 / .33 * 2
        def ring(cx, cy, r): c = P(cx, cy); q = r * K; d.ellipse((c[0] - q, c[1] - q, c[0] + q, c[1] + q), fill=(7, 7, 8), outline=(74, 74, 74), width=3); return c
        def dial(cx, cy, r, a0, a1, n, sub, labels, fs, red=None, rl=.68):
            c = P(cx, cy)
            for i in range(n * sub + 1):
                t = i / (n * sub); a = math.radians(a0 + (a1 - a0) * t); big = i % sub == 0; r0, r1 = r * K * .97, r * K * (.85 if big else .91); col = RED if red is not None and t >= red else IV
                d.line([(c[0] + r0 * math.cos(a), c[1] - r0 * math.sin(a)), (c[0] + r1 * math.cos(a), c[1] - r1 * math.sin(a))], fill=col, width=6 if big else 3)
            for i, l in enumerate(labels): a = math.radians(a0 + (a1 - a0) * i / (len(labels) - 1)); q = r * K * rl; text(d, (c[0] + q * math.cos(a), c[1] - q * math.sin(a)), l, F(fs), IV)
            return c
        n = c_['top'] // 20; ring(-.082, -.002, .0425); c = dial(-.082, -.002, .0415, 218, -38, n, 2 if n > 9 else 4, [str(20 * i) for i in range(n + 1)], 31 if n > 9 else 33); text(d, (c[0], c[1] - .0120 * K), 'km/h', F(25), DIM); text(d, (c[0], c[1] - .0205 * K), c_['brand'], F(19), AC)
        b = (c[0] - 92, c[1] + 66, c[0] + 92, c[1] + 110); d.rectangle(b, fill=(5, 5, 5), outline=(70, 70, 70), width=2)
        for i, ch in enumerate(c_['odo']): x = b[0] + 16 + i * 30.5; text(d, (x, (b[1] + b[3]) / 2), ch, F(34), IV); d.line([(x + 15, b[1] + 3), (x + 15, b[3] - 3)], fill=(50, 50, 50), width=2)
        ring(.062, -.002, .0425)
        for cy, a, e, nm in ((.012, 'C', 'H', 'temp'), (-.022, 'E', 'F', 'fuel')):
            q = dial(.062, cy, .0225, 158, 22, 4, 2, [], 20, .80 if nm == 'temp' else None); text(d, (q[0] - .0250 * K, q[1] - .0045 * K), a, F(26), RED if nm == 'fuel' else IV); text(d, (q[0] + .0250 * K, q[1] - .0045 * K), e, F(26), RED if nm == 'temp' else IV)
            if nm == 'temp': x, y = q[0], q[1] - 2; d.line([(x, y - 14), (x, y + 8)], fill=IV, width=5); d.ellipse((x - 7, y + 2, x + 7, y + 16), fill=IV); [d.line([(x + 4, y - 12 + i * 7), (x + 13, y - 12 + i * 7)], fill=IV, width=3) for i in range(3)]
            else: x, y = q[0], q[1] + 20; d.rectangle((x - 10, y - 12, x + 5, y + 12), fill=IV); d.rectangle((x - 7, y - 9, x + 2, y - 2), fill=(13, 14, 15)); d.line([(x + 5, y - 6), (x + 12, y - 1), (x + 12, y + 9)], fill=IV, width=3)
        for i, t in enumerate(('OIL', 'BAT', 'TEMP', 'BRAKE', 'BEAM', 'TURN')): text(d, P(-.0375 + i * .0150, -.0310), t, F(17), DIM)
        s.save(im.resize((W, H), Image.LANCZOS), 'face_gauges')
    def plate(s):
        W, H = 1024, 217; im = Image.new('RGB', (W, H), (228, 226, 212)); d = ImageDraw.Draw(im); d.rounded_rectangle((8, 8, W - 9, H - 9), 16, outline=(25, 25, 28), width=6); d.rectangle((20, 20, 92, H - 21), fill=(196, 92, 40)); text(d, (56, 160), 'CM', F(44), (240, 236, 222))
        d.polygon([(56 + 24 * math.sin(a), 78 - 24 * math.cos(a)) for a in np.arange(6) * math.pi / 3], outline=(240, 236, 222), width=5); text(d, (560, H / 2 + 4), s.c['plate'], F(168), (22, 23, 26)); s.save(im.resize((512, 108), Image.LANCZOS), 'plate')
    def labels(s):
        c = s.c; im = Image.new('RGB', (512, 130), (176, 178, 178)); d = ImageDraw.Draw(im); [text(d, (22, y), t, F(k), (28, 28, 30), 'lm') for y, t, k in ((26, c['maker'], 34), (66, c['vin'], 34), (104, c['kind'], 24))]; s.save(im.resize((256, 65), Image.LANCZOS), 'label_vin')
        W, H = 1024, 640; im = Image.new('RGB', (W, H), (226, 224, 212)); d = ImageDraw.Draw(im); K = (30, 30, 32); LI = (244, 242, 232); d.rectangle((0, 0, W, 84), fill=c['bar']); text(d, (30, 43), c['head'], F(54), LI, 'lm'); text(d, (W - 30, 43), c['brand'], F(44), LI, 'rm')
        for i, (a, b) in enumerate((('ENGINE OIL  15W-40', c['oil']), ('COOLANT  -30 C', c['water']), ('SPARK PLUG GAP', c['gap']), c['last'])): text(d, (30, 116 + i * 53), a, F(42), K, 'lm'); text(d, (W - 30, 116 + i * 53), b, F(42), K, 'rm'); d.line([(30, 143 + i * 53), (W - 30, 143 + i * 53)], fill=(150, 146, 134), width=2)
        d.rectangle((0, 320, W, H), fill=(232, 230, 222)); d.rectangle((0, 320, W, 408), fill=(40, 42, 46)); text(d, (W / 2, 366), c['tire'] + '    TIRES COLD', F(58), LI)
        for i, r in enumerate((('', 'FRONT', 'REAR'), *c['press'])):
            for k, t in enumerate(r): text(d, ((170, 480, 810)[k], 446 + i * 68), t, F(58 if len(t) < 7 or k else 48), K)
        s.save(im.resize((512, 256), Image.LANCZOS), 'label_notes')
    def cloth(s):
        """Seat cloth, 16 cm repeat. pin: dark weave with fine lines; stripe: broad and narrow bands along the seat; velour: plain with a small woven diamond."""
        n = 512; y, x = np.mgrid[0:n, 0:n]; r = np.random.default_rng(sum(map(ord, s.c['brand'] + s.c['cloth']))); w = ((x // 2 + y // 2) % 2) * .5 + ((x // 4 - y // 4) % 3 == 0) * .3; A, B = np.array(s.c['a']), np.array(s.c['b'])
        g = np.array(s.c['base']) * (1 + .30 * w)[..., None] * (1 + .24 * (r.random((n, n, 1)) - .5)); mix = lambda k, col, f=.75: g.__setitem__(k, g[k] * (1 - f) + col * f * (.80 + .4 * w[k])[:, None])
        if s.c['cloth'] == 'pin': [mix(np.abs(x % 64 - 32) < 2, A), mix((np.abs(x % 128 - 64) < 9) & ((y // 3) % 2 == 0), B)]
        elif s.c['cloth'] == 'stripe': [mix(np.abs(x - 128) < 44, B), mix(np.abs(x - 128) < 5, A), mix(np.abs(x - 62) < 4, A), mix(np.abs(x - 194) < 4, A), mix(np.abs(x - 384) < 14, B), mix((np.abs(x - 384) < 3) & ((y // 6) % 2 == 0), A)]
        else: u = np.abs((x + 32) % 64 - 32) + np.abs((y + 32) % 64 - 32); mix(np.abs(u - 24) < 2.5, A, .6); mix(u < 6, B)
        s.save(Image.fromarray((np.clip(g, 0, 1) ** (1 / 1.35) * 255).astype(np.uint8)).resize((256, 256), Image.LANCZOS), 'fabric_seat')
    def sidewall(s):
        """Half a turn of tire sidewall: height drawn once, saved as normals and as a faint color."""
        W, H = 2048, 192; im = Image.new('L', (W, H), 90); d = ImageDraw.Draw(im)
        for y, t, c in ((26, 5, 150), (166, 5, 140), (38, 2, 120), (154, 2, 120)): d.rectangle((0, y - t // 2, W, y + t // 2), fill=c)
        for x in range(0, W, 16): d.line([(x, 8), (x + 6, 22)], fill=130, width=5)
        def t(x, q, f, tr=6):
            for ch in q: d.text((x, 96), ch, font=F(f), fill=205, anchor='lm'); x += d.textlength(ch, font=F(f)) + tr
        t(110, 'CORVO', 104, 16); t(690, s.c['side'], 60); t(1330, s.c['name'], 78, 12); t(1770, 'TUBELESS', 36); h = np.asarray(im.filter(ImageFilter.GaussianBlur(1.6)), float) / 255
        gx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * 3.2; gy = -(np.roll(h, -1, 0) - np.roll(h, 1, 0)) * 3.2; nn = np.stack([-gx, -gy, np.ones_like(h)], 2); nn /= np.linalg.norm(nn, axis=2, keepdims=True); s.save(Image.fromarray(((nn * .5 + .5) * 255).astype(np.uint8)).resize((1024, 96), Image.LANCZOS), 'tire_sidewall_n')
        c = (.085 + .05 * (h - .35))[..., None] * np.array([1, 1, 1.03]); s.save(Image.fromarray((np.clip(c, 0, 1) * 255 * 1.6).astype(np.uint8)).resize((1024, 96), Image.LANCZOS), 'tire_sidewall')
if __name__ == '__main__':
    for car in sys.argv[1:] or CARS: p = Pictures(car); [f() for f in (p.gauges, p.plate, p.labels, p.cloth, p.sidewall)]
