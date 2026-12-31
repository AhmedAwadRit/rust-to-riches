"""The face of the Bremer Kanzler: an upright chrome grille between wide twin lamps, chrome bumpers with a rubber strip, a bright line along the shoulder."""
import common_lamps as LP
from common_trim import *
import common_trim as CT
from sedan_trim import badge
from car import *
from kit import *
LOOK = {'wood_dash': dict(c=(.105, .046, .018), r=.22), 'enamel_orange': dict(c=(.020, .085, .115), r=.25), 'fabric_seat': dict(c=(.070, .060, .052)), 'vinyl': dict(c=(.032, .029, .027))}
YL = 2.270                            # rear edge of the lamp opening on the side
ZB, ZT, XG = .6025, .7775, .236       # lamp band: lower and upper edge, half width of the grille
_b = lambda top, bot: [(-.056, top - .006), (-.052, top, .005), (-.012, top, .012), (.0, top - .022, .010), (.004, .4600, .004), (-.0040, .4560, .001), (-.0040, .4140, .001), (.004, .4100, .004), (.004, .36, .02), (-.008, .305, .03), (-.030, bot + .006, .012), (-.054, bot, .004), (-.058, bot + .006)]
BUMPER_F, BUMPER_R = _b(.520, .262), _b(.556, .286)
SH = lambda y: zs(y) - .021                                    # the bright line under the shoulder
RUB = (YD - .011, YE + .011), (YR2 - .011, -2.238), (YF - ARCH_R - .022, YD + .011)
RUB_R = YE - .011, YR + ARCH_R + .060
WIPERS = dict(l=((-.45, .9320), ((-.700, .965), (-.165, .954))), r=((.140, .9320), ((-.090, .970), (.450, .961))))
PLATES = .372, .735                   # height of the number plates
HANDLE = ((-.430, .770),)
def rub(y0, y1):
    """Molding low on the side with a bright strip in it, and the bright line above. The fender's line goes on to the lamp, the one behind the rear door has no molding under it."""
    y = lambda a, b: np.linspace(a, b, max(3, int(abs(b - a) / .06))); q = y(y0, y1); m = MB() if (y0, y1) == RUB[1] else CT.rub(y0, y1).join(LP.strip(SIDE, np.stack([q, .478 - .010 * q], 1), .0050, .0035, .0083)); a = y(YL - .012, y1) if (y0, y1) == RUB[2] else y(YR2 + .011, y1) if y1 < YR2 - .5 and y0 > YR2 else y(y0, y1) if (y0, y1) != RUB_R else y(YE - .011, YR2 + .012)
    return m.join(LP.strip(SIDE, np.stack([a, SH(a)], 1), .0062, .0042, 0))
def vent(): return MB()
def lamps_front(): return LP.front(YL, XG + .016, .690, ZB, ZT, (2.289, 2.258), .815)
def lamps_rear():
    """Indicator over brake lamp outside, tail lamp over reverse lamp inside."""
    zm = .728; return LP.rear(lambda g=0: tail_loop(g=g), [('light_indicator_rr', 'lens_amber', None, .660, zm, 1), ('light_tail_r', 'lens_red', .660, None, zm, 1), ('light_brake_r', 'lens_red', None, .570, 0, zm), ('light_reverse_r', 'lens_clear', .570, None, 0, zm)])
def grille():
    """Stands a finger's width ahead of the lamps: wide chrome frame, fine upright bars, one bar across."""
    m = MB(); X, zb, zt = XG, .5985, .7815; q = lambda d, e, r: rpoly([(-X + d, zb + d, r), (X - d, zb + d, r), (X - d, zt - e, r), (-X + d, zt - e, r)], .04); out = .014
    panel(m, FACE.shifted(out), q(0, 0, .010), [(q(.012, .024, .006), edge(gap=0, r=.004, fold=.024))], us=np.linspace(-.21, .21, 11), vs=[zb + .004, zb + .008, zt - .018, zt - .010, zt - .005], e=edge(gap=.0006, r=.006, fold=.032, seg=3), mat='chrome')
    z = np.linspace(zb + .010, zt - .022, 4); bar = rpoly([(-.0016, -.026, .0005), (-.0013, .0, .001), (.0013, .0, .001), (.0016, -.026, .0005)], .1, arc=2)
    for a in np.linspace(-X + .0215, X - .0215, 31):
        if abs(a) > .004: P, N = FACE(np.stack([0 * z + a, z], 1), out - .008); sweep(m, P, bar, N, mat='chrome', caps=False)
    P, N = FACE(np.stack([np.full(4, 0.), z], 1), out - .004); sweep(m, P, rpoly([(-.0050, -.022, .001), (-.0044, 0, .002), (.0044, 0, .002), (.0050, -.022, .001)], .1, arc=2), N, mat='chrome', caps=False)
    x = np.linspace(-X + .010, X - .010, 11)
    for h in (.36, .70): P, N = FACE(np.stack([x, 0 * x + lerp(zb, zt - .012, h)], 1), out - .013); sweep(m, P, [(-.0022, -.012), (-.0022, .001), (.0022, .001), (.0022, -.012)], N, mat='chrome', caps=False)
    k = MB(); panel(k, FACE.shifted(-.012), q(.004, .006, .004), cell=.08, e=BUTT, mat='black_void'); return m.join(k)
def badges(s, h):
    """Shield on the grille frame, names on the lid."""
    M = on(FACE, (0, .7705), .0142, V(-1, 0, 0)); s.add('badge_front', badge(M, .42), None, None, M); p = 'hinge_trunk'; q = -2.442
    M = on(LIDC, (-.690, q), .0005, V(1, 0, 0)); m, w = letters('Bremer', M, .021); m2, w2 = letters('KanzLer', on(LIDC, (.545, q), .0005, V(1, 0, 0)), .021); m.join(m2); M3 = on(LIDC, (0, q + .004), .0005, V(1, 0, 0)); m.join(badge(M3, .52)); s.add('badge_rear', m, h['hatch'], p)
def more():
    """Rubber strips in the bumpers, molding of the rear door, bright frames round windshield and rear window."""
    o = {'rub_door_r': rub(*RUB_R)}
    for k, fr in (('strip_f', True), ('strip_r', False)): P = full(bumper_path(fr)); T_ = np.gradient(P, axis=0); N = unit(np.cross(T_, V(0, 0, 1))); N = N * np.sign((N * (P - V(0, .3 if fr else -.3, 0) * 1)).sum(1).mean()); m = MB(); sweep(m, P - N * .0040 + V(0, 0, .435), rpoly([(-.0205, 0), (-.0205, .0120, .003), (0, .0155), (.0205, .0120, .003), (.0205, 0)], .1, arc=2), N, mat=RU); o[k] = m
    return o
