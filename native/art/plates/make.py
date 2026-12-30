"""License plates: an empty one and a strip of letters. vehicles/plate.gdshader puts them together, so every car has a number of its own.
python native/art/plates/make.py"""
import math, os
from PIL import Image, ImageDraw, ImageFont
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../assets/vehicles')
F = lambda s: ImageFont.truetype('C:/Windows/Fonts/bahnschrift.ttf', s)
CHARS = '0123456789ABCDEFGHKLMNPRSTVXYZ '   # no I, J, O, Q, U, W: hard to read or too wide
CW, CH = 128, 256
strip = Image.new('L', (CW * 16, CH * 2), 0); d = ImageDraw.Draw(strip)
for i, c in enumerate(CHARS): d.text(((i % 16 + .5) * CW, (i // 16 + .5) * CH + 4), c, font=F(186), fill=255, anchor='mm')
strip.resize((1024, 256), Image.LANCZOS).save(os.path.join(out, 'plate_glyphs.png'), optimize=True)
W, H = 2048, 434   # 520 x 110 mm
im = Image.new('RGB', (W, H), (226, 223, 208)); d = ImageDraw.Draw(im)
d.rounded_rectangle((16, 16, W - 17, H - 17), 32, outline=(25, 25, 28), width=12); d.rectangle((40, 40, 184, H - 41), fill=(196, 92, 40)); d.text((112, 320), 'CM', font=F(88), fill=(240, 236, 222), anchor='mm')
d.polygon([(112 + 48 * math.sin(k * math.pi / 3), 156 - 48 * math.cos(k * math.pi / 3)) for k in range(6)], outline=(240, 236, 222), width=10)
im.resize((512, 128), Image.LANCZOS).save(os.path.join(out, 'plate_blank.png'), optimize=True)
