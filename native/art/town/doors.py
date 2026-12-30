"""What stands at each seller's door and tells you who lives there. Local frame: the threshold at the origin, +z out of the house, x along the wall.
Heights come from what is built already (the boxes in the .glb files), so a thing stands on the porch, on the step or on the grass, wherever it is."""
import glob, json, math, os, random, struct
from works import *
from houses import armchair, boxes, bike
import lots as LO
OLD = []
def built():
    if OLD: return OLD
    for p in glob.glob(os.path.join(ROOT, 'assets', 'town', '*.glb')):
        if os.path.basename(p) in ('lots.glb', 'plants.glb', 'far.glb'): continue
        b = open(p, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]
        for o in json.loads(b[20:20 + n])['nodes']: x = o.get('extras', {}).get('boxes'); OLD.extend((json.loads(x) if isinstance(x, str) else x) if x else [])
    return OLD
def top(x, z, base):
    """The floor at a point: the highest box that is not higher than a porch."""
    y = base
    for b in built():
        if abs(b[0] - x) > 9 or abs(b[2] - z) > 9: continue
        a = math.radians(b[6] if len(b) > 6 else 0); dx, dz = x - b[0], z - b[2]; h = b[1] + b[4] / 2
        if abs(dx * math.cos(a) - dz * math.sin(a)) < b[3] / 2 and abs(dx * math.sin(a) + dz * math.cos(a)) < b[5] / 2 and y < h < base + 1.05: y = h
    return y
# ---------- pieces, all of them on y = 0
def mat_(F, tint='#6B5A42', w=.72, d=.44):
    F.mat('fabric', tint, decay=.35); F.box(-w / 2, 0, -d / 2, w / 2, .018, d / 2, .006); F.mat('rubber'); F.box(-w / 2 - .012, 0, -d / 2 - .012, w / 2 + .012, .008, d / 2 + .012, .003); F.mat('fabric', np.array(srgb(tint)) * .72); F.box(-w * .28, .018, -d * .22, w * .28, .0195, d * .26, 0, 'Y')
def bell(F, x, y=1.12): F.mat('plain', '#2B2D2E'); F.box(x - .024, y - .045, -.01, x + .024, y + .045, .030, .006); F.mat('plain', '#E9E3D2'); F.box(x - .010, y - .010, .030, x + .010, y + .010, .036, .003)
def boot(F, x, z, ry, tint, h=.30):
    with F.at(x, 0, z, ry): F.mat('rubber' if tint is None else 'plain', (1.2, 1.2, 1.2) if tint is None else tint, decay=.1); F.box(-.042, .012, -.06, .042, .085, .20, .034); F.lathe([(.046, .05), (.050, h * .6), (.060, h), (.052, h), (.045, h * .6), (.0001, h * .55)], 12, x=0, z=-.02); F.mat('rubber', (.6, .6, .6)); F.box(-.044, 0, -.065, .044, .016, .205, .006)
def boots(F, x, z, ry=0, tint=None, h=.30): boot(F, x - .06, z, ry - 6, tint, h); boot(F, x + .07, z + .02, ry + 9, tint, h)
def news(F, x, z, ry, y=.02): 
    with F.at(x, y + .035, z, ry, 0, 90): F.mat('card', (1.25, 1.22, 1.12)); F.cyl(.034, -.17, .17, 12); F.mat('plain', '#A5342B'); F.cyl(.0355, -.02, .02, 12)
def umbrella_(F, x, z, tint, lean=11):
    with F.at(x, 0, z, 0, -lean): F.mat('steel', (.5, .5, .5)); F.cyl(.006, 0, .10, 6); F.mat('fabric', tint); F.lathe([(.008, .06), (.030, .30), (.036, .52), (.018, .60), (.012, .62)], 9); F.mat('wood_new', (.55, .38, .26)); F.tube([(0, .60, 0), (0, .80, 0), (.03, .86, 0), (.075, .84, 0), (.085, .80, 0)], .011, 7)
def bottles(F, x, z, n=3):
    F.mat('steel', (.8, .8, .8)); [F.box(x + a, .0 + h, z + b, x + a + .30 - .29 * (a > 0 and 0), h + .008, z + b + .006, 0) for h in (.01, .11) for a, b in ((0, 0), (0, .20))]
    for i in range(n): F.mat('plain', '#E9E8E2' if i else '#C9D2CC'); F.lathe([(.034, .01), (.036, .15), (.018, .20), (.018, .235), (.0001, .236)], 12, x=x + .05 + i * .10, z=z + .1); F.mat('zinc', (.9, .85, .5)); F.cyl(.0195, .228, .240, 10, x + .05 + i * .10, z + .1)
def case(F, x, z, ry, tint, w=.62, h=.42, d=.17):
    with F.at(x, 0, z, ry, -6): F.mat('fabric', tint, decay=.15); F.box(-w / 2, .02, -d / 2, w / 2, h, d / 2, .025); F.mat('steel', (.8, .78, .7)); [F.box(q - .03, h - .035, d / 2 - .002, q + .03, h - .005, d / 2 + .008, .003) for q in (-w * .3, w * .3)]; F.mat('wood_new', (.45, .3, .2)); F.tube([(-.07, h, 0), (-.06, h + .045, 0), (.06, h + .045, 0), (.07, h, 0)], .009, 6); F.box(-w / 2 - .003, h * .6, -d / 2 - .003, w / 2 + .003, h * .6 + .012, d / 2 + .003, .002)
def carpet_roll(F, x, z, tint, L=1.7):
    with F.at(x, 0, z, 0, -7): F.mat('fabric', tint, decay=.1); F.cyl(.11, .0, L, 18); F.mat('fabric', '#C9BC9E'); F.lathe([(.108, L), (.085, L + .002), (.06, L - .004), (.03, L + .002), (.0001, L)], 16); F.mat('rope'); [F.cyl(.113, h, h + .02, 14) for h in (.4, 1.25)]
def floor_lamp(F, x, z, tint='#C9A95E'): F.mat('steel', '#3A342C'); F.lathe([(.14, 0), (.13, .02), (.02, .035), (.012, .06), (.012, 1.36), (.0001, 1.37)], 14, x=x, z=z); F.mat('fabric', tint); F.lathe([(.19, 1.26), (.11, 1.52)], 16, x=x, z=z); F.lathe([(.108, 1.52), (.188, 1.26)], 16, x=x, z=z)
def ball(F, x, z, R=.105, tint='#C2453B'): F.mat('plain', tint); F.lathe([(max(.0001, R * math.sin(a)), R - R * math.cos(a)) for a in np.linspace(0, math.pi, 11)], 16, x=x, z=z); F.mat('plain', '#EDE6D3'); F.cyl(R * 1.004, R - .012, R + .012, 16, x, z)
def scooter(F, x, z, ry, tint='#3E7A8C'):
    with F.at(x, 0, z, ry, 0, 9): F.mat('plain', tint, decay=.2); F.box(-.30, .085, -.05, .22, .105, .05, .01); F.tube([(.22, .10, 0), (.30, .16, 0), (.24, .72, 0)], .014, 7); F.tube([(.24, .72, -.17), (.24, .74, 0), (.24, .72, .17)], .012, 7); [tire(F, q, .075, 0, .075, .035, chain=False) for q in (-.33, .31)]
def can_(F, x, z, tint='#5E7A5A'): F.mat('zinc' if tint is None else 'plain', (.8, .82, .82) if tint is None else tint, decay=.3); F.lathe([(.10, 0), (.095, .22), (.085, .235), (.0001, .23)], 14, x=x, z=z); F.tube([(x + .09, .05, z), (x + .22, .22, z), (x + .27, .27, z)], .014, 7); F.lathe([(.035, 0), (.03, .02), (.0001, .021)], 10, x=x + .285, z=z) if False else None; F.tube([(x - .09, .2, z), (x - .15, .24, z), (x - .15, .1, z), (x - .095, .05, z)], .008, 6)
def stack_books(F, x, z, r, n=7):
    y = 0
    for i in range(n):
        h, w = r.uniform(.025, .05), r.uniform(.2, .26); t = r.choice(('#6B2F2A', '#2F4A5E', '#4E5B3A', '#8C6A3A', '#3A3438'))
        with F.at(x, y, z, r.uniform(-14, 14)): F.mat('plain', t, decay=.1); F.box(-w / 2, 0, -w * .36, w / 2, .004, w * .36, .001); F.box(-w / 2, h - .004, -w * .36, w / 2, h, w * .36, .001); F.box(-w / 2, 0, -w * .36, -w / 2 + .005, h, w * .36, .001); F.mat('card', (1.3, 1.25, 1.1)); F.box(-w / 2 + .004, .004, -w * .35, w / 2 - .006, h - .004, w * .35, 0)
        y += h
def picture(F, x, z, tint, w=.5, h=.4):
    with F.at(x, 0, z, 0, -12): F.mat('wood_new', (.75, .55, .3)); [F.box(*q, .006) for q in ((-w / 2, 0, -.012, w / 2, .04, .012), (-w / 2, h - .04, -.012, w / 2, h, .012), (-w / 2, .04, -.012, -w / 2 + .04, h - .04, .012), (w / 2 - .04, .04, -.012, w / 2, h - .04, .012))]; F.mat('plain', '#8FA9B8'); F.box(-w / 2 + .04, h * .45, -.006, w / 2 - .04, h - .04, .002, 0, 'Z'); F.mat('plain', tint); F.box(-w / 2 + .04, .04, -.006, w / 2 - .04, h * .45, .002, 0, 'Z')
def guitar_case(F, x, z):
    with F.at(x, 0, z, 0, -8): F.mat('rubber', (1.1, 1.05, 1)); V = [(-.19, .1), (-.15, .02), (.15, .02), (.19, .1), (.19, .30), (.13, .42), (.15, .56), (.10, .68), (.05, .74), (.06, 1.05), (-.06, 1.05), (-.05, .74), (-.10, .68), (-.15, .56), (-.13, .42), (-.19, .30)]; F.extrude(V, -.06, .06, .02); F.mat('steel', (.8, .78, .7)); [F.box(s * .19 - .012, h, .045, s * .19 + .012, h + .04, .066, .003) for s in (-1, 1) for h in (.2,)]
def radio(F, x, z, ry=0):
    with F.at(x, 0, z, ry): F.mat('wood_new', (.62, .42, .28)); F.box(-.19, 0, -.09, .19, .25, .09, .02); F.mat('fabric', '#B8A67E'); F.box(-.16, .03, .088, .06, .22, .094, .002, 'Z'); F.mat('plain', '#E9E0C6'); F.box(.08, .13, .088, .17, .22, .094, .002, 'Z'); F.mat('plain', '#2B241C'); [F.lathe([(.016, 0), (.014, .015), (.0001, .016)], 10) if False else F.box(q - .013, .055, .09, q + .013, .081, .106, .004) for q in (.10, .15)]
def toolbox(F, x, z, ry, tint='#A5342B'):
    with F.at(x, 0, z, ry): F.mat('plain', tint, decay=.3); F.box(-.24, 0, -.11, .24, .16, .11, .008); F.extrude([(-.112, .16), (.112, .16), (.06, .23), (-.06, .23)], -.24, .24, .006) if False else F.box(-.24, .165, -.105, .24, .20, .105, .012); F.mat('steel', (.7, .7, .7)); F.tube([(-.08, .20, 0), (-.075, .25, 0), (.075, .25, 0), (.08, .20, 0)], .008, 6); [F.box(q - .02, .13, .11, q + .02, .19, .118, .003) for q in (-.15, .15)]
def rods(F, x, z):
    for i, a in enumerate((-7, 3, 10)): 
        with F.at(x + i * .05, 0, z, 0, -8, -a): F.mat('wood_new', (.6, .42, .28)); F.cyl(.012, 0, .34, 8); F.mat('steel', '#2B2D2E'); F.cyl(.005, .34, 1.9, 6); F.mat('zinc'); F.lathe([(.03, .22), (.03, .26), (.0001, .262)], 10, x=0, z=.035)
def axe(F, x, z):
    with F.at(x, 0, z, 0, -10): F.mat('wood_new', (.8, .65, .45)); F.box(-.014, 0, -.018, .014, .82, .018, .006); F.mat('steel', (.6, .6, .6), decay=.3); F.extrude([(-.03, .74), (.03, .73), (.15, .69), (.16, .87), (.03, .83), (-.03, .82)], -.014, .014, .004)
def bowl(F, x, z, tint='#3E5F7A', full='#8C5A32'): F.mat('plain', tint); F.lathe([(.10, 0), (.085, .05), (.075, .05), (.06, .02), (.0001, .02)], 16, x=x, z=z); F.mat('soil', full) ; F.lathe([(.07, .034), (.0001, .042)], 14, x=x, z=z)
def bucket(F, x, z, tint='#3E5F7A', sponge=True):
    F.mat('plain', tint, decay=.1); F.lathe([(.105, 0), (.135, .27), (.145, .275), (.135, .28), (.125, .27), (.10, .2), (.0001, .2)], 16, x=x, z=z); F.mat('steel', (.8, .8, .8)); F.tube([(x - .14, .26, z), (x - .10, .16, z + .13), (x + .10, .16, z + .13), (x + .14, .26, z)], .004, 5)
    if sponge: F.mat('fabric', '#E0B84A'); F.box(x - .07, .20, z - .05, x + .05, .245, z + .05, .015)
def speaker(F, x, y, z, ry=0, w=.62, h=.62):
    with F.at(x, y, z, ry): F.mat('fabric', '#26282B'); F.box(-w / 2, 0, -.2, w / 2, h, .2, .014); F.mat('steel', (.75, .75, .75)); [F.box(sx * (w / 2 - .02) - .025, sy * h + (.0 if sy == 0 else -.05), .17, sx * (w / 2 - .02) + .025, sy * h + (.05 if sy == 0 else 0), .206, .004) for sx in (-1, 1) for sy in (0, 1)]
    with F.at(x, y + h / 2, z, ry), F.at(0, 0, .2, rx=90): F.mat('rubber', (1.3, 1.3, 1.3)); F.lathe([(w * .40, .004), (w * .38, .018), (w * .33, .016), (w * .14, -.05), (.0001, -.03)], 24); F.mat('zinc', (.8, .8, .8)); F.lathe([(w * .42, .001), (w * .415, .010), (w * .395, .010)], 24)
def cab(F, x, z, ry, tint='#A8322B', h=.92):
    with F.at(x, 0, z, ry): 
        F.mat('plain', tint, decay=.12); F.box(-.36, .12, -.23, .36, h, .23, .01); F.mat('zinc', (.75, .75, .75))
        for k in range(6): y = .16 + k * (h - .2) / 6; F.mat('plain', tint, decay=.12); F.box(-.33, y, .23, .33, y + (h - .2) / 6 - .012, .243, .004); F.mat('zinc', (.8, .8, .8)); F.box(-.28, y + (h - .2) / 6 - .035, .243, .28, y + (h - .2) / 6 - .022, .256, .003)
        [tire(F, sx * .3, .055, sz * .17, .055, .03, chain=False) for sx in (-1, 1) for sz in (-1, 1)]; F.mat('rubber'); F.box(-.35, h, -.22, .35, h + .006, .22, 0, 'Y')
def crane(K, x, z, ry, tint='#B5402E'):
    """Shop crane with an engine on the chain."""
    F = K.F
    with K.at(x, 0, z, ry):
        F.mat('plain', tint, decay=.3); [F.beam((-.55, .10, s * .30), (.75, .10, s * .42), .06, .07, .006) for s in (-1, 1)]; F.beam((-.55, .10, -.34), (-.55, .10, .34), .06, .07, .006); F.beam((-.5, .10, 0), (-.5, 1.42, 0), .08, .08, .008); F.beam((-.5, 1.40, 0), (.62, 1.72, 0), .06, .08, .006); F.beam((-.5, .5, 0), (-.05, 1.50, 0), .05, .05, .02); F.mat('zinc'); F.beam((-.32, .92, 0), (-.05, 1.50, 0), .025, .025, .01)
        [tire(F, q, .05, s, .05, .035, chain=False) for q, s in ((-.55, -.3), (-.55, .3), (.75, -.42), (.75, .42))]; F.mat('steel', (.55, .55, .55)); F.tube([(.60, 1.68, 0), (.60, 1.16, 0)], .008, 6); [F.tube([(.60, 1.18, 0), (.60 + q, .98, 0)], .006, 5) for q in (-.2, .2)]; engine_block(F, .60, .55, 0, 0); K.box(-.6, 0, -.4, .9, 1.7, .4, 'metal')
def swatches(F, x, y, z, w=1.5):
    for i, c in enumerate(('#C2453B', '#D9A93A', '#3E7A8C', '#4B8C5A', '#2F3A6B', '#D8D3C6', '#8C3B6B', '#23262A', '#D9702E', '#7FA6B8')): a, b = x + (i % 5) * w / 5, y + (i // 5) * .30; F.mat('plain', c); F.box(a, b, z, a + w / 5 - .04, b + .25, z + .012, .004)
def cans(F, x, z, r, n=9, y=0):
    for i in range(n): c = r.choice(('#C2453B', '#D9A93A', '#3E7A8C', '#E9E6DC', '#23262A', '#D9702E')); X, Z = x + (i % 5) * .078, z + (i // 5) * .08; F.mat('plain', c); F.lathe([(.032, y), (.032, y + .17), (.024, y + .185)], 11, x=X, z=Z); F.mat('plain', '#E9E6DC'); F.lathe([(.024, y + .185), (.024, y + .22), (.0001, y + .222)], 10, x=X, z=Z)
def bumper(K, x, z, ry, tint='#C9CCC8'):
    """A bumper on two stands, half masked, being sprayed."""
    F = K.F
    with K.at(x, 0, z, ry):
        for q in (-.5, .5): F.mat('wood_new', (.85, .75, .6)); F.beam((q, .0, -.22), (q, .66, 0), .04, .04, .004); F.beam((q, .0, .22), (q, .66, 0), .04, .04, .004); F.beam((q, .25, -.14), (q, .25, .14), .03, .03, .004)
        F.mat('plain', tint); P_ = [(-.80, .72, .20), (-.74, .72, .06), (-.6, .72, 0), (.6, .72, 0), (.74, .72, .06), (.80, .72, .20)]; [F.beam(a, b, .05, .15, .02) for a, b in zip(P_, P_[1:])]; F.mat('plain', '#D9702E'); F.beam((-.58, .72, -.004), (.05, .72, -.004), .052, .155, .02); F.mat('card', (1.2, 1.15, 1)); F.beam((.05, .74, -.006), (.34, .74, -.006), .056, .19, .004); F.mat('card', (1.3, 1.3, 1.25)); F.quad((-1.1, .004, .5), (1.1, .004, .5), (1.1, .004, -.45), (-1.1, .004, -.45))
def alloy(F, x, z, n):
    for k in range(n): tire_flat(F, x, .09 + k * .18, z); F.mat('zinc', (.95, .95, .95)); F.lathe([(.17, .155 + k * .18), (.12, .165 + k * .18), (.05, .16 + k * .18), (.0001, .17 + k * .18)], 14, x=x, z=z)
def jerry(F, x, z, ry, tint='#4E5B3A'):
    with F.at(x, 0, z, ry): F.mat('plain', tint, decay=.3); F.box(-.17, 0, -.08, .17, .43, .08, .025); F.tube([(-.1, .43, 0), (-.09, .47, 0), (.06, .47, 0), (.07, .43, 0)], .011, 6); F.lathe([(.03, .42), (.03, .47), (.0001, .475)], 10, x=.12, z=0)
def pedal_car(K, x, z, ry, tint='#A5342B'):
    """The son's car, pedals and all."""
    F = K.F
    with K.at(x, 0, z, ry):
        F.mat('plain', tint, decay=.22); F.extrude([(-.46, .14), (.44, .14), (.50, .22), (.46, .33), (.10, .37), (.03, .44), (-.02, .37), (-.22, .36), (-.34, .44), (-.47, .36)], -.17, .17, .025); F.mat('fabric', '#2A2A2A'); F.box(-.26, .34, -.12, -.04, .372, .12, .01); F.mat('zinc', (.9, .9, .9)); [F.box(.47, .22 + k * .025, -.09, .505, .232 + k * .025, .09, .002) for k in range(4)]; F.lathe([(.0001, 0), (.03, .001)], 8) if False else None
        F.mat('plain', '#F0E6B8'); [F.lathe([(.032, .30), (.032, .335), (.0001, .345)], 10, x=.40, z=s * .13) for s in (-1, 1)]; [tire(F, q, .10, s * .20, .10, .05, chain=False) for q in (-.30, .30) for s in (-1, 1)]; F.mat('steel', '#2B2D2E'); F.tube([(.10, .36, 0), (-.02, .50, 0)], .008, 6); K.box(-.5, 0, -.24, .5, .45, .24, 'metal')
def tea(K, x, z):
    """A small table, two stools, a board game that never ends."""
    F = K.F; r = K.r
    F.mat('wood_new', (.62, .45, .3)); F.lathe([(.33, .55), (.34, .575), (.0001, .577)], 20, x=x, z=z); [F.beam((x + .22 * math.cos(a), 0, z + .22 * math.sin(a)), (x + .12 * math.cos(a), .55, z + .12 * math.sin(a)), .03, .03, .004) for a in (0, 2.09, 4.19)]
    for s in (-1, 1): F.mat('plain', '#8C5A2E' if s > 0 else '#4A6B5C', decay=.3); F.lathe([(.15, .40), (.155, .42), (.0001, .425)], 14, x=x + s * .55, z=z + .05); [F.beam((x + s * .55 + .13 * math.cos(a), 0, z + .05 + .13 * math.sin(a)), (x + s * .55 + .09 * math.cos(a), .40, z + .05 + .09 * math.sin(a)), .022, .022, .003) for a in (.5, 2.6, 4.7)]
    F.mat('wood_new', (.5, .32, .2)); F.box(x - .17, .577, z - .12, x + .17, .60, z + .12, .004)
    for i in range(12): F.mat('plain', '#EDE6D3' if i % 2 else '#3A1F16'); F.lathe([(.013, .60), (.013, .607), (.0001, .608)], 9, x=x - .14 + (i % 6) * .055, z=z + (-.09 if i < 6 else .09))
    for s in (-1, 1): F.mat('plain', '#B5622E'); F.lathe([(.018, .578), (.014, .62), (.022, .65), (.0001, .645)], 10, x=x + s * .24, z=z + .12); F.mat('plain', '#EDE6D3'); F.lathe([(.04, .577), (.042, .583), (.0001, .584)], 12, x=x + s * .24, z=z + .12)
    K.box(x - .33, 0, z - .33, x + .33, .6, z + .33, 'wood')
def churn(F, x, z): F.mat('zinc', (.78, .8, .8), decay=.35); F.lathe([(.15, 0), (.155, .03), (.155, .42), (.09, .52), (.09, .58), (.115, .60), (.115, .64), (.0001, .66)], 18, x=x, z=z); [F.tube([(x + s * .15, .36, z), (x + s * .21, .38, z), (x + s * .21, .28, z), (x + s * .15, .26, z)], .009, 6) for s in (-1, 1)]
def barrow(K, x, z, ry):
    F = K.F
    with K.at(x, 0, z, ry): F.mat('plain', '#4E6B52', decay=.5); F.poly([(-.38, .32, .22), (.32, .26, .16), (.42, .56, .28), (-.46, .56, .30)]); 
    with K.at(x, 0, z, ry):
        for s in (-1, 1): q = [(-.38, .32, s * .20), (.32, .26, s * .15), (.42, .56, s * .28), (-.46, .56, s * .31)]; F.poly(q if s > 0 else q[::-1]); F.poly(q[::-1] if s > 0 else q); F.mat('wood_old'); F.beam((.45, .14, s * .05), (-.95, .44, s * .28), .035, .035, .005); F.beam((-.30, .28, s * .20), (-.36, 0, s * .22), .03, .03, .004); F.mat('plain', '#4E6B52', decay=.5)
        for q in ([(-.38, .32, .20), (-.38, .32, -.20), (.32, .26, -.15), (.32, .26, .15)], [(.32, .26, .15), (.32, .26, -.15), (.42, .56, -.28), (.42, .56, .28)], [(-.38, .32, -.20), (-.38, .32, .20), (-.46, .56, .31), (-.46, .56, -.31)]): F.poly(q); F.poly(q[::-1])
        tire(F, .52, .17, 0, .17, .07, chain=False); F.mat('hay' if False else 'soil', (.7, .56, .4)); F.lathe([(.27, .50), (.18, .60), (.0001, .66)], 12, x=-.02, z=0); K.box(-.9, 0, -.3, .7, .6, .3, 'metal')
def sacks(K, x, z, n=5, tint='#BFA77C'):
    F = K.F; r = K.r
    for i in range(n):
        with F.at(x + (i % 2) * .08, (i // 1) * .15 if i < 4 else .15 * 4, z, r.uniform(-9, 9)): F.mat('fabric', np.array(srgb(tint)) * r.uniform(.9, 1.08), decay=.2); F.box(-.40, .0, -.24, .40, .165, .24, .07)
    K.box(x - .4, 0, z - .25, x + .5, .15 * n, z + .25, 'wood')
def fork(F, x, z, lean=10):
    with F.at(x, 0, z, 0, -lean): F.mat('wood_new', (.8, .65, .45)); F.cyl(.015, .34, 1.62, 8); F.mat('steel', (.5, .5, .5), decay=.5); F.tube([(0, .36, 0), (0, .28, 0)], .012, 6); F.tube([(-.09, .27, 0), (.09, .27, 0)], .009, 6); [F.tube([(q, .27, 0), (q, .02, .03)], .006, 5) for q in (-.09, -.03, .03, .09)]
def saddle(K, x, z):
    F = K.F; F.mat('wood_old'); [F.beam((x + a, 0, z + s * .22), (x + a, .84, z), .05, .05, .005) for a in (-.32, .32) for s in (-1, 1)]; F.beam((x - .42, .86, z), (x + .42, .86, z), .10, .08, .01); F.mat('plain', '#5A3020', decay=.15); A = np.linspace(-1, 1, 11); G = np.array([[(x - .24 + .48 * t, .92 + .05 * math.cos((t - .5) * 5) * 1 + (.07 if t > .85 else .05 if t < .1 else 0) - .34 * abs(a) ** 2.1, z + a * .25) for a in A[::-1]] for t in np.linspace(0, 1, 9)]); F.grid(G.transpose(1, 0, 2)); F.grid(G.transpose(1, 0, 2) - (0, .012, 0), flip=True); K.box(x - .4, 0, z - .22, x + .4, .95, z + .22, 'wood')
# ---------- who has what
def ruts(K):
    """Beside the barns the cars stand on grass: bare earth where they drive in and out."""
    for q in P['spots']:
        if q['id'].startswith('barn') and q['id'].endswith('_b'):
            y = PLOTS['J1']['floor']; x, z = q['at']; decal(K, 'mud', x, y + .012, z + 1.2, 3.6, 7.5, rx=-90, a=.55); decal(K, 'tires', x + .05, y + .016, z + 2.6, 1.8, 8.5, rx=-90, a=.8)
def doors(K):
    F = K.F; r = K.r; ruts(K)
    for who, s in P['sellers'].items():
        base = PLOTS[s['plot']]['floor']; dx, dz = s['door']; a = math.radians(s['door_rotation'] + 180); W = lambda x, z: (dx + x * math.cos(a) + z * math.sin(a), dz - x * math.sin(a) + z * math.cos(a)); k = who.split()[0]
        def put(f, x, z, *q, **kw):  # stands a piece on whatever is there
            X, Z = W(x, z)
            with K.at(X, top(X, Z, base), Z, math.degrees(a)): f(K if f in (crane, bumper, pedal_car, tea, barrow, sacks, saddle) else F, 0, 0, *q, **kw)
        if s['place'] == 'street' and s['type'] != 'kid':
            X, Z = W(0, .42)
            with K.at(X, top(X, Z, base), Z, math.degrees(a)): mat_(F, {'Hugh': '#3A3B3E', 'Dana': '#8C6A3A', 'Amira': '#7A3E34', 'Ruth': '#4E5B3A'}.get(k, '#6B5A42'))
            X, Z = W(0, 0)
            with K.at(X, top(X, Z, base), Z, math.degrees(a)): bell(F, -.66)
        if k == 'Carla': put(news, .16, .52, 24); put(umbrella_, -.86, .10, '#8C2F3A'); put(bottles, .74, .10)
        elif k == 'Hugh': put(case, -.78, .20, 8, '#3A2A20', .46, .33, .11); put(umbrella_, -.98, .10, '#1F2124', 9); put(news, -.12, .60, -15)
        elif k == 'Dana': put(carpet_roll, -.92, .20, '#8C3B32'); put(floor_lamp, -1.36, .28)
        elif k == 'Milo': put(guitar_case, .86, .16); put(case, 1.36, .22, -6, '#5E4A2E')
        elif k == 'Amira': put(boots, -.76, .22, 4, '#D9A93A', .20); put(boots, -1.02, .20, -8, '#3E7A8C', .23); put(ball, .88, .34); put(scooter, -1.52, .75, 24)
        elif k == 'Pat': put(can_, .80, .22, None); put(boots, -.80, .20, 6, '#4E5B3A')
        elif k == 'Ines': put(stack_books, -.86, .26, r); put(picture, -1.30, .12, '#6B7A4E'); put(stack_books, -.62 - .6, .5, r, 4)
        elif k == 'Tomas': put(case, -.90, .22, 5, '#6B3A2A'); put(case, -.94, .42, -4, '#8C7A5A', .5, .34, .15); put(radio, .92, .20, -8)
        elif k == 'Priya': put(carpet_roll, .92, .18, '#4A5E7A', 1.5)
        elif k == 'Jules': put(toolbox, .88, .28, 6); put(floor_lamp, -.92, .24, '#7FA6A0')
        elif k == 'Ruth': put(can_, -.82, .24, '#5E7A5A'); put(bowl, .80, .22); put(bowl, 1.04, .24, '#EDE6D3', '#C9D2D2')
        elif k == 'Oskar': put(boots, -.78, .20, 5); put(rods, -1.12, .10); put(axe, -1.5, .12)
        elif k == 'Dex':
            X, Z = W(0, 0)
            with K.at(X, top(X, Z, base), Z, math.degrees(a)): speaker(F, .98, .0, -2.6, -78); speaker(F, .98, .62, -2.62, -78); speaker(F, .98, .0, -3.35, -82); F.mat('plain', '#2B2D2E'); F.box(.78, 1.24, -2.8, 1.2, 1.33, -2.45, .008); F.mat('zinc'); [F.box(.775, 1.27, -2.76 + q * .06, .78, 1.30, -2.73 + q * .06, .002) for q in range(5)]; reel_(F, .55, -1.5)
        elif k == 'Kiki':
            X, Z = W(0, 0)
            with K.at(X, top(X, Z, base), Z, math.degrees(a)): bumper(K, .15, -2.1, 12); cans(F, .82, -1.15, r);
            with K.at(X, top(X, Z, base), Z, math.degrees(a)), K.at(1.33, 0, -1.6, -90): swatches(F, -.75, 1.15, 0)
        elif k == 'Bram': put(crane, .1, -2.85, -62); put(cab, 1.02, -1.25, -88)
        elif k == 'Nico': put(jerry, -.95, -1.75, 80); put(jerry, -.93, -1.95, 95, '#8C3B32'); put(alloy, .3, -2.9, 2)
        elif k == 'Rhea': put(boots, -.98, .24, 0); put(bucket, -1.35, .3, '#8C3B32', False)
        elif k == 'Bev': put(bucket, -1.05, .36); put(bucket, -1.4, .28, '#D9D4C6', False)
        elif k == 'Len': put(pedal_car, -2.0, .8, 158)
        elif k == 'Sol': put(tea, 3.6, 1.35)
        elif k == 'Walt': put(churn, -2.15, .62); put(churn, -2.52, .56); put(fork, -1.86, .34)
        elif k == 'Greta': put(saddle, 2.5, .75)
        elif k == 'Eli': put(barrow, -2.6, 1.0, 150)
        elif k == 'Svea': put(sacks, 2.45, .62)
def reel_(F, x, z): F.mat('plain', '#D9702E'); F.lathe([(.17, 0), (.17, .02), (.07, .025), (.07, .13), (.17, .135), (.17, .155), (.0001, .156)], 18, x=x, z=z); F.mat('rubber'); F.lathe([(.12, .025), (.13, .08), (.12, .13)], 16, x=x, z=z)
