"""Everything printed on the moped, in one small picture: name, maker's plate, number plate, speedometer, tail lamp.   python moped_print.py
The world has no real makers: Fazzari also builds the Pico. A ronzino is a worn-out little horse, and it sounds like buzzing."""
import os
W, H = 1024, 512
REG = {'name': (8, 8, 640, 132), 'plate': (8, 148, 300, 210), 'dial': (664, 8, 240, 240), 'maker': (324, 148, 200, 100), 'tail': (324, 262, 160, 120), 'amber': (500, 262, 80, 80), 'crate': (8, 372, 300, 64), 'crate2': (8, 446, 300, 46), 'sticker': (600, 262, 130, 130)}   # x, y, w, h
if __name__ == '__main__':
    from PIL import Image, ImageDraw, ImageFont, ImageFilter
    import math, random
    here = os.path.dirname(os.path.abspath(__file__)); nat = os.path.normpath(here + '/../..'); K = 3; r = random.Random(41)
    F = lambda s, w='SemiBold': ImageFont.truetype(f'{nat}/assets/ui/fonts/BarlowCondensed-{w}.ttf', int(s * K))
    im = Image.new('RGBA', (W * K, H * K), (0, 0, 0, 0))
    def new(k): return Image.new('RGBA', (REG[k][2] * K, REG[k][3] * K), (0, 0, 0, 0))
    def put(k, a): im.paste(a, (REG[k][0] * K, REG[k][1] * K))
    def worn(a, n, seed, big=5):   # what is missing from old transfers: chips and long scratches
        q = random.Random(seed); d = ImageDraw.Draw(a); w, h = a.size
        for _ in range(n): x, y, s = q.uniform(0, w), q.uniform(0, h), q.uniform(.6, big) * K; d.polygon([(x + s * q.uniform(.4, 1) * math.cos(t), y + s * q.uniform(.3, .8) * math.sin(t)) for t in (0, 1, 2, 3, 4, 5)], fill=(0, 0, 0, 0))
        for _ in range(n // 6): x, y, l, t = q.uniform(0, w), q.uniform(0, h), q.uniform(20, 90) * K, q.uniform(-.3, .3); d.line((x, y, x + l * math.cos(t), y + l * math.sin(t)), fill=(0, 0, 0, 0), width=K)
        return a
    # the name: leaning capitals with a stripe that breaks up behind the last letter
    a = new('name'); d = ImageDraw.Draw(a); f = F(112); x = 60 * K
    for ch in 'RONZINO': d.text((x, 62 * K), ch, font=f, fill=(122, 44, 26, 255), anchor='lm'); x += d.textlength(ch, font=f) + 14 * K
    for i, (x0, x1) in enumerate(((20, 470), (482, 540), (552, 584), (596, 610))): d.rectangle((x0 * K, 112 * K, x1 * K, 122 * K), fill=(38, 58, 62, 255))
    a = a.transform(a.size, Image.AFFINE, (1, .22, -14 * K, 0, 1, 0), Image.BICUBIC); put('name', worn(a, 90, 1))
    # number plate, as on the cars but for two wheels
    a = new('plate'); d = ImageDraw.Draw(a); w, h = a.size; d.rounded_rectangle((0, 0, w - 1, h - 1), 14 * K, fill=(219, 214, 196, 255)); d.rounded_rectangle((6 * K, 6 * K, w - 7 * K, h - 7 * K), 10 * K, outline=(28, 28, 30, 255), width=5 * K)
    d.rectangle((12 * K, 12 * K, 62 * K, h - 13 * K), fill=(184, 88, 42, 255)); c = (37 * K, 62 * K); d.polygon([(c[0] + 15 * K * math.sin(t * math.pi / 3), c[1] + 15 * K * math.cos(t * math.pi / 3)) for t in range(6)], outline=(236, 228, 208, 255), width=3 * K); d.text((37 * K, 150 * K), 'CM', font=F(38), fill=(236, 228, 208, 255), anchor='mm')
    d.text((180 * K, 62 * K), 'R 7', font=F(98), fill=(30, 30, 32, 255), anchor='mm'); d.text((180 * K, 150 * K), '4 1 6', font=F(98), fill=(30, 30, 32, 255), anchor='mm')
    q = random.Random(5); g = Image.new('L', (60, 42)); g.putdata([int(255 * max(0, q.gauss(.16, .13) + .30 * (y / 42) ** 2)) for y in range(42) for _ in range(60)]); g = g.resize(a.size, Image.BICUBIC).filter(ImageFilter.GaussianBlur(4 * K)); a2 = Image.new('RGBA', a.size, (74, 60, 44, 255)); al = a.getchannel('A'); a = Image.composite(a2, a, g); a.putalpha(al)
    d = ImageDraw.Draw(a); [d.ellipse((x * K - 7 * K, 105 * K - 7 * K, x * K + 7 * K, 105 * K + 7 * K), fill=(92, 58, 36, 255)) for x in (88, 276)]; put('plate', a)
    # speedometer to 80, stopped at zero
    a = new('dial'); d = ImageDraw.Draw(a); c = 120 * K; d.ellipse((0, 0, 2 * c - 1, 2 * c - 1), fill=(24, 25, 26, 255)); at = lambda v, rr: (c + rr * K * math.cos(math.radians(140 + 260 * v / 80)), c + rr * K * math.sin(math.radians(140 + 260 * v / 80)))
    for v in range(0, 81, 5): d.line((*at(v, 108), *at(v, 94 if v % 10 else 84)), fill=(222, 214, 190, 255), width=(3 if v % 10 else 5) * K)
    for v in range(0, 81, 20): d.text(at(v, 64), str(v), font=F(32), fill=(222, 214, 190, 255), anchor='mm')
    d.text((c, c + 32 * K), 'km/h', font=F(19, 'Medium'), fill=(200, 192, 170, 255), anchor='mm'); d.rounded_rectangle((c - 44 * K, c + 50 * K, c + 44 * K, c + 78 * K), 3 * K, fill=(8, 8, 8, 255)); d.text((c, c + 64 * K), '3 8 1 0 7', font=F(24), fill=(216, 210, 190, 255), anchor='mm'); p = at(1, 88); d.line((c, c, *p), fill=(190, 66, 34, 255), width=6 * K); d.ellipse((c - 12 * K, c - 12 * K, c + 12 * K, c + 12 * K), fill=(52, 50, 48, 255)); put('dial', a)
    # maker's plate, tail lamp, side reflectors
    a = new('maker'); d = ImageDraw.Draw(a); w, h = a.size; d.rounded_rectangle((0, 0, w - 1, h - 1), 10 * K, fill=(150, 146, 134, 255)); d.rounded_rectangle((8 * K, 8 * K, w - 9 * K, h - 9 * K), 6 * K, fill=(38, 58, 62, 255)); d.text((w / 2, 40 * K), 'FAZZARI', font=F(46), fill=(216, 208, 186, 255), anchor='mm'); d.text((w / 2, 76 * K), 'RONZINO 49 cc', font=F(22, 'Medium'), fill=(216, 208, 186, 255), anchor='mm'); put('maker', a)
    for k, base in (('tail', (128, 14, 12)), ('amber', (186, 92, 14))):
        a = new(k); d = ImageDraw.Draw(a); w, h = a.size
        for i in range(0, w, 10 * K):
            for j in range(0, h, 10 * K): s = r.uniform(.75, 1.15); d.rectangle((i, j, i + 10 * K, j + 10 * K), fill=tuple(min(255, int(v * s)) for v in base) + (255,)); d.polygon([(i, j), (i + 10 * K, j), (i + 5 * K, j + 5 * K)], fill=tuple(min(255, int(v * s * 1.35 + 14)) for v in base) + (255,))
        put(k, a)
    # stencil on the crate: only the paint. Sticker on the tank
    a = new('crate'); d = ImageDraw.Draw(a); d.text((150 * K, 32 * K), 'VALDANE', font=F(66), fill=(52, 44, 38, 255), anchor='mm'); put('crate', worn(a, 90, 3, 2.8)); a = new('crate2'); d = ImageDraw.Draw(a); d.text((150 * K, 23 * K), 'MOTORS', font=F(44), fill=(52, 44, 38, 255), anchor='mm'); put('crate2', worn(a, 36, 6, 2.4))
    a = new('sticker'); d = ImageDraw.Draw(a); d.ellipse((0, 0, 130 * K - 1, 130 * K - 1), fill=(214, 204, 178, 255)); d.ellipse((8 * K, 8 * K, 122 * K, 122 * K), outline=(38, 58, 62, 255), width=5 * K); d.text((65 * K, 56 * K), '49', font=F(66), fill=(38, 58, 62, 255), anchor='mm'); d.text((65 * K, 98 * K), 'cc', font=F(28), fill=(38, 58, 62, 255), anchor='mm'); put('sticker', worn(a, 26, 4))
    # the color goes on below the cut edge, or the edges turn black when the picture gets small
    small = im.resize((W, H), Image.LANCZOS); al = small.getchannel('A'); rgb = small.convert('RGB'); solid = Image.new('RGB', (W, H)); m = al.point(lambda v: 255 if v > 200 else 0); solid.paste(rgb, mask=m); wide = solid
    for _ in range(6):
        b = wide.filter(ImageFilter.MaxFilter(5)); k = m.filter(ImageFilter.MaxFilter(5)); wide = Image.composite(wide, b, m); m = k
    out = wide.convert('RGBA'); out.putalpha(al); p = nat + '/assets/props/moped_print.png'; os.makedirs(os.path.dirname(p), exist_ok=True); out.save(p, optimize=True); print(p, os.path.getsize(p))
