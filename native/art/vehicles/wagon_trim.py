"""The face of the 240 Wagon: one big square lamp each side, upright bars in a chrome frame, tall lamps beside the hatch, bumpers like railway sleepers, bars on the roof."""
import common_lamps as LP
from common_trim import *
import common_trim as CT
from car import *
from kit import *
LOOK = {'enamel_orange': dict(c=(.018, .085, .045), r=.25), 'fabric_seat': dict(c=(.105, .070, .042)), 'vinyl': dict(c=(.060, .043, .030)), 'carpet': dict(c=(.040, .030, .022))}          # green enamel, brown cloth
YL = 2.140                            # rear edge of the lamp opening on the side
ZB, ZT, XG = .6225, .7835, .372       # lamp band: lower and upper edge, half width of the grille
_b = lambda top, bot: [(-.062, top - .004), (-.060, top, .003), (-.006, top, .010), (.0, top - .016), (.0, .4685, .002), (-.0070, .4650, .001), (-.0070, .4350, .001), (.0, .4315, .002), (.001, .36), (-.003, .30, .02), (-.022, bot + .008, .012), (-.060, bot, .004), (-.064, bot + .006)]
BUMPER_F, BUMPER_R = _b(.535, .262), _b(.548, .276)
RZ = lambda y: .560 - .012 * np.asarray(y, float)              # line of the moldings
RUB = (YD - .011, YE + .011), None, (YF - ARCH_R - .022, YD + .011)
RUB_R = YE - .011, YR + ARCH_R + .012
def rub(y0, y1): return CT.rub(y0, y1, RZ)
WIPERS = dict(l=((-.43, .9450), ((-.665, .978), (-.155, .967))), r=((.130, .9450), ((-.085, .983), (.430, .974))), rear=((.0, .944), ((-.075, .999), (.265, .999))))
PLATES = .378, .690                   # height of the number plates
HANDLE = ((-.430, .784),)
def vent(): return MB()
def lamps_front(): return LP.front(YL, XG + .012, .650, ZB, ZT, (2.156, 2.128), .768, bowls=1)
def lamps_rear():
    """From the top: indicator, tail lamp, brake lamp, reverse lamp."""
    q = lambda n, m, a, b: (n, m, None, None, a, b); return LP.rear(lambda g=0: tail_loop(g=g), [q('light_indicator_rr', 'lens_amber', .796, 1), q('light_tail_r', 'lens_red', .728, .796), q('light_brake_r', 'lens_red', .652, .728), q('light_reverse_r', 'lens_clear', 0, .652)], .030)
def grille():
    """Upright bars in a chrome frame, wider at the top."""
    m = MB(); X = XG; q = lambda d, r: rpoly([(-X + d, ZB + d, r), (X - d, ZB + d, r), (X - d, ZT - d, r), (-X + d, ZT - d, r)], .04)
    fr = rpoly([(-X + .0075, ZB + .0075, .004), (X - .0075, ZB + .0075, .004), (X - .0075, ZT - .020, .004), (-X + .0075, ZT - .020, .004)], .04)
    panel(m, FACE.shifted(.003), q(0, .006), [(fr, edge(gap=0, r=.002, fold=.014))], us=np.linspace(-.35, .35, 14), vs=[ZB + .003, ZB + .005, ZT - .012, ZT - .006], e=edge(gap=.0008, r=.003, fold=.016), mat='chrome')
    z = np.linspace(ZB + .006, ZT - .018, 4); bar = rpoly([(-.0034, -.020, .001), (-.0024, .0005, .0015), (.0024, .0005, .0015), (.0034, -.020, .001)], .1, arc=2)
    for a in np.linspace(-X + .024, X - .024, 27):
        if abs(a) > .040: P, N = FACE(np.stack([0 * z + a, z], 1), -.008); sweep(m, P, bar, N, mat=PB, caps=False)
    x = np.linspace(-X + .008, X - .008, 17)
    for h in (.30, .68): P, N = FACE(np.stack([x, 0 * x + lerp(ZB, ZT - .014, h)], 1), -.020); sweep(m, P, [(-.004, -.004), (-.004, .004), (.004, .004), (.004, -.004)], N, mat=PB, caps=False)
    k = MB(); panel(k, FACE.shifted(-.004), rpoly([(-.038, ZB + .006, .002), (.038, ZB + .006, .002), (.038, ZT - .018, .002), (-.038, ZT - .018, .002)], .04), cell=.05, e=edge(gap=0, r=.002, fold=.018), mat=PB); return m.join(k)
def badge(M, s=1.0):
    """A fir tree in a ring."""
    m = MB(); a = np.arange(40) / 40 * 2 * np.pi; c = lambda r: np.stack([r * np.cos(a), r * np.sin(a)], 1) * s; T = M @ xf((0, 0, .003 * s))
    plate(m, c(.032), .005 * s, [c(.0278)], M, .0012 * s, 'chrome', False); plate(m, c(.0280), .003 * s, (), M @ xf((0, 0, .0002)), .0002, 'enamel_orange', False)
    h = [(.0, .0215), (.0072, .0095), (.0042, .0095), (.0112, .0005), (.0064, .0005), (.0152, -.0105), (.0024, -.0105), (.0024, -.0185)]; plate(m, A(h + [(-x, z) for x, z in h[:0:-1]]) * s, .0018 * s, (), T, .0004 * s, 'chrome', False); return m
def badges(s, h):
    """Fir tree on the grille, names on the hatch."""
    M = on(FACE, (0, (ZB + ZT) / 2 - .006), .0005, V(-1, 0, 0)); s.add('badge_front', badge(M, 1.05), None, None, M); p = 'hinge_hatch'
    M = on(HATCH, (-.585, .905), .0005, V(1, 0, 0)); m, w = letters('Vollmer', M, .028); m2, w2 = letters('240', on(HATCH, (.490, .905), .0005, V(1, 0, 0)), .028); m.join(m2); M3 = on(HATCH, (0, .840), .0005, V(1, 0, 0)); m.join(badge(M3, .62)); s.add('badge_rear', m, h['hatch'], p)
def more():
    """Bright strips in the bumpers, molding of the rear door, bars along the roof."""
    o = {'rub_door_r': rub(*RUB_R)}
    for k, fr in (('strip_f', True), ('strip_r', False)): P = full(bumper_path(fr)); T_ = np.gradient(P, axis=0); N = unit(np.cross(T_, V(0, 0, 1))); N = N * np.sign((N * (P - V(0, .3 if fr else -.3, 0) * 1)).sum(1).mean()); m = MB(); sweep(m, P - N * .0070 + V(0, 0, .450), rpoly([(-.0140, 0), (-.0140, .0045, .001), (0, .0064), (.0140, .0045, .001), (.0140, 0)], .1, arc=2), N, mat='chrome'); o[k] = m
    m = MB(); y = np.linspace(-.42, -2.02, 25); P, N = ROOFC(ROOFC.inv(np.stack([0 * y + .575, y, [float(ROOF(.575, q)) for q in y]], 1), np.stack([0 * y + .575, np.clip(y, -2.2, .3)], 1))); lift = .034 * np.minimum(sstep((-.42 - y) / .10), sstep((y + 2.02) / .10)); sweep(m, P + N * (.004 + lift)[:, None], rpoly([(-.0105, -.006, .003), (.0105, -.006, .003), (.0105, .007, .004), (-.0105, .007, .004)], .1, arc=2), N, mat=PB)
    for q in (-.44, -.97, -1.50, -2.00): i = np.argmin(np.abs(y - q)); rbox(m, (0, 0, .013), (.030, .075, .030), .006, 2, xf(P[i], N[i], (1, 0, 0)), PB)
    o['roof_rack'] = m.join(m.mirrored()); return o
