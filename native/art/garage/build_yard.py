"""What the fourth bay is: a roof on the left wall, and the lights over the cars for sale.   blender ... --python build_yard.py
Origin as in plan.py for the roof. The sales lights stand where the town has its places sale_1 to sale_4."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *; from plan import *
AMP, PITCH = .0095, .0762
G = '#39544b'; ZN = '#b9bab4'
def tint(r): g = r.uniform(.86, 1.0); return (g * .99, g, g) if r.random() < .8 else (g * .9, g * .93, g * .9)

# ---- the roof: falls away from the wall, so the rain runs off on the far side
XW, XP = -7.88, -13.3                  # the wall's sheets, the row of posts
Y0, Y1 = -4.25, 3.65                   # front (toward the road) and back
def top(x): return 4.16 + (x - XW) * .112   # under side of the sheets
POSTS = (-3.95, -.3, 3.35)
def side_roof():
    reset(); r = empty('side_roof'); b = B('sheets', 71); q = random.Random(5); a = Y0
    while a < Y1 - .01:   # sheets run down the slope, each one laps over the last
        c = min(Y1, a + .762); a2 = a - (PITCH * .8 if a > Y0 else 0); nu = round((c - a2) / PITCH * 6); k = round((a - Y0) / .762); x1, x0 = XW + .02, XP - .32; clear = k in (3, 7)
        def fn(u, v, a2=a2, c=c, k=k): y = a2 + (c - a2) * u; x = x1 + (x0 - x1) * v; return V((x, y, top(x) + .012 + AMP * math.sin(TAU * y / PITCH) + .0015 * (k % 2)))
        b.sheet(lambda u, v: fn(1 - u, v), nu, 6, 'skylight' if clear else 'steel_sheet', None if clear else tint(q), wearf=None if clear else (lambda u, v: (.5 if u < .02 or u > .98 else .08) + (.4 if v > .96 or v < .03 else 0))); a = c
    b.done(parent=r, rays=10, dist=.3, smooth=60)
    f = B('steel', 72)
    for y in POSTS:   # post with its foot, and the rafter it carries to the wall
        h = top(XP) - .27; f.box((.09, .09, h + .3), (XP, y, h / 2 - .15), 'steel_painted', G, bev=.006, seg=2); f.box((.22, .22, .012), (XP, y, .012), 'steel_painted', G, bev=.002); f.box((.42, .42, .5), (XP, y, -.244), 'concrete_out', '#b9b4a8', bev=.01)
        [f.bolt((XP + sx * .078, y + sy * .078, .018), size=.016) for sx in (-1, 1) for sy in (-1, 1)]
        L = math.hypot(XW - XP, top(XW) - top(XP)); m = T((XW + XP) / 2, y, (top(XW) + top(XP)) / 2 - .125) @ R(0, -math.degrees(math.atan(.112)), 0)
        f.poly(ibeam(.14, .073, .0069, .0047), L + .1, (0, 0, 0), 'steel_painted', G, bev=0, rot=(90, 0, 90), m=m)
        f.box((.012, .16, .24), (XW + .008, y, top(XW) - .13), 'steel_painted', G, bev=.002); [f.bolt((XW - .002, y + sy * .055, top(XW) - .13 + sz * .085), (-1, 0, 0), .016) for sy in (-1, 1) for sz in (-1, 1)]
        for s_ in (-1, 1):   # knee braces along the row of posts
            if Y0 < y + s_ * .7 < Y1: f.tube([(XP, y + s_ * .05, h - .62), (XP, y + s_ * .62, h - .03)], .02, 'steel_painted', G, n=8)
    f.poly(ibeam(.14, .073, .0069, .0047), Y1 - Y0 - .1, (XP, (Y0 + Y1) / 2, top(XP) - .27), 'steel_painted', G, bev=0, rot=(90, 0, 0))
    for i in range(5):   # purlins, across the rafters
        x = XW - .25 + (XP - XW + .1) * i / 4; f.poly(channel(.05, .038, .003), Y1 - Y0 - .04, (x, (Y0 + Y1) / 2, top(x) - .028), 'steel_galv', ZN, bev=0, rot=(90, 0, 0))
    f.done(parent=r, rays=12, dist=.3)
    g = B('gutter', 73); x = XP - .36; z = top(x) - .03
    def gut(u, v): t = PI * (1 + u); return V((x + .058 * math.cos(t), Y0 + (Y1 - Y0) * v, z + .05 * math.sin(t)))
    g.sheet(gut, 10, 8, 'steel_galv', ZN, thick=.0016, wear_edge=.4); [g.box((.004, .03, .11), (x + .06, y, z + .01), 'steel_galv', ZN, bev=.001) for y in (-3.95, -2.1, -.3, 1.5, 3.35)]
    for y in (Y0 + .001, Y1 - .001): g.poly([(.058 * math.cos(PI * (1 + i / 10)), .05 * math.sin(PI * (1 + i / 10))) for i in range(11)], .002, (x, y, z), 'steel_galv', ZN, bev=0, rot=(90, 0, 0))
    g.tube(fillet([(x, 3.35, z - .04), (x, 3.35, z - .16), (XP - .085, 3.35, z - .42), (XP - .085, 3.35, .22), (XP - .24, 3.35, .08)], .08), .034, 'steel_galv', ZN, n=12)
    l = B('flashing', 74); l.poly([(0, 0), (.16, -.018), (.16, -.021), (.003, -.003), (.003, .12), (0, .12)], Y1 - Y0, (XW + .012, (Y0 + Y1) / 2, top(XW) + .05), 'steel_galv', ZN, bev=0, rot=(90, 0, 180)); l.done(parent=r, ao=False); g.done(parent=r, rays=10, dist=.2)
    for y in POSTS: col((.1, .1, 2.9), (XP, y, 0), r)
    L = XW - XP + .4; zc = (top(XW) + top(XP - .36)) / 2; col((L, Y1 - Y0, .05), ((XW + XP - .36) / 2, (Y0 + Y1) / 2, zc), r, (0, -math.degrees(math.atan(.112)), 0), base=False)
    out(r, 'side_roof')

# ---- a string of bulbs over the sales row. x runs along the row, y = 0 is the middle of the cars, the road is at -y
BACK, FRONT = 3.3, -3.5; XS = (-10.6, 0., 10.6)
def sales_lights():
    reset(); r = empty('sales_lights'); p = B('poles', 81); c = B('cable', 82); l = B('light_row_bulbs'); hook = {}
    for x, y in [(x, BACK) for x in XS] + [(x, FRONT) for x in (XS[0], XS[2])]:
        H = 4.5; p.cyl(.038, H + .35, (x, y, -.35), mat='steel_painted', col=G, n=14, bev=.002, base=True); p.ball(.045, (x, y, H + .02), 'steel_painted', G, n=12); p.cyl(.15, .5, (x, y, -.46), mat='concrete_out', col='#b9b4a8', n=16, bev=.01, base=True)
        p.cyl(.05, .09, (x, y, .05), mat='steel_painted', col=G, n=14, bev=.004, base=True); p.torus(.05, .006, (x, y, H - .1), mat='steel_galv', col=ZN, n=14, k=6); hook[(x, y)] = V((x, y, H - .1)); col((.1, .1, H), (x, y, 0), r)
    def line(a, e, sag):
        a, e = hook[a], hook[e]; L = (e - a).length; n = max(8, round(L / .62)); pts = [a.lerp(e, i / n) - V((0, 0, sag * 4 * (i / n) * (1 - i / n))) for i in range(n + 1)]; c.tube(pts, .006, 'rubber', '#3a3a38', n=5)
        for i in range(1, n): q = pts[i]; c.cyl(.016, .05, (q.x, q.y, q.z - .028), mat='rubber', col='#2c2c2a', n=8, bev=0); l.ball(.027, (q.x, q.y, q.z - .078), 'lamp_bulb', n=10, sq=1.2)
    a, m, z = ((x, BACK) for x in XS); s, e = (XS[0], FRONT), (XS[2], FRONT)
    line(a, m, .42); line(m, z, .42); line(s, e, .95); line(s, a, .22); line(e, z, .22); line(s, m, .5); line(m, e, .5)
    p.done(parent=r, rays=8, dist=.2); c.done(parent=r, ao=False); l.done(parent=r, name='light_row_bulbs', ao=False); out(r, 'sales_lights')
total = 0
def out(o, n): global total; total += export(o, f'{OUT}/shell/{n}.glb'); save('shell_' + n)
for f in (side_roof, sales_lights): f()
print('TOTAL', total)
