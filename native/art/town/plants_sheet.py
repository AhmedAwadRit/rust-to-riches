"""Plant cards: leaves, twigs and blades cut from CC0 pictures (fetch_plants.py) and arranged into sprays, tufts and hedges.
rect(name) gives a card's place on the sheet; running this file paints assets/town/textures/leaves_{a,n}.png.   python plants_sheet.py <raw dir> [preview dir]"""
import math, os, random, sys
N = 2048; Q = N // 4
CARDS = ['spray_a', 'spray_b', 'hedge_a', 'hedge_b', 'pine_a', 'pine_b', 'marram_a', 'marram_b', 'tuft_a', 'tuft_b', 'weed_dock', 'weed_nettle', 'weed_flower', 'bramble', 'buddleia', 'garden']
def rect(n): i = CARDS.index(n); x, y = i % 4, i // 4; e = 3 / N; return x / 4 + e, 1 - (y + 1) / 4 + e, (x + 1) / 4 - e, 1 - y / 4 - e
def paint(raw, preview=None, only=None, source=None):
    """only, source: repaint just these cards on the sheet that is there, from this one plant."""
    import numpy as np
    from PIL import Image, ImageFilter
    D = os.path.join(raw, 'plants'); cache = {}
    def cut(a, x0, y0, x1, y1, up=0, dry=False, tone=(1, 1, 1), sat=1.0):
        """One leaf: part of a source picture in 0..1, turned so its stem is at the bottom middle."""
        k = (a, x0, y0, up, dry, tone, sat)
        if k in cache: return cache[k]
        if source and a != source: return Image.new('RGBA', (8, 8)), Image.new('RGBA', (8, 8))
        g = lambda r: next((os.path.join(D, f'{a}_{r}.{e}') for e in ('png', 'jpg') if os.path.exists(os.path.join(D, f'{a}_{r}.{e}'))), None)
        b = lambda im: im.crop((int(x0 * im.width), int(y0 * im.height), int(x1 * im.width), int(y1 * im.height)))
        d = b(Image.open(g('y' if dry and g('y') else 'd')).convert('RGB')); al = b(Image.open(g('a')).convert('L')).resize(d.size); nm = b(Image.open(g('n')).convert('RGB')).resize(d.size); c = np.asarray(d).astype(float) / 255; l = (c @ [.3, .59, .11])[..., None]; c = np.clip((l + (c - l) * sat) * tone, 0, 1); al = Image.fromarray(np.where(np.asarray(al) > 90, np.asarray(al), 0).astype('uint8'))
        # throw away the bits of other leaves: keep the biggest piece
        q0 = np.asarray(d).max(2) > 14; al = Image.fromarray((np.asarray(al) * q0).astype('uint8')).filter(ImageFilter.MinFilter(3)) if a != 'pine_tree_01' else al; m = np.asarray(al) > 90; lab = biggest(m); al = Image.fromarray((np.asarray(al) * lab).astype('uint8')); o = Image.merge('RGBA', (*Image.fromarray((c * 255).astype('uint8')).split(), al)); n = Image.merge('RGBA', (*nm.split(), al)); bb = al.getbbox() or (0, 0, *al.size); o, n = o.crop(bb), n.crop(bb)
        if up: o, n = o.rotate(up, Image.BICUBIC, expand=True), turn_n(n, up)
        bb = o.getchannel('A').getbbox(); o, n = o.crop(bb), n.crop(bb); f = 640 / max(o.size); o, n = (o, n) if f >= 1 else (i.resize((max(2, int(o.width * f)), max(2, int(o.height * f))), Image.BOX) for i in (o, n)); cache[k] = o, n; return cache[k]
    def biggest(m):
        from collections import deque
        s = m[::4, ::4]; lab = np.zeros(s.shape, int); best, bi, k = 0, 0, 0
        for y, x in zip(*np.nonzero(s)):
            if lab[y, x]: continue
            k += 1; q = deque([(y, x)]); lab[y, x] = k; c = 0
            while q:
                a, b = q.popleft(); c += 1
                for da, db in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    u, v = a + da, b + db
                    if 0 <= u < s.shape[0] and 0 <= v < s.shape[1] and s[u, v] and not lab[u, v]: lab[u, v] = k; q.append((u, v))
            if c > best: best, bi = c, k
        g = Image.fromarray(((lab == bi) * 255).astype('uint8')).resize((m.shape[1], m.shape[0]), Image.BILINEAR); return np.asarray(g) > 60
    def turn_n(n, deg):
        n = n.rotate(deg, Image.BICUBIC, expand=True); a = np.asarray(n).astype(float); x, y = a[..., 0] / 127.5 - 1, a[..., 1] / 127.5 - 1; t = math.radians(deg); a[..., 0] = (x * math.cos(t) - y * math.sin(t) + 1) * 127.5; a[..., 1] = (x * math.sin(t) + y * math.cos(t) + 1) * 127.5; return Image.fromarray(np.clip(a, 0, 255).astype('uint8'), 'RGBA')
    S = 2; A = Image.new('RGBA', (N, N)); B_ = Image.new('RGBA', (N, N))
    if only:
        o_ = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'assets', 'town', 'textures')); A = Image.open(os.path.join(o_, 'leaves_a.png')).convert('RGBA'); B_ = Image.merge('RGBA', (*Image.open(os.path.join(o_, 'leaves_n.png')).convert('RGB').split(), A.getchannel('A')))
    class Card:
        def __init__(s, name): s.a = Image.new('RGBA', (Q * S, Q * S)); s.n = Image.new('RGBA', (Q * S, Q * S)); s.r = random.Random(name); s.name = name
        def leaf(s, lf, x, y, size, ang, dark=1.0, squash=1.0):
            """x, y: where the stem sits, 0..1, y up. ang: 0 up, positive to the left."""
            if only and s.name not in only: return
            o, n = lf; h = max(3, int(size * Q * S)); w = max(2, int(h * o.width / o.height * squash)); o, n = o.resize((w, h), Image.LANCZOS), n.resize((w, h), Image.LANCZOS)
            if dark != 1: c = np.asarray(o).astype(float); c[..., :3] *= dark; o = Image.fromarray(np.clip(c, 0, 255).astype('uint8'), 'RGBA')
            p = Image.new('RGBA', (2 * h + 2, 2 * h + 2)); p.paste(o, (h + 1 - w // 2, 1)); pn = Image.new('RGBA', (2 * h + 2, 2 * h + 2)); pn.paste(n, (h + 1 - w // 2, 1)); p = p.rotate(ang, Image.BICUBIC); pn = turn_n(pn, ang); X, Y = int(x * Q * S) - h - 1, int((1 - y) * Q * S) - h - 1
            x0, y0 = max(X, 0), max(Y, 0); src = (x0 - X, y0 - Y)
            if src[0] >= p.width or src[1] >= p.height or x0 >= s.a.width or y0 >= s.a.height: return
            for im, q in ((s.a, p), (s.n, pn)): im.alpha_composite(q, (x0, y0), src)
        def stem(s, pts, w, col):
            from PIL import ImageDraw
            for im, c in ((s.a, col), (s.n, (128, 128, 255))): ImageDraw.Draw(im).line([(x * Q * S, (1 - y) * Q * S) for x, y in pts], fill=tuple(c) + (255,), width=max(1, int(w * Q * S)), joint='curve')
        def done(s):
            if only and s.name not in only: return
            i = CARDS.index(s.name); p = (i % 4 * Q, i // 4 * Q); A.paste(s.a.resize((Q, Q), Image.LANCZOS), p); B_.paste(s.n.resize((Q, Q), Image.LANCZOS), p)
    tone = (.92, .90, .80); st = lambda k, t=tone, s=.8: [cut('tree_small_02', *b, up=u, tone=t, sat=s) for b, u in (((.02, .33, .26, .47), 90), ((.0, .57, .27, .72), 90), ((.58, .27, .82, .36), -90), ((.56, .37, .83, .46), -90))]
    isl = [cut('island_tree_02', x0, y0, x1, y1, tone=(.86, .90, .78), sat=.75) for x0, y0, x1, y1 in ((0, 0, .16, .42), (.15, 0, .36, .42), (.36, 0, .5, .42), (.5, .02, .66, .42), (0, .6, .19, 1), (.2, .55, .37, 1))]
    sh4 = [cut('shrub_04', *b, tone=(.88, .92, .78), sat=.9) for b in ((.15, .08, .27, .33), (.32, .06, .5, .40), (.22, .62, .36, .93), (.37, .68, .49, .95), (.54, .66, .65, .92))]
    sh2 = [cut('shrub_02', *b, tone=(.86, .93, .80), sat=.9) for b in ((.17, .28, .31, .86), (.52, .28, .64, .86), (.67, .38, .80, .86), (.8, .34, .97, .86))]
    net = [cut('nettle_plant', *b, up=u, tone=(.95, .95, .85), sat=.85) for b, u in (((0, .05, .2, .26), 90), ((.35, .14, .55, .36), 45), ((.0, .55, .22, .73), 90), ((.37, .62, .6, .97), 0), ((.8, .75, 1, .97), 0))]
    dock = [cut('weed_plant_02', *b, up=u, tone=(.92, .95, .85), sat=.8) for b, u in (((.23, 0, .74, .28), 90), ((.75, .16, 1, .52), 180), ((.14, .48, .72, .80), 90), ((.3, .75, .95, 1), 90))]; rusty = cut('weed_plant_02', 0, .1, .26, .6, up=180, sat=.8)
    dan = [cut('dandelion_01', *b, up=u, tone=(.92, .95, .85), sat=.8) for b, u in (((0, .2, .18, .98), 0), ((.2, .18, .40, .80), 180), ((.3, .75, .97, 1), 90))]; yel = [cut('dandelion_01', .57, 0, .79, .28), cut('dandelion_01', .8, 0, 1, .28)]
    blades = [cut('grass_medium_02', *b, tone=t, sat=.8) for t in ((1.0, .98, .80), (1.15, 1.05, .78)) for b in ((0, .0, .18, 1), (.12, .16, .31, 1), (.33, .2, .42, .75), (.6, .15, .84, .95), (.85, 0, 1, 1))] + [cut('grass_medium_02', *b, tone=(.92, .88, .76), sat=.8) for b in ((.42, .05, .63, .78), (.52, .44, .64, .84), (.76, .24, .87, .66))]
    peri = [cut('periwinkle_plant', *b, up=u, tone=(.85, .95, .80), sat=.75) for b, u in (((.30, .78, .62, 1), -45), ((.6, .78, .90, 1), -45), ((.13, .2, .28, .43), 0))]; fl = cut('periwinkle_plant', .28, .22, .55, .5); fl2 = cut('periwinkle_plant', .78, .58, .96, .78); yl = [cut('shrub_03', *b, tone=(.82, .88, .7), sat=.75) for b in ((.0, .28, .33, .70), (.46, .6, .76, .98), (.3, .12, .52, .4))]
    pine = [cut('pine_tree_01', 0, .02, .24, .46, tone=(.95, 1.05, .85), sat=.8), cut('pine_tree_01', .64, .32, .95, .54, up=65, tone=(.95, 1.05, .85), sat=.8)]
    wood = (78, 66, 52)
    for nm, L_, lo in (('spray_a', st(0), .115), ('spray_b', st(0, (1.0, .92, .72)) + isl[:3], .125)):
        c = Card(nm); r = c.r
        for _ in range(3):
            tw = []
            for i in range(7): a0 = r.uniform(-1.15, 1.15); x, y = .5, .03; L0 = r.uniform(.5, .9); pts = [(x, y)]; [pts.append((x := x + math.sin(-a0) * L0 / 8 + r.uniform(-.008, .008), y := min(.93, max(.05, y + math.cos(a0) * L0 / 8 + .004)))) for k in range(8)]; tw.append((pts, a0)); c.stem(pts, .007, wood)
            for pts, a0 in tw:
                for k in range(1, 9):
                    for sg in (-1, 1): c.leaf(r.choice(L_), pts[k][0], pts[k][1], r.uniform(lo * .8, lo * 1.25), math.degrees(a0) + sg * r.uniform(25, 75), r.uniform(.62, 1.05), r.uniform(.6, 1))
        c.done()
    for nm, L_, lo in (('hedge_a', sh4 + st(0)[:2], .085), ('hedge_b', isl + sh4[:3], .095)):
        c = Card(nm); r = c.r
        for k in range(420): f = k / 420; a = r.uniform(0, 6.283); q = r.random() ** .5 * .43; c.leaf(r.choice(L_), .5 + math.cos(a) * q, .5 + math.sin(a) * q, r.uniform(lo * .8, lo * 1.2), r.uniform(-80, 80) - math.cos(a) * 40, .40 + .62 * f, r.uniform(.55, 1))
        c.done()
    for nm, n in (('pine_a', 26), ('pine_b', 34)):
        c = Card(nm); r = c.r; pts = [(.5, .02), (.49, .3), (.52, .6), (.5, .85)]; c.stem(pts, .014, wood)
        for k in range(n): f = k / n; y = .05 + .72 * f; sg = 1 if k % 2 else -1; c.leaf(r.choice(pine), .5 + r.uniform(-.02, .02), y, r.uniform(.30, .40) * (1 - .3 * f), sg * r.uniform(28, 75) * (1 - .5 * f), r.uniform(.6, 1.05))
        c.leaf(pine[0], .5, .68, .30, 0); c.done()
    for nm, n, dry in (('marram_a', 95, .5), ('marram_b', 80, .75)):
        c = Card(nm); r = c.r
        for k in range(n): x = .5 + r.gauss(0, .10); a = (x - .5) * -150 + r.uniform(-16, 16) - 9; c.leaf(r.choice(blades[5:] if r.random() < dry else blades[:5]), min(.9, max(.1, x)), -.02, r.uniform(.45, .95), max(-62, min(62, a)), r.uniform(.55, 1.05), r.uniform(.5, .9))
        c.done()
    for nm, n, dry, hh in (('tuft_a', 150, .3, .5), ('tuft_b', 130, .6, .62)):
        c = Card(nm); r = c.r
        for k in range(n): x = r.uniform(.12, .88); c.leaf(r.choice(blades[5:] if r.random() < dry else blades[:5]), x, -.02, r.uniform(.2, hh), (x - .5) * -60 + r.uniform(-24, 24), r.uniform(.5, 1.0), r.uniform(.8, 1.5))
        c.done()
    c = Card('weed_dock'); r = c.r
    for k in range(17): a = r.uniform(-75, 75); c.leaf(rusty if k in (3, 9) else r.choice(dock), .5 + r.uniform(-.05, .05), .02, r.uniform(.4, .8) * (1 - abs(a) / 220), a, r.uniform(.6, 1.05), r.uniform(.6, 1))
    c.done(); c = Card('weed_nettle'); r = c.r
    for s_ in range(6):
        x = .22 + s_ * .11; h = r.uniform(.6, .95); lean = r.uniform(-.1, .1); c.stem([(x, 0), (x + lean * .5, h * .5), (x + lean, h)], .008, (84, 92, 52))
        for k in range(9): f = (k + 1) / 9; [c.leaf(r.choice(net), x + lean * f, h * f, .20 * (1.15 - .75 * f), sg * r.uniform(60, 110), r.uniform(.6, 1.05), r.uniform(.6, 1)) for sg in (-1, 1)]
    c.done(); c = Card('weed_flower'); r = c.r
    for k in range(20): a = r.uniform(-85, 85); c.leaf(r.choice(dan), .5 + r.uniform(-.06, .06), .02, r.uniform(.28, .5), a, r.uniform(.6, 1.05))
    for k in range(5): x, y = .5 + r.uniform(-.28, .28), r.uniform(.45, .8); c.stem([(.5, .05), ((x + .5) / 2, y * .6), (x, y)], .008, (120, 124, 80)); c.leaf(r.choice(yel), x, y - .05, .12, r.uniform(-30, 30))
    c.done(); c = Card('bramble'); r = c.r
    for s_ in range(9):
        a0 = r.uniform(-1.2, 1.2); x, y = .5 + r.uniform(-.2, .2), 0; pts = [(x, y)]
        for k in range(9): a0 += .10 * (1 if a0 > 0 else -1); x -= math.sin(a0) * .095; y += math.cos(a0) * .11; pts.append((min(.96, max(.04, x)), min(.94, max(.02, y))))
        c.stem(pts, .008, (92, 58, 52)); [c.leaf(r.choice(yl + net), px, py, r.uniform(.09, .15), r.uniform(-120, 120), r.uniform(.5, 1.0), r.uniform(.6, 1)) for px, py in pts[1:] for _ in range(4)]
    c.done(); c = Card('buddleia'); r = c.r
    for s_ in range(8):
        a0 = r.uniform(-.75, .75); x, y = .5 + r.uniform(-.08, .08), 0; pts = [(x, y)]
        for k in range(8): x -= math.sin(a0) * .1; y += math.cos(a0) * .1; a0 *= 1.06; pts.append((min(.95, max(.05, x)), min(.86, y)))
        c.stem(pts, .008, wood); [c.leaf(r.choice(sh2), px, py, r.uniform(.17, .28), math.degrees(a0) + sg * r.uniform(35, 90), r.uniform(.55, 1.05), r.uniform(.7, 1)) for px, py in pts[1:] for sg in (-1, 1)]
        px, py = pts[-1]
        for k in range(34): f = k / 34; q = .035 * (1 - f * .8); c.leaf(fl2, px + r.uniform(-q, q) - math.sin(a0) * .17 * f, py + math.cos(a0) * .17 * f, .028, r.uniform(0, 360), r.uniform(.5, .85))
    c.done(); c = Card('garden'); r = c.r
    for k in range(150): f = k / 150; x = r.uniform(.1, .9); y = r.uniform(.0, .55 + .1 * math.sin(x * 9)); c.leaf(r.choice(peri + sh4 + sh2), x, y, r.uniform(.09, .20), r.uniform(-75, 75), .45 + .6 * f, r.uniform(.6, 1))
    for k in range(20): x = r.uniform(.12, .88); y = r.uniform(.35, .72); c.leaf(r.choice([fl, fl2, yel[0], yel[1]]), x, y, r.uniform(.06, .10), r.uniform(0, 360), r.uniform(.8, 1.05), r.uniform(.7, 1))
    c.done()
    # color under the empty parts, so edges do not go dark in the mip levels
    def blur(q, s):
        for ax in (0, 1): c = np.cumsum(np.pad(q, [(s + 1, s) if k == ax else (0, 0) for k in range(3)]), axis=ax, dtype='float64'); n = q.shape[ax]; q = ((np.take(c, range(2 * s + 1, 2 * s + 1 + n), ax) - np.take(c, range(n), ax)) / (2 * s + 1)).astype('float32')
        return q
    def bleed(im, base):
        a = np.asarray(im).astype('float32'); al = a[..., 3:] / 255; rgb = a[..., :3] * al; out = np.where(al > .5, a[..., :3], 0); have = al > .5
        for s in (2, 6, 18, 50, 140): k = blur(al, s); c = blur(rgb, s) / np.maximum(k, 1e-5); f = (~have) & (k > .002); out = np.where(f, c, out); have = have | f
        out = np.where(have, out, base); return np.dstack([out, a[..., 3]])
    a = bleed(A, (70, 80, 45)); n = bleed(B_, (128, 128, 255)); T = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'assets', 'town', 'textures'))
    Image.fromarray(np.clip(a, 0, 255).astype('uint8'), 'RGBA').save(os.path.join(T, 'leaves_a.png')); Image.fromarray(np.clip(n[..., :3], 0, 255).astype('uint8')).save(os.path.join(T, 'leaves_n.png')); print('leaves ok')
    if preview: b = Image.new('RGBA', (N, N), (120, 128, 138, 255)); b.alpha_composite(Image.fromarray(np.clip(a, 0, 255).astype('uint8'), 'RGBA')); b.convert('RGB').resize((1500, 1500), Image.LANCZOS).save(os.path.join(preview, 'leaves_view.png'))
if __name__ == '__main__': paint(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else None, sys.argv[3].split(',') if len(sys.argv) > 3 else None, sys.argv[4] if len(sys.argv) > 4 else None)
