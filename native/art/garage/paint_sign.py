"""The lettering on the board over the shutters: a mask, 11.4 m x 0.76 m.   python native/art/garage/paint_sign.py
Red: the new name. Green: what was painted there before. Blue: how thick the paint went on (brush laps)."""
import os, random
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); UI = os.path.join(HERE, '../../assets/ui/fonts'); OUT = os.path.join(HERE, '../../assets/garage/textures')
W, H = 4096, 272; S = H / .76                       # pixels in a meter
font = lambda f, m: ImageFont.truetype(os.path.join(UI, f), int(m * S))
def lay(d, text, f, x, y, spread=0.0):
    """letter by letter, each a little off, as by hand. x: left edge in meters. Returns where it ends."""
    r = random.Random(text)
    for c in text:
        d.text((x * S, y * S + r.uniform(-1.2, 1.2)), c, font=f, fill=255, anchor='ls'); x += f.getlength(c) / S + spread
    return x
def width(text, f, spread=0.0): return sum(f.getlength(c) / S + spread for c in text) - spread
new = Image.new('L', (W, H)); d = ImageDraw.Draw(new)
big, small = font('hex_sign.ttf', .50), font('BarlowCondensed-SemiBold.ttf', .235)
name = 'RUST TO RICHES'; w = width(name, big, .09); x = (11.4 - w) / 2; lay(d, name, big, x, .57, .09)
left, right = ['BODY WORK', 'REPAIRS'], ['CARS BOUGHT', '555-0142']
for lines, cx in ((left, x / 2), (right, 11.4 - x / 2)):
    for i, t in enumerate(lines): lay(d, t, small, cx - width(t, small, .012) / 2, .335 + i * .265, .012)
for a in (x - .22, x + w + .19): d.rectangle([a * S, .16 * S, (a + .03) * S, .62 * S], fill=255)
old = Image.new('L', (W, H)); o = ImageDraw.Draw(old); f = font('BarlowCondensed-SemiBold.ttf', .62); t = 'CAREEN TIRE & BRAKE'; lay(o, t, f, (11.4 - width(t, f, .06)) / 2, .61, .06)
old = old.filter(ImageFilter.GaussianBlur(2.2))
g = np.random.default_rng(5); laps = g.normal(size=(H, 64)); laps = np.asarray(Image.fromarray((127 + 40 * laps).clip(0, 255).astype('uint8')).resize((W, H), Image.BICUBIC).filter(ImageFilter.GaussianBlur(1.1)))
os.makedirs(OUT, exist_ok=True); Image.merge('RGB', (new, old, Image.fromarray(laps))).save(os.path.join(OUT, 'sign_name.png'), optimize=True); print('sign_name.png', W, H)
