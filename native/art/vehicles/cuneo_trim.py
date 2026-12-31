"""What is bolted to the outside of the Cuneo: black band and skirts, dark tail panel with bar lamps, pop-up lamps, slats, glass and rubber."""
from common_trim import *
from cuneo_shape import *
from cuneo_skin import W, YT, nose_holes, tail_holes, lid_hole, slot_loop, gills, flap_loop, FLAP
from kit import *
import kit
kit.UVSCALE.update(leather_dark=kit.GRAIN)                                        # meters per repeat: without it the grain is as coarse as crumpled paper
LOOK = {'vinyl': dict(ntex='grain_n', ns=.8, c=(.36, .215, .110), r=.52), 'fabric_seat': dict(tex='fabric_seat', c=(.36, .215, .110), r=.60), 'leather_dark': dict(ntex='grain_n', ns=.9, c=(.026, .024, .023), r=.60), 'plastic_dash_top': dict(ntex='grain_n', ns=1.0, c=(.020, .019, .018), r=.80), 'plastic_trim': dict(ntex='grain_n', ns=.45, c=(.026, .026, .027), r=.62), 'headliner': dict(ntex='pile_n', ns=.4, c=(.085, .075, .066), r=.95), 'carpet': dict(tex='carpet', ntex='pile_n', ns=1.0, c=(.050, .036, .028), r=1),
        'face_gauges': dict(tex='face_gauges', c=(.03, .03, .03), r=.55), 'face_radio': dict(tex='face_radio', c=(.03, .03, .03), r=.4), 'mesh_black': dict(c=(.012, .012, .013), r=.75), 'alloy_wheel': dict(c=(.60, .61, .62), m=.75, r=.36), 'alloy_dark': dict(c=(.060, .062, .066), m=.5, r=.5), 'enamel_green': dict(c=(.02, .16, .08), r=.3)}
MXX = V(-1, 1, 1)
RING = Chart(body, SIDE.rays, 1.2)
def ring_path(front, z, off, w0, n=30):
    """Round the nose or the tail at height z: from a wheel opening to the one on the other side, off the body by off."""
    y = YA if front else float(YB(z)); d = 1 if front else -1; c = y + d * (Q + float(S(y, z)) - .17); k = np.r_[W(0, .055, 3)[:-1], W(.055, .24, 11), W(.27, 1, 10)]; w = np.r_[W(w0, y, 7)[:-1], y + (c - y) * k]
    P, N = RING(np.stack([w, np.full(len(w), z)], 1)); n_ = unit(N * [1, 1, 0]); P = P + n_ * off; P[:, 2] = z; P[-1, 0] = 0; H_ = P; return np.vstack([H_, H_[::-1][1:] * MXX])
def bar(P, prof, out, mat='plastic_black', ang=50):
    """A molding round the car: prof is (out, height)."""
    m = MB(); T, Sd, U = frames(P, V(0, 0, 1)); i = len(P) // 4; sg = 1 if Sd[i] @ (P[i] - V(0, out, P[i][2])) > 0 else -1; sweep(m, P, ccw(A(prof) * [sg, 1]), V(0, 0, 1), mat=mat, ang=ang); return m
BZ = .3600                             # height of the black band round nose and tail
def bumpers(front):
    """Black band all round, and under it the lip of the nose or the valance of the tail."""
    w0 = (YF + ARCH_R + .012) if front else (YR - ARCH_R - .012); P = ring_path(front, BZ, 0, w0); q = rpoly([(-.004, -.0260), (.0100, -.0260, .004), (.0185, -.0130, .006), (.0185, .0130, .006), (.0100, .0260, .004), (-.004, .0260)], .1, arc=2); m = bar(P, q, 1.2 if front else -1.2)
    z = .200 if front else .252; P = ring_path(front, z, 0, w0); q = [(-.010, .006), (.0050, .006), (.0110, -.004), (.0150, -.046), (.0120, -.052), (-.012, -.052)] if front else [(-.012, .004), (.0040, .004), (.0090, -.004), (-.008, -.074), (-.020, -.078), (-.030, -.076)]
    if front: m.join(bar(P, q, 1.2, 'plastic_trim')); return m
    k = np.abs(P[:, 0]) > .175; i = np.nonzero(k)[0]; j = np.nonzero(np.diff(i) > 1)[0][0]; a = P[i[:j + 1]]; cut = V(.150, float(np.interp(.150, np.sort(np.abs(P[:, 0])), P[np.argsort(np.abs(P[:, 0])), 1])), z); a = np.vstack([a, cut]) if a[-1, 0] > 0 else np.vstack([a, cut * MXX])
    for g in (a, (a * MXX)[::-1]): m.join(bar(g, q, -1.2, 'plastic_trim'))
    g = MB(); x = W(-.150, .150, 7); y = float(P[len(P) // 2][1]); G = np.stack([np.column_stack([x, 0 * x + y + .012, 0 * x + z + .004 + .046 * (1 - (x / .150) ** 4)]), np.column_stack([x, 0 * x + y + .060, 0 * x + z + .000 + .040 * (1 - (x / .150) ** 4)])]); sheet(g, G, V(0, 0, -1), 0, 'plastic_trim', 60); return m.join(g)
BAND = rpoly([(-.0105, -.002), (-.0105, .0035, .002), (-.004, .0062, .003), (.004, .0062, .003), (.0105, .0035, .002), (.0105, -.002)], .1, arc=2)
SKIRT = [(-.040, -.002), (-.040, .0060), (-.030, .0105), (.024, .0085), (.033, .0040), (.034, -.002)]
def side_strips():
    """-> on the fender, on the door, behind the door: the thin band in the crease; and the skirt under the door."""
    o = []; zb = lambda w: .5310 + .02 * w
    for a, b in ((YD + .008, YF - ARCH_R - .014), (YE + .008, YD - .008), (YR + ARCH_R + .014, -.672)): m = MB(); w = W(a, b, max(4, int(abs(b - a) / .07))); on_chart(m, SIDE, np.stack([w, zb(w)], 1), BAND, 0, mat='plastic_black', ang=55, bulge=.003); o.append(m)
    m = MB(); w = np.r_[W(YR + ARCH_R + .006, -.94, 3), W(-.88, .70, 13), W(.76, YF - ARCH_R - .006, 3)]; on_chart(m, SIDE, np.stack([w, 0 * w + .1960], 1), ccw(A(SKIRT)), 0, mat='plastic_trim', ang=40, bulge=.002); o[2].join(m); return o
# ---- nose
def grille():
    """Dark slot in the nose with three blades; the radiator stands behind it."""
    m = MB(); h = nose_holes()[0]; b = MB(); panel(b, FACE.shifted(-.055), offset2(ccw(h), -.006), cell=.12, e=BUTT, mat='black_void'); x = W(-.462, .462, 13)
    for z in (.247, .272, .297): P, N = FACE(np.stack([x, 0 * x + z], 1), -.014); sweep(m, P, rpoly([(-.0030, -.022), (.0030, -.022), (.0046, .006, .003), (-.0046, .006, .003)], .1, arc=2), N, mat='plastic_black', caps=False, ang=50)
    for s in (-.20, .20): P, _ = FACE(A([[s, .222], [s, .322]]), -.020); rbox(m, P.mean(0), (.008, .020, .104), .002, 1, None, 'plastic_black')
    q = ccw(h); P, N = FACE(q, -.010); G = np.stack([P, P - V(0, .050, 0)], 1); g = MB(); grid(g, G, cu=True, mat='plastic_black', ang=50); face(g.p[0], ('to', V(0, P[:, 1].mean(), .27))); m.join(g); return m.join(b)
def lamps_front():
    """Slim lamps in the nose: amber outside, clear inside."""
    o = {}; h = ccw(nose_holes()[1]); xm = .562; cut = lambda a, b: offset2(ccw(rpoly([(a, .400, .004), (b, .400, .004), (b - (.012 if b > .6 else 0), .442, .004), (a, .442, .004)], .03, arc=3)), .0015)
    o['light_indicator_fr'] = lens(MB(), FACE, cut(xm, .662), W(.575, .650, 6), W(.408, .436, 4), 'lens_amber', .0005, .35, .008); o['lamp_cover_r'] = lens(MB(), FACE, cut(.5215, xm), W(.530, .555, 3), W(.408, .436, 4), 'lens_clear', .0005, .35, .008)
    m = MB(); b = MB(); panel(b, FACE.shifted(-.020), offset2(h, -.002), cell=.05, e=BUTT, mat='reflector'); m.join(b); P, N = FACE(h, -.002); G = np.stack([P, P - V(0, .022, 0)], 1); g = MB(); grid(g, G, cu=True, mat='plastic_black', ang=50); face(g.p[0], ('to', V(.592, 1.98, .421))); m.join(g)
    for x in (.541, .612): M = on(FACE, (x, .421), -.019); bulb(m, M, .0055, .012)
    o['lamp_front_r'] = m; return o
# ---- the lamps that hide
LH = HOOD(A([[LAMP_AT[0], LAMP_AT[1] - .0885]]))[0][0] - V(0, 0, .010)       # hinge axis of the right lid, at its rear edge
LUP = math.radians(55); LSL = LUP - .253            # how far the lid turns up; its slope when it stands (the hood falls by .253 there)
def _rot(a): c, s = math.cos(a), math.sin(a); M = np.eye(4); M[1:3, 1:3] = [[c, -s], [s, c]]; return M
def popup():
    """-> pod under the lid, glass, reflector, in their place with the lid shut; and the black well that stays in the car. Drawn raised, then folded down round the hinge."""
    U = xf(LH) @ _rot(-LUP); m = MB(); x0, x1, y0 = -.0935, .0760, .126; top = lambda y: y * math.tan(LSL) + .0060 / math.cos(LSL); zt = float(top(y0)) - .003; P = [(.006, -.012), (y0, -.016), (y0, zt), (.010, float(top(.010)))]
    for x, d in ((x0, -1), (x1, 1)):                                                            # painted cheeks
        q = A(P); v = np.column_stack([np.full(len(q), x), q]); f = [(0, 1, 2), (0, 2, 3)]; g = MB(); g.add(app(U, v), f, q[A(f)], None, 'plastic_black'); face(g.p[0], U[:3, 0] * d); m.join(g)
    a, b, c, d = x0 + .004, x1 - .004, -.004, zt - .008; cx, cz = (a + b) / 2, (c + d) / 2; fr = rpoly([(a, c, .010), (b, c, .010), (b, d, .010), (a, d, .010)], .06, arc=3); inn = offset2(ccw(fr), .0085)
    R = lambda q, dy: app(U, np.column_stack([q[:, 0], np.full(len(q), y0 + dy), q[:, 1]])); fw = U[:3, 1]
    rim = MB(); n = len(fr); o_ = np.stack([np.clip(ccw(fr)[:, 0] * 1.0 + np.sign(ccw(fr)[:, 0] - cx) * .004, x0, x1), np.where(ccw(fr)[:, 1] < cz, -.016, zt)], 1)
    grid(rim, np.stack([R(o_, 0), R(ccw(fr), 0), R(inn, -.006), R(inn, -.030)], 1), cu=True, mat='plastic_black', ang=40); face(rim.p[0], fw); m.join(rim); bt = MB(); sheet(bt, np.stack([app(U, V(x, y, z)) for x in (x0, x1) for y, z in ((.006, -.012), (y0, -.016))]).reshape(2, 2, 3), -U[:3, 2], 0, 'plastic_black'); m.join(bt)
    bk = MB(); sheet(bk, np.stack([app(U, V(x, y, z)) for x in (x0, x1) for y, z in ((.006, -.012), (.012, .004))]).reshape(2, 2, 3), -fw, 0, 'plastic_black'); m.join(bk)
    gl = MB(); nx, nz = 13, 5; u = np.repeat(W(-1, 1, nx), nz); w_ = np.tile(W(-1, 1, nz), nx); hw, hh = (b - a) / 2 - .0085, (d - c) / 2 - .0085; r_ = 1 - .030 * (np.abs(u) * np.abs(w_)) ** 6; X_, Z_ = u * hw * r_, w_ * hh * r_; Y_ = y0 - .006 + .008 * (1 - u ** 4) * (1 - w_ ** 4); nn = np.column_stack([.008 * 4 * u ** 3 / hw + .28 * np.sin(X_ / .023 * 2 * math.pi), 1 + 0 * u, .008 * 4 * w_ ** 3 / hh]); grid(gl, app(U, np.column_stack([cx + X_, Y_, cz + Z_])).reshape(nx, nz, 3), mat='lens_clear', N=(unit(nn) @ U[:3, :3].T).reshape(nx, nz, 3)); face(gl.p[0], fw)
    rf = MB(); k = W(1, .12, 6); G = np.stack([R(V(cx, cz) + (inn - V(cx, cz)) * q, -.012 - .040 * (1 - q ** 2)) for q in k], 1); grid(rf, G, cu=True, mat='reflector', ang=60); face(rf.p[0], fw); cap(rf, G[:, -1], fw, 'reflector'); bulb(rf, xf(app(U, V(cx, y0 - .052, cz)), fw), .0065, .024)
    # the well: walls down from the opening, closed below
    w = MB(); from_ = ccw(rpoly([(LAMP_AT[0] - .105, LAMP_AT[1] - .091, .012), (LAMP_AT[0] + .103, LAMP_AT[1] - .091, .012), (LAMP_AT[0] + .087, LAMP_AT[1] + .095, .012), (LAMP_AT[0] - .105, LAMP_AT[1] + .099, .012)], .06, arc=2)); T_, _ = HOOD(from_, -.010); lo = T_.copy(); lo[:, 2] = .452; grid(w, np.stack([T_, lo], 1), cu=True, mat='black_void', ang=40); face(w.p[0], ('to', V(LAMP_AT[0], LAMP_AT[1], .50))); v, f = fill2(from_); w.add(np.column_stack([v, np.full(len(v), .452)]), f, v[f], None, 'black_void'); face(w.p[-1], V(0, 0, 1))
    for s in (-1, 1): rbox(w, LH + V(s * .070, .004, -.016), (.016, .030, .026), .003, 1, None, 'steel_black')
    light = app(U, V(cx, y0 + .02, cz)); return m, gl, rf, w, light
# ---- tail
def lamps_rear():
    """The dark panel across the tail: two long bars of lamps with ribs, the name between them."""
    o = {}; h = ccw(tail_holes()[0]); D_ = -.014; bars = (('light_reverse_r', 'lens_clear', .248, .345), ('light_tail_r', 'lens_red', .349, .475), ('light_brake_r', 'lens_red', .479, .605), ('light_indicator_rr', 'lens_amber', .609, .728))
    for n, mat, a, b in bars: k = 1 if b > .7 else 0; q = ccw(rpoly([(a, .632, .003), (b + .004 * k, .632, .003), (b - .003 * k, .738, .003), (a, .738, .003)], .05, arc=2)); o[n] = lens(MB(), TAILC, q, W(a + .012, b - .012, 7), np.r_[W(.640, .730, 5)], mat, D_ + .009, .45, .0090, V(0, 0, 1), 1, .008)
    m = MB(); q = offset2(h, -.004); us = np.r_[W(.24, .735, 9)]; panel(m, TAILC.shifted(D_), q, cell=.09, e=edge(gap=0, r=.0010, fold=.002), mat='plastic_gloss'); P, N = TAILC(h, -.001); g = MB(); grid(g, np.stack([P, P + V(0, .018, 0)], 1), cu=True, mat='plastic_black', ang=50); face(g.p[0], ('to', V(0, -2.05, .68))); m.join(g)
    for s in (-1, 1):
        for z in (.6585, .6850, .7115): x = W(.249, .726, 7); P, N = TAILC(np.stack([s * x, 0 * x + z], 1), D_ + .0090); sweep(m, P, [(-.0022, -.004), (.0022, -.004), (.0014, .0032), (-.0014, .0032)], N, mat='plastic_gloss', ang=30)
    o['lamp_rear_r'] = m; return o
GLY = {'C': [(1, .82), (1, 1), (0, 1), (0, 0), (1, 0), (1, .18)], 'U': [(0, 1), (0, 0), (1, 0), (1, 1)], 'N': [(0, 0), (0, 1), (1, 0), (1, 1)], 'E': [(1, 1), (0, 1), (0, .5), (.8, .5), (0, .5), (0, 0), (1, 0)], 'O': [(0, 0), (0, 1), (1, 1), (1, 0), (0, 0)]}
def name(ch, at, h, off, mat='chrome', w=.95, gap=.42, t=.0050):
    """CUNEO in plain straight strokes of bright wire. at: middle of the word."""
    m = MB(); L_ = 5 * w + 4 * gap; x = -L_ / 2
    for c in 'CUNEO': q = rpoly([(a, b, .10) for a, b in GLY[c]], 2., closed=False, arc=2) if c != 'E' else A(GLY[c], float); q = (q * [w, 1] + [x, -.5]) * h + at; P, N = ch(q, off); (sweep(m, P, [(-t / 2, -.001), (t / 2, -.001), (t / 2, .0014), (-t / 2, .0014)], N, mat=mat, ang=30) if c != 'E' else [sweep(m, P[i:j], [(-t / 2, -.001), (t / 2, -.001), (t / 2, .0014), (-t / 2, .0014)], N[i:j], mat=mat, ang=30) for i, j in ((0, 2), (1, 3), (2, 4), (4, 6), (5, 7))]); x += w + gap
    return m
def badge(M, s=1.0):
    """The shield of the make: a hexagon with an F in it."""
    m = MB(); h = lambda r: rpoly([(r * math.sin(a) * .92, r * math.cos(a), r * .12) for a in np.arange(6) * math.pi / 3], 1, arc=3)
    plate(m, h(.034 * s), .0040 * s, [h(.0290 * s)], M, .0010 * s, 'chrome', False); plate(m, h(.0294 * s), .0026 * s, (), M @ xf(V(0, 0, .0002)), .0002, 'enamel_orange', False)
    f = A([(-.0095, -.0165), (-.0040, -.0165), (-.0040, -.0025), (.0070, -.0025), (.0060, .0030), (-.0040, .0030), (-.0040, .0110), (.0115, .0110), (.0105, .0165), (-.0095, .0165)]) * s; f[:, 0] += f[:, 1] * .12; plate(m, f, .0016 * s, (), M @ xf(V(0, 0, .0026 * s)), .0004 * s, 'chrome', False); return m
def slats():
    """Nine black blades across the engine lid, open to the rear, in a black frame."""
    m = MB(); q = ccw(lid_hole()); n = 9; ys = W(-1.420, -.650, n); x = W(-.3525, .3525, 7)
    for y in ys:
        P, N = DECK(np.stack([x, 0 * x + y], 1), .0005); c, s = math.cos(.24), math.sin(.24); prof = A([(-.049, -.0030), (.046, -.0030), (.049, .0006), (.044, .0034), (-.045, .0034), (-.050, .0010)]); prof = np.stack([prof[:, 0] * c + prof[:, 1] * s, -prof[:, 0] * -s * -1 + prof[:, 1] * c], 1); T, Sd, U = frames(P, N); sg = 1 if Sd[3][1] > 0 else -1; g = MB(); sweep(g, P, ccw(prof * [sg, 1]), N, mat='plastic_trim', caps=False, ang=40); m.join(g)
    g = MB(); P, N = DECK(q, -.002); sweep(g, P, ccw(A([(-.0030, -.026), (-.0030, .004), (.0030, .0042), (.0034, -.026)])), N, True, mat='plastic_black', ang=40); m.join(g); rbox(m, (0, (ys[0] + ys[-1]) / 2, float(DECK(A([[0, -1.]]))[0][0, 2]) - .020), (.014, .80, .010), .002, 1, None, 'steel_black'); return m
def inserts():
    """Dark duct behind the intake, and dark sheet behind the gills."""
    m = MB(); q = ccw(slot_loop(.004)); P, N = SIDE(q, -.003); c = P.mean(0); lo = P - V(.075, 0, 0) + (c - P) * [0, .12, .06]; g = MB(); grid(g, np.stack([P, lerp(P, lo, .35), lo], 1), cu=True, mat='plastic_black', ang=50); face(g.p[0], ('to', c)); v, f = fill2(lo[:, 1:]); g.add(np.column_stack([np.full(len(v), lo[:, 0].mean()), v]), f, v[f], None, 'black_void'); face(g.p[-1], V(1, 0, 0)); m.join(g)
    for t in (.24, .5, .76): a = [lerp(A([-.500, .690]), A([-.560, .372]), t), lerp(A([-.592, .690]), A([-.655, .372]), t)]; P, N = SIDE(lerp(A(a[0]), A(a[1]), W(.0, 1, 4)[:, None]), -.012); sweep(m, P, [(-.0035, -.040), (.0035, -.040), (.0045, .002), (-.0045, .002)], N, mat='plastic_black', caps=False, ang=40)
    g = MB(); panel(g, SIDE.shifted(-.0145), rpoly([(-.462, .822), (-.462, .995), (-.560, .985), (-.780, .905), (-.780, .822)], .08), cell=.06, e=BUTT, mat='black_void'); return m.join(g)
# ---- glass
def window_flap(m, dw, z0):
    """Flap of the window rubber inside the frame of the door, above the waist: it covers the slit between glass and frame."""
    k = dw[:, 1] > z0; i = int(np.argmax(k & ~np.roll(k, 1))); R = [np.roll(offset2(dw, e), -i, 0)[:k.sum()] for e in (-.0130, -.0055, -.0005)]
    sheet(m, rows(*[SIDE(r, d)[0] for r, d in zip(R, (-.0125, -.0170, -.0175))]), V(-1, 0, 0), 0, 'rubber', 60)
def seals():
    """name -> glass, and name -> rubber"""
    g = {}; s = {}; sl = screen_loop(.007); g['glass_windshield'] = pane(SCREEN, sl, W(-.74, .74, 25), W(.76, 1.02, 9), .0055, -.0040); m = MB(); P, N = SCREEN(screen_loop(.004), .001); sweep(m, P, SEALP(.0120, .0050), N, True, mat=RU); s['seal_windshield'] = m
    r = ccw(rear_window(.03)); g['glass_rear'] = pane(BACK, offset2(r, -.004), W(-.43, .43, 9), W(.93, 1.02, 3), .004, -.004); m = MB(); P, N = BACK(r, .0005); sweep(m, P, SEALP(.0095, .0050), N, True, mat=RU); s['seal_rear_glass'] = m
    dw = ccw(door_window()); g['glass_door_r'] = pane(SIDE, offset2(dw, -.006), W(-.36, .19, 12), W(.81, .98, 6), .004, -.010); m = MB(); on_chart(m, SIDE, offset2(dw, .0015), rpoly([(-.0065, -.016), (-.0065, .0015, .002), (.003, .0012, .002), (.0065, -.006, .001), (.0065, -.016)], .1, arc=2), 0, True); window_flap(m, dw, float(zs(.19)) + .080); s['seal_door_glass_r'] = m
    y = W(dw[:, 0].max() - .030, dw[:, 0].min() + .010, 12); z = zs(y) + .0515; m = MB(); on_chart(m, SIDE, np.stack([y, z], 1), rpoly([(-.012, -.002), (-.012, .0035, .002), (.004, .0055, .003), (.010, -.004, .001), (.008, -.012)], .1, arc=2), mat='plastic_black'); z_ = z          # with a rubber lip inside: it closes the slot between glass and door
    zi = DR.z(.8985) + .0018; at = lambda d, h: np.stack([smooth_side(y, h) - d, y, h], 1); sheet(m, rows(at(.0262, 0 * y + zi), at(.0255, z_), at(.0215, z_ + .005), at(.0172, z_ + .004), at(.0170, z_ - .008)), V(-1, 0, .5), 0, 'rubber', 50); s['seal_waist_r'] = m; return g, s
HANDLE = (-.330, .650)
def handle():
    """Black flap in a black dish, a lock beside it. -> base, flap"""
    m = MB(); M = on(SIDE, HANDLE, 0, V(0, 1, 0)); d = rpoly([(-.064, -.022, .008), (.066, -.022, .008), (.066, .022, .008), (-.064, .022, .008)], .06, arc=3); hole = rpoly([(-.058, -.016, .006), (.036, -.016, .006), (.036, .016, .006), (-.058, .016, .006)], .06, arc=2); plate(m, d, .0040, [hole], M, .0014, 'plastic_black', False)
    T = M.copy(); T[:3, 3] -= M[:3, 2] * .012; plate(m, offset2(ccw(hole), -.001), .001, (), T, .0002, 'plastic_black', False); lathe(m, [(.0105, .003), (.0105, .0055), (.0090, .0065), (0, .0062)], 14, M @ xf(V(.051, 0, 0)), 'chrome'); rbox(m, (.051, 0, .0064), (.0016, .009, .0012), .0003, 1, M, 'black_void')
    f = MB(); rbox(f, (-.011, .002, .0005), (.088, .025, .006), .0022, 2, M, 'plastic_black'); return m, f
def mirror():
    """Door mirror, a slim wedge on a short foot. -> body, glass, pivot"""
    m = MB(); C, N = SIDE(A([[.262, .792]]), 0); C = C[0]; n = 20; t = np.arange(n) / n * 2 * np.pi; ex = lambda k: (np.sign(np.cos(t)) * np.abs(np.cos(t)) ** (2 / k), np.sign(np.sin(t)) * np.abs(np.sin(t)) ** (2 / k)); cx, cz = ex(4.5); O = C + V(.120, -.020, .064); R = []
    for y, k, dx, kz in ((-.030, 1.0, 0, 1), (-.027, 1.03, 0, 1.04), (-.012, 1.03, 0, 1.03), (.020, .96, -.003, .90), (.048, .80, -.012, .62), (.062, .52, -.022, .34), (.066, .0, -.028, .0)): R.append(np.stack([O[0] + dx + cx * .080 * k + .008 * cz * kz, O[1] + y + 0 * t - cx * .080 * k * .20, O[2] + cz * .046 * kz], 1))
    g = MB(); grid(g, np.stack(R, 1), cu=True, mat='paint_body', ang=60)
    for q in g.p: face(q, ('from', O))
    m.join(g); R0 = R[0]; Ri = (R0 - R0.mean(0)) * .94 + R0.mean(0); Rj = Ri + V(0, .010, 0); r = MB(); grid(r, np.stack([R0, Ri, Rj], 1), cu=True, mat='plastic_black'); face(r.p[0], V(0, -1, 0)); m.join(r); gl = MB(); cap(gl, Ri + V(0, .005, 0), unit(V(.20, -1, 0)), 'mirror', .0014)
    sweep(m, smooth_path([C - N[0] * .006, C + V(.026, -.002, .022), O + V(-.040, .012, -.026)], n=5), rpoly([(-.013, -.026, .008), (.013, -.026, .008), (.013, .026, .008), (-.013, .026, .008)], .1, arc=2), V(0, 1, 0), mat='plastic_black', ang=50, scale=[1.15, 1, .92, .88, .86]); return m, gl, C
def plates():
    """-> front plate, frame, matrix, rear plate, frame, matrix, lamps"""
    out = []; o = rpoly([(-.260, -.055, .008), (.260, -.055, .008), (.260, .055, .008), (-.260, .055, .008)], .3, arc=3); big = rpoly([(-.267, -.062, .010), (.267, -.062, .010), (.267, .062, .010), (-.267, .062, .010)], .3, arc=3); inn = rpoly([(-.2595, -.0545, .008), (.2595, -.0545, .008), (.2595, .0545, .008), (-.2595, .0545, .008)], .3, arc=3); nr = TAILC(A([[0, .505]]))[1][0]
    for M in (xf(V(0, float(FRONT(0, .37)) + .026, .378), V(0, 1, -.06), V(-1, 0, 0)), xf(V(0, float(TAILC(A([[0, .505]]))[0][0, 1]) - .012, .505), nr, V(1, 0, 0))):
        m = MB(); plate(m, o, .0016, (), M, .0004, 'plate', True)
        for q in m.p[:1]: q['UV'] = q['UV'] / V(.52, .11) + .5
        for x in (-.19, .19): lathe(m, [(.0055, .0016), (.0055, .0032), (.004, .0040), (0, .0040)], 10, M @ xf(V(x, 0, 0)), 'steel_zinc')
        f = MB(); plate(f, big, .006, [inn], M @ xf(V(0, 0, -.0035)), .001, 'plastic_black', False)
        for x in (-.15, .15): rbox(f, (x, 0, -.010), (.030, .060, .014), .003, 1, M, 'plastic_black')
        out += [m, f, M]
    m = MB(); M = out[-1]
    for x in (-.17, .17): rbox(m, (x, .0790, .006), (.066, .020, .022), .004, 2, M, 'plastic_black'); rbox(m, (x, .0685, .008), (.046, .003, .012), .001, 1, M, 'lens_clear')
    out.append(m); return out
def fuel_cap():
    """Black filler with a pull, under the flap."""
    m = MB(); M = on(SIDE, FLAP, -.026, V(0, 1, 0)); lathe(m, [(.0500, .022), (.0490, .000), (.036, -.004), (0, -.004)], 20, M, 'paint_under'); face(m.p[-1], M[:3, 2]); lathe(m, [(.0300, -.003), (.0300, .010), (.0275, .013), (0, .013)], 18, M, 'plastic_black'); rbox(m, (0, 0, .017), (.046, .008, .010), .003, 1, M, 'plastic_black'); return m
def aerial():
    m = MB(); P, N = HOOD(A([[-.735, .640]])); p, n = P[0], N[0]; d = unit(V(-.05, -.42, .90)); lathe(m, [(.0125, -.002), (.0125, .003), (.009, .008), (.0065, .018), (.004, .022), (0, .023)], 12, xf(p, unit(n * .6 + d * .4)), RU); tube(m, [p + d * .018, p + d * .25, p + d * .50], [.0020, .0016, .0011], 5, 'steel_black'); return m
WIPERS = dict(l=((-.330, .7440), ((-.640, .7560), (-.140, .7520))), r=((.170, .7440), ((-.090, .7520), (.420, .7530))))
def jets():
    m = MB()
    for x in (-.24, .24): J = on(HOOD, (x, float(HOOD_BACK(x)) - .030), 0, V(1, 0, 0)); rbox(m, (0, 0, .0030), (.020, .013, .0065), .0025, 2, J, 'plastic_black')
    return m
def hood_badge(): M = on(HOOD, (0, 1.945), .0005, V(-1, 0, 0)); return badge(M, .95), M
def cowl():
    """Black strip with air slots between the trunk lid and the windshield; the wipers grow out of it."""
    m = MB(); x = W(-.700, .700, 33); yb = HOOD_BACK(x) - .007; zw = .7405 - .004 * (np.abs(x) / .7) ** 4; P0 = ws_pt(x, zw) + V(0, .002, .0015); y0 = P0[:, 1]; H = lambda k, h: HOOD(np.stack([x, lerp(y0, yb, k)], 1), h)[0]; e = sstep((.700 - np.abs(x)) / .04)
    P1 = H(.30, .0030); P2 = H(.62, .0034); P3 = H(1., .0026); P4 = H(1., -.004); P0[:, 2] = np.maximum(P0[:, 2], P1[:, 2] + .001); sheet(m, np.stack([P0, P1, P2, P3, P4]), V(0, 0, 1), 0, 'plastic_black', 40)
    for s in (-1, 1):
        for c in np.arange(.10, .56, .040):
            if abs(c - .24) < .021: continue
            y = lerp(float(np.interp(s * c, x, y0)), float(np.interp(s * c, x, yb)), .60); M = on(HOOD, (s * c, y), .0036, V(1, 0, 0)); rbox(m, (0, 0, 0), (.028, .013, .0010), .0003, 1, M, 'black_void')
    return m
