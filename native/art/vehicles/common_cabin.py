"""The inside of a small car, without its dashboard: carpet, steering, pedals, levers, seats, belts, lining, door card, shelf."""
from common_inner import *
from car import *
from kit import *
DA, DB, FA, VI, CA = 'plastic_dash', 'plastic_dash_dark', 'fabric_seat', 'vinyl', 'carpet'
DT, DG, DV = 'plastic_dash_top', 'plastic_gloss', 'plastic_vent'
sgnp = lambda v, k: np.sign(v) * np.abs(v) ** k
def carpet():
    m = MB(); own_ = TW != (.070, .130); X = np.r_[-.60, -.56, np.linspace(-.50, -(TW[1] + .028) if own_ else -.16, 7), *(-A([.13, .115, .10, .085, .07]) if TW == (.070, .130) else -lerp(TW[1], TW[0], np.linspace(0, 1, 7))), -.045, 0]; X = np.r_[X, -X[:-1][::-1]]; Y = np.r_[np.linspace(-.655, -.50, 9), np.linspace(-.44, -.07, 6), -.045, -.03, -.015, 0, .02, .04, .055, .07, .085, np.linspace(.14, .56, 8), np.linspace(.60, .775, 9)]
    xx, yy = np.meshgrid(X, Y, indexing='ij'); f = lambda x, y: np.maximum.reduce([.197 + .115 * sstep((y - .60) / .20), .197 + .160 * sstep((-.555 - y) / .085), .197 + TUN(np.abs(x) - (.008 if own_ else 0), y)]) + .040 * (1 - sstep((np.abs(y - .02) - .035) / .018)) * sstep((np.abs(x) - .12) / .02)
    z = f(xx, yy) + .010 + .0015 * np.sin(xx * 23 + yy * 11) * np.sin(yy * 17); edge_ = sstep((np.abs(xx) - .575) / .03); z = z + edge_ * .020; sheet(m, np.stack([xx * 1.025, yy, z], 2), V(0, 0, 1), 0, CA, 70)
    # up the bulkhead, behind the pedals
    Xw = np.unique(np.clip(X * 1.025, -.486, .486)); G = rows(*[np.stack([Xw, 0 * Xw + y, 0 * Xw + z_], 1) for y, z_ in ((.775, .322), (.786, .42), (.786, .56), (.784, .72), (.780, .835))]); G[0, :, 2] = np.interp(Xw, X * 1.025, z[:, -1]) - .014; G[0, :, 1] -= .002; sheet(m, G, V(0, -1, 0), 0, CA, 60)
    for s in (-1, 1): sheet(m, rows(*[np.stack([s * (0 * Q_ + x), Q_, 0 * Q_ + z_], 1) for x, z_ in ((.622, .232), (.628, .40), (.640, .62)) for Q_ in [np.linspace(.66, .785, 5)]]), V(-s, 0, 0), 0, CA, 60); sheet(m, np.stack([np.stack([s * np.linspace(.47, .640, 5), 0 * np.zeros(5) + .782, 0 * np.zeros(5) + z_], 1) for z_ in (.25, .45, .70, .84)]), V(0, -1, 0), 0, CA)
    return m
def mats():
    m = MB()
    for s in (-1, 1):
        a_ = max(.150, TW[1] + .004); o = rpoly([(a_ + .010, .120, .03), (.540, .120, .03), (.555, .50, .04), (a_, .52, .04)], .05); hs = 0; F = Func(lambda ab, s=s: np.stack([s * ab[:, 0], ab[:, 1], .2105 + .115 * sstep((ab[:, 1] - .60) / .20) + .0035 + .0022 * (np.sin(ab[:, 0] * 2 * np.pi / .026) > .2) * (inside(offset2(ccw(A(o)), .030), ab))], 1), 1); _, N = F(np.array([[.3, .3]])); F.sign = 1 if N[0][2] > 0 else -1
        x = np.arange(.185, .53, .0065); panel(m, Func(lambda ab, s=s: np.stack([s * ab[:, 0], ab[:, 1], .2125 + .0040 + 0 * ab[:, 0]], 1), 1 if s > 0 else -1), o, us=np.linspace(.18, .53, 6), cell=.08, e=edge(gap=0, r=.002, fold=.002), mat='rubber_mat')
        for q in np.arange(.185, .530, .020): sweep(m, [(s * q, .155, .2162), (s * q, .480, .2162)], [(-.0045, 0), (.0045, 0), (.0028, .0026), (-.0028, .0026)], V(0, 0, 1), mat='rubber_mat')
    return m
WC = V(*WHEEL_AT); WA = unit(V(*WHEEL_AXIS))   # wheel center; axis toward the driver
WM_ = xf(WC, WA, (1, 0, 0))
def wheel():
    m = MB(); M = WM_; R = .180; t = np.arange(56) / 56 * 2 * np.pi; prof = [(.0118 * math.cos(a), .0135 * math.sin(a)) for a in np.arange(9) / 9 * 2 * np.pi]; sweep(m, app(M, np.stack([R * np.cos(t), R * np.sin(t), 0 * t], 1)), prof, M[:3, 2], True, mat='plastic_steering', ang=60)
    for k in range(12): a = -np.pi/2 + (k - 5.5) * .055 if False else 0
    for s in (-1, 1):                                   # two flat spokes, slightly dropped
        P = smooth_path([(s * .050, -.012, -.028), (s * .095, -.016, -.022), (s * .140, -.012, -.010), (s * (R - .004), -.004, -.001)], n=9); sweep(m, app(M, P), rpoly([(-.021, -.0055, .004), (.021, -.0055, .004), (.021, .0055, .004), (-.021, .0055, .004)], .1, arc=2), M[:3, 2], mat='plastic_steering', scale=np.stack([np.interp(np.linspace(0, 1, 9), [0, .5, 1], [1.10, .82, .92]), np.linspace(1.1, .8, 9)], 1))
    rbox(m, (0, -.012, -.024), (.142, .104, .034), .012, 3, M, 'plastic_steering', taper=lambda P: P + np.stack([0 * P[:, 0], 0 * P[:, 0], .010 * (1 - (P[:, 0] / .071) ** 2) * (P[:, 2] > 0)], 1)); rbox(m, (0, -.012, -.0055), (.112, .074, .012), .005, 2, M, DB); lathe(m, [(.024, -.110), (.026, -.050), (.032, -.038)], 18, M, DB)
    badge = own('trim').badge
    m.join(badge(M @ xf((0, -.012, .0005)), .52)); return m
def column():
    m = MB(); M = WM_; rbox(m, (0, -.012, -.140), (.088, .098, .150), .016, 3, M, DA); rbox(m, (0, -.036, -.165), (.062, .040, .130), .010, 2, M, DA); lathe(m, [(.021, -.21), (.021, -.47), (0, -.47)][::-1], 14, M, 'steel_black'); tube(m, app(M, [(0, 0, -.46), (0, 0, -.62)]), .009, 10, 'steel_bare')
    a = M[:3, 3] - WA * .60; tube(m, [a, __import__('common_' + LAYOUT).STEER], .008, 8, 'steel_bare'); st = {}
    for s, nm in ((-1, 'stalk_l'), (1, 'stalk_r')): q = MB(); P = smooth_path([(s * .040, .006, -.098), (s * .085, .010, -.092), (s * .150, .016, -.080)], n=8); tube(q, app(M, P), [.0042, .0044, .0050, .0058], 10, DB); T = P[-1] - P[-2]; lathe(q, [(.0062, -.004), (.0086, .002), (.0086, .022), (.0065, .026), (0, .0265)], 14, xf(app(M, [P[-1]])[0], M[:3, :3] @ unit(T)), DB); rbox(q, (.0086, 0, .012), (.001, .0025, .012), .0003, 1, xf(app(M, [P[-1]])[0], M[:3, :3] @ unit(T)), 'marking_white'); st[nm] = (q, app(M, [P[0]])[0])
    k = xf(app(M, [(.045, -.030, -.150)])[0], unit(M[:3, :3] @ V(1, 0, .55)), WA); lathe(m, [(.0185, -.03), (.0185, .012), (.0165, .015), (.0125, .015)], 20, k, DB); b = MB(); lathe(b, [(.0125, .013), (.0125, .0165), (.0110, .0180), (0, .0180)], 20, k, 'steel_zinc'); rbox(b, (0, 0, .0183), (.0018, .0090, .0010), .0003, 1, k, 'black_void'); return m, st, b, k
def key(k):
    m = MB(); o = rpoly([(-.012, .006, .003), (-.0125, .026, .006), (.0125, .026, .006), (.012, .006, .003)], .1); T = k @ np.array([[0, 0, 1, -.0022], [1, 0, 0, 0], [0, 1, 0, .018], [0, 0, 0, 1.]]); plate(m, o, .0044, [circle2((0, .021), .0035, 10)], T, .001, 'plastic_black'); rbox(m, (0, 0, .020), (.0022, .0085, .012), .0004, 1, k, 'steel_zinc'); P = app(k, [(0, .003, .042), (0, .006, .030), (0, .016, .012), (0, .022, -.012), (0, .020, -.030)]); return m
def pedals():
    o = {}
    for nm, x, w, py, pz, ay in (('pedal_clutch', -.440, .052, .628, .345, .705), ('pedal_brake', -.345, .058, .628, .345, .705)):
        m = MB(); top = V(x, ay, .560); pad = V(x, py - .012, pz); sweep(m, smooth_path([top, V(x, .695, .47), V(x, .668, .40), pad + V(0, .016, .004)], n=9), [(-.0035, -.011), (.0035, -.011), (.0035, .011), (-.0035, .011)], V(1, 0, 0), mat='steel_black'); M = xf(pad, unit(V(0, -.80, .60)), (1, 0, 0)); rbox(m, (0, 0, .000), (w, .046, .006), .002, 1, M, 'steel_black'); rbox(m, (0, 0, .0055), (w + .004, .050, .009), .003, 2, M, 'rubber_pedal'); [rbox(m, (0, v, .0105), (w - .010, .0038, .003), .0008, 1, M, 'rubber_pedal') for v in np.linspace(-.017, .017, 5)]
        lathe(m, [(0, -.018), (.011, -.018), (.011, .018), (0, .018)], 14, xf(top, (1, 0, 0)), 'steel_black'); o[nm] = (m, top)
    m = MB(); x = -.245; top = V(x, .735, .540); tube(m, smooth_path([top, V(x, .725, .46), V(x + .004, .706, .385), V(x + .004, .692, .345)], n=8), .0045, 8, 'steel_black'); M = xf(V(x + .004, .680, .318), unit(V(0, -.82, .57)), (1, 0, 0)); rbox(m, (0, 0, .003), (.044, .100, .008), .003, 2, M, 'rubber_pedal'); [rbox(m, (0, v, .0075), (.034, .0035, .002), .0006, 1, M, 'rubber_pedal') for v in np.linspace(-.040, .040, 9)]; o['pedal_throttle'] = (m, top)
    b = MB(); rbox(b, (-.392, .742, .565), (.170, .060, .070), .004, 1, None, 'steel_black'); return o, b
def on_tunnel(y):
    """Lifts and tilts what is drawn on the Pico's tunnel at y so that it stands on this car's tunnel."""
    a = math.atan(float(TUN(0, y + .06) - TUN(0, y - .06)) / .12); c, s = math.cos(a), math.sin(a); T = np.eye(4); T[1:3, 1:3] = [[c, -s], [s, c]]; T[:3, 3] = V(0, y, .197 + float(TUN(0, y))) - T[:3, :3] @ V(0, y, .315); return T
def levers():
    g = MB(); p = V(0, .250, .325); q = smooth_path([p, p + V(0, .004, .10), p + V(0, -.018, .19)], n=8); tube(g, q, .0055, 10, 'steel_black'); K = xf(q[-1], q[-1] - q[-2]); lathe(g, [(.008, -.030), (.013, -.018), (.0165, .0), (.0195, .014), (.0205, .024), (.0185, .034), (.0120, .0405), (0, .042)], 20, K, DB); lathe(g, [(.0125, .0408), (.0118, .0416), (0, .0424)], 18, K, 'face_knob'); u = g.p[-1]; L = app(np.linalg.inv(K), u['P'])[u['F']]; u['UV'] = L[..., :2] / .025 + .5
    lathe(g, [(.0, .075), (.0098, .072), (.018, .064), (.0165, .058), (.027, .050), (.0245, .043), (.038, .034), (.0350, .026), (.050, .014)][::-1], 20, xf(p + V(0, 0, -.012)), 'rubber'); bz = MB(); rbox(bz, (0, .250, .3305), (.128, .165, .012), .005, 2, None, DA)
    h = MB(); hp = V(0, -.085, .345); P = smooth_path([hp, hp + V(0, -.06, .016), hp + V(0, -.115, .040)], n=7); sweep(h, P, [(-.008, -.011), (.008, -.011), (.008, .011), (-.008, .011)], V(0, .2, 1), mat='steel_black'); d = unit(P[-1] - P[-2]); H_ = xf(P[-1], d, (1, 0, 0)); lathe(h, [(.0125, -.004), (.0145, .004), (.0135, .020), (.0148, .045), (.0140, .080), (.0155, .108), (.0125, .114), (.0065, .115)], 18, H_, DB); lathe(h, [(.0055, .112), (.0055, .124), (.0045, .1255), (0, .1255)], 12, H_, 'chrome'); b2 = MB(); rbox(b2, (0, -.105, .331), (.074, .150, .018), .007, 2, None, DA); G_, B_ = on_tunnel(.250), on_tunnel(-.105); return g.moved(G_), app(G_, [p])[0], bz.moved(G_), h.moved(B_), app(B_, [hp])[0], b2.moved(B_)
def soft(M, outline, h, thick, us, vs, mats, bulge=.012, r=.022, pipe=.0032, side='vinyl', bottom=True):
    """A stuffed pad. outline in local xy, h(ab) height of its top above z = 0, sides go down by thick. mats(ab) picks the cover."""
    m = MB(); o = ccw(A(outline)); F = Func(lambda ab: app(M, np.column_stack([ab, h(ab)])), 1); _, N = F(o.mean(0)[None]); F.sign = 1 if N[0] @ M[:3, 2] > 0 else -1; k = len(m.p); i = offset2(o, r * .9)
    panel(m, F, i, us=us, vs=vs, cell=.05, clear=.3, e=BUTT, mat='fabric_seat')
    out = MB()
    for q in m.p[k:]:
        c = q['UV'].mean(1); mt = mats(c)
        for n in np.unique(mt): w = mt == n; out.p.append(dict(q, F=q['F'][w], UV=q['UV'][w], N=q['N'][w], mat=str(n)))
    P, N = F(i); R = [P]; n2 = normals2(i)
    for a in (30, 60, 90): a = math.radians(a); R.append(app(M, np.column_stack([i - n2 * r * .9 * math.sin(a), h(i) - r * (1 - math.cos(a))])))
    z0 = h(i) - r; 
    for t in (.35, .7, 1.0): R.append(app(M, np.column_stack([i - n2 * (r * .9 + bulge * math.sin(t * math.pi)), lerp(z0, -thick + 0 * z0, t)])))
    g = MB(); grid(g, np.stack(R), cv=True, mat=side, ang=70); face(g.p[0], ('from', app(M, np.column_stack([o.mean(0)[None], [[-thick / 2]]]))[0])); out.join(g)
    if bottom: v, t = fill2(R[-1] @ M[:3, :2] - M[:3, 3] @ M[:3, :2] if False else (R[-1] - M[:3, 3]) @ M[:3, :2]); q = MB().add(app(M, np.column_stack([v, np.full(len(v), -thick)])), t, v[t], None, side); face(q.p[0], -M[:3, 2]); out.join(q)
    if pipe: Pp = app(M, np.column_stack([i - n2 * r * .9 * .72, h(i) - r * .22])); tube(out, Pp[::1], pipe, 5, side, closed=True)
    return out
def pleats(x, w, n, d):
    """n channels between -w and w, d deep at the seams."""
    p = 2 * w / n; u = (x + w) / p; f = np.abs(((u % 1) - .5) * 2); return np.where(np.abs(x) < w, -d * f ** 5, 0)
def seat():
    """Front seat, passenger side at x = +0.34, built around its own middle."""
    m = MB(); C = V(0, -.215, .385); M = xf(C, unit(V(0, -.10, 1)), (1, 0, 0)); w = .152; n = 5; seams = np.linspace(-w, w, n + 1); us = np.unique(np.round(np.r_[np.concatenate([[s - .011, s - .004, s + .004, s + .011] for s in seams]), (seams[1:] + seams[:-1]) / 2, -.212, -.19, .19, .212], 4)); bol = lambda x: .026 * sstep((np.abs(x) - w) / .040) * (1 - .55 * sstep((np.abs(x) - .200) / .035)); mt = lambda c: np.where(np.abs(c[:, 0]) < w, 'fabric_seat', 'vinyl')
    h = lambda ab: .075 + pleats(ab[:, 0], w, n, .009) + bol(ab[:, 0]) - .030 * sstep((ab[:, 1] - .14) / .13) ** 1.0 + .012 * np.cos(ab[:, 1] * 6) - .006 * (1 - sstep((np.abs(ab[:, 1] - .105) - .003) / .008)) * (np.abs(ab[:, 0]) < w)
    vs = np.r_[-.20, -.15, -.10, -.05, 0, .05, .085, .095, .102, .108, .115, .125, .15, .175, .20, .222]; m.join(soft(M, rpoly([(-.238, -.245, .05), (.238, -.245, .05), (.238, .255, .06), (-.238, .255, .06)], .035), h, .045, us, vs, mt))
    B = xf(C + V(0, -.245, .035), unit(V(0, .925, .38)), (1, 0, 0)); ht = .59
    hb = lambda ab: .055 + pleats(ab[:, 0], w, n, .009) * (1 - sstep((ab[:, 1] - .40) / .02)) + bol(ab[:, 0]) * (1 - .8 * sstep((ab[:, 1] - .36) / .12)) + .014 * np.exp(-((ab[:, 1] - .16) / .11) ** 2) - .006 * (1 - sstep((np.abs(ab[:, 1] - .415) - .003) / .008)) * (np.abs(ab[:, 0]) < w) - .012 * sstep((ab[:, 1] - .45) / .12)
    B[:3, :3] = B[:3, :3] if (B[:3, 1] @ V(0, 0, 1)) > 0 else B[:3, :3] @ np.diag([-1, -1, 1.]); vs = np.r_[.045, .09, .14, .19, .24, .29, .34, .385, .398, .407, .4125, .4175, .425, .437, .47, .51, .545]; m.join(soft(B, rpoly([(-.232, .0, .05), (.232, .0, .05), (.238, .36, .2), (.205, ht, .075), (-.205, ht, .075), (-.238, .36, .2)], .035), hb, .040, us, vs, mt, side='vinyl'))
    # headrest on two posts
    H_ = B @ xf((0, ht + .105, -.005)); hh = lambda ab: .040 + .010 * np.cos(ab[:, 0] * 9) * np.cos(ab[:, 1] * 14); m.join(soft(H_, rpoly([(-.128, -.070, .04), (.128, -.070, .04), (.120, .072, .045), (-.120, .072, .045)], .035), hh, .045, np.linspace(-.09, .09, 7), np.linspace(-.04, .04, 4), lambda c: np.full(len(c), 'fabric_seat'), side='vinyl'))
    for s in (-1, 1): tube(m, app(B, [(s * .055, ht - .02, -.004), (s * .055, ht + .05, -.004)]), .0055, 8, 'chrome'); lathe(m, [(.012, -.002), (.012, .005), (.0065, .007)], 12, xf(app(B, [(s * .055, ht - .001, -.004)])[0], B[:3, 1]), DB)
    # hinge covers, knob, frame, runners
    for s in (-1, 1): rbox(m, C + V(s * .250, -.225, .005), (.022, .110, .100), .009, 3, None, DB); rbox(m, C + V(s * .205, .0, -.056), (.026, .44, .024), .003, 1, None, 'steel_black'); rbox(m, C + V(s * .205, -.02, -.120), (.040, .50, .016), .003, 1, None, 'steel_black'); rbox(m, C + V(s * .205, -.02, -.106), (.024, .46, .016), .002, 1, None, 'steel_zinc'); [rbox(m, C + V(s * .205, y, -.081), (.022, .05, .040), .003, 1, None, 'steel_black') for y in (-.17, .15)]
    lathe(m, [(.026, 0), (.026, .014), (.022, .018), (0, .018)], 18, xf(C + V(.261, -.215, .010), (1, 0, 0)), DB); tube(m, [C + V(-.20, .235, -.085), C + V(-.20, .285, -.080), C + V(.20, .285, -.080), C + V(.20, .235, -.085)], .005, 8, 'steel_black', ds=.03); return m
def bench():
    c = MB(); b = MB(); w = .455; n = 9; seams = np.r_[np.linspace(-w, -.045, 6), np.linspace(.045, w, 6)]; us = np.unique(np.round(np.r_[np.concatenate([[s - .010, s - .003, s + .003, s + .010] for s in seams]), (seams[1:] + seams[:-1]) / 2, -.475, .475], 4))
    def pl(x): 
        a = np.abs(x); u = (a - .045) / ((w - .045) / 5); f = np.abs(((u % 1) - .5) * 2); return np.where((a > .045) & (a < w), -.009 * f ** 5, 0)
    mt = lambda c_: np.where((np.abs(c_[:, 0]) < w) & (np.abs(c_[:, 0]) > .045), 'fabric_seat', 'vinyl'); M = xf(V(0, -.735, .400), unit(V(0, -.13, 1)), (1, 0, 0)); h = lambda ab: .062 + pl(ab[:, 0]) + .012 * np.cos(ab[:, 0] * 7) ** 2 - .028 * sstep((ab[:, 1] - .12) / .12)
    c.join(soft(M, rpoly([(-.492, -.235, .03), (.492, -.235, .03), (.492, .235, .05), (-.492, .235, .05)], .04), h, .030, us, np.r_[-.19, -.12, -.05, .02, .09, .13, .17, .20], mt)); B = xf(V(0, -.975, .405), unit(V(0, .93, .36)), (1, 0, 0)); B[:3, :3] = B[:3, :3] if (B[:3, 1] @ V(0, 0, 1)) > 0 else B[:3, :3] @ np.diag([-1, -1, 1.])
    h = lambda ab: .050 + pl(ab[:, 0]) + .012 * np.exp(-((ab[:, 1] - .17) / .12) ** 2); b.join(soft(B, rpoly([(-.488, 0, .03), (.488, 0, .03), (.488, .47, .05), (-.488, .47, .05)], .04), h, .030, us, np.r_[.05, .11, .17, .23, .29, .35, .41], mt)); q = MB(); G = app(B, [(x, y, -.0315) for x in (-.47, .47) for y in (.02, .45)]).reshape(2, 2, 3); sheet(q, G, -B[:3, 2], 0, CA); b.join(q)
    for s in (-1, 1): lathe(b, [(.013, 0), (.013, .006), (.009, .012), (.009, .020), (.012, .024), (0, .026)], 12, xf(app(B, [(s * .46, .475, .01)])[0], B[:3, 1]), DB)
    return c, b
def belts():
    """Straps, guides, tongues and buckles; right side. The post is the rear edge of the door."""
    m = MB(); X = lambda y, z: float(smooth_side(y, z)) - .076; Z = DR.z; k_ = .530 if DOORS == 2 else .587; Y = lambda y: y + (YE + k_);          # behind the door, or on the post between two doors
    S_ = lambda x, y, z: V(RM.x(x), Y(y), RM.z(z)); pr = [(-.0235, -.0006), (.0235, -.0006), (.0235, .0006), (-.0235, .0006)]
    top = V(X(Y(-.585), Z(1.12)), Y(-.585), Z(1.120)); P = [top + V(-.012, .004, -.006), V(X(Y(-.587), Z(.85)) - .012, Y(-.589), Z(.85)), V(X(Y(-.59), Z(.60)) - .016, Y(-.592), Z(.60)), S_(.600, -.592, .42), S_(.602, -.592, .330)]; sweep(m, smooth_path(P, n=14), pr, V(1, 0, 0), mat='webbing'); M = xf(top, (-1, 0, 0), (0, 1, 0)); plate(m, rpoly([(-.034, -.022, .010), (.034, -.022, .010), (.026, .030, .012), (-.026, .030, .012)], .1), .006, [rpoly([(-.026, -.014, .003), (.026, -.014, .003), (.026, -.007, .003), (-.026, -.007, .003)], .1)], M @ xf((0, 0, .004)), .0015, DB); hexhead(m, M @ xf((0, .012, .010)), .017, .006, 'chrome', False)
    tg = V(X(Y(-.587), Z(.80)) - .016, Y(-.589), Z(.80)); T = xf(tg, (-1, 0, 0), (0, 1, 0)); plate(m, rpoly([(-.030, -.012, .005), (.030, -.012, .005), (.030, .016, .006), (-.030, .016, .006)], .1), .005, (), T @ xf((0, 0, -.002)), .0015, DB); plate(m, rpoly([(-.011, -.040, .003), (.011, -.040, .003), (.011, -.010), (-.011, -.010)], .1), .0025, [rpoly([(-.006, -.033, .001), (.006, -.033, .001), (.006, -.027, .001), (-.006, -.027, .001)], .1)], T, .0005, 'chrome')
    rbox(m, S_(.600, -.592, .300), (.040, .072, .085), .006, 2, None, DB); P = [V(X(Y(-.587), Z(.80)) - .017, Y(-.585), Z(.793)), V(X(Y(-.587), Z(.6)) - .022, Y(-.572), Z(.56)), S_(.590, -.520, .30), S_(.585, -.470, .262)]; sweep(m, smooth_path(P, n=10), pr, V(1, 0, 0), mat='webbing'); hexhead(m, xf(S_(.612, -.470, .262), (-1, 0, 0)), .017, .008, 'chrome', True)
    sweep(m, smooth_path([RM.v(.100, -.375, .335), RM.v(.092, -.335, .40), RM.v(.086, -.300, .455)], n=7), [(-.011, -.003), (.011, -.003), (.011, .003), (-.011, .003)], V(1, 0, 0), mat=DB); Bk = xf(RM.v(.082, -.278, .492), unit(V(-.10, .5, .86)), (0, 1, 0)); rbox(m, (0, 0, -.004), (.046, .020, .066), .005, 2, Bk, DB); rbox(m, (0, 0, .029), (.026, .012, .008), .002, 1, Bk, 'cable_red'); return m
def hatch_edge():
    """Upper edge of the frame of the hatch in the middle, y as seen from inside."""
    h = ccw(hatch_loop(.05)); j = np.argmax(h[:, 1] - np.abs(h[:, 0]) * .2); p, n = HATCH((h[j] + normals2(h)[j] * .0205)[None]); return float((p - n * .058)[0, 1]) + .002
def lining():
    """Headliner, visors, mirror, dome lamp, grab handle."""
    m = MB(); C = Rev(ROOFC, .030); y1, y0, x0, x1 = RF.y(.268), RF.y(-1.392), RF.x(.548), RF.x(.53); y0 = min(y0, float(Rev(BACK, .024)(np.array([[0, back_window(.05)[:, 1].max() + .060]]))[0][0, 1]) - .012) if LID == 'trunk' and 'BACK' in globals() else y0; yh = hatch_edge() if LID == 'hatch' else y0; y0 = yh if 0 < y0 - yh < .08 else y0; q = np.linspace(y0, y1, 26); px = lambda q: x0 + 0 * q; xs = np.linspace(x1, -x1, 18)[1:-1]; o = np.vstack([np.stack([px(q), q], 1), np.stack([xs, y1 + .030 * (1 - (xs / x1) ** 2)], 1), np.stack([-px(q), q], 1)[::-1], np.stack([np.linspace(-x1, x1, 18)[1:-1], np.full(16, y0)], 1)]); vs = RF.y(np.unique(np.round(np.r_[np.linspace(-1.36, .24, 18), -1.0, -.995, -1.005, -.5, -.495, -.505, .0, .005, -.005], 4)))
    L = Func(lambda ab: C(ab)[0] + V(0, 0, -.006) * (1 - np.minimum.reduce([np.abs(np.sin((ab[:, 1:2] + 0) * np.pi / .5))[:, 0] ** .35, 0 * ab[:, 0] + 1])[:, None] * 1.0) * -1, 1); L.sign = 1; _, N = L(np.array([[0, -.3]])); L.sign = 1 if N[0][2] < 0 else -1
    panel(m, L, o, us=RF.x(np.linspace(-.52, .52, 15)), vs=vs, cell=.06, e=edge(gap=0, r=.006, fold=.010), mat='headliner')
    v = MB()
    for s in (-1, 1): c = RF.v(s * .290, .225, 1.306); M = xf(c, unit(V(0, -.42, -1)), (1, 0, 0)); v.join(soft(M, rpoly([(-.185, -.070, .02), (.185, -.070, .02), (.185, .060, .03), (-.185, .060, .03)], .05), lambda ab: .006 + 0 * ab[:, 0], .008, None, None, lambda c: np.full(len(c), 'headliner'), bulge=.002, r=.006, pipe=0, side='headliner')); tube(v, app(M, [(s * .18, .055, -.002), (s * .205, .058, -.010)]), .005, 8, DB); tube(v, app(M, [(-s * .19, .055, -.002), (-s * .165, .055, -.002)]), .005, 8, DB)
    # inside mirror on a stalk glued to the glass
    P, N = SCREEN(np.array([[0, RF.z(1.275)]]), -.011); r = MB(); a = P[0]; lathe(r, [(.017, 0), (.017, .004), (.012, .008), (0, .008)], 16, xf(a, -N[0]), DB); c = a + V(.0, -.075, -.036); tube(r, [a - N[0] * .004, a + V(0, -.040, -.014), c + V(0, .010, .004)], .0055, 8, DB, ds=.012); d = unit(V(-.20, -1, -.10)); M = xf(c, d, (1, 0, 0)); o = rpoly([(-.115, -.028, .024), (.115, -.028, .024), (.115, .028, .024), (-.115, .028, .024)], .04); plate(r, o, .016, (), M @ xf((0, 0, -.014)), .005, DB); g = MB(); plate(g, offset2(ccw(o), .0045), .0006, (), M @ xf((0, 0, .002)), .0001, 'mirror', False)
    P, N = C(np.array([[0, RF.y(-.120)]])); D = xf(P[0], N[0], (1, 0, 0)); rbox(r, (0, 0, .006), (.110, .052, .012), .004, 2, D, 'plastic_ivory'); l = MB(); rbox(l, (.012, 0, .012), (.074, .038, .012), .005, 2, D, 'lens_milk'); rbox(r, (-.044, 0, .0135), (.010, .016, .005), .0015, 1, D, 'plastic_ivory')
    for q in (RF.y(-.18),): P, N = C(np.array([[RF.x(.520), q + .07], [RF.x(.520), q - .07]])); h = [P[0], P[0] + N[0] * .020 + V(-.006, -.012, 0), P[1] + N[1] * .020 + V(-.006, .012, 0), P[1]]; tube(r, smooth_path(h, n=13), .0075, 9, DB); [rbox(r, (0, 0, .003), (.022, .030, .010), .003, 1, xf(P[i], N[i], (1, 0, 0)), DB) for i in (0, 1)]
    return m, v, r, g, l
def pillars():
    """Plastic covers: A pillar and header, B pillar with quarter window frame. Right side."""
    m = MB(); pillar_a(m); kick(m); header(m); rear_molding(m); (rear_frame(m) if LID == 'hatch' and DOORS == 2 and getattr(own('dash'), 'pillars', pillars) is pillars else 0); return m          # a car with pillars() of its own closes the rear itself
def pillar_a(m):
    n = 14; Z = DR.z; z = np.linspace(Z(.900), Z(1.318), n); g = .016; xg = XS(z) - g - .006 * sstep((z - Z(1.28)) / .05); a, N = SCREEN(np.stack([xg, z], 1), -.013); d = ccw(door_loop(.03)); nn = normals2(d); k = (d[:, 1] > Z(.905)) & (d[:, 0] > PILLAR - .04); q = d[k]; o = np.argsort(q[:, 1]); q = q[o]; nk = nn[k][o]; q = q + nk * .0160; zq = np.linspace(q[0, 1], q[-1, 1], n); q = np.stack([np.interp(zq, q[:, 1], q[:, 0]), zq], 1); b = np.column_stack([smooth_side(q[:, 0], q[:, 1]) - .074, q])
    mid = (a + b) / 2 + V(-.022, -.016, -.006); sheet(m, rows(a + V(.004, .002, 0), a + V(-.003, -.010, -.002), lerp(a, mid, .6) + V(-.006, -.006, 0), mid, lerp(b, mid, .5) + V(-.010, .001, 0), b + V(-.009, .001, 0), b + V(-.002, .002, 0)), V(-1, -1, -.2), 0, 'plastic_trim', 50)
def kick(m, z1=.740):
    """Plastic panel in the footwell, from the front edge of the door opening in to the carpet. Without it one looks into the fender."""
    L = DGAP(); q = L + normals2(L) * .0172; k = (q[:, 0] > YD - .052) & (q[:, 1] < DR.z(z1)); q = q[k]; q = q[np.argsort(q[:, 1])]; y, z = q.T; n = len(q); xs = smooth_side(y, z); yk = 0 * y + YD - .0172; cx = RM.x(np.interp(z, [.232, .40, .62, .80], [.622, .628, .640, .646]))
    if (xs - .090 < cx).any(): return                                   # a narrow car: the carpet reaches the flange
    z3 = z.copy(); z3[0] = RM.z(.222); C = lambda x, y_, zz: np.stack([x, y_, zz], 1)
    sheet(m, rows(C(xs - .0765, y + .0020, z), C(xs - .0815, y - .0012, z), C(xs - .0850, y + .0010, z), C(lerp(xs - .085, cx, .55), lerp(y, yk, .7) + .010, lerp(z, z3, .5)), C(cx + .006, yk + .030, z3), C(cx - .0040, yk + .046, z3), C(cx - .0050, yk + .100, z3), C(cx + .002, yk + .104, z3)), V(-1, -.5, 0), 0, 'plastic_trim', 50)
def header(m, y0=PILLAR + .005, y1=None):
    """Above the door."""
    y = np.linspace(y0, YE - .015 if y1 is None else y1, 15); zt = np.array([float(RAIL_ROOF(min(v, PILLAR))) - .027 - .0150 for v in y]); xb = smooth_side(y, zt) - .072; P, _ = ROOFC(np.stack([0 * y + RF.x(.535), y], 1), -.031); sheet(m, rows(np.stack([xb, y, zt], 1), np.stack([xb - .010, y, zt + .002], 1), np.stack([xb - .017, y, zt + .010], 1), P + V(.0, 0, -.002)), V(-1, 0, -.6), 0, 'headliner', 60)
def molding_end():
    """Rear edge of the molding round the quarter window in a car with two doors, y at height z."""
    return lambda z: np.interp(z, DR.z(np.array([.60, .92, 1.28])), RM.y(np.array([-1.50, -1.485, -1.345])))
def rear_frame(m):
    """Two doors and a hatch: the strip between quarter window and headliner, and the pillar from the molding to the frame of the hatch. Without them one looks out through the body."""
    header(m, YE - .012, float(RM.y(-1.390))); over_window(m, YE + .022, float(RM.y(-1.375))); h = ccw(hatch_loop(.05)); n = normals2(h); i = (h[:, 0] > .3) & (h[:, 1] > .60); p, n_ = HATCH(h[i] + n[i] * .0205); p = p - n_ * .058; p = p[np.argsort(p[:, 2])]; p = p[np.r_[1, np.diff(p[:, 2])] > 1e-4]
    k = p[:, 0] > p[:, 0].max() - .11; z = np.linspace(RM.z(.850), p[k, 2].max(), 12); p = np.stack([np.interp(z, p[:, 2], p[:, j]) for j in range(3)], 1); o = Rev(SIDE, .0625)(np.stack([molding_end()(z) + .012, z], 1))[0]
    sheet(m, rows(o, lerp(o, p, .5) + V(.004, -.004, 0), p), V(-1, 1, 0), 0, 'plastic_trim', 60)
def over_window(m, y0, y1, d=.062):
    """Closes the slit between the strip under the headliner and the molding of the window below it, whose upper edge lies less than d under the roof line."""
    y = np.linspace(y0, y1, 12); t = np.array([float(RAIL_ROOF(min(v, PILLAR))) for v in y]); a = np.stack([smooth_side(y, t - .042) - .0715, y, t - .0410], 1); sheet(m, rows(a, Rev(SIDE, .0625)(np.stack([y, t - d], 1))[0]), V(-1, 0, -.3), 0, 'plastic_trim', 60)
def rear_molding(m, yj=None, yr=None, z6=.60, top=None):
    """From the last door back to the rear window or the hatch: one molding with the quarter window in it. yj(z), yr(z): its front and rear edge, z6 the lower one."""
    Z = DR.z; C = Rev(SIDE, .064); qw = ccw(quarter_window(.035)); yj = yj or (lambda z: np.interp(z, [Z(.62), Z(.90), Z(1.29)], [YE - .004 + .0145, YE + .0145, YE + .038 + .0105])); z6 = Z(z6); zz = np.linspace(z6, Z(1.275), 12); hz = np.linspace(Z(1.283), z6, 13); yr = yr or (lambda z: np.interp(z, [z6, Z(.92), Z(1.28)], RM.y(np.array([-1.50, -1.485, -1.345])))); top = top or [(v, float(RAIL_ROOF(v)) - .050) for v in np.linspace(YE + .030, RM.y(-1.335), 13)]
    o = np.vstack([np.stack([yj(zz), zz], 1), top, np.stack([yr(hz), hz], 1)[1:], np.stack([np.linspace(RM.y(-1.50) if DOORS == 2 else float(yr(z6)), YE + .010 if DOORS == 2 else float(yj(z6)), 14)[1:-1], 0 * np.linspace(0, 1, 12) + z6], 1)]); u_ = np.linspace(RM.y(-1.46), YE - .030, 18) if DOORS == 2 else np.linspace(o[:, 0].min() + .015, o[:, 0].max() - .015, 12); panel(m, C, o, [(offset2(qw, .004), edge(gap=0, r=.005, fold=.050))], us=u_, vs=Z(np.r_[.64, .72, .80, .86, .90, 1.0, 1.1, 1.2, 1.26]), e=edge(gap=0, r=.004, fold=.012), mat='plastic_trim')
def quarter():
    """Side of the back seat: carpeted box over the wheel housing with an armrest; lower B pillar. Right side."""
    m = MB(); y = np.linspace(-.545, -.955, 10); G = rows(*[np.stack([0 * y + x, y, 0 * y + z], 1) for x, z in ((.575, .245), (.520, .30), (.508, .36), (.506, .575), (.510, .592), (.522, .600), (.728, .606))]); sheet(m, G, V(-1, 0, .3), 0, 'vinyl', 40); e = [(x, z) for x, z in ((.575, .245), (.520, .30), (.508, .36), (.506, .575), (.510, .592), (.522, .600), (.728, .604), (.728, .245))]; plate(m, A(e), .002, (), np.array([[1, 0, 0, 0], [0, 0, -1, -.544], [0, 1, 0, 0], [0, 0, 0, 1.]]) , .0004, 'vinyl', True); rbox(m, (.560, -.77, .612), (.075, .25, .020), .008, 3, None, DB); lathe(m, [(.024, 0), (.024, .008), (.020, .011), (0, .009)], 18, xf((.575, -.905, .604)), DB)
    y = np.linspace(-.955, -1.10, 4); sheet(m, rows(*[np.stack([0 * y + x, y, 0 * y + z], 1) for x, z in ((.497, .36), (.497, .62), (.510, .636), (.722, .640))]), V(-1, 0, .3), 0, 'vinyl', 40); return m
def sill_trim(y0=.640, y1=-.515):
    m = MB(); y = DR.y(np.linspace(y0, y1, 12)); Z = DR.z; x = smooth_side(y, 0 * y + Z(.262)); G = rows(np.stack([x - .046, y, 0 * y + Z(.2800)], 1), np.stack([x - .048, y, 0 * y + Z(.2835)], 1), np.stack([x - .066, y, 0 * y + Z(.2840)], 1), np.stack([x - .088, y, 0 * y + Z(.2825)], 1), np.stack([x - .094, y, 0 * y + Z(.276)], 1), np.stack([x - .100, y, 0 * y + Z(.225)], 1)); sheet(m, G, V(-.4, 0, 1), 0, DB, 34)
    xc = float(RM.x(.615)) - .006; z = float(RM.z(.2220))
    if getattr(own('dash'), 'carpet', carpet) is carpet and (x - .100 > xc).all(): sheet(m, rows(np.stack([x - .0995, y, 0 * y + Z(.230)], 1), np.stack([x - .1005, y, 0 * y + z], 1), np.stack([0 * y + xc, y, 0 * y + z], 1)), V(0, 0, 1), 0, DB, 34)          # down to the carpet: no slit beside it
    return m
def card():
    """Right door card with armrest, pocket, handle and speaker; winder and lock knob apart."""
    m = MB(); off = .0830; Y, Z = DR.y, DR.z; z6, z8 = Z(.600), Z(.835); ch = Func(lambda ab: np.stack([smooth_side(ab[:, 0], ab[:, 1]) - off - .004 * (1 - sstep((np.abs(ab[:, 1] - z6) - .003) / .006)) * -1 * 0 - lerp(0, .006, sstep((ab[:, 1] - Z(.56)) / .04)), ab[:, 0], ab[:, 1]], 1), 1); _, N = ch(np.array([[0, .7]])); ch.sign = 1 if N[0][0] < 0 else -1; o = rpoly(DR.yz([(.605, .305, .03), (.605, .868, .02), (-.480, .876, .02), (-.480, .305, .035)]), .05); k = len(m.p)
    panel(m, ch, o, us=Y(np.linspace(-.45, .575, 20)), vs=Z(np.r_[.33, .38, .43, .48, .53, .555, .565, .575, .585, .595, .605, .64, .69, .74, .79, .835]), e=edge(gap=0, r=.004, fold=.006), mat='vinyl'); ins = lambda c: (c[:, 1] > z6) & (c[:, 1] < z8); out = MB()
    for i, q in enumerate(m.p):
        c = q['UV'].mean(1); w = ins(c) if i < 2 else np.zeros(len(c), bool)
        for sel, mt in ((w, 'fabric_seat'), (~w, 'vinyl')):
            if sel.any(): out.p.append(dict(q, F=q['F'][sel], UV=q['UV'][sel], N=q['N'][sel], mat=mt))
    m = out
    for z in (z6, z8): y = Y(np.linspace(.590, -.466, 12)); sweep(m, np.stack([ch(np.stack([y, 0 * y + z], 1), .0005)[0]])[0], [(-.004, 0), (.004, 0), (.0025, .0028), (-.0025, .0028)], V(-1, 0, 0), mat=DB)
    P, _ = ch(np.array([[Y(-.09), Z(.660)]])); p = P[0]                                 # armrest with a pull
    ar = lambda Q_: Q_ + np.stack([.010 * (Q_[:, 1] / .17) ** 2, 0 * Q_[:, 0], .010 * (Q_[:, 1] / .17)], 1); rbox(m, p + V(-.034, 0, -.012), (.068, .36, .046), .015, 3, None, 'vinyl', taper=ar); tube(m, smooth_path([p + V(-.010, .175, .000), p + V(-.046, .215, .030), p + V(-.046, .275, .085), p + V(-.006, .305, .110)], n=11), .0105, 10, DB)
    P, _ = ch(np.array([[Y(.02), Z(.770)]])); H_ = xf(P[0], (-1, 0, 0), (0, 1, 0)); plate(m, rpoly([(-.056, -.028, .010), (.056, -.028, .010), (.056, .028, .010), (-.056, .028, .010)], .1), .006, [rpoly([(-.046, -.019, .008), (.046, -.019, .008), (.046, .019, .008), (-.046, .019, .008)], .1)], H_, .0018, DB, False); q = MB(); i = rpoly([(-.046, -.019, .008), (.046, -.019, .008), (.046, .019, .008), (-.046, .019, .008)], .1); plate(q, i, .0002, (), H_, .0001, 'black_void', False); m.join(q); lv = MB(); rbox(lv, (.004, 0, .0055), (.074, .017, .007), .003, 2, H_, 'chrome')
    # pocket along the lower edge, speaker in front
    y0, y1 = Y(.16), Y(-.42); z3 = Z(.335) - .335; yy = np.linspace(y0, y1, 9); X_ = lambda z: ch(np.stack([yy, 0 * yy + z], 1))[0][:, 0]; G = rows(np.stack([X_(.335 + z3), yy, 0 * yy + .335 + z3], 1), np.stack([X_(.335 + z3) - .040, yy, 0 * yy + .345 + z3], 1), np.stack([X_(.335 + z3) - .048, yy, 0 * yy + .36 + z3], 1), np.stack([X_(.44 + z3) - .052, yy, 0 * yy + .445 + z3], 1), np.stack([X_(.44 + z3) - .048, yy, 0 * yy + .4495 + z3], 1), np.stack([X_(.44 + z3) - .044, yy, 0 * yy + .445 + z3], 1), np.stack([X_(.36 + z3) - .040, yy, 0 * yy + .362 + z3], 1)); sheet(m, G[:5], ('from', V(.70, (y0 + y1) / 2, .40 + z3)), 0, DB, 36); sheet(m, G[4:], V(1, 0, .2), 0, DB, 36)
    for y_, d in ((y0, 1), (y1, -1)): i = 0 if d > 0 else -1; e = G[[0, 1, 2, 3, 4], i]; e = np.vstack([e, [[X_(.45 + z3)[i] + .002, y_, .4495 + z3]]]); v, t = fill2(e[:, [0, 2]]); q = MB().add(np.column_stack([v[:, 0], np.full(len(v), y_), v[:, 1]]), t, v[t], None, DB); q.join(copy_(q).flip()); m.join(q)
    P, _ = ch(np.array([[Y(.420), Z(.435)]])); S_ = xf(P[0], (-1, 0, 0), (0, 1, 0)); lathe(m, [(.072, 0), (.072, .006), (.068, .009), (.062, .008), (.060, .0055)], 36, S_, DB); [lathe(m, [(r + .0022, .0045), (r + .0016, .0066), (r - .0016, .0066), (r - .0022, .0045)], 32, S_, DB) for r in (.054, .044, .034, .024)]; lathe(m, [(.0125, .004), (.012, .007), (0, .008)], 16, S_, DB); lathe(m, [(.060, .0035), (0, .0035)], 24, S_, 'black_void')
    P, _ = ch(np.array([[Y(.270), Z(.690)]])); W_ = xf(P[0], (-1, 0, 0), (0, 0, 1)); wd = MB(); lathe(wd, [(.024, .001), (.023, .006), (.014, .012), (.0125, .026), (.0105, .029), (0, .029)], 18, W_, DB); rbox(wd, (.048, 0, .0235), (.110, .018, .008), .0035, 2, W_, DB); lathe(wd, [(.006, .026), (.010, .030), (.0112, .044), (.0095, .050), (0, .051)], 14, W_ @ xf((.092, 0, 0)), DB)
    y_ = Y(-.440); P = V(float(smooth_side(y_, Z(.9))) - .032, y_, Z(.899)); kn = MB(); lathe(kn, [(.0035, -.02), (.0035, .006), (.0052, .010), (.0058, .030), (.0040, .0345), (0, .035)], 10, xf(P), DB); return m, lv, H_, wd, W_, kn, P
def copy_(m): o = MB(); o.p = [dict(q) for q in m.p]; return o
def shelf():
    m = MB(); o = rpoly([(-.56, -1.125, .02), (.56, -1.125, .02), (.575, -1.30, .02), (.555, -1.575, .03), (-.555, -1.575, .03), (-.575, -1.30, .02)], .08); plate(m, o, .012, (), xf((0, 0, .872)), .004, CA); 
    for s in (-1, 1): rbox(m, (s * .30, -1.37, .884), (.18, .13, .005), .002, 1, None, DB); [rbox(m, (s * .30, -1.425 + i * .018, .8875), (.165, .008, .003), .001, 1, None, DB) for i in range(7)]
    return m
def trunk():
    b = MB(); o = rpoly([(-.475, -1.020, .02), (.475, -1.020, .02), (.485, -1.20, .02), (.495, -1.53, .03), (.575, -1.56, .02), (.560, -1.650, .02), (-.560, -1.650, .02), (-.575, -1.56, .02), (-.495, -1.53, .03), (-.485, -1.20, .02)], .08); plate(b, o, .008, (), xf((0, 0, .426)), .003, CA); return b
def heater_core():
    """Heater box behind the center block, seen from the footwells, with its two pipes to the bulkhead."""
    m = MB(); c = V(.02, .690, .560); rbox(m, c, (.230, .130, .180), .012, 2, None, 'plastic_black'); rbox(m, c + V(0, -.004, .012), (.238, .110, .012), .003, 1, None, 'plastic_black'); rbox(m, c + V(.060, -.060, -.020), (.080, .030, .070), .006, 2, None, 'plastic_black')
    for x in (.120, .170): tube(m, smooth_path([V(c[0] + .10, .70, .60 + (x - .12) * .5), V(x - .01, .74, .625), V(x, .800, .640)], n=8), .0085, 9, 'alloy_dull')
    return m
def uvfit_(m, w, h, o=(0, 0)):
    q = [x for x in m.p if x['mat'].startswith('face')][0]; q['UV'] = (q['UV'] - A(o)) / V(w, h) + .5
