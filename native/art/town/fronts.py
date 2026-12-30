"""What makes the five places a car trader visits tell themselves apart from the road: the auction hall, the gas station, the junkyard, the parts store,
the paint shop. Every piece is there because somebody works with it. Called from shops.py inside each builder; spots stay free (plan.json)."""
from works import *
CANS = ['#A8322B', '#C46A3A', '#D9A93A', '#E8DDA8', '#7E9A62', '#3E6B58', '#4E8A98', '#2F5A78', '#27324A', '#6B5A6A', '#B79AA6', '#EDE6D3', '#9A9C98', '#3A3D40']

def hubcap(F, x, y, z, R=.18, k=0):
    """Faces +z."""
    with F.at(x, y, z, 0, 90):
        F.mat('zinc', (.86, .87, .88) if k % 3 else (.70, .70, .69), decay=.05 + .12 * (k % 3 == 0)); F.lathe([(R, 0), (R * .97, .014), (R * .80, .022), (R * .72, .012), (R * .40, .020), (R * .30, .036), (.0001, .040)], 18)
    F.mat('plain', '#1B1D1E'); n = (6, 8, 5)[k % 3]
    for i in range(n): a = 6.283 * i / n; c, s = math.cos(a), math.sin(a); p = [(x + R * q * c - R * w * s, y + R * q * s + R * w * c, z + .0245) for q, w in ((.50, -.045), (.70, -.075), (.70, .075), (.50, .045))]; F.quad(*p)
def tire_up(F, x, y, z, R=.30):
    """Standing, its axle along x."""
    with F.at(x, y + R, z, 0, 0, 90): F.mat('rubber', (.95, .95, .95)); F.lathe([(R * .62, -.075), (R * .84, -.085), (R * .97, -.06), (R, -.03), (R, .03), (R * .97, .06), (R * .84, .085), (R * .62, .075), (R * .60, 0), (R * .62, -.075)], 16)
def exhausts(K, x0, top, n=7, step=.23):
    """New exhausts on a rail, sorted by length like the pipes of an organ. Hung on the current wall face."""
    F = K.F; F.mat('steel', '#3A3E40', decay=.3); F.box(x0 - .12, top - .02, .0, x0 + (n - 1) * step + .12, top + .02, .05, .004)
    for i in range(n):
        x = x0 + i * step; L = 1.05 + .22 * i; m = top - .25 - .40 * L; F.mat('zinc', (.74, .74, .76), decay=.04 + .05 * (i % 3 == 1)); F.tube([(x, top - .04, .08), (x, top - L, .08)] + ([(x + .10, top - L - .12, .10)] if i % 2 else []), .021, 7, bend=.05)
        F.lathe([(.022, m - .30), (.066, m - .26), (.070, m - .24), (.070, m + .24), (.066, m + .26), (.022, m + .30)], 10, x=x, z=.09); F.mat('steel', '#3A3E40'); F.tube([(x, top + .01, .05), (x, top - .01, .115), (x, top - .06, .10)], .006, 4)
def chair(F, x, z, ry=0, y=0, tint='#7A4B32'):
    with F.at(x, y, z, ry):
        F.mat('plain', tint, decay=.2); F.box(-.20, .43, -.19, .20, .46, .20, .004); F.box(-.20, .60, -.225, .20, .84, -.205, .004); F.mat('steel', '#5A6064', decay=.2)
        for s in (-1, 1): F.tube([(s * .19, 0, .21), (s * .19, .43, .16), (s * .19, .43, -.18), (s * .19, 0, -.24)], .010, 4, bend=.03); F.tube([(s * .19, .43, -.18), (s * .19, .86, -.225)], .010, 4)
def horn(F, x, y, z, ry=0):
    with F.at(x, y, z, ry, 80): F.mat('plain', '#8C949A', decay=.35); F.lathe([(.035, -.10), (.045, 0), (.075, .12), (.13, .21), (.20, .26), (.205, .265), (.125, .20), (.0001, .10)], 14)
def pressed(M, x, y, z, ry, tint, seed, a=.54, h=.70, c=.40):
    """A car after the press: a cube with folds all round."""
    def bend(p):  # sheets folded in layers, corners pushed in; the same shift for the same place, so the faces stay closed
        X, Y, Z = p[..., 0], p[..., 1], p[..., 2]; s = seed * 1.7; tri = lambda q: 2 * np.abs(q / 3.1416 % 2 - 1) - 1; out = .016 * tri(21 * Y + 4 * Z + 3 * X + s) + .012 * np.sin(7 * X + 9 * Z + 2 * s); k = 1 - .10 * ((np.abs(X) / a) * (np.abs(Z) / c)) ** 3
        return np.stack([X * k * (1 + out / a), Y + .012 * np.sin(9 * X + 7 * Z + 2.2 * s) * np.sin(3.1416 * np.clip(Y / h, 0, 1)), Z * k * (1 + out * 1.3 / c)], -1)
    with M.at(x, y, z, ry):
        for ax, sg in ((0, 1), (0, -1), (2, 1), (2, -1), (1, 1), (1, -1)):
            M.mat('sheet' if ax != 1 else 'rust', np.array(srgb(tint)) * (1 if ax else .86), decay=.42); half = np.array([a, h / 2, c]); u, v = [q for q in (0, 1, 2) if q != ax]; nu, nv = (7, 11) if ax != 1 else (6, 5); g = np.zeros((nv, nu, 3)); g[..., ax] = sg * half[ax]; g[..., u] = np.linspace(-half[u], half[u], nu)[None, :]; g[..., v] = np.linspace(-half[v], half[v], nv)[:, None]
            if ax == 0: g[..., 1] = np.linspace(-half[1], half[1], nu)[None, :]; g[..., 2] = np.linspace(-half[2], half[2], nv)[:, None]
            g[..., 1] += h / 2; q = np.cross(g[0, 1] - g[0, 0], g[1, 0] - g[0, 0])[ax] * sg; M.grid(bend(g), flip=q < 0, smooth=False)
def lettered(K, name, x, y, z, w, ry=0, back='#2C3134', lit=0):
    """A sign on a board of its own, facing +z of the frame turned by ry."""
    import signs as SG; h = w * SG.L[name][1] / SG.L[name][0]
    with K.at(x, y, z, ry): K.M.mat('siding', back, decay=.4); K.M.box(-w / 2 - .03, -h / 2 - .03, -.03, w / 2 + .03, h / 2 + .03, .0, .005); sign(K, name, 0, 0, .004, w=w, lit=lit)

def auction_front(K):
    """In world axes, floor at 0. The hall: x -150..-114, z -41..-23; its front posts stand at z -23.25."""
    M, F = K.M, K.F; r = K.r
    for i, x in enumerate((-147, -137, -127, -117)):  # a number at the head of every place
        M.mat('wood_old', (.8, .76, .7)); M.box(x - .035, -.1, -11.95, x + .035, 1.95, -11.88, .006); M.mat('concrete'); M.box(x - .2, -.05, -12.1, x + .2, .10, -11.72, .02); K.box(x - .2, 0, -12.1, x + .2, 1.9, -11.72, 'wood')
        for s in (0, 180): lettered(K, f'lot{i + 1}', x, 1.72, -11.87 if s == 0 else -11.96, .46, s, '#24405C')
    x = -142.6; M.mat('zinc', (.62, .64, .65), decay=.35); [M.cyl(.055, -.2, 5.0, 10, x, z) for z in (7.5, 9.3)]; [K.box(x - .06, 0, z - .06, x + .06, 5, z + .06, 'metal') for z in (7.5, 9.3)]; M.mat('siding', '#1E3A4A', decay=.3); M.box(x - .05, 2.86, 7.35, x + .05, 4.92, 9.45, .01)
    [sign(K, 'auct_pole', x + s * .054, 3.89, 8.4, w=2.0, ry=90 * s) for s in (1, -1)]
    lettered(K, 'rules', -137.93, 1.72, -23.10, 1.15); lettered(K, 'register', -120.13, 2.15, -23.10, 1.25); [K.box(x - .5, .9, -23.2, x + .5, 2.5, -23.05, 'wood') for x in (-137.93,)]
    M.mat('fabric', '#EDE6D3'); M.box(-149.2, 3.02, -23.10, -144.3, 3.64, -23.085, .002); sign(K, 'banner', -146.75, 3.33, -23.08, w=4.8); F.mat('rope'); [F.tube([(a, y, -23.09), (b, y + .05, -23.2)], .007, 4) for a, b in ((-149.2, -149.75), (-144.3, -143.95)) for y in (3.05, 3.60)]
    for x, ry in ((-137.93, -25), (-126.07, 25)): horn(F, x, 3.40, -22.98, ry); F.mat('steel', '#3A3E40'); F.box(x - .03, 3.30, -23.16, x + .03, 3.42, -22.96, .004)
    for j, z in enumerate((-35.4, -34.3)):  # two rows for those who came early
        for i in range(15):
            if r.random() < .12: continue
            chair(F, -144.6 + i * .66 + r.uniform(-.05, .05), z + r.uniform(-.06, .06), r.uniform(-12, 12), .015, '#7A4B32' if (i + j) % 5 else '#3E5F6B')
        K.box(-144.9, 0, z - .22, -135.0, .8, z + .2, 'wood')
    with K.at(-147.6, .015, -26.2, 20):  # the fish scale nobody dared to throw away
        M.mat('steel', '#5C6B70', decay=.5); M.box(-.5, .0, -.4, .5, .16, .4, .02); M.box(-.09, .16, -.38, .09, 1.35, -.22, .01); M.mat('plain', '#2F5A6B', decay=.3)
        with M.at(0, 1.58, -.30, 0, 90): M.lathe([(.0001, -.09), (.30, -.09), (.32, -.06), (.32, .06), (.30, .08)], 22); M.mat('plain', '#EFE8D6'); M.lathe([(.29, .07), (.0001, .071)], 22)
        F.mat('plain', '#23292B'); [F.quad(*[(q * math.cos(a) - w * math.sin(a), 1.58 + q * math.sin(a) + w * math.cos(a), -.226) for q, w in ((.21, -.006), (.27, -.006), (.27, .006), (.21, .006))]) for a in np.linspace(-.9, 4.04, 13)]; F.box(-.008, 1.58, -.226, .008, 1.80, -.222, 0); K.box(-.5, 0, -.4, .5, 1.8, .4, 'metal')
    for i in range(11): crate(F, -115.6 - (i % 3) * .66, .015 + (i // 3) * .30, -25.4 + .1 * (i % 2), r.uniform(-5, 5), .62, .42, .28, srgb('#3E6B8C' if i % 4 else '#D9D4C6'), 'plain')
    K.box(-117.4, 0, -25.7, -115.2, 1.1, -25.1, 'wood')

def oil_rack(K):
    """Between two pumps: engine oil, for those who only look once they are here."""
    F = K.F; F.mat('steel', '#C9CCC8', decay=.2); [F.box(x - .012, .16, z - .012, x + .012, 1.18, z + .012, 0) for x in (-.17, .17) for z in (-.17, .17)]
    for k, y in enumerate((.30, .60, .90)):
        F.mat('steel', '#C9CCC8', decay=.2); F.box(-.18, y - .015, -.18, .18, y, .18, .003)
        for i in range(4):
            for z in (-.09, .09): F.mat('plain', ('#D9A93A', '#23292B', '#A5342B')[(i + k) % 3 if i < 3 else k]); F.box(-.155 + i * .08, y, z - .045, -.095 + i * .08, y + .17, z + .045, .008); F.mat('plain', '#EDE6D3'); F.box(-.140 + i * .08, y + .17, z - .012, -.112 + i * .08, y + .20, z + .012, .002)
def news_box(K, name, tint):
    M = K.M; M.mat('plain', tint, decay=.28); M.box(-.22, .30, -.20, .22, 1.02, .20, .02); M.extrude([(-.22, 1.02), (.22, 1.02), (.22, 1.12), (-.22, 1.12)], -.20, .06, .01); M.mat('steel', '#3A3D40', decay=.4); M.box(-.05, .03, -.05, .05, .30, .05, .004); M.box(-.18, .0, -.16, .18, .04, .16, .006); sign(K, name, 0, .74, .204, w=.34); K.box(-.22, 0, -.2, .22, 1.1, .2, 'metal')
def bottle_cage(K, L=1.7):
    M, F = K.M, K.F; M.mat('steel', '#D9D4C6', decay=.35); [M.box(x - .02, .0, z - .02, x + .02, 1.55, z + .02, .003) for x in (0, L / 2, L) for z in (.06, .62)]; [M.box(-.03, y, .04, L + .03, y + .03, .64, .004) for y in (.05, .78, 1.53)]
    for k, y in enumerate((.08, .81)):
        for i in range(5): F.mat('plain', '#D9D6CC' if (i + k) % 4 else '#C46A3A', decay=.25); x = .20 + i * .325; F.lathe([(.10, y), (.14, y + .03), (.145, y + .30), (.10, y + .38), (.03, y + .41), (.05, y + .42), (.05, y + .50), (.0001, y + .50)], 10, x=x, z=.34)
    N = K.N; N.mat('plain'); [N.add(np.array(q), [[0, 1, 2], [0, 2, 3]], n, np.array([[0, 0], [w, 0], [w, 1.5], [0, 1.5]]) / .5) for q, n, w in (([(0, .05, .64), (L, .05, .64), (L, 1.55, .64), (0, 1.55, .64)], (0, 0, 1), L), ([(L, .05, .64), (L, .05, .04), (L, 1.55, .04), (L, 1.55, .64)], (1, 0, 0), .6), ([(0, .05, .04), (0, .05, .64), (0, 1.55, .64), (0, 1.55, .04)], (-1, 0, 0), .6))]; sign(K, 'propane', L / 2, 1.18, .655, w=.62); K.box(0, 0, 0, L, 1.55, .64, 'metal')
def gas_front(K, b, k):
    """b: the kiosk's (w, d); in its own frame, front to +z."""
    w, d = b; F = K.F
    for x, n, t in ((.92, 'news', '#A5342B'), (1.42, 'news2', '#2F5A78')):
        with K.at(x, .03, d / 2 + .32): news_box(K, n, t)
    with K.at(w / 2, .03, 1.6, 90): bottle_cage(K)
    with K.face('front', w, d): sign(K, 'coffee', 1.25, 1.75, -.088, w=.62); sign(K, 'oilad', 2.75, 1.85, -.088, w=.66); sign(K, 'open', 4.45, 1.62, -.10, w=.34); sign(K, 'school', 7.9, 1.8, -.088, w=.42)
def gas_yard(K):
    F = K.F
    with K.at(119.4, .0, -11.3, 20): phone_box(K)
    [tire_flat(F, 133.5, .1 + .18 * i, -5.7 + .02 * (i % 2)) for i in range(4)]; K.box(133.2, 0, -6, 133.8, .75, -5.4, 'metal'); lettered(K, 'air', 134.37, 1.62, -4.5, .5, -90, '#23292B'); F.mat('steel', '#C9CCC8'); F.box(134.40, 1.3, -4.53, 134.44, 1.8, -4.47, .003)

def junk_front(K, z0):
    """Street side of the junkyard, z0: line of the sheet wall. The street is on the -z side."""
    M, F = K.M, K.F; r = K.r; T_ = ['#8C3B32', '#3E5F7A', '#C9C2B0', '#6B7A5E', '#A98A3E', '#B9BCBA', '#7A2E3A', '#4E6A62', '#D9D4C6', '#5E7A84']; k = 0
    for x in (-129.45, -118.55):  # five pressed cars make a gate post
        for i in range(5): pressed(M, x + r.uniform(-.05, .05), i * .70, z0 + .72 + r.uniform(-.05, .05), r.uniform(-7, 7), T_[k % 10], k + 1); k += 1
        K.box(x - .55, 0, z0 + .3, x + .55, 3.5, z0 + 1.15, 'metal')
    for x, a in ((-128.2, -96), (-119.8, -84)):
        with K.at(x, .10, z0 + .16, a): chain_fence(K, 4.1, 2.1, 2.05, decay=.55); F.mat('steel', '#5A5048', decay=.7); F.beam((.05, .1, 0), (4.05, 2.05, 0), .02, .03, 0)
    with K.at(-130.1, 0, z0 - .075, 180):  # found, washed, for sale
        for i in range(17): hubcap(F, .1 + (i % 6) * .47 + r.uniform(-.05, .05) + .2 * (i // 6 % 2), 1.98 - (i // 6) * .46 + r.uniform(-.05, .05), .0, r.choice((.16, .18, .19)), i)
    lettered(K, 'cash', -115.9, 1.42, z0 - .11, 2.2, 180, '#7A6A3A'); lettered(K, 'dog', -119.6, 1.55, z0 - .16, .5, 180)
    with K.at(-109.3, 0, 41.6, 180): M.mat('wood_old', (.75, .72, .66)); [M.box(q - .04, -.2, -.09, q + .04, 2.15, -.03, .005) for q in (-.5, .5)]; lettered(K, 'prices', 0, 1.45, 0, 1.15); K.box(-.6, 0, -.1, .6, 2.1, .02, 'wood')
    with K.at(-112.4, 0, 43.0, 172):  # the dog is out
        M.mat('siding', '#8C5A2E', decay=.5); M.box(-.42, .05, -.5, -.38, .62, .4, .004); M.box(.38, .05, -.5, .42, .62, .4, .004); M.box(-.42, .05, -.5, .42, .62, -.46, .004); M.box(-.42, .05, .36, -.2, .62, .4, .004); M.box(.2, .05, .36, .42, .62, .4, .004); [M.extrude([(-.42, .62), (.42, .62), (0, .94)], z, z + .04, .003) for z in (-.5, .36)]; M.mat('wood_dark'); M.box(-.4, .04, -.48, .4, .08, .38, .003); M.mat('felt', (.5, .5, .48)); [M.beam((s * .24, .80, -.56), (s * .24, .80, .52), .62, .02, .003, up=(s * .6, .8, 0)) for s in (-1, 1)]
        F.mat('fabric', '#6B4A3A'); F.box(-.34, .08, -.4, .34, .15, .3, .03); F.mat('steel', '#C9CCC8'); F.lathe([(.11, .0), (.13, .07), (.12, .07), (.09, .015), (.0001, .014)], 12, x=.55, z=.75); F.mat('steel', '#4A4540', decay=.6); F.tube([(.46, .3, .3), (.62, .02, .5), (.3, .012, 1.2), (-.2, .012, 1.35), (-.5, .012, 1.0)], .008, 4, bend=.1); K.box(-.45, 0, -.5, .45, .95, .42, 'wood')

def parts_front(K, w, d):
    F = K.F; r = K.r
    with K.face('front', w, d):  # hub caps in the left window, belts and a poster in the right one
        for i in range(21): hubcap(F, 1.0 + (i % 7) * .53, 2.28 - (i // 7) * .47, -.36, .19, i)
        sign(K, 'batteries', 12.4, 1.85, -.088, w=.78); sign(K, 'open', 6.43, 1.60, -.10, w=.32); F.mat('rubber', (.8, .8, .8))
        for i in range(8): x = 7.75 + i * .32; F.tube([(x + .11 * math.cos(a), 2.12 + (.30 + .03 * (i % 3)) * math.sin(a) - .1, -.35) for a in np.linspace(0, 6.283, 13)], .009, 4)
    with K.face('left', w, d):
        exhausts(K, 5.62, 2.86, 7, .235); sign(K, 'exhausts', 6.32, 3.16, .03, w=1.75); M = K.M
        with K.at(9.9, .02, .10):  # the bin for old batteries
            M.mat('plain', '#3F6B58', decay=.4); [M.box(*q, .006) for q in ((-.6, .08, .0, .6, .72, .04), (-.6, .08, .66, .6, .60, .70), (-.6, .08, .0, -.56, .68, .70), (.56, .08, .0, .6, .68, .70), (-.6, .06, .0, .6, .10, .70))]
            for i in range(14): F.mat('plain', ('#23282B', '#2F3A44', '#C9CCC8', '#A5342B')[i % 4 if i % 5 else 0]); a = r.uniform(-30, 30); x, z, y = -.40 + (i % 5) * .20, .20 + (i // 5) * .16, .46 + .10 * (i % 2); 
            for i in range(14):
                with F.at(-.40 + (i % 5) * .20, .44 + .07 * (i % 3), .18 + (i // 5) * .17, r.uniform(-30, 30), r.uniform(-12, 12)): F.mat('plain', ('#23282B', '#2F3A44', '#8C949A', '#7A2E26')[i % 4]); F.box(-.12, 0, -.08, .12, .19, .08, .006); F.mat('steel'); [F.cyl(.012, .19, .21, 6, q, .04) for q in (-.08, .08)]
            sign(K, 'oldbatt', 0, .36, .704, w=.8); K.box(-.6, 0, 0, .6, .75, .7, 'metal')
        with K.at(12.62, .02, .08):  # a rack of tires, next to where they are fitted
            M.mat('steel', '#C46A3A', decay=.4); [M.box(x - .02, 0, z - .02, x + .02, 1.55, z + .02, .003) for x in (0, 1.25) for z in (.10, .52)]; [M.box(-.02, y, z - .018, 1.27, y + .036, z + .018, .003) for y in (.14, .88) for z in (.12, .50)]
            [tire_up(F, .13 + i * .198, y, .31, .30 + .012 * (i % 2)) for y in (.13, .87) for i in range(6)]; K.box(-.05, 0, 0, 1.3, 1.6, .62, 'metal')

def dab(F, x, y, z, w, h, tint, r):
    """One pull of a wide brush: straight sides, ragged end."""
    F.mat('plain', tint, decay=0); n = 5; top = [(x - w / 2 + w * i / (n - 1), y + h / 2 + r.uniform(-.006, .006), z) for i in range(n)]; low = [(x - w / 2 + w * i / (n - 1), y - h / 2 - r.uniform(0, .035), z) for i in range(n)]; F.grid(np.array([low, top]))
def paint_front(K, w, d):
    """Every tin that was ever opened here got one pull of the brush on the wall beside the shutter."""
    F = K.F; r = K.r
    with K.face('front', w, d):
        i = 0
        for y in np.arange(2.52, .30, -.165):
            for x in (12.36, 12.55, 12.74): dab(F, x + r.uniform(-.012, .012), y + r.uniform(-.012, .012), .006, .165, .11, np.array(srgb(CANS[(i * 5) % 14])) * r.uniform(.75, 1.15), r) if r.random() > .08 else None; i += 1
            if y > .5: [dab(F, x, y + r.uniform(-.01, .01), .097, .16, .11, np.array(srgb(CANS[(i * 3 + q) % 14])) * r.uniform(.75, 1.15), r) for q, x in enumerate((15.68, 15.87))]
        for _ in range(16): dab(F, r.uniform(13.2, 15.0), r.uniform(.5, 2.2), -.092, r.uniform(.22, .5), r.uniform(.12, .2), np.array(srgb(r.choice(CANS))) * r.uniform(.75, 1.1), r)
        lettered(K, 'colors', 14.1, 3.82, .035, 2.0, 0, '#27424E'); sign(K, 'wetpaint', 6.5, 1.45, -.13, w=.36)
        for x, z, c, s in ((12.5, .30, 2, 1), (12.86, .24, 7, 1), (12.68, .62, 5, .8), (15.72, .34, 0, 1)):  # pails, washed and not
            F.mat('plain', '#D9D4C6', decay=.1); F.lathe([(.125 * s, .02), (.15 * s, .36 * s), (.158 * s, .36 * s), (.158 * s, .38 * s), (.142 * s, .38 * s), (.135 * s, .30 * s), (.0001, .30 * s)], 14, x=x, z=z); F.mat('plain', CANS[c]); F.lathe([(.136 * s, .305 * s), (.0001, .306 * s)], 14, x=x, z=z); F.lathe([(.152 * s, .20 * s), (.155 * s, .35 * s)], 14, x=x, z=z)
        K.box(12.3, 0, .1, 13.0, .4, .75, 'wood')
