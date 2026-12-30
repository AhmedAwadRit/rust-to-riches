"""The face of the Bremer 320: lamp band, chrome-framed grille, wide tail lamps, bright strips in the black bumpers and moldings."""
import common_lamps as LP
from common_trim import *
import common_trim as CT
from car import *
from kit import *
LOOK = {'wood_dash': dict(c=(.085, .032, .014), r=.28), 'enamel_orange': dict(c=(.020, .085, .115), r=.25)}          # materials only this car has, or has in another color
YL = 1.985                            # rear edge of the lamp opening on the side
ZB, ZT, XG = .5775, .7145, .350       # lamp band: lower and upper edge, half width of the grille
_b = lambda top, bot: [(-.052, top - .004), (-.050, top, .003), (-.004, top, .009), (.0, top - .018), (.0, .4465, .002), (-.0060, .4435, .001), (-.0060, .4245, .001), (.0, .4215, .002), (.003, .37), (.0005, .31, .02), (-.016, bot + .008, .012), (-.050, bot, .004), (-.054, bot + .006)]
BUMPER_F, BUMPER_R = _b(.507, .238), _b(.548, .268)
RUB = (YD - .011, YE + .011), None, (YF - ARCH_R - .022, YD + .011)
RUB_R = YE - .011, YR + ARCH_R + .060
WIPERS = dict(l=((-.42, .9150), ((-.655, .948), (-.150, .937))), r=((.125, .9150), ((-.085, .953), (.420, .944))))
PLATES = .362, .712                   # height of the number plates
HANDLE = ((-.430, .752),)
def rub(y0, y1): m = CT.rub(y0, y1); y = np.linspace(y0, y1, max(3, int(abs(y1 - y0) / .06))); return m.join(LP.strip(SIDE, np.stack([y, .478 - .010 * y], 1), .0033, .0035, .0083))
def vent(): return MB()
def lamps_front(): return LP.front(YL, XG + .012, .616, ZB, ZT, (2.004, 1.976), .738)
def lamps_rear():
    """Indicator over brake lamp outside, tail lamp over reverse lamp inside."""
    zm = .706; return LP.rear(lambda g=0: tail_loop(g=g), [('light_indicator_rr', 'lens_amber', None, .600, zm, 1), ('light_tail_r', 'lens_red', .600, None, zm, 1), ('light_brake_r', 'lens_red', None, .515, 0, zm), ('light_reverse_r', 'lens_clear', .515, None, 0, zm)])
def grille():
    m = MB(); X = XG; q = lambda d, r: rpoly([(-X + d, ZB + d, r), (X - d, ZB + d, r), (X - d, ZT - d, r), (-X + d, ZT - d, r)], .04)
    panel(m, FACE.shifted(.002), q(0, .008), [(q(.0085, .005), edge(gap=0, r=.002, fold=.012))], us=np.linspace(-.33, .33, 14), vs=[ZB + .003, ZB + .005], e=edge(gap=.0008, r=.0025, fold=.016), mat='chrome'); k = MB(); panel(k, FACE.shifted(-.006), q(.008, .005), [(q(.015, .004), edge(gap=0, r=.001, fold=.034, seg=1))], us=np.linspace(-.33, .33, 14), vs=[ZB + .010, ZB + .012], e=BUTT, mat=PB); m.join(k); x = np.linspace(-X + .013, X - .013, 21)
    for z in np.linspace(ZB + .0235, ZT - .0235, 7): P, N = FACE(np.stack([x, x * 0 + z], 1), -.006); sweep(m, P, rpoly([(.0030, 0, .0015), (.0042, -.024, .002), (-.0012, -.024, .001), (-.0030, 0, .0015)], .1), N, mat=PB, caps=False)
    for z in np.linspace(ZB + .0235, ZT - .0235, 7)[::2]: P, N = FACE(np.stack([x, x * 0 + z], 1), -.0057); sweep(m, P, [(-.0014, 0), (-.0009, .0010), (.0009, .0010), (.0014, 0)], N, mat='chrome', caps=False)          # every second slat has a bright edge
    for a in (-.175, .175): P, N = FACE(np.stack([np.full(5, a), np.linspace(ZB + .012, ZT - .012, 5)], 1), -.018); sweep(m, P, rpoly([(-.002, .004, .001), (-.002, -.014), (.002, -.014), (.002, .004, .001)], .1), N, mat=PB, caps=False)
    return m
def badge(M, s=1.0):
    """An anchor on an upright shield with cut corners."""
    m = MB(); h = lambda d: rpoly([(-.026 + d, .030 - d, .004), (-.026 + d, -.012 + d * .3, .006), (0, -.036 + d * 1.2, .004), (.026 - d, -.012 + d * .3, .006), (.026 - d, .030 - d, .004)], 1, arc=3) * s; T = lambda z: M @ xf((0, 0, z * s))
    plate(m, h(0), .005 * s, [h(.0042)], M, .0012 * s, 'chrome', False); plate(m, h(.0040), .003 * s, (), T(.0002), .0002, 'enamel_orange', False); a = np.linspace(math.radians(200), math.radians(340), 11); arc = np.vstack([np.stack([.0165 * np.cos(a), .0010 + .0165 * np.sin(a)], 1), np.stack([.0115 * np.cos(a), .0030 + .0115 * np.sin(a)], 1)[::-1]]) * s
    for o in (rpoly([(-.0022, -.0140), (.0022, -.0140), (.0022, .0205), (-.0022, .0205)], 1) * s, rpoly([(-.0095, .0085), (.0095, .0085), (.0095, .0125), (-.0095, .0125)], 1) * s, arc): plate(m, o, .0018 * s, (), T(.003), .0004 * s, 'chrome', False)
    lathe(m, [(.0026 * s, .003 * s), (.0026 * s, .0048 * s), (.0050 * s, .0048 * s), (.0050 * s, .003 * s)], 14, M @ xf((0, .0225 * s, 0)), 'chrome'); return m
def badges(s, h):
    """Shield on the grille, name and number on the lid."""
    M = on(FACE, (0, (ZB + ZT) / 2), .0045, V(-1, 0, 0)); s.add('badge_front', badge(M, 1.0), None, None, M); p = 'hinge_trunk'; q = -2.186
    M = on(LIDC, (-.610, q), .0005, V(1, 0, 0)); m, w = letters('Bremer', M, .022); m2, w2 = letters('320', on(LIDC, (.500, q), .0005, V(1, 0, 0)), .022); m.join(m2); M3 = on(LIDC, (0, q + .004), .0005, V(1, 0, 0)); m.join(badge(M3, .52)); s.add('badge_rear', m, h['hatch'], p)
def more():
    """Bright strips in the bumpers, molding of the rear door."""
    o = {'rub_door_r': rub(*RUB_R)}
    for k, fr in (('strip_f', True), ('strip_r', False)): P = full(bumper_path(fr)); T_ = np.gradient(P, axis=0); N = unit(np.cross(T_, V(0, 0, 1))); N = N * np.sign((N * (P - V(0, .3 if fr else -.3, 0) * 1)).sum(1).mean()); m = MB(); sweep(m, P - N * .0060 + V(0, 0, .434), rpoly([(-.0085, 0), (-.0085, .0035, .001), (0, .0052), (.0085, .0035, .001), (.0085, 0)], .1, arc=2), N, mat='chrome'); o[k] = m
    return o
