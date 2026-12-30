"""Rear doors, for a car with DOORS = 4 in its numbers. Whatever is drawn for the front door is drawn again with the lines of the rear door in place of the front ones; what a rear door has of its own is below."""
import sys
from common_cabin import *
from car import *
from kit import *
class rear:
    """with rear(): the shared door functions take the lines of the rear door."""
    MODS = 'common_inner', 'common_cabin', 'common_trim'
    def __enter__(s):
        new = dict(YD=YE, YE=YR2, DR=DRR, door_loop=door_loop_r, door_window=door_window_r); s.old = []
        for m in (sys.modules[n] for n in s.MODS if n in sys.modules): s.old.append((m, {k: vars(m)[k] for k in new if k in vars(m)})); vars(m).update({k: new[k] for k in s.old[-1][1]})
    def __exit__(s, *a):
        for m, o in s.old: vars(m).update(o)
def _edge(z, d=0):
    """Rear edge of the rear door at height z, d further back."""
    L = ccw(door_loop_r(.02)); L = L[L[:, 0] < (YE + YR2) / 2]; L = L[(L[:, 1] > .275)]; L = L[L[:, 0] < YE - .30]; o = np.argsort(L[:, 1]); return np.interp(z, L[o, 1], L[o, 0]) - d
FOOT = float(ccw(door_loop_r(.02))[:, 0][np.abs(ccw(door_loop_r(.02))[:, 1] - .262) < 1e-6].min())          # where the lower edge of the rear door ends, at the wheel opening
top_ = lambda y: float(RAIL_ROOF(y)) - .027          # upper edge of the doors
DRY = lambda y: DRR.one(1, y, True)          # from a place on this car's rear door to the Pico's door
def inner():
    """-> body side of the opening, seal, inner frame, latch half on the door, half on the body"""
    import common_inner as I
    with rear():
        a, b = DRY(FOOT + .06), DRY(YE - .10); j, s = I.jamb((a, b), ((.70, .450), (.70, .610)))
        x0, x1 = YE - .115, FOOT + .075; h = [(x0, .36, .03), (x0, .62, .03), (x1 - .03, .62, .03), (x1, .50, .04), (x1, .36, .03)]
        d = I.door_inner([[(DRY(p[0]), *p[1:]) for p in h]]); l, b_ = I.latch(.775, (.850,), None, .0045)
    return j, s, d, l, b_
def pan_side():
    """Side of the raised floor under the back seat. Through the open rear door one sees it above the sill. Right side."""
    from common_inner import floor_z
    m = MB(); y = np.linspace(YR + RA_R - .004, float(RM.y(-.550)), 14); x = RM.x(.630) + 0 * y; z = RM.z(floor_z(.63 + 0 * y, np.array([RM.one(1, np.array([v]), True)[0] for v in y]))); z0 = RM.z(.197) + .014
    sheet(m, rows(*[np.stack([x + a, y, np.maximum(q, z0)], 1) for a, q in ((-.004, z + .0018), (.0004, z + .0012), (.0008, z - .004), (.0012, lerp(z, z0, .5)), (.0012, 0 * z), (.0080, 0 * z - 1))]), V(1, 0, .3), 0, PB, 40); return m
def glass(g, s):
    import common_trim as T
    a, b = {}, {}
    with rear(): T.door_glass(a, b)
    g['glass_door_rr'] = a['glass_door_r']; s['seal_door_glass_rr'] = b['seal_door_glass_r']; s['seal_waist_rr'] = b['seal_waist_r']
def moldings(back=None):
    """Plastic covers round two doors: A pillar, header, post, header, and the rest back to `back(z)`, the line where the rear window or the hatch begins."""
    m = MB(); pillar_a(m); kick(m); header(m); Z = DR.z
    z = np.linspace(.300, top_(YE) - .020, 14); x = smooth_side(YE, z) - .074; w = .0235; pr = ((-w - .001, .010), (-w, 0), (-w + .004, -.011), (0, -.014), (w - .004, -.011), (w, 0), (w + .001, .010)); G = [np.stack([x + d, YE + 0 * z + e, z], 1) for e, d in pr]; sheet(m, rows(*G), V(-1, 0, 0), 0, 'plastic_trim', 50)
    with rear():
        header(m, YE - .012, YR2 + .085 if LID != 'trunk' else min(YR2 + .085, __import__('common_trunk').frame_corner() - .015)); zt = top_(YR2 + .10) - .022
        if back is None: rear_molding(m, lambda z: _edge(np.minimum(z, zt), .0145), z6=.72)
        else: rear_molding(m, lambda z: _edge(np.minimum(z, zt), .0145), back, .72, [(float(_edge(zt)) - .010, zt + .006), (float(_edge(zt)) - .035, zt + .004)])
        z = np.linspace(.300, zt + .004, 14); y = _edge(z, .0180); q = np.where(z < RM.z(.86), .0735, .0630); sheet(m, rows(*[np.stack([smooth_side(y, z) - d, y, z], 1) for d in (q, .030)]), V(0, 1, 0), 0, 'plastic_trim', 50)          # return behind the frame of the door: one looked past it to the outside
    return m
UPD = RM.z(.905) - .905                    # how much higher the window line is than on the Pico
def bolster():
    """Padded side of the back seat, between the rear door and the backrest. It hides the wheel housing. Right side."""
    m = MB(); z = np.r_[.30, .36, .42, .48, .54, .60, .66, .72, .78, .84, RM.z(.872)]; ye = _edge(z, .016); xs = smooth_side(ye, z) - .074; yb = np.minimum(RM.y(-.975 - (z - .405) * .387 - .02), ye - .03); xi = RM.x(.484); r = .055; a = np.linspace(0, math.pi / 2, 7); yk = ye + .012          # level with the door opening, then back along the seat, clear of the wheel housing
    G = [np.stack([xs, ye, z], 1), np.stack([xs - .012, yk - .003, z], 1)] + [np.stack([xi + r - r * np.sin(t) + 0 * z, yk - r + r * np.cos(t), z], 1) for t in a] + [np.stack([xi + 0 * z, np.minimum(yb, yk - r - .004), z], 1)]; sheet(m, rows(*G), V(-1, .4, 0), 0, 'vinyl', 60); return m
def sill():
    with rear(): return sill_trim(.640, DRY(FOOT + .045))
def card():
    """Right rear door card: armrest with pull, handle, winder and lock knob. Its lower rear corner follows the wheel opening."""
    m = MB(); Z = DR.z; z6, z8 = Z(.600), Z(.835); off = .0830; ch = Func(lambda ab: np.stack([smooth_side(ab[:, 0], ab[:, 1]) - off - lerp(0, .006, sstep((ab[:, 1] - Z(.56)) / .04)), ab[:, 0], ab[:, 1]], 1), 1); _, N = ch(np.array([[YE - .2, .7]])); ch.sign = 1 if N[0][0] < 0 else -1
    L = ccw(door_loop_r(.03)); q = offset2(L, .047); q = q[(q[:, 1] < .860 + UPD)]; j = np.argmax(np.linalg.norm(np.diff(np.vstack([q, q[:1]]), axis=0), axis=1)); q = np.roll(q, -(j + 1), 0); q = np.vstack([q, np.linspace([q[-1, 0], .872 + UPD], [q[0, 0], .872 + UPD], 14)]); y0, y1 = q[:, 0].max(), q[:, 0].min()
    k = MB(); panel(k, ch, q, us=np.linspace(y1 + .03, y0 - .03, 13), vs=Z(np.r_[.33, .38, .43, .48, .53, .555, .565, .575, .585, .595, .605, .64, .69, .74, .79, .835]), e=edge(gap=0, r=.004, fold=.006), mat='vinyl')
    for i, p in enumerate(k.p):
        c = p['UV'].mean(1); w = (c[:, 1] > z6) & (c[:, 1] < z8) if i < 2 else np.zeros(len(c), bool)
        for sel, mt in ((w, 'fabric_seat'), (~w, 'vinyl')):
            if sel.any(): m.p.append(dict(p, F=p['F'][sel], UV=p['UV'][sel], N=p['N'][sel], mat=mt))
    for z in (z6, z8): y = np.linspace(y0 - .012, float(_edge(z)) + .060, 9); sweep(m, ch(np.stack([y, 0 * y + z], 1), .0005)[0], [(-.004, 0), (.004, 0), (.0025, .0028), (-.0025, .0028)], V(-1, 0, 0), mat=DB)
    yh, yw, ya = YE - .115, YE - .165, YE - .400
    P, _ = ch(np.array([[ya, Z(.660)]])); p = P[0]; ar = lambda Q_: Q_ + np.stack([.010 * (Q_[:, 1] / .13) ** 2, 0 * Q_[:, 0], .008 * (Q_[:, 1] / .13)], 1); rbox(m, p + V(-.032, 0, -.012), (.064, .27, .046), .015, 3, None, 'vinyl', taper=ar)          # armrest with a pull
    tube(m, smooth_path([p + V(-.010, .125, .000), p + V(-.044, .150, .026), p + V(-.044, .175, .070), p + V(-.006, .190, .095)], n=11), .0105, 10, DB)
    P, _ = ch(np.array([[yh, Z(.775)]])); H_ = xf(P[0], (-1, 0, 0), (0, 1, 0)); i = rpoly([(-.046, -.019, .008), (.046, -.019, .008), (.046, .019, .008), (-.046, .019, .008)], .1); plate(m, rpoly([(-.056, -.028, .010), (.056, -.028, .010), (.056, .028, .010), (-.056, .028, .010)], .1), .006, [i], H_, .0018, DB, False); q = MB(); plate(q, i, .0002, (), H_, .0001, 'black_void', False); m.join(q); lv = MB(); rbox(lv, (.004, 0, .0055), (.074, .017, .007), .003, 2, H_, 'chrome')
    P, _ = ch(np.array([[yw, Z(.665)]])); W_ = xf(P[0], (-1, 0, 0), unit(V(0, -.25, -1))); wd = MB(); lathe(wd, [(.024, .001), (.023, .006), (.014, .012), (.0125, .026), (.0105, .029), (0, .029)], 18, W_, DB); rbox(wd, (.048, 0, .0235), (.110, .018, .008), .0035, 2, W_, DB); lathe(wd, [(.006, .026), (.010, .030), (.0112, .044), (.0095, .050), (0, .051)], 14, W_ @ xf((.092, 0, 0)), DB)
    P, _ = ch(np.array([[ya - .02, Z(.740)]])); A_ = xf(P[0], (-1, 0, 0), (0, 1, 0)); rbox(m, (0, 0, .004), (.082, .042, .012), .004, 2, A_, DB); rbox(m, (0, .012, .0105), (.040, .006, .003), .001, 1, A_, 'chrome')          # ashtray
    y_ = YR2 + .105; P = V(float(smooth_side(y_, Z(.9))) - .032, y_, Z(.899)); kn = MB(); lathe(kn, [(.0035, -.02), (.0035, .006), (.0052, .010), (.0058, .030), (.0040, .0345), (0, .035)], 10, xf(P), DB); return m, lv, H_, wd, W_, kn, P
