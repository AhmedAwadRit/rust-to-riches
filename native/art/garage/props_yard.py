"""What the last tenant, a boat repairer, left in bays 2 and 3, and a few big things of ours."""
from kit import *; from parts import *
def dinghy():
    """clinker boat, 3.9 m, on two trestles, deck side up; a torn tarp over the stern. Bow toward +Y"""
    r = empty('dinghy'); L, BM = 3.9, 1.5; z0 = .56; NS = 34; ST = 8
    def sec(t):   # half breadth at the gunwale, keel height, gunwale height
        w = BM / 2 * (max(0., 1 - max(0., (t - .42) / .58) ** 2.3)) * (.80 + .20 * min(1, t / .42)); k = .02 + .36 * max(0, (t - .72) / .28) ** 2.2; g = .52 + .16 * t ** 2.4 + .02 * (1 - t) ** 2; return max(w, .012), k, g
    def pt(t, s_, off=0.):   # s_ 0 keel .. 1 gunwale
        w, k, g = sec(t); a = s_ * PI / 2; x = w * math.sin(a) ** .72; z = k + (g - k) * (1 - math.cos(a)) ** .92; q = s_ * ST; x += (q % 1.0 if s_ < 1 else 1.) * .011 - .011 + off; return V((max(x, .004), (t - .5) * L, z0 + z))
    b = B('hull')
    for side in (1, -1):
        for st in range(ST):
            s0, s1 = st / ST, (st + 1) / ST - 1e-4; c = '#8a4238' if st < 4 else '#cfd4cc'
            fo = lambda u, v, s0=s0, s1=s1: (lambda p: V((p.x * side, p.y, p.z)))(pt(u, s0 + (s1 - s0) * v)); fi = lambda u, v, s0=s0, s1=s1: (lambda p: V((max(.002, p.x - .012) * side, p.y, p.z + .008)))(pt(u * .985 + .008, s0 + (s1 - s0) * v))
            f_, g_ = (fo, lambda u, v, fi=fi: fi(1 - u, v)) if side > 0 else (lambda u, v, fo=fo: fo(1 - u, v), fi); b.sheet((lambda u, v, f_=f_: f_(1 - u, v)) if 0 else f_, NS, 2, 'wood_painted', c, wearf=lambda u, v: .75 if v < .1 else .1); b.sheet(g_, NS, 1, 'wood_painted', '#a9b4ac'); b.sheet(lambda u, v, s1=s1, side=side: (lambda p: V(((p.x - .011 * (1 - v)) * side, p.y, p.z)))(pt(u if side > 0 else 1 - u, s1)), NS, 1, 'wood_painted', c, wear_edge=.9)
        gp = [pt(t, 1.0) for t in [i / 40 for i in range(41)]]; b.tube([(p.x * side, p.y, p.z + .006) for p in gp], .020, 'wood_ply', '#a98352', n=6, prof=[(.9, 1), (-.9, 1), (-1.1, 0), (-.9, -1), (.9, -1), (1.1, 0)], wear=.3)
    w, k, g = sec(0.); tr = [(pt(0, i / 12).x, pt(0, i / 12).z - z0) for i in range(13)]; b.poly([(-x, z) for x, z in tr[::-1]] + tr[1:], .035, (0, -L / 2, z0), 'wood_painted', '#cfd4cc', rot=(90, 0, 0), bev=.004); b.pr('stencil_boat', w=.62, at=(0, -L / 2 - .0195, z0 + .36), rot=(0, 0, 180))
    b.tube([(0, (t - .5) * L, z0 + sec(t)[1] - .012) for t in [i / 24 for i in range(25)]] + [(0, L / 2 + .012, z0 + sec(1.)[2] + .02)], .022, 'wood_painted', '#8a4238', n=4, prof=[(1, 1), (-1, 1), (-1, -1), (1, -1)], wear=.3)
    for t in (.20, .50, .74): w, k, g = sec(t); b.box((w * 1.9 - .02, .22, .026), (0, (t - .5) * L, z0 + g - .20), 'wood_ply', '#b48f5e', bev=.005)
    for i in range(13):
        t = .06 + i * .068; pts = [V((-1, 1, 1)) * 0 + V((-pt(t, s_).x + .02, (t - .5) * L, pt(t, s_).z + .012)) for s_ in [1 - j / 7 for j in range(7)]]; pts += [V((-p.x, p.y, p.z)) for p in pts[::-1]]; b.tube(pts, .010, 'wood_ply', '#b48f5e', n=4)
    for i in range(3): b.box((.10, 2.3, .014), (-.13 + i * .13, -.15, z0 + .10), 'wood_planks', bev=.002)
    b.done(parent=r, rays=14, dist=.4)
    t = B('trestles')
    for y in (-1.05, .95):
        b_ = z0 + sec(y / L + .5)[1]; t.box((1.15, .09, .09), (0, y, b_ - .065), 'wood_planks', bev=.005)
        for sx in (-1, 1):
            for sy in (-1, 1): t.tube([(sx * .46, y + sy * .03, b_ - .10), (sx * .56, y + sy * .24, .0)], .032, 'wood_planks', n=4, prof=[(1, .7), (-1, .7), (-1, -.7), (1, -.7)], wear=.2)
            t.box((.03, .40, .07), (sx * .52, y, .22), 'wood_planks', bev=.003); t.box((.14, .10, .10), (sx * .30, y, b_ + .035), 'wood_planks', bev=.005, rot=(0, -sx * 34, 0))
    t.done(parent=r, ground=0); o = B('inside')
    for i, x in enumerate((-.22, .20)): o.tube([(x, -1.5, z0 + .47), (x * .8, .75, z0 + .50)], .021, 'wood_ply', '#c2a06c', n=10); o.box((.13, .52, .014), (x * .77, .98, z0 + .51), 'wood_painted', '#cfd4cc', bev=.005, taper=(1, 1), rot=(1, 12 * (i * 2 - 1), 2))
    coil(o, .17, .011, 5, (.05, -.55, z0 + .12), 'rope', seed=2); carton(o, .36, .3, .22, (-.05, .25, z0 + .1), 12, 'carton_marine'); o.done(parent=r, dist=.3)
    def top(x, y):   # tarp over the stern third
        t = max(0., min(1., y / L + .5)); w, k, g = sec(t); ex = max(-w - .02, min(w + .02, x)); ey = max(-L / 2 - .02, y); over = math.hypot(x - ex, y - ey); sag = .10 * (1 - (ex / (w + .02)) ** 2) * min(1, (y + L / 2) * 2); return z0 + g + .035 - sag, ex, ey, over
    c = B('tarp'); f = tarp_drop(top, 2.7, 1.9, 60, 40, seed=8, flare=.12, fold=.028, freq=13); c.sheet(lambda u, v: (lambda q: V((q.x, q.y, q.z)))(tarp_f(u, v)), 60, 40, 'canvas', '#5c7480', thick=.003, wear_edge=.7) if 0 else None
    def g2(u, v): y = -2.45 + v * 1.75 + .10 * math.sin(u * 9) * v; x = (u - .5) * 2.75; z, ex, ey, over = top(x, y); q = tarp_drop(lambda a, b_: (z, ex, ey, over), 1, 1, 1, 1, seed=8, flare=.12, fold=.028, freq=13); return tarp_eval(x, y, z, ex, ey, over)
    c.sheet(g2, 70, 46, 'canvas', '#5c7480', thick=.003, wear_edge=.7, soft=4); c.done(ao_min=.62, parent=r, ground=0, rays=12); col((1.45, 3.9, .7), (0, 0, .5), r); col((1.1, 2.3, .5), (0, 0, 0), r); return r
def tarp_eval(x, y, z, ex, ey, over, z_floor=.02, flare=.12, fold=.028, freq=13, ph=(1.1, 2.7, .4, 3.9)):
    if over <= 0: return V((x, y, z + .008 * math.sin(x * 9 + ph[2]) * math.sin(y * 8 + ph[3])))
    a = math.atan2(y - ey, x - ex); per = x + y; f = min(1, over * 3); w = fold * f * math.sin(per * freq + ph[0]) + fold * .5 * f * math.sin(per * freq * 2.3 + ph[1]); drop = over * (1 - flare * .3); zz = max(z_floor, z - drop); d = over * flare + w + .02 + max(0., drop - (z - z_floor)) * .9; return V((ex + math.cos(a) * d, ey + math.sin(a) * d, zz))
def outboard():
    """outboard motor clamped to a stand"""
    r = empty('outboard'); b = B('outboard'); C = '#5a6f78'; [b.tube([(sx * .20, .0 + sy * .26, .02), (sx * .12, 0, .78)], .02, 'wood_planks', n=4, prof=[(1, .8), (-1, .8), (-1, -.8), (1, -.8)]) for sx in (-1, 1) for sy in (-1, 1)]; b.box((.42, .06, .16), (0, 0, .82), 'wood_planks', bev=.005); b.box((.44, .03, .05), (0, .13, .28), 'wood_planks', bev=.004)
    y = .10; b.box((.22, .34, .26), (0, y + .06, 1.10), 'plastic', '#7a3a30', bev=.05, seg=4, taper=(.86, .8)); b.box((.225, .345, .03), (0, y + .06, .985), 'plastic', '#cfd4cc', bev=.008, seg=2); b.pr('stencil_reg', w=.17, at=(.112, y + .06, 1.10), rot=(5, 0, -90)); b.box((.16, .22, .06), (0, y + .05, .94), 'alloy_cast', C, bev=.012, seg=2); b.box((.09, .15, .60), (0, y + .06, .64), 'alloy_cast', C, bev=.02, seg=2, taper=(1.1, 1.2)); b.box((.17, .24, .012), (0, y + .08, .33), 'alloy_cast', C, bev=.004); b.lathe([(0, -.16), (.03, -.13), (.042, -.06), (.042, .08), (.03, .13), (0, .15)], (0, y + .06, .24), (0, 1, 0), 18, 'alloy_cast', C); b.poly([(-.05, 0), (.06, 0), (.03, -.13), (-.02, -.13)], .012, (0, y + .05, .20), 'alloy_cast', C, rot=(90, 0, 90), bev=.003)
    for i in range(3): a = TAU * i / 3 + .4; b.sheet(lambda u, v, a=a: V(((.03 + .10 * u) * math.cos(a + (v - .5) * 1.1 * math.sin(.4 + u * 2.2)), y + .23 + (v - .5) * .05, .24 + (.03 + .10 * u) * math.sin(a + (v - .5) * 1.1 * math.sin(.4 + u * 2.2)))), 7, 5, 'steel_bare', '#c9a35a', thick=.004)
    b.cyl(.026, .06, (0, y + .23, .24), (0, 1, 0), 'steel_bare', '#c9a35a', n=16); [b.box((.03, .10, .14), (s_ * .07, .04, .85), 'alloy_cast', C, bev=.005) for s_ in (-1, 1)]; [b.cyl(.007, .10, (s_ * .07, -.06, .80), (0, 1, 0), 'steel_bare', n=8) for s_ in (-1, 1)]; [b.box((.05, .008, .012), (s_ * .07, -.11, .80), 'steel_bare', bev=.002) for s_ in (-1, 1)]; b.tube([(0, .02, .98), (.02, -.18, 1.02), (.02, -.40, 1.03)], .014, 'steel_painted', '#33373a', n=10); b.cyl(.018, .12, (.02, -.36, 1.028), (0, 1, 0), 'rubber', n=12); b.done(parent=r, ground=0); col((.46, .6, 1.24), (0, .05, 0), r); return r
def fish_crate():
    r = empty('fish_crate'); b = B('crate'); W, D, H, t = .60, .40, .20, .012; C = '#a3b0b2'
    for s_ in (-1, 1):
        b.poly([(-D / 2, 0), (D / 2, 0), (D / 2 + .012, H), (-D / 2 - .012, H)], t, (s_ * (W / 2 - t / 2), 0, 0), 'plastic', C, bev=.002, rot=(90, 0, 90), holes=[[(x, y + H * .74) for x, y in rrect(.12, .032, .012)]]); b.poly([(-W / 2, 0), (W / 2, 0), (W / 2 + .012, H), (-W / 2 - .012, H)], t, (0, s_ * (D / 2 - t / 2), 0), 'plastic', C, bev=.002, rot=(90, 0, 0), holes=[[(x + k * .13, y + H * .42) for x, y in rrect(.085, .055, .01)] for k in (-1.5, -.5, .5, 1.5)])
        b.box((W + .03, .022, .02), (0, s_ * (D / 2 + .008), H - .01), 'plastic', C, bev=.004); b.box((.022, D + .03, .02), (s_ * (W / 2 + .008), 0, H - .01), 'plastic', C, bev=.004); [b.box((.012, .010, H - .02), (k * .15, s_ * (D / 2 + .004), H / 2 - .01), 'plastic', C, bev=.002) for k in (-2, -1, 0, 1, 2)]
    b.box((W - .02, D - .02, .008), (0, 0, .008), 'plastic', C, bev=0); b.done(parent=r, ground=0, rays=16); return r
def pallet():
    r = empty('pallet'); b = B('pallet'); q = random.Random(4)
    for i in range(7): b.box((1.2, .095, .02), (q.uniform(-.004, .004), -.45 + i * .15, .132), 'wood_planks', '#ffffff' if i % 3 else '#d8ccb8', bev=.003, rot=(0, 0, q.uniform(-.6, .6)))
    for x in (-.54, 0, .54): b.box((.095, 1.0, .02), (x, 0, .112), 'wood_planks', bev=.003); b.box((.095, 1.0, .018), (x, 0, .009), 'wood_planks', bev=.003); [b.box((.095, .12, .084), (x, y, .060), 'wood_planks', bev=.004) for y in (-.44, 0, .44)]
    [b.cyl(.004, .002, (x + dx, -.45 + i * .15, .1425), mat='steel_rust', n=6, bev=0) for i in range(7) for x in (-.54, 0, .54) for dx in (-.02, .02)]; b.done(parent=r, ground=0, rays=14); col((1.2, 1.0, .145), parent=r); return r
def net_pile():
    r = empty('net_pile'); b = B('net'); q = random.Random(12); p = [(q.uniform(0, 6), q.uniform(3, 8)) for _ in range(6)]
    def f(u, v, k=0): x, y = (u - .5) * 2, (v - .5) * 2; d = min(1, math.hypot(x, y)); h = (1 - d ** 2.4) * .40 * (.8 + .25 * math.sin(x * p[0][1] * .7 + p[0][0]) * math.sin(y * p[1][1] * .7 + p[1][0])) + .035 * math.sin(x * 9 + p[2][0] + k) * math.sin(y * 11 + p[3][0]) * (1 - d); s_ = 1 / max(1., (abs(x) ** 4 + abs(y) ** 4) ** .25); return V((x * .62 * (.75 + .25 * s_), y * .50 * (.75 + .25 * s_), max(.006, h - k * .022)))
    b.sheet(lambda u, v: f(u, v, 1), 30, 26, 'fabric', '#2f4238'); b.sheet(f, 26, 24, 'net'); b.sheet(lambda u, v: f(1 - v, u) + V((.02, .01, .016)), 26, 24, 'net')
    pts = [f(.12 + .76 * i / 40, .5 + .32 * math.sin(i * .5)) + V((0, 0, .02)) for i in range(41)]; b.tube(pts, .007, 'rope', '#9fb0a0', n=6)
    for i in range(3, 40, 4): b.ball(.036, pts[i] + V((0, 0, .015)), 'plastic', '#b5642f' if i % 8 else '#cfc6ae', n=12, sq=1.35, axis=(pts[i + 1] - pts[i - 1]).normalized())
    b.done(parent=r, ground=0, rays=12); col((1.1, .9, .35), parent=r); return r
def crab_pot():
    r = empty('crab_pot'); b = B('pot'); W, D, H = .66, .46, .40; P = 'steel_rust'
    for z in (.02,): b.tube(fillet([(-W / 2, -D / 2, z), (W / 2, -D / 2, z), (W / 2, D / 2, z), (-W / 2, D / 2, z)], .04), .009, P, closed=True, n=6)
    ar = lambda x: [(x, D / 2 * math.cos(t), .02 + (H - .02) * math.sin(t)) for t in [PI * i / 12 for i in range(13)]]
    for x in (-W / 2, 0, W / 2): b.tube(ar(x), .009, P, n=6)
    b.tube([(-W / 2, 0, H), (W / 2, 0, H)], .007, P, n=6); [b.tube([(-W / 2, s_ * D * .36, .02 + (H - .02) * .70), (W / 2, s_ * D * .36, .02 + (H - .02) * .70)], .006, P, n=6) for s_ in (-1, 1)]; [b.box((W, .03, .012), (0, y, .012), 'wood_planks', bev=.002) for y in (-.12, 0, .12)]
    b.sheet(lambda u, v: V(((u - .5) * W, D / 2 * .985 * math.cos(PI * v), .02 + (H - .025) * math.sin(PI * v))), 4, 14, 'net'); [b.sheet(lambda u, v, s_=s_: V((s_ * W / 2 * .99 - s_ * .16 * v, (D / 2) * (1 - v * .62) * math.cos(TAU * u), .02 + H * .43 + H * .43 * (1 - v * .62) * math.sin(TAU * u))), 12, 3, 'net') for s_ in (-1, 1)]; b.done(parent=r, ground=0, rays=10); return r
def buoy():
    r = empty('buoy'); b = B('buoy'); b.lathe([(0, .0), (.08, .01), (.15, .07), (.175, .16), (.16, .25), (.10, .33), (.045, .38), (.04, .43), (.022, .445), (.022, .40)], n=26, mat='plastic', col='#b5552c', bev=0); b.torus(.03, .009, (0, 0, .44), (0, 1, 0), 'plastic', '#b5552c', n=14, k=6); b.tube(fillet([(0, .0, .455), (.05, .03, .47), (.17, .06, .30), (.21, .04, .012), (.32, -.06, .012), (.26, -.2, .012)], .05), .007, 'rope', n=6); b.done(parent=r, ground=0); return r
def rope_coil():
    r = empty('rope_coil'); b = B('rope'); coil(b, .23, .014, 11, (0, 0, 0), 'rope', seed=4, wob=.005); b.tube([(.23, 0, .10), (.30, .05, .02), (.42, .02, .014), (.50, .14, .014)], .014, 'rope', n=7); b.done(parent=r, ground=0, rays=12); return r
def rope_hung():
    r = empty('rope_hung'); b = B('rope'); q = random.Random(3); b.tube([(0, 0, .02), (0, .05, .02), (0, .055, .035)], .006, 'steel_rust', n=6)
    for i in range(7): w, h = q.uniform(.085, .12), q.uniform(.44, .56); y = .02 + i * .008; b.tube([(w * math.sin(t) * (1 if math.cos(t) < 0 else .75), y + q.uniform(-.002, .002), -h / 2 + h / 2 * math.cos(t)) for t in [TAU * j / 26 for j in range(26)]], .0085, 'rope', '#c9d0c4' if 0 else None, closed=True, n=6)
    b.tube([(-.05, .015, -.10), (.0, .075, -.105), (.05, .015, -.10)], .009, 'rope', n=6); b.done(parent=r, dist=.15); return r
def engine_tarp():
    """the spare engine on a pallet block, covered"""
    r = empty('engine_tarp'); b = B('under'); [b.box((.10, .62, .10), (s_ * .22, 0, .05), 'wood_planks', bev=.005) for s_ in (-1, 1)]; b.box((.46, .50, .16), (0, 0, .19), 'cast_iron', bev=.02, seg=2); b.lathe([(0, 0), (.12, 0), (.125, .02), (.11, .03), (.05, .03), (0, .04)], (0, .27, .27), (0, 1, 0), 26, 'steel_dark'); b.lathe([(0, 0), (.055, 0), (.055, .02), (0, .02)], (-.12, .27, .46), (0, 1, 0), 20, 'steel_dark'); b.box((.30, .46, .30), (0, 0, .42), 'cast_iron', bev=.02, seg=2); [b.tube(fillet([(.16, -.17 + i * .11, .52), (.25, -.17 + i * .11, .52), (.27, -.17 + i * .11, .36)], .05), .02, 'steel_rust', n=10) for i in range(4)]; b.done(parent=r, ground=0)
    def top(x, y): ex, ey = max(-.21, min(.21, x)), max(-.26, min(.12, y)); return .69 - .10 * max(0, -ey - .05) - .05 * abs(ex), ex, ey, math.hypot(x - ex, y - ey)
    c = B('tarp'); c.sheet(lambda u, v: (lambda x, y: tarp_eval(x, y, *top(x, y), z_floor=.012, flare=.13, fold=.03, freq=15, ph=(.3, 1.9, 2.2, .7)))((u - .5) * 1.75 + .05 * math.sin(v * 7), (v - .54) * 1.55 + .04 * math.sin(u * 8)), 58, 52, 'canvas', '#6b6f5a', thick=.003, wear_edge=.7); c.tube([(.24 * math.cos(t) * 1.30, -.06 + .25 * math.sin(t) * 1.30, .34 + .02 * math.sin(3 * t)) for t in [TAU * i / 30 for i in range(30)]], .006, 'rope', closed=True, n=6); c.done(ao_min=.62, parent=r, ground=0, rays=12); col((.62, .72, .7), parent=r); return r
def panel_door():
    """a car door standing on its lower edge, leaning back; outside faces +Y"""
    r = empty('panel_door'); b = B('door'); C = '#7f8f9a'; m = R(12, 0, 0); W, H = 1.05, .62
    f = lambda u, v: V(((u - .5) * W * (1 - .03 * v), .045 + .05 * math.sin(PI * (v * .85 + .1)) - (.012 if .46 < v < .50 else 0), .01 + v * H)); b.sheet(lambda u, v: f(1 - u, v), 12, 26, 'steel_painted', C, thick=.0, wear_edge=.8, m=m); b.sheet(lambda u, v: V(((u - .5) * W * .985, .012 + .02 * (1 - abs(v - .5)), .015 + v * (H - .01))), 6, 6, 'steel_painted', C, wear_edge=.8, m=m)
    for a, c in (((-W / 2, 0), (-W / 2, H)), ((W / 2, 0), (W / 2, H))): b.box((.012, .06, H), (a[0] * .985, .035, H / 2 + .01), 'steel_painted', C, bev=.004, m=m)
    b.box((W, .06, .012), (0, .035, .012), 'steel_painted', C, bev=.004, m=m); b.box((W, .05, .014), (0, .03, H + .008), 'rubber', bev=.004, m=m); fr = [(-W / 2 + .02, .03, H), (-W / 2 + .06, .02, H + .34), (.12, .01, H + .42), (W / 2 - .10, .02, H + .16), (W / 2 - .03, .03, H)]; b.tube(fillet(fr, .06), .016, 'steel_painted', C, n=6, wear=.3, m=m); b.box((.15, .02, .03), (-W / 2 + .13, .102, H * .80), 'chrome', bev=.006, m=m); b.cyl(.009, .006, (-W / 2 + .13, .10, H * .70), (0, 1, 0), 'chrome', n=12, m=m); b.done(parent=r, ground=0); return r
def panel_hood():
    r = empty('panel_hood'); b = B('hood'); C = '#a5493a'; m = R(14, 0, 0); W, H = 1.28, .92; b.sheet(lambda u, v: V(((.5 - u) * W * (1 - .10 * v), .02 + .045 * (1 - (2 * u - 1) ** 2) - .05 * v * v + (.008 if abs(u - .5) < .24 else 0), .008 + v * H)), 26, 16, 'steel_painted', C, wear_edge=.9, m=m); b.sheet(lambda u, v: V(((u - .5) * W * (1 - .10 * v) * .985, .010 + .043 * (1 - (2 * u - 1) ** 2) - .05 * v * v, .012 + v * (H - .01))), 12, 8, 'steel_rust', '#b9978a', wear_edge=.8, m=m)
    for x in (-.42, 0, .42): b.box((.05, .018, H * .86), (x, -.002 + .02 * (1 - (x / .64) ** 2), H * .48), 'steel_rust', '#b9978a', bev=.004, m=m)
    b.box((W * .84, .018, .05), (0, .01, H * .9), 'steel_rust', '#b9978a', bev=.004, m=m); b.done(parent=r, ground=0); return r
def panel_fender():
    r = empty('panel_fender'); b = B('fender'); C = '#8f8a7a'; m = R(10, 0, 0); W, H = 1.12, .64; ar, cx = .30, -.10
    def f(u, v): x = (.5 - u) * W; lo = math.sqrt(max(0, ar ** 2 - (x - cx) ** 2)) if abs(x - cx) < ar else 0; z = lo + (H - lo) * v; return V((x, .04 + .07 * math.sin(PI * min(1, z / H * .75 + .12)) + (.02 if 0 < lo and v < .08 else 0), .008 + z))
    b.sheet(f, 40, 14, 'steel_painted', C, thick=.0014, wear_edge=.9, m=m); b.sheet(lambda u, v: V(((.5 - u) * W, .045 + .055 * (1 - v) - .06 * v, H + .006 + .002 * v)), 14, 2, 'steel_painted', C, thick=.0014, wear_edge=.7, m=m); b.done(parent=r, ground=0); return r
def bicycle():
    """leaning a little, stands along X; origin between the wheels"""
    r = empty('bicycle'); b = B('bike'); C = '#3f6153'; m = R(-7, 0, 0); Rw = .335; ax, bx = -.52, .52
    for x in (ax, bx):
        b.torus(Rw - .012, .015, (x, 0, Rw), (0, 1, 0), 'rubber', n=36, k=8, m=m); b.torus(Rw - .032, .0085, (x, 0, Rw), (0, 1, 0), 'chrome', n=36, k=6, m=m); b.cyl(.018, .08, (x, 0, Rw), (0, 1, 0), 'chrome', n=12, m=m)
        for i in range(28): a = TAU * i / 28; s_ = 1 if i % 2 else -1; b.tube([(x + .016 * math.cos(a + s_ * .9), s_ * .028, Rw + .016 * math.sin(a + s_ * .9)), (x + (Rw - .036) * math.cos(a), 0, Rw + (Rw - .036) * math.sin(a))], .0011, 'chrome', n=3, m=m, caps=False)
        b.sheet(lambda u, v, x=x: V((x + (Rw + .022) * math.cos(PI * (.02 + .92 * u) + (0 if x > 0 else .22)), (v - .5) * .055, Rw + (Rw + .022 - .012 * (2 * v - 1) ** 2) * math.sin(PI * (.02 + .92 * u) + (0 if x > 0 else .22)))), 22, 4, 'steel_painted', C, thick=.0012, m=m)
    bb, st, hd, hl = (-.08, 0, .29), (-.24, 0, .80), (.36, 0, .84), (.40, 0, .70); tb = lambda a, c, rr=.014: b.tube([a, c], rr, 'steel_painted', C, n=10, wear=.1, m=m)
    tb(bb, st); tb(st, hd); tb(bb, hl, .016); tb(hd, hl, .018); [tb((ax, s_ * .04, Rw), (bb[0], s_ * .02, bb[2]), .008) for s_ in (-1, 1)]; [tb((ax, s_ * .04, Rw), (st[0], s_ * .012, st[2] - .03), .007) for s_ in (-1, 1)]; [b.tube(fillet([(hl[0], s_ * .03, hl[2]), (.45, s_ * .045, .52), (bx, s_ * .045, Rw)], .1), .009, 'steel_painted', C, n=8, m=m) for s_ in (-1, 1)]
    b.tube([st, (-.27, 0, .92)], .0125, 'chrome', n=10, m=m); b.box((.26, .15, .05), (-.26, 0, .945), 'vinyl', '#4a2f28', bev=.02, seg=3, taper=(.9, .8), m=m); b.tube([hd, (.33, 0, .96)], .011, 'chrome', n=10, m=m); b.tube(fillet([(.18, -.28, .98), (.33, -.24, 1.02), (.38, 0, .97), (.33, .24, 1.02), (.18, .28, .98)], .08), .011, 'chrome', n=9, m=m); [b.cyl(.016, .11, (.20, s_ * .275, .985), (.7, s_ * .15, .1), 'rubber', n=10, m=m) for s_ in (-1, 1)]
    b.lathe([(.05, 0), (.085, 0), (.085, .004), (.05, .004), (.05, 0)], (bb[0], -.035, bb[2]), (0, 1, 0), 26, 'chrome', bev=0, m=m); [b.box((.022, .012, .17), (bb[0] + s_ * .055, s_ * .05, bb[2] + s_ * .055), 'chrome', bev=.003, rot=(0, 45, 0), m=m) for s_ in (-1, 1)]; [b.box((.085, .055, .02), (bb[0] + s_ * .115, s_ * .085, bb[2] + s_ * .115), 'rubber', bev=.004, m=m) for s_ in (-1, 1)]; [b.tube([(ax, -.033, Rw + z), (bb[0], -.033, bb[2] + z * 2.2)], .004, 'steel_dark', n=4, m=m) for z in (-.034, .034)]
    b.box((.30, .13, .008), (-.55, 0, .74), 'steel_bare', bev=.001, m=m); [b.tube([(-.62, s_ * .06, .735), (ax, s_ * .045, Rw)], .004, 'steel_bare', n=5, m=m) for s_ in (-1, 1)]; b.lathe([(0, 0), (.04, .0), (.045, .02), (.03, .05), (0, .06)][::-1], (.47, 0, .86), (1, 0, .1), 16, 'chrome', m=m) if 0 else None; b.done(parent=r, ground=0, rays=10, dist=.15); col((1.7, .3, 1.0), parent=r); return r
def ladder():
    r = empty('ladder'); b = B('ladder'); m = R(7, 0, 0); L = 3.1
    for x in (-.19, .19): b.box((.03, .065, L), (x, 0, L / 2), 'wood_ply', '#b08f60', bev=.006, m=m)
    for i in range(10): b.cyl(.014, .39, (0, 0, .25 + i * .29), (1, 0, 0), 'wood_ply', '#a07f50', n=10, bev=0, m=m)
    b.done(parent=r, ground=0, rays=10); return r
def timber():
    """offcuts and mast stock leaning in a corner"""
    r = empty('timber'); b = B('timber'); q = random.Random(8)
    for i in range(9): L = q.uniform(1.7, 2.9); w, t = q.choice([(.09, .045), (.14, .022), (.07, .07), (.19, .02)]); b.box((w, t, L), (-.42 + i * .10, .02 + q.uniform(0, .05), 0), q.choice(['wood_planks', 'wood_ply', 'wood_planks']), q.choice(['#ffffff', '#d9c6a6', '#c9b48e']), bev=.004, base=True, rot=(q.uniform(7, 12), q.uniform(-3, 3), q.uniform(-14, 14)))
    b.tube([(.45, .10, .0), (.50, -.5, 3.0)], .045, 'wood_ply', '#b98f56', n=14, r_end=.032); b.done(parent=r, ground=0); return r
def life_ring():
    r = empty('life_ring'); b = B('ring'); b.torus(.27, .055, (0, .055, 0), (0, 1, 0), 'canvas', '#c9c4b2', n=36, k=12); [b.torus(.27, .0562, (0, .055, 0), (0, 1, 0), 'canvas', '#a5482c', n=8, k=12, a0=a - .22, arc=.44) for a in (.79, 2.36, 3.93, 5.5)]; pts = [((.335 + .02 * abs(math.sin(2 * t))) * math.cos(t), .06, (.335 + .02 * abs(math.sin(2 * t))) * math.sin(t)) for t in [TAU * i / 48 for i in range(48)]]; b.tube(pts, .006, 'rope', closed=True, n=6); b.done(parent=r, dist=.15); return r
def sail_roll():
    r = empty('sail_roll'); b = B('sail'); q = random.Random(3); b.sheet(lambda u, v: V(((u - .5) * 2.6, (.13 + .018 * math.sin(u * 23) + .012 * math.sin(TAU * v * 5 + u * 9)) * math.cos(TAU * v), .13 + (.125 + .012 * math.sin(u * 17 + 2)) * math.sin(TAU * v))), 60, 18, 'canvas', '#b9a98a'); [b.torus(.142, .007, (x, 0, .13), (1, .1, 0), 'rope', n=22, k=6) for x in (-1.0, -.45, .1, .6, 1.05)]; [b.sheet(lambda u, v, s_=s_: V((s_ * 1.3 + s_ * .01 * math.sin(v * 30), .125 * v * math.cos(TAU * u * s_), .13 + .12 * v * math.sin(TAU * u * s_))), 18, 4, 'canvas', '#8f8268') for s_ in (-1, 1)]; b.done(parent=r, ground=0); return r
def boxes_pile():
    r = empty('boxes_pile'); b = B('boxes'); carton(b, .52, .40, .36, (0, 0, 0), 4, 'carton_marine', '#e6dccb'); carton(b, .44, .36, .30, (.54, .04, 0), -11, 'carton_fragile'); carton(b, .40, .34, .28, (.08, .02, .366), -7, None, open_=True); rag(b, (.08, .02, .60), .3, '#5a6f78', 7, h=.08); carton(b, .36, .30, .22, (.50, .02, .306), 14, 'carton_filters'); b.done(parent=r, ground=0); col((1.05, .5, .6), (.25, 0, 0), r); return r
def paint_tins():
    r = empty('paint_tins'); b = B('tins'); q = random.Random(4)
    for x, y, z, rr, h, c in ((0, 0, 0, .085, .18, '#cfd4cc'), (.18, .03, 0, .085, .18, '#8a4238'), (.09, .17, 0, .085, .18, '#5c7480'), (.09, .07, .182, .085, .18, '#cfd4cc'), (-.16, .10, 0, .055, .12, '#8a4238')):
        can(b, (x, y, z), rr, h, None, '#a9aca8'); b.lathe([(rr * 1.002, h * .2), (rr * 1.002, h * .85)], (x, y, z), n=20, mat='paper', col='#d9d3c0', bev=0); a0 = q.uniform(0, 6); [b.sheet(lambda u, v, a=a0 + k * .2, l=q.uniform(.2, .8): V((x + rr * 1.012 * math.cos(a + u * .13), y + rr * 1.012 * math.sin(a + u * .13), z + h * (1 - v * l))), 2, 3, 'steel_painted', c) for k in range(4)]; b.tube([(x + rr * math.cos(a0 + t), y + rr * math.sin(a0 + t), z + h * .8 - .05 * math.sin(t)) for t in [PI * i / 10 for i in range(11)]], .0018, 'steel_bare', n=4)
    b.box((.02, .22, .008), (.02, -.02, .186), 'wood_ply', bev=.002, rot=(0, 0, 40)); b.done(parent=r, ground=0); return r
def tub():
    """old enamel hand basin full of anodes and shackles? No: a galvanized tub"""
    r = empty('tub'); b = B('tub'); b.lathe([(0, .01), (.26, .01), (.265, 0), (.27, .01), (.33, .27), (.342, .275), (.342, .285), (.325, .285), (.262, .02), (0, .02)], n=34, mat='steel_galv', bev=.001, m=S(1.25, 1, 1)); q = random.Random(4); [b.tube(fillet([(q.uniform(-.2, .2), q.uniform(-.15, .15), .06), (q.uniform(-.25, .25), q.uniform(-.2, .2), .2), (q.uniform(-.2, .2), q.uniform(-.15, .15), .10)], .05), .012, 'steel_rust', n=7) for _ in range(12)]; b.lathe([(0, .10), (.27, .10)], n=20, mat='steel_rust', bev=0, m=S(1.2, 1, 1)); [b.tube(fillet([(s_ * .41, -.06, .23), (s_ * .46, -.06, .24), (s_ * .46, .06, .24), (s_ * .41, .06, .23)], .02), .006, 'steel_galv', n=6) for s_ in (-1, 1)]; b.done(parent=r, ground=0); col((.8, .64, .29), parent=r); return r
ALL = [dinghy, outboard, fish_crate, pallet, net_pile, crab_pot, buoy, rope_coil, rope_hung, engine_tarp, panel_door, panel_hood, panel_fender, bicycle, ladder, timber, life_ring, sail_roll, boxes_pile, paint_tins, tub]
