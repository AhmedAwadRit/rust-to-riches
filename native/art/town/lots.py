"""What stands about on the yards and lots: containers, trailers, a boat nobody finished, skips, barriers, pallets, benches on the quay.
Every place is checked against the spots for cars and people and against what is already built there (python lots.py lists the conflicts)."""
import math, random
from works import *
from front import litter, street_lamp, decal, lobster_pot, BEDS
from houses import hull
from coast import tire
from street import H_

def _tire(M, x, y, z, R=.50, w=.24): tire(M, x, y, z, R, w, chain=False)
def wheel(M, x, y, z, R=.50, w=.24, tint=(.62, .62, .60)):
    _tire(M, x, y, z, R, w); M.mat('steel', tint, decay=.3)
    with M.at(x, y, z, rx=90): M.lathe([(R * .61, w * .30), (R * .54, w * .12), (R * .24, w * .16), (R * .20, w * .30), (.0001, w * .32)], 16); M.lathe([(.0001, -w * .32), (R * .20, -w * .30), (R * .24, -w * .16), (R * .54, -w * .12), (R * .61, -w * .30)], 16)
def container(K, x, z, ry, tint, y=0.0, L=6.06, open_=False, seed=1):
    """Steel box, 20 ft: corrugated sides, corner castings, doors with locking bars at +x."""
    M, F = K.M, K.F; W, H = 2.44, 2.59; r = random.Random(seed)
    with K.at(x, y, z, ry):
        for q, a in (('front', L), ('back', L), ('left', W)):
            with K.face(q, L - .06, W - .06): sheets(M.mat('sheet', tint, decay=.08 + .16 * r.random()), a - .06, H - .16, (), pitch=.28, amp=.034, base=.16, seg=4, joint=9)
        M.mat('sheet', tint, decay=.32); M.quad((-L / 2 + .02, H - .03, W / 2 - .02), (L / 2 - .02, H - .03, W / 2 - .02), (L / 2 - .02, H - .03, -W / 2 + .02), (-L / 2 + .02, H - .03, -W / 2 + .02))
        for sx in (-1, 1):
            for sz in (-1, 1): X, Z = sx * (L / 2 - .06), sz * (W / 2 - .06); M.box(X - .07, .0, Z - .07, X + .07, H, Z + .07, .008); [M.box(X - .09, h, Z - .09, X + .09, h + .12, Z + .09, .01) for h in (0, H - .12)]
        for sz in (-1, 1): Z = sz * (W / 2 - .05); M.box(-L / 2, .02, Z - .05, L / 2, .18, Z + .05, .006, 'yYzZ'); M.box(-L / 2, H - .12, Z - .05, L / 2, H - .01, Z + .05, .006, 'yYzZ')
        for sx in (-1, 1): X = sx * (L / 2 - .05); M.box(X - .05, .02, -W / 2, X + .05, .18, W / 2, .006, 'xXyY'); M.box(X - .05, H - .12, -W / 2, X + .05, H - .01, W / 2, .006, 'xXyY')
        for i, sz in enumerate((-1, 1)):
            with M.at(L / 2 - .03, 0, sz * (W / 2 - .10), 0 if not (open_ and i) else 62), F.at(L / 2 - .03, 0, sz * (W / 2 - .10), 0 if not (open_ and i) else 62):
                a, b = sorted((0, -sz * (W / 2 - .11))); M.mat('sheet', tint, decay=.18); M.box(-.03, .18, a, .02, H - .13, b, .006); [M.box(.02, .24 + k * .56, a + .05, .032, .70 + k * .56, b - .05, .008) for k in range(4)]
                for u in (.28, .78): zz = a + (b - a) * u; F.mat('zinc', (.62, .62, .6), decay=.5); F.tube([(.06, .14, zz), (.06, H - .1, zz)], .016, 6); F.box(.05, 1.05, zz - .02, .09, 1.10, zz + .22, .004)
        if open_: M.mat('plain', '#15140F'); M.quad((L / 2 - .5, .18, W / 2 - .1), (L / 2 - .5, .18, -W / 2 + .1), (L / 2 - .5, H - .1, -W / 2 + .1), (L / 2 - .5, H - .1, W / 2 - .1))
        K.box(-L / 2, 0, -W / 2, L / 2, H, W / 2, 'metal'); K.occlude(-L / 2 + .1, .1, -W / 2 + .1, L / 2 - .1, H - .1, W / 2 - .1)
def box_trailer(K, x, z, ry, tint='#D8D4C6', stripe=None, L=8.6, dead=False, seed=1):
    """Pup trailer off a road tractor, on its landing legs; doors at -x."""
    M, F = K.M, K.F; W, y0, y1 = 2.44, 1.18, 3.72; r = random.Random(seed); d = .30 if dead else .10
    with K.at(x, 0, z, ry), M.at(rz=-1.2 if dead else 0):
        M.mat('sheet', tint, decay=d); M.box(-L / 2, y0, -W / 2, L / 2, y1, W / 2, .03); M.mat('zinc', (.74, .75, .75), decay=.35)
        for sz in (-1, 1):
            for i in range(9): X = -L / 2 + .06 + i * (L - .12) / 8; M.box(X - .03, y0, sz * (W / 2 + .012) - .012, X + .03, y1, sz * (W / 2 + .012) + .012, .004)
            M.box(-L / 2, y0 - .10, sz * W / 2 - .04, L / 2, y0 + .06, sz * W / 2 + .04, .008); M.box(-L / 2, y1 - .08, sz * W / 2 - .04, L / 2, y1 + .03, sz * W / 2 + .04, .008)
            if stripe: M.mat('plain', stripe, decay=.3); M.box(-L / 2 + .1, 2.2, sz * (W / 2 + .006) - .006, L / 2 - .1, 2.65, sz * (W / 2 + .006) + .006, .001); M.mat('zinc', (.74, .75, .75), decay=.35)
        M.mat('steel', '#3A3D40', decay=.6); [M.box(-L / 2 + .2, y0 - .32, s * .5 - .05, L / 2 - .4, y0 - .06, s * .5 + .05, .006) for s in (-1, 1)]
        for s in (-1, 1): M.box(L / 2 - 2.0, .06, s * .82 - .05, L / 2 - 1.9, y0, s * .82 + .05, .006); M.box(L / 2 - 2.1, 0, s * .82 - .13, L / 2 - 1.8, .07, s * .82 + .13, .01)
        F.tube([(L / 2 - 1.95, .5, -.8), (L / 2 - 1.95, .5, .8)], .025, 6)
        for X in (-L / 2 + 1.1, -L / 2 + 2.3):
            M.mat('steel', '#3A3D40', decay=.6); M.tube([(X, .5, -.95), (X, .5, .95)], .06, 8)
            for s in (-1, 1): wheel(M, X, .5 if not dead else .44, s * 1.02, .50, .30)
        M.mat('steel', '#4A4D50', decay=.5); [M.box(-L / 2 - .02, .55, s * .7 - .04, -L / 2 + .05, y0 - .05, s * .7 + .04, .005) for s in (-1, 1)]; M.box(-L / 2 - .05, .48, -1.1, -L / 2 + .05, .60, 1.1, .01)
        for s in (-1, 1): M.mat('sheet', tint, decay=d); M.box(-L / 2 - .035, y0 + .06, min(0, s * W / 2) + .03, -L / 2, y1 - .08, max(0, s * W / 2) - .03, .008); F.mat('zinc', (.62, .62, .6), decay=.5); F.tube([(-L / 2 - .06, y0, s * .35), (-L / 2 - .06, y1 - .05, s * .35)], .016, 6); M.mat('plain', '#A8322B'); M.box(-L / 2 - .05, .70, s * 1.0 - .08, -L / 2 - .02, .80, s * 1.0 + .08, .004)
        K.box(-L / 2, .4, -W / 2, L / 2, y1, W / 2, 'metal')
def boat_on_trailer(K, x, z, ry, tint='#D9DDD6', stripe='#2F5A6B'):
    """Open boat under a half tied tarpaulin."""
    M, F = K.M, K.F
    with K.at(x, 0, z, ry):
        with M.at(0, .55, 0, rz=1.5): hull(M, 5.4, 1.95, .95, tint, stripe, inner='#A9B2AE')
        M.mat('zinc', (.66, .68, .68), decay=.45); [M.beam((-2.2, .45, s * .55), (1.7, .45, s * .55), .07, .09, .006) for s in (-1, 1)]; [M.beam((1.7, .45, s * .55), (3.4, .46, 0), .07, .09, .006) for s in (-1, 1)]; [M.beam((q, .47, -.6), (q, .47, .6), .06, .07, .006) for q in (-1.9, -.4, 1.2)]
        [wheel(M, -.7, .30, s * .98, .30, .17) for s in (-1, 1)]; M.mat('steel', '#3A3D40', decay=.5); M.tube([(-.7, .3, -.9), (-.7, .3, .9)], .03, 6); M.cyl(.03, .0, .5, 7, 3.2, 0); M.mat('concrete_old'); M.box(3.02, -.02, -.12, 3.42, .02, .12, .01)
        F.mat('fabric', '#4A6A8C', decay=.2); n = 9; Vs = (1.13, 1.10, 1.06, .8, .5, .2, 0, -.2, -.5, -.8, -1.06, -1.10, -1.13); up = lambda v: 1.74 - .20 * abs(v) ** 1.5 if abs(v) < 1.07 else 1.50 - (abs(v) - 1.06) * 3.4
        G = np.array([[(-2.42 + 2.9 * i / (n - 1), up(v) - .03 * math.sin(i * 2.1 + v * 3) * (abs(v) < 1), v) for v in Vs] for i in range(n)]); F.grid(G.transpose(1, 0, 2)); F.grid(G.transpose(1, 0, 2) - (0, .01, 0), flip=True); F.mat('rope', (.9, .8, .6)); [F.tube([(q, 1.42, -1.13), (q, 1.76, 0), (q, 1.42, 1.13)], .008, 4, bend=.2) for q in (-1.9, -.6, .3)]
        K.box(-2.7, 0, -1, 3.2, 1.5, 1, 'metal')
def skip(K, x, z, ry, tint='#3F5E4E', full=True, seed=1):
    """Shop dumpster with two rubber lids, one never shuts."""
    M, F = K.M, K.F; r = random.Random(seed)
    with K.at(x, 0, z, ry):
        M.mat('sheet', tint, decay=.20); M.extrude([(-.52, .16), (.40, .16), (.60, 1.02), (.60, 1.12), (-.60, 1.34), (-.60, .5)][::1] if False else [(-.55, .16), (.45, .16), (.62, 1.05), (-.62, 1.30)], -.92, .92, .02)
        for u in (-.62, 0, .62): M.box(.44, .2, u - .03, .56, .95, u + .03, .01) if False else M.beam((.47, .2, u), (.63, 1.0, u), .06, .05, .006)
        for s in (-1, 1): M.box(-.35, .72, s * .95 - .05, .35, .86, s * .95 + .05, .01); M.mat('rubber', (1.1, 1.1, 1.1)); a = 38 if s > 0 and full else 0; 
        for s in (-1, 1):
            with M.at(-.62, 1.31, 0, 0, 0, -11 + (52 if s > 0 and full else 0)): M.mat('rubber', (1.2, 1.2, 1.2)); M.box(0, 0, s * .46 - .44, 1.28, .03, s * .46 + .44, .01)
        if full: [boxes_(F, r, .1 + .2 * i, 1.12, .2 + .2 * i) for i in range(3)]
        M.mat('steel', '#2F3234', decay=.4); [M.cyl(.09, 0, .16, 9, X, Z) for X in (-.4, .35) for Z in (-.75, .75)]; K.box(-.62, 0, -.95, .62, 1.3, .95, 'metal')
def boxes_(F, r, x, y, z):
    with F.at(x, y, z, r.uniform(-40, 40), r.uniform(-20, 20)): F.mat('card', (.95, .9, .82)); F.box(-.2, -.1, -.15, .2, .2, .15, .004)
def barrier(K, x, z, ry, L=3.0, tint=(.86, .85, .82), stripe=False):
    """Concrete road barrier."""
    M = K.M
    with K.at(x, 0, z, ry):
        M.mat('concrete', tint, decay=.25)
        with M.at(ry=90): M.extrude([(-.30, 0), (.30, 0), (.30, .08), (.17, .30), (.09, .80), (-.09, .80), (-.17, .30), (-.30, .08)], -L / 2, L / 2, .015)
        if stripe: M.mat('plain', '#C9A23A', decay=.5); [M.box(-L / 2 + .3 + k * .6, .802, -.08, -L / 2 + .6 + k * .6, .806, .08, 0, 'Y') for k in range(int(L / .6) - 0)]
        K.box(-L / 2, 0, -.25, L / 2, .8, .25, 'concrete')
def reel(K, x, z, ry, R=.62):
    M = K.M
    with K.at(x, R, z, ry), M.at(rx=90): M.mat('wood_old', (.95, .92, .86)); [M.cyl(R, a, a + .05, 22) for a in (-.40, .35)]; M.cyl(.28, -.35, .35, 14); M.mat('rubber'); M.cyl(.40, -.30, .20, 16)
    with K.at(x, 0, z, ry): K.box(-R, 0, -.4, R, 2 * R, .4, 'wood')
def heap(K, x, z, R, H, mat, tint, seed=1):
    """Tipped sand, salt or gravel."""
    M = K.M; import ground as GR; a = np.linspace(0, math.tau, 25); rr = np.linspace(1, 0, 8); G = []
    for q in rr: P = np.stack([np.cos(a), np.sin(a)], 1) * q * R; w = 1 + .22 * (GR.noise(P[:, :] + seed * 9, .9, seed) - .5); G.append(np.stack([x + P[:, 0] * w, H * (1 - q ** 1.25) * (1 + .15 * (GR.noise(P + 5, .5, seed) - .5)) - .04, z + P[:, 1] * w], 1))
    M.mat(mat, tint); M.grid(np.array(G)[:, ::-1]); K.box(x - R * .55, 0, z - R * .55, x + R * .55, H * .6, z + R * .55, 'dirt')
def pipes(K, x, z, ry, n=6, L=3.0, R=.16, tint=(.8, .79, .76)):
    M = K.M
    with K.at(x, 0, z, ry), M.at(ry=90):
        M.mat('concrete', tint, decay=.2); k, y = 0, R
        for row, m in enumerate((n // 2 + 1, n // 2, max(1, n // 2 - 1))):
            for i in range(m):
                c = np.array([(i - (m - 1) / 2) * 2 * R, y]); A = np.linspace(0, math.tau, 13); o = np.stack([c[0] + R * np.cos(A), c[1] + R * np.sin(A)], 1); q = np.stack([c[0] + .72 * R * np.cos(A), c[1] + .72 * R * np.sin(A)], 1); V = lambda e, zz: np.concatenate([e, np.full((len(e), 1), zz)], 1); M.grid(np.array([V(o, L / 2), V(o, -L / 2)])[:, ::-1]); M.grid(np.array([V(q, L / 2), V(q, -L / 2)])); M.grid(np.array([V(q, L / 2), V(o, L / 2)])[:, ::-1]); M.grid(np.array([V(o, -L / 2), V(q, -L / 2)])[:, ::-1])
            y += 1.74 * R
    with K.at(x, 0, z, ry): K.box(-L / 2, 0, -(n // 2 + 1) * R, L / 2, y, (n // 2 + 1) * R, 'concrete')
def timber(K, x, z, ry, n=5, L=3.6):
    M = K.M; r = K.r
    with K.at(x, 0, z, ry):
        M.mat('wood_old', (.8, .78, .75)); [M.box(q - .05, 0, -.6, q + .05, .09, .6, .004) for q in (-L * .35, L * .35)]
        for j in range(n):
            for i in range(6): t = r.uniform(.8, 1.1); M.mat('wood_new' if r.random() < .5 else 'wood_old', (t, t, t)); e = r.uniform(-.12, .12); M.box(-L / 2 + e, .09 + j * .075, -.6 + i * .2, L / 2 + e, .16 + j * .075, -.6 + i * .2 + .185, .005)
        K.box(-L / 2, 0, -.6, L / 2, .09 + n * .075, .6, 'wood')
def fish_crates(K, x, z, ry, n=9):
    F = K.F; r = K.r
    with K.at(x, 0, z, ry):
        for i in range(3):
            for j in range(3 if i < 2 else n - 6): F.mat('plain', ('#4A7A8C', '#B8472F', '#D8D2C0', '#4A7A8C')[(i + j) % 4], decay=.2); y = .15 + j * .24; X = -.65 + i * .65; F.box(X - .3, y, -.2, X + .3, y + .22, .2, .012, 'xXzZ'); F.box(X - .27, y + .02, -.17, X + .27, y + .05, .17, 0, 'Y')
        pallet(F, 0, 0, 0, 90); K.box(-1, 0, -.3, 1, .9, .3, 'wood')
def forklift(K, x, z, ry, tint='#C98A2E'):
    M, F = K.M, K.F
    with K.at(x, 0, z, ry):
        M.mat('plain', tint, decay=.4); M.box(-1.05, .28, -.5, .55, .72, .5, .05); M.box(-1.12, .4, -.48, -.45, 1.12, .48, .08); M.mat('fabric', '#2A2A2A'); M.box(-.42, .72, -.25, .05, .84, .25, .03); M.box(-.5, .84, -.25, -.4, 1.25, .25, .03); M.mat('steel', '#2C2F30', decay=.4)
        [M.tube([(-.72, 1.1, s * .44), (-.55, 2.1, s * .42), (.38, 2.1, s * .42), (.52, .72, s * .44)], .025, 7, bend=.1) for s in (-1, 1)]; [M.beam((q, 2.12, -.42), (q, 2.12, .42), .03, .03, .003) for q in (-.4, -.1, .2)]; [M.box(.62, .08, s * .28 - .05, .74, 2.25, s * .28 + .05, .008) for s in (-1, 1)]; [M.box(.6, h, -.33, .72, h + .08, .33, .006) for h in (.3, 1.2, 2.17)]
        M.box(.74, .12, -.45, .79, .55, .45, .006); [M.box(.76, .06, s * .24 - .05, 1.85, .10, s * .24 + .05, .006) for s in (-1, 1)]; [wheel(M, .38, .3, s * .52, .30, .2) for s in (-1, 1)]; [wheel(M, -.8, .24, s * .48, .24, .16) for s in (-1, 1)]; F.tube([(.3, .75, 0), (.12, 1.05, 0)], .018, 6); K.box(-1.1, 0, -.55, .8, 2.1, .55, 'metal')
def kegs(K, x, z, n):
    for i in range(n): K.F.mat('zinc', (.8, .8, .8), decay=.15); K.F.lathe([(.18, 0), (.2, .02), (.2, .5), (.18, .52), (.0001, .5)], 14, x=x + (i % 3) * .44, z=z + (i // 3) * .44)
def cone(M, x, z): M.mat('plain', '#D9622F', decay=.1); M.box(x - .18, 0, z - .18, x + .18, .03, z + .18, .008); M.lathe([(.13, .03), (.03, .7), (.02, .71), (.0001, .71)], 12, x=x, z=z)
def stack(F, x, z, n, ry=0): [pallet(F, x, k * .145, z, ry + (k * 7) % 11 - 5) for k in range(n)]

def on(pid, K): return K.at(0, PLOTS[pid]['floor'], 0)
def yards(K):
    M, F = K.M, K.F; r = K.r
    with on('A1', K):  # the player's yard, behind the row of cars for sale
        container(K, 31.4, -29.7, 0, '#7A4334', seed=2); box_trailer(K, 33.6, -20.0, 90, '#C9C6BA', '#8C3B32', dead=True); boat_on_trailer(K, 21.6, -28.6, 176); skip(K, 13.4, -30.0, 90, '#4A5E6A', seed=3); timber(K, 25.4, -30.4, 2, 4); stack(F, 10.4, -30.6, 6, 4); K.box(9.9, 0, -31.2, 10.9, .9, -30, 'wood')
        [drum(F, *q, tint=c) for q, c in (((16.0, -30.6), '#7A3E34'), ((16.7, -30.9), '#4C5B60'), ((16.4, -30.0), '#4C5B60'))]; reel(K, 34.8, -11.6, 72); [tire_flat(F, 34.6 + r.uniform(-.05, .05), .09 + k * .17, -8.9 + r.uniform(-.05, .05)) for k in range(4)]; pipes(K, 34.6, -3.4, 88, 6, 3.4)
        BEDS.append((8.6, -31.8, 35.8, -30.9, 'waste', PLOTS['A1']['floor'])); BEDS.append((35.0, -30, 35.9, 8, 'waste', PLOTS['A1']['floor'])); BEDS.append((9, -27, 30, -22.5, 'rough', PLOTS['A1']['floor']))
    with on('A3', K): stack(F, -17.2, -25.6, 7, 12); K.box(-17.8, 0, -26.2, -16.6, 1.05, -25, 'wood'); [barrier(K, -34.9, z, 90 + a, stripe=k == 1) for k, (z, a) in enumerate(((-1.2, 3), (2.1, -4), (5.4, 2)))]; reel(K, -19.6, -2.2, 15, .5)
def quay(K):
    M, F = K.M, K.F; r = K.r
    with on('A2', K):
        for i, x in enumerate((-18, -7, 4.4, 14.6)):
            with K.at(x, 0, 44.9): bench(K.M, ('#6B5A4A', '#5A6B5C')[i % 2]); K.box(-.8, 0, -.3, .8, .46, .25, 'wood')
        for x in (-12.6, 9.6):
            with K.at(x, 0, 45.1): litter(K)
        trailer(K, 21.0, 27.4, 82); [cone(F, *q) for q in ((18.4, 25.0), (18.9, 26.6), (18.3, 28.3), (-22.6, 30.6))]; [lobster_pot(F, -21.6 + (i % 4) * .62, (i // 4) * .36, 45.0 + (i % 2) * .1, 90) for i in range(7)]; F.mat('rope', (1.0, .8, .45)); [F.lathe([(.34 - .03 * k, .05 * k), (.36 - .03 * k, .05 * k + .03), (.34 - .03 * k, .05 * k + .05)], 14, x=-23.0, z=43.4) for k in range(3)]
        stack(F, 23.2, 32.0, 5, 3); K.box(22.7, 0, 31.4, 23.7, .8, 32.6, 'wood')
def harbor_road(K):
    M, F = K.M, K.F; r = K.r
    with on('B1', K):
        skip(K, 82.7, -9.6, 180, '#5A6E78', seed=5); [wheel_bin(F, 82.9, z, -90, t) for z, t in ((-6.4, '#33363A'), (-5.6, '#3F5247'))]; barrier(K, 47.0, -13.2, 90); drum(F, 56.4, -10.9, '#4A7A8C'); drum(F, 56.4, -11.6, '#4A7A8C')
        with K.at(47.2, 0, -4.4, 90): bench(K.M); K.box(-.8, 0, -.3, .8, .46, .25, 'wood')
        with K.at(47.1, 0, -6.3): litter(K)
    with on('B2', K):
        skip(K, 136.6, -19.6, 180, '#3F5E4E', seed=6); F.mat('zinc', (.7, .71, .7), decay=.3); [F.box(*q, .004) for q in ((118.6, .04, -10.6, 120.6, .08, -9.9), (118.6, 1.5, -10.6, 120.6, 1.54, -9.9))]; [gas_bottle(F, 118.85 + (i % 6) * .3, -10.1 - (i // 6) * .32, '#C46A3A' if i % 5 else '#4A7A8C', 1.1, .13) for i in range(12)]; [F.tube([(118.6 + i * .2, .06, -9.9), (118.6 + i * .2, 1.52, -9.9)], .01, 5) for i in range(11)]; K.box(118.6, 0, -10.6, 120.6, 1.54, -9.9, 'metal')
        with K.at(93.4, 0, -12): litter(K)
        [barrier(K, 92.0, z, 90 + a) for z, a in ((-19.2, 1), (-15.8, -2))]; stack(F, 134.6, -20.6, 4, 8); drum(F, 133.2, -20.8, '#7A3E34')
    with on('C1', K): skip(K, -94.8, -11.6, 0, '#8C5A2E', seed=7); stack(F, -92.6, -12.8, 6, 5); K.box(-93.2, 0, -13.4, -92, .9, -12.2, 'wood'); [crate(F, -90.8 + (i % 3) * .66, (i // 3) * .31, -12.9, r.uniform(-6, 6)) for i in range(5)]; barrier(K, -95.4, 4.6, 90); barrier(K, -95.3, 1.3, 91)
    with on('D1', K): skip(K, -54.4, -1.0, 0, '#3F5E4E', seed=8) if False else None; [bin_round(F, -39.0, z, 20 * i) for i, z in enumerate((-2.6, -1.8))]; kegs(K, -39.2, 1.2, 4)
def market_backs(K):
    M, F = K.M, K.F; r = K.r
    for i, pid, t in ((0, 'C2', '#4A5E6A'), (1, 'C3', None), (2, 'C4', '#5A6E78'), (3, 'C5', '#8C5A2E')):
        p = PLOTS[pid]; b = p['buildings'][0]; w = b['size'][0] / 2 if not b.get('rotation', 0) % 180 else b['size'][1] / 2; x = b['center'][0] - w - 1.1; z = b['center'][1]
        with on(pid, K):
            if t: skip(K, x - .3, z + 3.4, 180, t, seed=20 + i)
            [wheel_bin(F, x + .2, z - 1.6 - .75 * k, -90, c) for k, c in enumerate(('#33363A', '#3F5247', '#33363A')[:2 + i % 2])]; [crate(F, x, k * .31, z + .8, r.uniform(-8, 8)) for k in range(2 + i % 3)]
            if i % 2: stack(F, x - .2, z - 4.6, 4, 3)
    for i, pid in enumerate(('D2', 'D3', 'D4', 'D5')):
        p = PLOTS[pid]; z = p['z'][0] + 2.2
        with on(pid, K): [wheel_bin(F, -39.0, z + .75 * k, 90, c) for k, c in enumerate(('#3F5247', '#33363A', '#33363A'))]; kegs(K, -40.2, z + 3.6, 6) if pid == 'D5' else bin_round(F, -39.0, z + 3, 40)
    with on('E1', K):
        for x in (-71.6, -53.2):
            with K.at(x, 0, -102.6): bench(K.M, '#4E5E52'); K.box(-.8, 0, -.3, .8, .46, .25, 'wood')
        with K.at(-69.9, 0, -102.6): litter(K)
        M.mat('concrete_old'); M.lathe([(.5, -.1), (.5, .16), (.34, .2), (.0001, .2)], 18, x=-46.6, z=-103.2); M.mat('plain', '#E6E4DC', decay=.1); M.lathe([(.075, .2), (.045, 9.0), (.08, 9.05), (.06, 9.2), (.0001, 9.24)], 10, x=-46.6, z=-103.2); K.box(-47.1, 0, -103.7, -46.1, 2.5, -102.7, 'metal')
    with on('E2', K):  # the council's yard
        container(K, -91.0, -123.6, 0, '#4E6A5E', seed=9); heap(K, -109.6, -122.0, 2.6, 1.5, 'soil', (.60, .53, .42), 2); heap(K, -104.0, -122.8, 1.9, 1.05, 'concrete_old', (.72, .72, .74), 3); [barrier(K, -112.6, z, 90 + a, stripe=True) for z, a in ((-104, 2), (-107.4, -1), (-110.8, 1), (-114.2, 0))]; [barrier(K, -111.4, z, 90 + a) for z, a in ((-105.6, -2), (-109.0, 1))]
        pipes(K, -97.6, -123.4, 4, 8, 3.2, .2); [cone(F, -93.4 + (i % 4) * .5, -118.4 + (i // 4) * .5) for i in range(11)]; reel(K, -88.4, -117.4, 80); BEDS.append((-113.6, -125.6, -87.4, -124.6, 'waste', PLOTS['E2']['floor']))
def auctions(K):
    M, F = K.M, K.F; r = K.r
    with on('F1', K):
        box_trailer(K, -162.8, -20.6, 90, '#D8D4C6', '#2F5A78', seed=4); box_trailer(K, -159.2, -22.4, 92, '#B9BCB4', None, dead=True, seed=5); container(K, -104.6, -38.4, 90, '#3E5F7A', seed=6); container(K, -108.4, -39.4, 88, '#8C5A2E', open_=True, seed=7)
        [fish_crates(K, x, z, a) for x, z, a in ((-112.6, -23.2, 3), (-112.4, -26.0, -4))]; forklift(K, -111.6, -17.4, 160); [stack(F, x, z, n, a) for x, z, n, a in ((-152.4, -25.8, 8, 3), (-152.3, -27.4, 5, -6))]; K.box(-153, 0, -28, -151.8, 1.1, -25.2, 'wood'); [barrier(K, x, 9.7, 0, stripe=True) for x in (-137.4, -126.6)]
    with on('F2', K): container(K, -110.6, 74.6, 0, '#5A5048', seed=8); skip(K, -100.4, 47.4, 0, '#6B7A5E', seed=9); reel(K, -146.4, 42.4, 30); drum(F, -101.6, 50.4, '#7A3E34'); drum(F, -101.0, 51.0, '#4C5B60')
    with on('F3', K): container(K, -195.4, 42.0, 0, '#7A4334', seed=10); container(K, -195.2, 42.1, 1, '#3E6A78', y=2.6, seed=11); box_trailer(K, -162.4, 43.6, 4, '#A9A598', None, dead=True, seed=12); [barrier(K, x, 40.6, a) for x, a in ((-187.6, 3), (-184.0, -4))]; stack(F, -189.4, 45.8, 6, 9)
def railside(K):
    M, F = K.M, K.F; r = K.r
    with on('H1', K): container(K, 6.2, -118.0, 90, '#5A6E5E', seed=13); skip(K, -33.6, -117.6, 0, '#4A5E6A', seed=14); [tire_flat(F, -34.4, .09 + k * .17, -112.6) for k in range(5)]; stack(F, -34.0, -110.6, 4, 7); drum(F, 1.8, -120.6, '#7A3E34')
    with on('I2', K): container(K, -92.0, -160.4, 90, '#8C3B32', seed=15); skip(K, -116.4, -181.0, 0, '#5A6E78', seed=16); [drum(F, -92.6 + (i % 3) * .65, -165.2 - (i // 3) * .65, t) for i, t in enumerate(('#7A3E34', '#4C5B60', '#4C5B60', '#6B7A3E', '#7A3E34'))]; stack(F, -95.8, -156.6, 6, 4)
    with on('I3', K): container(K, -60.2, -160.6, 90, '#4E6A78', seed=17); [(pallet(F, x, 0, z, a), engine_block(F, x, .15, z, a)) for x, z, a in ((-84.4, -184.0, 8), (-84.2, -182.2, -5), (-84.5, -180.4, 3))]; skip(K, -84.0, -176.4, 0, '#3F5E4E', seed=18); timber(K, -63.4, -157.0, 88, 3)
    with on('I5', K): box_trailer(K, -34.6, -157.6, 0, '#EDE8DC', '#C9662E', seed=19); box_trailer(K, -34.2, -161.4, 1, '#EDE8DC', '#C9662E', seed=20); skip(K, -22.2, -178.6, 180, '#5A6E78', seed=21); [stack(F, -22.4, z, n, a) for z, n, a in ((-175.4, 7, 3), (-173.8, 4, -5))]; K.box(-23, 0, -176, -21.8, 1, -173.2, 'wood')
    with on('I7', K): [barrier(K, x, -153.2, a, stripe=True) for x, a in ((70, 0), (73.6, 2))]; skip(K, 108.4, -190.6, 180, '#4A5E6A', seed=22); [wheel_bin(F, 55.2, z, 90, '#33363A') for z in (-189.4, -188.6)]
    with on('I8', K): container(K, 119.0, -157.4, 90, '#3E5F7A', seed=23); container(K, 122.0, -157.0, 91, '#8C5A2E', seed=24); container(K, 119.1, -157.2, 90, '#6B5E50', y=2.6, seed=25); box_trailer(K, 157.4, -186.2, 90, '#B9BCB4', '#4A7A8C', dead=True, seed=26); [barrier(K, x, -192.4, a) for x, a in ((133, 2), (136.6, -3), (140.2, 1))]; stack(F, 124.8, -158.8, 7, 5)
# where a yard meets the sidewalk: (plot, from x, to x, z, yard on this side of z, drive-ins that wheels keep clean)
EDGES = (('A1', -13.9, 36, 11, -1, ((-7.4, 7.4),)), ('A3', -35.8, -15.2, 11, -1, ((-27.6, -22.4),)), ('A2', -23.8, 23.8, 23, 1, ((4.6, 10.2),)), ('A4', 28.2, 39.8, 23, 1, ()), ('B1', 46.2, 83.8, 11, -1, ((62, 70),)), ('B2', 90.2, 137.8, 11, -1, ((96, 104), (122, 130))))
def edges(K):
    """What wind and shoes leave in the joint: a broken line of dirt, thicker where nobody drives, with a soft stain on both sides."""
    F, r = K.F, np.random.default_rng(88)
    for pid, x0, x1, z, sd, clean in EDGES:
        y = PLOTS[pid]['floor']; X = np.arange(x0, x1, .11); n = len(X); soft = lambda k: np.convolve(r.random(n + 80), np.hanning(k) / np.hanning(k).sum(), 'same')[40:40 + n]
        big, fine = soft(27), soft(5); W = np.clip((big - .47) * 9 + .5, 0, 1.25) * (.55 + .9 * fine) * np.where(np.any([(X > a) & (X < c) for a, c in clean] or [X < -1e9], axis=0), .25, 1); W[W < .16] = 0; W[[0, -1]] = 0
        yard, walk = .014 + .055 * W * (.3 + 1.3 * soft(3)), .012 + .06 * W * (.3 + 1.3 * soft(4))
        on_ = np.flatnonzero(W > 0); runs = np.split(on_, np.flatnonzero(np.diff(on_) > 1) + 1)
        for q in runs:
            if len(q) < 3: continue
            t = r.uniform(.82, 1.05); F.mat('soil', (.33 * t, .30 * t, .26 * t)); w = W[q].copy(); w[[0, -1]] = 0; h = .003 + .007 * w
            G = np.stack([np.stack([X[q], np.full(len(q), y - .004), z + sd * (yard[q] * (w > 0) + .004)], 1), np.stack([X[q], y + h, z + sd * yard[q] * .45 * (w > 0)], 1), np.stack([X[q], y + h, z - sd * walk[q] * .5 * (w > 0)], 1), np.stack([X[q], np.full(len(q), y - .022), z - sd * (walk[q] * (w > 0) + .004)], 1)], 1)
            F.grid(G if sd < 0 else G[::-1])
        for x in np.arange(x0 + .8, x1 - .8, 1.25):
            i = min(int((x - x0) / .11), n - 1); a = float(np.clip(W[max(0, i - 5):i + 6].mean() * 1.1, .12, .75)); decal(K, 'mud', x + r.uniform(-.3, .3), y + .0045 + .0004 * (int(x * 4) % 5), z + sd * .05, r.uniform(1.7, 2.6), r.uniform(.42, .75), rx=-90, ry=(0, 180)[r.integers(2)], a=a)
def at_doors(K): import doors; doors.doors(K)
PARTS = (('lots_doors', at_doors, 87), ('lots_edges', edges, 88), ('lots_yard', yards, 81), ('lots_quay', quay, 82), ('lots_road', harbor_road, 83), ('lots_backs', market_backs, 84), ('lots_auction', auctions, 85), ('lots_rail', railside, 86))
def build(out):
    BEDS.clear()
    for n, f, s in PARTS: K = Kit(s); f(K); K.emit(out, n, 75)
def check():
    """Overlaps of new boxes with spots, doors and with what the other parts have built."""
    import glob, json, struct
    near = lambda b, x, z, m: (lambda a: max(abs((x - b[0]) * math.cos(a) - (z - b[2]) * math.sin(a)) - b[3] / 2, abs((x - b[0]) * math.sin(a) + (z - b[2]) * math.cos(a)) - b[5] / 2) < m)(math.radians(b[6] if len(b) > 6 else 0)); old = []; bad = 0
    for p in glob.glob(os.path.join(ROOT, 'assets', 'town', '*.glb')):
        if 'lots' in p: continue
        b = open(p, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]
        for o in json.loads(b[20:20 + n])['nodes']: x = o.get('extras', {}).get('boxes'); old += (json.loads(x) if isinstance(x, str) else x) if x else []
    for n, f, s in PARTS:
        K = Kit(s); f(K)
        for b in K.col:
            for q in P['spots']:
                if near(b, *q['at'], 2.4): bad += 1; print('  near spot', q['id'], n, b[:6])
            for q in P['sellers'].values():
                if near(b, *q['door'], 1.2): bad += 1; print('  near door', n, b[:6])
            for o in old:
                if o[3] > 30 or o[5] > 30 or o[1] - o[4] / 2 > b[1] + b[4] / 2 or o[1] + o[4] / 2 < b[1] - b[4] / 2 + .05: continue
                A = math.radians(b[6]); pts = [(b[0] + u * b[3] / 2 * math.cos(A) + v * b[5] / 2 * math.sin(A), b[2] - u * b[3] / 2 * math.sin(A) + v * b[5] / 2 * math.cos(A)) for u in np.linspace(-1, 1, 7) for v in np.linspace(-1, 1, 5)]
                if any(near(o, x, z, -.02) for x, z in pts): bad += 1; print('  overlaps', n, [round(v, 1) for v in b[:6]], 'with', [round(v, 1) for v in o[:6]])
    print(bad, 'conflicts')
if __name__ == '__main__': check()
