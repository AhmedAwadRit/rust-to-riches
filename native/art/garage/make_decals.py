"""The last tenant's lettering, painted over and coming back through, for the outside of the closed shutters.   python make_decals.py"""
import os, sys, numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage as nd
HERE = os.path.dirname(os.path.abspath(__file__)); FB = os.path.normpath(HERE + '/../../../node_modules/@fontsource/bowlby-one/files/bowlby-one-latin-400-normal.woff2')
def make(name, lines, W=1024, H=512, size=170):
    im = Image.new('L', (W, H), 0); d = ImageDraw.Draw(im); y = H / 2 - size * .62 * (len(lines) - 1)
    for t in lines:
        s = size
        while d.textlength(t, font=ImageFont.truetype(FB, s)) > W * .94: s -= 4
        d.text((W / 2, y), t, fill=255, font=ImageFont.truetype(FB, s), anchor='mm'); y += size * 1.24
    a = np.asarray(im, np.float32) / 255; r = np.random.default_rng(5); n = lambda s: (lambda q: (q - q.min()) / (q.max() - q.min()))(nd.gaussian_filter(r.standard_normal((H, W)), s))
    a *= np.clip(.25 + n(40) * .9 + (n(3) - .5) * 1.1 + (n(1) - .5) * .6, 0, 1) * .62; o = np.zeros((H, W, 4), np.float32); o[..., :3] = np.array([205, 200, 182]) / 255; o[..., 3] = a
    Image.fromarray((o * 255).astype(np.uint8), 'RGBA').save(f'{HERE}/../../assets/garage/{name}.png')
make('ghost_left', ['PELL & SON', 'BOAT REPAIR']); make('ghost_right', ['HULLS', 'KEELS', 'OUTBOARDS'], size=130)
