"""Things a mechanic works with. Each function builds one prop and returns its root; build_props.py exports them."""
from kit import *; from parts import *
GREEN, RED, IVORY, BLUE, GREY = '#6f9682', '#9a3c32', '#d6cfba', '#4f6f86', '#7c8486'

def workbench():
    r = empty('workbench'); b = B('bench'); W, D, H = 2.4, .66, .90
    for x in (-W / 2 + .09, .1, W / 2 - .09):
        for y in (-D / 2 + .07, D / 2 - .07): b.box((.09, .09, H - .055), (x, y, 0), 'wood_ply', '#b9a27c', bev=.005, base=True)
        b.box((.045, D - .06, .1), (x + (.066 if x < 1 else -.066), 0, H - .11), 'wood_ply', '#b39a74', bev=.004); b.box((.045, D - .06, .09), (x + (.066 if x < 1 else -.066), 0, .2), 'wood_ply', '#b39a74', bev=.004)
        for y in (-D / 2 + .07, D / 2 - .07): b.bolt((x + (.09 if x < 1 else -.09), y, H - .11), (1 if x < 1 else -1, 0, 0), .016, 'steel_rust')
    b.box((W - .1, .045, .12), (0, D / 2 - .035, H - .115), 'wood_ply', '#b39a74', bev=.004); b.box((W - .1, .045, .12), (0, -D / 2 + .035, H - .115), 'wood_ply', '#b39a74', bev=.004)
    for i, (y, w) in enumerate(((-.225, .205), (-.012, .215), (.21, .222))): b.box((W + i * .006, w, .05), (0, y, H - .025), 'wood_bench', ['#ffffff', '#efe6da', '#fff4e6'][i], bev=.005, seg=2, rot=(0, .06 * (i - 1), 0))
    b.poly([(0, 0), (.05, 0), (.05, .004), (.004, .004), (.004, .05), (0, .05)], W + .012, (0, D / 2 + .004, H + .002), 'steel_bare', rot=(-90, 0, -90), bev=.0008)   # steel edge
    for i in range(7): b.screw((-W / 2 + .1 + i * .367, D / 2 + .0045, H - .025), r=.005)
    for i in range(4): b.box((W - .14, .135, .022), (0, -.215 + i * .143, .255), 'wood_planks', bev=.003, rot=(0, .1 * (i % 2), 0))
    b.box((W, .02, .14), (0, -D / 2 - .008, H + .05), 'wood_ply', '#a68d66', bev=.003)
    b.box((.62, .05, .045), (.45, -D / 2 + .035, H + .075), 'plastic', '#cfc8b4', bev=.004)   # socket strip
    for i in range(4): x = .24 + i * .14; b.box((.085, .003, .038), (x, -D / 2 + .061, H + .075), 'plastic', '#e4dcc6', bev=.001); [b.cyl(.0025, .002, (x + dx, -D / 2 + .063, H + .075 + dz), (0, 1, 0), 'rubber', n=6, bev=0) for dx, dz in ((-.012, -.004), (.012, -.004), (0, .009))]
    b.done(parent=r, ground=0)
    dr = B('drawer'); dw, dd, dh = .72, .5, .10
    dr.box((dw + .03, .022, dh + .03), (0, 0, 0), 'wood_ply', '#a68d66', bev=.004); [dr.box((.012, dd, dh - .02), (s_ * dw / 2, -dd / 2, -.005), 'wood_ply', '#b39a74', bev=.002) for s_ in (-1, 1)]; dr.box((dw, dd, .006), (0, -dd / 2, -dh / 2 + .008), 'wood_ply', '#b39a74', bev=0); dr.box((dw, .012, dh - .02), (0, -dd, -.005), 'wood_ply', '#b39a74', bev=.002)
    dr.tube(fillet([(-.06, .011, 0), (-.06, .036, -.004), (.06, .036, -.004), (.06, .011, 0)], .012), .005, 'steel_bare', n=8)
    for i in range(5): spanner(dr, .12 + i * .02, T(-.25 + i * .05, -.18 - i * .01, -dh / 2 + .015) @ R(90, 0, 10 * i))
    driver(dr, .2, T(.1, -.1, -dh / 2 + .022) @ R(90, 0, 24)); rag(dr, (.22, -.25, -dh / 2 + .012), .16, '#b9b2a2', 3)
    dr.done((-.55, D / 2 - .008, H - .125), parent=r, name='drawer_bench'); d2 = B('drawer_rail')
    d2.box((.8, .02, .05), (-.55, D / 2 - .03, H - .2), 'wood_ply', '#b39a74', bev=.003); d2.done(parent=r, name='bench_rail', ao=False)
    v = B('vise'); C = '#5f7f8c'; vz = H   # vise with 125 mm jaws, bolted through the top
    v.lathe([(0, 0), (.085, 0), (.085, .018), (.06, .03), (.055, .05), (0, .05)], (0, 0, 0), n=28, mat='steel_painted', col=C, bev=.004); [v.bolt((.068 * math.cos(a), .068 * math.sin(a), .018), size=.013) for a in (.5, 2.6, 4.7)]
    v.poly([(-.05, 0), (.05, 0), (.045, .05), (.0625, .075), (.0625, .10), (-.0625, .10), (-.0625, .075), (-.045, .05)], .055, (0, -.03, .048), 'steel_painted', C, bev=.006, seg=2, rot=(90, 0, 0)); v.box((.075, .20, .05), (0, -.05, .085), 'steel_painted', C, bev=.008, seg=2); v.box((.07, .05, .012), (0, -.115, .115), 'steel_bare', bev=.003)
    v.box((.125, .012, .032), (0, .001, .134), 'steel_bare', bev=.002); v.done((.88, .12, H), parent=r, rays=24, keep=[]); j = B('jaw')
    j.poly([(-.03, 0), (.03, 0), (.035, .03), (.0625, .06), (.0625, .105), (-.0625, .105), (-.0625, .06), (-.035, .03)], .045, (0, .0225, .045), 'steel_painted', C, bev=.006, seg=2, rot=(90, 0, 0)); j.box((.042, .24, .034), (0, -.06, .082), 'steel_bare', bev=.003); j.box((.125, .012, .032), (0, -.006, .134), 'steel_bare', bev=.002)
    j.cyl(.011, .05, (0, .07, .08), (0, 1, 0), 'steel_bare', n=14); j.lathe([(0, -.018), (.018, -.018), (.02, -.012), (.02, .012), (.018, .018), (0, .018)], (0, .1, .08), (0, 1, 0), 18, 'steel_bare'); j.cyl(.0065, .23, (.03, .1, .08), (1, .35, .5), 'steel_bare', n=10); j.ball(.011, V((.03, .1, .08)) + V((1, .35, .5)).normalized() * .115, 'steel_bare', n=10); j.ball(.011, V((.03, .1, .08)) - V((1, .35, .5)).normalized() * .115, 'steel_bare', n=10)
    j.done((.88, .175, H), parent=r, name='vise_jaw'); empty('mount_vise', (.88, .15, H + .14), parent=r)
    col((W, D, H), parent=r); col((.14, .36, .15), (.88, .13, H), r); return r

def pegboard():
    r = empty('pegboard'); b = B('board'); W, H = 2.3, .92; b.box((W, .006, H), (0, .028, 0), 'pegboard', bev=.0006)
    for s_ in (-1, 1): b.box((.034, .034, H + .034), (s_ * W / 2, .02, 0), 'wood_ply', '#a68d66', bev=.003); b.box((W, .034, .034), (0, .0202, s_ * H / 2), 'wood_ply', '#a68d66', bev=.003)
    for x in (-.77, 0, .77): b.screw((x, .032, H / 2 - .06), r=.006); b.screw((x, .032, -H / 2 + .06), r=.006)
    y = .036; P = '#d9d3c0'; ty = y + .012
    def out(pts, at, rot=0): b.poly(pts, .0009, (at[0], .0315, at[1]), 'paper', P, rot=(90, 0, 0), bev=0) if not rot else b.poly(pts, .0009, (0, 0, 0), 'paper', P, bev=0, m=T(at[0], .0315, at[1]) @ R(0, rot, 0) @ R(90, 0, 0))
    def hook(x, z): b.tube([(x, .03, z), (x, y + .028, z), (x, y + .034, z + .012)], .0022, 'steel_bare', n=6)
    x = -1.04   # spanners, big to small, each on its hook over a painted shadow
    for i, L in enumerate((.31, .285, .26, .235, .215, .195, .175, .158, .142, .128)):
        z = .36 - L / 2; q = L * .05; out([(-q * 1.9, -L / 2 - .006), (q * 1.9, -L / 2 - .006), (q * 1.5, -L / 2 + q * 3), (q * 1.4, L / 2 - q * 3), (q * 2.1, L / 2), (q, L / 2 + q * 1.6), (-q, L / 2 + q * 1.6), (-q * 2.1, L / 2), (-q * 1.4, L / 2 - q * 3), (-q * 1.5, -L / 2 + q * 3)], (x, z))
        if i != 4: spanner(b, L, T(x, ty - .004, z) @ R(0, [0, .8, -.6, 0, 0, 1.2, 0, -1, .5, 0][i], 0)); 
        hook(x, .36 - L * .045); x += .066
    x = -.25   # hammers
    for i, (L, k) in enumerate(((.33, True), (.36, False), (.30, True))):
        z = .34 - L; out([(-.018, 0), (.018, 0), (.014, L - .04), (.066, L - .035), (.066, L + .008), (-.062, L + .008), (-.062, L - .035), (-.014, L - .04)], (x, z)); 
        if i != 1: hammer(b, L, T(x, ty + .008, z), k)
        hook(x - .024, z + L - .04); hook(x + .024, z + L - .04); x += .16
    for i in range(7):   # drivers in a rail
        x = .28 + i * .05; L = (.24, .22, .20, .26, .18, .16, .21)[i]; driver(b, L, T(x, y + .035, .285) @ R(180, 0, 0) @ T(0, 0, -.10), ('#b5402f', '#c98a2c', '#b5402f', '#3b3d40', '#c98a2c', '#b5402f', '#3b3d40')[i], .0125)
    b.box((.38, .05, .012), (.43, y + .03, .285), 'wood_ply', '#a68d66', bev=.002); b.box((.38, .012, .05), (.43, y + .006, .262), 'wood_ply', '#a68d66', bev=.002)
    for i, (n, c) in enumerate(((.35, '#a93a30'), (.28, '#3c5d86'), (.45, '#a93a30'), (.3, '#c98a2c'))): x = .74 + i * .085; out([(-.03, -.145), (.03, -.145), (.026, -.02), (.018, .03), (.008, .09), (-.008, .09), (-.018, .03), (-.026, -.02)], (x, .27)); pliers(b, .2, T(x, ty, .27), c, n); hook(x, .30)
    hacksaw(b, T(-.86, ty, -.13)); hook(-.93, -.068); hook(-.80, -.068); adjustable(b, .30, T(-.53, ty, -.17) @ R(0, 3, 0)); hook(-.53, -.06); adjustable(b, .22, T(-.44, ty, -.14)); hook(-.44, -.06)
    for i, h in enumerate((.17, .13, .10)): gclamp(b, h, T(-.33 + i * .11, ty, -.24)); hook(-.31 + i * .11, -.24 + h)
    out([(-.16, -.03), (.16, -.03), (.16, .03), (-.16, .03)], (.17, -.10)); out([(-.02, -.09), (.02, -.09), (.02, .04), (.03, .09), (-.03, .09), (-.02, .04)], (.36, -.18))   # two things that were lent out and never came back
    b.box((.46, .02, .028), (.72, y + .01, -.09), 'steel_painted', RED, bev=.002)   # socket rail
    for i in range(11): r_ = .017 - i * .00085; socket(b, r_, .027 + (i < 3) * .006, (0, 0, 0), T(.52 + i * .041, y + .022, -.09) @ R(-90, 0, 0)) if i != 6 else b.box((.009, .012, .009), (.52 + i * .041, y + .026, -.09), 'steel_bare', bev=.0006)
    ratchet(b, .24, T(.58, ty, -.27) @ R(0, 90, 0)); ratchet(b, .19, T(.84, ty, -.27) @ R(0, 90, 0)); hook(.5, -.283); hook(.67, -.283); hook(.78, -.283); hook(.9, -.283)
    b.tube([(-.98 + .055 * math.cos(t), ty, -.33 + .055 * math.sin(t)) for t in [TAU * i / 20 for i in range(20)]], .0042, 'rubber', closed=True, n=6); b.torus(.045, .004, (-.86, ty, -.33), (0, 1, 0), 'rubber', n=20, k=6); hook(-.98, -.278); hook(-.86, -.288)   # belts
    b.torus(.032, .009, (-.12, ty + .006, -.36), (0, 1, 0), 'paper', '#2b2b2b', n=20, k=6); hook(-.12, -.335); b.torus(.032, .009, (-.02, ty + .006, -.36), (0, 1, 0), 'paper', '#c7bfa6', n=20, k=6); hook(-.02, -.335)
    b.pr('note_buy', w=.075, at=(1.05, .034, .05), rot=(0, 4, 0), bend=.012, nu=2, nv=5); b.done(parent=r, dist=.12, rays=16); return r

def tool_chest():
    r = empty('tool_chest'); b = B('body'); W, D = .70, .46; z0 = .125; H = .79; t = .012; C = RED
    b.box((W, D, .02), (0, 0, z0 + .01), 'steel_painted', C, bev=.003); b.box((W, D, .02), (0, 0, z0 + H), 'steel_painted', C, bev=.004); b.box((W, .012, H), (0, -D / 2 + .006, z0 + H / 2), 'steel_painted', C, bev=.002)
    for s_ in (-1, 1): b.box((.02, D, H), (s_ * (W / 2 - .01), 0, z0 + H / 2), 'steel_painted', C, bev=.004, seg=2)
    hs = (.075, .075, .075, .10, .10, .135, .16); z = z0 + H - .014
    for h in hs: b.box((W - .04, .012, .006), (0, D / 2 - .012, z), 'steel_painted', C, bev=.001); z -= h + .008
    b.tube(fillet([(W / 2, -.12, .78), (W / 2 + .06, -.12, .78), (W / 2 + .06, .12, .78), (W / 2, .12, .78)], .025), .011, 'chrome', n=10); [b.cyl(.02, .006, (W / 2 + .003, y, .78), (1, 0, 0), 'chrome', n=14) for y in (-.12, .12)]
    for x in (-W / 2 + .07, W / 2 - .07):
        for y in (-D / 2 + .07, D / 2 - .07): castor(b, .048, (x, y, 0), 0 if y < 0 else 24 * (1 if x > 0 else -1))
    # top box with its lid a little open
    zt = z0 + H + .012; TH = .27; b.box((W - .03, .012, TH), (0, -D / 2 + .05, zt + TH / 2), 'steel_painted', C, bev=.002); b.box((W - .03, D - .09, .012), (0, -.0, zt + .006), 'steel_painted', C, bev=.002)
    for s_ in (-1, 1): b.poly([(-D / 2 + .045, 0), (D / 2 - .05, 0), (D / 2 - .05, TH - .05), (D / 2 - .09, TH), (-D / 2 + .045, TH)], .012, (s_ * (W / 2 - .021), 0, zt), 'steel_painted', C, bev=.002, rot=(90, 0, 90))
    for i, h in enumerate((.055, .055, .07)): z = zt + .02 + (0, .078, .14)[i]; hh = (.07, .055, .055)[i]; b.box((W - .06, .014, hh), (0, D / 2 - .055, z + hh / 2), 'steel_painted', C, bev=.003); b.box((W - .10, .010, .010), (0, D / 2 - .045, z + hh - .006), 'chrome', bev=.003)
    b.pr('plate_maker', w=.09, at=(-.24, D / 2 - .0465, zt + .055)); b.done(parent=r, ground=0); lid = B('lid'); lid.box((W - .026, D - .085, .012), (0, (D - .085) / 2, .006), 'steel_painted', C, bev=.003); lid.box((W - .026, .012, .04), (0, D - .09, -.012), 'steel_painted', C, bev=.003); lid.box((.1, .02, .016), (0, D - .08, -.02), 'chrome', bev=.003); lid.done((0, -D / 2 + .045, zt + TH), rot=(0, 0, 0), parent=r, name='hinge_chest_lid')
    z = z0 + H - .018
    for i, h in enumerate(hs):
        d = B(f'drawer_{i + 1:02d}', i); dw = W - .046; d.box((dw, .016, h - .003), (0, 0, -h / 2), 'steel_painted', C, bev=.0035, seg=2); d.box((dw - .03, .013, .013), (0, .012, -.012), 'chrome', bev=.004); dep = .40
        for s_ in (-1, 1): d.box((.003, dep, h * .7), (s_ * (dw / 2 - .012), -dep / 2, -h * .55), 'steel_galv', bev=0)
        d.box((dw - .024, dep, .003), (0, -dep / 2, -h * .9), 'steel_galv', bev=0); d.box((dw - .024, .003, h * .7), (0, -dep, -h * .55), 'steel_galv', bev=0); d.box((dw - .03, dep - .02, .004), (0, -dep / 2, -h * .87), 'rubber', '#4a4a4a', bev=0); zz = -h * .87 + .006
        if i == 0: [socket(d, .016 - k * .0007, .027, (-.26 + k * .04, -.08, zz)) for k in range(12)]; [socket(d, .013 - k * .0006, .05, (-.26 + k * .04, -.14, zz)) for k in range(9)]; ratchet(d, .22, T(.1, -.24, zz + .012) @ R(0, 90, 0) @ R(0, 0, 0))
        elif i == 1: [spanner(d, .30 - k * .018, T(-.24 + k * .042, -.2, zz + .003) @ R(90, 0, 0)) for k in range(11)]
        elif i == 2: [driver(d, .2 - .01 * k, T(-.25 + k * .06, -.32, zz + .014) @ R(-90, 0, 0)) for k in range(6)]; [pliers(d, .19, T(.14 + k * .07, -.2, zz + .008) @ R(-90, 0, 0)) for k in range(3)]
        elif i == 3: hammer(d, .3, T(-.2, -.35, zz + .02) @ R(-90, 0, 0)); [d.cyl(.008, .24, (.0 + k * .03, -.2, zz + .01), (0, 1, 0), 'steel_dark', n=8) for k in range(6)]; rag(d, (.2, -.2, zz), .2, '#7a6a5a', 5)
        else: carton(d, .16, .1, .05, (-.2, -.1, zz), 4, None); can(d, (.0, -.15, zz), .035, .06, 'label_grease'); rag(d, (.18, -.2, zz), .22, '#8d3f38', i); [d.cyl(.02, .06, (-.2 + k * .06, -.3, zz + .02), (0, 1, 0), 'steel_dark', n=12) for k in range(3)]
        d.done((0, D / 2 + .001, z), parent=r, ground=None, rays=14, dist=.12); z -= h + .008
    b2 = B('top'); b2.box((W - .04, D - .05, .003), (0, 0, z0 + H + .0115), 'rubber', '#4a4a4a', bev=0); b2.done(parent=r, name='mat', ao=False); col((W, D, zt + TH), parent=r); return r

def shelf_unit():
    r = empty('shelf_unit'); b = B('frame'); W, D, H = 1.0, .40, 2.0; C = '#7d8784'
    for sx in (-1, 1):
        for sy in (-1, 1): m = T(sx * W / 2, sy * D / 2, 0) @ S(-sx, -sy, 1); b.poly([(0, 0), (.038, 0), (.038, .002), (.002, .002), (.002, .038), (0, .038)], H, (0, 0, 0), 'steel_painted', C, center=False, bev=0, m=m); [b.box((.007, .0006, .016), (.02, -.0003, .1 + i * .05), 'rubber', '#1b1b1b', bev=0, m=m) for i in range(37) if sy > 0]; b.box((.045, .045, .006), (.018, .018, .003), 'rubber', '#3a3a3a', bev=.001, m=m)
    for z in (.12, .60, 1.06, 1.50, 1.96):
        b.box((W - .006, D - .006, .0012), (0, 0, z), 'steel_painted', C, bev=0)
        for s_ in (-1, 1): b.box((W - .006, .002, .032), (0, s_ * (D / 2 - .004), z - .015), 'steel_painted', C, bev=.0005); b.box((.002, D - .008, .032), (s_ * (W / 2 - .004), 0, z - .015), 'steel_painted', C, bev=.0005)
        for sx in (-1, 1):
            for sy in (-1, 1): b.bolt((sx * (W / 2 - .02), sy * (D / 2 + .001), z - .015), (0, sy, 0), .009, 'steel_rust')
    for s_ in (-1, 1): b.box((.02, .002, 1.1), (0, -D / 2 - .002, 1.25), 'steel_painted', C, bev=0, rot=(0, s_ * 41, 0))
    b.done(parent=r, ground=0); col((W, D, H), parent=r); return r

def shelf_load_a():
    """What lies on the first unit: jars, cans, filters, belts. Same heights as shelf_unit."""
    r = empty('shelf_load_a'); b = B('load'); q = random.Random(3); z = 1.5012
    for i in range(7): jar(b, (-.41 + i * .098, .08 + q.uniform(-.015, .015), z), .041, .13, q.uniform(.35, .8), seed=i, c=['#8d8a80', '#9a3c32', '#8d8a80', '#c0b48e'][i % 4])
    for i in range(5): jar(b, (-.38 + i * .1, -.06, z), .04, .12, q.uniform(.3, .7), seed=i + 9)
    carton(b, .22, .26, .16, (.36, 0, z), 3, 'carton_pads'); carton(b, .20, .22, .13, (.36, .01, z + .167), -5, 'carton_filters'); z = 1.0612
    for i in range(4): bottle(b, (-.40 + i * .12, .08 - (i % 2) * .02, z), .105, .065, .25, ['#1f3f45', '#1f3f45', '#c9cfc2', '#1f3f45'][i], 'label_coolant' if i == 2 else 'label_oil')
    can(b, (.1, .06, z), .055, .12, 'label_grease'); can(b, (.22, .04, z), .05, .15, 'label_brake'); can(b, (.34, .07, z), .06, .2, 'label_thinner'); can(b, (.42, -.08, z), .05, .11, 'label_hand'); bottle(b, (.1, -.09, z), .09, .06, .22, '#c9cfc2', None); z = .6012
    for i in range(3): can(b, (-.40 + i * .125, .06, z), .058, .16, None, ['#3c5d86', '#b08a3a', '#3c5d86'][i]); b.cyl(.012, .012, (-.40 + i * .125, .06, z + .163), mat='steel_bare', n=10)
    carton(b, .34, .30, .22, (.14, 0, z), -4, 'carton_filters', open_=True); [can(b, (.05 + (i % 3) * .085, -.05 + (i // 3) * .09, z + .06), .038, .12, None, '#b5402f' if i % 2 else '#d8d2c0') for i in range(6)]; b.torus(.11, .006, (.40, .03, z + .02), n=26, k=6); b.torus(.10, .006, (.405, .02, z + .032), n=26, k=6); b.torus(.12, .006, (.39, .03, z + .008), n=26, k=6); z = .1212
    carton(b, .42, .32, .30, (-.24, 0, z), 2, 'carton_marine'); b.lathe([(.05, 0), (.12, 0), (.125, .01), (.125, .055), (.10, .06), (.10, .02), (.05, .015), (.05, 0)], (.2, 0, z), n=26, mat='cast_iron', bev=.002); b.lathe([(.05, 0), (.12, 0), (.125, .01), (.125, .055), (.10, .06), (.10, .02), (.05, .015), (.05, 0)], (.21, .01, z + .066), n=26, mat='steel_rust', bev=.002); can(b, (.41, .03, z), .07, .19, 'label_filler')
    z = 1.9612; carton(b, .40, .34, .26, (-.26, 0, z), -6, 'carton_fragile'); carton(b, .34, .3, .2, (.22, .01, z), 8, 'carton_marine'); b.box((.5, .12, .05), (.12, -.05, z + .235), 'wood_planks', bev=.004, rot=(0, 0, 12)); b.done(parent=r, dist=.25, rays=16); return r
def shelf_load_b():
    r = empty('shelf_load_b'); b = B('load'); q = random.Random(7); z = 1.5012
    for i in range(6): b.box((.145, .30, .10), (-.40 + i * .158, .02, z + .05), 'plastic', ['#a9402f', '#3c5d86', '#3c5d86', '#c79a3a', '#a9402f', '#3c5d86'][i], bev=.006, taper=(1, 1)); b.box((.12, .24, .02), (-.40 + i * .158, .02, z + .098), 'steel_bare' if i % 2 else 'steel_rust', bev=.006); [b.bolt((-.40 + i * .158 + q.uniform(-.045, .045), .02 + q.uniform(-.1, .1), z + .11), (q.uniform(-1, 1), q.uniform(-1, 1), .4), .012, 'steel_bare') for _ in range(9)]
    for i in range(6): b.box((.145, .3, .09), (-.40 + i * .158, .0, z + .155), 'plastic', ['#3c5d86', '#a9402f', '#c79a3a', '#3c5d86', '#3c5d86', '#a9402f'][i], bev=.006) if i not in (2, 5) else None
    z = 1.0612; m = T(-.28, .02, z + .10)   # alternator
    b.lathe([(0, -.075), (.055, -.075), (.066, -.06), (.066, .05), (.05, .065), (0, .065)], (0, 0, 0), (1, 0, 0), 24, 'alloy_cast', m=m); b.lathe([(.01, 0), (.036, 0), (.038, .004), (.028, .011), (.038, .018), (.036, .022), (.01, .022)], (.07, 0, 0), (1, 0, 0), 20, 'steel_dark', m=m); [b.box((.05, .02, .03), (dx, 0, dz), 'alloy_cast', bev=.004, m=m) for dx, dz in ((-.02, -.08), (.0, .076))]; [b.box((.11, .004, .012), (-.005, .066 * math.cos(a), .066 * math.sin(a)), 'alloy_cast', bev=.001, rot=(math.degrees(a), 0, 0), m=m) for a in [TAU * i / 12 for i in range(12)]]
    m = T(.02, .02, z + .052) @ R(0, 0, 14); b.cyl(.05, .17, (0, 0, 0), (1, 0, 0), 'steel_painted', '#4b5155', n=22, m=m); b.cyl(.03, .08, (.03, 0, .066), (1, 0, 0), 'steel_painted', '#4b5155', n=16, m=m); b.cyl(.036, .05, (.11, 0, 0), (1, 0, 0), 'alloy_cast', n=18, m=m); b.cyl(.012, .04, (.15, 0, 0), (1, 0, 0), 'steel_bare', n=10, m=m)   # starter
    carton(b, .26, .28, .2, (.32, 0, z), -3, 'carton_pads'); carton(b, .22, .2, .1, (.31, .02, z + .208), 6, None); z = .6012
    for i in range(3): b.lathe([(.03, 0), (.135, 0), (.135, .012), (.075, .014), (.07, .04), (.03, .04), (.03, 0)], (-.32, .0, z + i * .043), n=28, mat='cast_iron' if i else 'steel_rust', bev=.001)   # discs
    [bottle(b, (.0 + i * .115, .05, z), .10, .065, .24, '#2a2a2c', 'label_oil') for i in range(2)]; b.box((.26, .17, .19), (.32, .02, z + .095), 'plastic', '#26282a', bev=.008, seg=2); b.box((.255, .165, .02), (.32, .02, z + .198), 'plastic', '#b5402f', bev=.004); [b.cyl(.009, .018, (.32 + s_ * .09, .06, z + .214), mat='steel_bare', n=12) for s_ in (-1, 1)]; z = .1212   # battery
    b.lathe([(0, 0), (.13, 0), (.15, .28), (.155, .285), (.155, .295), (.142, .295), (.125, .01), (0, .01)], (-.3, 0, z), n=26, mat='plastic', col='#3c5d86', bev=.001); b.tube([(-.3 + .15 * math.cos(t), .0, z + .28 + .06 * math.sin(t)) for t in [PI * i / 10 for i in range(11)]], .003, 'steel_bare', n=5); rag(b, (-.3, .0, z + .24), .22, '#b9b2a2', 8, h=.08)
    carton(b, .38, .3, .26, (.16, 0, z), 3, 'carton_fragile', open_=True); [b.tube(fillet([(.05 + i * .05, -.08, z + .1), (.07 + i * .05, .0, z + .33 + .02 * i), (.16 + i * .04, .1, z + .1)], .06), .014, 'rubber', n=8) for i in range(4)]; z = 1.9612
    b.lathe([(.03, 0), (.16, 0), (.17, .012), (.17, .05), (.15, .055), (.14, .02), (.06, .025), (.05, .06), (.03, .06)], (-.2, 0, z), n=28, mat='steel_painted', col='#9aa0a0', bev=.002); carton(b, .36, .32, .24, (.24, 0, z), 5, 'carton_marine'); b.done(parent=r, dist=.25, rays=16); return r

def floor_jack():
    r = empty('floor_jack'); b = B('jack'); C = '#a8432f'
    for s_ in (-1, 1):
        b.poly([(-.30, .045), (-.28, .02), (.22, .02), (.33, .05), (.33, .09), (.24, .13), (.05, .15), (-.18, .155), (-.30, .12)], .008, (s_ * .10, 0, 0), 'steel_painted', C, bev=.0025, rot=(90, 0, 90)); b.box((.004, .52, .014), (s_ * .106, .0, .03), 'steel_painted', C, bev=.001)
        b.lathe([(.012, -.018), (.036, -.018), (.04, -.012), (.04, .012), (.036, .018), (.012, .018), (.012, -.018)], (s_ * .128, .285, .04), (1, 0, 0), 22, 'steel_dark'); b.bolt((s_ * .15, .285, .04), (s_, 0, 0), .014)
        castor(b, .03, (s_ * .10, -.26, 0), 20 * s_)
    b.cyl(.011, .29, (0, .285, .04), (1, 0, 0), 'steel_bare', n=12); b.box((.2, .06, .03), (0, -.25, .12), 'steel_painted', C, bev=.004); b.box((.09, .20, .09), (0, -.14, .085), 'cast_iron', C, bev=.01, seg=2); b.cyl(.032, .16, (0, .0, .085), (0, 1, 0), 'steel_bare', n=18); b.cyl(.014, .12, (0, .12, .085), (0, 1, 0), 'chrome', n=12); b.cyl(.016, .21, (0, .22, .10), (1, 0, 0), 'steel_bare', n=12)
    for s_ in (-1, 1): b.poly([(-.12, -.02), (.18, -.022), (.2, 0), (.18, .022), (-.12, .03)], .01, (s_ * .06, .08, .125), 'steel_painted', C, bev=.002, rot=(90 + 0, 0, 90), m=T(0, 0, 0))
    b.box((.11, .05, .02), (0, .26, .13), 'steel_painted', C, bev=.003); b.lathe([(0, 0), (.02, 0), (.02, .015), (.048, .02), (.052, .03), (.052, .036), (.044, .036), (.04, .028), (0, .028)], (0, .26, .135), n=22, mat='cast_iron'); [b.box((.012, .02, .012), (.045 * math.cos(a), .26 + .045 * math.sin(a), .172), 'cast_iron', bev=.002, rot=(0, 0, math.degrees(a) + 90)) for a in (.78, 2.36, 3.93, 5.5)]; b.cyl(.042, .008, (0, .26, .170), mat='rubber', n=18)
    b.box((.07, .05, .06), (0, -.29, .13), 'steel_painted', C, bev=.006); b.pr('sign_load', w=.12, at=(0, -.2, .1313), rot=(90, 0, 0)) if 0 else None; b.done(parent=r, ground=0); h = B('handle')
    h.cyl(.017, .55, (0, -.275, 0), (0, 1, 0), 'steel_painted', C, n=14); h.cyl(.0145, .55, (0, -.80, 0), (0, 1, 0), 'steel_painted', C, n=14); h.cyl(.018, .16, (0, -1.03, 0), (0, 1, 0), 'rubber', n=14, bev=.004); h.cyl(.014, .2, (0, -1.0, 0), (1, 0, 0), 'steel_painted', C, n=12) if 0 else None; h.torus(.021, .004, (0, -.55, 0), (0, 1, 0), 'steel_bare', n=14, k=6)
    h.done((0, -.30, .14), rot=(-58, 0, 0), parent=r, name='hinge_jack_handle'); col((.3, .72, .17), parent=r); return r
def jack_stand():
    r = empty('jack_stand'); b = B('stand'); C = '#c08a2e'; h = .29
    for i in range(4):
        a = PI / 4 + PI / 2 * i; p, q = V((.115 * math.cos(a), .115 * math.sin(a), .006)), V((.03 * math.cos(a), .03 * math.sin(a), h)); d = q - p; b.poly([(-.014, 0), (.014, 0), (.014, .0035), (-.014, .0035)], d.length, p, 'steel_painted', C, center=False, bev=.0008, m=None if 0 else T(0, 0, 0)) if 0 else b.tube([p, q], .013, 'steel_painted', C, n=4, prof=[(1, .3), (-1, .3), (-1, -.3), (1, -.3)]); b.box((.05, .05, .005), (*p[:2], .0025), 'steel_painted', C, bev=.0015, rot=(0, 0, 45))
    for z, s_ in ((.05, .098), (.17, .063)):
        for i in range(4): a = PI / 2 * i; b.box((s_ * 1.42, .003, .022), (s_ * math.cos(a) * 1.0, s_ * math.sin(a) * 1.0, z), 'steel_painted', C, bev=.0008, rot=(0, 0, math.degrees(a) + 90))
    b.lathe([(.017, -.09), (.026, -.09), (.026, .02), (.017, .02), (.017, -.09)], (0, 0, h), n=18, mat='steel_painted', col=C); b.box((.024, .02, .30), (0, 0, h - .0), 'cast_iron', '#8a8a88', bev=.002); [b.box((.004, .021, .006), (.013, 0, h - .1 + i * .022), 'steel_dark', bev=.0008) for i in range(11)]
    b.poly([(-.035, 0), (.035, 0), (.048, .022), (.04, .024), (.026, .012), (-.026, .012), (-.04, .024), (-.048, .022)], .042, (0, 0, h + .15), 'cast_iron', '#8a8a88', bev=.002, rot=(90, 0, 0)); b.tube(fillet([(.03, 0, h - .01), (.055, 0, h - .012), (.06, 0, h - .07)], .01), .005, 'steel_bare', n=7); b.done(parent=r, ground=0); col((.24, .24, .46), parent=r); return r
def creeper():
    """Standing on its end against a wall: the board leans back, front +Y is the padded side."""
    r = empty('creeper'); b = B('creeper'); m = R(8, 0, 0); L, W = .98, .42
    for x in (-W / 2, W / 2): b.box((.035, .025, L), (x, 0, L / 2), 'steel_painted', '#4b5155', bev=.003, m=m)
    for z in (.03, .35, .66, .95): b.box((W, .022, .03), (0, -.004, z), 'steel_painted', '#4b5155', bev=.002, m=m)
    b.box((W - .02, .035, .62), (0, .022, .36), 'vinyl', '#54352c', bev=.012, seg=3, m=m); b.box((W - .06, .05, .2), (0, .028, .82), 'vinyl', '#54352c', bev=.018, seg=3, m=m)
    for x in (-W / 2, W / 2):
        for z in (.08, .5, .9): castor(b, .025, (0, 0, 0), 0, m=m @ T(x, -.01, z) @ R(90, 0, 0) @ T(0, 0, -.063) @ R(180, 0, 0) @ T(0, 0, -.125) if 0 else m @ T(x, -.0125, z) @ R(90, 0, 0) @ R(180, 0, 0) @ T(0, 0, -.0625) @ R(0, 0, 40))
    b.done(parent=r, ground=0); col((.46, .16, 1.0), (0, -.06, 0), r); return r
def engine_hoist():
    r = empty('engine_hoist'); b = B('hoist'); C = '#4f6f86'; sq = [(1, 1), (-1, 1), (-1, -1), (1, -1)]
    def tubeq(a, c, s=.03, col_=C): b.tube([a, c], s, 'steel_painted', col_, prof=[(1, .9), (.9, 1), (-.9, 1), (-1, .9), (-1, -.9), (-.9, -1), (.9, -1), (1, -.9)], wear=.12)
    for s_ in (-1, 1): tubeq((s_ * .30, -.62, .17), (s_ * .38, .86, .15), .034); castor(b, .05, (s_ * .30, -.62, 0), 30 * s_); castor(b, .05, (s_ * .38, .84, 0), -15); b.box((.07, .008, .07), (s_ * .381, .866, .15), 'steel_painted', C, bev=.002)
    tubeq((-.36, -.62, .17), (.36, -.62, .17), .038); tubeq((0, -.62, .20), (0, -.60, 1.46), .04); [tubeq((s_ * .27, -.60, .20), (s_ * .03, -.60, .86), .018) for s_ in (-1, 1)]; tubeq((0, -.10 + 0, .165), (0, -.6, .165), .028) if 0 else None
    p0, p1, p2 = V((0, -.66, 1.44)), V((0, .12, 1.80)), V((0, .56, 2.0)); tubeq(p0, p1, .036); tubeq(p1.lerp(p0, .25), p2, .029, '#5d7e95'); b.cyl(.012, .12, (0, -.605, 1.47), (1, 0, 0), 'steel_bare', n=10); [b.box((.008, .1, .12), (s_ * .045, -.605, 1.45), 'steel_painted', C, bev=.002) for s_ in (-1, 1)]; b.bolt((.042, .10, 1.79), (1, 0, 0), .016)
    a, c = V((0, -.555, .74)), V((0, -.20, 1.62)); d = (c - a).normalized(); b.tube([a, a.lerp(c, .55)], .032, 'steel_painted', '#a8432f', n=16, wear=.2); b.tube([a.lerp(c, .5), c], .014, 'chrome', n=12); b.box((.05, .05, .05), a, 'steel_painted', C, bev=.004); b.box((.05, .05, .05), c, 'steel_painted', C, bev=.004); b.cyl(.010, .30, a + d * .06 + V((.13, .04, .03)), (1, .1, .35), 'steel_bare', n=8); b.cyl(.013, .09, a + d * .06 + V((.255, .05, .075)), (1, .1, .35), 'rubber', n=8)
    lk = B('l'); lk.torus(.0135, .0038, n=9, k=5, mat='steel_bare', m=S(1, 1.5, 1)); z = 1.965; k = p2 - V((0, .02, 0))
    for i in range(11): b.add(lk, T(k.x, k.y, z - i * .033) @ R(90, 0, 90 * (i % 2)))
    b.tube([(k.x + dx, k.y, z - .37 + dz) for dx, dz in ((0, .02), (.004, -.01), (.026, -.032), (.03, -.062), (.006, -.085), (-.022, -.07), (-.026, -.05))], .009, 'steel_dark', n=8, r_end=.004); b.pr('sign_load', w=.17, at=(.0405, -.612, 1.15), rot=(0, 0, -90)); b.done(parent=r, ground=0)
    col((.76, 1.55, .22), (0, .12, 0), r); col((.12, .12, 1.5), (0, -.61, 0), r); col((.1, 1.3, .16), (0, -.05, 1.72), r, rot=(24.6, 0, 0)); return r
def engine_stand():
    r = empty('engine_stand_prop'); b = B('stand'); C = '#6b7376'; Q = [(1, .9), (.9, 1), (-.9, 1), (-1, .9), (-1, -.9), (-.9, -1), (.9, -1), (1, -.9)]
    def tq(a, c, s=.028): b.tube([a, c], s, 'steel_painted', C, prof=Q, wear=.12)
    tq((0, -.40, .13), (0, .46, .13), .032); tq((-.36, -.40, .14), (.36, -.40, .14), .03); tq((-.2, .46, .14), (.2, .46, .14), .028); [castor(b, .05, (x, y, 0), a) for x, y, a in ((-.34, -.40, 20), (.34, -.40, -35), (-.18, .46, 10), (.18, .46, 60))]
    tq((0, -.36, .15), (0, -.36, .84), .034); tq((0, -.05, .16), (0, -.34, .52), .018); b.lathe([(.036, -.12), (.046, -.12), (.046, .06), (.036, .06), (.036, -.12)], (0, -.36, .88), (0, 1, 0), 20, 'steel_painted', C); b.cyl(.034, .26, (0, -.33, .88), (0, 1, 0), 'steel_bare', n=18); b.lathe([(0, 0), (.09, 0), (.09, .012), (0, .012)], (0, -.225, .88), (0, 1, 0), 24, 'steel_painted', C); b.cyl(.009, .34, (0, -.43, .88), (1, 0, .3), 'steel_bare', n=8); b.bolt((0, -.36, .93), (0, 0, 1), .016)
    for i in range(4):   # adjustable arms
        a = PI / 4 + PI / 2 * i; m = T(0, -.205, .88) @ R(0, -math.degrees(a), 0); b.poly(rrect(.17, .032, .014), .008, (.10, 0, 0), 'steel_painted', C, rot=(90, 0, 0), holes=[[(x + .13, y) for x, y in rrect(.06, .012, .006)]] if 0 else (), m=m); b.cyl(.011, .10, (.165, .05, 0), (0, 1, 0), 'steel_bare', n=12, m=m); b.bolt((.165, .0, 0), (0, -1, 0), .015, m=m); b.bolt((.07, .006, 0), (0, 1, 0), .015, m=m)
    b.lathe([(0, 0), (.23, 0), (.25, .03), (.255, .03), (.235, -.004), (0, -.004)][::-1], (0, .12, .024), n=26, mat='steel_painted', col='#4b5155', bev=0) ; b.lathe([(0, 0), (.225, 0)], (0, .12, .034), n=20, mat='oil', bev=0); b.done(parent=r, ground=0); empty('mount_engine', (0, -.12, .88), parent=r); col((.76, .98, .22), (0, .03, 0), r); col((.12, .2, .95), (0, -.36, 0), r); return r
def compressor():
    r = empty('compressor'); b = B('tank'); C = '#a24a2f' if 0 else '#4f6f86'; L = .86; R_ = .185; zc = .33
    pr = [(0, -L / 2)] + [(R_ * math.sin(a), -L / 2 + .09 - .09 * math.cos(a)) for a in [PI / 2 * i / 6 for i in range(1, 7)]]; b.lathe(pr + [(x, -z) for x, z in pr[::-1]], (0, 0, zc), (1, 0, 0), 32, 'steel_painted', C, 0); [b.torus(R_, .0035, (x, 0, zc), (1, 0, 0), 'steel_painted', C, n=32, k=5) for x in (-L / 2 + .095, L / 2 - .095, 0)]
    for s_ in (-1, 1): b.poly([(-.12, 0), (.12, 0), (.16, .10), (-.16, .10)], .005, (s_ * .3, 0, .12), 'steel_painted', C, bev=.001, rot=(90, 0, 90)); [b.lathe([(.02, -.018), (.07, -.018), (.075, -.01), (.075, .01), (.07, .018), (.02, .018), (.02, -.018)], (-.3, y, .075), (0, 1, 0), 20, 'rubber') if s_ < 0 else b.cyl(.024, .12, (.3, y * .8, .06), n=14, mat='rubber') for y in (-.15, .15)]
    zp = zc + R_ + .012; b.box((.72, .26, .012), (0, 0, zp), 'steel_painted', C, bev=.002)
    b.box((.15, .16, .15), (.2, 0, zp + .08), 'cast_iron', '#5f666a', bev=.014, seg=2); [b.box((.145, .15 + .02, .006), (.2, 0, zp + .17 + i * .016), 'cast_iron', '#5f666a', bev=.001) for i in range(7)]; b.box((.10, .11, .12), (.2, 0, zp + .22), 'cast_iron', '#5f666a', bev=.006); b.box((.15, .17, .035), (.2, 0, zp + .30), 'cast_iron', '#5f666a', bev=.006, seg=2); [b.bolt((.2 + a * .055, c * .065, zp + .318), size=.012) for a in (-1, 1) for c in (-1, 1)]; b.cyl(.045, .05, (.2, .11, zp + .30), (0, 1, 0), 'steel_painted', '#2c2f31', n=18)
    b.lathe([(0, -.11), (.062, -.11), (.07, -.10), (.07, .10), (.06, .115), (0, .115)], (-.2, 0, zp + .085), (0, 1, 0), 24, 'cast_iron', '#5f666a'); [b.box((.003, .19, .008), (-.2 + .072 * math.cos(a), 0, zp + .085 + .072 * math.sin(a)), 'cast_iron', '#5f666a', bev=0, rot=(0, 90 - math.degrees(a), 0)) for a in [TAU * i / 18 for i in range(18)]]; b.box((.08, .08, .05), (-.2, .02, zp + .175), 'plastic', '#2c2f31', bev=.006)
    yy = -.15   # flywheel, motor pulley, belt under a wire guard
    b.lathe([(.02, -.012), (.12, -.012), (.125, -.006), (.115, 0), (.125, .006), (.12, .012), (.02, .012), (.02, -.012)], (.2, yy, zp + .10), (0, 1, 0), 28, 'cast_iron', '#5f666a'); b.lathe([(0, -.012), (.045, -.012), (.05, -.006), (.042, 0), (.05, .006), (.045, .012), (0, .012)], (-.2, yy, zp + .085), (0, 1, 0), 20, 'steel_dark')
    b.tube([(.2 + .12 * math.cos(a), yy, zp + .10 + .12 * math.sin(a)) for a in [PI / 2 - PI * i / 12 for i in range(13)]] + [(-.2 - .046 * math.sin(a), yy, zp + .085 - .046 * math.cos(a)) for a in [PI * i / 8 for i in range(9)]], .006, 'rubber', closed=True, n=5)
    gp = [(.2 + .15 * math.cos(a), zp + .10 + .15 * math.sin(a)) for a in [PI / 2 - PI * i / 10 for i in range(11)]] + [(-.2 - .08 * math.sin(a), zp + .085 - .08 * math.cos(a)) for a in [PI * i / 8 for i in range(9)]]
    for y in (yy - .03, yy + .028): b.tube([(x, y, z) for x, z in gp], .003, 'steel_painted', '#c08a2e', closed=True, n=5)
    [b.tube([(-.26 + i * .03, yy - .03, zp + (.02 if i > 2 else .04)), (-.26 + i * .03, yy - .03, zp + .16 + max(0, i * .03 - .1) * .22)], .0016, 'steel_painted', '#c08a2e', n=4) for i in range(19)]
    b.tube(fillet([(.12, .05, zp + .30), (.05, .05, zp + .32), (.05, .05, zp + .02), (.03, .10, zp - .06)], .03), .007, 'steel_bare', '#c98f6a', n=8); b.box((.09, .07, .09), (-.02, .06, zp + .05), 'plastic', '#2c2f31', bev=.006); b.cyl(.012, .03, (-.02, .06, zp + .105), mat='plastic', col='#b5402f', n=12); gauge(b, (-.02, .098, zp + .02 + .02), 0, None, 'gauge_air', r=.028); b.tube([(.05, .12, zc + .16), (.05, .20, zc + .17)], .009, 'steel_bare', '#c9a35a', n=8); b.box((.03, .03, .02), (.05, .21, zc + .17), 'steel_bare', '#c9a35a', bev=.002); gauge(b, (.12, .172, zc + .13), 0, None, 'gauge_small', r=.02)
    b.pr('plate_comp', w=.20, at=(-.22, .187, zc), rot=(0, 0, 0)); b.pr('sign_hot', w=.13, at=(.27, .178, zc + .06), rot=(-18, 0, 0)); b.tube(fillet([(-.42, 0, zc + .14), (-.55, 0, zc + .30), (-.55, 0, zp + .22)], .05), .013, 'steel_painted', C, n=8); b.tube([(-.55, -.14, zp + .22), (-.55, .14, zp + .22)], .013, 'steel_painted', C, n=8); [b.cyl(.017, .09, (-.55, s_ * .1, zp + .22), (0, 1, 0), 'rubber', n=10) for s_ in (-1, 1)]
    b.done(parent=r, ground=0); col((1.0, .42, .85), (-.05, 0, 0), r); return r
def hose_reel():
    r = empty('hose_reel'); b = B('reel'); C = GREEN; b.box((.20, .008, .30), (0, .004, 0), 'steel_painted', C, bev=.002); [b.bolt((s_ * .08, .008, z), (0, 1, 0), .012, 'steel_rust') for s_ in (-1, 1) for z in (-.12, .12)]; b.box((.05, .1, .05), (0, .055, 0), 'steel_painted', C, bev=.004)
    for y in (.10, .20): b.lathe([(.03, -.002), (.20, -.002), (.206, .002), (.20, .005), (.03, .002), (.03, -.002)], (0, y, 0), (0, 1, 0), 30, 'steel_painted', C)
    b.cyl(.05, .1, (0, .15, 0), (0, 1, 0), 'steel_dark', n=20); q = random.Random(2)
    for k, R_ in enumerate((.075, .096, .117, .138, .158)): [b.torus(R_ + q.uniform(-.002, .002), .0098, (0, .111 + i * .0197, 0), (0, 1, 0), 'rubber', '#c06a3a' if 0 else '#7a3a30', n=28, k=6) for i in range(5 if k < 4 else 3)]
    b.tube(fillet([(.158, .13, -.02), (.165, .13, -.35), (.15, .11, -.75), (.10, .10, -.62), (.06, .07, -.30)], .08, 5), .0095, 'rubber', '#7a3a30', n=8); b.box((.03, .05, .06), (.05, .05, -.27), 'steel_bare', bev=.003); b.tube([(.05, .045, -.27), (.045, .045, -.18), (.03, .05, -.05)], .006, 'steel_bare', '#c9a35a', n=7); b.done(parent=r, dist=.2); return r
def oil_drum():
    r = empty('oil_drum'); b = B('drum'); C = '#1f4147'; H = .88; R_ = .29
    pr = [(0, .012), (R_ - .012, .012), (R_, 0), (R_ + .004, .01), (R_, .02)]
    for z in (.30, .58): pr += [(R_, z - .03), (R_ + .012, z), (R_, z + .03)]
    pr += [(R_, H - .02), (R_ + .004, H - .01), (R_, H), (R_ - .012, H - .012), (0, H - .012)]; b.lathe(pr, n=40, mat='steel_painted', col=C, bev=.002); wrap(b, 'label_oil_drum', R_ + .001, .26, .44, .42, M.Identity(4)); b.cyl(.03, .012, (.18, .05, H - .006), mat='steel_bare', n=14); b.cyl(.016, .012, (-.2, -.03, H - .006), mat='steel_bare', n=10)
    m = T(-.02, .17, H - .012); b.cyl(.032, .03, (0, 0, .015), mat='cast_iron', col='#a8432f', n=16, m=m); b.cyl(.022, .30, (0, 0, .16), mat='steel_painted', col='#a8432f', n=16, m=m); b.cyl(.028, .02, (0, 0, .31), mat='cast_iron', col='#a8432f', n=16, m=m); b.cyl(.008, .16, (0, 0, .38), mat='steel_bare', n=10, m=m); b.tube(fillet([(-.055, 0, .47), (.055, 0, .47)], .01), .011, 'steel_painted', '#a8432f', n=10, m=m); b.tube(fillet([(0, .02, .25), (0, .15, .27), (0, .19, .20)], .05), .012, 'steel_bare', n=10, m=m)
    b.lathe([(0, 0), (.07, 0), (.075, .004), (.075, .10), (.07, .10), (.07, .006), (0, .006)], (.15, -.12, H - .012), n=20, mat='steel_galv', bev=.0008); b.lathe([(0, .05), (.069, .05)], (.15, -.12, H - .012), n=16, mat='oil', bev=0); b.done(parent=r, ground=0); col((.58, .58, .9), parent=r); return r
def drain_pan():
    r = empty('drain_pan'); b = B('pan'); b.lathe([(0, 0), (.19, 0), (.215, .02), (.225, .13), (.236, .135), (.236, .142), (.219, .142), (.208, .024), (.185, .008), (0, .008)], n=32, mat='plastic', col='#26282a', bev=.0015); b.lathe([(0, .045), (.2105, .045)], n=26, mat='oil', bev=0); b.box((.09, .05, .012), (0, .245, .136), 'plastic', '#26282a', bev=.004); driver(b, .16, T(.05, -.02, .05) @ R(80, 0, 40)) if 0 else None; b.done(parent=r, ground=0); col((.44, .44, .14), parent=r); return r
def bin_():
    r = empty('bin'); b = B('bin'); R_, H = .235, .66; pr = [(0, .02), (R_ * .84, .02), (R_ * .85, 0), (R_ * .87, .03)]
    n = 40; vs = []; rows = [(0, 0), (.02, .02), (.20, .2), (.22, .0), (.42, .4), (.44, .4), (.64, .6), (.66, .66)]
    b.lathe([(R_ * .85, 0), (R_ * .86, .03), (R_ * .92, .30), (R_ * .945, .32), (R_ * .925, .34), (R_ * .99, H - .02), (R_ * 1.03, H - .01), (R_ * 1.03, H), (R_ * .98, H), (R_ * .90, .3), (R_ * .84, .03), (0, .03)], n=32, mat='steel_galv', bev=.0015); [b.box((.012, .006, .5), (R_ * .955 * math.cos(a), R_ * .955 * math.sin(a), .33), 'steel_galv', bev=.002, rot=(0, 3.2, math.degrees(a))) for a in [TAU * i / 20 for i in range(20)]]
    for s_ in (-1, 1): b.tube(fillet([(s_ * R_ * .97, -.05, .54), (s_ * (R_ + .03), -.05, .53), (s_ * (R_ + .03), .05, .53), (s_ * R_ * .97, .05, .54)], .015), .005, 'steel_bare', n=6)
    q = random.Random(4); rag(b, (.03, .02, H - .12), .34, '#7a6a5a', 3, h=.13); rag(b, (-.08, -.05, H - .09), .24, '#8d3f38', 5, h=.1); b.pr('newspaper', w=.24, at=(-.05, .09, H - .03), rot=(60, 12, 210), bend=.05, nu=6, nv=8); can(b, (.11, -.08, H - .1), .04, .13, 'label_oil', m=T(0, 0, 0)); carton(b, .13, .10, .08, (.09, .09, H - .1), 30, None); b.done(parent=r, ground=0); col((.5, .5, .68), parent=r); return r
def broom():
    r = empty('broom'); b = B('broom'); m = R(7, 0, 0); b.cyl(.0125, 1.32, (0, 0, .13), mat='wood_ply', col='#c9ac7e', n=10, base=True, m=m); b.box((.40, .055, .04), (0, 0, .125), 'wood_ply', '#a8875a', bev=.008, seg=2, m=m); q = random.Random(1)
    for i in range(30):
        for j in range(3): x = -.185 + i * .0128; b.box((.011, .013, .10), (x, (j - 1) * .016, .058), 'fabric', '#4a3c2c' if q.random() < .7 else '#5d4c38', bev=0, taper=(.75, .7), m=m @ T(0, 0, 0) @ R(q.uniform(-4, 4), q.uniform(-4, 4), 0))
    b.done(parent=r, ground=0, rays=10); return r
def bucket():
    r = empty('bucket'); b = B('bucket'); b.lathe([(0, .012), (.10, .012), (.102, 0), (.108, 0), (.108, .01), (.145, .262), (.151, .266), (.151, .275), (.142, .275), (.104, .02), (0, .02)], n=30, mat='steel_galv', bev=.001); b.lathe([(0, .16), (.127, .16)], n=24, mat='oil', bev=0); b.tube([(.148 * math.cos(t), .02 + .10 * math.sin(t), .245 - .05 * math.sin(t)) for t in [PI * i / 14 for i in range(15)]], .003, 'steel_bare', n=5); [b.box((.02, .02, .03), (s_ * .146, .01, .245), 'steel_galv', bev=.002) for s_ in (-1, 1)]
    rag(b, (.07, .0, .268), .22, '#8f8a7c', 9, h=.02); b.done(parent=r, ground=0); col((.3, .3, .28), parent=r); return r
def tire():
    """135/80 R13 lying flat; origin at its middle on the floor"""
    r = empty('tire'); b = B('tire'); R_, r0, w = .273, .165, .135; pr = [(r0 + .004, -.045), (r0, -.05), (r0 + .012, -.058), (r0 + .045, -.0665), (R_ - .035, -.064), (R_ - .012, -.052), (R_ - .008, -.045), (R_ - .008, .045), (R_ - .012, .052), (R_ - .035, .064), (r0 + .045, .0665), (r0 + .012, .058), (r0, .05), (r0 + .004, .045), (R_ - .03, .04), (R_ - .02, 0), (R_ - .03, -.04), (r0 + .004, -.045)]
    b.lathe(pr, (0, 0, w / 2), n=44, mat='rubber', bev=0); [b.torus(rr, .0016, (0, 0, w / 2 + s_ * z), n=44, k=4) for s_ in (-1, 1) for rr, z in ((r0 + .03, .064), (R_ - .04, .0645))]; n = 38
    for i in range(n):
        for j, (z, wd) in enumerate(((-.041, .020), (-.0135, .022), (.0135, .022), (.041, .020))): a = TAU * (i + (j % 2) * .5) / n; k = T(0, 0, w / 2) @ R(0, 0, math.degrees(a)); b.box((.0085, TAU * R_ / n * .74, wd), (R_ - .0042, 0, z), 'rubber', bev=.0012, m=k @ R((-14, 14, -14, 14)[j] if 0 else 0, 0, 0))
    b.done(parent=r, ground=0, rays=12); return r
def rim():
    """13 inch steel wheel; origin at the middle, face +Z"""
    r = empty('rim'); b = B('rim'); b.lathe([(.120, -.056), (.155, -.056), (.172, -.052), (.176, -.056), (.180, -.05), (.176, -.044), (.165, -.044), (.158, -.02), (.140, .0), (.150, .03), (.165, .044), (.176, .044), (.180, .05), (.176, .056), (.170, .052), (.155, .046), (.146, .03), (.134, .0), (.13, -.02), (.120, -.056)], n=40, mat='steel_painted', col='#a7aaa8', bev=0)
    hs = [[(.105 * math.cos(a + t) , .105 * math.sin(a + t)) for t in (-.16, .16)] + [(.123 * math.cos(a + t), .123 * math.sin(a + t)) for t in (.12, -.12)] for a in [TAU * i / 8 for i in range(8)]]; b.poly(circle(.138, 40), .0035, (0, 0, .004), 'steel_painted', '#a7aaa8', holes=hs + [circle(.027, 18)] + [[(x + .049 * math.cos(a), y + .049 * math.sin(a)) for x, y in circle(.0065, 8)] for a in (.78, 2.35, 3.93, 5.5)], bev=0)
    b.lathe([(.027, .004), (.075, .006), (.085, .022), (.095, .022), (.102, .006), (.104, .004)], n=36, mat='steel_painted', col='#a7aaa8', bev=0); b.done(parent=r); return r
def stool():
    r = empty('stool'); b = B('stool'); b.lathe([(0, .0), (.155, 0), (.165, .012), (.165, .04), (.15, .055), (0, .06)], (0, 0, .43), n=28, mat='vinyl', col='#4a2f28', bev=.004); b.lathe([(0, -.01), (.16, -.01), (.166, 0), (.166, .012)], (0, 0, .43), n=28, mat='chrome', bev=0)
    for i in range(4): a = PI / 4 + i * PI / 2; b.tube([(.10 * math.cos(a), .10 * math.sin(a), .425), (.185 * math.cos(a), .185 * math.sin(a), .012)], .011, 'steel_painted', '#4b5155', n=9, wear=.1); b.cyl(.015, .022, (.186 * math.cos(a), .186 * math.sin(a), .011), mat='rubber', n=10)
    b.torus(.163, .007, (0, 0, .15), n=28, k=6, mat='steel_painted', col='#4b5155'); b.done(parent=r, ground=0); col((.33, .33, .48), parent=r); return r
def fire_extinguisher():
    r = empty('fire_extinguisher'); b = B('ext'); y = .085; b.box((.09, .006, .16), (0, .003, .1), 'steel_painted', '#6b7376', bev=.001); b.lathe([(0, -.24), (.055, -.24), (.072, -.225), (.075, -.2), (.075, .12), (.062, .155), (.03, .175), (.022, .18), (.022, .20), (0, .20)], (0, y, 0), n=28, mat='steel_painted', col='#b03a2c', bev=.002); b.torus(.0765, .003, (0, y, .06), n=26, k=5, mat='steel_bare')
    wrap(b, 'ext_label', .0752, .17, -.05, .62, T(0, y, 0)); b.box((.03, .04, .035), (0, y, .215), 'steel_bare', bev=.004); b.box((.02, .12, .008), (0, y + .03, .245), 'steel_painted', '#2c2f31', bev=.002, rot=(12, 0, 0)); b.box((.02, .11, .008), (0, y + .03, .225), 'steel_painted', '#2c2f31', bev=.002, rot=(-6, 0, 0)); b.tube(fillet([(.015, y, .212), (.075, y, .20), (.09, y + .01, -.02), (.082, y + .01, -.10)], .04), .009, 'rubber', n=8); b.lathe([(.008, 0), (.017, -.09), (.014, -.09)][::-1], (.082, y + .01, -.09), n=12, mat='plastic', col='#26282a', bev=0); b.torus(.011, .0015, (-.026, y, .23), (1, 0, 0), 'steel_bare', n=12, k=4); gauge(b, (0, y + .022, .205), 0, None, 'gauge_small', r=.013); b.done(parent=r, dist=.15); return r
def first_aid():
    r = empty('first_aid'); b = B('box'); b.box((.30, .11, .24), (0, .055, 0), 'steel_painted', '#dcd8ca', bev=.006, seg=2); b.box((.302, .002, .003), (0, .082, 0), 'rubber', '#3a3a3a', bev=0) if 0 else b.box((.303, .003, .243), (0, .078, 0), 'rubber', '#4a4a48', bev=0); b.pr('first_aid', w=.12, at=(0, .1108, .0)); b.box((.04, .008, .025), (0, .113, .10), 'steel_bare', bev=.002); [b.cyl(.005, .04, (-.151, .08, z), mat='steel_bare', n=8) for z in (-.07, .07)]; b.done(parent=r, dist=.1); return r
def clock_():
    r = empty('clock'); b = B('clock'); b.lathe([(0, 0), (.155, 0), (.165, .01), (.165, .035), (.155, .045), (.146, .045), (.144, .03), (0, .03)], (0, 0, 0), (0, 1, 0), 40, 'steel_painted', '#3c4346', .002); b.pr('clock', w=.292, at=(0, .0305, 0)); b.done(parent=r)
    for n, L, w, y in (('clock_hour', .075, .009, .034), ('clock_minute', .115, .006, .037)): h = B(n); h.box((w, .0012, L + .02), (0, 0, L / 2 - .01), 'paper', '#1b1b1b', bev=0); h.cyl(.007, .003, (0, 0, 0), (0, 1, 0), 'paper', '#1b1b1b', n=12, bev=0); h.done((0, y, 0), parent=r, name=n, ao=False)
    return r
def bench_lamp():
    """enamel shade on a wall arm; hangs over the bench. Origin on the wall, bulb at (0, .52, -.13)"""
    r = empty('bench_lamp_prop'); b = B('lamp'); C = '#3f6153'; b.cyl(.045, .015, (0, .008, .12), (0, 1, 0), 'steel_painted', C, n=20); b.tube(fillet([(0, .01, .12), (0, .30, .20), (0, .52, .16), (0, .52, .02)], .10, 7), .0095, 'steel_painted', C, n=10); b.cyl(.024, .06, (0, .52, .0), mat='steel_painted', col=C, n=18); b.lathe([(.024, .005), (.05, -.004), (.12, -.055), (.165, -.10), (.168, -.112), (.172, -.112), (.170, -.098), (.125, -.048), (.052, .004), (.026, .014)], (0, .52, -.03), n=36, mat='steel_painted', col=C, bev=0); b.lathe([(.022, .0), (.05, -.008), (.118, -.058), (.163, -.105)], (0, .52, -.0305), n=36, mat='steel_painted', col='#ece8da', bev=0)
    b.cyl(.016, .035, (0, .52, -.045), mat='plastic', col='#2a2a2a', n=12); b.done(parent=r, dist=.15); l = B('light_bulb'); l.ball(.03, (0, 0, 0), 'lamp_bulb', n=16, sq=1.15); l.done((0, .52, -.09), parent=r, name='light_bench_bulb', ao=False); return r
def batten():
    """twin 1.5 m fluorescent on chains. Origin at the bottom of the tubes; hangs from 0.45 above"""
    r = empty('batten'); b = B('body'); L = 1.52; b.poly([(-.05, .03), (.05, .03), (.045, .085), (-.045, .085)], L, (0, 0, 0), 'steel_painted', '#dcdacd', rot=(90, 0, 90), bev=.004); [b.poly([(s_ * .05, .03), (s_ * .135, .055), (s_ * .137, .052), (s_ * .05, .026)][::1 if s_ > 0 else -1], L - .02, (0, 0, 0), 'steel_painted', '#dcdacd', rot=(90, 0, 90), bev=0) for s_ in (-1, 1)]
    for s_ in (-1, 1): [b.box((.018, .028, .05), (s_ * (L / 2 - .012), y, .012), 'plastic', '#e8e4d6', bev=.004) for y in (-.034, .034)]; lk = B('l'); lk.torus(.011, .0022, n=8, k=4, mat='steel_bare', m=S(1, 1.5, 1)); [b.add(lk, T(s_ * .55, 0, .095 + i * .0275) @ R(90, 0, 90 * (i % 2))) for i in range(14)]
    b.done(parent=r, dist=.15, rays=12)
    for i, y in enumerate((-.034, .034)): t = B(f'light_tube_{i + 1}'); t.cyl(.013, L - .04, (0, 0, 0), (1, 0, 0), 'lamp_tube', n=12, bev=0); [t.cyl(.0135, .018, (s_ * (L / 2 - .03), 0, 0), (1, 0, 0), 'steel_bare', n=12, bev=0) for s_ in (-1, 1)]; t.done((0, y, .013), parent=r, name=f'light_tube_{i + 1}', ao=False)
    return r
def inspection_lamp():
    """hangs from a hook by its cage; origin at the hook"""
    r = empty('inspection_lamp'); b = B('lamp'); m = T(0, 0, -.25); b.tube([(0, 0, .0), (.012, 0, -.012), (.012, 0, -.03), (0, 0, -.045)], .0025, 'steel_bare', n=6); [b.tube([(.0, 0, -.045), (.035 * math.cos(a), .035 * math.sin(a), -.07), (.036 * math.cos(a), .036 * math.sin(a), -.17), (.022 * math.cos(a), .022 * math.sin(a), -.195)], .0018, 'steel_bare', n=5) for a in [TAU * i / 6 for i in range(6)]]; [b.torus(.036, .0018, (0, 0, z), n=16, k=4, mat='steel_bare') for z in (-.09, -.13, -.165)]
    b.lathe([(0, -.13), (.014, -.13), (.017, -.12), (.013, -.03), (.021, .0), (.021, .012), (0, .012)], (0, 0, -.2), n=14, mat='rubber', bev=.002); b.tube(fillet([(0, 0, -.33), (.0, .01, -.55), (.10, .05, -.95), (.16, .06, -.4), (.05, .02, -.15), (.02, .0, .0)], .12, 5), .0042, 'rubber', '#c79a3a', n=6); l = B('bulb'); l.ball(.019, (0, 0, -.125), 'lamp_dead', n=12, sq=1.5); b.done(parent=r, ao=False); l.done(parent=r, name='light_inspection_bulb', ao=False); return r
def extension_reel():
    r = empty('extension_reel'); b = B('reel'); [b.lathe([(.03, -.003), (.13, -.003), (.135, 0), (.13, .003), (.03, .003), (.03, -.003)], (0, y, .16), (0, 1, 0), 26, 'plastic', '#c06a2c' if 0 else '#c79a3a') for y in (-.05, .05)]; b.cyl(.05, .1, (0, 0, .16), (0, 1, 0), 'plastic', '#2c2f31', n=20); q = random.Random(3)
    for k, R_ in enumerate((.058, .070, .082, .094, .106)): [b.torus(R_, .0055, (q.uniform(-.001, .001), -.04 + i * .0113, .16), (0, 1, 0), 'rubber', '#a8552c', n=22, k=5) for i in range(8 if k < 4 else 5)]
    b.tube(fillet([(-.14, -.07, .005), (-.14, .07, .005), (.14, .07, .005), (.14, -.07, .005)], .04), .009, 'steel_bare', closed=True, n=8); [b.tube(fillet([(0, y, .16), (0, y * 1.2, .16), (0, y * 1.2, .33), (0, 0, .345)], .02), .008, 'steel_bare', n=8) for y in (-.065, .065)]; b.tube(fillet([(.10, .0, .11), (.2, .04, .006), (.34, .12, .006), (.42, -.02, .006), (.6, .05, .006), (.62, .22, .006)], .08), .0055, 'rubber', '#a8552c', n=6); b.box((.045, .04, .05), (.63, .24, .021), 'rubber', '#2a2a2a', bev=.008, rot=(0, 0, 20)); b.done(parent=r, ground=0); return r
def welder():
    r = empty('welder_covered'); b = B('cart'); [b.lathe([(.02, -.018), (.09, -.018), (.095, -.01), (.095, .01), (.09, .018), (.02, .018), (.02, -.018)], (s_ * .24, -.18, .095), (1, 0, 0), 22, 'rubber') for s_ in (-1, 1)]; b.cyl(.01, .5, (0, -.18, .095), (1, 0, 0), 'steel_bare', n=8); b.box((.40, .56, .03), (0, 0, .13), 'steel_painted', '#4b5155', bev=.003); [b.cyl(.012, .12, (s_ * .16, .24, .06), mat='steel_painted', col='#4b5155', n=8) for s_ in (-1, 1)]; b.lathe([(0, 0), (.105, 0), (.11, .01), (.11, 1.0), (.09, 1.08), (.04, 1.12), (.03, 1.16), (0, 1.16)], (0, -.30, .145), n=26, mat='steel_painted', col='#3f5a50', bev=0)
    b.tube(fillet([(.12, .28, .16), (.25, .36, .10), (.3, .42, .012), (.1, .5, .012), (-.15, .42, .012), (-.25, .52, .012)], .08), .011, 'rubber', n=8); b.done(parent=r, ground=0)
    def top(x, y):   # box of the machine, bottle behind it
        bx, by = max(-.21, min(.21, x)), max(-.24, min(.30, y)); r2 = math.hypot(x, y + .30)
        if r2 < .11: return .145 + 1.16 - max(0, r2 - .04) * 1.0, x, y, 0.
        over = math.hypot(x - bx, y - by); d2 = r2 - .11
        if over <= 0: return max(.80, 1.2 - d2 * 2.6), x, y, 0.
        return max(.80, 1.2 - max(0, math.hypot(bx, by + .30) - .11) * 2.6), bx, by, over
    c = B('sheet'); f = tarp_drop(top, 1.62, 1.75, 54, 58, z_floor=.02, seed=5, flare=.16, fold=.042, freq=15); c.sheet(f, 72, 78, 'canvas', '#8f8f80', thick=.0025, wear_edge=.6, soft=7, floor=.012); c.done(parent=r, ground=0, rays=12, ao_min=.62); col((.5, .8, .95), (0, 0, 0), r); return r
def bench_grinder():
    """on its own pedestal, bolted to the floor"""
    r = empty('bench_grinder'); b0 = B('pedestal'); C = '#5f7f8c'; H = .86; b0.box((.34, .34, .014), (0, 0, .007), 'steel_painted', C, bev=.003); [b0.bolt((x, y, .014), size=.016, mat='steel_rust') for x in (-.14, .14) for y in (-.14, .14)]; b0.box((.10, .10, H - .02), (0, 0, .014), 'steel_painted', C, bev=.006, base=True); b0.box((.26, .22, .012), (0, 0, H - .006), 'steel_painted', C, bev=.003)
    [b0.poly([(0, 0), (.10, 0), (0, .16)], .006, (0, 0, .014), 'steel_painted', C, bev=.001, rot=(90, 0, a), m=R(0, 0, a) @ T(.05, 0, 0) @ R(0, 0, -a) if 0 else R(0, 0, a) @ T(.05, 0, .014) @ R(90, 0, 0)) if 0 else None for a in (0, 90, 180, 270)]; b0.lathe([(0, 0), (.055, 0), (.06, .09), (.055, .09), (.05, .006), (0, .006)], (.17, .02, H - .16), n=20, mat='steel_galv', bev=.001); b0.box((.08, .02, .02), (.09, .02, H - .10), 'steel_painted', C, bev=.002); b0.done(parent=r, ground=0); col((.36, .34, 1.1), parent=r)
    b = B('grinder'); b.box((.15, .13, .03), (0, 0, .015), 'cast_iron', C, bev=.006); b.box((.09, .08, .08), (0, 0, .06), 'cast_iron', C, bev=.01, seg=2); b.lathe([(0, -.10), (.05, -.10), (.062, -.085), (.062, .085), (.05, .10), (0, .10)], (0, 0, .14), (1, 0, 0), 24, 'cast_iron', C)
    for s_ in (-1, 1): b.cyl(.066, .02, (s_ * .15, 0, .14), (1, 0, 0), 'concrete_out', '#8f9a94' if s_ > 0 else '#b98f7a', n=26, bev=.002); b.cyl(.02, .024, (s_ * .15, 0, .14), (1, 0, 0), 'steel_bare', n=12); b.lathe([(.05, -.016), (.075, -.016), (.075, .016), (.05, .016)], (s_ * .15, 0, .14), (1, 0, 0), 20, 'steel_painted', C, a0=-.6, arc=4.4, bev=0); b.cyl(.012, .11, (s_ * .11, 0, .14), (1, 0, 0), 'steel_bare', n=10); b.box((.04, .035, .006), (s_ * .15, .085, .12), 'steel_bare', bev=.001); b.box((.05, .003, .045), (s_ * .15, .07, .22), 'glass_jar', bev=0, rot=(-25, 0, 0))
    b.box((.03, .01, .02), (0, .066, .035), 'plastic', '#2a2a2a', bev=.003); b.box((.012, .008, .012), (0, .072, .035), 'plastic', '#b5402f', bev=.002); b.done((0, 0, H), parent=r, ground=0, dist=.2); return r
def bench_clutter():
    """Loose things on the bench: origin at its top, middle; same axes as the bench"""
    r = empty('bench_clutter'); b = B('clutter'); can(b, (-1.02, -.18, 0), .05, .11, 'label_coffee', '#6a3a2a'); [driver(b, .19, T(-1.02 + dx, -.18 + dy, .16) @ R(180 + a, c_, 0) @ T(0, 0, -.1), k) for dx, dy, a, c_, k in ((-.02, .01, 5, 8, '#c98a2c'), (.02, -.01, -4, -9, '#b5402f'), (0, .025, -8, 3, '#3b3d40'))]; b.cyl(.004, .17, (-1.0, -.16, .12), (.2, .1, 1), 'wood_painted', '#c79a3a', n=6, bev=0)
    rag(b, (-.62, .05, 0), .26, '#8d3f38', 2, rot=20, h=.04); can(b, (-.80, -.2, 0), .055, .13, 'label_hand', '#d98a3a'); spray(b, (-.68, -.22, 0), '#9a3c32', 'spray_red'); spray(b, (-.60, -.2, 0), '#3a3c3e', 'spray_grey'); b.box((.34, .22, .035), (-.12, .06, .0175), 'steel_galv', bev=.004); b.box((.32, .2, .032), (-.12, .06, .0205), 'oil', bev=0) if 0 else None
    m = T(-.12, .06, .037)   # a carburetor in pieces on a tray
    b.box((.09, .07, .05), (-.06, .02, .025), 'alloy_cast', bev=.008, seg=2, m=m); b.lathe([(.022, 0), (.033, 0), (.034, .035), (.028, .04), (.022, .04), (.022, 0)], (-.06, .02, .05), n=20, mat='alloy_cast', m=m); b.box((.10, .08, .012), (.06, .04, .006), 'alloy_cast', bev=.003, m=m); b.cyl(.012, .03, (.05, -.04, .012), (1, .3, 0), 'steel_bare', '#c9a35a', n=10, m=m); [b.bolt((.02 + i * .022, -.075 + (i % 2) * .014, .004), (.2, 1, .1), .007, washer=False, m=m) for i in range(6)]; [b.torus(.008 + .003 * i, .0012, (-.12 + .02 * i, -.06, .002), n=14, k=4, mat='rubber', m=m) for i in range(3)]
    b.pr('invoice2', w=.15, at=(.32, .10, .0015), rot=(-90, 0, 24), nu=1); spanner(b, .2, T(.28, -.02, .004) @ R(90, 0, 70)); spanner(b, .165, T(.36, .22, .004) @ R(90, 0, 100)); b.box((.09, .055, .055), (.22, -.22, .0275), 'plastic', '#d0a030', bev=.012, seg=2); b.pr('tape_measure', w=.045, at=(.22, -.1915, .03)); carton(b, .16, .12, .09, (.02, -.21, 0), 8, 'carton_pads'); [b.cyl(.0055, .055, (.40 + i * .013, -.05 + (i % 2) * .008, .006), (.15 * i, 1, 0), 'steel_bare', n=8) for i in range(4)]
    b.lathe([(0, 0), (.034, 0), (.038, .004), (.041, .09), (.043, .095), (.039, .095), (.036, .01), (0, .008)], (-.42, -.13, 0), n=22, mat='plastic', col='#d8d3c2', bev=.0015); b.tube([(-.42 + .04, -.13, .075), (-.42 + .072, -.13, .07), (-.42 + .07, -.13, .035), (-.42 + .038, -.13, .025)], .0055, 'plastic', '#d8d3c2', n=8); b.lathe([(0, .07), (.0385, .07)], (-.42, -.13, 0), n=18, mat='oil', bev=0); b.done(parent=r, ground=0, dist=.25); return r
def radio():
    r = empty('radio'); b = B('radio'); W, D, H = .36, .10, .22; C = '#3a3230'; b.box((W, D, H), (0, 0, H / 2 + .006), 'plastic', C, bev=.014, seg=3); b.box((W - .03, .006, .055), (0, D / 2, H - .035), 'chrome', bev=.003); b.pr('radio_dial', w=.22, at=(-.03, D / 2 + .0035, H - .035)); b.cyl(.017, .014, (.145, D / 2 + .008, H - .035), (0, 1, 0), 'chrome', n=20, bev=.002); b.cyl(.010, .012, (-.158, D / 2 + .006, H - .035), (0, 1, 0), 'chrome', n=16, bev=.002)
    for x in (-.09, .09): b.lathe([(.068, 0), (.074, 0), (.074, .005), (.068, .006)], (x, D / 2, .088), (0, 1, 0), 28, 'chrome', bev=.001); b.cyl(.067, .003, (x, D / 2 + .001, .088), (0, 1, 0), 'fabric', '#23201e', n=28, bev=0); [b.box((.128 * math.sqrt(max(.02, 1 - (i / 5.) ** 2)), .003, .0025), (x, D / 2 + .004, .088 + i * .0125), 'plastic', '#55504a', bev=0) for i in range(-4, 5)]
    b.tube(fillet([(-W / 2 + .02, 0, H + .0), (-W / 2 + .02, 0, H + .05), (W / 2 - .02, 0, H + .05), (W / 2 - .02, 0, H)], .02), .007, 'chrome', n=8); b.tube([(W / 2 - .03, -.03, H), (W / 2 + .12, -.05, H + .42)], .0022, 'chrome', n=6); b.ball(.004, (W / 2 + .12, -.05, H + .42), 'chrome', n=8); [b.cyl(.012, .008, (x, y, .004), mat='rubber', n=10) for x in (-.14, .14) for y in (-.03, .03)]; b.done(parent=r, ground=0); col((W, D + .02, H), parent=r); return r
def parts_cart():
    """two-shelf steel trolley; what comes off a car lies on it. Top shelf at 0.85, bottom shelf at 0.30, push bar at +X. One castor was replaced"""
    r = empty('parts_cart'); b = B('cart'); W, D, C = .75, .45, '#4d7391'; q = random.Random(12); ang = [(0, 0), (.028, 0), (.028, .002), (.002, .002), (.002, .028), (0, .028)]
    for sx in (-1, 1):
        for sy in (-1, 1): b.poly(ang, .757, (0, 0, .131), 'steel_painted', C, center=False, bev=.0006, m=T(sx * W / 2, sy * D / 2, 0) @ S(-sx, -sy, 1))
    for z, k in ((.85, 1.), (.30, .7)):
        w = lambda u, v, k=k: min(1., k * (.34 + .34 * math.sin(u * PI) * math.sin(v * PI) + .10 * math.sin(u * 23) * math.sin(v * 17)) + (.35 if min(u, 1 - u, v, 1 - v) < .04 else 0))
        b.sheet(lambda u, v, z=z: V(((u - .5) * (W - .008), (v - .5) * (D - .008), z - .0016 * math.sin(u * PI) * math.sin(v * PI))), 18, 12, 'steel_painted', C, wearf=w); b.sheet(lambda u, v, z=z: V(((.5 - u) * (W - .008), (v - .5) * (D - .008), z - .003)), 4, 3, 'steel_painted', C)
        for s_ in (-1, 1):   # rim with a rolled top edge, turned down below the shelf for stiffness
            b.box((W - .006, .002, .062), (0, s_ * (D / 2 - .003), z + .004), 'steel_painted', C, bev=.0007); b.box((.002, D - .006, .062), (s_ * (W / 2 - .003), 0, z + .004), 'steel_painted', C, bev=.0007)
            b.tube([(-W / 2 + .004, s_ * (D / 2 - .003), z + .036), (W / 2 - .004, s_ * (D / 2 - .003), z + .036)], .0035, 'steel_painted', C, n=8, wear=.8); b.tube([(s_ * (W / 2 - .003), -D / 2 + .004, z + .036), (s_ * (W / 2 - .003), D / 2 - .004, z + .036)], .0035, 'steel_painted', C, n=8, wear=.8)
            for sx in (-1, 1): [b.bolt((sx * (W / 2 - .015), s_ * (D / 2 + .0006), z + dz), (0, s_, 0), .009, 'steel_rust' if q.random() < .4 else 'steel_bare') for dz in (-.014, .016)]
    b.tube(fillet([(W / 2 + .002, -D / 2 + .03, .80), (W / 2 + .075, -D / 2 + .03, .87), (W / 2 + .075, D / 2 - .03, .87), (W / 2 + .002, D / 2 - .03, .80)], .035), .0105, 'steel_bare', n=10, wear=.3); b.tube([(W / 2 + .075, -.11, .87), (W / 2 + .075, .11, .87)], .0145, 'rubber', '#4a4a48', n=12)
    for sy in (-1, 1): b.box((.004, .05, .06), (W / 2 + .001, sy * (D / 2 - .03), .80), 'steel_painted', C, bev=.0008); [b.bolt((W / 2 + .003, sy * (D / 2 - .03) + d, .80 - .018), (1, 0, 0), .008) for d in (-.014, .014)]
    for x, y, a in ((-1, -1, 12), (-1, 1, -28), (1, -1, 74)): castor(b, .05, (x * (W / 2 - .04), y * (D / 2 - .045), .004), a)
    k = T(W / 2 - .04, D / 2 - .045, 0) @ R(0, 0, 140); b.box((.085, .085, .026), (0, 0, .117), 'wood_planks', bev=.002, m=k); o = B('odd'); castor(o, .041, (0, 0, 0), 0); b.add(o, k); b.lathe([(.012, -.0135), (.036, -.0135), (.0415, -.008), (.0415, .008), (.036, .0135), (.012, .0135)], (0, 0, .041), (1, 0, 0), 20, 'plastic', '#a5482f', .001, m=k)   # the replacement: smaller, red, on a wooden packer
    for x, y, s_ in ((-.21, .06, .05), (.12, -.09, .035)): b.lathe([(0, .0006), (s_, .0005)], (x, y, .8495), n=18, mat='oil', bev=0)
    b.done(parent=r, ground=0, rays=16); empty('mount_top', (0, 0, .85), parent=r); empty('mount_bottom', (0, 0, .30), parent=r); col((W, D, .045), (0, 0, .835), parent=r); col((W, D, .045), (0, 0, .285), parent=r); [col((.04, .04, .85), (sx * (W / 2 - .02), sy * (D / 2 - .02), 0), parent=r) for sx in (-1, 1) for sy in (-1, 1)]; return r
ALL = [parts_cart, workbench, pegboard, tool_chest, shelf_unit, shelf_load_a, shelf_load_b, floor_jack, jack_stand, creeper, engine_hoist, engine_stand, compressor, hose_reel, oil_drum, drain_pan, bin_, broom, bucket, tire, rim, stool, fire_extinguisher, first_aid, clock_, bench_lamp, batten, inspection_lamp, extension_reel, welder, bench_grinder, bench_clutter, radio]
